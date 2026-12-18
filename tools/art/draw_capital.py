"""Draws the Waystone Crossroads' city (the capital hub) in the smooth 2D style of draw_town.py: tall
townhouses and the city's great buildings, street props, and the walls of the rooms you can walk into.
Sprites are drawn at 4x and shown at 0.25, standing on their bottom edge (tools/levels/build_big_maps.py
places them).

  cap_house_<n>      townhouses, 2-4 storeys, each with its own walls, roof, shutters and balcony
  cap_inn            The Gilded Kite: a three-storey inn with a balcony and a hanging kite sign
  cap_guild          the Guild of the Open Road: stone columns, banners and a crest
  cap_market         the Market Hall: arches, awnings and crates
  cap_forge          the forge: a stone smithy with a glowing furnace, chimney, anvil and pipes
  cap_tannery        the leatherworks: a timber shed with hides on racks
  cap_alchemy        the alchemist's tower: round, with green-lit windows, copper pipes and a flask sign
  cap_vault          the vault (storage keeper): iron-banded door and a key sign
  cap_academy        the Hall of Paths (job instructor): four class emblems over the door
  cap_belltower      the bell tower, the city's landmark
  cap_lamp, cap_crates, cap_barrels, cap_banner_red, cap_banner_blue, cap_board, cap_planter,
  cap_stall_fruit, cap_stall_cloth, cap_fountain, cap_bench, cap_signboard, cap_anvil, cap_cauldron,
  cap_rack, cap_poster   street props (cap_signboard is a blank board the map writes a label on)
  cap_inn_inside, cap_guild_inside, cap_market_inside   back walls of the rooms you can enter

Writes assets/sprites/town/<name>.png.
Run:  python3 tools/art/draw_capital.py [names...]
"""
from __future__ import annotations

import math
import sys

import numpy as np

from draw_characters import OUTLINE, part
from draw_tiles import rounded_rect
from draw_town import ROOFS, door, roof
from paint import SPRITES, Paint, bezier, mix, rgb, smooth_closed

DARK = rgb("000000")
TIMBER, TIMBER_SH, TIMBER_HI = rgb("7a4e34"), rgb("4e2e1e"), rgb("a8744e")
STONE, STONE_SH, STONE_HI = rgb("b4a898"), rgb("7e7264"), rgb("dcd2c4")
IRON, IRON_SH, IRON_HI = rgb("4a4e5a"), rgb("2a2c36"), rgb("8a90a0")
BRASS, BRASS_SH, BRASS_HI = rgb("e0a840"), rgb("9a6a1a"), rgb("fff0a0")
LIT, LIT_EDGE = rgb("ffe39a"), rgb("e8902e")
WALLS = {
    "cream": (rgb("f4e6cc"), rgb("cfbb98"), rgb("fff8ea")),
    "rose": (rgb("e8b4a4"), rgb("b87c6e"), rgb("ffd8cc")),
    "slate": (rgb("b8c4d8"), rgb("8090aa"), rgb("e0e8f4")),
    "sand": (rgb("e8d0a0"), rgb("b89a68"), rgb("fff0c8")),
    "sage": (rgb("c4d4b4"), rgb("8ea47e"), rgb("e8f4dc")),
    "brick": (rgb("c07a5a"), rgb("8a4a34"), rgb("e8a07e")),
}


def outline(p: Paint, width: float = 2.4) -> None:
    """Like Paint.outline, but faint glow (lantern light, smoke) gets no dark contour."""
    from PIL import Image, ImageFilter
    alpha = Image.fromarray(((p.img[..., 3] > 0.4) * 255).astype(np.uint8))
    size = max(3, int(round(width * p.ss)) * 2 + 1)
    grown = np.asarray(alpha.filter(ImageFilter.MaxFilter(size)), dtype=np.float32) / 255.0
    under = Paint(p.w, p.h, p.ss)
    under.fill(grown, OUTLINE)
    under.fill(np.ones_like(grown), p.img)
    p.img = under.img


def dark(colour: tuple, t: float = 0.3) -> tuple:
    return mix(colour, DARK, t)


def stone_base(p: Paint, x0: float, x1: float, top: float, bot: float) -> None:
    base = p.poly(rounded_rect(x0, top, x1, bot, (6, 6, 0, 0)))
    part(p, base, STONE, STONE_SH, STONE_HI, sd=(0, 3))
    row = 0
    for y in range(int(top) + 4, int(bot) - 10, 24):
        for x in range(int(x0) + 8 + (row % 2) * 20, int(x1) - 30, 42):
            p.ink(p.poly(rounded_rect(x, y, x + 38, y + 20, (5, 5, 5, 5))) * base, STONE_SH, 1.2)
        row += 1


