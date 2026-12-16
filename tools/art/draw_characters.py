"""Draws Driftlight's characters in the smooth, hand-drawn 2D style: the Hush, the slash effect and embers,
plus the poses, colours and weapons that the first Pell used (the hero is now drawn by draw_hero.py). Each frame is posed from a few numbers (limb angles, bob, cloak
flare), so animations stay consistent. Sprites are drawn at 4x world size (world_scale 4) and
shown at scale 0.25 in Godot.

Run:  python3 tools/art/draw_characters.py && python3 tools/art/make_spriteframes.py
"""
from __future__ import annotations

import math

import numpy as np

from paint import Paint, bezier, ellipse_points, mix, rgb, rotate, smooth_closed, write_sheet

OUTLINE = rgb("24171f")
INK = rgb("3a2430")

# Pell: copper hair, amber scarf (the kite-tail, Pell's signature), teal coat with gold trim,
# cream shirt, navy trousers, brown leather, a steel blade with a gold guard.
SKIN, SKIN_SH, SKIN_HI, BLUSH = rgb("ffe3cc"), rgb("f2b896"), rgb("fff4ea"), rgb("ff8f7e", 0.5)
HAIR, HAIR_SH, HAIR_HI, HAIR_DK = rgb("c4592c"), rgb("8a3220"), rgb("f39a5a"), rgb("6a2418")
SCARF, SCARF_SH, SCARF_HI = rgb("ffb238"), rgb("d97a1c"), rgb("ffe08a")
COAT, COAT_SH, COAT_HI, COAT_DK = rgb("2f8f95"), rgb("1f5f6b"), rgb("5cc4bd"), rgb("17434f")
TRIM, TRIM_SH = rgb("f4cf62"), rgb("b98a2c")
SHIRT, SHIRT_SH = rgb("fbf3e1"), rgb("d8c9a8")
PANTS, PANTS_SH = rgb("39406e"), rgb("252a4c")
LEATHER, LEATHER_SH, LEATHER_HI = rgb("7a4a30"), rgb("54301f"), rgb("a8704a")
EYE_DK, IRIS_TOP, IRIS_BOT, EYE_HI = rgb("2a1c34"), rgb("1f5a7a"), rgb("57d0d6"), rgb("ffffff")
STEEL, STEEL_SH, STEEL_HI = rgb("dfe8f2"), rgb("8ea2bb"), rgb("ffffff")

FW, FH = 128, 160


def part(p: Paint, mask, base, shade=None, hi=None, ink: float = 1.1, sd: tuple = (2.2, 2.2),
         hd: tuple = (-1.4, -1.4)) -> None:
    """Fills one piece of a character: base colour, a cel-shaded band on the lower right,
    a light band on the upper left, then its own line art."""
    p.fill(mask, base)
    if RICH:
        _rich_part(p, mask, base, shade, hi, ink, sd, hd)
        return
    if shade is not None:
        p.shade_edge(mask, sd[0], sd[1], shade)
    if hi is not None:
        p.shade_edge(mask, hd[0], hd[1], hi, 0.85)
    if ink:
        p.ink(mask, INK, ink)


# Richer shading (used for creatures: draw_enemies sets RICH = True). Instead of one flat shade band
# and black lines, each piece gets four tones (a soft mid-tone, the cel shade, a deep core along the
# shadow edge, a soft highlight plus a bright gloss), a thin rim light inside the shadow edge, and
# line art in a dark version of its own colour.
RICH = False
WHITE = (1.0, 1.0, 1.0, 1.0)


def _band(p: Paint, mask, dx: float, dy: float, inset: float = 0.0):
    """The strip of `mask` along its edge toward (dx, dy), starting `inset` in from the edge."""
    def moved(ox: float, oy: float):
        return p.shift(mask, -int(round(ox * p.ss)), -int(round(oy * p.ss)))
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n
    inner = moved(ux * inset, uy * inset) if inset > 0 else mask
    return np.clip(np.minimum(mask, inner) - moved(ux * inset + dx, uy * inset + dy), 0, 1)


def _rich_part(p: Paint, mask, base, shade, hi, ink, sd, hd) -> None:
    if shade is not None:
        p.fill(p.blur_mask(_band(p, mask, sd[0] * 4.0 + 1.5, sd[1] * 4.0 + 1.5), 3.0) * mask, mix(base, shade, 0.6), 0.85)
        p.shade_edge(mask, sd[0], sd[1], shade)
        deep = mix(shade, INK, 0.38)
        p.fill(p.blur_mask(_band(p, mask, sd[0] * 0.5 + 0.3, sd[1] * 0.5 + 0.3, ink * 0.9 if ink else 0.0), 0.35) * mask,
               deep, 0.9)
        rim_inset = (ink if ink else 0.0) + 0.25
        rim = _band(p, mask, 0.75, 0.75, rim_inset)
        p.fill(rim, mix(hi if hi is not None else base, WHITE, 0.35), 0.5)
    if hi is not None:
        p.fill(p.blur_mask(_band(p, mask, hd[0] * 3.5 - 1.0, hd[1] * 3.5 - 1.0), 2.4) * mask, mix(base, hi, 0.7), 0.7)
        p.shade_edge(mask, hd[0], hd[1], hi, 0.85)
        gloss = p.blur_mask(_band(p, mask, hd[0] * 0.8 - 0.4, hd[1] * 0.8 - 0.4, 1.4 + (ink or 0.0)), 0.6) * mask
        p.fill(gloss, mix(hi, WHITE, 0.7), 0.85)
    if ink:
        line = mix(shade if shade is not None else base, INK, 0.55)
        p.ink(mask, line[:3] + (1.0,), ink)


