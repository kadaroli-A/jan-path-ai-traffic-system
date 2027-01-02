"""Reproduce reviewed offline Tamil speech assets with pinned Piper model.
Requires piper-tts 1.5+; no model is distributed in the repository.
"""
import argparse
import hashlib
from pathlib import Path
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.services.tamil_advisory import ASSET_DIR, reviewed_clips

MODEL_SHA = "1a2c7e0e2aa79dc5992dd4c09a49e780d6604faa71b9e2219d0ea863c760f523"
CONFIG_SHA = "f6eea46edf7d9b055b4630baa0f6b1ad86c09d858a981815780c61f906404846"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--speaker", type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    if sha(args.model) != MODEL_SHA or sha(args.config) != CONFIG_SHA:
        raise ValueError("Pinned model/config checksum mismatch")
    from piper import PiperVoice, SynthesisConfig
    voice = PiperVoice.load(args.model, config_path=args.config)
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    for key, sentence in reviewed_clips().items():
        target = ASSET_DIR / (key + ".wav")
        with wave.open(str(target), "wb") as w:
            voice.synthesize_wav(sentence, w, syn_config=SynthesisConfig(
                speaker_id=args.speaker, length_scale=1.05, sentence_silence=.18, volume=.82))
        print(key, target.stat().st_size)
if __name__ == "__main__":
    main()
