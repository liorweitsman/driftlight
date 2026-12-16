"""A style sample for a less human Driftlight hero (idle). Not used by the game.

A small, quiet figure: a dark, wind-tattered cloak, a smooth pale mask with two dark eyes (round,
no horns or points), and its own mark: a little glowing kite flying above its head on a thread.
The kite is the hero's companion and signature. It drifts with the wind, so it always shows which
way the wind is blowing, and it ties the hero to Driftlight's kite festivals (the Hush, the
first creature, is a lost kite shroud).

Painted in the same smooth, hand-painted way as the rest of the art (tools/art/paint.py).

    python3 art-samples/hero_mark.py   -> art-samples/hero_mark.png (128x160, the size of a Pell frame)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools" / "art"))

from paint import Paint, bezier, mix, rgb, smooth_closed  # noqa: E402

INK = rgb("0e0f18")
CLOAK, CLOAK_SH, CLOAK_RIM = rgb("23263a"), rgb("14151f"), rgb("56658c")
BODY = rgb("11121c")
MASK, MASK_SH, MASK_HI = rgb("e9edf2"), rgb("aeb8c8"), rgb("ffffff")
EYE = rgb("0a0b12")
KITE, KITE_SH, KITE_HI, KITE_GLOW = rgb("ffc864"), rgb("e08a2c"), rgb("fff2c4"), rgb("ffb648", 0.55)
THREAD = rgb("e8e4d8", 0.85)
RIBBON, RIBBON_SH = rgb("c9d3e6"), rgb("7c88a6")


def hero() -> Paint:
    p = Paint(128, 160)
    ground = 152.0
    cx = 62.0

    # the kite's thread: from the back of the head, curving up and forward on the wind
    kite_c = (92.0, 20.0)

    # a long pale ribbon trailing from the cloak's clasp, lifted by the wind (behind the cloak)
    rib = bezier((cx - 6, 86), (cx - 24, 84), (cx - 36, 98), (cx - 52, 92), 24)
    rm = p.tapered(rib, 10.0, 3.0)
    p.fill(rm, RIBBON)
    p.shade_edge(rm, 0, 3, RIBBON_SH)

    # thin dark legs with small pointed feet under the cloak
    for dx in (-7, 6):
        leg = p.tapered([(cx + dx, 132), (cx + dx + 0.5, ground - 3)], 5.0, 4.0)
        foot = p.poly(smooth_closed([(cx + dx - 3, ground - 4), (cx + dx + 6, ground - 3), (cx + dx + 3, ground + 0.5),
                                     (cx + dx - 3, ground + 0.5)], 6, 0.5))
        p.fill(leg, BODY)
        p.fill(foot, BODY)

    # the cloak: a bell from the shoulders with a ragged, wind-torn hem that streams back
    hem = []
    for k in range(9):
        x = cx + 22 - k * 6.2
        y = 136 + (4 if k % 2 == 0 else -3) + k * 0.6
        hem.append((x - k * 0.9, y))
    cloak_pts = [(cx - 14, 78), (cx + 12, 78), (cx + 22, 104), (cx + 26, 132)] + hem + [(cx - 30, 128), (cx - 22, 102)]
    cloak = p.poly(smooth_closed(cloak_pts, 6, 0.55))
    p.fill(cloak, p.linear((0, 80), (0, 140), CLOAK, CLOAK_SH))
    p.shade_edge(cloak, -2.0, 0, CLOAK_RIM, 0.55, soft=0.6)   # a cool rim of light on the left edge
    p.shade_edge(cloak, 3.5, 2.5, CLOAK_SH, 0.9, soft=1.0)
    for x0, bend in ((cx - 10, -6), (cx + 4, -3), (cx + 14, 1)):  # long folds blown back
        fold = p.tapered(bezier((x0, 92), (x0 + bend * 0.3, 108), (x0 + bend, 120), (x0 + bend * 1.4, 134), 14), 2.2, 0.6)
        p.fill(fold * cloak, CLOAK_SH, 0.9)
        p.fill(p.tapered(bezier((x0 - 2, 94), (x0 - 2 + bend * 0.3, 108), (x0 - 2 + bend, 118), (x0 - 2 + bend * 1.2, 128), 12),
                         1.0, 0.3) * cloak, CLOAK_RIM, 0.35)
    p.ink(cloak, INK, 1.3)

    # a short cape-collar over the shoulders, and the clasp (a tiny kite in pale metal)
    collar = p.poly(smooth_closed([(cx - 20, 82), (cx - 8, 74), (cx + 12, 74), (cx + 20, 84), (cx + 8, 92), (cx - 12, 92)], 8, 0.7))
    p.fill(collar, mix(CLOAK, CLOAK_RIM, 0.12))
    p.shade_edge(collar, 0, 2.5, CLOAK_SH, 0.9)
    p.shade_edge(collar, -1.5, -1.5, CLOAK_RIM, 0.6)
    p.ink(collar, INK, 1.1)
    clasp = p.poly([(cx - 6, 84), (cx - 3, 80), (cx, 84), (cx - 3, 89)])
    p.fill(clasp, RIBBON)
    p.shade_edge(clasp, 1, 1, RIBBON_SH)
    p.ink(clasp, INK, 0.6)

    # a dark hood round the head, its soft tip streaming back on the wind like a windsock
    hx0, hy0 = cx + 1, 58.0
    hood = p.poly(smooth_closed([(hx0 - 22, hy0 + 14), (hx0 - 24, hy0 - 6), (hx0 - 14, hy0 - 24), (hx0 + 4, hy0 - 28),
                                 (hx0 + 20, hy0 - 18), (hx0 + 24, hy0 + 2), (hx0 + 18, hy0 + 20), (hx0, hy0 + 26)], 10, 0.8))
    sock = bezier((hx0 - 6, hy0 - 22), (hx0 - 22, hy0 - 36), (hx0 - 32, hy0 - 10), (hx0 - 48, hy0 - 16), 20)
    tip = p.tapered(sock, 17, 7)
    tip = (tip + p.ellipse(sock[-1][0], sock[-1][1], 3.6, 3.6)).clip(0, 1)  # a soft, rounded end
    hood_all = (hood + tip).clip(0, 1)
    p.fill(hood_all, p.linear((0, hy0 - 30), (0, hy0 + 24), mix(CLOAK, CLOAK_RIM, 0.15), CLOAK_SH))
    p.shade_edge(hood_all, -1.8, -1.8, CLOAK_RIM, 0.7, soft=0.5)
    for k, t in enumerate((7, 12, 17)):  # rings round the windsock tip, as on a real windsock
        bx, by = sock[t]
        band = p.tapered([(bx - 1, by - 7 + k * 1.6), (bx + 1, by + 7 - k * 1.6)], 2.4, 2.4) * tip
        p.fill(band, RIBBON, 0.85)
    p.ink(hood_all, INK, 1.2)

    # the head: a smooth, round pale mask, a little wider at the brow, softly pointed at the chin
    hx, hy = cx + 1, 58.0
    hx += 3
    mask = p.poly(smooth_closed([(hx - 14, hy - 6), (hx - 7, hy - 16), (hx + 6, hy - 17), (hx + 15, hy - 8), (hx + 16, hy + 4),
                                 (hx + 9, hy + 14), (hx + 1, hy + 19), (hx - 8, hy + 14), (hx - 14, hy + 4)], 10, 0.85))
    p.fill(p.blur_mask(p.ellipse(hx, hy + 20, 14, 4), 1.5), CLOAK_SH, 0.8)  # shadow where the mask meets the collar
    p.fill(mask, p.radial(hx - 6, hy - 9, 34, MASK, MASK_SH, 1.4))
    p.shade_edge(mask, 2.5, 2.5, MASK_SH, 0.8, soft=0.8)
    p.shade_edge(mask, -1.6, -1.8, MASK_HI, 0.9)
    p.fill(p.blur_mask(p.ellipse(hx - 8, hy - 11, 4.5, 2.2, -30), 0.8), MASK_HI, 0.9)  # a soft gloss on the brow
    for ex, lean in ((hx - 6, 12), (hx + 7, -12)):  # two deep, gentle eyes
        eye = p.ellipse(ex, hy + 1, 3.9, 6.0, lean)
        p.fill(eye, EYE)
        p.fill(p.ellipse(ex - 1.2, hy - 2.4, 1.2, 1.6), rgb("8fa6d0", 0.8))  # a faint glint of the kite's light
    p.ink(mask, INK, 1.3)

    p.outline(INK, 1.6)

    # the kite's thread: from the hood, curving up and forward on the wind
    thread = bezier((hx0 + 2, hy0 - 26), (hx0 + 4, 24), (kite_c[0] - 20, kite_c[1] + 18), (kite_c[0] - 3, kite_c[1] + 10), 24)
    p.fill(p.tapered(thread, 1.6, 1.3), INK, 0.5)
    p.fill(p.tapered(thread, 0.8, 0.6), THREAD)
    # the mark: a small kite of light, flying on the thread, with a tail of three little bows
    kx, ky = kite_c
    kite = p.poly([(kx, ky - 11), (kx + 8, ky - 1), (kx, ky + 12), (kx - 8, ky - 1)])
    p.glow(kite, KITE_GLOW, 9)
    p.glow(kite, rgb("ffe8a0", 0.5), 3)
    p.fill(kite, p.radial(kx - 2, ky - 4, 16, KITE_HI, KITE))
    p.fill(p.poly([(kx, ky - 11), (kx + 8, ky - 1), (kx, ky + 12)]), KITE_SH, 0.45)  # the far half in shade
    p.fill(p.tapered([(kx, ky - 10), (kx, ky + 11)], 0.8, 0.8), KITE_SH, 0.8)  # spars
    p.fill(p.tapered([(kx - 7, ky - 1), (kx + 7, ky - 1)], 0.8, 0.8), KITE_SH, 0.8)
    p.ink(kite, rgb("7a3e14"), 0.8)
    tail = bezier((kx, ky + 12), (kx - 2, ky + 20), (kx + 6, ky + 26), (kx + 2, ky + 34), 16)
    p.fill(p.tapered(tail, 0.8, 0.6), THREAD)
    for k, t in enumerate((5, 10, 15)):
        bx, by = tail[t]
        for side in (-1, 1):
            p.fill(p.ellipse(bx + side * 1.6, by, 1.7, 0.9, side * 25), KITE if k != 1 else KITE_HI)
    for k in range(5):  # motes of light drifting off the kite on the wind
        a = k * 1.3
        p.fill(p.ellipse(kx - 10 - k * 6, ky + 4 + math.sin(a) * 5 + k * 3, 1.0 + (k % 2) * 0.4, 1.0 + (k % 2) * 0.4),
               rgb("ffe8a0", 0.75 - k * 0.12))

    return p


if __name__ == "__main__":
    out = HERE / "hero_mark.png"
    hero().result().save(out)
    print("wrote", out)