def hurt_face(p: Paint, eyes: list, ink: tuple, sweat: bool = True) -> Paint:
    """Turns a creature's face into its hurt face: each eye (x, y, rx, ry, side) is covered with the
    colour around it and redrawn squeezed shut as a chevron (side "L" draws ">", "R" draws "<"),
    and a sweat drop flies off above. Returns the same Paint."""
    for x, y, rx, ry, side in eyes:
        ring = []
        for k in range(16):
            a = k / 16 * 2 * math.pi
            sx = int(round((x + math.cos(a) * (rx + 2.5)) * p.ss))
            sy = int(round((y + math.sin(a) * (ry + 2.5)) * p.ss))
            if 0 <= sx < p.W and 0 <= sy < p.H and p.img[sy, sx, 3] > 0.9:
                ring.append(p.img[sy, sx, :3])
        if ring:
            colour = tuple(float(c) for c in np.median(np.array(ring), axis=0)) + (1.0,)
            p.fill(p.blur_mask(p.ellipse(x, y, rx + 1.6, ry + 1.6), 0.6), colour)
        w, h = rx * 0.95, ry * 0.75
        d = 1 if side == "L" else -1
        p.fill(p.tapered([(x - w * d, y - h), (x + w * d, y), (x - w * d, y + h)], 1.9, 1.5), ink)
    if sweat and eyes:
        top = min(e[1] - e[3] for e in eyes)
        right = max(e[0] + e[2] for e in eyes)
        dx, dy = right + 5, top - 7
        drop = p.poly(smooth_closed([(dx, dy - 6), (dx + 3.4, dy + 1), (dx, dy + 4), (dx - 3.4, dy + 1)], 8, 0.6))
        p.fill(drop, rgb("bfe8ff"))
        p.fill(p.ellipse(dx - 0.8, dy, 1.0, 1.6), rgb("ffffff"))
        p.ink(drop, rgb("3a6a9a"), 0.8)
    return p


def _cover_eyes(p: Paint, eyes: list) -> None:
    """Paints over each eye (x, y, rx, ry, side) with the colour of the face around it."""
    for x, y, rx, ry, _side in eyes:
        ring = []
        for k in range(16):
            a = k / 16 * 2 * math.pi
            sx = int(round((x + math.cos(a) * (rx + 2.5)) * p.ss))
            sy = int(round((y + math.sin(a) * (ry + 2.5)) * p.ss))
            if 0 <= sx < p.W and 0 <= sy < p.H and p.img[sy, sx, 3] > 0.9:
                ring.append(p.img[sy, sx, :3])
        if ring:
            colour = tuple(float(c) for c in np.median(np.array(ring), axis=0)) + (1.0,)
            p.fill(p.blur_mask(p.ellipse(x, y, rx + 1.6, ry + 1.6), 0.6), colour)


def blink_face(p: Paint, eyes: list, ink: tuple) -> Paint:
    """The creature with its eyes closed: each eye becomes a soft downward curve (a happy blink)."""
    _cover_eyes(p, eyes)
    for x, y, rx, ry, _side in eyes:
        w = rx * 1.05
        p.fill(p.tapered(bezier((x - w, y), (x - w * 0.4, y + ry * 0.55), (x + w * 0.4, y + ry * 0.55), (x + w, y), 8), 1.7, 1.7), ink)
    return p


def ko_face(p: Paint, eyes: list, ink: tuple) -> Paint:
    """The creature knocked out: each eye becomes a little X."""
    _cover_eyes(p, eyes)
    for x, y, rx, ry, _side in eyes:
        r = max(rx, ry * 0.75) * 0.95
        p.fill(p.tapered([(x - r, y - r), (x + r, y + r)], 1.9, 1.9), ink)
        p.fill(p.tapered([(x - r, y + r), (x + r, y - r)], 1.9, 1.9), ink)
    return p


def angry_face(p: Paint, eyes: list, ink: tuple) -> Paint:
    """The creature about to attack: thick brows slanting down toward its nose over each eye."""
    for x, y, rx, ry, side in eyes:
        d = 1 if side == "L" else -1
        top = y - ry - 2.2
        p.fill(p.tapered([(x - rx * 1.3 * d, top - 2.6), (x + rx * 1.2 * d, top + 1.4)], 2.6, 2.0), ink)
    return p


def limb_points(root: tuple, angle: float, bend: float, upper: float, lower: float) -> tuple:
    """Joint and end of a two-segment limb. angle 0 points down, positive swings forward (+x)."""
    a = math.radians(angle)
    joint = (root[0] + math.sin(a) * upper, root[1] + math.cos(a) * upper)
    b = math.radians(angle + bend)
    end = (joint[0] + math.sin(b) * lower, joint[1] + math.cos(b) * lower)
    return joint, end


def along(a: tuple, b: tuple, t: float) -> tuple:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def arm(p: Paint, root: tuple, angle: float, bend: float, back: bool) -> tuple:
    """Teal sleeve, cream cuff, leather bracer, hand. Returns the hand position."""
    joint, hand = limb_points(root, angle, bend, 11, 11)
    dim = 0.28 if back else 0.0
    sleeve = p.tapered([root, joint], 10, 8.5)
    part(p, sleeve, mix(COAT, COAT_DK, dim), mix(COAT_SH, COAT_DK, dim), None if back else COAT_HI)
    fore = p.tapered([joint, hand], 8, 7)
    part(p, fore, mix(SHIRT, SHIRT_SH, dim + 0.1), SHIRT_SH)
    bracer = p.tapered([along(joint, hand, 0.35), along(joint, hand, 0.85)], 8.4, 7.6)
    part(p, bracer, mix(LEATHER, LEATHER_SH, dim), LEATHER_SH, None if back else LEATHER_HI)
    p.fill(p.tapered([along(joint, hand, 0.5), along(joint, hand, 0.56)], 8.6, 8.4), TRIM if not back else TRIM_SH)
    h = p.ellipse(hand[0], hand[1], 4.4, 4.4)
    part(p, h, mix(SKIN, SKIN_SH, dim + 0.15), SKIN_SH, ink=1.0)
    return hand


def leg(p: Paint, root: tuple, angle: float, bend: float, tilt: float, back: bool) -> None:
    """Navy trousers into a brown boot with a folded cuff."""
    knee, foot = limb_points(root, angle, bend, 15, 14)
    dim = 0.3 if back else 0.0
    thigh = p.tapered([root, knee], 11.5, 10)
    shin = p.tapered([knee, along(knee, foot, 0.6)], 10, 9)
    trousers = np.maximum(thigh, shin)
    part(p, trousers, mix(PANTS, rgb("101226"), dim), mix(PANTS_SH, rgb("101226"), dim))
    bdir = math.atan2(foot[0] - knee[0], foot[1] - knee[1])
    toe = (foot[0] + math.cos(bdir) * 5.5 + 1.5, foot[1] - math.sin(bdir) * 5.5 + 1.0)
    boot = np.maximum(p.tapered([along(knee, foot, 0.5), foot], 10, 10.5),
                      p.ellipse((foot[0] + toe[0]) / 2 + 1, (foot[1] + toe[1]) / 2 + 1.5, 8.2, 5.2, tilt))
    part(p, boot, mix(LEATHER, rgb("1d120c"), dim), LEATHER_SH, None if back else LEATHER_HI)
    cuff = p.tapered([along(knee, foot, 0.42), along(knee, foot, 0.62)], 12.4, 12.2)
    part(p, cuff, mix(LEATHER_HI, LEATHER_SH, dim + 0.15), LEATHER_SH, ink=1.0)
    sole = p.ellipse((foot[0] + toe[0]) / 2 + 1, (foot[1] + toe[1]) / 2 + 5.2, 8.4, 1.6, tilt)
    p.fill(sole * (boot > 0.5), rgb("2c1a12"))


