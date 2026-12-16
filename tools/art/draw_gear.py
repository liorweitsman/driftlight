"""Equipment icons (96x96), drawn as vector art (SVG) in the same way as the hero classes and the
bosses: bezier shapes with banded cel shading (light from the upper left), a highlight crescent and
a dark outline, rendered by Chromium and scaled down.

Every piece is its own object with its own outline, not a recolour of a shared shape: many are
everyday things put to a new use (a fishing rod strung as a bow, a barrel worn as armour, flower
pots for boots). The names in tools/data/build_gear.py match what is drawn here.

    python3 tools/art/draw_gear.py               # every gear icon -> assets/items/<id>.png
    python3 tools/art/draw_gear.py gale_saber    # only those named
    python3 tools/art/draw_gear.py sheets        # docs/equips/<type>.png contact sheets
"""
from __future__ import annotations

import html
import json
import math
import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from PIL import Image

import draw_bosses as B
from draw_bosses import blob, curve, ellipse, limb, poly, spikes

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "data"))
import build_gear  # noqa: E402  (names, slots and levels for the contact sheets)

DOCS = ROOT / "docs" / "equips"
SIZE = 96
SS = 4                      # rendered at 4x, then scaled down
INK = B.INK
LINE = 2.4                  # outline
FINE = 1.2                  # inner lines
ANG = 0.0                   # the current tilt, so shading keeps its light from the upper left
TIER = 0                    # grandeur of the piece being drawn (see grandeur()); higher tiers get trim on every shape


# ---------------------------------------------------------------- colour

def _rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mixh(a: str, b: str, t: float) -> str:
    ra, rb = _rgb(a), _rgb(b)
    return "#%02x%02x%02x" % tuple(round(ra[i] + (rb[i] - ra[i]) * t) for i in range(3))


def tone(base: str, light: str | None = None) -> dict:
    """A four-band palette from one colour (deep, shadow, base, light)."""
    return B.pal(mixh(base, "#141626", 0.55), mixh(base, "#141626", 0.3), base, light or mixh(base, "#ffffff", 0.45))


WOOD, DARKWOOD, PALEWOOD = tone("#a8763e"), tone("#6a4a2c"), tone("#d8b888")
STEEL, IRON = tone("#b8c4d0"), tone("#56606e")
BRASS, GOLD = tone("#d4a24a"), tone("#f0c040", "#fff2a8")
ROPE, LEATHER = tone("#c49a5e"), tone("#8a5a3a")
GLASS, VIOLET = tone("#bfeeff", "#ffffff"), tone("#b09ae8")
LEAF, MOSS = tone("#5aa84a"), tone("#4a8a3a")
CORAL, PINK = tone("#f0806a"), tone("#f08ab0")
SAND, LAPIS = tone("#e8c890"), tone("#3a5ab8")
ICE, SNOW = tone("#cfeeff", "#ffffff"), tone("#eef4fc", "#ffffff")
RED, BLUE, TEAL = tone("#d84a4a"), tone("#4a7ad8"), tone("#3ab8b0")
CLOTH, CREAM = tone("#e9e2cc"), tone("#f4ecd8", "#ffffff")
TERRACOTTA, RUBBER = tone("#d07a4a"), tone("#e8c030")


# ---------------------------------------------------------------- drawing helpers

def put(s: str) -> None:
    B.S.items.append(s)


def pp(d: str, pl: dict, s: tuple = (5, 4), line: float = LINE, hi: float = 0.5, rim: bool = True) -> None:
    """A cel-shaded shape. The shading offset is turned against the current tilt so the light
    always comes from the upper left of the icon."""
    a = math.radians(-ANG)
    sx, sy = s
    B.part(d, pl, shift=(sx * math.cos(a) - sy * math.sin(a), sx * math.sin(a) + sy * math.cos(a)),
           line=line, rim=B.RIM if rim else None, hi=hi)
    if TIER >= 1 and line >= 1.6:
        trim(d, line)


# ---------------------------------------------------------------- grandeur: top gear looks it

TRIM_COLOURS = {1: "#c8945a", 2: "#e4eefa", 3: "#ffd45e"}      # brass piping, then silver, then gold
TRIM_MIN_SIZE = {1: 14, 2: 7, 3: 7}    # fine pieces trim only their big shapes
AURA_COLOURS = ["#ffffff", "#8af09a", "#7ab8ff", "#c89aff", "#ffcf5a"]   # by rarity


def grandeur(level: int, rarity: int) -> int:
    """0 humble, 1 fine, 2 grand (every level 50+ piece), 3 top. Level counts most; rarity adds 8 levels a step."""
    score = level + 8 * rarity
    return 0 if score < 30 else 1 if score < 50 else 2 if score < 64 else 3


def _size(d: str) -> float:
    nums = [float(v) for v in __import__("re").findall(r"-?\d+\.?\d*", d)]
    xs, ys = nums[0::2], nums[1::2]
    return min(max(xs) - min(xs), max(ys) - min(ys)) if xs and ys else 0.0


def trim(d: str, line: float) -> None:
    """A metal piping just inside a shape's outline (fine, grand and top pieces), on shapes big enough to carry it."""
    tier = min(TIER, 3)
    if _size(d) < TRIM_MIN_SIZE[tier]:
        return
    cid = B.S.uid("t")
    B.S.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
    colour = TRIM_COLOURS[tier]
    put(f'<g clip-path="url(#{cid})"><path d="{d}" fill="none" stroke="{INK}" stroke-width="{line * 2.0 + 3.2:.1f}" '
        f'stroke-linejoin="round" opacity=".55"/><path d="{d}" fill="none" stroke="{colour}" '
        f'stroke-width="{line * 2.0 + 1.6:.1f}" stroke-linejoin="round"/></g>')
    B.outline(d, line)


def backdrop(tier: int, rarity: int) -> None:
    """Behind a grand piece: an aura in its rarity colour; top pieces add a burst of light rays."""
    colour = AURA_COLOURS[rarity]
    if tier >= 3:
        rays = []
        for k in range(12):
            a = math.radians(k * 30 + 15)
            w = math.radians(5 if k % 2 else 3)
            r = 62 if k % 2 else 52
            rays.append(f"M 48,48 L {48 + r * math.cos(a - w):.1f},{48 + r * math.sin(a - w):.1f} "
                        f"L {48 + r * math.cos(a + w):.1f},{48 + r * math.sin(a + w):.1f} Z")
        gid = B.S.uid("ray")
        B.S.defs.append(f'<radialGradient id="{gid}" cx="48" cy="48" r="62" gradientUnits="userSpaceOnUse">'
                        f'<stop offset=".2" stop-color="{colour}" stop-opacity=".55"/>'
                        f'<stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient>')
        put(f'<path d="{" ".join(rays)}" fill="url(#{gid})"/>')
    if tier >= 2:
        glow(48, 48, 58 if tier >= 3 else 48, colour, 0.5 if tier >= 3 else 0.32)
    elif rarity >= 3:
        glow(48, 48, 42, colour, 0.22)      # a low-level epic or legendary still glows a little


def sparkles(tier: int, rarity: int) -> None:
    """Twinkles around a grand piece (more on top pieces)."""
    if tier < 2 and rarity < 3:
        return
    spots = [(10, 14, 5), (86, 22, 4), (80, 86, 5.5), (14, 80, 3.5)]
    if tier < 2:
        spots = spots[::2]
    if tier >= 3:
        spots += [(48, -2, 4.5), (98, 56, 3.5), (-2, 48, 4), (60, 98, 3)]
    for x, y, r in spots:
        spark(x, y, r * 1.6, AURA_COLOURS[rarity])
        spark(x, y, r, "#ffffff")


def dl(d: str, color: str = INK, width: float = FINE, opacity: float = 1.0) -> None:
    B.detail(d, color, width, opacity=opacity)


def fl(d: str, color: str, opacity: float = 1.0) -> None:
    B.flat(d, color, opacity)


def ol(d: str, width: float = LINE) -> None:
    B.outline(d, width)


def rr(x0: float, y0: float, x1: float, y1: float, r: float = 3.0) -> str:
    """A rounded rectangle."""
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    return (f"M {x0 + r:.1f},{y0:.1f} H {x1 - r:.1f} Q {x1:.1f},{y0:.1f} {x1:.1f},{y0 + r:.1f} V {y1 - r:.1f} "
            f"Q {x1:.1f},{y1:.1f} {x1 - r:.1f},{y1:.1f} H {x0 + r:.1f} Q {x0:.1f},{y1:.1f} {x0:.1f},{y1 - r:.1f} "
            f"V {y0 + r:.1f} Q {x0:.1f},{y0:.1f} {x0 + r:.1f},{y0:.1f} Z")


def circ(cx: float, cy: float, r: float) -> str:
    return ellipse(cx, cy, r, r)


def stick(pts: list, w0: float, pl: dict, w1: float | None = None, s: tuple = (3, 2.5), line: float = LINE) -> None:
    pp(limb(pts, w0, w0 if w1 is None else w1), pl, s, line=line)


def bands(p0: tuple, p1: tuple, w: float, n: int, color: str = INK, width: float = FINE) -> None:
    """n lines across a stick (grip wraps, bamboo nodes)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln * w / 2, dx / ln * w / 2
    for k in range(n):
        t = (k + 0.5) / n
        x, y = p0[0] + dx * t, p0[1] + dy * t
        dl(f"M {x - nx:.1f},{y - ny - 1:.1f} L {x + nx:.1f},{y + ny + 1:.1f}", color, width)


def text(x: float, y: float, t: str, size: float, color: str = INK) -> None:
    put(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-weight="bold" font-size="{size}" '
        f'text-anchor="middle" fill="{color}">{html.escape(t)}</text>')


def glow(cx: float, cy: float, r: float, color: str, strength: float = 0.6) -> None:
    B.glow(cx, cy, r, color, strength)


def gem(cx: float, cy: float, r: float, core: str, edge: str, glow_r: float = 0) -> None:
    B.gem(cx, cy, r, r, core, edge, line=1.6, glow_r=glow_r)


def dot(cx: float, cy: float, r: float, color: str, line: float = 1.0) -> None:
    put(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{color}" stroke="{INK}" stroke-width="{line}"/>')


def spark(cx: float, cy: float, r: float, color: str = "#ffffff") -> None:
    """A small four-point twinkle."""
    fl(poly([(cx, cy - r), (cx + r * .25, cy - r * .25), (cx + r, cy), (cx + r * .25, cy + r * .25), (cx, cy + r),
              (cx - r * .25, cy + r * .25), (cx - r, cy), (cx - r * .25, cy - r * .25)]), color, 0.95)


@contextmanager
def tilt(ang: float, scale: float = 1.0, dx: float = 0.0, dy: float = 0.0):
    """Draw an upright object (tip at the top) turned by `ang` degrees about the icon's centre."""
    global ANG
    old = ANG
    put(f'<g transform="translate({48 + dx:.1f} {48 + dy:.1f}) rotate({ang:.1f}) scale({scale:.3f}) translate(-48 -48)">')
    ANG = old + ang
    yield
    ANG = old
    put("</g>")


def weapon(ang: float = 45, scale: float = 0.92, dx: float = 0.0, dy: float = 0.0):
    return tilt(ang, scale, dx, dy)


def pair(fn, a: float = -28, b: float = 28, scale: float = 0.74, gap: float = 10, flip_second: bool = True) -> None:
    """Two of the same blade, crossed or fanned (paired daggers)."""
    with tilt(a, scale, -gap, 0):
        fn(0)
    with tilt(b, scale, gap, 0):
        if flip_second:
            put('<g transform="translate(96 0) scale(-1 1)">')
        fn(1)
        if flip_second:
            put("</g>")


# ---------------------------------------------------------------- ornament for grand and top pieces

JEWELS = {"ice": ("#ffffff", "#5aa8e0"), "ruby": ("#ffd0d8", "#d8304a"), "emerald": ("#e8ffd8", "#3aa84a"),
          "sapphire": ("#d8e8ff", "#3a5ad8"), "amethyst": ("#f0e0ff", "#9a4ad8"), "sun": ("#fff8d0", "#e89a20"),
          "teal": ("#c8fff0", "#1a8a80"), "pearl": ("#ffffff", "#c8c0dc")}


def gilt(d: str, w: float = 1.6, colour: str = "#ffd45e") -> None:
    """A gold inlay line (on a dark edge so it reads on any colour)."""
    dl(d, INK, w + 2.2)
    dl(d, colour, w)


def stud(x: float, y: float, r: float = 2.0) -> None:
    """A gold rivet."""
    dot(x, y, r, "#ffd45e", 0.9)
    fl(circ(x - r * .3, y - r * .3, r * .35), "#fff8d8")


def jewel(x: float, y: float, r: float, kind: str = "ice", halo: bool = True) -> None:
    """A set gem; `halo` gives it a soft glow."""
    core, edge = JEWELS[kind]
    gem(x, y, r, core, edge, r * 2.4 if halo else 0)


# ---------------------------------------------------------------- swords (Wanderer and Warrior)

def driftwood_sword() -> None:
    """A washed-up plank cut to a point, with a rope-wrapped grip and one bent nail."""
    with weapon(45):
        plank = poly([(38, 8), (48, -8), (58, 8), (58, 70), (38, 70)])
        pp(plank, PALEWOOD, (5, 4))
        for y in (20, 44):
            dl(curve([(42, y), (46, y + 6), (43, y + 14)]), "#8a6a44", 1.0)
        pp(ellipse(52, 32, 3.2, 4.4), DARKWOOD, (1, 1), line=1.2)
        dl(curve([(40, 56), (45, 58), (54, 55)]), "#8a6a44", 1.0)
        stick([(48, 68), (48, 100)], 11, ROPE, s=(2, 2))
        bands((48, 70), (48, 100), 11, 7, "#6a4a2a", 1.1)
        dl("M 55,60 L 60,58 L 62,62", "#56606e", 2.2)


def gale_saber() -> None:
    """A rooftop weathervane: an arrow blade with a fin, the compass cross for a guard."""
    with weapon(45):
        pp(limb([(48, 66), (48, 10)], 6, 4), BRASS, (2, 2))
        pp(poly([(48, -10), (58, 12), (48, 8), (38, 12)]), BRASS, (3, 3))
        pp(blob([(50, 30), (66, 22), (70, 40), (62, 52), (50, 50)], 0.8), tone("#5bc0e8"), (3, 3))
        dl(curve([(54, 34), (63, 32)]), INK, 1.0)
        dl(curve([(54, 42), (64, 42)]), INK, 1.0)
        for x0, y0, x1, y1 in ((30, 68, 66, 68), (48, 60, 48, 76)):
            stick([(x0, y0), (x1, y1)], 3.4, IRON, s=(1, 1), line=1.6)
        text(25, 71, "W", 8, "#2a4a7a")
        text(71, 71, "E", 8, "#2a4a7a")
        stick([(48, 76), (48, 98)], 9, tone("#2a4a7a"), s=(2, 2))
        bands((48, 78), (48, 98), 9, 5, "#9fe2ff", 1.0)
        dot(48, 101, 4.4, BRASS["base"], 1.6)


def prism_edge() -> None:
    """A long glass letter opener with a faceted handle and a violet gem."""
    with weapon(45):
        glow(48, 30, 30, "#bff4ff", 0.35)
        blade = poly([(48, -10), (55, 20), (53, 62), (43, 62), (41, 20)])
        pp(blade, GLASS, (4, 3))
        dl("M 48,-6 L 48,60", "#6ab8e0", 1.2)
        dl("M 44,22 L 52,26", "#ffffff", 1.0, 0.8)
        pp(rr(38, 61, 58, 67, 2), GOLD, (2, 2))
        pp(poly([(44, 67), (52, 67), (54, 76), (52, 90), (44, 90), (42, 76)]), VIOLET, (3, 3))
        dl("M 48,68 L 48,89", "#4e4488", 1.0)
        gem(48, 97, 7, "#e8d8ff", "#6a4ea0", 12)


def mossbark_blade() -> None:
    """Half of a pair of hedge shears: a long bevelled blade, a brass pivot, a mossy wooden handle."""
    with weapon(40):
        blade = blob([(46, -8), (55, 4), (56, 50), (42, 54), (40, 6)], 0.6)
        pp(blade, STEEL, (4, 3))
        dl(curve([(52, 2), (52, 48)]), "#7a8a98", 1.0)
        pp(circ(48, 56, 6), BRASS, (2, 2), line=1.8)
        dot(48, 56, 1.8, "#6e4a1c", 0.8)
        stick([(46, 62), (42, 80), (44, 102)], 10, WOOD, s=(3, 2))
        pp(blob([(38, 70), (44, 64), (50, 68), (48, 76), (40, 78)]), MOSS, (2, 2), line=1.4)
        for y in (86, 94):
            dl(f"M 39,{y} L 48,{y + 1}", "#5a3e28", 1.0)


def coralfang_sabre() -> None:
    """A long curved filleting knife with a cork handle that floats, and a coral bead."""
    with weapon(45):
        blade = "M 44,64 C 40,40 42,14 58,-6 C 56,16 54,40 54,64 Z"
        pp(blade, STEEL, (4, 3))
        dl("M 52,4 C 49,22 49,42 50,60", "#8aa8c8", 1.0)
        pp(blob([(40, 62), (58, 62), (62, 68), (36, 68)], 0.6), CORAL, (2, 2), line=1.8)
        pp(rr(42, 68, 54, 96, 5), tone("#d8b07a"), (3, 2))
        for x, y in ((45, 74), (50, 80), (46, 88), (51, 92)):
            fl(circ(x, y, 1.2), "#8a6a40")
        pp(circ(48, 101, 5), PINK, (2, 2), line=1.8)


def dunecutter() -> None:
    """A sundial: the dial is the guard, its tall pointer is the blade."""
    with weapon(45):
        pp(poly([(46, 62), (46, -8), (60, 62)]), BRASS, (3, 3))
        dl("M 48,0 L 48,58", "#f2cf7c", 1.0)
        pp(ellipse(48, 66, 20, 7), SAND, (3, 2))
        for k in range(9):
            a = math.pi + k * math.pi / 8
            x, y = 48 + math.cos(a) * 16, 66 + math.sin(a) * 5
            dl(f"M {x:.1f},{y:.1f} L {48 + math.cos(a) * 19:.1f},{66 + math.sin(a) * 6.2:.1f}", INK, 1.0)
        fl(poly([(48, 66), (60, 70), (44, 71)]), "#a8885a", 0.6)
        stick([(48, 72), (48, 98)], 9, tone("#6a3a2a"), s=(2, 2))
        bands((48, 74), (48, 98), 9, 4, "#e8c46a", 1.4)
        pp(spikes(48, 102, 3, 6, 6), GOLD, (1, 1), line=1.4)