def rect_window(p: Paint, cx: float, cy: float, w: float, h: float, lit: bool = True, shutters: tuple | None = None,
                arch: bool = False, box: bool = False) -> None:
    """A window with a wooden frame, cross bars and glass (lit warm, or dark blue), optional shutters,
    a round top and a flower box."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    r = (w / 2, w / 2, 4, 4) if arch else (5, 5, 5, 5)
    frame = p.poly(rounded_rect(x0 - 6, y0 - 6, x1 + 6, y1 + 6, (r[0] + 6, r[1] + 6, 6, 6) if arch else (8, 8, 8, 8)))
    part(p, frame, TIMBER, TIMBER_SH, TIMBER_HI, ink=1.0, sd=(1.5, 1.5))
    glass = p.poly(rounded_rect(x0, y0, x1, y1, r))
    if lit:
        p.glow(glass, rgb("ffcf70", 0.55), 7)
        p.fill(glass, p.linear((0, y0), (0, y1), rgb("fff4c4"), LIT_EDGE))
    else:
        p.fill(glass, p.linear((0, y0), (0, y1), rgb("4a5a8a"), rgb("23284a")))
        p.fill(p.tapered([(x0 + w * 0.2, y1 - 6), (x0 + w * 0.6, y0 + 6)], 3, 3) * glass, rgb("ffffff", 0.25))
    p.fill(p.tapered([(cx, y0), (cx, y1)], 2.6, 2.6) * glass, TIMBER_SH)
    p.fill(p.tapered([(x0, cy + (h * 0.1 if arch else 0)), (x1, cy + (h * 0.1 if arch else 0))], 2.6, 2.6) * glass, TIMBER_SH)
    if shutters:
        for sx0, sx1 in ((x0 - 6 - w * 0.42, x0 - 8), (x1 + 8, x1 + 6 + w * 0.42)):
            sh = p.poly(rounded_rect(sx0, y0 - 4, sx1, y1 + 4, (3, 3, 3, 3)))
            part(p, sh, shutters, dark(shutters), mix(shutters, rgb("ffffff"), 0.3), ink=1.0, sd=(1, 1))
            for k in range(1, 4):
                yy = y0 + (y1 - y0) * k / 4
                p.fill(p.tapered([(sx0 + 3, yy), (sx1 - 3, yy)], 1.6, 1.6), dark(shutters, 0.4))
    if box:
        b = p.poly(rounded_rect(x0 - 10, y1 + 4, x1 + 10, y1 + 18, (3, 3, 3, 3)))
        part(p, b, TIMBER, TIMBER_SH, ink=1.0, sd=(0, 1))
        rng = np.random.default_rng(int(cx * 7 + cy))
        for k in range(int(w // 10) + 2):
            x = x0 - 6 + k * (w + 12) / (int(w // 10) + 1)
            p.fill(p.ellipse(x, y1 + 2, 6, 5), rgb("4a9a4a"))
            col = [rgb("ff7a8a"), rgb("ffd04a"), rgb("ffffff"), rgb("ff9a4a"), rgb("c08aff")][int(rng.integers(0, 5))]
            p.fill(p.ellipse(x, y1, 3.6, 3.4), col)


def hanging_sign(p: Paint, x: float, y: float, icon: str, colour: tuple = rgb("2f5a8a")) -> None:
    """An iron bracket from the wall at (x, y) holding a painted board with an icon."""
    arm = p.tapered([(x, y), (x + 70, y)], 5, 4)
    part(p, arm, IRON, IRON_SH, ink=1.0, sd=(0, 1))
    p.fill(p.tapered(bezier((x, y + 30), (x + 20, y + 20), (x + 40, y + 6), (x + 56, y), 10), 3, 2), IRON)
    for cx in (x + 36, x + 66):
        p.fill(p.tapered([(cx, y), (cx, y + 14)], 1.8, 1.8), IRON_SH)
    board = p.poly(rounded_rect(x + 24, y + 14, x + 78, y + 62, (8, 8, 8, 8)))
    part(p, board, colour, dark(colour), mix(colour, rgb("ffffff"), 0.3), sd=(1.5, 1.5))
    emblem(p, icon, x + 51, y + 38, 15)


def emblem(p: Paint, icon: str, cx: float, cy: float, s: float) -> None:
    """A small painted symbol: kite, swords, anvil, flask, hide, key, coins, star, bow, brush, dagger."""
    gold = (BRASS, BRASS_SH, BRASS_HI)
    if icon == "kite":
        k = p.poly([(cx, cy - s), (cx + s * 0.7, cy - s * 0.1), (cx, cy + s), (cx - s * 0.7, cy - s * 0.1)])
        part(p, k, *gold, ink=0.9, sd=(1, 1))
        p.fill(p.tapered(bezier((cx, cy + s), (cx + s * 0.4, cy + s * 1.2), (cx - s * 0.2, cy + s * 1.4), (cx + s * 0.3, cy + s * 1.7), 8), 1.4, 1), BRASS_SH)
    elif icon == "swords":
        for d in (-1, 1):
            blade = p.tapered([(cx - d * s * 0.8, cy + s * 0.8), (cx + d * s * 0.8, cy - s * 0.8)], 3.4, 2)
            part(p, blade, rgb("e8ecf4"), rgb("9aa0b0"), ink=0.9, sd=(0.6, 0.6))
            p.fill(p.tapered([(cx - d * s * 0.95, cy + s * 0.5), (cx - d * s * 0.5, cy + s * 0.95)], 3, 3), BRASS)
    elif icon == "anvil":
        a = p.poly([(cx - s, cy - s * 0.3), (cx + s * 0.6, cy - s * 0.3), (cx + s, cy - s * 0.55), (cx + s * 0.4, cy),
                    (cx + s * 0.3, cy + s * 0.6), (cx + s * 0.6, cy + s * 0.8), (cx - s * 0.6, cy + s * 0.8),
                    (cx - s * 0.3, cy + s * 0.6), (cx - s * 0.4, cy)])
        part(p, a, IRON_HI, IRON, ink=0.9, sd=(1, 1))
    elif icon == "flask":
        f = p.poly(smooth_closed([(cx - s * 0.2, cy - s), (cx + s * 0.2, cy - s), (cx + s * 0.25, cy - s * 0.3),
                                  (cx + s * 0.8, cy + s * 0.6), (cx, cy + s * 0.95), (cx - s * 0.8, cy + s * 0.6),
                                  (cx - s * 0.25, cy - s * 0.3)], 5, 0.4))
        part(p, f, rgb("8af0a0"), rgb("2a9a5a"), rgb("e0ffe8"), ink=0.9, sd=(1, 1))
    elif icon == "hide":
        h = p.poly(smooth_closed([(cx - s, cy - s * 0.6), (cx, cy - s * 0.9), (cx + s, cy - s * 0.6), (cx + s * 0.7, cy),
                                  (cx + s, cy + s * 0.7), (cx, cy + s * 0.9), (cx - s, cy + s * 0.7), (cx - s * 0.7, cy)], 6, 0.5))
        part(p, h, rgb("c88a58"), rgb("8a5430"), rgb("eab888"), ink=0.9, sd=(1, 1))
    elif icon == "key":
        ring = p.ellipse(cx - s * 0.45, cy, s * 0.45, s * 0.45)
        part(p, ring, *gold, ink=0.9, sd=(0.6, 0.6))
        p.fill(p.ellipse(cx - s * 0.45, cy, s * 0.2, s * 0.2), rgb("2a2c36"))
        p.fill(p.tapered([(cx, cy), (cx + s, cy)], 4, 4), BRASS)
        for k in (0.55, 0.85):
            p.fill(p.tapered([(cx + s * k, cy), (cx + s * k, cy + s * 0.35)], 3, 3), BRASS)
    elif icon == "coins":
        for k, (dx, dy) in enumerate(((-0.4, 0.3), (0.35, 0.3), (0, -0.25))):
            coin = p.ellipse(cx + dx * s, cy + dy * s, s * 0.45, s * 0.45)
            part(p, coin, *gold, ink=0.9, sd=(0.6, 0.6))
    elif icon in ("star", "bow", "brush", "dagger", "sword"):
        if icon == "star":
            pts = [(cx + s * (1 if k % 2 == 0 else 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5),
                    cy + s * (1 if k % 2 == 0 else 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
            part(p, p.poly(pts), *gold, ink=0.9, sd=(0.6, 0.6))
        elif icon == "bow":
            arc = p.tapered(bezier((cx - s * 0.2, cy - s), (cx + s * 0.9, cy - s * 0.5), (cx + s * 0.9, cy + s * 0.5), (cx - s * 0.2, cy + s), 12), 3.4, 3.4)
            part(p, arc, rgb("c88a58"), rgb("8a5430"), ink=0.9)
            p.fill(p.tapered([(cx - s * 0.2, cy - s), (cx - s * 0.2, cy + s)], 1.2, 1.2), rgb("f4f0e0"))
        elif icon == "brush":
            p.fill(p.tapered([(cx - s * 0.7, cy + s * 0.7), (cx + s * 0.4, cy - s * 0.4)], 3, 2.4), rgb("8a5430"))
            tip = p.poly(smooth_closed([(cx + s * 0.3, cy - s * 0.3), (cx + s * 0.6, cy - s * 0.7), (cx + s * 0.9, cy - s * 0.9),
                                        (cx + s * 0.7, cy - s * 0.5), (cx + s * 0.5, cy - s * 0.2)], 4, 0.5))
            part(p, tip, rgb("6a4ac8"), rgb("3a2a7a"), ink=0.9)
        else:
            blade = p.tapered([(cx - s * 0.6, cy + s * 0.6), (cx + s * 0.8, cy - s * 0.8)], 3.6 if icon == "sword" else 3, 1.4)
            part(p, blade, rgb("e8ecf4"), rgb("9aa0b0"), ink=0.9)
            p.fill(p.tapered([(cx - s * 0.75, cy + s * 0.35), (cx - s * 0.35, cy + s * 0.75)], 3, 3), BRASS)


def chimney(p: Paint, x: float, top: float, bot: float, smoke: bool = False) -> None:
    c = p.poly([(x - 16, top), (x + 16, top), (x + 18, bot), (x - 18, bot)])
    part(p, c, rgb("b06a4a"), rgb("7a4430"), rgb("d8906a"), sd=(3, 0))
    p.fill(p.poly([(x - 22, top - 10), (x + 22, top - 10), (x + 22, top + 4), (x - 22, top + 4)]), rgb("7a4430"))
    if smoke:
        for k in range(4):
            p.fill(p.blur_mask(p.ellipse(x + 8 + k * 14, top - 24 - k * 26, 12 + k * 5, 10 + k * 4), 4),
                   rgb("e8e0e8", 0.55 - k * 0.1))


def timber_band(p: Paint, x0: float, x1: float, y: float) -> None:
    band = p.tapered([(x0 - 6, y), (x1 + 6, y)], 12, 12)
    part(p, band, TIMBER, TIMBER_SH, TIMBER_HI, ink=1.0, sd=(0, 1.5))


def poster(p: Paint, x: float, y: float, colour: tuple, seed: int) -> None:
    """A paper notice pasted on a wall: a coloured header and scribbled lines."""
    rng = np.random.default_rng(seed)
    sheet = p.poly([(x - 18, y - 24), (x + 18, y - 22), (x + 17, y + 24), (x - 17, y + 23)])
    part(p, sheet, rgb("fbf4e0"), rgb("d8ccae"), ink=0.9, sd=(0.6, 0.6))
    p.fill(p.poly([(x - 14, y - 19), (x + 14, y - 18), (x + 14, y - 8), (x - 14, y - 9)]), colour)
    for k in range(4):
        w = float(rng.uniform(10, 26))
        p.fill(p.tapered([(x - 13, y - 2 + k * 6), (x - 13 + w, y - 2 + k * 6)], 1.6, 1.6), rgb("7a6a5a"))
    p.fill(p.ellipse(x, y - 24, 2.4, 2.4), rgb("c04040"))


# ---------------------------------------------------------------- buildings

def townhouse(width: int, storeys: int, wall: str, roof_name: str, shutters: tuple | None, seed: int,
              balcony: bool = False, gable: bool = True, door_at: float = 0.5, posters: int = 0) -> Paint:
    """A tall narrow town house: a stone ground floor with a door, plaster storeys with windows,
    timber bands, a roof with a chimney, maybe a balcony and posters."""
    rng = np.random.default_rng(seed)
    storey_h = 150
    roof_h = 130 if gable else 50
    h = 70 + storeys * storey_h + roof_h + 40
    p = Paint(width + 60, h)
    x0, x1 = 30, width + 30
    ground = h - 4
    top = ground - 70 - storeys * storey_h
    wall_c = WALLS[wall]
    body = p.poly([(x0 + 10, top), (x1 - 10, top), (x1 - 10, ground - 60), (x0 + 10, ground - 60)])
    part(p, body, *wall_c, sd=(5, 0))
    stone_base(p, x0, x1, ground - 70, ground)
    for s in range(storeys):
        timber_band(p, x0 + 10, x1 - 10, top + s * storey_h + storey_h - 4)
    for x in (x0 + 10, x1 - 10):  # corner posts
        post = p.tapered([(x, top), (x, ground - 60)], 12, 12)
        part(p, post, TIMBER, TIMBER_SH, ink=1.0, sd=(1.5, 0))
    cols = max(2, (width - 40) // 110)
    dx = x0 + (width) * door_at
    for s in range(storeys):
        cy = top + s * storey_h + storey_h / 2 - 6
        for k in range(cols):
            cx = x0 + 10 + (width - 20) * (k + 0.5) / cols
            if s == storeys - 1 and abs(cx - dx) < 110:
                continue  # the door and its lanterns go here
            rect_window(p, cx, cy, 52, 70, lit=bool(rng.random() < 0.7), shutters=shutters, arch=(s == 0),
                        box=bool(rng.random() < 0.5))
    if balcony and storeys >= 2:
        by = top + storey_h * (storeys - 1) - 4
        floor = p.poly(rounded_rect(x0 - 4, by, x1 + 4, by + 14, (3, 3, 3, 3)))
        part(p, floor, TIMBER, TIMBER_SH, TIMBER_HI, ink=1.0, sd=(0, 1.5))
        rail = p.tapered([(x0 - 4, by - 40), (x1 + 4, by - 40)], 6, 6)
        part(p, rail, IRON, IRON_SH, ink=1.0)
        for x in range(int(x0), int(x1) + 8, 18):
            p.fill(p.tapered([(x, by - 40), (x, by)], 2.4, 2.4), IRON)
    door(p, dx - 34, dx + 34, ground - 70 - 100, ground - 70 + 66)
    step = p.poly(rounded_rect(dx - 50, ground - 8, dx + 50, ground, (2, 2, 0, 0)))
    part(p, step, STONE_HI, STONE, ink=1.0)
    lamp_y = ground - 150
    for lx in (dx - 58, dx + 58):
        glass = p.poly(rounded_rect(lx - 8, lamp_y - 14, lx + 8, lamp_y + 10, (3, 3, 3, 3)))
        p.glow(glass, rgb("ffd070", 0.8), 10)
        part(p, glass, LIT, LIT_EDGE, ink=1.0)
    for k in range(posters):
        poster(p, x0 + 40 + k * 46, ground - 120, [rgb("c84a4a"), rgb("3a7ac8"), rgb("e0a030")][k % 3], seed + k)
    if gable:
        chimney(p, x1 - 50, top - 110, top - 20, smoke=bool(rng.random() < 0.5))
        roof(p, x0 + 10, x1 - 10, top + 6, top - roof_h + 10, ROOFS[roof_name])
        rect_window(p, (x0 + x1) / 2, top - 40, 34, 40, lit=True, arch=True)
    else:
        parapet = p.poly(rounded_rect(x0, top - 30, x1, top + 4, (4, 4, 0, 0)))
        part(p, parapet, STONE, STONE_SH, STONE_HI, sd=(0, 2))
        for x in range(int(x0) + 10, int(x1) - 10, 40):
            p.fill(p.poly(rounded_rect(x, top - 46, x + 22, top - 26, (3, 3, 0, 0))), STONE)
            p.ink(p.poly(rounded_rect(x, top - 46, x + 22, top - 26, (3, 3, 0, 0))), OUTLINE, 1.0)
    outline(p, 2.4)
    return p


def inn() -> Paint:
    """The Gilded Kite: three storeys, a wide door with lanterns, a balcony with tables and a kite sign."""
    p = townhouse(560, 3, "cream", "rust", rgb("3a7a5a"), 21, balcony=True, posters=2)
    hanging_sign(p, 470, 300, "kite", rgb("8a2a3a"))
    return p


def guild() -> Paint:
    """The Guild of the Open Road: a stone hall with columns, tall arched windows, banners and a crest."""
    W, H = 720, 760
    p = Paint(W, H)
    ground = H - 4
    stone_base(p, 20, W - 20, ground - 60, ground)
    body = p.poly([(50, 200), (W - 50, 200), (W - 50, ground - 56), (50, ground - 56)])
    part(p, body, rgb("d8ccb8"), rgb("a89a84"), rgb("f4ece0"), sd=(5, 0))
    for k in range(6):
        x = 70 + k * (W - 140) / 5
        col = p.poly(rounded_rect(x - 18, 210, x + 18, ground - 56, (4, 4, 0, 0)))
        part(p, col, STONE_HI, STONE, rgb("ffffff"), ink=1.0, sd=(3, 0))
        for y in (214, ground - 74):
            p.fill(p.poly(rounded_rect(x - 24, y, x + 24, y + 14, (3, 3, 3, 3))), STONE)
    for k in range(5):
        cx = 70 + (k + 0.5) * (W - 140) / 5
        if k == 2:
            continue
        rect_window(p, cx, 330, 54, 120, lit=True, arch=True)
        rect_window(p, cx, 520, 54, 90, lit=k % 2 == 0, arch=True)
    door(p, W / 2 - 60, W / 2 + 60, ground - 220, ground - 56)
    p.fill(p.poly(rounded_rect(W / 2 - 80, ground - 236, W / 2 + 80, ground - 216, (6, 6, 6, 6))), STONE_SH)
    pediment = p.poly([(30, 210), (W / 2, 60), (W - 30, 210)])
    part(p, pediment, rgb("4a5a8a"), rgb("2a3458"), rgb("7a8ab8"), sd=(0, 5))
    p.fill(p.tapered([(30, 210), (W - 30, 210)], 14, 14), STONE)
    crest = p.ellipse(W / 2, 150, 42, 42)
    p.glow(crest, rgb("ffe08a", 0.6), 8)
    part(p, crest, *(BRASS, BRASS_SH, BRASS_HI), sd=(2, 2))
    emblem(p, "swords", W / 2, 150, 26)
    for bx, col in ((W / 2 - 140, rgb("b03a3a")), (W / 2 + 140, rgb("2f5aa0"))):
        banner = p.poly(smooth_closed([(bx - 30, 250), (bx + 30, 250), (bx + 30, 420), (bx, 396), (bx - 30, 420)], 6, 0.3))
        part(p, banner, col, dark(col), mix(col, rgb("ffffff"), 0.3), sd=(2, 1))
        p.fill(p.tapered([(bx - 38, 250), (bx + 38, 250)], 6, 6), BRASS_SH)
        emblem(p, "star", bx, 310, 16)
    for fx in (60, W - 60):
        pole = p.tapered([(fx, 210), (fx, 20)], 5, 4)
        part(p, pole, IRON, IRON_SH, ink=1.0)
        flag = p.poly(smooth_closed([(fx, 24), (fx + 70, 36), (fx + 50, 50), (fx + 72, 64), (fx, 70)], 6, 0.4))
        part(p, flag, rgb("f0c040"), rgb("b08a20"), ink=1.0, sd=(0, 1.5))
    outline(p, 2.4)
    return p


def market() -> Paint:
    """The Market Hall: a wide two-storey hall open at the front in three arches, with awnings and goods."""
    W, H = 680, 520
    p = Paint(W, H)
    ground = H - 4
    body = p.poly([(30, 130), (W - 30, 130), (W - 30, ground), (30, ground)])
    part(p, body, *WALLS["sand"], sd=(5, 0))
    for k in range(3):
        cx = 30 + (k + 0.5) * (W - 60) / 3
        arch = p.poly(rounded_rect(cx - 82, ground - 230, cx + 82, ground, (82, 82, 0, 0)))
        p.fill(arch, rgb("5a3a2a"))
        p.fill(arch, p.linear((0, ground - 230), (0, ground), rgb("ffcf80", 0.35), rgb("6a4a3a", 0.0)))
        p.ink(arch, OUTLINE, 2.0)
        for s in range(3):  # shelves of goods inside
            y = ground - 160 + s * 46
            p.fill(p.tapered([(cx - 70, y), (cx + 70, y)], 5, 5) * arch, TIMBER)
            for j in range(5):
                gx = cx - 56 + j * 28
                col = [rgb("e85a4a"), rgb("f0c040"), rgb("6ab0e8"), rgb("8ad870"), rgb("c08aff")][(j + s + k) % 5]
                p.fill(p.ellipse(gx, y - 10, 10, 9) * arch, col)
        awning = p.poly(smooth_closed([(cx - 96, ground - 236), (cx - 70, ground - 280), (cx + 70, ground - 280),
                                       (cx + 96, ground - 236), (cx + 96, ground - 222), (cx - 96, ground - 222)], 6, 0.4))
        colour = [rgb("c84a4a"), rgb("3a8a6a"), rgb("2f5aa0")][k]
        part(p, awning, rgb("fbf3e1"), rgb("d8c9a8"), ink=1.2, sd=(0, 4))
        for j in range(0, 8, 2):
            x = cx - 96 + j * 24
            p.fill(p.poly([(x, ground - 222), (x + 24, ground - 222), (x + 28, ground - 290), (x + 4, ground - 290)]) * awning, colour)
    for k in range(4):
        rect_window(p, 30 + (k + 0.5) * (W - 60) / 4, 200, 50, 60, lit=True, shutters=rgb("8a3a3a"), box=True)
    roof(p, 30, W - 30, 136, 20, ROOFS["terracotta"])
    hanging_sign(p, W - 110, 250, "coins", rgb("3a6a4a"))
    outline(p, 2.4)
    return p


def forge() -> Paint:
    """The forge: a squat stone smithy with a glowing furnace mouth, a tall smoking chimney, copper pipes
    and an anvil sign."""
    W, H = 520, 560
    p = Paint(W, H)
    ground = H - 4
    chimney(p, 400, 40, 260, smoke=True)
    body = p.poly([(30, 220), (W - 30, 220), (W - 30, ground), (30, ground)])
    part(p, body, rgb("8a8090"), rgb("5a5262"), rgb("b4aab8"), sd=(5, 0))
    row = 0
    for y in range(226, ground - 10, 28):
        for x in range(36 + (row % 2) * 24, W - 60, 48):
            p.ink(p.poly(rounded_rect(x, y, x + 44, y + 24, (6, 6, 6, 6))) * body, rgb("4a4252"), 1.2)
        row += 1
    mouth = p.poly(rounded_rect(70, ground - 200, 250, ground, (90, 90, 0, 0)))
    p.fill(mouth, rgb("2a1a1a"))
    fire = p.ellipse(160, ground - 40, 80, 60) * mouth
    p.glow(fire, rgb("ff8a3a", 0.9), 30)
    p.fill(fire, p.radial(160, ground - 30, 90, rgb("fff0a0"), rgb("e0501a")))
    p.ink(mouth, OUTLINE, 2.2)
    door(p, 320, 400, ground - 150, ground)
    for k, y in enumerate((260, 300)):  # copper pipes along the wall
        pipe = p.tapered([(30, y), (W - 30, y)], 10, 10)
        part(p, pipe, rgb("d8885a"), rgb("9a5430"), rgb("ffc09a"), ink=1.0, sd=(0, 1.5))
        for x in range(80, W - 40, 110):
            p.fill(p.poly(rounded_rect(x - 6, y - 8, x + 6, y + 8, (2, 2, 2, 2))), rgb("9a5430"))
    roofline = p.poly([(10, 230), (W - 10, 230), (W - 40, 180), (40, 180)])
    part(p, roofline, rgb("4a4e5a"), rgb("2a2c36"), rgb("7a7e8a"), sd=(0, 4))
    hanging_sign(p, 440, 330, "anvil", rgb("8a3a1a"))
    outline(p, 2.4)
    return p


def tannery() -> Paint:
    """The leatherworks: a timber shed with a lean-to roof, hides stretched on racks and a hide sign."""
    W, H = 500, 440
    p = Paint(W, H)
    ground = H - 4
    body = p.poly([(30, 150), (W - 30, 120), (W - 30, ground), (30, ground)])
    part(p, body, rgb("b08458"), rgb("7a5434"), rgb("d8aa7e"), sd=(5, 0))
    for x in range(40, W - 30, 34):
        p.fill(p.tapered([(x, 150 - (x - 30) * 30 / (W - 60)), (x, ground)], 2.4, 2.4), rgb("7a5434"))
    door(p, 60, 140, ground - 150, ground)
    rect_window(p, 220, 230, 60, 60, lit=True, shutters=rgb("6a8a4a"))
    for k, hx in enumerate((320, 410)):  # racks with stretched hides
        for x in (hx - 40, hx + 40):
            post = p.tapered([(x, ground - 200), (x, ground)], 6, 6)
            part(p, post, TIMBER, TIMBER_SH, ink=1.0)
        p.fill(p.tapered([(hx - 46, ground - 196), (hx + 46, ground - 196)], 6, 6), TIMBER)
        hide = p.poly(smooth_closed([(hx - 34, ground - 186), (hx, ground - 194), (hx + 34, ground - 186),
                                     (hx + 26, ground - 120), (hx + 36, ground - 70), (hx, ground - 60),
                                     (hx - 36, ground - 70), (hx - 26, ground - 120)], 6, 0.5))
        col = [rgb("c88a58"), rgb("a8683e")][k]
        part(p, hide, col, dark(col), mix(col, rgb("ffffff"), 0.25), ink=1.0, sd=(1.5, 1.5))
    lean = p.poly([(10, 160), (W - 10, 124), (W - 10, 104), (10, 138)])
    part(p, lean, rgb("6a8a4a"), rgb("4a6a34"), rgb("9ab878"), sd=(0, 3))
    hanging_sign(p, 150, 190, "hide", rgb("4a6a34"))
    outline(p, 2.4)
    return p


def alchemy() -> Paint:
    """The alchemist's tower: a round tower of pale stone, green-lit windows, copper pipes coiling round
    it to a still on top, and a flask sign."""
    W, H = 380, 820
    p = Paint(W, H)
    ground = H - 4
    body = p.poly(smooth_closed([(70, 240), (310, 240), (318, ground), (62, ground)], 4, 0.1))
    part(p, body, rgb("c8c0d8"), rgb("8a82a0"), rgb("eee8f8"), sd=(6, 0))
    for y in range(260, ground, 40):
        p.fill(p.tapered(bezier((64, y), (140, y + 10), (240, y + 10), (316, y), 12), 2, 2) * body, rgb("8a82a0"))
    for cy in (330, 470, 610):
        w = p.poly(rounded_rect(160, cy - 40, 220, cy + 40, (30, 30, 4, 4)))
        part(p, w, TIMBER, TIMBER_SH, ink=1.0)
        g = p.poly(rounded_rect(168, cy - 32, 212, cy + 32, (22, 22, 2, 2)))
        p.glow(g, rgb("8affa0", 0.7), 10)
        p.fill(g, p.linear((0, cy - 32), (0, cy + 32), rgb("e0ffe0"), rgb("3aa85a")))
    coil = [(60 + 260 * (0.5 + 0.5 * math.sin(t)), 700 - t * 26) for t in np.linspace(0, 6 * math.pi, 120)]
    pipe = p.tapered(coil, 8, 8) * (1 - p.poly(rounded_rect(160, 280, 220, 660, (30, 30, 4, 4))))
    part(p, pipe, rgb("d8885a"), rgb("9a5430"), rgb("ffc09a"), ink=0.9)
    cone = p.poly([(40, 250), (W / 2, 60), (W - 40, 250)])
    part(p, cone, rgb("3a8a6a"), rgb("1f5a44"), rgb("6ac09a"), sd=(0, 5))
    flask = p.poly(smooth_closed([(W / 2 - 10, 20), (W / 2 + 10, 20), (W / 2 + 12, 44), (W / 2 + 34, 80),
                                  (W / 2, 96), (W / 2 - 34, 80), (W / 2 - 12, 44)], 5, 0.4))
    p.glow(flask, rgb("9affb0", 0.8), 14)
    part(p, flask, rgb("8af0a0"), rgb("2a9a5a"), rgb("e0ffe8"), sd=(1.5, 1.5))
    door(p, 150, 230, ground - 130, ground)
    hanging_sign(p, 290, ground - 230, "flask", rgb("2a6a5a"))
    outline(p, 2.4)
    return p


def vault() -> Paint:
    """The vault: a heavy stone house with a round iron door, barred windows and a key sign."""
    W, H = 480, 500
    p = Paint(W, H)
    ground = H - 4
    stone_base(p, 20, W - 20, 160, ground)
    door_c = p.ellipse(W / 2, ground - 110, 90, 104) * p.poly([(0, 0), (W, 0), (W, ground), (0, ground)])
    part(p, door_c, IRON, IRON_SH, IRON_HI, sd=(3, 3))
    for r in (70, 46):
        p.ink(p.ellipse(W / 2, ground - 110, r, r * 1.1), IRON_SH, 2.4)
    for k in range(8):
        a = k * math.pi / 4
        p.fill(p.ellipse(W / 2 + 80 * math.cos(a), ground - 110 + 92 * math.sin(a), 6, 6), BRASS)
    emblem(p, "key", W / 2 - 4, ground - 110, 30)
    for wx in (80, W - 80):
        rect_window(p, wx, 270, 54, 64, lit=True)
        for k in range(4):
            p.fill(p.tapered([(wx - 22 + k * 15, 236), (wx - 22 + k * 15, 304)], 3, 3), IRON)
    top = p.poly(rounded_rect(10, 120, W - 10, 168, (6, 6, 0, 0)))
    part(p, top, IRON, IRON_SH, IRON_HI, sd=(0, 3))
    dome = p.poly(smooth_closed([(60, 124), (W / 2, 30), (W - 60, 124)], 10, 0.6))
    part(p, dome, rgb("6a9aa0"), rgb("3a6a72"), rgb("a0d0d4"), sd=(0, 4))
    hanging_sign(p, W - 70, 330, "key", rgb("2a3a6a"))
    outline(p, 2.4)
    return p


def academy() -> Paint:
    """The Hall of Paths (the job instructor): a blue-roofed hall with the four classes' emblems."""
    p = townhouse(600, 2, "slate", "teal", None, 41, gable=True, door_at=0.5)
    for k, icon in enumerate(("sword", "bow", "dagger", "brush")):
        cx = 120 + k * 120
        disc = p.ellipse(cx, 120, 26, 26)
        part(p, disc, rgb("f4f0e0"), rgb("c8c0a8"), ink=1.0, sd=(1, 1))
        emblem(p, icon, cx, 120, 16)
    outline(p, 2.4)
    return p


