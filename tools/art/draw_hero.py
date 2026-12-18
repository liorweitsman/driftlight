"""The hero: a small cloaked, masked figure with a kite of light, drawn as vector art (SVG).

One look per class (wanderer, blade = Warrior, wind = Archer, thief = Thief, ink = Mage), in three
layers so the look can be customised in game (see scripts/systems/looks.gd):

  hero_body_<job>    everything but the front arm: cape, legs, body, back arm, hood, mask, kite
  hero_tail_<style>  the hood's windsock tail, drawn behind the body (one per tail style)
  hero_arm_<job>     the front arm with the class weapon, drawn over the body

Technique: every shape is a bezier path. Cel shading with light from the upper left: each part is
filled with its rim colour, then copies of the same path, shifted towards the light, are laid on top
in deep, shadow and base tones (clipped to the part), so the shade bands follow the shape. A cool rim
light sits on the right, and outlines use two fixed widths. Chromium (Playwright) renders each frame
at 4x and Pillow scales it down to the 128x160 frame (shown at 0.25 in game).

The rig: each part belongs to a group (legs, torso, arms, head, cape, tail, kite) with a pivot;
a frame's pose rotates and moves the groups, and the kite's thread is recomputed to the hand.

Tinted regions are painted in neutral greys, and each layer gets a mask sheet (<name>_mask.png:
red = windsock tail, green = mask, blue = eyes) for the pell_tint shader.

    python3 tools/art/draw_hero.py [preview]    -> assets/sprites/hero_*/ (or a preview sheet)
    then python3 tools/art/make_spriteframes.py
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import tempfile
from contextlib import contextmanager

from PIL import Image

from paint import SPRITES, write_sheet

W, H = 256, 320            # design units: 2x the 128x160 frame
FW, FH = 128, 160
SS = 4                     # frames are rendered at 4x (512x640) and scaled down
DY = 3                     # moves the drawing down so the feet stand where Pell's did
GROUND_Y = 308 + DY        # the ground line (design units): grounded frames stand their lowest boot sole on it
HEAD_SCALE = 0.88          # the hood and mask, smaller than the old chibi head (scaled about the neck)
INK = "#14151d"
LINE = 2.6                 # outer outline
FINE = 1.3                 # inner detail lines
RIM = "#9cc3da"            # cool rim light

# Cloth (hood, cloak, robe, sleeves, legs) is painted in neutral greys and coloured in game with the
# chosen clothing colour (Looks.CLOTH_COLORS; each class's own colour by default). The greys keep the
# designed shade steps: base 0.5, shadow x0.71, deep x0.5, light x1.38 (pell_tint.gdshader multiplies).
CLOTH = dict(deep="#404040", shadow="#5b5b5b", base="#808080", light="#b0b0b0")
CLOTH_RIM = "#bababa"
NAVY = MOSS = PLUM = INDIGO = CLOTH
RED = dict(deep="#3e1620", shadow="#5c222d", base="#82323d", light="#a84a55")
PALE = dict(deep="#8e96a8", shadow="#b3bbca", base="#d8dde7", light="#f2f4f8")
STEEL = dict(deep="#323946", shadow="#4a5260", base="#6b7584", light="#9aa5b3", spec="#e4ebf2")
BRASS = dict(deep="#7a5a26", shadow="#a27b37", base="#cca253", light="#f0d283")
LEATHER = dict(deep="#24170f", shadow="#33231a", base="#4a3426", light="#6a4c37")
TAN = dict(deep="#3a2618", shadow="#563a25", base="#77533a", light="#9a7151")
CRYSTAL = dict(deep="#3f8fb0", shadow="#62b4d0", base="#9fe0f0", light="#e6fbff")
KITE_GOLD = dict(deep="#c9792a", shadow="#e39a3c", base="#f6bf55", light="#ffe39a")
# Tinted regions, in neutral greys (keep in step with the references in assets/shaders/pell_tint.gdshader:
# hair 0.722, skin 0.878, eyes 0.57). The first colours in Looks give back the designed look.
MASK_N = dict(deep="#a6a6a6", shadow="#c4c4c4", base="#e0e0e0", light="#f5f5f5")
TAIL_N = dict(deep="#5c5c5c", shadow="#808080", base="#b8b8b8", light="#ebebeb")
TAIL_RIM = "#d6d6d6"
EYE_N = "#262626"
CHANNEL = {"hair": "#ff0000", "skin": "#00ff00", "eyes": "#0000ff"}  # mask sheet RGB; cloth goes in its alpha

# Hand centres (design units, in the arm's own frame); draw_worn mounts gloves and weapons on them.
HAND_B = {"wanderer": (91, 227), "blade": (91, 227), "wind": (91, 231), "thief": (83, 210), "ink": (90, 246)}
HAND_F = {"wanderer": (171, 211), "blade": (197, 175), "wind": (197, 199), "thief": (166, 218), "ink": (197, 199)}
# Where each weapon points from the hand (degrees, 90 = down): swords and daggers hang, bows and pens stand up.
WEAPON_ANGLE = {"wanderer": 90, "blade": 90, "wind": -90, "thief": 90, "ink": -90}
# Climbing (seen from behind) the weapon is slung across the back: the grip sits here, turned this much.
SLING_AT = {"wanderer": (146, 190), "blade": (146, 186), "wind": (122, 212), "thief": (144, 196), "ink": (118, 196)}
SLING_TURN = {"wanderer": 38, "blade": 38, "wind": 40, "thief": 45, "ink": 36}

# Pivots of the rig's groups (design units).
PIVOT = {"legB": (113, 252), "legF": (135, 252), "torso": (124, 252), "armB": (100, 184),
         "armF": (148, 182), "head": (124, 168), "cape": (124, 168), "tail": (90, 76)}


class Fig:
    """The drawing of one look as (group, svg) pieces in z order, in one mode: "color", "mask" (tinted
    regions in red, green and blue) or "cloth" (cloth in white)."""

    def __init__(self, mode: str):
        self.mode, self.defs, self.items, self.n, self.group = mode, [], [], 0, "torso"
        self.hand = ("armB", (90, 226))


F = Fig("color")


@contextmanager
def g(name: str):
    old = F.group
    F.group = name
    yield
    F.group = old


def put(svg: str) -> None:
    F.items.append((F.group, svg))


def mirror(d: str) -> str:
    """Mirror a path written as absolute 'x,y' pairs around the centre line x = 124."""
    out = []
    for tok in d.split():
        if "," in tok:
            x, y = tok.split(",")
            out.append(f"{248 - float(x):g},{y}")
        else:
            out.append(tok)
    return " ".join(out)


def chan(region) -> str:
    """The flat colour a region is drawn with in the mask modes."""
    if F.mode == "cloth":
        return "#fff" if region == "cloth" else "#000"
    if F.mode.startswith("pat"):
        return "#000"
    return CHANNEL.get(region, "#000") if region else "#000"


def _outline(d: str, line: float) -> str:
    return (f'<path d="{d}" fill="none" stroke="{INK if F.mode == "color" else "#000"}" stroke-width="{line}" '
            'stroke-linejoin="round" stroke-linecap="round"/>')


def part(d, pal, shift=(5, 4), rim=True, line=LINE, extra="", spec=None, region=None, rimc=None):
    """A filled path with banded cel shading, a rim light and an outline."""
    if pal is CLOTH:
        region, rimc = "cloth", CLOTH_RIM
    if F.mode.startswith("pat"):
        put(f'<path d="{d}" fill="{"url(#pat)" if region == "cloth" else "#000"}"/>' + _outline(d, line))
        return
    if F.mode != "color":
        put(f'<path d="{d}" fill="{chan(region)}"/>' + _outline(d, line))
        return
    F.n += 1
    cid = f"c{F.n}"
    F.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
    sx, sy = shift
    layers = [f'<path d="{d}" fill="{rimc or (RIM if rim else pal["deep"])}"/>',
              f'<path d="{d}" fill="{pal["deep"]}" transform="translate(-1.6,-0.6)"/>',
              f'<path d="{d}" fill="{pal["shadow"]}" transform="translate({-sx * .45:.2f},{-sy * .45:.2f})"/>',
              f'<path d="{d}" fill="{pal["base"]}" transform="translate({-sx:.2f},{-sy:.2f})"/>']
    if spec:
        layers.append(spec)
    put(f'<g clip-path="url(#{cid})">{"".join(layers)}{extra}</g>' + _outline(d, line))


def detail(d, color=INK, width=FINE, fill="none", region=None):
    if F.mode != "color":
        c = chan(region)
        color, fill = c, (c if fill != "none" else "none")
    put(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width}" '
        'stroke-linejoin="round" stroke-linecap="round"/>')


def flat(d, color, region=None):
    if F.mode != "color":
        color = chan(region)
    put(f'<path d="{d}" fill="{color}"/>')


def raw(s: str, glow: bool = False) -> None:
    """Literal SVG. In mask mode a glow is left out and anything else is drawn black."""
    if F.mode != "color":
        if glow:
            return
        s = re.sub(r'(fill|stroke)="#[0-9a-fA-F]+"', r'\1="#000"', s)
    put(s)


def stroke_part(d, wood, width):
    """A long thin piece (bow limb, staff) drawn as an outlined stroke with a lit edge."""
    detail(d, INK, width + LINE * 2)
    detail(d, wood["shadow"], width)
    if F.mode == "color":
        put(f'<path d="{d}" fill="none" stroke="{wood["light"]}" stroke-width="{width * .4:.2f}" '
            f'stroke-linecap="round" transform="translate(-{width * .25:.2f},-{width * .2:.2f})"/>')


def thread_here(group: str, point: tuple) -> None:
    """Marks where the kite's thread is drawn; it runs from the kite to `point` on `group`."""
    F.hand = (group, point)
    F.items.append(("thread", None))


# ---------------------------------------------------------------- shared pieces

def kite_glow():
    F.defs.append('<radialGradient id="glow"><stop offset="0" stop-color="#ffd27a" stop-opacity=".55"/>'
                  '<stop offset=".45" stop-color="#ffc35c" stop-opacity=".18"/>'
                  '<stop offset="1" stop-color="#ffc35c" stop-opacity="0"/></radialGradient>')
    with g("kite"):
        raw('<circle cx="38" cy="30" r="32" fill="url(#glow)"/>', glow=True)


