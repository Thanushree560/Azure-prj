"""Unified inference service routing between Azure ML Online Endpoint and Local Vision Engine."""

from __future__ import annotations

from dataclasses import dataclass

import requests

from config import AppConfig
from knowledge.disease_catalog import DISEASE_CATALOG
from ml.image_processor import PreprocessedLeaf, preprocess_leaf_image
from ml.local_classifier import LocalLeafClassifier, PredictionItem


@dataclass
class AnalysisOutput:
    preprocessed: PreprocessedLeaf
    top_prediction: PredictionItem
    top_predictions: list[PredictionItem]
    confidence_band: str  # "high" | "moderate" | "low"
    status_code: str  # "healthy" | "detected" | "uncertain"
    inference_source: str
    azure_fallback_reason: str | None = None


class DiseaseInferenceService:
    """Calls Azure ML Managed Online Endpoint when configured, else uses local CV fallback."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self._local_classifier = LocalLeafClassifier()

    def _call_azure_ml_endpoint(
        self,
        image_base64: str,
        crop_hint: str | None,
    ) -> list[PredictionItem]:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.azure_ml_api_key}",
        }
        if self.config.azure_ml_deployment_name:
            headers["azureml-model-deployment"] = self.config.azure_ml_deployment_name

        payload = {
            "image_base64": image_base64,
            "crop_hint": crop_hint,
            "top_k": 3,
        }
        response = requests.post(
            self.config.azure_ml_endpoint_url,
            json=payload,
            headers=headers,
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()

        raw_preds = data.get("top_predictions") or []
        parsed: list[PredictionItem] = []
        for item in raw_preds:
            cls_key = item.get("class_key", "")
            if cls_key not in DISEASE_CATALOG:
                continue
            info = DISEASE_CATALOG[cls_key]
            parsed.append(
                PredictionItem(
                    class_key=cls_key,
                    crop_name=info.crop_en,
                    disease_name=info.disease_en,
                    confidence=float(item.get("confidence", 0.0)),
                )
            )
        if not parsed:
            raise ValueError("Azure ML endpoint returned no recognized disease classes.")
        return parsed

    def analyze(
        self,
        image_bytes: bytes,
        crop_hint: str | None = None,
    ) -> AnalysisOutput:
        preprocessed = preprocess_leaf_image(image_bytes)

        fallback_reason: str | None = None
        if self.config.has_azure_ml:
            try:
                predictions = self._call_azure_ml_endpoint(preprocessed.image_base64, crop_hint)
                inference_source = f"Azure ML Managed Endpoint ({self.config.azure_ml_deployment_name})"
            except Exception as exc:
                fallback_reason = str(exc)
                predictions = self._local_classifier.predict(preprocessed, crop_hint=crop_hint, top_k=3)
                inference_source = "Local Vision Engine (Azure ML fallback)"
        else:
            predictions = self._local_classifier.predict(preprocessed, crop_hint=crop_hint, top_k=3)
            inference_source = "Local Vision Engine (Offline Mode)"

        top_pred = predictions[0]
        conf = top_pred.confidence
        info = DISEASE_CATALOG[top_pred.class_key]

        if conf < self.config.confidence_low_threshold:
            confidence_band = "low"
            status_code = "uncertain"
        elif conf < self.config.confidence_high_threshold:
            confidence_band = "moderate"
            status_code = "healthy" if info.is_healthy else "detected"
        else:
            confidence_band = "high"
            status_code = "healthy" if info.is_healthy else "detected"

        return AnalysisOutput(
            preprocessed=preprocessed,
            top_prediction=top_pred,
            top_predictions=predictions,
            confidence_band=confidence_band,
            status_code=status_code,
            inference_source=inference_source,
            azure_fallback_reason=fallback_reason,
        )