def belltower() -> Paint:
    """The bell tower: a slender stone tower with a clock face, an open belfry with a bronze bell, a
    slate spire and a kite weathervane."""
    W, H = 300, 1120
    p = Paint(W, H)
    ground = H - 4
    shaft = p.poly([(70, 330), (230, 330), (240, ground), (60, ground)])
    part(p, shaft, STONE, STONE_SH, STONE_HI, sd=(5, 0))
    row = 0
    for y in range(336, ground - 10, 30):
        for x in range(66 + (row % 2) * 20, 230, 44):
            p.ink(p.poly(rounded_rect(x, y, x + 40, y + 26, (5, 5, 5, 5))) * shaft, STONE_SH, 1.2)
        row += 1
    face = p.ellipse(W / 2, 430, 56, 56)
    part(p, face, rgb("fbf4e0"), rgb("d8ccae"), ink=1.2, sd=(1.5, 1.5))
    for k in range(12):
        a = k * math.pi / 6
        p.fill(p.ellipse(W / 2 + 44 * math.cos(a), 430 + 44 * math.sin(a), 3, 3), rgb("3a2a2a"))
    p.fill(p.tapered([(W / 2, 430), (W / 2 + 26, 410)], 4, 2), rgb("3a2a2a"))
    p.fill(p.tapered([(W / 2, 430), (W / 2, 396)], 4, 2), rgb("3a2a2a"))
    for k in range(3):
        rect_window(p, W / 2, 600 + k * 150, 40, 80, lit=k != 1, arch=True)
    belfry = p.poly([(60, 180), (240, 180), (240, 336), (60, 336)])
    part(p, belfry, STONE, STONE_SH, STONE_HI, sd=(4, 0))
    opening = p.poly(rounded_rect(96, 200, 204, 330, (54, 54, 0, 0)))
    p.fill(opening, rgb("2a2440"))
    bell = p.poly(smooth_closed([(W / 2 - 14, 226), (W / 2 + 14, 226), (W / 2 + 22, 270), (W / 2 + 36, 300),
                                 (W / 2 - 36, 300), (W / 2 - 22, 270)], 6, 0.5))
    part(p, bell, BRASS, BRASS_SH, BRASS_HI, sd=(2, 2))
    spire = p.poly([(46, 186), (W / 2, 20), (W - 46, 186)])
    part(p, spire, rgb("4a5a8a"), rgb("2a3458"), rgb("7a8ab8"), sd=(0, 5))
    emblem(p, "kite", W / 2, 22, 16)
    outline(p, 2.4)
    return p


