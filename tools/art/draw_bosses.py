"""The area bosses, drawn as vector art (SVG) in the same way as the hero classes (draw_hero.py):
bezier shapes with banded cel shading (light from the upper left), a highlight crescent, a cool rim
light and two outline widths, rendered by Chromium and scaled down so the edges stay smooth.

  Anchor Warden    Rope Shoals        an old lighthouse-keeping machine with an anchor for a fist
  Galebrow         Windlight Meadows  a huge cloud-wool ram whose horns curl into windmill sails
  Hollowhart       Deepwood           an ancient stag of living wood with lantern antlers
  Coralback        Sunfall Isles      a giant hermit crab under a coral-crusted spiral shell
  Sunscarab        Sandsea            a lapis-and-gold scarab that carries a burning sun disc
  Rimeback         Frostpeak          a great frost bear with a glacier growing on its back
(The Prism Warden of Glass Reach is drawn in draw_enemies.py.)

Each boss gets a sheet: "walk" (4 frames), "windup" (crouched and glowing: an attack is coming) and
"leap" (rearing up) at 4x world size, plus the things it throws or raises (bolts, spikes, rain,
shockwaves). All face right; the game flips them.

    python3 tools/art/draw_bosses.py                 # every boss and its hazards
    python3 tools/art/draw_bosses.py galebrow ...    # only those named
    python3 tools/art/draw_bosses.py gallery         # docs/bosses/<id>.png and docs/bosses/gallery.png
    then python3 tools/art/make_spriteframes.py
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

from PIL import Image

from paint import SPRITES, write_sheet

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "bosses"
SS = 2                     # sheets are rendered at 2x and scaled down
INK = "#14151d"
LINE = 3.4                 # outer outline (frame px; a frame is 4x world size)
FINE = 1.8                 # inner detail lines
RIM = "#9cc3da"            # cool rim light on the right


def pal(deep: str, shadow: str, base: str, light: str) -> dict:
    return dict(deep=deep, shadow=shadow, base=base, light=light)


# ---------------------------------------------------------------- the SVG builder

class Svg:
    def __init__(self, w: int, h: int):
        self.w, self.h, self.defs, self.items, self.n = w, h, [], [], 0

    def uid(self, prefix: str) -> str:
        self.n += 1
        return f"{prefix}{self.n}"

    def text(self) -> str:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}"><defs>{"".join(self.defs)}</defs>{"".join(self.items)}</svg>')


S = Svg(1, 1)


def put(s: str) -> None:
    S.items.append(s)


@contextmanager
def xf(transform: str):
    """Everything drawn inside is moved by an SVG transform (a rig joint)."""
    put(f'<g transform="{transform}">')
    yield
    put("</g>")


def rot(deg: float, c: tuple) -> str:
    return f"rotate({deg:.2f} {c[0]:.1f} {c[1]:.1f})"


def part(d: str, p: dict, shift: tuple = (14, 11), line: float = LINE, rim: str | None = RIM,
         hi: float = 0.55, extra: str = "") -> None:
    """A filled shape with banded cel shading: rim colour, then deep, shadow and base copies of the
    same path shifted towards the light, clipped to the shape; a light crescent on the lit edge; an
    outline on top."""
    cid, mid = S.uid("c"), S.uid("m")
    S.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
    sx, sy = shift
    layers = [f'<path d="{d}" fill="{rim or p["deep"]}"/>',
              f'<path d="{d}" fill="{p["deep"]}" transform="translate(-2.4,-1)"/>',
              f'<path d="{d}" fill="{p["shadow"]}" transform="translate({-sx * .45:.2f},{-sy * .45:.2f})"/>',
              f'<path d="{d}" fill="{p["base"]}" transform="translate({-sx:.2f},{-sy:.2f})"/>']
    if hi > 0:
        S.defs.append(f'<mask id="{mid}"><path d="{d}" fill="#fff"/>'
                      f'<path d="{d}" fill="#000" transform="translate({sx * hi:.2f},{sy * hi:.2f})"/></mask>')
        layers.append(f'<path d="{d}" fill="{p["light"]}" mask="url(#{mid})" opacity=".9"/>')
    put(f'<g clip-path="url(#{cid})">{"".join(layers)}{extra}</g>')
    outline(d, line)


def outline(d: str, line: float = LINE) -> None:
    put(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{line}" stroke-linejoin="round" stroke-linecap="round"/>')


def detail(d: str, color: str = INK, width: float = FINE, fill: str = "none", opacity: float = 1.0) -> None:
    put(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" '
        f'stroke-linecap="round" opacity="{opacity}"/>')


def flat(d: str, color: str, opacity: float = 1.0) -> None:
    put(f'<path d="{d}" fill="{color}" opacity="{opacity}"/>')


def glow(cx: float, cy: float, r: float, color: str, strength: float = 0.7) -> None:
    gid = S.uid("g")
    S.defs.append(f'<radialGradient id="{gid}"><stop offset="0" stop-color="{color}" stop-opacity="{strength}"/>'
                  f'<stop offset=".45" stop-color="{color}" stop-opacity="{strength * .35:.3f}"/>'
                  f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
    put(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{gid})"/>')


def gem(cx: float, cy: float, rx: float, ry: float, core: str, edge: str, line: float = 2.2, glow_r: float = 0) -> None:
    """A glowing round eye, lamp or jewel."""
    if glow_r:
        glow(cx, cy, glow_r, edge, 0.85)
    gid = S.uid("r")
    S.defs.append(f'<radialGradient id="{gid}" cx=".4" cy=".38" r=".7"><stop offset="0" stop-color="#ffffff"/>'
                  f'<stop offset=".35" stop-color="{core}"/><stop offset="1" stop-color="{edge}"/></radialGradient>')
    d = ellipse(cx, cy, rx, ry)
    put(f'<path d="{d}" fill="url(#{gid})"/>')
    outline(d, line)


# ---------------------------------------------------------------- shapes

def fmt(pts) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def blob(pts: list, tension: float = 1.0) -> str:
    """A smooth closed shape through the points (Catmull-Rom turned into cubic beziers)."""
    n = len(pts)
    d = f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6 * tension, p1[1] + (p2[1] - p0[1]) / 6 * tension)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6 * tension, p2[1] - (p3[1] - p1[1]) / 6 * tension)
        d += f" C {c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + " Z"


def curve(pts: list) -> str:
    """A smooth open line through the points."""
    d = f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2 = pts[max(i - 1, 0)], pts[i], pts[i + 1]
        p3 = pts[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C {c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def poly(pts: list) -> str:
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def ellipse(cx: float, cy: float, rx: float, ry: float, ang: float = 0.0) -> str:
    pts = []
    a = math.radians(ang)
    for k in range(8):
        t = k / 8 * 2 * math.pi
        x, y = math.cos(t) * rx, math.sin(t) * ry
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return blob(pts, 1.1)


def limb(pts: list, w0: float, w1: float, cap: float = 1.0) -> str:
    """A tapered limb along a polyline, from width w0 to w1, with rounded ends."""
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    a0 = math.atan2(pts[1][1] - y0, pts[1][0] - x0)
    a1 = math.atan2(y1 - pts[-2][1], x1 - pts[-2][0])
    end = (x1 + math.cos(a1) * w1 * 0.5 * cap, y1 + math.sin(a1) * w1 * 0.5 * cap)
    start = (x0 - math.cos(a0) * w0 * 0.5 * cap, y0 - math.sin(a0) * w0 * 0.5 * cap)
    return blob(left + [end] + right[::-1] + [start], 0.9)


def spikes(cx: float, cy: float, r_in: float, r_out: float, n: int, start: float = -90.0) -> str:
    pts = []
    for k in range(n * 2):
        a = math.radians(start + k * 180 / n)
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return poly(pts)


def walk_q(phase: int, frames: int = 4) -> dict:
    """The rig numbers for a walk frame: s swings legs (-1..1), bob lifts the body."""
    t = phase / frames * 2 * math.pi
    return dict(s=math.sin(t), c=math.cos(t), bob=abs(math.sin(t)) * 4, blink=phase == frames - 1)


def poses() -> list:
    """(name, q) for the six frames of a sheet: walk x4, windup, leap."""
    out = [("walk", dict(walk_q(i), pose="walk")) for i in range(4)]
    out.append(("windup", dict(s=0.0, c=1.0, bob=0.0, blink=False, pose="windup")))
    out.append(("leap", dict(s=0.0, c=1.0, bob=0.0, blink=False, pose="leap")))
    return out


# ---------------------------------------------------------------- 1. Anchor Warden (Rope Shoals)
BRASS = pal("#6e4a1c", "#9a6a2a", "#c9933f", "#f2cf7c")
PATINA = pal("#1f4a4a", "#2f6b66", "#4a9488", "#8fd2c0")
IRON = pal("#1d2128", "#2c323c", "#454d5a", "#76808f")
ROPE = pal("#5a3a1e", "#7d5630", "#a87d4a", "#dcb47a")
SAILCLOTH = pal("#6e2a2a", "#923a36", "#b85a4c", "#e6907a")
AMBER = "#ffb444"


def anchor_warden(q: dict) -> None:
    """An old lighthouse-keeping machine left to guard the dark Anchor Lighthouse: a riveted brass
    diving-bell body patched with green copper, a lantern cupola for a head with one round porthole
    eye, a winch of rope on its back arm and a heavy iron anchor for a front fist. Scraps of red kite
    cloth hang from its back like a torn cape."""
    s, bob = q["s"], q["bob"]
    wind, leap = q["pose"] == "windup", q["pose"] == "leap"
    g = 290.0
    lift = -14 if leap else (10 if wind else 0)
    by = lift - bob                       # body offset
    # back leg and front leg (stubby iron pillars with round feet)
    for k, (x, shade) in enumerate(((118, IRON), (156, IRON))):
        step = (s if k else -s) * 9
        lean = 10 if leap else 0
        top = (x, 222 + by)
        foot = (x + step + (lean if k else -lean), g - 8 - (12 if leap else 0))
        part(limb([top, ((top[0] + foot[0]) / 2, (top[1] + foot[1]) / 2), foot], 30, 26), IRON if k else
             pal("#14171c", "#1d2128", "#2c323c", "#4a5260"), shift=(8, 6))
        part(blob([(foot[0] - 24, foot[1] + 8), (foot[0] - 18, foot[1] - 10), (foot[0] + 16, foot[1] - 12),
                   (foot[0] + 28, foot[1] + 2), (foot[0] + 24, foot[1] + 9)]), IRON, shift=(8, 6))
    # torn kite-cloth cape behind
    flap = s * 6
    part(blob([(88, 120 + by), (60, 170 + by + flap), (52, 232 + by), (70, 222 + by), (78, 250 + by + flap),
               (98, 228 + by), (112, 150 + by)], 0.8), SAILCLOTH, shift=(10, 8))
    detail(curve([(70, 170 + by), (66, 214 + by)]), "#5c1e1e", 1.6, opacity=0.7)
    # back arm: a winch drum with rope
    arm_b = -24 if leap else (18 if wind else -s * 10)
    with xf(rot(arm_b, (96, 140 + by))):
        part(limb([(96, 140 + by), (80, 176 + by), (78, 204 + by)], 26, 22), BRASS, shift=(8, 6))
        part(ellipse(76, 214 + by, 20, 20), IRON, shift=(8, 6))
        part(ellipse(76, 214 + by, 13, 13), ROPE, shift=(5, 4))
        for r in (6, 10):
            detail(ellipse(76, 214 + by, r, r), "#5a3a1e", 1.4)
        detail(curve([(66, 226 + by), (60, 246 + by), (70, 262 + by)]), "#5a3a1e", 5)
        detail(curve([(66, 226 + by), (60, 246 + by), (70, 262 + by)]), "#c89a5e", 2.4)
    # the bell body
    body = blob([(92, 96 + by), (122, 78 + by), (170, 80 + by), (198, 104 + by), (206, 160 + by),
                 (198, 214 + by), (166, 232 + by), (110, 232 + by), (86, 210 + by), (80, 150 + by)])
    part(body, BRASS, shift=(18, 14))
    # copper patina patches and rivet bands
    flat(blob([(96, 180 + by), (116, 170 + by), (128, 196 + by), (110, 222 + by), (92, 206 + by)]), PATINA["base"], 0.85)
    flat(blob([(160, 96 + by), (184, 102 + by), (190, 126 + by), (168, 122 + by)]), PATINA["shadow"], 0.8)
    for y0, bend in ((150, 10), (196, 8)):
        detail(curve([(84, y0 + by), (144, y0 + bend + by), (204, y0 + by)]), INK, 2.4)
        for k in range(7):
            x = 92 + k * 17
            yy = y0 + by + bend * math.sin(math.pi * (x - 84) / 120) + 1
            put(f'<circle cx="{x}" cy="{yy:.1f}" r="2.6" fill="{BRASS["light"]}" stroke="{INK}" stroke-width="1.2"/>')
    # rope coiled round the waist
    for k in range(3):
        y = 206 + k * 7 + by
        part(limb([(86, y), (140, y + 6), (204, y - 2)], 7, 7), ROPE, shift=(3, 3), line=2.0, hi=0.4)
    # the lantern cupola head with its porthole eye
    hb = by - (6 if leap else 0)
    part(blob([(122, 82 + hb), (124, 46 + hb), (146, 34 + hb), (172, 42 + hb), (178, 84 + hb)], 0.9), IRON, shift=(10, 8))
    lamp_on = wind or leap
    glow(150, 58 + hb, 50 if lamp_on else 26, AMBER, 0.75 if lamp_on else 0.25)
    for x in (134, 150, 166):
        flat(poly([(x - 5, 46 + hb), (x + 5, 46 + hb), (x + 5, 74 + hb), (x - 5, 74 + hb)]),
             "#ffe7a0" if lamp_on else "#4a3a2a")
        outline(poly([(x - 5, 46 + hb), (x + 5, 46 + hb), (x + 5, 74 + hb), (x - 5, 74 + hb)]), 1.4)
    part(blob([(116, 40 + hb), (148, 18 + hb), (182, 38 + hb), (150, 34 + hb)], 0.8), PATINA, shift=(6, 5))
    put(f'<circle cx="148" cy="14" r="5" fill="{BRASS["base"]}" stroke="{INK}" stroke-width="2" transform="translate(0,{hb:.1f})"/>')
    # porthole eye on the body's face
    ex, ey = 182, 128 + by
    part(ellipse(ex, ey, 22, 22), BRASS, shift=(6, 5), hi=0.4)
    if q["blink"]:
        part(ellipse(ex, ey, 15, 15), IRON, shift=(4, 3))
        detail(curve([(ex - 12, ey), (ex + 12, ey)]), AMBER, 3)
    else:
        gem(ex + 2, ey, 15, 15, "#ffd27a" if not wind else "#ff8a5a", "#c25a1a" if not wind else "#b0201a",
            glow_r=34 if wind else 22)
        flat(ellipse(ex + 5, ey + 1, 5, 7), "#3a1a08", 0.9)
    # front arm: a piston arm ending in an iron anchor fist
    arm_f = -110 if leap else (40 if wind else s * 12)
    with xf(rot(arm_f, (186, 168 + by))):
        part(limb([(186, 168 + by), (204, 196 + by), (210, 216 + by)], 28, 22), BRASS, shift=(8, 6))
        detail(curve([(192, 182 + by), (204, 206 + by)]), IRON["deep"], 4)
        ax, ay = 212, 226 + by
        put(f'<g transform="translate({ax},{ay}) scale(1.35) translate({-ax},{-ay:.1f})">')
        part(limb([(ax, ay - 12), (ax, ay + 40)], 12, 12), IRON, shift=(5, 4))
        part(limb([(ax - 18, ay - 4), (ax + 18, ay - 4)], 9, 9), IRON, shift=(4, 3))
        put(f'<circle cx="{ax}" cy="{ay - 20}" r="8" fill="none" stroke="{INK}" stroke-width="7"/>'
            f'<circle cx="{ax}" cy="{ay - 20}" r="8" fill="none" stroke="{IRON["light"]}" stroke-width="3"/>')
        fluke = (f"M {ax - 36},{ay + 22} C {ax - 34},{ay + 44} {ax - 14},{ay + 56} {ax},{ay + 54} "
                 f"C {ax + 14},{ay + 56} {ax + 34},{ay + 44} {ax + 36},{ay + 22} L {ax + 44},{ay + 30} L {ax + 38},{ay + 12} "
                 f"L {ax + 22},{ay + 20} L {ax + 30},{ay + 24} C {ax + 26},{ay + 38} {ax + 14},{ay + 44} {ax},{ay + 44} "
                 f"C {ax - 14},{ay + 44} {ax - 26},{ay + 38} {ax - 30},{ay + 24} L {ax - 22},{ay + 20} L {ax - 38},{ay + 12} "
                 f"L {ax - 44},{ay + 30} Z")
        part(fluke, IRON, shift=(8, 6))
        put("</g>")
    if wind:
        for k in range(3):  # steam puffs from the joints
            put(f'<circle cx="{100 + k * 30}" cy="{88 + by - k * 6}" r="{7 + k * 2}" fill="#ffffff" opacity=".55"/>')


def anchor_rivet(q: dict) -> None:
    """A red-hot rivet it flings: a little hex-headed bolt glowing at the edges."""
    glow(24, 24, 22, "#ff9a4a", 0.7)
    part(poly([(24 + 14 * math.cos(math.radians(a)), 24 + 14 * math.sin(math.radians(a))) for a in range(0, 360, 60)]),
         pal("#5a2410", "#8a3a18", "#d0662a", "#ffc070"), shift=(5, 4), line=2.0)
    put(f'<circle cx="24" cy="24" r="4.5" fill="#ffe0a0" stroke="{INK}" stroke-width="1.4"/>')


def foam_wave(q: dict) -> None:
    """A wave of cloud-sea foam running along the ground, right."""
    for k, (x, h) in enumerate(((150, 66), (118, 52), (88, 40), (58, 28), (30, 18))):
        d = blob([(x - 22, 94), (x - 16, 94 - h * 0.6), (x, 94 - h), (x + 14, 94 - h * 0.7), (x + 24, 94)], 0.9)
        part(d, pal("#5a7fa8", "#86a8cc", "#c4dcf0", "#ffffff"), shift=(6, 5), line=2.2)
        put(f'<circle cx="{x + 8}" cy="{94 - h * 0.8:.1f}" r="3" fill="#ffffff"/>')


# ---------------------------------------------------------------- 2. Galebrow (Windlight Meadows)
WOOL = pal("#8a8478", "#b8b0a0", "#e8e0cc", "#fffaf0")
SLATE = pal("#1e2230", "#2c3244", "#40485e", "#6a7490")
HORN = pal("#6a4a2a", "#8e6a3e", "#b89058", "#e8c88a")
SAIL = pal("#8a6e4a", "#b8996e", "#e8d4ae", "#fff6e0")
HOOF = pal("#1a1a22", "#26262e", "#3a3a46", "#5a5a6a")


def galebrow(q: dict) -> None:
    """Galebrow, the Mill Ram: an old ram as big as a barn, its fleece a heap of cloud-wool with
    meadow flowers and ribbons caught in it, and two great horns that curl round into windmill sails
    that turn with the breeze. A dark, gentle face with stern gold eyes."""
    s, bob, c = q["s"], q["bob"], q["c"]
    wind, leap = q["pose"] == "windup", q["pose"] == "leap"
    g = 294.0
    by = (-18 if leap else (8 if wind else 0)) - bob
    tilt = -10 if leap else (8 if wind else 0)
    # legs: back pair then front pair
    for k, (x, front) in enumerate(((112, False), (142, False), (206, True), (236, True))):
        step = (s if k % 2 else -s) * 10
        if leap:
            step = -14 if not front else 18
        top = (x, 212 + by)
        foot = (x + step, g - 6 - (16 if leap and front else 0))
        p = WOOL if k % 2 else pal("#6e6a60", "#948c7e", "#c4bca8", "#e8e0cc")
        part(limb([top, (x + step * 0.4, 248 + by * 0.5), foot], 26, 17), SLATE, shift=(6, 5))
        part(blob([(foot[0] - 11, foot[1] + 6), (foot[0] - 9, foot[1] - 8), (foot[0] + 9, foot[1] - 8),
                   (foot[0] + 13, foot[1] + 6)]), HOOF, shift=(4, 3), line=2.6)
        part(ellipse(x + step * 0.2, 226 + by, 16, 12), p, shift=(5, 4), line=2.6)  # wool cuff
    # body: overlapping wool puffs
    puffs = [(96, 168, 46, 42), (140, 146, 50, 46), (190, 150, 48, 44), (230, 176, 34, 32), (120, 206, 44, 30),
             (186, 206, 46, 30), (156, 116, 38, 30)]
    for k, (x, y, rx, ry) in enumerate(puffs):
        part(ellipse(x, y + by + (k % 2) * s * 2, rx, ry), WOOL, shift=(14, 11), hi=0.6)
    # a ribbon and flowers caught in the wool
    detail(curve([(112, 130 + by), (130, 150 + by), (124, 176 + by), (138, 196 + by)]), "#c23a5a", 5)
    detail(curve([(112, 130 + by), (130, 150 + by), (124, 176 + by), (138, 196 + by)]), "#f07890", 2)
    for x, y, col in ((168, 124, "#ffd24a"), (98, 186, "#ff8aa8"), (206, 192, "#b8a0ff"), (150, 170, "#ffffff")):
        put(f'<path d="{spikes(x, y + by, 3, 7, 5)}" fill="{col}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="{x}" cy="{y + by:.1f}" r="2.4" fill="#ffb02a"/>')
    # head: dark slate face with a wool cap, horns that curl into sails
    hx, hy = 246, 132 + by
    with xf(rot(tilt, (226, 150 + by)) + f" translate({hx},{hy:.1f}) scale(1.18) translate({-hx},{-hy:.1f})"):
        # back horn and its sail (behind the head)
        sail_turn = (q.get("s", 0) * 20 + (40 if wind else 0))
        for side, (cx, cy, sc) in enumerate(((214, 96 + by, 0.8), (250, 92 + by, 1.0))):
            if side == 1:
                face = blob([(hx - 20, hy - 22), (hx + 10, hy - 26), (hx + 34, hy - 4), (hx + 44, hy + 30),
                             (hx + 34, hy + 46), (hx + 12, hy + 44), (hx - 14, hy + 20)], 0.9)
                part(face, SLATE, shift=(10, 8))
                flat(ellipse(hx + 36, hy + 34, 7, 5, 20), "#14141c", 0.9)  # nostril
                detail(curve([(hx + 22, hy + 44), (hx + 32, hy + 40)]), "#0e0e14", 2)
                if q["blink"]:
                    detail(curve([(hx + 6, hy + 4), (hx + 20, hy + 4)]), "#ffd35a", 3)
                else:
                    gem(hx + 13, hy + 4, 7, 6, "#ffe08a", "#c8841a", 1.8, glow_r=18 if wind else 0)
                    flat(ellipse(hx + 14, hy + 4, 5, 1.8), "#1a1206")
                detail(curve([(hx + 2, hy - 6), (hx + 24, hy - 2)]), "#0e0e14", 3.2)  # stern brow
                for k, (x, y, rx, ry) in enumerate(((hx - 6, hy - 22, 18, 14), (hx + 12, hy - 28, 16, 12),
                                                     (hx - 18, hy - 6, 14, 14))):
                    part(ellipse(x, y, rx, ry), WOOL, shift=(6, 5))
                # ear
                part(blob([(hx - 22, hy + 2), (hx - 44, hy + 10), (hx - 46, hy + 18), (hx - 20, hy + 14)]), SLATE, shift=(4, 3))
            # horn: a thick curl
            horn = limb([(cx - 6 * sc, cy + 30 * sc), (cx - 30 * sc, cy + 8 * sc), (cx - 24 * sc, cy - 22 * sc),
                         (cx + 4 * sc, cy - 28 * sc), (cx + 18 * sc, cy - 8 * sc)], 26 * sc, 12 * sc)
            part(horn, HORN if side else pal("#4a321c", "#6a4a2a", "#8e6a3e", "#b89058"), shift=(7, 6))
            for k in range(4):
                detail(curve([(cx - 26 * sc + k * 9 * sc, cy - 14 * sc + k * 2), (cx - 20 * sc + k * 9 * sc, cy - 2 * sc)]),
                       "#4a321c", 1.5, opacity=0.8)
            # the windmill sail on the horn's tip
            hub = (cx + 18 * sc, cy - 8 * sc)
            with xf(rot(sail_turn + side * 45, hub)):
                for b in range(4):
                    with xf(rot(b * 90, hub)):
                        part(poly([(hub[0] - 3, hub[1]), (hub[0] - 9 * sc, hub[1] - 62 * sc), (hub[0] + 9 * sc, hub[1] - 66 * sc),
                                   (hub[0] + 4, hub[1])]), SAIL, shift=(4, 3), line=2.4, hi=0.4)
                        for k in range(1, 4):
                            detail(f"M {hub[0] - 7 * sc:.1f},{hub[1] - 16 * k * sc:.1f} L {hub[0] + 7 * sc:.1f},{hub[1] - 16 * k * sc:.1f}",
                                   "#8a6e4a", 1.4)
                        detail(f"M {hub[0]:.1f},{hub[1]:.1f} L {hub[0]:.1f},{hub[1] - 64 * sc:.1f}", "#6a4a2a", 3)
                part(ellipse(hub[0], hub[1], 8 * sc, 8 * sc), HORN, shift=(3, 3), line=2.2)
    if wind or leap:
        for k in range(3):  # gusts gathering
            y = 120 + k * 34 + by
            detail(curve([(290, y), (300, y - 8), (312, y - 4), (310, y + 4)]), "#ffffff", 3, opacity=0.8)


def gust_bolt(q: dict) -> None:
    """A gust it blows: a curl of wind with a leaf caught in it, flying right."""
    for k, (r, op) in enumerate(((20, .5), (14, .8), (8, 1.0))):
        detail(curve([(40 - r, 24), (40 - r * .3, 24 - r), (40 + r * .7, 24 - r * .4), (40 + r * .5, 24 + r * .5),
                      (40, 24 + r * .3)]), "#ffffff", 5 - k, opacity=op)
    for y in (14, 24, 34):
        detail(curve([(2, y), (18, y - 2), (30, y)]), "#e8f4ff", 2.4, opacity=0.8)
    part(ellipse(40, 24, 6, 3.5, -30), pal("#2f6a2a", "#3f8a34", "#6ab84a", "#b8f07a"), shift=(2, 2), line=1.4)


def meadow_wave(q: dict) -> None:
    """A gust running along the ground, tearing up grass and petals, right."""
    for k, (x, h) in enumerate(((152, 62), (120, 50), (90, 38), (60, 28), (32, 18))):
        detail(curve([(x - 20, 92), (x - 8, 92 - h), (x + 12, 92 - h * 0.8), (x + 8, 92 - h * 0.4)]), "#ffffff", 6 - k * 0.8,
               opacity=0.85)
        for j in range(3):
            bx = x - 14 + j * 9
            part(limb([(bx, 94), (bx + 3, 94 - h * 0.4 - j * 3), (bx + 8, 94 - h * 0.6 - j * 4)], 5, 1.5),
                 pal("#2f6a2a", "#3f8a34", "#6ab84a", "#b8f07a"), shift=(2, 2), line=1.4, hi=0)
    for x, y, col in ((70, 40, "#ff8aa8"), (128, 24, "#ffd24a"), (100, 52, "#ffffff")):
        put(f'<path d="{spikes(x, y, 2, 5, 5)}" fill="{col}" stroke="{INK}" stroke-width="1"/>')


# ---------------------------------------------------------------- 3. Hollowhart (Deepwood)
BARK = pal("#2a1a12", "#432a1c", "#664430", "#9a6e4c")
BARK_DARK = pal("#1a100a", "#2a1a12", "#432a1c", "#664430")
MOSS = pal("#1e4a24", "#2f6a30", "#4f9a40", "#9ad66a")
BONE = pal("#8a8070", "#b8ae98", "#e0d8c0", "#fffaea")
GLOWCAP = pal("#1a4a6a", "#2a6a9a", "#4aa8d8", "#b8f0ff")
SPIRIT = "#9affc8"


def hollowhart(q: dict) -> None:
    """Hollowhart: the oldest stag of the Deepwood, grown out of living wood. Its legs are roots,
    moss hangs from its shoulders, its chest is hollow and a green spirit-light burns inside, and its
    branching antlers are hung with glowing glowcap mushrooms. Its face is a pale mask of bleached
    heartwood with two calm green eyes."""
    s, bob = q["s"], q["bob"]
    wind, leap = q["pose"] == "windup", q["pose"] == "leap"
    g = 370.0
    by = 34 + (-20 if leap else (12 if wind else 0)) - bob
    tilt = -14 if leap else (16 if wind else 0)
    # legs: long root legs, back pair darker
    for k, (x, front) in enumerate(((112, False), (146, False), (226, True), (256, True))):
        step = (s if k % 2 else -s) * 12
        if leap:
            step = -18 if not front else 22
        top = (x, 250 + by)
        knee = (x + step * 0.3 + (8 if front else -6), 300 + by * 0.5)
        foot = (x + step, g - 4 - (22 if leap and front else 0))
        part(limb([top, knee, foot], 30, 14), BARK if k % 2 else BARK_DARK, shift=(7, 6))
        for j in (-1, 1):  # root toes
            detail(curve([(foot[0], foot[1] - 4), (foot[0] + j * 10, foot[1] + 1), (foot[0] + j * 18, foot[1] + 2)]),
                   INK, 7)
            detail(curve([(foot[0], foot[1] - 4), (foot[0] + j * 10, foot[1] + 1), (foot[0] + j * 18, foot[1] + 2)]),
                   BARK["base"], 3.4)
    # body: a long trunk-like barrel
    body = blob([(84, 196 + by), (120, 164 + by), (200, 160 + by), (262, 176 + by), (286, 214 + by),
                 (272, 260 + by), (210, 274 + by), (130, 272 + by), (90, 252 + by)])
    part(body, BARK, shift=(18, 14))
    for k in range(6):  # bark grain
        x = 104 + k * 30
        detail(curve([(x, 178 + by), (x + 8, 220 + by), (x + 2, 262 + by)]), BARK["deep"], 2.2, opacity=0.8)
    # the hollow in its chest with the spirit-light
    hol = blob([(166, 204 + by), (192, 196 + by), (208, 224 + by), (196, 256 + by), (170, 258 + by), (158, 232 + by)])
    part(hol, pal("#050806", "#0a120c", "#122016", "#1e3424"), shift=(-8, -6), hi=0)
    glow(184, 228 + by, 52 if wind else 36, SPIRIT, 0.9)
    gem(184, 228 + by, 11 if not wind else 14, 14 if not wind else 18, "#e0fff0", "#3ad890", 0)
    # moss mantle on the shoulders
    moss = blob([(150, 172 + by), (196, 150 + by), (256, 160 + by), (286, 200 + by), (262, 196 + by),
                 (250, 214 + by), (236, 196 + by), (214, 208 + by), (196, 190 + by), (170, 200 + by)], 0.8)
    part(moss, MOSS, shift=(8, 6))
    for x in (176, 204, 240, 268):  # hanging strands
        detail(curve([(x, 196 + by), (x + 2, 214 + by + s * 3), (x - 1, 230 + by)]), MOSS["shadow"], 3.6)
    # tail tuft of leaves
    part(blob([(86, 200 + by), (60, 186 + by), (54, 206 + by), (72, 214 + by)]), MOSS, shift=(5, 4))
    # neck and head
    with xf(rot(tilt, (262, 190 + by))):
        neck = limb([(250, 200 + by), (278, 160 + by), (296, 128 + by)], 54, 40)
        part(neck, BARK, shift=(12, 9))
        hx, hy = 306, 116 + by
        # antlers (branches) behind the face, hung with glowcaps
        for side, (dx, sc, p) in enumerate(((-16, 0.95, BARK_DARK), (0, 1.1, BARK))):
            base = (hx - 6 + dx, hy - 22)
            main = [(base[0], base[1]), (base[0] - 10 * sc, base[1] - 40 * sc), (base[0] - 34 * sc, base[1] - 74 * sc),
                    (base[0] - 70 * sc, base[1] - 96 * sc)]
            part(limb(main, 18 * sc, 7 * sc), p, shift=(4, 3), line=2.6)
            tines = [((base[0] - 10 * sc, base[1] - 40 * sc), (base[0] + 18 * sc, base[1] - 70 * sc)),
                     ((base[0] - 30 * sc, base[1] - 68 * sc), (base[0] - 16 * sc, base[1] - 108 * sc)),
                     ((base[0] - 52 * sc, base[1] - 86 * sc), (base[0] - 60 * sc, base[1] - 120 * sc)),
                     ((base[0] - 22 * sc, base[1] - 56 * sc), (base[0] - 56 * sc, base[1] - 52 * sc))]
            for a, b in tines:
                mid = ((a[0] + b[0]) / 2 + 4, (a[1] + b[1]) / 2)
                part(limb([a, mid, b], 12 * sc, 4.5 * sc), p, shift=(3, 3), line=2.4, hi=0.3)
            if side == 1:
                for (a, b) in tines:
                    cx, cy = b[0], b[1] + 10
                    glow(cx, cy + 6, 22 if wind else 16, "#6ad8ff", 0.8)
                    part(blob([(cx - 10, cy + 4), (cx - 6, cy - 4), (cx + 6, cy - 4), (cx + 10, cy + 4)]), GLOWCAP,
                         shift=(3, 3), line=2.0)
                    detail(f"M {cx:.1f},{cy + 4:.1f} L {cx:.1f},{cy + 12:.1f}", "#d8f4ff", 2.4)
        # the heartwood mask face
        face = blob([(hx - 22, hy - 24), (hx + 8, hy - 30), (hx + 30, hy - 14), (hx + 48, hy + 18),
                     (hx + 40, hy + 34), (hx + 14, hy + 30), (hx - 16, hy + 12)], 0.9)
        part(face, BONE, shift=(10, 8))
        detail(curve([(hx - 4, hy - 20), (hx + 2, hy + 8), (hx + 30, hy + 26)]), BONE["shadow"], 2, opacity=0.8)
        if q["blink"]:
            detail(curve([(hx + 6, hy - 4), (hx + 22, hy - 2)]), "#2a6a40", 3)
        else:
            gem(hx + 14, hy - 3, 7, 6, "#e0fff0", "#3ad890", 1.6, glow_r=20 if wind else 12)
        flat(ellipse(hx + 40, hy + 24, 4, 3, 30), "#4a4030")
        # ear like a leaf
        part(blob([(hx - 18, hy - 8), (hx - 46, hy - 18), (hx - 52, hy - 8), (hx - 22, hy + 4)]), MOSS, shift=(4, 3),
             line=2.4)
    for k in range(5):  # drifting motes
        x = 90 + k * 54 + s * 6
        y = 150 + (k * 37) % 90
        glow(x, y, 7, SPIRIT, 0.9)
        put(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2" fill="#ffffff"/>')


def root_spike(q: dict) -> None:
    """A twisted root that bursts out of the ground, tip up; its base sits on the bottom edge."""
    for k, (dx, h, w) in enumerate(((-14, 100, 18), (12, 120, 22), (0, 150, 28))):
        pts = [(32 + dx, 158), (32 + dx * 0.4 + 6, 158 - h * 0.4), (32 + dx * 0.2 - 4, 158 - h * 0.75), (32 + dx * 0.1, 158 - h)]
        part(limb(pts, w, 2), BARK if k == 2 else BARK_DARK, shift=(5, 4), line=2.4)
    for y in (60, 98, 130):
        part(ellipse(30, y, 7, 4, -20), MOSS, shift=(2, 2), line=1.4, hi=0)


def spore_bomb(q: dict) -> None:
    """A heavy glowing glowcap spore it drops from above, trailing sparks."""
    for k in range(4):
        glow(32, 30 - k * 8, 10, "#6ad8ff", 0.5)
    glow(32, 64, 30, "#6ad8ff", 0.8)
    part(ellipse(32, 64, 20, 18), GLOWCAP, shift=(6, 5), line=2.2)
    for x, y in ((24, 56), (38, 60), (30, 72)):
        put(f'<circle cx="{x}" cy="{y}" r="3" fill="#e8fbff"/>')


# ---------------------------------------------------------------- 4. Coralback (Sunfall Isles)
CRAB = pal("#6a1e12", "#9a3a1e", "#d8642e", "#ffac6a")
CRAB_DARK = pal("#4a140c", "#6a1e12", "#9a3a1e", "#d8642e")
SHELL = pal("#6a5040", "#957560", "#c8a888", "#f6e0c4")
CORAL_P = pal("#8a2a5a", "#b84a7a", "#ec7aa8", "#ffc4dc")
CORAL_T = pal("#1e6a6a", "#2a9a8e", "#4ac8b4", "#a8f6e4")
SEAGLASS = "#7af0ff"


def coralback(q: dict) -> None:
    """Coralback, the Tide Hermit: a hermit crab the size of a boat, living in a great spiral shell
    crusted with pink and teal coral and barnacles, an old ship's lantern tangled in its coral. One
    huge crushing claw, one smaller one, stalk eyes and a bristly orange face."""
    s, bob = q["s"], q["bob"]
    wind, leap = q["pose"] == "windup", q["pose"] == "leap"
    g = 310.0
    by = (-16 if leap else (10 if wind else 0)) - bob
    # walking legs (behind and in front of the shell)
    for k in range(4):
        x = 170 + k * 26
        step = math.sin(q.get("s", 0) * 2 + k * 1.7) * 8 if q["pose"] == "walk" else 0
        knee = (x + 22 + step, 236 + by * 0.6)
        foot = (x + 34 + step * 1.4, g - 2 - (14 if leap else 0))
        part(limb([(x, 230 + by), knee, foot], 16, 6), CRAB_DARK if k % 2 else CRAB, shift=(5, 4), line=2.6)
    # the shell: a big spiral
    sx, sy = 140, 160 + by
    shell = blob([(60, 220 + by), (52, 150 + by), (86, 86 + by), (150, 60 + by), (214, 84 + by), (238, 140 + by),
                  (226, 200 + by), (180, 236 + by), (100, 240 + by)])
    part(shell, SHELL, shift=(20, 16))
    for r, w in ((74, 3), (50, 2.6), (30, 2.2)):  # spiral whorls
        detail(curve([(sx + r * math.cos(math.radians(a)), sy + r * 0.86 * math.sin(math.radians(a)))
                      for a in range(200, 470, 30)]), SHELL["deep"], w)
    for k in range(5):  # ridges
        a = math.radians(150 + k * 40)
        detail(curve([(sx + 30 * math.cos(a), sy + 26 * math.sin(a)), (sx + 80 * math.cos(a), sy + 70 * math.sin(a))]),
               SHELL["shadow"], 2, opacity=0.8)
    # coral growing on top
    for x, y, h, p in ((96, 92, 58, CORAL_P), (124, 72, 74, CORAL_T), (168, 68, 60, CORAL_P), (204, 92, 44, CORAL_T)):
        y += by
        part(limb([(x, y + 10), (x - 4, y - h * 0.5), (x + 6, y - h)], 16, 8), p, shift=(5, 4), line=2.6)
        for j, (dx, dy) in enumerate(((-16, -h * 0.45), (14, -h * 0.65))):
            part(limb([(x, y - h * 0.3), (x + dx * 0.6, y + dy * 0.8), (x + dx, y + dy)], 9, 5), p, shift=(3, 3), line=2.2,
                 hi=0.3)
    # barnacles
    for x, y in ((80, 200), (110, 216), (196, 190), (220, 150), (70, 150)):
        part(ellipse(x, y + by, 9, 7), pal("#7a7468", "#a8a090", "#d8d0bc", "#ffffff"), shift=(3, 3), line=2.0, hi=0.3)
        flat(ellipse(x, y + by - 1, 3, 2), "#3a362e")
    # the old ship's lantern tangled on the shell
    lx, ly = 70, 118 + by
    detail(curve([(96, 96 + by), (78, 100 + by), (70, 106 + by)]), "#3a2a1a", 3)
    glow(lx, ly + 10, 34 if wind else 22, "#ffd27a", 0.8)
    part(blob([(lx - 10, ly), (lx + 10, ly), (lx + 12, ly + 22), (lx - 12, ly + 22)], 0.6), BRASS, shift=(4, 3), line=2.4)
    flat(blob([(lx - 6, ly + 4), (lx + 6, ly + 4), (lx + 7, ly + 18), (lx - 7, ly + 18)], 0.6), "#ffe9a8")
    # body peeking out of the shell, with stalk eyes
    bodyd = blob([(206, 150 + by), (246, 136 + by), (282, 156 + by), (288, 200 + by), (262, 228 + by), (214, 226 + by)])
    part(bodyd, CRAB, shift=(10, 8))
    for k in range(5):  # bristles
        x = 250 + k * 8
        detail(f"M {x},{214 + by:.1f} L {x + 2},{224 + by:.1f}", CRAB["deep"], 2)
    for k, (bx, top) in enumerate(((250, 96), (270, 88))):
        sway = math.sin(q.get("s", 0) + k) * 4
        part(limb([(bx, 150 + by), (bx + sway, 120 + by), (bx + 4 + sway, top + by)], 9, 7), CRAB if k else CRAB_DARK,
             shift=(3, 3), line=2.4)
        ex, ey = bx + 4 + sway, top + by - 6
        if q["blink"]:
            part(ellipse(ex, ey, 9, 4), CRAB, shift=(2, 2), line=2.0)
        else:
            gem(ex, ey, 9, 10, "#fff8d0", "#e8a020", 2.0, glow_r=16 if wind else 0)
            flat(ellipse(ex + 3, ey, 3.4, 5), "#1a1008")
    # the small claw and the great claw
    small = -30 if leap else (24 if wind else s * 8)
    with xf(rot(small, (262, 196 + by))):
        part(limb([(262, 196 + by), (290, 214 + by), (300, 238 + by)], 18, 14), CRAB_DARK, shift=(5, 4))
        part(blob([(292, 232 + by), (314, 230 + by), (322, 250 + by), (300, 256 + by)]), CRAB_DARK, shift=(4, 3))
    big = -70 if leap else (-24 if wind else -s * 10)
    with xf(rot(big, (248, 206 + by))):
        part(limb([(248, 206 + by), (282, 232 + by), (304, 250 + by)], 26, 22), CRAB, shift=(7, 6))
        cx, cy = 316, 254 + by
        palm = blob([(cx - 22, cy - 10), (cx + 18, cy - 30), (cx + 58, cy - 26), (cx + 70, cy - 6),
                     (cx + 40, cy + 4), (cx + 22, cy + 24), (cx - 14, cy + 22)])
        part(palm, CRAB, shift=(12, 9))
        open_ = 16 if wind else 4
        finger = blob([(cx + 8, cy + 10), (cx + 46, cy + 4 + open_), (cx + 74, cy + 14 + open_), (cx + 52, cy + 24 + open_),
                       (cx + 16, cy + 26)])
        part(finger, CRAB_DARK, shift=(6, 5))
        for x, y in ((cx + 10, cy - 12), (cx + 30, cy - 18), (cx + 50, cy - 16)):  # knobbly spots
            put(f'<circle cx="{x}" cy="{y:.1f}" r="3.4" fill="{CRAB["light"]}" stroke="{INK}" stroke-width="1.2"/>')
    if wind:
        for k in range(4):
            put(f'<circle cx="{280 + k * 12}" cy="{120 + by - k * 14:.1f}" r="{4 + k}" fill="#d8faff" '
                f'stroke="#4ab8d8" stroke-width="1.4" opacity=".8"/>')


def bubble_bolt(q: dict) -> None:
    """A bubble of sea water it spits, with a glint."""
    glow(24, 24, 22, "#7af0ff", 0.5)
    put(f'<circle cx="24" cy="24" r="15" fill="#bff6ff" fill-opacity=".55" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="24" cy="24" r="12" fill="none" stroke="#ffffff" stroke-width="1.6" opacity=".7"/>')
    flat(ellipse(18, 18, 5, 3, -40), "#ffffff", 0.95)


def tide_wave(q: dict) -> None:
    """A rush of sea water running along the ground, right."""
    for k, (x, h) in enumerate(((150, 70), (118, 54), (88, 42), (58, 30), (30, 18))):
        d = (f"M {x - 26},94 C {x - 24},{94 - h * .7:.1f} {x - 8},{94 - h:.1f} {x + 10},{94 - h:.1f} "
             f"C {x + 22},{94 - h:.1f} {x + 26},{94 - h * .7:.1f} {x + 18},{94 - h * .55:.1f} "
             f"C {x + 12},{94 - h * .45:.1f} {x + 16},{94 - h * .25:.1f} {x + 26},94 Z")
        part(d, pal("#14527a", "#1e78a8", "#38aee0", "#bff4ff"), shift=(6, 5), line=2.2)
        put(f'<circle cx="{x + 12}" cy="{94 - h * 0.9:.1f}" r="3.2" fill="#ffffff"/>')


def coral_chunk(q: dict) -> None:
    """A spiky lump of coral that falls from above, tip down."""
    glow(32, 70, 28, "#ff9ac8", 0.5)
    part(blob([(32, 120), (18, 90), (10, 58), (22, 30), (40, 26), (54, 52), (48, 92)], 0.8), CORAL_P, shift=(6, 5), line=2.4)
    for x, y in ((22, 50), (38, 44), (30, 74), (42, 88)):
        put(f'<circle cx="{x}" cy="{y}" r="3" fill="{CORAL_P["light"]}" stroke="{INK}" stroke-width="1"/>')


# ---------------------------------------------------------------- 5. Sunscarab (Sandsea)
LAPIS = pal("#0e1a4a", "#18286e", "#2a44a8", "#6a8ae8")
GOLD = pal("#6a4a0e", "#9a7018", "#d8a830", "#ffe08a")
SAND = pal("#7a5a32", "#a07a46", "#d0a86a", "#f8dca8")
SUN = "#ffb43a"


def sunscarab(q: dict) -> None:
    """Sunscarab, the Dune Sovereign: a scarab as big as a house, its shell lapis blue banded with
    gold and etched with old star patterns, a curved horn on its head, and above its back a burning
    sun disc that it holds up with its front legs and rolls across the sky."""
    s, bob = q["s"], q["bob"]
    wind, leap = q["pose"] == "windup", q["pose"] == "leap"
    g = 350.0
    by = (-18 if leap else (10 if wind else 0)) - bob
    # back legs
    for k, x in enumerate((110, 160, 210)):
        step = math.sin(math.asin(max(-1, min(1, s))) + k * 2.1) * 10 if q["pose"] == "walk" else (8 if leap else 0)
        part(limb([(x, 268 + by), (x - 26 + step, 296 + by * 0.5), (x - 18 + step, g - 4)], 14, 7),
             pal("#0a0e22", "#121a38", "#1e2a52", "#3a4a80"), shift=(4, 3), line=2.6)
    # the sun disc above its back, held up by the front legs
    sun_y = 110 + by + (-10 if leap else 0)
    glow(160, sun_y, 120 if wind else 96, SUN, 0.75)
    for k in range(12):
        a = math.radians(k * 30 + (q.get("s", 0) * 10))
        r0, r1 = 58, 78 + (10 if wind else 0) + (k % 2) * 10
        put(f'<path d="{poly([(160 + math.cos(a - .12) * r0, sun_y + math.sin(a - .12) * r0), (160 + math.cos(a) * r1, sun_y + math.sin(a) * r1), (160 + math.cos(a + .12) * r0, sun_y + math.sin(a + .12) * r0)])}" '
            f'fill="#ffd060" stroke="{INK}" stroke-width="2"/>')
    sid = S.uid("sun")
    S.defs.append(f'<radialGradient id="{sid}" cx=".4" cy=".38" r=".7"><stop offset="0" stop-color="#fffbe0"/>'
                  f'<stop offset=".5" stop-color="#ffd24a"/><stop offset="1" stop-color="#e8781a"/></radialGradient>')
    put(f'<path d="{ellipse(160, sun_y, 58, 58)}" fill="url(#{sid})"/>')
    outline(ellipse(160, sun_y, 58, 58), 3)
    detail(ellipse(160, sun_y, 40, 40), "#e8901a", 2.4, opacity=0.8)
    for k in range(6):
        a = math.radians(k * 60 + 30)
        detail(curve([(160 + math.cos(a) * 14, sun_y + math.sin(a) * 14), (160 + math.cos(a) * 34, sun_y + math.sin(a) * 34)]),
               "#e8901a", 2, opacity=0.7)
    # the shell (wing cases)
    shell = blob([(64, 250 + by), (74, 200 + by), (120, 168 + by), (200, 164 + by), (256, 190 + by), (276, 240 + by),
                  (256, 278 + by), (160, 288 + by), (84, 280 + by)])
    part(shell, LAPIS, shift=(20, 16))
    detail(curve([(166, 168 + by), (172, 230 + by), (166, 286 + by)]), INK, 3)  # the seam between wing cases
    for k, y in enumerate((196, 226, 256)):  # gold bands
        detail(curve([(80 + k * 2, y + by + 4), (170, y + by - 4), (262 - k * 4, y + by + 6)]), GOLD["shadow"], 6)
        detail(curve([(80 + k * 2, y + by + 4), (170, y + by - 4), (262 - k * 4, y + by + 6)]), GOLD["light"], 2.4)
    for x, y in ((116, 210), (212, 212), (140, 244), (230, 246)):  # etched stars
        put(f'<path d="{spikes(x, y + by, 3, 8, 4, -90)}" fill="{GOLD["light"]}" stroke="{INK}" stroke-width="1"/>')
    # head and horn
    hx, hy = 282, 234 + by
    head = blob([(258, 212 + by), (296, 206 + by), (326, 226 + by), (330, 258 + by), (300, 272 + by), (262, 262 + by)])
    part(head, GOLD, shift=(10, 8))
    horn = limb([(300, 214 + by), (320, 186 + by), (346, 170 + by - (10 if wind else 0))], 20, 4)
    part(horn, GOLD, shift=(5, 4))
    detail(curve([(268, 236 + by), (300, 230 + by), (322, 238 + by)]), GOLD["deep"], 2)
    if q["blink"]:
        detail(curve([(300, 246 + by), (316, 246 + by)]), "#1a1008", 3)
    else:
        gem(308, 246 + by, 8, 7, "#e8fbff", "#2a6ad8", 1.8, glow_r=18 if wind else 10)
    # antennae (fans)
    for k in range(3):
        detail(curve([(320, 260 + by), (336 + k * 4, 266 + by + k * 6)]), INK, 3)
    # front legs holding the sun up
    lift = -16 if leap else (-6 if wind else 0)
    for k, (x0, shade) in enumerate(((230, LAPIS), (250, LAPIS))):
        up = s * 4 if q["pose"] == "walk" else 0
        pts = [(x0, 220 + by), (x0 - 4 + k * 10, 180 + by + lift), (196 + k * 20, 150 + by + lift + up)]
        part(limb(pts, 14, 8), pal("#0a0e22", "#121a38", "#1e2a52", "#3a4a80") if k == 0 else
             pal("#121a38", "#1e2a52", "#2a3a6a", "#5a6aa8"), shift=(4, 3), line=2.6)
    # middle and front walking legs
    for k, x in enumerate((150, 236)):
        step = (s if k else -s) * 12 if q["pose"] == "walk" else 0
        part(limb([(x, 274 + by), (x + 20 + step, 300 + by * 0.5), (x + 26 + step, g - 2)], 16, 8),
             pal("#121a38", "#1e2a52", "#2a3a6a", "#5a6aa8"), shift=(5, 4), line=2.6)


def sun_spear(q: dict) -> None:
    """A spear of sunlight that falls from above, point down."""
    glow(32, 70, 30, SUN, 0.7)
    part(poly([(32, 124), (20, 70), (24, 10), (32, 2), (40, 10), (44, 70)]), pal("#c25a0a", "#e8901a", "#ffc84a", "#fff8d0"),
         shift=(5, 4), line=2.2)
    detail("M 32,20 L 32,110", "#fffbe0", 2.4)


def sand_spike(q: dict) -> None:
    """A burst of hard sand and sandstone that shoots out of the ground, tip up."""
    for k, (dx, h, w) in enumerate(((-16, 96, 20), (14, 116, 22), (0, 150, 30))):
        d = poly([(32 + dx - w / 2, 160), (32 + dx - w * 0.3, 160 - h * 0.55), (32 + dx * 0.6, 160 - h),
                  (32 + dx + w * 0.3, 160 - h * 0.5), (32 + dx + w / 2, 160)])
        part(d, SAND if k == 2 else pal("#5a3e20", "#7a5a32", "#a07a46", "#d0a86a"), shift=(5, 4), line=2.2)
    for x, y in ((24, 120), (40, 96), (30, 70)):
        put(f'<circle cx="{x}" cy="{y}" r="2.2" fill="#fff0c8" opacity=".9"/>')


# ---------------------------------------------------------------- 6. Rimeback (Frostpeak)
FUR = pal("#7a8aa8", "#a8b8d0", "#dce6f4", "#ffffff")
FUR_DARK = pal("#5a6a88", "#7a8aa8", "#a8b8d0", "#dce6f4")
ICE = pal("#2a6a9a", "#4a98c8", "#8ad4f0", "#e8fcff")
ICE_DEEP = pal("#1a3a6a", "#2a5a90", "#4a88c0", "#a8dcf4")
AURORA = "#a8ffe0"


def rimeback(q: dict) -> None:
    """Rimeback, the Glacier Bear: an old white bear of the high peaks, so huge and so still that a
    glacier has grown on its back, with spires of blue ice and a frozen aurora caught inside them.
    Ice armours its forearms, its breath steams, and its eyes are pale aurora green."""
    s, bob = q["s"], q["bob"]
    wind, leap = q["pose"] == "windup", q["pose"] == "leap"
    g = 390.0
    by = (-22 if leap else (12 if wind else 0)) - bob
    tilt = -12 if leap else (10 if wind else 0)
    # back legs
    for k, (x, p) in enumerate(((118, FUR_DARK), (240, FUR_DARK))):
        step = -s * 12 if q["pose"] == "walk" else (-10 if leap else 0)
        part(limb([(x, 280 + by), (x + step * 0.4, 330 + by * 0.5), (x + step, g - 18)], 54, 44), p, shift=(10, 8))
        part(blob([(x + step - 30, g), (x + step - 26, g - 24), (x + step + 22, g - 26), (x + step + 34, g - 2)]), p,
             shift=(6, 5))
    # the body
    body = blob([(70, 250 + by), (96, 186 + by), (170, 150 + by), (262, 156 + by), (320, 196 + by), (330, 262 + by),
                 (290, 312 + by), (150, 318 + by), (84, 300 + by)])
    part(body, FUR, shift=(22, 18))
    for k in range(7):  # fur tufts along the belly
        x = 110 + k * 30
        detail(curve([(x, 300 + by), (x + 6, 312 + by), (x + 12, 304 + by)]), FUR["shadow"], 2.4)
    # the glacier on its back, with spires and a frozen aurora
    glac = blob([(92, 196 + by), (130, 164 + by), (220, 150 + by), (290, 170 + by), (300, 196 + by), (210, 206 + by),
                 (130, 214 + by)], 0.8)
    part(glac, ICE_DEEP, shift=(10, 8))
    glow(200, 140 + by, 80 if wind else 60, AURORA, 0.6 if wind else 0.4)
    for k, (x, h, lean) in enumerate(((118, 70, -14), (152, 104, -6), (186, 130, 2), (220, 112, 8), (254, 80, 14),
                                       (280, 50, 18))):
        base = 176 + by - (k in (2, 3)) * 8
        d = poly([(x - 18, base + 16), (x - 12 + lean * .5, base - h * 0.6), (x + lean, base - h),
                  (x + 12 + lean * .5, base - h * 0.55), (x + 18, base + 16)])
        part(d, ICE if k % 2 == 0 else ICE_DEEP, shift=(6, 5), line=2.6)
        if k in (2, 3):  # the aurora frozen inside
            flat(poly([(x - 4, base), (x + lean * .4, base - h * 0.7), (x + 6, base)]), AURORA, 0.65)
        detail(f"M {x - 4 + lean * .3:.1f},{base - h * 0.2:.1f} L {x + lean * .8:.1f},{base - h * 0.85:.1f}", "#ffffff", 2,
               opacity=0.8)
    # front legs with ice armour
    for k, (x, p) in enumerate(((270, FUR_DARK), (300, FUR))):
        step = (s if k else -s) * 12 if q["pose"] == "walk" else 0
        reach = (-40 if leap else (14 if wind else 0))
        foot = (x + step + (30 if leap else 0), g - 18 + reach * (1 if leap else 0))
        part(limb([(x, 260 + by), ((x + foot[0]) / 2 + 6, 320 + by * 0.5 + reach * 0.4), foot], 50, 42), p, shift=(10, 8))
        part(blob([(foot[0] - 30, foot[1] + 18), (foot[0] - 28, foot[1] - 6), (foot[0] + 26, foot[1] - 8),
                   (foot[0] + 38, foot[1] + 16)]), p, shift=(6, 5))
        for j in range(3):  # claws
            cx = foot[0] + 14 + j * 9
            part(limb([(cx, foot[1] + 10), (cx + 6, foot[1] + 18)], 6, 2), pal("#1a1e2a", "#2a3040", "#40485e", "#6a7490"),
                 shift=(2, 2), line=1.6, hi=0)
        if k == 1:  # ice armour plates on the front forearm
            for j, y in enumerate((292, 318)):
                yy = y + by * 0.6 + reach * 0.4
                part(blob([(x - 4 + j * 6, yy - 12), (x + 30 + j * 6, yy - 16), (x + 36 + j * 6, yy + 6),
                           (x + 2 + j * 6, yy + 10)], 0.7), ICE, shift=(4, 3), line=2.4)
    # head
    with xf(rot(tilt, (318, 216 + by))):
        hx, hy = 350, 214 + by
        head = blob([(304, 190 + by), (346, 176 + by), (384, 196 + by), (398, 226 + by), (388, 252 + by),
                     (346, 260 + by), (310, 244 + by)])
        part(head, FUR, shift=(12, 10))
        snout = blob([(366, 222 + by), (398, 216 + by), (412, 232 + by), (404, 250 + by), (372, 250 + by)])
        part(snout, FUR, shift=(6, 5))
        flat(ellipse(406, 228 + by, 7, 5), "#1a1e2a")
        detail(curve([(384, 244 + by), (396, 248 + by), (404, 244 + by)]), INK, 2)
        part(ellipse(320, 182 + by, 14, 13), FUR_DARK, shift=(4, 3))  # ears
        part(ellipse(338, 176 + by, 14, 13), FUR, shift=(4, 3))
        flat(ellipse(338, 178 + by, 7, 6), "#9aaac8")
        # ice crown along the brow
        for k, (x, h) in enumerate(((326, 26), (344, 34), (362, 24))):
            part(poly([(x - 7, 196 + by), (x, 196 + by - h), (x + 7, 196 + by)]), ICE, shift=(3, 3), line=2.2, hi=0.3)
        if q["blink"]:
            detail(curve([(354, 212 + by), (370, 212 + by)]), "#1a2a3a", 3)
        else:
            gem(362, 212 + by, 7, 6, "#e8fff4", "#3ad8a0", 1.8, glow_r=22 if wind else 12)
        detail(curve([(350, 202 + by), (374, 204 + by)]), "#5a6a88", 3)
        if wind or leap:  # frosty breath
            for k in range(4):
                put(f'<circle cx="{420 - k * 2 + k * 12}" cy="{230 + by - k * 6:.1f}" r="{5 + k * 2}" fill="#e8f6ff" opacity="{.8 - k * .15:.2f}"/>')


def icicle(q: dict) -> None:
    """An icicle that drops from above, point down."""
    glow(32, 60, 26, "#a8e8ff", 0.6)
    part(poly([(32, 124), (22, 60), (18, 18), (28, 6), (40, 8), (46, 22), (42, 62)]), ICE, shift=(5, 4), line=2.2)
    detail("M 30,16 L 32,108", "#ffffff", 2, opacity=0.8)


def ice_spike(q: dict) -> None:
    """A cluster of ice spikes that shoots out of the ground, tip up."""
    for k, (dx, h, w, p) in enumerate(((-16, 92, 18, ICE_DEEP), (14, 112, 20, ICE_DEEP), (0, 152, 28, ICE))):
        d = poly([(32 + dx - w / 2, 160), (32 + dx - w * 0.2, 160 - h * 0.7), (32 + dx * 0.5, 160 - h),
                  (32 + dx + w * 0.25, 160 - h * 0.6), (32 + dx + w / 2, 160)])
        part(d, p, shift=(5, 4), line=2.2)
    detail("M 30,40 L 32,140", "#ffffff", 2, opacity=0.7)


def frost_wave(q: dict) -> None:
    """A wall of ice crystals bursting along the ground, right."""
    for k, (x, h) in enumerate(((150, 70), (118, 56), (88, 44), (58, 32), (30, 20))):
        part(poly([(x - 14 + k, 94), (x - 6, 94 - h * 0.7), (x + 4 - k, 94 - h), (x + 8, 94 - h * 0.6), (x + 14 - k, 94)]),
             ICE if k % 2 == 0 else ICE_DEEP, shift=(5, 4), line=2.2)


def frost_bolt(q: dict) -> None:
    """A shard of frost it breathes out, flying right."""
    glow(28, 24, 22, "#a8e8ff", 0.6)
    for k in range(3):
        detail(curve([(2 + k * 4, 14 + k * 10), (14 + k * 2, 24), (20, 24)]), "#e8f8ff", 2, opacity=0.6)
    part(poly([(56, 24), (34, 14), (16, 18), (12, 24), (16, 30), (34, 34)]), ICE, shift=(4, 3), line=2.0)


def ground_warning(q: dict) -> None:
    """The glow on the ground where something will burst up (tinted per boss in its scene)."""
    glow(64, 24, 60, "#ffffff", 0.9)
    put('<ellipse cx="64" cy="24" rx="40" ry="8" fill="#ffffff" opacity=".85"/>')


# ---------------------------------------------------------------- trophies (item icons, 96x96)

def anchor_cog(q: dict) -> None:
    """The Anchor Warden's Cog: a heavy brass gear with its amber lamp-glass still glowing."""
    glow(48, 48, 40, AMBER, 0.4)
    part(spikes(48, 48, 30, 40, 10, -90).replace("L", "L"), BRASS, shift=(7, 6), line=2.6)
    part(ellipse(48, 48, 22, 22), BRASS, shift=(5, 4), line=2.2)
    gem(48, 48, 12, 12, "#ffd27a", "#c25a1a", 2.0, glow_r=24)
    for a in range(0, 360, 60):
        x, y = 48 + 28 * math.cos(math.radians(a)), 48 + 28 * math.sin(math.radians(a))
        put(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{BRASS["light"]}" stroke="{INK}" stroke-width="1"/>')


def millsail_horn(q: dict) -> None:
    """A curl of Galebrow's horn, its little windmill sail still turning."""
    part(limb([(24, 80), (16, 52), (30, 24), (56, 20), (66, 40)], 22, 10), HORN, shift=(5, 4), line=2.4)
    for k in range(4):
        detail(curve([(18 + k * 8, 48 - k * 6), (26 + k * 8, 52 - k * 6)]), "#4a321c", 1.4)
    with xf(rot(20, (66, 40))):
        for b in range(4):
            with xf(rot(b * 90, (66, 40))):
                part(poly([(64, 40), (60, 10), (72, 8), (68, 40)]), SAIL, shift=(2, 2), line=1.8, hi=0.3)
    part(ellipse(66, 40, 5, 5), HORN, shift=(2, 2), line=1.6)


def heartwood_ember(q: dict) -> None:
    """Hollowhart's spirit-light, still burning in a ring of mossy heartwood."""
    glow(48, 50, 44, SPIRIT, 0.6)
    part(ellipse(48, 50, 34, 36), BARK, shift=(6, 5), line=2.6)
    part(ellipse(48, 50, 20, 22), pal("#050806", "#0a120c", "#122016", "#1e3424"), shift=(-3, -3), hi=0)
    gem(48, 50, 11, 14, "#e0fff0", "#3ad890", 1.6, glow_r=26)
    part(blob([(20, 30), (40, 14), (62, 18), (52, 26), (34, 28)], 0.8), MOSS, shift=(3, 3), line=2.0)


def drowned_lantern(q: dict) -> None:
    """The old ship's lantern from Coralback's shell, crusted with coral and still alight."""
    glow(48, 54, 42, "#ffd27a", 0.6)
    put(f'<circle cx="48" cy="14" r="7" fill="none" stroke="{INK}" stroke-width="5"/>'
        f'<circle cx="48" cy="14" r="7" fill="none" stroke="{BRASS["light"]}" stroke-width="2"/>')
    part(blob([(30, 26), (66, 26), (72, 34), (24, 34)], 0.6), BRASS, shift=(3, 3), line=2.2)
    part(blob([(28, 34), (68, 34), (70, 76), (26, 76)], 0.5), BRASS, shift=(5, 4), line=2.4)
    flat(blob([(34, 40), (62, 40), (63, 70), (33, 70)], 0.5), "#ffe9a8")
    detail("M 48,40 L 48,70", BRASS["shadow"], 3)
    part(blob([(24, 76), (72, 76), (68, 86), (28, 86)], 0.5), BRASS, shift=(3, 3), line=2.2)
    part(limb([(66, 80), (74, 62), (80, 54)], 8, 4), CORAL_P, shift=(2, 2), line=1.8, hi=0.3)
    part(limb([(28, 80), (20, 66)], 7, 4), CORAL_T, shift=(2, 2), line=1.8, hi=0.3)


def sundisc_shard(q: dict) -> None:
    """A broken piece of Sunscarab's sun disc, warm to the touch."""
    glow(48, 50, 44, SUN, 0.6)
    sid = S.uid("sun")
    S.defs.append(f'<radialGradient id="{sid}" cx=".35" cy=".35" r=".8"><stop offset="0" stop-color="#fffbe0"/>'
                  f'<stop offset=".5" stop-color="#ffd24a"/><stop offset="1" stop-color="#e8781a"/></radialGradient>')
    d = poly([(18, 70), (30, 20), (62, 12), (82, 40), (70, 60), (54, 54), (44, 82)])
    put(f'<path d="{d}" fill="url(#{sid})"/>')
    outline(d, 2.6)
    detail(curve([(30, 30), (50, 40), (60, 28)]), "#e8901a", 2)
    detail(curve([(26, 60), (44, 52), (52, 66)]), "#e8901a", 2)


def glacier_heart(q: dict) -> None:
    """The heart of Rimeback's glacier: blue ice with a thread of frozen aurora inside."""
    glow(48, 50, 44, AURORA, 0.5)
    part(poly([(48, 6), (74, 30), (70, 70), (48, 90), (26, 70), (22, 30)]), ICE, shift=(7, 6), line=2.6)
    flat(poly([(48, 22), (58, 48), (48, 74), (40, 48)]), AURORA, 0.75)
    detail("M 34,30 L 40,60", "#ffffff", 2.4, opacity=0.8)


TROPHIES = {"anchor_cog": anchor_cog, "millsail_horn": millsail_horn, "heartwood_ember": heartwood_ember,
            "drowned_lantern": drowned_lantern, "sundisc_shard": sundisc_shard, "glacier_heart": glacier_heart}


def write_trophies() -> None:
    names = list(TROPHIES)
    imgs = render([(svg_of(TROPHIES[n], (96, 96), {}), (96, 96)) for n in names], SS)
    for n, img in zip(names, imgs):
        img.resize((96, 96), Image.LANCZOS).save(ROOT / "assets" / "items" / f"{n}.png", optimize=True)
        print("wrote", n)


# ---------------------------------------------------------------- the list
# id -> (drawing, frame size, display name, region, level)
BOSSES = {
    "anchor_warden": (anchor_warden, (300, 300), "The Anchor Warden", "Rope Shoals", 8),
    "galebrow": (galebrow, (360, 300), "Galebrow, the Mill Ram", "Windlight Meadows", 12),
    "hollowhart": (hollowhart, (400, 380), "Hollowhart", "Deepwood", 30),
    "coralback": (coralback, (400, 320), "Coralback, the Tide Hermit", "Sunfall Isles", 40),
    "sunscarab": (sunscarab, (360, 360), "Sunscarab, the Dune Sovereign", "Sandsea", 50),
    "rimeback": (rimeback, (440, 400), "Rimeback, the Glacier Bear", "Frostpeak", 60),
}
# hazard id -> (drawing, image size)
HAZARDS = {
    "anchor_rivet": (anchor_rivet, (48, 48)), "foam_wave": (foam_wave, (192, 96)),
    "gust_bolt": (gust_bolt, (64, 48)), "meadow_wave": (meadow_wave, (192, 96)),
    "root_spike": (root_spike, (64, 160)), "spore_bomb": (spore_bomb, (64, 96)),
    "bubble_bolt": (bubble_bolt, (48, 48)), "tide_wave": (tide_wave, (192, 96)), "coral_chunk": (coral_chunk, (64, 128)),
    "sun_spear": (sun_spear, (64, 128)), "sand_spike": (sand_spike, (64, 160)),
    "icicle": (icicle, (64, 128)), "ice_spike": (ice_spike, (64, 160)), "frost_wave": (frost_wave, (192, 96)),
    "frost_bolt": (frost_bolt, (64, 48)),
    "ground_warning": (ground_warning, (128, 48)),
}


def svg_of(fn, size: tuple, q: dict) -> str:
    global S
    S = Svg(*size)
    fn(q)
    return S.text()


def render(svgs: list, scale: int) -> list:
    """Renders SVG strings with Chromium at `scale` x their size; returns the images at that size."""
    tmp = tempfile.mkdtemp()
    jobs = []
    for i, (svg, (w, h)) in enumerate(svgs):
        sp = os.path.join(tmp, f"{i}.html")
        with open(sp, "w") as f:
            big = svg.replace(f'width="{w}" height="{h}"', f'width="{w * scale}" height="{h * scale}"', 1)
            f.write('<html><body style="margin:0;background:transparent">' + big + '</body></html>')
        jobs.append((sp, os.path.join(tmp, f"{i}.png"), w * scale, h * scale))
    js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage({{ viewport: {{ width: 1600, height: 1600 }} }});
  for (const [html, out, w, h] of {json.dumps(jobs)}) {{
    await p.goto('file://' + html);
    await p.screenshot({{ path: out, omitBackground: true, clip: {{ x: 0, y: 0, width: w, height: h }} }});
  }}
  await b.close();
}})();
"""
    subprocess.run(["node", "-e", js], check=True)
    return [Image.open(out).convert("RGBA") for _, out, _, _ in jobs]


def write_boss(name: str) -> None:
    fn, size, *_ = BOSSES[name]
    frames = render([(svg_of(fn, size, q), size) for _, q in poses()], SS)
    frames = [f.resize(size, Image.LANCZOS) for f in frames]
    write_sheet(name, frames, 3, {"walk": {"frames": [0, 1, 2, 3], "fps": 5, "loop": True},
                                  "windup": {"frames": [4], "fps": 1, "loop": True},
                                  "leap": {"frames": [5], "fps": 1, "loop": True}})
    print("wrote", name)


def write_hazards(names: list | None = None) -> None:
    todo = [n for n in HAZARDS if names is None or n in names]
    if not todo:
        return
    imgs = render([(svg_of(HAZARDS[n][0], HAZARDS[n][1], {}), HAZARDS[n][1]) for n in todo], SS)
    for n, img in zip(todo, imgs):
        out = SPRITES / n
        out.mkdir(parents=True, exist_ok=True)
        img.resize(HAZARDS[n][1], Image.LANCZOS).save(out / f"{n}.png")
        print("wrote", n)


def gallery() -> None:
    """One big picture per boss (its walk and wind-up frames) and a gallery of all of them, under
    docs/bosses/."""
    DOCS.mkdir(parents=True, exist_ok=True)
    cards = []
    for name, (fn, size, title, region, level) in BOSSES.items():
        q_walk, q_wind = poses()[0][1], poses()[4][1]
        cards.append((name, title, region, level, svg_of(fn, size, q_walk), svg_of(fn, size, q_wind), size))
    warden = ("prism_warden", "The Prism Warden", "Glass Reach", 20)
    css = ("body{margin:0;background:#141826;font-family:'DejaVu Sans',sans-serif;color:#eef2ff}"
           ".card{display:inline-block;margin:14px;padding:16px 20px;background:linear-gradient(#2a3150,#1c2138);"
           "border:3px solid #4a5a8a;border-radius:18px;vertical-align:top}"
           ".pics{display:flex;gap:18px;align-items:flex-end}.pics svg{width:auto}"
           "h2{margin:6px 0 2px;font-size:30px}p{margin:0;color:#b8c4e8;font-size:20px}")
    tmp = tempfile.mkdtemp()
    jobs = []
    for name, title, region, level, walk, wind, (w, h) in cards:
        scale = 380 / h
        def sized(svg: str) -> str:
            return svg.replace(f'width="{w}" height="{h}"', f'width="{w * scale:.0f}" height="380"', 1)
        html = (f'<html><head><style>{css}</style></head><body><div class="card" id="c"><div class="pics">'
                f'{sized(walk)}{sized(wind)}</div><h2>{title}</h2><p>{region}  -  Level {level}</p></div></body></html>')
        path = os.path.join(tmp, f"{name}.html")
        open(path, "w").write(html)
        jobs.append((path, str(DOCS / f"{name}.png")))
    js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage({{ viewport: {{ width: 1400, height: 900 }}, deviceScaleFactor: 2 }});
  for (const [html, out] of {json.dumps(jobs)}) {{
    await p.goto('file://' + html);
    await (await p.$('#c')).screenshot({{ path: out, omitBackground: true }});
  }}
  await b.close();
}})();
"""
    subprocess.run(["node", "-e", js], check=True)
    # the gallery: every card on a grid (the Prism Warden's sheet frame too)
    imgs = [Image.open(DOCS / f"{c[0]}.png").convert("RGBA") for c in cards]
    warden_sheet = SPRITES / "prism_warden" / "prism_warden.png"
    cols = 2
    cw = max(i.width for i in imgs)
    ch = max(i.height for i in imgs)
    rows = (len(imgs) + cols - 1) // cols
    out = Image.new("RGBA", (cols * cw + 40, rows * ch + 40), (20, 24, 38, 255))
    for k, img in enumerate(imgs):
        out.alpha_composite(img, (20 + (k % cols) * cw + (cw - img.width) // 2, 20 + (k // cols) * ch))
    out.convert("RGB").save(DOCS / "gallery.png")
    print("wrote", DOCS / "gallery.png", warden_sheet.exists())


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["gallery"]:
        gallery()
        sys.exit()
    for n in BOSSES:
        if not args or n in args:
            write_boss(n)
    write_hazards(None if not args else args)
    if not args or "trophies" in args:
        write_trophies()
