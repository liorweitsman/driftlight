"""Composes and renders Driftlight's area themes as seamless OGG loops.

Each area has its own key, mode, tempo, instruments and melody, so you can tell where
you are by ear. Run from the project folder:

    python3 tools/audio/compose_music.py            # all tracks
    python3 tools/audio/compose_music.py rope_shoals

Output: assets/audio/music/<track>.ogg
"""
import sys
from pathlib import Path

import numpy as np

import synth as s

OUT = Path(__file__).resolve().parents[2] / "assets" / "audio" / "music"


class Score:
    def __init__(self, tempo: float, beats_per_bar: int, bars: int):
        self.beat = 60.0 / tempo
        self.bpb = beats_per_bar
        self.bars = bars
        self.seconds = bars * beats_per_bar * self.beat
        self.mix = s.Mix(self.seconds)

    def t(self, bar: float, beat: float = 0.0) -> float:
        return (bar * self.bpb + beat) * self.beat

    def melody(self, notes: list, voice, pan: float = 0.0, gain: float = 1.0, wet: float = 0.35, transpose: int = 0, bar_offset: int = 0) -> None:
        for bar, beat, dur, note in notes:
            self.mix.add(voice(note + transpose, dur * self.beat), self.t(bar + bar_offset, beat), pan, gain, wet)

    def chords(self, progression: list, voicings: dict, voice=s.pad, gain: float = 1.0, wet: float = 0.45, bars_each: int = 1) -> None:
        for i, name in enumerate(progression):
            for j, note in enumerate(voicings[name]):
                pan = -0.5 + j / max(len(voicings[name]) - 1, 1)
                self.mix.add(voice(note, bars_each * self.bpb * self.beat), self.t(i * bars_each), pan, gain, wet)

    def render(self, name: str, reverb_size: float = 1.0, target_db: float = -20.0, extra: np.ndarray | None = None) -> None:
        out = self.mix.render(reverb_size)
        if extra is not None:
            out[:, 0] += extra
            out[:, 1] += extra
        s.write_ogg(s.master(out, target_db), OUT / f"{name}.ogg")
        print(f"{name}: {self.seconds:.1f}s")


# --- Rope Shoals: "Frayed Winds" — A dorian, 84 bpm. Wistful, open sky, kite strings. ----

def rope_shoals() -> None:
    sc = Score(84, 4, 16)
    prog = ["Am7", "Am7", "D", "D", "C", "C", "G", "G", "Am7", "Am7", "D", "D", "Em7", "Em7", "D", "D"]
    voicings = {"Am7": [57, 60, 64, 67], "D": [57, 62, 66, 69], "C": [55, 60, 64, 71], "G": [55, 59, 62, 67], "Em7": [55, 59, 62, 64]}
    roots = {"Am7": 45, "D": 38, "C": 36, "G": 43, "Em7": 40}
    sc.chords(prog[::2], voicings, bars_each=2, gain=0.9)
    # Kite-string ostinato: 8th notes over each chord.
    for bar, name in enumerate(prog):
        v = voicings[name]
        pattern = [v[0] + 12, v[2] + 12, v[1] + 12, v[3] + 12, v[2] + 12, v[1] + 12, v[3] + 12, v[2] + 12]
        for i, note in enumerate(pattern):
            accent = 1.0 if i % 4 == 0 else 0.7
            sc.mix.add(s.pluck(note, 0.5), sc.t(bar, i * 0.5), pan=0.35 if i % 2 else -0.2, gain=0.5 * accent, wet=0.4)
        sc.mix.add(s.bass(roots[name], 1.8 * sc.beat), sc.t(bar, 0), gain=0.9, wet=0.1)
        sc.mix.add(s.bass(roots[name] + 7, 0.9 * sc.beat), sc.t(bar, 2.5), gain=0.6, wet=0.1)
        if bar >= 8:  # a soft heartbeat joins halfway
            sc.mix.add(s.kick(0.5), sc.t(bar, 0), wet=0.15)
            for off in (1.5, 3.5):
                sc.mix.add(s.shaker(0.8), sc.t(bar, off), pan=0.4, wet=0.2)
    melody = [
        (0, 1, 1.5, 76), (0, 2.5, 0.5, 74), (0, 3, 1, 72), (1, 0, 1, 71), (1, 1, 3, 69),
        (2, 1, 0.5, 69), (2, 1.5, 0.5, 71), (2, 2, 1, 74), (2, 3, 1, 76), (3, 0, 2, 78), (3, 2, 2, 76),
        (4, 0, 1.5, 79), (4, 1.5, 0.5, 76), (4, 2, 1, 74), (4, 3, 1, 72), (5, 0, 2, 71), (5, 2, 2, 67),
        (6, 0, 1, 69), (6, 1, 1, 71), (6, 2, 2, 74), (7, 0, 4, 71),
        (8, 0, 2, 81), (8, 2, 1, 79), (8, 3, 1, 76), (9, 0, 1, 74), (9, 1, 1, 76), (9, 2, 2, 79),
        (10, 0, 3, 78), (10, 3, 1, 76), (11, 0, 2, 74),
        (12, 0, 1, 71), (12, 1, 1, 74), (12, 2, 2, 76), (13, 0, 1.5, 79), (13, 1.5, 0.5, 78), (13, 2, 2, 76),
        (14, 0, 1, 74), (14, 1, 0.5, 76), (14, 1.5, 0.5, 74), (14, 2, 2, 71), (15, 0, 4, 69),
    ]
    sc.melody(melody, s.flute, pan=0.05, gain=0.9, wet=0.4)
    sc.render("rope_shoals", 1.1, extra=s.wind_bed(sc.seconds))


# --- Windlight: "Lantern Hearth" — D major waltz, 96 bpm. Warm, safe, home. -------------

def windlight() -> None:
    sc = Score(96, 3, 32)
    prog = ["D", "D", "G", "A", "Bm", "G", "Em", "A", "D", "F#m", "G", "D", "Em", "A", "D", "D"]
    voicings = {"D": [50, 57, 62, 66], "G": [50, 55, 59, 62], "A": [49, 52, 57, 64], "Bm": [50, 54, 59, 62],
                "Em": [52, 55, 59, 64], "F#m": [49, 54, 57, 61]}
    roots = {"D": 38, "G": 43, "A": 45, "Bm": 47, "Em": 40, "F#m": 42}
    full = prog + prog
    sc.chords(full, voicings, gain=0.55)
    for bar, name in enumerate(full):
        sc.mix.add(s.bass(roots[name], 0.9 * sc.beat), sc.t(bar, 0), gain=0.8, wet=0.1)
        for beat in (1, 2):  # oom-pah-pah
            for j, note in enumerate(voicings[name][1:]):
                sc.mix.add(s.pluck(note + 12, 0.4, tone=0.8), sc.t(bar, beat), pan=-0.3 + 0.3 * j, gain=0.28, wet=0.35)
        if bar >= 16:
            sc.mix.add(s.shaker(0.6), sc.t(bar, 1.5), pan=0.5, wet=0.2)
    melody = [
        (0, 0, 1, 78), (0, 1, 1, 81), (0, 2, 1, 86), (1, 0, 1.5, 85), (1, 1.5, 0.5, 83), (1, 2, 1, 81),
        (2, 0, 2, 83), (2, 2, 1, 79), (3, 0, 3, 81),
        (4, 0, 1, 78), (4, 1, 1, 83), (4, 2, 1, 86), (5, 0, 1, 86), (5, 1, 1, 85), (5, 2, 1, 83),
        (6, 0, 1, 79), (6, 1, 1, 81), (6, 2, 1, 83), (7, 0, 2, 81), (7, 2, 1, 76),
        (8, 0, 1.5, 78), (8, 1.5, 0.5, 79), (8, 2, 1, 81), (9, 0, 2, 85), (9, 2, 1, 81),
        (10, 0, 1, 83), (10, 1, 1, 81), (10, 2, 1, 79), (11, 0, 3, 78),
        (12, 0, 1, 76), (12, 1, 1, 79), (12, 2, 1, 83), (13, 0, 1, 81), (13, 1, 1, 79), (13, 2, 1, 76),
        (14, 0, 3, 74), (15, 2, 1, 69),
    ]
    # First time the harp sings it; the second time a flute takes over and bells answer.
    sc.melody(melody, lambda n, d: s.pluck(n, d, tone=1.3), pan=-0.1, gain=0.75, wet=0.35, transpose=-12)
    sc.melody(melody, s.flute, pan=0.1, gain=0.8, wet=0.4, transpose=-12, bar_offset=16)
    for bar, name in enumerate(prog):
        sc.mix.add(s.bell(voicings[name][3] + 24, 1.5), sc.t(bar + 16, 1.5), pan=0.5, gain=0.35, wet=0.5)
    sc.render("windlight", 0.9)


# --- Windlight Meadows: "Sunlit Rows" — G mixolydian, 88 bpm. Easygoing, grassy, open. ----

def windlight_meadows() -> None:
    sc = Score(88, 4, 16)
    prog = ["G", "F", "C", "G", "G", "F", "Am7", "D", "G", "F", "C", "Em7", "C", "F", "D", "G"]
    voicings = {"G": [55, 59, 62, 67], "F": [53, 57, 60, 65], "C": [52, 55, 60, 64], "Am7": [55, 57, 60, 64],
                "D": [54, 57, 62, 66], "Em7": [55, 59, 62, 64]}
    roots = {"G": 43, "F": 41, "C": 36, "Am7": 45, "D": 38, "Em7": 40}
    sc.chords(prog, voicings, gain=0.5, wet=0.5)
    for bar, name in enumerate(prog):
        v = voicings[name]
        # a lazy fingerpicked pattern: low, high, middle, high with a little swing
        for beat, note, gain in ((0, v[0], 0.5), (0.67, v[3] + 12, 0.32), (1, v[2], 0.38), (1.67, v[3], 0.3),
                                 (2, v[1], 0.42), (2.67, v[3] + 12, 0.3), (3, v[2], 0.36), (3.67, v[1] + 12, 0.28)):
            sc.mix.add(s.pluck(note, 0.7, tone=0.9), sc.t(bar, beat), pan=-0.35 if beat % 1 else 0.25, gain=gain, wet=0.35)
        sc.mix.add(s.bass(roots[name], 1.6 * sc.beat), sc.t(bar, 0), gain=0.75, wet=0.1)
        sc.mix.add(s.bass(roots[name] + 7, 0.8 * sc.beat), sc.t(bar, 2), gain=0.5, wet=0.1)
        if bar >= 4:
            for off in (0.67, 1.67, 2.67, 3.67):
                sc.mix.add(s.shaker(0.45), sc.t(bar, off), pan=0.45, wet=0.25)
    melody = [
        (0, 0, 1.5, 74), (0, 1.5, 0.5, 76), (0, 2, 2, 79), (1, 0, 1, 77), (1, 1, 1, 76), (1, 2, 2, 72),
        (2, 0, 1.5, 76), (2, 1.5, 0.5, 74), (2, 2, 1, 72), (2, 3, 1, 69), (3, 0, 4, 71),
        (4, 0, 1, 74), (4, 1, 1, 79), (4, 2, 1.5, 81), (4, 3.5, 0.5, 79), (5, 0, 2, 77), (5, 2, 2, 72),
        (6, 0, 1, 76), (6, 1, 1, 72), (6, 2, 2, 69), (7, 0, 3, 74), (7, 3, 1, 78),
        (8, 0, 2, 79), (8, 2, 1, 83), (8, 3, 1, 81), (9, 0, 2, 77), (9, 2, 2, 81),
        (10, 0, 1.5, 79), (10, 1.5, 0.5, 76), (10, 2, 2, 72), (11, 0, 2, 74), (11, 2, 2, 71),
        (12, 0, 1, 72), (12, 1, 1, 76), (12, 2, 2, 79), (13, 0, 1.5, 81), (13, 1.5, 0.5, 79), (13, 2, 2, 77),
        (14, 0, 2, 78), (14, 2, 2, 74), (15, 0, 4, 79),
    ]
    sc.melody(melody, s.flute, pan=0.05, gain=0.75, wet=0.4, transpose=-12)
    for bar in range(8, 16, 2):  # a few soft bells answering in the second half
        sc.mix.add(s.bell(83, 1.6, ratio=2.0, index=0.6), sc.t(bar, 3), pan=0.5, gain=0.25, wet=0.55)
    sc.render("windlight_meadows", 1.0, extra=s.wind_bed(sc.seconds) * 0.6)


