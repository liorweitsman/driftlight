"""Draws item icons (96x96) in the same style as the characters: flat colours, soft cel shading,
line art on every part and a dark outline. Icons are shown at about 72 px in the inventory and
at scale 0.18 when an item lies on the ground.

Writes assets/items/<item id>.png.
Run:  python3 tools/art/draw_items.py
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

import draw_characters
from draw_characters import INK, OUTLINE, part
from paint import Paint, bezier, mix, rgb, smooth_closed

draw_characters.RICH = True  # icons get the richer four-tone shading, like the creatures

ROOT = Path(__file__).resolve().parents[2]
S = 96
GLASS, GLASS_SH = rgb("e8f4ff", 0.55), rgb("9fb8d8", 0.7)
CORK, CORK_SH, CORK_HI = rgb("b98352"), rgb("7d5232"), rgb("dcae7a")


def flask(liquid: tuple, liquid_sh: tuple, liquid_hi: tuple, label: tuple) -> Paint:
    """A round-bellied flask with a cork, a string tag and glowing liquid."""
    p = Paint(S, S)
    belly = p.ellipse(48, 60, 27, 25)
    neck = p.poly(smooth_closed([(39, 22), (57, 22), (58, 40), (38, 40)], 4, 0.3))
    glass = (belly + neck).clip(0, 1)
    p.fill(glass, GLASS)
    liquid_m = belly * p.poly([(0, 50), (S, 46), (S, S), (0, S)])
    p.fill(liquid_m, p.linear((0, 46), (0, 86), liquid_hi, liquid))
    p.shade_edge(liquid_m, 4, 4, liquid_sh, 0.95, soft=1.0)
    for x, y, r in ((40, 66, 2.6), (54, 74, 1.8), (58, 60, 1.4)):  # bubbles
        p.fill(p.ellipse(x, y, r, r), liquid_hi, 0.9)
    p.shade_edge(glass, 3, 2, GLASS_SH, 0.8)
    p.fill(p.ellipse(36, 52, 4, 9, -25), rgb("ffffff", 0.85))  # shine
    p.ink(glass, INK, 1.6)
    p.fill(p.ellipse(48, 22, 11, 3.4), mix(GLASS_SH, rgb("ffffff"), 0.3))
    cork = p.poly(smooth_closed([(40, 8), (56, 8), (55, 22), (41, 22)], 4, 0.4))
    part(p, cork, CORK, CORK_SH, CORK_HI, ink=1.4, sd=(2.4, 0), hd=(-1.6, 0))
    tag = p.poly(smooth_closed([(60, 30), (76, 34), (73, 48), (58, 44)], 4, 0.3))
    p.fill(p.tapered(bezier((54, 24), (60, 24), (62, 28), (64, 32), 6), 1.6, 1.6), rgb("efe0b4"))
    part(p, tag, label, mix(label, rgb("000000"), 0.3), mix(label, rgb("ffffff"), 0.4), ink=1.2, sd=(1.6, 1.6))
    p.outline(OUTLINE, 2.4)
    return p


def thread_spool() -> Paint:
    """A wooden spool wound with frayed kite-string, a loose end curling away."""
    p = Paint(S, S)
    for y in (22, 74):
        disc = p.ellipse(48, y, 30, 9)
        part(p, disc, rgb("c58a52"), rgb("8a5a32"), rgb("e8b47e"), ink=1.4, sd=(0, 2.4), hd=(0, -1.4))
    wound = p.poly(smooth_closed([(26, 24), (70, 24), (72, 48), (70, 72), (26, 72), (24, 48)], 6, 0.5))
    part(p, wound, rgb("f1e2b8"), rgb("c4ac78"), rgb("fff7dc"), ink=1.4, sd=(3, 0), hd=(-2, 0))
    for k in range(8):
        y = 28 + k * 5.6
        p.fill(p.tapered(bezier((27, y), (40, y + 2.6), (56, y + 2.6), (69, y), 10), 1.2, 1.2) * wound, rgb("b39a66"), 0.9)
    loose = p.tapered(bezier((68, 50), (84, 52), (82, 68), (88, 80), 16), 3.2, 1.6)
    part(p, loose, rgb("f1e2b8"), rgb("c4ac78"), ink=1.0, sd=(0, 1.4))
    for k in range(3):
        a = math.radians(70 + k * 25)
        p.fill(p.tapered([(88, 80), (88 + math.cos(a) * 6, 80 + math.sin(a) * 6)], 1.4, 0.5), rgb("c4ac78"))
    top = p.ellipse(48, 22, 9, 3)
    p.fill(top, rgb("4a2e1c"))
    p.outline(OUTLINE, 2.4)
    return p


def dust_pouch() -> Paint:
    """A little cloth pouch of grey dust that hums: tied with rope, motes rising from it."""
    p = Paint(S, S)
    bag = p.poly(smooth_closed([(30, 40), (48, 34), (66, 40), (76, 62), (68, 84), (48, 88), (28, 84), (20, 62)], 10))
    part(p, bag, rgb("c9bfe0"), rgb("8577ad"), rgb("f1ecff"), ink=1.4, sd=(4, 4), hd=(-2.4, -2.4))
    for x in (38, 54):
        p.fill(p.tapered(bezier((x, 44), (x - 3, 58), (x + 2, 70), (x - 1, 84), 10), 2.2, 0.6) * bag, rgb("4b4070"), 0.5)
    neck = p.poly(smooth_closed([(36, 26), (60, 26), (58, 40), (38, 40)], 6, 0.5))
    part(p, neck, rgb("b3a8d4"), rgb("8577ad"), ink=1.2, sd=(2, 0))
    rope = p.tapered([(34, 38), (48, 41), (62, 38)], 5, 5)
    part(p, rope, rgb("dcb877"), rgb("94703d"), rgb("f6dfa8"), ink=1.0, sd=(0, 1.6), hd=(0, -1))
    for x, y, r, a in ((44, 18, 3.2, 0.9), (54, 10, 2.4, 0.7), (38, 8, 1.8, 0.6)):
        mote = p.ellipse(x, y, r, r)
        p.glow(mote, rgb("9fe2ff", a), 3)
        p.fill(mote, rgb("f4fdff", a))
    p.outline(OUTLINE, 2.4)
    return p


def wisp_bead() -> Paint:
    """A glass bead with a curl of wind spinning inside it, on a loop of string."""
    p = Paint(S, S)
    p.fill(p.tapered(bezier((48, 10), (38, 4), (58, 4), (48, 26), 12), 2.2, 2.2), rgb("efe0b4"))
    bead = p.ellipse(48, 56, 28, 28)
    p.fill(bead, p.radial(42, 48, 34, rgb("f2fbff", 0.85), rgb("9fc4ef", 0.8)))
    for k, (r, w) in enumerate(((16, 5), (10, 4), (5, 3))):
        a0 = k * 1.3
        pts = [(48 + math.cos(a0 + u) * r * (1 - u / 9), 56 + math.sin(a0 + u) * r * (1 - u / 9)) for u in [i * 0.3 for i in range(18)]]
        p.fill(p.tapered(pts, w, 1) * bead, rgb("ffffff"), 0.9)
    p.shade_edge(bead, 3, 3, rgb("6f8fc8"), 0.7)
    p.fill(p.ellipse(38, 44, 6, 4, -30), rgb("ffffff", 0.9))
    p.ink(bead, INK, 1.6)
    cap = p.poly(smooth_closed([(40, 24), (56, 24), (56, 31), (40, 31)], 4, 0.4))
    part(p, cap, rgb("e8c46a"), rgb("a8822e"), rgb("fff0b0"), ink=1.2)
    p.outline(OUTLINE, 2.4)
    return p


def tuft_down() -> Paint:
    """A little bundle of dandelion seeds tied with a scrap of orange kite ribbon."""
    p = Paint(S, S)
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.32
        tip = (48 + math.cos(a) * 34, 60 + math.sin(a) * 40)
        p.fill(p.tapered([(48, 66), tip], 1.6, 1.0), rgb("c8c0a0"))
        puff = p.ellipse(tip[0], tip[1], 9, 8)
        p.fill(puff, rgb("ffffff"))
        p.ink(puff, INK, 1.0)
    bow = p.poly(smooth_closed([(36, 62), (48, 68), (60, 62), (58, 74), (48, 70), (38, 74)], 6, 0.6))
    part(p, bow, rgb("ff9a4a"), rgb("c0602a"), rgb("ffd0a0"), ink=1.2)
    p.fill(p.tapered(bezier((48, 70), (44, 80), (52, 84), (46, 92), 8), 3, 1.5), rgb("ff9a4a"))
    p.outline(OUTLINE, 2.4)
    return p


def geode_chip() -> Paint:
    """Half a cracked geode: grey rind outside, a nest of violet and teal crystals inside."""
    p = Paint(S, S)
    rind = p.ellipse(48, 56, 34, 28)
    part(p, rind, rgb("8e8aa0"), rgb("4a4660"), rgb("c8c4d8"), ink=1.4)
    hollow = p.ellipse(48, 54, 24, 18)
    p.fill(hollow, rgb("2a2040"))
    for k, (x, y, h, c) in enumerate(((34, 62, 14, "c890ff"), (44, 64, 20, "8ac8ff"), (54, 64, 18, "e8b0ff"), (63, 62, 12, "90f0e0"))):
        crystal = p.poly([(x - 4, y), (x - 2, y - h), (x + 1, y - h - 6), (x + 4, y - h), (x + 5, y)]) * hollow
        p.glow(crystal, rgb(c, 0.6), 2)
        part(p, crystal, rgb(c), mix(rgb(c), rgb("302050"), 0.45), mix(rgb(c), rgb("ffffff"), 0.6), ink=0.8)
    p.fill(p.ellipse(36, 40, 6, 3, -20), rgb("ffffff", 0.7))
    p.outline(OUTLINE, 2.4)
    return p


def warden_core() -> Paint:
    """The Prism Warden's heart: a glowing orb of aurora light in a cage of violet crystal."""
    p = Paint(S, S)
    orb = p.ellipse(48, 52, 24, 26)
    p.glow(orb, rgb("8ff0c8", 0.9), 10)
    p.fill(orb, p.radial(44, 46, 28, rgb("ffffff"), rgb("4ab890")))
    p.fill(p.ellipse(42, 44, 8, 12), rgb("e0b8ff"), 0.6)
    p.ink(orb, INK, 1.4)
    for x0, lean in ((28, -6), (48, 0), (68, 6)):
        spire = p.poly([(x0 - 6, 40), (x0 + lean, 10), (x0 + 6, 40)])
        p.fill(spire, p.linear((x0 - 6, 10), (x0 + 6, 40), rgb("f4feff"), rgb("8a7cc0")))
        p.ink(spire, INK, 1.2)
    p.outline(OUTLINE, 2.4)
    return p