def kite():
    with g("kite"):
        raw('<g transform="rotate(-14 38 30)">')
        part("M 38,8 L 53,28 L 38,52 L 23,28 Z", KITE_GOLD, shift=(5, 5), rim=False,
             spec='<path d="M 38,8 L 23,28 L 38,28 Z" fill="#ffe7a4"/>')
        detail("M 38,9 L 38,51 M 24,28 L 52,28", "#a8601f", 1.1)
        raw('</g>')
        detail("M 34,50 C 28,58 22,52 16,58 C 11,63 7,60 4,64", INK, 1.2)
        for x, y in ((27, 55), (17, 57), (8, 62)):
            detail(f"M {x},{y} L {x - 4},{y - 3} L {x - 4},{y + 3} Z M {x},{y} L {x + 4},{y - 3} L {x + 4},{y + 3} Z",
                   INK, 0.9, "#f4c25f")
        for x, y, r in ((14, 16, 1.4), (62, 12, 1.1), (60, 46, 1.2), (12, 40, 0.9)):
            raw(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffe7a8" opacity=".9"/>', glow=True)


TAILS = {  # tail style id (Looks.STYLES) -> path of the windsock and its ring strokes
    "spiky": ("M 88,68 C 74,62 56,66 42,76 C 34,82 26,82 22,86 C 18,92 22,100 30,99 "
              "C 44,98 56,92 70,96 C 76,98 80,100 84,102 Z",
              "M 62,66 C 58,76 58,86 62,94 M 44,74 C 40,82 40,90 44,98"),
    "neat": ("M 88,70 C 78,66 66,70 58,78 C 52,84 46,86 42,90 C 40,96 46,100 52,98 "
             "C 62,96 72,96 84,102 Z",
             "M 66,72 C 63,80 63,88 66,96"),
    "ponytail": ("M 88,66 C 72,56 50,60 34,70 C 24,76 14,76 8,80 C 4,88 10,96 18,95 "
                 "C 36,94 54,88 70,94 C 76,96 80,100 84,102 Z",
                 "M 64,62 C 60,72 60,84 64,92 M 44,66 C 40,76 40,86 44,94 M 26,74 C 23,80 23,88 26,94"),
    "long": ("M 84,70 C 70,72 56,84 48,98 C 40,110 32,118 24,122 C 16,128 22,138 32,134 "
             "C 44,128 52,118 62,108 C 70,100 78,96 86,94 Z",
             "M 60,82 C 63,88 66,94 68,100 M 42,104 C 45,110 48,116 50,122"),
}
OPENING = ("M 124,74 C 150,74 162,96 160,120 C 158,144 142,158 124,158 "
           "C 106,158 90,144 88,120 C 86,96 98,74 124,74 Z")
HEADS = {  # head shape id (Looks.HEADS) -> (hood, mask); every mask fits the same opening
    "oval": ("M 124,50 C 158,50 178,78 178,110 C 178,140 160,164 124,166 "
             "C 88,164 70,140 70,110 C 70,78 90,50 124,50 Z",
             "M 124,82 C 145,82 153,99 152,118 C 151,137 139,149 124,154 "
             "C 109,149 97,137 96,118 C 95,99 103,82 124,82 Z"),
    "round": ("M 124,47 C 162,47 182,76 182,110 C 182,144 160,167 124,168 "
              "C 88,167 66,144 66,110 C 66,76 86,47 124,47 Z",
              "M 124,82 C 146,82 155,98 155,118 C 155,138 142,152 124,152 "
              "C 106,152 93,138 93,118 C 93,98 102,82 124,82 Z"),
    "cowl": ("M 124,40 C 138,52 178,70 178,110 C 178,140 160,164 124,166 "
             "C 88,164 70,140 70,110 C 70,70 110,52 124,40 Z",
             "M 124,82 C 144,82 152,98 152,116 C 152,134 141,149 124,158 "
             "C 107,149 96,134 96,116 C 96,98 104,82 124,82 Z"),
    "broad": ("M 124,56 C 166,56 185,80 185,112 C 185,142 162,165 124,166 "
              "C 86,165 63,142 63,112 C 63,80 82,56 124,56 Z",
              "M 124,84 C 148,84 157,100 157,116 C 157,134 148,146 136,150 L 112,150 "
              "C 100,146 91,134 91,116 C 91,100 100,84 124,84 Z"),
}
EYES = {  # the viewer's-right eye; the other is its mirror. Every shape has a hard, slanted upper lid
    # (low at the nose, high at the temple), so the mask always looks out with a frown.
    "stern": "M 131,115 L 149,106 C 150,114 146,121 139,121 C 133,121 130,118 131,115 Z",
    "calm": "M 131,114 L 148,108 C 148,116 143,120 137,120 C 132,120 130,117 131,114 Z",
    "slit": "M 130,116 L 150,108 C 149,113 145,116 139,117 C 134,117 130,117 130,116 Z",
    "round": "M 131,113 L 147,108 C 148,112 147,118 143,121 C 138,124 132,121 131,116 Z",
}
# Where each eye shape's small highlight sits (design units, viewer's-right eye).
GLINT = {"stern": (139.5, 116.5), "calm": (138.5, 115.5), "slit": (140.5, 113.0), "round": (140.0, 116.0)}
RIM_BAND = ("M 86,114 C 85,86 102,68 124,68 C 146,68 163,86 162,114 "
            "L 155,114 C 155,92 142,78 124,78 C 106,78 93,92 93,114 Z")
RIM_THIN = ("M 88,114 C 87,88 103,71 124,71 C 145,71 161,88 160,114 "
            "L 156,114 C 156,92 143,76 124,76 C 105,76 92,92 92,114 Z")


def tail(style: str):
    d, rings = TAILS[style]
    with g("tail"):
        part(d, TAIL_N, shift=(3, 4), region="hair", rimc=TAIL_RIM)
        if F.mode == "color":
            put(f'<g clip-path="url(#c{F.n})"><path d="{rings}" fill="none" stroke="#e6ebf2" stroke-width="4.4"/></g>')
        else:
            detail(rings, width=4.4)  # the pale rings are not tinted


def head_shape(shape: str):
    """The head layer: hood, the dark opening, the mask and its painted kite mark."""
    hood, mask = HEADS[shape]
    with g("head"):
        part(hood, CLOTH, shift=(12, 10),
             spec=f'<path d="M 84,96 C 86,74 102,60 120,57" fill="none" stroke="{CLOTH["light"]}" '
                  'stroke-width="3" stroke-linecap="round" opacity=".9"/>')
        flat(OPENING, "#0b0c12")
        detail(OPENING, INK, FINE)
        part(mask, MASK_N, shift=(6, 6), rim=False, region="skin",
             spec=f'<path d="M 103,104 C 105,94 112,88 120,87" fill="none" stroke="{MASK_N["light"]}" '
                  'stroke-width="3" stroke-linecap="round"/>')
    with g("head_back"):  # the same hood seen from behind (climbing): no opening, a seam down the middle
        part(hood, CLOTH, shift=(-10, 10),
             spec=f'<path d="M 162,96 C 160,74 146,60 128,57" fill="none" stroke="{CLOTH["light"]}" '
                  'stroke-width="3" stroke-linecap="round" opacity=".9"/>',
             extra=f'<path d="M 124,58 C 121,92 121,128 124,164" fill="none" stroke="{CLOTH["deep"]}" '
                   'stroke-width="2.2" stroke-linecap="round"/>'
                   f'<path d="M 92,138 C 104,154 144,154 156,138" fill="none" stroke="{CLOTH["shadow"]}" '
                   'stroke-width="3" stroke-linecap="round"/>')


FACE_WRAP = "M 88,124 C 104,131 144,131 160,124 C 158,146 142,158 124,158 C 106,158 90,146 88,124 Z"


def head(cloth, eyes="stern", rim=None, face_wrap=False):
    """A class's touches on the head, drawn over the head layer: eyes, a helm rim, a face wrap."""
    with g("acc"):
        if face_wrap:
            part(FACE_WRAP, CLOTH, shift=(4, 5),
                 extra=f'<path d="M 100,136 C 114,142 134,142 148,136 M 108,147 C 118,151 130,151 140,147" '
                       f'fill="none" stroke="{CLOTH["deep"]}" stroke-width="1.6"/>')
        for d in (EYES[eyes], mirror(EYES[eyes])):
            flat(d, EYE_N, region="eyes")
            detail(d, INK, FINE)
        gx, gy = GLINT[eyes]
        for cx in (gx, 248 - gx - 2):
            raw(f'<ellipse cx="{cx}" cy="{gy}" rx="1.3" ry="1.1" fill="#f4f6fa"/>')
    with g("helm"):
        if rim == "steel":
            part(RIM_BAND, STEEL, shift=(4, 4),
                 spec=f'<path d="M 92,96 C 96,84 106,74 118,72" fill="none" stroke="{STEEL["spec"]}" '
                      'stroke-width="1.6" stroke-linecap="round"/>')
            for x, y in ((96, 92), (124, 73), (152, 92)):
                raw(f'<circle cx="{x}" cy="{y}" r="1.8" fill="{BRASS["light"]}" stroke="{BRASS["deep"]}" stroke-width=".8"/>')
        elif rim == "brass":
            part(RIM_THIN, BRASS, shift=(3, 3), line=FINE * 1.6)
        elif rim:
            part(RIM_THIN, rim, shift=(3, 3), line=FINE * 1.6)


# Mask markings (Looks.MARKS): painted over the mask in its own layer, in a grey the pell_tint shader turns
# into the mask colour (the "skin" channel) or, when a marking colour is chosen, into that colour. "kite" is
# the diamond every hero had before markings could be chosen; "none" has no layer at all.
MARK_GREY = "#5e5e5e"
MARKS = {
    "kite": [("detail", "M 124,92 L 127,97 L 124,103 L 121,97 Z", "#9a9a9a", 1.0, "#c4c4c4")],
    "stripe": [("flat", "M 136,86 L 144,86 L 146,148 L 138,148 Z")],
    "slashes": [("line", "M 102,124 L 113,141", 3.4), ("line", "M 109,122 L 120,139", 3.4),
                ("line", "M 116,121 L 125,135", 2.6)],
    "crescent": [("flat", "M 128,87 C 120,86 115,92 116,99 C 117,105 123,108 129,106 "
                          "C 124,104 121,100 122,96 C 123,92 126,89 128,87 Z")],
    "tears": [("line", "M 140,123 L 139,141", 2.4), ("line", "M 108,123 L 109,141", 2.4),
              ("flat", "M 139,140 C 136,144 137,148 139,148 C 141,148 142,144 139,140 Z"),
              ("flat", "M 109,140 C 106,144 107,148 109,148 C 111,148 112,144 109,140 Z")],
    "fangs": [("line", "M 106,138 L 110,145 L 114,138 L 118,145 L 122,138 L 126,145 L 130,138 L 134,145 "
                       "L 138,138 L 142,145", 2.2)],
    "rune": [("ring", 124, 96, 6.5), ("line", "M 124,88 L 124,104", 1.8), ("line", "M 118,96 L 130,96", 1.4)],
}


def marks(style: str):
    with g("marks"):
        for kind, *a in MARKS[style]:
            if kind == "detail":
                detail(a[0], a[1], a[2], a[3], region="skin")
            elif kind == "flat":
                flat(a[0], MARK_GREY, region="skin")
            elif kind == "line":
                detail(a[0], MARK_GREY, a[1], region="skin")
            elif kind == "ring":
                x, y, r = a
                detail(f"M {x - r},{y} A {r},{r} 0 1 0 {x + r},{y} A {r},{r} 0 1 0 {x - r},{y} Z", MARK_GREY, 1.8,
                       region="skin")


BONE = dict(deep="#6e6458", shadow="#9a8f80", base="#cfc4b2", light="#f2ead8")
HORN = ("M 92,74 C 84,62 78,48 70,30 C 86,38 98,52 106,66 Z")


def accessory(kind: str):
    """An accessory over the hood: horns and the feather sit on the hood (hidden under a worn hat), the
    talisman hangs at the chin (front only), the scarf wraps the neck. Feather and scarf take the windsock
    colour; horns and the talisman keep their own."""
    if kind == "horns":
        with g("acc_head"):
            for d in (HORN, mirror(HORN)):
                part(d, BONE, shift=(3, 3), rim=False,
                     extra=f'<path d="M 74,36 C 80,42 84,48 88,54" fill="none" stroke="{BONE["shadow"]}" stroke-width="2.4"/>'
                     if d == HORN else "")
    elif kind == "feather":
        with g("acc_head"):
            vane = "M 86,90 C 70,82 56,64 50,40 C 62,46 76,60 84,74 C 86,80 88,86 86,90 Z"
            part(vane, TAIL_N, shift=(3, 3), region="hair", rimc=TAIL_RIM)
            detail("M 88,94 C 78,78 64,60 52,42", INK, FINE)
            detail("M 66,62 L 58,60 M 72,70 L 64,70 M 76,78 L 70,80", INK, FINE * 0.8)
    elif kind == "talisman":
        with g("acc_front"):
            detail("M 116,158 C 118,168 122,172 124,174 C 126,172 130,168 132,158", INK, 1.6)
            part("M 124,172 C 131,172 135,177 135,183 C 135,189 130,193 124,193 C 118,193 113,189 113,183 "
                 "C 113,177 117,172 124,172 Z", BRASS, shift=(3, 3), rim=False)
            detail("M 124,177 L 128,183 L 124,189 L 120,183 Z", BRASS["deep"], 1.2)
    elif kind == "scarf":
        with g("acc_neck"):
            part("M 98,166 C 104,162 110,174 98,178 C 88,184 74,190 62,198 C 58,192 60,186 66,184 "
                 "C 76,180 88,174 98,166 Z", TAIL_N, shift=(3, 3), region="hair", rimc=TAIL_RIM)
            part("M 94,160 C 110,170 138,170 154,160 L 156,173 C 138,184 110,184 92,173 Z", TAIL_N, shift=(3, 4),
                 region="hair", rimc=TAIL_RIM,
                 extra=f'<path d="M 100,170 C 114,176 134,176 148,170" fill="none" stroke="{TAIL_N["deep"]}" stroke-width="1.6"/>')


ACCESSORIES = ("horns", "feather", "talisman", "scarf")
# Cloak patterns (Looks.PATTERNS): white on black, drawn into a class body layer's cloth only and saved as
# the R, G and B channels of hero_body_<class>_pattern.png. Patterns are in the drawing's own units, so they
# move with the cape and tunic.
PATTERNS = {
    "stripes": '<pattern id="pat" patternUnits="userSpaceOnUse" width="16" height="16" patternTransform="rotate(35)">'
               '<rect width="6" height="16" fill="#fff"/></pattern>',
    "diamonds": '<pattern id="pat" patternUnits="userSpaceOnUse" width="20" height="26">'
                '<path d="M 10,2 L 18,13 L 10,24 L 2,13 Z" fill="#fff"/></pattern>',
    "sparks": '<pattern id="pat" patternUnits="userSpaceOnUse" width="22" height="22">'
              '<path d="M 11,3 L 12.8,9.2 L 19,11 L 12.8,12.8 L 11,19 L 9.2,12.8 L 3,11 L 9.2,9.2 Z" fill="#fff"/></pattern>',
}


BOOT = "M 120,290 L 120,308 L 94,308 C 96,302 100,300 104,298 L 105,290 Z"
LEG = "M 106,252 L 120,252 L 120,296 L 106,296 Z"


def legs(cloth, boot, boot_spec=None):
    with g("legB"):
        part(LEG, cloth, shift=(4, 2), rim=False)
        part(BOOT, boot, shift=(4, 3), rim=False, spec=boot_spec)
    with g("legF"):
        part(mirror(LEG), cloth, shift=(4, 2))
        part(mirror(BOOT), boot, shift=(4, 3))


CAPE = ("M 96,166 C 80,176 60,200 44,236 C 40,246 34,254 26,260 C 38,262 46,258 52,254 "
        "C 52,264 54,272 62,276 C 64,268 70,262 76,260 C 78,270 84,278 94,280 "
        "C 94,272 100,266 108,266 L 150,268 C 156,268 162,272 166,278 "
        "C 170,268 170,256 166,246 C 162,218 160,190 152,166 Z")


def cape(cloth):
    with g("cape"):
        part(CAPE, cloth, shift=(10, 6),
             extra='<path d="M 70,214 C 64,234 60,250 62,270 M 90,206 C 86,232 84,252 86,272" '
                   f'fill="none" stroke="{cloth["deep"]}" stroke-width="3" stroke-linecap="round"/>')


BACK_CAPE = ("M 98,164 C 110,158 138,158 150,164 C 158,192 162,228 168,262 C 156,268 150,264 142,270 "
             "C 134,264 116,264 106,270 C 98,264 92,268 80,262 C 86,228 90,192 98,164 Z")
BACK_TUNIC = "M 96,200 L 152,200 L 158,262 C 136,266 112,266 90,262 Z"


def back_view(tunic=None, cape_len=1.0, extra=None):
    """The body seen from behind (climbing): the class's tunic under a cape hanging from the shoulders.
    `extra` draws the class's own touches on top (pauldrons, a quiver, straps, trim)."""
    with g("back"):
        if tunic:
            part(BACK_TUNIC, tunic, shift=(-6, 6), rim=False)
        cape_d = BACK_CAPE if cape_len >= 1.0 else (
            "M 98,164 C 110,158 138,158 150,164 C 156,190 158,212 160,232 C 146,238 136,234 124,240 "
            "C 112,234 102,238 88,232 C 90,212 92,190 98,164 Z")
        part(cape_d, CLOTH, shift=(-8, 6),
             extra=f'<path d="M 112,176 C 110,206 108,232 110,262 M 136,176 C 138,206 140,232 138,262" '
                   f'fill="none" stroke="{CLOTH["deep"]}" stroke-width="2.6" stroke-linecap="round"/>'
                   f'<path d="M 101,170 C 110,165 138,165 147,170" fill="none" stroke="{CLOTH["light"]}" '
                   'stroke-width="2" stroke-linecap="round"/>')
        if extra:
            extra()


def back_warrior():
    for cx in (100, 148):
        part(f"M {cx - 16},178 C {cx - 16},164 {cx + 16},164 {cx + 16},178 C {cx + 16},186 {cx - 16},186 {cx - 16},178 Z",
             STEEL, shift=(-3, 4), spec=f'<path d="M {cx - 10},172 C {cx - 4},168 {cx + 4},168 {cx + 10},172" '
                                       f'fill="none" stroke="{STEEL["spec"]}" stroke-width="1.4"/>')
    part("M 104,230 L 144,230 L 145,238 L 103,238 Z", LEATHER, shift=(2, 2), rim=False)


def back_archer():
    part("M 150,166 L 160,172 L 112,250 L 102,244 Z", LEATHER, shift=(2, 2), rim=False)   # the quiver strap
    part("M 128,178 C 134,176 146,182 148,188 L 124,244 C 118,246 110,242 108,236 Z", TAN, shift=(-4, 4),
         extra=f'<path d="M 120,196 L 138,204 M 114,214 L 132,222" stroke="{TAN["deep"]}" stroke-width="1.6"/>')
    for x, y in ((132, 172), (140, 168), (146, 176)):  # fletchings over the shoulder
        part(f"M {x},{y} L {x + 5},{y - 12} L {x + 9},{y - 2} Z", RED, shift=(1, 1), rim=False, line=FINE * 1.4)


def back_thief():
    for d in ("M 100,168 L 108,166 L 150,240 L 142,242 Z", "M 148,168 L 140,166 L 98,240 L 106,242 Z"):
        part(d, LEATHER, shift=(2, 2), rim=False, line=FINE * 1.6)
    part("M 120,198 L 128,198 L 128,206 L 120,206 Z", BRASS, shift=(1, 1), rim=False, line=FINE)


def back_mage():
    part("M 82,256 C 104,262 144,262 166,256 L 168,264 C 144,272 104,272 80,264 Z", BRASS, shift=(2, 2), rim=False)
    part("M 124,190 L 130,204 L 144,206 L 132,214 L 136,228 L 124,220 L 112,228 L 116,214 L 104,206 L 118,204 Z",
         BRASS, shift=(2, 2), rim=False, line=FINE * 1.4)


def back_wanderer():
    part("M 104,230 L 144,230 L 145,238 L 103,238 Z", LEATHER, shift=(2, 2), rim=False)


# ---------------------------------------------------------------- the classes

def wanderer():
    kite_glow()
    cape(NAVY)
    legs(NAVY, LEATHER)
    part("M 100,170 C 112,165 136,165 148,172 C 153,200 154,230 156,258 C 136,262 112,262 92,258 "
         "C 94,230 95,200 100,170 Z", TAN, shift=(9, 7),
         extra=f'<path d="M 124,172 L 124,226 M 108,240 L 106,258 M 140,240 L 142,258" fill="none" '
               f'stroke="{TAN["deep"]}" stroke-width="1.6"/>')
    part("M 96,226 C 114,229 134,229 152,226 L 153,236 C 134,239 114,239 95,236 Z", LEATHER, shift=(3, 3), rim=False)
    part("M 119,225 L 129,225 L 129,237 L 119,237 Z", BRASS, shift=(2, 2), rim=False, line=FINE)
    with g("armB"):
        part("M 98,184 C 92,198 88,210 86,222 L 99,225 C 100,212 104,200 108,190 Z", NAVY, shift=(3, 3), rim=False)
        thread_here("armB", (90, 226))
    with g("handB"):
        part("M 82,222 C 82,216 98,215 100,221 L 100,232 C 98,238 84,238 82,232 Z", LEATHER, shift=(4, 3), rim=False)
    part("M 96,166 C 108,174 140,174 152,166 C 158,176 156,188 148,192 C 132,184 116,184 100,192 "
         "C 92,188 90,176 96,166 Z", NAVY, shift=(6, 6))
    head(NAVY, "calm")
    with g("weapon"):
        part("M 168,224 L 177,224 L 179,256 L 173,266 L 168,256 Z", STEEL, shift=(0, 0),
             spec=f'<path d="M 168,224 L 172.5,224 L 173,266 L 168,256 Z" fill="{STEEL["light"]}"/>')
        part("M 162,220 C 166,218 180,218 184,220 L 184,225 C 180,227 166,227 162,225 Z", BRASS, shift=(2, 2),
             line=FINE * 1.6)
    with g("armF"):
        part("M 144,180 C 154,190 164,200 172,206 L 164,216 C 154,208 146,198 140,192 Z", NAVY, shift=(3, 4))
    with g("handF"):
        part("M 164,206 C 164,200 178,200 179,206 L 179,216 C 177,222 166,222 164,216 Z", LEATHER, shift=(4, 4))
    back_view(TAN, 0.9, back_wanderer)
    kite()


def warrior():
    kite_glow()
    cape(NAVY)
    legs(NAVY, STEEL, boot_spec='<path d="M 104,296 L 116,296" stroke="#c7d0da" stroke-width="1.4"/>')
    TASSET = "M 99,232 L 124,232 L 124,264 C 112,266 100,264 90,260 Z"
    part(TASSET, STEEL, shift=(5, 4), rim=False,
         spec='<path d="M 98,240 L 120,240" stroke="#b5c0cc" stroke-width="1.4"/>')
    part(mirror(TASSET), STEEL, shift=(5, 4))
    detail("M 96,246 C 104,248 114,249 124,249 C 134,249 144,248 152,246")
    part("M 100,172 C 112,165 136,165 148,172 C 153,194 153,214 150,232 L 98,232 C 95,214 95,194 100,172 Z",
         STEEL, shift=(9, 7),
         spec='<path d="M 104,178 C 108,173 116,171 122,171 L 122,200 C 114,196 106,192 102,186 Z" '
              f'fill="{STEEL["light"]}"/>'
              '<path d="M 105,180 C 109,176 114,174 119,174" fill="none" stroke="#e4ebf2" '
              'stroke-width="1.8" stroke-linecap="round"/>')
    detail("M 124,168 L 124,226")
    part("M 124,186 L 132,198 L 124,214 L 116,198 Z", BRASS, shift=(2.5, 2.5), rim=False, line=FINE)
    detail("M 124,187 L 124,213 M 117,198 L 131,198", BRASS["deep"], 1.0)
    part("M 96,226 C 114,229 134,229 152,226 L 153,236 C 134,239 114,239 95,236 Z", LEATHER, shift=(3, 3), rim=False)
    part("M 124,225 L 131,231 L 124,238 L 117,231 Z", BRASS, shift=(2, 2), rim=False, line=FINE)
    PAUL_LOW = "M 82,186 C 80,176 92,170 106,174 C 110,182 108,190 102,196 C 94,198 86,194 82,186 Z"
    PAUL = "M 76,178 C 74,160 92,150 110,156 C 118,166 114,180 104,188 C 94,190 82,188 76,178 Z"
    with g("armB"):
        part("M 98,184 C 92,198 88,210 86,222 L 99,225 C 100,212 104,200 108,190 Z", NAVY, shift=(3, 3), rim=False)
        thread_here("armB", (90, 226))
    with g("handB"):
        part("M 82,222 C 82,216 98,215 100,221 L 100,232 C 98,238 84,238 82,232 Z", STEEL, shift=(4, 3), rim=False)
        detail("M 83,227 L 99,227")
    with g("armB"):
        part(PAUL_LOW, STEEL, shift=(4, 4), rim=False)
        part(PAUL, STEEL, shift=(7, 6), rim=False,
             spec=f'<path d="M 80,170 C 82,160 92,155 102,156" fill="none" stroke="{STEEL["spec"]}" '
                  'stroke-width="2.2" stroke-linecap="round"/>')
        detail("M 80,176 C 88,182 98,183 106,180", BRASS["base"], 2.2)
    head(NAVY, "stern", rim="steel")
    with g("weapon"):
        part("M 187,196 L 205,196 L 204,296 L 196,308 L 188,296 Z", STEEL, shift=(0, 0),
             spec=f'<path d="M 187,196 L 196,196 L 196,308 L 188,296 Z" fill="{STEEL["light"]}"/>'
                  f'<path d="M 196,196 L 205,196 L 204,296 L 196,308 Z" fill="{STEEL["base"]}"/>'
                  '<path d="M 190,200 L 190,292" stroke="#eef3f8" stroke-width="1.6" stroke-linecap="round"/>')
        detail("M 196,202 L 196,288", STEEL["deep"], 1.4)
        part("M 172,189 C 182,186 210,186 220,189 L 222,197 C 210,200 182,200 170,197 Z", BRASS, shift=(3, 3))
        part("M 192,166 L 200,166 L 200,189 L 192,189 Z", LEATHER, shift=(2, 0), rim=False)
        part("M 196,146 L 204,156 L 196,167 L 188,156 Z", BRASS, shift=(3, 3), line=FINE * 1.6)
    with g("armF"):
        part("M 144,182 C 158,178 172,172 186,170 L 189,184 C 174,186 160,192 150,198 Z", NAVY, shift=(3, 4))
        part("M 160,176 C 168,173 176,171 184,170 L 186,184 C 178,185 170,188 163,191 Z", STEEL, shift=(3, 3),
             line=FINE * 1.6)
    with g("handF"):
        part("M 186,168 C 186,162 206,162 208,168 L 208,182 C 206,188 188,188 186,182 Z", STEEL, shift=(4, 4))
        detail("M 187,174 L 207,174 M 187,179 L 207,179")
    with g("armF"):
        part(mirror(PAUL_LOW), STEEL, shift=(4, 4))
        part(mirror(PAUL), STEEL, shift=(7, 6),
             spec=f'<path d="M 140,160 C 146,156 154,156 160,160" fill="none" stroke="{STEEL["light"]}" '
                  'stroke-width="2.2" stroke-linecap="round"/>')
        detail(mirror("M 80,176 C 88,182 98,183 106,180"), BRASS["base"], 2.2)
    back_view(STEEL, 1.0, back_warrior)
    kite()


def archer():
    kite_glow()
    with g("cape"):
        for d in ("M 70,150 C 64,140 64,130 68,122 C 74,128 76,138 74,150 Z",
                  "M 78,146 C 74,136 76,126 82,120 C 86,128 86,138 82,148 Z",
                  "M 64,156 C 56,148 54,140 56,132 C 63,136 66,146 66,156 Z"):
            part(d, PALE, shift=(2, 2), line=FINE * 1.6)
        detail("M 72,150 L 78,162 M 80,148 L 84,162 M 66,156 L 74,166", "#6a4c37", 1.6)
        part("M 68,156 L 86,150 L 108,236 L 92,242 Z", TAN, shift=(4, 3),
             extra=f'<path d="M 72,170 L 90,164 M 86,222 L 102,216" stroke="{TAN["deep"]}" stroke-width="2.4"/>')
    legs(MOSS, TAN)
    with g("legB"):
        detail("M 104,292 L 120,292", TAN["deep"], 1.6)
    with g("legF"):
        detail("M 128,292 L 144,292", TAN["deep"], 1.6)
    part("M 100,196 L 148,196 L 154,254 C 134,258 114,258 94,254 Z", TAN, shift=(6, 5),
         extra=f'<path d="M 124,200 L 124,254" stroke="{TAN["deep"]}" stroke-width="1.6"/>')
    part("M 96,234 C 114,237 134,237 152,234 L 153,243 C 134,246 114,246 95,243 Z", LEATHER, shift=(3, 3), rim=False)
    part("M 120,232 L 128,232 L 128,245 L 120,245 Z", BRASS, shift=(2, 2), rim=False, line=FINE)
    with g("armB"):
        part("M 96,200 C 92,210 88,218 86,226 L 99,229 C 100,220 102,212 106,204 Z", MOSS, shift=(3, 3), rim=False)
        part("M 88,216 L 102,219 L 99,229 L 86,226 Z", TAN, shift=(2, 2), line=FINE * 1.6)
        thread_here("armB", (90, 230))
    with g("handB"):
        part("M 82,226 C 82,220 98,219 100,225 L 100,236 C 98,242 84,242 82,236 Z", TAN, shift=(4, 3), rim=False)
    CAPELET = ("M 96,160 C 84,170 76,190 80,210 C 90,218 100,214 110,220 C 116,214 120,214 124,222 "
               "C 128,214 132,214 138,220 C 148,214 158,218 168,210 C 172,190 164,170 152,160 Z")
    part(CAPELET, MOSS, shift=(9, 7),
         extra=f'<path d="M 96,184 C 98,196 100,206 104,214 M 152,184 C 150,196 148,206 144,214" fill="none" '
               f'stroke="{MOSS["deep"]}" stroke-width="2.4" stroke-linecap="round"/>')
    part("M 114,160 C 120,164 128,164 134,160 L 132,172 C 128,174 120,174 116,172 Z", BRASS, shift=(2, 2), line=FINE)
    head(MOSS, "calm", rim=TAN)
    with g("weapon"):
        detail("M 183,116 L 183,288", "#e9e2cf", 1.1)
    with g("armF"):
        part("M 150,198 C 164,196 178,194 190,193 L 191,207 C 178,209 164,212 152,214 Z", MOSS, shift=(3, 4))
        part("M 168,195 L 186,193 L 187,207 L 170,210 Z", TAN, shift=(2, 2), line=FINE * 1.6)
    with g("weapon"):
        stroke_part("M 184,112 C 204,128 212,160 199,194", TAN, 4.6)
        stroke_part("M 199,208 C 212,242 204,274 184,292", TAN, 4.6)
        detail("M 184,112 C 180,110 178,114 180,118 M 184,292 C 180,294 178,290 180,286", INK, 2.4)
        part("M 194,190 L 204,190 L 204,212 L 194,212 Z", LEATHER, shift=(2, 2), rim=False)
    with g("handF"):
        part("M 188,192 C 188,186 206,186 207,192 L 207,206 C 205,212 189,212 188,206 Z", TAN, shift=(4, 4))
        detail("M 189,198 L 206,198")
    back_view(TAN, 1.0, back_archer)
    kite()


def thief():
    kite_glow()
    with g("cape"):
        part("M 104,178 C 90,192 74,204 58,218 C 50,224 42,226 36,226 C 30,228 30,236 38,238 "
             "C 48,238 58,232 66,226 C 80,214 94,204 106,192 Z", RED, shift=(4, 4))
        part("M 104,164 C 86,168 66,170 46,180 C 36,186 28,186 20,184 C 12,184 12,194 20,196 "
             "C 32,198 44,194 54,190 C 72,184 88,182 104,180 Z", RED, shift=(4, 4),
             extra=f'<path d="M 34,190 C 48,188 62,182 76,178" fill="none" stroke="{RED["deep"]}" stroke-width="1.6"/>')
    SHOE = "M 113,290 L 113,308 L 88,308 C 92,303 96,300 99,296 L 99,290 Z"
    LEG_T = "M 104,250 L 118,250 L 113,296 L 99,296 Z"
    WRAPS = "M 100,266 L 118,270 M 100,280 L 117,284"
    with g("legB"):
        part(LEG_T, PLUM, shift=(4, 2), rim=False,
             extra=f'<path d="{WRAPS}" stroke="{PLUM["light"]}" stroke-width="1.6"/>')
        part(SHOE, LEATHER, shift=(3, 3), rim=False)
    with g("legF"):
        part(mirror(LEG_T), PLUM, shift=(4, 2))
        detail(mirror(WRAPS), PLUM["light"], 1.6, region="cloth")
        part(mirror(SHOE), LEATHER, shift=(3, 3), rim=False)
    part("M 100,230 L 148,230 L 158,258 L 138,252 L 124,264 L 110,252 L 90,258 Z", PLUM, shift=(6, 5))
    part("M 104,168 C 116,164 132,164 144,168 L 148,236 L 100,236 Z", PLUM, shift=(8, 6),
         extra=f'<path d="M 110,176 C 112,198 112,218 110,232" fill="none" stroke="{PLUM["light"]}" stroke-width="1.6"/>')
    part("M 104,170 L 112,168 L 148,224 L 140,230 Z", LEATHER, shift=(2, 2), rim=False, line=FINE * 1.6)
    part("M 98,228 C 114,231 134,231 150,228 L 151,238 C 134,241 114,241 97,238 Z", LEATHER, shift=(3, 3), rim=False)
    for x in (102, 136):
        part(f"M {x},236 L {x + 12},236 L {x + 12},248 C {x + 8},251 {x + 4},251 {x},248 Z", TAN,
             shift=(3, 3), rim=False, line=FINE * 1.6)
    thread_here("torso", (122, 234))
    raw(f'<circle cx="122" cy="234" r="2.4" fill="#f3d48a" stroke="{INK}" stroke-width="{FINE}"/>')
    with g("armB"):
        part("M 102,176 C 94,188 88,198 82,206 L 92,214 C 98,204 104,194 108,184 Z", PLUM, shift=(3, 3), rim=False)
    with g("weaponB"):
        part("M 73,200 L 86,204 L 57,166 Z", STEEL, shift=(0, 0),
             spec=f'<path d="M 73,200 L 79.5,202 L 57,166 Z" fill="{STEEL["light"]}"/>'
                  '<path d="M 74,197 L 61,173" stroke="#eef3f8" stroke-width="1.3" stroke-linecap="round"/>')
        part("M 72,198 L 88,206 L 86,210 L 70,202 Z", BRASS, shift=(2, 2), line=FINE * 1.6)
    with g("handB"):
        part("M 76,204 C 78,198 92,200 92,206 L 90,216 C 86,222 74,220 74,214 Z", LEATHER, shift=(4, 3), rim=False)

    part("M 94,158 C 110,166 138,166 154,158 L 156,172 C 138,180 110,180 92,172 Z", RED, shift=(4, 4))
    head(PLUM, "slit", face_wrap=True)
    with g("armF"):
        part("M 144,176 C 154,190 162,204 168,214 L 158,222 C 150,210 144,198 140,188 Z", PLUM, shift=(3, 4))
    with g("weapon"):
        part("M 163,230 L 173,230 L 176,262 L 168,272 L 164,262 Z", STEEL, shift=(0, 0),
             spec=f'<path d="M 163,230 L 168,230 L 168,272 L 164,262 Z" fill="{STEEL["light"]}"/>'
                  '<path d="M 165.5,236 L 166.5,260" stroke="#eef3f8" stroke-width="1.4" stroke-linecap="round"/>')
        part("M 156,226 C 162,224 176,224 182,226 L 182,231 C 176,233 162,233 156,231 Z", BRASS, shift=(2, 2),
             line=FINE * 1.6)
    with g("handF"):
        part("M 158,212 C 158,206 174,206 175,212 L 175,224 C 173,230 160,230 158,224 Z", LEATHER, shift=(4, 4))
    with g("weapon"):
        part("M 164,204 L 170,204 L 170,208 L 164,208 Z", LEATHER, shift=(1, 1), rim=False, line=FINE)
    back_view(LEATHER, 0.5, back_thief)
    kite()


def mage():
    kite_glow()
    with g("legB"):
        part("M 116,296 L 116,308 L 96,308 C 100,302 104,300 106,296 Z", LEATHER, shift=(3, 3), rim=False)
    with g("legF"):
        part(mirror("M 116,296 L 116,308 L 96,308 C 100,302 104,300 106,296 Z"), LEATHER, shift=(3, 3), rim=False)
    ROBE = ("M 98,166 C 112,160 136,160 150,166 C 160,200 170,248 178,292 "
            "C 160,298 88,298 70,292 C 78,248 88,200 98,166 Z")
    part(ROBE, INDIGO, shift=(12, 6),
         extra=f'<path d="M 108,200 C 104,240 98,270 94,296 M 140,200 C 146,240 152,270 156,296" fill="none" '
               f'stroke="{INDIGO["deep"]}" stroke-width="2.6" stroke-linecap="round"/>'
               f'<path d="M 94,206 C 88,240 82,270 78,294" fill="none" stroke="{INDIGO["light"]}" '
               'stroke-width="1.8" stroke-linecap="round"/>')
    detail("M 124,170 L 124,294", INK, 5.2)
    detail("M 124,170 L 124,294", BRASS["base"], 2.4)
    detail("M 72,286 C 96,294 152,294 176,286", INK, 5.2)
    detail("M 72,286 C 96,294 152,294 176,286", BRASS["base"], 2.4)
    part("M 124,234 L 130,244 L 124,256 L 118,244 Z", BRASS, shift=(2, 2), rim=False, line=FINE)
    part("M 100,224 C 116,228 132,228 148,224 L 149,233 C 132,236 116,236 99,233 Z", BRASS, shift=(3, 3), rim=False,
         line=FINE * 1.6)
    with g("armB"):
        part("M 98,176 C 86,196 76,220 72,240 C 82,246 98,246 108,240 C 106,220 106,200 106,184 Z",
             INDIGO, shift=(5, 5), rim=False,
             extra=f'<path d="M 74,236 C 84,242 98,242 106,236" fill="none" stroke="{BRASS["base"]}" stroke-width="2.4"/>')
        thread_here("armB", (90, 246))
    with g("handB"):
        part("M 84,242 C 84,238 96,238 97,242 L 97,250 C 95,255 86,255 84,250 Z", INDIGO, shift=(3, 3), rim=False)
    part("M 92,160 C 100,172 148,172 156,160 C 166,176 162,194 150,198 C 132,190 116,190 98,198 "
         "C 86,194 82,176 92,160 Z", INDIGO, shift=(8, 7),
         extra=f'<path d="M 98,196 C 116,188 132,188 150,196" fill="none" stroke="{BRASS["base"]}" stroke-width="2.6"/>')
    head(INDIGO, "round", rim="brass")
    with g("weapon"):
        F.defs.append('<radialGradient id="cglow"><stop offset="0" stop-color="#bff1ff" stop-opacity=".6"/>'
                      '<stop offset=".5" stop-color="#8fdcf2" stop-opacity=".18"/>'
                      '<stop offset="1" stop-color="#8fdcf2" stop-opacity="0"/></radialGradient>')
        raw('<circle cx="196" cy="80" r="30" fill="url(#cglow)"/>', glow=True)
        stroke_part("M 196,96 L 196,304", TAN, 5)
        part("M 182,92 C 172,76 180,54 196,52 C 212,54 220,76 210,92 L 204,88 C 210,74 205,62 196,61 "
             "C 187,62 182,74 188,88 Z", BRASS, shift=(3, 3), line=FINE * 1.6)
        part("M 196,64 L 205,80 L 196,98 L 187,80 Z", CRYSTAL, shift=(4, 4), rim=False,
             spec='<path d="M 196,64 L 187,80 L 196,80 Z" fill="#f4feff"/>')
        part("M 189,98 L 203,98 L 203,104 L 189,104 Z", BRASS, shift=(2, 2), line=FINE * 1.6)
    with g("armF"):
        part("M 148,176 C 164,180 178,190 186,198 C 188,210 184,218 176,224 C 166,214 154,206 144,202 Z",
             INDIGO, shift=(4, 5),
             extra=f'<path d="M 186,200 C 186,210 182,218 176,222" fill="none" stroke="{BRASS["base"]}" stroke-width="2.4"/>')
    with g("handF"):
        part("M 188,192 C 188,186 205,186 206,192 L 206,206 C 204,212 190,212 188,206 Z", INDIGO, shift=(4, 4))
        detail("M 189,199 L 205,199")
    back_view(None, 1.0, back_mage)
    kite()


CLASSES = {"wanderer": wanderer, "blade": warrior, "wind": archer, "thief": thief, "ink": mage}


# ---------------------------------------------------------------- poses

def pose(**kw) -> dict:
    base = dict(bob=0.0, lean=0.0, legB=0.0, legF=0.0, legB_lift=0.0, legF_lift=0.0, legB_sy=1.0, legF_sy=1.0,
                armB=0.0, armB_dy=0.0, armF=0.0, armF_dx=0.0, armF_dy=0.0, head=0.0, cape=0.0, cape_sy=1.0, tail=0.0,
                kite=(0.0, 0.0), hide_weapon=False, back=False, reachF=None, reachB=None, plant=False)
    base.update(kw)
    return base


def stride(i: int, n: int, swing: float, lift: float, bob: float, arm: float, lean: float, cape: float,
           tail: float, kite_dx: float) -> dict:
    """One frame of a walk or run cycle of `n` frames. Each leg swings forward and back; the leg passing
    under the body is lifted and shortened (a bent knee), the body dips just after a foot lands and rises
    at the push-off, the arms swing against the legs and the cape and windsock stream behind."""
    t = i / n * math.tau
    fwd_f = -math.cos(t)          # 1 = front leg reaching forward (it lands at frame 0)
    fwd_b = -fwd_f
    lift_f = max(0.0, math.sin(t)) ** 1.5      # the front leg passes forward in the second quarter
    lift_b = max(0.0, -math.sin(t)) ** 1.5
    dip = math.cos(2 * t - 0.9)   # low just after each landing, high at each push-off
    return pose(bob=bob * dip, lean=lean, head=lean * 0.25, plant=True,
                # Seen three-quarters, the near (front) leg mostly reaches ahead and the far one mostly pushes
                # back, so the legs scissor apart instead of crossing into an X.
                legF=-swing * fwd_f * (1.0 if fwd_f > 0 else 0.35), legB=-swing * fwd_b * (0.35 if fwd_b > 0 else 1.0),
                legF_lift=lift * lift_f, legB_lift=lift * lift_b,
                legF_sy=1 - 0.16 * lift_f, legB_sy=1 - 0.16 * lift_b,
                armF=arm * fwd_f - arm * 0.15, armB=-arm * fwd_f * 0.8 + arm * 0.25,
                cape=cape + cape * 0.25 * math.sin(2 * t), cape_sy=0.95, tail=tail + 4 * math.sin(2 * t + 1),
                kite=(kite_dx, -6 + 2 * math.sin(t)))


def poses() -> tuple:
    """The frames (pose dicts) and animations, in the same layout as Pell's sheets."""
    frames, anims = [], {}

    def add(name: str, ps: list, fps: float, loop: bool) -> None:
        anims[name] = {"frames": list(range(len(frames), len(frames) + len(ps))), "fps": fps, "loop": loop}
        frames.extend(ps)

    # Idle: a slow breath (the body rises, the arms settle out and back, the cape and windsock sway).
    # The hero stands braced: leaning a little into the fight, chin down.
    add("idle", [pose(bob=b, cape=c, tail=t, kite=(0, k), armB=a, armF=-a * 0.6, lean=3, head=4, plant=True)
                 for b, c, t, k, a in ((0, 0, 0, 0, 0), (0.6, 1, -2, -1, -1), (1.4, 2.5, -5, -2.5, -2.5),
                                       (2, 3.5, -6, -3, -3), (1.4, 2.5, -4, -2, -2), (0.6, 1, -2, -1, -1))],
        6, True)
    add("walk", [stride(i, 8, swing=17, lift=5, bob=0.8, arm=8, lean=5, cape=7, tail=-6, kite_dx=-5)
                 for i in range(8)], 10, True)
    add("run", [stride(i, 8, swing=32, lift=9, bob=2.0, arm=24, lean=12, cape=18, tail=-14, kite_dx=-11)
                for i in range(8)], 14, True)
    # Jump: the push-off (stretched, legs trailing, arms thrown up), then knees tucked while rising.
    add("jump", [pose(bob=-3, lean=4, legB=18, legF=10, legB_sy=1.04, legF_sy=1.04, armB=75, armF=-45,
                      cape=-4, cape_sy=0.9, tail=6, kite=(-4, -2)),
                 pose(bob=-2, lean=3, legB=6, legF=-26, legB_lift=7, legF_lift=10, legB_sy=0.86, legF_sy=0.8,
                      armB=60, armF=-38, cape=-10, cape_sy=0.86, tail=10, kite=(-4, -6))], 12, False)
    # The top of the arc: weightless, limbs loose, cape floating up.
    add("apex", [pose(bob=-1, lean=1, legB=10, legF=-14, legB_lift=4, legF_lift=6, legB_sy=0.9, legF_sy=0.86,
                      armB=40, armF=-38, cape=-4, cape_sy=0.8, tail=2, head=-2, kite=(-3, -9))], 1, False)
    # Falling: legs reach down for the ground, arms up for balance, cape and windsock blown up.
    add("fall", [pose(legB=-6, legF=10, legB_sy=1.02, legF_sy=1.02, armB=95, armF=-50, cape=-14, cape_sy=0.74,
                      tail=14, head=3, kite=(-4, -13)),
                 pose(legB=-8, legF=12, legB_sy=1.02, legF_sy=1.0, armB=104, armF=-56, cape=-17, cape_sy=0.72,
                      tail=17, head=3, kite=(-4, -14))], 8, True)
    # Landing: the knees give (the body sinks, legs bend out), then it springs back up.
    add("land", [pose(bob=7, lean=6, legB=-16, legF=14, legB_sy=0.9, legF_sy=0.9, armB=28, armF=-24,
                      cape=-6, cape_sy=0.86, tail=6, head=4, kite=(-2, -3)),
                 pose(bob=3, lean=3, legB=-8, legF=7, legB_sy=0.95, legF_sy=0.95, armB=10, armF=-8,
                      cape=2, cape_sy=0.95, tail=0, head=2, kite=(0, -1))], 16, False)
    add("glide", [pose(legB=8, legF=-6, armB=160, armF=-20, cape=20, cape_sy=0.88, tail=-14, kite=(4, -4), head=-3),
                  pose(legB=10, legF=-9, armB=165, armF=-24, cape=24, cape_sy=0.86, tail=-18, kite=(5, -7), head=-3)],
        6, True)
    # A full swing: wind-up (weapon cocked back over the shoulder, weight on the back foot), the arc,
    # the strike (lunge), the follow-through (weapon swept low, cape flung) and the recovery.
    add("attack", [pose(lean=-8, bob=1, legB=-10, legF=8, armB=16, armF=-205, cape=4, tail=-4, head=-2),
                   pose(lean=2, legB=2, legF=-2, armB=0, armF=-136, cape=10, tail=-8),
                   pose(lean=10, legB=16, legF=-14, armB=-22, armF=-82, cape=18, tail=-14, kite=(-6, -2)),
                   pose(lean=12, bob=2, legB=18, legF=-16, armB=-30, armF=-28, armF_dy=4, cape=24, tail=-18,
                        kite=(-8, -1)),
                   pose(lean=5, bob=1, legB=8, legF=-7, armB=-10, armF=-58, cape=12, tail=-10, kite=(-3, -1))],
        24, False)
    add("attack_up", [pose(lean=-4, armB=-20, armF=-175, head=-6, cape=6, tail=-8)], 1, False)
    add("attack_down", [pose(bob=-2, legB=20, legF=-24, armB=-40, armF=-10, armF_dy=10, cape=-6, cape_sy=0.85,
                             tail=6, kite=(-4, -8))], 1, False)
    # Climbing, seen from behind: hand over hand up the rope beside the hood, one knee up at a time.
    up, mid, low = 96.0, 126.0, 150.0
    climb = []
    for i in range(4):
        f_up = {0: up, 1: mid, 2: low, 3: mid}[i]
        b_up = {0: low, 1: mid, 2: up, 3: mid}[i]
        climb.append(pose(back=True, bob=(0, -2, 0, -2)[i], reachF=(152, f_up), reachB=(96, b_up),
                          armF_dy=(-18, -9, 0, -9)[i], armB_dy=(0, -9, -18, -9)[i],  # the reaching shoulder lifts
                          legF=-6 if i == 0 else 0, legB=6 if i == 2 else 0,
                          legF_lift=(10, 4, 0, 4)[i], legB_lift=(0, 4, 10, 4)[i],
                          legF_sy=(0.82, 0.92, 1, 0.92)[i], legB_sy=(1, 0.92, 0.82, 0.92)[i],
                          kite=(0, (0, -2, -1, -3)[i]), tail=(-3, -5, -3, -1)[i]))
    add("climb", climb, 8, True)
    add("hurt", [pose(bob=2, lean=-12, head=-10, armB=-50, armF=30, legB=-10, legF=10, cape=12, tail=10,
                      kite=(-4, 4))], 1, False)
    # Poses on the ground stand their lowest boot on the ground line (see matrices()).
    # The shift is worked out here, on the shared poses, so every class and the shared head and windsock
    # sheets move together (class attack overrides may bend the legs a little differently).
    for name in ("land", "attack", "attack_up"):
        for i in anims[name]["frames"]:
            frames[i]["plant"] = True
    for q in frames:
        q["ground"] = plant_shift(q)
    return frames, anims


# Per class adjustments of the arms for attacks: animation -> frame of it -> overrides.
ATTACKS = {
    # The Wanderer swings with the shared frames above.
    "wanderer": {"attack_up": {0: dict(armF=-190)}, "attack_down": {0: dict(armF=0, armF_dx=6)}},
    # The Warrior's sword: cocked high behind the head, a wide arc, the cut, the blade swept down past the
    # front knee, then back to guard.
    "blade": {"attack": {0: dict(armF=-218, armF_dx=-12, armF_dy=-4),
                         1: dict(armF=-142, armF_dx=-6),
                         2: dict(armF=-84, armF_dx=-10, armF_dy=4),
                         3: dict(armF=-22, armF_dx=-8, armF_dy=10),
                         4: dict(armF=-60, armF_dx=-6, armF_dy=2)},
              "attack_up": {0: dict(armF=-196, armF_dx=-14, armF_dy=6)},
              "attack_down": {0: dict(armF=-4, armF_dx=-14, armF_dy=-30)}},
    # The bow: draw, hold at full draw, release (bow arm forward), recoil, and lower.
    "wind": {"attack": {0: dict(armF=-4, armF_dx=-6, legB=-6, legF=4, cape=2),
                        1: dict(armF=-6, armF_dx=-8, legB=-6, legF=4, cape=2),
                        2: dict(armF=-2, armF_dx=10, legB=6, legF=-6),
                        3: dict(armF=-10, armF_dx=8, armF_dy=-2, legB=4, legF=-4, cape=14),
                        4: dict(armF=-14, armF_dx=2, legB=2, legF=-2, cape=8)},
             "attack_up": {0: dict(armF=-62, armF_dx=-8, armF_dy=-10)},
             "attack_down": {0: dict(armF=40, armF_dx=-6, armF_dy=-4)}},
    # Daggers: a crouched wind-up with the blade low at the hip, the coil, a lunging stab with the off-hand
    # dagger swung back, the full reach, and the recovery; up and down strikes stab with the front dagger.
    "thief": {"attack": {0: dict(armF=25, armB=-60, legB=-10, legF=8, cape=2),
                         1: dict(armF=8, armB=-48, legB=-2, legF=2, cape=8),
                         2: dict(legB=24, legF=-20, armF=-92, armF_dx=16, armF_dy=-4, armB=60, cape=24, kite=(-10, -2)),
                         3: dict(legB=28, legF=-24, armF=-96, armF_dx=22, armF_dy=-4, armB=70, cape=28, kite=(-12, -2)),
                         4: dict(legB=10, legF=-8, armF=-44, armF_dx=6, armB=22, cape=14, kite=(-4, -1))},
              "attack_up": {0: dict(armF=-150, armF_dx=20, armF_dy=-24, armB=40)},
              "attack_down": {0: dict(armF=16, armF_dy=8, armB=-20)}},
    # The brush-staff: drawn back, a flourish up, the sweep forward, the reach, and back.
    "ink": {"attack": {0: dict(armF=12, armF_dx=-6),
                       1: dict(armF=-4, armF_dx=-2, armF_dy=-6),
                       2: dict(armF=-28, armF_dx=10),
                       3: dict(armF=-44, armF_dx=14, armF_dy=2),
                       4: dict(armF=-16, armF_dx=4)},
            "attack_up": {0: dict(armF=-8, armF_dy=-18)}, "attack_down": {0: dict(armF=30, armF_dx=-4)}},
}


# ---------------------------------------------------------------- the rig

def mul(a: tuple, b: tuple) -> tuple:
    """The affine matrix that applies b, then a ((a, b, c, d, e, f) as in SVG's matrix())."""
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1],
            a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