# --- Glass Wood: "Prism Canopy" — E lydian, 104 bpm. Bright, crystalline, restless. -------

def glass_wood() -> None:
    sc = Score(104, 4, 16)
    prog = ["E", "F#", "G#m", "F#", "E", "F#", "C#m", "B"]
    voicings = {"E": [52, 59, 63, 68], "F#": [54, 61, 66, 70], "G#m": [56, 63, 66, 71], "C#m": [49, 56, 61, 64], "B": [47, 54, 59, 63]}
    roots = {"E": 40, "F#": 42, "G#m": 44, "C#m": 37, "B": 35}
    sc.chords(prog, voicings, bars_each=2, gain=0.6, wet=0.6)
    for bar in range(16):
        name = prog[bar // 2]
        tones = sorted(voicings[name][1:] + [n + 12 for n in voicings[name][1:]])
        order = [0, 2, 4, 5, 3, 1, 2, 4, 5, 4, 3, 1, 0, 2, 3, 5]
        for i, idx in enumerate(order):
            sc.mix.add(s.bell(tones[idx % len(tones)] + 12, 0.5, ratio=3.5, index=1.5), sc.t(bar, i * 0.25),
                       pan=np.sin(i * 0.7) * 0.6, gain=0.4 if i % 4 else 0.55, wet=0.5)
        sc.mix.add(s.bass(roots[name], 3.5 * sc.beat), sc.t(bar, 0), gain=0.6, wet=0.15)
        for off in (0.5, 1.5, 2.5, 3.5):
            sc.mix.add(s.shaker(0.5), sc.t(bar, off), pan=-0.4, wet=0.3)
    melody = [
        (0, 0, 2, 83), (0, 2, 1, 82), (0, 3, 1, 80), (1, 0, 3, 78),
        (2, 0, 1, 82), (2, 1, 1, 85), (2, 2, 2, 88), (3, 0, 4, 87),
        (4, 0, 1.5, 83), (4, 1.5, 0.5, 87), (4, 2, 2, 85), (5, 0, 4, 80),
        (6, 0, 1, 82), (6, 1, 1, 83), (6, 2, 1, 85), (6, 3, 1, 82), (7, 0, 4, 78),
        (8, 0, 1, 80), (8, 1, 1, 83), (8, 2, 2, 88), (9, 0, 2, 87), (9, 2, 2, 83),
        (10, 0, 1, 85), (10, 1, 1, 82), (10, 2, 2, 90), (11, 0, 4, 88),
        (12, 0, 1, 88), (12, 1, 1, 87), (12, 2, 2, 85), (13, 0, 4, 80),
        (14, 0, 1, 78), (14, 1, 1, 80), (14, 2, 1, 82), (14, 3, 1, 83), (15, 0, 2, 87),
    ]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.12, vibrato=0.15), gain=0.7, wet=0.5, transpose=-12)
    sc.melody(melody, lambda n, d: s.bell(n, d, ratio=2.0, index=1.0), gain=0.35, wet=0.6, pan=0.3)
    sc.render("glass_wood", 1.2, extra=s.wind_bed(sc.seconds, 2000, 6000, (2, 5)) * 0.4)


# --- Prism Hollow: "Lamplight in Glass" — A lydian, 78 bpm, 3/4. A calm glassy waltz for the town. --

def prism_hollow() -> None:
    sc = Score(78, 3, 32)
    prog = ["A", "B", "C#m", "B", "A", "F#m", "D", "E", "A", "B", "G#m", "C#m", "F#m", "B", "E", "E"]
    voicings = {"A": [57, 61, 64, 68], "B": [59, 63, 66, 69], "C#m": [56, 61, 64, 68], "F#m": [57, 61, 66, 69],
                "D": [57, 62, 66, 69], "E": [56, 59, 64, 68], "G#m": [56, 59, 63, 68]}
    roots = {"A": 45, "B": 47, "C#m": 49, "F#m": 42, "D": 38, "E": 40, "G#m": 44}
    full = prog + prog
    sc.chords(full, voicings, gain=0.5, wet=0.6)
    for bar, name in enumerate(full):
        v = voicings[name]
        sc.mix.add(s.bass(roots[name], 2.6 * sc.beat), sc.t(bar, 0), gain=0.6, wet=0.2)
        for k, note in enumerate((v[1], v[2], v[3], v[2] + 12, v[3], v[2])):  # a rippling harp in eighths
            sc.mix.add(s.pluck(note, 0.6, tone=1.1), sc.t(bar, k * 0.5), pan=-0.4 + 0.16 * k, gain=0.26, wet=0.45)
    melody = [
        (0, 0, 2, 76), (0, 2, 1, 75), (1, 0, 1, 73), (1, 1, 2, 75), (2, 0, 3, 76),
        (3, 0, 1, 78), (3, 1, 1, 80), (3, 2, 1, 78), (4, 0, 3, 73),
        (5, 0, 1, 73), (5, 1, 1, 76), (5, 2, 1, 81), (6, 0, 2, 78), (6, 2, 1, 74), (7, 0, 3, 76),
        (8, 0, 2, 80), (8, 2, 1, 81), (9, 0, 1, 83), (9, 1, 2, 78), (10, 0, 3, 75),
        (11, 0, 1, 73), (11, 1, 1, 75), (11, 2, 1, 76), (12, 0, 2, 78), (12, 2, 1, 76),
        (13, 0, 2, 75), (13, 2, 1, 71), (14, 0, 3, 76), (15, 2, 1, 71),
    ]
    sc.melody(melody, lambda n, d: s.bell(n, d * 1.3, ratio=3.5, index=0.9), pan=-0.1, gain=0.55, wet=0.55)
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.1, vibrato=0.1), pan=0.1, gain=0.6, wet=0.5,
              transpose=-12, bar_offset=16)
    for bar in range(16, 32, 2):
        sc.mix.add(s.bell(voicings[full[bar]][3] + 24, 2.0, ratio=2.0, index=0.5), sc.t(bar, 2), pan=0.5, gain=0.22, wet=0.6)
    sc.render("prism_hollow", 1.3, extra=s.wind_bed(sc.seconds, 2000, 6000, (2, 5)) * 0.25)


# --- Under the Clouds: "Lantern Below" — C phrygian, 68 bpm. Dark caves, dripping water. --

def under_clouds() -> None:
    sc = Score(68, 4, 16)
    prog = ["Cm", "Db", "Cm", "Bbm", "Ab", "Db", "Cm", "Csus"]
    voicings = {"Cm": [48, 55, 60, 63], "Db": [49, 56, 61, 65], "Bbm": [46, 53, 58, 61], "Ab": [44, 51, 56, 60], "Csus": [48, 55, 60, 65]}
    sc.chords(prog, voicings, bars_each=2, gain=0.8, wet=0.55)
    for bar in range(16):
        sc.mix.add(s.bass(36, 3.8 * sc.beat), sc.t(bar, 0), gain=0.7, wet=0.2)
        sc.mix.add(s.kick(0.35), sc.t(bar, 0), wet=0.3)
        sc.mix.add(s.kick(0.25), sc.t(bar, 2), wet=0.3)
    drips = np.random.default_rng(4)
    scale = [72, 73, 75, 77, 79, 80, 82, 84, 85, 87]
    for _ in range(26):
        when = drips.uniform(0, sc.seconds - 1)
        sc.mix.add(s.pluck(drips.choice(scale) + 12, 0.2, tone=2.5), when, pan=drips.uniform(-0.8, 0.8), gain=0.22, wet=0.7)
    melody = [
        (1, 0, 2, 67), (1, 2, 2, 68), (2, 0, 1, 67), (2, 1, 1, 65), (2, 2, 2, 63), (3, 0, 4, 61),
        (5, 0, 2, 72), (5, 2, 1, 70), (5, 3, 1, 68), (6, 0, 4, 67),
        (8, 0, 1, 63), (8, 1, 1, 65), (8, 2, 2, 67), (9, 0, 3, 68), (9, 3, 1, 67), (10, 0, 2, 65), (10, 2, 2, 61), (11, 0, 4, 60),
        (13, 0, 1, 67), (13, 1, 1, 68), (13, 2, 1, 70), (13, 3, 1, 72), (14, 0, 2, 73), (14, 2, 2, 72), (15, 0, 4, 67),
    ]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.15, vibrato=0.35), gain=0.75, wet=0.6)
    sc.render("under_clouds", 1.4, -21.0, extra=s.wind_bed(sc.seconds, 80, 300, (1, 3)) * 0.7)


# --- Silent Tower: "The Hush" — B locrian, 54 bpm. Almost nothing: the Silence. -----------

def silent_tower() -> None:
    sc = Score(54, 4, 12)
    sc.chords(["BF", "BF", "CG"], {"BF": [47, 53, 59], "CG": [48, 55, 59]}, bars_each=4, gain=0.5, wet=0.7)
    tones = [(0, 0, 4, 71), (2, 0, 2, 72), (4, 0, 4, 65), (6, 0, 1, 76), (6, 1, 3, 74), (8, 0, 6, 71), (10, 2, 2, 77)]
    sc.melody(tones, lambda n, d: s.flute(n, d, breath=0.25, vibrato=0.0), gain=0.45, wet=0.8)
    for bar in (1, 5, 9):
        sc.mix.add(s.bell(83, 3.0, ratio=1.41, index=1.2), sc.t(bar, 2), pan=-0.6, gain=0.25, wet=0.8)
    sc.render("silent_tower", 1.6, -25.0, extra=s.wind_bed(sc.seconds, 150, 500, (1, 2)) * 0.35)


# --- Boss: "Anchor Warden" — D minor, 132 bpm. Driving and heavy. ------------------------