def icicle_blade() -> None:
    """An ice saw for cutting lake blocks: a wide toothed blade and a D-shaped wooden grip."""
    with weapon(45):
        teeth = [(36, 62)]
        for k in range(9):
            y = 58 - k * 6.4
            teeth += [(30 + k * 0.4, y - 3.2), (36 + k * 0.6, y - 6.4)]
        saw = poly(teeth + [(46, -6), (56, 4), (56, 62)])
        pp(saw, ICE, (4, 3))
        dl("M 50,6 L 50,58", "#8ac8f0", 1.0)
        dl("M 44,14 L 46,30", "#ffffff", 1.4, 0.8)
        pp("M 36,62 H 60 V 70 C 66,76 66,96 56,100 H 40 C 30,96 30,76 36,70 Z", WOOD, (3, 3))
        pp(rr(40, 74, 56, 94, 5), tone("#2a3a5a"), (1, 1), line=1.6, hi=0)
        dot(41, 66, 1.6, STEEL["base"])
        dot(55, 66, 1.6, STEEL["base"])
        for y in (16, 30, 44):
            dl(f"M 40,{y} L 44,{y + 4} L 40,{y + 8}", "#5ab8f0", 1.2)
        pp(rr(34, 60, 62, 64, 1.5), tone("#c8d8ec"), (1, 1), line=1.2)
        jewel(48, 84, 4.2, "ice")


# ---------------------------------------------------------------- greatswords (Warrior)

def anchor_broadsword() -> None:
    """An anchor's shank as the blade, its flukes for a guard and its ring for a pommel."""
    with weapon(45):
        pp(poly([(42, 2), (48, -12), (54, 2), (54, 66), (42, 66)]), IRON, (4, 3))
        dl("M 48,-6 L 48,62", "#76808f", 1.0)
        pp(rr(32, 24, 64, 30, 2), IRON, (2, 2), line=1.8)
        fluke = ("M 24,56 C 26,74 38,80 48,80 C 58,80 70,74 72,56 L 78,62 L 74,48 L 62,54 L 67,56 "
                 "C 64,68 56,72 48,72 C 40,72 32,68 29,56 L 34,54 L 22,48 L 18,62 Z")
        pp(fluke, IRON, (3, 3))
        stick([(48, 78), (48, 96)], 9, ROPE, s=(2, 2))
        bands((48, 80), (48, 96), 9, 4, "#5a3a1e", 1.0)
        put(f'<circle cx="48" cy="102" r="5.5" fill="none" stroke="{INK}" stroke-width="5"/>'
            f'<circle cx="48" cy="102" r="5.5" fill="none" stroke="{IRON["light"]}" stroke-width="2.2"/>')


def rudder_cleaver() -> None:
    """A small boat's rudder: a tall slab with one straight and one curved edge, iron hinge bands
    and the tiller as its handle."""
    with weapon(45):
        slab = "M 42,-6 L 54,-6 C 66,10 68,40 60,62 L 42,62 Z"
        pp(slab, tone("#4a8a9a"), (4, 3))
        for y in (8, 30, 52):
            pp(rr(38, y, 50, y + 5, 1.5), IRON, (1, 1), line=1.4, hi=0.3)
        dl(curve([(50, 4), (58, 30), (54, 56)]), "#2a5a6a", 1.0)
        fl(poly([(44, 18), (48, 18), (46, 40)]), "#ffffff", 0.25)
        stick([(46, 62), (48, 102)], 8, WOOD, w1=10, s=(2, 2))
        bands((47, 88), (48, 100), 10, 3, "#5a3e28", 1.0)


def aurora_blade() -> None:
    """A greatsword of stained glass: lead lines between green, teal and violet panes."""
    with weapon(45):
        glow(48, 28, 34, "#8af0e0", 0.35)
        outline_pts = [(48, -12), (60, 6), (60, 64), (36, 64), (36, 6)]
        pp(poly(outline_pts), tone("#6ad8c8", "#d8fff4"), (4, 3))
        panes = [([(48, -10), (58, 6), (48, 14), (38, 6)], "#b0f0d0"),
                 ([(37, 8), (48, 16), (48, 36), (37, 30)], "#9a8ae8"),
                 ([(59, 8), (59, 30), (48, 36), (48, 16)], "#6ad8a8"),
                 ([(37, 32), (48, 38), (48, 62), (37, 62)], "#6ad8c8"),
                 ([(59, 32), (59, 62), (48, 62), (48, 38)], "#c8a0f0")]
        for pts, c in panes:
            fl(poly(pts), c, 0.85)
            dl(poly(pts), "#2a2450", 1.4)
        spark(42, 22, 4)
        pp(blob([(26, 62), (70, 62), (74, 70), (22, 70)], 0.5), GOLD, (2, 2), line=1.8)
        stick([(48, 70), (48, 96)], 9, tone("#5a3a8a"), s=(2, 2))
        bands((48, 72), (48, 96), 9, 5, "#ffd04a", 1.0)
        gem(48, 101, 5, "#d8fff4", "#3a8a7a")


def thornheart_greatsword() -> None:
    """A two-handled crosscut saw whose teeth are Thornback thorns."""
    with weapon(45):
        body = "M 42,-2 C 52,-4 58,10 58,30 L 58,70 L 40,70 L 40,10 Z"
        teeth = []
        for k in range(10):
            y = 66 - k * 7
            teeth += [(58, y), (66, y - 2.5), (58, y - 5)]
        pp(body, tone("#b8c8a0"), (4, 3))
        pp(poly([(57, 70)] + teeth + [(57, -2)]), tone("#6a8a3a"), (2, 2), line=1.6)
        dl("M 46,6 L 46,64", "#7a8a6a", 1.0)
        stick([(30, 72), (66, 72)], 8, DARKWOOD, s=(2, 2))
        stick([(49, 74), (49, 100)], 9, DARKWOOD, s=(2, 2))
        stick([(40, -4), (40, -14)], 7, DARKWOOD, s=(2, 2))
        for x, y in ((52, 82), (45, 92)):
            pp(blob([(x, y), (x + 6, y - 4), (x + 9, y + 1), (x + 3, y + 4)]), LEAF, (1, 1), line=1.2)


def tidebreaker() -> None:
    """A surfboard with a sharpened rail, a stripe and a fin."""
    with weapon(45):
        board = "M 48,-12 C 62,4 64,46 58,80 C 56,92 52,100 48,102 C 44,100 40,92 38,80 C 32,46 34,4 48,-12 Z"
        pp(board, tone("#4ad0c8", "#d8fff8"), (4, 3))
        fl("M 46,-6 C 44,20 44,70 46,96 L 50,96 C 52,70 52,20 50,-6 Z", "#ffd860", 0.95)
        dl("M 46,-6 C 44,20 44,70 46,96", INK, 1.0)
        dl("M 50,-6 C 52,20 52,70 50,96", INK, 1.0)
        dl("M 38,20 C 36,40 36,60 38,78", "#ffffff", 1.6, 0.8)
        pp(poly([(52, 76), (66, 90), (54, 92)]), tone("#2a4a5a"), (2, 2), line=1.6)
        bands((48, 60), (48, 72), 18, 3, "#1a6a68", 1.2)
        pp(rr(35, 54, 61, 59, 2), GOLD, (1, 1), line=1.4)
        jewel(48, 30, 4, "teal")
        gilt("M 40,4 C 37,30 37,60 39,76")
        gilt("M 56,4 C 59,30 59,60 57,76")


def sunforged_glaive() -> None:
    """A baker's oven peel left in the sun-oven: a long pole and a wide, glowing-hot paddle."""
    with weapon(45):
        glow(48, 10, 34, "#ff9a3a", 0.5)
        pp(rr(30, -12, 66, 30, 10), tone("#e8a050", "#fff0b0"), (4, 3))
        fl(rr(33, -9, 63, 27, 8), "#ff8a30", 0.35)
        for x, y in ((40, 0), (56, 8), (44, 18)):
            fl(ellipse(x, y, 4, 2.4), "#5a2a1a", 0.7)
        pp(poly([(44, 30), (52, 30), (51, 38), (45, 38)]), tone("#8a5a3a"), (1, 1), line=1.6)
        stick([(48, 38), (48, 104)], 7, WOOD, s=(2, 2))
        bands((48, 90), (48, 104), 7, 3, "#d84a3a", 1.6)
        gilt(rr(34, -8, 62, 26, 7), 1.2)
        pp(spikes(48, 9, 5, 10, 8), GOLD, (1, 1), line=1.2)
        jewel(48, 9, 3.6, "sun")
        jewel(48, 104, 3, "ruby")


def glacier_cleaver() -> None:
    """A butcher's cleaver hewn from glacier ice, with a hanging hole and a fur-wrapped handle."""
    with weapon(42):
        head = "M 40,-8 L 64,-8 C 68,-8 70,-4 70,0 L 70,58 L 40,58 Z"
        pp(head, ICE, (5, 4))
        pp(circ(61, 2, 4.4), tone("#2a3a5a"), (1, 1), line=1.6, hi=0)
        dl("M 68,2 L 68,54", "#ffffff", 1.6, 0.9)
        dl("M 46,10 L 52,32", "#ffffff", 1.4, 0.6)
        dl("M 56,40 L 62,48 L 58,52", "#8ac8f0", 1.0)
        stick([(46, 56), (46, 100)], 10, tone("#e8e0d0"), s=(3, 2))
        for y in (64, 72, 80, 88, 96):
            dl(f"M 41,{y} C 44,{y + 3} 48,{y + 3} 51,{y}", "#a8a090", 1.0)
        pp(rr(38, 56, 72, 62, 2), GOLD, (2, 2), line=1.4)
        for y in (10, 24, 38):
            gilt(f"M 46,{y} L 52,{y + 5} L 46,{y + 10}", 1.0)
        jewel(61, 2, 3.4, "ice", False)
        jewel(46, 104, 4, "sapphire")
        stud(64, 20)
        stud(64, 38)


def warden_edge() -> None:
    """A tuning fork of Warden crystal: strike it and the air rings."""
    with weapon(45):
        glow(48, 16, 36, "#b8acf0", 0.45)
        fork = "M 34,-10 L 42,-10 L 42,40 C 42,46 54,46 54,40 L 54,-10 L 62,-10 L 62,40 C 62,58 34,58 34,40 Z"
        pp(fork, tone("#c8bcf8", "#f8f4ff"), (4, 3))
        dl("M 37,-6 L 37,38", "#ffffff", 1.4, 0.8)
        for r in (12, 18):
            dl(f"M {48 - r},{-14 + r * .2:.1f} C {48 - r * .4:.1f},{-20 - r * .3:.1f} {48 + r * .4:.1f},{-20 - r * .3:.1f} {48 + r},{-14 + r * .2:.1f}",
               "#8ff0c8", 1.6, 0.7)
        stick([(48, 54), (48, 98)], 9, tone("#6a5ca8"), s=(2, 2))
        bands((48, 58), (48, 96), 9, 5, "#8ff0c8", 1.0)
        gem(48, 101, 5.5, "#ffd8f0", "#c24a90", 10)



# ---------------------------------------------------------------- brushes and pens (Mage)

def reed_brush() -> None:
    """A calligraphy brush: a sky-reed handle with nodes, a tuft dipped in glowing blue ink."""
    with weapon(45):
        glow(48, 4, 18, "#9fb4ff", 0.6)
        stick([(48, 24), (48, 100)], 8, tone("#b98a52"), s=(2, 2))
        for y in (40, 62, 84):
            dl(f"M 44,{y} C 46,{y + 2} 50,{y + 2} 52,{y}", "#6a4a2a", 1.3)
        pp(rr(42, 18, 54, 28, 2), tone("#3a4a8a"), (2, 2), line=1.6)
        pp("M 42,18 C 40,8 44,-2 48,-12 C 52,-2 56,8 54,18 Z", tone("#e8e0d0"), (2, 2))
        fl("M 43.5,8 C 45,0 47,-6 48,-11 C 50,-4 52,2 52.5,8 Z", "#3a4a8a", 0.95)
        dl("M 48,100 C 54,104 56,96 50,94", "#d84a3a", 1.4)


def stormcaller_brush() -> None:
    """A lightning rod used as a pen: copper rod, two glass insulators, a crackling tip."""
    with weapon(45):
        glow(48, -4, 22, "#ffe68a", 0.7)
        stick([(48, -6), (48, 100)], 5, tone("#d8844a"), s=(1.5, 1.5))
        pp(poly([(45, -2), (48, -14), (51, -2)]), STEEL, (1, 1), line=1.4)
        dl("M 40,-10 L 44,-6 L 40,-2", "#ffe68a", 1.6)
        dl("M 56,-10 L 52,-6 L 56,-2", "#ffe68a", 1.6)
        for y in (26, 44):
            pp(ellipse(48, y, 11, 4.5), tone("#6ad8a8", "#d8fff0"), (2, 2), line=1.6)
            pp(ellipse(48, y + 5, 8, 3.4), tone("#6ad8a8", "#d8fff0"), (2, 2), line=1.4)
        for k in range(6):
            y = 62 + k * 4
            dl(f"M 43,{y} C 46,{y + 2} 50,{y + 2} 53,{y + 1}", "#b86a2a", 1.8)
        pp(rr(42, 86, 54, 102, 3), tone("#2a3a6a"), (2, 2))


def shardglass_brush() -> None:
    """A dip pen of spun glass: a twisted handle and a grooved nib that glows with ink."""
    with weapon(45):
        glow(48, -2, 18, "#bff4ff", 0.7)
        pp("M 44,100 C 42,70 42,40 44,24 L 52,24 C 54,40 54,70 52,100 Z", GLASS, (3, 2))
        for k in range(9):
            y = 28 + k * 8
            dl(f"M 44,{y} C 47,{y + 2} 50,{y + 5} 52,{y + 8}", "#8a80aa", 1.2, 0.9)
        pp("M 44,24 C 44,10 46,-2 48,-12 C 50,-2 52,10 52,24 Z", tone("#a8e4f4", "#ffffff"), (2, 2))
        for x in (46, 48, 50):
            dl(f"M {x},20 L 48,-6", "#5a8ac8", 0.9)
        fl(circ(48, -11, 2.2), "#4a6ad8")


def briarwood_brush() -> None:
    """A paint roller wrapped in moss, dripping green paint, on a briarwood handle."""
    with weapon(30):
        pp(rr(24, -6, 72, 14, 6), MOSS, (3, 3))
        for x in (32, 44, 56, 66):
            dl(f"M {x},-4 C {x - 2},2 {x + 2},6 {x},12", "#2a5a24", 1.0)
        for x, h in ((34, 8), (50, 12), (62, 6)):
            pp(blob([(x - 2.5, 12), (x + 2.5, 12), (x + 2, 12 + h), (x, 14 + h), (x - 2, 12 + h)], 0.8),
               tone("#8ae070"), (1, 1), line=1.2, hi=0.3)
        dl("M 72,4 L 78,4 L 78,26 L 48,30 L 48,52", INK, 5)
        dl("M 72,4 L 78,4 L 78,26 L 48,30 L 48,52", STEEL["base"], 2.6)
        stick([(48, 50), (48, 96)], 11, tone("#7a5a38"), w1=13, s=(3, 2))
        for y in (62, 78):
            pp(blob([(43, y), (49, y - 4), (53, y), (48, y + 3)]), LEAF, (1, 1), line=1.0)


def spore_quill() -> None:
    """A toadstool rubber stamp: the cap is the stamp, glowing spores puff from its gills."""
    with weapon(30):
        for x, y, r in ((30, -6, 3), (64, -8, 2.4), (54, -16, 2), (38, -16, 1.8)):
            glow(x, y, r * 3.4, "#f8ffc8", 0.8)
            fl(circ(x, y, r), "#f8ffc8")
        pp("M 18,30 C 18,6 34,-4 48,-4 C 62,-4 78,6 78,30 C 70,36 26,36 18,30 Z", tone("#b070d8", "#f0d0ff"), (4, 3))
        for x, y, r in ((32, 12, 5), (52, 6, 4), (64, 18, 4.5), (44, 22, 3)):
            pp(circ(x, y, r), CREAM, (1, 1), line=1.2, hi=0.3)
        pp(rr(20, 30, 76, 37, 3), tone("#e8d0f0"), (1, 1), line=1.6)
        for x in range(24, 74, 6):
            dl(f"M {x},31 L {x},36", "#a088c0", 1.0)
        stick([(48, 38), (47, 74), (48, 98)], 13, tone("#f0e8d8"), w1=17, s=(3, 2))
        dl("M 43,60 C 46,63 51,63 53,60", "#b8a898", 1.0)


def shellfin_brush() -> None:
    """A fan brush: a scallop-shell ferrule and a spread of pearly bristles."""
    with weapon(45):
        fan = "M 48,30 L 24,6 C 26,-6 38,-12 48,-12 C 58,-12 70,-6 72,6 Z"
        pp(fan, tone("#8ad8e8", "#e0fbff"), (3, 3))
        for k in range(7):
            a = math.radians(-145 + k * 18.5)
            dl(f"M 48,28 L {48 + math.cos(a) * 36:.1f},{28 + math.sin(a) * 36:.1f}", "#4a98b8", 1.0)
        shell = "M 36,24 C 36,34 42,40 48,40 C 54,40 60,34 60,24 C 56,20 40,20 36,24 Z"
        pp(shell, tone("#f8e0e8", "#ffffff"), (2, 2))
        for x in (42, 48, 54):
            dl(f"M {x},23 L 48,38", "#d0a0b0", 1.0)
        stick([(48, 40), (48, 102)], 8, tone("#f8e8f0", "#ffffff"), s=(2, 2))
        for y in (54, 72, 90):
            dl(f"M 44,{y} L 52,{y + 2}", "#c8b0c0", 1.0)


def squidink_quill() -> None:
    """A fountain pen with a little squid living in the ink window."""
    with weapon(45):
        pp("M 44,26 C 44,12 46,0 48,-12 C 50,0 52,12 52,26 Z", GOLD, (2, 2))
        dl("M 48,24 L 48,0", INK, 1.0)
        fl(circ(48, 12, 1.4), INK)
        pp(rr(39, 26, 57, 100, 8), tone("#4a3a6a"), (4, 3))
        pp(rr(42, 40, 54, 62, 5), tone("#c8a0ff", "#f4e8ff"), (2, 2), line=1.6)
        pp(ellipse(48, 48, 4, 5), PINK, (1, 1), line=1.0)
        for x in (45.5, 48, 50.5):
            dl(f"M {x},52 C {x - 1},56 {x + 1},58 {x},60", "#c04a80", 1.0)
        fl(circ(46.5, 47.5, 0.9), INK)
        fl(circ(49.5, 47.5, 0.9), INK)
        pp(rr(38, 70, 58, 74, 1.5), GOLD, (1, 1), line=1.4)
        pp("M 56,74 L 60,74 L 60,94 C 60,96 57,96 57,94 Z", GOLD, (1, 1), line=1.4)
        gilt("M 40,82 C 44,78 52,86 56,82", 1.2)
        gilt("M 40,32 C 44,36 52,28 56,32", 1.2)
        jewel(48, 92, 3.2, "amethyst")


def reedpen_staff() -> None:
    """A tall oasis reed cut to a wide slanted nib, with tassels where the hand goes."""
    with weapon(45, 0.95):
        glow(50, -8, 20, "#fff8d0", 0.7)
        stick([(48, 0), (48, 108)], 9, tone("#c8d890"), s=(2, 2))
        for y in (22, 46, 70, 94):
            dl(f"M 43,{y} C 46,{y + 2} 50,{y + 2} 53,{y}", "#6a7a3a", 1.4)
        pp("M 43.5,2 L 52.5,2 L 52.5,-6 L 44,-14 Z", tone("#e8c46a"), (1, 1), line=1.6)
        dl("M 48,0 L 47,-8", INK, 1.0)
        for x in (40, 44):
            dl(f"M 49,58 C {x},62 {x - 2},70 {x},76", "#d84a3a", 2.2)
        dl("M 49,58 C 54,64 54,70 52,76", "#3ac0b0", 2.2)