def move(x: float, y: float) -> tuple:
    return (1, 0, 0, 1, x, y)


def turn(deg: float, c: tuple) -> tuple:
    r = math.radians(deg)
    co, si = math.cos(r), math.sin(r)
    return mul(move(*c), mul((co, si, -si, co, 0, 0), move(-c[0], -c[1])))


def stretch(sy: float, c: tuple) -> tuple:
    return mul(move(*c), mul((1, 0, 0, sy, 0, 0), move(-c[0], -c[1])))


def apply(m: tuple, p: tuple) -> tuple:
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


# The bottom corners of each boot's sole (design units, before the leg's own turn and lift).
SOLES = {"legB": ((94, 308), (120, 308)), "legF": ((248 - 94, 308), (248 - 120, 308))}


def leg_matrix(q: dict, name: str, root: tuple) -> tuple:
    lifted = mul(root, move(0, -q[name + "_lift"]))
    return mul(lifted, mul(turn(q[name], PIVOT[name]), stretch(q[name + "_sy"], PIVOT[name])))


def plant_shift(q: dict) -> float:
    """How far a grounded pose must move down so its lowest boot sole stands exactly on GROUND_Y (a
    swung or lifted leg would otherwise leave the hero floating a little in mid-stride)."""
    if not q.get("plant") or q["back"]:
        return 0.0
    root = move(0, DY)
    low = max(apply(leg_matrix(q, name, root), p)[1] for name in SOLES for p in SOLES[name])
    return GROUND_Y - low


