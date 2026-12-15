"""Paints the parallax backdrop layers for each area in the smooth 2D style (horizontally tileable).

Rope Shoals: a dusk sky above an endless sea of clouds, with drifting islands at three depths.
Windlight Meadows: a bright late-morning sky over rolling green hills, windmills and kites.
Glass Reach: a violet-teal evening sky with aurora ribbons over crystal spires and glass trees.
Layers are painted at 2x the 480x270 view (960x540) and shown at scale 0.5 in Godot.
Writes assets/backdrops/<area>/<layer>.png.
Run:  python3 tools/art/draw_backdrops.py [area] [layer ...]   (area: rope_shoals, windlight_meadows, glass_reach)
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from draw_decor import leaf_clump
from paint import Paint, bezier, rgb, smooth_closed

ROOT = Path(__file__).resolve().parents[2]
W, H = 960, 540
SS = 2


def to_image(p: Paint, blur: float = 0.0) -> Image.Image:
    im = p.result()
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im


def wrap_x(p: Paint, fn) -> None:
    """Calls fn(offset) for -W, 0, +W so shapes crossing the edge wrap around (tileable layers)."""
    for off in (-p.w, 0, p.w):
        fn(off)


# ---------------------------------------------------------------- Rope Shoals

SKY_TOP, SKY_MID, SKY_LOW, SKY_GLOW = rgb("1d2350"), rgb("4b3f86"), rgb("c0708c"), rgb("ffc89a")


def sky() -> Image.Image:
    p = Paint(W, H, SS)
    full = np.ones((p.H, p.W), np.float32)
    p.fill(full, p.linear((0, 0), (0, H * 0.55), SKY_TOP, SKY_MID))
    p.fill(full, p.linear((0, H * 0.3), (0, H * 0.78), rgb("c0708c", 0.0), SKY_LOW))
    p.fill(full, p.radial(660, 380, 520, rgb("ffb88a", 0.85), rgb("ffb88a", 0.0), 0.8))
    p.fill(full, p.radial(660, 380, 180, rgb("ffe6c0", 0.9), rgb("ffe6c0", 0.0), 1.2))
    sun = p.ellipse(660, 380, 38, 38)
    p.glow(sun, rgb("fff4dc"), 14, 0.9)
    p.fill(sun, rgb("fff8ea"))
    rng = np.random.default_rng(7)
    for _ in range(110):  # stars, fading toward the glow
        x, y = float(rng.uniform(0, W)), float(rng.uniform(0, 230))
        a = float(np.clip(1 - y / 230, 0, 1)) * float(rng.uniform(0.35, 1.0))
        r = float(rng.choice([0.7, 0.9, 1.3]))
        p.fill(p.ellipse(x, y, r, r), rgb("f2efff", a))
    for y, x0, ln, a in ((300, 470, 330, 0.55), (326, 360, 220, 0.4), (346, 640, 260, 0.45), (250, 60, 240, 0.3)):
        streak = p.tapered([(x0, y), (x0 + ln * 0.5, y - 2), (x0 + ln, y)], 3, 1)
        p.fill(p.blur_mask(streak, 1.5), rgb("ffd2a8", a))
    return to_image(p)


def island(p: Paint, cx: float, top: float, half_w: float, depth: float, body: tuple, shade: tuple, rim: tuple,
           grass: tuple, seed: int, vines: bool = True) -> None:
    rng = np.random.default_rng(seed)
    pts = []
    for i in range(9):  # lumpy top, left to right
        u = -1 + 2 * i / 8
        pts.append((cx + u * half_w, top + (abs(u) ** 2) * 10 - float(rng.uniform(0, 6))))
    for i in range(1, 8):  # tapering, craggy underside, right to left
        u = 1 - 2 * i / 8
        d = depth * (1 - abs(u)) ** 1.3 * float(rng.uniform(0.75, 1.0))
        pts.append((cx + u * half_w * 0.9, top + 8 + d))

    def draw(off: float) -> None:
        shape = [(x + off, y) for x, y in pts]
        m = p.poly(smooth_closed(shape, 8, 0.8))
        p.fill(m, p.linear((0, top), (0, top + depth), body, shade))
        p.shade_edge(m, 6, 4, shade, 0.7, soft=3)
        cap = p.poly(smooth_closed([(x + off, y - 2) for x, y in pts[:9]] + [(cx + off + half_w * 0.95, top + 12),
                                                                          (cx + off - half_w * 0.95, top + 12)], 6, 0.6))
        p.fill(cap * m, grass)
        p.shade_edge(cap * m, 0, -2.5, rim, 0.9)
        if vines:
            for k in range(int(half_w / 14)):
                vx = cx + off + float(rng.uniform(-0.6, 0.6)) * half_w
                u = (vx - cx - off) / half_w
                y0 = top + 6 + depth * (1 - abs(u)) ** 1.3 * 0.6
                ln = float(rng.uniform(10, 34))
                p.fill(p.tapered(bezier((vx, y0), (vx + 4, y0 + ln * 0.4), (vx - 4, y0 + ln * 0.7), (vx, y0 + ln), 10),
                                 2.4, 0.6), shade)
    wrap_x(p, draw)


def far_islands() -> Image.Image:
    p = Paint(W * 2, H, SS)
    for i, (cx, top, hw, d) in enumerate(((120, 250, 70, 92), (500, 205, 44, 66), (840, 280, 82, 104),
                                          (1200, 190, 52, 78), (1520, 250, 96, 120), (1800, 225, 36, 50))):
        island(p, cx, top, hw, d, rgb("8c7cab"), rgb("6f6192"), rgb("e8c0c8"), rgb("a593b8"), 30 + i)
    return to_image(p, 1.6)


def cloud_band(base: float, size: float, seed: int, light: tuple, mid: tuple, dark: tuple, w: int = W,
               extra_bottom: int = 0) -> Image.Image:
    """A billowing cloud bank whose tops sit around `base`, filling everything below; lit from the sun."""
    p = Paint(w, H + extra_bottom, SS)
    rng = np.random.default_rng(seed)
    body = np.zeros((p.H, p.W), np.float32)
    x = 0.0
    puffs = []
    while x < w:
        r = float(rng.uniform(size * 0.6, size))
        cy = base + float(rng.uniform(-size * 0.25, size * 0.25)) + r * 0.3
        puffs.append((x, cy, r))
        x += r * float(rng.uniform(1.1, 1.7))
    for (px, cy, r) in puffs:
        for off in (-w, 0, w):
            body = np.maximum(body, p.ellipse(px + off, cy, r * 1.35, r * 0.85))
    yy = np.arange(p.H, dtype=np.float32)[:, None] / SS
    body = np.maximum(body, (yy > base + size * 0.5).astype(np.float32) * np.ones((1, p.W), np.float32))
    p.fill(body, p.linear((0, base - size), (0, base + size * 2.2), light, mid))
    p.fill(body, p.linear((0, base + size * 1.2), (0, H + extra_bottom), rgb("000000", 0.0), dark))
    # soft shadow under each puff's belly, bright rim on top
    for (px, cy, r) in puffs:
        for off in (-w, 0, w):
            belly = p.ellipse(px + off + r * 0.2, cy + r * 0.55, r * 1.2, r * 0.45)
            p.fill(p.blur_mask(belly, 4) * body, mid, 0.3)
    p.shade_edge(body, 0, -3, rgb("fff3ea"), 0.85, soft=2)
    return to_image(p)


def mid_islands() -> Image.Image:
    p = Paint(W * 2, H, SS)
    for i, (cx, top, hw, d) in enumerate(((240, 300, 110, 150), (860, 240, 60, 96), (1380, 320, 140, 170))):
        island(p, cx, top, hw, d, rgb("5c4f86"), rgb("3c3462"), rgb("f0b8b0"), rgb("6f8a7a"), 60 + i)
    # a distant lighthouse on the widest island, and a kite line strung between two islands
    lx, ly = 1400, 318
    tower = p.poly([(lx - 9, ly), (lx + 9, ly), (lx + 6, ly - 52), (lx - 6, ly - 52)])
    p.fill(tower, p.linear((lx - 9, 0), (lx + 9, 0), rgb("d8cfd8"), rgb("8a7e98")))
    p.fill(p.poly([(lx - 8, ly - 30), (lx + 8, ly - 30), (lx + 7.5, ly - 22), (lx - 8.2, ly - 22)]), rgb("b45a5a"))
    lamp = p.ellipse(lx, ly - 58, 5, 5)
    p.glow(lamp, rgb("ffd98a"), 8)
    p.fill(lamp, rgb("fff0c0"))
    p.fill(p.poly([(lx - 9, ly - 62), (lx + 9, ly - 62), (lx, ly - 74)]), rgb("3c3462"))
    line = bezier((300, 300), (420, 340), (620, 330), (840, 250), 40)
    p.fill(p.line_mask(line, 1.6), rgb("3c3462"))
    for k, t in enumerate((0.25, 0.5, 0.75)):
        x, y = line[int(t * 40)]
        flag = p.poly([(x - 4, y + 1), (x + 4, y + 1), (x, y + 11)])
        p.fill(flag, (rgb("f0952f"), rgb("4fd1c0"), rgb("e86b6b"))[k])
    return to_image(p, 0.6)


def tree(p: Paint, x: float, ground: float, height: float, lean: float, seed: int) -> None:
    """A wind-bent tree: a curved trunk and a few leaf clumps for a crown."""
    top = (x + lean, ground - height)
    trunk = p.tapered(bezier((x, ground + 6), (x + lean * 0.1, ground - height * 0.4), (x + lean * 0.7, ground - height * 0.7),
                             top, 16), height * 0.09, height * 0.04)
    p.fill(trunk, p.linear((x - 10, 0), (x + 10, 0), rgb("8a6a58"), rgb("4a3530")))
    rng = np.random.default_rng(seed)
    for k in range(4):
        cx = top[0] + float(rng.uniform(-0.35, 0.35)) * height * 0.6
        cy = top[1] + float(rng.uniform(-0.12, 0.15)) * height
        r = height * float(rng.uniform(0.22, 0.32))
        leaf_clump(p, cx, cy, r, r * 0.8, seed * 10 + k)


def foliage_band() -> Image.Image:
    """A dense layer of trees and bushes on a nearer island, hazed by the dusk air."""
    p = Paint(W, H + 180, SS)  # extra rows below so tall rooms never show a gap
    rng = np.random.default_rng(77)
    ground = 452.0
    for x, hgt, lean in ((60, 130, 20), (330, 105, -14), (600, 150, 26), (850, 120, -18)):
        for off in (-W, 0, W):
            tree(p, x + off, ground, hgt, lean, int(x))
    x = -40.0
    while x < W + 40:
        r = float(rng.uniform(24, 44))
        for off in (-W, 0, W):
            leaf_clump(p, x + off, ground - r * 0.3, r * 1.2, r * 0.8, abs(int(x)) + 3)
        x += r * float(rng.uniform(1.1, 1.6))
    yy = np.arange(p.H, dtype=np.float32)[:, None] / SS
    below = (yy > ground - 4).astype(np.float32) * np.ones((1, p.W), np.float32)
    p.fill(below, p.linear((0, ground), (0, H + 180), rgb("2f6a4a"), rgb("1c3a34")))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("6a5a96"), 0.55)  # distance haze toward the sky colour
    return to_image(p, 0.4)


def fog() -> Image.Image:
    p = Paint(W, H, SS)
    rng = np.random.default_rng(99)
    m = np.zeros((p.H, p.W), np.float32)
    for _ in range(14):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(H * 0.66, H * 0.86))
        for off in (-W, 0, W):
            m = np.maximum(m, p.ellipse(x + off, y, float(rng.uniform(80, 180)), float(rng.uniform(8, 18))))
    p.fill(p.blur_mask(m, 10), rgb("f4d2d6", 0.35))
    return to_image(p)


def rope_shoals() -> dict:
    """Layer name -> function that paints it."""
    return {
        "sky": sky,
        "far_islands": far_islands,
        "far_clouds": lambda: cloud_band(365, 46, 5, rgb("f6c6c0"), rgb("a184aa"), rgb("6f5d8c", 0.8)),
        "mid_islands": mid_islands,
        "near_clouds": lambda: cloud_band(462, 58, 9, rgb("fff0ec"), rgb("c9a6c0"), rgb("8a6f9e", 0.9), extra_bottom=180),
        "foliage": foliage_band,
        "fog": fog,
    }


# ---------------------------------------------------------------- Windlight Meadows

def meadow_sky() -> Image.Image:
    p = Paint(W, H, SS)
    full = np.ones((p.H, p.W), np.float32)
    p.fill(full, p.linear((0, 0), (0, H * 0.7), rgb("4f8fd6"), rgb("a8d4f0")))
    p.fill(full, p.linear((0, H * 0.45), (0, H * 0.85), rgb("fff2cc", 0.0), rgb("fff2cc", 0.8)))
    p.fill(full, p.radial(250, 110, 420, rgb("fff6d8", 0.7), rgb("fff6d8", 0.0), 0.9))
    sun = p.ellipse(250, 110, 30, 30)
    p.glow(sun, rgb("fffbe8"), 18, 0.9)
    p.fill(sun, rgb("fffdf4"))
    rng = np.random.default_rng(21)
    for _ in range(9):  # thin high clouds
        x, y = float(rng.uniform(0, W)), float(rng.uniform(40, 220))
        for off in (-W, 0, W):
            wisp = p.tapered([(x + off, y), (x + off + 70, y - 4), (x + off + 160, y)], 5, 1)
            p.fill(p.blur_mask(wisp, 3), rgb("ffffff", 0.55))
    return to_image(p)


def hills(p: Paint, base: float, amp: float, waves: tuple, seed: int, top: tuple, bottom: tuple,
          rim: tuple) -> np.ndarray:
    """A tileable band of rolling hills: everything below a sum of sine waves around `base`."""
    xs = np.arange(p.W, dtype=np.float32) / SS
    ridge = np.full_like(xs, base)
    rng = np.random.default_rng(seed)
    for n in waves:  # whole waves across the width keep the band tileable
        ridge -= amp * float(rng.uniform(0.4, 1.0)) * np.sin(2 * math.pi * n * xs / (p.W / SS) + float(rng.uniform(0, 6.3)))
    yy = np.arange(p.H, dtype=np.float32)[:, None] / SS
    body = np.clip(yy - ridge[None, :] + 0.5, 0.0, 1.0)
    p.fill(body, p.linear((0, base - amp * 2), (0, H + 180), top, bottom))
    p.shade_edge(body, 0, -3, rim, 0.8, soft=2)
    return ridge


def windmill(p: Paint, x: float, ground: float, height: float, body: tuple, shade: tuple, sail: tuple,
             turn: float) -> None:
    hw = height * 0.16
    tower = p.poly([(x - hw, ground), (x + hw, ground), (x + hw * 0.6, ground - height), (x - hw * 0.6, ground - height)])
    p.fill(tower, p.linear((x - hw, 0), (x + hw, 0), body, shade))
    p.fill(p.poly([(x - hw * 0.8, ground - height), (x + hw * 0.8, ground - height), (x, ground - height - hw * 1.1)]),
           shade)
    hub = (x, ground - height + hw * 0.2)
    for k in range(4):
        a = turn + k * math.pi / 2
        tip = (hub[0] + math.cos(a) * height * 0.62, hub[1] + math.sin(a) * height * 0.62)
        side = (math.cos(a + math.pi / 2) * height * 0.07, math.sin(a + math.pi / 2) * height * 0.07)
        mid = (hub[0] + math.cos(a) * height * 0.18, hub[1] + math.sin(a) * height * 0.18)
        p.fill(p.poly([mid, tip, (tip[0] + side[0], tip[1] + side[1]), (mid[0] + side[0], mid[1] + side[1])]), sail)
        p.fill(p.line_mask([hub, tip], 0.9), shade)
    p.fill(p.ellipse(hub[0], hub[1], 2.2, 2.2), shade)


def meadow_far_hills() -> Image.Image:
    p = Paint(W * 2, H, SS)
    ridge = hills(p, 330, 26, (2, 3, 5), 41, rgb("9cc8b8"), rgb("7fae9e"), rgb("e8f6e0"))
    for x, h, turn in ((300, 40, 0.3), (1130, 34, 1.0), (1560, 44, 0.7)):
        windmill(p, x, float(ridge[int(x * SS)]) + 4, h, rgb("d8e6e4"), rgb("94b4b0"), rgb("eef6f2"), turn)
    return to_image(p, 1.2)


def meadow_mid_hills() -> Image.Image:
    p = Paint(W * 2, H + 180, SS)
    ridge = hills(p, 400, 30, (2, 3, 4), 57, rgb("7cc46c"), rgb("3f8a52"), rgb("eaffc8"))
    rng = np.random.default_rng(58)
    for x in range(40, W * 2, 90):  # rows of crops striping the slopes
        g = float(ridge[int(x * SS)])
        stripe = p.tapered([(x - 30, g + 30), (x, g + 18), (x + 30, g + 30)], 2.2, 2.2)
        p.fill(p.blur_mask(stripe, 1), rgb("a6d46a", 0.6))
    for x, h, turn in ((520, 86, 0.2), (1460, 70, 0.9)):
        g = float(ridge[int(x * SS)]) + 6
        windmill(p, x, g, h, rgb("f4ead8"), rgb("b89a7e"), rgb("fff8ee"), turn)
    for k, (kx, ky, anchor) in enumerate(((820, 170, 760), (1050, 140, 1100), (1760, 190, 1700))):
        line = bezier((anchor, float(ridge[int(anchor * SS)])), (anchor + 20, 300), (kx - 30, ky + 60), (kx, ky + 14), 30)
        p.fill(p.line_mask(line, 0.8), rgb("4a5a6a", 0.7))
        kite = p.poly([(kx, ky - 16), (kx + 11, ky), (kx, ky + 14), (kx - 11, ky)])
        p.fill(kite, (rgb("f0952f"), rgb("e86b6b"), rgb("4fd1c0"))[k])
        p.fill(p.poly([(kx, ky - 16), (kx + 11, ky), (kx, ky)]), rgb("ffffff", 0.35))
        for t in range(3):  # bows on the tail
            bx, by = kx + 4 * math.sin(t * 1.5), ky + 22 + t * 9
            p.fill(p.poly([(bx - 4, by - 2), (bx + 4, by + 2), (bx - 4, by + 2), (bx + 4, by - 2)]), rgb("fff2cc"))
        p.fill(p.line_mask([(kx, ky + 14), (kx + 4, ky + 40)], 0.6), rgb("4a5a6a", 0.6))
    for _ in range(18):  # small round trees dotted along the hills
        x = float(rng.uniform(0, W * 2))
        g = float(ridge[int(x * SS) % p.W])
        r = float(rng.uniform(8, 14))
        leaf_clump(p, x, g - r * 0.6, r, r * 0.8, int(x))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("bfe0f0"), 0.25)
    return to_image(p, 0.5)


def meadow_foliage() -> Image.Image:
    """Nearer trees and hedges in full sunlight: only a light blue haze."""
    p = Paint(W, H + 180, SS)
    rng = np.random.default_rng(88)
    ground = 456.0
    for x, hgt, lean in ((110, 120, 12), (420, 96, -10), (700, 136, 16)):
        for off in (-W, 0, W):
            tree(p, x + off, ground, hgt, lean, int(x) + 5)
    x = -40.0
    while x < W + 40:
        r = float(rng.uniform(20, 36))
        for off in (-W, 0, W):
            leaf_clump(p, x + off, ground - r * 0.25, r * 1.2, r * 0.75, abs(int(x)) + 11)
        x += r * float(rng.uniform(1.2, 1.8))
    yy = np.arange(p.H, dtype=np.float32)[:, None] / SS
    below = (yy > ground - 4).astype(np.float32) * np.ones((1, p.W), np.float32)
    p.fill(below, p.linear((0, ground), (0, H + 180), rgb("4f9a4e"), rgb("2c5e3a")))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("a8d0e8"), 0.35)
    return to_image(p, 0.4)


def meadow_haze() -> Image.Image:
    p = Paint(W, H, SS)
    rng = np.random.default_rng(31)
    m = np.zeros((p.H, p.W), np.float32)
    for _ in range(12):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(H * 0.7, H * 0.9))
        for off in (-W, 0, W):
            m = np.maximum(m, p.ellipse(x + off, y, float(rng.uniform(90, 190)), float(rng.uniform(8, 16))))
    p.fill(p.blur_mask(m, 10), rgb("fffbe8", 0.3))
    return to_image(p)


def windlight_meadows() -> dict:
    """Layer name -> function; the layer names match the backdrop scene's parallax layers."""
    return {
        "sky": meadow_sky,
        "far_islands": meadow_far_hills,
        "far_clouds": lambda: cloud_band(372, 40, 15, rgb("ffffff"), rgb("d6e8f4"), rgb("9fc0d8", 0.6)),
        "mid_islands": meadow_mid_hills,
        "near_clouds": lambda: Image.new("RGBA", (W, H), (0, 0, 0, 0)),
        "foliage": meadow_foliage,
        "fog": meadow_haze,
    }