def starchart_quill() -> None:
    """Map-maker's dividers: two legs from a star hinge, one ending in an ink nib."""
    with tilt(-12, 0.95):
        stick([(48, 8), (26, 92)], 6, STEEL, w1=4, s=(2, 2))
        stick([(48, 8), (70, 86)], 6, STEEL, w1=4, s=(2, 2))
        pp(poly([(68, 84), (74, 84), (73, 96), (71, 100), (69, 96)]), GOLD, (1, 1), line=1.4)
        dl("M 71,86 L 71,98", INK, 0.8)
        dl("M 33,60 C 44,66 56,66 64,60", "#2a2a5a", 1.8)
        glow(48, 8, 18, "#fff0a0", 0.7)
        pp(spikes(48, 8, 5, 13, 5), GOLD, (2, 2), line=1.6)
        dot(48, 8, 2.4, "#2a2a5a")
        stick([(48, -6), (48, 0)], 4, STEEL, s=(1, 1), line=1.4)
        for x, y in ((24, 30), (74, 36), (64, 16)):
            spark(x, y, 3.6, "#fff0a0")
        for x, y in ((37, 50), (59, 47)):
            pp(rr(x - 4, y - 2, x + 4, y + 2, 1), GOLD, (1, 1), line=1.0)
        jewel(48, 8, 3, "sapphire")


def frostfeather_quill() -> None:
    """A snowy owl's flight feather cut into a quill; frost forms where it writes."""
    with weapon(40):
        vane = "M 48,96 C 34,70 30,30 46,-12 C 52,-4 66,30 62,60 C 60,72 54,84 48,96 Z"
        pp(vane, SNOW, (4, 3))
        dl("M 48,96 C 46,60 46,20 46,-10", "#a8c8e8", 1.4)
        for k in range(9):
            y = 0 + k * 9
            dl(f"M 46,{y + 4} C 40,{y + 6} 36,{y + 10} 35,{y + 14}", "#c8d8f0", 1.0)
            dl(f"M 46,{y + 4} C 52,{y + 6} 58,{y + 10} 61,{y + 14}", "#c8d8f0", 1.0)
        for x, y in ((40, 40), (54, 24), (52, 62)):
            fl(ellipse(x, y, 2.6, 1.6, 30), "#a8b8d8", 0.8)
        pp("M 46,92 L 50,92 L 49,108 L 47,108 Z", tone("#e0f8ff"), (1, 1), line=1.4)
        spark(48, 110, 4, "#bff4ff")
        pp(rr(44.5, 88, 51.5, 93, 1.5), GOLD, (1, 1), line=1.2)
        jewel(48, 58, 3.6, "ice")
        for x, y in ((38, 20), (58, 40)):
            spark(x, y, 4, "#ffffff")


def aurora_scribe() -> None:
    """A huge wax crayon in the colours of the northern lights, paper wrapper and all."""
    with weapon(45):
        glow(48, -4, 20, "#7affc0", 0.5)
        pp("M 40,20 C 41,8 45,-4 48,-12 C 51,-4 55,8 56,20 Z", tone("#7affc0"), (2, 2))
        fl("M 44,6 C 46,-2 47,-6 48,-10 L 50,0 Z", "#b090ff", 0.85)
        pp(rr(39, 20, 57, 100, 3), tone("#3a2a6a"), (3, 3))
        for y, c in ((24, "#7affc0"), (30, "#b090ff"), (90, "#b090ff"), (96, "#7affc0")):
            fl(rr(39.5, y, 56.5, y + 3), c, 0.95)
        pp(rr(41, 44, 55, 76, 2), CREAM, (1, 1), line=1.2, hi=0.2)
        dl("M 44,52 C 46,48 50,56 52,50", "#3a2a6a", 1.2)
        dl("M 44,62 C 46,58 50,66 52,60", "#3a2a6a", 1.2)
        pp(rr(38, 18, 58, 22, 1.5), GOLD, (1, 1), line=1.2)
        pp(rr(38, 98, 58, 102, 1.5), GOLD, (1, 1), line=1.2)
        jewel(48, 84, 3.2, "teal")
        spark(48, 60, 5, "#fff6c0")


def aurora_quill() -> None:
    """A six-sided pencil of Warden crystal: a glowing lead and a pink crystal eraser."""
    with weapon(45):
        glow(48, -10, 18, "#8ff0c8", 0.8)
        pp("M 41,24 L 48,-12 L 55,24 Z", tone("#f0dcb8"), (2, 2))
        pp("M 45.5,0 L 48,-12 L 50.5,0 Z", tone("#8ff0c8"), (1, 1), line=1.2)
        pp(rr(41, 24, 55, 84, 1.5), VIOLET, (3, 2))
        dl("M 45.5,24 L 45.5,84", "#d8ccff", 1.2)
        dl("M 50.5,24 L 50.5,84", "#6a4ea0", 1.2)
        pp(rr(40, 84, 56, 92, 1.5), GOLD, (1, 1), line=1.4)
        dl("M 40,88 L 56,88", INK, 0.8)
        pp(rr(41, 92, 55, 104, 4), PINK, (2, 2))


# ---------------------------------------------------------------- bows (Archer)
# Drawn upright with the grip at the middle and the string on the right, then tilted.

def string(top: tuple, bottom: tuple, color: str = "#f2ecd8") -> None:
    dl(f"M {top[0]},{top[1]} L {bottom[0]},{bottom[1]}", INK, 2.4)
    dl(f"M {top[0]},{top[1]} L {bottom[0]},{bottom[1]}", color, 1.0)


def willow_bow() -> None:
    """A plain bow bent from a willow branch that keeps putting out leaves."""
    with tilt(35, 0.95):
        string((58, -4), (58, 100))
        stick([(58, -4), (40, 22), (36, 48), (40, 74), (58, 100)], 6, WOOD, w1=6, s=(2, 2))
        stick([(36, 40), (36, 56)], 9, tone("#4a7a5a"), s=(2, 2))
        for x, y, a in ((44, 10, -40), (37, 30, -70), (38, 68, 70), (47, 88, 40)):
            pp(ellipse(x - 6, y, 6, 2.6, a), LEAF, (1, 1), line=1.2)


def seawind_longbow() -> None:
    """A fishing rod bent into a bow: line guides along the rod, a reel at the grip, a bobber."""
    with tilt(35, 0.95):
        string((60, -8), (60, 104), "#e8f4ff")
        stick([(60, -8), (42, 20), (36, 48), (42, 78), (60, 104)], 4, tone("#3a7ab0"), w1=4, s=(1, 1))
        for x, y in ((48, 8), (38, 32), (38, 64), (48, 90)):
            put(f'<circle cx="{x}" cy="{y}" r="2.6" fill="none" stroke="{INK}" stroke-width="2.4"/>'
                f'<circle cx="{x}" cy="{y}" r="2.6" fill="none" stroke="#c8d0e0" stroke-width="1"/>')
        stick([(36, 42), (36, 58)], 8, CREAM, s=(2, 2))
        pp(circ(28, 50, 7), STEEL, (2, 2))
        dot(28, 50, 2.2, "#3a7ab0")
        dl("M 21,50 L 17,54", INK, 2)
        dl("M 60,104 C 66,108 70,104 70,98", "#e8f4ff", 1.0)
        pp(circ(70, 94, 4), RED, (1, 1), line=1.4)
        fl("M 66,94 A 4,4 0 0 0 74,94 Z", "#ffffff")


def lumen_bow() -> None:
    """A curved brass chandelier arm: candle cups at both tips, glass drops along it."""
    with tilt(35, 0.95):
        string((62, -2), (62, 98), "#bff4ff")
        stick([(62, -2), (44, 16), (36, 48), (44, 80), (62, 98)], 5, BRASS, w1=5, s=(1.5, 1.5))
        for y0, flip in ((-2, 1), (98, -1)):
            pp(rr(56, y0 - 4, 68, y0 + 3, 2), BRASS, (1, 1), line=1.4)
            pp(rr(59, y0 - 12, 65, y0 - 4, 1.5), CREAM, (1, 1), line=1.2)
            glow(62, y0 - 16, 9, "#ffd890", 0.9)
            fl(ellipse(62, y0 - 16, 2, 3.4), "#ffb040")
        for x, y in ((42, 22), (36, 40), (36, 58), (42, 76)):
            dl(f"M {x},{y} L {x - 3},{y + 6}", "#a88a40", 1.0)
            pp(poly([(x - 3, y + 6), (x, y + 11), (x - 3, y + 17), (x - 6, y + 11)]), GLASS, (1, 1), line=1.0, hi=0.3)
        pp(circ(36, 48, 6), BRASS, (2, 2))


def yewheart_bow() -> None:
    """A heavy yew recurve: the tips curl forward, the grip is wrapped in fur."""
    with tilt(35, 0.95):
        string((54, 2), (54, 94))
        bow = curve([(62, -6), (54, 2), (44, 16), (38, 48), (44, 80), (54, 94), (62, 102)])
        dl(bow, INK, 9)
        dl(bow, DARKWOOD["base"], 6)
        dl(curve([(60, -4), (52, 4), (43, 18), (37.5, 40)]), DARKWOOD["light"], 1.6)
        for y in (2, 94):
            pp(circ(62, y - 7 if y < 48 else y + 7, 3.4), DARKWOOD, (1, 1), line=1.4)
        stick([(38, 40), (38, 56)], 10, tone("#c8b8a0"), s=(2, 2))
        for y in (43, 48, 53):
            dl(f"M 34,{y} C 37,{y + 2} 40,{y + 2} 42,{y}", "#8a7a68", 1.0)


def elderbranch_bow() -> None:
    """A crooked branch from the Elder Tree with a jar of fireflies tied at the grip."""
    with tilt(35, 0.95):
        string((58, -6), (58, 102), "#bfffd0")
        stick([(58, -6), (46, 8), (40, 26), (36, 48), (40, 72), (44, 88), (58, 102)], 7, tone("#6a5a40"), w1=6, s=(2, 2))
        stick([(46, 10), (36, 4)], 4, tone("#6a5a40"), s=(1, 1), line=1.6)
        pp(ellipse(34, 2, 4, 2, -20), LEAF, (1, 1), line=1.0)
        glow(30, 52, 18, "#f8e080", 0.6)
        pp(rr(22, 44, 38, 64, 4), tone("#d8f0e0", "#ffffff"), (2, 2), line=1.8, hi=0.3)
        pp(rr(23, 40, 37, 45, 1.5), CORAL, (1, 1), line=1.4)
        for x, y in ((27, 52), (32, 57), (30, 49)):
            glow(x, y, 4, "#fff080", 0.9)
            fl(circ(x, y, 1.3), "#fff8c0")


def palmstring_bow() -> None:
    """Two palm fronds lashed to a coconut-shell grip, strung with twisted coir."""
    with tilt(35, 0.95):
        string((62, -6), (62, 102), "#d8b080")
        for (a, b, c) in (((40, 44), (42, 14), (62, -6)), ((40, 52), (42, 82), (62, 102))):
            stick([a, b, c], 4, tone("#8a6a40"), w1=3, s=(1, 1), line=1.6)
            for k in range(1, 6):
                t = k / 6
                x = a[0] + (c[0] - a[0]) * t * t - 6 * math.sin(t * math.pi)
                y = a[1] + (c[1] - a[1]) * t
                side = -1 if y < 48 else 1
                pp(ellipse(x - 8, y + side * 3, 9, 2.6, side * 30), LEAF, (1, 1), line=1.0, hi=0.3)
        pp(circ(38, 48, 9), tone("#8a5a32"), (2, 2))
        for x, y in ((35, 45), (40, 44), (37, 50)):
            fl(circ(x, y, 1.2), "#3a2010")


def trade_wind_bow() -> None:
    """A bow carrying a small sail between its upper limb and the string, and a pennant."""
    with tilt(35, 0.95):
        sail = "M 60,0 L 60,44 L 42,40 C 42,26 46,12 52,4 Z"
        pp(sail, CREAM, (2, 2))
        dl("M 56,8 L 58,40", "#c8bca8", 1.0)
        dl("M 50,14 L 54,40", "#c8bca8", 1.0)
        string((60, -4), (60, 100), "#ffffff")
        stick([(60, -4), (44, 16), (38, 48), (44, 80), (60, 100)], 6, TEAL, w1=6, s=(2, 2))
        pp(poly([(60, -4), (74, -2), (60, 4)]), tone("#ffb030"), (1, 1), line=1.2)
        stick([(38, 42), (38, 56)], 9, tone("#ffb030"), s=(2, 2))
        pp(spikes(60, -4, 3, 7, 6), GOLD, (1, 1), line=1.2)
        pp(spikes(60, 100, 3, 7, 6), GOLD, (1, 1), line=1.2)
        jewel(52, 24, 3.4, "sun")


def caravan_bow() -> None:
    """A short double-curved horn bow with tassels and a camel bell."""
    with tilt(35, 0.95):
        string((58, 6), (58, 90), "#fff4d0")
        bow = curve([(58, 6), (46, 10), (44, 26), (36, 44), (36, 52), (44, 70), (46, 86), (58, 90)])
        dl(bow, INK, 9)
        dl(bow, "#e8d0a0", 6)
        dl(curve([(56, 7), (47, 11), (45, 26), (38, 42)]), "#fff0d0", 1.4)
        for y in (16, 80):
            dl(f"M 44,{y - 3} L 48,{y + 3}", "#8a5a32", 2)
        stick([(36, 42), (36, 56)], 9, RED, s=(2, 2))
        dl("M 34,56 L 30,72", "#d84a3a", 2)
        dl("M 37,56 L 36,72", "#e8c46a", 2)
        pp("M 24,64 C 24,58 32,58 32,64 L 33,70 L 23,70 Z", GOLD, (1, 1), line=1.4)
        dot(28, 71, 1.6, "#8a5a32")


def mirage_bow() -> None:
    """A heat-haze bow: a pale shimmering limb with a second ghostly copy beside it."""
    with tilt(35, 0.95):
        put('<g opacity=".45" transform="translate(-7 3)">')
        dl(curve([(60, -6), (44, 14), (38, 48), (44, 82), (60, 102)]), "#3ac0b0", 6)
        put("</g>")
        string((60, -6), (60, 102), "#ffffff")
        stick([(60, -6), (44, 14), (38, 48), (44, 82), (60, 102)], 6, tone("#f0d0a0", "#fffaf0"), w1=6, s=(2, 2))
        stick([(38, 42), (38, 56)], 9, TEAL, s=(2, 2))
        for y in (26, 48, 70):
            dl(f"M 20,{y} C 24,{y - 3} 26,{y + 3} 30,{y}", "#ffd890", 1.4, 0.8)
        pp(spikes(60, -6, 3, 7, 6), GOLD, (1, 1), line=1.2)
        pp(spikes(60, 102, 3, 7, 6), GOLD, (1, 1), line=1.2)
        jewel(38, 49, 3.4, "sun")


def pinebough_bow() -> None:
    """An old wooden ski with its tip still curled, strung as a bow; the binding is the grip."""
    with tilt(35, 0.95):
        string((58, 0), (58, 104), "#fff4e0")
        ski = "M 58,0 C 56,-10 46,-12 44,-4 C 40,20 36,40 36,56 C 36,76 44,94 58,104 L 62,100 C 50,90 42,76 42,56 C 42,40 46,20 50,0 C 52,-4 56,-4 58,0 Z"
        pp(ski, tone("#b8703a"), (2, 2))
        dl("M 39,30 L 39,80", "#ffe0a0", 1.2, 0.8)
        pp(rr(32, 44, 46, 60, 3), RED, (2, 2))
        dl("M 32,52 L 46,52", INK, 1.0)
        pp(poly([(44, 12), (50, 16), (46, 20)]), tone("#3f8a5a"), (1, 1), line=1.0)
        for y in (46, 58):
            stud(34, y, 1.6)
            stud(44, y, 1.6)
        jewel(51, -4, 3, "ruby")


def northwind_bow() -> None:
    """A bow built like a harp: a curved frame, three strings, ice at both ends."""
    with tilt(35, 0.95):
        for x in (52, 58, 64):
            string((x, 4 + (64 - x) * .3), (x, 92 - (64 - x) * .3), "#e8f4ff")
        stick([(64, 0), (44, 16), (38, 48), (44, 80), (64, 96)], 7, tone("#c8e8ff", "#ffffff"), w1=7, s=(2, 2))
        stick([(46, 14), (64, 6)], 4, tone("#5a90c8"), s=(1, 1), line=1.4)
        stick([(46, 82), (64, 90)], 4, tone("#5a90c8"), s=(1, 1), line=1.4)
        for y in (-2, 98):
            pp(spikes(66, y, 3, 8, 6), ICE, (1, 1), line=1.2)
        stick([(38, 42), (38, 56)], 10, tone("#2a4a8a"), s=(2, 2))
        pp(spikes(38, 49, 4, 9, 8), GOLD, (1, 1), line=1.2)
        jewel(38, 49, 3.6, "sapphire")
        stud(46, 14, 2)
        stud(46, 82, 2)


def heartglass_bow() -> None:
    """Two limbs of Warden crystal meeting at a glowing heart."""
    with tilt(35, 0.95):
        string((62, -6), (62, 102), "#8ff0c8")
        for pts in ([(40, 40), (44, 16), (62, -6)], [(40, 56), (44, 80), (62, 102)]):
            pp(limb(pts, 9, 3), tone("#b8acf0", "#f4f0ff"), (2, 2))
        glow(38, 48, 20, "#ff9ad8", 0.7)
        heart = "M 38,58 C 26,50 26,40 33,39 C 36,39 38,42 38,42 C 38,42 40,39 43,39 C 50,40 50,50 38,58 Z"
        pp(heart, tone("#ff7ac0", "#ffd8f0"), (2, 2))


# ---------------------------------------------------------------- paired daggers (Thief)

def driftwood_shivs() -> None:
    """A pair of chopsticks sharpened to points, red-lacquered tips, a paper sleeve."""
    def one(k: int) -> None:
        pp(poly([(45, 96), (51, 96), (49, -4), (47, -4)]), PALEWOOD, (2, 2), line=1.8)
        fl(poly([(45.4, 90), (50.6, 90), (50.3, 76), (45.7, 76)]), "#c84a3a")
        dl("M 45.5,76 L 50.5,76", INK, 1.0)
    pair(one, -10, 4, 0.92, 6, False)
    pp(rr(34, 52, 62, 66, 2), tone("#e8e0d0"), (2, 2), line=1.6)
    text(48, 62, "~", 9, "#c84a3a")