def matrices(q: dict) -> dict:
    root = move(0, DY + q.get("ground", 0.0))
    torso = mul(root, mul(move(0, q["bob"]), turn(q["lean"], PIVOT["torso"])))
    head_m = mul(torso, mul(turn(q["head"], PIVOT["head"]), mul(move(*PIVOT["head"]),
                 mul((HEAD_SCALE, 0, 0, HEAD_SCALE, 0, 0), move(-PIVOT["head"][0], -PIVOT["head"][1])))))
    arm_f = mul(torso, mul(move(q["armF_dx"], q["armF_dy"]), turn(q["armF"], PIVOT["armF"])))
    arm_b = mul(torso, mul(move(0, q["armB_dy"]), turn(q["armB"], PIVOT["armB"])))
    weapon = arm_f
    if q["back"] and q.get("sling"):
        weapon = mul(torso, q["sling"])

    def leg(name: str) -> tuple:
        return leg_matrix(q, name, root)
    return {
        "torso": torso, "head": head_m, "head_back": head_m, "acc": head_m, "helm": head_m, "armF": arm_f,
        "marks": head_m, "acc_head": head_m, "acc_front": head_m, "acc_neck": torso,
        "weapon": weapon, "handF": arm_f, "armB": arm_b, "weaponB": arm_b, "handB": arm_b, "back": torso,
        "legB": leg("legB"), "legF": leg("legF"),
        "cape": mul(torso, mul(turn(q["cape"], PIVOT["cape"]), stretch(q["cape_sy"], PIVOT["cape"]))),
        "tail": mul(head_m, turn(q["tail"], PIVOT["tail"])),
        "kite": mul(root, move(*q["kite"])),
    }


