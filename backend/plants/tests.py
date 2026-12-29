from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import TestCase, override_settings
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from .models import MedicinalPlant


def valid_png():
    buffer = BytesIO()
    Image.new("RGB", (8, 8), color=(70, 120, 80)).save(buffer, format="PNG")
    return buffer.getvalue()


class IdentifyPlantApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_status_reports_untrained_model(self):
        with TemporaryDirectory() as directory:
            model_path = Path(directory) / "missing.keras"
            labels_path = Path(directory) / "missing.labels.json"
            with override_settings(MODEL_PATH=model_path, CLASS_LABELS_PATH=labels_path):
                response = self.client.get("/api/identify/")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["available"])
        self.assertEqual(response.data["code"], "model_not_trained")

    def test_rejects_non_image_upload(self):
        image_file = SimpleUploadedFile("not-an-image.png", b"not an image", content_type="image/png")
        response = self.client.post("/api/identify/", {"image": image_file}, format="multipart")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["code"], "invalid_image")

    def test_valid_image_reports_untrained_model_without_prediction(self):
        image_file = SimpleUploadedFile("leaf.png", valid_png(), content_type="image/png")
        with TemporaryDirectory() as directory:
            model_path = Path(directory) / "missing.keras"
            labels_path = Path(directory) / "missing.labels.json"
            with override_settings(MODEL_PATH=model_path, CLASS_LABELS_PATH=labels_path):
                response = self.client.post("/api/identify/", {"image": image_file}, format="multipart")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data["code"], "model_not_trained")

    @patch("plants.views.is_model_ready", return_value=True)
    @patch("plants.views.predict_image", return_value=("Tulsi", 0.4))
    def test_low_confidence_does_not_return_plant_information(self, _predict_image, _is_model_ready):
        MedicinalPlant.objects.update_or_create(class_label="Tulsi", defaults={"name": "Tulsi plant"})
        image_file = SimpleUploadedFile("leaf.png", valid_png(), content_type="image/png")

        response = self.client.post("/api/identify/", {"image": image_file}, format="multipart")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "low_confidence")
        self.assertIsNone(response.data["plant"])

    @patch("plants.views.is_model_ready", return_value=True)
    @patch("plants.views.predict_image", return_value=("Tulsi", 0.9))
    def test_confident_prediction_returns_matching_database_record(self, _predict_image, _is_model_ready):
        MedicinalPlant.objects.update_or_create(
            class_label="Tulsi",
            defaults={
                "name": "Holy basil",
                "scientific_name": "Ocimum tenuiflorum",
                "common_names": ["Tulsi", "Holy basil"],
                "medicinal_uses": "Curated record.",
            },
        )
        image_file = SimpleUploadedFile("leaf.png", valid_png(), content_type="image/png")

        response = self.client.post("/api/identify/", {"image": image_file}, format="multipart")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "identified")
        self.assertEqual(response.data["plant"]["name"], "Holy basil")
        self.assertEqual(response.data["plant"]["scientific_name"], "Ocimum tenuiflorum")

    @patch("plants.views.is_model_ready", return_value=True)
    @patch("plants.views.predict_image", return_value=("UncataloguedPlant", 0.9))
    def test_confident_prediction_without_database_record_returns_no_plant_details(self, _predict_image, _is_model_ready):
        image_file = SimpleUploadedFile("leaf.png", valid_png(), content_type="image/png")

        response = self.client.post("/api/identify/", {"image": image_file}, format="multipart")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "information_unavailable")
        self.assertIsNone(response.data["plant"])
