"""Start the local dashboard with verified prerecorded-video inference."""
import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
parser = argparse.ArgumentParser()
parser.add_argument("--simulated", action="store_true", help="Use clearly labeled fixed fallback counts")
parser.add_argument("--port", default=8000, type=int)
parser.add_argument("--public-samples", action="store_true", help="Use the openly licensed repository video excerpts")
args = parser.parse_args()
if args.simulated and args.public_samples:
    parser.error("Choose either --simulated or --public-samples")
if not args.simulated:
    needed = [f"{junction}_lane{lane}.mp4" for junction in ("j2", "j3") for lane in (1, 2, 3)]
    original = ROOT / "yolo-test"
    public = ROOT / "public-samples"
    if args.public_samples or (not os.getenv("JANPATH_VIDEO_DIR") and not all((original / n).is_file() for n in needed)):
        os.environ["JANPATH_VIDEO_DIR"] = str(public)
        print("Using licensed public sample-video pack", flush=True)
    else:
        print("Using local sample-video folder", flush=True)
os.environ["JANPATH_YOLO_ENABLED"] = "false" if args.simulated else "true"
os.environ["JANPATH_TTS_ENABLED"] = "false"
if not args.simulated:
    import torch
    import cv2
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    cv2.setNumThreads(1)
    from backend.services.yolo_service import run_yolo_nth_frame
    print("Preparing actual YOLO sample counts before dashboard starts", flush=True)
    for junction in ("j2", "j3"):
        for lane in (1, 2, 3):
            name = f"{junction}_lane{lane}.mp4"
            count = run_yolo_nth_frame(name)
            if count is None:
                raise SystemExit(f"YOLO sample {name} unavailable. Use --simulated for labeled fallback.")
            print(f"{name}: {count}", flush=True)
import uvicorn
uvicorn.run("backend.demo:app", host="127.0.0.1", port=args.port)
