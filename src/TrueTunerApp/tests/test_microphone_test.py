import tempfile
import unittest
from pathlib import Path

import numpy as np

from microphone_test import analyze_recording, save_results
from settings import BUFFER_SIZE, GUITAR_STRINGS, SAMPLE_RATE


class MicrophoneTestScriptTests(unittest.TestCase):
    def test_recording_analysis_creates_measurement_rows(self):
        frequency = GUITAR_STRINGS["Low E"][1]
        time = np.arange(BUFFER_SIZE) / SAMPLE_RATE
        samples = np.sin(2 * np.pi * frequency * time)
        rows = analyze_recording(samples)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["string"], "Low E")

    def test_results_can_be_saved_as_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.csv"
            save_results([{"note": "E2", "confidence": 1.0}], str(path))
            self.assertTrue(path.exists())
            self.assertIn("note,confidence", path.read_text())