def tern_talon_daggers() -> None:
    """Two hooked blades curved like a tern's claws, each with a ring to hook a finger through."""
    def one(k: int) -> None:
        pp("M 44,64 C 40,40 44,18 62,6 C 56,24 54,44 54,64 Z", tone("#dff2ff"), (3, 2))
        dl("M 56,14 C 51,28 49,44 50,60", "#7fa6cf", 1.0)
        stick([(49, 64), (49, 86)], 8, tone("#2a4a7a"), s=(2, 2))
        put(f'<circle cx="49" cy="93" r="6" fill="none" stroke="{INK}" stroke-width="5"/>'
            f'<circle cx="49" cy="93" r="6" fill="none" stroke="#5bc0e8" stroke-width="2.4"/>')
    pair(one, 6, -6, 0.8, 16)


def gullwing_daggers() -> None:
    """A pair of sailor's marlinspikes: polished steel cones with knobbed handles and lanyards."""
    def one(k: int) -> None:
        pp("M 44,60 L 48,-6 L 52,60 Z", STEEL, (2, 2))
        dl("M 49,4 L 50,56", "#ffffff", 1.0, 0.7)
        pp(rr(42, 60, 54, 86, 5), tone("#f4f4f0", "#ffffff"), (2, 2))
        pp(circ(48, 92, 7), WOOD, (2, 2))
        dl("M 48,99 C 42,108 54,110 52,102", "#4a6a9a", 2.0)
    pair(one, -30, 30)


def squall_fangs() -> None:
    """Storm tent-pegs bent like lightning bolts, with rope loops at the hooked heads."""
    def one(k: int) -> None:
        glow(48, 30, 20, "#9ad8ff", 0.4)
        bolt = poly([(52, -6), (42, 30), (50, 30), (40, 70), (58, 22), (50, 22), (58, -6)])
        pp(bolt, tone("#c8d0e0", "#ffffff"), (2, 2))
        stick([(40, 68), (44, 90)], 6, tone("#2a3450"), s=(1.5, 1.5))
        dl("M 44,90 C 52,92 54,84 48,82", INK, 4)
        dl("M 44,90 C 52,92 54,84 48,82", "#e8c46a", 2)
    pair(one, -26, 26, 0.76)


def shardglass_shivs() -> None:
    """Two wedge-shaped prism shards in leather wraps, each splitting light into a rainbow."""
    def one(k: int) -> None:
        pp(poly([(48, -6), (58, 26), (54, 60), (42, 60), (40, 20)]), GLASS, (3, 2))
        dl("M 48,-4 L 48,58", "#6ab8e0", 1.0)
        dl("M 41,22 L 57,28", "#a88ad8", 1.0)
        for i, c in enumerate(("#ff8a8a", "#ffd86a", "#8ae08a", "#8ab8ff")):
            dl(f"M 58,{30 + i * 2.2:.1f} L 70,{38 + i * 4}", c, 1.4, 0.8)
        pp(rr(42, 60, 54, 90, 3), LEATHER, (2, 2))
        for y in (66, 74, 82):
            dl(f"M 42,{y} L 54,{y + 4}", "#3a3460", 1.0)
    pair(one, -24, 24, 0.76, 12)


def bramble_shivs() -> None:
    """A pair of garden trowels with blackened scoops and briar-wrapped handles."""
    def one(k: int) -> None:
        pp("M 48,-6 C 60,6 62,30 58,50 L 38,50 C 34,30 36,6 48,-6 Z", tone("#6a7068"), (3, 2))
        dl("M 48,0 L 48,46", "#2a302a", 1.4)
        stick([(48, 50), (48, 60)], 4, STEEL, s=(1, 1), line=1.4)
        stick([(48, 60), (48, 92)], 10, tone("#5a3a2a"), s=(2, 2))
        dl("M 43,64 C 53,68 43,74 53,78 C 43,82 53,86 44,90", "#4a7a3a", 1.6)
    pair(one, -30, 30, 0.76)


def thornfang_daggers() -> None:
    """Two great thorns still on their rose stems, a leaf at each grip."""
    def one(k: int) -> None:
        pp("M 42,60 C 42,30 50,10 64,-6 C 58,20 56,40 56,60 Z", tone("#e0e4d8"), (3, 2))
        dl("M 60,0 C 54,20 52,40 52,58", "#7a8a6a", 1.0)
        stick([(49, 60), (48, 96)], 8, tone("#3a5a2a"), s=(2, 2))
        for y in (70, 84):
            pp(poly([(44, y), (38, y - 2), (44, y + 4)]), tone("#8a4a2a"), (1, 1), line=1.0)
        pp(ellipse(58, 74, 7, 3, -30), LEAF, (1, 1), line=1.2)
    pair(one, -22, 22, 0.76, 8, False)


def coral_kris() -> None:
    """A pair of stubby oyster knives: leaf-shaped blades, bulb handles, a coral guard disc."""
    def one(k: int) -> None:
        pp("M 48,6 C 56,16 56,34 52,46 L 44,46 C 40,34 40,16 48,6 Z", STEEL, (2, 2))
        pp(ellipse(48, 48, 10, 3.6), CORAL, (1, 1), line=1.6)
        pp("M 42,52 C 34,62 36,84 48,88 C 60,84 62,62 54,52 Z", tone("#f8f0e8", "#ffffff"), (3, 2))
        dl("M 44,60 C 42,70 44,78 48,82", "#c8b8b0", 1.2)
    pair(one, -18, 18, 0.86, 16, False)


def undertow_fangs() -> None:
    """Two great barbed fish-hooks of deep-blue steel."""
    def one(k: int) -> None:
        hook = "M 50,0 L 50,62 C 50,82 28,84 26,64 L 22,70 L 22,52 L 34,60 L 30,62 C 32,74 42,74 42,62 L 42,0 Z"
        pp(hook, tone("#5a8ac8"), (3, 2))
        dl("M 47,4 L 47,60", "#bfe0ff", 1.0, 0.8)
        put(f'<circle cx="46" cy="-4" r="6" fill="none" stroke="{INK}" stroke-width="5.5"/>'
            f'<circle cx="46" cy="-4" r="6" fill="none" stroke="#e8c46a" stroke-width="2.6"/>')
        pp(rr(41, 14, 51, 20, 1.5), GOLD, (1, 1), line=1.2)
        pp(rr(41, 30, 51, 36, 1.5), GOLD, (1, 1), line=1.2)
        jewel(46, -4, 2.6, "sapphire", False)
    pair(one, -14, 14, 0.8, 14)


def sandviper_kris() -> None:
    """Two wavy blades that are coiled desert snakes, their heads forming the pommels."""
    def one(k: int) -> None:
        wave = "M 48,-6 C 56,6 40,14 50,24 C 58,32 42,40 50,50 L 50,62 L 42,62 L 42,50 C 34,40 50,32 42,24 C 34,14 48,6 48,-6 Z"
        pp(wave, tone("#f0e8d0"), (2, 2))
        pp(ellipse(46, 64, 12, 3.6), GOLD, (1, 1), line=1.6)
        stick([(46, 66), (46, 86)], 7, tone("#6a3a2a"), s=(1.5, 1.5))
        pp("M 40,86 C 40,96 52,98 54,92 C 56,86 50,84 46,84 Z", tone("#c8a050"), (2, 2))
        fl(circ(50, 90, 1.4), "#d84a3a")
    pair(one, -28, 28, 0.78)


def mirage_fangs() -> None:
    """The two blades of a giant pair of scissors, unscrewed and opened into a cross."""
    def one(k: int) -> None:
        pp("M 46,56 L 44,-6 C 52,2 54,30 54,56 Z", tone("#fff4d8", "#ffffff"), (2, 2))
        dl("M 47,0 L 49,54", "#d0a060", 1.0)
        dot(50, 58, 2.6, GOLD["base"])
        put(f'<ellipse cx="50" cy="78" rx="10" ry="13" fill="none" stroke="{INK}" stroke-width="7"/>'
            f'<ellipse cx="50" cy="78" rx="10" ry="13" fill="none" stroke="#f07a4a" stroke-width="3.6"/>')
        stick([(50, 60), (50, 66)], 6, tone("#f07a4a"), s=(1, 1), line=1.6)
        gilt("M 48,4 L 50,50", 1.0)
        jewel(50, 58, 3, "teal", False)
    pair(one, -24, 24, 0.82, 4)


def icicle_shivs() -> None:
    """Two icicles snapped from the eaves, hanging tip-down, with fur-wrapped grips."""
    for x, ln in ((36, 70), (60, 60)):
        glow(x, 70, 14, "#bff4ff", 0.4)
        pp(f"M {x - 7},26 L {x + 7},26 C {x + 6},50 {x + 2},{26 + ln * .8} {x},{26 + ln} C {x - 2},{26 + ln * .8} {x - 6},50 {x - 7},26 Z",
           ICE, (2, 2))
        dl(f"M {x - 2},30 L {x - 1},{20 + ln * .7}", "#ffffff", 1.4, 0.9)
        pp(rr(x - 8, 4, x + 8, 26, 6), tone("#e8e0d0"), (2, 2))
        for y in (10, 16, 22):
            dl(f"M {x - 7},{y} C {x - 3},{y + 2} {x + 3},{y + 2} {x + 7},{y}", "#a8a090", 1.0)
    for x in (36, 60):
        pp(rr(x - 8.5, 23, x + 8.5, 27, 1.5), tone("#c8d8ec"), (1, 1), line=1.2)
        jewel(x, 4, 3.4, "ice")


def frostbite_fangs() -> None:
    """A pair of ice picks: a T-shaped steel head with a frosted spike, a strap at the grip."""
    def one(k: int) -> None:
        stick([(48, 0), (48, 92)], 7, tone("#2a3a5a"), s=(2, 2))
        pp("M 30,2 C 38,-2 58,-2 64,2 L 74,14 L 60,8 L 30,8 C 28,7 28,3 30,2 Z", tone("#e0f4ff"), (2, 2))
        pp(rr(44, -4, 52, 12, 2), STEEL, (1, 1), line=1.4)
        dl("M 44,82 C 36,86 36,96 44,96", "#bff4ff", 2)
        for x, y in ((70, 16), (64, 12)):
            fl(circ(x, y, 1.6), "#ffffff")
        pp(rr(42, -6, 54, 14, 2), GOLD, (1, 1), line=1.2)
        jewel(48, 4, 2.6, "ice", False)
        pp(rr(43, 88, 53, 94, 2), GOLD, (1, 1), line=1.2)
    pair(one, -30, 30, 0.78)


def heartshard_fangs() -> None:
    """Two curved fangs of the Warden's core; a heart of light beats in each."""
    def one(k: int) -> None:
        glow(48, 24, 22, "#8ff0c8", 0.45)
        pp("M 40,64 C 40,40 44,16 58,-6 C 58,16 56,40 56,64 Z", tone("#e8fbff", "#ffffff"), (3, 2))
        heart = "M 48,40 C 42,35 42,29 45,28 C 47,28 48,30 48,30 C 48,30 49,28 51,28 C 54,29 54,35 48,40 Z"
        glow(48, 33, 8, "#ff9ad8", 0.9)
        pp(heart, PINK, (1, 1), line=1.0)
        pp(rr(40, 64, 56, 70, 2), tone("#ff9ad8"), (1, 1), line=1.6)
        stick([(48, 70), (48, 92)], 7, tone("#2a2450"), s=(1.5, 1.5))
    pair(one, -16, 30, 0.8, 10)



# ---------------------------------------------------------------- hats

def sailcloth_cap() -> None:
    """A hat folded like a paper boat from a scrap of patched sail."""
    pp("M 14,66 L 48,14 L 82,66 Z", CLOTH, (5, 4))
    pp("M 10,64 L 86,64 L 80,80 L 16,80 Z", tone("#d8cdb0"), (3, 3))
    dl("M 48,14 L 48,62", "#b3a888", 1.2)
    dl("M 30,40 L 48,62 L 66,40", "#b3a888", 1.0)
    pp(rr(56, 44, 68, 56, 1.5), tone("#3a7ab0"), (1, 1), line=1.2)
    dl("M 57,46 L 67,46 M 57,54 L 67,54", "#e9e2cc", 0.8)
    dl("M 22,72 L 74,72", "#3a7ab0", 2)


def tern_feather_hat() -> None:
    """A floppy sky-blue fishing hat with a long tern feather in the band."""
    pp("M 30,24 C 34,12 62,12 66,24 L 70,54 L 26,54 Z", tone("#3a6aa8"), (5, 4))
    pp(ellipse(48, 58, 40, 10), tone("#3a6aa8"), (3, 3))
    pp(rr(26, 44, 70, 52, 2), GOLD, (1, 1), line=1.6)
    pp("M 56,48 C 66,30 78,14 90,6 C 86,20 74,36 60,50 Z", tone("#f4f4f8", "#ffffff"), (2, 2))
    dl("M 58,48 C 68,34 78,20 88,8", "#a8b0c0", 1.0)
    fl("M 84,10 L 90,6 L 88,14 Z", "#3a3a48")
    for x in (34, 44):
        dl(f"M {x},20 L {x + 2},42", "#2a4a7a", 1.0, 0.7)


def gull_bandana() -> None:
    """A bandana tied at the back, its knotted ends spread like a gull's wings."""
    pp("M 20,56 C 18,30 34,16 50,16 C 66,16 80,30 78,56 C 60,48 38,48 20,56 Z", tone("#7ac4ec"), (5, 4))
    for x, y in ((36, 30), (56, 26), (64, 42), (44, 40)):
        dl(ellipse(x, y, 3, 3), "#f4f4f8", 1.4)
    pp(circ(80, 54, 6), tone("#7ac4ec"), (2, 2))
    pp("M 82,52 C 88,42 94,40 96,44 C 92,48 90,52 86,56 Z", tone("#7ac4ec"), (2, 2))
    pp("M 82,58 C 90,62 94,70 92,74 C 88,70 84,66 80,62 Z", tone("#7ac4ec"), (2, 2))
    dl("M 20,56 C 38,48 60,48 78,56", "#3a7ab0", 1.4)


def glasswing_hood() -> None:
    """A bell jar worn as a helmet: a glass dome on a brass rim, a moth fluttering inside."""
    pp("M 20,70 C 18,40 30,16 48,16 C 66,16 78,40 76,70 Z", tone("#d8f4ff", "#ffffff"), (5, 4), hi=0.3)
    put('<g opacity=".9">')
    pp(ellipse(48, 42, 7, 4, 0), tone("#f0d8ff"), (1, 1), line=1.2)
    for sx in (-1, 1):
        pp(ellipse(48 + sx * 8, 40, 7, 5, sx * 20), tone("#d8c0f8"), (1, 1), line=1.2)
    put("</g>")
    dl("M 28,58 C 26,40 32,26 40,22", "#ffffff", 3, 0.8)
    pp(circ(48, 12, 5), BRASS, (1, 1), line=1.6)
    pp(rr(14, 68, 82, 80, 4), BRASS, (3, 2))
    for x in (22, 34, 48, 62, 74):
        dot(x, 74, 1.6, "#f2cf7c", 0.8)


def halo_circlet() -> None:
    """A ring of light that floats above the head, with two small wings of glow."""
    glow(48, 48, 46, "#ffd04a", 0.5)
    for sx in (-1, 1):
        wing = f"M {48 + sx * 26},46 C {48 + sx * 40},30 {48 + sx * 46},34 {48 + sx * 44},42 C {48 + sx * 46},46 {48 + sx * 40},54 {48 + sx * 28},54 Z"
        pp(wing, tone("#fff8d8", "#ffffff"), (2, 2))
        dl(f"M {48 + sx * 32},48 L {48 + sx * 42},40", "#e8c46a", 1.0)
    put(f'<ellipse cx="48" cy="50" rx="28" ry="10" fill="none" stroke="{INK}" stroke-width="10"/>'
        f'<ellipse cx="48" cy="50" rx="28" ry="10" fill="none" stroke="#f0c040" stroke-width="6"/>'
        f'<ellipse cx="48" cy="49" rx="28" ry="10" fill="none" stroke="#fff2a8" stroke-width="2"/>')
    spark(26, 30, 5)
    spark(70, 66, 4)


def prism_visor() -> None:
    """Goggles with two round prism lenses that throw little rainbows."""
    pp(rr(8, 42, 88, 52, 4), tone("#6a5aa8"), (2, 2))
    for x in (32, 64):
        pp(circ(x, 48, 15), BRASS, (3, 3))
        gid = B.S.uid("lens")
        B.S.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff9a9a"/>'
                        f'<stop offset=".3" stop-color="#ffe08a"/><stop offset=".55" stop-color="#9af0a0"/>'
                        f'<stop offset=".8" stop-color="#8ab8ff"/><stop offset="1" stop-color="#c89aff"/></linearGradient>')
        d = circ(x, 48, 10.5)
        put(f'<path d="{d}" fill="url(#{gid})" opacity=".9"/>')
        ol(d, 1.6)
        dl(f"M {x - 6},44 C {x - 4},40 {x},39 {x + 2},39", "#ffffff", 2, 0.9)
    pp(rr(44, 44, 52, 52, 2), BRASS, (1, 1), line=1.4)


def acorn_helm() -> None:
    """An acorn's cap grown big enough to wear, with its stalk on top."""
    pp("M 14,60 C 12,34 28,20 48,20 C 68,20 84,34 82,60 C 70,66 26,66 14,60 Z", tone("#b08050"), (5, 4))
    for row in range(4):
        y = 28 + row * 8
        for k in range(7 - abs(row - 1)):
            x = 22 + row * 2 + k * (52 - row * 4) / max(1, 6 - abs(row - 1))
            dl(f"M {x - 3:.1f},{y} C {x - 1:.1f},{y + 4} {x + 1:.1f},{y + 4} {x + 3:.1f},{y}", "#6a4828", 1.0)
    stick([(48, 22), (52, 8)], 6, DARKWOOD, s=(1, 1))
    pp(ellipse(62, 12, 8, 4, -20), MOSS, (1, 1), line=1.2)
    pp("M 16,58 C 28,66 68,66 80,58 L 78,70 C 66,76 30,76 18,70 Z", tone("#d8b070"), (3, 2))


def leafcrown_hood() -> None:
    """A hood of overlapping evergreen leaves with a leaf for a peak."""
    pp("M 18,84 C 12,56 20,26 48,10 C 76,26 84,56 78,84 C 66,72 30,72 18,84 Z", tone("#3a8a3a"), (5, 4))
    for row, y in enumerate((30, 44, 58, 70)):
        for k in range(3 + row):
            x = 48 + (k - (2 + row) / 2) * 12
            pp(f"M {x:.1f},{y + 10} C {x - 6:.1f},{y + 4} {x - 4:.1f},{y - 4} {x:.1f},{y - 6} C {x + 4:.1f},{y - 4} {x + 6:.1f},{y + 4} {x:.1f},{y + 10} Z",
               tone("#5aa84a" if (row + k) % 2 else "#4a9a44"), (1, 1), line=1.0, hi=0.3)
    pp("M 48,14 C 40,4 44,-4 52,-6 C 54,2 52,10 48,14 Z", tone("#a8e070"), (1, 1), line=1.2)
    pp("M 30,84 C 30,64 66,64 66,84 Z", tone("#1e3a24"), (1, 1), line=1.6, hi=0)


