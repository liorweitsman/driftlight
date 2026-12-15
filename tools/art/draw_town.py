"""Draws Windlight's buildings and street props in the smooth 2D style, plus the swirling portal
that links maps. Sprites are drawn at 4x and shown at 0.25, standing on their bottom edge.

  cottage_teal, cottage_rust  timber-and-plaster houses with curved tile roofs, a round window
                              that glows, a chimney and a kite pennant
  shop                        the general store: a stall with a striped awning and potions
  hall                        the windkeepers' hall (trainer): taller, with a big kite crest
  lamp                        a street lamp with a warm lantern
  sign                        a wooden signpost
  portal                      6 frames of a swirling ring of wind and light
  ferry                       the sky ferry: a kite-winged wooden boat that sails between continents
  glass_cottage, glass_hall,  Prism Hollow (the Glass Reach): the same buildings in lilac stone and
  glass_shop, crystal_lamp    slate wood under crystal roofs, with cool glowing windows
  moss_cottage, moss_hall,    Mossbell (the Deepwood): log cabins under moss and bark roofs, a
  moss_shop, toad_house,      house in a giant toadstool, and a lantern hung from a crooked branch
  branch_lamp

Writes assets/sprites/town/<name>.png and assets/sprites/portal/portal.png + .json.
Run:  python3 tools/art/draw_town.py [names...]
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from draw_characters import OUTLINE, part
from draw_tiles import rounded_rect
from paint import SPRITES, Paint, bezier, mix, rgb, smooth_closed, write_sheet

PLASTER, PLASTER_SH, PLASTER_HI = rgb("f6ead2"), rgb("d2bf9c"), rgb("fffaf0")
TIMBER, TIMBER_SH, TIMBER_HI = rgb("8a5a3a"), rgb("5a3622"), rgb("b98058")
STONE, STONE_SH, STONE_HI = rgb("b8aa98"), rgb("857766"), rgb("ddd2c2")
GLASS_LIT, GLASS_EDGE = rgb("ffd98a"), rgb("e09a3a")
ROOFS = {"teal": (rgb("3f9aa0"), rgb("23646e"), rgb("7fd0cc")), "rust": (rgb("c8603a"), rgb("8a3a22"), rgb("f0946a")),
         "plum": (rgb("7a4ab0"), rgb("4a2a74"), rgb("b08ae0")),
         "crystal": (rgb("8ad0e8"), rgb("4a7ab0"), rgb("e4fbff")), "lilac": (rgb("a88ad8"), rgb("6a4ea0"), rgb("e0d0ff")),
         "moss": (rgb("5aa840"), rgb("2f7a34"), rgb("b8e870")), "bark": (rgb("8a6040"), rgb("553820"), rgb("b88a60")),
         "thatch": (rgb("e8c060"), rgb("b08830"), rgb("fff0a0")), "coral": (rgb("f08a7a"), rgb("b0504a"), rgb("ffc0b0")),
         "aqua": (rgb("4ac8c8"), rgb("1a8890"), rgb("a8f8f0")),
         "terracotta": (rgb("d8784a"), rgb("9a4a2a"), rgb("f8a878")), "dome": (rgb("3aa8b0"), rgb("1a6a78"), rgb("90e8e0")),
         "snowroof": (rgb("f4f8ff"), rgb("b8c8e0"), rgb("ffffff")), "pinegreen": (rgb("3f7a5a"), rgb("24503a"), rgb("6aa880"))}
WINDLIGHT = {"PLASTER": PLASTER, "PLASTER_SH": PLASTER_SH, "PLASTER_HI": PLASTER_HI, "TIMBER": TIMBER,
             "TIMBER_SH": TIMBER_SH, "TIMBER_HI": TIMBER_HI, "STONE": STONE, "STONE_SH": STONE_SH, "STONE_HI": STONE_HI,
             "GLASS_LIT": GLASS_LIT, "GLASS_EDGE": GLASS_EDGE}
PRISM = {"PLASTER": rgb("ece4f8"), "PLASTER_SH": rgb("bfb2dc"), "PLASTER_HI": rgb("ffffff"),
         "TIMBER": rgb("5a5288"), "TIMBER_SH": rgb("3a3460"), "TIMBER_HI": rgb("8a82b8"),
         "STONE": rgb("a8b4cc"), "STONE_SH": rgb("74809e"), "STONE_HI": rgb("d8e2f0"),
         "GLASS_LIT": rgb("bff4ff"), "GLASS_EDGE": rgb("5ab8e0")}

HALL_WALL = (rgb("e8e0f0"), rgb("bdb0cc"), rgb("fbf8ff"))
AWNING = rgb("2f8f95")
MOSS = {"HALL_WALL": (rgb("d8b888"), rgb("a8885c"), rgb("f0d8b0")), "AWNING": rgb("5a9a3a"), "PLASTER": rgb("c8a478"), "PLASTER_SH": rgb("94744e"), "PLASTER_HI": rgb("e8c898"),
        "TIMBER": rgb("5a4030"), "TIMBER_SH": rgb("3a2818"), "TIMBER_HI": rgb("8a6448"),
        "STONE": rgb("8a9878"), "STONE_SH": rgb("5c6a50"), "STONE_HI": rgb("b8c4a0"),
        "GLASS_LIT": rgb("ffe08a"), "GLASS_EDGE": rgb("e0a040")}

CORAL = {"HALL_WALL": (rgb("fff4ec"), rgb("e8c8b8"), rgb("ffffff")), "AWNING": rgb("f06a6a"),
         "PLASTER": rgb("fff0e4"), "PLASTER_SH": rgb("e8c8b4"), "PLASTER_HI": rgb("ffffff"),
         "TIMBER": rgb("b89a78"), "TIMBER_SH": rgb("7a6248"), "TIMBER_HI": rgb("e0c8a8"),
         "STONE": rgb("f0d8a8"), "STONE_SH": rgb("c0a070"), "STONE_HI": rgb("fff0d0"),
         "GLASS_LIT": rgb("bff4ff"), "GLASS_EDGE": rgb("4ab8c8")}

SAND = {"HALL_WALL": (rgb("f0d8b0"), rgb("c8a878"), rgb("fff0d8")), "AWNING": rgb("c84a3a"),
        "PLASTER": rgb("ecd0a4"), "PLASTER_SH": rgb("c0a070"), "PLASTER_HI": rgb("fff0d0"),
        "TIMBER": rgb("8a5a3a"), "TIMBER_SH": rgb("5a3622"), "TIMBER_HI": rgb("b98058"),
        "STONE": rgb("d8b888"), "STONE_SH": rgb("a8885a"), "STONE_HI": rgb("f8e0b8"),
        "GLASS_LIT": rgb("ffd98a"), "GLASS_EDGE": rgb("e09a3a")}

SNOW = {"HALL_WALL": (rgb("8a5a3a"), rgb("5a3622"), rgb("b98058")), "AWNING": rgb("c83a3a"),
        "PLASTER": rgb("f0e4d0"), "PLASTER_SH": rgb("c8b8a0"), "PLASTER_HI": rgb("fffaf0"),
        "TIMBER": rgb("6a4228"), "TIMBER_SH": rgb("40261a"), "TIMBER_HI": rgb("9a6a48"),
        "STONE": rgb("a8b0c0"), "STONE_SH": rgb("707a90"), "STONE_HI": rgb("d8e0f0"),
        "GLASS_LIT": rgb("ffd98a"), "GLASS_EDGE": rgb("e09a3a")}


def themed(colours: dict, fn):
    """Runs fn with the building colours swapped for `colours` (then puts them back)."""
    def run():
        saved = {k: globals()[k] for k in colours}
        globals().update(colours)
        try:
            return fn()
        finally:
            globals().update(saved)
    return run


def window(p: Paint, cx: float, cy: float, r: float) -> None:
    frame = p.ellipse(cx, cy, r + 4, r + 4)
    part(p, frame, TIMBER, TIMBER_SH, TIMBER_HI, sd=(1.5, 1.5))
    glass = p.ellipse(cx, cy, r, r)
    p.glow(glass, rgb("ffcf70", 0.7), 6)
    p.fill(glass, p.radial(cx - r * 0.3, cy - r * 0.3, r * 1.6, rgb("fff3c0"), GLASS_EDGE))
    p.fill(p.tapered([(cx - r, cy), (cx + r, cy)], 2.4, 2.4) * glass, TIMBER_SH)
    p.fill(p.tapered([(cx, cy - r), (cx, cy + r)], 2.4, 2.4) * glass, TIMBER_SH)


def door(p: Paint, x0: float, x1: float, y_top: float, y_bot: float) -> None:
    d = p.poly(rounded_rect(x0, y_top, x1, y_bot, ((x1 - x0) / 2, (x1 - x0) / 2, 0, 0)))
    part(p, d, TIMBER, TIMBER_SH, TIMBER_HI, sd=(3, 1))
    for k in range(1, 3):
        x = x0 + (x1 - x0) * k / 3
        p.fill(p.tapered([(x, y_top + 8), (x, y_bot)], 1.6, 1.6) * d, TIMBER_SH)
    p.fill(p.ellipse(x1 - 8, (y_top + y_bot) / 2 + 6, 3, 3), rgb("f4cf62"))


def roof(p: Paint, x0: float, x1: float, y_eave: float, y_peak: float, colours: tuple) -> None:
    base, shade, hi = colours
    cx = (x0 + x1) / 2
    shape = p.poly(smooth_closed([(x0 - 14, y_eave + 6), (x0 + 8, y_eave - 10), (cx, y_peak), (x1 - 8, y_eave - 10),
                                  (x1 + 14, y_eave + 6), (cx, y_eave - 2)], 10, 0.5))
    part(p, shape, base, shade, hi, sd=(0, 5), hd=(0, -3))
    for k in range(1, 5):  # rows of curved tiles
        y = y_eave - (y_eave - y_peak) * k / 5
        w = (x1 - x0) / 2 * (1 - k / 5) + 14
        p.fill(p.tapered(bezier((cx - w, y + 6), (cx - w / 2, y - 2), (cx + w / 2, y - 2), (cx + w, y + 6), 16), 2.0, 2.0) * shape, shade)
    trim = p.tapered(bezier((x0 - 14, y_eave + 6), (x0 + 30, y_eave - 2), (x1 - 30, y_eave - 2), (x1 + 14, y_eave + 6), 20), 6, 6)
    part(p, trim, TIMBER, TIMBER_SH, ink=1.0, sd=(0, 1.5))


def pennant(p: Paint, x: float, y: float, colour: tuple) -> None:
    pole = p.tapered([(x, y), (x, y - 40)], 3, 2.4)
    part(p, pole, TIMBER, TIMBER_SH, ink=1.0, sd=(0.8, 0))
    flag = p.poly(smooth_closed([(x + 1, y - 40), (x + 30, y - 34), (x + 1, y - 26)], 6, 0.6))
    part(p, flag, colour, mix(colour, rgb("000000"), 0.3), ink=1.0, sd=(0, 1.5))


def cottage(roof_name: str) -> Paint:
    p = Paint(400, 360)
    base = p.poly(rounded_rect(40, 300, 360, 356, (6, 6, 0, 0)))
    part(p, base, STONE, STONE_SH, STONE_HI, sd=(0, 3))
    for k, x in enumerate(range(52, 350, 38)):
        p.ink(p.poly(rounded_rect(x, 306 + (k % 2) * 22, x + 34, 326 + (k % 2) * 22, (6, 6, 6, 6))) * base, STONE_SH, 1.4)
    wall = p.poly([(52, 150), (348, 150), (348, 302), (52, 302)])
    part(p, wall, PLASTER, PLASTER_SH, PLASTER_HI, sd=(4, 0))
    for x in (52, 150, 250, 348):
        beam = p.tapered([(x, 150), (x, 302)], 9, 9)
        part(p, beam, TIMBER, TIMBER_SH, ink=1.0, sd=(1.5, 0))
    p.fill(p.tapered([(52, 226), (348, 226)], 8, 8), TIMBER)
    for a, b in (((52, 150), (150, 226)), ((348, 150), (250, 226))):
        brace = p.tapered([a, b], 7, 7) * wall
        part(p, brace, TIMBER, TIMBER_SH, ink=0.9, sd=(1, 1))
    chimney = p.poly([(276, 40), (310, 40), (312, 120), (274, 120)])
    part(p, chimney, STONE, STONE_SH, STONE_HI, sd=(3, 0))
    p.fill(p.poly([(270, 32), (316, 32), (316, 46), (270, 46)]), STONE_SH)
    roof(p, 52, 348, 156, 50, ROOFS[roof_name])
    window(p, 200, 108, 22)
    door(p, 168, 232, 236, 302)
    for wx in (100, 300):
        w = p.poly(rounded_rect(wx - 26, 244, wx + 26, 290, (6, 6, 6, 6)))
        part(p, w, TIMBER, TIMBER_SH, ink=1.0, sd=(1.5, 1.5))
        glass = p.poly(rounded_rect(wx - 20, 250, wx + 20, 284, (4, 4, 4, 4)))
        p.fill(glass, p.linear((0, 250), (0, 284), rgb("fff0b0"), GLASS_EDGE))
        p.fill(p.tapered([(wx, 250), (wx, 284)], 2.4, 2.4), TIMBER_SH)
        box = p.poly(rounded_rect(wx - 30, 288, wx + 30, 300, (3, 3, 3, 3)))
        part(p, box, TIMBER, TIMBER_SH, ink=1.0, sd=(0, 1))
        for k in range(5):
            col = (rgb("ff7a8a"), rgb("ffd04a"), rgb("ffffff"), rgb("ff9a4a"), rgb("c08aff"))[k]
            p.fill(p.ellipse(wx - 22 + k * 11, 285 - (k % 2) * 3, 5.5, 5), rgb("5aa04a"))
            p.fill(p.ellipse(wx - 22 + k * 11, 283 - (k % 2) * 3, 3.6, 3.4), col)
    pennant(p, 200, 54, rgb("ffb238"))
    p.outline(OUTLINE, 2.4)
    return p


def hall(roof_name: str = "plum") -> Paint:
    p = Paint(440, 440)
    base = p.poly(rounded_rect(40, 380, 400, 436, (6, 6, 0, 0)))
    part(p, base, STONE, STONE_SH, STONE_HI, sd=(0, 3))
    wall = p.poly([(56, 170), (384, 170), (384, 382), (56, 382)])
    part(p, wall, HALL_WALL[0], HALL_WALL[1], HALL_WALL[2], sd=(4, 0))
    for x in (56, 140, 300, 384):
        col = p.tapered([(x, 170), (x, 382)], 14, 14)
        part(p, col, STONE, STONE_SH, STONE_HI, ink=1.0, sd=(2.5, 0))
    roof(p, 56, 384, 176, 40, ROOFS[roof_name])
    crest = p.poly([(220, 82), (252, 118), (220, 162), (188, 118)])
    p.glow(crest, rgb("ffe08a", 0.7), 6)
    part(p, crest, rgb("ffb238"), rgb("d97a1c"), rgb("ffe08a"), sd=(2, 2))
    p.ink(p.tapered([(220, 82), (220, 162)], 1.4, 1.4) * crest, rgb("8a4a1a"), 1.0)
    p.ink(p.tapered([(188, 118), (252, 118)], 1.4, 1.4) * crest, rgb("8a4a1a"), 1.0)
    door(p, 184, 256, 286, 382)
    for wx in (98, 342):
        w = p.poly(rounded_rect(wx - 22, 220, wx + 22, 320, (22, 22, 4, 4)))
        part(p, w, TIMBER, TIMBER_SH, ink=1.0, sd=(1.5, 1.5))
        glass = p.poly(rounded_rect(wx - 16, 226, wx + 16, 314, (16, 16, 2, 2)))
        p.fill(glass, p.linear((0, 226), (0, 314), rgb("fff0b0"), GLASS_EDGE))
    banner = p.poly(smooth_closed([(196, 188), (244, 188), (244, 262), (220, 250), (196, 262)], 6, 0.3))
    part(p, banner, rgb("7a4ab0"), rgb("4a2a74"), rgb("b08ae0"), sd=(2, 1))
    p.fill(p.ellipse(220, 218, 9, 9) * banner, rgb("f4cf62"))
    p.outline(OUTLINE, 2.4)
    return p


def shop() -> Paint:
    p = Paint(360, 300)
    for x in (40, 320):
        post = p.tapered([(x, 80), (x, 296)], 12, 12)
        part(p, post, TIMBER, TIMBER_SH, TIMBER_HI, ink=1.0, sd=(2, 0))
    back = p.poly([(46, 120), (314, 120), (314, 220), (46, 220)])
    part(p, back, rgb("e8d6b4"), rgb("c4ad86"), ink=1.0, sd=(0, 3))
    for y in (150, 186):  # shelves with jars
        p.fill(p.tapered([(52, y), (308, y)], 5, 5), TIMBER)
        for k in range(9):
            x = 66 + k * 28
            col = (rgb("ff6a6a"), rgb("6ab0ff"), rgb("8ad870"), rgb("ffd04a"))[k % 4]
            jar = p.poly(rounded_rect(x - 8, y - 22, x + 8, y - 3, (4, 4, 3, 3)))
            part(p, jar, col, mix(col, rgb("000000"), 0.35), rgb("ffffff"), ink=0.9, sd=(1.2, 1.2), hd=(-1, -1))
            p.fill(p.poly([(x - 5, y - 26), (x + 5, y - 26), (x + 5, y - 21), (x - 5, y - 21)]), TIMBER_HI)
    counter = p.poly(rounded_rect(30, 220, 330, 296, (6, 6, 0, 0)))
    part(p, counter, TIMBER, TIMBER_SH, TIMBER_HI, sd=(0, 4))
    p.fill(p.tapered([(30, 226), (330, 226)], 6, 6), TIMBER_HI)
    for x in range(60, 320, 60):
        p.fill(p.tapered([(x, 234), (x, 292)], 2, 2) * counter, TIMBER_SH)
    awning = p.poly(smooth_closed([(18, 100), (60, 52), (300, 52), (342, 100), (342, 116), (18, 116)], 6, 0.4))
    part(p, awning, rgb("fbf3e1"), rgb("d8c9a8"), ink=1.2, sd=(0, 4))
    for k in range(0, 12, 2):
        x0 = 18 + k * 27
        stripe = p.poly([(x0, 120), (x0 + 27, 120), (x0 + 32, 40), (x0 + 5, 40)]) * awning
        p.fill(stripe, AWNING)
    for k in range(12):
        x = 32 + k * 27
        scallop = p.ellipse(x, 118, 14, 10)
        p.fill(scallop, AWNING if k % 2 == 0 else rgb("fbf3e1"))
        p.ink(scallop, OUTLINE, 1.0)
    sign = p.poly(rounded_rect(130, 12, 230, 52, (8, 8, 8, 8)))
    part(p, sign, TIMBER, TIMBER_SH, TIMBER_HI, sd=(2, 2))
    vial = p.poly(smooth_closed([(176, 20), (184, 20), (186, 30), (192, 38), (180, 46), (168, 38), (174, 30)], 4, 0.5))
    part(p, vial, rgb("ff6a6a"), rgb("a83040"), rgb("ffffff"), ink=0.9, sd=(1, 1))
    p.outline(OUTLINE, 2.4)
    return p


def lamp() -> Paint:
    p = Paint(80, 240)
    pole = p.tapered([(40, 236), (40, 60)], 8, 6)
    part(p, pole, rgb("3a3f6a"), rgb("1f2240"), rgb("6a72a8"), sd=(1.5, 0))
    foot = p.poly(rounded_rect(26, 220, 54, 238, (4, 4, 0, 0)))
    part(p, foot, rgb("3a3f6a"), rgb("1f2240"), ink=1.0, sd=(0, 1.5))
    arm_m = p.tapered(bezier((40, 70), (40, 50), (52, 44), (58, 52), 10), 4, 4)
    part(p, arm_m, rgb("3a3f6a"), rgb("1f2240"), ink=0.9)
    glass = p.poly(smooth_closed([(46, 58), (70, 58), (68, 92), (48, 92)], 5, 0.4))
    p.glow(glass, rgb("ffcf70", 0.85), 10)
    p.fill(glass, p.radial(58, 74, 20, rgb("fff6c8"), rgb("ffb24a")))
    p.ink(glass, rgb("1f2240"), 2)
    cap = p.poly([(42, 58), (74, 58), (58, 44)])
    part(p, cap, rgb("3a3f6a"), rgb("1f2240"), ink=1.0, sd=(0, 1))
    p.outline(OUTLINE, 2.0)
    return p


def sign() -> Paint:
    p = Paint(140, 160)
    post = p.tapered([(70, 156), (70, 20)], 9, 8)
    part(p, post, TIMBER, TIMBER_SH, TIMBER_HI, sd=(1.5, 0))
    for y, flip in ((40, 1), (84, -1)):
        x0, x1 = (24, 128) if flip > 0 else (12, 116)
        tip = x1 + 12 if flip > 0 else x0 - 12
        board = p.poly([(x0, y), (x1, y), (tip, y + 15), (x1, y + 30), (x0, y + 30)] if flip > 0 else
                       [(x0, y), (x1, y), (x1, y + 30), (x0, y + 30), (tip, y + 15)])
        part(p, board, rgb("d8a070"), rgb("a8704a"), rgb("f0c898"), sd=(0, 2.5))
        for k in range(3):
            p.fill(p.tapered([(x0 + 14 + k * 26, y + 15), (x0 + 28 + k * 26, y + 15)], 3, 3), rgb("6a4228"))
    p.outline(OUTLINE, 2.0)
    return p


def crystal_lamp() -> Paint:
    """A street lamp of pale stone with a floating prism instead of a lantern."""
    p = Paint(80, 240)
    pole = p.tapered([(40, 236), (40, 70)], 9, 6)
    part(p, pole, rgb("d8d0ec"), rgb("8a80aa"), rgb("ffffff"), sd=(1.5, 0))
    foot = p.poly(rounded_rect(24, 220, 56, 238, (5, 5, 0, 0)))
    part(p, foot, rgb("a8a0c8"), rgb("6a6090"), ink=1.0, sd=(0, 1.5))
    cup = p.poly(smooth_closed([(26, 70), (54, 70), (46, 82), (34, 82)], 4, 0.4))
    part(p, cup, rgb("a8a0c8"), rgb("6a6090"), ink=1.0)
    gem = p.poly([(40, 12), (56, 38), (40, 66), (24, 38)])
    p.glow(gem, rgb("9ff0ff", 0.85), 14)
    p.fill(gem, p.linear((24, 12), (56, 66), rgb("ffffff"), rgb("6ac8f0")))
    p.fill(p.poly([(40, 12), (56, 38), (40, 38)]), rgb("ffffff", 0.55))
    p.fill(p.poly([(24, 38), (40, 66), (40, 38)]), rgb("4a8ad0", 0.45))
    p.ink(gem, rgb("1f2240"), 1.4)
    p.outline(OUTLINE, 2.0)
    return p


def ferry() -> Paint:
    """The sky ferry, 480x352 (shown 120x88): a round-bellied wooden boat with kite wings and a
    striped sail, moored by a rope. Its keel rests on the bottom edge."""
    p = Paint(480, 352)
    wood, wood_sh, wood_hi = rgb("b87843"), rgb("7f4e2c"), rgb("e0a66a")
    # kite wings behind the hull
    for side in (-1, 1):
        cx = 240 + side * 150
        wing = p.poly(smooth_closed([(240 + side * 60, 250), (cx, 170), (cx + side * 80, 200), (cx + side * 60, 250),
                                     (240 + side * 90, 280)], 8, 0.5))
        part(p, wing, rgb("f4ead8"), rgb("c8b89a"), rgb("ffffff"), sd=(side * 2, 3))
        for k in range(1, 4):  # ribs
            x = 240 + side * (60 + k * 40)
            p.fill(p.tapered([(240 + side * 60, 260), (x, 185 + k * 8)], 3, 1.5) * wing, wood_sh, 0.8)
    # mast and sail
    mast = p.tapered([(232, 286), (232, 26)], 10, 7)
    part(p, mast, wood, wood_sh, wood_hi, sd=(2, 0))
    sail = p.poly(smooth_closed([(240, 40), (360, 70), (372, 150), (350, 220), (240, 226)], 8, 0.5))
    part(p, sail, rgb("fbf3e1"), rgb("d8c9a8"), rgb("ffffff"), sd=(3, 3))
    for k in range(3):  # stripes
        y0 = 70 + k * 56
        stripe = p.poly([(236, y0), (380, y0 + 10), (380, y0 + 30), (236, y0 + 22)]) * sail
        p.fill(stripe, rgb("2f8f95"))
    flag = p.poly(smooth_closed([(234, 24), (290, 34), (234, 46)], 6, 0.6))
    part(p, flag, rgb("ffb238"), rgb("d97a1c"), ink=1.0)
    # hull
    hull = p.poly(smooth_closed([(40, 236), (440, 236), (418, 300), (330, 344), (150, 344), (62, 300)], 12, 0.6))
    part(p, hull, wood, wood_sh, wood_hi, sd=(0, 6))
    for y in (262, 290, 318):
        p.fill(p.tapered(bezier((40, y - 22), (140, y + 6), (340, y + 6), (440, y - 22), 30), 2.4, 2.4) * hull, wood_sh)
    rail = p.tapered(bezier((34, 234), (150, 246), (330, 246), (446, 234), 30), 9, 9)
    part(p, rail, rgb("2f8f95"), rgb("1f5f6b"), rgb("5cc4bd"), ink=1.0, sd=(0, 2))
    for x in (120, 200, 280, 360):  # portholes
        port = p.ellipse(x, 284, 12, 12)
        part(p, port, rgb("e0c070"), rgb("9a7a3a"), ink=1.0, sd=(1, 1))
        glass = p.ellipse(x, 284, 7, 7)
        p.fill(glass, p.radial(x - 2, 282, 10, rgb("fff3c0"), rgb("e09a3a")))
    lamp = p.ellipse(446, 214, 10, 12)
    p.glow(lamp, rgb("ffd98a", 0.8), 10)
    p.fill(lamp, p.radial(446, 212, 12, rgb("fff6d8"), rgb("ffb24a")))
    p.outline(OUTLINE, 2.6)
    return p


def portal(frame: int, frames: int = 6) -> Paint:
    """A ring of swirling wind and light, 128x192 (shown 32x48)."""
    p = Paint(128, 192)
    cx, cy = 64, 108
    t = frame / frames
    p.fill(p.ellipse(cx, 184, 40, 7), rgb("2a1840", 0.4))
    core = p.ellipse(cx, cy, 30, 62)
    p.glow(core, rgb("9ff0ff", 0.55), 14)
    p.fill(core, p.radial(cx, cy, 64, rgb("f4ffff", 0.85), rgb("5cc4e8", 0.25)))
    for k in range(5):
        a0 = (k / 5 + t) * math.tau
        pts = [(cx + math.cos(a0 + u * 2.2) * 34 * (1 - u * 0.4), cy + math.sin(a0 + u * 2.2) * 70 * (1 - u * 0.4))
               for u in np.linspace(0, 1, 18)]
        stroke = p.tapered(pts, 5.5, 1.0)
        col = (rgb("ffffff"), rgb("bff4ff"), rgb("ffe08a"))[k % 3]
        p.glow(stroke, col[:3] + (0.8,), 3)
        p.fill(stroke, col)
    for k in range(8):
        a = (k / 8 + t * 0.5) * math.tau
        r = 0.5 + 0.5 * math.sin(k * 2.3 + frame)
        x, y = cx + math.cos(a) * 40 * r, cy - 40 - ((frame * 9 + k * 23) % 90)
        mote = p.ellipse(x, y, 2.4, 2.4)
        p.glow(mote, rgb("bff4ff", 0.9), 3)
        p.fill(mote, rgb("ffffff"))
    return p


def toad_house() -> Paint:
    """A home in a giant toadstool: a round pale stem with a door and windows, under a wide red cap
    with white spots and a little chimney poking through."""
    p = Paint(380, 400)
    stem = p.poly(smooth_closed([(110, 396), (122, 250), (130, 190), (250, 190), (258, 250), (270, 396)], 8, 0.6))
    part(p, stem, rgb("f4ead4"), rgb("c8b494"), rgb("fffaf0"), sd=(6, 0))
    for k in range(5):
        x = 140 + k * 25
        p.fill(p.tapered([(x, 200), (x - 3, 300), (x + 2, 392)], 2.2, 1.6) * stem, rgb("d8c8a8"), 0.7)
    door(p, 160, 220, 316, 396)
    for wx, wy in ((150, 250), (232, 236)):
        win = p.ellipse(wx, wy, 18, 18)
        part(p, win, MOSS["TIMBER"], MOSS["TIMBER_SH"], ink=1.0)
        glass = p.ellipse(wx, wy, 13, 13)
        p.glow(glass, rgb("ffe08a", 0.6), 8)
        p.fill(glass, p.linear((0, wy - 13), (0, wy + 13), rgb("fff0b0"), rgb("e0a040")))
    chimney = p.poly([(260, 40), (288, 40), (290, 120), (258, 120)])
    part(p, chimney, MOSS["STONE"], MOSS["STONE_SH"], MOSS["STONE_HI"], sd=(3, 0))
    cap = p.poly(smooth_closed([(10, 200), (40, 120), (110, 70), (190, 56), (270, 70), (340, 120), (370, 200),
                                (300, 214), (190, 220), (80, 214)], 10, 0.8))
    part(p, cap, rgb("d84a3a"), rgb("8a2a22"), rgb("ff8a6a"), sd=(6, 8), hd=(-4, -5))
    for x, y, r in ((90, 130, 18), (170, 96, 22), (250, 110, 16), (310, 160, 14), (60, 180, 12), (200, 170, 15), (140, 168, 10)):
        spot = p.ellipse(x, y, r, r * 0.8) * cap
        part(p, spot, rgb("fff8ec"), rgb("e0d4c0"), ink=0.8, sd=(1.4, 1.4))
    gills = p.poly(smooth_closed([(40, 202), (190, 222), (340, 202), (300, 214), (190, 230), (80, 214)], 6))
    p.fill(gills, rgb("e8c8b0"))
    pennant(p, 190, 60, rgb("ffd04a"))
    p.outline(OUTLINE, 2.4)
    return p


def branch_lamp() -> Paint:
    """A crooked wooden post with a branch arm and a round paper lantern glowing gold."""
    p = Paint(120, 260)
    post = p.tapered(bezier((50, 258), (44, 180), (58, 110), (52, 40), 16), 12, 8)
    part(p, post, MOSS["TIMBER"], MOSS["TIMBER_SH"], MOSS["TIMBER_HI"], sd=(2, 0))
    arm = p.tapered(bezier((52, 52), (70, 40), (86, 42), (96, 54), 10), 7, 5)
    part(p, arm, MOSS["TIMBER"], MOSS["TIMBER_SH"], ink=1.0, sd=(0, 1.5))
    p.fill(p.tapered([(96, 54), (96, 74)], 2, 2), rgb("3a2818"))
    lantern = p.ellipse(96, 94, 17, 21)
    p.glow(lantern, rgb("ffd08a", 0.7), 16)
    part(p, lantern, rgb("ffd890"), rgb("e09a3a"), rgb("fff4d0"), ink=1.2, sd=(3, 3))
    for k in (-1, 1):
        p.fill(p.tapered([(96 + k * 8, 76), (96 + k * 10, 112)], 1.4, 1.4) * lantern, rgb("c08030"), 0.6)
    moss = p.ellipse(48, 246, 16, 9)
    p.fill(moss, rgb("5aa840"))
    p.outline(OUTLINE, 2.2)
    return p


def stilt_hut() -> Paint:
    """A bamboo hut on tall stilts with a shaggy thatched roof, a rope ladder and a little porch."""
    p = Paint(380, 420)
    bamboo, bamboo_sh, bamboo_hi = rgb("d8c080"), rgb("9a8040"), rgb("fff0b0")
    for x in (70, 150, 230, 310):  # stilts
        stilt = p.tapered([(x, 418), (x, 250)], 13, 12)
        part(p, stilt, bamboo, bamboo_sh, bamboo_hi, ink=1.0, sd=(2, 0))
        for y in (300, 360):
            p.fill(p.tapered([(x - 7, y), (x + 7, y)], 2.4, 2.4), bamboo_sh)
    deck = p.poly(rounded_rect(40, 246, 340, 262, (4, 4, 4, 4)))
    part(p, deck, CORAL["TIMBER"], CORAL["TIMBER_SH"], CORAL["TIMBER_HI"], sd=(0, 2))
    wall = p.poly([(70, 150), (310, 150), (310, 248), (70, 248)])
    part(p, wall, bamboo, bamboo_sh, bamboo_hi, sd=(4, 0))
    for x in range(78, 310, 16):  # bamboo poles of the wall
        p.fill(p.tapered([(x, 152), (x, 246)], 1.6, 1.6) * wall, bamboo_sh, 0.6)
    door(p, 160, 220, 176, 248)
    win = p.poly(rounded_rect(240, 176, 290, 216, (4, 4, 4, 4)))
    part(p, win, CORAL["TIMBER"], CORAL["TIMBER_SH"], ink=1.0)
    p.fill(p.poly(rounded_rect(246, 182, 284, 210, (3, 3, 3, 3))), p.linear((0, 182), (0, 210), rgb("fff0b0"), rgb("e0a040")))
    thatch = p.poly(smooth_closed([(20, 168), (90, 90), (190, 40), (290, 90), (360, 168), (300, 160), (190, 164), (80, 160)], 8, 0.6))
    part(p, thatch, rgb("e8c060"), rgb("a87e30"), rgb("fff0a0"), sd=(0, 6), hd=(0, -3))
    for k in range(26):  # straw strands hanging over the edge
        x = 28 + k * 13
        y0 = 156 + abs(x - 190) * -0.03
        p.fill(p.tapered([(x, y0 - 30), (x + 2, y0 + 12 + (k % 3) * 4)], 2.2, 0.8), rgb("b08830"), 0.8)
    for k in range(3):
        y = 80 + k * 30
        p.fill(p.tapered(bezier((190 - (y - 40) * 1.5, y + 40), (150, y + 8), (230, y + 8), (190 + (y - 40) * 1.5, y + 40), 16), 2, 2) * thatch,
               rgb("a87e30"), 0.7)
    for k in range(6):  # rope ladder
        y = 268 + k * 24
        p.fill(p.tapered([(120, y), (146, y)], 3, 3), rgb("8a6a40"))
    for x in (120, 146):
        p.fill(p.tapered([(x, 262), (x, 410)], 2.4, 2.4), rgb("c8a878"))
    pennant(p, 190, 46, rgb("ff6a8a"))
    p.outline(OUTLINE, 2.4)
    return p


def tiki_lamp() -> Paint:
    """A tall bamboo torch with a flickering flame and a garland of flowers."""
    p = Paint(100, 260)
    pole = p.poly([(44, 258), (56, 258), (55, 70), (45, 70)])
    part(p, pole, rgb("e8c880"), rgb("a07a40"), rgb("fff0c0"), sd=(2, 0))
    for y in (110, 160, 210):
        p.fill(p.tapered([(43, y), (57, y)], 2.4, 2.4), rgb("7a5a30"))
    cup = p.poly(smooth_closed([(30, 52), (70, 52), (62, 78), (38, 78)], 4, 0.4))
    part(p, cup, rgb("8a5a30"), rgb("5a3a1a"), ink=1.0, sd=(1.5, 1.5))
    flame = p.poly(smooth_closed([(50, 4), (64, 30), (62, 50), (38, 50), (36, 30)], 6, 0.8))
    p.glow(flame, rgb("ffb040", 0.7), 22)
    p.fill(flame, p.linear((50, 4), (50, 50), rgb("fff4b0"), rgb("ff6a2a")))
    for k, col in enumerate((rgb("ff5a7a"), rgb("ffd04a"), rgb("ffffff"), rgb("ff8ad8"))):
        p.fill(p.ellipse(42 + k * 6, 92 + (k % 2) * 3, 5, 4.5), col)
    p.outline(OUTLINE, 2.2)
    return p


def _arch(p: Paint, cx: float, top: float, bot: float, half: float, lit: bool = True):
    """An arched window or doorway: a rectangle with a round top."""
    shape = p.poly([(cx - half, bot), (cx - half, top + half)] + [(cx - half * math.cos(a / 10 * math.pi), top + half - half * math.sin(a / 10 * math.pi)) for a in range(11)] + [(cx + half, bot)])
    return shape


def dome_house() -> Paint:
    """A Dunehaven house: thick sand-plaster walls, a teal dome, arched windows with carved
    shutters and a striped cloth over the door."""
    p = Paint(380, 380)
    wall_c, wall_sh, wall_hi = SAND["PLASTER"], SAND["PLASTER_SH"], SAND["PLASTER_HI"]
    dome_c, dome_sh, dome_hi = ROOFS["dome"]
    dome = p.ellipse(190, 168, 96, 92) * p.poly([(0, 0), (380, 0), (380, 170), (0, 170)])
    part(p, dome, dome_c, dome_sh, dome_hi, sd=(10, 4), hd=(-12, -8))
    for k in range(-2, 3):  # dome ribs
        p.fill(p.tapered(bezier((190 + k * 18, 76), (190 + k * 40, 100), (190 + k * 52, 140), (190 + k * 56, 168), 12), 2, 2) * dome, dome_sh, 0.5)
    spire = p.tapered([(190, 80), (190, 40)], 5, 2)
    part(p, spire, rgb("f8d060"), rgb("b08a2a"), ink=1.0)
    p.fill(p.ellipse(190, 40, 7, 7), rgb("f8d060"))
    body = p.poly(rounded_rect(40, 160, 340, 378, (16, 16, 0, 0)))
    part(p, body, wall_c, wall_sh, wall_hi, sd=(8, 0), hd=(-4, -3))
    for x in range(40, 341, 30):  # crenellated parapet
        p.fill(p.poly(rounded_rect(x, 150, x + 18, 166, (4, 4, 0, 0))), wall_c)
    p.fill(p.poly([(40, 164), (340, 164), (340, 172), (40, 172)]), wall_sh, 0.6)
    for k in range(9):  # plaster cracks and patches
        x, y = 60 + (k * 73) % 270, 190 + (k * 41) % 150
        p.fill(p.ellipse(x, y, 10, 5), wall_hi, 0.45)
    for cx in (92, 288):
        win = _arch(p, cx, 210, 278, 24)
        part(p, win, SAND["TIMBER"], SAND["TIMBER_SH"], ink=1.0)
        glass = _arch(p, cx, 216, 272, 18)
        p.fill(glass, p.linear((0, 216), (0, 272), rgb("ffe8a0"), rgb("e09a3a")))
        for k in range(3):
            p.fill(p.tapered([(cx - 18, 236 + k * 14), (cx + 18, 236 + k * 14)], 1.4, 1.4) * glass, SAND["TIMBER_SH"], 0.8)
        p.fill(p.poly(rounded_rect(cx - 30, 278, cx + 30, 286, (2, 2, 2, 2))), SAND["STONE_SH"])
    dw = _arch(p, 190, 250, 378, 36)
    p.fill(dw, rgb("3a2416"))
    cloth = _arch(p, 190, 252, 344, 34)
    for k in range(6):
        stripe = p.poly([(156 + k * 12, 230), (168 + k * 12, 230), (168 + k * 12, 350), (156 + k * 12, 350)]) * cloth
        p.fill(stripe, (rgb("c84a3a"), rgb("f8d060"), rgb("3aa8b0"))[k % 3])
    p.ink(dw, OUTLINE, 1.6)
    for x in (60, 320):  # little plant pots
        pot = p.poly(smooth_closed([(x - 14, 352), (x + 14, 352), (x + 10, 378), (x - 10, 378)], 4, 0.4))
        part(p, pot, rgb("d8784a"), rgb("9a4a2a"), ink=1.0)
        for a in (-0.6, 0, 0.6):
            p.fill(p.tapered([(x, 352), (x + math.sin(a) * 18, 326)], 4, 1), rgb("5aa840"))
    p.outline(OUTLINE, 2.4)
    return p


def windcatcher() -> Paint:
    """A tall square windcatcher tower with vents at the top and a long market banner."""
    p = Paint(200, 520)
    tower = p.poly(rounded_rect(50, 60, 150, 518, (6, 6, 0, 0)))
    part(p, tower, SAND["PLASTER"], SAND["PLASTER_SH"], SAND["PLASTER_HI"], sd=(6, 0))
    for k in range(3):
        vent = p.poly(rounded_rect(60 + k * 28, 80, 80 + k * 28, 150, (8, 8, 0, 0)))
        p.fill(vent, rgb("4a2e1e"))
        for y in (100, 116, 132):
            p.fill(p.tapered([(60 + k * 28, y), (80 + k * 28, y)], 2, 2) * vent, SAND["TIMBER"])
    cap = p.poly(rounded_rect(40, 44, 160, 66, (4, 4, 4, 4)))
    part(p, cap, SAND["STONE"], SAND["STONE_SH"], SAND["STONE_HI"])
    for y in (200, 330):
        p.fill(p.poly([(50, y), (150, y), (150, y + 8), (50, y + 8)]), SAND["PLASTER_SH"], 0.7)
    banner = p.poly([(70, 180), (130, 180), (130, 320), (100, 300), (70, 320)])
    part(p, banner, rgb("c84a3a"), rgb("8a2a22"), rgb("f08a6a"), ink=1.0, sd=(2, 0))
    p.fill(p.ellipse(100, 230, 14, 14), rgb("f8d060"))
    p.fill(p.ellipse(104, 226, 12, 12), rgb("c84a3a"))
    door(p, 76, 124, 430, 518)
    p.outline(OUTLINE, 2.4)
    return p


def market_tent() -> Paint:
    """A striped market tent on poles, with rugs, jars and a basket of dates out front."""
    p = Paint(400, 300)
    for x in (40, 360):
        pole = p.tapered([(x, 298), (x, 80)], 8, 7)
        part(p, pole, SAND["TIMBER"], SAND["TIMBER_SH"], SAND["TIMBER_HI"], ink=1.0)
    canopy = p.poly(smooth_closed([(20, 110), (200, 30), (380, 110), (340, 126), (300, 112), (260, 128), (220, 112),
                                   (180, 128), (140, 112), (100, 128), (60, 112)], 8, 0.5))
    for k in range(10):
        stripe = p.poly([(k * 40, 0), (k * 40 + 40, 0), (k * 40 + 40, 140), (k * 40, 140)]) * canopy
        p.fill(stripe, rgb("f4ead8") if k % 2 else rgb("3aa8b0"))
    p.fill(canopy * p.poly([(0, 90), (400, 90), (400, 140), (0, 140)]), rgb("000000"), 0.12)
    p.ink(canopy, OUTLINE, 1.6)
    back = p.poly([(48, 120), (352, 120), (352, 296), (48, 296)])
    p.fill(back, rgb("6a3a2a"), 0.55)
    rug = p.poly(rounded_rect(70, 150, 200, 290, (4, 4, 4, 4)))
    part(p, rug, rgb("c84a3a"), rgb("8a2a22"), ink=1.0)
    for k in range(4):
        p.fill(p.poly(rounded_rect(84, 164 + k * 30, 186, 172 + k * 30, (2, 2, 2, 2))), rgb("f8d060"), 0.9)
    counter = p.poly(rounded_rect(40, 230, 360, 298, (6, 6, 0, 0)))
    part(p, counter, SAND["TIMBER"], SAND["TIMBER_SH"], SAND["TIMBER_HI"], sd=(0, 3))
    for k, (x, col) in enumerate(((240, rgb("d8784a")), (282, rgb("3aa8b0")), (322, rgb("f8d060")))):
        jar = p.poly(smooth_closed([(x - 14, 230), (x - 18, 200), (x - 8, 186), (x + 8, 186), (x + 18, 200), (x + 14, 230)], 6, 0.6))
        part(p, jar, col, mix(col, rgb("000000"), 0.35), ink=1.0, sd=(2, 2))
    basket = p.ellipse(120, 232, 44, 14)
    for k in range(9):
        p.fill(p.ellipse(90 + k * 7, 222 + (k % 3) * 3, 6, 5), rgb("6a2a1a"))
    part(p, p.poly(rounded_rect(78, 228, 162, 250, (4, 4, 10, 10))), rgb("d8b070"), rgb("9a7a40"), ink=1.0)
    p.outline(OUTLINE, 2.4)
    return p


def brass_lantern() -> Paint:
    """A pierced brass lantern on an iron post, glowing warm through star-shaped holes."""
    p = Paint(100, 260)
    pole = p.poly([(46, 258), (54, 258), (54, 96), (46, 96)])
    part(p, pole, rgb("4a3a3a"), rgb("2a2020"), ink=1.0)
    p.fill(p.tapered(bezier((50, 100), (50, 80), (70, 80), (74, 72), 8), 3, 3), rgb("4a3a3a"))
    body = p.poly(smooth_closed([(50, 20), (70, 44), (68, 72), (50, 84), (32, 72), (30, 44)], 6, 0.6))
    p.glow(body, rgb("ffc060", 0.7), 22)
    part(p, body, rgb("e8b840"), rgb("9a6a18"), rgb("fff0a0"), ink=1.2, sd=(3, 2))
    for x, y in ((42, 46), (58, 46), (50, 58), (42, 70), (58, 70)):
        p.fill(p.ellipse(x, y, 3, 3), rgb("fff4c0"))
    p.fill(p.poly([(44, 22), (56, 22), (50, 8)]), rgb("9a6a18"))
    p.outline(OUTLINE, 2.2)
    return p


def _snowcap(p: Paint, pts: list, depth: float = 14) -> None:
    """A thick lip of snow along a roof edge, with a few icicles hanging under it."""
    cap = p.tapered(pts, depth, depth)
    part(p, cap, rgb("ffffff"), rgb("c8d8ec"), ink=1.1, sd=(0, 3))
    for k, (x, y) in enumerate(pts[1:-1:2]):
        ice = p.poly([(x - 4, y + depth / 2), (x + 4, y + depth / 2), (x, y + depth / 2 + 14 + (k % 3) * 6)])
        p.fill(ice, rgb("d8f4ff"))
        p.ink(ice, OUTLINE, 0.8, 0.6)


def chalet() -> Paint:
    """A Hollowfrost chalet: a steep A-frame of dark logs, a deep snow roof, a round window and a
    stone chimney with smoke."""
    p = Paint(360, 400)
    chim = p.poly(rounded_rect(236, 60, 276, 200, (4, 4, 0, 0)))
    part(p, chim, SNOW["STONE"], SNOW["STONE_SH"], SNOW["STONE_HI"], sd=(4, 0))
    for k in range(4):
        p.fill(p.blur_mask(p.ellipse(256 + k * 8, 40 - k * 14, 12 + k * 3, 9 + k * 2), 3), rgb("ffffff", 0.5 - k * 0.1))
    body = p.poly([(50, 398), (50, 230), (180, 110), (310, 230), (310, 398)])
    part(p, body, SNOW["TIMBER"], SNOW["TIMBER_SH"], SNOW["TIMBER_HI"], sd=(6, 0))
    for y in range(240, 398, 22):  # logs
        p.fill(p.tapered([(52, y), (308, y)], 2, 2) * body, SNOW["TIMBER_SH"], 0.7)
    win = p.ellipse(180, 200, 26, 26)
    part(p, win, SNOW["TIMBER_SH"], SNOW["TIMBER_SH"], ink=1.0)
    p.fill(p.ellipse(180, 200, 20, 20), p.linear((0, 180), (0, 220), rgb("ffe8a0"), rgb("e09a3a")))
    p.fill(p.tapered([(160, 200), (200, 200)], 2, 2), SNOW["TIMBER_SH"])
    p.fill(p.tapered([(180, 180), (180, 220)], 2, 2), SNOW["TIMBER_SH"])
    door(p, 150, 210, 300, 398)
    for x in (88, 272):
        w = p.poly(rounded_rect(x - 22, 280, x + 22, 330, (3, 3, 3, 3)))
        part(p, w, SNOW["TIMBER_SH"], SNOW["TIMBER_SH"], ink=1.0)
        p.fill(p.poly(rounded_rect(x - 17, 285, x + 17, 325, (2, 2, 2, 2))), p.linear((0, 285), (0, 325), rgb("ffe8a0"), rgb("e09a3a")))
    roof = p.poly([(10, 262), (180, 80), (350, 262), (322, 268), (180, 118), (38, 268)])
    part(p, roof, rgb("f4f8ff"), rgb("b8c8e0"), rgb("ffffff"), sd=(0, 4))
    _snowcap(p, [(10 + k * 17, 262 - k * 18.2) for k in range(11)], 12)
    _snowcap(p, [(180 + k * 17, 80 + k * 18.2) for k in range(11)], 12)
    p.fill(p.ellipse(180, 396, 170, 12), rgb("ffffff"))
    p.outline(OUTLINE, 2.4)
    return p


def fire_pit() -> Paint:
    """A ring of stones round a crackling campfire, logs to sit on, snow pushed back around it."""
    p = Paint(240, 140)
    p.fill(p.ellipse(120, 126, 116, 14), rgb("ffffff"))
    for d in (-1, 1):
        log = p.poly(rounded_rect(120 + d * 90 - 30, 108, 120 + d * 90 + 30, 128, (8, 8, 8, 8)))
        part(p, log, SNOW["TIMBER"], SNOW["TIMBER_SH"], SNOW["TIMBER_HI"], ink=1.0)
    flame = p.poly(smooth_closed([(120, 30), (140, 70), (146, 100), (120, 112), (94, 100), (100, 70)], 8, 0.8))
    p.glow(flame, rgb("ffb040", 0.7), 28)
    p.fill(flame, p.linear((120, 30), (120, 112), rgb("fff4b0"), rgb("ff5a2a")))
    inner = p.poly(smooth_closed([(120, 64), (132, 90), (120, 108), (108, 90)], 6, 0.8))
    p.fill(inner, rgb("fff8d0"))
    for k in range(7):
        x = 70 + k * 17
        stone = p.ellipse(x, 116, 11, 8)
        part(p, stone, SNOW["STONE"], SNOW["STONE_SH"], SNOW["STONE_HI"], ink=1.0)
    p.outline(OUTLINE, 2.2)
    return p


def frost_lamp() -> Paint:
    """A tall iron lamp post with a snow cap and a warm glass lantern."""
    p = Paint(100, 260)
    pole = p.poly([(46, 258), (54, 258), (54, 70), (46, 70)])
    part(p, pole, rgb("3a3a4a"), rgb("1e1e2a"), ink=1.0)
    box = p.poly(rounded_rect(30, 30, 70, 76, (4, 4, 4, 4)))
    p.glow(box, rgb("ffc870", 0.7), 22)
    part(p, box, rgb("3a3a4a"), rgb("1e1e2a"), ink=1.0)
    p.fill(p.poly(rounded_rect(35, 35, 65, 71, (2, 2, 2, 2))), p.linear((0, 35), (0, 71), rgb("fff0c0"), rgb("f0a040")))
    snow = p.ellipse(50, 28, 26, 8)
    part(p, snow, rgb("ffffff"), rgb("c8d8ec"), ink=1.0)
    p.outline(OUTLINE, 2.2)
    return p


PIECES = {
    "chalet": chalet, "fire_pit": fire_pit, "frost_lamp": frost_lamp,
    "snow_cottage": themed(SNOW, lambda: cottage("snowroof")), "snow_hall": themed(SNOW, lambda: hall("pinegreen")),
    "snow_shop": themed(SNOW, shop),
    "sand_house": themed(SAND, dome_house), "sand_cottage": themed(SAND, lambda: cottage("terracotta")),
    "sand_hall": themed(SAND, lambda: hall("dome")), "sand_shop": themed(SAND, shop),
    "windcatcher": windcatcher, "market_tent": market_tent, "brass_lantern": brass_lantern,
    "beach_cottage": themed(CORAL, lambda: cottage("coral")), "beach_cottage_aqua": themed(CORAL, lambda: cottage("aqua")),
    "beach_hall": themed(CORAL, lambda: hall("thatch")), "beach_shop": themed(CORAL, shop),
    "stilt_hut": stilt_hut, "tiki_lamp": tiki_lamp,
    "moss_cottage": themed(MOSS, lambda: cottage("moss")), "moss_cottage_bark": themed(MOSS, lambda: cottage("bark")),
    "moss_hall": themed(MOSS, lambda: hall("moss")), "moss_shop": themed(MOSS, shop),
    "toad_house": toad_house, "branch_lamp": branch_lamp,
    "cottage_teal": lambda: cottage("teal"), "cottage_rust": lambda: cottage("rust"), "hall": hall, "shop": shop,
    "lamp": lamp, "sign": sign, "ferry": ferry, "crystal_lamp": crystal_lamp,
    "glass_cottage": themed(PRISM, lambda: cottage("crystal")), "glass_cottage_lilac": themed(PRISM, lambda: cottage("lilac")),
    "glass_hall": themed(PRISM, lambda: hall("crystal")), "glass_shop": themed(PRISM, shop),
}

if __name__ == "__main__":
    import sys
    out = SPRITES / "town"
    out.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[1:]
    for name, make in PIECES.items():
        if wanted and name not in wanted:
            continue
        make().result().save(out / f"{name}.png", optimize=True)
        print("wrote", name)
    if not wanted or "portal" in wanted:
        write_sheet("portal", [portal(k).result() for k in range(6)], 6, {"swirl": {"frames": [0, 1, 2, 3, 4, 5], "fps": 10, "loop": True}})
