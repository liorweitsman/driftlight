"""Draws Rope Shoals scenery that Room scatters along platforms when a room loads: leafy bushes,
grass tufts, ferns, flower clumps, mossy rocks, a kite post, and vines that hang under ledges.
Drawn at 4x world size (shown at 0.25). Ground pieces stand on the bottom edge of their image;
vines hang from the top edge.

Writes assets/sprites/decor/<name>.png.  Run:  python3 tools/art/draw_decor.py
"""
from __future__ import annotations

import math

import numpy as np

from paint import SPRITES, Paint, bezier, rgb, smooth_closed

OUTLINE = rgb("1f2a26")
LEAF_HI, LEAF, LEAF_SH, LEAF_DK = rgb("c8f07a"), rgb("6fc35a"), rgb("3a8a4a"), rgb("245c3a")
BLOOMS = (rgb("ff8fb0"), rgb("fff0a0"), rgb("9fd8ff"), rgb("ffffff"))


def leaf_clump(p: Paint, cx: float, cy: float, rx: float, ry: float, seed: int) -> np.ndarray:
    """A round clump of leaves: scalloped outline, lit from the upper left."""
    rng = np.random.default_rng(seed)
    pts = []
    for i in range(14):
        a = math.pi + i / 13 * math.pi  # upper half, left to right
        bump = 1 + 0.12 * math.sin(i * 2.3 + seed)
        pts.append((cx + math.cos(a) * rx * bump, cy + math.sin(a) * ry * bump))
    pts += [(cx + rx * 0.95, cy + ry * 0.35), (cx - rx * 0.95, cy + ry * 0.35)]
    m = p.poly(smooth_closed(pts, 6, 0.8))
    p.fill(m, p.linear((cx - rx, cy - ry), (cx + rx * 0.6, cy + ry * 0.4), LEAF, LEAF_SH))
    for _ in range(9):  # leaf highlights
        lx = cx + float(rng.uniform(-0.7, 0.5)) * rx
        ly = cy + float(rng.uniform(-0.8, 0.0)) * ry
        p.fill(p.ellipse(lx, ly, rx * 0.16, ry * 0.12, float(rng.uniform(-40, 40))) * m, LEAF_HI, 0.8)
    p.shade_edge(m, 3, 3, LEAF_DK, 0.6, soft=1.5)
    return m


def bush(w: int, h: int, seed: int, flowers: int) -> Paint:
    p = Paint(w, h)
    rng = np.random.default_rng(seed)
    base = h - 2
    for k in range(3):
        cx = w * (0.28 + 0.22 * k) + float(rng.uniform(-4, 4))
        r = w * (0.24 if k != 1 else 0.3)
        leaf_clump(p, cx, base - r * 0.55, r, r * 0.85, seed + k)
    for _ in range(flowers):
        fx, fy = float(rng.uniform(w * 0.15, w * 0.85)), float(rng.uniform(h * 0.25, h * 0.7))
        c = BLOOMS[int(rng.integers(0, len(BLOOMS)))]
        for a in range(5):
            ang = a * 2 * math.pi / 5
            p.fill(p.ellipse(fx + math.cos(ang) * 3, fy + math.sin(ang) * 3, 2.6, 2.6), c)
        p.fill(p.ellipse(fx, fy, 1.8, 1.8), rgb("ffb83a"))
    p.outline(OUTLINE, 1.4)
    return p


def tuft(w: int, h: int, seed: int) -> Paint:
    p = Paint(w, h)
    rng = np.random.default_rng(seed)
    for k in range(9):
        x = w * (0.1 + 0.8 * k / 8) + float(rng.uniform(-2, 2))
        lean = float(rng.uniform(-10, 14))
        tall = float(rng.uniform(0.5, 1.0)) * (h - 2)
        blade = p.tapered(bezier((x, h), (x + lean * 0.2, h - tall * 0.4), (x + lean * 0.6, h - tall * 0.8),
                                 (x + lean, h - tall), 10), 5, 0.8)
        p.fill(blade, p.linear((0, h - tall), (0, h), LEAF_HI, LEAF_SH))
    p.outline(OUTLINE, 1.2)
    return p