# ---------------------------------------------------------------- Glass Reach

def glass_sky() -> Image.Image:
    p = Paint(W, H, SS)
    full = np.ones((p.H, p.W), np.float32)
    p.fill(full, p.linear((0, 0), (0, H * 0.75), rgb("141a40"), rgb("3a4a8a")))
    p.fill(full, p.linear((0, H * 0.45), (0, H * 0.9), rgb("6ad8c8", 0.0), rgb("8ae0d8", 0.55)))
    for k, (y0, amp, col) in enumerate(((120, 30, rgb("6affd0")), (170, 24, rgb("a88aff")), (95, 18, rgb("8ad8ff")))):
        xs = np.linspace(-40, W + 40, 40)
        pts = [(x, y0 + amp * math.sin(x / 140 + k * 1.7) + 10 * math.sin(x / 47 + k)) for x in xs]
        ribbon = p.tapered(pts, 26, 26)
        p.fill(p.blur_mask(ribbon, 16), col[:3] + (0.35,))
        p.fill(p.blur_mask(p.tapered(pts, 5, 5), 4), col[:3] + (0.35,))
    rng = np.random.default_rng(17)
    for _ in range(140):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(0, 300))
        a = float(np.clip(1 - y / 300, 0, 1)) * float(rng.uniform(0.3, 1.0))
        r = float(rng.choice([0.7, 0.9, 1.3]))
        p.fill(p.ellipse(x, y, r, r), rgb("eafcff", a))
    moon = p.ellipse(760, 90, 22, 22)
    p.glow(moon, rgb("e4fbff"), 16, 0.8)
    p.fill(moon, rgb("f4feff"))
    p.fill(p.ellipse(768, 84, 19, 19) * moon, rgb("c8e8f4"), 0.6)
    return to_image(p)


