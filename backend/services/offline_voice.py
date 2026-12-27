"""Optional offline speech renderer for the synthetic JAN-PATH demonstration."""
import os
import subprocess
import tempfile
from pathlib import Path
from threading import BoundedSemaphore

LANGUAGES = {"tamil": "ta", "english": "en", "hindi": "hi"}
_SLOT = BoundedSemaphore(1)


def available():
    path = os.getenv("JANPATH_OFFLINE_TTS_EXECUTABLE", "")
    return bool(path and Path(path).is_file())


def render_wav(language, text):
    if language not in LANGUAGES or not isinstance(text, str) or not 0 < len(text) <= 600:
        raise ValueError("Invalid advisory")
    if not available():
        raise RuntimeError("Offline voice not configured")
    if not _SLOT.acquire(blocking=False):
        raise RuntimeError("Offline voice busy")
    try:
        exe = Path(os.environ["JANPATH_OFFLINE_TTS_EXECUTABLE"]).resolve()
        env = dict(os.environ)
        data = exe.parent / "espeak-ng-data"
        if data.is_dir():
            env["ESPEAK_DATA_PATH"] = str(data)
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "advisory.wav"
            subprocess.run([str(exe), "-v", LANGUAGES[language], "-b", "1", "-w", str(output), "--stdin"],
                           input=text.encode("utf-8"), env=env, timeout=8, check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            data = output.read_bytes()
            if len(data) <= 44 or not data.startswith(b"RIFF") or data[8:12] != b"WAVE":
                raise RuntimeError("Invalid offline audio")
            return data
    finally:
        _SLOT.release()