def fern(seed: int) -> Paint:
    p = Paint(72, 60)
    for k, (ang, ln) in enumerate(((-60, 40), (-25, 50), (10, 46), (45, 38), (-90, 30))):
        a = math.radians(ang - 90)
        tip = (36 + math.cos(a) * ln, 58 + math.sin(a) * ln * 0.95)
        stem = bezier((36, 58), (36 + math.cos(a) * ln * 0.3, 58 + math.sin(a) * ln * 0.6),
                      (tip[0] - math.cos(a) * 6, tip[1] + 6), tip, 16)
        for i in range(2, 15, 2):  # leaflets along the stem
            x, y = stem[i]
            s = 6 * (1 - i / 16) + 2
            p.fill(p.ellipse(x - s * 0.6, y - 1, s, s * 0.45, ang - 30), LEAF)
            p.fill(p.ellipse(x + s * 0.6, y - 1, s, s * 0.45, ang + 30), LEAF_SH)
        p.fill(p.tapered(stem, 2.2, 0.8), LEAF_DK)
    p.outline(OUTLINE, 1.2)
    return p


def rock() -> Paint:
    p = Paint(72, 44)
    m = p.poly(smooth_closed([(4, 43), (8, 22), (24, 8), (46, 6), (64, 18), (69, 43)], 8, 0.8))
    p.fill(m, p.linear((10, 6), (60, 44), rgb("9a98c4"), rgb("4e4b7a")))
    p.shade_edge(m, 4, 3, rgb("3a3860"), 0.8, soft=1)
    moss = p.poly(smooth_closed([(16, 16), (30, 7), (48, 6), (60, 16), (46, 14), (30, 16)], 6, 0.7))
    p.fill(moss * m, LEAF)
    p.fill(p.ellipse(24, 26, 4, 2, -20), rgb("c6c4ea", 0.7))
    p.outline(OUTLINE, 1.3)
    return p


def kite_post(seed: int) -> Paint:
    """A weathered wooden post with a small kite tied to it, its tail streaming in the wind."""
    p = Paint(64, 136)
    post = p.poly([(28, 136), (36, 136), (35, 30), (29, 30)])
    p.fill(post, p.linear((28, 0), (36, 0), rgb("c89060"), rgb("7f4e2c")))
    for y in (52, 60):
        p.fill(p.line_mask([(26, y), (38, y + 2)], 2.5), rgb("efe0b4"))
    line = bezier((34, 54), (44, 40), (50, 26), (52, 18), 12)
    p.fill(p.line_mask(line, 1.0), rgb("efe0b4"))
    colors = (rgb("4fd1c0"), rgb("f0952f"), rgb("e86b6b"))
    c = colors[seed % 3]
    kite = p.poly([(52, 2), (62, 14), (52, 26), (42, 14)])
    p.fill(kite, c)
    p.fill(p.poly([(52, 2), (62, 14), (52, 14)]), rgb("ffffff", 0.35))
    p.fill(p.tapered(bezier((52, 26), (46, 34), (56, 40), (48, 48), 12), 3, 1), rgb("fff0a0"))
    p.outline(rgb("2a1d24"), 1.3)
    return p


def vine(length: int, seed: int) -> Paint:
    p = Paint(40, length)
    rng = np.random.default_rng(seed)
    pts = bezier((20, 0), (26, length * 0.3), (14, length * 0.65), (20 + float(rng.uniform(-4, 4)), length - 4), 24)
    p.fill(p.tapered(pts, 3.2, 1.4), LEAF_DK)
    for i in range(2, 24, 3):
        x, y = pts[i]
        side = 1 if i % 2 else -1
        leaf = p.ellipse(x + side * 6, y + 2, 7, 3.6, side * 35)
        p.fill(leaf, LEAF if side > 0 else LEAF_SH)
        p.fill(p.ellipse(x + side * 5, y + 1, 3.5, 1.4, side * 35), LEAF_HI, 0.7)
    if rng.random() < 0.6:
        x, y = pts[-1]
        for a in range(5):
            ang = a * 2 * math.pi / 5
            p.fill(p.ellipse(x + math.cos(ang) * 3, y + math.sin(ang) * 3, 2.6, 2.6), rgb("ff8fb0"))
    p.outline(OUTLINE, 1.1)
    return p


PIECES = {
    "bush_small": lambda: bush(88, 56, 1, 2),
    "bush_big": lambda: bush(128, 76, 2, 4),
    "bush_plain": lambda: bush(104, 62, 3, 0),
    "tuft_a": lambda: tuft(48, 30, 4),
    "tuft_b": lambda: tuft(64, 38, 5),
    "fern": lambda: fern(6),
    "rock": rock,
    "kite_post": lambda: kite_post(7),
    "vine_short": lambda: vine(80, 8),
    "vine_long": lambda: vine(140, 9),
}

if __name__ == "__main__":
    out = SPRITES / "decor"
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in PIECES.items():
        fn().result().save(out / f"{name}.png", optimize=True)
    print("decor:", ", ".join(PIECES))
