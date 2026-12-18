"""Draws spectrograms of sound effects (time left to right, pitch bottom to top, brightness = loudness),
so sound changes can be compared in pictures.

    python3 tools/audio/sound_sheet.py <out.png> <name or path.ogg>...   (names are assets/audio/sfx/<name>.ogg)
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SFX = Path(__file__).resolve().parents[2] / "assets" / "audio" / "sfx"
SR = 48000
CELL = (360, 200)
SECONDS = 1.0


def decode(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def spectrogram(x: np.ndarray) -> Image.Image:
    x = np.concatenate([x[: int(SECONDS * SR)], np.zeros(max(0, int(SECONDS * SR) - len(x)))])
    hop, size = int(SECONDS * SR / CELL[0]), 2048
    x = np.concatenate([x, np.zeros(size)])
    frames = np.stack([x[i * hop: i * hop + size] * np.hanning(size) for i in range(CELL[0])])
    mag = np.abs(np.fft.rfft(frames, axis=1))
    freqs = np.fft.rfftfreq(size, 1 / SR)
    rows = np.geomspace(60, 16000, CELL[1])  # log pitch scale
    idx = np.clip(np.searchsorted(freqs, rows), 0, len(freqs) - 1)
    db = 20 * np.log10(mag[:, idx].T + 1e-6)
    v = np.clip((db + 70) / 70, 0, 1)[::-1]
    rgb = np.stack([v ** 0.8 * 255, v ** 1.6 * 230, (0.25 + 0.75 * v ** 3) * 255 * (v > 0.02)], axis=-1)
    return Image.fromarray(rgb.astype(np.uint8))


if __name__ == "__main__":
    out, names = Path(sys.argv[1]), sys.argv[2:]
    cols = 4 if len(names) > 4 else len(names)
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (CELL[0] + 10) + 10, rows * (CELL[1] + 34) + 10), (20, 20, 30))
    draw = ImageDraw.Draw(sheet)
    for k, name in enumerate(names):
        path = Path(name) if name.endswith(".ogg") else SFX / f"{name}.ogg"
        label = name if not name.endswith(".ogg") else "old " + Path(name).stem
        x, y = 10 + (k % cols) * (CELL[0] + 10), 10 + (k // cols) * (CELL[1] + 34)
        sheet.paste(spectrogram(decode(path)), (x, y + 22))
        draw.text((x, y + 4), label, fill=(230, 230, 240))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print("wrote", out)