def bark_chip() -> Paint:
    """A curl of mossy bark from a Mossling, with a tiny sprout still growing on it."""
    p = Paint(S, S)
    chip = p.poly(smooth_closed([(20, 70), (30, 40), (52, 26), (76, 30), (80, 52), (64, 78), (36, 84)], 8, 0.8))
    part(p, chip, rgb("9a7050"), rgb("5a3e28"), rgb("c8a07a"), ink=1.4, sd=(4, 4), hd=(-2.4, -2.4))
    for k in range(4):
        x = 32 + k * 12
        p.fill(p.tapered(bezier((x, 36 + k * 2), (x + 4, 50), (x + 2, 64), (x + 6, 78 - k * 3), 10), 2.0, 1.0) * chip, rgb("5a3e28"), 0.6)
    moss = p.poly(smooth_closed([(24, 64), (36, 52), (50, 58), (46, 76), (30, 80)], 6))
    part(p, moss * chip, rgb("6abf4a"), rgb("2f7a34"), rgb("b8f070"), ink=0.8, sd=(1.5, 2))
    p.fill(p.tapered([(60, 32), (62, 18)], 2.6, 2), rgb("4a9a3a"))
    for d in (-1, 1):
        part(p, p.ellipse(62 + d * 7, 16 - d * 2, 8, 4, d * 25), rgb("7ad050"), rgb("3a8a3a"), rgb("d8ff90"), ink=1.0, sd=(1, 1))
    p.outline(OUTLINE, 2.4)
    return p


def thorn_bristle() -> Paint:
    """A curved green-brown thorn from a Thornback's back, sharp enough to sew leather."""
    p = Paint(S, S)
    thorn = p.tapered(bezier((24, 80), (34, 50), (56, 28), (82, 14), 20), 18, 1.5)
    part(p, thorn, rgb("6a8a3a"), rgb("3a5a24"), rgb("c8e080"), ink=1.4, sd=(3, 3), hd=(-2, -2))
    p.fill(p.tapered(bezier((26, 74), (36, 50), (54, 32), (76, 18), 16), 2.4, 0.5), rgb("e8f8b0"), 0.7)
    base = p.ellipse(26, 80, 11, 7, -30)
    part(p, base, rgb("7a5a48"), rgb("4a3428"), ink=1.2, sd=(2, 2))
    p.outline(OUTLINE, 2.4)
    return p


def spore_jar() -> Paint:
    """A little stoppered jar of glowing spore dust."""
    p = Paint(S, S)
    jar = p.poly(smooth_closed([(34, 34), (62, 34), (72, 52), (70, 80), (48, 86), (26, 80), (24, 52)], 8))
    p.fill(jar, rgb("e8f4ff", 0.5))
    dust = p.poly(smooth_closed([(26, 58), (48, 52), (70, 58), (70, 80), (48, 86), (26, 80)], 8)) * jar
    p.glow(dust, rgb("e8ffa0", 0.6), 6)
    p.fill(dust, p.linear((0, 52), (0, 86), rgb("f8ffc8"), rgb("b8d860")))
    for x, y in ((38, 64), (52, 70), (60, 62), (44, 76)):
        p.fill(p.ellipse(x, y, 2.2, 2.2), rgb("ffffff", 0.9))
    p.shade_edge(jar, 3, 2, rgb("8aa0c0"), 0.6)
    p.ink(jar, INK, 1.4)
    cork = p.poly(smooth_closed([(36, 24), (60, 24), (60, 36), (36, 36)], 4, 0.4))
    part(p, cork, rgb("c8a07a"), rgb("8a6040"), ink=1.2, sd=(2, 1))
    p.outline(OUTLINE, 2.4)
    return p


def husk() -> Paint:
    """A hairy curl of coconut husk from a Nutling."""
    p = Paint(S, S)
    shell = p.poly(smooth_closed([(18, 70), (24, 44), (46, 26), (72, 28), (84, 50), (72, 76), (44, 84)], 8, 0.8))
    part(p, shell, rgb("a8744a"), rgb("5e3a22"), rgb("d8a878"), ink=1.4, sd=(4, 4), hd=(-2.4, -2.4))
    for k in range(10):
        a = -2.6 + k * 0.5
        p.fill(p.tapered([(52 + math.cos(a) * 12, 56 + math.sin(a) * 12), (52 + math.cos(a) * 34, 56 + math.sin(a) * 28)], 1.6, 0.8) * shell,
               rgb("5e3a22"), 0.6)
    inner = p.poly(smooth_closed([(36, 64), (48, 52), (66, 54), (64, 70), (46, 74)], 6))
    part(p, inner * shell, rgb("fff8ec"), rgb("e0d4c0"), ink=0.8, sd=(1, 1))
    p.outline(OUTLINE, 2.4)
    return p


def pincer() -> Paint:
    """A Snapclaw's red claw tip."""
    p = Paint(S, S)
    upper = p.poly(smooth_closed([(20, 70), (36, 40), (62, 18), (82, 22), (70, 36), (52, 54), (40, 72)], 8, 0.8))
    lower = p.poly(smooth_closed([(24, 76), (52, 64), (78, 56), (72, 70), (48, 84)], 8, 0.8))
    part(p, lower, rgb("e85a3a"), rgb("a8382a"), ink=1.3, sd=(3, 3))
    part(p, upper, rgb("f06a4a"), rgb("a8382a"), rgb("ffb090"), ink=1.4, sd=(4, 4), hd=(-2.4, -2.4))
    for x, y in ((44, 48), (56, 38), (36, 60)):
        p.fill(p.ellipse(x, y, 3, 2.4), rgb("ffd0b8"))
    p.outline(OUTLINE, 2.4)
    return p


def jelly() -> Paint:
    """A glowing drop of Jellybloom jelly."""
    p = Paint(S, S)
    drop = p.poly(smooth_closed([(50, 14), (70, 44), (76, 62), (66, 80), (50, 86), (34, 80), (24, 62), (30, 44)], 8, 0.8))
    p.glow(drop, rgb("ffa0d8", 0.6), 10)
    p.fill(drop, p.linear((50, 14), (50, 86), rgb("ffe0f4", 0.95), rgb("f070b0", 0.9)))
    p.fill(p.ellipse(40, 50, 7, 12, -20), rgb("ffffff", 0.75))
    for x, y in ((56, 64), (46, 72), (62, 52)):
        p.fill(p.ellipse(x, y, 2.4, 2.4), rgb("fff0a0"))
    p.ink(drop, rgb("6a2a5a"), 1.4)
    p.outline(OUTLINE, 2.4)
    return p


def scarab_shell() -> Paint:
    """A Scarabite's golden wing case with teal enamel spots."""
    p = Paint(S, S)
    shell = p.poly(smooth_closed([(50, 14), (74, 28), (80, 56), (66, 82), (50, 88), (34, 82), (20, 56), (26, 28)], 8, 0.8))
    part(p, shell, rgb("e8b840"), rgb("9a6a18"), rgb("fff0a0"), ink=1.4, sd=(4, 4), hd=(-2.4, -2.4))
    p.fill(p.tapered([(50, 16), (50, 86)], 2.2, 2.2) * shell, rgb("9a6a18"))
    for x, y in ((36, 42), (64, 42), (38, 64), (62, 64)):
        part(p, p.ellipse(x, y, 6, 5) * shell, rgb("3ac0b0"), rgb("1a7a70"), ink=0.8, sd=(1, 1))
    p.fill(p.ellipse(36, 28, 8, 4, -30), rgb("ffffff", 0.6))
    p.outline(OUTLINE, 2.4)
    return p


def cactus_flower() -> Paint:
    """A bright pink Cactling flower on a stub of green."""
    p = Paint(S, S)
    stub = p.poly(smooth_closed([(36, 90), (34, 66), (50, 58), (66, 66), (64, 90)], 6, 0.8))
    part(p, stub, rgb("7ac860"), rgb("2f7a40"), rgb("c8f090"), ink=1.2, sd=(2, 2))
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        petal = p.ellipse(50 + math.cos(a) * 16, 40 + math.sin(a) * 16, 13, 10, math.degrees(a))
        part(p, petal, rgb("ff7ab0"), rgb("c03a78"), rgb("ffd0e4"), ink=1.1, sd=(1.5, 1.5))
    part(p, p.ellipse(50, 40, 8, 8), rgb("ffe060"), rgb("c89a20"), ink=1.0, sd=(1, 1))
    p.outline(OUTLINE, 2.4)
    return p


