import array
import io
import unittest
from unittest.mock import patch

from backend import main
from backend.services import offline_voice
from backend.services.tamil_advisory import reviewed_clips, clip_for_text, tamil_advisory

class TamilNeuralAdvisoryTests(unittest.TestCase):
    def test_every_reviewed_advisory_has_a_real_wav(self):
        for key,text in reviewed_clips().items():
            with self.subTest(key=key):
                path=clip_for_text(text)
                self.assertTrue(path.is_file())
                with patch.object(offline_voice,"available",return_value=True), patch.object(offline_voice.subprocess,"run",side_effect=AssertionError("Tamil neural asset should not invoke eSpeak")):
                    out=offline_voice.render_wav("tamil",text)
                self.assertEqual(out,path.read_bytes())
                import wave
                with wave.open(io.BytesIO(out)) as wav:
                    self.assertEqual(wav.getnchannels(),1)
                    frames=wav.getnframes()
                    self.assertGreater(frames/wav.getframerate(),1)
                    self.assertLessEqual(frames/wav.getframerate(),25)
                    self.assertGreater(max(map(abs,array.array("h",wav.readframes(frames)))),100)
    def test_lane_and_urgency_preserved_but_eta_visible_separately(self):
        for lane in ("L1","L2","L3","L4",None):
            for urgency in ("NORMAL","HIGH"):
                result=main.generate_advisory(lane,93,urgency)
                self.assertEqual(result["tamil"], tamil_advisory(lane,urgency))
                self.assertIsNotNone(clip_for_text(result["tamil"]))
                if lane is not None:
                    self.assertIn("93",result["english"])
                    self.assertIn("93",result["hindi"])
        self.assertIn("வலது",tamil_advisory("L3","HIGH"))
        self.assertNotEqual(tamil_advisory("L1","HIGH"),tamil_advisory("L1","NORMAL"))
    def test_unreviewed_text_cannot_select_a_clip(self):
        self.assertIsNone(clip_for_text("../../secret"))
