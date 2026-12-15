"""Paints the Rope Shoals ground tiles in the smooth 2D style: natural earth with rocks set in it, under a
thick, scalloped grass top, rounded where they meet the air, shadowed with hanging roots below,
plus rope-bound wooden planks.

Tiles are 64x64 (4x the 16-unit world grid). The art layer is built when a room loads
(Room._decorate), from the room's collision tiles. Atlas layout (8 columns x 4 rows):
  row 0: (2,0) plank  (4,0) plank left end  (5,0) plank right end  (6,0) single plank
  rows 1-2: rock for each combination of open sides; index = up*1 + right*2 + down*4 + left*8,
            at (index % 8, 1 + index // 8)
  row 3: (0..3, 3) extra interior rock variants

Each area has a theme (THEMES): the same tile shapes in its own colours. The Glass Reach swaps the
rocks for faceted crystals and the grass for blue-green glowmoss.

Writes assets/tiles/<theme>_tiles.png and <theme>_art_tileset.tres.
Run:  python3 tools/art/draw_tiles.py [rope_shoals|glass_reach]
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from paint import Paint, bezier, rgb, smooth_closed

ROOT = Path(__file__).resolve().parents[2]
T = 64
UP, RIGHT, DOWN, LEFT = 1, 2, 4, 8

SOIL_HI, SOIL, SOIL_SH, SOIL_DK = rgb("a8744c"), rgb("85573a"), rgb("66402b"), rgb("4c2e20")
STONE_HI, STONE, STONE_SH = rgb("c9b195"), rgb("9a8168"), rgb("6c5643")
STONE_INK = rgb("3b2a22")
EDGE = rgb("2a1810")
DEEP = rgb("24150f")[:3]
DEPTH_DARKNESS = 0.6  # how dark the earth gets far from the air (0..1)
GRASS_HI, GRASS, GRASS_SH, GRASS_DK = rgb("dcf590"), rgb("8fd05a"), rgb("4f9a44"), rgb("2f6a3c")
ROOT_C = rgb("5a4033")
WOOD_HI, WOOD, WOOD_SH = rgb("e0a66a"), rgb("b87843"), rgb("7f4e2c")
ROPE, ROPE_SH = rgb("efe0b4"), rgb("b39e72")
CRYSTALS = False  # faceted crystals instead of round rocks
STONE_GLINT = rgb("efe2cc")
GRASS_GLEAM = rgb("f2ffc0")

THEMES = {
    "rope_shoals": {},
    "glass_reach": {
        "SOIL_HI": rgb("9a8cb8"), "SOIL": rgb("6e6290"), "SOIL_SH": rgb("554a74"), "SOIL_DK": rgb("3e355a"),
        "STONE_HI": rgb("e8fbff"), "STONE": rgb("9fe0f0"), "STONE_SH": rgb("5aa8c8"), "STONE_INK": rgb("26304a"),
        "STONE_GLINT": rgb("ffffff"),
        "EDGE": rgb("1c1630"), "DEEP": rgb("181228")[:3],
        "GRASS_HI": rgb("c8fff0"), "GRASS": rgb("6ad8c8"), "GRASS_SH": rgb("3a9aa8"), "GRASS_DK": rgb("23607a"),
        "GRASS_GLEAM": rgb("eafffa"),
        "ROOT_C": rgb("4a3f6a"),
        "WOOD_HI": rgb("d8c0e8"), "WOOD": rgb("a088c0"), "WOOD_SH": rgb("6a5590"),
        "ROPE": rgb("e8f4ff"), "ROPE_SH": rgb("9ab0c8"),
        "CRYSTALS": True,
    },
    "deepwood": {
        "SOIL_HI": rgb("7a6a48"), "SOIL": rgb("5a4c34"), "SOIL_SH": rgb("433826"), "SOIL_DK": rgb("30281c"),
        "STONE_HI": rgb("b8c4a0"), "STONE": rgb("8a9878"), "STONE_SH": rgb("5c6a50"), "STONE_INK": rgb("26301e"),
        "STONE_GLINT": rgb("e4f0c8"),
        "EDGE": rgb("1a1c10"), "DEEP": rgb("16180e")[:3],
        "GRASS_HI": rgb("b8f070"), "GRASS": rgb("5aa840"), "GRASS_SH": rgb("2f7a34"), "GRASS_DK": rgb("1c5028"),
        "GRASS_GLEAM": rgb("e0ffa0"),
        "ROOT_C": rgb("4a3a24"),
        "WOOD_HI": rgb("b08a5a"), "WOOD": rgb("7a5a38"), "WOOD_SH": rgb("4e3820"),
        "ROPE": rgb("d8e0a8"), "ROPE_SH": rgb("8a9860"),
    },
    "sunfall": {  # tropical: bright turf over golden sandstone, bleached driftwood planks
        "SOIL_HI": rgb("f4d89a"), "SOIL": rgb("e0b46c"), "SOIL_SH": rgb("c08c4e"), "SOIL_DK": rgb("9a6a3a"),
        "STONE_HI": rgb("fff0e0"), "STONE": rgb("f0b8a0"), "STONE_SH": rgb("c8806e"), "STONE_INK": rgb("5a3428"),
        "STONE_GLINT": rgb("ffffff"),
        "EDGE": rgb("4a2a1c"), "DEEP": rgb("6a4228")[:3],
        "GRASS_HI": rgb("c8ff80"), "GRASS": rgb("5ad85a"), "GRASS_SH": rgb("2aa860"), "GRASS_DK": rgb("1a7a58"),
        "GRASS_GLEAM": rgb("f0ffb0"),
        "ROOT_C": rgb("a87040"),
        "WOOD_HI": rgb("f0e0c4"), "WOOD": rgb("c8b090"), "WOOD_SH": rgb("8a7458"),
        "ROPE": rgb("fff4d0"), "ROPE_SH": rgb("c8b080"),
    },
    "sandsea": {  # desert: a crust of pale sand over layered red rock
        "SOIL_HI": rgb("e89a6a"), "SOIL": rgb("c8704a"), "SOIL_SH": rgb("a05238"), "SOIL_DK": rgb("7a3a2a"),
        "STONE_HI": rgb("ffe0b8"), "STONE": rgb("e0b080"), "STONE_SH": rgb("b07e54"), "STONE_INK": rgb("4a2a1c"),
        "STONE_GLINT": rgb("fff4dc"),
        "EDGE": rgb("3e2018"), "DEEP": rgb("4a2418")[:3],
        "GRASS_HI": rgb("fff4c8"), "GRASS": rgb("f4d890"), "GRASS_SH": rgb("dcb468"), "GRASS_DK": rgb("b88a4a"),
        "GRASS_GLEAM": rgb("fffae8"),
        "ROOT_C": rgb("8a4a30"),
        "WOOD_HI": rgb("d8a878"), "WOOD": rgb("a87448"), "WOOD_SH": rgb("74482a"),
        "ROPE": rgb("f8e4b8"), "ROPE_SH": rgb("c0a070"),
    },
    "frostpeak": {  # snow: thick snow caps over blue-grey slate, frosted planks
        "SOIL_HI": rgb("8aa0c0"), "SOIL": rgb("6a7ea0"), "SOIL_SH": rgb("50627e"), "SOIL_DK": rgb("3a4860"),
        "STONE_HI": rgb("e8f4ff"), "STONE": rgb("b0c8e0"), "STONE_SH": rgb("7a94b4"), "STONE_INK": rgb("1e2a40"),
        "STONE_GLINT": rgb("ffffff"),
        "EDGE": rgb("1a2234"), "DEEP": rgb("1a2234")[:3],
        "GRASS_HI": rgb("ffffff"), "GRASS": rgb("eef6ff"), "GRASS_SH": rgb("c0d4ec"), "GRASS_DK": rgb("8aa4c8"),
        "GRASS_GLEAM": rgb("ffffff"),
        "ROOT_C": rgb("4a5a78"),
        "WOOD_HI": rgb("c8b0a0"), "WOOD": rgb("8e7464"), "WOOD_SH": rgb("5e4a40"),
        "ROPE": rgb("f0f4ff"), "ROPE_SH": rgb("a8b4c8"),
    },
}


def apply_theme(name: str) -> None:
    globals().update(THEMES[name])


def crystal_pts(x: float, y: float, rx: float, ry: float, tilt: float) -> list:
    """A six-sided crystal: a long hexagon leaning by `tilt` degrees."""
    a = math.radians(tilt)
    ca, sa = math.cos(a), math.sin(a)
    local = [(0, -ry * 1.25), (rx * 0.75, -ry * 0.45), (rx * 0.75, ry * 0.7), (0, ry), (-rx * 0.75, ry * 0.7), (-rx * 0.75, -ry * 0.45)]
    return [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in local]


def rounded_rect(x0: float, y0: float, x1: float, y1: float, radii: tuple) -> list:
    """Polygon of a rectangle with its own corner radius per corner (tl, tr, br, bl)."""
    pts = []
    corners = [((x0, y0), radii[0], 180), ((x1, y0), radii[1], 270), ((x1, y1), radii[2], 0), ((x0, y1), radii[3], 90)]
    for (cx, cy), r, start in corners:
        if r <= 0:
            pts.append((cx, cy))
            continue
        ox = cx + (r if start in (180, 90) else -r)
        oy = cy + (r if start in (180, 270) else -r)
        for k in range(9):
            a = math.radians(start + k * 90 / 8)
            pts.append((ox + math.cos(a) * r, oy + math.sin(a) * r))
    return pts


def stones(p: Paint, seed: int) -> None:
    """Natural earth: warm soil with wavy darker strata and rounded rocks of different sizes."""
    yy, xx = np.mgrid[0:p.H, 0:p.W].astype(np.float32) / p.ss
    p.fill(np.ones((p.H, p.W), np.float32), SOIL)
    for base, amp, width in ((20, 3.0, 5.0), (47, 2.5, 4.0)):  # strata that line up tile to tile
        centre = base + amp * np.sin(2 * np.pi * xx / T) + 1.2 * np.sin(4 * np.pi * xx / T + 1.0)
        band = np.clip(1 - np.abs(yy - centre) / width, 0, 1) ** 0.6
        p.fill(band, SOIL_DK, 0.45)
        p.fill(np.clip(1 - np.abs(yy - centre + width) / 1.4, 0, 1), SOIL_HI, 0.35)
    rng = np.random.default_rng(seed * 7 + 1)
    placed: list = []
    for _ in range(int(rng.integers(1, 4))):  # a few rocks, each fully inside the tile so edges still join
        rx = float(rng.uniform(4, 11)) if rng.random() < 0.7 else float(rng.uniform(2.5, 4))
        ry = rx * float(rng.uniform(0.6, 0.8))
        x, y = float(rng.uniform(rx + 3, T - rx - 3)), float(rng.uniform(ry + 10, T - ry - 3))
        if any(abs(x - px) < rx + pr + 2 and abs(y - py) < ry + pr for px, py, pr in placed):
            continue
        placed.append((x, y, rx))
        tilt = float(rng.uniform(-15, 15))
        if CRYSTALS:
            m = p.poly(crystal_pts(x, y, rx, ry * 1.1, tilt * 1.5))
            p.glow(m, STONE[:3] + (0.5,), 3)
            p.fill(m, p.linear((x - rx, y - ry), (x + rx, y + ry), STONE_HI, STONE_SH))
            p.fill(p.poly(crystal_pts(x - rx * 0.2, y - ry * 0.15, rx * 0.35, ry * 0.7, tilt * 1.5)), STONE_GLINT, 0.55)
        else:
            m = p.ellipse(x, y, rx, ry, tilt)
            p.fill(m, p.linear((0, y - ry), (0, y + ry), STONE_HI, STONE_SH))
        p.shade_edge(m, 1.6, 2.0, STONE_SH, 0.9)
        p.shade_edge(m, -1.0, -1.2, STONE_GLINT, 0.7)
        p.ink(m, STONE_INK, 0.9)
    rng = np.random.default_rng(seed)
    for _ in range(int(rng.integers(3, 7))):  # pebbles and specks inside the tile, never crossing an edge
        x, y, r = float(rng.uniform(6, 58)), float(rng.uniform(6, 58)), float(rng.uniform(0.8, 1.8))
        p.fill(p.ellipse(x, y, r * 1.3, r), SOIL_HI if rng.random() < 0.5 else SOIL_DK, 0.9)
    if rng.random() < 0.5:  # a thin root
        x, y = float(rng.uniform(12, 50)), float(rng.uniform(12, 40))
        p.fill(p.tapered(bezier((x, y), (x + 4, y + 3), (x + 2, y + 7), (x + 6, y + 11), 10), 1.6, 0.4), SOIL_DK, 0.9)


def rock(mask: int, seed: int) -> Paint:
    p = Paint(T, T)
    stones(p, seed)
    up, right, down, left = bool(mask & UP), bool(mask & RIGHT), bool(mask & DOWN), bool(mask & LEFT)
    # silhouette: pulled in and rounded only where the tile meets the air
    inset = 3.0
    x0, y0 = (inset if left else -2), (6 if up else -2)
    x1, y1 = (T - inset if right else T + 2), (T - inset if down else T + 2)
    r = 12
    sil = p.poly(rounded_rect(x0, y0, x1, y1, (r if up and left else 0, r if up and right else 0,
                                                r if down and right else 0, r if down and left else 0)))
    # depth: stone darkens with distance from open air (continuous across neighbouring tiles)
    yy, xx = np.mgrid[0:p.H, 0:p.W].astype(np.float32) / p.ss
    lit = np.zeros_like(yy)
    for is_open, dist in ((up, yy), (down, T - yy), (left, xx), (right, T - xx)):
        if is_open:
            lit = np.maximum(lit, np.clip(1 - dist / T, 0, 1) ** 1.3)
    p.fill(1 - lit, DEEP + (1.0,), DEPTH_DARKNESS)
    if down:
        p.fill(sil, p.linear((0, T - 26), (0, T), rgb("1e120c", 0.0), rgb("1e120c", 0.75)))
    if right:
        p.fill(sil, p.linear((T - 18, 0), (T, 0), rgb("1e120c", 0.0), rgb("1e120c", 0.45)))
    if left:
        p.fill(sil, p.linear((18, 0), (0, 0), rgb("ffffff", 0.0), rgb("ffd9b0", 0.22)))
    p.img[..., 3] *= sil
    # dark rim along open edges
    rim = np.clip(sil - p.shift(p.blur_mask(sil, 0.01), 0, 0) + 0, 0, 1)
    edge = sil - p.poly(rounded_rect(x0 + (2.2 if left else 0), y0 + (2.2 if up else 0), x1 - (2.2 if right else 0),
                                       y1 - (2.2 if down else 0), (max(0, r - 2) if up and left else 0,
                                                                   max(0, r - 2) if up and right else 0,
                                                                   max(0, r - 2) if down and right else 0,
                                                                   max(0, r - 2) if down and left else 0)))
    p.fill(np.clip(edge, 0, 1), EDGE)
    del rim
    if down:  # hanging roots
        rng = np.random.default_rng(seed + 3)
        for _ in range(int(rng.integers(1, 3))):
            rx = float(rng.uniform(14, 50))
            ln = float(rng.uniform(6, 14))
            m = p.tapered(bezier((rx, T - 6), (rx + 2, T - 6 + ln * 0.4), (rx - 2, T - 6 + ln * 0.7),
                                 (rx + 1, min(T - 0.5, T - 6 + ln)), 10), 2.6, 0.6)
            p.fill(m, ROOT_C)
    if up:
        grass(p, left, right, seed)
    return p


def grass(p: Paint, left: bool, right: bool, seed: int) -> None:
    """A thick grass cap with a scalloped top (16-px bumps, so tiles line up) and drips below."""
    xs = np.linspace(-2, T + 2, 69)
    top = [(x, 5.0 - 2.2 * abs(math.sin(math.pi * x / 16))) for x in xs]
    bottom = [(x, 21 + 3.5 * max(0.0, math.sin(2 * math.pi * x / 32 + 0.6)) + 4 * max(0.0, math.sin(2 * math.pi * x / 64 + 2.0)) ** 6)
              for x in xs[::-1]]
    band = p.poly(top + bottom)
    if left or right:  # rounded caps where the grass meets the air at the sides
        cut = p.poly(rounded_rect(1.0 if left else -4, 0, (T - 1.0) if right else T + 4, T,
                                  (12 if left else 0, 12 if right else 0, 0, 0)))
        band = band * cut
        if left:
            band = np.maximum(band, p.ellipse(4, 12, 5, 8) * (p.ellipse(4, 12, 5, 8) > 0))
        if right:
            band = np.maximum(band, p.ellipse(T - 4, 12, 5, 8))
    p.fill(band, p.linear((0, 2), (0, 22), GRASS_HI, GRASS_SH))
    p.shade_edge(band, 0, 3.0, GRASS_DK, 0.9)
    p.shade_edge(band, 0, -1.6, GRASS_GLEAM, 0.8)
    rng = np.random.default_rng(seed + 9)
    for _ in range(5):  # blades and flecks
        gx = float(rng.uniform(6, 58))
        h = float(rng.uniform(3, 6))
        p.fill(p.tapered([(gx, 9), (gx + 1, 9 - h * 0.6), (gx + 2.5, 9 - h)], 2.2, 0.4), GRASS_HI, 0.9)
    if rng.random() < 0.35:  # a tiny flower
        fx = float(rng.uniform(10, 54))
        for a in range(5):
            ang = a * 2 * math.pi / 5
            p.fill(p.ellipse(fx + math.cos(ang) * 1.8, 6 + math.sin(ang) * 1.8, 1.5, 1.5), rgb("fff4f8"))
        p.fill(p.ellipse(fx, 6, 1.1, 1.1), rgb("ffcf4a"))
    sil_top = p.img[..., 3].copy()
    edge = np.clip(sil_top - p.shift(sil_top, 0, int(1.6 * p.ss)), 0, 1) * (band > 0.01)
    p.fill(edge, GRASS_DK, 0.9)


def plank(left_end: bool, right_end: bool, seed: int) -> Paint:
    """A weathered board along the top quarter of the cell, rope-lashed at its ends."""
    p = Paint(T, T)
    board = p.poly(rounded_rect(-2 if not left_end else 2, 1, T + 2 if not right_end else T - 2, 15,
                                (4 if left_end else 0, 4 if right_end else 0, 4 if right_end else 0, 4 if left_end else 0)))
    p.fill(board, p.linear((0, 1), (0, 15), WOOD_HI, WOOD_SH))
    p.shade_edge(board, 0, 2.5, WOOD_SH)
    rng = np.random.default_rng(seed)
    for _ in range(4):  # grain
        gx = float(rng.uniform(4, 50)); gy = float(rng.uniform(5, 11))
        p.fill(p.tapered([(gx, gy), (gx + 6, gy + 0.6), (gx + 12, gy)], 1.0, 0.5), WOOD_SH, 0.7)
    p.fill(p.line_mask([(T - 1, 2), (T - 1, 14)], 1.2), WOOD_SH)  # seam between boards
    for nx in (12, 52):  # pegs
        p.fill(p.ellipse(nx, 8, 1.7, 1.7), rgb("4a2e1c"))
    for end, x in ((left_end, 6), (right_end, T - 7)):
        if end:
            for k in range(3):
                wrap = p.poly(rounded_rect(x - 3 + k * 2.2, -0.5, x - 1 + k * 2.2, 16.5, (1, 1, 1, 1)))
                p.fill(wrap, ROPE)
                p.shade_edge(wrap, 0.8, 0, ROPE_SH)
            tail = p.tapered(bezier((x, 16), (x + 1, 20), (x - 1, 24), (x + 1, 28), 8), 2.2, 0.8)
            p.fill(tail, ROPE_SH)
    p.outline(rgb("2a1b14"), 1.0)
    return p


def build() -> Paint:
    atlas = Paint(T * 8, T * 4, ss=1)

    def put(tile: Paint, cx: int, cy: int) -> None:
        img = np.asarray(tile.result(), dtype=np.float32) / 255.0
        atlas.img[cy * T:(cy + 1) * T, cx * T:(cx + 1) * T] = img

    put(plank(False, False, 3), 2, 0)
    put(plank(True, False, 5), 4, 0)
    put(plank(False, True, 6), 5, 0)
    put(plank(True, True, 7), 6, 0)
    for m in range(16):
        put(rock(m, 20 + m), m % 8, 1 + m // 8)
    for v in range(4):
        put(rock(0, 40 + v), v, 3)
    return atlas


def write_art_tileset(path: Path, texture: str) -> None:
    tiles = [(x, 0) for x in (2, 4, 5, 6)] + [(m % 8, 1 + m // 8) for m in range(16)] + [(v, 3) for v in range(4)]
    lines = ['[gd_resource type="TileSet" format=3]', "",
             f'[ext_resource type="Texture2D" path="res://assets/tiles/{texture}" id="1_tiles"]', "",
             '[sub_resource type="TileSetAtlasSource" id="TileSetAtlasSource_art"]', 'texture = ExtResource("1_tiles")',
             f"texture_region_size = Vector2i({T}, {T})"]
    lines += [f"{x}:{y}/0 = 0" for x, y in tiles]
    lines += ["", "[resource]", f"tile_size = Vector2i({T}, {T})", 'sources/0 = SubResource("TileSetAtlasSource_art")', ""]
    path.write_text("\n".join(lines))


if __name__ == "__main__":
    import sys
    from PIL import Image
    for theme in sys.argv[1:] or list(THEMES):
        apply_theme(theme)
        out = ROOT / "assets" / "tiles" / f"{theme}_tiles.png"
        img = build().img
        Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(out, optimize=True)
        write_art_tileset(out.with_name(f"{theme}_art_tileset.tres"), out.name)
        print("wrote", out.relative_to(ROOT), f"and {theme}_art_tileset.tres")