def eldergrove_circlet() -> None:
    """A wreath of golden leaves from the Elder Tree's crown."""
    glow(48, 50, 44, "#f8e080", 0.35)
    put(f'<ellipse cx="48" cy="54" rx="34" ry="14" fill="none" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse cx="48" cy="54" rx="34" ry="14" fill="none" stroke="#a88a40" stroke-width="2.6"/>')
    for k in range(11):
        t = math.pi + k * math.pi / 10
        x, y = 48 + math.cos(t) * 34, 54 + math.sin(t) * 14
        ang = math.degrees(t) + 90
        pp(ellipse(x + math.cos(t) * 5, y + math.sin(t) * 6 - 4, 8, 3.6, ang + 50), tone("#e8c050", "#fff4b0"),
           (1, 1), line=1.2, hi=0.3)
    for k in range(5):
        t = k * math.pi / 4
        x, y = 48 + math.cos(t) * 34, 54 + math.sin(t) * 14
        pp(ellipse(x, y + 2, 7, 3, math.degrees(t) + 120), tone("#d8b040"), (1, 1), line=1.2, hi=0.3)
    gem(48, 40, 5, "#e8ffd8", "#6ac84a", 10)
    for x, y in ((20, 50), (76, 50), (34, 64), (62, 64)):
        jewel(x, y, 2.4, "emerald", False)


def straw_sunhat() -> None:
    """A wide palm-straw sunhat with a red ribbon and a woven crown."""
    pp(ellipse(48, 60, 46, 14), tone("#f0d890"), (4, 3))
    for r in (24, 34, 42):
        dl(f"M {48 - r},60 C {48 - r},{60 + r * .32:.1f} {48 + r},{60 + r * .32:.1f} {48 + r},60", "#c8a860", 1.0)
    pp("M 28,58 C 26,34 34,24 48,24 C 62,24 70,34 68,58 Z", tone("#f0d890"), (4, 3))
    for y in (32, 40, 48):
        dl(f"M 30,{y} C 40,{y + 2} 56,{y + 2} 66,{y}", "#c8a860", 1.0)
    pp(rr(27, 48, 69, 57, 2), RED, (1, 1), line=1.6)
    pp("M 66,52 L 78,64 L 72,66 Z", RED, (1, 1), line=1.2)


def hibiscus_crown() -> None:
    """A garland of hibiscus flowers with leaves, fresh as the day it was picked."""
    put(f'<ellipse cx="48" cy="56" rx="34" ry="14" fill="none" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse cx="48" cy="56" rx="34" ry="14" fill="none" stroke="#3a8a3a" stroke-width="2.6"/>')
    for k, (x, y, r) in enumerate(((16, 54, 9), (32, 66, 10), (48, 42, 12), (64, 66, 10), (80, 54, 9))):
        for j in range(5):
            a = math.radians(j * 72 - 90 + k * 13)
            pp(ellipse(x + math.cos(a) * r * .55, y + math.sin(a) * r * .55, r * .55, r * .4, math.degrees(a)),
               tone("#ff5a7a" if k % 2 == 0 else "#ffb040"), (1, 1), line=1.0, hi=0.3)
        dot(x, y, 2.4, "#fff0a0", 0.8)
        dl(f"M {x},{y} L {x + 3},{y - 5}", "#c02a4a", 1.0)
    for x, y, a in ((24, 62, 30), (40, 58, -20), (56, 58, 20), (72, 62, -30)):
        pp(ellipse(x, y, 6, 2.6, a), LEAF, (1, 1), line=1.0, hi=0.3)
    for x, y in ((24, 68), (40, 70), (56, 70), (72, 68)):
        jewel(x, y, 2, "pearl", False)


def sunfall_diadem() -> None:
    """A gold band with a half-sunk sun stone and rays, like the sun on the sea's edge."""
    glow(48, 40, 40, "#ffb060", 0.55)
    for k in range(9):
        a = math.radians(180 + k * 22.5)
        x0, y0 = 48 + math.cos(a) * 16, 52 + math.sin(a) * 16
        x1, y1 = 48 + math.cos(a) * 30, 52 + math.sin(a) * 30
        pp(poly([(x0 - math.sin(a) * 3, y0 + math.cos(a) * 3), (x1, y1), (x0 + math.sin(a) * 3, y0 - math.cos(a) * 3)]),
           GOLD, (1, 1), line=1.2, hi=0.3)
    gid = B.S.uid("sun")
    B.S.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0a0"/>'
                    f'<stop offset=".6" stop-color="#ff9a4a"/><stop offset="1" stop-color="#e8504a"/></linearGradient>')
    d = "M 34,52 A 14,14 0 0 1 62,52 Z"
    put(f'<path d="{d}" fill="url(#{gid})"/>')
    ol(d, 1.8)
    pp("M 10,52 C 30,46 66,46 86,52 L 84,62 C 66,56 30,56 12,62 Z", GOLD, (2, 2))
    for x in (22, 36, 60, 74):
        dl(f"M {x},55 C {x + 3},53 {x + 6},57 {x + 9},55", "#5ab8e8", 1.4)
    for x in (22, 74):
        jewel(x, 55, 3, "ruby", False)
    jewel(48, 46, 3.4, "sun")


def linen_wrap() -> None:
    """A long white head wrap wound in layers, its tail hanging at the side."""
    for k, y in enumerate((60, 50, 40, 30)):
        w = 36 - k * 4
        pp(f"M {48 - w},{y + 8} C {48 - w},{y - 8} {48 + w},{y - 10} {48 + w},{y + 4} C {48 + w - 8},{y + 12} {48 - w + 8},{y + 14} {48 - w},{y + 8} Z",
           tone("#f8f4e8", "#ffffff"), (3, 3))
    pp("M 74,58 C 82,66 84,80 80,92 L 72,90 C 74,80 72,70 68,62 Z", tone("#f0ecdc"), (2, 2))
    pp(circ(48, 28, 5), tone("#d8a050"), (1, 1), line=1.4)


def scarab_circlet() -> None:
    """A thin gold band holding a polished Scarabite shell with its wings half open."""
    put(f'<ellipse cx="48" cy="58" rx="36" ry="13" fill="none" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse cx="48" cy="58" rx="36" ry="13" fill="none" stroke="#e8b840" stroke-width="2.6"/>')
    for sx in (-1, 1):
        wing = f"M 48,46 C {48 + sx * 14},30 {48 + sx * 34},28 {48 + sx * 40},36 C {48 + sx * 32},44 {48 + sx * 18},50 48,52 Z"
        pp(wing, tone("#3ac0b0"), (2, 2))
        for k in range(3):
            dl(f"M {48 + sx * 8},{48 - k} L {48 + sx * (22 + k * 6)},{38 + k * 2}", "#1a7068", 1.0)
    pp(ellipse(48, 48, 10, 13), GOLD, (2, 2))
    dl("M 48,36 L 48,60", "#9a6a18", 1.2)
    pp(circ(48, 33, 6), GOLD, (1, 1), line=1.4)
    for x, y in ((44, 46), (52, 52), (45, 56)):
        fl(circ(x, y, 1.6), "#3ac0b0")
    for x in (24, 72):
        gilt(f"M {x},66 L {x},70", 1.0)
        jewel(x, 72, 2.4, "teal", False)
    jewel(48, 33, 2.4, "ruby", False)


def sandsea_crown() -> None:
    """The crown of a city the dunes swallowed: little towers, gates and domes in gold."""
    towers = [(18, 34), (30, 22), (48, 14), (66, 22), (78, 34)]
    pp(rr(12, 54, 84, 70, 3), GOLD, (2, 2))
    for k, (x, top) in enumerate(towers):
        w = 7 if k != 2 else 9
        pp(rr(x - w, top + 8, x + w, 56, 1), tone("#e8b840"), (2, 2), line=1.6)
        if k == 2:
            pp(f"M {x - w},{top + 10} C {x - w},{top - 4} {x + w},{top - 4} {x + w},{top + 10} Z", tone("#3ac0b0"), (1, 1), line=1.4)
            dl(f"M {x},{top - 2} L {x},{top - 8}", INK, 1.4)
        else:
            for j in (-1, 1):
                pp(rr(x + j * w * .6 - 2, top + 4, x + j * w * .6 + 2, top + 9, 0.5), tone("#e8b840"), (1, 1), line=1.0)
        pp(f"M {x - 2.5},56 L {x - 2.5},{48 if k != 2 else 46} C {x - 2.5},{44 if k != 2 else 42} {x + 2.5},{44 if k != 2 else 42} {x + 2.5},{48 if k != 2 else 46} L {x + 2.5},56 Z",
           tone("#6a3a1a"), (1, 1), line=1.0, hi=0)
    for x in (24, 48, 72):
        gem(x, 62, 3.2, "#c8fff0", "#1a8a80")
    for x, top in ((30, 22), (66, 22)):
        dl(f"M {x},{top + 4} L {x},{top - 8}", INK, 1.4)
        pp(poly([(x, top - 8), (x + 10, top - 5), (x, top - 2)]), tone("#d84a4a"), (1, 1), line=1.0)
    jewel(48, 10, 2.6, "sun", False)


def knit_beanie() -> None:
    """A striped knitted beanie with a big pompom and a folded cuff."""
    pp("M 18,64 C 16,36 30,20 48,20 C 66,20 80,36 78,64 Z", tone("#d84a4a"), (5, 4))
    for y in (34, 46):
        fl(f"M {18 + (64 - y) * .1},{y} C 34,{y - 3} 62,{y - 3} {78 - (64 - y) * .1},{y} L {78 - (64 - y) * .1},{y + 5} C 62,{y + 2} 34,{y + 2} {18 + (64 - y) * .1},{y + 5} Z",
           "#ffffff", 0.95)
    for x in range(24, 76, 7):
        dl(f"M {x},26 C {x + 1},40 {x},52 {x + 1},62", "#902a2a", 0.8, 0.5)
    pp(rr(14, 60, 82, 76, 6), tone("#c83a3a"), (3, 2))
    for x in range(20, 80, 6):
        dl(f"M {x},62 L {x},74", "#902a2a", 1.0)
    pp(blob([(48, 6), (58, 10), (60, 20), (50, 26), (38, 22), (38, 12)]), SNOW, (2, 2))
    gilt("M 16,62 L 80,62", 1.0)
    pp(spikes(48, 68, 3, 7, 6), GOLD, (1, 1), line=1.2)
    jewel(48, 68, 2.6, "ice", False)


def snowflake_circlet() -> None:
    """A silver band with a six-armed snowflake of Frost Crystal at the brow."""
    put(f'<ellipse cx="48" cy="60" rx="36" ry="12" fill="none" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse cx="48" cy="60" rx="36" ry="12" fill="none" stroke="#c8d0e0" stroke-width="2.6"/>')
    glow(48, 36, 28, "#bff4ff", 0.6)
    for k in range(6):
        a = math.radians(k * 60 - 90)
        x1, y1 = 48 + math.cos(a) * 22, 36 + math.sin(a) * 22
        stick([(48, 36), (x1, y1)], 5, ICE, s=(1, 1), line=1.6)
        for t in (0.55,):
            bx, by = 48 + math.cos(a) * 22 * t, 36 + math.sin(a) * 22 * t
            for da in (-50, 50):
                b = a + math.radians(da)
                dl(f"M {bx:.1f},{by:.1f} L {bx + math.cos(b) * 8:.1f},{by + math.sin(b) * 8:.1f}", INK, 4)
                dl(f"M {bx:.1f},{by:.1f} L {bx + math.cos(b) * 8:.1f},{by + math.sin(b) * 8:.1f}", "#e0f8ff", 2)
    gem(48, 36, 5, "#ffffff", "#5aa8e0", 8)
    for x in (20, 76):
        jewel(x, 64, 2.8, "ice", False)
    for x in (30, 66):
        jewel(x, 70, 2.2, "pearl", False)


def frostpeak_tiara() -> None:
    """A tiara of jagged ice peaks, the tallest glowing like a summit at dawn."""
    glow(48, 26, 30, "#ffb0d8", 0.5)
    peaks = [(14, 46), (24, 30), (34, 40), (48, 8), (62, 40), (72, 30), (82, 46)]
    pts = [(10, 60)] + peaks + [(86, 60), (86, 66), (10, 66)]
    pp(poly(pts), ICE, (3, 3))
    fl(poly([(40, 26), (48, 8), (56, 26), (48, 22)]), "#ffd8ec", 0.9)
    for x, y in ((24, 34), (72, 34)):
        fl(poly([(x - 3, y + 8), (x, y), (x + 3, y + 8)]), "#ffffff", 0.8)
    pp(rr(8, 58, 88, 68, 3), tone("#b090ff"), (2, 2))
    gem(48, 50, 5, "#ffffff", "#b090ff", 10)
    for x in (16, 26, 36, 60, 70, 80):
        jewel(x, 63, 1.8, "pearl", False)
    for x in (24, 72):
        jewel(x, 42, 2.4, "amethyst", False)


def wardenglass_crown() -> None:
    """Crystal spires taken from the Prism Warden's back, set on a violet band."""
    glow(48, 32, 38, "#bff4ff", 0.5)
    for x, h, w in ((22, 30, 7), (36, 46, 8), (50, 56, 9), (64, 42, 8), (76, 28, 6)):
        pp(poly([(x - w, 60), (x - w * .6, 60 - h * .75), (x, 60 - h), (x + w * .6, 60 - h * .75), (x + w, 60)]),
           tone("#a8e4f4", "#ffffff"), (2, 2), line=1.8)
        dl(f"M {x},{60 - h + 3} L {x},58", "#6ab8e0", 1.0)
    pp(rr(10, 58, 86, 72, 4), VIOLET, (3, 2))
    gem(48, 65, 4, "#ffd8f0", "#c24a90", 8)
    gilt("M 12,60 L 84,60", 1.0)
    gilt("M 12,70 L 84,70", 1.0)
    for x in (22, 74):
        jewel(x, 65, 3, "ice", False)


def bellwright_helm() -> None:
    """The Anchor Warden's lantern cupola cut down into a helm, its lamp lit inside."""
    pp(blob([(18, 72), (20, 34), (48, 18), (76, 34), (78, 72)], 0.9), IRON, (5, 4))
    glow(48, 50, 26, "#ffb444", 0.7)
    for x in (32, 48, 64):
        fl(rr(x - 5, 36, x + 5, 64, 2), "#ffe7a0")
        ol(rr(x - 5, 36, x + 5, 64, 2), 1.4)
    pp(blob([(12, 36), (48, 8), (84, 36), (48, 28)], 0.8), tone("#4a9488"), (3, 3))
    pp(circ(48, 8, 5), BRASS, (1, 1), line=1.6)
    pp(rr(14, 68, 82, 80, 4), BRASS, (3, 2))
    for x in (22, 36, 60, 74):
        dot(x, 74, 1.8, "#f2cf7c", 0.8)


def glowcap_antler_crown() -> None:
    """Hollowhart's shed antlers on a bark band, glowcap mushrooms still lit on the tines."""
    for sx in (-1, 1):
        base = (48 + sx * 16, 60)
        stick([base, (48 + sx * 24, 40), (48 + sx * 34, 20), (48 + sx * 40, 6)], 6, DARKWOOD, w1=3, s=(1, 1), line=1.8)
        stick([(48 + sx * 24, 40), (48 + sx * 40, 34)], 4, DARKWOOD, w1=2.4, s=(1, 1), line=1.6)
        stick([(48 + sx * 31, 26), (48 + sx * 24, 12)], 4, DARKWOOD, w1=2.4, s=(1, 1), line=1.6)
        for x, y in ((48 + sx * 40, 4), (48 + sx * 41, 32), (48 + sx * 23, 10)):
            glow(x, y, 9, "#6ad8ff", 0.8)
            pp(f"M {x - 5},{y + 1} C {x - 5},{y - 5} {x + 5},{y - 5} {x + 5},{y + 1} Z", tone("#6ad8ff", "#e0fbff"), (1, 1), line=1.2)
    pp(rr(18, 58, 78, 72, 5), tone("#664430"), (3, 2))
    for x in (28, 44, 60):
        pp(ellipse(x, 60, 6, 3, -20), tone("#4f9a40"), (1, 1), line=1.0, hi=0.3)
    gilt("M 20,60 L 76,60", 1.0)
    gilt("M 20,70 L 76,70", 1.0)
    jewel(48, 65, 3.6, "teal")



# ---------------------------------------------------------------- coats and body armour (front view)

def torso(pl: dict, sleeves: str = "short", hem: float = 84, flare: float = 0, s: tuple = (5, 4)) -> str:
    """A garment outline: shoulders, sleeves and a hem; returns the path so details can follow it."""
    lo = {"none": (26, 30), "short": (14, 46), "long": (8, 78)}[sleeves]
    d = (f"M 36,14 C 42,20 54,20 60,14 L 74,20 C 80,24 84,30 {96 - lo[0]},{lo[1]} L {96 - lo[0] - 10},{lo[1] + 4} "
         f"L 70,36 L {70 + flare},{hem} L {26 - flare},{hem} L 26,36 L {lo[0] + 10},{lo[1] + 4} L {lo[0]},{lo[1]} "
         f"C 12,30 16,24 22,20 Z")
    pp(d, pl, s)
    return d


def patched_vest() -> None:
    """An open vest that is now more patches than vest."""
    for sx in (-1, 1):
        d = (f"M {48 + sx * 6},16 L {48 + sx * 20},14 C {48 + sx * 30},20 {48 + sx * 32},30 {48 + sx * 30},40 "
             f"L {48 + sx * 26},44 L {48 + sx * 28},82 L {48 + sx * 6},84 L {48 + sx * 4},50 Z")
        pp(d, tone("#a8885a"), (4, 3))
    for x, y, c in ((30, 60, "#5a8ac8"), (62, 34, "#c84a3a"), (64, 66, "#6a9a4a")):
        pp(rr(x - 6, y - 6, x + 6, y + 6, 1.5), tone(c), (1, 1), line=1.2, hi=0.2)
        for k in range(3):
            dl(f"M {x - 7 + k * 5},{y - 8} L {x - 5 + k * 5},{y - 5}", INK, 0.9)
    for y in (36, 52, 68):
        dot(56, y, 2, "#6e5636")


def stormweave_coat() -> None:
    """A long yellow oilskin slicker with a hood, toggles and lightning stitching."""
    d = torso(tone("#f0c030", "#fff0a0"), "long", 90, 6)
    pp("M 32,16 C 30,2 66,2 64,16 C 58,22 38,22 32,16 Z", tone("#e0b020"), (2, 2))
    dl("M 48,20 L 48,90", INK, 1.4)
    for y in (34, 50, 66):
        pp(rr(40, y - 2, 56, y + 2, 2), tone("#5a3a2a"), (1, 1), line=1.0)
    dl("M 30,70 L 36,62 L 34,72 L 40,64", "#4a3a8a", 1.8)
    dl("M 62,40 L 68,32 L 66,42 L 72,34", "#4a3a8a", 1.8)


def tidecloth_tunic() -> None:
    """A life vest of cork blocks sewn into sea-green cloth, with buckled straps."""
    torso(tone("#5aa88a"), "none", 82)
    for x in (32, 64):
        for y in (34, 52, 68):
            pp(rr(x - 9, y - 7, x + 9, y + 7, 3), tone("#d8b07a"), (2, 2), line=1.4)
            for px, py in ((x - 4, y - 2), (x + 3, y + 2)):
                fl(circ(px, py, 1), "#8a6a40")
    for y in (44, 62):
        pp(rr(24, y - 2, 72, y + 2, 1), tone("#3a3a48"), (1, 1), line=1.0, hi=0)
        pp(rr(44, y - 4, 52, y + 4, 1), STEEL, (1, 1), line=1.2)