def pell(pose: dict) -> Paint:
    p = Paint(FW, FH)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    flare = pose.get("flare", 0.0)
    sway = pose.get("hood_tip", 0.0) - flare * 10  # hair and scarf sway, degrees
    hip = (60.0 + lean * 0.4, 119.0 + bob)
    sy = 97.0 + bob  # shoulder line
    hx, hy = 64.0 + lean * 0.8, 62.0 + bob + pose.get("head_dy", 0.0)

    # --- scarf tails (behind everything): Pell's long amber kite-tail scarf, streaming back
    w = pose.get("wave", 0.0)
    for k, (length, width, dy) in enumerate(((1.0, 10.0, 0.0), (0.75, 8.0, 4.0))):
        x0, y0 = hx - 12, sy - 6 + dy
        reach, drop = (28 + 20 * flare) * length, (26 - 22 * flare) * length
        end = (x0 - reach, y0 + drop + w * 4 + k * 3)
        pts = bezier((x0, y0), (x0 - reach * 0.35, y0 + drop * 0.1 - w * 2),
                     (x0 - reach * 0.6, y0 + drop * 0.9 + w * 3), end, 18)
        tail = p.tapered(pts, width, width * 0.35)
        part(p, tail, SCARF if k == 0 else mix(SCARF, SCARF_SH, 0.5), SCARF_SH, SCARF_HI if k == 0 else None, sd=(1.2, 2.0))
        stripe = p.tapered(pts[-6:-4], width, width)
        p.fill(stripe * tail, COAT)  # a teal band near the tip
        p.ink(stripe * tail, INK, 0.6)

    # --- coat tails behind the legs
    ct = smooth_closed([(hip[0] - 10, hip[1] - 6), (hip[0] + 4, hip[1] - 2), (hip[0] + 2, hip[1] + 13),
                        (hip[0] - 12 - flare * 10, hip[1] + 16 - flare * 8), (hip[0] - 15 - flare * 4, hip[1] + 4)], 8)
    ctm = p.poly(ct)
    part(p, ctm, COAT_SH, COAT_DK)
    p.fill(p.tapered(bezier((hip[0] + 2, hip[1] + 12), (hip[0] - 4, hip[1] + 14), (hip[0] - 8 - flare * 6, hip[1] + 15 - flare * 4),
                            (hip[0] - 12 - flare * 10, hip[1] + 15 - flare * 8), 10), 2.2, 2.0) * ctm, TRIM_SH)

    # --- back arm and leg
    arm(p, (hip[0] - 5, sy + 1), pose.get("back_arm", -20), pose.get("back_elbow", -20), back=True)
    leg(p, (hip[0] - 4, hip[1]), pose.get("back_leg", -10), pose.get("back_knee", 10), pose.get("back_foot_tilt", 0), True)
    leg(p, (hip[0] + 4, hip[1]), pose.get("front_leg", 10), pose.get("front_knee", 10), pose.get("front_foot_tilt", 0), False)

    # --- torso: teal coat open over a cream shirt, belt with buckle and pouch
    cx = hip[0] + 2
    coat = p.poly(smooth_closed([(cx - 11, sy - 4), (cx + 10, sy - 4), (cx + 14, sy + 10), (cx + 15, hip[1] + 7),
                                 (cx + 2, hip[1] + 10), (cx - 13, hip[1] + 7), (cx - 13, sy + 9)], 8, 0.8))
    part(p, coat, COAT, COAT_SH, COAT_HI, sd=(3, 1.5))
    shirt = p.poly(smooth_closed([(cx + 2, sy - 4), (cx + 9, sy - 4), (cx + 10, hip[1] + 4), (cx + 5, hip[1] + 6),
                                  (cx + 1, sy + 6)], 6, 0.6))
    part(p, shirt, SHIRT, SHIRT_SH, ink=1.0, sd=(1.5, 0))
    for side in (shirt,):  # gold trim along the coat's opening
        p.ink(np.clip(np.maximum(side, 0) * coat, 0, 1), TRIM, 1.6)
    p.ink(coat, INK, 1.1)
    belt = p.poly([(cx - 13, hip[1] - 2), (cx + 15, hip[1] - 3), (cx + 15.5, hip[1] + 3), (cx - 13, hip[1] + 4)]) * coat
    part(p, belt, LEATHER, LEATHER_SH, LEATHER_HI, ink=0.9, sd=(0, 1.4), hd=(0, -1))
    buckle = p.poly(smooth_closed([(cx + 5, hip[1] - 4), (cx + 11, hip[1] - 4.5), (cx + 11, hip[1] + 4), (cx + 5, hip[1] + 4.5)], 4, 0.3))
    part(p, buckle, TRIM, TRIM_SH, rgb("fff3c0"), ink=0.9, sd=(1, 1), hd=(-0.8, -0.8))
    pouch = p.poly(smooth_closed([(cx - 14, hip[1] + 1), (cx - 5, hip[1] + 1), (cx - 5, hip[1] + 10), (cx - 13, hip[1] + 10)], 5, 0.5))
    part(p, pouch, LEATHER, LEATHER_SH, LEATHER_HI, sd=(1.6, 1.6))
    p.fill(p.ellipse(cx - 9.5, hip[1] + 3.5, 1.6, 1.6), TRIM)

    # --- scarf wrapped round the neck, with a knot at the front
    neck = p.poly(smooth_closed([(hx - 15, sy - 9), (hx + 9, sy - 11), (hx + 12, sy - 3), (hx - 2, sy + 1), (hx - 15, sy - 1)], 8))
    part(p, neck, SCARF, SCARF_SH, SCARF_HI, sd=(0, 2.4))
    p.fill(p.tapered(bezier((hx - 12, sy - 5), (hx - 4, sy - 7), (hx + 3, sy - 7), (hx + 9, sy - 6), 8), 1.2, 1.2) * neck, SCARF_SH)
    knot = p.ellipse(hx + 8, sy - 3, 4.6, 4.2)
    part(p, knot, SCARF, SCARF_SH, SCARF_HI, ink=1.0)
    flap = p.tapered(bezier((hx + 8, sy - 1), (hx + 10, sy + 5), (hx + 8 - flare * 4, sy + 9), (hx + 6 - flare * 8, sy + 13 - flare * 3), 8), 6, 3.5)
    part(p, flap, SCARF, SCARF_SH, None, ink=1.0, sd=(1.6, 0))

    # --- head: back hair, face, ear, front hair, features
    def lock(root, mid, tip, w0, rot=0.0):
        pts = rotate(bezier(root, along(root, mid, 0.7), mid, tip, 12), rot, root)
        return p.tapered(pts, w0, 0.8)

    back_locks = [
        lock((hx - 10, hy - 22), (hx - 28, hy - 30), (hx - 40, hy - 24), 18, sway),
        lock((hx - 16, hy - 8), (hx - 34, hy - 10), (hx - 43, hy - 1), 18, sway * 0.8),
        lock((hx - 16, hy + 6), (hx - 30, hy + 10), (hx - 36, hy + 20), 15, sway * 0.6),
        lock((hx - 8, hy + 12), (hx - 20, hy + 20), (hx - 26, hy + 30), 10, sway * 0.4),
    ]
    cap = p.poly(smooth_closed([
        (hx - 22, hy + 18), (hx - 30, hy + 2), (hx - 28, hy - 16), (hx - 16, hy - 30), (hx + 2, hy - 34),
        (hx + 20, hy - 28), (hx + 30, hy - 12), (hx + 31, hy + 6),             # brow line starts on the right
        (hx + 25, hy - 4), (hx + 21, hy + 4), (hx + 16, hy - 7), (hx + 10, hy + 2), (hx + 5, hy - 8),
        (hx - 1, hy + 2), (hx - 4, hy - 6), (hx - 10, hy + 6), (hx - 13, hy - 2), (hx - 16, hy + 16)], 6, 0.45))
    cowlick = lock((hx - 2, hy - 30), (hx - 6, hy - 42), (hx - 16, hy - 46), 9, sway * 0.5)
    hair = np.maximum.reduce([cap, cowlick] + back_locks)

    face = p.poly(smooth_closed([(hx - 18, hy - 10), (hx - 6, hy - 22), (hx + 14, hy - 20), (hx + 27, hy - 4), (hx + 26, hy + 12),
                                 (hx + 16, hy + 24), (hx + 6, hy + 27), (hx - 6, hy + 23), (hx - 16, hy + 12)], 10))
    under_hair = p.poly(smooth_closed([(hx - 26, hy - 4), (hx - 8, hy - 20), (hx - 10, hy + 20), (hx - 24, hy + 16)], 6))
    part(p, under_hair, HAIR_DK, None, None, ink=0)
    part(p, face, SKIN, SKIN_SH, SKIN_HI, sd=(-2.4, 2.2), hd=(2, -1.5))

    part(p, hair, HAIR, HAIR_SH, HAIR_HI, ink=1.2, sd=(1.5, 3.0), hd=(-1.6, -2.2))
    # strands and a glossy shine band across the crown
    for (a, b, c, d) in (((hx - 6, hy - 26), (hx - 16, hy - 22), (hx - 26, hy - 18), (hx - 38, hy - 22)),
                         ((hx - 12, hy - 6), (hx - 22, hy - 6), (hx - 30, hy - 6), (hx - 40, hy - 4)),
                         ((hx + 14, hy - 18), (hx + 18, hy - 10), (hx + 20, hy - 4), (hx + 21, hy + 2)),
                         ((hx + 4, hy - 20), (hx + 6, hy - 12), (hx + 6, hy - 6), (hx + 5, hy - 2))):
        p.fill(p.tapered(bezier(a, b, c, d, 10), 1.6, 0.4) * hair, HAIR_SH, 0.9)
    shine = p.tapered(bezier((hx - 14, hy - 22), (hx - 4, hy - 30), (hx + 10, hy - 30), (hx + 20, hy - 22), 14), 2.0, 4.0)
    p.fill(shine * hair, HAIR_HI, 0.95)
    for sx in (hx - 6, hx + 4, hx + 12):
        p.fill(p.ellipse(sx, hy - 26 + abs(sx - hx - 3) * 0.12, 1.6, 2.6, -20) * hair, rgb("ffd2a0"), 0.9)
    # kite-shaped hairpin
    pin = p.poly(rotate([(hx - 16, hy - 18), (hx - 12, hy - 24), (hx - 8, hy - 18), (hx - 12, hy - 12)], 15, (hx - 12, hy - 18)))
    part(p, pin, COAT_HI, COAT, rgb("c8fff6"), ink=0.9, sd=(1, 1), hd=(-0.7, -0.7))

    ear = p.ellipse(hx - 10, hy + 6, 4.4, 6.2, 10)
    part(p, ear, SKIN, SKIN_SH, ink=1.0, sd=(1.2, 1.2))
    p.fill(p.ellipse(hx - 10, hy + 6.5, 1.6, 3.0, 10), SKIN_SH)

    eyes = pose.get("eyes", "open")
    mood = pose.get("mouth", "calm")
    for ex, scale in ((hx + 3, 0.84), (hx + 18, 1.0)):
        ey = hy + 7
        if eyes == "closed":
            p.fill(p.tapered(bezier((ex - 4.5 * scale, ey + 1), (ex - 2, ey + 3.8), (ex + 2, ey + 3.8), (ex + 4.5 * scale, ey + 1), 10),
                             1.6, 1.0), EYE_DK)
        elif eyes == "hurt":
            p.fill(p.tapered([(ex - 4 * scale, ey - 3), (ex + 3 * scale, ey), (ex - 4 * scale, ey + 3)], 1.8, 1.6), EYE_DK)
        else:
            white = p.ellipse(ex, ey + 0.5, 4.6 * scale, 6.4)
            p.fill(white, rgb("ffffff"))
            iris = p.ellipse(ex + 0.6 * scale, ey + 1.2, 3.6 * scale, 5.4) * white
            p.fill(iris, p.linear((0, ey - 4), (0, ey + 6), IRIS_TOP, IRIS_BOT))
            p.fill(p.ellipse(ex + 0.6 * scale, ey + 0.2, 1.9 * scale, 3.0) * white, EYE_DK)
            p.fill(p.ellipse(ex + 1.8 * scale, ey - 1.6, 1.4, 1.8), EYE_HI)
            p.fill(p.ellipse(ex - 0.8 * scale, ey + 4.2, 0.8, 0.8), EYE_HI, 0.9)
            p.ink(white, EYE_DK, 0.6)
            lash = p.tapered(bezier((ex - 5.2 * scale, ey - 3.2), (ex - 2, ey - 7.4), (ex + 3, ey - 7.4), (ex + 5.6 * scale, ey - 3.6), 12),
                             2.0, 3.0)
            p.fill(lash, EYE_DK)
        brow_tilt = {"shout": 2.2, "calm": 0.0}.get(mood, 0.0) * (1 if ex > hx + 10 else -1)
        if eyes == "hurt":
            brow_tilt = -2.5 * (1 if ex > hx + 10 else -1)
        p.fill(p.tapered([(ex - 4 * scale, hy - 3 - brow_tilt * 0.5), (ex + 4 * scale, hy - 3 + brow_tilt * 0.5)], 1.8, 1.2),
               HAIR_DK)
    p.fill(p.ellipse(hx + 1, hy + 15, 3.4, 2.0), BLUSH)
    p.fill(p.ellipse(hx + 21, hy + 15, 3.0, 1.8), BLUSH)
    p.fill(p.line_mask([(hx + 24.5, hy + 11), (hx + 25.5, hy + 12.5)], 0.9), SKIN_SH)  # nose
    if mood == "shout":
        mouth = p.poly(smooth_closed([(hx + 9, hy + 17), (hx + 17, hy + 16.5), (hx + 15, hy + 22), (hx + 11, hy + 22)], 6, 0.6))
        p.fill(mouth, rgb("6a1f2c"))
        p.fill(p.ellipse(hx + 13, hy + 21, 2.6, 1.4) * mouth, rgb("ff8a8a"))
        p.ink(mouth, EYE_DK, 0.6)
    else:
        p.fill(p.tapered(bezier((hx + 9, hy + 18), (hx + 11, hy + 20.2), (hx + 14, hy + 20.2), (hx + 16, hy + 17.6), 8), 1.1, 0.9),
               rgb("7a3a3a"))

    # --- front arm holding the blade
    hand = arm(p, (hip[0] + 7, sy + 1), pose.get("front_arm", 20), pose.get("front_elbow", 20), back=False)
    draw_weapon(p, hand, math.radians(pose.get("weapon", 140)))
    fist = p.ellipse(hand[0], hand[1], 4.6, 4.6)
    part(p, fist, SKIN, SKIN_SH, SKIN_HI, ink=1.0, sd=(1.4, 1.4), hd=(-1, -1))

    p.outline(OUTLINE, 2.2)
    return p


