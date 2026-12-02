"""Leaf image preprocessing, quality validation, and lesion highlight visualization."""

from __future__ import annotations

import base64
import io
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageOps


TARGET_SIZE = (224, 224)


@dataclass
class ImageQualityReport:
    width: int
    height: int
    brightness: float
    sharpness: float
    plant_coverage: float
    is_suitable: bool
    warnings: list[str]


@dataclass
class PreprocessedLeaf:
    original_rgb: Image.Image
    resized_rgb: Image.Image
    lesion_overlay_rgb: Image.Image
    normalized_tensor: np.ndarray  # shape (1, 224, 224, 3), float32 in [-1, 1]
    image_base64: str
    quality: ImageQualityReport
    features: dict[str, float]


def _compute_sharpness(gray: np.ndarray) -> float:
    """Estimate focus sharpness using 2D discrete Laplacian variance."""
    padded = np.pad(gray, 1, mode="edge")
    lap = (
        padded[:-2, 1:-1]
        + padded[2:, 1:-1]
        + padded[1:-1, :-2]
        + padded[1:-1, 2:]
        - 4.0 * gray
    )
    return float(np.var(lap))


def _extract_leaf_features_and_overlay(arr_uint8: np.ndarray) -> tuple[dict[str, float], Image.Image]:
    """Segment leaf region and compute color/texture indicators for disease screening."""
    arr = arr_uint8.astype(np.float32) / 255.0
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Segment foreground leaf from neutral light/dark studio or soil backgrounds
    sat = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    val = np.maximum(np.maximum(r, g), b)
    exg = 2.0 * g - r - b

    # Leaf pixels generally have meaningful color saturation or greenness and aren't pure white paper
    leaf_mask = ((sat > 0.08) | (exg > 0.04)) & (val > 0.08) & ~((r > 0.88) & (g > 0.88) & (b > 0.88))
    if float(np.mean(leaf_mask)) < 0.05:
        leaf_mask = np.ones_like(r, dtype=bool)

    leaf_pixels = float(np.sum(leaf_mask))
    plant_coverage = float(np.mean(leaf_mask))

    # Color disease sub-masks inside leaf area
    healthy_green = leaf_mask & (g > r * 1.06) & (g > b * 1.08) & (g > 0.22)
    yellow_chlorosis = leaf_mask & (r > 0.38) & (g > 0.36) & (b < 0.30) & (np.abs(r - g) < 0.18)
    dark_necrotic = leaf_mask & (val < 0.32) & ~healthy_green
    brown_blight = leaf_mask & (r > g * 1.05) & (g >= b * 0.95) & (val >= 0.20) & (val <= 0.65)
    rust_orange = leaf_mask & (r > 0.45) & (r > g * 1.28) & (b < 0.28)
    gray_mold = leaf_mask & (sat < 0.16) & (val >= 0.32) & (val <= 0.78)

    green_ratio = float(np.sum(healthy_green) / leaf_pixels)
    yellow_ratio = float(np.sum(yellow_chlorosis) / leaf_pixels)
    dark_ratio = float(np.sum(dark_necrotic) / leaf_pixels)
    brown_ratio = float(np.sum(brown_blight) / leaf_pixels)
    rust_ratio = float(np.sum(rust_orange) / leaf_pixels)
    gray_ratio = float(np.sum(gray_mold) / leaf_pixels)

    # Spatial lesion fragmentation: compare pixel-level lesion variance vs smoothed lesion map
    lesion_map = (yellow_chlorosis | dark_necrotic | brown_blight | rust_orange | gray_mold).astype(np.float32)
    dx = np.abs(np.diff(lesion_map, axis=1, prepend=lesion_map[:, :1]))
    dy = np.abs(np.diff(lesion_map, axis=0, prepend=lesion_map[:1, :]))
    lesion_area = float(np.sum(lesion_map))
    lesion_total_ratio = float(lesion_area / leaf_pixels)
    if lesion_total_ratio < 0.015:
        perimeter_density = 0.0
    else:
        perimeter_density = float((np.sum(dx) + np.sum(dy)) / lesion_area)

    # Directional elongation (elongated corn blight/gray leaf spot vs circular spots)
    hx = float(np.sum(dx))
    vy = float(np.sum(dy))
    elongation_ratio = float((vy + 1.0) / (hx + 1.0))

    # Local texture variance inside leaf
    gray = 0.299 * r + 0.587 * g + 0.114 * b
    leaf_texture = float(np.std(gray[leaf_mask])) if np.any(leaf_mask) else 0.0

    # Build lesion highlight overlay for visual explainability
    overlay = arr_uint8.copy().astype(np.float32)
    # Tint necrotic/brown spots warm coral-red, yellow halos amber, rust bright orange, gray mold cyan
    overlay[brown_blight] = 0.45 * overlay[brown_blight] + 0.55 * np.array([220, 68, 55])
    overlay[dark_necrotic] = 0.40 * overlay[dark_necrotic] + 0.60 * np.array([175, 35, 70])
    overlay[yellow_chlorosis] = 0.50 * overlay[yellow_chlorosis] + 0.50 * np.array([245, 190, 45])
    overlay[rust_orange] = 0.40 * overlay[rust_orange] + 0.60 * np.array([245, 110, 25])
    overlay[gray_mold] = 0.45 * overlay[gray_mold] + 0.55 * np.array([120, 175, 220])
    overlay[~leaf_mask] = 0.35 * overlay[~leaf_mask] + 0.65 * np.array([240, 244, 241])

    overlay_img = Image.fromarray(np.clip(overlay, 0, 255).astype(np.uint8), mode="RGB")

    features = {
        "plant_coverage": plant_coverage,
        "green_ratio": green_ratio,
        "yellow_ratio": yellow_ratio,
        "dark_ratio": dark_ratio,
        "brown_ratio": brown_ratio,
        "rust_ratio": rust_ratio,
        "gray_ratio": gray_ratio,
        "lesion_total_ratio": lesion_total_ratio,
        "perimeter_density": perimeter_density,
        "elongation_ratio": elongation_ratio,
        "leaf_texture": leaf_texture,
        "mean_red": float(np.mean(r[leaf_mask])),
        "mean_green": float(np.mean(g[leaf_mask])),
        "mean_blue": float(np.mean(b[leaf_mask])),
    }
    return features, overlay_img


