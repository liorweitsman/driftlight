"""Paints each region's foreground layer: dark, slightly blurred silhouettes close to the camera
(grass, ferns, rocks, crystals, snowy branches...) along the bottom, and for the forests a few vines or
branches hanging from the top (no longer shown). In the game only the plant band is used: a row of dark
bushes just behind the terrain (World._fit_foreground stands it on each room's main ground line), fixed
to the world vertically and sliding a little slower than the ground sideways, so it never covers a cliff
face or bobs when the camera moves (Lior, 2026-12-17).

    python3 tools/art/draw_foreground.py [area ...]
        -> assets/backdrops/<area>/foreground.png  (1920x540: 960 wide, 270 high in the world)
        -> writes the "Foreground" layer of scenes/levels/backdrops/<area>_backdrop.tscn

Re-run tools/art/draw_map_looks.py afterwards: every map's look copies its region's backdrop scene.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from paint import Paint, bezier, mix, rgb, smooth_closed

ROOT = Path(__file__).resolve().parents[2]
OUT_W, OUT_H = 1920, 540  # the texture; shown at scale 0.5 -> 960 x 270 world units, one screen high
SIZE = 0.66  # how big the pieces are: they are painted on a larger canvas, then scaled down by this
W, H = round(OUT_W / SIZE), round(OUT_H / SIZE)

# Parallax: 0.9x the camera sideways (just behind the ground), fixed to the world vertically.
SCROLL = "Vector2(0.9, 1)"
Z_INDEX = -20  # behind the terrain, buildings, decor, the player and creatures; in front of the far backdrop
PLANT_BAND = "Rect2(0, 400, 1920, 140)"  # the texture's plant row (the hanging vines at the top are left out)


def wrap(fn, x: float) -> None:
    """Draws a piece at x and again one texture-width away, so pieces on the edge tile seamlessly."""
    for off in (-W, 0, W):
        if -300 < x + off < W + 300:
            fn(x + off)


def blades(p: Paint, x: float, base: float, h: float, col: tuple, rng, n: int = 7, spread: float = 26) -> None:
    for k in range(n):
        bx = x + (k - n / 2) * spread / n + float(rng.uniform(-3, 3))
        lean = float(rng.uniform(-0.6, 0.6))
        hh = h * float(rng.uniform(0.55, 1.0))
        pts = bezier((bx, base + 4), (bx + lean * hh * 0.2, base - hh * 0.5), (bx + lean * hh * 0.5, base - hh * 0.8),
                     (bx + lean * hh * 0.75, base - hh), 10)
        p.fill(p.tapered(pts, 7, 0.6), col)


def leaf(p: Paint, x: float, y: float, length: float, angle: float, width: float, col: tuple, vein: tuple | None = None,
         droop: float = 0.25) -> None:
    """A big leaf from (x, y) pointing at `angle` (radians, 0 = right, -pi/2 = up), drooping at the tip."""
    dx, dy = math.cos(angle), math.sin(angle)
    tip = (x + dx * length, y + dy * length + droop * length)
    mid = (x + dx * length * 0.5, y + dy * length * 0.5)
    nx, ny = -dy, dx
    pts = [(x, y), (mid[0] + nx * width, mid[1] + ny * width), tip, (mid[0] - nx * width, mid[1] - ny * width)]
    p.fill(p.poly(smooth_closed(pts, 10, 0.75)), col)
    if vein:
        p.fill(p.tapered([(x, y), (mid[0], mid[1] + droop * length * 0.2), tip], 2.2, 0.5), vein)


def rock(p: Paint, x: float, base: float, w: float, h: float, col: tuple, rim: tuple, rng) -> None:
    pts = [(x - w, base + 6)]
    for k in range(7):
        a = math.pi + k / 6 * math.pi
        pts.append((x + math.cos(a) * w * float(rng.uniform(0.85, 1.05)), base + math.sin(a) * h * float(rng.uniform(0.8, 1.05))))
    pts.append((x + w, base + 6))
    m = p.poly(smooth_closed(pts, 8, 0.6))
    p.fill(m, col)
    p.shade_edge(m, -3, -3, rim, 0.8)


def fern(p: Paint, x: float, base: float, h: float, col: tuple, rng) -> None:
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.42 + float(rng.uniform(-0.1, 0.1))
        tip = (x + math.cos(a) * h, base + math.sin(a) * h * 0.85)
        stem = bezier((x, base), (x + math.cos(a) * h * 0.3, base - h * 0.45), (tip[0], tip[1] - h * 0.1), tip, 14)
        p.fill(p.tapered(stem, 3, 1), col)
        for j in range(2, 13, 2):  # little leaflets along the frond
            sx, sy = stem[j]
            size = 11 * (1 - j / 14) + 3
            for side in (-1, 1):
                p.fill(p.ellipse(sx + side * size * 0.7, sy + size * 0.15, size, size * 0.35, side * 30), col)


def hanging_vine(p: Paint, x: float, length: float, col: tuple, rng) -> None:
    sway = float(rng.uniform(-18, 18))
    pts = bezier((x, -10), (x + sway * 0.3, length * 0.35), (x + sway, length * 0.7), (x + sway * 0.8, length), 16)
    p.fill(p.tapered(pts, 5, 2), col)
    for j in range(2, 16, 2):
        lx, ly = pts[j]
        side = 1 if j % 4 else -1
        p.fill(p.ellipse(lx + side * 7, ly, 9, 4.5, side * 35 + 10), col)


def pine_bough(p: Paint, x: float, from_left: bool, y: float, length: float, col: tuple, snow: tuple) -> None:
    d = 1 if from_left else -1
    end = (x + d * length, y + length * 0.18)
    branch = bezier((x, y - 10), (x + d * length * 0.3, y - 6), (x + d * length * 0.7, y + 4), end, 18)
    p.fill(p.tapered(branch, 9, 2), col)
    for j, (bx, by) in enumerate(branch[1:], 1):  # needles hanging down and out
        size = 26 * (1 - j / 20) + 6
        for k in (-1, 0, 1):
            p.fill(p.tapered([(bx, by), (bx + d * size * 0.5 + k * 6, by + size * 0.8)], 3, 0.5), col)
        if j % 2 == 0:
            p.fill(p.ellipse(bx + d * 2, by - 4, size * 0.55, 4), snow)


def crystal(p: Paint, x: float, base: float, h: float, w: float, lean: float, col: tuple, hi: tuple, down: bool = False) -> None:
    s = 1 if down else -1
    pts = [(x - w, base), (x - w * 0.8 + lean * h * 0.8, base + s * h * 0.8), (x + lean * h, base + s * h),
           (x + w * 0.9 + lean * h * 0.8, base + s * h * 0.75), (x + w, base)]
    m = p.poly(pts)
    p.fill(m, col)
    p.fill(p.poly([(x - w * 0.2, base), (x + lean * h, base + s * h), (x + w * 0.25, base)]) * m, hi)


def cactus(p: Paint, x: float, base: float, h: float, col: tuple) -> None:
    p.fill(p.tapered([(x, base + 4), (x, base - h)], 16, 13), col)
    p.fill(p.ellipse(x, base - h, 6.5, 6.5), col)
    for d, at, arm in ((-1, 0.45, 0.35), (1, 0.6, 0.25)):
        y0 = base - h * at
        pts = [(x, y0), (x + d * 18, y0), (x + d * 20, y0 - h * arm)]
        p.fill(p.tapered(pts, 10, 9), col)
        p.fill(p.ellipse(x + d * 20, y0 - h * arm, 4.5, 4.5), col)


def palm_frond(p: Paint, x: float, y: float, angle: float, length: float, col: tuple) -> None:
    dx, dy = math.cos(angle), math.sin(angle)
    spine = bezier((x, y), (x + dx * length * 0.4, y + dy * length * 0.4), (x + dx * length * 0.8, y + dy * length * 0.6 + 30),
                   (x + dx * length, y + dy * length + 60), 18)
    p.fill(p.tapered(spine, 6, 1.5), col)
    for j, (sx, sy) in enumerate(spine[1:-1], 1):
        size = 46 * math.sin(j / 18 * math.pi) + 8
        for side in (-1, 1):
            a = angle + side * 1.1
            p.fill(p.tapered([(sx, sy), (sx + math.cos(a) * size * 0.6, sy + math.sin(a) * size * 0.6 + size * 0.55)], 6, 0.8), col)


# ---------------------------------------------------------------- regions

def _finish(p: Paint, blur: float = 1.6) -> Image.Image:
    return p.result().filter(ImageFilter.GaussianBlur(blur))


def meadow_like(seed: int, grass: tuple, grass_hi: tuple, flower: tuple, rock_col: tuple) -> Image.Image:
    p = Paint(W, H, 1)
    rng = np.random.default_rng(seed)
    base = H + 6
    for x in (300, 1450):
        wrap(lambda xx: hanging_vine(p, xx, float(rng.uniform(70, 110)), grass, rng), x)
    for x in (90, 520, 880, 1340, 1700):
        kind = rng.integers(0, 3)
        def piece(xx, kind=kind):
            r2 = np.random.default_rng(abs(int(xx)) + seed)
            if kind == 0:
                rock(p, xx + 30, base, 80, 70, rock_col, mix(rock_col, grass_hi, 0.35), r2)
            blades(p, xx, base, 105, grass, r2, 14, 110)
            blades(p, xx + 20, base, 70, grass_hi, r2, 7, 60)
            if kind == 2:
                for f in range(3):
                    fx, fy = xx - 20 + f * 26, base - 80 - f * 12
                    p.fill(p.tapered([(fx, base), (fx + 2, fy)], 2.5, 1.5), grass)
                    p.fill(p.ellipse(fx + 2, fy, 11, 11), flower)
        wrap(piece, x + float(rng.uniform(-40, 40)))
    return _finish(p)


def deepwood_fg() -> Image.Image:
    p = Paint(W, H, 1)
    rng = np.random.default_rng(7)
    dark, mid = rgb("0e2416"), rgb("1a3a22")
    for x in (40, 620, 1160, 1560):
        wrap(lambda xx: hanging_vine(p, xx, float(rng.uniform(60, 120)), dark, rng), x)
    for x in (200, 760, 1300, 1820):
        def piece(xx):
            r2 = np.random.default_rng(abs(int(xx)))
            fern(p, xx, H + 8, 190, dark, r2)
            blades(p, xx + 90, H + 4, 110, mid, r2, 9, 70)
        wrap(piece, x)
    for x in (480, 1060):
        wrap(lambda xx: rock(p, xx, H + 8, 90, 80, rgb("16261a"), rgb("2e4a30"), rng), x)
    return _finish(p, 2.0)


def sunfall_fg() -> Image.Image:
    p = Paint(W, H, 1)
    rng = np.random.default_rng(11)
    dark, vein = rgb("123a24"), rgb("2a5a34")
    for x, a in ((-20, -0.25), (1500, -2.9)):
        wrap(lambda xx, a=a: palm_frond(p, xx, -20, a + 0.9 if a > -1 else a - 0.9, 260, dark), x)
    for x in (260, 900, 1300, 1760):
        def piece(xx):
            r2 = np.random.default_rng(abs(int(xx)))
            for k in range(4):
                ang = -math.pi / 2 + (k - 1.5) * 0.55 + float(r2.uniform(-0.15, 0.15))
                leaf(p, xx + (k - 1.5) * 14, H + 10, float(r2.uniform(170, 230)), ang, 40, dark, vein)
        wrap(piece, x)
    return _finish(p, 2.0)


def sandsea_fg() -> Image.Image:
    p = Paint(W, H, 1)
    rng = np.random.default_rng(5)
    dark, grass = rgb("5a2a18"), rgb("7a4a20")
    for x in (120, 640, 1180, 1640):
        def piece(xx):
            r2 = np.random.default_rng(abs(int(xx)))
            rock(p, xx, H + 10, float(r2.uniform(80, 110)), float(r2.uniform(70, 110)), dark, rgb("9a5a30"), r2)
            blades(p, xx + 100, H + 4, 100, grass, r2, 10, 70)
        wrap(piece, x)
    wrap(lambda xx: cactus(p, xx, H + 4, 190, rgb("2e3a1c")), 900)
    return _finish(p, 1.8)


def frostpeak_fg() -> Image.Image:
    p = Paint(W, H, 1)
    rng = np.random.default_rng(3)
    bough, snow = rgb("1a2e34"), rgb("e8f4ff")
    wrap(lambda xx: pine_bough(p, xx, True, 40, 260, bough, snow), -10)
    wrap(lambda xx: pine_bough(p, xx, False, 70, 220, bough, snow), 1300)
    for x in (300, 820, 1500):
        def piece(xx):
            r2 = np.random.default_rng(abs(int(xx)))
            drift = p.poly(smooth_closed([(xx - 140, H + 10), (xx - 60, H - 80), (xx + 40, H - 96), (xx + 150, H + 10)], 10, 0.8))
            p.fill(drift, rgb("6a82a0"))
            p.shade_edge(drift, -3, -4, rgb("a8c0d8"), 0.9)
            blades(p, xx + 60, H - 70, 70, rgb("4a5a60"), r2, 6, 40)
        wrap(piece, x)
    return _finish(p, 1.8)


def glass_fg() -> Image.Image:
    p = Paint(W, H, 1)
    rng = np.random.default_rng(9)
    col, hi = rgb("2a2050"), rgb("5a4a9a")
    for x in (160, 700, 1250, 1720):
        def piece(xx):
            r2 = np.random.default_rng(abs(int(xx)))
            for k in range(4):
                crystal(p, xx + k * 26 - 40, H + 6, float(r2.uniform(100, 200)), float(r2.uniform(14, 24)),
                        float(r2.uniform(-0.3, 0.3)), col, hi)
        wrap(piece, x)
    for x in (450, 1480):
        wrap(lambda xx: [crystal(p, xx + k * 30, -6, float(rng.uniform(40, 90)), 12, float(rng.uniform(-0.2, 0.2)), col, hi, down=True)
                         for k in range(3)], x)
    return _finish(p, 1.8)


AREAS = {
    "rope_shoals": lambda: meadow_like(2, rgb("1e2a40"), rgb("2e3c58"), rgb("6a4a80"), rgb("1a2234")),
    "windlight_meadows": lambda: meadow_like(4, rgb("1e4a26"), rgb("2e6a32"), rgb("c86a8a"), rgb("2a3a2a")),
    "glass_reach": glass_fg,
    "deepwood": deepwood_fg,
    "sunfall": sunfall_fg,
    "sandsea": sandsea_fg,
    "frostpeak": frostpeak_fg,
}


def add_to_scene(area: str) -> None:
    path = ROOT / "scenes/levels/backdrops" / f"{area}_backdrop.tscn"
    text = path.read_text()
    if 'name="Foreground"' in text:  # rewrite the layer (it lasts to the end of the scene)
        text = text[:text.index('[node name="Foreground"')].rstrip("\n") + "\n"
    else:
        res = f'[ext_resource type="Texture2D" path="res://assets/backdrops/{area}/foreground.png" id="fg"]\n'
        first_node = text.index("\n[node ")
        text = text[:first_node] + "\n" + res.rstrip("\n") + text[first_node:]
    text = text.rstrip("\n") + "\n\n" + "\n".join([
        '[node name="Foreground" type="Parallax2D" parent="."]', f"z_index = {Z_INDEX}", f"scroll_scale = {SCROLL}",
        "repeat_size = Vector2(960, 0)", "repeat_times = 3", "",
        '[node name="Sprite2D" type="Sprite2D" parent="Foreground"]', "scale = Vector2(0.5, 0.5)",
        'texture = ExtResource("fg")', "centered = false", "region_enabled = true", f"region_rect = {PLANT_BAND}", ""])
    path.write_text(text)


def scenes_only() -> None:
    """Rewrites the Foreground layer of every region's backdrop scene without repainting."""
    for area in AREAS:
        add_to_scene(area)


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["scenes"]:
        scenes_only()
        sys.exit()
    for area in [a for a in sys.argv[1:] if a in AREAS] or list(AREAS):
        out = ROOT / "assets/backdrops" / area / "foreground.png"
        AREAS[area]().resize((OUT_W, OUT_H), Image.LANCZOS).save(out, optimize=True)
        add_to_scene(area)
        print("wrote", out.relative_to(ROOT))