# --- Outfits: one per class. Each swaps the coat colours, trim and weapon; the rest of Pell
# (hair, scarf, face) stays, so he's recognisable in every class.
OUTFITS = {
    "wanderer": {"coat": ("2f8f95", "1f5f6b", "5cc4bd", "17434f"), "trim": ("f4cf62", "b98a2c"), "weapon": "sword"},
    "blade": {"coat": ("b8384a", "7d1f33", "ee7a7a", "561424"), "trim": ("f4cf62", "b98a2c"), "weapon": "broadsword"},
    "ink": {"coat": ("5a4ab8", "362a7a", "8f7ee6", "221650"), "trim": ("dfe3f5", "9aa0c0"), "weapon": "brush"},
    "wind": {"coat": ("3f9a5a", "24653a", "7ad08a", "16422a"), "trim": ("f0d890", "a8884a"), "weapon": "bow"},
}
WEAPON = "sword"


def use_outfit(job: str) -> None:
    """Switches the palette and weapon that pell() draws with."""
    global COAT, COAT_SH, COAT_HI, COAT_DK, TRIM, TRIM_SH, WEAPON
    o = OUTFITS[job]
    COAT, COAT_SH, COAT_HI, COAT_DK = (rgb(c) for c in o["coat"])
    TRIM, TRIM_SH = (rgb(c) for c in o["trim"])
    WEAPON = o["weapon"]


