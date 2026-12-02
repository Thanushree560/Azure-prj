"""Generates realistic synthetic leaf sample photographs for demo and testing."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from config import SAMPLES_DIR


SAMPLE_SPECS: list[dict[str, str]] = [
    {"filename": "tomato_early_blight.png", "label": "Tomato — Early Blight (Sample)", "crop": "Tomato", "pattern": "early_blight"},
    {"filename": "tomato_late_blight.png", "label": "Tomato — Late Blight (Sample)", "crop": "Tomato", "pattern": "late_blight"},
    {"filename": "tomato_bacterial_spot.png", "label": "Tomato — Bacterial Spot (Sample)", "crop": "Tomato", "pattern": "bacterial_spot"},
    {"filename": "tomato_leaf_mold.png", "label": "Tomato — Leaf Mold (Sample)", "crop": "Tomato", "pattern": "leaf_mold"},
    {"filename": "tomato_healthy.png", "label": "Tomato — Healthy Leaf (Sample)", "crop": "Tomato", "pattern": "healthy"},
    {"filename": "potato_early_blight.png", "label": "Potato — Early Blight (Sample)", "crop": "Potato", "pattern": "early_blight"},
    {"filename": "potato_late_blight.png", "label": "Potato — Late Blight (Sample)", "crop": "Potato", "pattern": "late_blight"},
    {"filename": "corn_common_rust.png", "label": "Corn — Common Rust (Sample)", "crop": "Corn (Maize)", "pattern": "common_rust"},
    {"filename": "corn_northern_blight.png", "label": "Corn — Northern Leaf Blight (Sample)", "crop": "Corn (Maize)", "pattern": "northern_blight"},
    {"filename": "corn_cercospora_spot.png", "label": "Corn — Cercospora Leaf Spot (Sample)", "crop": "Corn (Maize)", "pattern": "cercospora"},
    {"filename": "corn_healthy.png", "label": "Corn — Healthy Leaf (Sample)", "crop": "Corn (Maize)", "pattern": "healthy"},
]


def _draw_leaf_mask(size: int, crop: str, rng: np.random.Generator) -> np.ndarray:
    """Create a realistic organic leaf silhouette mask (broad ovate or elongated maize blade)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cx = size * 0.5
    cy = size * 0.5
    nx = (xx - cx) / (size * 0.42)
    ny = (yy - cy) / (size * 0.44)

    if crop == "Corn (Maize)":
        # Long narrow maize blade tilted slightly
        theta = -0.22
        rx = nx * math.cos(theta) - ny * math.sin(theta)
        ry = nx * math.sin(theta) + ny * math.cos(theta)
        wave = 0.03 * np.sin(ry * 7.0)
        dist = ((rx - wave) / 0.34) ** 2 + (ry / 0.98) ** 2
        mask = dist <= 1.0
    else:
        # Broad dicot leaf (Tomato / Potato) with gentle serration
        angle = np.arctan2(ny, nx)
        serration = 0.045 * np.sin(angle * 16.0)
        taper = 1.0 - 0.25 * np.clip(-ny, 0, 1)
        dist = (nx / (0.78 * taper + serration)) ** 2 + (ny / 0.90) ** 2
        mask = dist <= 1.0

    # Add stem petiole at bottom
    stem = (np.abs(xx - cx) < size * 0.022) & (yy > size * 0.84) & (yy < size * 0.97)
    return mask | stem


