"""Azure Machine Learning Managed Online Endpoint Scoring Script."""

from __future__ import annotations

import base64
import io
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image

SUPPORTED_CLASSES = [
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Bacterial_spot",
    "Tomato___Leaf_mold",
    "Tomato___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Corn___Common_rust",
    "Corn___Northern_Leaf_Blight",
    "Corn___Cercospora_leaf_spot",
    "Corn___healthy",
]

CROP_PREFIX = {
    "Tomato": "Tomato___",
    "Potato": "Potato___",
    "Corn (Maize)": "Corn___",
}

model = None
class_names = SUPPORTED_CLASSES


def init() -> None:
    """Load the exported TensorFlow SavedModel from AZUREML_MODEL_DIR."""
    global model, class_names
    import tensorflow as tf  # type: ignore

    model_root = Path(os.getenv("AZUREML_MODEL_DIR", "."))
    saved_model_path = model_root / "saved_model"
    if not saved_model_path.exists():
        saved_model_path = model_root

    model = tf.saved_model.load(str(saved_model_path))
    class_file = model_root / "class_names.json"
    if class_file.exists():
        class_names = json.loads(class_file.read_text(encoding="utf-8"))


def run(raw_data: str) -> dict:
    """Handle JSON inference request containing base64-encoded leaf image."""
    payload = json.loads(raw_data)
    img_bytes = base64.b64decode(payload["image_base64"])
    crop_hint = payload.get("crop_hint")
    top_k = int(payload.get("top_k", 3))

    with Image.open(io.BytesIO(img_bytes)) as img:
        rgb = img.convert("RGB").resize((224, 224), Image.Resampling.LANCZOS)
    arr = np.expand_dims(np.asarray(rgb, dtype=np.float32), axis=0)

    infer_fn = model.signatures["serving_default"]
    outputs = infer_fn(leaf_image=arr)
    probs = list(outputs.values())[0].numpy()[0]

    indices = list(range(len(class_names)))
    if crop_hint in CROP_PREFIX:
        prefix = CROP_PREFIX[crop_hint]
        filtered = [i for i in indices if class_names[i].startswith(prefix)]
        if filtered:
            indices = filtered

    ranked = sorted(indices, key=lambda idx: float(probs[idx]), reverse=True)[:top_k]
    total_filtered = sum(float(probs[i]) for i in indices) or 1.0

    top_predictions = [
        {
            "class_key": class_names[idx],
            "confidence": round(float(probs[idx]) / total_filtered, 4),
        }
        for idx in ranked
    ]
    return {"top_predictions": top_predictions}