# Each layer is its own sheet; the game stacks them (PellLook) with worn gear in between:
# tail, body, [shoes, coat, back weapon], handb, [back glove], head, helm or [hat], arm, weapon or [weapon],
# hand, [front glove]. The weapon, weaponb and helm sheets are the class's own kit, shown when that slot is empty.
LAYER_GROUPS = {"body": {"torso", "armB", "legB", "legF", "cape", "kite", "thread", "back"}, "handb": {"handB"},
                "head": {"head", "head_back"}, "helm": {"helm"}, "arm": {"acc", "armF"}, "weapon": {"weapon"},
                "weaponb": {"weaponB"}, "hand": {"handF"}, "tail": {"tail"}, "marks": {"marks"},
                "accessory": {"acc_head", "acc_front", "acc_neck"}}
CLASS_LAYERS = ("body", "handb", "helm", "arm", "weapon", "weaponb", "hand")
PREVIEW_ORDER = ("tail", "body", "weaponb", "handb", "head", "helm", "arm", "weapon", "hand")
# Seen from behind (climbing) the face, the front of the body and the second dagger are hidden, both arms
# reach up in front of the hood (arm layer) and both hands go on top (hand layer).
BACK_GROUPS = {"body": {"legB", "legF", "kite", "thread", "back"}, "handb": set(), "head": {"head_back"},
               "helm": set(), "arm": {"armF", "armB"}, "weapon": {"weapon"}, "weaponb": set(),
               "hand": {"handF", "handB"}, "tail": {"tail"}, "marks": set(), "accessory": {"acc_head", "acc_neck"}}


