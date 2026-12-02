"""Seeds initial realistic field records when the database is empty so history & charts work immediately."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from config import SAMPLES_DIR
from ml.sample_generator import ensure_sample_images
from services.database_service import AdvisoryDatabaseService
from services.inference_service import DiseaseInferenceService
from services.storage_service import LeafStorageService


def seed_initial_demo_data(
    db: AdvisoryDatabaseService,
    storage: LeafStorageService,
    inference: DiseaseInferenceService,
) -> int:
    """Populate baseline field scan records if analysis_history is currently empty."""
    ensure_sample_images(SAMPLES_DIR)
    if db.count_records() > 0:
        return 0

    now = datetime.now(timezone.utc)
    demo_entries = [
        {
            "farmer_id": "FRM-101",
            "farmer_name": "Ramesh Gowda",
            "village": "Mandya",
            "sample": "tomato_healthy.png",
            "crop_hint": "Tomato",
            "days_ago": 9,
            "notes": "Baseline healthy leaf scan after transplanting.",
        },
        {
            "farmer_id": "FRM-101",
            "farmer_name": "Ramesh Gowda",
            "village": "Mandya",
            "sample": "tomato_early_blight.png",
            "crop_hint": "Tomato",
            "days_ago": 2,
            "notes": "Brown target-ring spots observed on lower leaves after humid weather.",
        },
        {
            "farmer_id": "FRM-102",
            "farmer_name": "Lakshmi Devi",
            "village": "Kolar",
            "sample": "potato_late_blight.png",
            "crop_hint": "Potato",
            "days_ago": 4,
            "notes": "Dark water-soaked lesions along margins during cool misty morning.",
        },
        {
            "farmer_id": "FRM-103",
            "farmer_name": "Basavaraj Patil",
            "village": "Haveri",
            "sample": "corn_common_rust.png",
            "crop_hint": "Corn (Maize)",
            "days_ago": 3,
            "notes": "Rust-colored pustules spotted along mid-canopy maize leaves.",
        },
        {
            "farmer_id": "FRM-103",
            "farmer_name": "Basavaraj Patil",
            "village": "Haveri",
            "sample": "corn_healthy.png",
            "crop_hint": "Corn (Maize)",
            "days_ago": 1,
            "notes": "Upper leaves in adjacent hybrid plot look healthy.",
        },
    ]

    inserted_ids: list[int] = []
    for entry in demo_entries:
        sample_path = Path(SAMPLES_DIR) / entry["sample"]
        if not sample_path.exists():
            continue
        img_bytes = sample_path.read_bytes()
        result = inference.analyze(img_bytes, crop_hint=entry["crop_hint"])
        stored = storage.save_image(img_bytes, farmer_id=entry["farmer_id"], crop_hint=entry["crop_hint"], extension="png")
        created_at = (now - timedelta(days=entry["days_ago"])).isoformat()
        rec_id = db.save_analysis_record(
            farmer_id=entry["farmer_id"],
            farmer_name=entry["farmer_name"],
            crop_name=result.top_prediction.crop_name,
            disease_key=result.top_prediction.class_key,
            disease_name=result.top_prediction.disease_name,
            confidence=result.top_prediction.confidence,
            status=result.status_code,
            inference_source=result.inference_source,
            blob_name=stored.blob_name,
            local_image_path=stored.local_path,
            cloud_image_url=stored.cloud_url,
            top_predictions=[
                {
                    "class_key": p.class_key,
                    "crop_name": p.crop_name,
                    "disease_name": p.disease_name,
                    "confidence": p.confidence,
                }
                for p in result.top_predictions
            ],
            quality_notes="Demo field baseline image",
            farmer_notes=entry["notes"],
            is_demo=True,
            created_at=created_at,
        )
        inserted_ids.append(rec_id)

    if len(inserted_ids) >= 3:
        c1 = db.create_expert_consultation(
            analysis_id=inserted_ids[1],
            farmer_id="FRM-101",
            farmer_name="Ramesh Gowda",
            village="Mandya",
            crop_name="Tomato",
            predicted_disease="Early blight",
            confidence=0.88,
            farmer_question="Should I prune lower spotted leaves before irrigation?",
            urgency="High",
        )
        db.update_expert_consultation(
            c1,
            review_status="Reviewed",
            expert_notes="Confirmed target-ring early blight pattern. Remove heavily spotted lower leaves, switch to morning drip irrigation, and avoid overhead spraying.",
        )
        db.create_expert_consultation(
            analysis_id=inserted_ids[2],
            farmer_id="FRM-102",
            farmer_name="Lakshmi Devi",
            village="Kolar",
            crop_name="Potato",
            predicted_disease="Late blight",
            confidence=0.86,
            farmer_question="Fog persisted for 3 mornings; spots are spreading near edges. Need KVK verification.",
            urgency="Urgent",
        )

    return len(inserted_ids)
