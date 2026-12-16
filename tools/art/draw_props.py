"""Draws the Rope Shoals props in the smooth 2D style: the wind lighthouse (rest point), the kite
shrine and its relic, the dark Anchor Lighthouse, and a soft glow used for lamps.
Drawn at 4x world size; run make_spriteframes.py afterwards.
Run:  python3 tools/art/draw_props.py
"""
from __future__ import annotations

import math

import numpy as np

from paint import SPRITES, Paint, bezier, rgb, smooth_closed, write_sheet

OUTLINE = rgb("2a1d24")
STONE_HI, STONE, STONE_SH = rgb("fbf4e6"), rgb("e2d6c2"), rgb("a8977f")
RED, RED_SH = rgb("d0584c"), rgb("943a36")
ROOF, ROOF_HI = rgb("4b4170"), rgb("7a6ea8")
WOOD, WOOD_SH = rgb("b87843"), rgb("7f4e2c")
ROCK, ROCK_SH = rgb("65639a"), rgb("4e4b7a")
GRASS_HI, GRASS = rgb("d8f08a"), rgb("8fd05a")
RIBBON, RIBBON_SH = rgb("4fd1c0"), rgb("2a9393")
LAMP_HOT, LAMP = rgb("fff6d8"), rgb("ffd98a")


def mound(p: Paint, x0: float, x1: float, y: float, h: float) -> None:
    """The grassy rock footing a prop stands on."""
    m = p.poly(smooth_closed([(x0, y + h), (x0 + 4, y + 2), ((x0 + x1) / 2, y - 2), (x1 - 4, y + 2), (x1, y + h)], 6, 0.7))
    p.fill(m, p.linear((0, y), (0, y + h), ROCK, ROCK_SH))
    cap = p.poly(smooth_closed([(x0 + 1, y + 6), (x0 + 4, y), ((x0 + x1) / 2, y - 3), (x1 - 4, y), (x1 - 1, y + 6)], 6, 0.7))
    p.fill(cap * m, p.linear((0, y - 3), (0, y + 6), GRASS_HI, GRASS))


def tower(p: Paint, cx: float, y_top: float, y_bot: float, w_top: float, w_bot: float, body, band, band_ys: list) -> np.ndarray:
    m = p.poly([(cx - w_bot / 2, y_bot), (cx + w_bot / 2, y_bot), (cx + w_top / 2, y_top), (cx - w_top / 2, y_top)])
    p.fill(m, p.linear((cx - w_bot / 2, 0), (cx + w_bot / 2, 0), body[0], body[2]))
    p.fill(m, p.linear((cx - w_bot / 2, 0), (cx - w_bot / 6, 0), body[0], rgb("000000", 0.0)), 0.6)
    for y0, y1 in band_ys:
        b = m * p.poly([(0, y0), (p.w, y0), (p.w, y1), (0, y1)])
        p.fill(b, p.linear((cx - w_bot / 2, 0), (cx + w_bot / 2, 0), band[0], band[1]))
    return m


def pennant(p: Paint, x: float, y: float, phase: int) -> None:
    pts = [(x + k * 4.5, y + math.sin(k * 0.9 + phase * 1.6) * (1 + k * 0.5)) for k in range(7)]
    p.fill(p.tapered(pts, 6, 1.5), RIBBON)
    p.fill(p.tapered([(px, py + 1.2) for px, py in pts[:4]], 2, 0.5), RIBBON_SH)