def draw_weapon(p: Paint, hand: tuple, wa: float) -> None:
    """The weapon in Pell's front hand, pointing along angle `wa` (0 = down)."""
    dx, dy = math.sin(wa), math.cos(wa)
    nx, ny = -dy, dx
    gem = rgb("fff3c0")
    if WEAPON in ("sword", "broadsword"):
        broad = WEAPON == "broadsword"
        length, half = (52, 4.8) if broad else (44, 3.5)
        guard_c = (hand[0] + dx * 5, hand[1] + dy * 5)
        tip = (hand[0] + dx * length, hand[1] + dy * length)
        mid = length - 14
        blade = p.poly([(guard_c[0] + nx * half, guard_c[1] + ny * half),
                        (guard_c[0] + dx * mid + nx * (half + 0.3), guard_c[1] + dy * mid + ny * (half + 0.3)), tip,
                        (guard_c[0] + dx * mid - nx * (half + 0.3), guard_c[1] + dy * mid - ny * (half + 0.3)),
                        (guard_c[0] - nx * half, guard_c[1] - ny * half)])
        p.fill(blade, p.linear((guard_c[0] - nx * 3, guard_c[1] - ny * 3), (guard_c[0] + nx * 3, guard_c[1] + ny * 3), STEEL_SH, STEEL))
        fuller = rgb("ffb0a0") if broad else rgb("7fd8e0")
        p.fill(p.tapered([along(guard_c, tip, 0.05), along(guard_c, tip, 0.75)], 1.6 if broad else 1.4, 1.0) * blade, fuller)
        p.fill(p.tapered([(guard_c[0] + nx * (half - 0.8) + dx * 4, guard_c[1] + ny * (half - 0.8) + dy * 4), along(guard_c, tip, 0.9)],
                         1.0, 0.5) * blade, STEEL_HI)
        p.ink(blade, INK, 1.0)
        grip = p.tapered([(hand[0] - dx * 7, hand[1] - dy * 7), guard_c], 4.2, 4.2)
        part(p, grip, COAT_SH, COAT_DK, ink=0.9)
        pommel = p.ellipse(hand[0] - dx * 8.5, hand[1] - dy * 8.5, 3.0, 3.0)
        part(p, pommel, TRIM, TRIM_SH, gem, ink=0.9, sd=(1, 1), hd=(-0.7, -0.7))
        wing = 9.5 if broad else 7.5
        guard = p.tapered([(guard_c[0] + nx * wing, guard_c[1] + ny * wing), guard_c, (guard_c[0] - nx * wing, guard_c[1] - ny * wing)],
                          4.2 if broad else 3.6, 3.6)
        part(p, guard, TRIM, TRIM_SH, gem, ink=0.9, sd=(1, 1), hd=(-0.7, -0.7))
        p.fill(p.ellipse(guard_c[0], guard_c[1], 2.2, 2.2), COAT_HI)
    elif WEAPON == "brush":
        # a long calligraphy brush: lacquered handle, gold ferrule, a glowing ink tip
        butt = (hand[0] - dx * 10, hand[1] - dy * 10)
        ferrule = (hand[0] + dx * 30, hand[1] + dy * 30)
        tip = (hand[0] + dx * 48, hand[1] + dy * 48)
        handle = p.tapered([butt, ferrule], 4.6, 4.0)
        part(p, handle, rgb("c58a52"), rgb("7d5232"), rgb("f0c08a"), ink=0.9, sd=(1, 1), hd=(-0.6, -0.6))
        ring = p.tapered([along(ferrule, tip, -0.12), along(ferrule, tip, 0.12)], 4.6, 4.6)
        part(p, ring, TRIM, TRIM_SH, rgb("ffffff"), ink=0.9, sd=(0.8, 0.8))
        bulge = along(ferrule, tip, 0.45)
        bristles = p.poly(smooth_closed([(ferrule[0] + nx * 4.6, ferrule[1] + ny * 4.6),
                                         (bulge[0] + nx * 6.0, bulge[1] + ny * 6.0), tip,
                                         (bulge[0] - nx * 6.0, bulge[1] - ny * 6.0),
                                         (ferrule[0] - nx * 4.6, ferrule[1] - ny * 4.6)], 8, 0.7))
        p.glow(bristles, rgb("c0a0ff", 0.95), 4)
        part(p, bristles, rgb("4a2aa0"), rgb("1a0f3a"), rgb("a88aff"), ink=0.9, sd=(1.4, 1.4), hd=(-1, -1))
        p.fill(p.ellipse(tip[0], tip[1], 1.8, 1.8), rgb("d8c8ff"))
        tassel = p.tapered(bezier(butt, (butt[0] - dx * 3 + 4, butt[1] - dy * 3 + 4), (butt[0] + 2, butt[1] + 8),
                                  (butt[0] + 1, butt[1] + 12), 8), 1.8, 1.0)
        part(p, tassel, SCARF, SCARF_SH, ink=0.7, sd=(0.6, 0.6))
    elif WEAPON == "bow":
        # a short recurve bow held upright across the weapon line, string to the side
        up = (hand[0] - nx * 27, hand[1] - ny * 27)
        down = (hand[0] + nx * 27, hand[1] + ny * 27)
        bend = 10.0
        for end in (up, down):
            limb = p.tapered(bezier(hand, along(hand, end, 0.35), (end[0] + dx * bend * 0.8 - (end[0] - hand[0]) * 0.1,
                                                                  end[1] + dy * bend * 0.8 - (end[1] - hand[1]) * 0.1),
                                    (end[0] + dx * bend, end[1] + dy * bend), 12), 6.4, 3.0)
            part(p, limb, rgb("8a5230"), rgb("4a2a18"), rgb("d9a866"), ink=1.0, sd=(1.2, 1.2), hd=(-0.8, -0.8))
        tip_up = (up[0] + dx * bend, up[1] + dy * bend)
        tip_down = (down[0] + dx * bend, down[1] + dy * bend)
        p.fill(p.line_mask([tip_up, (hand[0] - dx * 3, hand[1] - dy * 3), tip_down], 1.3), rgb("fff4dc"))
        wrap = p.tapered([along(hand, up, 0.18), along(hand, down, 0.18)], 4.8, 4.8)
        part(p, wrap, TRIM, TRIM_SH, ink=0.8, sd=(0.8, 0.8))
        ribbon = p.tapered(bezier(tip_up, (tip_up[0] - 5, tip_up[1] + 2), (tip_up[0] - 8, tip_up[1] + 7),
                                  (tip_up[0] - 12, tip_up[1] + 8), 8), 2.2, 1.0)
        part(p, ribbon, SCARF, SCARF_SH, ink=0.7, sd=(0.6, 0.6))