def layer_groups(layer: str, q: dict) -> set:
    if q["back"]:
        return BACK_GROUPS[layer]
    return LAYER_GROUPS[layer] - {"back", "head_back"}


def frame_svg(fig: Fig, q: dict, layer: str) -> str:
    ms = matrices(q)
    out, run_group, run = [], None, []

    def flush():
        if run:
            m = ms[run_group]
            hide = q["hide_weapon"] and run_group in ("weapon", "weaponB")
            if not hide:
                out.append(f'<g transform="matrix({",".join(f"{v:.4f}" for v in m)})">{"".join(run)}</g>')
            run.clear()

    shown = layer_groups(layer, q)
    for group, svg in fig.items:
        if group not in shown:
            continue
        if group == "thread":
            flush()
            run_group = None
            a = apply(ms["kite"], (41, 50))
            hg, hp = fig.hand
            b = apply(ms[hg], hp)
            c1 = (a[0] + 1, a[1] + (b[1] - a[1]) * 0.4)
            c2 = (b[0] - (b[0] - a[0]) * 0.35, b[1] - 46)
            d = f"M {a[0]:.1f},{a[1]:.1f} C {c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {b[0]:.1f},{b[1]:.1f}"
            if fig.mode == "color":
                out.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
                           f'<path d="{d}" fill="none" stroke="#f3d48a" stroke-width="1.0" stroke-linecap="round"/>')
            else:
                out.append(f'<path d="{d}" fill="none" stroke="#000" stroke-width="2.4" stroke-linecap="round"/>')
            continue
        if group != run_group:
            flush()
            run_group = group
        run.append(svg)
    flush()
    bg = '<rect width="100%" height="100%" fill="#000"/>' if fig.mode != "color" else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * SS // 2}" height="{H * SS // 2}" '
            f'viewBox="0 0 {W} {H}"><defs>{"".join(fig.defs)}</defs>{bg}{"".join(out)}</svg>')


