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
    """A soft push-off: a short, warm puff of air with a muffled footstep. No pitched tone,
    so it never sounds like a cartoon 'boing' however often you jump."""
    t = s.time_axis(0.22)
    puff = noise(len(t), 180, 1400) * env(t, 0.018, 16)
    breath = noise(len(t), 1400, 3200) * env(t, 0.03, 26) * 0.18
    step = noise(len(t), 60, 260) * env(t, 0.002, 45) * 0.5
    return puff * 0.55 + breath + step


def land() -> np.ndarray:
    """A soft footfall on grass: a low muffled thud and a little rustle."""
    t = s.time_axis(0.16)
    thud = noise(len(t), 50, 300) * env(t, 0.003, 32)
    rustle = noise(len(t), 900, 3500) * env(t, 0.006, 38) * 0.22
    return thud * 0.6 + rustle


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


def portal() -> np.ndarray:
    """Stepping through a portal: a slow airy swell that rises and falls like a breath, under a
    warm, hazy chord (D major 9, soft pads) and a faint high shimmer, washed in reverb."""
    seconds = 2.2
    t = s.time_axis(seconds)
    n = len(t)
    swell = np.sin(np.pi * np.clip(t / 1.1, 0, 1)) ** 2  # rises then fades over ~1.1 s
    air = noise(n, 300, 2400) * swell * 0.35
    air += noise(n, 2400, 6000) * swell * np.exp(-t * 2.0) * 0.08
    chord = np.zeros(n)
    for i, note in enumerate((50, 57, 62, 64, 66)):  # D3 A3 D4 E4 F#4
        tone = s.pad(note, 1.4, bright=2.5)
        start = int(i * 0.05 * s.SR)
        chord[start:] += tone[: n - start]
    chord *= 0.35
    shimmer = np.sin(2 * np.pi * s.midi_to_hz(81) * t) * np.sin(2 * np.pi * 5.0 * t) ** 2
    shimmer *= env(t, 0.4, 2.6) * 0.04
    dry = air + chord + shimmer
    return s.reverb(dry, size=1.1, damp=4000)


def level_up() -> np.ndarray:
    """Levelling up: a gentle rising pad chord with one soft bell on top; warm, not fanfare."""
    out = np.zeros(int(2.6 * s.SR))
    for i, note in enumerate((55, 62, 66, 69, 74)):  # G3 D4 F#4 A4 D5
        tone = s.pad(note, 1.6, bright=3.0)
        start = int(i * 0.09 * s.SR)
        out[start:] += tone[: len(out) - start]
    bell = s.bell(81, 1.4, ratio=2.0, index=0.6)
    off = int(0.45 * s.SR)
    out[off:off + len(bell)] += bell[: len(out) - off] * 0.35
    return s.reverb(out * 0.8, size=1.0, damp=4500)


def level_up_fanfare() -> np.ndarray:
    """The level-up celebration: a rising whoosh of sparkle, a quick bright four-note run up the G major
    chord (bells over plucks), a big sustained chord that blooms, and a high glitter that falls away."""
    seconds = 3.0
    out = np.zeros(int(seconds * s.SR))
    t = s.time_axis(seconds)
    rise = np.clip(t / 0.35, 0, 1) * (t < 0.45)
    out += noise(len(t), 2500, 9000) * rise ** 2 * 0.18                     # the whoosh as the light gathers
    for i, note in enumerate((67, 71, 74, 79)):                             # G4 B4 D5 G5, a quick run up
        at = int((0.30 + i * 0.075) * s.SR)
        bell_part, pluck_part = s.bell(note + 12, 0.9, ratio=2.0, index=0.8), s.pluck(note, 0.8, tone=1.4)
        m = min(len(bell_part), len(pluck_part))
        tone = bell_part[:m] * 0.5 + pluck_part[:m] * 0.6
        out[at:at + len(tone)] += tone[: len(out) - at]
    at = int(0.62 * s.SR)
    for i, note in enumerate((43, 55, 62, 67, 71, 74)):                     # the big G major bloom
        tone = s.pad(note, 2.0, bright=4.0) * (1.0 if note > 50 else 0.7)
        start = at + int(i * 0.015 * s.SR)
        out[start:start + len(tone)] += tone[: len(out) - start] * 0.55
    for i in range(10):                                                     # glitter falling away
        at = int((0.65 + i * 0.11) * s.SR)
        tone = s.bell(91 - (i % 4) * 3, 0.5, ratio=3.0, index=0.5) * 0.12 * (1 - i / 12)
        out[at:at + len(tone)] += tone[: len(out) - at]
    return s.reverb(out, size=1.2, damp=6000)


