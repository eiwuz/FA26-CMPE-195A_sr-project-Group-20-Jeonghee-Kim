import unittest

from servo import ServoController
from tuner_math import PitchResult


class ServoTests(unittest.TestCase):
    def setUp(self):
        self.controller = ServoController(dry_run=True)

    def test_in_tune_stays_stopped(self):
        result = PitchResult(82.41, "E2", 82.41, 2, string_name="Low E")
        self.assertEqual(self.controller.command_for_pitch(result), "STOP")

    def test_flat_tightens(self):
        result = PitchResult(80, "E2", 82.41, -40, string_name="Low E")
        self.assertEqual(self.controller.command_for_pitch(result), "TIGHTEN,Low E")

    def test_sharp_loosens(self):
        result = PitchResult(85, "E2", 82.41, 40, string_name="Low E")
        self.assertEqual(self.controller.command_for_pitch(result), "LOOSEN,Low E")

