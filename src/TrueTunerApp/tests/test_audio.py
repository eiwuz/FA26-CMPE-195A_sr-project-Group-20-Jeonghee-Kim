import unittest

import numpy as np

from audio import AudioSource
from settings import BUFFER_SIZE


class AudioTests(unittest.TestCase):
    def test_simulator_returns_audio_buffer(self):
        source = AudioSource()
        samples = source.simulated_samples()
        self.assertEqual(len(samples), BUFFER_SIZE)
        self.assertGreater(float(np.max(np.abs(samples))), 0.1)

    def test_empty_microphone_queue_returns_none(self):
        self.assertIsNone(AudioSource().microphone_samples())