def lighthouse(lit: bool, phase: int) -> Paint:
    p = Paint(96, 192)
    mound(p, 14, 82, 178, 14)
    tower(p, 48, 76, 178, 34, 52, (STONE_HI, STONE, STONE_SH), (RED, RED_SH), [(100, 112), (138, 150)])
    door = p.poly(smooth_closed([(41, 178), (41, 160), (48, 154), (55, 160), (55, 178)], 4, 0.6))
    p.fill(door, rgb("5a3a2c"))
    p.fill(p.ellipse(48, 124, 4, 5), rgb("3a3352"))
    gallery = p.poly([(22, 70), (74, 70), (70, 78), (26, 78)])
    p.fill(gallery, p.linear((0, 70), (0, 78), WOOD, WOOD_SH))
    for x in range(26, 72, 6):
        p.fill(p.line_mask([(x, 62), (x, 70)], 1.6), WOOD_SH)
    p.fill(p.line_mask([(24, 61), (72, 61)], 2.2), WOOD)
    room = p.poly([(32, 38), (64, 38), (64, 62), (32, 62)])
    if lit:
        p.fill(room, p.radial(48, 50, 18, LAMP_HOT, LAMP))
        p.glow(p.ellipse(48, 50, 9, 8), rgb("ffffff"), 4, 0.9 if phase % 2 == 0 else 0.6)
    else:
        p.fill(room, p.linear((0, 38), (0, 62), rgb("3a3f66"), rgb("232643")))
        p.fill(p.poly([(36, 42), (42, 42), (36, 54)]), rgb("6a74a8", 0.6))
    for x in (32, 43, 53, 64):
        p.fill(p.line_mask([(x, 38), (x, 62)], 2.0), rgb("3b2f2a"))
    roof = p.poly(smooth_closed([(24, 40), (72, 40), (48, 12)], 4, 0.25))
    p.fill(roof, p.linear((30, 14), (70, 40), ROOF_HI, ROOF))
    p.fill(p.ellipse(48, 12, 4, 4), RED)
    p.fill(p.line_mask([(48, 2), (48, 12)], 2), rgb("3b2f2a"))
    pennant(p, 49, 4, phase)
    p.outline(OUTLINE, 1.3)
    return p


def shrine() -> Paint:
    p = Paint(128, 128)
    mound(p, 10, 118, 112, 16)
    body = p.poly([(34, 112), (94, 112), (88, 56), (40, 56)])
    p.fill(body, p.linear((34, 0), (94, 0), rgb("d8d2c8"), rgb("8f887f")))
    slab = p.poly(smooth_closed([(22, 58), (106, 58), (102, 44), (26, 44)], 4, 0.4))
    p.fill(slab, p.linear((0, 44), (0, 58), rgb("f2eee6"), rgb("a8a096")))
    spiral = [(64 + math.cos(t) * t * 2.2, 84 + math.sin(t) * t * 2.2) for t in np.linspace(0.5, 10, 50)]
    p.glow(p.line_mask(spiral, 2.5), rgb("7ff0e0", 0.9), 3)
    p.fill(p.line_mask(spiral, 2.5), RIBBON)
    for x in (44, 84):  # mossy patches
        p.fill(p.ellipse(x, 104, 8, 4), rgb("8fd05a", 0.85))
    p.outline(OUTLINE, 1.3)
    return p


def relic() -> Paint:
    """The Kite Cloak, folded like a kite, with its trailing ribbon."""
    p = Paint(64, 64)
    kite = p.poly([(32, 4), (56, 28), (32, 48), (8, 28)])
    p.fill(kite, p.linear((20, 8), (44, 46), rgb("ffc46b"), rgb("c4661f")))
    p.fill(p.poly([(32, 4), (56, 28), (32, 28)]), rgb("ffd88e", 0.7))
    p.fill(p.line_mask([(32, 4), (32, 48)], 2.2), rgb("eadbb4"))
    p.fill(p.line_mask([(8, 28), (56, 28)], 2.2), rgb("eadbb4"))
    p.fill(p.tapered(bezier((32, 48), (40, 54), (26, 58), (34, 63), 12), 4, 1.5), RIBBON)
    p.outline(OUTLINE, 1.4)
    return p