# ---------------------------------------------------------------- props

def cap_lamp() -> Paint:
    p = Paint(140, 380)
    post = p.tapered([(70, 376), (70, 70)], 10, 7)
    part(p, post, IRON, IRON_SH, IRON_HI, ink=1.0, sd=(1.5, 0))
    p.fill(p.poly(rounded_rect(50, 350, 90, 376, (4, 4, 0, 0))), IRON_SH)
    for d in (-1, 1):
        arm = p.tapered(bezier((70, 90), (70 + d * 20, 70), (70 + d * 40, 70), (70 + d * 50, 84), 10), 5, 4)
        part(p, arm, IRON, IRON_SH, ink=1.0)
        lx = 70 + d * 50
        glass = p.poly(rounded_rect(lx - 14, 90, lx + 14, 134, (5, 5, 5, 5)))
        p.glow(glass, rgb("ffd070", 0.85), 18)
        part(p, glass, LIT, LIT_EDGE, ink=1.0, sd=(1, 1))
        p.fill(p.poly([(lx - 18, 92), (lx + 18, 92), (lx, 76)]), IRON)
    outline(p, 2.0)
    return p


def cap_door_inside() -> Paint:
    """The way back out of a building, seen from inside: a stone-framed door with a lit lamp and a mat."""
    p = Paint(200, 300)
    frame = p.poly(rounded_rect(20, 40, 180, 296, (80, 80, 0, 0)))
    part(p, frame, STONE, STONE_SH, STONE_HI, sd=(3, 0))
    door(p, 46, 154, 70, 296)
    lamp = p.poly(rounded_rect(160, 70, 190, 118, (6, 6, 6, 6)))
    p.glow(lamp, rgb("ffd070", 0.8), 22)
    part(p, lamp, LIT, LIT_EDGE, ink=1.0)
    p.fill(p.poly(rounded_rect(30, 286, 170, 298, (4, 4, 4, 4))), rgb("8a3a3a"))
    outline(p, 2.0)
    return p


