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



def _sparks(span: float, count: int, low: float, high: float, seed: int = 7) -> np.ndarray:
    """A few tiny crackles scattered over the first `span` seconds (embers, coral, snow)."""
    rng = np.random.default_rng(seed)
    out = np.zeros(int((span + 0.06) * s.SR))
    for k in range(count):
        n = int(rng.uniform(0.006, 0.02) * s.SR)
        click = noise(n, low, high) * np.exp(-np.linspace(0, 6, n))
        at = int(rng.uniform(0, span) * s.SR)
        out[at: at + n] += click * rng.uniform(0.5, 1.0)
    return out


def _rising_wind(t: np.ndarray, attack: float, decay: float) -> np.ndarray:
    """Breath that rises in pitch and thins out as it fades (a creature coming apart into wind)."""
    low = noise(len(t), 300, 1400)
    high = noise(len(t), 1800, 6500)
    mix_up = np.clip(t / t[-1] * 1.6, 0, 1)
    return (low * (1 - mix_up) + high * mix_up * 0.6) * env(t, attack, decay)


def _motes(notes: tuple, gap: float, dur: float) -> np.ndarray:
    """Faint soft-glass tones one after another: motes of light."""
    out = np.zeros(int((len(notes) * gap + dur + 1.0) * s.SR))
    for k, note in enumerate(notes):
        b = s.bell(note, dur, ratio=1.41, index=0.6)
        at = int(k * gap * s.SR)
        out[at: at + len(b)] += b[: len(out) - at] * (1.0 - k * 0.15)
    return out


def _fade_end(x: np.ndarray, seconds: float = 0.03) -> np.ndarray:
    """Fades the last moment to silence, so a sound that is still ringing doesn't stop with a click."""
    n = min(len(x), int(seconds * s.SR))
    x = x.copy()
    x[len(x) - n:] *= np.linspace(1.0, 0.0, n) ** 2
    return x


def _air(x: np.ndarray, wet: float) -> np.ndarray:
    """A little open-air reverb, so the sound sits in the world rather than in your ear."""
    x = _fade_end(x, 0.08)
    tail = int(0.5 * s.SR)
    x = np.concatenate([x, np.zeros(tail)])
    room = s.reverb(x, 0.6, 6000).mean(axis=1)
    return x * (1 - wet) + room * wet * 2.2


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
    """A creature defeated on the ground: a low soft thump as it falls, then it comes apart into wind (a
    breathy rush that rises and thins) and a few faint motes of light ring out as it goes."""
    t = s.time_axis(0.95)
    thump = sweep(t, 140, 52) * env(t, 0.002, 13) * 0.7
    rush = _rising_wind(t, 0.03, 6.5) * 0.45
    motes = _motes((88, 93, 97), 0.07, 0.12) * 0.55
    return _air(thump + rush + motes[: len(t)], 0.35)


def defeat_air() -> np.ndarray:
    """A flying creature defeated: no thump, a soft gust as it bursts, a falling sigh, and the motes of
    light drifting down instead of up."""
    t = s.time_axis(0.95)
    gust = noise(len(t), 220, 1100) * env(t, 0.012, 9) * 0.5
    sigh = sweep(t, 620, 210, 0.7) * env(t, 0.02, 7) * 0.22
    rush = _rising_wind(t, 0.05, 7.5) * 0.3
    motes = _motes((97, 93, 90, 86), 0.06, 0.11) * 0.5
    return _air(gust + sigh + rush + motes[: len(t)], 0.4)

def hurt() -> np.ndarray:
    t = s.time_axis(0.35)
    low = sweep(t, 220, 70) * env(t, 0.002, 10)
    grit = noise(len(t), 200, 1500) * env(t, 0.002, 18)
    return low * 0.6 + grit * 0.35


def ember() -> np.ndarray:
    """An ember caught: a few dry sparks crackle, then one soft glowing tone that settles a little in pitch,
    with a breath of warm air under it. One tone, never a rising two-note chime."""
    out = np.zeros(int(0.42 * s.SR))
    sparks = _sparks(0.09, 5, 2500, 7500)
    out[: len(sparks)] += sparks * 0.45
    t = s.time_axis(0.42)
    glow = np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 0.3], [1245, 1175])) / s.SR)
    glow += 0.35 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 0.3], [2490, 2350])) / s.SR) * np.exp(-t * 18)
    glow *= env(t, 0.006, 11)
    warm = np.sin(2 * np.pi * 622 * t) * env(t, 0.02, 9) * 0.3
    breath = noise(len(t), 400, 1600) * env(t, 0.02, 14) * 0.18
    return _air(out + glow * 0.5 + warm + breath, 0.18)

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
    """An item into the bag: a quick cloth swish and a soft leather tuck, with a faint wooden tap of the
    buckle. Low and short, so a run of pickups never turns into a jingle."""
    t = s.time_axis(0.3)
    swish = noise(len(t), 700, 3800) * env(t, 0.018, 20) * np.linspace(1.0, 0.4, len(t))
    tuck = np.zeros_like(t)
    at = int(0.05 * s.SR)
    tt = t[: len(t) - at]
    tuck[at:] = sweep(tt, 230, 130) * env(tt, 0.002, 34)
    tap = np.zeros_like(t)
    m = s.marimba(76, 0.15)[: len(t) - at]
    tap[at: at + len(m)] = m
    return _fade_end(swish * 0.45 + tuck * 0.6 + tap * 0.35, 0.08)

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



