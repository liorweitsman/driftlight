"""Paints the world map shown in the World Map window (M): a dusk sky over a sea of clouds with the
continents as groups of floating islands. Map pins, names and paths are drawn in Godot on top
(scripts/ui/world_map_window.gd), so this is only the painted background.

The map is 1440x720 at the HUD's 1920x1080 layout size. Continent centres must match
WorldAtlas.CONTINENTS (scripts/systems/world_atlas.gd).

Writes assets/ui/world_map.png.  Run:  python3 tools/art/draw_worldmap.py   (about 30 s)
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np

from paint import Paint, bezier, mix, rgb, smooth_closed

ROOT = Path(__file__).resolve().parents[2]
W, H = 1440, 720
OUTLINE = rgb("2a1f3a")
rng = random.Random(7)


def island(p: Paint, cx: float, cy: float, rx: float, depth: float, top: tuple, top_sh: tuple,
           rock: tuple, rock_sh: tuple, seed: int) -> None:
    """One floating island: a flat grassy top and a rocky underside that tapers to a point."""
    r = random.Random(seed)
    top_pts = [(cx - rx + rx * 2 * t, cy - math.sin(math.pi * t) * rx * 0.16 + r.uniform(-2, 2))
               for t in np.linspace(0, 1, 9)]
    under = [(cx + rx * 0.92, cy + 6), (cx + rx * 0.55, cy + depth * 0.45), (cx + rx * 0.18, cy + depth * 0.8),
             (cx + r.uniform(-6, 6), cy + depth), (cx - rx * 0.25, cy + depth * 0.7),
             (cx - rx * 0.6, cy + depth * 0.38), (cx - rx * 0.94, cy + 6)]
    body = p.poly(smooth_closed(top_pts + under, 6, 0.6))
    p.fill(body, p.linear((cx, cy), (cx, cy + depth), rock, rock_sh))
    for k in range(4):  # strata lines
        y = cy + depth * (0.18 + 0.17 * k)
        p.fill(p.tapered(bezier((cx - rx * 0.8, y), (cx - rx * 0.3, y + 5), (cx + rx * 0.3, y - 4), (cx + rx * 0.8, y), 16),
                         2.0, 2.0) * body, rock_sh, 0.45)
    cap = p.poly(smooth_closed(top_pts + [(cx + rx * 0.98, cy + 10), (cx, cy + 16), (cx - rx * 0.98, cy + 10)], 6, 0.7))
    p.fill(cap, top)
    p.shade_edge(cap, 0, 4, top_sh, 0.9)
    p.shade_edge(cap, 0, -2.5, mix(top, rgb("ffffff"), 0.4), 0.8)
    p.ink(body, OUTLINE, 1.6, 0.8)
    p.ink(cap, OUTLINE, 1.4, 0.6)


def tree(p: Paint, x: float, y: float, s: float, leaf: tuple) -> None:
    p.fill(p.tapered([(x, y), (x, y - 10 * s)], 2.2 * s, 1.6 * s), rgb("6a4a32"))
    crown = p.ellipse(x, y - 13 * s, 7 * s, 6 * s)
    p.fill(crown, leaf)
    p.shade_edge(crown, 2, 2, mix(leaf, rgb("000000"), 0.3))
    p.ink(crown, OUTLINE, 1.0, 0.6)


def crystal(p: Paint, x: float, y: float, h: float, c: tuple) -> None:
    shard = p.poly([(x - h * 0.22, y), (x - h * 0.12, y - h * 0.75), (x, y - h), (x + h * 0.14, y - h * 0.7), (x + h * 0.2, y)])
    p.glow(shard, mix(c, rgb("ffffff"), 0.3), 6, 0.5)
    p.fill(shard, c)
    p.fill(p.poly([(x - h * 0.05, y - h * 0.1), (x - h * 0.02, y - h * 0.85), (x + h * 0.06, y - h * 0.2)]), rgb("ffffff", 0.6))
    p.ink(shard, OUTLINE, 1.1, 0.7)


def cloud(p: Paint, cx: float, cy: float, w: float, color: tuple, opacity: float) -> None:
    puffs = sum(p.ellipse(cx + (i - 2) * w * 0.2, cy - math.sin(i / 4 * math.pi) * w * 0.12, w * 0.18, w * 0.11)
                for i in range(5)).clip(0, 1)
    base = p.ellipse(cx, cy + w * 0.03, w * 0.5, w * 0.07)
    p.fill((puffs + base).clip(0, 1), color, opacity)


def main() -> None:
    p = Paint(W, H, ss=2)
    p.fill(np.ones((p.H, p.W), np.float32), p.linear((0, 0), (0, H), rgb("2b2e6e"), rgb("f2b38c")))
    p.fill(np.ones((p.H, p.W), np.float32), p.radial(980, 560, 520, rgb("ffd9a0", 0.55), rgb("ffd9a0", 0.0)))
    for _ in range(140):  # stars in the upper sky
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.4)
        r = rng.uniform(0.6, 1.8)
        p.fill(p.ellipse(x, y, r, r), rgb("ffffff", rng.uniform(0.3, 0.9)))
    for _ in range(18):  # far clouds
        cloud(p, rng.uniform(0, W), rng.uniform(H * 0.25, H * 0.7), rng.uniform(160, 300), rgb("f6d0d8"), 0.25)
    # Windward Isles: green islands, left of centre
    for cx, cy, rx, d, s in ((330, 330, 150, 120, 1), (170, 250, 70, 60, 2), (500, 230, 80, 64, 3), (210, 430, 90, 70, 4),
                             (470, 420, 60, 50, 5)):
        island(p, cx, cy, rx, d, rgb("7cc46a"), rgb("4f8a4a"), rgb("b08a66"), rgb("6a4c3a"), s)
        for k in range(int(rx // 30)):
            tree(p, cx - rx * 0.6 + k * 30 + rng.uniform(-6, 6), cy - 4, 1.2, rgb("5aa85a"))
    p.fill(p.tapered([(330, 300), (330, 262)], 9, 7), rgb("f2ece0"))  # Windlight's lighthouse
    p.fill(p.tapered([(330, 288), (330, 280)], 9.5, 9.5), rgb("d8504a"))
    p.glow(p.ellipse(330, 258, 6, 6), rgb("fff2b0"), 8, 0.9)
    # Glass Reach: violet and teal crystal islands, upper right
    for cx, cy, rx, d, s in ((1000, 220, 140, 110, 11), (1180, 160, 80, 70, 12), (1210, 300, 90, 76, 13), (850, 150, 60, 50, 14)):
        island(p, cx, cy, rx, d, rgb("b8a8e8"), rgb("7a68b8"), rgb("6a6a9a"), rgb("3a3a62"), s)
        for k in range(int(rx // 26)):
            crystal(p, cx - rx * 0.65 + k * 26 + rng.uniform(-5, 5), cy - 2, rng.uniform(18, 34),
                    rgb(rng.choice(["8fe3ff", "c9a2ff", "9ff0d8"])))
    # Cloudfloor: islands half sunk into a thick cloud bank, lower right, with a bell tower
    for cx, cy, rx, d, s in ((1060, 520, 160, 90, 21), (1270, 560, 90, 60, 22), (860, 560, 80, 54, 23)):
        island(p, cx, cy, rx, d, rgb("e8d8b8"), rgb("b0987a"), rgb("8a7a8a"), rgb("4a4058"), s)
    tower = p.poly([(1050, 520), (1052, 452), (1068, 452), (1070, 520)])
    p.fill(tower, rgb("d8cfc0"))
    p.fill(p.poly([(1046, 452), (1060, 428), (1074, 452)]), rgb("6a5a8a"))
    p.ink(tower, OUTLINE, 1.2, 0.7)
    # Deepwood: dark mossy islands crowded with tall trees and glowing caps, lower left
    deep = ((300, 518, 165, 100, 31), (565, 548, 100, 74, 32), (120, 575, 62, 50, 33))
    for cx, cy, rx, d, s in deep:
        island(p, cx, cy, rx, d, rgb("5f9a52"), rgb("35633a"), rgb("7a5a44"), rgb("3e2c28"), s)
    for cx, cy, rx, _d, _s in deep:
        n = int(rx // 12)
        for k in range(n):
            x = cx - rx * 0.8 + k * rx * 1.6 / (n - 1) + rng.uniform(-3, 3)
            tree(p, x, cy - 3 + rng.uniform(-2, 3), rng.uniform(1.3, 1.9), rgb(rng.choice(["3f7d46", "4d8f4a", "2f6a44"])))
        for _ in range(int(rx // 40)):  # glowing mushrooms between the trunks
            x = cx + rng.uniform(-rx * 0.7, rx * 0.7)
            p.glow(p.ellipse(x, cy - 2, 3, 2), rgb("9ff0c0"), 7, 0.8)
    big = sum(p.ellipse(612 + dx, 488 + dy, r, r * 0.9)  # the Elder Tree: a clumpy crown on a thick trunk
              for dx, dy, r in ((0, 0, 20), (-16, 8, 14), (16, 8, 14), (-8, -14, 13), (10, -12, 13))).clip(0, 1)
    p.fill(p.tapered([(612, 546), (612, 494)], 10, 5), rgb("5a3e2c"))
    p.glow(big, rgb("c8ffb0"), 10, 0.4)
    p.fill(big, rgb("4f9a58"))
    p.shade_edge(big, 4, 4, rgb("2d5a38"))
    p.ink(big, OUTLINE, 1.2, 0.7)
    # Sunfall Isles: sandy islands ringed by turquoise shallows, with palms, in the middle
    for cx, cy, rx, d, s in ((760, 390, 110, 84, 41), (885, 418, 56, 46, 42), (650, 400, 40, 34, 43)):
        p.fill(p.ellipse(cx, cy + 4, rx * 1.12, rx * 0.16), rgb("6ae0e0", 0.55))  # shallows
        island(p, cx, cy, rx, d, rgb("f4dca0"), rgb("c8a868"), rgb("c08a5a"), rgb("6a4430"), s)
        for k in range(max(2, int(rx // 26))):
            x = cx - rx * 0.6 + k * 26 + rng.uniform(-4, 4)
            lean = rng.uniform(-4, 4)
            p.fill(p.tapered([(x, cy - 2), (x + lean, cy - 22)], 2.2, 1.4), rgb("a87a4a"))
            for a in (-150, -110, -70, -30, 10):
                ang = math.radians(a)
                p.fill(p.tapered([(x + lean, cy - 22), (x + lean + math.cos(ang) * 12, cy - 22 + math.sin(ang) * 6 + 5)], 2.4, 0.6),
                       rgb("3aa85a"))
    # Sandsea: golden dune islands with red-rock cliffs, cacti and a domed town, top centre
    for cx, cy, rx, d, s in ((690, 150, 92, 74, 51), (588, 108, 42, 36, 52), (770, 92, 34, 30, 53)):
        island(p, cx, cy, rx, d, rgb("f0c87a"), rgb("c89850"), rgb("c8683e"), rgb("6a2e22"), s)
        for k in range(max(1, int(rx // 30))):  # little cacti
            x = cx - rx * 0.5 + k * 30 + rng.uniform(-4, 4)
            p.fill(p.tapered([(x, cy - 1), (x, cy - 16)], 3.2, 2.6), rgb("4f9a4a"))
            p.fill(p.tapered([(x, cy - 8), (x + 5, cy - 9), (x + 5, cy - 14)], 2, 1.8), rgb("4f9a4a"))
    for dx in (-6, 8):  # Dunehaven's domes and windcatcher
        dome = p.ellipse(700 + dx, 146, 8, 9) * p.poly([(680, 130), (730, 130), (730, 147), (680, 147)])
        p.fill(dome, rgb("3aa8b0"))
        p.ink(dome, OUTLINE, 1.0, 0.7)
    tower = p.poly([(716, 148), (716, 124), (724, 124), (724, 148)])
    p.fill(tower, rgb("ecd0a4"))
    p.ink(tower, OUTLINE, 1.0, 0.7)
    # Frostpeak: snowy islands topped with white peaks and dark pines, top left
    for cx, cy, rx, d, s in ((250, 100, 100, 66, 61), (420, 76, 42, 32, 62), (96, 128, 40, 30, 63)):
        island(p, cx, cy, rx, d, rgb("f4f8ff"), rgb("b8c8e0"), rgb("8a9ab8"), rgb("3a4460"), s)
        for k in range(max(1, int(rx // 22))):  # little pines
            x = cx - rx * 0.7 + k * 22 + rng.uniform(-3, 3)
            pine = p.poly([(x - 6, cy - 1), (x, cy - 20), (x + 6, cy - 1)])
            p.fill(pine, rgb("2f6a54"))
            p.fill(p.poly([(x - 3, cy - 12), (x, cy - 20), (x + 3, cy - 12)]), rgb("ffffff"))
    peak = p.poly([(196, 98), (236, 32), (262, 64), (280, 44), (318, 98)])  # the summit and the thief's tower
    p.fill(peak, p.linear((0, 32), (0, 98), rgb("ffffff"), rgb("a8b8d8")))
    p.ink(peak, OUTLINE, 1.2, 0.7)
    p.fill(p.poly([(233, 36), (239, 36), (237, 10)]), rgb("2a2440"))
    p.glow(p.ellipse(237, 10, 3, 3), rgb("ffe0a0"), 8, 0.9)
    for _ in range(26):  # the cloud sea along the bottom
        cloud(p, rng.uniform(-100, W + 100), rng.uniform(H * 0.82, H * 1.02), rng.uniform(240, 420), rgb("fff0f0"), 0.55)
    for _ in range(10):  # wisps drifting over the islands
        cloud(p, rng.uniform(0, W), rng.uniform(H * 0.3, H * 0.8), rng.uniform(120, 220), rgb("ffffff"), 0.18)
    edge = np.ones((p.H, p.W), np.float32)  # soft vignette
    p.fill(edge, p.radial(W / 2, H / 2, W * 0.62, rgb("000000", 0.0), rgb("120f2a", 0.45), 2.2))
    out = ROOT / "assets" / "ui" / "world_map.png"
    p.result().save(out, optimize=True)
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
