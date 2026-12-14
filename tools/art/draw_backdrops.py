"""Paints the parallax backdrop layers for each area in the smooth 2D style (horizontally tileable).

Rope Shoals: a dusk sky above an endless sea of clouds, with drifting islands at three depths.
Layers are painted at 2x the 480x270 view (960x540) and shown at scale 0.5 in Godot.
Writes assets/backdrops/rope_shoals/<layer>.png.  Run:  python3 tools/art/draw_backdrops.py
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


if __name__ == "__main__":
    out_dir = ROOT / "assets" / "backdrops" / "rope_shoals"
    out_dir.mkdir(parents=True, exist_ok=True)
    import sys
    wanted = set(sys.argv[1:])  # e.g. "foliage fog" to redraw only those layers
    for name, paint_layer in rope_shoals().items():
        if wanted and name not in wanted:
            continue
        img = paint_layer()
        img.save(out_dir / f"{name}.png", optimize=True)
        print("wrote", (out_dir / f"{name}.png").relative_to(ROOT), img.size)