def pell_poses() -> tuple:
    frames, anims = [], {}

    def add(name: str, poses: list, fps: float, loop: bool) -> None:
        anims[name] = {"frames": list(range(len(frames), len(frames) + len(poses))), "fps": fps, "loop": loop}
        frames.extend(pell(q).result() for q in poses)

    idle = []
    for i in range(4):
        breathe = math.sin(i / 4 * 2 * math.pi)
        idle.append(dict(bob=breathe * 1.0, front_leg=6, back_leg=-8, front_knee=-4, back_knee=6,
                         front_arm=14 + breathe * 2, front_elbow=-24, weapon=62, wave=breathe, back_arm=-12 - breathe * 3,
                         eyes="closed" if i == 3 else "open"))
    add("idle", idle, 5, True)
    run = []
    for i in range(6):
        t = i / 6 * 2 * math.pi
        s = math.sin(t)
        run.append(dict(bob=-abs(math.cos(t)) * 3 + 1, lean=4, flare=0.6 + 0.2 * abs(s),
                        front_leg=s * 42, front_knee=max(0, -s) * 60 - 10, back_leg=-s * 42, back_knee=max(0, s) * 60 - 10,
                        front_arm=-s * 30 + 5, front_elbow=-50, weapon=-125, wave=s, back_arm=s * 35 - 5, back_elbow=-30))
    add("run", run, 12, True)
    add("jump", [dict(bob=-2, flare=0.3, front_leg=30, front_knee=-50, back_leg=-15, back_knee=40,
                      front_arm=-60, front_elbow=-30, weapon=110, back_arm=-60, back_elbow=-20, mouth="shout",
                      hood_tip=10)], 1, False)
    add("fall", [dict(bob=0, flare=-0.3 - k * 0.1, front_leg=20, front_knee=-20, back_leg=-20, back_knee=30,
                      front_arm=-100 - k * 10, front_elbow=20, weapon=60, back_arm=-110 + k * 10, back_elbow=-20,
                      hood_tip=-20 - k * 6) for k in range(2)], 8, True)
    add("glide", [dict(bob=-1, flare=1.0 + k * 0.15, front_leg=25, front_knee=-30, back_leg=-30, back_knee=40,
                       front_arm=-130, front_elbow=5 + k * 6, weapon=10, back_arm=-140, back_elbow=-5,
                       hood_tip=-25 + k * 8) for k in range(2)], 6, True)
    add("attack", [dict(bob=0, lean=6, flare=0.4, front_leg=30, front_knee=0, back_leg=-30, back_knee=10,
                        front_arm=-130, front_elbow=0, weapon=-60, back_arm=-30, mouth="shout"),
                   dict(bob=1, lean=8, flare=0.6, front_leg=36, front_knee=0, back_leg=-34, back_knee=10,
                        front_arm=-80, front_elbow=-10, weapon=90, back_arm=-50, mouth="shout")], 20, False)
    add("attack_up", [dict(bob=-1, flare=0.3, front_leg=15, back_leg=-15, front_arm=-170, front_elbow=0,
                           weapon=-180, back_arm=-40, mouth="shout", head_dy=-1)], 1, False)
    add("attack_down", [dict(bob=-1, flare=-0.4, front_leg=40, front_knee=-70, back_leg=-10, back_knee=60,
                             front_arm=20, front_elbow=-10, weapon=10, back_arm=-80, mouth="shout",
                             hood_tip=-25)], 1, False)
    climb = []
    for k in range(4):  # hand over hand up a rope in front of him, legs pushing
        s = math.sin(k / 4 * 2 * math.pi)
        climb.append(dict(bob=s * 1.5, lean=5, flare=-0.2, front_leg=20 + s * 25, front_knee=-60 - s * 20,
                          back_leg=-5 - s * 25, back_knee=50 + s * 20, front_arm=-150 + s * 20, front_elbow=-25,
                          weapon=160, back_arm=-165 - s * 20, back_elbow=-15, hood_tip=-10, head_dy=-1))
    add("climb", climb, 8, True)
    add("hurt", [dict(bob=1, lean=-6, flare=-0.5, front_leg=-20, front_knee=30, back_leg=-35, back_knee=30,
                      front_arm=-90, front_elbow=40, weapon=200, back_arm=-100, eyes="hurt", mouth="shout",
                      hood_tip=15)], 1, False)
    return frames, anims


