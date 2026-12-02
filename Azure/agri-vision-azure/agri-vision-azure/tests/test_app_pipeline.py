"""End-to-end tests for image preprocessing, local classification, DB persistence, and bilingual reports."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from config import AppConfig
from knowledge.disease_catalog import ALL_CLASS_KEYS, DISEASE_CATALOG
from knowledge.translations import t
from ml.sample_generator import SAMPLE_SPECS, ensure_sample_images
from services.database_service import AdvisoryDatabaseService
from services.demo_seed import seed_initial_demo_data
from services.inference_service import DiseaseInferenceService
from services.storage_service import LeafStorageService
from utils.report_builder import build_text_advisory_report


class AgriVisionPipelineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmpdir.name)
        self.config = AppConfig(app_mode="local")
        self.db = AdvisoryDatabaseService(self.config, db_path=self.tmp_path / "test.db")
        self.storage = LeafStorageService(self.config)
        self.inference = DiseaseInferenceService(self.config)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_catalog_covers_all_12_classes_bilingually(self) -> None:
        self.assertEqual(len(ALL_CLASS_KEYS), 12)
        for key in ALL_CLASS_KEYS:
            info = DISEASE_CATALOG[key]
            self.assertTrue(info.symptoms_en and info.symptoms_kn)
            self.assertTrue(info.prevention_en and info.prevention_kn)
            self.assertTrue(info.sanitation_en and info.sanitation_kn)
        self.assertNotEqual(t("kn", "app_title"), t("en", "app_title"))

    def test_sample_generation_and_inference_accuracy(self) -> None:
        samples_dir = self.tmp_path / "samples"
        ensure_sample_images(samples_dir)
        self.assertEqual(len(list(samples_dir.glob("*.png"))), len(SAMPLE_SPECS))

        # Check healthy tomato and corn rust samples with crop hint
        tomato_healthy = (samples_dir / "tomato_healthy.png").read_bytes()
        res_th = self.inference.analyze(tomato_healthy, crop_hint="Tomato")
        self.assertEqual(res_th.top_prediction.class_key, "Tomato___healthy")
        self.assertEqual(res_th.status_code, "healthy")
        self.assertEqual(res_th.preprocessed.normalized_tensor.shape, (1, 224, 224, 3))

        corn_rust = (samples_dir / "corn_common_rust.png").read_bytes()
        res_cr = self.inference.analyze(corn_rust, crop_hint="Corn (Maize)")
        self.assertEqual(res_cr.top_prediction.class_key, "Corn___Common_rust")
        self.assertEqual(res_cr.status_code, "detected")

    def test_database_storage_and_expert_workflow(self) -> None:
        count = seed_initial_demo_data(self.db, self.storage, self.inference)
        self.assertGreaterEqual(count, 5)
        hist = self.db.get_history()
        self.assertEqual(len(hist), count)

        tickets = self.db.get_expert_consultations()
        self.assertGreaterEqual(len(tickets), 2)

        report = build_text_advisory_report(
            farmer_id="FRM-101",
            farmer_name="Ramesh Gowda",
            village="Mandya",
            class_key="Tomato___Early_blight",
            confidence=0.91,
            status_code="detected",
            inference_source="Local Vision Engine (Offline Mode)",
        )
        self.assertIn("Early blight", report)
        self.assertIn("ಆರಂಭಿಕ ಅಂಗಮಾರಿ", report)


if __name__ == "__main__":
    unittest.main()