def spire(p: Paint, x: float, ground: float, h: float, w: float, body: tuple, shade: tuple, hi: tuple) -> None:
    pts = [(x - w, ground), (x - w * 0.8, ground - h * 0.75), (x, ground - h), (x + w * 0.8, ground - h * 0.75), (x + w, ground)]
    m = p.poly(pts)
    p.fill(m, p.linear((x - w, 0), (x + w, 0), hi, shade))
    p.fill(p.poly([(x, ground), (x, ground - h), (x + w * 0.8, ground - h * 0.75), (x + w, ground)]) * m, shade, 0.6)
    p.fill(p.tapered([(x - w * 0.4, ground - h * 0.2), (x - w * 0.3, ground - h * 0.8)], 2, 0.8), rgb("ffffff", 0.6))
    del body


def glass_far_spires() -> Image.Image:
    p = Paint(W * 2, H, SS)
    ridge = hills(p, 360, 22, (2, 3, 5), 71, rgb("4a5a9a"), rgb("2e3a6a"), rgb("8ad8f0"))
    rng = np.random.default_rng(72)
    for _ in range(16):
        x = float(rng.uniform(0, W * 2))
        g = float(ridge[int(x * SS) % p.W]) + 6
        h = float(rng.uniform(50, 150))
        for off in (-W * 2, 0, W * 2):
            spire(p, x + off, g, h, h * 0.12, rgb("6a8ac8"), rgb("3a4a8a"), rgb("a8d8f8"))
    return to_image(p, 1.4)


