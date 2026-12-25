import shutil
import tempfile
from io import BytesIO
from PIL import Image
from pathlib import Path
from unittest.mock import patch
from django.urls import reverse
from django.test import Client, TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile

from .helpers import create_worker
from ..services.fines import issue_fine
from ..models import DetectionLog, Fine, Worker
from shared.enums import PPEItem

MEDIA_ROOT = tempfile.mkdtemp()


def photo(name="face.png"):
    content = BytesIO()
    Image.new("RGB", (64, 64), "gray").save(content, "PNG")
    return SimpleUploadedFile(name, content.getvalue(), content_type="image/png")


def form_data(**changes):
    return {
        "name": "New Worker",
        "worker_id": "W-9",
        "location": "Block B",
        "image": photo(),
        **changes,
    }


class PageTests(TestCase):

    def test_pages_open(self):
        for name in ("home", "logs_page", "fines_page", "add_worker_page"):
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)


class LogApiTests(TestCase):

    def setUp(self):
        worker = create_worker()
        DetectionLog.objects.bulk_create(
            DetectionLog(worker=worker, helmet="YES", vest="YES", glove="YES" if n % 2 else "NO")
            for n in range(45)
        )

    def test_pagination(self):
        for page, expected in (("1", 1), ("3", 3), ("abc", 1), ("999", 3)):
            with self.subTest(page=page):
                data = self.client.get(reverse("all_logs_api"), {"page": page}).json()
                self.assertEqual((data["page"], data["total_pages"]), (expected, 3))

    def test_status_filter_and_summary(self):
        data = self.client.get(reverse("all_logs_api"), {"status": "violation"}).json()

        self.assertEqual(data["total"], 23)
        self.assertEqual(data["summary"], {"total": 45, "compliant": 22, "violations": 23})

    def test_live_feed_returns_only_newer_logs(self):
        newest = DetectionLog.objects.latest("id")
        url = reverse("detection_log_feed")

        self.assertEqual(self.client.get(url, {"last_id": newest.id}).json(), {"logs": []})
        self.assertEqual(len(self.client.get(url, {"last_id": newest.id - 2}).json()["logs"]), 2)
        self.assertEqual(len(self.client.get(url, {"last_id": "abc"}).json()["logs"]), 30)


class FineApiTests(TestCase):

    def setUp(self):
        self.fine = issue_fine(create_worker(), [PPEItem.VEST])
        self.url = reverse("mark_fine_paid", args=[self.fine.id])

    def test_mark_as_paid(self):
        self.assertTrue(self.client.post(self.url).json()["success"])
        self.assertTrue(Fine.objects.get().is_paid)

    def test_unknown_fine(self):
        url = reverse("mark_fine_paid", args=[self.fine.id + 1])
        self.assertEqual(self.client.post(url).status_code, 404)

    def test_csrf_token_is_required(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(self.url).status_code, 403)

    def test_filters(self):
        url = reverse("all_fines_api")

        self.assertEqual(self.client.get(url, {"violation": "NO_VEST"}).json()["total"], 1)
        self.assertEqual(self.client.get(url, {"status": "paid"}).json()["total"], 0)


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
@patch("apps.yolo.views.workers.encode_photo", return_value=None)
class WorkerApiTests(TestCase):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def test_create_and_delete(self, _):
        data = self.client.post(reverse("create_worker_api"), form_data()).json()
        worker = Worker.objects.get()
        path = Path(worker.image.path)

        self.assertTrue(data["success"])
        self.assertFalse(data["face_found"])
        self.assertTrue(path.exists())

        response = self.client.delete(reverse("delete_worker_api", args=[worker.id]))

        self.assertTrue(response.json()["success"])
        self.assertFalse(path.exists())
        self.assertFalse(Worker.objects.exists())

    def test_invalid_input(self, _):
        create_worker(worker_id="W-1")
        cases = (
            ("All fields required", form_data(name="")),
            ("Worker ID exists", form_data(worker_id="W-1")),
            (None, form_data(image=SimpleUploadedFile("face.png", b"not an image"))),
        )

        for message, data in cases:
            with self.subTest(message=message):
                response = self.client.post(reverse("create_worker_api"), data)

                self.assertEqual(response.status_code, 400)
                self.assertIn(message or "image", response.json()["error"])

    def test_unknown_worker(self, _):
        response = self.client.delete(reverse("delete_worker_api", args=[1]))
        self.assertEqual(response.status_code, 404)


class StreamTests(TestCase):

    @patch("apps.yolo.services.camera.cv2.VideoCapture")
    def test_missing_camera(self, capture):
        capture.return_value.isOpened.return_value = False
        response = self.client.get(reverse("laptop_feed"))

        self.assertEqual(response.status_code, 503)
        self.assertIn("not connected", response.json()["error"])

    @override_settings(ESP32_URL="")
    def test_esp32_without_an_address(self):
        response = self.client.get(reverse("esp32_feed"))

        self.assertEqual(response.status_code, 503)
        self.assertIn("ESP32_URL", response.json()["error"])
