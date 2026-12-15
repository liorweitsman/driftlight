"""Draws Rope Shoals scenery that Room scatters along platforms when a room loads: leafy bushes,
grass tufts, ferns, flower clumps, mossy rocks, a kite post, and vines that hang under ledges.
Drawn at 4x world size (shown at 0.25). Ground pieces stand on the bottom edge of their image;
vines hang from the top edge.

Glass Reach scenery (names starting glass_) uses the same shapes with blue-green glass leaves, plus
crystal clusters, a prism lantern post and hanging crystal drips.

Trees (names containing tree_) are big pieces that Room plants behind the ground, spaced apart:
round leafy trees, tall slim ones, and glass-leaved ones for the Glass Reach.

Biome scenery: palms, banana plants, shells and torches (Sunfall Isles); date palms, cacti and red
rocks (Sandsea); snowy pines, drifts and icicles (Frostpeak).

Writes assets/sprites/decor/<name>.png.  Run:  python3 tools/art/draw_decor.py [names...]
"""
from __future__ import annotations

import math

import numpy as np

from paint import SPRITES, Paint, bezier, rgb, smooth_closed

OUTLINE = rgb("1f2a26")
LEAF_HI, LEAF, LEAF_SH, LEAF_DK = rgb("c8f07a"), rgb("6fc35a"), rgb("3a8a4a"), rgb("245c3a")
BLOOMS = (rgb("ff8fb0"), rgb("fff0a0"), rgb("9fd8ff"), rgb("ffffff"))
GREEN = {"OUTLINE": OUTLINE, "LEAF_HI": LEAF_HI, "LEAF": LEAF, "LEAF_SH": LEAF_SH, "LEAF_DK": LEAF_DK, "BLOOMS": BLOOMS}
GLASS = {"OUTLINE": rgb("1c1a34"), "LEAF_HI": rgb("d8fff6"), "LEAF": rgb("7ad8d0"), "LEAF_SH": rgb("3c8ea8"),
         "LEAF_DK": rgb("2a5a80"), "BLOOMS": (rgb("f0d8ff"), rgb("ffffff"), rgb("bff4ff"), rgb("ffd8f0"))}
DEEP = {"OUTLINE": rgb("16200f"), "LEAF_HI": rgb("a8e070"), "LEAF": rgb("4a9a44"), "LEAF_SH": rgb("2a6a34"),
        "LEAF_DK": rgb("163e22"), "BLOOMS": (rgb("f8e080"), rgb("f0a0d8"), rgb("ffffff"), rgb("a0f0e0"))}
TROPIC = {"OUTLINE": rgb("1a2a22"), "LEAF_HI": rgb("d0ff7a"), "LEAF": rgb("4ad05a"), "LEAF_SH": rgb("1fa060"),
          "LEAF_DK": rgb("12704e"), "BLOOMS": (rgb("ff5a7a"), rgb("ffb030"), rgb("ff8ad8"), rgb("ffffff"))}
DATE = {"OUTLINE": rgb("1e2a1c"), "LEAF_HI": rgb("c8d890"), "LEAF": rgb("88a860"), "LEAF_SH": rgb("5e7a44"),
        "LEAF_DK": rgb("3a5030"), "BLOOMS": ()}
DRY = {"OUTLINE": rgb("3a2418"), "LEAF_HI": rgb("e8e0a0"), "LEAF": rgb("b8b070"), "LEAF_SH": rgb("8a844a"),
       "LEAF_DK": rgb("5e5a32"), "BLOOMS": (rgb("ff8a6a"), rgb("fff0a0"), rgb("f0a0d0"), rgb("ffffff"))}
SNOWY = {"OUTLINE": rgb("1a2234"), "LEAF_HI": rgb("8ad0a8"), "LEAF": rgb("3a8a70"), "LEAF_SH": rgb("23604f"),
         "LEAF_DK": rgb("153e3a"), "BLOOMS": (rgb("ffffff"), rgb("d8e8ff"), rgb("c8b8ff"), rgb("ffffff"))}
CRYSTAL_HI, CRYSTAL, CRYSTAL_SH = rgb("f4feff"), rgb("a8e4f4"), rgb("5c8ec8")


def themed(colours: dict, fn):
    """Runs fn with the module's leaf colours swapped for `colours` (then puts them back)."""
    def run():
        saved = {k: globals()[k] for k in colours}
        globals().update(colours)
        try:
            return fn()
        finally:
            globals().update(saved)
    return run