# ---------------------------------------------------------------- the Hush

HUSH, HUSH_HI, HUSH_SH, HUSH_DK = rgb("c9bfe0"), rgb("f1ecff"), rgb("8577ad"), rgb("4b4070")
HUSH_EYE, HUSH_GLOW, HUSH_HOLE = rgb("f4fdff"), rgb("8fe6ff"), rgb("1d1630")
ROPE, ROPE_SH = rgb("dcb877"), rgb("94703d")
PATCH, PATCH_SH = rgb("9fcbc6"), rgb("5f8f8f")
HUSH_INK = rgb("2e2240")


def hush(phase: int, frames: int = 6) -> Paint:
    """A hush: a lost shroud from the old kite-festivals, tied with frayed rope, that creeps
    along the ground and peers out with two pale lights."""
    p = Paint(128, 88)
    t = phase / frames * 2 * math.pi
    sq = math.sin(t)  # inchworm squash: +1 tall and narrow, -1 low and long
    ground = 78.0
    top = ground - 50 - sq * 4
    back = 16 - sq * 3
    front = 108 + sq * 2

    # floppy hood tip, behind the body
    tip = p.tapered(bezier((54, top + 10), (44, top - 4), (30 - sq * 2, top - 8), (22 - sq * 3, top + 2 + math.cos(t) * 3), 16), 22, 4)
    part(p, tip, HUSH_SH, HUSH_DK, None, ink=1.1)

    # ragged hem: cloth tongues that shuffle along
    for k in range(8):
        x = back + 6 + k * (front - back - 10) / 7 + math.sin(t + k) * 2
        tongue = p.poly(smooth_closed([(x - 6, ground - 8), (x + 6, ground - 8), (x + 1 + math.sin(t + k * 1.7) * 3, ground + 2)], 4, 0.3))
        part(p, tongue, HUSH_SH if k % 2 else mix(HUSH_SH, HUSH_DK, 0.3), HUSH_DK, ink=1.0, sd=(1.5, 0))
    body = p.poly(smooth_closed([(back + 2, ground - 2), (back - 2, ground - 18), (back + 10, ground - 36 - sq * 2),
                                 (52, top), (78, top + 4), (front - 6, ground - 34 + sq), (front + 2, ground - 12),
                                 (front - 4, ground - 1), (62, ground + 1)], 10))
    p.fill(body, p.linear((0, top), (0, ground), HUSH, HUSH_SH))
    p.shade_edge(body, 4, 4, HUSH_SH, 0.9, soft=1.0)
    p.shade_edge(body, -2.4, -2.4, HUSH_HI, 0.9)
    # cloth folds
    for x in (36, 50, 64):
        p.fill(p.tapered(bezier((x + 4, top + 12 + abs(x - 52) * 0.4), (x - 2, ground - 34), (x + 3, ground - 20), (x - 1, ground - 6), 12),
                         2.6, 0.8) * body, HUSH_DK, 0.55)
    # stitched patch
    patch = p.poly(rotate([(28, ground - 30), (42, ground - 31), (43, ground - 18), (29, ground - 17)], -8, (35, ground - 24)))
    part(p, patch, PATCH, PATCH_SH, None, ink=0.9, sd=(1.4, 1.4))
    for k in range(4):
        px = 29 + k * 4.2
        p.fill(p.line_mask([(px, ground - 33 + k * 0.3), (px + 1.6, ground - 29 + k * 0.3)], 0.9), HUSH_INK)
    p.ink(body, HUSH_INK, 1.2)

    # the hollow: a dark face opening with a soft inner glow
    fx, fy = 84 + sq * 1.5, ground - 30 - sq * 2
    hole = p.poly(smooth_closed([(fx - 14, fy - 4), (fx - 4, fy - 14), (fx + 12, fy - 12), (fx + 17, fy + 2), (fx + 8, fy + 13),
                                 (fx - 8, fy + 12)], 8))
    rim = p.poly(smooth_closed([(fx - 17, fy - 5), (fx - 5, fy - 17), (fx + 14, fy - 15), (fx + 20, fy + 2), (fx + 10, fy + 16),
                                (fx - 10, fy + 15)], 8))
    part(p, rim, HUSH_HI, HUSH, None, ink=1.0, sd=(-2, -2))
    p.fill(hole, p.radial(fx + 2, fy, 16, rgb("3a2d5e"), HUSH_HOLE))
    p.ink(hole, HUSH_INK, 1.0)
    blink = phase == frames - 1
    for ex in (fx - 5, fx + 7):
        if blink:
            p.fill(p.tapered([(ex - 3.5, fy + 1), (ex + 3.5, fy + 1)], 1.6, 1.6), HUSH_EYE)
            continue
        eye = p.ellipse(ex, fy, 3.4, 5.2)
        p.glow(eye, rgb("8fe6ff", 0.9), 3.5)
        p.fill(eye, p.linear((0, fy - 5), (0, fy + 5), HUSH_EYE, HUSH_GLOW))
        p.fill(p.ellipse(ex + 0.6, fy - 1.6, 1.2, 1.6), rgb("ffffff"))
    # frayed rope tied round the neck, knot and loose ends at the back
    rope_pts = bezier((fx - 22, top + 12), (fx - 26, fy - 4), (fx - 24, fy + 10), (fx - 16, ground - 6), 16)
    rope = p.tapered(rope_pts, 4.4, 4.0) * body
    part(p, rope, ROPE, ROPE_SH, rgb("f6dfa8"), ink=0.8, sd=(1.2, 0), hd=(-1, 0))
    for k in range(5):
        a, b = rope_pts[2 + k * 3], rope_pts[3 + k * 3]
        p.fill(p.line_mask([(a[0] - 1.8, a[1]), (b[0] + 1.8, b[1] + 1)], 0.8) * rope, ROPE_SH)
    kx, ky = rope_pts[3]
    for ang in (-35, 35):  # a little bow on the knot
        loop = p.ellipse(kx - 1 + math.sin(math.radians(ang)) * 5, ky - 4, 3.2, 4.6, ang)
        part(p, loop, ROPE, ROPE_SH, None, ink=0.8, sd=(1, 1))
    knot = p.ellipse(kx - 1, ky, 4, 3.6)
    part(p, knot, ROPE, ROPE_SH, rgb("f6dfa8"), ink=0.8, sd=(1, 1), hd=(-0.8, -0.8))
    p.outline(rgb("201830"), 2.0)
    # dust motes trailing behind
    for k, (dx, dy, r) in enumerate(((-6, -10, 3.2), (-14, -20, 2.2), (-3, -26, 1.6))):
        drift = (phase + k * 2) % frames / frames
        m = p.ellipse(back + dx - drift * 8, ground + dy - drift * 6, r, r)
        p.fill(m, rgb("e6ddff", 0.55 * (1 - drift)))

    return p