def build(fn, mode: str) -> Fig:
    global F
    F = Fig(mode)
    if mode.startswith("pat:"):
        F.defs.append(PATTERNS[mode[4:]])
    fn()
    return F


def build_tail(style: str, mode: str) -> Fig:
    global F
    F = Fig(mode)
    tail(style)
    return F


def build_head(shape: str, mode: str) -> Fig:
    global F
    F = Fig(mode)
    head_shape(shape)
    return F


def build_marks(style: str, mode: str) -> Fig:
    return build(lambda: marks(style), mode)


def build_accessory(kind: str, mode: str) -> Fig:
    return build(lambda: accessory(kind), mode)


def render(svgs: list) -> list:
    """Renders SVG strings with Chromium at 4x the frame; returns 128x160 frames."""
    tmp = tempfile.mkdtemp()
    jobs = []
    for i, svg in enumerate(svgs):
        sp = os.path.join(tmp, f"{i}.svg")
        with open(sp, "w") as f:
            f.write(svg)
        jobs.append((sp, os.path.join(tmp, f"{i}.png")))
    size = (FW * SS, FH * SS)
    js = f"""
const {{ chromium }} = require('playwright'); const fs = require('fs');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage({{ viewport: {{ width: {size[0]}, height: {size[1]} }} }});
  for (const [svg, out] of {json.dumps(jobs)}) {{
    await p.setContent('<html><body style="margin:0;background:transparent">' + fs.readFileSync(svg, 'utf8') + '</body></html>');
    await p.screenshot({{ path: out, omitBackground: true, clip: {{ x: 0, y: 0, width: {size[0]}, height: {size[1]} }} }});
  }}
  await b.close();
}})();
"""
    script = os.path.join(tmp, "render.js")
    with open(script, "w") as f:
        f.write(js)
    subprocess.run(["node", script], check=True, env={**os.environ, "NODE_PATH": _node_path()})
    return [Image.open(out).convert("RGBA").resize((FW, FH), Image.LANCZOS) for _, out in jobs]


