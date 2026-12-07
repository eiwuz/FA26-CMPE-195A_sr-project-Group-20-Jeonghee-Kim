"""Equal-temperament calculations and FFT pitch estimation."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from settings import A4_HZ, GUITAR_STRINGS


@dataclass
class PitchResult:
    frequency: float
    note: str
    target_frequency: float
    cents: float
    confidence: float = 1.0
    string_name: str | None = None


def midi_to_frequency(midi: int) -> float:
    return A4_HZ * 2 ** ((midi - 69) / 12)


def frequency_to_pitch(frequency: float) -> PitchResult | None:
    if frequency <= 0 or not np.isfinite(frequency):
        return None
    midi = int(round(69 + 12 * math.log2(frequency / A4_HZ)))
    midi = max(0, min(127, midi))
    target = midi_to_frequency(midi)
    cents = 1200 * math.log2(frequency / target)
    names = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
    note = f"{names[midi % 12]}{midi // 12 - 1}"
    return PitchResult(frequency, note, target, cents)


def estimate_frequency(samples: np.ndarray, sample_rate: int) -> float:
    """Estimate the strongest guitar-range frequency using a windowed FFT."""
    samples = np.asarray(samples, dtype=float)
    samples = samples - np.mean(samples)
    if len(samples) < 32 or np.max(np.abs(samples)) < 1e-5:
        return 0.0

    windowed = samples * np.hanning(len(samples))
    spectrum = np.abs(np.fft.rfft(windowed))
    frequencies = np.fft.rfftfreq(len(windowed), 1 / sample_rate)
    spectrum[:3] = 0
    spectrum[frequencies < 60] = 0
    spectrum[frequencies > 1_200] = 0
    peak = int(np.argmax(spectrum))
    if peak <= 0 or peak >= len(spectrum) - 1:
        return float(frequencies[peak])

    left, center, right = spectrum[peak - 1 : peak + 2]
    denominator = left - 2 * center + right
    correction = 0.5 * (left - right) / denominator if denominator else 0
    refined_peak = peak + float(np.clip(correction, -1, 1))
    return float(refined_peak * sample_rate / len(samples))


def _spectrum(samples: np.ndarray, sample_rate: int):
    """Return the one-sided FFT magnitude and its frequency values."""
    samples = np.asarray(samples, dtype=float)
    samples = samples - np.mean(samples)
    windowed = samples * np.hanning(len(samples))
    magnitude = np.abs(np.fft.rfft(windowed))
    frequencies = np.fft.rfftfreq(len(samples), 1 / sample_rate)
    return magnitude, frequencies


def _magnitude_near(magnitude, frequencies, target: float) -> float:
    index = int(np.argmin(np.abs(frequencies - target)))
    return float(magnitude[index])


def _find_string(magnitude, frequencies, selected_string: str = "Auto") -> str:
    choices = GUITAR_STRINGS if selected_string == "Auto" else {selected_string: GUITAR_STRINGS[selected_string]}
    scores = {}
    for name, (_note, fundamental) in choices.items():
        harmonics = (fundamental, 2 * fundamental, 3 * fundamental, 4 * fundamental)
        weights = (1.0, 0.7, 0.5, 0.3)
        scores[name] = sum(
            weight * _magnitude_near(magnitude, frequencies, harmonic)
            for harmonic, weight in zip(harmonics, weights)
            if harmonic <= 1_000
        )
    return max(scores, key=scores.get)


def _confidence_for_peak(magnitude, frequencies, target: float) -> float:
    search = (frequencies >= target - 15) & (frequencies <= target + 15)
    peak = float(np.max(magnitude[search])) if np.any(search) else 0.0
    band = (frequencies >= 60) & (frequencies <= 1_000)
    noise_floor = float(np.median(magnitude[band])) if np.any(band) else 0.0
    ratio = peak / (noise_floor + 1e-12)
    return float(np.clip((ratio - 2) / 12, 0, 1))


def detect_guitar_pitch(samples: np.ndarray, sample_rate: int, selected_string: str = "Auto") -> PitchResult | None:
    """Detect one of the six standard guitar strings using fundamentals and harmonics."""
    samples = np.asarray(samples, dtype=float)
    if len(samples) < 32 or np.max(np.abs(samples - np.mean(samples))) < 1e-5:
        return None

    magnitude, frequencies = _spectrum(samples, sample_rate)
    magnitude[frequencies < 60] = 0
    string_name = _find_string(magnitude, frequencies, selected_string)
    note, target = GUITAR_STRINGS[string_name]

    # Look close to the selected string's fundamental, like the MATLAB version.
    search = (frequencies >= target - 15) & (frequencies <= target + 15)
    if not np.any(search):
        return None
    indices = np.flatnonzero(search)
    peak = int(indices[np.argmax(magnitude[search])])
    detected = float(frequencies[peak])
    if 0 < peak < len(magnitude) - 1:
        left, center, right = magnitude[peak - 1 : peak + 2]
        denominator = left - 2 * center + right
        correction = 0.5 * (left - right) / denominator if denominator else 0
        detected = float((peak + np.clip(correction, -1, 1)) * sample_rate / len(samples))

    cents = 1200 * math.log2(detected / target)
    confidence = _confidence_for_peak(magnitude, frequencies, target)
    return PitchResult(detected, note, target, cents, confidence, string_name)

