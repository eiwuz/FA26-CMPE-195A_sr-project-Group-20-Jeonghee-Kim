"""Safe command layer for a future Raspberry Pi Pico 2 W servo controller.

The default is dry-run mode. The Pico firmware should accept short commands
such as ``TIGHTEN,Low E`` and ``LOOSEN,A`` and stop the motor after a small,
calibrated movement.
"""

from __future__ import annotations

from tuner_math import PitchResult

try:
    import serial
except ImportError:
    serial = None


class ServoController:
    def __init__(self, port: str | None = None, baudrate: int = 115_200, dry_run: bool = True):
        self.port = port
        self.dry_run = dry_run
        self.connection = None
        if not dry_run:
            self.connect(baudrate)

    def connect(self, baudrate: int = 115_200):
        if serial is None:
            raise RuntimeError("Install pyserial before connecting the Pico")
        if not self.port:
            raise ValueError("A serial port is required")
        self.connection = serial.Serial(self.port, baudrate=baudrate, timeout=1)

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def command_for_pitch(self, result: PitchResult, tolerance_cents: float = 5) -> str:
        if result.string_name is None or abs(result.cents) <= tolerance_cents:
            return "STOP"
        direction = "TIGHTEN" if result.cents < 0 else "LOOSEN"
        return f"{direction},{result.string_name}"

    def update(self, result: PitchResult) -> str:
        """Send one decision; the Pico must perform only a short safe pulse."""
        command = self.command_for_pitch(result)
        if self.dry_run:
            return f"DRY RUN: {command}"
        if self.connection is None:
            raise RuntimeError("Servo controller is not connected")
        self.connection.write((command + "\n").encode("ascii"))
        return command

