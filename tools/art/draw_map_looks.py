"""Gives every field map its own look on top of its region's backdrop: its own sky (time of day,
weather, sun or moon, stars, aurora), a landmark layer (kites, rope bridges, a storm, lanterns...)
and a colour grade for the region's shared layers, so no two maps feel the same.

    python3 tools/art/draw_map_looks.py [look ...]
        -> assets/backdrops/looks/<look>/sky.png and landmark.png
        -> scenes/levels/backdrops/looks/<look>.tscn  (the region's backdrop scene, re-coloured)

A map picks its look in tools/levels/build_<area>.py (`m.look = "shoals_dawn"`), together with
its weather (tools/art/draw_weather.py) and light tint. Layers are 2x the 480x270 view, like the
region backdrops (tools/art/draw_backdrops.py).
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np
from PIL import Image

from draw_backdrops import H, SS, W, cloud_band, deepwood_sky, hills, island, mushroom, spire, to_image, trunk, windmill, wrap_x
from paint import Paint, bezier, rgb, smooth_closed


def godot_color(hex_value: str) -> str:
    """'fff4ec' or 'ffffffb0' -> 'Color(1, 0.957, 0.925, 1)' (how .tscn and .tres files write colours)."""
    h = hex_value.lstrip("#")
    parts = [int(h[i:i + 2], 16) / 255 for i in range(0, len(h), 2)] + ([1.0] if len(h) == 6 else [])
    return "Color(%s)" % ", ".join(f"{v:.4g}" for v in parts)

ROOT = Path(__file__).resolve().parents[2]
EMPTY = (0, 0, 0, 0)


# ---------------------------------------------------------------- skies

def sky(stops: list, glow: tuple | None = None, body: dict | None = None, stars: int = 0, star_depth: float = 0.45,
        aurora: list | None = None, wisps: tuple | None = None, seed: int = 1) -> Image.Image:
    """A sky from colour stops (fraction of the height, colour) top to bottom, with an optional
    glow (x, y, radius, colour), sun or moon, stars, aurora ribbons and thin clouds (count, colour)."""
    p = Paint(W, H, SS)
    full = np.ones((p.H, p.W), np.float32)
    p.fill(full, stops[0][1])
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        p.fill(full * (np.arange(p.H)[:, None] >= t0 * p.H), p.linear((0, t0 * H), (0, t1 * H), c0, c1))
    rng = np.random.default_rng(seed)
    for _ in range(stars):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(0, H * star_depth))
        a = float(np.clip(1 - y / (H * star_depth), 0, 1)) * float(rng.uniform(0.35, 1.0))
        r = float(rng.choice([0.7, 0.9, 1.3, 1.6]))
        p.fill(p.ellipse(x, y, r, r), rgb("f4f2ff", a))
    if aurora:
        for k, col in enumerate(aurora):
            y0, amp = 90 + k * 38, 26 - k * 4
            xs = np.linspace(-40, W + 40, 40)
            pts = [(x, y0 + amp * math.sin(x / 140 + k * 1.7) + 10 * math.sin(x / 47 + k)) for x in xs]
            p.fill(p.blur_mask(p.tapered(pts, 30, 30), 18), col[:3] + (0.4,))
            p.fill(p.blur_mask(p.tapered(pts, 6, 6), 4), col[:3] + (0.45,))
    if glow:
        gx, gy, gr, gc = glow
        p.fill(full, p.radial(gx, gy, gr, gc, gc[:3] + (0.0,), 0.8))
    if body:
        bx, by, br = body["x"], body["y"], body["r"]
        disc = p.ellipse(bx, by, br, br)
        p.glow(disc, body["halo"], br * 0.6, 0.9)
        p.fill(disc, body["color"])
        if body.get("kind") == "moon":
            p.fill(p.ellipse(bx + br * 0.35, by - br * 0.25, br * 0.85, br * 0.85) * disc, body["halo"], 0.45)
    if wisps:
        count, col = wisps
        for _ in range(count):
            x, y = float(rng.uniform(0, W)), float(rng.uniform(30, H * 0.5))
            ln = float(rng.uniform(90, 200))
            for off in (-W, 0, W):
                streak = p.tapered([(x + off, y), (x + off + ln * 0.5, y - 4), (x + off + ln, y)], 5, 1)
                p.fill(p.blur_mask(streak, 3), col)
    return to_image(p)


# ---------------------------------------------------------------- landmarks (1920x540: 960 world px)

def blank(w: int = W * 2) -> Paint:
    return Paint(w, H, SS)


def lighthouse_isle() -> Image.Image:
    """A far island with a little lighthouse whose beam sweeps the dawn sky."""
    p = blank()
    island(p, 1260, 300, 90, 110, rgb("b89aa8"), rgb("8a7090"), rgb("ffe0c0"), rgb("c8b0b8"), 91)
    x, g = 1280, 294
    p.fill(p.poly([(x - 9, g), (x + 9, g), (x + 6, g - 58), (x - 6, g - 58)]), rgb("f4ece4"))
    for y in (g - 16, g - 36):
        p.fill(p.poly([(x - 8.4, y), (x + 8.4, y), (x + 8, y - 8), (x - 8, y - 8)]), rgb("d86a5a"))
    p.fill(p.poly([(x - 9, g - 58), (x + 9, g - 58), (x, g - 72)]), rgb("6a4a5a"))
    lamp = p.ellipse(x, g - 62, 4, 4)
    p.glow(lamp, rgb("fff0b0"), 16, 1.0)
    beam = p.poly([(x, g - 62), (x - 420, g - 170), (x - 400, g - 120)])
    p.fill(p.blur_mask(beam, 8), rgb("fff4d0", 0.3))
    beam2 = p.poly([(x, g - 62), (x + 360, g - 130), (x + 350, g - 96)])
    p.fill(p.blur_mask(beam2, 8), rgb("fff4d0", 0.18))
    return to_image(p, 0.8)


def rope_bridges(rope: tuple, plank: tuple, pillar: tuple, pillar_sh: tuple) -> Image.Image:
    """Tall rock pillars far away, joined by long sagging rope bridges, a few of them frayed."""
    p = blank()
    xs = [120, 560, 980, 1420, 1800]
    tops = [210, 170, 230, 160, 200]
    for x, top in zip(xs, tops):
        def col(off: float, x=x, top=top) -> None:
            m = p.poly([(x + off - 30, H), (x + off - 22, top + 8), (x + off - 10, top), (x + off + 14, top + 4),
                        (x + off + 26, top + 14), (x + off + 32, H)])
            p.fill(m, p.linear((x + off - 30, 0), (x + off + 32, 0), pillar, pillar_sh))
            p.fill(p.ellipse(x + off, top + 4, 26, 7), rgb("a8c890", 0.8))
        wrap_x(p, col)
    for k in range(len(xs)):
        x0, y0 = xs[k] + 20, tops[k] + 6
        x1, y1 = (xs[(k + 1) % len(xs)] + (W * 2 if k + 1 == len(xs) else 0)) - 20, tops[(k + 1) % len(xs)] + 6
        frayed = k == 2
        sag = 40 + 10 * k
        pts = bezier((x0, y0), (x0 + (x1 - x0) * 0.3, y0 + sag), (x0 + (x1 - x0) * 0.7, y1 + sag), (x1, y1), 40)
        if frayed:  # snapped in the middle, the two halves hanging down
            half = len(pts) // 2
            left = pts[: half - 3] + [(pts[half - 3][0] + 4, pts[half - 3][1] + 60)]
            right = [(pts[half + 3][0] - 4, pts[half + 3][1] + 70)] + pts[half + 3:]
            segs = [left, right]
        else:
            segs = [pts]
        for seg in segs:
            for dy in (0, -10):
                p.fill(p.line_mask([(x, y + dy) for x, y in seg], 1.1), rope)
            for i in range(0, len(seg) - 1, 2):
                (ax, ay), (bx, by) = seg[i], seg[i + 1]
                p.fill(p.line_mask([(ax, ay), (bx, by)], 2.6), plank)
    return to_image(p, 0.9)


def hanging_ladders() -> Image.Image:
    """Rope ladders dropping from somewhere far above, swaying, with little kite-flags."""
    p = blank()
    rng = np.random.default_rng(33)
    for x in (140, 420, 760, 1080, 1340, 1700):
        bottom = float(rng.uniform(250, 380))
        lean = float(rng.uniform(-24, 24))
        for side in (-8, 8):
            pts = bezier((x + side, -10), (x + side + lean * 0.3, bottom * 0.4), (x + side + lean * 0.8, bottom * 0.7),
                         (x + side + lean, bottom), 30)
            p.fill(p.line_mask(pts, 1.4), rgb("8a6a5a", 0.85))
        for k in range(int(bottom / 18)):
            t = k * 18 / bottom
            cx = x + lean * t ** 1.4
            p.fill(p.line_mask([(cx - 8, k * 18), (cx + 8, k * 18)], 2.0), rgb("b08a6a", 0.85))
        fx = x + lean
        p.fill(p.poly([(fx, bottom), (fx + 18, bottom + 6), (fx, bottom + 12)]),
               (rgb("e86b6b"), rgb("4fd1c0"), rgb("f0c24a"))[int(x) % 3])
    return to_image(p, 0.7)


def kites(colors: list, count: int, seed: int, low: float = 120, high: float = 330, glow: bool = False) -> Image.Image:
    """Dozens of kites on long strings, their tails streaming in the wind."""
    p = blank()
    rng = np.random.default_rng(seed)
    for k in range(count):
        kx, ky = float(rng.uniform(0, W * 2)), float(rng.uniform(low, high))
        s = float(rng.uniform(0.6, 1.3))
        col = colors[k % len(colors)]

        def one(off: float, kx=kx, ky=ky, s=s, col=col) -> None:
            x = kx + off
            line = bezier((x, ky + 14 * s), (x - 20, ky + 120), (x - 60, ky + 240), (x - 90, H + 10), 30)
            p.fill(p.line_mask(line, 0.6), rgb("3a3a5a", 0.5))
            kite = p.poly([(x, ky - 16 * s), (x + 11 * s, ky), (x, ky + 14 * s), (x - 11 * s, ky)])
            if glow:
                p.glow(kite, col, 8, 0.6)
            p.fill(kite, col)
            p.fill(p.poly([(x, ky - 16 * s), (x + 11 * s, ky), (x, ky)]), rgb("ffffff", 0.35))
            tail = bezier((x, ky + 14 * s), (x + 10, ky + 30 * s), (x - 6, ky + 46 * s), (x + 12, ky + 62 * s), 12)
            p.fill(p.line_mask(tail, 0.8), col[:3] + (0.8,))
            for t in range(3):
                bx, by = tail[3 + t * 3]
                p.fill(p.poly([(bx - 3, by - 2), (bx + 3, by + 2), (bx - 3, by + 2), (bx + 3, by - 2)]), rgb("fff2cc"))
        wrap_x(p, one)
    return to_image(p, 0.5)


def storm() -> Image.Image:
    """Dark heavy clouds hanging low, with forked lightning lighting them from inside."""
    p = blank()
    rng = np.random.default_rng(61)
    for x0 in (300, 1250):
        y, x = 60.0, float(x0)
        pts = [(x, y)]
        while y < 330:
            y += float(rng.uniform(18, 34))
            x += float(rng.uniform(-26, 26))
            pts.append((x, y))
        bolt = p.line_mask(pts, 2.4)
        p.fill(p.blur_mask(p.ellipse(x0, 80, 170, 90), 30), rgb("b8a8ff", 0.45))
        p.glow(bolt, rgb("d8d0ff"), 10, 0.9)
        p.fill(bolt, rgb("ffffff"))
        fx, fy = pts[len(pts) // 2]
        p.fill(p.line_mask([(fx, fy), (fx + 40, fy + 50), (fx + 30, fy + 90)], 1.4), rgb("f4f0ff"))
    # cloud_band fills everything below `base`; flipped, it fills the top H - base pixels.
    clouds = cloud_band(H - 110, 60, 63, rgb("6a6a98"), rgb("40406a"), rgb("23234a"), w=W * 2).transpose(Image.FLIP_TOP_BOTTOM)
    return Image.alpha_composite(clouds, to_image(p, 0.6))


def anchor_chain() -> Image.Image:
    """A colossal chain hanging out of the night sky, ending in an old anchor half-sunk in the clouds."""
    p = blank()
    x = 1180
    for k in range(18):
        y = -20 + k * 22
        link = p.ellipse(x + math.sin(k * 0.3) * 6, y, 9 if k % 2 else 4, 13)
        p.fill(link, rgb("2a3050"))
        p.fill(p.ellipse(x + math.sin(k * 0.3) * 6, y, 5 if k % 2 else 1.5, 8) * link, rgb("10142a"))
        p.shade_edge(link, -2, -1, rgb("6a7aa8"), 0.6)
    ay = 410
    shank = p.poly([(x - 7, 380), (x + 7, 380), (x + 6, ay + 60), (x - 6, ay + 60)])
    arms = p.tapered(bezier((x - 80, ay + 10), (x - 60, ay + 70), (x + 60, ay + 70), (x + 80, ay + 10), 30), 11, 11)
    stock = p.poly([(x - 50, 392), (x + 50, 392), (x + 50, 400), (x - 50, 400)])
    anchor = np.maximum(np.maximum(shank, arms), stock)
    p.fill(anchor, rgb("2a3050"))
    p.shade_edge(anchor, -2, -2, rgb("6a7aa8"), 0.6)
    p.fill(p.blur_mask(p.ellipse(x, ay + 60, 160, 26), 10), rgb("b8c0e8", 0.25))
    return to_image(p, 1.0)


def big_windmills() -> Image.Image:
    p = blank()
    ridge = hills(p, 420, 20, (2, 3, 5), 77, rgb("c8905a", 0.0), rgb("c8905a", 0.0), rgb("ffffff", 0.0))
    del ridge
    for x, h, turn in ((260, 190, 0.4), (980, 230, 1.1), (1620, 170, 0.2)):
        windmill(p, x, 470, h, rgb("6a4a4a"), rgb("4a3040"), rgb("8a6a6a"), turn)
    return to_image(p, 1.0)


def sky_ships() -> Image.Image:
    """Little sailing ferries crossing the sunset cloud sea, and a long pier reaching out to them."""
    p = blank()
    for x, y, s, sail in ((420, 250, 1.0, rgb("fff0dc")), (1150, 200, 0.7, rgb("ffd8b8")), (1620, 280, 1.2, rgb("fff4e8"))):
        hull = p.poly([(x - 46 * s, y), (x + 50 * s, y), (x + 36 * s, y + 16 * s), (x - 34 * s, y + 16 * s)])
        p.fill(hull, rgb("6a3a3a"))
        p.fill(p.line_mask([(x, y), (x, y - 64 * s)], 2 * s), rgb("4a2a2a"))
        p.fill(p.poly([(x + 2, y - 62 * s), (x + 40 * s, y - 14 * s), (x + 2, y - 10 * s)]), sail)
        p.fill(p.poly([(x - 2, y - 52 * s), (x - 30 * s, y - 14 * s), (x - 2, y - 12 * s)]), sail[:3] + (0.85,))
        p.fill(p.poly([(x, y - 64 * s), (x + 16 * s, y - 60 * s), (x, y - 56 * s)]), rgb("e86b6b"))
        p.fill(p.blur_mask(p.ellipse(x, y + 18 * s, 60 * s, 6 * s), 4), rgb("fff0e0", 0.35))
    return to_image(p, 0.7)


def cave() -> Image.Image:
    """Replaces the sky: a cavern of violet rock with glowing crystal veins and hanging stalactites."""
    p = Paint(W, H, SS)
    full = np.ones((p.H, p.W), np.float32)
    p.fill(full, p.linear((0, 0), (0, H), rgb("1a1430"), rgb("2e2650")))
    rng = np.random.default_rng(47)
    for _ in range(14):  # crystal veins
        x, y = float(rng.uniform(0, W)), float(rng.uniform(40, H - 60))
        pts = [(x, y)]
        for _ in range(5):
            x += float(rng.uniform(10, 40))
            y += float(rng.uniform(-20, 20))
            pts.append((x, y))
        for off in (-W, 0, W):
            vein = p.line_mask([(a + off, b) for a, b in pts], 1.6)
            p.glow(vein, rgb("8ad8f0"), 6, 0.5)
            p.fill(vein, rgb("bff4ff", 0.7))
    for x in range(0, W, 46):  # stalactites
        h = float(rng.uniform(30, 120))
        x2 = x + float(rng.uniform(-10, 10))
        p.fill(p.poly([(x2 - 18, -2), (x2 + 18, -2), (x2 + 2, h), (x2 - 2, h)]), rgb("120e24"))
        p.fill(p.poly([(x2 - 4, h * 0.6), (x2 + 4, h * 0.6), (x2, h + 4)]), rgb("8ad8f0", 0.7))
    for _ in range(26):  # glowing crystal clusters on the far walls
        x, y = float(rng.uniform(0, W)), float(rng.uniform(120, H - 40))
        c = p.poly([(x - 6, y), (x, y - float(rng.uniform(14, 30))), (x + 6, y)])
        p.glow(c, rgb("a88ad8"), 8, 0.6)
        p.fill(c, rgb("d8c8ff", 0.8))
    p.fill(full, p.linear((0, H * 0.6), (0, H), rgb("2e2650", 0.0), rgb("4a3a7a", 0.8)))
    return to_image(p)


def frozen_spires() -> Image.Image:
    p = blank()
    rng = np.random.default_rng(83)
    for _ in range(10):
        x = float(rng.uniform(0, W * 2))
        h = float(rng.uniform(180, 320))
        for off in (-W * 2, 0, W * 2):
            spire(p, x + off, H + 10, h, h * 0.1, rgb("d8f0ff"), rgb("7ab0d8"), rgb("f4fcff"))
    return to_image(p, 1.6)


def lanterns() -> Image.Image:
    """Strings of warm paper lanterns swaying between the glass trees of the grove."""
    p = blank()
    rng = np.random.default_rng(29)
    for k in range(7):
        x0 = k * 280 + float(rng.uniform(-30, 30))
        x1 = x0 + 260
        y0, y1 = float(rng.uniform(90, 200)), float(rng.uniform(90, 200))
        sag = float(rng.uniform(30, 70))
        pts = bezier((x0, y0), (x0 + 80, y0 + sag), (x1 - 80, y1 + sag), (x1, y1), 30)

        def string(off: float, pts=pts) -> None:
            p.fill(p.line_mask([(a + off, b) for a, b in pts], 0.8), rgb("3a2a4a", 0.7))
            for i in range(3, len(pts) - 2, 5):
                lx, ly = pts[i][0] + off, pts[i][1] + 10
                lamp = p.ellipse(lx, ly, 6, 8)
                p.glow(lamp, rgb("ffb860"), 14, 0.7)
                p.fill(lamp, rgb("ffd890"))
                p.fill(p.line_mask([(lx - 6, ly), (lx + 6, ly)], 0.8), rgb("c86a3a", 0.8))
        wrap_x(p, string)
    return to_image(p, 0.6)


def moths() -> Image.Image:
    """Huge pale moths drifting across the big pink moon."""
    p = blank()
    rng = np.random.default_rng(37)
    for _ in range(9):
        x, y, s = float(rng.uniform(0, W * 2)), float(rng.uniform(60, 300)), float(rng.uniform(0.6, 1.4))
        tilt = float(rng.uniform(-0.4, 0.4))

        def moth(off: float, x=x, y=y, s=s, tilt=tilt) -> None:
            cx = x + off
            for side in (-1, 1):
                up = p.ellipse(cx + side * 16 * s, y - 6 * s, 16 * s, 11 * s, math.degrees(tilt) + side * 25)
                lo = p.ellipse(cx + side * 12 * s, y + 8 * s, 10 * s, 8 * s, math.degrees(tilt) - side * 25)
                wing = np.maximum(up, lo)
                p.glow(wing, rgb("ffd0f0"), 6, 0.4)
                p.fill(wing, rgb("f8e0f8", 0.85))
                p.fill(p.ellipse(cx + side * 16 * s, y - 6 * s, 4 * s, 4 * s), rgb("a88ad8", 0.8))
            p.fill(p.ellipse(cx, y, 3 * s, 10 * s), rgb("6a4a7a"))
        wrap_x(p, moth)
    return to_image(p, 0.6)


def crystal_heart() -> Image.Image:
    """The Aurora Heart: a giant crystal far away, pulling the aurora down into itself."""
    p = blank()
    x, y = 980, 300
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.3
        tip = (x + math.cos(a) * 160, y + math.sin(a) * 200)
        shard = p.poly([(x - 30, y + 40), tip, (x + 30, y + 40)])
        p.fill(shard, p.linear((x - 30, 0), (x + 30, 0), rgb("a8fff0"), rgb("4a8ab8")))
    core = p.ellipse(x, y - 20, 40, 50)
    p.glow(core, rgb("8ff0c8"), 60, 0.9)
    p.fill(core, rgb("e8fff4"))
    for k in range(3):
        stream = bezier((x - 400 + k * 300, -10), (x - 200 + k * 160, 80), (x - 40 + k * 40, 160), (x, y - 40), 30)
        p.fill(p.blur_mask(p.tapered(stream, 20, 4), 10), rgb("6affd0", 0.35))
    return to_image(p, 0.8)


def birds(color: tuple, count: int, seed: int) -> Image.Image:
    """Small flocks of birds gliding in loose V shapes."""
    p = blank()
    rng = np.random.default_rng(seed)
    for _ in range(count):
        fx, fy = float(rng.uniform(0, W * 2)), float(rng.uniform(60, 260))
        for k in range(int(rng.integers(3, 7))):
            x, y = fx - k * 16 + float(rng.uniform(-4, 4)), fy + abs(k - 2) * 7 + float(rng.uniform(-3, 3))
            s = float(rng.uniform(0.8, 1.2))
            p.fill(p.line_mask(bezier((x - 7 * s, y - 2), (x - 3 * s, y - 5 * s), (x - 1, y - 2), (x, y), 8), 1.2), color)
            p.fill(p.line_mask(bezier((x, y), (x + 1, y - 2), (x + 3 * s, y - 5 * s), (x + 7 * s, y - 2), 8), 1.2), color)
    return to_image(p, 0.4)


def rainbows() -> Image.Image:
    """Soft prism rainbows arching behind the spires: light split by the glass of the Reach."""
    p = blank()
    bands = [rgb("ff8a8a"), rgb("ffc86a"), rgb("fff08a"), rgb("8af0a8"), rgb("8ac8ff"), rgb("b89aff")]
    for cx, cy, r0 in ((520, 520, 300), (1500, 560, 380)):
        for k, col in enumerate(bands):
            r = r0 - k * 9
            pts = [(cx + r * math.cos(a), cy - r * math.sin(a)) for a in np.linspace(0.12, math.pi - 0.12, 60)]
            p.fill(p.blur_mask(p.line_mask(pts, 9), 4), col[:3] + (0.28,))
    return to_image(p, 1.0)


# ---------------------------------------------------------------- looks

def c(hex_value: str, a: float = 1.0) -> tuple:
    return rgb(hex_value, a)


# look name -> region backdrop scene, its sky painter, an optional landmark (painter, depth) and a
# colour for each shared layer ("*" for the rest; "hide" hides that layer).
# Depth "far" sits behind the region's mid layer, "near" just behind its foliage.
# ---------------------------------------------------------------- Deepwood landmarks

def elder_tree(glow: bool = False) -> Image.Image:
    """One colossal tree far off, wider than a house, its crown lost in the canopy."""
    p = Paint(W * 2, H, SS)
    for x in (520, 1480):
        trunk(p, x, H - 60, 120, -40, c("5a6a4a"), c("3a4a34"), c("7a8a64"), int(x))
        for d in (-1, 1):  # great roots
            p.fill(p.tapered(bezier((x + d * 60, H - 120), (x + d * 140, H - 90), (x + d * 200, H - 70), (x + d * 260, H - 50), 14),
                             50, 12), c("4a5a3e"))
        if glow:
            for k in range(7):
                spot = p.ellipse(x - 50 + k * 16, H - 140 - (k % 3) * 60, 5, 5)
                p.glow(spot, c("bfffd0", 0.8), 10)
                p.fill(spot, c("f4fff0"))
    return to_image(p, 1.0)


def glow_caps() -> Image.Image:
    """Giant glowing mushrooms rising between the trunks."""
    p = Paint(W * 2, H, SS)
    rng = np.random.default_rng(401)
    for x in range(60, W * 2, 180):
        x2 = x + float(rng.uniform(-40, 40))
        mushroom(p, x2, H - 70 + float(rng.uniform(-10, 10)), float(rng.uniform(60, 120)),
                 c(str(rng.choice(["7af0d0", "a8a0ff", "f0a0d8"]))), True)
    return to_image(p, 0.6)


def fallen_log() -> Image.Image:
    """A huge fallen tree lying across the forest, used as a bridge, with a rope rail."""
    p = Paint(W * 2, H, SS)
    for x0 in (100, 1060):
        log = p.tapered(bezier((x0, H - 150), (x0 + 250, H - 180), (x0 + 500, H - 170), (x0 + 760, H - 200), 30), 70, 50)
        p.fill(log, p.linear((0, H - 230), (0, H - 120), c("8a7050"), c("3a2c1e")))
        p.fill(p.tapered(bezier((x0, H - 175), (x0 + 250, H - 205), (x0 + 500, H - 195), (x0 + 760, H - 222), 30), 10, 8) * log,
               c("6aa848"), 0.7)
        end = p.ellipse(x0, H - 150, 22, 36)
        p.fill(end, c("e0c090"))
        for r in (14, 7):
            p.ink(p.ellipse(x0, H - 150, r, r * 1.6), c("a8805a"), 1.2)
    return to_image(p, 0.8)


def root_ruins() -> Image.Image:
    """Old stone arches of a forgotten people, wrapped in roots."""
    p = Paint(W * 2, H, SS)
    for x in (300, 980, 1600):
        g = H - 60
        for d in (-1, 1):
            p.fill(p.poly([(x + d * 90 - 18, g), (x + d * 90 + 18, g), (x + d * 86 + 14, g - 200), (x + d * 86 - 14, g - 200)]),
                   c("8a9a88"))
        arch = np.clip(p.ellipse(x, g - 200, 104, 70) - p.ellipse(x, g - 196, 72, 50), 0, 1)
        arch = arch * (np.arange(p.H)[:, None] / SS < g - 190)
        p.fill(arch, c("8a9a88"))
        for k in range(4):
            p.fill(p.tapered(bezier((x - 110 + k * 70, g - 260), (x - 80 + k * 50, g - 160), (x - 60 + k * 40, g - 90), (x - 70 + k * 45, g), 16),
                             9, 4), c("5a4a30"))
    p.fill_inside(np.ones((p.H, p.W), np.float32), c("8aa890"), 0.25)
    return to_image(p, 0.8)


# ---------------------------------------------------------------- Sunfall Isles landmarks

def shipwreck() -> Image.Image:
    """An old wrecked ship far out on the sandbar, its broken mast leaning, a tattered sail."""
    p = blank()
    for x in (420, 1380):
        hull = p.poly(smooth_closed([(x - 150, H - 120), (x + 130, H - 150), (x + 170, H - 110), (x + 120, H - 70),
                                     (x - 110, H - 66)], 6, 0.6))
        p.fill(hull, p.linear((0, H - 150), (0, H - 60), c("8a6a4a"), c("4a3424")))
        for k in range(5):
            p.fill(p.tapered([(x - 120 + k * 55, H - 128 + k * -5), (x - 110 + k * 55, H - 72)], 2.5, 2.5) * hull, c("3a2818"), 0.6)
        p.fill(p.tapered([(x + 10, H - 130), (x + 60, H - 330)], 7, 4), c("6a5038"))  # leaning mast
        p.fill(p.tapered([(x + 24, H - 200), (x + 110, H - 230)], 3, 2), c("6a5038"))
        sail = p.poly(smooth_closed([(x + 40, H - 300), (x + 100, H - 280), (x + 92, H - 230), (x + 70, H - 245), (x + 44, H - 220)], 5, 0.6))
        p.fill(sail, c("f0e4c8", 0.85))
        sand = p.ellipse(x, H - 62, 230, 20)
        p.fill(sand, c("f8e0a8"))
    return to_image(p, 0.9)


def waterfall() -> Image.Image:
    """A green cliff with a tall waterfall pouring into the lagoon, mist and a rainbow."""
    p = blank()
    for x in (520, 1480):
        cliff = p.poly(smooth_closed([(x - 260, H), (x - 220, H - 300), (x - 120, H - 360), (x + 140, H - 350),
                                      (x + 250, H - 280), (x + 280, H)], 6, 0.5))
        p.fill(cliff, p.linear((x - 260, 0), (x + 280, 0), c("5aa870"), c("2a6a50")))
        p.fill(p.tapered(bezier((x - 240, H - 320), (x - 100, H - 380), (x + 120, H - 370), (x + 260, H - 290), 20), 30, 20) * cliff,
               c("6ad070"), 0.8)
        fall = p.poly([(x - 30, H - 352), (x + 30, H - 350), (x + 46, H - 40), (x - 46, H - 40)])
        p.fill(fall, p.linear((x - 40, 0), (x + 40, 0), c("e8ffff"), c("8ad8f0")))
        for k in range(6):
            p.fill(p.tapered([(x - 24 + k * 10, H - 340), (x - 34 + k * 14, H - 50)], 1.4, 1.4), c("ffffff", 0.7))
        p.fill(p.blur_mask(p.ellipse(x, H - 40, 110, 30), 10), c("ffffff", 0.7))
        bow = np.clip(p.ellipse(x + 40, H - 40, 170, 170) - p.ellipse(x + 40, H - 40, 150, 150), 0, 1)
        bow = bow * (np.arange(p.H)[:, None] / SS < H - 40)
        p.fill(p.blur_mask(bow, 3), c("ffd8f0", 0.35))
    return to_image(p, 0.9)


def stone_faces() -> Image.Image:
    """Huge carved stone faces half swallowed by the jungle, vines down their cheeks."""
    p = blank()
    for x in (300, 900, 1560):
        g = H - 60
        head = p.poly(smooth_closed([(x - 70, g), (x - 80, g - 160), (x - 60, g - 260), (x + 60, g - 262), (x + 76, g - 160),
                                     (x + 66, g)], 6, 0.6))
        p.fill(head, p.linear((x - 80, 0), (x + 80, 0), c("a8b098"), c("6a7462")))
        p.fill(p.poly([(x - 50, g - 200), (x - 14, g - 196), (x - 14, g - 184), (x - 50, g - 186)]) * head, c("4a5446"))
        p.fill(p.poly([(x + 14, g - 196), (x + 50, g - 200), (x + 50, g - 186), (x + 14, g - 184)]) * head, c("4a5446"))
        p.fill(p.poly([(x - 8, g - 184), (x + 8, g - 184), (x + 14, g - 120), (x - 14, g - 120)]) * head, c("8a947e"))
        p.fill(p.poly([(x - 34, g - 90), (x + 34, g - 90), (x + 30, g - 78), (x - 30, g - 78)]) * head, c("4a5446"))
        for k in range(4):
            p.fill(p.tapered(bezier((x - 70 + k * 44, g - 262), (x - 66 + k * 44, g - 200), (x - 76 + k * 46, g - 130),
                                    (x - 70 + k * 45, g - 60 - k * 20), 14), 7, 3), c("3a8a4a"))
    return to_image(p, 0.9)


def coral_arches() -> Image.Image:
    """Arches of pink and orange coral rising out of a shallow sea at dusk."""
    p = blank()
    rng = np.random.default_rng(91)
    for x in (260, 760, 1240, 1700):
        g = H - 50
        span = float(rng.uniform(140, 220))
        top = g - float(rng.uniform(160, 240))
        arch = p.tapered(bezier((x - span / 2, g), (x - span / 2, top), (x + span / 2, top), (x + span / 2, g), 30), 34, 26)
        col = c(str(rng.choice(["f08a9a", "f0a070", "d88ad8"])))
        p.fill(arch, p.linear((0, top), (0, g), col, c("6a3a5a")))
        for _ in range(16):
            t = float(rng.uniform(0, 1))
            bx = x - span / 2 + span * t
            by = top + (g - top) * abs(t - 0.5) * 1.6
            p.fill(p.ellipse(bx, by, 5, 5), c("fff0f0", 0.7))
    return to_image(p, 0.9)


# ---------------------------------------------------------------- Sandsea landmarks

def sand_ships() -> Image.Image:
    """Little sand-skimmers with bright sails gliding over the far dunes."""
    p = blank()
    rng = np.random.default_rng(95)
    for x in (200, 640, 1100, 1560):
        y = H - 110 + float(rng.uniform(-30, 20))
        hull = p.poly(smooth_closed([(x - 50, y), (x + 54, y - 4), (x + 40, y + 14), (x - 40, y + 14)], 5, 0.6))
        p.fill(hull, c("8a5a3a"))
        p.fill(p.tapered([(x, y), (x + 2, y - 90)], 3, 2), c("5a3a24"))
        sail = p.poly(smooth_closed([(x + 4, y - 86), (x + 52, y - 30), (x + 4, y - 14)], 4, 0.5))
        p.fill(sail, c(str(rng.choice(["f06a4a", "f8d060", "4ab8c8", "ffffff"]))))
        p.fill(p.blur_mask(p.ellipse(x - 70, y + 12, 50, 6), 4), c("f8e0b0", 0.6))  # a dust trail
    return to_image(p, 0.9)


def oasis() -> Image.Image:
    """A blue pool ringed by date palms far across the sand."""
    p = blank()
    from draw_backdrops import palm_silhouette
    for x in (500, 1460):
        pool = p.ellipse(x, H - 70, 220, 26)
        p.fill(pool, p.linear((0, H - 96), (0, H - 44), c("8ae8f0"), c("2a90b8")))
        p.fill(p.ellipse(x - 60, H - 76, 60, 4), c("ffffff", 0.6))
        for k, dx in enumerate((-220, -170, -120, 130, 180, 230)):
            palm_silhouette(p, x + dx, H - 70, 110 + (k % 3) * 25, c("4a8a50"), -20 if dx < 0 else 20, int(x) + k)
    return to_image(p, 0.9)


def sunken_temple() -> Image.Image:
    """A great stepped temple half swallowed by the dunes, its doorway dark."""
    p = blank()
    for x in (480, 1440):
        g = H - 40
        for k in range(5):
            w = 300 - k * 52
            step = p.poly([(x - w, g - k * 46), (x + w, g - k * 46), (x + w - 14, g - (k + 1) * 46), (x - w + 14, g - (k + 1) * 46)])
            p.fill(step, p.linear((x - w, 0), (x + w, 0), c("f0c890"), c("a8784a")))
            p.fill(p.tapered([(x - w + 14, g - (k + 1) * 46), (x + w - 14, g - (k + 1) * 46)], 3, 3), c("fff0d0", 0.7))
        p.fill(p.poly([(x - 30, g - 140), (x + 30, g - 140), (x + 30, g - 230), (x, g - 250), (x - 30, g - 230)]), c("3a2418"))
        dune = p.ellipse(x - 200, g + 10, 260, 60)
        p.fill(dune, c("f4d090"))
    return to_image(p, 0.9)


def rune_obelisks() -> Image.Image:
    """Tall obelisks across the night desert, their carved runes glowing blue."""
    p = blank()
    rng = np.random.default_rng(97)
    for x in (180, 520, 860, 1240, 1620):
        g = H - 50
        h = float(rng.uniform(180, 280))
        ob = p.poly([(x - 22, g), (x + 22, g), (x + 16, g - h), (x, g - h - 30), (x - 16, g - h)])
        p.fill(ob, p.linear((x - 22, 0), (x + 22, 0), c("6a5a7a"), c("2a2238")))
        for k in range(5):
            rune = p.ellipse(x, g - h * 0.2 - k * h * 0.15, 5, 7)
            p.glow(rune, c("8ad8ff", 0.8), 8)
            p.fill(rune, c("e0f8ff"))
    return to_image(p, 0.8)


def dust_wall() -> Image.Image:
    """A towering wall of blowing sand rolling in from the horizon."""
    p = blank()
    rng = np.random.default_rng(99)
    wall = np.zeros((p.H, p.W), np.float32)
    for _ in range(40):
        x, y = float(rng.uniform(-100, W * 2 + 100)), float(rng.uniform(H * 0.35, H * 0.9))
        r = float(rng.uniform(80, 160))
        for off in (-W * 2, 0, W * 2):
            wall = np.maximum(wall, p.ellipse(x + off, y, r * 1.3, r))
    p.fill(p.blur_mask(wall, 16), p.linear((0, H * 0.3), (0, H), c("e8b878", 0.75), c("a86a3a", 0.9)))
    return to_image(p, 1.0)


def snow_cabins() -> Image.Image:
    """Little log cabins half buried in snow on the far slopes, smoke curling from their chimneys."""
    p = blank()
    rng = np.random.default_rng(101)
    for x in (260, 720, 1180, 1640):
        g = H - 90 + float(rng.uniform(-30, 20))
        body = p.poly([(x - 46, g), (x + 46, g), (x + 46, g - 44), (x - 46, g - 44)])
        p.fill(body, c("7a5236"))
        roof = p.poly([(x - 60, g - 40), (x, g - 86), (x + 60, g - 40)])
        p.fill(roof, c("f4faff"))
        p.fill(p.poly([(x - 60, g - 40), (x + 60, g - 40), (x + 52, g - 34), (x - 52, g - 34)]), c("c8dcf0"))
        win = p.poly([(x - 10, g - 30), (x + 10, g - 30), (x + 10, g - 12), (x - 10, g - 12)])
        p.glow(win, c("ffc870", 0.8), 10)
        p.fill(win, c("ffe0a0"))
        p.fill(p.poly([(x + 22, g - 70), (x + 34, g - 70), (x + 34, g - 92), (x + 22, g - 92)]), c("5a3a2a"))
        for k in range(5):  # smoke
            p.fill(p.blur_mask(p.ellipse(x + 30 + k * 10, g - 104 - k * 22, 10 + k * 3, 8 + k * 2), 4), c("ffffff", 0.45 - k * 0.07))
        p.fill(p.ellipse(x, g + 4, 110, 18), c("f4faff"))
    return to_image(p, 0.9)


def aurora_curtains() -> Image.Image:
    """Green and violet curtains of northern light rippling over the pines."""
    p = blank()
    for k, (col, y0, amp) in enumerate(((c("7affc0"), 90, 40), (c("b090ff"), 140, 50), (c("8af0ff"), 60, 30))):
        pts = []
        for i in range(41):
            x = i / 40 * W * 2
            pts.append((x, y0 + math.sin(i * 0.5 + k) * amp))
        for i in range(40):
            (x0, y0a), (x1, y1a) = pts[i], pts[i + 1]
            band = p.poly([(x0, y0a), (x1, y1a), (x1, y1a + 160), (x0, y0a + 160)])
            p.fill(p.blur_mask(band, 10), p.linear((0, y0a), (0, y0a + 160), col[:3] + (0.45,), col[:3] + (0.0,)))
    return to_image(p, 0.6)


def ice_arches() -> Image.Image:
    """Great arches of blue ice, glowing from inside, rising out of the snow."""
    p = blank()
    for x in (420, 1380):
        g = H - 30
        outer = p.tapered(bezier((x - 240, g), (x - 220, g - 360), (x + 220, g - 360), (x + 240, g), 30), 70, 50)
        p.glow(outer, c("bff4ff", 0.5), 16)
        p.fill(outer, p.linear((0, g - 300), (0, g), c("e8fbff"), c("6ab0e0")))
        p.fill(p.tapered(bezier((x - 216, g - 30), (x - 196, g - 320), (x + 196, g - 320), (x + 216, g - 30), 30), 8, 6), c("ffffff", 0.7))
        for dx in (-140, 0, 140):
            sp = p.poly([(x + dx - 30, g), (x + dx, g - 180 - abs(dx) * 0.4), (x + dx + 30, g)])
            p.fill(sp, p.linear((0, g - 200), (0, g), c("d8f4ff"), c("5a98d0")))
    return to_image(p, 0.85)


def snow_wall() -> Image.Image:
    """A white wall of driving snow sweeping across the mountains."""
    p = blank()
    rng = np.random.default_rng(103)
    wall = np.zeros((p.H, p.W), np.float32)
    for _ in range(40):
        x, y = float(rng.uniform(-100, W * 2 + 100)), float(rng.uniform(H * 0.3, H * 0.9))
        r = float(rng.uniform(80, 160))
        for off in (-W * 2, 0, W * 2):
            wall = np.maximum(wall, p.ellipse(x + off, y, r * 1.4, r))
    p.fill(p.blur_mask(wall, 18), p.linear((0, H * 0.3), (0, H), c("f4f8ff", 0.7), c("b8c8e0", 0.9)))
    return to_image(p, 1.0)


def light_spire() -> Image.Image:
    """A dark tower on a far peak, pulling a thin river of stolen light up into the sky."""
    p = blank()
    for x in (520, 1480):
        g = H - 60
        peak = p.poly([(x - 260, g + 40), (x, g - 180), (x + 260, g + 40)])
        p.fill(peak, p.linear((0, g - 180), (0, g + 40), c("e8f0ff"), c("6a7aa8")))
        tower = p.poly([(x - 18, g - 170), (x + 18, g - 170), (x + 10, g - 330), (x, g - 350), (x - 10, g - 330)])
        p.fill(tower, c("2a2440"))
        beam = p.tapered([(x, g - 350), (x + 20, 0)], 6, 22)
        p.glow(beam, c("ffd890", 0.7), 18)
        p.fill(beam, c("fff4c8", 0.85))
        p.glow(p.ellipse(x, g - 320, 8, 8), c("ffe0a0", 0.9), 14)
    return to_image(p, 0.85)


def city_skyline() -> Image.Image:
    """The capital's far districts at dusk: two rows of roofs, towers and domes on floating rock, the
    near row dotted with lit windows, flags on the spires and a few lantern balloons drifting above."""
    p = blank()
    rng = np.random.default_rng(311)
    for row, (base_y, col, rock, lit) in enumerate(((360, c("8a6a9a"), c("6a5a8a"), 0.25),
                                                    (410, c("4a3a64"), c("3a2e50"), 0.55))):
        x = -20.0
        while x < W * 2 + 20:
            w = float(rng.uniform(34, 80)) * (1.0 if row else 0.8)
            h = float(rng.uniform(50, 140)) * (0.7 if row == 0 else 1.0)
            kind = int(rng.integers(0, 5))
            top = base_y - h
            p.fill(p.poly([(x, base_y + 4), (x + w, base_y + 4), (x + w, top), (x, top)]), col)
            if kind == 0:  # pointed roof
                p.fill(p.poly([(x - 4, top + 1), (x + w + 4, top + 1), (x + w / 2, top - w * 0.6)]), col)
            elif kind == 1 and w > 50:  # dome
                p.fill(p.ellipse(x + w / 2, top, w * 0.42, w * 0.36), col)
            elif kind == 2:  # spire tower with a flag
                tx = x + w * 0.5
                p.fill(p.poly([(tx - 9, top), (tx + 9, top), (tx + 6, top - 70), (tx - 6, top - 70)]), col)
                p.fill(p.poly([(tx - 10, top - 70), (tx + 10, top - 70), (tx, top - 110)]), col)
                flag = p.poly([(tx, top - 110), (tx + 20, top - 104), (tx, top - 97)])
                p.fill(flag, c("ffb860") if row else c("d8a0b0"))
            if lit > 0:
                for wy in np.arange(top + 10, base_y - 6, 16):
                    for wx in np.arange(x + 7, x + w - 7, 13):
                        if rng.random() < lit:
                            win = p.poly([(wx, wy), (wx + 5, wy), (wx + 5, wy + 8), (wx, wy + 8)])
                            p.glow(win, c("ffc870", 0.6), 3)
                            p.fill(win, c("ffe4a0"))
            x += w + float(rng.uniform(-6, 14))
        rocks = p.poly([(-20, base_y)] + [(xx, base_y + 30 + 26 * math.sin(xx / 60 + row) + 14 * math.sin(xx / 23))
                                           for xx in np.linspace(-20, W * 2 + 20, 60)] + [(W * 2 + 20, base_y)])
        p.fill(rocks, rock)
    for _ in range(9):  # lantern balloons
        bx, by = float(rng.uniform(40, W * 2 - 40)), float(rng.uniform(80, 240))
        bal = p.ellipse(bx, by, 7, 9)
        p.glow(bal, c("ffb060", 0.7), 8)
        p.fill(bal, c("ffcf80"))
        p.fill(p.line_mask([(bx, by + 9), (bx, by + 16)], 1), c("6a4a3a"))
    return to_image(p, 1.0)


def frozen_falls() -> Image.Image:
    """A tall waterfall frozen solid in mid-fall, blue-white columns down a cliff."""
    p = blank()
    for x in (460, 1420):
        cliff = p.poly(smooth_closed([(x - 220, H), (x - 200, H - 380), (x - 80, H - 420), (x + 90, H - 410), (x + 210, H - 360), (x + 230, H)], 8, 0.6))
        p.fill(cliff, p.linear((x - 220, 0), (x + 230, 0), c("8a9ac0"), c("4a5a80")))
        for k in range(7):
            dx = -90 + k * 30
            col = p.tapered([(x + dx, H - 400), (x + dx + (k % 2) * 6, H - 40)], 18, 24)
            p.fill(col, p.linear((0, H - 400), (0, H), c("f4fcff"), c("8ac8f0")))
        p.fill(p.ellipse(x, H - 30, 180, 30), c("f4faff"))
    return to_image(p, 0.9)


LOOKS = {
    # ---- Rope Shoals: the starting islands, each map a different hour and weather
    "shoals_dawn": dict(
        base="rope_shoals",
        sky=lambda: sky([(0, c("3a4a8a")), (0.35, c("b88ab8")), (0.7, c("ffc8a8")), (1, c("ffe8c8"))],
                        glow=(240, 360, 520, c("fff0c8", 0.8)), stars=30, star_depth=0.25,
                        body=dict(x=240, y=360, r=34, color=c("fffbea"), halo=c("ffe8b0")), wisps=(10, c("fff0e8", 0.5))),
        landmark=(lighthouse_isle, "far"), grade={"*": "fff4ec", "fog": "fff0e0"}),
    "shoals_noon": dict(
        base="rope_shoals",
        sky=lambda: sky([(0, c("3a7ad8")), (0.6, c("8ac4f0")), (1, c("dff2ff"))], glow=(700, 90, 400, c("ffffff", 0.6)),
                        body=dict(x=700, y=90, r=30, color=c("fffef4"), halo=c("fffbe0")), wisps=(14, c("ffffff", 0.6)),
                        seed=5),
        landmark=(lambda: rope_bridges(c("6a5040"), c("a8805a"), c("9ab0c8"), c("6a809e")), "far"),
        grade={"*": "dfeaff", "far_islands": "c8daf4", "far_clouds": "ffffff", "near_clouds": "ffffff", "fog": "e8f4ff"}),
    "shoals_gold": dict(
        base="rope_shoals",
        sky=lambda: sky([(0, c("5a7ab8")), (0.45, c("f0c890")), (1, c("ffd890"))], glow=(820, 300, 480, c("ffe0a0", 0.8)),
                        body=dict(x=820, y=300, r=36, color=c("fff4d0"), halo=c("ffd890")), wisps=(8, c("fff0c8", 0.5)),
                        seed=9),
        landmark=(hanging_ladders, "near"), grade={"*": "ffecc8", "fog": "ffe0b0"}),
    "shoals_gale": dict(
        base="rope_shoals",
        sky=lambda: sky([(0, c("3a4a5a")), (0.5, c("6a8090")), (1, c("a8b8c0"))], wisps=(30, c("e8f0f4", 0.35)), seed=13),
        landmark=(lambda: cloud_band(H - 140, 50, 17, c("8a9aa8"), c("5a6a7a"), c("3a4a5a"), w=W * 2)
                  .transpose(Image.FLIP_TOP_BOTTOM), "far"),
        grade={"*": "b8c4cc", "fog": "d0dce0"}),
    "shoals_twilight": dict(
        base="rope_shoals",
        sky=lambda: sky([(0, c("1a1a4a")), (0.4, c("5a3a8a")), (0.75, c("d8709a")), (1, c("ffb0a0"))],
                        glow=(480, 420, 520, c("ff9a8a", 0.7)), stars=90, seed=21),
        landmark=(lambda: kites([c("f0952f"), c("e86b6b"), c("4fd1c0"), c("f0d04a"), c("a88aff")], 22, 4, glow=True),
                  "near"),
        grade={"*": "e8c8e0"}),
    "shoals_storm": dict(
        base="rope_shoals",
        sky=lambda: sky([(0, c("141432")), (0.5, c("2a2a50")), (1, c("4a4a70"))], seed=25),
        landmark=(storm, "far"), grade={"*": "8a8aaa", "fog": "9a9ac0", "near_clouds": "7a7aa0"}),
    "shoals_night": dict(
        base="rope_shoals",
        sky=lambda: sky([(0, c("080c24")), (0.6, c("1a2450")), (1, c("3a4a7a"))], stars=200, star_depth=0.7,
                        body=dict(kind="moon", x=320, y=110, r=40, color=c("f4f8ff"), halo=c("b8c8f0")), seed=29),
        landmark=(anchor_chain, "far"), grade={"*": "7a88c0", "fog": "a8b8e8", "near_clouds": "8a98d0"}),
    # ---- Windlight Meadows: green farmland, one hour of the day per map
    "meadow_morning": dict(
        base="windlight_meadows",
        sky=lambda: sky([(0, c("4f8fd6")), (0.6, c("a8d4f0")), (1, c("fff2cc"))], glow=(250, 110, 420, c("fff6d8", 0.7)),
                        body=dict(x=250, y=110, r=30, color=c("fffdf4"), halo=c("fffbe8")), wisps=(9, c("ffffff", 0.55)),
                        seed=41),
        landmark=(lambda: birds(c("3a4a6a", 0.7), 5, 42), "far"), grade={}),
    "meadow_kites": dict(
        base="windlight_meadows",
        sky=lambda: sky([(0, c("2a78d8")), (0.55, c("7ac0f0")), (1, c("e8f8ff"))], glow=(760, 70, 380, c("ffffff", 0.6)),
                        body=dict(x=760, y=70, r=28, color=c("ffffff"), halo=c("fffbe8")), wisps=(5, c("ffffff", 0.7)),
                        seed=43),
        landmark=(lambda: kites([c("f0952f"), c("e86b6b"), c("4fd1c0"), c("f0d04a"), c("ffffff"), c("5a8ae8")], 18, 44,
                                low=60, high=260), "far"),
        grade={"*": "f4fbff"}),
    "meadow_golden": dict(
        base="windlight_meadows",
        sky=lambda: sky([(0, c("6a88c8")), (0.45, c("f8c890")), (1, c("ffb870"))], glow=(700, 330, 520, c("ffd090", 0.85)),
                        body=dict(x=700, y=330, r=38, color=c("fff0c8"), halo=c("ffc070")), wisps=(10, c("ffe0b0", 0.55)),
                        seed=45),
        landmark=(big_windmills, "near"), grade={"*": "ffdcb0", "fog": "ffd8a0"}),
    "meadow_sunset": dict(
        base="windlight_meadows",
        sky=lambda: sky([(0, c("3a2a6a")), (0.35, c("c8608a")), (0.7, c("ff9a6a")), (1, c("ffd08a"))],
                        glow=(480, 400, 560, c("ff9a6a", 0.8)), body=dict(x=480, y=410, r=44, color=c("ffe8c0"), halo=c("ff9a6a")),
                        stars=25, star_depth=0.2, seed=47),
        landmark=(sky_ships, "far"), grade={"*": "f4b8a8", "fog": "ffb8a0"}),
    "meadow_evening": dict(
        base="windlight_meadows",
        sky=lambda: sky([(0, c("10184a")), (0.5, c("2a4a8a")), (0.85, c("6a7ac0")), (1, c("c8a8d8"))], stars=140,
                        body=dict(kind="moon", x=760, y=100, r=26, color=c("fffbea"), halo=c("d8d8ff")), seed=49),
        landmark=(lambda: birds(c("1a2040", 0.6), 3, 50), "far"), grade={"*": "8a9ad0", "fog": "a8b0e0"}),
    "windlight_town": dict(
        base="rope_shoals",
        sky=lambda: sky([(0, c("2a2a6a")), (0.4, c("7a5aa8")), (0.75, c("f0a0a8")), (1, c("ffd8b0"))],
                        glow=(700, 420, 480, c("ffc0a0", 0.7)), stars=60, star_depth=0.3, seed=51),
        landmark=(lanterns, "near"), grade={"*": "f4dcec"}),
    # ---- Glass Reach: crystal and light; day, cave, ice, lanterns, moths, aurora
    "glass_day": dict(
        base="glass_reach",
        sky=lambda: sky([(0, c("5ab0e0")), (0.6, c("a8e8f4")), (1, c("f0fcff"))], glow=(300, 90, 380, c("ffffff", 0.7)),
                        body=dict(x=300, y=90, r=30, color=c("ffffff"), halo=c("e8fcff")), wisps=(8, c("ffffff", 0.5)), seed=61),
        landmark=(rainbows, "far"), grade={"*": "e8f8ff", "far_clouds": "ffffff"}),
    "glass_cave": dict(
        base="glass_reach", sky=cave, landmark=None,
        grade={"far_islands": "hide", "far_clouds": "hide", "mid_islands": "6a5a9a", "foliage": "5a4a8a", "fog": "c8b8ff"}),
    "glass_ice": dict(
        base="glass_reach",
        sky=lambda: sky([(0, c("4a6aa8")), (0.5, c("a8c8f0")), (1, c("e8f4ff"))], wisps=(18, c("ffffff", 0.45)),
                        body=dict(x=640, y=120, r=24, color=c("ffffff"), halo=c("e0f0ff")), seed=63),
        landmark=(frozen_spires, "far"), grade={"*": "dcecff", "fog": "ffffff"}),
    "glass_lanterns": dict(
        base="glass_reach",
        sky=lambda: sky([(0, c("0c1030")), (0.6, c("202a5a")), (1, c("4a3a6a"))], stars=160, seed=65),
        landmark=(lanterns, "near"), grade={"*": "8a82b8", "fog": "ffc890"}),
    "glass_moths": dict(
        base="glass_reach",
        sky=lambda: sky([(0, c("2a1a4a")), (0.45, c("8a4a8a")), (1, c("f0a8c8"))], stars=70,
                        body=dict(kind="moon", x=480, y=170, r=70, color=c("ffe8f4"), halo=c("ffb8d8")), seed=67),
        landmark=(moths, "far"), grade={"*": "e8c0e0"}),
    "glass_aurora": dict(
        base="glass_reach",
        sky=lambda: sky([(0, c("060a20")), (0.7, c("1a2a5a")), (1, c("2a5a6a"))], stars=200, star_depth=0.6,
                        aurora=[c("6affd0"), c("a88aff"), c("8ad8ff"), c("6affd0")], seed=69),
        landmark=None, grade={"*": "8a9ac8"}),
    "glass_heart": dict(
        base="glass_reach",
        sky=lambda: sky([(0, c("041418")), (0.6, c("0a3a3a")), (1, c("1a6a5a"))], stars=120,
                        aurora=[c("6affd0"), c("8affe0"), c("4ad8a8")], seed=71),
        landmark=(crystal_heart, "far"), grade={"*": "88c0b8"}),
    # ---- Deepwood: the forest continent; under the canopy, each map a different light
    "deep_town": dict(
        base="deepwood", sky=lambda: deepwood_sky("3a3a5a", "e8b880", "ffd8a0", "202a24", 0.8, 700),
        landmark=(lanterns, "near"), grade={"*": "ffe8d0", "fog": "ffd8a8"}),
    "deep_morning": dict(
        base="deepwood", sky=lambda: deepwood_sky("3a7a4a", "d8f0a8", "fffbe0", "1e4a2a", 1.3, 260),
        landmark=(elder_tree, "far"), grade={"*": "f4ffe8"}),
    "deep_glow": dict(
        base="deepwood", sky=lambda: deepwood_sky("0a1426", "1e3a4a", "8af0e0", "0a1a1a", 0.35, 500, 60),
        landmark=(glow_caps, "far"), grade={"*": "6a8aa8", "fog": "a8fff0"}),
    "deep_rain": dict(
        base="deepwood", sky=lambda: deepwood_sky("3a4a44", "8a9a90", "e0e8e0", "1e2a24", 0.3, 600),
        landmark=(fallen_log, "far"), grade={"*": "a8b8b0", "fog": "e0ece8"}),
    "deep_ruins": dict(
        base="deepwood", sky=lambda: deepwood_sky("5a4a2a", "f0c070", "ffe0a0", "3a2a18", 1.1, 760),
        landmark=(root_ruins, "far"), grade={"*": "ffe0b8", "fog": "ffd8a0"}),
    "deep_elder": dict(
        base="deepwood", sky=lambda: deepwood_sky("1a1a3a", "5a6a8a", "c8d8ff", "101820", 0.6, 480, 80),
        landmark=(lambda: elder_tree(True), "far"), grade={"*": "98a8c8", "fog": "c8e0ff"}),
    # ---- Sunfall Isles: the tropical continent, from bright beaches to storms and dusk reefs
    "sun_town": dict(
        base="sunfall", sky=lambda: sky([(0, c("3a3a8a")), (0.4, c("e86a8a")), (0.75, c("ffb070")), (1, c("ffe0a0"))],
                                        glow=(480, 400, 480, c("ffd890", 0.85)), stars=20, star_depth=0.2,
                                        body=dict(x=480, y=400, r=44, color=c("fff4c0"), halo=c("ffc070")), seed=81),
        landmark=(lanterns, "near"), grade={"*": "ffe4d0", "fog": "ffd0a0"}),
    "sun_beach": dict(
        base="sunfall", sky=lambda: sky([(0, c("4a9ae8")), (0.6, c("a8e0f8")), (1, c("fff4e0"))], glow=(220, 380, 420, c("fff0c8", 0.7)),
                                         body=dict(x=220, y=380, r=30, color=c("fffbea"), halo=c("ffe8b0")),
                                         wisps=(10, c("ffffff", 0.6)), seed=82),
        landmark=(shipwreck, "far"), grade={"*": "f4fbff"}),
    "sun_lagoon": dict(
        base="sunfall", sky=lambda: sky([(0, c("1a8ae8")), (0.6, c("6ad0f8")), (1, c("d8fbff"))], glow=(700, 80, 400, c("ffffff", 0.6)),
                                          body=dict(x=700, y=80, r=30, color=c("fffef4"), halo=c("fffbe0")),
                                          wisps=(12, c("ffffff", 0.6)), seed=83),
        landmark=(waterfall, "far"), grade={"*": "eaffff"}),
    "sun_jungle": dict(
        base="sunfall", sky=lambda: sky([(0, c("3a7a6a")), (0.55, c("8ac8a0")), (1, c("e0f4c8"))], glow=(600, 120, 420, c("f4ffd0", 0.5)),
                                          wisps=(16, c("f0fff0", 0.45)), seed=84),
        landmark=(stone_faces, "far"), grade={"*": "c8e8c8", "fog": "e0ffe0"}),
    "sun_reef": dict(
        base="sunfall", sky=lambda: sky([(0, c("2a2a6a")), (0.45, c("a86aa8")), (0.8, c("f8a0a0")), (1, c("ffd0b0"))],
                                        glow=(760, 420, 460, c("ffc0a0", 0.8)), stars=50, star_depth=0.35,
                                        body=dict(x=760, y=420, r=36, color=c("fff0d8"), halo=c("ffb090")), seed=85),
        landmark=(coral_arches, "far"), grade={"*": "e8c8d8", "fog": "ffc8d8"}),
    "sun_storm": dict(
        base="sunfall", sky=lambda: sky([(0, c("2a3440")), (0.6, c("5a7078")), (1, c("9ab0b0"))], wisps=(20, c("c8d8d8", 0.4)), seed=86),
        landmark=(storm, "far"), grade={"*": "8a9aa0", "far_clouds": "6a7a80", "fog": "c8d8d8"}),
    # ---- Sandsea: the desert continent, from glaring noon to sandstorms and starry nights
    "sand_town": dict(
        base="sandsea", sky=lambda: sky([(0, c("2a2a6a")), (0.4, c("c86a8a")), (0.75, c("f8a060")), (1, c("ffd890"))],
                                        glow=(300, 410, 480, c("ffc880", 0.85)), stars=40, star_depth=0.3,
                                        body=dict(x=300, y=410, r=46, color=c("fff0c0"), halo=c("ffb060")), seed=91),
        landmark=(lanterns, "near"), grade={"*": "ffe0c8", "fog": "ffc898"}),
    "sand_dunes": dict(
        base="sandsea", sky=lambda: sky([(0, c("3a7ad0")), (0.55, c("9ad0e8")), (1, c("fff0c8"))], glow=(700, 70, 420, c("ffffff", 0.7)),
                                         body=dict(x=700, y=70, r=30, color=c("fffff0"), halo=c("fff4d0")), seed=92),
        landmark=(sand_ships, "far"), grade={"*": "fff8f0"}),
    "sand_oasis": dict(
        base="sandsea", sky=lambda: sky([(0, c("4a8ae0")), (0.6, c("b0e0f0")), (1, c("fff4e0"))], glow=(200, 360, 420, c("fff0c8", 0.7)),
                                         body=dict(x=200, y=360, r=30, color=c("fffbea"), halo=c("ffe8b0")),
                                         wisps=(8, c("ffffff", 0.5)), seed=93),
        landmark=(oasis, "far"), grade={"*": "f8fff0"}),
    "sand_temple": dict(
        base="sandsea", sky=lambda: sky([(0, c("4a2a5a")), (0.45, c("d0705a")), (0.8, c("f8b060")), (1, c("ffe0a0"))],
                                         glow=(760, 400, 460, c("ffc070", 0.85)),
                                         body=dict(x=760, y=400, r=40, color=c("fff0c0"), halo=c("ff9a50")), seed=94),
        landmark=(sunken_temple, "far"), grade={"*": "ffd8b8", "fog": "ffc890"}),
    "sand_storm": dict(
        base="sandsea", sky=lambda: sky([(0, c("8a5a3a")), (0.6, c("c89060")), (1, c("e8c090"))], wisps=(24, c("f0c890", 0.5)), seed=95),
        landmark=(dust_wall, "far"), grade={"*": "d8b898", "fog": "f0c898"}),
    "sand_night": dict(
        base="sandsea", sky=lambda: sky([(0, c("0a0a2a")), (0.6, c("1e2a5a")), (1, c("4a4a7a"))], stars=220, star_depth=0.8,
                                         body=dict(x=640, y=110, r=34, color=c("f4f4ff"), halo=c("b0c0ff"), kind="moon"), seed=96),
        landmark=(rune_obelisks, "far"), grade={"*": "7a88b8", "fog": "a8b8f0"}),
    # ---- Frostpeak: the snowy peaks, from bright powder mornings to blizzards and the summit
    "frost_town": dict(
        base="frostpeak", sky=lambda: sky([(0, c("1a2a5a")), (0.5, c("5a6aa8")), (0.85, c("e8a8b8")), (1, c("ffd8c0"))],
                                          glow=(320, 420, 460, c("ffd0b0", 0.7)), stars=60, star_depth=0.35,
                                          body=dict(x=320, y=420, r=40, color=c("fff0d8"), halo=c("ffb8a0")), seed=111),
        landmark=(lanterns, "near"), grade={"*": "f0e4f0", "fog": "ffe0e0"}),
    "frost_slopes": dict(
        base="frostpeak", sky=lambda: sky([(0, c("2a6ad8")), (0.6, c("8ac8f8")), (1, c("eaf8ff"))], glow=(680, 80, 420, c("ffffff", 0.7)),
                                            body=dict(x=680, y=80, r=30, color=c("fffffa"), halo=c("eaf8ff")),
                                            wisps=(10, c("ffffff", 0.6)), seed=112),
        landmark=(snow_cabins, "far"), grade={"*": "f4faff"}),
    "frost_pines": dict(
        base="frostpeak", sky=lambda: sky([(0, c("06102a")), (0.6, c("12305a")), (1, c("2a5a7a"))], stars=180, star_depth=0.7,
                                           body=dict(x=780, y=100, r=26, color=c("f4f8ff"), halo=c("a0c8ff"), kind="moon"), seed=113),
        landmark=(aurora_curtains, "far"), grade={"*": "8aa8c8", "fog": "a0d0e0"}),
    "frost_caves": dict(
        base="frostpeak", sky=lambda: sky([(0, c("1a3a6a")), (0.6, c("4a8ac0")), (1, c("b8e8ff"))], wisps=(8, c("d8f4ff", 0.4)), seed=114),
        landmark=(ice_arches, "far"), grade={"*": "c8e0f8", "fog": "d8f4ff"}),
    "frost_blizzard": dict(
        base="frostpeak", sky=lambda: sky([(0, c("6a7a90")), (0.6, c("a8b8c8")), (1, c("e0e8f0"))], wisps=(24, c("ffffff", 0.5)), seed=115),
        landmark=(snow_wall, "far"), grade={"*": "c8d0dc", "far_clouds": "b0b8c8", "fog": "f0f4ff"}),
    "frost_falls": dict(
        base="frostpeak", sky=lambda: sky([(0, c("3a5ab0")), (0.6, c("a8c8f0")), (1, c("f4f0ff"))], glow=(220, 380, 420, c("fff4e0", 0.6)),
                                           body=dict(x=220, y=380, r=28, color=c("fffbf0"), halo=c("ffe8d0")), seed=116),
        landmark=(frozen_falls, "far"), grade={"*": "eef4ff"}),
    "frost_summit": dict(
        base="frostpeak", sky=lambda: sky([(0, c("1a1030")), (0.5, c("4a3a7a")), (0.85, c("c87aa0")), (1, c("f0b0a0"))],
                                           stars=90, star_depth=0.5, wisps=(10, c("e0d0f0", 0.4)), seed=117),
        landmark=(light_spire, "far"), grade={"*": "b8a8d0", "fog": "e0c8e8"}),
    # ---- Boss arenas: one per area, at the end of its last map
    "shoals_anchor": dict(
        base="rope_shoals",
        sky=lambda: sky([(0, c("1a1430")), (0.45, c("5a3a6a")), (0.8, c("c8604a")), (1, c("f0a060"))],
                        glow=(260, 420, 460, c("ff8a50", 0.75)), stars=40, star_depth=0.3, wisps=(14, c("e8a0a0", 0.4)), seed=131),
        landmark=(lighthouse_isle, "far"), grade={"*": "d8a8a8", "fog": "f0b090"}),
    "meadow_mill": dict(
        base="windlight_meadows",
        sky=lambda: sky([(0, c("2a3a7a")), (0.5, c("8a8ac8")), (0.85, c("f0c0a0")), (1, c("ffe0b0"))],
                        glow=(220, 380, 460, c("ffd8a8", 0.7)), wisps=(22, c("ffffff", 0.55)), seed=133),
        landmark=(big_windmills, "near"), grade={"*": "d8d0e8", "fog": "f0d8c8"}),
    "deep_heart": dict(
        base="deepwood", sky=lambda: deepwood_sky("061010", "0e3a2a", "6affb8", "040a08", 0.3, 480, 90),
        landmark=(glow_caps, "far"), grade={"*": "70a890", "fog": "9affc8"}),
    "sun_wreck": dict(
        base="sunfall", sky=lambda: sky([(0, c("0a1a3a")), (0.5, c("1a4a7a")), (0.85, c("4a8aa8")), (1, c("a8d8d8"))],
                                         stars=120, star_depth=0.55,
                                         body=dict(kind="moon", x=720, y=120, r=36, color=c("f4fbff"), halo=c("a8e0ff")), seed=135),
        landmark=(shipwreck, "far"), grade={"*": "88a8c8", "fog": "a8e0f0"}),
    "sand_throne": dict(
        base="sandsea", sky=lambda: sky([(0, c("3a0a1a")), (0.45, c("a83a2a")), (0.8, c("f8903a")), (1, c("ffd070"))],
                                         glow=(480, 300, 560, c("ffb040", 0.9)),
                                         body=dict(x=480, y=300, r=70, color=c("fff0b0"), halo=c("ff9a30")), seed=137),
        landmark=(sunken_temple, "far"), grade={"*": "f0a888", "fog": "ffb070"}),
    "frost_crown": dict(
        base="frostpeak", sky=lambda: sky([(0, c("020818")), (0.6, c("0a2040")), (1, c("1a4a5a"))], stars=220, star_depth=0.8,
                                           aurora=[c("6affd0"), c("8ad8ff"), c("a88aff"), c("6affd0")], seed=139),
        landmark=(ice_arches, "far"), grade={"*": "7a98b8", "fog": "a8f0e0"}),
    # ---- Big explorable maps and the waystone hub
    "meadow_heights": dict(
        base="windlight_meadows",
        sky=lambda: sky([(0, c("1a5ac8")), (0.5, c("5aa8e8")), (0.85, c("c8ecff")), (1, c("ffffff"))],
                        glow=(180, 60, 360, c("ffffff", 0.7)), body=dict(x=180, y=60, r=26, color=c("ffffff"), halo=c("eaf8ff")),
                        wisps=(22, c("ffffff", 0.65)), seed=141),
        landmark=(lambda: birds(c("2a3a5a", 0.7), 9, 142), "far"), grade={"*": "eef8ff", "fog": "ffffff"}),
    "deep_tangle": dict(
        base="deepwood", sky=lambda: deepwood_sky("1a0e1e", "5a2a3a", "ffb080", "0e0a0a", 0.5, 300, 40),
        landmark=(root_ruins, "near"), grade={"*": "c8a098", "fog": "ffc8a0"}),
    "sand_caravan": dict(
        base="sandsea", sky=lambda: sky([(0, c("1a1a4a")), (0.4, c("6a3a7a")), (0.75, c("e87a5a")), (1, c("ffc070"))],
                                         glow=(160, 420, 480, c("ff9a50", 0.8)), stars=60, star_depth=0.35,
                                         body=dict(x=160, y=420, r=50, color=c("ffe0a0"), halo=c("ff8a40")), seed=143),
        landmark=(sand_ships, "near"), grade={"*": "f0b8a0", "fog": "ffb880"}),
    "waystone_hub": dict(
        base="glass_reach",
        sky=lambda: sky([(0, c("10082a")), (0.55, c("3a1a6a")), (0.9, c("8a5ac8")), (1, c("c8a0f0"))], stars=240,
                        star_depth=0.75, aurora=[c("ffd08a"), c("a88aff"), c("ff8ad8")], seed=145),
        landmark=(light_spire, "far"), grade={"*": "b8a8e8", "fog": "e0c8ff"}),
    "capital_dusk": dict(
        base="rope_shoals",
        sky=lambda: sky([(0, c("1e2458")), (0.35, c("5a3a7a")), (0.62, c("d86a6a")), (0.82, c("ffa860")), (1, c("ffd8a0"))],
                        glow=(1300, 430, 520, c("ffb070", 0.8)), stars=90, star_depth=0.3,
                        body=dict(x=1300, y=440, r=44, color=c("ffe0a0"), halo=c("ffa860")), wisps=(12, c("ffc0a8", 0.45)),
                        seed=311),
        landmark=(city_skyline, "far"),
        grade={"*": "f0c8c8", "far_islands": "c89ab8", "far_clouds": "ffc0b0", "near_clouds": "ffd0c0", "fog": "ffb8a8"}),
    "prism_town": dict(
        base="glass_reach",
        sky=lambda: sky([(0, c("2a3a7a")), (0.45, c("6aa8c8")), (0.8, c("f0d8a0")), (1, c("ffe8c0"))],
                        glow=(720, 380, 460, c("ffe0a8", 0.8)), stars=40, star_depth=0.25, seed=73),
        landmark=(rainbows, "far"), grade={"*": "f4ece8"}),
}

BACKDROPS = "res://scenes/levels/backdrops/"
LAYER_NODES = {"sky": "Sky", "far_islands": "FarIslands", "far_clouds": "FarClouds", "mid_islands": "MidIslands",
               "near_clouds": "NearClouds", "foliage": "Foliage", "fog": "Fog",
               "foreground": "Foreground"}
LANDMARK_SCROLL = {"far": "Vector2(0.22, 0.09)", "near": "Vector2(0.5, 0.2)"}


def scene(name: str, look: dict) -> str:
    """The region's backdrop scene with this look's sky, landmark and layer colours."""
    text = (ROOT / "scenes/levels/backdrops" / f"{look['base']}_backdrop.tscn").read_text()
    text = text.replace(f"res://assets/backdrops/{look['base']}/sky.png", f"res://assets/backdrops/looks/{name}/sky.png")
    grade = look.get("grade", {})
    for layer, node in LAYER_NODES.items():
        if layer == "sky":
            continue
        colour = grade.get(layer, grade.get("*"))
        if colour is None:
            continue
        header = f'[node name="{node}" type="Parallax2D" parent="."]\n'
        extra = "visible = false\n" if colour == "hide" else f'modulate = {godot_color(colour)}\n'
        text = text.replace(header, header + extra)
    text = re.sub(r'\[node name="(\w+)" type="Node2D"\]', f'[node name="{name.title().replace("_", "")}Backdrop" type="Node2D"]',
                  text, count=1)
    if look.get("landmark"):
        _, depth = look["landmark"]
        before = "MidIslands" if depth == "far" else "Foliage"
        z = re.search(rf'\[node name="{before}" type="Parallax2D" parent="\."\]\n(?:(?!z_index).*\n)*?z_index = (-?\d+)', text).group(1)
        node = "\n".join([
            '[node name="Landmark" type="Parallax2D" parent="."]', f"z_index = {z}",
            f"scroll_scale = {LANDMARK_SCROLL[depth]}", "repeat_size = Vector2(960, 0)", "repeat_times = 3", "",
            '[node name="Sprite2D" type="Sprite2D" parent="Landmark"]', "scale = Vector2(0.5, 0.5)",
            'texture = ExtResource("landmark")', "centered = false", "", ""])
        text = text.replace(f'[node name="{before}" type="Parallax2D" parent="."]', node + f'[node name="{before}" type="Parallax2D" parent="."]')
        first_node = text.index("\n[node ")
        text = (text[:first_node] + f'\n[ext_resource type="Texture2D" path="res://assets/backdrops/looks/{name}/landmark.png" id="landmark"]'
                + text[first_node:])
    return text


if __name__ == "__main__":
    import sys
    wanted = set(sys.argv[1:])
    for name, look in LOOKS.items():
        if wanted and name not in wanted:
            continue
        out = ROOT / "assets/backdrops/looks" / name
        out.mkdir(parents=True, exist_ok=True)
        look["sky"]().save(out / "sky.png", optimize=True)
        if look.get("landmark"):
            look["landmark"][0]().save(out / "landmark.png", optimize=True)
        target = ROOT / "scenes/levels/backdrops/looks" / f"{name}.tscn"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(scene(name, look))
        print("wrote look", name)
