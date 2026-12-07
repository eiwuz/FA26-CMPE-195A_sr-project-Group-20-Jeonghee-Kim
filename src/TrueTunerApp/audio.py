"""Audio input and simulated guitar signal."""

from __future__ import annotations

import queue

import numpy as np

from settings import BUFFER_SIZE, SAMPLE_RATE

try:
    import sounddevice as sd
except ImportError:
    sd = None


class AudioSource:
    def __init__(self):
        self.stream = None
        self.audio_queue: queue.Queue[np.ndarray] = queue.Queue(maxsize=3)
        self.simulation_phase = 0.0

    @property
    def microphone_available(self) -> bool:
        return sd is not None

    def start_microphone(self):
        if sd is None:
            raise RuntimeError("sounddevice is not installed")
        self.stream = sd.InputStream(
            samplerate=SAMPLE_RATE, channels=1, blocksize=BUFFER_SIZE, callback=self._callback
        )
        self.stream.start()

    def stop_microphone(self):
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None

    def _callback(self, indata, _frames, _time, _status):
        try:
            self.audio_queue.put_nowait(indata[:, 0].copy())
        except queue.Full:
            pass

    def microphone_samples(self) -> np.ndarray | None:
        try:
            return self.audio_queue.get_nowait()
        except queue.Empty:
            return None

    def simulated_samples(self) -> np.ndarray:
        """Return a synthetic low-E guitar signal for GUI development."""
        frequency = 82.41
        t = (np.arange(BUFFER_SIZE) + self.simulation_phase) / SAMPLE_RATE
        samples = 0.7 * np.sin(2 * np.pi * frequency * t)
        samples += 0.18 * np.sin(2 * np.pi * frequency * 2 * t)
        samples += 0.08 * np.sin(2 * np.pi * frequency * 3 * t)
        self.simulation_phase += BUFFER_SIZE
        return samples