# ---------------------------------------------------------------- creature hit sounds
# Each kind of creature sounds like what it's made of when a blow lands: "hit_<kind_id>" (Enemy.hit_sound_name).
# A recipe is a list of parts, each (kind, start seconds, args...):
#   knock  (f0, f1, decay, amount)        a pitched body thump falling from f0 to f1 Hz
#   burst  (low, high, attack, decay, amt) a noise burst in a band (cracks, puffs, swishes)
#   ring   (midi note, ratio, index, amt)  a soft FM bell (glass, ice, metal)
#   wood   (midi note, amount)             a wooden mallet knock
#   chirp  (f0, f1, length, amount)        a tiny voice
#   grains (count, span, low, high, amt)   scattered crackles (snow, sand, coral)
#   wobble (hz, rate, depth, decay, amt)   a wet, quivering tone
#   flutter(low, high, rate, decay, amt)   papery wings
HIT_RECIPES = {
    "hush": [("knock", 0, 170, 70, 24, 0.6), ("burst", 0, 300, 1800, 0.002, 30, 0.5), ("chirp", 0.01, 520, 360, 0.08, 0.15)],
    "gustling": [("knock", 0, 140, 80, 20, 0.4), ("burst", 0, 800, 4000, 0.005, 14, 0.6)],
    "shardling": [("knock", 0, 200, 90, 30, 0.45), ("burst", 0, 3000, 9000, 0.001, 40, 0.35), ("ring", 0, 93, 2.76, 1.2, 0.35)],
    "prism_moth": [("flutter", 0, 1500, 6000, 38, 15, 0.45), ("ring", 0.01, 98, 3.5, 0.8, 0.25)],
    "mossling": [("knock", 0, 120, 60, 16, 0.6), ("wobble", 0, 180, 25, 40, 18, 0.35), ("burst", 0, 150, 900, 0.003, 20, 0.4)],
    "thornback": [("burst", 0, 1500, 5000, 0.0005, 70, 0.6), ("knock", 0, 260, 120, 28, 0.5), ("wood", 0, 67, 0.3)],
    "sporepuff": [("knock", 0, 400, 160, 40, 0.5), ("burst", 0.01, 3000, 7500, 0.01, 14, 0.16),
                  ("burst", 0, 300, 1200, 0.004, 22, 0.3)],
    "nutling": [("wood", 0, 74, 0.7), ("knock", 0, 300, 200, 35, 0.4)],
    "snapclaw": [("burst", 0, 2000, 7000, 0.0005, 90, 0.6), ("burst", 0.04, 2000, 7000, 0.0005, 90, 0.45),
                 ("knock", 0, 220, 110, 30, 0.4)],
    "jellybloom": [("wobble", 0, 260, 18, 60, 12, 0.5), ("burst", 0, 200, 1200, 0.003, 25, 0.3)],
    "scarabite": [("burst", 0, 3000, 8000, 0.0005, 80, 0.5), ("knock", 0, 330, 150, 35, 0.4), ("burst", 0.02, 1200, 3000, 0.0005, 60, 0.3)],
    "cactling": [("knock", 0, 150, 70, 20, 0.6), ("grains", 0, 6, 0.08, 2500, 7000, 0.35)],
    "duneray": [("burst", 0, 500, 5000, 0.01, 10, 0.6), ("knock", 0, 110, 60, 15, 0.35)],
    "snowbun": [("grains", 0, 8, 0.06, 1000, 5000, 0.5), ("knock", 0, 160, 90, 22, 0.45), ("chirp", 0.02, 900, 1100, 0.05, 0.1)],
    "icehorn": [("burst", 0, 2000, 9000, 0.0005, 60, 0.5), ("knock", 0, 180, 80, 25, 0.5), ("ring", 0, 86, 2.0, 1.6, 0.3)],
    "frostwisp": [("ring", 0, 100, 1.41, 1.0, 0.4), ("ring", 0.03, 95, 1.41, 1.0, 0.3), ("burst", 0, 5000, 11000, 0.005, 20, 0.2)],
    "tufthop": [("knock", 0, 130, 70, 18, 0.7), ("burst", 0, 200, 1200, 0.01, 25, 0.35), ("chirp", 0.02, 700, 900, 0.06, 0.12)],
    "geodite": [("knock", 0, 240, 150, 45, 0.6), ("burst", 0, 800, 3000, 0.0005, 50, 0.4), ("wood", 0, 60, 0.3)],
    # Bosses: heavier, lower and longer.
    "prism_warden": [("knock", 0, 110, 45, 10, 0.7), ("ring", 0, 81, 2.76, 1.5, 0.4), ("burst", 0, 2500, 8000, 0.001, 25, 0.35)],
    "anchor_warden": [("ring", 0, 67, 1.4, 3.0, 0.5), ("knock", 0, 100, 45, 10, 0.6)],
    "galebrow": [("knock", 0, 90, 45, 9, 0.8), ("burst", 0, 300, 2000, 0.005, 14, 0.4), ("wood", 0.01, 55, 0.4)],
    "hollowhart": [("knock", 0, 80, 40, 8, 0.9), ("wood", 0, 50, 0.4), ("burst", 0, 800, 3000, 0.001, 40, 0.3)],
    "coralback": [("grains", 0, 10, 0.08, 800, 4000, 0.5), ("knock", 0, 100, 50, 10, 0.7)],
    "sunscarab": [("burst", 0, 1500, 6000, 0.0005, 50, 0.5), ("knock", 0, 120, 55, 10, 0.7), ("ring", 0, 72, 3.1, 1.2, 0.2)],
    "rimeback": [("burst", 0, 1500, 8000, 0.0005, 45, 0.5), ("knock", 0, 95, 45, 9, 0.8), ("ring", 0, 79, 2.0, 1.6, 0.35)],
}


