import unittest

from gui import TunerApp
from tuner_math import PitchResult


class GuiLogicTests(unittest.TestCase):
    def test_status_messages(self):
        in_tune = PitchResult(82.41, "E2", 82.41, 2, 1.0, "Low E")
        flat = PitchResult(80, "E2", 82.41, -40, 1.0, "Low E")
        sharp = PitchResult(85, "E2", 82.41, 40, 1.0, "Low E")
        noisy = PitchResult(82.41, "E2", 82.41, 2, 0.1, "Low E")
        self.assertEqual(TunerApp.pitch_status(in_tune), "✓ IN TUNE")
        self.assertEqual(TunerApp.pitch_status(flat), "FLAT — tighten")
        self.assertEqual(TunerApp.pitch_status(sharp), "SHARP — loosen")
        self.assertEqual(TunerApp.pitch_status(noisy), "Listening — low confidence")