def anchor_beacon() -> Paint:
    p = Paint(192, 480)
    mound(p, 20, 172, 452, 28)
    dark = (rgb("8a84a0"), rgb("5c5674"), rgb("3a3550"))
    tower(p, 96, 136, 452, 76, 116, dark, (rgb("7a4048"), rgb("4a262c")), [(200, 220), (296, 316), (384, 404)])
    door = p.poly(smooth_closed([(82, 452), (82, 412), (96, 398), (110, 412), (110, 452)], 4, 0.6))
    p.fill(door, rgb("1c1828"))
    for y in (250, 340):
        p.fill(p.ellipse(96, y, 6, 9), rgb("1c1828"))
    gallery = p.poly([(46, 126), (146, 126), (140, 140), (52, 140)])
    p.fill(gallery, p.linear((0, 126), (0, 140), rgb("5c5674"), rgb("3a3550")))
    for x in range(50, 144, 9):
        p.fill(p.line_mask([(x, 110), (x, 126)], 2.4), rgb("3a3550"))
    p.fill(p.line_mask([(48, 109), (144, 109)], 3), rgb("5c5674"))
    room = p.poly([(64, 60), (128, 60), (128, 108), (64, 108)])
    p.fill(room, p.linear((0, 60), (0, 108), rgb("2a2d48"), rgb("151629")))
    p.fill(p.poly([(70, 66), (80, 66), (70, 88)]), rgb("6a74a8", 0.35))
    for x in (64, 85, 107, 128):
        p.fill(p.line_mask([(x, 60), (x, 108)], 3), rgb("1c1828"))
    roof = p.poly(smooth_closed([(48, 62), (144, 62), (96, 10)], 4, 0.25))
    p.fill(roof, p.linear((60, 14), (140, 62), rgb("5c5674"), rgb("2a2540")))
    chain = [(150 + math.sin(k * 0.5) * 3, 142 + k * 7) for k in range(12)]
    for k, (x, y) in enumerate(chain):
        p.fill(p.ellipse(x, y, 3.2 if k % 2 else 2.2, 4.5 if k % 2 else 3.2), rgb("9a92aa"))
    p.outline(OUTLINE, 1.6)
    return p


def cloud_sea() -> Paint:
    """The deadly cloud sea's surface: puffy, softly lit, tiling sideways every 256 px (64 units)."""
    p = Paint(256, 192)
    body = np.zeros((p.H, p.W), np.float32)
    for x, y, r in ((0, 22, 20), (40, 18, 24), (88, 24, 18), (128, 16, 26), (176, 22, 20), (216, 18, 22)):
        for off in (-256, 0, 256):
            body = np.maximum(body, p.ellipse(x + off, y, r * 1.3, r * 0.8))
    yy = np.arange(p.H, dtype=np.float32)[:, None] / p.ss
    body = np.maximum(body, (yy > 24).astype(np.float32) * np.ones((1, p.W), np.float32))
    p.fill(body, p.linear((0, 0), (0, 120), rgb("fff6f4"), rgb("d8c0d8")))
    p.fill(body, p.linear((0, 100), (0, 192), rgb("b79ccc", 0.0), rgb("b79ccc", 0.9)))
    p.shade_edge(body, 0, -3, rgb("ffffff"), 0.9, soft=1.5)
    p.shade_edge(body, 0, 6, rgb("e6cfe0"), 0.5, soft=3)
    return p


def spikes() -> Paint:
    """Weathered thorn stakes, four per 64 px (one 16-unit tile), tiling sideways."""
    p = Paint(64, 32)
    for k in range(4):
        x = 8 + k * 16
        m = p.poly(smooth_closed([(x - 6, 32), (x - 2, 10), (x, 1), (x + 2, 10), (x + 6, 32)], 4, 0.4))
        p.fill(m, p.linear((x - 6, 0), (x + 6, 0), rgb("f2eadc"), rgb("9c8f80")))
        p.fill(p.line_mask([(x - 1, 8), (x - 3, 28)], 1.0), rgb("ffffff", 0.6))
    p.outline(OUTLINE, 1.0)
    return p


def glow(size: int = 192) -> Paint:
    """A soft round light, tinted and blended additively in Godot."""
    p = Paint(size, size, ss=1)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    d = np.hypot(xx - (size - 1) / 2, yy - (size - 1) / 2) / (size / 2)
    p.img[..., :3] = 1.0
    p.img[..., 3] = np.clip(1 - d, 0, 1) ** 2.2 * 0.85
    return p


