"""Draws the 2nd-job (path) skill icons (96x96), in the same style as tools/art/draw_skills.py: a rounded tile in
the class colour with a gold rim. Ids match tools/data/build_path_skills.py.

Writes assets/skills/<skill id>.png.
Run:  python3 tools/art/draw_path_skills.py
"""
from __future__ import annotations

import math

import numpy as np

from draw_characters import OUTLINE, part
from draw_skills import ROOT, STEEL, STEEL_HI, STEEL_SH, arc, arrow, blade_shape, ink_drop, tile
from paint import Paint, bezier, mix, rgb, smooth_closed

LIGHT = rgb("fff2b8")


def _ring(p: Paint, cx: float, cy: float, r: float, w: float) -> np.ndarray:
    return np.clip(p.ellipse(cx, cy, r, r) - p.ellipse(cx, cy, r - w, r - w), 0.0, 1.0)


def _shield(p: Paint, cx: float, cy: float, k: float = 1.0, glow: bool = False) -> None:
    pts = [(cx - 22 * k, cy - 26 * k), (cx, cy - 32 * k), (cx + 22 * k, cy - 26 * k), (cx + 20 * k, cy + 6 * k),
           (cx, cy + 32 * k), (cx - 20 * k, cy + 6 * k)]
    shield = p.poly(smooth_closed(pts, 8, 0.6))
    if glow:
        p.glow(shield, rgb("ffe7a0", 0.9), 6)
    part(p, shield, rgb("c9d2e0"), rgb("7a8aa8"), rgb("ffffff"), ink=1.6, sd=(4, 4), hd=(-2, -2))
    lamp = p.ellipse(cx, cy - 4 * k, 9 * k, 11 * k)
    p.glow(lamp, rgb("ffd27a", 0.9), 5)
    part(p, lamp, rgb("ffe08a"), rgb("e09a2a"), LIGHT, ink=1.2, sd=(1.5, 1.5))


def _rays(p: Paint, cx: float, cy: float, r0: float, r1: float, n: int, colour: tuple, w: float = 4) -> None:
    for k in range(n):
        a = k * 2 * math.pi / n
        m = p.tapered([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], w, 1)
        p.glow(m, colour[:3] + (0.6,), 2)
        p.fill(m, colour)


def _big_blade(p: Paint, base: tuple, tip: tuple) -> None:
    blade_shape(p, base, tip, 7)


def _kite(p: Paint, cx: float, cy: float, s: float, colour: tuple) -> None:
    kite = p.poly([(cx, cy - s), (cx + s * 0.75, cy - s * 0.1), (cx, cy + s), (cx - s * 0.75, cy - s * 0.1)])
    part(p, kite, colour, mix(colour, rgb("000000"), 0.4), mix(colour, rgb("ffffff"), 0.5), ink=1.3, sd=(2, 2), hd=(-1, -1))
    p.fill(p.tapered([(cx, cy - s), (cx, cy + s)], 1.4, 1.4), rgb("3a2a1a", 0.6))
    p.fill(p.tapered([(cx - s * 0.75, cy - s * 0.1), (cx + s * 0.75, cy - s * 0.1)], 1.4, 1.4), rgb("3a2a1a", 0.6))


def _rune(p: Paint, cx: float, cy: float, r: float, colour: tuple) -> None:
    ring = _ring(p, cx, cy, r, max(2.5, r * 0.16))
    p.glow(ring, colour[:3] + (0.8,), 4)
    p.fill(ring, colour)
    tri = [(cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62) for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)]
    for i in range(3):
        p.fill(p.tapered([tri[i], tri[(i + 1) % 3]], 2.2, 2.2), colour)
    p.fill(p.ellipse(cx, cy, r * 0.14, r * 0.14), colour)


# ---------------------------------------------------------------- Warrior: Bulwark
def lantern_bash() -> Paint:
    p = tile("blade")
    arc(p, 56, 50, 30, -1.2, 1.2, 2, 9, rgb("ffe7a0"))
    _shield(p, 42, 50, 0.95)
    p.outline(OUTLINE, 1.8)
    return p


def guardlight() -> Paint:
    p = tile("blade")
    _rays(p, 48, 48, 30, 44, 10, rgb("ffe7a0"))
    _shield(p, 48, 50, 0.9, glow=True)
    p.outline(OUTLINE, 1.8)
    return p