def crystal(p: Paint, x: float, base: float, w: float, h: float, lean: float, tint: tuple = CRYSTAL) -> np.ndarray:
    """One six-sided crystal growing up from (x, base), lit from the upper left."""
    tip = (x + lean, base - h)
    pts = [(x - w, base), (x - w * 0.9 + lean * 0.7, base - h * 0.72), tip, (x + w * 0.9 + lean * 0.7, base - h * 0.72), (x + w, base)]
    m = p.poly(pts)
    p.glow(m, tint[:3] + (0.45,), 5)
    p.fill(m, p.linear((x - w, base - h), (x + w, base), CRYSTAL_HI, tint))
    face = p.poly([(x - w * 0.15, base), (x - w * 0.1 + lean * 0.7, base - h * 0.72), tip, (x + w * 0.9 + lean * 0.7, base - h * 0.72), (x + w, base)])
    p.fill(face * m, CRYSTAL_SH, 0.55)
    p.fill(p.tapered([(x - w * 0.5, base - h * 0.15), (x - w * 0.45 + lean * 0.6, base - h * 0.7)], 2.2, 1.0), rgb("ffffff"), 0.8)
    return m


def crystal_cluster(w: int, h: int, seed: int) -> Paint:
    p = Paint(w, h)
    rng = np.random.default_rng(seed)
    n = 3 if w < 80 else 5
    order = sorted(range(n), key=lambda k: -abs(k - (n - 1) / 2))  # tallest in the middle, drawn last
    for k in order:
        x = w * (0.2 + 0.6 * k / max(1, n - 1)) + float(rng.uniform(-3, 3))
        tall = (h - 6) * (1.0 - 0.45 * abs(k - (n - 1) / 2) / max(1, (n - 1) / 2)) * float(rng.uniform(0.85, 1.0))
        tint = (CRYSTAL, rgb("c8b8f4"), rgb("a8f0dc"))[int(rng.integers(0, 3))]
        crystal(p, x, h - 2, w * 0.09 + 3, tall, (x - w / 2) * 0.25, tint)
    p.fill(p.ellipse(w / 2, h - 3, w * 0.42, 4), rgb("6e6290"))
    p.outline(GLASS["OUTLINE"], 1.3)
    return p


def prism_post(seed: int) -> Paint:
    """A slim post of pale stone holding a glowing prism lantern."""
    p = Paint(64, 136)
    post = p.poly([(28, 136), (36, 136), (35, 34), (29, 34)])
    p.fill(post, p.linear((28, 0), (36, 0), rgb("d8d0ec"), rgb("8a80aa")))
    p.fill(p.poly([(22, 136), (42, 136), (38, 126), (26, 126)]), rgb("8a80aa"))
    gem = p.poly([(32, 4), (44, 20), (32, 40), (20, 20)])
    p.glow(gem, rgb("bff4ff", 0.8), 12)
    p.fill(gem, p.linear((20, 4), (44, 40), rgb("ffffff"), rgb("8ad8f0")))
    p.fill(p.poly([(32, 4), (44, 20), (32, 20)]), rgb("ffffff", 0.6))
    p.fill(p.poly([(20, 20), (32, 40), (32, 20)]), rgb("6aa8d8", 0.6))
    p.outline(GLASS["OUTLINE"], 1.3)
    return p


def crystal_drip(length: int, seed: int) -> Paint:
    """A chain of small crystals hanging under a ledge, the lowest glowing."""
    p = Paint(40, length)
    rng = np.random.default_rng(seed)
    pts = bezier((20, 0), (23, length * 0.3), (17, length * 0.65), (20 + float(rng.uniform(-3, 3)), length - 10), 20)
    p.fill(p.tapered(pts, 2.4, 1.2), rgb("3c5a8a"))
    for i in range(3, 20, 4):
        x, y = pts[i]
        s = 3 + i * 0.12
        gem = p.poly([(x, y - s), (x + s * 0.8, y), (x, y + s * 1.8), (x - s * 0.8, y)])
        p.fill(gem, p.linear((x - s, y - s), (x + s, y + s), CRYSTAL_HI, CRYSTAL_SH))
    x, y = pts[-1]
    gem = p.poly([(x, y - 4), (x + 5, y + 2), (x, y + 10), (x - 5, y + 2)])
    p.glow(gem, rgb("bff4ff", 0.9), 5)
    p.fill(gem, rgb("f4ffff"))
    p.outline(GLASS["OUTLINE"], 1.1)
    return p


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
    p.fill(m, p.linear((10, 6), (60, 44), rgb("cdb79a"), rgb("6c5643")))
    p.shade_edge(m, 4, 3, rgb("4f3d30"), 0.8, soft=1)
    moss = p.poly(smooth_closed([(16, 16), (30, 7), (48, 6), (60, 16), (46, 14), (30, 16)], 6, 0.7))
    p.fill(moss * m, LEAF)
    p.fill(p.ellipse(24, 26, 4, 2, -20), rgb("f2e6d2", 0.7))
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


BARK, BARK_SH, BARK_HI = rgb("8a5e44"), rgb("553828"), rgb("b88866")