def prism_mail() -> None:
    """A tunic of violet glass scales that ring softly when you walk."""
    d = torso(tone("#8a7cc0"), "short", 84)
    cid = B.S.uid("c")
    B.S.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
    put(f'<g clip-path="url(#{cid})">')
    for row in range(9):
        y = 22 + row * 7.5
        for k in range(10):
            x = 10 + k * 9 + (4.5 if row % 2 else 0)
            pp(f"M {x - 4.5:.1f},{y:.1f} C {x - 4.5:.1f},{y + 6:.1f} {x + 4.5:.1f},{y + 6:.1f} {x + 4.5:.1f},{y:.1f}",
               tone("#a8e4f4" if (row + k) % 3 == 0 else "#9a8ae8"), (1, 1), line=1.0, hi=0.3)
    put("</g>")
    ol(d)
    pp("M 38,16 C 42,24 54,24 58,16", tone("#bff4ff"), (1, 1), line=1.6)


def shardcloth_robe() -> None:
    """A long robe with wide bell sleeves, sewn with shards that catch the light."""
    pp("M 34,14 C 42,20 54,20 62,14 L 70,20 L 92,62 L 74,68 L 70,46 L 76,92 L 20,92 L 26,46 L 22,68 L 4,62 L 26,20 Z",
       tone("#6a8ac8"), (5, 4))
    dl("M 48,20 L 48,92", "#3a4e88", 1.2)
    pp(rr(28, 44, 68, 50, 2), tone("#bff4ff"), (1, 1), line=1.4)
    for x, y in ((36, 60), (58, 70), (40, 80), (62, 30), (34, 30), (84, 60), (12, 60)):
        pp(poly([(x, y - 4), (x + 3, y), (x, y + 4), (x - 3, y)]), GLASS, (1, 1), line=1.0, hi=0.3)


def aurora_mantle() -> None:
    """A heavy cloak that ripples with the northern lights, fastened by a gold clasp."""
    d = "M 30,14 C 40,20 56,20 66,14 C 80,30 88,60 90,90 C 70,96 26,96 6,90 C 8,60 16,30 30,14 Z"
    pp(d, tone("#2a5a6a"), (5, 4))
    for k, c in enumerate(("#8ff0c8", "#b090ff", "#6ad8a8")):
        y = 44 + k * 14
        dl(f"M {14 + k * 2},{y} C 30,{y - 10} 44,{y + 8} 58,{y - 4} C 70,{y - 12} 78,{y} {84 - k * 2},{y - 6}", c, 3.4, 0.7)
    pp("M 30,14 C 40,26 56,26 66,14 C 58,8 38,8 30,14 Z", tone("#1f3a4a"), (2, 2))
    pp(circ(48, 24, 6), GOLD, (1, 1), line=1.6)
    gem(48, 24, 3, "#e8fff4", "#3a8a7a")


def barkplate_vest() -> None:
    """A small barrel worn as armour, iron hoops and all, hung from two leather straps."""
    for sx in (-1, 1):
        stick([(48 + sx * 14, 26), (48 + sx * 18, 8)], 6, LEATHER, s=(1, 1), line=1.6)
    barrel = "M 22,26 C 18,46 18,66 22,86 C 36,92 60,92 74,86 C 78,66 78,46 74,26 C 60,20 36,20 22,26 Z"
    pp(barrel, WOOD, (5, 4))
    for x in (32, 42, 54, 64):
        dl(f"M {x},24 C {x - 2},46 {x - 2},68 {x},90", "#6a4a2c", 1.0)
    for y, bend in ((32, -4), (56, 0), (80, 4)):
        pp(f"M 20,{y - 3} C 36,{y - 3 + bend} 60,{y - 3 + bend} 76,{y - 3} L 76,{y + 3} C 60,{y + 3 + bend} 36,{y + 3 + bend} 20,{y + 3} Z",
           IRON, (1, 1), line=1.4, hi=0.3)
    pp(ellipse(48, 24, 26, 5), tone("#c8965a"), (1, 1), line=1.6)
    pp(circ(62, 66, 3), DARKWOOD, (1, 1), line=1.2)


def mossweave_cloak() -> None:
    """A hooded cloak of living moss on a frame of vines, a few flowers in it."""
    pp("M 26,30 C 10,50 6,74 8,92 L 88,92 C 90,74 86,50 70,30 Z", tone("#3a7a44"), (5, 4))
    pp("M 26,34 C 20,10 76,10 70,34 C 62,42 34,42 26,34 Z", tone("#3a7a44"), (3, 3))
    pp("M 34,32 C 32,18 64,18 62,32 C 56,36 40,36 34,32 Z", tone("#1e3a24"), (1, 1), line=1.4, hi=0)
    for x0 in (16, 30, 66, 80):
        dl(f"M {x0},40 C {x0 - 4},56 {x0 + 4},70 {x0},90", "#2a5a24", 1.2)
    for x, y in ((22, 92), (40, 92), (58, 92), (76, 92)):
        pp(f"M {x - 6},{y} C {x - 4},{y + 6} {x + 4},{y + 6} {x + 6},{y} Z", MOSS, (1, 1), line=1.0)
    for x, y in ((34, 60), (62, 52), (50, 74)):
        dot(x, y, 2.4, "#f8e080", 0.8)


def breezy_shirt() -> None:
    """A loose short-sleeved shirt printed with palm leaves, collar open."""
    d = torso(tone("#4ac8d8"), "short", 84)
    cid = B.S.uid("c")
    B.S.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
    put(f'<g clip-path="url(#{cid})">')
    for x, y, a in ((28, 40, 30), (62, 56, -20), (36, 72, 10), (74, 30, 40), (18, 58, -30), (54, 32, 0)):
        for j in range(4):
            fl(ellipse(x + math.cos(math.radians(a + j * 40)) * 5, y + math.sin(math.radians(a + j * 40)) * 5,
                       6, 2, a + j * 40), "#2a9a5a", 0.9)
        fl(circ(x, y, 1.8), "#fff0a0")
    put("</g>")
    ol(d)
    pp("M 36,14 L 48,32 L 40,36 L 32,22 Z", tone("#4ac8d8"), (1, 1), line=1.6)
    pp("M 60,14 L 48,32 L 56,36 L 64,22 Z", tone("#4ac8d8"), (1, 1), line=1.6)
    for y in (44, 58, 72):
        dot(48, y, 1.8, "#ffffff")


def turtleshell_mail() -> None:
    """Plates from the shells old turtles shed, laced together with sea-grass."""
    for sx in (-1, 1):
        stick([(48 + sx * 18, 22), (48 + sx * 30, 10)], 6, tone("#6a9a5a"), s=(1, 1), line=1.6)
    shell = "M 14,46 C 14,22 32,14 48,14 C 64,14 82,22 82,46 C 82,70 66,88 48,88 C 30,88 14,70 14,46 Z"
    pp(shell, tone("#6a9a5a"), (5, 4))
    hexes = [(48, 30), (34, 42), (62, 42), (48, 54), (34, 66), (62, 66), (48, 78)]
    for x, y in hexes:
        pts = [(x + math.cos(math.radians(a)) * 9, y + math.sin(math.radians(a)) * 8) for a in range(0, 360, 60)]
        pp(poly(pts), tone("#e8d090"), (1, 1), line=1.2, hi=0.3)
    dl("M 14,46 C 30,50 66,50 82,46", "#3a5a34", 1.0, 0.6)
    for k in range(12):
        t = k * math.tau / 12
        stud(48 + math.cos(t) * 31, 51 + math.sin(t) * 33, 1.8)
    jewel(48, 54, 3.6, "teal")


def nomad_robe() -> None:
    """A woven rug with a hole for the head, worn as a poncho, tassels on every edge."""
    pp("M 10,30 L 38,14 L 58,14 L 86,30 L 80,84 L 16,84 Z", tone("#c84a3a"), (5, 4))
    pp(ellipse(48, 18, 9, 5), tone("#5a2a1a"), (1, 1), line=1.6, hi=0)
    for y, c in ((36, "#e8d0a0"), (58, "#3a5ab8"), (74, "#e8d0a0")):
        fl(f"M {13 - (y - 30) * .05},{y} L {83 + (y - 30) * .05},{y} L {83 + (y - 30) * .05},{y + 5} L {13 - (y - 30) * .05},{y + 5} Z", c, 0.95)
    for x in (30, 48, 66):
        pp(poly([(x, 40), (x + 7, 50), (x, 58), (x - 7, 50)]), tone("#e8b040"), (1, 1), line=1.2, hi=0.3)
    for x in range(18, 82, 5):
        dl(f"M {x},84 L {x},91", INK, 2.4)
        dl(f"M {x},84 L {x},90", "#e8d0a0", 1.2)


def scarabshell_cuirass() -> None:
    """A breastplate of golden Scarabite shell, its centre line split like folded wings."""
    d = "M 20,22 C 30,14 40,18 48,18 C 56,18 66,14 76,22 C 82,42 78,70 66,86 L 30,86 C 18,70 14,42 20,22 Z"
    pp(d, tone("#e8b840", "#fff0b0"), (5, 4))
    dl("M 48,20 L 48,86", "#9a6a18", 1.6)
    for y in (40, 56, 70):
        dl(f"M 24,{y} C 34,{y + 6} 42,{y + 4} 48,{y}", "#9a6a18", 1.0)
        dl(f"M 72,{y} C 62,{y + 6} 54,{y + 4} 48,{y}", "#9a6a18", 1.0)
    for sx in (-1, 1):
        pp(ellipse(48 + sx * 28, 22, 12, 8, sx * 20), tone("#3ac0b0"), (2, 2))
    gem(48, 32, 4, "#c8fff0", "#1a8a80", 8)
    gilt("M 26,30 C 34,26 42,28 48,32", 1.2)
    gilt("M 70,30 C 62,26 54,28 48,32", 1.2)
    jewel(48, 58, 3.2, "sun", False)
    jewel(48, 76, 2.6, "teal", False)


def fur_parka() -> None:
    """A long hooded parka with a ruff of fluff round the hood and toggles down the front."""
    torso(tone("#4a7ab0"), "long", 90, 4)
    ruff = blob([(26, 18), (34, 4), (48, 0), (62, 4), (70, 18), (62, 26), (48, 28), (34, 26)])
    pp(ruff, SNOW, (2, 2))
    pp(ellipse(48, 15, 13, 9), tone("#2a3a5a"), (1, 1), line=1.6, hi=0)
    for y in (40, 56, 72):
        pp(rr(44, y - 4, 52, y + 4, 2), tone("#c8965a"), (1, 1), line=1.2)
    for x0, y0 in ((12, 74), (84, 74), (24, 88), (72, 88)):
        pp(ellipse(x0, y0, 7, 4), SNOW, (1, 1), line=1.2, hi=0.3)
    dl("M 48,28 L 48,90", "#2a4a78", 1.2)
    for y in (40, 56, 72):
        pp(rr(44, y - 4, 52, y + 4, 2), GOLD, (1, 1), line=1.2)
    pp(spikes(34, 50, 2, 6, 6), tone("#e4f6ff"), (1, 1), line=1.0)
    jewel(48, 28, 3, "ice")


def icehorn_plate() -> None:
    """Plate armour of pale ice over thick fleece, with curled horn pauldrons."""
    torso(tone("#f0e8dc"), "short", 86)
    pp("M 28,26 L 68,26 L 66,64 C 60,72 36,72 30,64 Z", ICE, (4, 3))
    dl("M 48,28 L 48,68", "#6a9ac8", 1.2)
    dl("M 34,44 C 42,48 54,48 62,44", "#6a9ac8", 1.2)
    for sx in (-1, 1):
        pp(f"M {48 + sx * 22},18 C {48 + sx * 40},12 {48 + sx * 46},28 {48 + sx * 38},36 C {48 + sx * 32},40 {48 + sx * 26},34 {48 + sx * 30},28 Z",
           tone("#6a7a90"), (2, 2))
    for y in (74, 80):
        dl(f"M 28,{y} L 68,{y}", "#c8b8a0", 1.0)
    gilt("M 28,26 L 68,26 L 66,64 C 60,72 36,72 30,64 Z", 1.2)
    for x, y in ((32, 32), (64, 32), (34, 60), (62, 60)):
        stud(x, y, 1.8)
    jewel(48, 44, 4, "ice")


def galebrow_fleece() -> None:
    """A coat of cloud-wool shorn from the Mill Ram, so fluffy it nearly floats."""
    puffs = [(28, 22, 12), (48, 18, 13), (68, 22, 12), (20, 42, 13), (76, 42, 13), (34, 46, 14), (62, 46, 14),
             (24, 68, 13), (48, 66, 15), (72, 68, 13), (36, 84, 11), (60, 84, 11)]
    for x, y, r in puffs:
        pp(circ(x, y, r), tone("#f4eee0", "#ffffff"), (3, 3))
    pp(rr(28, 52, 68, 58, 2), tone("#c23a5a"), (1, 1), line=1.4)
    for x, y in ((30, 30), (60, 70), (44, 40)):
        pp(spikes(x, y, 2, 4.5, 5), GOLD, (1, 1), line=1.0)
    pp(circ(48, 55, 4), tone("#b89058"), (1, 1), line=1.2)


def rimeback_mantle() -> None:
    """A shoulder mantle of white bear fur set with plates of ice that never melt."""
    d = "M 8,40 C 10,22 30,12 48,12 C 66,12 86,22 88,40 C 86,56 82,66 76,72 L 66,64 L 58,76 L 48,66 L 38,76 L 30,64 L 20,72 C 14,66 10,56 8,40 Z"
    pp(d, tone("#dce6f4", "#ffffff"), (5, 4))
    for x, y in ((24, 36), (72, 36), (48, 30)):
        pp(poly([(x - 8, y), (x, y - 10), (x + 8, y), (x, y + 10)]), ICE, (2, 2), line=1.6)
    pp(ellipse(48, 14, 14, 5), tone("#7a8aa8"), (1, 1), line=1.6, hi=0)
    gem(48, 48, 4, "#e8fff8", "#4ad0a8", 8)
    for x in (16, 32, 64, 80):
        dl(f"M {x},50 C {x + 2},56 {x - 2},60 {x},64", "#a8b8d0", 1.0)
    gilt("M 30,22 C 38,28 58,28 66,22", 1.4)
    for x in (30, 66):
        jewel(x, 22, 2.6, "sapphire", False)
    for x, y in ((24, 36), (72, 36), (48, 30)):
        jewel(x, y, 2.2, "ice", False)



# ---------------------------------------------------------------- gloves (a right hand, palm out, fingers up)

def flared_cuff(pl: dict, length: float, flare: float) -> None:
    """A gauntlet cuff that widens towards the elbow."""
    pp(f"M 28,74 L 64,74 L {66 + flare},{76 + length} L {26 - flare},{76 + length} Z", pl, (2, 2))


def fist(pl: dict, cuff: dict | None = None, cuff_len: float = 14) -> None:
    """A gloved fist seen from the back: four knuckles, thumb wrapped round the front."""
    pp("M 20,40 C 20,26 76,26 76,40 L 76,64 C 76,78 64,84 48,84 C 32,84 20,78 20,64 Z", pl, (4, 3))
    for x in (34, 48, 62):
        dl(f"M {x},30 L {x},50", INK, 1.0, 0.6)
    pp("M 20,54 C 10,54 8,66 18,70 L 30,68 Z", pl, (2, 2), line=1.8)
    if cuff:
        pp(rr(26, 80, 70, 80 + cuff_len, 3), cuff, (2, 2))


def pointing(pl: dict, cuff: dict | None = None) -> None:
    """A gloved hand pointing up: one finger raised, the rest curled."""
    pp(rr(29, 8, 41, 50, 6), pl, (2, 2), line=2.0)
    pp("M 26,44 C 26,38 70,36 70,44 L 70,66 C 70,76 60,80 48,80 C 34,80 26,76 26,66 Z", pl, (4, 3))
    for x in (45, 55, 64):
        pp(f"M {x - 5},40 C {x - 5},32 {x + 5},32 {x + 5},40 L {x + 5},46 L {x - 5},46 Z", pl, (1, 1), line=1.6)
    pp("M 68,52 C 76,48 84,52 80,58 C 76,62 72,64 68,68 Z", pl, (2, 2), line=2.0)
    if cuff:
        pp(rr(26, 76, 70, 90, 3), cuff, (2, 2))


def hand(pl: dict, cuff: dict | None = None, fingers: bool = True, cuff_len: float = 14, s: tuple = (4, 3)) -> None:
    """A gloved hand: palm, four fingers, thumb and a cuff below."""
    if fingers:
        for k, (x, top) in enumerate(((32, 18), (42, 12), (52, 14), (61, 22))):
            pp(rr(x - 5, top, x + 5, 50, 5), pl, (2, 2), line=2.0)
    pp("M 26,44 C 26,40 66,38 66,44 L 66,66 C 66,76 58,80 46,80 C 34,80 26,76 26,66 Z", pl, s)
    pp("M 64,52 C 72,46 82,46 82,54 C 82,60 74,64 66,70 Z", pl, (2, 2), line=2.0)
    if cuff:
        pp(rr(26, 76, 66, 76 + cuff_len, 3), cuff, (2, 2))


def rope_gloves() -> None:
    """Hands bound in knotted climbing rope, a loose end trailing from the wrist."""
    hand(tone("#c49a68"), ROPE)
    for y in (48, 56, 64, 72):
        dl(f"M 26,{y} C 36,{y + 4} 56,{y - 2} 66,{y + 2}", "#86643e", 1.6)
    for y in (79, 84, 88):
        dl(f"M 27,{y} C 40,{y + 3} 54,{y - 2} 65,{y + 1}", "#86643e", 1.0)
    pp(circ(68, 82, 5), ROPE, (1, 1), line=1.4)
    dl("M 72,84 C 80,88 82,94 78,98", INK, 4)
    dl("M 72,84 C 80,88 82,94 78,98", "#e9dcb8", 2)


def sailmaker_mitts() -> None:
    """A canvas work glove lying at a slant: a leather palm patch and a wide stitched cuff."""
    with tilt(-24):
        hand(CLOTH)
        flared_cuff(tone("#8a5a32"), 18, 8)
        pp("M 30,52 C 40,48 56,48 62,52 L 62,68 C 56,74 36,74 30,68 Z", LEATHER, (2, 2), line=1.6)
        for x in (32, 42, 52, 61):
            dl(f"M {x - 3},40 L {x + 3},40", "#b3a888", 1.0)
        dl("M 26,84 L 66,84", "#e9e2cc", 1.0)


def gustgrip_gloves() -> None:
    """A fingerless glove pointing the way the wind blows, a Gustling's whirl on the back."""
    with tilt(14):
        pp(rr(29.5, 10, 40.5, 46, 5.5), tone("#f0c8a8"), (2, 2), line=1.8)
        pointing(tone("#5bc0e8"), tone("#2a6a9a"))
        pp(rr(28.5, 36, 41.5, 44, 2), tone("#5bc0e8"), (1, 1), line=1.6)
        dl("M 50,66 C 42,66 42,56 50,56 C 58,56 60,64 54,66 C 50,68 48,62 52,62", "#f4f4f8", 1.8)
    for k in range(3):
        dl(f"M {70 + k * 6},{14 + k * 8} C {76 + k * 6},{10 + k * 8} {80 + k * 6},{18 + k * 8} {86 + k * 6},{14 + k * 8}", "#9fe2ff", 1.8, 0.8)