def bulwark_stance() -> Paint:
    p = tile("blade")
    for y in (80, 86):
        p.fill(p.tapered([(14, y), (82, y)], 3, 3), rgb("f4cf62", 0.85))
    _shield(p, 48, 44, 0.95)
    p.outline(OUTLINE, 1.8)
    return p


# ---------------------------------------------------------------- Warrior: Stormcleaver
def gale_sweep() -> Paint:
    p = tile("blade")
    arc(p, 48, 56, 36, -3.0, 0.1, 3, 12, rgb("cff8ff"))
    arc(p, 48, 56, 26, -2.8, -0.2, 2, 7, rgb("9fe8ff"))
    _big_blade(p, (24, 76), (74, 20))
    p.outline(OUTLINE, 1.8)
    return p


def cyclone_rend() -> Paint:
    p = tile("blade")
    for k in range(3):
        arc(p, 48, 48, 14 + k * 11, k * 2.1, k * 2.1 + 3.4, 2, 8, mix(rgb("e8fbff"), rgb("6ac8e8"), k / 3))
    blade_shape(p, (36, 60), (66, 30), 4.5)
    p.outline(OUTLINE, 1.8)
    return p


def squall_edge() -> Paint:
    p = tile("blade")
    m = p.tapered(bezier((18, 70), (30, 40), (62, 76), (80, 40), 20), 2, 6)
    p.glow(m, rgb("cff8ff", 0.8), 4)
    p.fill(m, rgb("e8fbff"))
    _big_blade(p, (26, 72), (72, 24))
    p.outline(OUTLINE, 1.8)
    return p


# ---------------------------------------------------------------- Archer: Kiteweaver
def kite_volley() -> Paint:
    p = tile("wind")
    for dy in (-22, 0, 22):
        arrow(p, (18, 48 + dy * 0.6), (84, 48 + dy), rgb("ffcf6a"), 0.8)
    p.outline(OUTLINE, 1.8)
    return p


def kite_snare() -> Paint:
    p = tile("wind")
    string = p.tapered(bezier((20, 80), (40, 60), (30, 40), (58, 30), 16), 1.6, 1.6)
    p.fill(string, rgb("fff4dc"))
    _kite(p, 64, 30, 18, rgb("ffcf6a"))
    arrow(p, (16, 62), (82, 70), rgb("ff8a6a"), 0.8)
    p.outline(OUTLINE, 1.8)
    return p


def sky_tether() -> Paint:
    p = tile("wind")
    for k, (x, y) in enumerate(((30, 66), (62, 70))):
        cloud = p.ellipse(x, y, 18, 9)
        p.fill(cloud, rgb("f4fbff", 0.9))
    string = p.tapered(bezier((48, 84), (36, 64), (60, 50), (48, 34), 16), 1.6, 1.6)
    p.fill(string, rgb("fff4dc"))
    _kite(p, 48, 26, 16, rgb("8ae8b0"))
    p.outline(OUTLINE, 1.8)
    return p


# ---------------------------------------------------------------- Archer: Farsight
def longshot() -> Paint:
    p = tile("wind")
    for y, x0 in ((34, 10), (62, 14)):
        p.fill(p.tapered([(x0, y), (x0 + 34, y)], 1, 3), rgb("e8fff0", 0.85))
    arrow(p, (14, 48), (88, 48), rgb("ffcf6a"), 1.0)
    p.outline(OUTLINE, 1.8)
    return p


def hawk_eye() -> Paint:
    p = tile("wind")
    eye = p.poly(smooth_closed([(16, 48), (48, 26), (80, 48), (48, 70)], 6, 0.5))
    part(p, eye, rgb("f4fbff"), rgb("9fb8c8"), ink=1.4, sd=(2, 2))
    iris = p.ellipse(48, 48, 13, 13)
    part(p, iris, rgb("ffcf4a"), rgb("b07a1a"), LIGHT, ink=1.2, sd=(2, 2))
    p.fill(p.ellipse(48, 48, 5, 5), rgb("1a1010"))
    for a, b in (((48, 10), (48, 22)), ((48, 74), (48, 86)), ((6, 48), (14, 48)), ((82, 48), (90, 48))):
        p.fill(p.tapered([a, b], 3, 3), rgb("ffffff", 0.9))
    p.outline(OUTLINE, 1.8)
    return p