def ray_scale() -> Paint:
    """A smooth, warm, sand-coloured Duneray scale with a ripple pattern."""
    p = Paint(S, S)
    scale = p.poly(smooth_closed([(50, 12), (78, 40), (70, 76), (50, 88), (30, 76), (22, 40)], 8, 0.8))
    p.glow(scale, rgb("ffc080", 0.4), 6)
    part(p, scale, rgb("f0c888"), rgb("a8783e"), rgb("fff0c8"), ink=1.4, sd=(4, 4), hd=(-2.4, -2.4))
    for k in range(4):
        y = 34 + k * 13
        p.fill(p.tapered(bezier((30, y), (42, y - 6), (58, y + 6), (70, y), 10), 1.8, 1.8) * scale, rgb("c89858"), 0.8)
    p.outline(OUTLINE, 2.4)
    return p


def tide_pearl() -> Paint:
    """The Tide Pearl: a big sea-blue pearl in a cupped shell, sent from Coralcove to Dunehaven."""
    p = Paint(S, S)
    shell = p.poly(smooth_closed([(14, 60), (30, 84), (50, 90), (70, 84), (86, 60), (50, 70)], 8, 0.8))
    part(p, shell, rgb("f8d8c8"), rgb("c08a7a"), rgb("fff4ec"), ink=1.3, sd=(3, 3))
    pearl = p.ellipse(50, 50, 20, 20)
    p.glow(pearl, rgb("a0f0ff", 0.6), 8)
    part(p, pearl, rgb("c8f4ff"), rgb("5aa8c8"), rgb("ffffff"), ink=1.3, sd=(4, 4), hd=(-4, -4))
    p.outline(OUTLINE, 2.4)
    return p


def snow_fluff() -> Paint:
    """A soft white tuft of Snowbun fluff."""
    p = Paint(S, S)
    fluff = sum(p.ellipse(50 + dx, 54 + dy, r, r * 0.9) for dx, dy, r in
                ((0, 0, 24), (-18, 6, 16), (18, 6, 16), (-8, -16, 15), (10, -14, 15), (0, 16, 16))).clip(0, 1)
    part(p, fluff, rgb("ffffff"), rgb("b8cce0"), rgb("ffffff"), ink=1.3, sd=(4, 4), hd=(-2, -2))
    p.fill(p.ellipse(40, 44, 6, 4), rgb("8ad0f8", 0.5))
    p.outline(OUTLINE, 2.4)
    return p


def ice_horn_shard() -> Paint:
    """A clear, curled chip of Icehorn horn."""
    p = Paint(S, S)
    horn = p.tapered(bezier((22, 80), (24, 30), (74, 14), (78, 48), 20), 16, 5)
    p.glow(horn, rgb("bff4ff", 0.6), 6)
    part(p, horn, rgb("d8f8ff"), rgb("6ab8e0"), rgb("ffffff"), ink=1.4, sd=(3, 3), hd=(-2, -2))
    for k in range(4):
        p.fill(p.tapered([(26 + k * 10, 66 - k * 12), (34 + k * 10, 70 - k * 12)], 1.6, 1.6) * horn, rgb("6ab8e0"), 0.6)
    p.outline(OUTLINE, 2.4)
    return p


def frost_crystal() -> Paint:
    """A perfect six-pointed ice crystal."""
    p = Paint(S, S)
    arms = np.zeros((p.H, p.W), np.float32)
    for k in range(6):
        a = k * math.pi / 3
        arms = np.maximum(arms, p.tapered([(50, 50), (50 + math.cos(a) * 36, 50 + math.sin(a) * 36)], 9, 3))
        for f in (0.5, 0.75):
            bx, by = 50 + math.cos(a) * 36 * f, 50 + math.sin(a) * 36 * f
            for d in (-1, 1):
                b = a + d * 0.9
                arms = np.maximum(arms, p.tapered([(bx, by), (bx + math.cos(b) * 10, by + math.sin(b) * 10)], 4, 1.5))
    p.glow(arms, rgb("bff4ff", 0.6), 8)
    part(p, arms, rgb("eafcff"), rgb("6ab8e0"), rgb("ffffff"), ink=1.2, sd=(2, 2))
    p.outline(OUTLINE, 2.2)
    return p


def compass() -> Paint:
    """Tamsin's star compass: a brass compass whose needle points at stolen light."""
    p = Paint(S, S)
    case = p.ellipse(50, 54, 34, 34)
    part(p, case, rgb("e8b840"), rgb("9a6a18"), rgb("fff0a0"), ink=1.4, sd=(4, 4), hd=(-3, -3))
    face = p.ellipse(50, 54, 26, 26)
    p.fill(face, p.linear((0, 28), (0, 80), rgb("2a3a7a"), rgb("1a2450")))
    for x, y in ((40, 44), (60, 64), (58, 40), (36, 62), (50, 34)):
        p.fill(p.ellipse(x, y, 1.6, 1.6), rgb("ffffff"))
    needle = p.poly([(50, 32), (55, 54), (50, 76), (45, 54)])
    p.glow(needle * p.poly([(0, 0), (100, 0), (100, 54), (0, 54)]), rgb("ffe080", 0.8), 6)
    p.fill(needle * p.poly([(0, 0), (100, 0), (100, 54), (0, 54)]), rgb("ffd060"))
    p.fill(needle * p.poly([(0, 54), (100, 54), (100, 100), (0, 100)]), rgb("c8d0e0"))
    part(p, p.ellipse(50, 18, 6, 5), rgb("e8b840"), rgb("9a6a18"), ink=1.0)
    p.outline(OUTLINE, 2.4)
    return p


def glass_shard() -> Paint:
    """A broken shard of glowing crystal, sharp edges catching the light."""
    p = Paint(S, S)
    pts = [(30, 82), (22, 46), (44, 12), (62, 20), (74, 56), (58, 86)]
    shard = p.poly(pts)
    p.glow(shard, rgb("9ff0ff", 0.5), 6)
    p.fill(shard, p.linear((22, 12), (74, 86), rgb("f4feff"), rgb("6ab8e0")))
    p.fill(p.poly([(44, 12), (62, 20), (74, 56), (50, 50)]), rgb("5a8ac8"), 0.5)
    p.fill(p.poly([(22, 46), (44, 12), (50, 50), (30, 82)]), rgb("ffffff"), 0.35)
    _shine(p, shard, (34, 60), (42, 26), 2.6)
    p.ink(shard, INK, 1.6)
    p.outline(OUTLINE, 2.4)
    return p


def dust_heap() -> Paint:
    """A small heap of rainbow-sparkling prism dust on a folded paper."""
    p = Paint(S, S)
    paper = p.poly(smooth_closed([(10, 74), (48, 62), (88, 72), (52, 88)], 5, 0.3))
    part(p, paper, rgb("f4eedc"), rgb("c8bc9a"), ink=1.2, sd=(0, 2))
    heap = p.poly(smooth_closed([(20, 74), (34, 52), (50, 40), (64, 50), (78, 72), (50, 80)], 8, 0.7))
    part(p, heap, rgb("e8dcff"), rgb("a898d8"), rgb("ffffff"), ink=1.2, sd=(2, 2))
    cols = (rgb("ffb8d8"), rgb("ffe8a8"), rgb("b8ffd8"), rgb("a8e0ff"), rgb("d0b8ff"))
    for k in range(14):
        x, y = 28 + (k * 37) % 46, 50 + (k * 23) % 26
        p.fill(p.ellipse(x, y, 2.4, 2.4) * heap, cols[k % 5])
    for x, y in ((30, 30), (62, 22), (74, 40)):  # twinkles
        star = p.poly([(x, y - 7), (x + 2, y - 2), (x + 7, y), (x + 2, y + 2), (x, y + 7), (x - 2, y + 2), (x - 7, y), (x - 2, y - 2)])
        p.glow(star, rgb("ffffff", 0.8), 3)
        p.fill(star, rgb("ffffff"))
    p.outline(OUTLINE, 2.4)
    return p


def letter() -> Paint:
    """A folded letter with a red wax seal stamped with a kite."""
    p = Paint(S, S)
    paper = p.poly([(12, 30), (84, 22), (88, 72), (16, 80)])
    part(p, paper, rgb("fbf3e1"), rgb("d8c9a8"), rgb("ffffff"), ink=1.4, sd=(2, 2))
    p.fill(p.line_mask([(12, 30), (52, 56), (84, 22)], 2.0), rgb("c4b494"))
    seal = p.ellipse(52, 54, 11, 11)
    part(p, seal, rgb("d0584c"), rgb("943a36"), rgb("f0948a"), ink=1.2, sd=(1.5, 1.5))
    p.fill(p.poly([(52, 47), (58, 54), (52, 61), (46, 54)]), rgb("f0c0a0"))
    p.outline(OUTLINE, 2.4)
    return p