def glass_tree(p: Paint, x: float, ground: float, height: float, seed: int) -> None:
    """A tree of glass: a pale trunk and a crown of faceted, glowing leaf-crystals."""
    trunk = p.tapered(bezier((x, ground + 6), (x - 4, ground - height * 0.4), (x + 6, ground - height * 0.7),
                             (x, ground - height), 16), height * 0.07, height * 0.03)
    p.fill(trunk, p.linear((x - 8, 0), (x + 8, 0), rgb("d8d0ec"), rgb("6a6090")))
    rng = np.random.default_rng(seed)
    for k in range(9):
        cx = x + float(rng.uniform(-0.4, 0.4)) * height * 0.6
        cy = ground - height + float(rng.uniform(-0.2, 0.25)) * height
        r = height * float(rng.uniform(0.1, 0.17))
        gem = p.poly([(cx, cy - r * 1.4), (cx + r, cy), (cx, cy + r * 1.1), (cx - r, cy)])
        p.glow(gem, rgb("8af0e0", 0.3), 4)
        p.fill(gem, p.linear((cx - r, cy - r), (cx + r, cy + r), rgb("d8fff6"), rgb("4aa8c0")))
        p.fill(p.poly([(cx, cy - r * 1.4), (cx + r, cy), (cx, cy)]), rgb("ffffff", 0.35))


def glass_mid() -> Image.Image:
    p = Paint(W * 2, H + 180, SS)
    ridge = hills(p, 410, 26, (2, 3, 4), 81, rgb("5a4a8a"), rgb("2a2448"), rgb("8ae0d8"))
    rng = np.random.default_rng(82)
    for x in range(60, W * 2, 150):
        x2 = x + float(rng.uniform(-30, 30))
        g = float(ridge[int(x2 * SS) % p.W]) + 4
        glass_tree(p, x2, g, float(rng.uniform(70, 110)), int(x))
    for x in (420, 1300):  # two tall lit spires with windows: towers of the glass folk
        g = float(ridge[int(x * SS)]) + 4
        spire(p, x, g, 190, 26, rgb("8ab0e0"), rgb("3a4a8a"), rgb("d8f4ff"))
        for k in range(4):
            win = p.ellipse(x - 4, g - 40 - k * 32, 3, 5)
            p.glow(win, rgb("bff4ff", 0.8), 5)
            p.fill(win, rgb("f4ffff"))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("3a4a8a"), 0.3)
    return to_image(p, 0.5)


def glass_foliage() -> Image.Image:
    p = Paint(W, H + 180, SS)
    rng = np.random.default_rng(91)
    ground = 456.0
    for x in (90, 360, 650, 880):
        for off in (-W, 0, W):
            glass_tree(p, x + off, ground, float(rng.uniform(110, 150)), int(x) + 1)
    yy = np.arange(p.H, dtype=np.float32)[:, None] / SS
    below = (yy > ground - 4).astype(np.float32) * np.ones((1, p.W), np.float32)
    p.fill(below, p.linear((0, ground), (0, H + 180), rgb("3a5a8a"), rgb("1a2040")))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("4a5a9a"), 0.45)
    return to_image(p, 0.4)


def glass_motes() -> Image.Image:
    """Floating specks of light that drift in front of the far layers."""
    p = Paint(W, H, SS)
    rng = np.random.default_rng(93)
    for _ in range(40):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(H * 0.2, H * 0.9))
        m = p.ellipse(x, y, 1.6, 1.6)
        p.glow(m, rgb("bff4ff", 0.7), 4)
        p.fill(m, rgb("ffffff", 0.9))
    fog = np.zeros((p.H, p.W), np.float32)
    for _ in range(10):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(H * 0.72, H * 0.9))
        for off in (-W, 0, W):
            fog = np.maximum(fog, p.ellipse(x + off, y, float(rng.uniform(90, 190)), float(rng.uniform(8, 16))))
    p.fill(p.blur_mask(fog, 10), rgb("8ae0d8", 0.22))
    return to_image(p)


def glass_reach() -> dict:
    return {
        "sky": glass_sky,
        "far_islands": glass_far_spires,
        "far_clouds": lambda: cloud_band(380, 38, 25, rgb("b8c8f0"), rgb("6a78b8"), rgb("3a4280", 0.7)),
        "mid_islands": glass_mid,
        "near_clouds": lambda: Image.new("RGBA", (W, H), (0, 0, 0, 0)),
        "foliage": glass_foliage,
        "fog": glass_motes,
    }


# ---------------------------------------------------------------- Deepwood

