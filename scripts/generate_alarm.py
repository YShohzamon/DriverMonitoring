#!/usr/bin/env python3
"""Alarm tovush fayllarini yaratish (Python va Flutter uchun)."""

from pathlib import Path

import numpy as np
from scipy.io import wavfile

SAMPLE_RATE = 44100


def generate_alarm_pattern(duration: float = 1.0) -> np.ndarray:
    """Ikki tonli ogohlantirish signalini yaratadi."""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    wave = np.zeros_like(t)

    segments = [
        (0.00, 0.25, 880.0),
        (0.25, 0.50, 660.0),
        (0.50, 0.75, 880.0),
        (0.75, 1.00, 660.0),
    ]
    for start, end, freq in segments:
        mask = (t >= start) & (t < end)
        wave[mask] = np.sin(2 * np.pi * freq * t[mask])

    # Yumshoq envelope
    fade = int(SAMPLE_RATE * 0.01)
    envelope = np.ones_like(wave)
    envelope[:fade] = np.linspace(0, 1, fade)
    envelope[-fade:] = np.linspace(1, 0, fade)

    audio = (wave * envelope * 0.75 * 32767).astype(np.int16)
    return audio


def main():
    root = Path(__file__).resolve().parent.parent
    pattern = generate_alarm_pattern(1.0)
    # 3 marta takrorlash — loop uchun yetarli uzunlik
    full_audio = np.tile(pattern, 3)

    targets = [
        root / "sounds" / "alert.wav",
        root / "mobile_app" / "assets" / "sounds" / "alarm.wav",
    ]

    for path in targets:
        path.parent.mkdir(parents=True, exist_ok=True)
        wavfile.write(str(path), SAMPLE_RATE, full_audio)
        print(f"Yaratildi: {path}")


if __name__ == "__main__":
    main()