def rare_find() -> np.ndarray:
    """Picking up rare gear: a soft rising shimmer of three warm bell tones over a pad, in reverb.
    Brighter than a normal pickup, but still calm."""
    out = np.zeros(int(1.8 * s.SR))
    pad = s.pad(62, 1.2, bright=2.5) * 0.3
    out[: len(pad)] += pad[: len(out)]
    for i, note in enumerate((74, 78, 81)):  # D5 F#5 A5
        tone = s.bell(note, 1.0, ratio=2.0, index=0.5)
        start = int(i * 0.07 * s.SR)
        out[start:start + len(tone)] += tone[: len(out) - start] * 0.4
    return s.reverb(out, size=0.9, damp=5000)


def quest_ready() -> np.ndarray:
    """A quest has all it needs: two quick plucked notes, then a held chord bell a fifth above,
    like a small "ta-daa" from a music box. Shorter and plainer than the level-up fanfare."""
    out = np.zeros(int(1.6 * s.SR))
    for i, note in enumerate((67, 72)):  # G4 C5
        tone = s.bell(note, 0.35, ratio=3.0, index=0.8)
        start = int(i * 0.11 * s.SR)
        out[start:start + len(tone)] += tone[: len(out) - start] * 0.35
    start = int(0.24 * s.SR)
    for note in (76, 79, 84):  # E5 G5 C6
        tone = s.bell(note, 1.2, ratio=2.0, index=0.4)
        out[start:start + len(tone)] += tone[: len(out) - start] * 0.28
    return s.reverb(out, size=0.7, damp=6000)


def scroll_success() -> np.ndarray:
    """A scroll worked: a paper swish, then a quick rising run of four bells and a bright shimmer
    that rings out, so a good upgrade feels like a small win."""
    out = np.zeros(int(1.9 * s.SR))
    t = s.time_axis(0.25)
    swish = noise(len(t), 1500, 6000) * env(t, 0.04, 14) * 0.25
    out[: len(swish)] += swish
    for i, note in enumerate((72, 76, 79, 84)):  # C5 E5 G5 C6
        tone = s.bell(note, 1.1, ratio=2.0, index=0.6)
        start = int((0.08 + i * 0.06) * s.SR)
        out[start:start + len(tone)] += tone[: len(out) - start] * 0.33
    t2 = s.time_axis(1.2)
    shimmer = noise(len(t2), 5000, 11000) * env(t2, 0.3, 3) * 0.08
    start = int(0.3 * s.SR)
    out[start:start + len(shimmer)] += shimmer[: len(out) - start]
    return s.reverb(out, size=0.85, damp=6500)


def scroll_fail() -> np.ndarray:
    """A scroll failed: the paper crumples (a dry crackle), a soft low thud and a falling two-note
    sigh. Disappointing but not harsh."""
    out = np.zeros(int(1.2 * s.SR))
    t = s.time_axis(0.35)
    crackle = noise(len(t), 800, 4000) * env(t, 0.005, 10) * (np.random.default_rng(7).random(len(t)) > 0.92) * 0.9
    out[: len(crackle)] += crackle
    t2 = s.time_axis(0.4)
    thud = sweep(t2, 160, 60, 0.5) * env(t2, 0.005, 9) * 0.6
    start = int(0.05 * s.SR)
    out[start:start + len(thud)] += thud
    for i, note in enumerate((62, 57)):  # D4 A3
        tone = s.bell(note, 0.6, ratio=1.0, index=0.3)
        start = int((0.18 + i * 0.16) * s.SR)
        out[start:start + len(tone)] += tone[: len(out) - start] * 0.22
    return s.reverb(out, size=0.5, damp=3000)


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
    "portal": portal, "level_up": level_up, "level_up_fanfare": level_up_fanfare, "rare_find": rare_find,
    "quest_ready": quest_ready, "scroll_success": scroll_success, "scroll_fail": scroll_fail,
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
