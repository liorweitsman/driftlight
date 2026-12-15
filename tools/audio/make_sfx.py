"""Makes Driftlight's sound effects with the same synthesizer as the music.

    python3 tools/audio/make_sfx.py

Output: assets/audio/sfx/<name>.ogg
"""
from pathlib import Path

import numpy as np

import synth as s

OUT = Path(__file__).resolve().parents[2] / "assets" / "audio" / "sfx"


def env(t: np.ndarray, attack: float, decay_rate: float) -> np.ndarray:
    return np.minimum(t / max(attack, 1e-4), 1.0) * np.exp(-t * decay_rate)


def noise(n: int, low: float, high: float) -> np.ndarray:
    x = s.fft_filter(s.RNG.standard_normal(n), low, high)
    return x / (np.max(np.abs(x)) + 1e-9)


def sweep(t: np.ndarray, f0: float, f1: float, curve: float = 1.0) -> np.ndarray:
    freq = f0 + (f1 - f0) * (t / t[-1]) ** curve
    return np.sin(2 * np.pi * np.cumsum(freq) / s.SR)


def jump() -> np.ndarray:
    t = s.time_axis(0.18)
    return noise(len(t), 600, 3000) * env(t, 0.01, 18) * 0.5 + sweep(t, 260, 520) * env(t, 0.005, 25) * 0.25


def land() -> np.ndarray:
    t = s.time_axis(0.12)
    return noise(len(t), 80, 600) * env(t, 0.002, 40) * 0.6


def strike() -> np.ndarray:
    t = s.time_axis(0.16)
    swish = noise(len(t), 1500, 7000) * env(t, 0.02, 22)
    return swish * np.linspace(0.6, 1.0, len(t)) * 0.55


def hit() -> np.ndarray:
    t = s.time_axis(0.2)
    thump = sweep(t, 180, 60) * env(t, 0.001, 22)
    crack = noise(len(t), 1000, 5000) * env(t, 0.001, 60)
    return thump * 0.6 + crack * 0.45


def hush_die() -> np.ndarray:
    t = s.time_axis(0.7)
    dust = noise(len(t), 300, 2500) * env(t, 0.01, 5)
    sigh = sweep(t, 420, 120, 0.6) * env(t, 0.02, 6)
    return dust * 0.4 + sigh * 0.3


def hurt() -> np.ndarray:
    t = s.time_axis(0.35)
    low = sweep(t, 220, 70) * env(t, 0.002, 10)
    grit = noise(len(t), 200, 1500) * env(t, 0.002, 18)
    return low * 0.6 + grit * 0.35


def ember() -> np.ndarray:
    a = s.bell(88, 0.15, ratio=2.0, index=1.0)
    b = s.bell(95, 0.15, ratio=2.0, index=1.0)
    out = np.zeros(int(0.5 * s.SR))
    out[: len(a[: len(out)])] += a[: len(out)]
    off = int(0.06 * s.SR)
    out[off:] += b[: len(out) - off]
    return out * 1.6


def rest() -> np.ndarray:
    out = np.zeros(int(2.4 * s.SR))
    for i, note in enumerate((62, 66, 69, 74)):
        tone = s.pad(note, 1.2, bright=4.0)
        start = int(i * 0.08 * s.SR)
        out[start:] += tone[: len(out) - start]
    return out * 2.0


def ability() -> np.ndarray:
    out = np.zeros(int(2.6 * s.SR))
    for i, note in enumerate((69, 73, 76, 81, 85, 88)):
        tone = s.bell(note, 1.5, ratio=3.0, index=1.5)
        start = int(i * 0.11 * s.SR)
        out[start:] += tone[: len(out) - start]
    return out * 1.2


def death() -> np.ndarray:
    t = s.time_axis(1.6)
    fall = sweep(t, 300, 55, 0.5) * env(t, 0.01, 2.2)
    hiss = noise(len(t), 200, 1200) * env(t, 0.3, 1.5) * 0.3
    return fall * 0.5 + hiss


def glide() -> np.ndarray:
    t = s.time_axis(0.5)
    return noise(len(t), 400, 1800) * env(t, 0.12, 3) * 0.45