def rope_strip() -> Paint:
    """A climbable rope, 32x64 and seamless top to bottom (tiled down the rope's length): a thick
    twisted cord with diagonal strands and a soft shadow side."""
    p = Paint(32, 64)
    cord = p.poly([(11, -2), (21, -2), (21, 66), (11, 66)])
    p.fill(cord, rgb("e8d3a0"))
    p.shade_edge(cord, 3, 0, rgb("b0915e"))
    p.shade_edge(cord, -2, 0, rgb("fff3d0"), 0.8)
    for k in range(-1, 6):  # twisted strands, spaced so 64 px repeats
        y = k * 12.8
        strand = p.tapered(bezier((11, y), (14, y + 3), (18, y + 7), (21, y + 10), 10), 2.0, 2.0) * cord
        p.fill(strand, rgb("8a6a3e"), 0.75)
    p.fill(p.poly([(10, -2), (11.4, -2), (11.4, 66), (10, 66)]), OUTLINE)
    p.fill(p.poly([(20.6, -2), (22, -2), (22, 66), (20.6, 66)]), OUTLINE)
    return p


def rope_top() -> Paint:
    """Where a rope is tied on: a wooden peg with the rope knotted round it (48x40)."""
    p = Paint(48, 40)
    peg = p.poly(smooth_closed([(6, 10), (42, 10), (42, 20), (6, 20)], 4, 0.5))
    p.fill(peg, WOOD)
    p.shade_edge(peg, 0, 3, WOOD_SH)
    knot = p.ellipse(24, 18, 9, 8)
    p.fill(knot, rgb("e8d3a0"))
    p.shade_edge(knot, 2.4, 2.4, rgb("b0915e"))
    for d in (-4, 0, 4):
        p.fill(p.tapered([(18 + d, 12), (30 + d, 24)], 1.6, 1.6) * knot, rgb("8a6a3e"), 0.7)
    p.fill(p.poly([(17, 24), (31, 24), (30, 40), (18, 40)]), rgb("e8d3a0"))
    p.outline(OUTLINE, 1.6)
    return p


BRASS, BRASS_SH, BRASS_HI = rgb("e8b24a"), rgb("a8742a"), rgb("fff0b0")
GOLD_LIGHT = rgb("ffe08a", 0.9)