def boss_anchor_warden() -> None:
    sc = Score(132, 4, 16)
    prog = ["Dm", "Dm", "Bb", "A", "Dm", "Dm", "Gm", "A"] * 2
    voicings = {"Dm": [50, 57, 62, 65], "Bb": [50, 58, 62, 65], "A": [49, 57, 61, 64], "Gm": [50, 55, 58, 62]}
    roots = {"Dm": 38, "Bb": 34, "A": 33, "Gm": 31}
    riff = [0, 0, 12, 0, 3, 0, -2, 0]
    for bar, name in enumerate(prog):
        for i, off in enumerate(riff):
            sc.mix.add(s.bass(roots[name] + off, 0.45 * sc.beat), sc.t(bar, i * 0.5), gain=0.85, wet=0.05)
        for beat in (0, 1.5, 2, 3.5):
            sc.mix.add(s.kick(1.0 if beat in (0, 2) else 0.7), sc.t(bar, beat), wet=0.05)
        for beat in (1, 3):
            sc.mix.add(s.snare(1.0), sc.t(bar, beat), wet=0.25)
        for i in range(8):
            sc.mix.add(s.shaker(1.2 if i % 2 else 0.7), sc.t(bar, i * 0.5), pan=0.3, wet=0.1)
        for j, note in enumerate(voicings[name]):
            sc.mix.add(s.lead(note + 12, 0.4 * sc.beat), sc.t(bar, 0), pan=-0.4 + 0.25 * j, gain=0.45, wet=0.3)
            sc.mix.add(s.lead(note + 12, 0.4 * sc.beat), sc.t(bar, 2.5), pan=-0.4 + 0.25 * j, gain=0.35, wet=0.3)
    theme = [
        (0, 0, 1.5, 74), (0, 1.5, 0.5, 69), (0, 2, 1, 74), (0, 3, 1, 76), (1, 0, 2, 77), (1, 2, 1, 76), (1, 3, 1, 74),
        (2, 0, 1, 74), (2, 1, 1, 77), (2, 2, 2, 82), (3, 0, 3, 81), (3, 3, 1, 76),
        (4, 0, 1.5, 74), (4, 1.5, 0.5, 69), (4, 2, 1, 74), (4, 3, 1, 76), (5, 0, 1, 77), (5, 1, 1, 79), (5, 2, 2, 81),
        (6, 0, 1.5, 82), (6, 1.5, 0.5, 81), (6, 2, 2, 79), (7, 0, 2, 81), (7, 2, 2, 85),
    ]
    sc.melody(theme, s.lead, gain=0.9, wet=0.3)
    sc.melody(theme, s.lead, gain=0.7, wet=0.3, bar_offset=8)
    sc.melody(theme, s.lead, gain=0.45, wet=0.3, bar_offset=8, transpose=-5, pan=0.4)
    sc.render("boss_anchor_warden", 0.8, -17.0)


# --- Boss: "Prism Warden" — E minor, 140 bpm. Glass bells over a pounding bass: the Wood turned hostile. --

def boss_prism_warden() -> None:
    sc = Score(140, 4, 16)
    prog = ["Em", "Em", "C", "D", "Em", "Em", "Am", "B"] * 2
    voicings = {"Em": [52, 59, 64, 67], "C": [48, 55, 60, 64], "D": [50, 57, 62, 66], "Am": [45, 57, 60, 64],
                "B": [47, 54, 59, 63]}
    roots = {"Em": 40, "C": 36, "D": 38, "Am": 33, "B": 35}
    riff = [0, 0, 7, 0, 12, 0, 10, 7]
    for bar, name in enumerate(prog):
        for i, off in enumerate(riff):
            sc.mix.add(s.bass(roots[name] + off, 0.42 * sc.beat), sc.t(bar, i * 0.5), gain=0.8, wet=0.05)
        for beat in (0, 0.75, 2, 2.5):
            sc.mix.add(s.kick(1.0 if beat in (0, 2) else 0.6), sc.t(bar, beat), wet=0.05)
        for beat in (1, 3):
            sc.mix.add(s.snare(1.0), sc.t(bar, beat), wet=0.3)
        for i in range(8):
            sc.mix.add(s.shaker(1.1 if i % 2 else 0.6), sc.t(bar, i * 0.5), pan=-0.3, wet=0.1)
        tones = voicings[name][1:] + [n + 12 for n in voicings[name][1:]]
        for i in range(16):  # glassy sixteenth-note arpeggio
            note = tones[[0, 2, 4, 5, 3, 1, 2, 4][i % 8] % len(tones)] + 12
            sc.mix.add(s.bell(note, 0.3, ratio=3.5, index=1.8), sc.t(bar, i * 0.25),
                       pan=np.sin(i * 0.9) * 0.7, gain=0.28 if i % 4 else 0.4, wet=0.45)
    theme = [
        (0, 0, 1.5, 76), (0, 1.5, 0.5, 74), (0, 2, 2, 71), (1, 0, 1, 72), (1, 1, 1, 74), (1, 2, 2, 76),
        (2, 0, 1.5, 79), (2, 1.5, 0.5, 78), (2, 2, 2, 76), (3, 0, 3, 78), (3, 3, 1, 74),
        (4, 0, 1.5, 76), (4, 1.5, 0.5, 79), (4, 2, 2, 83), (5, 0, 1, 81), (5, 1, 1, 79), (5, 2, 2, 78),
        (6, 0, 1.5, 76), (6, 1.5, 0.5, 72), (6, 2, 2, 69), (7, 0, 2, 71), (7, 2, 2, 75),
    ]
    sc.melody(theme, s.lead, gain=0.8, wet=0.35)
    sc.melody(theme, s.lead, gain=0.65, wet=0.35, bar_offset=8)
    sc.melody(theme, lambda n, d: s.bell(n, d, ratio=2.0, index=1.2), gain=0.4, wet=0.5, bar_offset=8, transpose=12, pan=0.4)
    sc.render("boss_prism_warden", 1.0, -17.0)


def _boss_drums(sc, bar: int, kicks=(0, 2), snares=(1, 3), shakes: int = 8, kick_gain: float = 1.0) -> None:
    """A boss track's drum bar: kicks, snares and a shaker line."""
    for beat in kicks:
        sc.mix.add(s.kick(kick_gain if beat in (0, 2) else kick_gain * 0.7), sc.t(bar, beat), wet=0.05)
    for beat in snares:
        sc.mix.add(s.snare(1.0), sc.t(bar, beat), wet=0.25)
    for i in range(shakes):
        sc.mix.add(s.shaker(1.1 if i % 2 else 0.6), sc.t(bar, i * sc.bpb / shakes), pan=0.3, wet=0.1)


# --- Boss: "Galebrow" (Mill Crown, Meadows) — G mixolydian, 150 bpm. A wild barn dance in a gale:
# galloping plucks, a stomping kick and a whirling flute, the windmill's sails turning too fast. --

def boss_galebrow() -> None:
    sc = Score(150, 4, 16)
    prog = ["G", "F", "C", "G", "G", "F", "D", "D"] * 2
    roots = {"G": 43, "F": 41, "C": 36, "D": 38}
    voicings = {"G": [55, 59, 62, 67], "F": [53, 57, 60, 65], "C": [52, 55, 60, 64], "D": [54, 57, 62, 66]}
    for bar, name in enumerate(prog):
        for i, off in enumerate([0, 7, 12, 7, 0, 7, 10, 7]):  # galloping bass
            sc.mix.add(s.bass(roots[name] + off, 0.4 * sc.beat), sc.t(bar, i * 0.5), gain=0.75, wet=0.05)
        _boss_drums(sc, bar, kicks=(0, 1, 2, 3), snares=(1, 3))
        for i in range(8):  # strummed plucks on the off-beats
            if i % 2:
                for j, note in enumerate(voicings[name]):
                    sc.mix.add(s.pluck(note + 12, 0.4, tone=1.4), sc.t(bar, i * 0.5 + j * 0.012),
                               pan=-0.4 + 0.27 * j, gain=0.22, wet=0.25)
    theme = [
        (0, 0, 0.5, 79), (0, 0.5, 0.5, 81), (0, 1, 1, 83), (0, 2, 0.5, 81), (0, 2.5, 0.5, 79), (0, 3, 1, 77),
        (1, 0, 0.5, 77), (1, 0.5, 0.5, 79), (1, 1, 1, 81), (1, 2, 2, 77),
        (2, 0, 0.5, 76), (2, 0.5, 0.5, 77), (2, 1, 1, 79), (2, 2, 1, 84), (2, 3, 1, 83),
        (3, 0, 3, 79), (3, 3, 1, 74),
        (4, 0, 0.5, 79), (4, 0.5, 0.5, 81), (4, 1, 1, 83), (4, 2, 1, 86), (4, 3, 1, 84),
        (5, 0, 1, 83), (5, 1, 1, 81), (5, 2, 2, 77),
        (6, 0, 0.5, 78), (6, 0.5, 0.5, 79), (6, 1, 1, 81), (6, 2, 2, 86), (7, 0, 2, 85), (7, 2, 2, 81),
    ]
    sc.melody(theme, lambda n, d: s.flute(n, d, breath=0.06, vibrato=0.2), gain=0.85, wet=0.3)
    sc.melody(theme, lambda n, d: s.flute(n, d, breath=0.06, vibrato=0.2), gain=0.7, wet=0.3, bar_offset=8)
    sc.melody(theme, s.lead, gain=0.35, wet=0.3, bar_offset=8, transpose=-12, pan=0.35)
    sc.render("boss_galebrow", 0.8, -17.0, extra=s.wind_bed(sc.seconds, 400, 2200, (4, 9)) * 0.3)


# --- Boss: "Hollowhart" (Heartwood Hollow, Deepwood) — C minor, 6/8, eighths at 204 bpm (felt in two).
# Heavy wooden drums, a marimba ostinato like knocking roots, low pads: the old tree wakes. --------

def boss_hollowhart() -> None:
    sc = Score(204, 6, 16)  # six eighth-beats per bar (two big beats of 68 bpm)
    prog = ["Cm", "Cm", "Ab", "Bb", "Cm", "Cm", "Fm", "G"] * 2
    voicings = {"Cm": [48, 55, 60, 63], "Ab": [44, 51, 56, 60], "Bb": [46, 53, 58, 62], "Fm": [41, 53, 56, 60],
                "G": [43, 50, 55, 59]}
    for bar, name in enumerate(prog):
        v = voicings[name]
        sc.mix.add(s.pad(v[0] - 12, 6 * sc.beat, bright=2.5), sc.t(bar), gain=0.35, wet=0.4)
        sc.mix.add(s.bass(v[0] - 12, 2.5 * sc.beat), sc.t(bar), gain=0.8, wet=0.05)
        sc.mix.add(s.bass(v[0] - 12, 1.5 * sc.beat), sc.t(bar, 3), gain=0.65, wet=0.05)
        for beat, slap, g in ((0, False, 1.0), (2, True, 0.6), (3, False, 0.85), (4, True, 0.5), (5, True, 0.7)):
            sc.mix.add(s.frame_drum(g, slap), sc.t(bar, beat), pan=0.2 if slap else -0.1, gain=0.8, wet=0.25)
        sc.mix.add(s.kick(1.0), sc.t(bar, 0), wet=0.05)
        sc.mix.add(s.kick(0.8), sc.t(bar, 3), wet=0.05)
        for i in range(6):  # knocking marimba
            note = [v[1], v[2], v[3], v[2], v[1] + 12, v[2]][i] + 12
            sc.mix.add(s.marimba(note, 0.35), sc.t(bar, i), pan=-0.5 + i * 0.2, gain=0.35, wet=0.3)
    theme = [
        (0, 0, 2, 72), (0, 2, 1, 75), (0, 3, 3, 79), (1, 0, 2, 77), (1, 2, 1, 75), (1, 3, 3, 74),
        (2, 0, 2, 72), (2, 2, 1, 75), (2, 3, 2, 80), (2, 5, 1, 79), (3, 0, 6, 77),
        (4, 0, 2, 79), (4, 2, 1, 80), (4, 3, 3, 84), (5, 0, 2, 82), (5, 2, 1, 80), (5, 3, 3, 79),
        (6, 0, 2, 77), (6, 2, 1, 75), (6, 3, 3, 72), (7, 0, 3, 74), (7, 3, 3, 71),
    ]
    sc.melody(theme, s.lead, gain=0.7, wet=0.4)
    sc.melody(theme, s.lead, gain=0.6, wet=0.4, bar_offset=8)
    sc.melody(theme, lambda n, d: s.marimba(n, d), gain=0.5, wet=0.35, bar_offset=8, transpose=-12, pan=-0.3)
    sc.render("boss_hollowhart", 1.3, -17.0)