def deepwood_sky(top: str = "2e5a3a", bottom: str = "a8d890", light: str = "f4ffd0", canopy: str = "1e3a26",
                 rays: float = 1.0, gap_x: float = 300, stars: int = 0) -> Image.Image:
    """Under the canopy: green gloom, a bright gap far above, and slanting shafts of light
    (map looks recolour it: top and bottom colours, light colour and strength, canopy colour)."""
    p = Paint(W, H, SS)
    full = np.ones((p.H, p.W), np.float32)
    p.fill(full, p.linear((0, 0), (0, H), rgb(top), rgb(bottom)))
    rng0 = np.random.default_rng(300)
    for _ in range(stars):
        x, y = float(rng0.uniform(0, W)), float(rng0.uniform(40, H * 0.5))
        p.fill(p.ellipse(x, y, 1.0, 1.0), rgb("f4f2ff", float(rng0.uniform(0.3, 0.9))))
    p.fill(full, p.radial(gap_x, 40, 360, rgb(light, 0.75 * min(1.0, rays)), rgb(light, 0.0), 1.4))
    for x0, w, a in ((180, 60, 0.22), (300, 90, 0.28), (470, 50, 0.18), (640, 80, 0.2), (820, 40, 0.15)):
        ray = p.poly([(x0, -10), (x0 + w, -10), (x0 + w + 260, H + 10), (x0 + 200, H + 10)])
        p.fill(p.blur_mask(ray, 10), rgb(light, a * rays))
    rng = np.random.default_rng(301)
    leaves = np.zeros((p.H, p.W), np.float32)  # the canopy's ragged underside across the top
    for _ in range(60):
        x = float(rng.uniform(-40, W + 40))
        leaves = np.maximum(leaves, p.ellipse(x, float(rng.uniform(-30, 40)), float(rng.uniform(40, 90)), float(rng.uniform(20, 46))))
    p.fill(leaves, rgb(canopy, 0.85))
    return to_image(p, 0.8)


def trunk(p: Paint, x: float, ground: float, width: float, top: float, bark: tuple, shade: tuple, hi: tuple,
          seed: int) -> None:
    """A giant tree trunk rising out of view, flaring into roots at its foot."""
    rng = np.random.default_rng(seed)
    lean = float(rng.uniform(-14, 14))
    body = p.poly([(x - width * 0.5 + lean, top), (x + width * 0.5 + lean, top), (x + width * 0.55, ground - width * 0.6),
                   (x + width * 1.1, ground + 4), (x - width * 1.1, ground + 4), (x - width * 0.55, ground - width * 0.6)])
    p.fill(body, p.linear((x - width, 0), (x + width, 0), hi, shade))
    for k in range(5):  # bark furrows
        fx = x - width * 0.35 + k * width * 0.18 + float(rng.uniform(-3, 3))
        p.fill(p.tapered([(fx + lean, top), (fx + lean * 0.3, ground - width * 0.4), (fx * 0.98 + x * 0.02, ground)],
                         2.2, 1.4) * body, shade, 0.55)
    moss = p.tapered([(x - width * 0.3, ground), (x - width * 0.25 + lean * 0.3, ground - width * 2.2)], width * 0.35, 2) * body
    p.fill(p.blur_mask(moss, 2), rgb("6aa848", 0.35))
    del bark


def deepwood_far() -> Image.Image:
    p = Paint(W * 2, H, SS)
    ridge = hills(p, 380, 14, (2, 3, 5), 311, rgb("5a8a6a"), rgb("3a6a50"), rgb("a8d8a0"))
    rng = np.random.default_rng(312)
    for _ in range(14):
        x = float(rng.uniform(0, W * 2))
        g = float(ridge[int(x * SS) % p.W]) + 4
        w = float(rng.uniform(16, 30))
        for off in (-W * 2, 0, W * 2):
            trunk(p, x + off, g, w, -20, rgb("6a9a80"), rgb("4a7a64"), rgb("8ab8a0"), int(x))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("9ac8a8"), 0.35)
    return to_image(p, 1.6)


def mushroom(p: Paint, x: float, ground: float, h: float, cap: tuple, glow: bool) -> None:
    stem = p.tapered([(x, ground), (x + h * 0.05, ground - h)], h * 0.16, h * 0.12)
    p.fill(stem, rgb("efe4cc"))
    top = p.poly(smooth_closed([(x - h * 0.5, ground - h * 0.9), (x, ground - h * 1.35), (x + h * 0.55, ground - h * 0.9),
                                (x, ground - h * 0.82)], 8, 0.8))
    if glow:
        p.glow(top, cap[:3] + (0.5,), 8)
    p.fill(top, cap)
    for k in range(3):
        p.fill(p.ellipse(x - h * 0.22 + k * h * 0.2, ground - h * (1.05 + 0.08 * (k % 2)), h * 0.06, h * 0.05), rgb("ffffff", 0.8))


def deepwood_mid() -> Image.Image:
    p = Paint(W * 2, H + 180, SS)
    ridge = hills(p, 420, 18, (2, 3, 4), 321, rgb("3a6a40"), rgb("1e3a24"), rgb("8ac870"))
    rng = np.random.default_rng(322)
    for x in range(80, W * 2, 260):
        x2 = x + float(rng.uniform(-50, 50))
        g = float(ridge[int(x2 * SS) % p.W]) + 6
        trunk(p, x2, g, float(rng.uniform(34, 52)), -20, rgb("6a5a40"), rgb("3a3224"), rgb("8a7a58"), int(x2))
    for x in range(30, W * 2, 70):
        x2 = x + float(rng.uniform(-20, 20))
        g = float(ridge[int(x2 * SS) % p.W]) + 4
        mushroom(p, x2, g, float(rng.uniform(10, 22)), rgb(str(rng.choice(["7af0d0", "f0a0d8", "f8e080"]))), True)
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("4a7a50"), 0.3)
    return to_image(p, 0.6)


def deepwood_foliage() -> Image.Image:
    p = Paint(W, H + 180, SS)
    ground = 456.0
    rng = np.random.default_rng(331)
    for x in (140, 520, 860):
        for off in (-W, 0, W):
            trunk(p, x + off, ground, 60, -40, rgb("5a4a30"), rgb("2a2418"), rgb("7a6a48"), int(x))
    for x in range(0, W, 46):  # fern fronds along the floor
        for off in (-W, 0, W):
            fx = x + off + float(rng.uniform(-10, 10))
            for a in (-60, -30, 0, 30, 60):
                tip = (fx + math.sin(math.radians(a)) * 40, ground - math.cos(math.radians(a)) * 34)
                p.fill(p.tapered(bezier((fx, ground), (fx + (tip[0] - fx) * 0.3, ground - 30), tip, tip, 10), 6, 1),
                       rgb("2f6a34"))
    yy = np.arange(p.H, dtype=np.float32)[:, None] / SS
    below = (yy > ground - 4).astype(np.float32) * np.ones((1, p.W), np.float32)
    p.fill(below, p.linear((0, ground), (0, H + 180), rgb("2a4a28"), rgb("101a10")))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("2a4a30"), 0.4)
    return to_image(p, 0.4)


def deepwood_mist() -> Image.Image:
    p = Paint(W, H, SS)
    rng = np.random.default_rng(341)
    fog = np.zeros((p.H, p.W), np.float32)
    for _ in range(12):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(H * 0.7, H * 0.92))
        for off in (-W, 0, W):
            fog = np.maximum(fog, p.ellipse(x + off, y, float(rng.uniform(100, 200)), float(rng.uniform(10, 18))))
    p.fill(p.blur_mask(fog, 12), rgb("d8f0c8", 0.3))
    for _ in range(36):  # drifting spores
        x, y = float(rng.uniform(0, W)), float(rng.uniform(H * 0.2, H * 0.9))
        m = p.ellipse(x, y, 1.5, 1.5)
        p.glow(m, rgb("e8ffa0", 0.6), 4)
        p.fill(m, rgb("fbffe0", 0.9))
    return to_image(p)