def steady_aim() -> Paint:
    p = tile("wind")
    ring = _ring(p, 48, 48, 30, 4)
    p.fill(ring, rgb("f4fbff"))
    p.fill(_ring(p, 48, 48, 16, 3), rgb("ffcf6a"))
    arrow(p, (14, 82), (48, 48), rgb("ff8a6a"), 0.8)
    p.outline(OUTLINE, 1.8)
    return p


# ---------------------------------------------------------------- Thief: Dusk Runner
def _moon(p: Paint, cx: float, cy: float, r: float) -> None:
    moon = np.clip(p.ellipse(cx, cy, r, r) - p.ellipse(cx + r * 0.45, cy - r * 0.3, r * 0.85, r * 0.85), 0, 1)
    p.glow(moon, rgb("fff0c8", 0.8), 4)
    part(p, moon, rgb("fff0c8"), rgb("c8a86a"), ink=1.2, sd=(1.5, 1.5))


def dusk_step() -> Paint:
    p = tile("thief")
    _moon(p, 62, 32, 18)
    for k, x in enumerate((20, 40, 60)):
        step = p.ellipse(x, 74 - k * 8, 9, 4)
        p.fill(step, rgb("ffe0f0", 0.4 + 0.25 * k))
    p.outline(OUTLINE, 1.8)
    return p


def nightcut_flurry() -> Paint:
    p = tile("thief")
    for k in range(5):
        a = -2.4 + k * 0.55
        arc(p, 48, 52, 22 + k * 4, a, a + 1.0, 1.5, 5, rgb("fff4fa"))
    blade_shape(p, (30, 70), (66, 34), 4)
    p.outline(OUTLINE, 1.8)
    return p


def shadow_pace() -> Paint:
    p = tile("thief")
    _moon(p, 30, 30, 14)
    for y, ln in ((52, 40), (66, 50)):
        m = p.tapered([(12, y), (12 + ln, y)], 1.5, 4)
        p.fill(m, rgb("fff4fa", 0.85))
    shoe = p.poly(smooth_closed([(50, 50), (64, 48), (68, 62), (86, 68), (84, 76), (52, 76)], 8, 0.3))
    part(p, shoe, rgb("4a3a5a"), rgb("221830"), rgb("8a7aa8"), ink=1.4, sd=(2, 2), hd=(-1, -1))
    p.outline(OUTLINE, 1.8)
    return p


# ---------------------------------------------------------------- Thief: Fanblade
def returning_fan() -> Paint:
    p = tile("thief")
    arc(p, 48, 48, 32, -2.8, 2.2, 1.5, 5, rgb("ffe0f0"))
    for base, tip in (((30, 36), (58, 18)), ((66, 60), (38, 78))):
        blade_shape(p, base, tip, 4)
    p.outline(OUTLINE, 1.8)
    return p


def bladestorm_toss() -> Paint:
    p = tile("thief")
    for k in range(5):
        a = -0.9 + k * 0.45
        blade_shape(p, (24 + math.cos(a) * 10, 48 + math.sin(a) * 10), (24 + math.cos(a) * 64, 48 + math.sin(a) * 64), 3)
    p.outline(OUTLINE, 1.8)
    return p


def keen_edges() -> Paint:
    p = tile("thief")
    blade_shape(p, (28, 72), (72, 26), 5)
    _rays(p, 70, 28, 4, 16, 6, rgb("ffffff"), 3)
    p.outline(OUTLINE, 1.8)
    return p


# ---------------------------------------------------------------- Mage: Inkwright
def _ink_eyes(p: Paint, cx: float, cy: float) -> None:
    for dx in (-6, 6):
        p.fill(p.ellipse(cx + dx, cy, 3.4, 4.2), rgb("fff6c8"))


def ink_wisp() -> Paint:
    p = tile("ink")
    ink_drop(p, 54, 46, 20, 44)
    _ink_eyes(p, 58, 44)
    p.outline(OUTLINE, 1.8)
    return p


