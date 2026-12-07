import unittest

import numpy as np

from settings import BUFFER_SIZE, GUITAR_STRINGS, SAMPLE_RATE
from tuner_math import detect_guitar_pitch, frequency_to_pitch, midi_to_frequency


class TunerMathTests(unittest.TestCase):
    def test_a4_equal_temperament(self):
        self.assertAlmostEqual(midi_to_frequency(69), 440.0, places=5)

    def test_frequency_to_pitch(self):
        result = frequency_to_pitch(440.0)
        self.assertEqual(result.note, "A4")
        self.assertAlmostEqual(result.cents, 0.0, places=5)

    def test_silence_is_ignored(self):
        self.assertIsNone(detect_guitar_pitch(np.zeros(BUFFER_SIZE), SAMPLE_RATE))

    def test_detects_low_e(self):
        frequency = GUITAR_STRINGS["Low E"][1]
        time = np.arange(BUFFER_SIZE) / SAMPLE_RATE
        samples = np.sin(2 * np.pi * frequency * time)
        result = detect_guitar_pitch(samples, SAMPLE_RATE, "Low E")
        self.assertEqual(result.string_name, "Low E")
        self.assertLess(abs(result.cents), 10)