def deepwood() -> dict:
    return {
        "sky": deepwood_sky,
        "far_islands": deepwood_far,
        "far_clouds": lambda: Image.new("RGBA", (W, H), (0, 0, 0, 0)),
        "mid_islands": deepwood_mid,
        "near_clouds": lambda: Image.new("RGBA", (W, H), (0, 0, 0, 0)),
        "foliage": deepwood_foliage,
        "fog": deepwood_mist,
    }


# ---------------------------------------------------------------- shared biome helpers

def plain_sky(stops: list, sun: tuple | None = None, seed: int = 0, puffs: int = 0, puff: tuple = (1, 1, 1, 0.8)) -> Image.Image:
    """A sky from colour stops [(fraction, colour)], an optional sun (x, y, r, colour, halo) and puffy clouds."""
    p = Paint(W, H, SS)
    full = np.ones((p.H, p.W), np.float32)
    p.fill(full, stops[0][1])
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        p.fill(full * (np.arange(p.H)[:, None] >= t0 * p.H), p.linear((0, t0 * H), (0, t1 * H), c0, c1))
    if sun:
        x, y, r, col, halo = sun
        p.fill(full, p.radial(x, y, r * 9, halo, halo[:3] + (0.0,), 0.9))
        disc = p.ellipse(x, y, r, r)
        p.glow(disc, halo, r * 0.5, 0.9)
        p.fill(disc, col)
    rng = np.random.default_rng(seed)
    for _ in range(puffs):
        cx, cy, sz = float(rng.uniform(0, W)), float(rng.uniform(60, H * 0.5)), float(rng.uniform(26, 60))
        body = sum(p.ellipse(cx + (k - 2) * sz * 0.45, cy - math.sin(k / 4 * math.pi) * sz * 0.35, sz * 0.5, sz * 0.38)
                   for k in range(5)).clip(0, 1)
        body = np.maximum(body, p.ellipse(cx, cy + sz * 0.1, sz * 1.2, sz * 0.22))
        p.fill(body, p.linear((0, cy - sz * 0.6), (0, cy + sz * 0.3), puff, puff[:3] + (puff[3] * 0.55,)))
    return to_image(p)


def palm_silhouette(p: Paint, x: float, ground: float, h: float, col: tuple, lean: float, seed: int) -> None:
    rng = np.random.default_rng(seed)
    top = (x + lean, ground - h)
    p.fill(p.tapered(bezier((x, ground), (x + lean * 0.1, ground - h * 0.4), (x + lean * 0.7, ground - h * 0.8), top, 28),
                     h * 0.045, h * 0.03), col)
    for ang in (-150, -110, -70, -30, 10, 50, 90, 130, 165):
        a = math.radians(ang - 90 + float(rng.uniform(-8, 8)))
        ln = h * float(rng.uniform(0.4, 0.5))
        droop = ln * (0.6 if abs(ang) > 80 else 0.25)
        tip = (top[0] + math.cos(a) * ln, top[1] + math.sin(a) * ln * 0.45 + droop)
        mid = (top[0] + math.cos(a) * ln * 0.55, top[1] + math.sin(a) * ln * 0.5 - ln * 0.12)
        p.fill(p.tapered(bezier(top, mid, tip, tip, 28), h * 0.06, 1.0), col)


def pine_silhouette(p: Paint, x: float, ground: float, h: float, col: tuple, snow: tuple | None) -> None:
    p.fill(p.tapered([(x, ground), (x, ground - h * 0.3)], h * 0.04, h * 0.03), col)
    for k in range(4):
        t = k / 3
        yb = ground - h * 0.12 - t * h * 0.6
        half = h * (0.26 - 0.17 * t)
        tier = p.poly([(x - half, yb), (x, yb - h * 0.32), (x + half, yb)])
        p.fill(tier, col)
        if snow:
            p.fill(p.poly([(x - half * 0.55, yb - h * 0.12), (x, yb - h * 0.32), (x + half * 0.45, yb - h * 0.14),
                           (x, yb - h * 0.18)]) * tier, snow)


def ground_band(p: Paint, ground: float, top: tuple, bottom: tuple) -> None:
    yy = np.arange(p.H, dtype=np.float32)[:, None] / SS
    below = (yy > ground - 4).astype(np.float32) * np.ones((1, p.W), np.float32)
    p.fill(below, p.linear((0, ground), (0, p.h), top, bottom))


# ---------------------------------------------------------------- Sunfall Isles (tropical)

def sunfall_sky() -> Image.Image:
    return plain_sky([(0, rgb("2a8ae0")), (0.55, rgb("7ad0f4")), (1, rgb("e0fbff"))],
                     sun=(700, 110, 34, rgb("fffef0"), rgb("fff4c0", 0.7)), seed=501, puffs=7)


