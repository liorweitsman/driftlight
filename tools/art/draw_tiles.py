"""Draws the Rope Shoals tileset: weathered sky-island rock with mossy tops, and rope-bound planks.

Atlas layout (16x16 tiles, 8 columns x 4 rows), read by scripts/levels/room.gd:
  row 0: (0,0) rock  (1,0) rock top  (2,0) plank  (3,0) rock underside   <- the tiles rooms are painted with
         (4,0) plank left end  (5,0) plank right end  (6,0) single plank
  rows 1-2: rock for each combination of open sides; index = up*1 + right*2 + down*4 + left*8,
            at (index % 8, 1 + index // 8)
  row 3: (0..3, 3) extra interior rock variants

Run:  python3 tools/art/draw_tiles.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from pixel import PAL, Canvas, save_png

ROOT = Path(__file__).resolve().parents[2]
T = 16
UP, RIGHT, DOWN, LEFT = 1, 2, 4, 8

DEEP = (22, 25, 36, 255)


def _hash(x: int, y: int, seed: int) -> float:
    h = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def interior(c: Canvas, seed: int) -> None:
    """Dark packed stone: soft blotches, a few pebbles and hairline cracks. Tiles with any seed."""
    for y in range(T):
        for x in range(T):
            n = _hash(x // 3, y // 3, seed) * 0.6 + _hash(x, y, seed + 7) * 0.4
            c.set(x, y, PAL["rock_sh"] if n > 0.62 else (PAL["rock_dk"] if n > 0.18 else DEEP))
    rng = np.random.default_rng(seed)
    for _ in range(int(rng.integers(0, 2))):  # a pebble: lit top-left, shadow bottom-right
        px, py = int(rng.integers(2, 13)), int(rng.integers(2, 13))
        c.rect(px, py, px + 1, py + 1, PAL["rock_sh"])
        c.set(px, py, PAL["rock"])
        c.set(px + 2, py + 1, DEEP)
        c.set(px + 1, py + 2, DEEP)
    x, y = int(rng.integers(3, 12)), int(rng.integers(3, 12))  # a crack
    for _ in range(int(rng.integers(3, 6))):
        c.set(x, y, DEEP)
        x += int(rng.integers(-1, 2))
        y += 1
        if not (0 <= x < T and 0 <= y < T):
            break


def rock(mask: int, seed: int) -> Canvas:
    c = Canvas(T, T)
    interior(c, seed)
    up, right, down, left = bool(mask & UP), bool(mask & RIGHT), bool(mask & DOWN), bool(mask & LEFT)
    BIG = 99
    for y in range(T):
        for x in range(T):
            d_up = y if up else BIG
            d_left = x if left else BIG
            d_right = T - 1 - x if right else BIG
            d_down = T - 1 - y if down else BIG
            # rounded outer corners
            if (up and left and x + y < 3) or (up and right and (T - 1 - x) + y < 3) \
                    or (down and left and x + (T - 1 - y) < 2) or (down and right and (T - 1 - x) + (T - 1 - y) < 2):
                c.set(x, y, (0, 0, 0, 0))
                continue
            side = min(d_left, d_right)
            # lit band under the top surface (light from above)
            if d_up < 10:
                lit = [None, None, None, None, PAL["rock_hi"], PAL["rock_hi"], PAL["rock"], PAL["rock"],
                       PAL["rock_sh"], PAL["rock_sh"]][d_up]
                if lit is not None and not (d_up in (5, 7, 9) and (x + y) % 2):
                    c.set(x, y, lit)
            # bevel on the sides: lit on the left, shadowed on the right
            if side < 3 and d_up > 2:
                if d_left == side:
                    col = [PAL["outline"], PAL["rock_hi"], PAL["rock"]][side]
                else:
                    col = [PAL["outline"], DEEP, PAL["rock_dk"]][side]
                if side < 2 or (x + y) % 2 == 0:
                    c.set(x, y, col)
            # underside: dark, with a ragged edge
            if d_down < 4:
                c.set(x, y, DEEP if d_down > 0 else PAL["outline"])
    if down:  # ragged teeth and hanging roots under the rock
        for x in range(T):
            if left and x < 2 or right and x > T - 3:
                continue
            tooth = int(_hash(x // 2, 0, seed + 3) * 3)
            for k in range(tooth):
                c.set(x, T - 1 - k, (0, 0, 0, 0))
            c.set(x, T - 1 - tooth, PAL["outline"])
        rng = np.random.default_rng(seed + 11)
        if rng.random() < 0.6:
            rx = int(rng.integers(3, 13))
            for k in range(int(rng.integers(2, 4))):
                c.set(rx, T - 4 + k, PAL["root"])
    if up:  # moss cap with drips, and grass tufts
        for x in range(T):
            if c.px[0, x, 3] == 0 and c.px[1, x, 3] == 0:
                top = 2 if c.px[2, x, 3] != 0 else 3
            else:
                top = 0 if c.px[0, x, 3] != 0 else 1
            drip = 1 + int(_hash(x, 1, seed) * 2.2)
            c.set(x, top, PAL["moss_hi"])
            c.set(x, top + 1, PAL["moss"])
            for k in range(drip):
                c.set(x, top + 2 + k, PAL["moss_sh"] if k < drip - 1 or (x % 3) else PAL["moss"])
        rng = np.random.default_rng(seed + 5)
        for _ in range(2):
            gx = int(rng.integers(3, 13))
            c.set(gx, 0, PAL["moss_hi"])
            c.set(gx + 1, 0, PAL["moss_hi"])
    if left or right:  # dark outline must also wrap the moss
        for y in range(T):
            if left and c.px[y, 0, 3] and up and y < 4:
                c.set(0, y, PAL["moss_sh"])
            if right and c.px[y, T - 1, 3] and up and y < 4:
                c.set(T - 1, y, PAL["moss_sh"])
    return c


def plank(left_end: bool, right_end: bool, seed: int) -> Canvas:
    """A 4 px tall weathered board (the one-way platform), bound with rope at the ends."""
    c = Canvas(T, T)
    c.rect(0, 0, T - 1, 0, PAL["wood_hi"])
    c.rect(0, 1, T - 1, 2, PAL["wood"])
    c.rect(0, 3, T - 1, 3, PAL["wood_sh"])
    c.rect(0, 4, T - 1, 4, PAL["outline"])
    rng = np.random.default_rng(seed)
    for _ in range(3):  # grain
        gx = int(rng.integers(0, T - 4))
        c.hline(gx, gx + int(rng.integers(2, 5)), int(rng.integers(1, 3)), PAL["wood_sh"])
    c.set(T - 1, 1, PAL["wood_sh"]); c.set(T - 1, 2, PAL["wood_sh"])  # seam between boards
    c.set(3, 2, PAL["outline"]); c.set(11, 2, PAL["outline"])  # pegs
    for end, x0 in ((left_end, 0), (right_end, T - 3)):
        if end:
            c.rect(x0, 0, x0 + 2, 4, PAL["rope"])
            c.set(x0 + 1, 1, PAL["rope_sh"]); c.set(x0 + 1, 3, PAL["rope_sh"])
            c.set(x0 + 1, 5, PAL["rope"]); c.set(x0 + 1, 6, PAL["rope_sh"])  # frayed tail
    if left_end:
        for y in range(5):
            c.set(0, y, PAL["outline"])
    if right_end:
        for y in range(5):
            c.set(T - 1, y, PAL["outline"])
    return c


def build() -> Canvas:
    atlas = Canvas(T * 8, T * 4)
    atlas.blit(rock(0, 1), 0, 0)
    atlas.blit(rock(UP, 2), T, 0)
    atlas.blit(plank(False, False, 3), 2 * T, 0)
    atlas.blit(rock(DOWN, 4), 3 * T, 0)
    atlas.blit(plank(True, False, 5), 4 * T, 0)
    atlas.blit(plank(False, True, 6), 5 * T, 0)
    atlas.blit(plank(True, True, 7), 6 * T, 0)
    for m in range(16):
        atlas.blit(rock(m, 20 + m), (m % 8) * T, (1 + m // 8) * T)
    for v in range(4):
        atlas.blit(rock(0, 40 + v), v * T, 3 * T)
    return atlas


PLANKS = {(2, 0), (4, 0), (5, 0), (6, 0)}


def write_tileset(path: Path) -> None:
    """The TileSet resource: full-square collision for rock, a one-way top strip for planks."""
    full = "PackedVector2Array(-8, -8, 8, -8, 8, 8, -8, 8)"
    strip = "PackedVector2Array(-8, -8, 8, -8, 8, -4, -8, -4)"
    tiles = [(x, 0) for x in range(7)] + [(m % 8, 1 + m // 8) for m in range(16)] + [(v, 3) for v in range(4)]
    lines = ['[gd_resource type="TileSet" format=3]', "",
             '[ext_resource type="Texture2D" path="res://assets/tiles/rope_shoals_tiles.png" id="1_tiles"]', "",
             '[sub_resource type="TileSetAtlasSource" id="TileSetAtlasSource_shoals"]', 'texture = ExtResource("1_tiles")']
    for x, y in tiles:
        lines.append(f"{x}:{y}/0 = 0")
        lines.append(f"{x}:{y}/0/physics_layer_0/polygon_0/points = {strip if (x, y) in PLANKS else full}")
        if (x, y) in PLANKS:
            lines.append(f"{x}:{y}/0/physics_layer_0/polygon_0/one_way = true")
    lines += ["", "[resource]", "physics_layer_0/collision_layer = 1", "physics_layer_0/collision_mask = 0",
              'sources/0 = SubResource("TileSetAtlasSource_shoals")', ""]
    path.write_text("\n".join(lines))


if __name__ == "__main__":
    out = ROOT / "assets" / "tiles" / "rope_shoals_tiles.png"
    save_png(build(), out)
    write_tileset(out.with_name("rope_shoals_tileset.tres"))
    print("wrote", out.relative_to(ROOT), "and rope_shoals_tileset.tres")