# --- Boss: "Coralback" (Wreck Lagoon, Sunfall) — F minor, 136 bpm. Steel pans turned stormy over a
# rolling surf bass and crashing drums: the reef itself fights back. ------------------------------

def boss_coralback() -> None:
    sc = Score(136, 4, 16)
    prog = ["Fm", "Fm", "Db", "Eb", "Fm", "Fm", "Bbm", "C"] * 2
    roots = {"Fm": 41, "Db": 37, "Eb": 39, "Bbm": 34, "C": 36}
    voicings = {"Fm": [53, 56, 60, 65], "Db": [53, 56, 61, 65], "Eb": [51, 55, 58, 63], "Bbm": [53, 58, 61, 65],
                "C": [52, 55, 60, 64]}
    for bar, name in enumerate(prog):
        for i, off in enumerate([0, 0, 12, 0, 7, 0, 10, 12]):
            sc.mix.add(s.bass(roots[name] + off, 0.42 * sc.beat), sc.t(bar, i * 0.5), gain=0.8, wet=0.05)
        _boss_drums(sc, bar, kicks=(0, 0.75, 2, 2.75), snares=(1, 3), shakes=16)
        for i in range(8):  # pan riff in syncopated eighths
            if i in (0, 3, 4, 6, 7):
                note = voicings[name][[0, 1, 2, 3, 2, 1, 3, 2][i]] + 12
                sc.mix.add(s.steel_pan(note, 0.4), sc.t(bar, i * 0.5), pan=-0.3 + 0.08 * i, gain=0.4, wet=0.3)
    theme = [
        (0, 0, 1, 77), (0, 1, 0.5, 79), (0, 1.5, 1.5, 80), (0, 3, 1, 84), (1, 0, 2, 82), (1, 2, 2, 80),
        (2, 0, 1, 77), (2, 1, 0.5, 79), (2, 1.5, 1.5, 80), (2, 3, 1, 87), (3, 0, 4, 84),
        (4, 0, 1, 85), (4, 1, 1, 84), (4, 2, 2, 82), (5, 0, 1, 80), (5, 1, 1, 79), (5, 2, 2, 77),
        (6, 0, 1, 77), (6, 1, 1, 80), (6, 2, 2, 82), (7, 0, 2, 79), (7, 2, 2, 76),
    ]
    sc.melody(theme, s.lead, gain=0.8, wet=0.35)
    sc.melody(theme, lambda n, d: s.steel_pan(n, d), gain=0.6, wet=0.35, bar_offset=8)
    sc.melody(theme, s.lead, gain=0.4, wet=0.35, bar_offset=8, transpose=-12, pan=0.4)
    sc.render("boss_coralback", 1.0, -17.0, extra=s.wind_bed(sc.seconds, 200, 900, (2, 3)) * 0.35)


# --- Boss: "Sunscarab" (Sun Throne, Sandsea) — D Phrygian dominant, 144 bpm. Fast oud runs and
# pounding frame drums with jingles, a snake-charmer flute: an old sun god in a hurry. ------------

def boss_sunscarab() -> None:
    sc = Score(144, 4, 16)
    prog = ["D", "D", "Eb", "D", "D", "D", "Cm", "Eb"] * 2
    roots = {"D": 38, "Eb": 39, "Cm": 36}
    for bar, name in enumerate(prog):
        r = roots[name]
        for i, off in enumerate([0, 0, 12, 0, 1, 0, 7, 0]):
            sc.mix.add(s.bass(r + off, 0.4 * sc.beat), sc.t(bar, i * 0.5), gain=0.75, wet=0.05)
        for beat, slap, g in ((0, False, 1.0), (0.5, True, 0.5), (1, True, 0.8), (2, False, 0.9), (2.5, False, 0.6),
                              (3, True, 0.8), (3.5, True, 0.5)):
            sc.mix.add(s.frame_drum(g, slap), sc.t(bar, beat), pan=0.25 if slap else -0.1, gain=0.85, wet=0.2)
        sc.mix.add(s.kick(1.0), sc.t(bar, 0), wet=0.05)
        sc.mix.add(s.kick(0.8), sc.t(bar, 2), wet=0.05)
        for k in range(4):
            sc.mix.add(s.jingle(0.6 + 0.3 * (k % 2)), sc.t(bar, k + 0.5), pan=0.5, gain=0.35, wet=0.2)
        run = [0, 1, 4, 5, 7, 5, 4, 1]  # oud runs in the scale
        for i, step in enumerate(run):
            sc.mix.add(s.oud(r + 24 + step, 0.3), sc.t(bar, i * 0.5), pan=-0.3, gain=0.35, wet=0.25)
    theme = [
        (0, 0, 1, 74), (0, 1, 0.5, 75), (0, 1.5, 0.5, 78), (0, 2, 2, 79), (1, 0, 1, 81), (1, 1, 1, 79), (1, 2, 2, 78),
        (2, 0, 0.5, 75), (2, 0.5, 0.5, 78), (2, 1, 1, 79), (2, 2, 1, 82), (2, 3, 1, 81), (3, 0, 4, 79),
        (4, 0, 1, 86), (4, 1, 0.5, 84), (4, 1.5, 0.5, 82), (4, 2, 2, 81), (5, 0, 1, 79), (5, 1, 1, 78), (5, 2, 2, 75),
        (6, 0, 1, 75), (6, 1, 1, 78), (6, 2, 2, 79), (7, 0, 2, 78), (7, 2, 2, 74),
    ]
    sc.melody(theme, lambda n, d: s.flute(n, d, breath=0.1, vibrato=0.45), gain=0.8, wet=0.35)
    sc.melody(theme, lambda n, d: s.oud(n, d), gain=0.7, wet=0.3, bar_offset=8)
    sc.melody(theme, lambda n, d: s.flute(n, d, breath=0.1, vibrato=0.45), gain=0.45, wet=0.35, bar_offset=8,
              transpose=12, pan=0.3)
    sc.render("boss_sunscarab", 0.9, -17.0, extra=s.wind_bed(sc.seconds, 300, 1400, (3, 6)) * 0.25)


# --- Boss: "Rimeback" (Glacier Crown, Frostpeak) — B minor, 126 bpm in 3/4. A cold waltz that won't
# stop turning: glassy bells, a heavy kick on one, icy pads and howling wind. ---------------------

def boss_rimeback() -> None:
    sc = Score(126, 3, 24)
    prog = ["Bm", "Bm", "G", "G", "Em", "Em", "F#", "F#"] * 3
    voicings = {"Bm": [47, 54, 59, 62], "G": [43, 55, 59, 62], "Em": [40, 55, 59, 64], "F#": [42, 54, 58, 61]}
    for bar, name in enumerate(prog):
        v = voicings[name]
        if bar % 2 == 0:
            for j, note in enumerate(v):
                sc.mix.add(s.pad(note, 6 * sc.beat, bright=4.0, detune=0.15), sc.t(bar), pan=-0.5 + j * 0.33,
                           gain=0.25, wet=0.6)
        sc.mix.add(s.bass(v[0] - 12, 0.9 * sc.beat), sc.t(bar), gain=0.85, wet=0.05)
        sc.mix.add(s.kick(1.0), sc.t(bar, 0), wet=0.05)
        sc.mix.add(s.snare(0.7), sc.t(bar, 1), wet=0.35)
        sc.mix.add(s.snare(0.9), sc.t(bar, 2), wet=0.35)
        for i in range(6):  # icy eighth-note bells
            note = v[1:][[0, 1, 2, 1, 2, 1][i]] + 24
            sc.mix.add(s.bell(note, 0.5, ratio=3.5, index=1.5), sc.t(bar, i * 0.5), pan=np.sin(i * 1.1) * 0.6,
                       gain=0.25, wet=0.5)
    theme = [
        (0, 0, 2, 78), (0, 2, 1, 76), (1, 0, 3, 74), (2, 0, 1, 71), (2, 1, 1, 74), (2, 2, 1, 79),
        (3, 0, 3, 78), (4, 0, 2, 76), (4, 2, 1, 74), (5, 0, 3, 71), (6, 0, 1, 73), (6, 1, 1, 74), (6, 2, 1, 76),
        (7, 0, 3, 73),
    ]
    sc.melody(theme, s.lead, gain=0.75, wet=0.45)
    sc.melody(theme, s.lead, gain=0.6, wet=0.45, bar_offset=8, transpose=12)
    sc.melody(theme, lambda n, d: s.bell(n, d, ratio=2.0, index=1.0), gain=0.45, wet=0.55, bar_offset=16)
    sc.melody(theme, s.lead, gain=0.55, wet=0.45, bar_offset=16, transpose=-12, pan=0.3)
    sc.render("boss_rimeback", 1.4, -17.0, extra=s.wind_bed(sc.seconds, 300, 2600, (2, 6)) * 0.45)


# --- Severed Span / Wind Hollow: "Snapped Lines" — D minor, 112 bpm. Rain, gusts and a driving pulse. --

