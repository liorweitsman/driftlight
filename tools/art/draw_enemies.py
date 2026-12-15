"""Draws the field creatures beyond the Hush, in the same smooth style. Each is a small sprite sheet
drawn at 4x world size; run make_spriteframes.py afterwards.

    python3 tools/art/draw_enemies.py            # all of them
    python3 tools/art/draw_enemies.py gustling   # only those named

Windward Isles: the Gustling (a stray puff of wind that floats about).
"""
from __future__ import annotations

import math
import sys

from draw_characters import part
from paint import Paint, bezier, mix, rgb, smooth_closed, write_sheet

INK = rgb("2a2a48")


def gustling(phase: int, frames: int = 4) -> Paint:
    """A Gustling: a stray puff of the trade wind that got a face. A round cloud body with a curling
    wind-tail, two bright eyes, and little streaks of air whirling round it."""
    p = Paint(128, 112)
    t = phase / frames * 2 * math.pi
    s, c = math.sin(t), math.cos(t)
    cx, cy = 64, 54 + s * 2
    white, shade, deep, hi = rgb("f4f8ff"), rgb("b9cdf0"), rgb("7f97cf"), rgb("ffffff")
    # tail: a curl of wind trailing behind (to the left) that swishes up and down
    tail_pts = bezier((cx - 24, cy + 8), (cx - 46, cy + 18 + s * 6), (cx - 58, cy - 6 - c * 6), (cx - 44, cy - 14 + s * 4), 22)
    tail = p.tapered(tail_pts, 18, 5)
    part(p, tail, mix(white, shade, 0.3), deep, hi, ink=1.2, sd=(0, 2.4))
    curl = p.tapered(bezier((cx - 44, cy - 14 + s * 4), (cx - 36, cy - 22), (cx - 30, cy - 12), (cx - 36, cy - 8), 10), 5, 2)
    part(p, curl, mix(white, shade, 0.3), deep, ink=1.0)
    # body: overlapping puffs
    puffs = [(cx, cy, 30, 26), (cx - 18, cy + 6, 17, 15), (cx + 20, cy + 6, 16, 14), (cx - 8, cy - 20, 16, 14),
             (cx + 12, cy - 18, 15, 13)]
    body = sum(p.ellipse(x, y + (k % 2) * s * 1.5, rx, ry) for k, (x, y, rx, ry) in enumerate(puffs)).clip(0, 1)
    p.fill(body, p.linear((0, cy - 34), (0, cy + 24), white, shade))
    p.shade_edge(body, 4, 5, mix(shade, deep, 0.4), 0.9, soft=1.0)
    p.shade_edge(body, -3, -3, hi, 0.9)
    p.ink(body, INK, 1.3)
    # face
    for ex in (cx + 2, cx + 16):
        eye = p.ellipse(ex, cy - 2, 4.6, 6.4)
        p.fill(eye, rgb("2a3a6a"))
        p.fill(p.ellipse(ex - 1.4, cy - 4.4, 1.8, 2.2), hi)
    for bx in (cx - 4, cx + 23):
        p.fill(p.ellipse(bx, cy + 6, 4, 2.4), rgb("ff9fb0", 0.6))
    mouth = p.tapered(bezier((cx + 5, cy + 8), (cx + 8, cy + 11 + c), (cx + 11, cy + 11 + c), (cx + 14, cy + 8), 8), 1.6, 1.6)
    p.fill(mouth, rgb("2a3a6a"))
    # air streaks circling it
    for k in range(3):
        a = t + k * 2.1
        x0, y0 = cx + math.cos(a) * 44, cy + math.sin(a) * 30
        streak = p.tapered([(x0, y0), (x0 - math.sin(a) * 14, y0 + math.cos(a) * 9)], 2.6, 0.6)
        p.fill(streak, rgb("ffffff", 0.75))
    p.outline(rgb("23284a"), 1.4)
    return p


CREATURES = {
    "gustling": lambda: write_sheet("gustling", [gustling(i).result() for i in range(4)], 4,
                                    {"float": {"frames": [0, 1, 2, 3], "fps": 6, "loop": True}}),
}

if __name__ == "__main__":
    wanted = set(sys.argv[1:])
    for name, draw in CREATURES.items():
        if not wanted or name in wanted:
            draw()
