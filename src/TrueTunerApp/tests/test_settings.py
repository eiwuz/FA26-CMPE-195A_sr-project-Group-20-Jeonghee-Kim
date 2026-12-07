import unittest

from settings import BUFFER_SIZE, GUITAR_STRINGS, SAMPLE_RATE


class SettingsTests(unittest.TestCase):
    def test_audio_settings(self):
        self.assertEqual(SAMPLE_RATE, 44_100)
        self.assertEqual(BUFFER_SIZE, 16_384)

    def test_standard_guitar_has_six_strings(self):
        self.assertEqual(len(GUITAR_STRINGS), 6)
        self.assertEqual(GUITAR_STRINGS["Low E"], ("E2", 82.41))
        self.assertEqual(GUITAR_STRINGS["High E"], ("E4", 329.63))