def parcel() -> Paint:
    """A small box wrapped in sailcloth and tied with rope."""
    p = Paint(S, S)
    top = p.poly([(18, 34), (50, 22), (82, 34), (50, 46)])
    left = p.poly([(18, 34), (50, 46), (50, 82), (18, 68)])
    right = p.poly([(50, 46), (82, 34), (82, 68), (50, 82)])
    part(p, left, rgb("e8dcc0"), rgb("b8a888"), ink=1.2, sd=(0, 0))
    part(p, right, rgb("c8b894"), rgb("9a8a6a"), ink=1.2, sd=(0, 0))
    part(p, top, rgb("f4eedc"), rgb("d8c9a8"), rgb("ffffff"), ink=1.2, sd=(0, 1))
    for a, b in (((34, 28), (66, 40)), ((34, 40), (66, 28))):
        p.fill(p.line_mask([a, b], 2.6), rgb("b98352"))
    p.fill(p.line_mask([(34, 40), (34, 76)], 2.6), rgb("b98352"))
    p.fill(p.line_mask([(66, 40), (66, 76)], 2.6), rgb("9a6a3a"))
    p.fill(p.ellipse(50, 34, 6, 4), rgb("d8a06a"))
    p.outline(OUTLINE, 2.4)
    return p


def seed() -> Paint:
    """The Lighthouse Seed: a warm acorn-shaped seed with a soft golden glow and a little sprout."""
    p = Paint(S, S)
    body = p.ellipse(50, 58, 20, 24)
    p.glow(body, rgb("ffe08a"), 14, 0.55)
    part(p, body, rgb("e8a050"), rgb("a8602a"), rgb("ffe0a0"), ink=1.2, sd=(3, 3))
    p.fill(p.ellipse(44, 50, 5, 8), rgb("fff2c0", 0.7))
    cap = p.poly([(30, 44), (36, 34), (50, 30), (64, 34), (70, 44), (50, 40)])
    part(p, cap, rgb("8a5a34"), rgb("5a3820"), ink=1.2, sd=(0, 2))
    p.fill(p.tapered([(50, 32), (52, 20), (58, 14)], 3, 1.5), rgb("6ac84a"))
    leaf = p.ellipse(62, 14, 7, 3.5)
    p.fill(leaf, rgb("7ad85a"))
    p.outline(OUTLINE, 2.4)
    return p


def root() -> Paint:
    """The Humming Root: a twist of living root with a few glowing rootlets."""
    p = Paint(S, S)
    body = p.tapered(bezier((18, 70), (40, 40), (60, 70), (84, 30), 24), 16, 6)
    p.glow(body, rgb("bfffd0", 0.4), 6)
    part(p, body, rgb("9a7050"), rgb("5a3e28"), rgb("c8a07a"), ink=1.4, sd=(3, 3), hd=(-2, -2))
    for x0, y0, x1, y1 in ((30, 58, 24, 84), (52, 58, 58, 84), (70, 50, 80, 64)):
        r = p.tapered([(x0, y0), (x1, y1)], 3, 1)
        p.glow(r, rgb("bfffd0", 0.6), 4)
        p.fill(r, rgb("e8ffe0"))
    p.outline(OUTLINE, 2.4)
    return p


def crown() -> Paint:
    """The Wardenglass Crown: a band of violet glass topped with crystal spires and a green gem."""
    p = Paint(S, S)
    for k, (x, h, col) in enumerate(((22, 30, rgb("a8e4f4")), (36, 42, rgb("c8b8f4")), (50, 52, rgb("a8f0dc")),
                                     (64, 42, rgb("c8b8f4")), (78, 30, rgb("a8e4f4")))):
        spire = p.poly([(x - 8, 62), (x, 62 - h), (x + 8, 62)])
        p.glow(spire, col[:3] + (0.6,), 4)
        p.fill(spire, p.linear((x - 8, 62 - h), (x + 8, 62), rgb("f4feff"), col))
        p.ink(spire, INK, 1.2)
    band = p.poly(smooth_closed([(12, 58), (84, 58), (86, 78), (48, 84), (10, 78)], 6))
    part(p, band, rgb("6a5ca8"), rgb("3a3070"), rgb("b8acf0"), ink=1.4, sd=(2, 2))
    gem = p.ellipse(48, 70, 8, 7)
    p.glow(gem, rgb("8ff0c8", 0.9), 5)
    p.fill(gem, rgb("bfffe8"))
    p.ink(gem, INK, 1.0)
    p.outline(OUTLINE, 2.4)
    return p


def scroll(ribbon: tuple, ribbon_sh: tuple, seal: tuple, seal_hi: tuple) -> Paint:
    """A rolled parchment scroll lying slightly tilted: curled ends, a ribbon round its middle in
    the colour of the gear slot it's for, and a wax seal whose colour shows how likely it is to work."""
    p = Paint(S, S)
    sheet = p.poly([(18, 40), (76, 26), (80, 60), (22, 74)])
    part(p, sheet, rgb("f4e6c4"), rgb("cdb487"), rgb("fff6de"), ink=1.4, sd=(2, 2))
    for (x0, y0, x1, y1) in ((30, 44, 70, 35), (31, 52, 71, 43), (33, 60, 66, 52)):
        p.fill(p.line_mask([(x0, y0), (x1, y1)], 1.3), rgb("b8a070", 0.8))
    for cx, cy in ((19, 57), (79, 43)):
        roll = p.ellipse(cx, cy, 8, 19, angle=-14)
        part(p, roll, rgb("e8d4a8"), rgb("b89c68"), rgb("fff2d2"), ink=1.4, sd=(1, 1))
        p.fill(p.ellipse(cx, cy, 3.5, 9, angle=-14), rgb("a88a58"))
    band = p.poly([(44, 30), (54, 28), (59, 66), (49, 68)])
    part(p, band, ribbon, ribbon_sh, ink=1.2, sd=(0, 0))
    seal_mask = p.ellipse(52, 66, 10, 10)
    part(p, seal_mask, seal, mix(seal, rgb("000000"), 0.35), seal_hi, ink=1.2, sd=(1.5, 1.5))
    p.fill(p.poly([(52, 60), (57, 66), (52, 72), (47, 66)]), seal_hi)
    p.outline(OUTLINE, 2.4)
    return p


# Ribbon colours by slot, seal colours by chance (100% green, 60% blue, 10% gold).
SCROLL_RIBBONS = {"weapon": (rgb("d0584c"), rgb("8e3430")), "hat": (rgb("4a8ad8"), rgb("2a5698")),
                  "coat": (rgb("8a5ac8"), rgb("5a3690")), "gloves": (rgb("e0a03a"), rgb("a06a1e")),
                  "shoes": (rgb("4fb06a"), rgb("2e7444"))}
SCROLL_SEALS = {100: (rgb("6fd08a"), rgb("d8ffe0")), 60: (rgb("5aa8f0"), rgb("d8ecff")),
                10: (rgb("f0c040"), rgb("fff4c0"))}
SCROLLS = {f"scroll_{slot}_{chance}": (lambda r=ribbon, s=seal: scroll(r[0], r[1], s[0], s[1]))
           for slot, ribbon in SCROLL_RIBBONS.items() for chance, seal in SCROLL_SEALS.items()}


# ---------------------------------------------------------------- gear
STEEL, STEEL_SH, STEEL_HI = rgb("cfd8e6"), rgb("7f8ca6"), rgb("ffffff")


def _shine(p: Paint, mask, a: tuple, b: tuple, w: float = 1.6) -> None:
    p.fill(p.tapered([a, b], w, w * 0.4) * mask, rgb("ffffff", 0.85))