def preprocess_leaf_image(image_bytes: bytes) -> PreprocessedLeaf:
    """Validate, resize (224x224), normalize [-1, 1], and extract leaf diagnostics."""
    with Image.open(io.BytesIO(image_bytes)) as img:
        oriented = ImageOps.exif_transpose(img).convert("RGB")
        orig_w, orig_h = oriented.size
        resized = oriented.resize(TARGET_SIZE, Image.Resampling.LANCZOS)

    arr_uint8 = np.asarray(resized, dtype=np.uint8)
    gray_255 = np.mean(arr_uint8.astype(np.float32), axis=2)
    brightness = float(np.mean(gray_255))
    sharpness = _compute_sharpness(gray_255)

    features, lesion_overlay = _extract_leaf_features_and_overlay(arr_uint8)
    plant_coverage = features["plant_coverage"]

    warnings: list[str] = []
    if min(orig_w, orig_h) < 120:
        warnings.append("Image resolution is low (<120 px). Closer framing will improve accuracy.")
    if brightness < 40:
        warnings.append("Image appears too dark. Capture the leaf in natural daylight.")
    elif brightness > 235:
        warnings.append("Image appears overexposed. Avoid harsh direct glare on the leaf.")
    if sharpness < 45:
        warnings.append("Leaf edges appear slightly blurry. Hold the camera steady for sharper focus.")
    if plant_coverage < 0.14:
        warnings.append("Very little leaf/plant foliage detected. Center a single leaf against a plain background.")

    quality = ImageQualityReport(
        width=orig_w,
        height=orig_h,
        brightness=brightness,
        sharpness=sharpness,
        plant_coverage=plant_coverage,
        is_suitable=len(warnings) == 0,
        warnings=warnings,
    )

    # MobileNetV2 normalization: [-1, 1]
    norm = (arr_uint8.astype(np.float32) / 127.5) - 1.0
    tensor = np.expand_dims(norm, axis=0)

    buf = io.BytesIO()
    resized.save(buf, format="PNG")
    image_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    return PreprocessedLeaf(
        original_rgb=oriented,
        resized_rgb=resized,
        lesion_overlay_rgb=lesion_overlay,
        normalized_tensor=tensor,
        image_base64=image_b64,
        quality=quality,
        features=features,
    )