def tree(w: int, h: int, seed: int, shape: str = "round", bark: tuple = None) -> Paint:
    """A full tree standing on the bottom edge: a curving trunk with roots and a few branches,
    and a crown of overlapping leaf clumps ("round": wide and bushy, "tall": slim and layered)."""
    b, b_sh, b_hi = bark or (BARK, BARK_SH, BARK_HI)
    p = Paint(w, h)
    rng = np.random.default_rng(seed)
    cx, ground = w / 2, h - 2
    lean = float(rng.uniform(-0.06, 0.06)) * w
    crown_y = h * (0.36 if shape == "round" else 0.42)
    top = (cx + lean, crown_y)
    trunk_w = w * 0.13
    trunk = p.tapered(bezier((cx, ground + 2), (cx - lean * 0.2, ground - h * 0.25), (cx + lean * 0.6, crown_y + h * 0.2),
                             top, 18), trunk_w, trunk_w * 0.55)
    roots = np.maximum.reduce([p.tapered(bezier((cx, ground - 14), (cx + d * trunk_w * 0.6, ground - 6),
                                                (cx + d * trunk_w * 1.1, ground - 2), (cx + d * trunk_w * 1.5, ground + 1), 8),
                                         trunk_w * 0.45, 3) for d in (-1, 1)])
    branches = []
    for d in (-1, 1):
        y0 = crown_y + h * float(rng.uniform(0.06, 0.14))
        branches.append(p.tapered(bezier((cx + lean * 0.5, y0), (cx + lean * 0.5 + d * w * 0.12, y0 - h * 0.04),
                                         (cx + d * w * 0.2, y0 - h * 0.08), (cx + d * w * 0.26, y0 - h * 0.12), 10),
                                  trunk_w * 0.45, trunk_w * 0.2))
    wood = np.maximum.reduce([trunk, roots] + branches)
    p.fill(wood, p.linear((cx - trunk_w, 0), (cx + trunk_w, 0), b_hi, b))
    p.shade_edge(wood, 4, 1, b_sh, 0.9)
    for k in range(5):  # bark lines
        y = ground - h * float(rng.uniform(0.05, 0.4))
        p.fill(p.tapered([(cx - trunk_w * 0.2 + k % 2 * 3, y), (cx + trunk_w * 0.1, y - h * 0.06)], 1.6, 0.6) * trunk, b_sh, 0.8)
    p.fill(p.ellipse(cx + trunk_w * 0.1, ground - h * 0.2, trunk_w * 0.18, trunk_w * 0.24) * trunk, b_sh)  # a knot
    if shape == "round":
        spots = [(-0.22, 0.04, 0.2), (0.22, 0.03, 0.2), (0, 0.06, 0.24), (-0.16, -0.12, 0.22), (0.16, -0.13, 0.22),
                 (-0.27, -0.08, 0.15), (0.27, -0.09, 0.15), (0, -0.24, 0.2), (0, -0.06, 0.22)]
        mass = p.ellipse(top[0], top[1] - h * 0.06, w * 0.4, h * 0.2)
    else:
        spots = [(-0.2, 0.1, 0.17), (0.2, 0.1, 0.17), (0, 0.12, 0.2), (-0.15, -0.03, 0.16), (0.15, -0.04, 0.16),
                 (0, -0.06, 0.19), (-0.09, -0.17, 0.14), (0.09, -0.18, 0.14), (0, -0.27, 0.13), (0, -0.35, 0.09)]
        mass = p.poly(smooth_closed([(top[0], top[1] - h * 0.4), (top[0] + w * 0.4, top[1] + h * 0.1),
                                     (top[0] + w * 0.3, top[1] + h * 0.17), (top[0] - w * 0.3, top[1] + h * 0.17),
                                     (top[0] - w * 0.4, top[1] + h * 0.1)], 8, 0.8))
    p.fill(mass, LEAF_SH)
    p.shade_edge(mass, 4, 4, LEAF_DK, 0.8, soft=2)
    for i in sorted(range(len(spots)), key=lambda i: spots[i][1]):  # top clumps first, lower ones overlap them
        dx, dy, r = spots[i]
        leaf_clump(p, top[0] + dx * w, top[1] + dy * h + r * w * 0.3, r * w, r * w * 0.8, seed * 7 + i)
    p.outline(OUTLINE, 1.6)
    return p