# ---------------------------------------------------------------- effects

def slash(frame: int) -> Paint:
    """The spar's swing: a crescent of wind, bright on its leading edge, fading behind."""
    p = Paint(128, 96)
    grow = [0.75, 1.0, 1.05][frame]
    fade = [1.0, 0.95, 0.45][frame]
    cx, cy = 40, 48
    outer = [(cx + math.cos(a) * 52 * grow, cy + math.sin(a) * 42 * grow) for a in [i / 30 * 2.4 - 1.2 for i in range(31)]]
    inner = [(cx + 4 + math.cos(a) * 34 * grow, cy + math.sin(a) * 26 * grow) for a in [1.2 - i / 30 * 2.4 for i in range(31)]]
    m = p.poly(outer + inner)
    p.glow(m, rgb("bff6ff", 0.7 * fade), 4)
    p.fill(m, p.linear((cx + 10, 0), (cx + 54, 0), rgb("7fe0ff", 0.25 * fade), rgb("ffffff", 0.95 * fade)))
    edge = p.tapered([(cx + math.cos(a) * 51 * grow, cy + math.sin(a) * 41 * grow) for a in [i / 20 * 2.2 - 1.1 for i in range(21)]],
                     1.0, 1.0)
    p.fill(edge, rgb("ffffff", fade))
    return p


def stab(frame: int) -> Paint:
    """The Thief's dagger thrust: two quick, thin streaks (one per dagger), sharp at the front, the
    second a beat behind the first."""
    p = Paint(128, 96)
    for k, (y, delay) in enumerate(((42, 0), (56, 1))):
        t = frame - delay
        if t < 0:
            continue
        reach = [0.7, 1.0, 1.08][min(t, 2)]
        fade = [1.0, 0.9, 0.4][min(t, 2)] * (0.85 if k else 1.0)
        tip_x, tail_x = 26 + 92 * reach, 26 + 92 * reach - 70
        streak = p.poly([(tail_x, y), (tip_x - 18, y - 4.5), (tip_x, y), (tip_x - 18, y + 4.5)])
        p.glow(streak, rgb("bff6ff", 0.7 * fade), 3)
        p.fill(streak, p.linear((tail_x, 0), (tip_x, 0), rgb("7fe0ff", 0.0), rgb("ffffff", 0.95 * fade)))
        spark = p.poly([(tip_x - 6, y), (tip_x + 2, y - 7), (tip_x + 6, y), (tip_x + 2, y + 7)])
        p.fill(spark, rgb("ffffff", 0.9 * fade))
    return p


def ember(frame: int) -> Paint:
    """A small floating ember: a warm gem with a soft glow that twinkles."""
    p = Paint(32, 32)
    pulse = [1.0, 0.85, 0.7, 0.85][frame]
    core = p.poly(smooth_closed([(16, 6), (24, 16), (16, 26), (8, 16)], 5, 0.25))
    p.glow(core, rgb("ff9a3c", 0.8 * pulse), 4)
    p.fill(core, p.radial(14, 13, 12, rgb("fff2b8"), rgb("ff8a2a")))
    p.shade_edge(core, 1.5, 1.5, rgb("d4561c"))
    p.fill(p.ellipse(13.5, 12.5, 2.2, 3.0, -30), rgb("ffffff", 0.9))
    return p


if __name__ == "__main__":
    # The hero (the player) is drawn by draw_hero.py.
    # The Hush (a creature) is written by draw_enemies.py, with its faces and poses.
    # One sheet of attack effects: the sword's wide "slash" and the Thief's two-dagger "stab".
    write_sheet("slash", [slash(i).result() for i in range(3)] + [stab(i).result() for i in range(4)], 7,
                {"slash": {"frames": [0, 1, 2], "fps": 24, "loop": False},
                 "stab": {"frames": [3, 4, 5, 6], "fps": 30, "loop": False}})
    write_sheet("ember", [ember(i).result() for i in range(4)], 4, {"glow": {"frames": [0, 1, 2, 3], "fps": 8, "loop": True}})
