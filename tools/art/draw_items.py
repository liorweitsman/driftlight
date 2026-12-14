"""Draws item icons (96x96) in the same style as the characters: flat colours, soft cel shading,
line art on every part and a dark outline. Icons are shown at about 72 px in the inventory and
at scale 0.18 when an item lies on the ground.

Writes assets/items/<item id>.png.
Run:  python3 tools/art/draw_items.py
"""
from __future__ import annotations

import math
from pathlib import Path

from draw_characters import INK, OUTLINE, part
from paint import Paint, bezier, mix, rgb, smooth_closed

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


ITEMS = {
    "kelp_tonic": lambda: flask(rgb("e23a4a"), rgb("9a1f33"), rgb("ff9a8a"), rgb("6fd08a")),
    "skyberry_juice": lambda: flask(rgb("3a7ae2"), rgb("1f3f9a"), rgb("8ad4ff"), rgb("c98ce8")),
    "frayed_thread": thread_spool,
    "hush_dust": dust_pouch,
}


if __name__ == "__main__":
    out = ROOT / "assets" / "items"
    out.mkdir(parents=True, exist_ok=True)
    for name, draw in ITEMS.items():
        draw().result().save(out / f"{name}.png", optimize=True)
        print("wrote", f"assets/items/{name}.png")