def crystal_gauntlets() -> None:
    """A heavy crystal-plated fist; each knuckle a small prism, the cuff a flared plate."""
    fist(tone("#9fe0f0", "#ffffff"))
    pp("M 26,80 L 70,80 L 78,98 L 18,98 Z", tone("#a88ad8"), (2, 2))
    for x in (27, 41, 55, 69):
        pp(poly([(x - 6, 34), (x, 22), (x + 6, 34), (x, 42)]), VIOLET, (1, 1), line=1.2, hi=0.3)
    pp(poly([(36, 54), (58, 52), (62, 68), (40, 72)]), GLASS, (2, 2), line=1.4)
    dl("M 40,56 L 54,68", "#ffffff", 1.4, 0.8)


def glassweave_gloves() -> None:
    """A glassblower's long leather glove holding a blowpipe with a glowing bubble."""
    with tilt(-16):
        fist(tone("#b08a5a"))
        flared_cuff(tone("#8a6a40"), 18, 8)
    stick([(4, 74), (78, 26)], 4.5, STEEL, s=(1, 1), line=1.6)
    glow(84, 18, 20, "#ffb060", 0.7)
    pp(circ(84, 20, 13), tone("#ffc890", "#fff4e0"), (2, 2), line=1.8)
    dl("M 77,15 C 79,10 85,9 88,11", "#ffffff", 1.8, 0.9)
    pp("M 26,46 C 34,40 46,42 50,50 L 40,58 C 34,56 30,52 26,50 Z", tone("#b08a5a"), (1, 1), line=1.8)


def mothsilk_gloves() -> None:
    """A long silk glove, moth wings folded at the cuff, glowing softly."""
    glow(48, 50, 36, "#f0d8ff", 0.4)
    with tilt(-10, 0.9, 0, -8):
        hand(tone("#f0d8ff", "#ffffff"), None)
        pp("M 28,76 L 64,76 L 60,118 L 34,118 Z", tone("#f0d8ff", "#ffffff"), (2, 2))
        for sx in (-1, 1):
            pp(f"M 46,104 C {46 + sx * 14},92 {46 + sx * 30},94 {46 + sx * 28},106 C {46 + sx * 26},114 {46 + sx * 12},112 46,108 Z",
               tone("#a88ad8"), (1, 1), line=1.4)
            dot(46 + sx * 20, 103, 2.4, "#ffd04a")


def vinegrip_gloves() -> None:
    """A gardening glove with green vines growing round the fingers and wrist."""
    with tilt(18):
        hand(tone("#e8d8b0"), tone("#6a9a44"))
        _vines()


def _vines() -> None:
    for x in (32, 42, 52, 61):
        dl(f"M {x - 5},{34 + (x % 7)} C {x},{30 + (x % 7)} {x},{40 + (x % 7)} {x + 5},{36 + (x % 7)}", "#3a6a28", 1.8)
    dl("M 24,72 C 36,62 48,76 60,60 C 66,54 72,58 76,52", "#3a6a28", 2)
    for x, y, a in ((36, 66, 20), (56, 64, -30), (72, 54, 40)):
        pp(ellipse(x, y, 5, 2.6, a), LEAF, (1, 1), line=1.0, hi=0.3)


def thorn_knuckles() -> None:
    """A leather fist studded across the knuckles with Thornback bristles."""
    pp("M 20,40 C 20,26 76,26 76,40 L 76,64 C 76,78 64,84 48,84 C 32,84 20,78 20,64 Z", tone("#7a5a48"), (4, 3))
    for x in (28, 40, 52, 64):
        dl(f"M {x},32 L {x},52", "#4a3428", 1.0)
    for x in (26, 38, 50, 62, 72):
        pp(poly([(x - 4, 32), (x + 2, 14), (x + 4, 32)]), tone("#8ab040"), (1, 1), line=1.4)
    pp("M 20,54 C 10,54 8,66 18,70 L 26,68 Z", tone("#7a5a48"), (2, 2), line=1.8)
    pp(rr(26, 80, 70, 94, 3), tone("#4a3428"), (2, 2))
    for x in (32, 48, 64):
        stud(x, 87, 2)
    jewel(48, 58, 3.4, "emerald")


def pearl_gloves() -> None:
    """A pair of clamshells worn like mitts; one is open and holds a pearl."""
    pp("M 14,58 C 14,30 46,26 52,50 C 46,74 14,80 14,58 Z", tone("#f8f0e8", "#ffffff"), (3, 3))
    for k in range(5):
        dl(f"M 50,50 L {16 + k * 2},{40 + k * 8}", "#c8b8b0", 1.0)
    pp("M 44,72 C 44,52 70,48 84,58 C 84,70 70,82 54,84 C 48,82 44,78 44,72 Z", tone("#f8f0e8", "#ffffff"), (3, 3))
    pp("M 46,70 C 52,58 70,56 82,60 C 74,48 54,40 46,56 Z", tone("#e8d8e8"), (2, 2), line=1.8)
    gem(64, 62, 6, "#ffffff", "#c8d8f0", 10)
    for k in range(4):
        dl(f"M 50,78 L {60 + k * 6},{82 - k * 4}", "#c8b8b0", 1.0)


def pincer_gauntlets() -> None:
    """A quilted oven mitt sewn in the shape of a Snapclaw's pincer."""
    pp("M 26,90 L 26,58 C 18,40 22,16 44,10 C 60,6 68,18 62,28 C 56,36 48,34 44,40 L 52,44 C 64,38 80,42 80,56 C 80,72 66,78 64,90 Z",
       tone("#f06a4a"), (4, 3))
    for x0, y0, x1, y1 in ((30, 30, 52, 30), (28, 46, 70, 52), (30, 64, 74, 66), (40, 18, 40, 80), (56, 50, 56, 84)):
        dl(f"M {x0},{y0} L {x1},{y1}", "#a8382a", 1.0, 0.8)
    pp(rr(22, 84, 68, 96, 4), tone("#ffd0b8"), (2, 2))
    for x in (30, 40, 50, 60):
        fl(circ(x, 90, 1.4), "#a8382a")
    gilt("M 24,86 L 66,86", 1.0)
    jewel(40, 24, 3.4, "ruby")


def sandcloth_gloves() -> None:
    """A falconer's long leather gauntlet, thumb out for a perch, a hawk's feather at the cuff."""
    hand(tone("#d8b888"), fingers=False)
    for k, (x, top) in enumerate(((32, 30), (42, 26), (52, 28), (61, 34))):
        pp(f"M {x - 5},50 L {x - 5},{top + 5} C {x - 5},{top} {x + 5},{top} {x + 5},{top + 5} L {x + 5},50 Z",
           tone("#d8b888"), (1, 1), line=1.8)
    flared_cuff(tone("#a8885a"), 26, 10)
    for y in (84, 92):
        dl(f"M {26 - (y - 76) * .3:.1f},{y} L {66 + (y - 76) * .3:.1f},{y}", "#8a6a40", 1.0)
    pp("M 64,82 C 74,70 86,66 92,62 C 88,74 78,84 68,90 Z", tone("#c8a070"), (1, 1), line=1.4)
    dl("M 66,86 L 90,64", "#6a4a2a", 1.0)
    fl("M 88,64 L 92,62 L 90,68 Z", "#3a3020")
    dl("M 26,56 L 66,56", "#c84a3a", 2.4)


def spineguard_bracers() -> None:
    """A forearm bracer made from a cactus pad, spines out and a pink flower on top."""
    pp("M 26,14 C 20,40 20,64 26,88 L 70,88 C 76,64 76,40 70,14 Z", tone("#7ac860"), (4, 3))
    for y in (30, 50, 70):
        pp(rr(22, y - 3, 74, y + 3, 1.5), LEATHER, (1, 1), line=1.2, hi=0.3)
    for x, y in ((34, 22), (52, 24), (64, 38), (34, 42), (52, 60), (40, 78), (62, 78), (30, 60)):
        for da in (-40, 0, 40):
            a = math.radians(-90 + da)
            dl(f"M {x},{y} L {x + math.cos(a) * 6:.1f},{y + math.sin(a) * 6:.1f}", "#fff8e0", 1.0)
        fl(circ(x, y, 1.2), "#2f7a40")
    for j in range(5):
        a = math.radians(j * 72 - 90)
        pp(ellipse(70 + math.cos(a) * 5, 12 + math.sin(a) * 5, 5, 3, math.degrees(a)), PINK, (1, 1), line=1.0, hi=0.3)
    dot(70, 12, 2, "#ffd060", 0.8)
    for y in (30, 50, 70):
        stud(48, y, 2.2)
    jewel(70, 12, 2.2, "sun", False)


def woolly_mittens() -> None:
    """Fat red mittens on a string so you never lose one."""
    dl("M 30,20 C 30,0 66,0 66,20", INK, 3.4)
    dl("M 30,20 C 30,0 66,0 66,20", "#ffffff", 1.6)
    for x, flip in ((30, 1), (66, -1)):
        d = (f"M {x - 14},34 C {x - 16},20 {x + 12},18 {x + 14},34 L {x + 14},64 C {x + 14},76 {x - 14},76 {x - 14},64 Z")
        pp(d, tone("#d84a4a"), (3, 3))
        tx = x + flip * 14
        pp(f"M {tx},44 C {tx + flip * 10},40 {tx + flip * 12},52 {tx + flip * 2},58 Z", tone("#d84a4a"), (1, 1), line=1.8)
        pp(rr(x - 15, 64, x + 15, 78, 4), SNOW, (2, 2))
        for k in range(3):
            pp(spikes(x - 6 + k * 6, 44, 1.4, 3.4, 4, 45), SNOW, (1, 1), line=0.8, hi=0)
        dl(f"M {x},20 L {x},26", INK, 3)
    for x in (30, 66):
        pp(spikes(x, 54, 2, 6, 6), GOLD, (1, 1), line=1.0)
        jewel(x, 71, 2.2, "ice", False)


def ramhorn_gauntlets() -> None:
    """A steel gauntlet with a curled Icehorn horn across the knuckles."""
    fist(tone("#6a7a90"), tone("#3a4a5a"), 16)
    pp("M 24,46 C 18,30 30,18 44,22 C 56,26 54,40 46,42 C 40,44 36,38 40,34 C 34,32 30,38 34,46 Z",
       tone("#e8dcc8"), (2, 2))
    for k in range(4):
        dl(f"M {28 + k * 6},{40 - k * 4} L {32 + k * 6},{36 - k * 4}", "#a89a80", 1.0)
    gem(50, 66, 4, "#e0f8ff", "#5aa8e0", 8)
    gilt("M 24,46 C 18,30 30,18 44,22", 1.0)
    for x in (32, 42, 54, 64):
        stud(x, 88, 1.8)


def coralback_crushers() -> None:
    """A huge gauntlet grown from Coralback's great claw, coral crusted along the top."""
    claw = ("M 20,92 L 22,60 C 18,40 30,20 52,16 C 70,14 84,24 86,36 L 64,40 L 86,48 C 86,64 74,76 58,78 L 56,92 Z")
    pp(claw, tone("#d8642e"), (4, 3))
    dl("M 64,40 L 52,42", INK, 1.6)
    for x, y in ((40, 30), (56, 24), (72, 30), (48, 60)):
        fl(circ(x, y, 2.2), "#ffd0b8")
    for x, h, c in ((30, 14, "#ec7aa8"), (40, 18, "#4ad0c0"), (50, 12, "#ec7aa8")):
        pp(limb([(x, 22), (x - 2, 22 - h)], 4, 2.4), tone(c), (1, 1), line=1.2)
    pp(rr(18, 84, 60, 96, 3), tone("#6a1e12"), (2, 2))
    pp(rr(18, 80, 60, 84, 1.5), GOLD, (1, 1), line=1.2)
    for x in (26, 38, 50):
        stud(x, 90, 1.8)
    jewel(62, 44, 3.4, "pearl")


# ---------------------------------------------------------------- shoes (side view, toe to the right)

def boot(pl: dict, top: float = 20, toe: float = 82, sole: dict | None = None, s: tuple = (4, 3),
         flare: float = 0, point: float = 0) -> None:
    """A boot from the side: `flare` widens the top, `point` stretches the toe to a point."""
    pp(f"M {30 - flare},{top} L {54 + flare},{top} L 56,56 C 66,58 {toe},{62 - point * .3} {toe + point},{74 - point * .2} "
       f"L {toe},80 L 22,80 L 26,56 Z", pl, s)
    if sole:
        pp(rr(20, 78, toe + 2, 88, 3), sole, (2, 2))


def kelp_boots() -> None:
    """Tall rubber rain-wellies, a strand of sky-kelp still caught round the top."""
    boot(tone("#4f8a5a"), 10, 84, tone("#2f3a34"))
    pp(rr(26, 8, 58, 18, 3), tone("#3f7a4a"), (2, 2))
    dl("M 34,30 L 36,70", "#7ac08a", 3, 0.6)
    dl("M 24,14 C 34,24 44,6 56,16 C 62,22 66,30 62,36", "#2a6a30", 2.4)
    pp(ellipse(62, 38, 5, 2.4, 60), LEAF, (1, 1), line=1.0)


def windstep_boots() -> None:
    """Soft cream boots with little white wings at the heels."""
    for sx, oy in ((0, 0),):
        pp("M 24,58 C 10,48 6,30 14,22 C 18,34 24,40 30,44 Z", SNOW, (2, 2))
        pp("M 24,48 C 4,48 0,36 4,30 C 10,40 18,42 28,42 Z", SNOW, (2, 2))
    boot(tone("#f0e6c8"), 34, 80, tone("#e8a43a"))
    pp(rr(28, 32, 56, 40, 2), tone("#e8a43a"), (1, 1), line=1.6)


def driftwalker_sandals() -> None:
    """Clogs carved from driftwood, worn smooth, with a strap of sail-rope."""
    clog = "M 14,62 C 14,48 30,40 50,40 C 66,40 84,50 86,64 L 86,76 L 14,76 Z"
    pp(clog, PALEWOOD, (4, 3))
    pp("M 14,74 L 86,74 L 84,84 L 18,84 Z", tone("#8a6a44"), (2, 2))
    for y in (52, 62):
        dl(f"M 30,{y} C 46,{y - 4} 64,{y - 2} 80,{y + 4}", "#a8885a", 1.0)
    pp(ellipse(36, 50, 9, 4), tone("#5a3a2a"), (1, 1), line=1.6, hi=0)
    dl("M 44,44 C 48,36 58,36 62,44", INK, 4)
    dl("M 44,44 C 48,36 58,36 62,44", "#e9dcb8", 2)


def glassstep_boots() -> None:
    """A lilac tap shoe with a crystal heel; its taps chime on glass paths."""
    shoe = "M 20,54 C 20,46 34,46 44,50 C 58,54 76,56 84,62 C 88,66 86,72 80,72 L 36,72 L 32,62 L 26,62 L 26,72 L 20,72 Z"
    pp(shoe, tone("#a88ad8"), (4, 3))
    pp(poly([(20, 62), (32, 62), (30, 84), (22, 84)]), GLASS, (2, 2))
    pp(rr(40, 72, 84, 78, 2), tone("#d8d0ec", "#ffffff"), (1, 1), line=1.4)
    dl("M 46,52 C 52,48 56,50 58,56", INK, 1.4)
    for x, y in ((90, 64), (94, 76), (16, 88)):
        spark(x, y, 3.6, "#bff4ff")


def aurora_striders() -> None:
    """Tall green boots that leave bands of aurora light behind them."""
    for k, c in enumerate(("#8ff0c8", "#b090ff", "#6ad8a8")):
        dl(f"M 6,{40 + k * 12} C 12,{36 + k * 12} 16,{44 + k * 12} 22,{40 + k * 12}", c, 3, 0.7)
    boot(tone("#5a3a8a"), 0, 80, tone("#2f8a6a"), flare=6, point=8)
    for k, c in enumerate(("#8ff0c8", "#6ad8a8")):
        dl(f"M 27,{30 + k * 16} C 36,{26 + k * 16} 46,{36 + k * 16} 55,{30 + k * 16}", c, 2.4, 0.85)
    pp(poly([(22, -2), (60, -2), (54, 10), (28, 10)]), tone("#6ad8a8"), (2, 2))
    gem(41, 4, 3, "#e8fff4", "#3a8a7a")


def rootwalker_boots() -> None:
    """A terracotta flower pot to stand in, roots gripping below and a sprout on top."""
    for x0 in (30, 44, 58):
        dl(f"M {x0},82 C {x0 - 4},88 {x0 + 4},92 {x0 - 2},98", "#6a4a2c", 2.4)
    pp("M 22,34 L 74,34 L 66,84 L 30,84 Z", TERRACOTTA, (4, 3))
    pp(rr(18, 26, 78, 38, 3), tone("#e08a5a"), (2, 2))
    pp(ellipse(48, 28, 26, 4), tone("#5a3a2a"), (1, 1), line=1.4, hi=0)
    stick([(48, 28), (50, 8)], 3, LEAF, s=(1, 1), line=1.4)
    pp(ellipse(42, 10, 8, 3.6, -30), LEAF, (1, 1), line=1.2)
    pp(ellipse(58, 6, 8, 3.6, 30), LEAF, (1, 1), line=1.2)
    dl("M 34,52 C 44,56 54,56 62,52", "#a04a2a", 1.0)


def fernstep_boots() -> None:
    """A fuzzy moss-green slipper with fern fronds sprouting at the heel."""
    for k, a in enumerate((-60, -40, -20)):
        x1 = 20 + math.cos(math.radians(a - 90)) * 30
        y1 = 52 + math.sin(math.radians(a - 90)) * 30
        dl(f"M 24,54 L {x1:.1f},{y1:.1f}", "#2a6a34", 1.6)
        for j in range(1, 5):
            t = j / 5
            px, py = 24 + (x1 - 24) * t, 54 + (y1 - 54) * t
            pp(ellipse(px - 3, py, 3.6, 1.6, a), LEAF, (1, 1), line=0.8, hi=0)
    pp("M 14,66 C 14,48 34,44 52,46 C 72,48 88,56 88,70 C 88,78 80,80 70,80 L 22,80 C 16,80 14,74 14,66 Z",
       tone("#4a9a44"), (4, 3))
    for x, y in ((30, 56), (46, 54), (62, 58), (76, 64), (40, 68), (58, 70)):
        dl(ellipse(x, y, 2.4, 1.6), "#2a6a34", 1.0)
    pp(rr(12, 78, 90, 86, 3), tone("#5a3e28"), (1, 1), line=1.6)
    gilt("M 14,82 L 88,82", 1.0)
    for x, y in ((12, 34), (22, 26), (30, 30)):
        jewel(x, y, 1.8, "ice", False)