def crate(p: Paint, x0: float, y0: float, s: float) -> None:
    c = p.poly(rounded_rect(x0, y0, x0 + s, y0 + s, (4, 4, 4, 4)))
    part(p, c, rgb("c89a68"), rgb("8a6440"), rgb("e8c498"), sd=(2, 2))
    p.ink(p.poly(rounded_rect(x0 + 7, y0 + 7, x0 + s - 7, y0 + s - 7, (3, 3, 3, 3))), rgb("8a6440"), 1.6)
    p.fill(p.tapered([(x0 + 8, y0 + s - 8), (x0 + s - 8, y0 + 8)], 5, 5), rgb("a87a4e"))


def cap_crates() -> Paint:
    p = Paint(200, 170)
    crate(p, 10, 76, 90)
    crate(p, 96, 90, 76)
    crate(p, 46, 8, 70)
    outline(p, 2.0)
    return p


def barrel(p: Paint, cx: float, bot: float, w: float, h: float) -> None:
    b = p.poly(smooth_closed([(cx - w * 0.42, bot - h), (cx + w * 0.42, bot - h), (cx + w / 2, bot - h / 2),
                              (cx + w * 0.42, bot), (cx - w * 0.42, bot), (cx - w / 2, bot - h / 2)], 8, 0.5))
    part(p, b, rgb("a8703e"), rgb("6e4424"), rgb("d09a68"), sd=(3, 1))
    for y in (bot - h * 0.8, bot - h * 0.2):
        p.fill(p.tapered(bezier((cx - w / 2, y), (cx - w / 4, y + 4), (cx + w / 4, y + 4), (cx + w / 2, y), 10), 5, 5) * b, IRON)