def inkbeast_roar() -> Paint:
    p = tile("ink")
    for k in range(2):
        arc(p, 48, 52, 32 + k * 8, -2.6, -0.5, 2, 6, rgb("c8b4ff"))
    body = p.poly(smooth_closed([(24, 76), (22, 46), (34, 28), (48, 34), (62, 26), (74, 46), (72, 76)], 10, 0.5))
    p.glow(body, rgb("b08aff", 0.8), 4)
    p.fill(body, p.radial(54, 40, 50, rgb("7a5ad8"), rgb("1a0f3a")))
    p.ink(body, rgb("0d0820"), 1.4)
    _ink_eyes(p, 48, 48)
    mouth = p.poly(smooth_closed([(38, 60), (58, 60), (54, 70), (42, 70)], 4, 0.4))
    p.fill(mouth, rgb("0d0820"))
    p.outline(OUTLINE, 1.8)
    return p


def living_ink() -> Paint:
    p = tile("ink")
    for x, y, r in ((26, 30, 7), (70, 28, 6), (24, 70, 6)):
        ink_drop(p, x, y, r, r * 1.6)
    handle = p.tapered([(30, 80), (58, 44)], 6, 5)
    part(p, handle, rgb("c58a52"), rgb("7d5232"), ink=1.2, sd=(1, 1))
    tipm = p.poly(smooth_closed([(56, 46), (66, 32), (76, 26), (70, 40), (62, 50)], 6, 0.5))
    part(p, tipm, rgb("2a1660"), rgb("0d0820"), rgb("7a5ad8"), ink=1.2)
    p.outline(OUTLINE, 1.8)
    return p


# ---------------------------------------------------------------- Mage: Glyphcaster
def burst_glyph() -> Paint:
    p = tile("ink")
    _rays(p, 48, 48, 30, 44, 12, rgb("e8dcff"))
    _rune(p, 48, 48, 26, rgb("d8c8ff"))
    p.outline(OUTLINE, 1.8)
    return p


def chain_sigil() -> Paint:
    p = tile("ink")
    for cx, cy in ((26, 62), (48, 36), (70, 62)):
        _rune(p, cx, cy, 15, rgb("d8c8ff"))
    p.fill(p.tapered([(36, 54), (40, 46)], 2, 2), rgb("ffe7a0"))
    p.fill(p.tapered([(56, 46), (60, 54)], 2, 2), rgb("ffe7a0"))
    p.outline(OUTLINE, 1.8)
    return p


def runic_focus() -> Paint:
    p = tile("ink")
    _rune(p, 48, 40, 28, rgb("a890ff"))
    staff = p.tapered([(40, 88), (52, 44)], 5, 4)
    part(p, staff, rgb("c58a52"), rgb("7d5232"), ink=1.2, sd=(1, 1))
    gem = p.poly([(52, 24), (60, 36), (52, 48), (44, 36)])
    p.glow(gem, rgb("c8b4ff", 0.9), 5)
    part(p, gem, rgb("e8dcff"), rgb("7a5ad8"), rgb("ffffff"), ink=1.2, sd=(2, 2), hd=(-1, -1))
    p.outline(OUTLINE, 1.8)
    return p


ICONS = {
    "lantern_bash": lantern_bash, "guardlight": guardlight, "bulwark_stance": bulwark_stance,
    "gale_sweep": gale_sweep, "cyclone_rend": cyclone_rend, "squall_edge": squall_edge,
    "kite_volley": kite_volley, "kite_snare": kite_snare, "sky_tether": sky_tether,
    "longshot": longshot, "hawk_eye": hawk_eye, "steady_aim": steady_aim,
    "dusk_step": dusk_step, "nightcut_flurry": nightcut_flurry, "shadow_pace": shadow_pace,
    "returning_fan": returning_fan, "bladestorm_toss": bladestorm_toss, "keen_edges": keen_edges,
    "ink_wisp": ink_wisp, "inkbeast_roar": inkbeast_roar, "living_ink": living_ink,
    "burst_glyph": burst_glyph, "chain_sigil": chain_sigil, "runic_focus": runic_focus,
}


if __name__ == "__main__":
    out = ROOT / "assets" / "skills"
    for name, draw in ICONS.items():
        draw().result().save(out / f"{name}.png", optimize=True)
    print(f"wrote {len(ICONS)} path skill icons to assets/skills/")