def _render_sample_leaf(crop: str, pattern: str, seed: int, size: int = 384) -> Image.Image:
    rng = np.random.default_rng(seed)

    # Natural textured stone/soil background
    bg = np.zeros((size, size, 3), dtype=np.float32)
    noise = rng.normal(0, 6.0, (size, size, 1))
    bg[:, :] = np.array([228.0, 224.0, 214.0]) + noise

    leaf_mask = _draw_leaf_mask(size, crop, rng)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)

    # Base leaf green with subtle chlorophyll variation
    leaf_tex = rng.normal(0, 8.0, (size, size, 1))
    base_green = np.array([56.0, 134.0, 52.0]) if crop == "Corn (Maize)" else np.array([62.0, 128.0, 50.0])
    img_arr = bg.copy()
    img_arr[leaf_mask] = (base_green + leaf_tex)[leaf_mask]

    # Midrib and lateral veins
    midrib = leaf_mask & (np.abs(xx - size * 0.5) < (3.0 if crop == "Corn (Maize)" else 2.5))
    img_arr[midrib] = np.array([138.0, 178.0, 106.0])

    img = Image.fromarray(np.clip(img_arr, 0, 255).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(img, "RGBA")

    if pattern == "early_blight":
        centers = [(150, 155, 28), (225, 200, 34), (175, 255, 24), (245, 135, 22)]
        for cx, cy, rad in centers:
            # Yellow chlorotic halo
            draw.ellipse((cx - rad - 10, cy - rad - 10, cx + rad + 10, cy + rad + 10), fill=(212, 188, 56, 175))
            # Concentric brown rings
            draw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(112, 62, 32, 235))
            draw.ellipse((cx - rad * 0.65, cy - rad * 0.65, cx + rad * 0.65, cy + rad * 0.65), fill=(72, 38, 22, 240))
            draw.ellipse((cx - rad * 0.30, cy - rad * 0.30, cx + rad * 0.30, cy + rad * 0.30), fill=(125, 76, 40, 235))

    elif pattern == "late_blight":
        patches = [(140, 145, 58, 42), (210, 220, 68, 52), (160, 260, 48, 38)]
        for cx, cy, rx, ry in patches:
            draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(48, 44, 34, 225))
            draw.ellipse((cx - rx * 0.65, cy - ry * 0.65, cx + rx * 0.65, cy + ry * 0.65), fill=(32, 28, 24, 240))
            # Grayish-white downy margin
            draw.arc((cx - rx + 4, cy - ry + 4, cx + rx - 4, cy + ry - 4), 20, 260, fill=(215, 220, 218, 190), width=4)

    elif pattern == "bacterial_spot":
        for _ in range(42):
            cx = int(rng.integers(110, 275))
            cy = int(rng.integers(95, 290))
            rad = int(rng.integers(3, 8))
            draw.ellipse((cx - rad - 3, cy - rad - 3, cx + rad + 3, cy + rad + 3), fill=(185, 172, 58, 130))
            draw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(38, 28, 22, 245))

    elif pattern == "leaf_mold":
        patches = [(145, 160, 38), (225, 185, 42), (180, 245, 36)]
        for cx, cy, rad in patches:
            draw.ellipse((cx - rad - 10, cy - rad - 10, cx + rad + 10, cy + rad + 10), fill=(225, 206, 62, 190))
            draw.ellipse((cx - rad * 0.65, cy - rad * 0.65, cx + rad * 0.65, cy + rad * 0.65), fill=(122, 118, 72, 205))

    elif pattern == "common_rust":
        for _ in range(55):
            cx = int(rng.integers(150, 235))
            cy = int(rng.integers(70, 315))
            draw.ellipse((cx - 3, cy - 7, cx + 3, cy + 7), fill=(188, 78, 26, 240))

    elif pattern == "northern_blight":
        cigars = [(175, 140, 22, 68), (205, 235, 24, 72)]
        for cx, cy, rx, ry in cigars:
            draw.ellipse((cx - rx - 4, cy - ry - 4, cx + rx + 4, cy + ry + 4), fill=(176, 152, 74, 175))
            draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(142, 138, 118, 235))

    elif pattern == "cercospora":
        rects = [(164, 110, 178, 195), (198, 155, 214, 250), (176, 225, 190, 300)]
        for x1, y1, x2, y2 in rects:
            draw.rectangle((x1, y1, x2, y2), fill=(146, 142, 128, 235))

    # Re-apply leaf mask silhouette cleanly so spots stay inside the leaf boundary
    composited = np.asarray(img, dtype=np.uint8).copy()
    composited[~leaf_mask] = np.clip(bg[~leaf_mask], 0, 255).astype(np.uint8)
    out = Image.fromarray(composited, mode="RGB").filter(ImageFilter.GaussianBlur(radius=0.5))
    return out


def ensure_sample_images(samples_dir: Path = SAMPLES_DIR) -> list[dict[str, str]]:
    """Create sample leaf PNG files if missing and return their catalog metadata."""
    samples_dir.mkdir(parents=True, exist_ok=True)
    for idx, spec in enumerate(SAMPLE_SPECS):
        out_path = samples_dir / spec["filename"]
        if not out_path.exists():
            img = _render_sample_leaf(crop=spec["crop"], pattern=spec["pattern"], seed=100 + idx)
            img.save(out_path, format="PNG")
    return SAMPLE_SPECS
