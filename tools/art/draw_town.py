"""Draws Windlight's buildings and street props in the smooth 2D style, plus the swirling portal
that links maps. Sprites are drawn at 4x and shown at 0.25, standing on their bottom edge.

  cottage_teal, cottage_rust  timber-and-plaster houses with curved tile roofs, a round window
                              that glows, a chimney and a kite pennant
  shop                        the general store: a stall with a striped awning and potions
  hall                        the windkeepers' hall (trainer): taller, with a big kite crest
  lamp                        a street lamp with a warm lantern
  sign                        a wooden signpost
  portal                      6 frames of a swirling ring of wind and light

Writes assets/sprites/town/<name>.png and assets/sprites/portal/portal.png + .json.
Run:  python3 tools/art/draw_town.py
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
         "plum": (rgb("7a4ab0"), rgb("4a2a74"), rgb("b08ae0"))}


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


def hall() -> Paint:
    p = Paint(440, 440)
    base = p.poly(rounded_rect(40, 380, 400, 436, (6, 6, 0, 0)))
    part(p, base, STONE, STONE_SH, STONE_HI, sd=(0, 3))
    wall = p.poly([(56, 170), (384, 170), (384, 382), (56, 382)])
    part(p, wall, rgb("e8e0f0"), rgb("bdb0cc"), rgb("fbf8ff"), sd=(4, 0))
    for x in (56, 140, 300, 384):
        col = p.tapered([(x, 170), (x, 382)], 14, 14)
        part(p, col, STONE, STONE_SH, STONE_HI, ink=1.0, sd=(2.5, 0))
    roof(p, 56, 384, 176, 40, ROOFS["plum"])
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
        p.fill(stripe, rgb("2f8f95"))
    for k in range(12):
        x = 32 + k * 27
        scallop = p.ellipse(x, 118, 14, 10)
        p.fill(scallop, rgb("2f8f95") if k % 2 == 0 else rgb("fbf3e1"))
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


if __name__ == "__main__":
    out = SPRITES / "town"
    out.mkdir(parents=True, exist_ok=True)
    for name, make in (("cottage_teal", lambda: cottage("teal")), ("cottage_rust", lambda: cottage("rust")),
                       ("hall", hall), ("shop", shop), ("lamp", lamp), ("sign", sign)):
        make().result().save(out / f"{name}.png", optimize=True)
        print("wrote", name)
    write_sheet("portal", [portal(k).result() for k in range(6)], 6, {"swirl": {"frames": [0, 1, 2, 3, 4, 5], "fps": 10, "loop": True}})
