"""Draws the class skill icons (96x96) and the projectiles that skills shoot, in the same style as
the characters and items. Each icon sits on a rounded tile in its class colour (Warrior crimson,
Mage indigo, Archer green, Thief rose) with a gold rim.

Writes assets/skills/<skill id>.png and assets/skills/<name>_shot.png.
Run:  python3 tools/art/draw_skills.py
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from draw_characters import INK, OUTLINE, part
from draw_tiles import rounded_rect
from paint import Paint, bezier, mix, rgb, smooth_closed

ROOT = Path(__file__).resolve().parents[2]
S = 96
GOLD_HI, GOLD_SH = rgb("ffe7a0"), rgb("8a5f22")
STEEL, STEEL_SH, STEEL_HI = rgb("dfe8f2"), rgb("8ea2bb"), rgb("ffffff")
JOB_COLOURS = {
    "blade": (rgb("e0605a"), rgb("6a1424")),
    "ink": (rgb("7a68e0"), rgb("221450")),
    "wind": (rgb("5cc48a"), rgb("124a34")),
    "thief": (rgb("d0609a"), rgb("3a1238")),
}


def tile(job: str) -> Paint:
    p = Paint(S, S)
    outer = p.poly(rounded_rect(2, 2, 94, 94, (18, 18, 18, 18)))
    p.fill(outer, p.linear((0, 2), (0, 94), GOLD_HI, GOLD_SH))
    inner = p.poly(rounded_rect(7, 7, 89, 89, (14, 14, 14, 14)))
    hi, lo = JOB_COLOURS[job]
    p.fill(inner, p.radial(36, 30, 80, hi, lo))
    p.fill(inner * p.poly([(0, 0), (96, 0), (96, 30), (0, 52)]), rgb("ffffff", 0.08))
    return p


def blade_shape(p: Paint, base: tuple, tip: tuple, width: float) -> None:
    dx, dy = tip[0] - base[0], tip[1] - base[1]
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln * width, dx / ln * width
    blade = p.poly([(base[0] + nx, base[1] + ny), (base[0] + dx * 0.8 + nx, base[1] + dy * 0.8 + ny), tip,
                    (base[0] + dx * 0.8 - nx, base[1] + dy * 0.8 - ny), (base[0] - nx, base[1] - ny)])
    p.fill(blade, p.linear((base[0] - nx, base[1] - ny), (base[0] + nx, base[1] + ny), STEEL_SH, STEEL))
    p.ink(blade, INK, 1.4)
    guard = p.tapered([(base[0] + nx * 2.6, base[1] + ny * 2.6), (base[0] - nx * 2.6, base[1] - ny * 2.6)], 6, 6)
    part(p, guard, rgb("f4cf62"), rgb("b98a2c"), ink=1.2, sd=(1, 1))
    grip = p.tapered([base, (base[0] - dx / ln * 14, base[1] - dy / ln * 14)], 6, 6)
    part(p, grip, rgb("2f8f95"), rgb("17434f"), ink=1.2)


def arc(p: Paint, cx: float, cy: float, r: float, a0: float, a1: float, w0: float, w1: float, colour: tuple) -> None:
    pts = [(cx + math.cos(a) * r, cy + math.sin(a) * r) for a in np.linspace(a0, a1, 24)]
    m = p.tapered(pts, w0, w1)
    p.glow(m, colour[:3] + (0.8,), 3)
    p.fill(m, colour)


def arrow(p: Paint, tail: tuple, tip: tuple, ribbon: tuple, k: float = 1.0) -> None:
    """An arrow with a kite-tail ribbon; `k` scales its thickness."""
    dx, dy = tip[0] - tail[0], tip[1] - tail[1]
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    shaft = p.tapered([tail, (tip[0] - ux * 10, tip[1] - uy * 10)], 4 * k, 4 * k)
    part(p, shaft, rgb("d9a866"), rgb("8a5a32"), ink=1.1, sd=(1, 1))
    hl, hw = 14 * k, 7 * k
    head = p.poly([tip, (tip[0] - ux * hl - uy * hw, tip[1] - uy * hl + ux * hw), (tip[0] - ux * hl + uy * hw, tip[1] - uy * hl - ux * hw)])
    part(p, head, STEEL, STEEL_SH, STEEL_HI, ink=1.1, sd=(1, 1), hd=(-0.8, -0.8))
    rib = p.tapered(bezier(tail, (tail[0] - ux * 8 * k + uy * 6 * k, tail[1] - uy * 8 * k - ux * 6 * k),
                           (tail[0] - ux * 14 * k - uy * 4 * k, tail[1] - uy * 14 * k + ux * 4 * k),
                           (tail[0] - ux * 22 * k + uy * 3 * k, tail[1] - uy * 22 * k - ux * 3 * k), 12), 5 * k, 2 * k)
    part(p, rib, ribbon, mix(ribbon, rgb("000000"), 0.35), ink=1.0, sd=(0, 1.2))


def gale_cleave() -> Paint:
    p = tile("blade")
    arc(p, 44, 52, 32, -2.6, 0.5, 2, 10, rgb("cff8ff"))
    blade_shape(p, (30, 70), (72, 22), 4.5)
    p.outline(OUTLINE, 1.8)
    return p


def rushing_edge() -> Paint:
    p = tile("blade")
    for y, x0 in ((34, 14), (48, 8), (62, 16)):
        p.fill(p.tapered([(x0, y), (x0 + 30, y)], 1, 4), rgb("ffe9b0", 0.85))
    blade_shape(p, (30, 48), (86, 48), 5)
    p.outline(OUTLINE, 1.8)
    return p


def iron_resolve() -> Paint:
    p = tile("blade")
    shield = p.poly(smooth_closed([(26, 22), (48, 16), (70, 22), (68, 54), (48, 80), (28, 54)], 8, 0.6))
    part(p, shield, rgb("c9d2e0"), rgb("7a8aa8"), rgb("ffffff"), ink=1.6, sd=(4, 4), hd=(-2, -2))
    inner = p.poly(smooth_closed([(34, 28), (48, 24), (62, 28), (60, 52), (48, 70), (36, 52)], 8, 0.6))
    part(p, inner, rgb("e0605a"), rgb("8a1f33"), rgb("ff9a8a"), ink=1.2, sd=(3, 3))
    gem = p.poly([(48, 32), (56, 44), (48, 58), (40, 44)])
    part(p, gem, rgb("f4cf62"), rgb("b98a2c"), rgb("fff2b8"), ink=1.1, sd=(1.5, 1.5), hd=(-1, -1))
    p.outline(OUTLINE, 1.8)
    return p


def ink_drop(p: Paint, cx: float, cy: float, r: float, tail: float) -> None:
    body = p.poly(smooth_closed([(cx - tail, cy), (cx - r * 0.2, cy - r), (cx + r, cy - r * 0.4), (cx + r * 1.1, cy + r * 0.3),
                                 (cx + r * 0.2, cy + r), (cx - r * 0.6, cy + r * 0.5)], 10, 0.8))
    p.glow(body, rgb("b08aff", 0.8), 4)
    p.fill(body, p.radial(cx + r * 0.3, cy - r * 0.3, r * 1.6, rgb("7a5ad8"), rgb("1a0f3a")))
    p.ink(body, rgb("0d0820"), 1.4)
    p.fill(p.ellipse(cx + r * 0.35, cy - r * 0.35, r * 0.28, r * 0.18, -30), rgb("e8dcff", 0.9))


def ink_bolt() -> Paint:
    p = tile("ink")
    for x, y, r in ((22, 60, 4), (30, 66, 3), (18, 50, 2.5)):
        p.fill(p.ellipse(x, y, r, r), rgb("2a1660"))
    ink_drop(p, 54, 44, 18, 40)
    p.outline(OUTLINE, 1.8)
    return p


def brush_storm() -> Paint:
    p = tile("ink")
    for k in range(3):
        a0 = k * 2.1
        arc(p, 48, 48, 16 + k * 9, a0, a0 + 2.4, 2, 7, mix(rgb("c8b4ff"), rgb("6a4ad8"), k / 3))
    handle = p.tapered([(30, 72), (56, 40)], 6, 5)
    part(p, handle, rgb("c58a52"), rgb("7d5232"), ink=1.2, sd=(1, 1))
    tipm = p.poly(smooth_closed([(54, 42), (62, 30), (72, 24), (66, 36), (60, 46)], 6, 0.5))
    part(p, tipm, rgb("2a1660"), rgb("0d0820"), rgb("7a5ad8"), ink=1.2)
    p.outline(OUTLINE, 1.8)
    return p


def deep_well() -> Paint:
    p = tile("ink")
    pot = p.poly(smooth_closed([(26, 44), (70, 44), (76, 64), (66, 80), (30, 80), (20, 64)], 8, 0.7))
    part(p, pot, rgb("3b3a6a"), rgb("1c1a3a"), rgb("6a6aa8"), ink=1.6, sd=(4, 3), hd=(-2, -2))
    rim = p.ellipse(48, 44, 24, 7)
    part(p, rim, rgb("6a6aa8"), rgb("2a2a58"), ink=1.4, sd=(0, 2))
    liquid = p.ellipse(48, 44, 18, 4.4)
    p.glow(liquid, rgb("7fd8ff", 0.9), 4)
    p.fill(liquid, rgb("9fe8ff"))
    for x, y, r in ((44, 28, 3), (54, 20, 2.2), (40, 14, 1.6)):
        mote = p.ellipse(x, y, r, r)
        p.glow(mote, rgb("9fe8ff", 0.8), 3)
        p.fill(mote, rgb("f0fbff"))
    p.outline(OUTLINE, 1.8)
    return p


def kite_arrow() -> Paint:
    p = tile("wind")
    arrow(p, (30, 70), (78, 22), rgb("ffb238"))
    p.outline(OUTLINE, 1.8)
    return p


def twin_loose() -> Paint:
    p = tile("wind")
    arrow(p, (22, 60), (74, 22), rgb("ffb238"))
    arrow(p, (30, 76), (82, 38), rgb("4fd1c0"))
    p.outline(OUTLINE, 1.8)
    return p


def tailwind() -> Paint:
    p = tile("wind")
    for k, (y, ln) in enumerate(((32, 50), (48, 60), (64, 44))):
        pts = bezier((18, y), (18 + ln * 0.4, y - 8), (18 + ln * 0.8, y + 8), (18 + ln, y - 2), 16)
        m = p.tapered(pts, 2, 6)
        p.glow(m, rgb("d8fff0", 0.8), 2)
        p.fill(m, rgb("f0fff8"))
    feather = p.poly(smooth_closed([(60, 70), (66, 40), (78, 20), (82, 44), (70, 70)], 8, 0.6))
    part(p, feather, rgb("fff4dc"), rgb("c9b48a"), ink=1.2, sd=(2, 1))
    p.fill(p.tapered(bezier((62, 76), (68, 56), (74, 40), (79, 24), 10), 1.6, 0.8), rgb("8a6a3a"))
    p.outline(OUTLINE, 1.8)
    return p


def ink_step() -> Paint:
    """A splash of ink left behind and a faint footprint ahead: a blink forward."""
    p = tile("ink")
    for x, r, a in ((18, 5, 0.35), (28, 7, 0.55), (40, 9, 0.75)):
        m = p.ellipse(x, 56, r, r)
        p.glow(m, rgb("e0d4ff", 0.6), 3)
        p.fill(m, rgb("c8b8ff", a))
    for y in (40, 56, 72):
        streak = p.tapered(bezier((26, y), (42, y - 2), (54, y + 2), (64, y), 10), 1.0, 3.5)
        p.glow(streak, rgb("ffffff", 0.5), 2)
        p.fill(streak, rgb("f0ecff", 0.95))
    ink_drop(p, 68, 54, 18, 20)
    p.outline(OUTLINE, 1.8)
    return p


def kite_glide() -> Paint:
    """A kite-cloak wing drifting down on a curl of wind."""
    p = tile("wind")
    pts = bezier((14, 74), (34, 82), (60, 80), (84, 66), 16)
    m = p.tapered(pts, 2, 5)
    p.glow(m, rgb("d8fff0", 0.8), 2)
    p.fill(m, rgb("f0fff8"))
    kite = p.poly(smooth_closed([(20, 40), (50, 18), (80, 30), (60, 46), (50, 58), (38, 46)], 8, 0.35))
    part(p, kite, rgb("ffb238"), rgb("c0701c"), ink=1.4, sd=(2, 2))
    p.fill(p.tapered(bezier((50, 18), (50, 32), (50, 44), (50, 58), 10), 1.4, 1.0), rgb("8a5a22"))
    p.fill(p.tapered(bezier((20, 40), (40, 40), (60, 38), (80, 30), 10), 1.2, 1.0), rgb("8a5a22"))
    tail = p.tapered(bezier((50, 58), (44, 64), (56, 68), (48, 76), 10), 2.2, 1.0)
    p.fill(tail, rgb("4fd1c0"))
    p.outline(OUTLINE, 1.8)
    return p


def ink_bolt_shot() -> Paint:
    """The flying ink bolt (shown at 0.25): a glossy droplet with a trail of droplets."""
    p = Paint(112, 56)
    for x, r in ((14, 3), (24, 4.5), (36, 6)):
        m = p.ellipse(x, 28 + math.sin(x) * 2, r, r)
        p.glow(m, rgb("b08aff", 0.6), 3)
        p.fill(m, rgb("3a2080"))
    ink_drop(p, 74, 28, 20, 34)
    p.outline(rgb("0d0820"), 1.6)
    return p


def kite_arrow_shot() -> Paint:
    """The flying kite arrow (shown at 0.25), pointing right, its ribbon streaming behind."""
    p = Paint(160, 56)
    arrow(p, (52, 28), (154, 28), rgb("ffb238"), 1.7)
    p.outline(OUTLINE, 1.6)
    return p


def twin_fang() -> Paint:
    """Two daggers crossed."""
    p = tile("thief")
    blade_shape(p, (28, 72), (70, 26), 4)
    blade_shape(p, (68, 72), (26, 26), 4)
    p.outline(OUTLINE, 1.8)
    return p


def dagger_fan() -> Paint:
    """Three knives flying out in a fan."""
    p = tile("thief")
    for tip in ((82, 22), (86, 48), (80, 74)):
        blade_shape(p, (36, 48 + (tip[1] - 48) * 0.35), tip, 3.4)
    p.outline(OUTLINE, 1.8)
    return p


def quickstep() -> Paint:
    """Speed streaks and a light, pointed shoe."""
    p = tile("thief")
    for y, ln in ((30, 40), (46, 52), (62, 36)):
        m = p.tapered(bezier((14, y), (14 + ln * 0.4, y - 4), (14 + ln * 0.8, y + 4), (14 + ln, y), 12), 1.5, 5)
        p.glow(m, rgb("ffe0f0", 0.8), 2)
        p.fill(m, rgb("fff4fa"))
    shoe = p.poly(smooth_closed([(50, 46), (66, 44), (70, 60), (86, 66), (84, 74), (52, 74)], 8, 0.3))
    part(p, shoe, rgb("8a5a46"), rgb("4a2a20"), rgb("c08a6a"), ink=1.4, sd=(2, 2), hd=(-1, -1))
    p.outline(OUTLINE, 1.8)
    return p


def air_step() -> Paint:
    """Two rising steps of light, one above the other."""
    p = tile("thief")
    for y, w in ((70, 30), (46, 24)):
        m = p.tapered(bezier((48 - w, y), (48 - w / 2, y - 10), (48 + w / 2, y - 10), (48 + w, y), 16), 3, 3)
        p.glow(m, rgb("ffe0f0", 0.8), 3)
        p.fill(m, rgb("fff4fa"))
    kite = p.poly([(48, 14), (58, 26), (48, 38), (38, 26)])
    part(p, kite, rgb("ffcf6a"), rgb("c0701c"), rgb("fff2b8"), ink=1.3, sd=(2, 2), hd=(-1, -1))
    p.outline(OUTLINE, 1.8)
    return p


def dagger_shot() -> Paint:
    """A thrown knife (shown at 0.25), pointing right."""
    p = Paint(120, 48)
    streak = p.tapered([(4, 24), (40, 24)], 0.5, 4)
    p.fill(streak, rgb("ffe0f0", 0.7))
    blade_shape(p, (56, 24), (114, 24), 5)
    p.outline(OUTLINE, 1.6)
    return p


ICONS = {
    "gale_cleave": gale_cleave, "rushing_edge": rushing_edge, "iron_resolve": iron_resolve,
    "ink_bolt": ink_bolt, "brush_storm": brush_storm, "deep_well": deep_well,
    "kite_arrow": kite_arrow, "twin_loose": twin_loose, "tailwind": tailwind,
    "kite_glide": kite_glide, "ink_step": ink_step,
    "twin_fang": twin_fang, "dagger_fan": dagger_fan, "quickstep": quickstep, "air_step": air_step,
    "dagger_shot": dagger_shot,
    "ink_bolt_shot": ink_bolt_shot, "kite_arrow_shot": kite_arrow_shot,
}


if __name__ == "__main__":
    out = ROOT / "assets" / "skills"
    out.mkdir(parents=True, exist_ok=True)
    for name, draw in ICONS.items():
        draw().result().save(out / f"{name}.png", optimize=True)
        print("wrote", f"assets/skills/{name}.png")