def shoals_storm() -> None:
    sc = Score(112, 4, 16)
    prog = ["Dm", "Bb", "C", "Am", "Dm", "Bb", "Gm", "A"]
    voicings = {"Dm": [50, 57, 62, 65], "Bb": [46, 53, 58, 62], "C": [48, 55, 60, 64], "Am": [45, 52, 57, 60],
                "Gm": [43, 50, 55, 58], "A": [45, 52, 57, 61]}
    roots = {"Dm": 38, "Bb": 34, "C": 36, "Am": 33, "Gm": 31, "A": 33}
    sc.chords(prog, voicings, bars_each=2, gain=0.55, wet=0.5)
    for bar in range(16):
        name = prog[bar // 2]
        for k in range(8):  # restless eighth-note plucks, like rain on taut rope
            note = voicings[name][1 + (k * 2) % 3] + (12 if k % 4 == 3 else 0)
            sc.mix.add(s.pluck(note, 0.35, tone=1.6), sc.t(bar, k * 0.5), pan=-0.5 + (k % 4) * 0.33, gain=0.28, wet=0.3)
        sc.mix.add(s.bass(roots[name], 1.8 * sc.beat), sc.t(bar, 0), gain=0.7, wet=0.1)
        sc.mix.add(s.bass(roots[name], 1.6 * sc.beat), sc.t(bar, 2.5), gain=0.55, wet=0.1)
        sc.mix.add(s.kick(0.7), sc.t(bar, 0), wet=0.2)
        sc.mix.add(s.kick(0.5), sc.t(bar, 2.5), wet=0.2)
        sc.mix.add(s.snare(0.45), sc.t(bar, 1), wet=0.35)
        sc.mix.add(s.snare(0.45), sc.t(bar, 3), wet=0.35)
    melody = [
        (0, 0, 3, 74), (0, 3, 1, 72), (1, 0, 2, 69), (1, 2, 2, 70), (2, 0, 3, 72), (2, 3, 1, 74), (3, 0, 4, 69),
        (4, 0, 2, 77), (4, 2, 1, 76), (4, 3, 1, 74), (5, 0, 4, 70), (6, 0, 2, 67), (6, 2, 2, 70), (7, 0, 4, 73),
        (8, 0, 1, 74), (8, 1, 1, 76), (8, 2, 2, 77), (9, 0, 2, 81), (9, 2, 2, 79), (10, 0, 4, 76),
        (11, 0, 2, 72), (11, 2, 2, 74), (12, 0, 3, 77), (12, 3, 1, 76), (13, 0, 4, 74),
        (14, 0, 2, 70), (14, 2, 2, 69), (15, 0, 4, 69),
    ]
    sc.melody(melody, s.lead, gain=0.45, wet=0.4)
    sc.render("shoals_storm", 1.1, -20.0, extra=s.wind_bed(sc.seconds, 1500, 7000, (4, 9)) * 0.55)


# --- Kite Hill / Windmill Rise: "Kite Day" — G major, 120 bpm. Bright, bouncy and sunny. ----------

def meadow_kites() -> None:
    sc = Score(120, 4, 16)
    prog = ["G", "D", "Em", "C", "G", "D", "C", "D"]
    voicings = {"G": [55, 59, 62, 67], "D": [50, 57, 62, 66], "Em": [52, 59, 64, 67], "C": [48, 55, 60, 64]}
    roots = {"G": 43, "D": 38, "Em": 40, "C": 36}
    sc.chords(prog, voicings, bars_each=2, gain=0.4, wet=0.4)
    for bar in range(16):
        name = prog[bar // 2]
        v = voicings[name]
        for k, note in enumerate((v[0], v[2], v[1], v[2])):  # a strummed off-beat guitar
            sc.mix.add(s.pluck(note + 12, 0.4, tone=1.2), sc.t(bar, k + 0.5), pan=0.35, gain=0.3, wet=0.25)
        sc.mix.add(s.bass(roots[name], 0.9 * sc.beat), sc.t(bar, 0), gain=0.6, wet=0.1)
        sc.mix.add(s.bass(roots[name] + 7, 0.9 * sc.beat), sc.t(bar, 2), gain=0.5, wet=0.1)
        sc.mix.add(s.kick(0.5), sc.t(bar, 0), wet=0.15)
        sc.mix.add(s.snare(0.3), sc.t(bar, 2), wet=0.25)
        for off in (0.5, 1.5, 2.5, 3.5):
            sc.mix.add(s.shaker(0.6), sc.t(bar, off), pan=-0.4, wet=0.2)
    melody = [
        (0, 0, 1, 74), (0, 1, 1, 76), (0, 2, 2, 79), (1, 0, 1, 78), (1, 1, 1, 76), (1, 2, 2, 74),
        (2, 0, 1, 76), (2, 1, 0.5, 74), (2, 1.5, 0.5, 72), (2, 2, 2, 71), (3, 0, 4, 74),
        (4, 0, 1, 79), (4, 1, 1, 81), (4, 2, 2, 83), (5, 0, 1, 81), (5, 1, 1, 79), (5, 2, 2, 78),
        (6, 0, 1, 76), (6, 1, 1, 79), (6, 2, 1, 76), (6, 3, 1, 72), (7, 0, 4, 74),
        (8, 0, 2, 83), (8, 2, 1, 81), (8, 3, 1, 79), (9, 0, 4, 78), (10, 0, 1, 76), (10, 1, 1, 78),
        (10, 2, 2, 79), (11, 0, 4, 76), (12, 0, 1, 74), (12, 1, 1, 76), (12, 2, 2, 79),
        (13, 0, 2, 83), (13, 2, 2, 81), (14, 0, 1, 79), (14, 1, 1, 76), (14, 2, 2, 72), (15, 0, 4, 74),
    ]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.06, vibrato=0.2), gain=0.65, wet=0.35)
    sc.melody(melody, lambda n, d: s.bell(n, d, ratio=2.0, index=0.8), gain=0.2, wet=0.45, pan=-0.3, transpose=12)
    sc.render("meadow_kites", 0.9, extra=s.wind_bed(sc.seconds, 800, 3000, (3, 6)) * 0.2)


# --- Ferry Landing / Breezy Hollow: "Fireflies over the Barley" — F major, 66 bpm, 3/4. A lullaby. --

def meadow_dusk() -> None:
    sc = Score(66, 3, 24)
    prog = ["F", "Dm", "Bb", "C", "F", "Am", "Bb", "C"] * 3
    voicings = {"F": [53, 57, 60, 65], "Dm": [50, 57, 62, 65], "Bb": [46, 53, 58, 62], "C": [48, 55, 60, 64],
                "Am": [45, 52, 57, 60]}
    roots = {"F": 41, "Dm": 38, "Bb": 34, "C": 36, "Am": 33}
    sc.chords(prog, voicings, gain=0.5, wet=0.6)
    for bar, name in enumerate(prog):
        v = voicings[name]
        sc.mix.add(s.bass(roots[name], 2.8 * sc.beat), sc.t(bar, 0), gain=0.5, wet=0.2)
        for k, note in enumerate((v[1], v[2], v[3])):
            sc.mix.add(s.pluck(note + 12, 0.9, tone=0.8), sc.t(bar, k), pan=-0.3 + 0.3 * k, gain=0.22, wet=0.5)
    melody = [
        (0, 0, 2, 72), (0, 2, 1, 69), (1, 0, 3, 74), (2, 0, 2, 70), (2, 2, 1, 72), (3, 0, 3, 67),
        (4, 0, 1, 69), (4, 1, 1, 72), (4, 2, 1, 77), (5, 0, 3, 76), (6, 0, 2, 74), (6, 2, 1, 72), (7, 0, 3, 72),
    ]
    for rep, (voice, gain, tr) in enumerate(((lambda n, d: s.bell(n, d * 1.4, ratio=3.0, index=0.7), 0.45, 0),
                                            (lambda n, d: s.flute(n, d, breath=0.12, vibrato=0.15), 0.55, -12),
                                            (lambda n, d: s.bell(n, d * 1.4, ratio=2.0, index=0.5), 0.35, 12))):
        sc.melody(melody, voice, gain=gain, wet=0.55, transpose=tr, bar_offset=rep * 8)
    crickets = np.random.default_rng(12)
    for _ in range(40):
        sc.mix.add(s.bell(96 + crickets.integers(0, 3), 0.08, ratio=1.0, index=0.3),
                   float(crickets.uniform(0, sc.seconds - 0.2)), pan=float(crickets.uniform(-0.9, 0.9)), gain=0.06, wet=0.3)
    sc.render("meadow_dusk", 1.3, -21.0, extra=s.wind_bed(sc.seconds, 300, 1200, (1, 3)) * 0.25)


# --- Crystal Stair: "Glass Stair" — B minor, 96 bpm. Climbing arpeggios of cold bells. ------------

def glass_ice() -> None:
    sc = Score(96, 4, 16)
    prog = ["Bm", "G", "D", "A", "Bm", "G", "Em", "F#"]
    voicings = {"Bm": [47, 54, 59, 62], "G": [43, 50, 55, 59], "D": [50, 54, 57, 62], "A": [45, 52, 57, 61],
                "Em": [40, 47, 52, 55], "F#": [42, 49, 54, 58]}
    sc.chords(prog, voicings, bars_each=2, gain=0.55, wet=0.65)
    for bar in range(16):
        name = prog[bar // 2]
        tones = [n + 24 for n in voicings[name]] + [voicings[name][1] + 36]
        for i in range(8):  # always climbing, like the stair
            sc.mix.add(s.bell(tones[i % 5] + (12 if i >= 5 else 0) - 12, 0.6, ratio=3.5, index=1.2),
                       sc.t(bar, i * 0.5), pan=-0.6 + i * 0.17, gain=0.3, wet=0.55)
        sc.mix.add(s.bass(voicings[name][0] - 12, 3.6 * sc.beat), sc.t(bar, 0), gain=0.5, wet=0.2)
    melody = [
        (0, 0, 4, 78), (1, 0, 2, 76), (1, 2, 2, 74), (2, 0, 4, 74), (3, 0, 2, 73), (3, 2, 2, 76),
        (4, 0, 3, 78), (4, 3, 1, 81), (5, 0, 4, 79), (6, 0, 2, 76), (6, 2, 2, 74), (7, 0, 4, 73),
        (8, 0, 2, 83), (8, 2, 2, 81), (9, 0, 4, 79), (10, 0, 2, 78), (10, 2, 2, 81), (11, 0, 4, 76),
        (12, 0, 3, 78), (12, 3, 1, 79), (13, 0, 4, 76), (14, 0, 2, 74), (14, 2, 2, 73), (15, 0, 4, 71),
    ]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.14, vibrato=0.12), gain=0.6, wet=0.6, transpose=-12)
    sc.render("glass_ice", 1.5, extra=s.wind_bed(sc.seconds, 3000, 8000, (2, 4)) * 0.3)


# --- Lantern Grove / Moth Glade: "Paper Lanterns" — Db lydian, 72 bpm, 3/4. A music box at night. -

def glass_night() -> None:
    sc = Score(72, 3, 32)
    prog = ["Db", "Eb", "Fm", "Eb", "Db", "Bbm", "Gb", "Ab"] * 4
    voicings = {"Db": [49, 56, 61, 65], "Eb": [51, 58, 63, 67], "Fm": [53, 56, 60, 65], "Bbm": [46, 53, 58, 61],
                "Gb": [54, 58, 61, 66], "Ab": [44, 51, 56, 60]}
    roots = {"Db": 37, "Eb": 39, "Fm": 41, "Bbm": 34, "Gb": 42, "Ab": 32}
    sc.chords(prog, voicings, gain=0.45, wet=0.65)
    for bar, name in enumerate(prog):
        v = voicings[name]
        sc.mix.add(s.bass(roots[name], 2.6 * sc.beat), sc.t(bar, 0), gain=0.45, wet=0.25)
        for k, note in enumerate((v[1] + 24, v[3] + 12, v[2] + 24, v[3] + 24, v[2] + 24, v[3] + 12)):
            sc.mix.add(s.bell(note, 0.7, ratio=5.0, index=0.6), sc.t(bar, k * 0.5), pan=0.4 - 0.15 * k, gain=0.2, wet=0.5)
    melody = [
        (0, 0, 2, 77), (0, 2, 1, 79), (1, 0, 3, 80), (2, 0, 1, 79), (2, 1, 1, 77), (2, 2, 1, 75), (3, 0, 3, 73),
        (4, 0, 2, 77), (4, 2, 1, 80), (5, 0, 3, 82), (6, 0, 1, 80), (6, 1, 1, 79), (6, 2, 1, 77), (7, 0, 3, 75),
    ]
    for rep, (voice, gain, tr) in enumerate(((lambda n, d: s.bell(n, d * 1.2, ratio=3.5, index=0.9), 0.4, 0),
                                            (lambda n, d: s.flute(n, d, breath=0.1, vibrato=0.1), 0.5, -12),
                                            (lambda n, d: s.flute(n, d, breath=0.1, vibrato=0.1), 0.45, 0),
                                            (lambda n, d: s.bell(n, d * 1.2, ratio=2.0, index=0.5), 0.35, -12))):
        sc.melody(melody, voice, gain=gain, wet=0.6, transpose=tr, bar_offset=rep * 8)
    sc.render("glass_night", 1.4, -21.0, extra=s.wind_bed(sc.seconds, 1500, 5000, (1, 3)) * 0.2)


# --- Aurora Deep: "Northern Hush" — F# minor, 60 bpm. Vast slow pads under the aurora. -----------