def cap_barrels() -> Paint:
    p = Paint(190, 150)
    barrel(p, 54, 146, 84, 110)
    barrel(p, 132, 146, 76, 96)
    outline(p, 2.0)
    return p


def cap_banner(colour: tuple, icon: str) -> Paint:
    p = Paint(120, 420)
    pole = p.tapered([(30, 416), (30, 20)], 7, 6)
    part(p, pole, IRON, IRON_SH, IRON_HI, ink=1.0)
    p.fill(p.ellipse(30, 18, 8, 8), BRASS)
    p.fill(p.tapered([(26, 44), (110, 44)], 6, 6), IRON)
    cloth = p.poly(smooth_closed([(36, 48), (104, 48), (106, 230), (70, 210), (36, 232)], 6, 0.3))
    part(p, cloth, colour, dark(colour), mix(colour, rgb("ffffff"), 0.3), sd=(2, 1))
    p.fill(p.tapered([(40, 60), (100, 60)], 3, 3) * cloth, BRASS)
    emblem(p, icon, 70, 130, 22)
    outline(p, 2.0)
    return p


def cap_board() -> Paint:
    """A notice board on two posts, a little roof, papers pinned all over it."""
    p = Paint(240, 300)
    for x in (34, 206):
        post = p.tapered([(x, 296), (x, 60)], 10, 10)
        part(p, post, TIMBER, TIMBER_SH, TIMBER_HI, ink=1.0)
    board = p.poly(rounded_rect(20, 80, 220, 220, (6, 6, 6, 6)))
    part(p, board, rgb("c89a68"), rgb("8a6440"), rgb("e8c498"), sd=(2, 2))
    for k, (x, y) in enumerate(((60, 120), (110, 112), (160, 126), (80, 180), (136, 178), (186, 182))):
        poster(p, x, y, [rgb("c84a4a"), rgb("3a7ac8"), rgb("e0a030"), rgb("4aa05a")][k % 4], 300 + k)
    top = p.poly([(8, 84), (232, 84), (200, 44), (40, 44)])
    part(p, top, rgb("c8603a"), rgb("8a3a22"), rgb("f0946a"), sd=(0, 3))
    outline(p, 2.0)
    return p


def cap_poster() -> Paint:
    p = Paint(60, 70)
    poster(p, 30, 36, rgb("c84a4a"), 77)
    return p


def cap_planter() -> Paint:
    p = Paint(160, 230)
    tub = p.poly(rounded_rect(30, 150, 130, 226, (6, 6, 12, 12)))
    part(p, tub, rgb("b8603a"), rgb("7a3a22"), rgb("e0906a"), sd=(2, 2))
    trunk = p.tapered([(80, 152), (80, 70)], 8, 6)
    part(p, trunk, TIMBER, TIMBER_SH, ink=1.0)
    for cx, cy, r in ((80, 60, 46), (52, 84, 30), (110, 86, 30)):
        leaf = p.ellipse(cx, cy, r, r * 0.85)
        part(p, leaf, rgb("5aa84a"), rgb("2f7a34"), rgb("9ae070"), sd=(2, 3))
    for k in range(6):
        p.fill(p.ellipse(50 + k * 12, 150 - (k % 2) * 4, 5, 5), [rgb("ff7a8a"), rgb("ffd04a")][k % 2])
    outline(p, 2.0)
    return p