def toadstool(w: int, h: int, seed: int, caps: int) -> Paint:
    """A cluster of glowing toadstools: pale stems, round spotted caps that light the air around them."""
    p = Paint(w, h)
    rng = np.random.default_rng(seed)
    colours = [(rgb("7af0d0"), rgb("2fa090")), (rgb("f0a0d8"), rgb("a8508a")), (rgb("f8e080"), rgb("c09030"))]
    base = h - 2
    for k in range(caps):
        x = w * (0.3 + 0.4 * k / max(1, caps - 1)) + float(rng.uniform(-4, 4))
        sh = h * float(rng.uniform(0.32, 0.5)) * (1.0 if k != caps // 2 else 1.15)
        cr = sh * 0.42
        cap_c, cap_sh = colours[int(rng.integers(0, 3))]
        stem = p.tapered(bezier((x, base), (x - 2, base - sh * 0.4), (x + 2, base - sh * 0.7), (x, base - sh), 8),
                         cr * 0.36, cr * 0.28)
        p.fill(stem, p.linear((x - cr, 0), (x + cr, 0), rgb("fff8e8"), rgb("cfc0a0")))
        p.ink(stem, OUTLINE, 1.2)
        cap = p.poly(smooth_closed([(x - cr, base - sh + cr * 0.15), (x - cr * 0.7, base - sh - cr * 0.6), (x, base - sh - cr * 0.85),
                                    (x + cr * 0.7, base - sh - cr * 0.6), (x + cr, base - sh + cr * 0.15), (x, base - sh + cr * 0.05)], 8, 0.8))
        p.glow(cap, cap_c[:3] + (0.5,), cr * 0.6)
        p.fill(cap, p.linear((x - cr, base - sh - cr), (x + cr, base - sh), mix_white(cap_c), cap_sh))
        for d in range(4):
            p.fill(p.ellipse(x - cr * 0.5 + d * cr * 0.33, base - sh - cr * (0.35 + 0.15 * (d % 2)), cr * 0.11, cr * 0.09) * cap,
                   rgb("ffffff", 0.9))
        p.ink(cap, OUTLINE, 1.3)
    p.outline(OUTLINE, 1.2)
    return p


def mix_white(c: tuple) -> tuple:
    return tuple(min(1.0, v * 0.6 + 0.4) for v in c[:3]) + (c[3] if len(c) > 3 else 1.0,)


def stump(seed: int) -> Paint:
    """An old cut stump with rings on top and moss down one side."""
    p = Paint(110, 80)
    x, base = 55, 78
    body = p.poly(smooth_closed([(x - 36, base), (x - 28, base - 10), (x - 30, base - 48), (x + 30, base - 50), (x + 28, base - 10),
                                 (x + 38, base)], 6, 0.6))
    p.fill(body, p.linear((x - 36, 0), (x + 36, 0), rgb("a8805a"), rgb("5a3e28")))
    p.shade_edge(body, 4, 0, rgb("3e2a1a"), 0.8)
    top = p.ellipse(x, base - 49, 30, 9)
    p.fill(top, rgb("e8c898"))
    for r in (22, 14, 6):
        p.ink(p.ellipse(x, base - 49, r, r * 0.3), rgb("a8805a"), 1.0)
    moss = p.poly(smooth_closed([(x - 34, base), (x - 30, base - 40), (x - 18, base - 44), (x - 14, base - 20), (x - 20, base)], 6))
    p.fill(moss * body, rgb("5aa840"))
    p.shade_edge(moss * body, 2, 2, rgb("2f7a34"), 0.7)
    p.outline(OUTLINE, 1.6)
    del seed
    return p


def palm(w: int, h: int, seed: int, bend: float, dates: bool = False) -> Paint:
    """A palm: a ringed trunk curving up from the ground and a crown of long drooping fronds,
    with coconuts (or date clusters) tucked under it."""
    p = Paint(w, h)
    rng = np.random.default_rng(seed)
    base_x, ground = w * 0.5 - bend * 0.5, h - 2
    top = (w * 0.5 + bend * 0.5, h * 0.3)
    spine = bezier((base_x, ground + 2), (base_x + bend * 0.05, ground - h * 0.3), (top[0] - bend * 0.15, top[1] + h * 0.2),
                   top, 24)
    tw = w * 0.07
    trunk = p.tapered(spine, tw * 1.25, tw * 0.75)
    p.fill(trunk, p.linear((base_x - tw, 0), (base_x + tw, 0), rgb("e0b880"), rgb("9a6a40")))
    p.shade_edge(trunk, 3, 0, rgb("6a4628"), 0.9)
    for i in range(1, len(spine) - 1):  # the rings of old frond scars
        x, y = spine[i]
        r = tw * (1.2 - 0.45 * i / len(spine))
        p.fill(p.ellipse(x, y, r * 1.02, r * 0.28) * trunk, rgb("7a5232"), 0.7)
        p.fill(p.ellipse(x - r * 0.25, y - r * 0.1, r * 0.45, r * 0.12) * trunk, rgb("f4d8a8"), 0.6)
    fronds = []
    for ang in (-150, -115, -80, -45, -15, 20, 50, 85, 120, 155):
        a = math.radians(ang - 90)
        ln = w * float(rng.uniform(0.34, 0.42)) * (0.75 if abs(ang) < 30 else 1.0)
        droop = ln * (0.7 if abs(ang) > 100 else 0.45 if abs(ang) > 60 else 0.15)
        tip = (top[0] + math.cos(a) * ln, top[1] + math.sin(a) * ln * 0.45 + droop)
        mid = (top[0] + math.cos(a) * ln * 0.55, top[1] + math.sin(a) * ln * 0.55 - ln * 0.12)
        fronds.append((abs(ang), bezier(top, mid, (tip[0] - math.cos(a) * ln * 0.15, tip[1] - droop * 0.5), tip, 22)))
    for absang, stem in sorted(fronds, key=lambda f: -f[0]):  # far-reaching (hanging) fronds behind
        back = absang > 100
        blade = np.zeros((p.H, p.W), np.float32)
        for i in range(1, 22):
            x, y = stem[i]
            r = w * 0.05 * math.sin(math.pi * min(1.0, (i + 1) / 21)) ** 0.7 + 1.5
            blade = np.maximum(blade, p.ellipse(x, y + r * 0.3, r, r * 0.75))
        hi, lo = (LEAF, LEAF_DK) if back else (LEAF_HI, LEAF_SH)
        p.fill(blade, p.linear((top[0], top[1] - h * 0.08), (top[0], top[1] + h * 0.2), hi, lo))
        for i in range(3, 20, 2):  # cuts between the leaflets
            x, y = stem[i]
            nx, ny = stem[i + 1]
            d = math.atan2(ny - y, nx - x)
            r = w * 0.05 * math.sin(math.pi * min(1.0, (i + 1) / 21)) ** 0.7 + 1.5
            for side in (-1, 1):
                ang2 = d + side * 2.2
                p.fill(p.tapered([(x + math.cos(ang2) * r * 0.3, y + math.sin(ang2) * r * 0.3),
                                  (x + math.cos(ang2) * r * 1.4, y + math.sin(ang2) * r * 1.4 + 2)], 1.6, 0.6) * blade,
                       LEAF_DK, 0.9)
        p.fill(p.tapered(stem, 2.6, 0.8), LEAF_DK if back else LEAF_SH)
        p.ink(blade, OUTLINE, 1.2, 0.85)
    for k in range(3 if not dates else 4):  # coconuts / dates under the crown
        cx = top[0] + (k - 1) * tw * 0.9
        cy = top[1] + tw * 0.9 + (k % 2) * 3
        if dates:
            for d in range(5):
                p.fill(p.ellipse(cx + (d - 2) * 3, cy + d % 2 * 4 + 4, 3, 4), rgb("c86a30"))
        else:
            nut = p.ellipse(cx, cy, tw * 0.6, tw * 0.6)
            p.fill(nut, p.radial(cx - 2, cy - 2, tw * 0.7, rgb("a8784a"), rgb("5a3a22")))
            p.ink(nut, OUTLINE, 1.0)
    p.outline(OUTLINE, 1.6)
    return p


def banana_plant(w: int, h: int, seed: int) -> Paint:
    """Big paddle leaves fanning out of the ground, split here and there by the wind."""
    p = Paint(w, h)
    rng = np.random.default_rng(seed)
    base = (w / 2, h - 2)
    for k, ang in enumerate((-70, 60, -40, 30, -10, 10)):
        a = math.radians(ang - 90)
        ln = h * float(rng.uniform(0.7, 0.95))
        tip = (base[0] + math.cos(a) * ln * 0.8, base[1] + math.sin(a) * ln + abs(ang) * 0.4)
        stem = bezier(base, (base[0] + math.cos(a) * ln * 0.2, base[1] - ln * 0.35), (tip[0] - math.cos(a) * 10, tip[1] + 8), tip, 16)
        blade = np.zeros((p.H, p.W), np.float32)
        for i in range(4, 16):
            x, y = stem[i]
            r = w * 0.09 * math.sin(math.pi * (i - 3) / 13)
            blade = np.maximum(blade, p.ellipse(x, y, r, r * 0.7, ang))
        p.fill(blade, p.linear((base[0] - w / 2, 0), (base[0] + w / 2, 0), LEAF if k % 2 else LEAF_HI, LEAF_SH))
        p.shade_edge(blade, 2, 3, LEAF_DK, 0.6, soft=1.2)
        p.fill(p.tapered(stem, 2.4, 1.0), LEAF_DK)
        p.ink(blade, OUTLINE, 1.1)
    p.outline(OUTLINE, 1.3)
    return p


def shells(seed: int) -> Paint:
    """A couple of seashells and a starfish lying in the grass."""
    p = Paint(80, 34)
    shell = p.poly(smooth_closed([(10, 32), (14, 18), (24, 12), (34, 18), (38, 32)], 6))
    p.fill(shell, p.linear((10, 12), (38, 32), rgb("fff0e8"), rgb("f0a8a0")))
    for k in range(4):
        p.fill(p.line_mask([(24, 31), (14 + k * 7, 17 + abs(k - 1.5) * 2)], 1.2), rgb("d88a80"), 0.8)
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 14 if i % 2 == 0 else 6
        pts.append((58 + math.cos(a) * r, 21 + math.sin(a) * r))
    star = p.poly(smooth_closed(pts, 4, 0.5))
    p.fill(star, p.radial(58, 20, 14, rgb("ffb060"), rgb("f06a3a")))
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        p.fill(p.ellipse(58 + math.cos(a) * 7, 21 + math.sin(a) * 7, 1.4, 1.4), rgb("fff0c0"))
    p.outline(OUTLINE, 1.2)
    del seed
    return p


def tiki_torch(seed: int) -> Paint:
    """A bamboo torch with a small flame, for the beach town and lit paths."""
    p = Paint(48, 150)
    pole = p.poly([(21, 150), (27, 150), (27, 40), (21, 40)])
    p.fill(pole, p.linear((21, 0), (27, 0), rgb("e8c880"), rgb("a07a40")))
    for y in (70, 100, 130):
        p.fill(p.line_mask([(20, y), (28, y)], 1.6), rgb("7a5a30"))
    cup = p.poly([(15, 30), (33, 30), (30, 46), (18, 46)])
    p.fill(cup, rgb("8a5a30"))
    flame = p.poly(smooth_closed([(24, 2), (31, 18), (30, 28), (18, 28), (17, 18)], 6, 0.8))
    p.glow(flame, rgb("ffb040", 0.6), 14)
    p.fill(flame, p.linear((24, 2), (24, 28), rgb("fff0a0"), rgb("ff7a2a")))
    p.outline(rgb("2a1810"), 1.2)
    del seed
    return p


def cactus(w: int, h: int, seed: int, arms: int, bloom: bool) -> Paint:
    """A tall ribbed cactus with rounded arms, little spines and maybe a pink flower on top."""
    p = Paint(w, h)
    rng = np.random.default_rng(seed)
    cx, ground = w / 2, h - 2
    r = w * 0.14
    body = p.tapered([(cx, ground + 2), (cx, h * 0.12 + r)], r, r) + p.ellipse(cx, h * 0.12 + r, r, r)
    parts = [body.clip(0, 1)]
    for k in range(arms):
        d = -1 if k % 2 == 0 else 1
        y0 = ground - h * float(rng.uniform(0.3, 0.5))
        x1 = cx + d * w * 0.32
        y1 = y0 - h * float(rng.uniform(0.18, 0.3))
        arm = p.tapered(bezier((cx, y0), (cx + d * w * 0.2, y0 + 4), (x1, y0 + 2), (x1, y0 - 10), 10), r * 0.7, r * 0.7)
        arm = np.maximum(arm, p.tapered([(x1, y0 - 8), (x1, y1)], r * 0.7, r * 0.7))
        arm = np.maximum(arm, p.ellipse(x1, y1, r * 0.7, r * 0.7))
        parts.append(arm)
    m = np.maximum.reduce(parts)
    p.fill(m, p.linear((cx - w * 0.4, 0), (cx + w * 0.4, 0), rgb("9ad870"), rgb("3a8a50")))
    p.shade_edge(m, 4, 2, rgb("23603a"), 0.8, soft=1.5)
    for k in (-0.5, 0, 0.5):  # ribs
        p.fill(p.tapered([(cx + k * r, ground), (cx + k * r * 0.8, h * 0.12 + r * 0.6)], 1.6, 1.0) * m, rgb("2f7a44"), 0.6)
    for _ in range(40):  # spines
        x, y = float(rng.uniform(0, w)), float(rng.uniform(h * 0.08, ground))
        p.fill(p.ellipse(x, y, 1.0, 1.0) * m, rgb("fff8d8"), 0.9)
    if bloom:
        for a in range(5):
            ang = a * 2 * math.pi / 5
            p.fill(p.ellipse(cx + math.cos(ang) * 5, h * 0.12 - 2 + math.sin(ang) * 4, 4.5, 4), rgb("ff7ab0"))
        p.fill(p.ellipse(cx, h * 0.12 - 2, 2.6, 2.6), rgb("ffe060"))
    p.outline(rgb("1e3a20"), 1.5)
    return p


def desert_rock(w: int, h: int, seed: int) -> Paint:
    """A layered red sandstone rock with a flat top."""
    p = Paint(w, h)
    rng = np.random.default_rng(seed)
    m = p.poly(smooth_closed([(4, h - 1), (8, h * 0.4), (w * 0.3, h * 0.12), (w * 0.75, h * 0.1), (w - 8, h * 0.35), (w - 3, h - 1)], 6, 0.6))
    p.fill(m, p.linear((0, 0), (0, h), rgb("f0a070"), rgb("9a4a30")))
    for k in range(3):
        y = h * (0.35 + 0.2 * k) + float(rng.uniform(-2, 2))
        p.fill(p.tapered([(0, y), (w * 0.5, y + 3), (w, y - 2)], 2, 2) * m, rgb("b85a3a"), 0.7)
    p.fill(p.ellipse(w * 0.4, h * 0.2, w * 0.25, 3) * m, rgb("ffd8b0"), 0.7)
    p.outline(rgb("3e2018"), 1.4)
    return p


def pine(w: int, h: int, seed: int, snow: float) -> Paint:
    """A fir tree: stacked tiers of drooping needles, each lined with snow along its top."""
    p = Paint(w, h)
    rng = np.random.default_rng(seed)
    cx, ground = w / 2, h - 2
    trunk = p.tapered([(cx, ground + 2), (cx, h * 0.3)], w * 0.07, w * 0.05)
    p.fill(trunk, p.linear((cx - 10, 0), (cx + 10, 0), rgb("8a6450"), rgb("4a3228")))
    tiers = 5
    for k in range(tiers):  # bottom tier first, smaller ones on top
        t = k / (tiers - 1)
        y_base = ground - h * 0.12 - t * h * 0.62
        half = w * (0.48 - 0.34 * t)
        tip_y = y_base - h * 0.26
        pts = [(cx, tip_y)]
        n = 7
        for i in range(n + 1):  # scalloped hem
            x = cx + half - i * 2 * half / n
            pts.append((x, y_base + (6 if i % 2 == 0 else 0) + float(rng.uniform(-2, 2))))
        tier = p.poly(smooth_closed(pts, 4, 0.55))
        p.fill(tier, p.linear((cx - half, tip_y), (cx + half, y_base), LEAF, LEAF_DK))
        p.shade_edge(tier, 3, 4, LEAF_DK, 0.7, soft=1.5)
        for _ in range(5):
            x = cx + float(rng.uniform(-0.7, 0.3)) * half
            p.fill(p.tapered([(x, y_base - 4), (x + (cx - x) * 0.3, y_base - h * 0.1)], 2.4, 0.6) * tier, LEAF_HI, 0.5)
        if snow > 0:
            cap = p.poly(smooth_closed([(cx, tip_y - 2), (cx + half * 0.8, y_base - h * 0.05 * snow), (cx + half * 0.5, y_base - h * 0.08),
                                        (cx, y_base - h * 0.1 - 4), (cx - half * 0.55, y_base - h * 0.07),
                                        (cx - half * 0.85, y_base - h * 0.04 * snow)], 6, 0.7))
            cap = cap * tier
            p.fill(cap, p.linear((0, tip_y), (0, y_base), rgb("ffffff"), rgb("d0e0f4")))
        p.ink(tier, OUTLINE, 1.3, 0.8)
    p.outline(OUTLINE, 1.6)
    return p


def snow_heap(w: int, h: int, seed: int) -> Paint:
    """A soft drift of snow with a few blue shadows."""
    p = Paint(w, h)
    m = p.poly(smooth_closed([(2, h - 1), (w * 0.15, h * 0.5), (w * 0.4, h * 0.2), (w * 0.6, h * 0.3), (w * 0.85, h * 0.45), (w - 2, h - 1)], 6, 0.7))
    p.fill(m, p.linear((0, 0), (0, h), rgb("ffffff"), rgb("c8d8f0")))
    p.shade_edge(m, 3, 3, rgb("9ab0d8"), 0.6, soft=1.5)
    p.fill(p.ellipse(w * 0.35, h * 0.35, w * 0.12, 2) * m, rgb("ffffff"))
    p.outline(rgb("2a3450"), 1.2)
    del seed
    return p


def icicles(length: int, seed: int) -> Paint:
    """A row of icicles hanging from a ledge."""
    p = Paint(80, length)
    rng = np.random.default_rng(seed)
    for k in range(5):
        x = 8 + k * 16 + float(rng.uniform(-3, 3))
        ln = length * float(rng.uniform(0.35, 1.0))
        ice = p.poly([(x - 6, 0), (x + 6, 0), (x + 1, ln), (x - 1, ln)])
        p.fill(ice, p.linear((x - 6, 0), (x + 6, 0), rgb("f4feff"), rgb("8ac0e8")))
        p.fill(p.poly([(x - 3, 2), (x - 1, 2), (x - 0.5, ln * 0.7)]), rgb("ffffff"), 0.8)
    p.outline(rgb("2a3a5a"), 1.1)
    return p


PIECES = {
    "palm": themed(TROPIC, lambda: palm(340, 460, 61, 60)),
    "palm_b": themed(TROPIC, lambda: palm(340, 400, 62, -70)),
    "palm_tall": themed(TROPIC, lambda: palm(280, 520, 63, 30)),
    "banana_plant": themed(TROPIC, lambda: banana_plant(130, 110, 64)),
    "tropic_bush": themed(TROPIC, lambda: bush(120, 72, 65, 5)),
    "tropic_bush_small": themed(TROPIC, lambda: bush(90, 54, 66, 3)),
    "tropic_fern": themed(TROPIC, lambda: fern(67)),
    "tropic_tuft": themed(TROPIC, lambda: tuft(60, 36, 68)),
    "tropic_vine": themed(TROPIC, lambda: vine(140, 69)),
    "tropic_vine_short": themed(TROPIC, lambda: vine(84, 70)),
    "shells": lambda: shells(71),
    "tiki_torch": lambda: tiki_torch(72),
    "date_palm": themed(DATE, lambda: palm(280, 460, 81, 40, dates=True)),
    "cactus": lambda: cactus(110, 200, 82, 2, True),
    "cactus_b": lambda: cactus(90, 150, 83, 1, False),
    "cactus_tall": lambda: cactus(130, 300, 84, 2, False),
    "dry_bush": themed(DRY, lambda: bush(110, 60, 85, 1)),
    "dry_tuft": themed(DRY, lambda: tuft(60, 36, 86)),
    "desert_rock": lambda: desert_rock(90, 52, 87),
    "desert_rock_big": lambda: desert_rock(150, 80, 88),
    "dry_vine": themed(DRY, lambda: vine(100, 89)),
    "pine": themed(SNOWY, lambda: pine(240, 460, 91, 1.0)),
    "pine_b": themed(SNOWY, lambda: pine(200, 380, 92, 1.0)),
    "pine_tall": themed(SNOWY, lambda: pine(220, 540, 93, 0.8)),
    "snow_bush": themed(SNOWY, lambda: bush(110, 64, 94, 0)),
    "snow_heap": lambda: snow_heap(110, 44, 95),
    "snow_heap_small": lambda: snow_heap(70, 30, 96),
    "snow_tuft": themed(SNOWY, lambda: tuft(56, 32, 97)),
    "icicles": lambda: icicles(90, 98),
    "icicles_long": lambda: icicles(150, 99),
    "deep_tree": themed(DEEP, lambda: tree(300, 460, 41, "round", (rgb("6a5038"), rgb("3a2a1c"), rgb("8a6c4c")))),
    "deep_tree_tall": themed(DEEP, lambda: tree(240, 500, 42, "tall", (rgb("5a4830"), rgb("30261a"), rgb("7a6448")))),
    "deep_tree_b": themed(DEEP, lambda: tree(280, 420, 43, "round", (rgb("6a5038"), rgb("3a2a1c"), rgb("8a6c4c")))),
    "deep_bush": themed(DEEP, lambda: bush(120, 70, 44, 2)),
    "deep_bush_small": themed(DEEP, lambda: bush(90, 54, 45, 0)),
    "deep_fern": themed(DEEP, lambda: fern(46)),
    "deep_tuft": themed(DEEP, lambda: tuft(60, 36, 47)),
    "deep_vine": themed(DEEP, lambda: vine(150, 48)),
    "deep_vine_short": themed(DEEP, lambda: vine(90, 49)),
    "toadstools": lambda: toadstool(120, 100, 50, 3),
    "toadstool_one": lambda: toadstool(80, 96, 51, 1),
    "stump": lambda: stump(52),
    "tree_round": lambda: tree(240, 360, 31, "round"),
    "tree_round_b": lambda: tree(260, 330, 32, "round"),
    "tree_tall": lambda: tree(200, 420, 33, "tall"),
    "glass_tree": themed(GLASS, lambda: tree(230, 380, 34, "tall", (rgb("e8f0ff"), rgb("8a9ac8"), rgb("ffffff")))),
    "glass_tree_round": themed(GLASS, lambda: tree(250, 340, 35, "round", (rgb("e0e8fa"), rgb("8090c0"), rgb("ffffff")))),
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
    "glass_bush_small": themed(GLASS, lambda: bush(88, 56, 11, 2)),
    "glass_bush_big": themed(GLASS, lambda: bush(128, 76, 12, 3)),
    "glass_tuft": themed(GLASS, lambda: tuft(56, 34, 14)),
    "glass_fern": themed(GLASS, lambda: fern(16)),
    "glass_vine": themed(GLASS, lambda: vine(110, 19)),
    "crystal_small": lambda: crystal_cluster(64, 56, 21),
    "crystal_big": lambda: crystal_cluster(112, 104, 22),
    "prism_post": lambda: prism_post(23),
    "crystal_drip_short": lambda: crystal_drip(72, 24),
    "crystal_drip_long": lambda: crystal_drip(120, 25),
}

if __name__ == "__main__":
    out = SPRITES / "decor"
    out.mkdir(parents=True, exist_ok=True)
    import sys
    for name, fn in PIECES.items():
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        fn().result().save(out / f"{name}.png", optimize=True)
    print("decor:", ", ".join(PIECES))