def sunfall_far() -> Image.Image:
    """The warm sea far below, flat to the horizon, with a smoking volcano and green islets."""
    p = Paint(W * 2, H, SS)
    horizon = 360.0
    yy = np.arange(p.H, dtype=np.float32)[:, None] / SS
    sea = (yy > horizon).astype(np.float32) * np.ones((1, p.W), np.float32)
    p.fill(sea, p.linear((0, horizon), (0, H), rgb("5ae0e0"), rgb("1a8ab8")))
    rng = np.random.default_rng(511)
    for _ in range(90):  # sun glints on the water
        x, y = float(rng.uniform(0, W * 2)), float(rng.uniform(horizon + 6, H))
        p.fill(p.tapered([(x, y), (x + float(rng.uniform(10, 30)), y)], 1.2, 1.2), rgb("ffffff", 0.55))
    for x0 in (300, 1260):  # the volcano
        cone = p.poly(smooth_closed([(x0 - 200, horizon + 2), (x0 - 40, horizon - 150), (x0 + 40, horizon - 152),
                                     (x0 + 220, horizon + 2)], 6, 0.5))
        p.fill(cone, p.linear((0, horizon - 150), (0, horizon), rgb("7a9a8a"), rgb("4a7a70")))
        p.fill(p.poly([(x0 - 40, horizon - 150), (x0 + 40, horizon - 152), (x0 + 70, horizon - 110), (x0 - 72, horizon - 108)]) * cone,
               rgb("9aa8a0"))
        for k in range(4):  # a lazy plume of smoke
            p.fill(p.blur_mask(p.ellipse(x0 + k * 26, horizon - 175 - k * 30, 22 + k * 8, 14 + k * 5), 4), rgb("f4f4f0", 0.5 - k * 0.08))
    for x0, w0 in ((700, 120), (920, 70), (1640, 150), (1840, 60)):  # low islets with palms
        isl = p.ellipse(x0, horizon + 4, w0, 22)
        p.fill(isl, rgb("4aa070"))
        for k in range(int(w0 // 30)):
            palm_silhouette(p, x0 - w0 * 0.5 + k * 30, horizon - 6, 34, rgb("3a8a60"), 6, int(x0) + k)
    return to_image(p, 1.4)


def sunfall_clouds() -> Image.Image:
    p = Paint(W, H, SS)
    rng = np.random.default_rng(521)
    for _ in range(5):
        cx, cy, sz = float(rng.uniform(0, W)), float(rng.uniform(170, 300)), float(rng.uniform(40, 70))
        for off in (-W, 0, W):
            body = sum(p.ellipse(cx + off + (k - 2) * sz * 0.45, cy - math.sin(k / 4 * math.pi) * sz * 0.4, sz * 0.5, sz * 0.4)
                       for k in range(5)).clip(0, 1)
            p.fill(body, p.linear((0, cy - sz), (0, cy + sz * 0.3), rgb("ffffff", 0.85), rgb("d8f4ff", 0.5)))
    return to_image(p, 0.8)


def sunfall_mid() -> Image.Image:
    """Nearer islands: white beaches, jungle hills and leaning palms."""
    p = Paint(W * 2, H + 180, SS)
    ridge = hills(p, 430, 26, (2, 3, 5), 531, rgb("3ab86a"), rgb("1a7a50"), rgb("a8f0a0"))
    rng = np.random.default_rng(532)
    for x in range(40, W * 2, 90):
        x2 = x + float(rng.uniform(-25, 25))
        g = float(ridge[int(x2 * SS) % p.W]) + 6
        palm_silhouette(p, x2, g, float(rng.uniform(70, 120)), rgb("1f8a58"), float(rng.uniform(-30, 30)), int(x2))
    beach = np.clip((np.arange(p.H, dtype=np.float32)[:, None] / SS - (ridge[None, :] + 20)) / 3, 0, 1) * \
        np.clip(((ridge[None, :] + 40) - np.arange(p.H, dtype=np.float32)[:, None] / SS) / 3, 0, 1)
    p.fill(beach, rgb("f8e0a8", 0.8))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("7ad8c0"), 0.25)
    return to_image(p, 0.6)


def sunfall_foliage() -> Image.Image:
    """Big jungle leaves and palm fronds close to the camera along the bottom."""
    p = Paint(W, H + 180, SS)
    ground = 456.0
    rng = np.random.default_rng(541)
    for x in (120, 470, 820):
        for off in (-W, 0, W):
            palm_silhouette(p, x + off, ground + 10, 190, rgb("2a8a68"), float(rng.uniform(-40, 40)), int(x))
    for x in range(0, W, 40):
        for off in (-W, 0, W):
            fx = x + off + float(rng.uniform(-10, 10))
            for a in (-50, -20, 15, 45):
                ln = float(rng.uniform(30, 50))
                tip = (fx + math.sin(math.radians(a)) * ln, ground - math.cos(math.radians(a)) * ln * 0.8)
                p.fill(p.tapered(bezier((fx, ground), (fx + (tip[0] - fx) * 0.3, ground - ln * 0.7), tip, tip, 10), 12, 1),
                       rgb("1f8050"))
    ground_band(p, ground, rgb("2a7a4a"), rgb("0e3a2a"))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("1a6a48"), 0.35)
    return to_image(p, 0.4)


def sunfall_haze() -> Image.Image:
    p = Paint(W, H, SS)
    rng = np.random.default_rng(551)
    haze = np.zeros((p.H, p.W), np.float32)
    for _ in range(10):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(H * 0.72, H * 0.92))
        for off in (-W, 0, W):
            haze = np.maximum(haze, p.ellipse(x + off, y, float(rng.uniform(120, 220)), float(rng.uniform(8, 14))))
    p.fill(p.blur_mask(haze, 12), rgb("f0fffa", 0.25))
    return to_image(p)


def sunfall() -> dict:
    return {"sky": sunfall_sky, "far_islands": sunfall_far, "far_clouds": sunfall_clouds, "mid_islands": sunfall_mid,
            "near_clouds": lambda: Image.new("RGBA", (W, H), (0, 0, 0, 0)), "foliage": sunfall_foliage, "fog": sunfall_haze}


# ---------------------------------------------------------------- Sandsea (desert)

def sandsea_sky() -> Image.Image:
    return plain_sky([(0, rgb("3a7ad0")), (0.5, rgb("9ad0e8")), (0.85, rgb("f8e0b0")), (1, rgb("ffd8a0"))],
                     sun=(240, 90, 30, rgb("fffff0"), rgb("fff0c0", 0.8)), seed=601)


def mesa(p: Paint, x: float, ground: float, w: float, h: float, body: tuple, shade: tuple, band: tuple, seed: int) -> None:
    rng = np.random.default_rng(seed)
    top = ground - h
    m = p.poly(smooth_closed([(x - w * 0.62, ground), (x - w * 0.5, top + h * 0.2), (x - w * 0.42, top), (x + w * 0.4, top + 2),
                              (x + w * 0.48, top + h * 0.25), (x + w * 0.6, ground)], 4, 0.4))
    p.fill(m, p.linear((x - w * 0.5, 0), (x + w * 0.5, 0), body, shade))
    for k in range(3):
        y = top + h * (0.25 + 0.22 * k) + float(rng.uniform(-3, 3))
        p.fill(p.tapered([(x - w * 0.7, y), (x, y + 3), (x + w * 0.7, y - 2)], 3, 3) * m, band, 0.6)


def sandsea_far() -> Image.Image:
    """Mesas and buttes far across the dunes, pale with distance."""
    p = Paint(W * 2, H, SS)
    rng = np.random.default_rng(611)
    for x0 in range(120, W * 2, 360):
        x = x0 + float(rng.uniform(-60, 60))
        for off in (-W * 2, 0, W * 2):
            mesa(p, x + off, 400, float(rng.uniform(120, 260)), float(rng.uniform(70, 150)), rgb("e8b8a0"), rgb("b88a88"),
                 rgb("c89a90"), int(x))
    hills(p, 405, 8, (2, 3), 612, rgb("f0d0a8"), rgb("d8b088"), rgb("fff0d8"))
    return to_image(p, 1.6)


def sandsea_mid() -> Image.Image:
    """Rolling dunes with wind ripples, a few cacti and the tip of a half-buried ruin."""
    p = Paint(W * 2, H + 180, SS)
    ridge = hills(p, 430, 34, (2, 3, 5), 621, rgb("f4c888"), rgb("c88a50"), rgb("fff0c8"))
    rng = np.random.default_rng(622)
    for _ in range(40):  # ripples
        x, y = float(rng.uniform(0, W * 2)), float(rng.uniform(440, H + 160))
        p.fill(p.tapered([(x, y), (x + 30, y - 3), (x + 60, y)], 1.5, 1.5), rgb("d8a060", 0.5))
    for x in (380, 1340):  # a sunken obelisk
        g = float(ridge[int(x * SS) % p.W]) + 10
        ob = p.poly([(x - 18, g), (x + 18, g), (x + 12, g - 120), (x, g - 140), (x - 12, g - 120)])
        p.fill(ob, p.linear((x - 18, 0), (x + 18, 0), rgb("f0d0a0"), rgb("a87a58")))
    for x in range(100, W * 2, 220):
        x2 = x + float(rng.uniform(-40, 40))
        g = float(ridge[int(x2 * SS) % p.W]) + 4
        hgt = float(rng.uniform(30, 60))
        p.fill(p.tapered([(x2, g), (x2, g - hgt)], 6, 6), rgb("6a9a5a"))
        p.fill(p.tapered([(x2, g - hgt * 0.5), (x2 + 12, g - hgt * 0.55), (x2 + 12, g - hgt * 0.8)], 4, 4), rgb("6a9a5a"))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("f0c090"), 0.2)
    return to_image(p, 0.6)