def stall(colour: tuple, goods: list) -> Paint:
    p = Paint(320, 280)
    for x in (30, 290):
        post = p.tapered([(x, 276), (x, 70)], 8, 8)
        part(p, post, TIMBER, TIMBER_SH, ink=1.0)
    counter = p.poly(rounded_rect(14, 190, 306, 276, (6, 6, 0, 0)))
    part(p, counter, TIMBER, TIMBER_SH, TIMBER_HI, sd=(0, 4))
    for k in range(9):
        gx = 40 + k * 30
        col = goods[k % len(goods)]
        g = p.ellipse(gx, 178 - (k % 2) * 8, 14, 12)
        part(p, g, col, dark(col), mix(col, rgb("ffffff"), 0.4), ink=0.9, sd=(1, 1))
    top = p.poly(smooth_closed([(4, 92), (30, 50), (290, 50), (316, 92), (316, 106), (4, 106)], 6, 0.4))
    part(p, top, rgb("fbf3e1"), rgb("d8c9a8"), ink=1.2, sd=(0, 4))
    for j in range(0, 12, 2):
        x = 4 + j * 26
        p.fill(p.poly([(x, 106), (x + 26, 106), (x + 30, 40), (x + 4, 40)]) * top, colour)
    outline(p, 2.0)
    return p


def cap_fountain() -> Paint:
    """A round stone fountain with a kite statue spouting water, lilies in the pool."""
    p = Paint(460, 300)
    pool = p.ellipse(230, 250, 210, 44)
    part(p, pool, STONE, STONE_SH, STONE_HI, sd=(0, 4))
    water = p.ellipse(230, 244, 184, 30)
    p.fill(water, p.linear((0, 214), (0, 274), rgb("9ae0f0"), rgb("3a8ab0")))
    for x in (150, 300):
        p.fill(p.ellipse(x, 244, 14, 5), rgb("5aa84a"))
        p.fill(p.ellipse(x + 3, 241, 5, 4), rgb("ff9ab0"))
    column = p.poly([(214, 244), (246, 244), (240, 120), (220, 120)])
    part(p, column, STONE_HI, STONE, ink=1.0, sd=(2, 0))
    bowl = p.ellipse(230, 120, 60, 14)
    part(p, bowl, STONE, STONE_SH, STONE_HI)
    emblem(p, "kite", 230, 70, 34)
    for d in (-1, 1):
        jet = p.tapered(bezier((230 + d * 20, 96), (230 + d * 70, 60), (230 + d * 120, 120), (230 + d * 140, 236), 16), 6, 3)
        p.fill(p.blur_mask(jet, 2), rgb("c8f4ff", 0.75))
    outline(p, 2.0)
    return p


def cap_bench() -> Paint:
    p = Paint(220, 110)
    seat = p.poly(rounded_rect(10, 56, 210, 72, (4, 4, 4, 4)))
    part(p, seat, rgb("a8703e"), rgb("6e4424"), rgb("d09a68"), sd=(0, 2))
    back = p.poly(rounded_rect(14, 14, 206, 44, (4, 4, 4, 4)))
    part(p, back, rgb("a8703e"), rgb("6e4424"), rgb("d09a68"), sd=(0, 2))
    for x in (30, 190):
        leg = p.tapered(bezier((x, 20), (x - 6, 60), (x, 80), (x - 10, 106), 10), 6, 6)
        part(p, leg, IRON, IRON_SH, ink=1.0)
    outline(p, 2.0)
    return p


def cap_signboard() -> Paint:
    """A blank station board on two posts (the map writes the station's name on it)."""
    p = Paint(300, 170)
    for x in (40, 260):
        post = p.tapered([(x, 166), (x, 60)], 9, 9)
        part(p, post, TIMBER, TIMBER_SH, TIMBER_HI, ink=1.0)
    board = p.poly(rounded_rect(8, 14, 292, 92, (10, 10, 10, 10)))
    part(p, board, rgb("5a3a2a"), rgb("3a2418"), rgb("8a5e44"), sd=(2, 2))
    p.ink(p.poly(rounded_rect(18, 22, 282, 84, (8, 8, 8, 8))), BRASS_SH, 2.0)
    outline(p, 2.0)
    return p


def cap_anvil() -> Paint:
    p = Paint(200, 160)
    stump = p.poly(rounded_rect(56, 90, 144, 156, (6, 6, 4, 4)))
    part(p, stump, TIMBER, TIMBER_SH, TIMBER_HI, sd=(2, 1))
    a = p.poly([(20, 40), (150, 40), (190, 28), (160, 64), (130, 70), (126, 92), (74, 92), (70, 70), (40, 64)])
    part(p, a, IRON_HI, IRON, rgb("c8ccd8"), sd=(2, 3))
    glow_bar = p.tapered([(80, 36), (140, 32)], 7, 6)
    p.glow(glow_bar, rgb("ff9a4a", 0.9), 10)
    p.fill(glow_bar, rgb("ffd070"))
    outline(p, 2.0)
    return p


def cap_cauldron() -> Paint:
    p = Paint(220, 200)
    for x in (60, 160):
        p.fill(p.tapered([(x, 196), (x + (20 if x < 110 else -20), 120)], 6, 5), IRON)
    pot = p.poly(smooth_closed([(40, 90), (180, 90), (186, 140), (150, 176), (70, 176), (34, 140)], 8, 0.5))
    part(p, pot, IRON, IRON_SH, IRON_HI, sd=(3, 3))
    brew = p.ellipse(110, 92, 70, 14)
    p.glow(brew, rgb("8affa0", 0.8), 14)
    p.fill(brew, rgb("6ae08a"))
    for k, (x, y, r) in enumerate(((90, 70, 10), (124, 56, 7), (108, 36, 5))):
        p.fill(p.ellipse(x, y, r, r), rgb("b8ffc8", 0.8))
        p.ink(p.ellipse(x, y, r, r), rgb("2a9a5a"), 1.0)
    fire = p.ellipse(110, 186, 40, 12)
    p.glow(fire, rgb("ff8a3a", 0.8), 10)
    p.fill(fire, rgb("ffb050"))
    outline(p, 2.0)
    return p


def cap_rack() -> Paint:
    p = Paint(240, 240)
    for x in (30, 210):
        post = p.tapered([(x, 236), (x, 30)], 7, 7)
        part(p, post, TIMBER, TIMBER_SH, ink=1.0)
    p.fill(p.tapered([(22, 36), (218, 36)], 6, 6), TIMBER)
    for k, (cx, col) in enumerate(((80, rgb("c88a58")), (160, rgb("8a5a3a")))):
        hide = p.poly(smooth_closed([(cx - 40, 44), (cx + 40, 44), (cx + 32, 120), (cx + 44, 190), (cx, 200),
                                     (cx - 44, 190), (cx - 32, 120)], 6, 0.5))
        part(p, hide, col, dark(col), mix(col, rgb("ffffff"), 0.25), sd=(1.5, 1.5))
        p.fill(p.tapered([(cx - 30, 44), (cx + 30, 44)], 3, 3), IRON)
    outline(p, 2.0)
    return p


# ---------------------------------------------------------------- interiors

