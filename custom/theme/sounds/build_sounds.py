#!/usr/bin/env python3
"""Generate calm, original glassy synthesized WAV UI sounds for Vibed OS (no third-party samples)."""

import math
import struct
import sys
import wave
from pathlib import Path

SR = 44100


def write_tone(path: Path, notes: list[tuple[float, float, float, float]]):
    """notes: list of (start_sec, duration_sec, freq_hz, amp)."""
    total_sec = max(s + d for s, d, _, _ in notes) + 0.15
    n_samples = int(SR * total_sec)
    buf = [0.0] * n_samples
    for start, dur, freq, amp in notes:
        i0 = int(start * SR)
        count = int(dur * SR)
        for i in range(count):
            idx = i0 + i
            if idx >= n_samples:
                break
            t = i / SR
            env = math.sin(min(t / 0.015, 1.0) * math.pi * 0.5) * math.exp(-t * (4.2 / max(dur, 0.08)))
            # Soft glass bell harmonic blend
            s = math.sin(2.0 * math.pi * freq * t) + 0.22 * math.sin(2.0 * math.pi * freq * 2.0 * t) * math.exp(-t * 8.0)
            buf[idx] += s * env * amp
    peak = max((abs(x) for x in buf), default=1.0)
    scale = 0.85 / max(peak, 1.0)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, x * scale)) * 32767)) for x in buf)
        wf.writeframes(frames)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    out.mkdir(parents=True, exist_ok=True)
    # Warm calm major-9th boot chime
    write_tone(out / "boot.wav", [
        (0.00, 1.2, 261.63, 0.35),
        (0.12, 1.2, 329.63, 0.30),
        (0.24, 1.3, 392.00, 0.28),
        (0.38, 1.6, 587.33, 0.24),
    ])
    write_tone(out / "notification.wav", [
        (0.00, 0.45, 523.25, 0.45),
        (0.09, 0.60, 783.99, 0.38),
    ])
    write_tone(out / "message.wav", [
        (0.00, 0.35, 659.25, 0.40),
        (0.07, 0.45, 880.00, 0.32),
    ])
    write_tone(out / "click.wav", [
        (0.00, 0.06, 1100.0, 0.25),
    ])
    write_tone(out / "screenshot.wav", [
        (0.00, 0.08, 900.0, 0.30),
        (0.04, 0.14, 1320.0, 0.22),
    ])
    write_tone(out / "trash.wav", [
        (0.00, 0.22, 340.0, 0.30),
        (0.06, 0.26, 220.0, 0.25),
    ])
    write_tone(out / "volume.wav", [
        (0.00, 0.10, 740.0, 0.22),
    ])
    write_tone(out / "charging.wav", [
        (0.00, 0.22, 523.25, 0.30),
        (0.11, 0.32, 659.25, 0.28),
        (0.22, 0.42, 783.99, 0.24),
    ])
    write_tone(out / "alert.wav", [
        (0.00, 0.20, 440.0, 0.32),
        (0.24, 0.20, 440.0, 0.32),
    ])
    write_tone(out / "startup.wav", [
        (0.00, 1.2, 261.63, 0.35),
        (0.12, 1.2, 329.63, 0.30),
        (0.24, 1.3, 392.00, 0.28),
        (0.38, 1.6, 587.33, 0.24),
    ])
    print(f"Generated original Vibed OS chimes in {out}")


if __name__ == "__main__":
    main()