def sandsea_foliage() -> Image.Image:
    p = Paint(W, H + 180, SS)
    ground = 456.0
    hills(p, ground - 20, 16, (1, 2, 3), 631, rgb("d89a5a"), rgb("8a5a34"), rgb("f8d098"))
    rng = np.random.default_rng(632)
    for x in range(0, W, 70):
        for off in (-W, 0, W):
            fx = x + off + float(rng.uniform(-15, 15))
            for a in (-30, -10, 10, 30):
                ln = float(rng.uniform(16, 30))
                p.fill(p.tapered([(fx, ground - 10), (fx + math.sin(math.radians(a)) * ln, ground - 10 - math.cos(math.radians(a)) * ln)],
                                 3, 0.6), rgb("a88a4a"))
    ground_band(p, ground, rgb("b87a48"), rgb("4a2a1a"))
    return to_image(p, 0.4)


def sandsea_dust() -> Image.Image:
    p = Paint(W, H, SS)
    rng = np.random.default_rng(641)
    dust = np.zeros((p.H, p.W), np.float32)
    for _ in range(12):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(H * 0.65, H * 0.9))
        for off in (-W, 0, W):
            dust = np.maximum(dust, p.ellipse(x + off, y, float(rng.uniform(150, 260)), float(rng.uniform(10, 20))))
    p.fill(p.blur_mask(dust, 14), rgb("ffe0b0", 0.32))
    return to_image(p)


def sandsea() -> dict:
    return {"sky": sandsea_sky, "far_islands": sandsea_far, "far_clouds": lambda: Image.new("RGBA", (W, H), (0, 0, 0, 0)),
            "mid_islands": sandsea_mid, "near_clouds": lambda: Image.new("RGBA", (W, H), (0, 0, 0, 0)),
            "foliage": sandsea_foliage, "fog": sandsea_dust}


# ---------------------------------------------------------------- Frostpeak (snowy mountains)

def frostpeak_sky() -> Image.Image:
    return plain_sky([(0, rgb("4a6ab8")), (0.55, rgb("a8c8ec")), (1, rgb("eef6ff"))],
                     sun=(620, 120, 26, rgb("ffffff"), rgb("e8f4ff", 0.7)), seed=701, puffs=4, puff=rgb("ffffff", 0.7))


def mountain(p: Paint, x: float, base: float, w: float, h: float, body: tuple, shade: tuple, snow: tuple, seed: int) -> None:
    rng = np.random.default_rng(seed)
    peak = (x + float(rng.uniform(-w * 0.1, w * 0.1)), base - h)
    m = p.poly([(x - w / 2, base), peak, (x + w / 2, base)])
    p.fill(m, body)
    p.fill(p.poly([peak, (x + w / 2, base), (peak[0] + w * 0.05, base)]) * m, shade)  # shadow side
    cap_y = base - h * 0.62
    lx = peak[0] - (cap_y - peak[1]) * (peak[0] - (x - w / 2)) / h
    rx = peak[0] + (cap_y - peak[1]) * ((x + w / 2) - peak[0]) / h
    hem = [(rx - (rx - lx) * t, cap_y + (14 if i % 2 else 0)) for i, t in enumerate(np.linspace(0, 1, 9))]
    cap = p.poly([peak] + hem)
    p.fill(cap * m, snow)


def frostpeak_far() -> Image.Image:
    p = Paint(W * 2, H, SS)
    rng = np.random.default_rng(711)
    for x0 in range(0, W * 2, 260):
        x = x0 + float(rng.uniform(-60, 60))
        for off in (-W * 2, 0, W * 2):
            mountain(p, x + off, 420, float(rng.uniform(280, 420)), float(rng.uniform(170, 280)), rgb("9ab0d0"), rgb("7a90b8"),
                     rgb("f4f8ff"), int(x))
    return to_image(p, 1.6)


def frostpeak_mid() -> Image.Image:
    p = Paint(W * 2, H + 180, SS)
    ridge = hills(p, 430, 30, (2, 3, 5), 721, rgb("f4f8ff"), rgb("a8bcd8"), rgb("ffffff"))
    rng = np.random.default_rng(722)
    for x in range(20, W * 2, 46):
        x2 = x + float(rng.uniform(-15, 15))
        g = float(ridge[int(x2 * SS) % p.W]) + 8
        pine_silhouette(p, x2, g, float(rng.uniform(60, 110)), rgb("3a6a70"), rgb("e8f2ff"))
    p.fill_inside(np.ones((p.H, p.W), np.float32), rgb("c8d8f0"), 0.3)
    return to_image(p, 0.6)


def frostpeak_foliage() -> Image.Image:
    p = Paint(W, H + 180, SS)
    ground = 456.0
    rng = np.random.default_rng(731)
    for x in range(30, W, 150):
        for off in (-W, 0, W):
            pine_silhouette(p, x + off + float(rng.uniform(-30, 30)), ground + 10, float(rng.uniform(220, 320)), rgb("1e3a44"),
                            rgb("c8d8ec"))
    hills(p, ground - 6, 10, (1, 2, 3), 732, rgb("e0ecfa"), rgb("6a82a8"), rgb("ffffff"))
    ground_band(p, ground + 10, rgb("8aa0c0"), rgb("1a2234"))
    return to_image(p, 0.4)


def frostpeak_snow() -> Image.Image:
    p = Paint(W, H, SS)
    rng = np.random.default_rng(741)
    mist = np.zeros((p.H, p.W), np.float32)
    for _ in range(10):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(H * 0.7, H * 0.92))
        for off in (-W, 0, W):
            mist = np.maximum(mist, p.ellipse(x + off, y, float(rng.uniform(120, 220)), float(rng.uniform(10, 16))))
    p.fill(p.blur_mask(mist, 12), rgb("ffffff", 0.35))
    for _ in range(50):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(0, H))
        p.fill(p.ellipse(x, y, 1.6, 1.6), rgb("ffffff", 0.7))
    return to_image(p)


def frostpeak() -> dict:
    return {"sky": frostpeak_sky, "far_islands": frostpeak_far, "far_clouds": lambda: Image.new("RGBA", (W, H), (0, 0, 0, 0)),
            "mid_islands": frostpeak_mid, "near_clouds": lambda: Image.new("RGBA", (W, H), (0, 0, 0, 0)),
            "foliage": frostpeak_foliage, "fog": frostpeak_snow}


AREAS = {"rope_shoals": rope_shoals, "windlight_meadows": windlight_meadows, "glass_reach": glass_reach,
         "deepwood": deepwood, "sunfall": sunfall, "sandsea": sandsea, "frostpeak": frostpeak}


if __name__ == "__main__":
    import sys
    args = sys.argv[1:]
    areas = [a for a in args if a in AREAS] or list(AREAS)
    wanted = {a for a in args if a not in AREAS}  # e.g. "foliage fog" to redraw only those layers
    for area in areas:
        out_dir = ROOT / "assets" / "backdrops" / area
        out_dir.mkdir(parents=True, exist_ok=True)
        for name, paint_layer in AREAS[area]().items():
            if wanted and name not in wanted:
                continue
            img = paint_layer()
            img.save(out_dir / f"{name}.png", optimize=True)
            print("wrote", (out_dir / f"{name}.png").relative_to(ROOT), img.size)
