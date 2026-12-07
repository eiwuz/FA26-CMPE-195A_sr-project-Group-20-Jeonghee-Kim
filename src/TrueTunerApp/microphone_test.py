"""Record a short microphone sample and save detection results as CSV.

Example:
    python microphone_test.py --seconds 3 --output mic_test.csv
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone

import numpy as np

from settings import BUFFER_SIZE, SAMPLE_RATE
from tuner_math import detect_guitar_pitch

try:
    import sounddevice as sd
except ImportError:
    sd = None


def analyze_recording(samples: np.ndarray) -> list[dict]:
    """Convert a recording into rows that can be saved or tested."""
    rows = []
    for start in range(0, len(samples) - BUFFER_SIZE + 1, BUFFER_SIZE):
        block = samples[start : start + BUFFER_SIZE]
        result = detect_guitar_pitch(block, SAMPLE_RATE, "Auto")
        rows.append({
            "time_seconds": round(start / SAMPLE_RATE, 3),
            "peak_amplitude": round(float(np.max(np.abs(block))), 5),
            "note": result.note if result else "",
            "string": result.string_name if result else "",
            "frequency_hz": round(result.frequency, 3) if result else "",
            "cents": round(result.cents, 2) if result else "",
            "confidence": round(result.confidence, 3) if result else 0,
        })
    return rows


def save_results(rows: list[dict], filename: str):
    if not rows:
        raise ValueError("No complete audio blocks were available")
    with open(filename, "w", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Record microphone samples for tuner testing")
    parser.add_argument("--seconds", type=float, default=3.0)
    parser.add_argument("--output", default="microphone_test.csv")
    args = parser.parse_args()

    if sd is None:
        raise SystemExit("Install the dependencies first: python -m pip install -r requirements.txt")

    count = max(BUFFER_SIZE, int(args.seconds * SAMPLE_RATE))
    print(f"Recording for {args.seconds:.1f} seconds. Pluck one string at a time.")
    recording = sd.rec(count, samplerate=SAMPLE_RATE, channels=1, dtype="float32")
    sd.wait()
    samples = recording[:, 0]

    rows = analyze_recording(samples)
    save_results(rows, args.output)

    print(f"Saved {len(rows)} measurements to {args.output} at {datetime.now(timezone.utc).isoformat()}")


if __name__ == "__main__":
    main()