def chest(opened: bool) -> Paint:
    """A sky-sailor's sea chest: planked wood, brass corner bands, a rope tie and a little sail-cloth
    tag. Opened, its lid stands up and warm light spills out."""
    p = Paint(112, 104)
    base = p.poly(smooth_closed([(14, 96), (14, 58), (98, 58), (98, 96)], 4, 0.3))
    p.fill(base, p.linear((0, 58), (0, 96), WOOD, WOOD_SH))
    for y in (70, 83):  # planks
        p.fill(p.line_mask([(16, y), (96, y)], 1.4), rgb("6a3f22", 0.8))
    if opened:
        p.glow(p.ellipse(56, 58, 36, 10), GOLD_LIGHT, 10)
        p.fill(p.ellipse(56, 59, 38, 6), rgb("4a2a18"))
        p.fill(p.ellipse(56, 58, 30, 4), rgb("ffe9a8"))
        for k, x in enumerate((40, 52, 64, 74)):  # coins and a gem peeking over the rim
            p.fill(p.ellipse(x, 56 - (k % 2) * 3, 5, 3), BRASS_HI if k % 2 else BRASS)
        p.fill(p.poly([(58, 50), (62, 44), (66, 50), (62, 54)]), rgb("7ae0ff"))
        lid = p.poly(smooth_closed([(16, 52), (22, 14), (90, 14), (96, 52)], 4, 0.3))
        p.fill(lid, p.linear((0, 14), (0, 52), rgb("8a5530"), WOOD_SH))
        p.fill(p.line_mask([(22, 22), (90, 22)], 2), rgb("5a321c", 0.8))
        for y in (30, 42):
            p.fill(p.line_mask([(18, y), (94, y)], 1.4), rgb("5a321c", 0.6))
        for x0, x1 in ((16, 26), (86, 96)):
            p.fill(p.poly([(x0, 14), (x1, 14), (x1 + (1 if x0 > 50 else 0), 52), (x0, 52)]),
                   p.linear((0, 14), (0, 52), BRASS, BRASS_SH))
    else:
        lid = p.poly(smooth_closed([(12, 60), (14, 40), (30, 30), (82, 30), (98, 40), (100, 60)], 6, 0.6))
        p.fill(lid, p.linear((0, 30), (0, 60), rgb("d08c52"), WOOD))
        p.fill(p.line_mask([(16, 46), (96, 46)], 1.4), rgb("7f4e2c", 0.7))
        for x0, x1 in ((14, 24), (88, 98)):
            band = p.poly([(x0, 34), (x1, 32), (x1, 96), (x0, 96)])
            p.fill(band, p.linear((0, 32), (0, 96), BRASS, BRASS_SH))
            p.fill(p.ellipse((x0 + x1) / 2, 50, 1.8, 1.8), BRASS_HI)
            p.fill(p.ellipse((x0 + x1) / 2, 82, 1.8, 1.8), BRASS_HI)
        p.glow(p.line_mask([(20, 60), (92, 60)], 1.6), GOLD_LIGHT, 4, 0.8)  # light leaks at the seam
        p.fill(p.line_mask([(16, 60), (96, 60)], 2.4), rgb("4a2a18"))
        rope = [(50, 30), (49, 44), (52, 58), (50, 70)]
        p.fill(p.line_mask(rope, 3.2), rgb("e0c89a"))
        p.fill(p.line_mask(rope, 1.2), rgb("a8895a"))
        lock = p.poly(smooth_closed([(48, 56), (64, 56), (64, 72), (56, 76), (48, 72)], 4, 0.5))
        p.fill(lock, p.linear((0, 56), (0, 76), BRASS_HI, BRASS_SH))
        p.fill(p.ellipse(56, 64, 2, 3), rgb("4a2a18"))
        tag = p.poly([(66, 62), (80, 58), (82, 76), (70, 78)])  # a sail-cloth tag on the rope
        p.fill(tag, p.linear((0, 58), (0, 78), rgb("f6f0e2"), rgb("c8bca4")))
        p.fill(p.line_mask([(70, 66), (78, 64)], 1.2), RIBBON)
    p.outline(OUTLINE, 1.4)
    if opened:
        for t in range(5):  # rays of light, over the outline so they stay soft
            a = math.radians(-150 + t * 30)
            ray = p.poly([(56, 56), (56 + math.cos(a - .1) * 52, 56 + math.sin(a - .1) * 52),
                          (56 + math.cos(a + .1) * 52, 56 + math.sin(a + .1) * 52)])
            p.fill(p.blur_mask(ray, 2.5), rgb("fff4c8", 0.18))
    return p


if __name__ == "__main__":
    import sys
    if "rope" in sys.argv[1:]:
        (SPRITES / "fx").mkdir(parents=True, exist_ok=True)
        rope_strip().result().save(SPRITES / "fx" / "rope.png")
        rope_top().result().save(SPRITES / "fx" / "rope_top.png")
        print("rope written")
        raise SystemExit
    write_sheet("lighthouse", [lighthouse(False, k).result() for k in range(4)] + [lighthouse(True, k).result() for k in range(4)],
                4, {"unlit": {"frames": [0, 1, 2, 3], "fps": 6, "loop": True},
                    "lit": {"frames": [4, 5, 6, 7], "fps": 6, "loop": True}})
    write_sheet("shrine", [shrine().result()], 1, {"idle": {"frames": [0], "fps": 1, "loop": False}})
    write_sheet("relic", [relic().result()], 1, {"idle": {"frames": [0], "fps": 1, "loop": False}})
    write_sheet("anchor_beacon", [anchor_beacon().result()], 1, {"idle": {"frames": [0], "fps": 1, "loop": False}})
    write_sheet("chest", [chest(False).result(), chest(True).result()], 2,
                {"closed": {"frames": [0], "fps": 1, "loop": False}, "open": {"frames": [1], "fps": 1, "loop": False}})
    (SPRITES / "fx").mkdir(parents=True, exist_ok=True)
    glow().result().save(SPRITES / "fx" / "glow.png")
    cloud_sea().result().save(SPRITES / "fx" / "cloud_sea.png")
    spikes().result().save(SPRITES / "fx" / "spikes.png")
    print("glow written")
