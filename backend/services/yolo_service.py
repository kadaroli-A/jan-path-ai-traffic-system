"""Vehicle counts from local, prerecorded samples (not a live camera feed)."""
from pathlib import Path
from threading import RLock
import os

VEHICLE_CLASSES = {"car", "bus", "truck", "motorcycle"}
ROOT = Path(__file__).resolve().parents[2]
LOCK = RLock()
YOLO_COUNT_CACHE = {}
_model = None


def _sample_dir():
    return Path(os.getenv("JANPATH_VIDEO_DIR", str(ROOT / "yolo-test"))).resolve()


def _load_model():
    global _model
    if _model is None:
        from ultralytics import YOLO
        checkpoint = Path(os.getenv("JANPATH_YOLO_MODEL", str(ROOT / "yolo-test" / "yolov8n.pt")))
        if not checkpoint.is_file():
            raise FileNotFoundError("Local YOLO model missing; no automatic download")
        _model = YOLO(str(checkpoint))
    return _model


def run_yolo_nth_frame(video_path, n=10):
    """Count vehicle detections in sampled frames among the first ten frames.

    Fixed sample files are cached by file identity and sampling interval so
    repeated dashboard polling does not rerun inference on unchanged footage.
    Missing/undecodable footage remains unknown, never zero.
    """
    if not isinstance(n, int) or isinstance(n, bool) or n < 1 or n > 10:
        return None
    base = _sample_dir()
    path = (base / video_path).resolve()
    if path.parent != base or not path.is_file():
        return None
    with LOCK:
        try:
            stat = path.stat()
        except OSError:
            return None
        key = (str(path), n)
        stamp = (stat.st_mtime_ns, stat.st_size)
        cached = YOLO_COUNT_CACHE.get(key)
        if cached is not None and cached[0] == stamp:
            return cached[1]
        import cv2
        model = _load_model()
        cap = cv2.VideoCapture(str(path))
        counts = []
        try:
            if not cap.isOpened():
                return None
            for frame_number in range(1, 11):
                ret, frame = cap.read()
                if not ret or frame is None:
                    break
                if frame_number % n:
                    continue
                results = model(cv2.resize(frame, (640, 360)), verbose=False, device="cpu")
                counts.append(sum(model.names[int(box.cls[0])] in VEHICLE_CLASSES
                                  for result in results for box in result.boxes))
        finally:
            cap.release()
        if not counts:
            return None
        count = round(sum(counts) / len(counts))
        try:
            after = path.stat()
        except OSError:
            return None
        if (after.st_mtime_ns, after.st_size) != stamp:
            return None
        YOLO_COUNT_CACHE[key] = (stamp, count)
        return count
