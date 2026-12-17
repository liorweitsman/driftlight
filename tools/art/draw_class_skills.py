"""Draws the icons of the 1st-job passives and buffs (96x96, same style as draw_skills.py and
draw_path_skills.py). Ids match tools/data/build_class_skills.py.

Writes assets/skills/<skill id>.png.
Run:  python3 tools/art/draw_class_skills.py
"""
from __future__ import annotations

import math

from draw_characters import OUTLINE, part
from draw_path_skills import LIGHT, _kite, _moon, _rays, _ring, _rune, _shield
from draw_skills import ROOT, arc, arrow, blade_shape, ink_drop, tile
from paint import Paint, rgb, smooth_closed

FLAME = rgb("ffb84a")


def tempered_grip() -> Paint:
    """A sword held upright in a gauntleted fist, two bands of tempered steel round the grip."""
    p = tile("blade")
    blade_shape(p, (48, 62), (48, 10), 7)
    fist = p.poly(smooth_closed([(34, 60), (62, 60), (64, 78), (32, 78)], 6, 0.5))
    part(p, fist, rgb("b88a5a"), rgb("6a4a2a"), rgb("e0b888"), ink=1.5, sd=(3, 3))
    for y in (64, 72):
        p.fill(p.tapered([(33, y), (63, y)], 2.4, 2.4), rgb("f4cf62", 0.9))
    p.outline(OUTLINE, 1.8)
    return p


def ember_warcry() -> Paint:
    """A sword wreathed in rising embers, rays of heat around it."""
    p = tile("blade")
    _rays(p, 48, 50, 28, 42, 9, FLAME)
    flame = p.poly(smooth_closed([(36, 76), (30, 50), (42, 30), (48, 14), (56, 32), (66, 50), (60, 76)], 10, 0.6))
    p.glow(flame, rgb("ffcf70", 0.8), 6)
    p.fill(flame, p.linear((0, 14), (0, 76), rgb("fff2b8"), FLAME))
    blade_shape(p, (48, 80), (48, 22), 6)
    p.outline(OUTLINE, 1.8)
    return p


def fletchers_eye() -> Paint:
    """An arrow laid across a ringed target with a bright centre."""
    p = tile("wind")
    for r, colour in ((30, rgb("fff6e0")), (21, rgb("e0604c")), (12, rgb("fff6e0"))):
        p.fill(_ring(p, 48, 48, r, 5), colour)
    p.fill(p.ellipse(48, 48, 5, 5), rgb("e0604c"))
    arrow(p, (14, 80), (52, 46), rgb("6fd08a"))
    p.outline(OUTLINE, 1.8)
    return p


def windward_focus() -> Paint:
    """A kite riding a gust, streaks of wind past it."""
    p = tile("wind")
    for y, ln in ((30, 34), (52, 46), (72, 30)):
        p.fill(p.tapered([(10, y), (10 + ln, y)], 1.5, 4.5), rgb("ffffff", 0.8))
    _kite(p, 60, 44, 22, rgb("f4cf62"))
    arc(p, 60, 44, 30, 0.6, 2.2, 1.5, 4, LIGHT)
    p.outline(OUTLINE, 1.8)
    return p


def light_fingers() -> Paint:
    """A small dagger flicked between two fingers, a glint on its edge."""
    p = tile("thief")
    _moon(p, 26, 26, 11)
    blade_shape(p, (36, 74), (70, 28), 5)
    hand = p.poly(smooth_closed([(22, 70), (40, 62), (48, 70), (40, 84), (24, 84)], 8, 0.5))
    part(p, hand, rgb("4a3a5a"), rgb("221830"), rgb("8a7aa8"), ink=1.4, sd=(2, 2))
    _rays(p, 66, 32, 3, 13, 6, rgb("ffffff"), 3)
    p.outline(OUTLINE, 1.8)
    return p


def smoke_veil() -> Paint:
    """Puffs of soft grey smoke curling round a half-hidden mask."""
    p = tile("thief")
    mask = p.ellipse(48, 46, 16, 19)
    part(p, mask, rgb("f4f0ea"), rgb("a8a098"), ink=1.4, sd=(2, 2))
    for dx in (-6, 6):
        p.fill(p.ellipse(48 + dx, 44, 3.4, 2.2), rgb("221830"))
    for cx, cy, r in ((26, 66, 14), (44, 72, 16), (64, 68, 15), (72, 50, 11), (22, 46, 10)):
        puff = p.ellipse(cx, cy, r, r * 0.8)
        part(p, puff, rgb("c8c0d0", 0.92), rgb("8a809a", 0.92), rgb("ffffff", 0.9), ink=1.0, sd=(2, 2))
    p.outline(OUTLINE, 1.8)
    return p


def quiet_mind() -> Paint:
    """A calm rune circle floating over still water rings."""
    p = tile("ink")
    for r in (34, 26):
        p.fill(_ring(p, 48, 70, r, 2.5) * p.poly([(0, 62), (96, 62), (96, 96), (0, 96)]), rgb("c8b8ff", 0.6))
    _rune(p, 48, 40, 22, rgb("e8dcff"))
    p.outline(OUTLINE, 1.8)
    return p


def ink_mantle() -> Paint:
    """A shield of flowing ink, drops spinning off its rim."""
    p = tile("ink")
    _shield(p, 48, 50, 0.9, glow=True)
    ink_drop(p, 50, 50, 14, 24)
    for a in (-2.4, -0.6, 1.0, 2.6):
        p.fill(p.ellipse(48 + math.cos(a) * 36, 50 + math.sin(a) * 34, 4.5, 4.5), rgb("2a1a4a"))
    p.outline(OUTLINE, 1.8)
    return p


ICONS = {
    "tempered_grip": tempered_grip, "ember_warcry": ember_warcry,
    "fletchers_eye": fletchers_eye, "windward_focus": windward_focus,
    "light_fingers": light_fingers, "smoke_veil": smoke_veil,
    "quiet_mind": quiet_mind, "ink_mantle": ink_mantle,
}


if __name__ == "__main__":
    out = ROOT / "assets" / "skills"
    for name, draw in ICONS.items():
        draw().result().save(out / f"{name}.png", optimize=True)
    print(f"wrote {len(ICONS)} class skill icons to assets/skills/")