def glass_aurora() -> None:
    sc = Score(60, 4, 12)
    prog = ["F#m", "D", "A", "E", "F#m", "Bm"]
    voicings = {"F#m": [42, 49, 54, 57, 61], "D": [38, 45, 50, 54, 57], "A": [45, 52, 57, 61, 64],
                "E": [40, 47, 52, 56, 59], "Bm": [47, 54, 59, 62, 66]}
    sc.chords(prog, voicings, voice=lambda n, d: s.pad(n, d, bright=4.0, detune=0.18), bars_each=2, gain=0.75, wet=0.7)
    melody = [(0, 2, 2, 73), (1, 0, 4, 76), (2, 2, 2, 74), (3, 0, 4, 73), (4, 2, 2, 69), (5, 0, 4, 71),
              (6, 2, 2, 73), (7, 0, 4, 78), (8, 2, 2, 76), (9, 0, 4, 73), (10, 2, 2, 71), (11, 0, 4, 69)]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.2, vibrato=0.08), gain=0.5, wet=0.75)
    sc.melody(melody, lambda n, d: s.bell(n, d, ratio=1.41, index=0.7), gain=0.2, wet=0.8, transpose=12, pan=0.4)
    sc.render("glass_aurora", 1.8, -22.0, extra=s.wind_bed(sc.seconds, 200, 1200, (1, 2)) * 0.4)


# --- Deepwood: "Under the Old Trees" — G dorian, 96 bpm, 6/8 feel. A walking folk tune: plucked
# strings, a wooden flute, soft hand drums, birdsong-like bell trills. ------------------------------

def deepwood() -> None:
    sc = Score(96, 6, 16)
    sc.beat = 60.0 / 96 / 2  # eighth notes: six to a bar
    sc.seconds = sc.bars * sc.bpb * sc.beat
    sc.mix = s.Mix(sc.seconds)
    prog = ["Gm", "F", "C", "Gm", "Gm", "Bb", "F", "D"]
    voicings = {"Gm": [55, 58, 62, 67], "F": [53, 57, 60, 65], "C": [55, 60, 64, 67], "Bb": [53, 58, 62, 65], "D": [54, 57, 62, 66]}
    roots = {"Gm": 43, "F": 41, "C": 36, "Bb": 46, "D": 38}
    sc.chords(prog, voicings, bars_each=2, gain=0.4, wet=0.55)
    for bar in range(16):
        name = prog[bar // 2]
        v = voicings[name]
        for k, note in enumerate((v[0], v[2], v[3], v[1] + 12, v[3], v[2])):  # a lilting arpeggio
            sc.mix.add(s.pluck(note, 0.8, tone=0.9), sc.t(bar, k), pan=-0.35 + 0.14 * k, gain=0.34, wet=0.35)
        sc.mix.add(s.bass(roots[name], 2.8 * sc.beat), sc.t(bar, 0), gain=0.55, wet=0.15)
        sc.mix.add(s.bass(roots[name] + 7, 2.0 * sc.beat), sc.t(bar, 3), gain=0.35, wet=0.15)
        sc.mix.add(s.kick(0.5), sc.t(bar, 0), gain=0.5, wet=0.2)
        sc.mix.add(s.kick(0.35), sc.t(bar, 3), gain=0.4, wet=0.2)
        for off in (2, 5):
            sc.mix.add(s.shaker(0.6), sc.t(bar, off), pan=0.35, gain=0.6, wet=0.25)
    melody = [  # (bar, eighth, eighths long, note)
        (0, 0, 2, 74), (0, 2, 1, 72), (0, 3, 3, 70), (1, 0, 2, 69), (1, 2, 1, 70), (1, 3, 3, 67),
        (2, 0, 2, 72), (2, 2, 1, 74), (2, 3, 3, 76), (3, 0, 6, 74),
        (4, 0, 2, 79), (4, 2, 1, 77), (4, 3, 3, 74), (5, 0, 2, 72), (5, 2, 1, 74), (5, 3, 3, 70),
        (6, 0, 2, 69), (6, 2, 1, 70), (6, 3, 2, 72), (6, 5, 1, 69), (7, 0, 6, 66),
        (8, 0, 2, 67), (8, 2, 1, 70), (8, 3, 3, 74), (9, 0, 2, 77), (9, 2, 1, 76), (9, 3, 3, 74),
        (10, 0, 2, 72), (10, 2, 1, 76), (10, 3, 3, 79), (11, 0, 6, 77),
        (12, 0, 2, 74), (12, 2, 1, 77), (12, 3, 3, 82), (13, 0, 2, 81), (13, 2, 1, 79), (13, 3, 3, 77),
        (14, 0, 2, 74), (14, 2, 1, 72), (14, 3, 2, 69), (14, 5, 1, 66), (15, 0, 6, 67),
    ]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.14, vibrato=0.12), gain=0.62, wet=0.4)
    for bar in (3, 7, 11, 15):  # birdsong trills at the ends of phrases
        for k in range(4):
            sc.mix.add(s.bell(91 + (k % 2) * 2, 0.15, ratio=2.0, index=0.6), sc.t(bar, 3 + k * 0.4), pan=0.6, gain=0.18, wet=0.6)
    sc.render("deepwood", 1.1, extra=s.wind_bed(sc.seconds, 300, 1400, (2, 5)) * 0.3)


# --- Mossbell: "Lanterns in the Branches" — F major, 84 bpm, 3/4. A warm village waltz. -------

def mossbell() -> None:
    sc = Score(84, 3, 32)
    prog = ["F", "C", "Dm", "Bb", "F", "Gm", "C", "C", "F", "Am", "Bb", "F", "Gm", "C", "F", "F"]
    voicings = {"F": [53, 57, 60, 65], "C": [52, 55, 60, 64], "Dm": [50, 57, 62, 65], "Bb": [50, 53, 58, 62],
                "Gm": [50, 55, 58, 62], "Am": [52, 57, 60, 64]}
    roots = {"F": 41, "C": 36, "Dm": 38, "Bb": 46, "Gm": 43, "Am": 45}
    full = prog + prog
    sc.chords(full, voicings, gain=0.4, wet=0.55)
    for bar, name in enumerate(full):
        v = voicings[name]
        sc.mix.add(s.bass(roots[name], 0.9 * sc.beat), sc.t(bar, 0), gain=0.6, wet=0.15)
        for k in (1, 2):  # oom-pah-pah
            sc.mix.add(s.pluck(v[1] + 12, 0.4, tone=0.8), sc.t(bar, k), pan=-0.3, gain=0.24, wet=0.3)
            sc.mix.add(s.pluck(v[3], 0.4, tone=0.8), sc.t(bar, k), pan=0.3, gain=0.2, wet=0.3)
    melody = [
        (0, 0, 2, 72), (0, 2, 1, 74), (1, 0, 1, 76), (1, 1, 2, 72), (2, 0, 2, 74), (2, 2, 1, 69), (3, 0, 3, 70),
        (4, 0, 1, 69), (4, 1, 1, 70), (4, 2, 1, 72), (5, 0, 2, 74), (5, 2, 1, 72), (6, 0, 3, 72), (7, 0, 3, 67),
        (8, 0, 2, 77), (8, 2, 1, 76), (9, 0, 2, 76), (9, 2, 1, 72), (10, 0, 2, 74), (10, 2, 1, 70), (11, 0, 3, 72),
        (12, 0, 1, 70), (12, 1, 1, 69), (12, 2, 1, 67), (13, 0, 2, 72), (13, 2, 1, 70), (14, 0, 3, 69), (15, 0, 3, 65),
    ]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.1, vibrato=0.14), gain=0.6, wet=0.45)
    sc.melody(melody, lambda n, d: s.bell(n, d * 1.2, ratio=3.5, index=0.8), gain=0.4, wet=0.5, transpose=12, bar_offset=16)
    sc.melody(melody, lambda n, d: s.pluck(n, d * 0.9, tone=1.0), gain=0.35, wet=0.4, bar_offset=16, pan=-0.2)
    sc.render("mossbell", 1.2, extra=s.wind_bed(sc.seconds, 300, 1200, (2, 4)) * 0.2)


# --- Glowcap Hollow: "Spores and Starlight" — E minor, 66 bpm. Slow bells over a deep drone. ----

def deep_glow() -> None:
    sc = Score(66, 4, 16)
    prog = ["Em", "C", "Am", "B"]
    voicings = {"Em": [40, 47, 52, 55, 59], "C": [36, 48, 52, 55, 60], "Am": [45, 52, 57, 60, 64], "B": [47, 54, 59, 63, 66]}
    sc.chords(prog * 2, voicings, voice=lambda n, d: s.pad(n, d, bright=3.0, detune=0.2), bars_each=2, gain=0.6, wet=0.7)
    rng = np.random.default_rng(11)
    scale = [64, 66, 67, 71, 74, 76, 79, 83]
    for bar in range(16):
        for k in range(6):  # drifting spore-bells, sparse and random but fixed
            if rng.random() < 0.55:
                sc.mix.add(s.bell(int(rng.choice(scale)) + 12, 1.5, ratio=3.5, index=0.7), sc.t(bar, k * 0.66),
                           pan=float(rng.uniform(-0.7, 0.7)), gain=0.18, wet=0.7)
    melody = [(0, 0, 3, 71), (1, 0, 4, 67), (2, 0, 2, 69), (2, 2, 2, 71), (3, 0, 4, 66),
              (4, 0, 3, 76), (5, 0, 4, 74), (6, 0, 2, 72), (6, 2, 2, 71), (7, 0, 4, 71)]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.18, vibrato=0.1), gain=0.45, wet=0.7)
    sc.melody(melody, lambda n, d: s.bell(n, d, ratio=2.0, index=0.5), gain=0.3, wet=0.75, bar_offset=8, transpose=12)
    sc.render("deep_glow", 1.6, -21.5, extra=s.wind_bed(sc.seconds, 150, 900, (1, 3)) * 0.35)



# --- Sunfall Isles: "Warm Wind over the Reef" — C major, 112 bpm. A breezy calypso-style tune: steel
# pan melody over a marimba ostinato, a bouncing bass, shakers and offbeat claps. --------------------