def _node_path() -> str:
    """Where `require('playwright')` resolves when run with -e, so a script file finds it too."""
    out = subprocess.run(["node", "-e", "console.log(require.resolve.paths('playwright').join(require('path').delimiter))"],
                         capture_output=True, text=True, check=True).stdout.strip()
    return os.pathsep.join(filter(None, [os.environ.get("NODE_PATH", ""), out]))


# Pose keys a class may change: the head and tail layers are shared by every class and drawn with the
# common poses, so anything that moves the torso or head (lean, bob, head, tail) must stay the same.
CLASS_POSE_KEYS = {"armF", "armF_dx", "armF_dy", "armB", "legB", "legF", "cape", "cape_sy", "kite", "hide_weapon"}


def reach(pivot: tuple, hand: tuple, target: tuple) -> float:
    """The turn (degrees) that points an arm from its shoulder at `target`, given where its hand rests."""
    rest = math.atan2(hand[1] - pivot[1], hand[0] - pivot[0])
    want = math.atan2(target[1] - pivot[1], target[0] - pivot[0])
    return math.degrees(want - rest)


def poses_for(job: str) -> list:
    frames, anims = poses()
    owner = {i: (name, k) for name, a in anims.items() for k, i in enumerate(a["frames"])}
    sling = mul(move(*SLING_AT[job]), mul(turn(SLING_TURN[job], (0, 0)), move(-HAND_F[job][0], -HAND_F[job][1])))
    out = []
    for per_anim in ATTACKS.get(job, {}).values():
        for frame_overrides in per_anim.values():
            assert set(frame_overrides) <= CLASS_POSE_KEYS, f"{job}: {set(frame_overrides) - CLASS_POSE_KEYS}"
    for i, q in enumerate(frames):
        q = dict(q)
        name, k = owner[i]
        q.update(ATTACKS.get(job, {}).get(name, {}).get(k, {}))
        if q["reachF"]:
            dy = q["armF_dy"]
            q["armF"] = reach((PIVOT["armF"][0], PIVOT["armF"][1] + dy), (HAND_F[job][0], HAND_F[job][1] + dy), q["reachF"])
        if q["reachB"]:
            dy = q["armB_dy"]
            q["armB"] = reach((PIVOT["armB"][0], PIVOT["armB"][1] + dy), (HAND_B[job][0], HAND_B[job][1] + dy), q["reachB"])
        q["sling"] = sling
        out.append(q)
    return out


def mask_frames(rgb: list, cloth: list) -> list:
    """Mask frames: RGB = how much of each pixel is windsock (red), mask (green) and eyes (blue);
    alpha = 1 - how much is cloth (so the rest stays opaque)."""
    out = []
    for m, c in zip(rgb, cloth):
        bg = Image.new("RGBA", m.size, (0, 0, 0, 255))
        bg.alpha_composite(m)
        cb = Image.new("RGBA", c.size, (0, 0, 0, 255))
        cb.alpha_composite(c)
        alpha = cb.convert("L").point(lambda v: 255 - v)
        r, g_, b, _ = bg.split()
        out.append(Image.merge("RGBA", (r, g_, b, alpha)))
    return out


def on_black(frame: Image.Image) -> Image.Image:
    """A pattern render's brightness (white pattern on black) as one channel."""
    bg = Image.new("RGBA", frame.size, (0, 0, 0, 255))
    bg.alpha_composite(frame)
    return bg.convert("L")


def write_mask(name: str, masks: list, kind: str = "mask") -> None:
    sheet = Image.new("RGBA", (FW * 8, FH * ((len(masks) + 7) // 8)), (0, 0, 0, 255))
    for i, m in enumerate(masks):
        sheet.paste(m, ((i % 8) * FW, (i // 8) * FH))
    sheet.save(SPRITES / name / f"{name}_{kind}.png", optimize=True)


def write_all() -> None:
    _, anims = poses()
    batch, plan = [], []  # one Chromium run renders everything

    def add(name: str, builder, qs: list, layer: str) -> None:
        figs = [builder(mode) for mode in ("color", "mask", "cloth")]
        plan.append((name, len(qs)))
        for fig in figs:
            batch.extend(frame_svg(fig, q, layer) for q in qs)

    for job, fn in CLASSES.items():
        qs = poses_for(job)
        groups = {grp for grp, _ in build(fn, "color").items}
        for layer in CLASS_LAYERS:
            if groups & LAYER_GROUPS[layer]:
                add(f"hero_{layer}_{job}", lambda mode, fn=fn: build(fn, mode), qs, layer)
    common = poses_for("wanderer")
    for style in TAILS:
        add(f"hero_tail_{style}", lambda mode, st=style: build_tail(st, mode), common, "tail")
    for shape in HEADS:
        add(f"hero_head_{shape}", lambda mode, sh=shape: build_head(sh, mode), common, "head")
    for style in MARKS:
        add(f"hero_marks_{style}", lambda mode, st=style: build_marks(st, mode), common, "marks")
    for kind in ACCESSORIES:
        add(f"hero_accessory_{kind}", lambda mode, k=kind: build_accessory(k, mode), common, "accessory")
    patterned = []  # (class, frame count): each class body layer's cloth in each pattern
    for job, fn in CLASSES.items():
        qs = poses_for(job)
        patterned.append((job, len(qs)))
        for pat in PATTERNS:
            batch.extend(frame_svg(build(fn, "pat:" + pat), q, "body") for q in qs)
    images = render(batch)
    i = 0
    for name, n in plan:
        color, rgb, cloth = images[i:i + n], images[i + n:i + 2 * n], images[i + 2 * n:i + 3 * n]
        i += 3 * n
        write_sheet(name, color, 8, anims)
        write_mask(name, mask_frames(rgb, cloth))
    for job, n in patterned:
        chans = []
        for _ in PATTERNS:
            chans.append(images[i:i + n])
            i += n
        frames = [Image.merge("RGBA", (*(on_black(c[k]) for c in chans), Image.new("L", chans[0][k].size, 255)))
                  for k in range(n)]
        write_mask(f"hero_body_{job}", frames, "pattern")


def preview(path: str) -> None:
    """All classes and frames on one sheet (tail, body and arm stacked), for checking the poses."""
    qs_all = {job: poses_for(job) for job in CLASSES}
    batch = []
    for job, fn in CLASSES.items():
        color, tl, hd = build(fn, "color"), build_tail("spiky", "color"), build_head("oval", "color")
        for q in qs_all[job]:
            batch += [frame_svg({"tail": tl, "head": hd}.get(layer, color), q, layer) for layer in PREVIEW_ORDER]
    images = render(batch)
    n = len(poses()[0])
    sheet = Image.new("RGBA", (FW * n, FH * len(CLASSES)), (232, 238, 242, 255))
    k = 0
    for r in range(len(CLASSES)):
        for c in range(n):
            for _ in PREVIEW_ORDER:
                sheet.alpha_composite(images[k], (c * FW, r * FH))
                k += 1
    sheet.save(path)


def attack_sheet(path: str) -> None:
    """Every class's attack frames in a row (forward swing, then up and down strikes), for docs/motion/."""
    frames, anims = poses()
    picks = [i for name in ("attack", "attack_up", "attack_down") for i in anims[name]["frames"]]
    batch = []
    for job, fn in CLASSES.items():
        qs = poses_for(job)
        color, tl, hd = build(fn, "color"), build_tail("spiky", "color"), build_head("oval", "color")
        for i in picks:
            batch += [frame_svg({"tail": tl, "head": hd}.get(layer, color), qs[i], layer) for layer in PREVIEW_ORDER]
    images = render(batch)
    sheet = Image.new("RGBA", (FW * len(picks), FH * len(CLASSES)), (232, 238, 242, 255))
    k = 0
    for r in range(len(CLASSES)):
        for c in range(len(picks)):
            for _ in PREVIEW_ORDER:
                sheet.alpha_composite(images[k], (c * FW, r * FH))
                k += 1
    sheet.save(path)


def looks_sheet(path: str) -> None:
    """Every mask marking (top row) and accessory (bottom row) on the Wanderer's first idle frame, in the
    drawing's own greys (the game tints them), for checking the shapes."""
    q = poses_for("wanderer")[0]
    body, tl, hd = build(wanderer, "color"), build_tail("spiky", "color"), build_head("oval", "color")
    looks = [("marks", m) for m in MARKS] + [("accessory", a) for a in ACCESSORIES]
    batch = []
    for kind, which in looks:
        extra = build_marks(which, "color") if kind == "marks" else build_accessory(which, "color")
        for layer in ("tail", "body", "head", kind, "arm", "hand"):
            fig = {"tail": tl, "head": hd, kind: extra}.get(layer, body)
            batch.append(frame_svg(fig, q, layer))
    images = render(batch)
    cols = len(MARKS)
    sheet = Image.new("RGBA", (FW * cols, FH * 2), (232, 238, 242, 255))
    for k in range(len(looks)):
        x, y = (k % cols) * FW, (k // cols) * FH if k < cols else FH
        if k >= cols:
            x = (k - cols) * FW
        for j in range(6):
            sheet.alpha_composite(images[k * 6 + j], (x, y))
    sheet.save(path)


if __name__ == "__main__":
    if sys.argv[1:2] == ["looks"]:
        looks_sheet(sys.argv[2])
    elif sys.argv[1:2] == ["attacks"]:
        attack_sheet(sys.argv[2])
    elif sys.argv[1:2] == ["preview"]:
        preview(sys.argv[2] if len(sys.argv) > 2 else "hero_preview.png")
    else:
        write_all()