def _blade(p: Paint, hilt: tuple, deg: float, blade: tuple, blade_sh: tuple, guard: tuple, grip: tuple,
           length: float, width: float, glow: tuple | None = None, curve: float = 0.0, grip_len: float = 16,
           guard_len: float = 7) -> None:
    """One blade with its guard, grip and pommel, from `hilt` towards angle `deg` (0 = right, -90 = up)."""
    ang = math.radians(deg)
    ux, uy = math.cos(ang), math.sin(ang)  # along the blade
    nx, ny = -uy, ux                       # across it
    tip = (hilt[0] + ux * length, hilt[1] + uy * length)
    mid = (hilt[0] + ux * length * 0.55 + nx * curve, hilt[1] + uy * length * 0.55 + ny * curve)
    edge_a = [(hilt[0] + nx * width / 2, hilt[1] + ny * width / 2)]
    edge_b = [(hilt[0] - nx * width / 2, hilt[1] - ny * width / 2)]
    spine = bezier(hilt, mid, mid, tip, 16)
    left, right = [], []
    for i, (x, y) in enumerate(spine):
        w = width / 2 * (1 - (i / (len(spine) - 1)) ** 3)
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    blade_m = p.poly(edge_a + left + right[::-1] + edge_b)
    if glow is not None:
        p.glow(blade_m, glow, 4, 0.8)
    part(p, blade_m, blade, blade_sh, STEEL_HI, ink=1.3, sd=(2, 2), hd=(-1.4, -1.4))
    _shine(p, blade_m, (hilt[0] + ux * 10 + nx * 1.5, hilt[1] + uy * 10 + ny * 1.5),
           (hilt[0] + ux * length * 0.7 + nx * 1.5, hilt[1] + uy * length * 0.7 + ny * 1.5))
    gx, gy = nx * (width / 2 + guard_len), ny * (width / 2 + guard_len)
    guard_m = p.tapered([(hilt[0] + gx, hilt[1] + gy), (hilt[0] - gx, hilt[1] - gy)], 6, 6)
    part(p, guard_m, guard, mix(guard, rgb("000000"), 0.35), mix(guard, rgb("ffffff"), 0.4), ink=1.2)
    pommel_at = (hilt[0] - ux * grip_len, hilt[1] - uy * grip_len)
    grip_m = p.tapered([(hilt[0] - ux * 2, hilt[1] - uy * 2), pommel_at], 6, 5.4)
    part(p, grip_m, grip, mix(grip, rgb("000000"), 0.35), ink=1.2, sd=(1.4, 1.4))
    for k in range(int(grip_len // 5)):
        c = (hilt[0] - ux * (5 + k * 4), hilt[1] - uy * (5 + k * 4))
        p.fill(p.tapered([(c[0] + nx * 3, c[1] + ny * 3), (c[0] - nx * 3, c[1] - ny * 3)], 1.2, 1.2), INK, 0.6)
    pommel = p.ellipse(pommel_at[0] - ux * 2, pommel_at[1] - uy * 2, 4.6, 4.6)
    part(p, pommel, guard, mix(guard, rgb("000000"), 0.35), mix(guard, rgb("ffffff"), 0.4), ink=1.2)


def _star(p: Paint, cx: float, cy: float, r: float, points: int, spin: float, blade: tuple, blade_sh: tuple,
          hub: tuple, glow: tuple | None = None, ink: float = 1.2) -> None:
    """One throwing star: `points` curved, hooked blades round a ringed hub with a hole."""
    pts = []
    for k in range(points):
        a = spin + k * 2 * math.pi / points
        b = a + math.pi / points
        tip = (cx + math.cos(a) * r, cy + math.sin(a) * r)
        hook = (cx + math.cos(a - 0.22) * r * 0.62, cy + math.sin(a - 0.22) * r * 0.62)
        notch = (cx + math.cos(b) * r * 0.3, cy + math.sin(b) * r * 0.3)
        pts += [hook, tip, notch]
    body = p.poly(smooth_closed(pts, 4, 0.18))
    if glow is not None:
        p.glow(body, glow, max(3.0, r * 0.18), 0.9)
    part(p, body, blade, blade_sh, STEEL_HI, ink=ink, sd=(r * 0.05, r * 0.05), hd=(-r * 0.04, -r * 0.04))
    for k in range(points):  # a bright edge along each blade
        a = spin + k * 2 * math.pi / points
        _shine(p, body, (cx + math.cos(a + 0.25) * r * 0.32, cy + math.sin(a + 0.25) * r * 0.32),
               (cx + math.cos(a + 0.05) * r * 0.8, cy + math.sin(a + 0.05) * r * 0.8), max(1.0, r * 0.05))
    ring = p.ellipse(cx, cy, r * 0.3, r * 0.3)
    part(p, ring, hub, mix(hub, rgb("000000"), 0.4), mix(hub, rgb("ffffff"), 0.45), ink=ink)
    hole = p.ellipse(cx, cy, r * 0.12, r * 0.12)
    p.fill(hole, rgb("1a1830"))


def stars(blade: tuple, blade_sh: tuple, hub: tuple, points: int = 4, glow: tuple | None = None) -> Paint:
    """A small stack of throwing stars: two behind, one in front."""
    p = Paint(S, S)
    _star(p, 30, 34, 20, points, 0.5, mix(blade, rgb("000000"), 0.15), blade_sh, hub, glow)
    _star(p, 66, 32, 19, points, 0.2, mix(blade, rgb("000000"), 0.1), blade_sh, hub, glow)
    _star(p, 48, 60, 30, points, 0.9, blade, blade_sh, hub, glow, ink=1.4)
    p.outline(OUTLINE, 2.4)
    return p


def star_thrown(blade: tuple, blade_sh: tuple, hub: tuple, points: int = 4, glow: tuple | None = None) -> Paint:
    """One star in flight (64x64, shown at a quarter size): it spins in the game."""
    p = Paint(64, 64)
    _star(p, 32, 32, 24, points, 0.3, blade, blade_sh, hub, glow, ink=1.6)
    p.outline(OUTLINE, 2.6)
    return p


# Throwing stars for Thieves: id -> (blade, blade shade, hub, points, glow). Keep the ids in step with
# tools/data/build_stars.py.
STARS = {
    "tinwhirl_stars": (rgb("c9ccd4"), rgb("6f7686"), rgb("b98352"), 4, None),
    "gullfeather_stars": (rgb("eef4fa"), rgb("7f9cc0"), rgb("4a6a9a"), 4, None),
    "ember_stars": (rgb("ffb35a"), rgb("b5401f"), rgb("6a2a1a"), 4, rgb("ff7a2a", 0.7)),
    "rime_stars": (rgb("d8f6ff"), rgb("5aa6d0"), rgb("2a5a8a"), 6, rgb("9fe8ff", 0.7)),
    "spark_stars": (rgb("fff2a0"), rgb("c49a2a"), rgb("4a3a8a"), 5, rgb("fff07a", 0.7)),
    "galesteel_stars": (STEEL, STEEL_SH, rgb("e8c46a"), 5, None),
    "cinderheart_stars": (rgb("ff8a4a"), rgb("8a1f1a"), rgb("2a1a1a"), 6, rgb("ff4a1a", 0.8)),
    "glacier_stars": (rgb("f4feff"), rgb("4a8ac0"), rgb("bff4ff"), 6, rgb("7fd8ff", 0.8)),
    "thunderwing_stars": (rgb("fff8d0"), rgb("8a6ad0"), rgb("ffd84a"), 5, rgb("c8a8ff", 0.8)),
}


def sword(blade: tuple, blade_sh: tuple, guard: tuple, grip: tuple, length: float = 62, width: float = 9,
          glow: tuple | None = None, curve: float = 0.0) -> Paint:
    """A sword lying diagonally, tip at the upper right. `curve` bends it into a sabre."""
    p = Paint(S, S)
    _blade(p, (26, 70), -45, blade, blade_sh, guard, grip, length, width, glow, curve, guard_len=width / 2 + 7)
    p.outline(OUTLINE, 2.4)
    return p


def daggers(blade: tuple, blade_sh: tuple, guard: tuple, grip: tuple, length: float = 52, width: float = 10,
            glow: tuple | None = None, curve: float = 0.0) -> Paint:
    """A crossed pair of daggers (the Thief's weapons), tips up. `curve` bends them into kris or fangs."""
    p = Paint(S, S)
    _blade(p, (75, 78), -130, blade, blade_sh, guard, grip, length, width, glow, -curve, grip_len=13, guard_len=5)
    _blade(p, (21, 78), -50, blade, blade_sh, guard, grip, length, width, glow, curve, grip_len=13, guard_len=5)
    p.outline(OUTLINE, 2.4)
    return p


def brush(handle: tuple, bristle: tuple, glow: tuple) -> Paint:
    """A calligraphy brush, glowing at the tip with ink-light."""
    p = Paint(S, S)
    shaft = p.tapered([(22, 78), (62, 36)], 7.4, 6.4)
    part(p, shaft, handle, mix(handle, rgb("000000"), 0.35), mix(handle, rgb("ffffff"), 0.35), ink=1.2)
    for t in (0.25, 0.5):
        c = (22 + 40 * t, 78 - 42 * t)
        p.fill(p.tapered([(c[0] - 3, c[1] - 3), (c[0] + 3, c[1] + 3)], 1.6, 1.6), INK, 0.5)
    ferrule = p.tapered([(60, 38), (67, 31)], 9, 9)
    part(p, ferrule, rgb("e8c46a"), rgb("a8822e"), rgb("fff0b0"), ink=1.2)
    tuft = p.poly(smooth_closed([(60, 26), (72, 36), (82, 24), (90, 8), (72, 14)], 8, 0.8))
    p.glow(tuft, glow, 5, 0.9)
    part(p, tuft, bristle, mix(bristle, rgb("000000"), 0.4), mix(bristle, rgb("ffffff"), 0.5), ink=1.2)
    tassel = p.tapered(bezier((22, 78), (18, 84), (22, 88), (16, 92), 10), 2.4, 1.2)
    p.fill(tassel, rgb("d8504a"))
    p.outline(OUTLINE, 2.4)
    return p


def bow(wood: tuple, wood_sh: tuple, string: tuple, wrap: tuple) -> Paint:
    """A recurve bow standing upright with a kite-tail ribbon."""
    p = Paint(S, S)
    limb = bezier((40, 8), (78, 22), (78, 74), (40, 88), 30)
    pts = [(x, y) for x, y in limb]
    lim = p.tapered(pts[:16], 4.0, 8.0) + p.tapered(pts[14:], 8.0, 4.0)
    lim = lim.clip(0, 1)
    part(p, lim, wood, wood_sh, mix(wood, rgb("ffffff"), 0.35), ink=1.2, sd=(1.8, 0), hd=(-1.2, 0))
    for end, d in (((40, 8), (-5, -3)), ((40, 88), (-5, 3))):
        p.fill(p.tapered([end, (end[0] + d[0], end[1] + d[1])], 4, 2.4), wood_sh)
    p.fill(p.tapered([(39, 9), (39, 87)], 1.4, 1.4), string)
    grip = p.tapered([(70, 40), (70, 56)], 9, 9)
    part(p, grip, wrap, mix(wrap, rgb("000000"), 0.35), mix(wrap, rgb("ffffff"), 0.3), ink=1.1)
    ribbon = p.tapered(bezier((72, 54), (82, 62), (76, 72), (86, 82), 14), 4, 1.5)
    p.fill(ribbon, rgb("e85a5a"))
    p.outline(OUTLINE, 2.4)
    return p


def cap(cloth: tuple, cloth_sh: tuple, band: tuple, feather: tuple | None = None) -> Paint:
    """A soft cap with a short brim; an optional long feather."""
    p = Paint(S, S)
    crown = p.poly(smooth_closed([(20, 62), (26, 36), (48, 24), (72, 32), (80, 58), (50, 66)], 8, 0.9))
    part(p, crown, cloth, cloth_sh, mix(cloth, rgb("ffffff"), 0.35), ink=1.3, sd=(3, 3))
    brim = p.poly(smooth_closed([(12, 66), (48, 58), (86, 62), (78, 74), (48, 72), (16, 74)], 6, 0.8))
    part(p, brim, mix(cloth, rgb("000000"), 0.15), cloth_sh, ink=1.3, sd=(0, 2.4))
    b = p.poly(smooth_closed([(21, 60), (50, 55), (79, 58), (79, 64), (50, 62), (21, 66)], 4, 0.6)) * crown
    p.fill(b, band)
    p.fill(p.ellipse(48, 25, 4, 3), band)
    if feather is not None:  # tucked into the band, sweeping up and back
        f = p.tapered(bezier((70, 58), (82, 40), (78, 22), (90, 8), 18), 9, 2)
        part(p, f, feather, mix(feather, rgb("000000"), 0.3), mix(feather, rgb("ffffff"), 0.5), ink=1.1)
        p.fill(p.tapered(bezier((70, 58), (82, 40), (78, 22), (89, 9), 18), 1.2, 0.4), mix(feather, rgb("000000"), 0.45))
    p.outline(OUTLINE, 2.4)
    return p


def coat(cloth: tuple, cloth_sh: tuple, trim: tuple, long: bool = False, buttons: tuple = rgb("e8c46a")) -> Paint:
    """A jacket seen from the front, sleeves out a little."""
    p = Paint(S, S)
    bottom = 90 if long else 80
    body = p.poly(smooth_closed([(32, 16), (48, 22), (64, 16), (72, 30), (70, bottom), (48, bottom + 2),
                                 (26, bottom), (24, 30)], 6, 0.5))
    sl = p.poly(smooth_closed([(28, 18), (14, 40), (10, 66), (20, 68), (26, 44)], 6, 0.6))
    sr = p.poly(smooth_closed([(68, 18), (82, 40), (86, 66), (76, 68), (70, 44)], 6, 0.6))
    for s in (sl, sr):
        part(p, s, cloth, cloth_sh, mix(cloth, rgb("ffffff"), 0.3), ink=1.3, sd=(2.4, 2.4))
    part(p, body, cloth, cloth_sh, mix(cloth, rgb("ffffff"), 0.3), ink=1.3, sd=(3, 3))
    lapel_l = p.poly([(34, 16), (48, 22), (46, 46), (36, 30)])
    lapel_r = p.poly([(62, 16), (48, 22), (50, 46), (60, 30)])
    for l in (lapel_l, lapel_r):
        part(p, l, trim, mix(trim, rgb("000000"), 0.3), ink=1.1, sd=(1.4, 1.4))
    p.fill(p.tapered([(48, 46), (48, bottom)], 1.4, 1.4), INK, 0.7)
    for y in range(52, bottom - 4, 10):
        p.fill(p.ellipse(52, y, 2.2, 2.2), buttons)
    hem = p.poly([(24, bottom - 6), (72, bottom - 6), (72, bottom + 4), (24, bottom + 4)]) * body
    p.fill(hem, trim)
    for cx in (14, 82):
        cuff = p.ellipse(cx + (1 if cx < 48 else -1), 65, 6, 3.4) * (sl + sr).clip(0, 1)
        p.fill(cuff, trim)
    p.outline(OUTLINE, 2.4)
    return p


def gloves(leather: tuple, leather_sh: tuple, cuff: tuple) -> Paint:
    """A pair of gloves, one overlapping the other."""
    p = Paint(S, S)
    for ox, flip in ((-12, 1), (12, -1)):
        def X(x: float) -> float:
            return 48 + ox + (x - 48) * flip
        palm = p.poly(smooth_closed([(X(36), 36), (X(56), 34), (X(60), 60), (X(52), 74), (X(38), 74), (X(34), 58)], 6, 0.7))
        thumb = p.tapered(bezier((X(36), 52), (X(26), 48), (X(24), 40), (X(26), 34), 10), 9, 7)
        fingers = sum(p.tapered([(X(x), 38), (X(x + 1), 16 + abs(x - 47) * 0.6)], 7.4, 6.6)
                      for x in (40, 46, 52, 57)).clip(0, 1)
        g = (palm + thumb + fingers).clip(0, 1)
        part(p, g, leather, leather_sh, mix(leather, rgb("ffffff"), 0.3), ink=1.2, sd=(2.4, 2.4))
        c = p.poly(smooth_closed([(X(36), 70), (X(54), 70), (X(56), 84), (X(34), 84)], 4, 0.4))
        part(p, c, cuff, mix(cuff, rgb("000000"), 0.3), mix(cuff, rgb("ffffff"), 0.3), ink=1.2)
    p.outline(OUTLINE, 2.4)
    return p


def boots(leather: tuple, leather_sh: tuple, sole: tuple, wing: tuple | None = None) -> Paint:
    """A pair of boots, the back one a little higher; optional little wings at the heels."""
    p = Paint(S, S)
    for ox, oy in ((10, -8), (-8, 6)):
        def P(x: float, y: float) -> tuple:
            return (x + ox, y + oy)
        shaft = p.poly(smooth_closed([P(32, 22), P(52, 22), P(54, 60), P(70, 66), P(74, 76), P(30, 78)], 6, 0.5))
        if wing is not None:
            w = p.poly(smooth_closed([P(32, 40), P(14, 30), P(18, 42), P(10, 46), P(28, 52)], 6, 0.7))
            part(p, w, wing, mix(wing, rgb("000000"), 0.25), rgb("ffffff"), ink=1.0)
        part(p, shaft, leather, leather_sh, mix(leather, rgb("ffffff"), 0.3), ink=1.3, sd=(2.4, 2.4))
        s = p.poly(smooth_closed([P(28, 74), P(76, 72), P(76, 82), P(28, 82)], 4, 0.5))
        part(p, s, sole, mix(sole, rgb("000000"), 0.35), ink=1.2)
        top = p.poly(smooth_closed([P(30, 20), P(54, 20), P(54, 30), P(30, 30)], 4, 0.5))
        part(p, top, mix(leather, rgb("ffffff"), 0.2), leather_sh, ink=1.2)
    p.outline(OUTLINE, 2.4)
    return p


GEAR = {
    "driftwood_sword": lambda: sword(rgb("d8c09a"), rgb("9a7a52"), rgb("8a5a32"), rgb("5a3a24"), width=10),
    "driftwood_shivs": lambda: daggers(rgb("d8b888"), rgb("8a6a44"), rgb("8a6a44"), rgb("5a3a2a"), width=9),
    "tern_talon_daggers": lambda: daggers(rgb("dff2ff"), rgb("7fa6cf"), rgb("5bc0e8"), rgb("2a4a7a"), curve=6),
    "gullwing_daggers": lambda: daggers(STEEL, STEEL_SH, rgb("f4f4f0"), rgb("4a6a9a"), curve=3),
    "squall_fangs": lambda: daggers(rgb("c8d0e0"), rgb("5a6a88"), rgb("e8c46a"), rgb("2a3450"), curve=7,
                                    glow=rgb("9ad8ff", 0.5)),
    "shardglass_shivs": lambda: daggers(rgb("e8fbff"), rgb("6ab8e0"), rgb("a88ad8"), rgb("3a3460"), width=9),
    "heartshard_fangs": lambda: daggers(rgb("e8fbff"), rgb("6ab8e0"), rgb("ff9ad8"), rgb("2a2450"), length=56,
                                        width=11, glow=rgb("8ff0c8", 0.6)),
    "bramble_shivs": lambda: daggers(rgb("6a7068"), rgb("2a302a"), rgb("4a7a3a"), rgb("5a3a2a")),
    "thornfang_daggers": lambda: daggers(rgb("e0e4d8"), rgb("7a8a6a"), rgb("8a4a2a"), rgb("3a5a2a"), curve=8),
    "coral_kris": lambda: daggers(rgb("e8f4ff"), rgb("8aa8c8"), rgb("f08a9a"), rgb("6a4a3a"), curve=5),
    "undertow_fangs": lambda: daggers(rgb("8ac0f0"), rgb("2a5a9a"), rgb("e8c46a"), rgb("1a2a4a"), curve=7,
                                      glow=rgb("5ac8f0", 0.5)),
    "sandviper_kris": lambda: daggers(rgb("f0e8d0"), rgb("a8946a"), rgb("e8b048"), rgb("6a3a2a"), curve=6),
    "mirage_fangs": lambda: daggers(rgb("fff4d8"), rgb("d0a060"), rgb("f07a4a"), rgb("4a2a3a"), curve=8,
                                    glow=rgb("ffd890", 0.5)),
    "icicle_shivs": lambda: daggers(rgb("f4feff"), rgb("8ac8f0"), rgb("bff4ff"), rgb("6a5a4a")),
    "frostbite_fangs": lambda: daggers(rgb("e0f4ff"), rgb("5a9ad8"), rgb("c8d8f0"), rgb("2a3a5a"), curve=7,
                                       glow=rgb("bff4ff", 0.6)),
    "gale_saber": lambda: sword(rgb("dff2ff"), rgb("7fa6cf"), rgb("5bc0e8"), rgb("2a4a7a"), width=8, curve=7,
                               glow=rgb("9fe2ff", 0.8)),
    "anchor_broadsword": lambda: sword(STEEL, STEEL_SH, rgb("c49a48"), rgb("6a3a2a"), length=64, width=19),
    "reed_brush": lambda: brush(rgb("b98a52"), rgb("3a4a8a"), rgb("9fb4ff", 0.9)),
    "willow_bow": lambda: bow(rgb("c89a5a"), rgb("8a6232"), rgb("f2ecd8"), rgb("4a7a5a")),
    "sailcloth_cap": lambda: cap(rgb("e9e2cc"), rgb("b3a888"), rgb("3a7ab0")),
    "tern_feather_hat": lambda: cap(rgb("3a6aa8"), rgb("23426e"), rgb("e8c46a"), feather=rgb("f4f4f8")),
    "patched_vest": lambda: coat(rgb("a8885a"), rgb("6e5636"), rgb("d8c49a"), buttons=rgb("6e5636")),
    "stormweave_coat": lambda: coat(rgb("4a3a8a"), rgb("2a2058"), rgb("9fe2ff"), long=True),
    "rope_gloves": lambda: gloves(rgb("c49a68"), rgb("86643e"), rgb("e9dcb8")),
    "kelp_boots": lambda: boots(rgb("4f8a5a"), rgb("2f5a3a"), rgb("6a5038")),
    "windstep_boots": lambda: boots(rgb("f0e6c8"), rgb("b4a47a"), rgb("e8a43a"), wing=rgb("ffffff")),
    # Glass Reach
    "prism_edge": lambda: sword(rgb("e8fbff"), rgb("6ab8e0"), rgb("a88ad8"), rgb("3a3460"), width=11),
    "aurora_blade": lambda: sword(rgb("d8fff4"), rgb("6ad8c8"), rgb("ffd04a"), rgb("5a3a8a"), length=66, width=13,
                                  glow=rgb("8af0e0", 0.8), curve=4),
    "shardglass_brush": lambda: brush(rgb("8a80aa"), rgb("6ad8c8"), rgb("bff4ff", 0.9)),
    "lumen_bow": lambda: bow(rgb("d8d0ec"), rgb("8a80aa"), rgb("bff4ff"), rgb("8a5ac8")),
    "glasswing_hood": lambda: cap(rgb("a8e4f4"), rgb("5a8ac8"), rgb("a88ad8")),
    "halo_circlet": lambda: cap(rgb("f4f0ff"), rgb("bfb2dc"), rgb("ffd04a"), feather=rgb("bff4ff")),
    "prism_mail": lambda: coat(rgb("8a7cc0"), rgb("4e4488"), rgb("a8e4f4"), buttons=rgb("bff4ff")),
    "crystal_gauntlets": lambda: gloves(rgb("9fe0f0"), rgb("5aa8c8"), rgb("a88ad8")),
    "glassstep_boots": lambda: boots(rgb("a88ad8"), rgb("6a4ea0"), rgb("d8d0ec")),
    "sailmaker_mitts": lambda: gloves(rgb("e9e2cc"), rgb("b3a888"), rgb("8a5a32")),
    "gull_bandana": lambda: cap(rgb("7ac4ec"), rgb("3a7ab0"), rgb("f4f4f8")),
    "tidecloth_tunic": lambda: coat(rgb("5aa88a"), rgb("2f6a54"), rgb("e9e2cc")),
    "driftwalker_sandals": lambda: boots(rgb("d8b07a"), rgb("9a7a52"), rgb("6a5038")),
    "gustgrip_gloves": lambda: gloves(rgb("5bc0e8"), rgb("2a6a9a"), rgb("f4f4f8")),
    "tidebreaker": lambda: sword(rgb("c8fff0"), rgb("4aa890"), rgb("e8c46a"), rgb("2a4a5a"), length=64, width=17),
    "stormcaller_brush": lambda: brush(rgb("4a5a8a"), rgb("2a3a6a"), rgb("ffe68a", 0.9)),
    "seawind_longbow": lambda: bow(rgb("f0e6c8"), rgb("b4a47a"), rgb("f2ecd8"), rgb("3a7ab0")),
    "glassweave_gloves": lambda: gloves(rgb("d8d0ec"), rgb("8a80aa"), rgb("a8e4f4")),
    "shardcloth_robe": lambda: coat(rgb("6a8ac8"), rgb("3a4e88"), rgb("bff4ff"), long=True, buttons=rgb("a8e4f4")),
    "prism_visor": lambda: cap(rgb("bff4ff"), rgb("6ab8e0"), rgb("a88ad8")),
    "aurora_striders": lambda: boots(rgb("6ad8a8"), rgb("2f8a6a"), rgb("5a3a8a"), wing=rgb("bff4ff")),
    "mothsilk_gloves": lambda: gloves(rgb("f0d8ff"), rgb("a88ad8"), rgb("ffd04a")),
    "aurora_mantle": lambda: coat(rgb("3a6a7a"), rgb("1f3a4a"), rgb("8ff0c8"), long=True, buttons=rgb("ffd04a")),
    "wardenglass_crown": lambda: crown(),
    "warden_edge": lambda: sword(rgb("e8fbff"), rgb("6ab8e0"), rgb("6a5ca8"), rgb("2a2450"), length=68, width=16),
    "aurora_quill": lambda: brush(rgb("6a5ca8"), rgb("6ad8a8"), rgb("8ff0c8", 0.95)),
    "heartglass_bow": lambda: bow(rgb("b8acf0"), rgb("6a5ca8"), rgb("8ff0c8"), rgb("ff9ad8")),
    # Deepwood
    "mossbark_blade": lambda: sword(rgb("d8e8c8"), rgb("8aa070"), rgb("6a8a3a"), rgb("5a3e28")),
    "thornheart_greatsword": lambda: sword(rgb("c8e0a0"), rgb("5a7a3a"), rgb("8a5a3a"), rgb("3a2a1c"), length=68, width=15),
    "briarwood_brush": lambda: brush(rgb("7a5a38"), rgb("6ac84a"), rgb("b8f070", 0.9)),
    "spore_quill": lambda: brush(rgb("a088c0"), rgb("e8d0f0"), rgb("f8ffc8", 0.95)),
    "yewheart_bow": lambda: bow(rgb("9a7050"), rgb("5a3e28"), rgb("e8f0c8"), rgb("6ac84a")),
    "elderbranch_bow": lambda: bow(rgb("6a5a40"), rgb("3a3224"), rgb("bfffd0"), rgb("f8e080")),
    "acorn_helm": lambda: cap(rgb("b08050"), rgb("6a4828"), rgb("6a8a3a")),
    "leafcrown_hood": lambda: cap(rgb("4a9a44"), rgb("2a6a34"), rgb("f8e080"), feather=rgb("a8e070")),
    "barkplate_vest": lambda: coat(rgb("8a6a48"), rgb("4e3820"), rgb("6ac84a")),
    "mossweave_cloak": lambda: coat(rgb("3a7a44"), rgb("1e4a28"), rgb("d8f070"), long=True),
    "vinegrip_gloves": lambda: gloves(rgb("6a9a44"), rgb("3a6a28"), rgb("9a7050")),
    "thorn_knuckles": lambda: gloves(rgb("7a5a48"), rgb("4a3428"), rgb("8ab040")),
    "rootwalker_boots": lambda: boots(rgb("8a6a48"), rgb("4e3820"), rgb("3a2a1c")),
    "fernstep_boots": lambda: boots(rgb("4a9a44"), rgb("2a6a34"), rgb("5a3e28"), wing=rgb("b8f070")),
    "eldergrove_circlet": lambda: cap(rgb("e8d090"), rgb("a88a40"), rgb("6ac84a"), feather=rgb("bfffd0")),
}


ITEMS = {
    "kelp_tonic": lambda: flask(rgb("e23a4a"), rgb("9a1f33"), rgb("ff9a8a"), rgb("6fd08a")),
    "skyberry_juice": lambda: flask(rgb("3a7ae2"), rgb("1f3f9a"), rgb("8ad4ff"), rgb("c98ce8")),
    "frayed_thread": thread_spool,
    "hush_dust": dust_pouch,
    "gust_wisp": wisp_bead,
    "tuft_down": tuft_down,
    "geode_chip": geode_chip,
    "glow_tonic": lambda: flask(rgb("3ad8b8"), rgb("1f8a7a"), rgb("bffff0"), rgb("a88ad8")),
    "crystal_dew": lambda: flask(rgb("8a5ae2"), rgb("4a2a9a"), rgb("d8c0ff"), rgb("6ad8c8")),
    "glass_shard": glass_shard,
    "tali_letter": letter,
    "corran_letter": letter,
    "bram_parcel": parcel,
    "corran_seed": seed,
    "rowan_root": root,
    "prism_dust": dust_heap,
    "warden_core": warden_core,
    # Sunfall Isles
    "coralfang_sabre": lambda: sword(rgb("e8f4ff"), rgb("8aa8c8"), rgb("f08a9a"), rgb("6a4a3a")),
    "tidebreaker": lambda: sword(rgb("c8e8f0"), rgb("4a7a98"), rgb("e8c46a"), rgb("2a3a4a"), length=68, width=15),
    "shellfin_brush": lambda: brush(rgb("f8e8f0"), rgb("8ad8e8"), rgb("e0fbff", 0.9)),
    "squidink_quill": lambda: brush(rgb("4a3a6a"), rgb("2a2040"), rgb("c8a0ff", 0.95)),
    "palmstring_bow": lambda: bow(rgb("d8b080"), rgb("8a6a40"), rgb("fff4d0"), rgb("4ad05a")),
    "trade_wind_bow": lambda: bow(rgb("4ab8c8"), rgb("1a7088"), rgb("ffffff"), rgb("ffb030")),
    "straw_sunhat": lambda: cap(rgb("f0d890"), rgb("b89a50"), rgb("e85a5a")),
    "hibiscus_crown": lambda: cap(rgb("ff5a7a"), rgb("b02a4a"), rgb("4ad05a"), feather=rgb("ffd0a0")),
    "breezy_shirt": lambda: coat(rgb("4ac8d8"), rgb("1a8098"), rgb("fff0a0"), buttons=rgb("ffffff")),
    "turtleshell_mail": lambda: coat(rgb("6a9a5a"), rgb("3a5a34"), rgb("e8d090"), long=True),
    "pearl_gloves": lambda: gloves(rgb("f8f0e8"), rgb("c8b8b0"), rgb("8ad8e8")),
    "pincer_gauntlets": lambda: gloves(rgb("f06a4a"), rgb("a8382a"), rgb("ffd0b8")),
    "sandstride_sandals": lambda: boots(rgb("d8b080"), rgb("8a6a40"), rgb("6a4a2a")),
    "surfskimmer_boots": lambda: boots(rgb("4ab8c8"), rgb("1a7088"), rgb("2a3a4a"), wing=rgb("c8f8ff")),
    "sunfall_diadem": lambda: cap(rgb("f8d060"), rgb("c08a20"), rgb("ff7a5a"), feather=rgb("fff0a0")),
    "dunecutter": lambda: sword(rgb("fff4e0"), rgb("b89a6a"), rgb("e8c46a"), rgb("6a3a2a")),
    "sunforged_glaive": lambda: sword(rgb("fff0b0"), rgb("d8902a"), rgb("e85a3a"), rgb("4a2a1a"), length=68, width=15),
    "reedpen_staff": lambda: brush(rgb("c8d890"), rgb("e8c46a"), rgb("fff8d0", 0.9)),
    "starchart_quill": lambda: brush(rgb("2a2a5a"), rgb("1a1a3a"), rgb("fff0a0", 0.95)),
    "caravan_bow": lambda: bow(rgb("c89a6a"), rgb("7a5a3a"), rgb("fff4d0"), rgb("d84a3a")),
    "mirage_bow": lambda: bow(rgb("f0d0a0"), rgb("b07a4a"), rgb("ffffff"), rgb("3ac0b0")),
    "linen_wrap": lambda: cap(rgb("f8f4e8"), rgb("c8bca8"), rgb("d8a050")),
    "scarab_circlet": lambda: cap(rgb("e8b840"), rgb("9a6a18"), rgb("3ac0b0"), feather=rgb("fff0a0")),
    "nomad_robe": lambda: coat(rgb("e8d0a0"), rgb("a8885a"), rgb("c84a3a"), long=True),
    "scarabshell_cuirass": lambda: coat(rgb("e8b840"), rgb("9a6a18"), rgb("3ac0b0"), buttons=rgb("3ac0b0")),
    "sandcloth_gloves": lambda: gloves(rgb("d8b888"), rgb("8a6a40"), rgb("c84a3a")),
    "spineguard_bracers": lambda: gloves(rgb("7ac860"), rgb("2f7a40"), rgb("ff7ab0")),
    "dunewalker_boots": lambda: boots(rgb("c8a070"), rgb("7a5a3a"), rgb("4a3020")),
    "heatwave_striders": lambda: boots(rgb("f08a3a"), rgb("a8481a"), rgb("3a2a1a"), wing=rgb("fff0c0")),
    "sandsea_crown": lambda: cap(rgb("f8d060"), rgb("c08a20"), rgb("3ac0b0"), feather=rgb("ff7ab0")),
    "icicle_blade": lambda: sword(rgb("f4feff"), rgb("8ac8f0"), rgb("bff4ff"), rgb("3a4a6a")),
    "glacier_cleaver": lambda: sword(rgb("d8f4ff"), rgb("4a8ac0"), rgb("e8f0ff"), rgb("2a3a5a"), length=68, width=17),
    "frostfeather_quill": lambda: brush(rgb("f4f8ff"), rgb("a8c8e8"), rgb("e0f8ff", 0.9)),
    "aurora_scribe": lambda: brush(rgb("3a2a6a"), rgb("7affc0"), rgb("b090ff", 0.95)),
    "pinebough_bow": lambda: bow(rgb("8a6a48"), rgb("5a4028"), rgb("fff4e0"), rgb("3f8a5a")),
    "northwind_bow": lambda: bow(rgb("c8e8ff"), rgb("5a90c8"), rgb("ffffff"), rgb("2a4a8a")),
    "knit_beanie": lambda: cap(rgb("d84a4a"), rgb("902a2a"), rgb("ffffff"), feather=rgb("ffffff")),
    "snowflake_circlet": lambda: cap(rgb("e8f0ff"), rgb("a8b8d8"), rgb("8ad0f8"), feather=rgb("bff4ff")),
    "fur_parka": lambda: coat(rgb("4a7ab0"), rgb("2a4a78"), rgb("ffffff"), long=True),
    "icehorn_plate": lambda: coat(rgb("c8e8ff"), rgb("6a9ac8"), rgb("f4f8ff"), buttons=rgb("8ad0f8")),
    "woolly_mittens": lambda: gloves(rgb("d84a4a"), rgb("902a2a"), rgb("ffffff")),
    "ramhorn_gauntlets": lambda: gloves(rgb("6a7a90"), rgb("3a4a5a"), rgb("bff4ff")),
    "snowshoe_boots": lambda: boots(rgb("8a6a4a"), rgb("5a4028"), rgb("e8e0d0")),
    "glidewind_skates": lambda: boots(rgb("f4f8ff"), rgb("a8b8d8"), rgb("8ad0f8"), wing=rgb("bff4ff")),
    "frostpeak_tiara": lambda: cap(rgb("e8f8ff"), rgb("8ab8e0"), rgb("b090ff"), feather=rgb("ffffff")),
    "bellwright_helm": lambda: cap(rgb("c9933f"), rgb("6e4a1c"), rgb("4a9488"), feather=rgb("ffb444")),
    "galebrow_fleece": lambda: coat(rgb("f4eee0"), rgb("b8b0a0"), rgb("c23a5a"), long=True, buttons=rgb("b89058")),
    "glowcap_antler_crown": lambda: cap(rgb("664430"), rgb("2a1a12"), rgb("4f9a40"), feather=rgb("6ad8ff")),
    "coralback_crushers": lambda: gloves(rgb("d8642e"), rgb("6a1e12"), rgb("ec7aa8")),
    "sovereign_sunstriders": lambda: boots(rgb("2a44a8"), rgb("0e1a4a"), rgb("d8a830"), wing=rgb("ffd24a")),
    "rimeback_mantle": lambda: coat(rgb("dce6f4"), rgb("7a8aa8"), rgb("8ad4f0"), long=True, buttons=rgb("a8ffe0")),
    "snow_fluff": snow_fluff,
    "ice_horn_shard": ice_horn_shard,
    "frost_crystal": frost_crystal,
    "star_compass": compass,
    "hot_cocoa": lambda: flask(rgb("7a4a2a"), rgb("4a2a1a"), rgb("c8906a"), rgb("ffffff")),
    "berry_cordial": lambda: flask(rgb("d83a5a"), rgb("901a3a"), rgb("ff9ab0"), rgb("3f8a5a")),
    "scarab_shell": scarab_shell,
    "cactus_flower": cactus_flower,
    "ray_scale": ray_scale,
    "tide_pearl": tide_pearl,
    "date_cake": lambda: flask(rgb("a8603a"), rgb("6a3a1a"), rgb("e8a070"), rgb("f8d060")),
    "mint_tea": lambda: flask(rgb("7ad8a0"), rgb("2a8a5a"), rgb("e0fff0"), rgb("c84a3a")),
    "coconut_husk": husk,
    "snapclaw_pincer": pincer,
    "jelly_drop": jelly,
    "coconut_milk": lambda: flask(rgb("fff8ec"), rgb("d8ccb8"), rgb("ffffff"), rgb("8a5a3a")),
    "mango_nectar": lambda: flask(rgb("ffb030"), rgb("d86a10"), rgb("fff0a0"), rgb("4ad05a")),
    "mossy_bark": bark_chip,
    "thorn_bristle": thorn_bristle,
    "spore_dust": spore_jar,
    "forest_tonic": lambda: flask(rgb("6ac84a"), rgb("2f7a34"), rgb("d8ffa0"), rgb("f0a0d8")),
    "nectar_draught": lambda: flask(rgb("f0b030"), rgb("b06a10"), rgb("fff0a0"), rgb("6ac84a")),
    **GEAR,
    **SCROLLS,
}


if __name__ == "__main__":
    out = ROOT / "assets" / "items"
    out.mkdir(parents=True, exist_ok=True)
    import sys
    wanted = set(sys.argv[1:])  # e.g. "gale_saber" to draw only that
    for name, (blade, shade, hub, points, glow) in STARS.items():
        ITEMS[name] = lambda b=blade, sh=shade, h=hub, n=points, g=glow: stars(b, sh, h, n, g)
        ITEMS[name + "_thrown"] = lambda b=blade, sh=shade, h=hub, n=points, g=glow: star_thrown(b, sh, h, n, g)
    for name, draw in ITEMS.items():
        if wanted and name not in wanted:
            continue
        draw().result().save(out / f"{name}.png", optimize=True)
        print("wrote", f"assets/items/{name}.png")