def creature_hit(kind: str) -> np.ndarray:
    """One creature's hit sound from its recipe (HIT_RECIPES)."""
    recipe = HIT_RECIPES[kind]
    length = 0.6 if kind in BOSS_KINDS else 0.35
    t = s.time_axis(length)
    out = np.zeros(len(t))
    seed = sum(ord(c) for c in kind)
    for part in recipe:
        name, start = part[0], part[1]
        a = part[2:]
        if name == "knock":
            x = sweep(t, a[0], a[1]) * env(t, 0.001, a[2]) * a[3]
        elif name == "burst":
            x = noise(len(t), a[0], a[1]) * env(t, a[2], a[3]) * a[4]
        elif name == "ring":
            x = s.bell(a[0], length, ratio=a[1], index=a[2])[: len(t)] * a[3] * 3.0
        elif name == "wood":
            x = s.marimba(a[0], length)[: len(t)] * a[1] * 2.0
        elif name == "chirp":
            tt = s.time_axis(a[2])
            x = np.zeros(len(t))
            x[: len(tt)] = sweep(tt, a[0], a[1]) * np.sin(np.pi * tt / a[2]) * a[3]
        elif name == "grains":
            g = _sparks(a[1], int(a[0]), a[2], a[3], seed)
            x = np.zeros(len(t))
            x[: min(len(g), len(t))] = g[: len(t)] * a[4]
        elif name == "wobble":
            freq = a[0] + a[2] * np.sin(2 * np.pi * a[1] * t)
            x = np.sin(2 * np.pi * np.cumsum(freq) / s.SR) * env(t, 0.003, a[3]) * a[4]
        elif name == "flutter":
            beat = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * a[2] * t))
            x = noise(len(t), a[0], a[1]) * beat * env(t, 0.003, a[3]) * a[4]
        else:
            raise ValueError(name)
        at = int(start * s.SR)
        out[at:] += x[: len(out) - at]
    fade = np.minimum((t[-1] - t) / 0.03, 1.0)  # no click at the end
    return out * fade


## Loudness every creature's hit sound is matched to (RMS of the samples, 0..1).
HIT_RMS = 0.13
BOSS_KINDS = {"prism_warden", "anchor_warden", "galebrow", "hollowhart", "coralback", "sunscarab", "rimeback"}


SOUNDS = {
    "cleave": cleave, "dash": dash, "bolt": bolt, "arrow": arrow,
    "pickup": pickup, "potion": potion, "ui_open": ui_open, "ui_click": ui_click,
    "jump": jump, "land": land, "strike": strike, "hit": hit, "hush_die": hush_die, "hurt": hurt,
    "portal": portal, "level_up": level_up, "level_up_fanfare": level_up_fanfare, "rare_find": rare_find,
    "quest_ready": quest_ready, "scroll_success": scroll_success, "scroll_fail": scroll_fail,
    "ember": ember, "rest": rest, "ability": ability, "death": death, "glide": glide, "door": door,
    "defeat_air": defeat_air,
}
## Sounds made since the end-of-sound fade existed (the older ones are kept as they were).
NEW_SOUNDS = {"ember", "pickup", "hush_die", "defeat_air"} | {f"hit_{kind}" for kind in HIT_RECIPES}
SOUNDS.update({f"hit_{kind}": (lambda k=kind: creature_hit(k)) for kind in HIT_RECIPES})

if __name__ == "__main__":
    import sys
    wanted = set(sys.argv[1:])  # e.g. "pickup potion" to make only those
    for name, make in SOUNDS.items():
        if wanted and name not in wanted:
            continue
        x = _fade_end(make()) if name in NEW_SOUNDS else make()
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.8
        if name.startswith("hit_"):  # creature hits: the same loudness, whatever they're made of
            x = x * (HIT_RMS / (np.sqrt(np.mean(x ** 2)) + 1e-9))
            x = x / max(1.0, np.max(np.abs(x)) / 0.89)
        s.write_ogg(x, OUT / f"{name}.ogg", quality=4)
        print(f"{name}: {len(x) / s.SR:.2f}s")