def door() -> np.ndarray:
    t = s.time_axis(0.4)
    return noise(len(t), 150, 900) * env(t, 0.08, 7) * 0.4


def pickup() -> np.ndarray:
    t = s.time_axis(0.22)
    pop = np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 0.08], [500, 1100])) / s.SR) * env(t, 0.002, 22)
    tick = s.bell(91, 0.12, ratio=2.0, index=0.8)
    out = pop * 0.5
    out[: len(tick[: len(out)])] += tick[: len(out)] * 0.6
    return out


def potion() -> np.ndarray:
    out = np.zeros(int(0.7 * s.SR))
    for i, f in enumerate((300, 380, 470, 560, 690)):  # bubbles rising
        t = s.time_axis(0.09)
        blip = np.sin(2 * np.pi * np.cumsum(np.linspace(f, f * 1.6, len(t))) / s.SR) * env(t, 0.004, 30)
        start = int(i * 0.07 * s.SR)
        out[start:start + len(blip)] += blip * 0.5
    chime = s.bell(86, 0.5, ratio=3.0, index=1.0)
    off = int(0.3 * s.SR)
    out[off:] += chime[: len(out) - off] * 0.5
    return out


def ui_open() -> np.ndarray:
    t = s.time_axis(0.18)
    return noise(len(t), 1200, 5000) * env(t, 0.03, 20) * 0.35 + np.sin(2 * np.pi * 660 * t) * env(t, 0.002, 30) * 0.2


def ui_click() -> np.ndarray:
    t = s.time_axis(0.06)
    return np.sin(2 * np.pi * 1300 * t) * env(t, 0.001, 70) * 0.5


def cleave() -> np.ndarray:
    """A heavy blade swing: a low whoosh under a bright swish."""
    t = s.time_axis(0.32)
    low = noise(len(t), 200, 900) * env(t, 0.05, 9)
    swish = noise(len(t), 1800, 8000) * env(t, 0.03, 16)
    return (low * 0.7 + swish * 0.5) * np.linspace(0.7, 1.0, len(t))


def dash() -> np.ndarray:
    """A rush forward: rising filtered wind."""
    t = s.time_axis(0.35)
    wind = noise(len(t), 600, 4000) * env(t, 0.04, 8)
    return wind * (0.6 + 0.4 * sweep(t, 3, 14)) * 0.8


def bolt() -> np.ndarray:
    """An ink bolt: a soft magical zap that falls in pitch, with a sparkle."""
    t = s.time_axis(0.4)
    zap = sweep(t, 900, 240, 0.6) * env(t, 0.01, 9)
    sparkle = sweep(t, 2400, 3200) * env(t, 0.005, 18) * 0.3
    return zap * 0.7 + sparkle + noise(len(t), 2000, 6000) * env(t, 0.005, 25) * 0.2


def arrow() -> np.ndarray:
    """A bow shot: a plucked string twang and a short air hiss."""
    t = s.time_axis(0.3)
    twang = sweep(t, 330, 300) * env(t, 0.002, 14)
    twang += 0.4 * sweep(t, 660, 600) * env(t, 0.002, 20)
    hiss = noise(len(t), 3000, 9000) * env(t, 0.01, 24) * 0.35
    return twang * 0.8 + hiss


SOUNDS = {
    "cleave": cleave, "dash": dash, "bolt": bolt, "arrow": arrow,
    "pickup": pickup, "potion": potion, "ui_open": ui_open, "ui_click": ui_click,
    "jump": jump, "land": land, "strike": strike, "hit": hit, "hush_die": hush_die, "hurt": hurt,
    "ember": ember, "rest": rest, "ability": ability, "death": death, "glide": glide, "door": door,
}

if __name__ == "__main__":
    import sys
    wanted = set(sys.argv[1:])  # e.g. "pickup potion" to make only those
    for name, make in SOUNDS.items():
        if wanted and name not in wanted:
            continue
        x = make()
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.8
        s.write_ogg(x, OUT / f"{name}.ogg", quality=4)
        print(f"{name}: {len(x) / s.SR:.2f}s")