def sunfall() -> None:
    sc = Score(112, 4, 16)
    prog = ["C", "F", "G", "C", "Am", "F", "G7", "C"]
    voicings = {"C": [52, 55, 60, 64], "F": [53, 57, 60, 65], "G": [50, 55, 59, 62], "Am": [52, 57, 60, 64],
                "G7": [53, 55, 59, 62]}
    roots = {"C": 36, "F": 41, "G": 43, "Am": 45, "G7": 43}
    sc.chords(prog * 2, voicings, voice=lambda n, d: s.pad(n, d, bright=4.0, detune=0.1), gain=0.22, wet=0.5)
    for bar in range(16):
        name = (prog * 2)[bar]
        v = voicings[name]
        for k, note in enumerate((v[0], v[2], v[3], v[2], v[1] + 12, v[2], v[3], v[2])):  # marimba eighths
            sc.mix.add(s.marimba(note + 12, 0.3), sc.t(bar, k * 0.5), pan=-0.3, gain=0.3, wet=0.25)
        r = roots[name]
        for beat, off in ((0, 0), (1.5, 7), (2, 12), (3, 7), (3.5, 0)):  # bouncing bass
            sc.mix.add(s.bass(r + off, 0.4 * sc.beat), sc.t(bar, beat), gain=0.5, wet=0.1)
        sc.mix.add(s.kick(0.55), sc.t(bar, 0), gain=0.5, wet=0.15)
        sc.mix.add(s.kick(0.4), sc.t(bar, 2.5), gain=0.4, wet=0.15)
        for k in range(8):
            sc.mix.add(s.shaker(0.5 + 0.3 * (k % 2)), sc.t(bar, k * 0.5), pan=0.4, gain=0.45, wet=0.2)
        for beat in (1, 3):
            sc.mix.add(s.snare(0.35), sc.t(bar, beat), pan=-0.1, gain=0.3, wet=0.3)
    melody = [
        (0, 0, 1, 76), (0, 1, 0.5, 77), (0, 1.5, 1.5, 79), (0, 3, 1, 76), (1, 0, 1.5, 77), (1, 1.5, 0.5, 76), (1, 2, 2, 72),
        (2, 0, 1, 74), (2, 1, 0.5, 76), (2, 1.5, 1.5, 77), (2, 3, 1, 74), (3, 0, 4, 72),
        (4, 0, 1, 72), (4, 1, 0.5, 74), (4, 1.5, 1.5, 76), (4, 3, 1, 72), (5, 0, 1.5, 77), (5, 1.5, 0.5, 79), (5, 2, 2, 81),
        (6, 0, 1, 79), (6, 1, 0.5, 77), (6, 1.5, 1.5, 74), (6, 3, 1, 71), (7, 0, 4, 72),
    ]
    sc.melody(melody, lambda n, d: s.steel_pan(n, d), gain=0.75, wet=0.35)
    sc.melody(melody, lambda n, d: s.steel_pan(n, d), gain=0.6, wet=0.35, transpose=12, bar_offset=8, pan=0.2)
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.08, vibrato=0.15), gain=0.4, wet=0.4, bar_offset=8)
    sc.render("sunfall", 1.0, extra=s.wind_bed(sc.seconds, 400, 2400, (3, 6)) * 0.25)


# --- Coralcove: "Hammock Afternoon" — F major, 88 bpm. A lazy town tune: plucked strings strumming
# offbeats, marimba melody, soft bells; the sound of surf underneath. -----------------------------

def coralcove() -> None:
    sc = Score(88, 4, 16)
    prog = ["F", "Dm", "Bb", "C", "F", "Am", "Bb", "C"]
    voicings = {"F": [53, 57, 60, 65], "Dm": [50, 57, 62, 65], "Bb": [50, 53, 58, 62], "C": [52, 55, 60, 64],
                "Am": [52, 57, 60, 64]}
    roots = {"F": 41, "Dm": 38, "Bb": 46, "C": 36, "Am": 45}
    full = prog * 2
    for bar, name in enumerate(full):
        v = voicings[name]
        sc.mix.add(s.bass(roots[name], 1.6 * sc.beat), sc.t(bar, 0), gain=0.55, wet=0.15)
        sc.mix.add(s.bass(roots[name] + 7, 0.8 * sc.beat), sc.t(bar, 2), gain=0.35, wet=0.15)
        for beat in (0.5, 1.5, 2.5, 3.5):  # offbeat strums
            for j, note in enumerate(v):
                sc.mix.add(s.pluck(note + 12, 0.25, tone=0.7), sc.t(bar, beat + j * 0.02), pan=-0.4 + j * 0.25, gain=0.13, wet=0.3)
        sc.mix.add(s.shaker(0.4), sc.t(bar, 1), pan=0.5, gain=0.35, wet=0.3)
        sc.mix.add(s.shaker(0.4), sc.t(bar, 3), pan=0.5, gain=0.35, wet=0.3)
    melody = [
        (0, 0, 1.5, 72), (0, 1.5, 0.5, 74), (0, 2, 2, 77), (1, 0, 1, 76), (1, 1, 1, 74), (1, 2, 2, 69),
        (2, 0, 1.5, 70), (2, 1.5, 0.5, 72), (2, 2, 2, 74), (3, 0, 3, 72), (3, 3, 1, 67),
        (4, 0, 1.5, 72), (4, 1.5, 0.5, 74), (4, 2, 2, 77), (5, 0, 1, 79), (5, 1, 1, 77), (5, 2, 2, 76),
        (6, 0, 1, 74), (6, 1, 1, 72), (6, 2, 2, 70), (7, 0, 4, 72),
    ]
    sc.melody(melody, lambda n, d: s.marimba(n, d), gain=0.75, wet=0.35)
    sc.melody(melody, lambda n, d: s.bell(n, d, ratio=2.0, index=0.6), gain=0.35, wet=0.5, transpose=12, bar_offset=8)
    sc.melody(melody, lambda n, d: s.marimba(n, d), gain=0.6, wet=0.35, bar_offset=8)
    surf = s.wind_bed(sc.seconds, 200, 1800, (2, 4)) * 0.45
    sc.render("coralcove", 1.1, extra=surf)


# --- Sunfall dusk: "Coral Lanterns" — A minor, 72 bpm. Slow steel pan and bells over a warm pad. --

def sun_dusk() -> None:
    sc = Score(72, 4, 16)
    prog = ["Am", "F", "C", "G"]
    voicings = {"Am": [45, 52, 57, 60, 64], "F": [41, 53, 57, 60, 65], "C": [48, 52, 55, 60, 64], "G": [43, 50, 55, 59, 62]}
    sc.chords(prog * 2, voicings, voice=lambda n, d: s.pad(n, d, bright=3.5, detune=0.16), bars_each=2, gain=0.5, wet=0.65)
    for bar in range(16):
        name = prog[(bar // 2) % 4]
        v = voicings[name]
        for k, note in enumerate((v[1], v[2], v[3], v[4])):
            sc.mix.add(s.marimba(note + 12, 0.5), sc.t(bar, k), pan=-0.4 + k * 0.25, gain=0.22, wet=0.45)
    melody = [(0, 0, 2, 76), (0, 2, 2, 72), (1, 0, 4, 69), (2, 0, 2, 72), (2, 2, 2, 76), (3, 0, 4, 74),
              (4, 0, 2, 79), (4, 2, 2, 76), (5, 0, 4, 72), (6, 0, 2, 74), (6, 2, 2, 71), (7, 0, 4, 69)]
    sc.melody(melody, lambda n, d: s.steel_pan(n, d), gain=0.6, wet=0.6)
    sc.melody(melody, lambda n, d: s.bell(n, d, ratio=2.0, index=0.5), gain=0.3, wet=0.7, bar_offset=8, transpose=12)
    sc.melody(melody, lambda n, d: s.steel_pan(n, d), gain=0.5, wet=0.6, bar_offset=8)
    sc.render("sun_dusk", 1.5, -21.0, extra=s.wind_bed(sc.seconds, 200, 1500, (2, 3)) * 0.35)



# --- Sandsea: "Caravan Road" — E Phrygian dominant (the bright-and-dark desert scale), 104 bpm.
# Oud riffs over a frame-drum groove, a drone and a flute that answers. ---------------------------
def sandsea() -> None:
    sc = Score(104, 4, 16)
    drone = [40, 47, 52]
    for bar in range(0, 16, 4):
        for j, n in enumerate(drone):
            sc.mix.add(s.pad(n, 4 * 4 * sc.beat, bright=3.0, detune=0.08), sc.t(bar), pan=-0.4 + j * 0.4, gain=0.28, wet=0.5)
    for bar in range(16):
        for beat, slap, g in ((0, False, 0.9), (1, True, 0.6), (1.5, True, 0.4), (2, False, 0.7), (2.5, False, 0.5), (3, True, 0.7)):
            sc.mix.add(s.frame_drum(g, slap), sc.t(bar, beat), pan=0.25 if slap else -0.1, gain=0.6, wet=0.2)
        for k in range(8):
            sc.mix.add(s.shaker(0.4 + 0.3 * (k % 2)), sc.t(bar, k * 0.5), pan=0.5, gain=0.35, wet=0.2)
        sc.mix.add(s.bass(28 if bar % 4 != 3 else 29, 1.5 * sc.beat), sc.t(bar), gain=0.5, wet=0.1)
    riff = [(0, 0, 0.5, 64), (0, 0.5, 0.5, 65), (0, 1, 0.5, 68), (0, 1.5, 0.5, 65), (0, 2, 1, 64), (0, 3, 0.5, 62), (0, 3.5, 0.5, 64),
            (1, 0, 0.5, 65), (1, 0.5, 0.5, 64), (1, 1, 2, 64)]
    for rep in range(0, 16, 2):
        sc.melody(riff, lambda n, d: s.oud(n, d), gain=0.55, wet=0.3, bar_offset=rep, pan=-0.2)
    melody = [(0, 0, 1.5, 76), (0, 1.5, 0.5, 77), (0, 2, 2, 80), (1, 0, 1, 81), (1, 1, 1, 80), (1, 2, 2, 77),
              (2, 0, 1.5, 76), (2, 1.5, 0.5, 74), (2, 2, 2, 72), (3, 0, 4, 76),
              (4, 0, 1, 81), (4, 1, 1, 83), (4, 2, 2, 84), (5, 0, 1, 83), (5, 1, 1, 81), (5, 2, 2, 80),
              (6, 0, 1, 77), (6, 1, 1, 76), (6, 2, 2, 74), (7, 0, 4, 76)]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.1, vibrato=0.35), gain=0.5, wet=0.45, bar_offset=4)
    sc.melody(melody, lambda n, d: s.oud(n, d), gain=0.45, wet=0.35, bar_offset=8, transpose=-12, pan=0.3)
    sc.render("sandsea", 1.2, extra=s.wind_bed(sc.seconds, 300, 1400, (2, 5)) * 0.35)


# --- Dunehaven: "Lantern Market" — A Phrygian dominant, 92 bpm. A busy, friendly market: oud
# strums, hand claps of the frame drum, bells from the stalls. ------------------------------------
def dunehaven() -> None:
    sc = Score(92, 4, 16)
    prog = ["A", "Bb", "A", "Gm", "A", "Bb", "Gm", "A"]
    voicings = {"A": [45, 52, 57, 61], "Bb": [46, 53, 58, 62], "Gm": [43, 50, 55, 58]}
    full = prog * 2
    for bar, name in enumerate(full):
        v = voicings[name]
        sc.mix.add(s.bass(v[0] - 12, 1.8 * sc.beat), sc.t(bar), gain=0.5, wet=0.15)
        for beat in (0, 1.5, 2, 3):
            for j, note in enumerate(v[1:]):
                sc.mix.add(s.oud(note + 12, 0.25), sc.t(bar, beat + j * 0.015), pan=-0.3 + j * 0.3, gain=0.16, wet=0.3)
        sc.mix.add(s.frame_drum(0.8), sc.t(bar, 0), gain=0.55, wet=0.2)
        sc.mix.add(s.frame_drum(0.6, True), sc.t(bar, 1), pan=0.3, gain=0.5, wet=0.25)
        sc.mix.add(s.frame_drum(0.6), sc.t(bar, 2.5), gain=0.45, wet=0.2)
        sc.mix.add(s.frame_drum(0.7, True), sc.t(bar, 3), pan=0.3, gain=0.5, wet=0.25)
    melody = [(0, 0, 1, 69), (0, 1, 1, 70), (0, 2, 2, 73), (1, 0, 1, 74), (1, 1, 1, 73), (1, 2, 2, 70),
              (2, 0, 1.5, 69), (2, 1.5, 0.5, 70), (2, 2, 2, 73), (3, 0, 2, 74), (3, 2, 2, 70),
              (4, 0, 1, 76), (4, 1, 1, 74), (4, 2, 2, 73), (5, 0, 1, 74), (5, 1, 1, 73), (5, 2, 2, 70),
              (6, 0, 1, 70), (6, 1, 1, 69), (6, 2, 2, 67), (7, 0, 4, 69)]
    sc.melody(melody, lambda n, d: s.oud(n, d), gain=0.7, wet=0.35)
    sc.melody(melody, lambda n, d: s.bell(n, d, ratio=2.0, index=0.6), gain=0.3, wet=0.5, transpose=12, bar_offset=8)
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.08, vibrato=0.3), gain=0.4, wet=0.4, bar_offset=8)
    sc.render("dunehaven", 1.1, extra=s.wind_bed(sc.seconds, 250, 1200, (2, 4)) * 0.25)