def sandstride_sandals() -> None:
    """A beach flip-flop: a sole you never sink with, a Y-strap with a flower."""
    pp("M 22,30 C 14,50 14,76 30,88 C 44,96 62,92 70,80 C 80,62 82,40 76,24 C 70,10 40,8 22,30 Z", tone("#d8b080"), (4, 3))
    pp("M 26,34 C 20,52 22,74 32,84 C 44,90 60,86 66,76 C 74,60 76,42 72,28 C 66,18 42,16 26,34 Z", tone("#f0d0a0"), (1, 1), line=1.2, hi=0.2)
    for sx in (-1, 1):
        dl(f"M 50,28 C {50 + sx * 10},44 {50 + sx * 20},56 {50 + sx * 24},62", INK, 6)
        dl(f"M 50,28 C {50 + sx * 10},44 {50 + sx * 20},56 {50 + sx * 24},62", "#4ad0c0", 3.2)
    for j in range(5):
        a = math.radians(j * 72 - 90)
        pp(ellipse(50 + math.cos(a) * 4, 28 + math.sin(a) * 4, 4, 2.6, math.degrees(a)), PINK, (1, 1), line=0.8, hi=0)
    dot(50, 28, 1.8, "#ffd060", 0.8)


def surfskimmer_boots() -> None:
    """A long swim flipper with ribs, a heel strap and a surf-blue sheen."""
    fin = "M 20,44 C 30,40 44,40 52,44 L 88,52 C 94,58 94,74 88,80 L 52,76 C 40,78 26,74 20,66 Z"
    pp(fin, tone("#4ab8c8", "#c8f8ff"), (4, 3))
    for y in (54, 62, 70):
        dl(f"M 50,{y} L 88,{y + (y - 62) * .6:.1f}", "#1a7088", 1.4)
    pp("M 18,42 C 18,34 46,34 46,44 L 44,70 L 20,68 Z", tone("#2a3a4a"), (3, 3))
    dl("M 18,50 C 10,48 10,62 18,62", INK, 4)
    dl("M 18,50 C 10,48 10,62 18,62", "#4ab8c8", 2)
    for y in (54, 62, 70):
        gilt(f"M 56,{y} L 84,{y + (y - 62) * .5:.1f}", 1.0)
    jewel(32, 50, 2.8, "pearl", False)


def dunewalker_boots() -> None:
    """A soft desert boot with a pointed toe that curls back on itself, and a tassel."""
    shoe = ("M 26,18 L 50,18 L 52,52 C 62,54 72,54 80,48 C 88,42 92,34 86,30 C 82,28 80,34 84,36 "
            "C 88,44 82,58 74,66 L 74,80 L 22,80 L 26,52 Z")
    pp(shoe, tone("#c8a070"), (4, 3))
    pp(rr(22, 16, 54, 26, 3), tone("#c84a3a"), (2, 2))
    for x in (30, 38, 46):
        pp(poly([(x - 3, 30), (x, 36), (x + 3, 30)]), tone("#e8b040"), (1, 1), line=1.0, hi=0)
    pp(rr(20, 78, 76, 86, 3), tone("#4a3020"), (1, 1), line=1.6)
    dl("M 86,30 L 88,22", INK, 1.6)
    pp(circ(88, 20, 3), RED, (1, 1), line=1.2)


def heatwave_striders() -> None:
    """Roller skates in flame orange, heat shimmering off the wheels."""
    for y in (66, 74, 82):
        dl(f"M 4,{y} C 8,{y - 3} 12,{y + 3} 16,{y}", "#ffd890", 1.6, 0.8)
    boot(tone("#f08a3a", "#ffd0a0"), 14, 82)
    pp(rr(24, 12, 58, 22, 3), tone("#fff0c0"), (2, 2))
    for y in (32, 42):
        dl(f"M 32,{y} L 52,{y + 2}", "#ffffff", 2.2)
    pp(rr(20, 78, 86, 84, 2), tone("#3a2a1a"), (1, 1), line=1.6)
    for x in (30, 50, 74):
        pp(circ(x, 90, 7), tone("#fff0c0"), (2, 2))
        dot(x, 90, 2.2, "#a8481a")
    pp(ellipse(88, 78, 5, 4), tone("#d84a3a"), (1, 1), line=1.4)
    pp("M 34,62 C 36,52 42,54 40,46 C 48,52 52,60 46,66 Z", tone("#ffd45e"), (1, 1), line=1.2)
    for x in (30, 50, 74):
        jewel(x, 90, 2.2, "ruby", False)


def snowshoe_boots() -> None:
    """A fur boot strapped onto a wide woven snowshoe frame."""
    shoe = "M 8,80 C 4,72 16,66 48,66 C 76,66 94,70 92,78 C 90,88 74,92 48,92 C 22,92 10,88 8,80 Z"
    pp(shoe, tone("#8a6a4a"), (3, 3))
    pp("M 16,79 C 14,74 24,71 48,71 C 72,71 86,74 84,79 C 82,85 70,87 48,87 C 26,87 18,85 16,79 Z", tone("#e8e0d0"), (1, 1), line=1.2, hi=0)
    for x in range(20, 84, 8):
        dl(f"M {x},72 L {x + 6},86", "#8a6a4a", 1.0)
        dl(f"M {x + 6},72 L {x},86", "#8a6a4a", 1.0)
    pp("M 32,22 L 56,22 L 58,52 C 66,54 72,60 72,68 L 72,74 L 26,74 L 28,52 Z", tone("#5a4028"), (4, 3))
    pp(rr(26, 18, 60, 28, 5), SNOW, (2, 2))
    pp(rr(24, 60, 74, 66, 2), LEATHER, (1, 1), line=1.2)
    for x, y in ((30, 68), (66, 68), (10, 79), (90, 77)):
        stud(x, y, 1.8)
    pp(rr(44, 59, 54, 67, 1.5), GOLD, (1, 1), line=1.2)
    jewel(43, 23, 2.6, "ice", False)


def glidewind_skates() -> None:
    """A pale ice skate: laced boot, a long curled blade that never dulls."""
    boot(tone("#f4f8ff", "#ffffff"), 12, 82)
    for k in range(5):
        y = 24 + k * 7
        dl(f"M 34,{y} L 50,{y + 3}", "#5a90c8", 1.4)
        dl(f"M 50,{y} L 34,{y + 3}", "#5a90c8", 1.4)
    pp(rr(22, 78, 80, 84, 2), tone("#a8b8d8"), (1, 1), line=1.4)
    for x in (30, 70):
        stick([(x, 84), (x, 90)], 4, STEEL, s=(1, 1), line=1.4)
    blade = "M 14,90 L 86,90 C 94,90 96,82 90,80 L 92,86 C 90,88 88,88 86,88 L 14,88 Z"
    pp("M 12,88 L 86,88 C 94,88 98,80 92,76 C 96,84 92,94 86,94 L 12,94 Z", tone("#d8f4ff", "#ffffff"), (2, 2))
    spark(20, 70, 4, "#bff4ff")
    gilt("M 86,88 C 94,88 98,80 92,76", 1.4)
    for x in (30, 70):
        stud(x, 87)
    jewel(54, 70, 2.6, "ice", False)


def sovereign_sunstriders() -> None:
    """Lapis-and-gold boots from the Dune Sovereign's shell, a sun disc at the ankle."""
    boot(LAPIS, 12, 80, GOLD, flare=8, point=12)
    pp(poly([(48, 10), (66, -4), (60, 12)]), GOLD, (1, 1), line=1.4)
    for y in (36, 50, 64):
        dl(f"M 26,{y} C 40,{y + 4} 56,{y + 4} 82,{y + 10}" if y > 50 else f"M 28,{y} L 54,{y + 2}", "#e8c46a", 1.6)
    pp(rr(26, 10, 58, 20, 3), GOLD, (2, 2))
    glow(40, 40, 16, "#ffd24a", 0.7)
    pp(spikes(40, 40, 6, 11, 10), GOLD, (1, 1), line=1.2)
    gem(40, 40, 5, "#fff8d0", "#e89a20")
    pp("M 30,24 C 18,20 6,26 2,36 C 12,34 18,36 22,40 C 14,42 10,48 8,54 C 18,50 26,48 30,44 Z", GOLD, (2, 2))
    for x in (32, 44):
        jewel(x, 15, 2, "teal", False)



# ---------------------------------------------------------------- the list, rendering, sheets

ICONS = {name: fn for name, fn in list(globals().items())
         if callable(fn) and getattr(fn, "__module__", None) == __name__ and name in {g[0] for g in build_gear.GEAR}}


PAD = 40                    # drawings may spill past the 96 box; each icon is then fitted
FIT = 82                    # the solid part of every icon is scaled to fit this many px


def tier_of(item: str) -> int:
    row = next((r for r in build_gear.GEAR if r[0] == item), None)
    return grandeur(row[4], row[3]) if row else 0


def svg_of(fn, effects: bool = True) -> str:
    """An icon's SVG. `effects` adds the aura, rays and sparkles of grand pieces (left out when worn)."""
    global ANG, TIER
    ANG = 0.0
    row = next((r for r in build_gear.GEAR if r[0] == fn.__name__), None)
    TIER = grandeur(row[4], row[3]) if row else 0
    rarity = row[3] if row else 0

    def draw(_q: dict) -> None:
        put(f'<g transform="translate({PAD} {PAD})">')
        if effects:
            backdrop(TIER, rarity)
        fn()
        if effects:
            sparkles(TIER, rarity)
        put("</g>")
    return B.svg_of(draw, (SIZE + 2 * PAD, SIZE + 2 * PAD), {})


def fitted(img: Image.Image, scale: int) -> Image.Image:
    """Crops to the solid drawing (glows don't count), scales it to fit FIT px and centres it."""
    solid = img.getchannel("A").point(lambda a: 255 if a > 240 else 0)
    x0, y0, x1, y1 = solid.getbbox()
    f = FIT * scale / max(x1 - x0, y1 - y0)
    big = img.resize((round(img.width * f), round(img.height * f)), Image.LANCZOS)
    cx, cy = (x0 + x1) / 2 * f, (y0 + y1) / 2 * f
    half = SIZE * scale / 2
    out = big.crop((round(cx - half), round(cy - half), round(cx - half) + SIZE * scale, round(cy - half) + SIZE * scale))
    # fade the last few px so a glow never ends in a hard square edge
    n, edge = SIZE * scale, 5 * scale
    ramp = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / edge, 0, 1)
    alpha = np.asarray(out.getchannel("A"), dtype=np.float32) * np.outer(ramp, ramp)
    out.putalpha(Image.fromarray(alpha.astype(np.uint8)))
    return out


def render_icons(names: list, scale: int) -> list:
    side = SIZE + 2 * PAD
    return [fitted(img, scale) for img in B.render([(svg_of(ICONS[n]), (side, side)) for n in names], scale)]


def write_icons(names: list) -> None:
    for n, img in zip(names, render_icons(names, SS)):
        img.resize((SIZE, SIZE), Image.LANCZOS).save(ROOT / "assets" / "items" / f"{n}.png", optimize=True)
        print("wrote", f"assets/items/{n}.png")


def preview(names: list, out: str) -> None:
    """A quick grid of icons at 2x for checking the drawing."""
    imgs = render_icons(names, 2)
    cols = 8
    sheet = Image.new("RGBA", (cols * 200, ((len(imgs) + cols - 1) // cols) * 200), (40, 44, 60, 255))
    for k, img in enumerate(imgs):
        sheet.alpha_composite(img, ((k % cols) * 200 + 4, (k // cols) * 200 + 4))
    sheet.save(out)


def gear_type(entry: tuple) -> str:
    """The contact sheet a piece goes on."""
    slot, jobs = entry[2], entry[5]
    if slot == build_gear.WEAPON:
        if jobs == build_gear.DAGGERS:
            return "daggers"
        if jobs == build_gear.BLADES:
            return "greatswords"
        if jobs == build_gear.SWORDS:
            return "swords"
        return {"ink": "pens_and_brushes", "wind": "bows"}[jobs[0]]
    return {build_gear.HAT: "hats", build_gear.COAT: "coats", build_gear.GLOVES: "gloves", build_gear.SHOES: "shoes"}[slot]


SHEET_TITLES = {"swords": "Swords (Wanderer, Warrior)", "greatswords": "Greatswords (Warrior)",
                "daggers": "Paired daggers (Thief)", "bows": "Bows (Archer)", "pens_and_brushes": "Pens and brushes (Mage)",
                "hats": "Hats", "coats": "Coats and armour", "gloves": "Gloves", "shoes": "Shoes"}
RARITY = ["Common", "Uncommon", "Rare", "Epic", "Legendary"]
RARITY_COLOURS = ["#c8ccd8", "#7ad87a", "#6ab0ff", "#c08aff", "#ffc04a"]


def sheets() -> None:
    """docs/equips/<type>.png: every piece of one type with its name, level and rarity."""
    DOCS.mkdir(parents=True, exist_ok=True)
    groups: dict = {}
    for entry in build_gear.GEAR:
        groups.setdefault(gear_type(entry), []).append(entry)
    tmp = tempfile.mkdtemp()
    names = [e[0] for e in build_gear.GEAR]
    for n, img in zip(names, render_icons(names, SS)):
        img.save(os.path.join(tmp, f"{n}.png"))
    jobs = []
    for kind, entries in groups.items():
        entries.sort(key=lambda e: (e[4], e[3]))
        cards = "".join(
            f'<div class="card"><img src="{n}.png"><div class="name">{html.escape(name)}</div>'
            f'<div class="info">Lv {level} - <span style="color:{RARITY_COLOURS[rar]}">{RARITY[rar]}</span></div></div>'
            for n, name, _slot, rar, level, *_ in entries)
        page = f"""<html><head><style>
body {{ margin:0; background:#1a1d2b; font-family:'DejaVu Sans',sans-serif; }}
#c {{ display:inline-block; padding:22px 26px 26px; background:linear-gradient(#262a3e,#1a1d2b); }}
h1 {{ color:#f4ecd8; font-size:26px; margin:0 0 4px 6px; }}
p {{ color:#9aa0b8; font-size:14px; margin:0 0 16px 6px; }}
.grid {{ display:grid; grid-template-columns:repeat(6,170px); gap:12px; }}
.card {{ background:#2e3350; border:2px solid #444a6a; border-radius:12px; padding:10px 6px 10px; text-align:center; }}
.card img {{ width:128px; height:128px; }}
.name {{ color:#fff; font-size:14px; font-weight:bold; margin-top:4px; }}
.info {{ color:#aab0c8; font-size:12px; margin-top:3px; }}
</style></head><body><div id="c"><h1>Driftlight - {SHEET_TITLES[kind]}</h1>
<p>{len(entries)} pieces, by level. Every icon is drawn as vector art by tools/art/draw_gear.py.</p>
<div class="grid">{cards}</div></div></body></html>"""
        path = os.path.join(tmp, f"{kind}.html")
        with open(path, "w") as f:
            f.write(page)
        jobs.append((path, str(DOCS / f"{kind}.png")))
    js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage({{ viewport: {{ width: 1300, height: 900 }}, deviceScaleFactor: 2 }});
  for (const [html, out] of {json.dumps(jobs)}) {{
    await p.goto('file://' + html);
    await (await p.$('#c')).screenshot({{ path: out }});
  }}
  await b.close();
}})();
"""
    subprocess.run(["node", "-e", js], check=True)
    for _, out in jobs:
        print("wrote", Path(out).relative_to(ROOT))


def pro_sheet() -> None:
    """docs/pro_gear/icons.png: for each type, its three starter pieces next to its three top pieces."""
    out_dir = ROOT / "docs" / "pro_gear"
    out_dir.mkdir(parents=True, exist_ok=True)
    groups: dict = {}
    for entry in build_gear.GEAR:
        groups.setdefault(gear_type(entry), []).append(entry)
    order = ["swords", "greatswords", "daggers", "bows", "pens_and_brushes", "hats", "coats", "gloves", "shoes"]
    picks = {}
    for kind in order:
        entries = sorted(groups[kind], key=lambda e: (e[4] + 8 * e[3], e[4]))
        picks[kind] = (entries[:3], entries[-3:])
    names = sorted({e[0] for low, high in picks.values() for e in low + high})
    tmp = tempfile.mkdtemp()
    for n, img in zip(names, render_icons(names, SS)):
        img.save(os.path.join(tmp, f"{n}.png"))

    def card(e: tuple) -> str:
        n, name, _slot, rar, level = e[:5]
        return (f'<div class="card t{grandeur(level, rar)}"><img src="{n}.png"><div class="name">{html.escape(name)}</div>'
                f'<div class="info">Lv {level} - <span style="color:{RARITY_COLOURS[rar]}">{RARITY[rar]}</span></div></div>')
    rows = "".join(f'<div class="kind">{SHEET_TITLES[k]}</div><div class="row">{"".join(card(e) for e in picks[k][0])}'
                   f'<div class="arrow">&#10148;</div>{"".join(card(e) for e in picks[k][1])}</div>' for k in order)
    page = f"""<html><head><style>
body {{ margin:0; background:#1a1d2b; font-family:'DejaVu Sans',sans-serif; }}
#c {{ display:inline-block; padding:22px 26px 26px; background:linear-gradient(#262a3e,#1a1d2b); }}
h1 {{ color:#f4ecd8; font-size:26px; margin:0 0 4px 6px; }}
p {{ color:#9aa0b8; font-size:14px; margin:0 0 12px 6px; }}
.kind {{ color:#f4d68a; font-size:15px; font-weight:bold; margin:10px 0 4px 6px; }}
.row {{ display:flex; gap:10px; align-items:center; }}
.card {{ width:132px; background:#2e3350; border:2px solid #444a6a; border-radius:12px; padding:8px 4px; text-align:center; }}
.card.t2 {{ border-color:#8aa8d8; box-shadow:0 0 10px #6a90d080; }}
.card.t3 {{ border-color:#f0c050; box-shadow:0 0 14px #f0c05090; background:#3a3450; }}
.card img {{ width:104px; height:104px; }}
.name {{ color:#fff; font-size:12px; font-weight:bold; margin-top:2px; }}
.info {{ color:#aab0c8; font-size:11px; margin-top:2px; }}
.arrow {{ color:#f4d68a; font-size:34px; padding:0 14px; }}
</style></head><body><div id="c"><h1>Driftlight - starter gear vs top gear</h1>
<p>Left: the three humblest pieces of each type. Right: its three grandest (level 50+ and the rarest), with gold or
silver trim, set jewels, an aura and sparkles.</p>{rows}</div></body></html>"""
    path = os.path.join(tmp, "pro.html")
    with open(path, "w") as f:
        f.write(page)
    out = str(out_dir / "icons.png")
    js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage({{ viewport: {{ width: 1300, height: 900 }}, deviceScaleFactor: 2 }});
  await p.goto('file://{path}');
  await (await p.$('#c')).screenshot({{ path: '{out}' }});
  await b.close();
}})();
"""
    subprocess.run(["node", "-e", js], check=True)
    print("wrote", Path(out).relative_to(ROOT))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "sheets":
        sheets()
    elif args and args[0] == "pro":
        pro_sheet()
    elif args and args[0] == "preview":
        preview([n for n in ICONS if len(args) < 3 or n in args[2:]], args[1])
    else:
        write_icons([n for n in ICONS if not args or n in args])
