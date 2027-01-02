import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from backend.services import yolo_service as service


class SampleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "sample.mp4"
        self.path.write_bytes(b"sample")
        service.YOLO_COUNT_CACHE.clear()
        self.env = patch.dict(os.environ, {"JANPATH_VIDEO_DIR": self.temp.name})
        self.env.start(); self.addCleanup(self.env.stop)
        self.cap = MagicMock()
        self.cap.isOpened.return_value = True
        self.cap.read.return_value = (True, object())
        self.cv = SimpleNamespace(VideoCapture=MagicMock(return_value=self.cap), resize=lambda frame, size: frame)
        self.model = MagicMock()
        self.model.names = {0: "car", 1: "person", 2: "truck"}
        self.model.return_value = [SimpleNamespace(boxes=[SimpleNamespace(cls=[i]) for i in [0, 1, 2]])]
        self.cv_patch = patch.dict(sys.modules, {"cv2": self.cv})
        self.cv_patch.start(); self.addCleanup(self.cv_patch.stop)
        self.load = patch.object(service, "_load_model", return_value=self.model)
        self.load.start(); self.addCleanup(self.load.stop)

    def test_actual_count_not_people_and_cached(self):
        self.assertEqual(service.run_yolo_nth_frame("sample.mp4"), 2)
        self.assertEqual(service.run_yolo_nth_frame("sample.mp4"), 2)
        self.model.assert_called_once()
        self.cap.release.assert_called_once()

    def test_replaced_video_invalidates_cache(self):
        self.assertEqual(service.run_yolo_nth_frame("sample.mp4"), 2)
        self.path.write_bytes(b"new footage, different length")
        self.model.return_value = [SimpleNamespace(boxes=[])]
        self.assertEqual(service.run_yolo_nth_frame("sample.mp4"), 0)
        self.assertEqual(self.model.call_count, 2)

    def test_unavailable_not_zero(self):
        self.assertIsNone(service.run_yolo_nth_frame("missing.mp4"))
        self.assertIsNone(service.run_yolo_nth_frame("../sample.mp4"))
        self.cap.isOpened.return_value = False
        self.assertIsNone(service.run_yolo_nth_frame("sample.mp4"))
        self.model.assert_not_called()
        self.cap.release.assert_called_once()

    def test_short_sample_not_zero(self):
        self.cap.read.return_value = (False, None)
        self.assertIsNone(service.run_yolo_nth_frame("sample.mp4"))
        self.model.assert_not_called()
        self.cap.release.assert_called_once()