# --- Sandsea night: "Starfall Ruins" — D minor, 66 bpm. Wide cold pads, slow bells and a lonely
# flute under the desert stars. -----------------------------------------------------------------
def sand_night() -> None:
    sc = Score(66, 4, 16)
    prog = ["Dm", "Eb", "Dm", "C"]
    voicings = {"Dm": [38, 50, 57, 62, 65], "Eb": [39, 51, 58, 63, 67], "C": [36, 48, 55, 60, 64]}
    sc.chords(prog * 2, voicings, voice=lambda n, d: s.pad(n, d, bright=2.5, detune=0.18), bars_each=2, gain=0.5, wet=0.7)
    for bar in range(16):
        v = voicings[prog[(bar // 2) % 4]]
        for k, note in enumerate((v[2], v[3], v[4], v[3])):
            sc.mix.add(s.bell(note + 12, 1.2, ratio=3.0, index=0.8), sc.t(bar, k), pan=-0.5 + k * 0.3, gain=0.12, wet=0.7)
        if bar % 2 == 0:
            sc.mix.add(s.frame_drum(0.5), sc.t(bar), gain=0.35, wet=0.5)
    melody = [(0, 0, 3, 74), (0, 3, 1, 75), (1, 0, 4, 74), (2, 0, 2, 77), (2, 2, 2, 75), (3, 0, 4, 72),
              (4, 0, 3, 74), (4, 3, 1, 69), (5, 0, 4, 70), (6, 0, 2, 69), (6, 2, 2, 67), (7, 0, 4, 62)]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.12, vibrato=0.3), gain=0.55, wet=0.65, bar_offset=2)
    sc.melody(melody, lambda n, d: s.oud(n, d), gain=0.4, wet=0.6, bar_offset=8, transpose=-12)
    sc.render("sand_night", 1.6, -21.0, extra=s.wind_bed(sc.seconds, 150, 900, (2, 3)) * 0.4)


# --- Frostpeak: "Powder Morning" — D major, 100 bpm. Bright and crisp: bells and plucks over a
# walking bass, sleigh-bell jingles, a flute tune that skips like boots in fresh snow. -------------
def frostpeak() -> None:
    sc = Score(100, 4, 16)
    prog = ["D", "G", "Bm", "A", "D", "G", "Em", "A"]
    voicings = {"D": [50, 54, 57, 62], "G": [50, 55, 59, 62], "Bm": [50, 54, 59, 62], "A": [49, 52, 57, 61],
                "Em": [52, 55, 59, 64]}
    roots = {"D": 38, "G": 43, "Bm": 47, "A": 45, "Em": 40}
    full = prog * 2
    sc.chords(full, voicings, voice=lambda n, d: s.pad(n, d, bright=5.0, detune=0.08), gain=0.2, wet=0.55)
    for bar, name in enumerate(full):
        v = voicings[name]
        for k in range(4):
            sc.mix.add(s.bass(roots[name] + (0, 7, 12, 7)[k], 0.8 * sc.beat), sc.t(bar, k), gain=0.45, wet=0.12)
        for k, note in enumerate((v[1], v[2], v[3], v[2] + 12, v[3], v[2], v[1] + 12, v[3])):
            sc.mix.add(s.pluck(note + 12, 0.25, tone=1.1), sc.t(bar, k * 0.5), pan=-0.35, gain=0.18, wet=0.35)
        for beat in (0.5, 1.5, 2.5, 3.5):
            sc.mix.add(s.jingle(0.5), sc.t(bar, beat), pan=0.45, gain=0.5, wet=0.35)
        sc.mix.add(s.kick(0.4), sc.t(bar, 0), gain=0.45, wet=0.15)
        sc.mix.add(s.snare(0.25), sc.t(bar, 2), gain=0.3, wet=0.35)
    melody = [(0, 0, 1, 74), (0, 1, 0.5, 76), (0, 1.5, 1.5, 78), (0, 3, 1, 81), (1, 0, 2, 79), (1, 2, 2, 74),
              (2, 0, 1, 78), (2, 1, 0.5, 79), (2, 1.5, 1.5, 81), (2, 3, 1, 78), (3, 0, 4, 76),
              (4, 0, 1, 74), (4, 1, 0.5, 76), (4, 1.5, 1.5, 78), (4, 3, 1, 81), (5, 0, 2, 83), (5, 2, 2, 79),
              (6, 0, 1, 78), (6, 1, 1, 76), (6, 2, 2, 79), (7, 0, 4, 74)]
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.06, vibrato=0.2), gain=0.55, wet=0.4)
    sc.melody(melody, lambda n, d: s.bell(n, d, ratio=3.5, index=1.2), gain=0.35, wet=0.5, transpose=12, bar_offset=8)
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.06, vibrato=0.2), gain=0.45, wet=0.4, bar_offset=8)
    sc.render("frostpeak", 1.3, extra=s.wind_bed(sc.seconds, 500, 3000, (3, 7)) * 0.2)


# --- Hollowfrost: "Fireside" — F major, 76 bpm, a slow waltz. Warm music-box bells, plucked strings
# and a soft pad, like a lit cabin while snow falls outside. --------------------------------------
def hollowfrost() -> None:
    sc = Score(76, 3, 16)
    prog = ["F", "Dm", "Bb", "C", "F", "Am", "Bb", "C"]
    voicings = {"F": [53, 57, 60, 65], "Dm": [50, 57, 62, 65], "Bb": [50, 53, 58, 62], "C": [52, 55, 60, 64],
                "Am": [52, 57, 60, 64]}
    roots = {"F": 41, "Dm": 38, "Bb": 46, "C": 36, "Am": 45}
    full = prog * 2
    sc.chords(full, voicings, voice=lambda n, d: s.pad(n, d, bright=3.0, detune=0.1), gain=0.3, wet=0.6)
    for bar, name in enumerate(full):
        v = voicings[name]
        sc.mix.add(s.bass(roots[name], 1.6 * sc.beat), sc.t(bar, 0), gain=0.5, wet=0.2)
        for beat in (1, 2):
            for j, note in enumerate(v[1:]):
                sc.mix.add(s.pluck(note + 12, 0.4, tone=0.8), sc.t(bar, beat + j * 0.02), pan=-0.3 + j * 0.3, gain=0.13, wet=0.4)
    melody = [(0, 0, 2, 77), (0, 2, 1, 76), (1, 0, 3, 74), (2, 0, 1, 74), (2, 1, 1, 76), (2, 2, 1, 77), (3, 0, 3, 79),
              (4, 0, 2, 81), (4, 2, 1, 79), (5, 0, 3, 76), (6, 0, 1, 74), (6, 1, 1, 72), (6, 2, 1, 70), (7, 0, 3, 72)]
    sc.melody(melody, lambda n, d: s.bell(n, d, ratio=4.0, index=0.9), gain=0.5, wet=0.55)
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.08, vibrato=0.25), gain=0.45, wet=0.5, bar_offset=8)
    sc.melody(melody, lambda n, d: s.bell(n, d, ratio=4.0, index=0.9), gain=0.3, wet=0.6, bar_offset=8, transpose=12)
    sc.render("hollowfrost", 1.4, -21.0, extra=s.wind_bed(sc.seconds, 200, 1200, (2, 4)) * 0.3)


# --- Frostpeak summit: "The Cold Light" — B minor, 70 bpm. Low drones, a slow heavy pulse and
# icy bells: the thief's tower is near. ------------------------------------------------------------
def frost_summit() -> None:
    sc = Score(70, 4, 16)
    prog = ["Bm", "G", "Em", "F#"]
    voicings = {"Bm": [35, 47, 54, 59, 62], "G": [31, 43, 55, 59, 62], "Em": [28, 40, 55, 59, 64], "F#": [30, 42, 54, 58, 61]}
    sc.chords(prog * 2, voicings, voice=lambda n, d: s.pad(n, d, bright=2.5, detune=0.2), bars_each=2, gain=0.55, wet=0.7)
    for bar in range(16):
        sc.mix.add(s.kick(0.6), sc.t(bar, 0), gain=0.5, wet=0.4)
        sc.mix.add(s.kick(0.35), sc.t(bar, 2.5), gain=0.4, wet=0.4)
        v = voicings[prog[(bar // 2) % 4]]
        for k, note in enumerate((v[2], v[3], v[4], v[3])):
            sc.mix.add(s.bell(note + 12, 1.0, ratio=3.5, index=1.6), sc.t(bar, k), pan=-0.5 + k * 0.33, gain=0.1, wet=0.7)
    melody = [(0, 0, 3, 71), (0, 3, 1, 73), (1, 0, 4, 74), (2, 0, 2, 76), (2, 2, 2, 74), (3, 0, 4, 73),
              (4, 0, 3, 71), (4, 3, 1, 69), (5, 0, 4, 67), (6, 0, 2, 66), (6, 2, 2, 69), (7, 0, 4, 71)]
    sc.melody(melody, lambda n, d: s.lead(n, d), gain=0.35, wet=0.6, bar_offset=4)
    sc.melody(melody, lambda n, d: s.flute(n, d, breath=0.12, vibrato=0.3), gain=0.45, wet=0.7, bar_offset=8, transpose=-12)
    sc.render("frost_summit", 1.7, -21.0, extra=s.wind_bed(sc.seconds, 300, 2500, (2, 5)) * 0.45)


TRACKS = {
    "frostpeak": frostpeak,
    "hollowfrost": hollowfrost,
    "frost_summit": frost_summit,
    "sandsea": sandsea,
    "dunehaven": dunehaven,
    "sand_night": sand_night,
    "deepwood": deepwood,
    "mossbell": mossbell,
    "deep_glow": deep_glow,
    "sunfall": sunfall,
    "coralcove": coralcove,
    "sun_dusk": sun_dusk,
    "rope_shoals": rope_shoals,
    "windlight": windlight,
    "windlight_meadows": windlight_meadows,
    "glass_wood": glass_wood,
    "prism_hollow": prism_hollow,
    "under_clouds": under_clouds,
    "silent_tower": silent_tower,
    "boss_anchor_warden": boss_anchor_warden,
    "boss_prism_warden": boss_prism_warden,
    "boss_galebrow": boss_galebrow,
    "boss_hollowhart": boss_hollowhart,
    "boss_coralback": boss_coralback,
    "boss_sunscarab": boss_sunscarab,
    "boss_rimeback": boss_rimeback,
    "shoals_storm": shoals_storm,
    "meadow_kites": meadow_kites,
    "meadow_dusk": meadow_dusk,
    "glass_ice": glass_ice,
    "glass_night": glass_night,
    "glass_aurora": glass_aurora,
}

if __name__ == "__main__":
    for name in sys.argv[1:] or TRACKS:
        TRACKS[name]()