def interior(kind: str) -> Paint:
    """The back wall of a room you walk into, 2560x768 (shown 640x192): plank or stone walls, windows
    with the evening outside, and the room's furniture against the wall."""
    W, H = 2560, 768
    p = Paint(W, H, 2)
    full = p.poly([(0, 0), (W, 0), (W, H), (0, H)])
    wall_top, wall_bot = {"inn": (rgb("b07a52"), rgb("7a4e34")), "guild": (rgb("8a8aa8"), rgb("4a4a6a")),
                          "market": (rgb("d8b888"), rgb("9a7a52"))}[kind]
    p.fill(full, p.linear((0, 0), (0, H), wall_top, wall_bot))
    if kind == "guild":
        for y in range(0, H, 64):
            for x in range((y // 64 % 2) * 64, W, 128):
                p.ink(p.poly(rounded_rect(x + 4, y + 4, x + 124, y + 60, (6, 6, 6, 6))), rgb("3a3a5a"), 2.0, 0.5)
    else:
        for x in range(0, W, 72):
            p.fill(p.tapered([(x, 0), (x, H)], 3, 3), dark(wall_bot, 0.25))
    for x in range(160, W, 520):  # beams
        beam = p.tapered([(x, 0), (x, H)], 28, 28)
        part(p, beam, TIMBER, TIMBER_SH, TIMBER_HI, ink=1.0, sd=(3, 0))
    p.fill(p.tapered([(0, 120), (W, 120)], 26, 26), TIMBER)
    for k, x in enumerate(range(420, W, 520)):  # windows onto the dusk
        win = p.poly(rounded_rect(x - 70, 200, x + 70, 420, (70, 70, 6, 6)))
        p.fill(win, p.linear((0, 200), (0, 420), rgb("3a3a7a"), rgb("ffa070")))
        for s in range(6):
            sx, sy = x - 50 + s * 20, 230 + (s * 37) % 60
            p.fill(p.ellipse(sx, sy, 2, 2), rgb("ffffff", 0.8))
        p.fill(p.poly([(x - 70, 380), (x - 20, 340), (x + 30, 370), (x + 70, 350), (x + 70, 420), (x - 70, 420)]) * win, rgb("5a4a7a"))
        p.fill(p.tapered([(x, 200), (x, 420)], 6, 6) * win, TIMBER_SH)
        p.fill(p.tapered([(x - 70, 320), (x + 70, 320)], 6, 6) * win, TIMBER_SH)
        p.ink(win, OUTLINE, 3.0)
    if kind == "inn":
        hearth = p.poly(rounded_rect(1180, 380, 1460, H - 40, (20, 20, 0, 0)))
        part(p, hearth, STONE, STONE_SH, STONE_HI, sd=(4, 0))
        mouth = p.poly(rounded_rect(1230, 520, 1410, H - 40, (90, 90, 0, 0)))
        p.fill(mouth, rgb("2a1a1a"))
        fire = p.ellipse(1320, H - 80, 70, 50) * mouth
        p.glow(fire, rgb("ff8a3a", 0.9), 40)
        p.fill(fire, p.radial(1320, H - 60, 80, rgb("fff0a0"), rgb("e0501a")))
        for k in range(3):  # shelves of mugs and bottles
            x0 = 200 + k * 1500 if k < 2 else 2100
            y = 520
            p.fill(p.tapered([(x0, y), (x0 + 260, y)], 10, 10), TIMBER)
            for j in range(7):
                bx = x0 + 20 + j * 36
                col = [rgb("8a3a3a"), rgb("3a7a5a"), rgb("e0a030")][j % 3]
                bottle = p.poly(rounded_rect(bx - 8, y - 46, bx + 8, y - 5, (6, 6, 3, 3)))
                part(p, bottle, col, dark(col), ink=1.0)
        hanging = p.poly([(980, 140), (1100, 140), (1080, 250), (1000, 250)])
        part(p, hanging, rgb("8a2a3a"), rgb("5a1a24"), sd=(2, 2))
        emblem(p, "kite", 1040, 196, 30)
    elif kind == "guild":
        for k, (x, col, icon) in enumerate(((700, rgb("b03a3a"), "swords"), (1320, rgb("2f5aa0"), "star"),
                                            (1940, rgb("3a8a5a"), "kite"))):
            banner = p.poly(smooth_closed([(x - 70, 150), (x + 70, 150), (x + 70, 520), (x, 470), (x - 70, 520)], 6, 0.3))
            part(p, banner, col, dark(col), mix(col, rgb("ffffff"), 0.3), sd=(3, 2))
            emblem(p, icon, x, 280, 50)
        board = p.poly(rounded_rect(160, 450, 520, 680, (8, 8, 8, 8)))
        part(p, board, rgb("c89a68"), rgb("8a6440"), sd=(2, 2))
        for k in range(8):
            poster(p, 200 + (k % 4) * 90, 510 + (k // 4) * 100, [rgb("c84a4a"), rgb("3a7ac8"), rgb("e0a030")][k % 3], 500 + k)
    else:
        for k in range(4):
            x0 = 160 + k * 600
            for s in range(3):
                y = 300 + s * 140
                p.fill(p.tapered([(x0, y), (x0 + 340, y)], 12, 12), TIMBER)
                for j in range(8):
                    gx = x0 + 22 + j * 42
                    col = [rgb("e85a4a"), rgb("f0c040"), rgb("6ab0e8"), rgb("8ad870"), rgb("c08aff")][(j + s + k) % 5]
                    g = p.ellipse(gx, y - 22, 16, 15)
                    part(p, g, col, dark(col), mix(col, rgb("ffffff"), 0.4), ink=1.0)
    floor = p.poly([(0, H - 40), (W, H - 40), (W, H), (0, H)])
    p.fill(floor, dark(wall_bot, 0.3))
    return p


PIECES = {
    "cap_house_1": lambda: townhouse(320, 3, "cream", "teal", rgb("3a6a9a"), 1, balcony=True, posters=1),
    "cap_house_2": lambda: townhouse(300, 2, "rose", "plum", rgb("6a8a4a"), 2, posters=2),
    "cap_house_3": lambda: townhouse(360, 4, "slate", "rust", rgb("8a3a3a"), 3, balcony=True),
    "cap_house_4": lambda: townhouse(280, 3, "sand", "terracotta", rgb("3a7a6a"), 4, gable=False, posters=1),
    "cap_house_5": lambda: townhouse(340, 2, "sage", "bark", rgb("8a5a2a"), 5, balcony=True),
    "cap_house_6": lambda: townhouse(300, 3, "brick", "pinegreen", None, 6, gable=False),
    "cap_house_7": lambda: townhouse(380, 3, "cream", "lilac", rgb("5a4a8a"), 7, posters=3),
    "cap_door_inside": cap_door_inside,
    "cap_inn": inn, "cap_guild": guild, "cap_market": market, "cap_forge": forge, "cap_tannery": tannery,
    "cap_alchemy": alchemy, "cap_vault": vault, "cap_academy": academy, "cap_belltower": belltower,
    "cap_lamp": cap_lamp, "cap_crates": cap_crates, "cap_barrels": cap_barrels,
    "cap_banner_red": lambda: cap_banner(rgb("b03a3a"), "swords"), "cap_banner_blue": lambda: cap_banner(rgb("2f5aa0"), "star"),
    "cap_board": cap_board, "cap_planter": cap_planter, "cap_poster": cap_poster,
    "cap_stall_fruit": lambda: stall(rgb("c84a4a"), [rgb("e8503a"), rgb("f0c040"), rgb("8ad050"), rgb("ff9a4a")]),
    "cap_stall_cloth": lambda: stall(rgb("2f5aa0"), [rgb("8a6ad0"), rgb("4ab0c8"), rgb("e0a0c0"), rgb("f4f0e0")]),
    "cap_fountain": cap_fountain, "cap_bench": cap_bench, "cap_signboard": cap_signboard,
    "cap_anvil": cap_anvil, "cap_cauldron": cap_cauldron, "cap_rack": cap_rack,
    "cap_inn_inside": lambda: interior("inn"), "cap_guild_inside": lambda: interior("guild"),
    "cap_market_inside": lambda: interior("market"),
}


if __name__ == "__main__":
    out = SPRITES / "town"
    out.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[1:]
    for name, make in PIECES.items():
        if wanted and name not in wanted:
            continue
        make().result().save(out / f"{name}.png", optimize=True)
        print("wrote", name)
