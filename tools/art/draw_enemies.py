"""Draws the field creatures beyond the Hush, in the same smooth style. Each is a small sprite sheet
drawn at 4x world size; run make_spriteframes.py afterwards.

    python3 tools/art/draw_enemies.py            # all of them
    python3 tools/art/draw_enemies.py gustling   # only those named

Windward Isles: the Gustling (a stray puff of wind that floats about).
Glass Reach: the Shardling (a crystal-backed beetle that crawls) and the Prism Moth (a moth with
glassy rainbow wings that flutters about). All face right; the game flips them.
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


def shardling(phase: int, frames: int = 6) -> Paint:
    """A Shardling: a round little beetle of smoky glass with a crown of crystal spikes on its back,
    scuttling on six short legs, two cyan eyes glowing under its brow. Faces right."""
    p = Paint(128, 88)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    ground = 80.0
    shell_c, shell_sh, shell_hi = rgb("8a7cc0"), rgb("4e4488"), rgb("d8ccff")
    # legs: three pairs, alternating steps
    for k in range(3):
        x = 42 + k * 20
        step = math.sin(t + k * 2.1) * 5
        for back, shade in ((1, 0.35), (0, 0.0)):
            lx = x + step * (1 if back else -1) - back * 4
            leg = p.tapered([(lx + 2, ground - 16), (lx + 6 + step * 0.4, ground - 8), (lx + 4 + step, ground)], 4.2, 2.4)
            part(p, leg, mix(rgb("3a3460"), rgb("000000"), shade), rgb("221e40"), ink=1.0, sd=(0.8, 0.8))
    body = p.poly(smooth_closed([(18, ground - 12), (22, ground - 34), (48, ground - 48 + s), (84, ground - 46 + s),
                                 (106, ground - 30), (110, ground - 14), (90, ground - 8), (40, ground - 8)], 10))
    p.glow(body, rgb("a8e4f4", 0.35), 4)
    part(p, body, shell_c, shell_sh, shell_hi, ink=1.2, sd=(3, 4), hd=(-2.5, -2.5))
    # crystal spikes on the back
    for k, (x, h, lean, col) in enumerate(((34, 26, -8, rgb("a8e4f4")), (52, 36, -3, rgb("c8b8f4")),
                                           (70, 30, 4, rgb("a8f0dc")), (84, 18, 8, rgb("a8e4f4")))):
        base = ground - 42 + abs(x - 60) * 0.25 + s
        tip = (x + lean, base - h - s * 1.5)
        spike = p.poly([(x - 7, base + 4), (x - 5 + lean * 0.6, base - h * 0.6), tip, (x + 5 + lean * 0.6, base - h * 0.6), (x + 7, base + 4)])
        p.glow(spike, col[:3] + (0.6,), 4)
        p.fill(spike, p.linear((x - 7, base - h), (x + 7, base), rgb("f4feff"), col))
        p.fill(p.poly([(x, base + 4), (x + lean * 0.6, base - h * 0.6), tip, (x + 5 + lean * 0.6, base - h * 0.6), (x + 7, base + 4)]),
               rgb("5c8ec8"), 0.45)
        p.ink(spike, INK, 1.0)
    # face on the right: a darker brow plate and glowing eyes
    brow = p.poly(smooth_closed([(86, ground - 34), (104, ground - 32), (110, ground - 16), (92, ground - 12)], 6))
    part(p, brow, rgb("3a3460"), rgb("221e40"), ink=1.0)
    blink = phase == frames - 1
    for ex in (96, 105):
        if blink:
            p.fill(p.tapered([(ex - 3, ground - 22), (ex + 3, ground - 22)], 1.6, 1.6), rgb("bff4ff"))
            continue
        eye = p.ellipse(ex, ground - 23, 3, 4)
        p.glow(eye, rgb("8ff0ff", 0.9), 4)
        p.fill(eye, rgb("dfffff"))
    for k in range(2):  # antennae
        a = p.tapered(bezier((100 + k * 4, ground - 34), (104 + k * 6, ground - 44), (110 + k * 6, ground - 46 + s * 2),
                             (114 + k * 5, ground - 44 + s * 2), 10), 2.0, 1.2)
        p.fill(a, rgb("3a3460"))
        p.fill(p.ellipse(114 + k * 5, ground - 44 + s * 2, 2.4, 2.4), rgb("bff4ff"))
    p.outline(rgb("1c1a34"), 1.3)
    return p


def prism_moth(phase: int, frames: int = 4) -> Paint:
    """A Prism Moth: a fluffy pale body and two pairs of thin glass wings that split light into
    rainbows as they beat. Faces right."""
    p = Paint(128, 112)
    t = phase / frames * 2 * math.pi
    flap = 0.55 + 0.45 * math.cos(t)  # 1 = wings open wide, ~0.1 = folded up
    cx, cy = 62, 60 + math.sin(t) * 2
    rainbow = (rgb("ffb8d8"), rgb("ffe8a8"), rgb("b8ffd8"), rgb("a8e0ff"), rgb("d0b8ff"))
    for back in (1, 0):  # back wings first, then the front pair
        dx = -5 if back else 0
        sq = 0.3 + 0.7 * flap  # how open the wings are, as seen from the side
        for upper in (True, False):
            if upper:
                wx, wy, rx, ry, ang = cx - 14 + dx, cy - 10 - 18 * sq, 28, 17 * sq + 3, -40 + back * 12
            else:
                wx, wy, rx, ry, ang = cx - 12 + dx, cy + 10 + 4 * sq, 19, 11 * sq + 3, 30 - back * 10
            wing = p.ellipse(wx, wy, rx, ry, ang)
            col = rainbow[(phase + (0 if upper else 2) + back * 3) % 5]
            p.glow(wing, col[:3] + (0.4,), 5)
            p.fill(wing, p.linear((cx, cy), (wx - rx * 0.6, wy - ry * 0.6 if upper else wy + ry * 0.6),
                                  rgb("ffffff", 0.85), col[:3] + (0.8,)))
            for k in range(3):  # rainbow sheen bands
                band = p.ellipse(wx + (k - 1) * rx * 0.35, wy, rx * 0.16, ry * 0.9, ang + 70) * wing
                p.fill(band, rainbow[(phase + k + back) % 5], 0.45)
            for k in (-0.5, 0.0, 0.5):  # veins from the body out
                vx = wx + math.cos(math.radians(ang + 180 + k * 40)) * rx * 0.9
                vy = wy + math.sin(math.radians(ang + 180 + k * 40)) * rx * 0.9 * (ry / rx)
                p.fill(p.tapered([(cx - 2 + dx, cy), (vx, vy)], 1.4, 0.6) * wing, rgb("8a9ad8"), 0.5)
            p.ink(wing, rgb("5a6aa8"), 1.0)
    body = p.ellipse(cx + 6, cy + 2, 16, 12, -10)
    part(p, body, rgb("f4f0ff"), rgb("bfb2dc"), rgb("ffffff"), ink=1.2, sd=(2.5, 2.5))
    for k in range(3):  # fluffy stripes
        p.fill(p.ellipse(cx - 2 + k * 6, cy + 4, 2.6, 8, -10) * body, rgb("d8ccf0"), 0.8)
    head = p.ellipse(cx + 22, cy - 2, 10, 9)
    part(p, head, rgb("f4f0ff"), rgb("bfb2dc"), rgb("ffffff"), ink=1.2, sd=(1.8, 1.8))
    for ex in (cx + 22, cx + 28):
        eye = p.ellipse(ex, cy - 3, 2.6, 3.4)
        p.fill(eye, rgb("3a3460"))
        p.fill(p.ellipse(ex - 0.8, cy - 4.4, 1, 1.2), rgb("ffffff"))
    for k in range(2):  # feathery antennae
        ant = p.tapered(bezier((cx + 24 + k * 4, cy - 10), (cx + 26 + k * 6, cy - 22), (cx + 34 + k * 6, cy - 28), (cx + 38 + k * 4, cy - 26), 10), 2.0, 1.0)
        p.fill(ant, rgb("8a80aa"))
    for k in range(4):  # sparkles shed from the wings
        a = t + k * 1.6
        sx, sy = cx - 30 + math.cos(a) * 14, cy + 26 + (phase * 7 + k * 11) % 20
        m = p.ellipse(sx, sy, 1.8, 1.8)
        p.glow(m, rainbow[k % 5][:3] + (0.9,), 3)
        p.fill(m, rgb("ffffff"))
    p.outline(rgb("23284a"), 1.3)
    return p


CREATURES = {
    "shardling": lambda: write_sheet("shardling", [shardling(i).result() for i in range(6)], 6,
                                     {"crawl": {"frames": [0, 1, 2, 3, 4, 5], "fps": 8, "loop": True}}),
    "prism_moth": lambda: write_sheet("prism_moth", [prism_moth(i).result() for i in range(4)], 4,
                                      {"float": {"frames": [0, 1, 2, 3], "fps": 8, "loop": True}}),
    "gustling": lambda: write_sheet("gustling", [gustling(i).result() for i in range(4)], 4,
                                    {"float": {"frames": [0, 1, 2, 3], "fps": 6, "loop": True}}),
}

if __name__ == "__main__":
    wanted = set(sys.argv[1:])
    for name, draw in CREATURES.items():
        if not wanted or name in wanted:
            draw()
