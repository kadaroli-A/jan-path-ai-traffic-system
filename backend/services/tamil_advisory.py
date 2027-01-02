"""Fixed, reviewed Tamil sentences for the prerecorded simulation voice.

The dashboard retains the exact modelled ETA. Whole-sentence neural clips avoid
mispronouncing variable numerals and joining disjoint words during playback.
English and Hindi retain their original dynamic ETA narration.
"""
from pathlib import Path

ASSET_DIR = Path(__file__).resolve().parents[1] / "assets" / "tamil_advisories"
LANES = {
    "L1": "இடது பாதையில் செல்லும் வாகன ஓட்டுநர்களே",
    "L2": "நடுப்பாதையில் செல்லும் வாகன ஓட்டுநர்களே",
    "L3": "வலது பாதையில் செல்லும் வாகன ஓட்டுநர்களே",
    "L4": "திரும்பும் பாதையில் செல்லும் வாகன ஓட்டுநர்களே",
}

def tamil_advisory(lane, urgency):
    if lane is None:
        return "ஆம்புலன்ஸுக்குப் பொருத்தமான பாதையை உறுதிப்படுத்த முடியவில்லை. பாதுகாப்பாக இருங்கள்."
    target = LANES.get(lane, "வாகன ஓட்டுநர்களே")
    prefix = "அவசர அறிவிப்பு!" if urgency == "HIGH" else "கவனம்!"
    return (f"{prefix} ஆம்புலன்ஸ் இந்தச் சந்திப்பை நோக்கி வருகிறது. "
            f"{target}, பாதுகாப்பாக ஓரமாக நகர்ந்து, ஆம்புலன்ஸுக்கு வழி விடுங்கள்.")

def reviewed_clips():
    clips = {"unknown": tamil_advisory(None, "NORMAL")}
    for lane in (*LANES, "other"):
        for urgency in ("NORMAL", "HIGH"):
            clips[f"{lane.lower()}-{urgency.lower()}"] = tamil_advisory(lane, urgency)
    return clips

def clip_for_text(text):
    """Use exact reviewed text only; never select a clip from user-controlled paths."""
    for key, expected in reviewed_clips().items():
        if text == expected:
            return ASSET_DIR / f"{key}.wav"
    return None
