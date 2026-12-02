"""Local computer-vision leaf disease classifier (offline fallback for Azure ML Endpoint)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from knowledge.disease_catalog import ALL_CLASS_KEYS, CROP_GROUPS, DISEASE_CATALOG
from ml.image_processor import PreprocessedLeaf


@dataclass
class PredictionItem:
    class_key: str
    crop_name: str
    disease_name: str
    confidence: float


# Feature prototypes calibrated on leaf lesion morphology & color distributions
_CLASS_PROFILES: dict[str, dict[str, float]] = {
    "Tomato___Early_blight": {
        "green_ratio": 0.68,
        "yellow_ratio": 0.15,
        "dark_ratio": 0.05,
        "brown_ratio": 0.18,
        "rust_ratio": 0.07,
        "gray_ratio": 0.01,
        "perimeter_density": 0.18,
        "elongation_ratio": 0.90,
    },
    "Tomato___Late_blight": {
        "green_ratio": 0.74,
        "yellow_ratio": 0.01,
        "dark_ratio": 0.20,
        "brown_ratio": 0.02,
        "rust_ratio": 0.00,
        "gray_ratio": 0.06,
        "perimeter_density": 0.68,
        "elongation_ratio": 1.15,
    },
    "Tomato___Bacterial_spot": {
        "green_ratio": 0.92,
        "yellow_ratio": 0.08,
        "dark_ratio": 0.03,
        "brown_ratio": 0.02,
        "rust_ratio": 0.00,
        "gray_ratio": 0.01,
        "perimeter_density": 1.45,
        "elongation_ratio": 0.98,
    },
    "Tomato___Leaf_mold": {
        "green_ratio": 0.62,
        "yellow_ratio": 0.35,
        "dark_ratio": 0.01,
        "brown_ratio": 0.01,
        "rust_ratio": 0.00,
        "gray_ratio": 0.02,
        "perimeter_density": 0.14,
        "elongation_ratio": 0.95,
    },
    "Tomato___healthy": {
        "green_ratio": 0.98,
        "yellow_ratio": 0.00,
        "dark_ratio": 0.00,
        "brown_ratio": 0.00,
        "rust_ratio": 0.00,
        "gray_ratio": 0.00,
        "perimeter_density": 0.00,
        "elongation_ratio": 0.90,
    },
    "Potato___Early_blight": {
        "green_ratio": 0.68,
        "yellow_ratio": 0.15,
        "dark_ratio": 0.05,
        "brown_ratio": 0.18,
        "rust_ratio": 0.07,
        "gray_ratio": 0.01,
        "perimeter_density": 0.18,
        "elongation_ratio": 0.90,
    },
    "Potato___Late_blight": {
        "green_ratio": 0.74,
        "yellow_ratio": 0.01,
        "dark_ratio": 0.20,
        "brown_ratio": 0.02,
        "rust_ratio": 0.00,
        "gray_ratio": 0.06,
        "perimeter_density": 0.68,
        "elongation_ratio": 1.18,
    },
    "Potato___healthy": {
        "green_ratio": 0.98,
        "yellow_ratio": 0.00,
        "dark_ratio": 0.00,
        "brown_ratio": 0.00,
        "rust_ratio": 0.00,
        "gray_ratio": 0.00,
        "perimeter_density": 0.00,
        "elongation_ratio": 0.90,
    },
    "Corn___Common_rust": {
        "green_ratio": 0.84,
        "yellow_ratio": 0.04,
        "dark_ratio": 0.01,
        "brown_ratio": 0.04,
        "rust_ratio": 0.12,
        "gray_ratio": 0.01,
        "perimeter_density": 0.95,
        "elongation_ratio": 0.62,
    },
    "Corn___Northern_Leaf_Blight": {
        "green_ratio": 0.62,
        "yellow_ratio": 0.05,
        "dark_ratio": 0.01,
        "brown_ratio": 0.02,
        "rust_ratio": 0.00,
        "gray_ratio": 0.32,
        "perimeter_density": 0.28,
        "elongation_ratio": 0.50,
    },
    "Corn___Cercospora_leaf_spot": {
        "green_ratio": 0.86,
        "yellow_ratio": 0.00,
        "dark_ratio": 0.01,
        "brown_ratio": 0.01,
        "rust_ratio": 0.00,
        "gray_ratio": 0.14,
        "perimeter_density": 0.48,
        "elongation_ratio": 0.42,
    },
    "Corn___healthy": {
        "green_ratio": 0.98,
        "yellow_ratio": 0.00,
        "dark_ratio": 0.00,
        "brown_ratio": 0.00,
        "rust_ratio": 0.00,
        "gray_ratio": 0.00,
        "perimeter_density": 0.00,
        "elongation_ratio": 0.80,
    },
}

_FEATURE_WEIGHTS: dict[str, float] = {
    "green_ratio": 3.5,
    "yellow_ratio": 5.0,
    "dark_ratio": 5.0,
    "brown_ratio": 5.0,
    "rust_ratio": 6.5,
    "gray_ratio": 5.5,
    "perimeter_density": 2.2,
    "elongation_ratio": 1.6,
}


class LocalLeafClassifier:
    """Feature-based computer vision classifier when Azure ML endpoint is offline/unconfigured."""

    def predict(
        self,
        preprocessed: PreprocessedLeaf,
        crop_hint: str | None = None,
        top_k: int = 3,
    ) -> list[PredictionItem]:
        candidate_keys = (
            CROP_GROUPS[crop_hint]
            if crop_hint and crop_hint in CROP_GROUPS
            else ALL_CLASS_KEYS
        )
        feats = preprocessed.features

        logits: list[tuple[str, float]] = []
        for cls_key in candidate_keys:
            profile = _CLASS_PROFILES[cls_key]
            dist_sq = 0.0
            for feat_name, weight in _FEATURE_WEIGHTS.items():
                diff = feats.get(feat_name, 0.0) - profile[feat_name]
                dist_sq += weight * (diff * diff)
            score = -4.5 * math.sqrt(dist_sq)
            if not preprocessed.quality.is_suitable:
                score *= 0.42
            logits.append((cls_key, score))

        max_logit = max(s for _, s in logits)
        exps = [(k, math.exp(s - max_logit)) for k, s in logits]
        denom = sum(v for _, v in exps) or 1.0

        predictions: list[PredictionItem] = []
        for k, exp_val in sorted(exps, key=lambda x: x[1], reverse=True)[:top_k]:
            info = DISEASE_CATALOG[k]
            predictions.append(
                PredictionItem(
                    class_key=k,
                    crop_name=info.crop_en,
                    disease_name=info.disease_en,
                    confidence=round(exp_val / denom, 4),
                )
            )
        return predictions
