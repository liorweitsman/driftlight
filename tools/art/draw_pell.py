"""Pell 2.0: the player character, taller and a little more human than the first chibi Pell,
drawn in three layers so the look can be customised in game:

  body_<job>    coat, legs, scarf and back arm (one per class outfit)
  head_<style>  face and hair (one per hairstyle; any outfit can wear any hairstyle)
  arm_<job>     the front arm and the class's weapon, drawn over the head

Hair, skin and eyes are painted in neutral greys. Each layer also gets a mask sheet
(<name>_mask.png: red = hair, green = skin, blue = eyes) that the pell_tint shader uses to
colour them with the player's chosen colours, so every colour works with every hairstyle.
The masks are found by drawing each frame with that region in black and again in white.

    python3 tools/art/draw_pell.py [body|head|arm ...]   -> assets/sprites/pell2_<layer>/
    then python3 tools/art/make_spriteframes.py pell2_...

Sprites are drawn at 4x and shown at 0.25, like the rest of the art.
"""
from __future__ import annotations

import math
import sys

import numpy as np
from PIL import Image

import draw_characters as dc
from draw_characters import FH, FW, INK, OUTLINE, along, limb_points, part
from paint import Paint, bezier, mix, rgb, rotate, smooth_closed, write_sheet

dc.RICH = True  # four-tone shading, like the creatures

# Neutral greys for the tinted regions; the shader divides by the base grey and multiplies by
# the chosen colour, so the shading survives (keep in step with scripts/components/pell_look.gd).
NEUTRAL = {
    "hair": (rgb("b8b8b8"), rgb("808080"), rgb("ebebeb"), rgb("5c5c5c")),
    "skin": (rgb("e0e0e0"), rgb("b3b3b3"), rgb("f7f7f7")),
    "eyes": (rgb("5a5a5a"), rgb("cccccc")),
}
P: dict = {}


def palette(region_override: dict | None = None) -> None:
    """Sets the colours the painters use: neutral greys, or one region forced to a flat colour."""
    hair, skin, eyes = NEUTRAL["hair"], NEUTRAL["skin"], NEUTRAL["eyes"]
    over = region_override or {}
    if "hair" in over:
        hair = (over["hair"],) * 4
    if "skin" in over:
        skin = (over["skin"],) * 3
    if "eyes" in over:
        eyes = (over["eyes"],) * 2
    P.update(hair=hair[0], hair_sh=hair[1], hair_hi=hair[2], hair_dk=hair[3],
             skin=skin[0], skin_sh=skin[1], skin_hi=skin[2], iris_top=eyes[0], iris_bot=eyes[1])


palette()

# Proportions (px in the 128x160 frame): chibi, like classic 2D MMO heroes: a big head with big
# eyes on a small body (the head is about two fifths of the height), feet on the same line as before.
HIP_Y, SHOULDER_Y = 114.0, 86.0
HEAD_SCALE = 0.86          # the head is painted at full size and scaled down by this
HEAD_X, HEAD_Y = 63.0, 56.0  # where the head's centre lands in the frame
THIGH, SHIN = 17.0, 16.5
UPPER_ARM, FOREARM = 12.5, 11.5
HB = 80.0, 92.0            # head centre on its own, larger canvas


def frame_anchors(pose: dict) -> tuple:
    bob, lean = pose.get("bob", 0.0), pose.get("lean", 0.0)
    hip = (60.0 + lean * 0.4, HIP_Y + bob)
    sy = SHOULDER_Y + bob
    head = (HEAD_X + lean * 0.8, HEAD_Y + bob + pose.get("head_dy", 0.0))
    return hip, sy, head


# ---------------------------------------------------------------- limbs

def arm(p: Paint, root: tuple, angle: float, bend: float, back: bool) -> tuple:
    joint, hand = limb_points(root, angle, bend, UPPER_ARM, FOREARM)
    dim = 0.28 if back else 0.0
    sleeve = p.tapered([root, joint], 9.5, 8)
    part(p, sleeve, mix(dc.COAT, dc.COAT_DK, dim), mix(dc.COAT_SH, dc.COAT_DK, dim), None if back else dc.COAT_HI)
    fore = p.tapered([joint, hand], 7.6, 6.6)
    part(p, fore, mix(dc.SHIRT, dc.SHIRT_SH, dim + 0.1), dc.SHIRT_SH)
    bracer = p.tapered([along(joint, hand, 0.35), along(joint, hand, 0.85)], 8.0, 7.2)
    part(p, bracer, mix(dc.LEATHER, dc.LEATHER_SH, dim), dc.LEATHER_SH, None if back else dc.LEATHER_HI)
    p.fill(p.tapered([along(joint, hand, 0.5), along(joint, hand, 0.56)], 8.2, 8.0), dc.TRIM if not back else dc.TRIM_SH)
    h = p.ellipse(hand[0], hand[1], 4.0, 4.2)
    part(p, h, mix(P["skin"], P["skin_sh"], dim + 0.15), P["skin_sh"], ink=1.0)
    return hand


def leg(p: Paint, root: tuple, angle: float, bend: float, tilt: float, back: bool) -> None:
    knee, foot = limb_points(root, angle, bend, THIGH, SHIN)
    dim = 0.3 if back else 0.0
    trousers = np.maximum(p.tapered([root, knee], 11, 9.4), p.tapered([knee, along(knee, foot, 0.6)], 9.4, 8.4))
    part(p, trousers, mix(dc.PANTS, rgb("101226"), dim), mix(dc.PANTS_SH, rgb("101226"), dim))
    bdir = math.atan2(foot[0] - knee[0], foot[1] - knee[1])
    toe = (foot[0] + math.cos(bdir) * 5.5 + 1.5, foot[1] - math.sin(bdir) * 5.5 + 1.0)
    boot = np.maximum(p.tapered([along(knee, foot, 0.55), foot], 9.6, 10),
                      p.ellipse((foot[0] + toe[0]) / 2 + 1, (foot[1] + toe[1]) / 2 + 1.5, 8.0, 5.0, tilt))
    part(p, boot, mix(dc.LEATHER, rgb("1d120c"), dim), dc.LEATHER_SH, None if back else dc.LEATHER_HI)
    cuff = p.tapered([along(knee, foot, 0.48), along(knee, foot, 0.64)], 11.8, 11.6)
    part(p, cuff, mix(dc.LEATHER_HI, dc.LEATHER_SH, dim + 0.15), dc.LEATHER_SH, ink=1.0)
    sole = p.ellipse((foot[0] + toe[0]) / 2 + 1, (foot[1] + toe[1]) / 2 + 5.0, 8.2, 1.6, tilt)
    p.fill(sole * (boot > 0.5), rgb("2c1a12"))
    strap = p.tapered([along(knee, foot, 0.78), along(knee, foot, 0.86)], 10.6, 10.4) * (boot > 0.5)
    p.fill(strap, mix(dc.LEATHER_SH, rgb("1d120c"), dim + 0.2))  # a strap across the boot with a little buckle
    bx, by = along(knee, foot, 0.82)
    p.fill(p.ellipse(bx + 3, by, 1.6, 1.6), mix(dc.TRIM, dc.TRIM_SH, dim + 0.2))


# ---------------------------------------------------------------- layer 1: body

def body(pose: dict) -> Paint:
    p = Paint(FW, FH)
    hip, sy, (hx, hy) = frame_anchors(pose)
    flare = pose.get("flare", 0.0)
    w = pose.get("wave", 0.0)
    nx = hx - 2  # the neck, under the scaled head
    for k, (length, width, dy) in enumerate(((1.0, 9.0, 0.0), (0.75, 7.0, 4.0))):  # scarf tails
        x0, y0 = nx - 9, sy - 5 + dy
        reach, drop = (28 + 20 * flare) * length, (30 - 24 * flare) * length
        pts = bezier((x0, y0), (x0 - reach * 0.35, y0 + drop * 0.1 - w * 2),
                     (x0 - reach * 0.6, y0 + drop * 0.9 + w * 3), (x0 - reach, y0 + drop + w * 4 + k * 3), 18)
        tail = p.tapered(pts, width, width * 0.35)
        part(p, tail, dc.SCARF if k == 0 else mix(dc.SCARF, dc.SCARF_SH, 0.5), dc.SCARF_SH,
             dc.SCARF_HI if k == 0 else None, sd=(1.2, 2.0))
        stripe = p.tapered(pts[-6:-4], width, width)
        p.fill(stripe * tail, dc.COAT)
        p.ink(stripe * tail, INK, 0.6)
    # long coat tails behind the legs
    ct = smooth_closed([(hip[0] - 10, hip[1] - 8), (hip[0] + 4, hip[1] - 4), (hip[0] + 2, hip[1] + 18),
                        (hip[0] - 12 - flare * 12, hip[1] + 22 - flare * 10), (hip[0] - 15 - flare * 5, hip[1] + 6)], 8)
    ctm = p.poly(ct)
    part(p, ctm, dc.COAT_SH, dc.COAT_DK)
    arm(p, (hip[0] - 5, sy + 2), pose.get("back_arm", -20), pose.get("back_elbow", -20), back=True)
    leg(p, (hip[0] - 4, hip[1]), pose.get("back_leg", -10), pose.get("back_knee", 10), pose.get("back_foot_tilt", 0), True)
    leg(p, (hip[0] + 4, hip[1]), pose.get("front_leg", 10), pose.get("front_knee", 10), pose.get("front_foot_tilt", 0), False)
    # neck
    neck = p.tapered([(nx + 1, sy - 16), (nx + 1, sy - 2)], 8.5, 9.5)
    part(p, neck, P["skin"], P["skin_sh"], ink=1.0, sd=(-1.5, 1.5))
    # torso: a fitted coat over a cream shirt, narrower at the waist
    cx = hip[0] + 2
    coat = p.poly(smooth_closed([(cx - 12, sy - 4), (cx + 11, sy - 4), (cx + 13, sy + 10), (cx + 10, hip[1] - 6),
                                 (cx + 15, hip[1] + 9), (cx + 2, hip[1] + 13), (cx - 13, hip[1] + 9), (cx - 10, hip[1] - 6),
                                 (cx - 13, sy + 9)], 8, 0.8))
    part(p, coat, dc.COAT, dc.COAT_SH, dc.COAT_HI, sd=(3, 1.5))
    shirt = p.poly(smooth_closed([(cx - 1, sy - 4), (cx + 10, sy - 4), (cx + 8, sy + 10), (cx + 6, hip[1] - 4),
                                  (cx + 3, sy + 10)], 6, 0.6))
    part(p, shirt, dc.SHIRT, dc.SHIRT_SH, ink=0.8, sd=(1.5, 0))
    lapel = p.tapered([(cx + 2, sy - 3), (cx + 3.5, sy + 10), (cx + 6, hip[1] - 4)], 1.6, 1.0) * coat
    p.fill(lapel, dc.TRIM)
    for fx, top in ((cx - 6, sy + 12), (cx - 1, sy + 16)):  # cloth folds where the coat gathers at the waist
        p.fill(p.tapered(bezier((fx, top), (fx + 1, top + 6), (fx - 1, hip[1] - 2), (fx + 1, hip[1] + 8), 10), 1.4, 0.4) * coat,
               dc.COAT_SH, 0.8)
    hem = p.tapered(bezier((cx - 13, hip[1] + 8), (cx - 6, hip[1] + 12), (cx + 6, hip[1] + 12), (cx + 15, hip[1] + 8), 16), 2.6, 2.6) * coat
    p.fill(hem, dc.TRIM)  # a gold band along the coat's hem
    p.shade_edge(hem, 0, 1, dc.TRIM_SH)
    for by in (sy + 3, sy + 11):  # brass buttons beside the lapel
        btn = p.ellipse(cx + 8.6, by, 1.9, 1.9)
        part(p, btn, dc.TRIM, dc.TRIM_SH, rgb("fff3c0"), ink=0.6, sd=(0.6, 0.6), hd=(-0.5, -0.5))
    p.ink(coat, INK, 1.1)
    belt = p.poly([(cx - 12, hip[1] - 2), (cx + 14, hip[1] - 3), (cx + 14.5, hip[1] + 3), (cx - 12, hip[1] + 4)]) * coat
    part(p, belt, dc.LEATHER, dc.LEATHER_SH, dc.LEATHER_HI, ink=0.9, sd=(0, 1.4), hd=(0, -1))
    buckle = p.poly(smooth_closed([(cx + 4, hip[1] - 4), (cx + 10, hip[1] - 4.5), (cx + 10, hip[1] + 4), (cx + 4, hip[1] + 4.5)], 4, 0.3))
    part(p, buckle, dc.TRIM, dc.TRIM_SH, rgb("fff3c0"), ink=0.9, sd=(1, 1), hd=(-0.8, -0.8))
    pouch = p.poly(smooth_closed([(cx - 13, hip[1] + 1), (cx - 5, hip[1] + 1), (cx - 5, hip[1] + 10), (cx - 12, hip[1] + 10)], 5, 0.5))
    part(p, pouch, dc.LEATHER, dc.LEATHER_SH, dc.LEATHER_HI, sd=(1.6, 1.6))
    # scarf round the neck with a knot and a short flap
    wrap = p.poly(smooth_closed([(nx - 11, sy - 7), (nx + 8, sy - 9), (nx + 10, sy - 2), (nx - 1, sy + 2), (nx - 11, sy)], 8))
    part(p, wrap, dc.SCARF, dc.SCARF_SH, dc.SCARF_HI, sd=(0, 2.2))
    knot = p.ellipse(nx + 7, sy - 2, 4.0, 3.8)
    part(p, knot, dc.SCARF, dc.SCARF_SH, dc.SCARF_HI, ink=1.0)
    flap = p.tapered(bezier((nx + 7, sy), (nx + 9, sy + 6), (nx + 7 - flare * 4, sy + 10), (nx + 5 - flare * 8, sy + 14 - flare * 3), 8), 5.5, 3.2)
    part(p, flap, dc.SCARF, dc.SCARF_SH, None, ink=1.0, sd=(1.6, 0))
    p.outline(OUTLINE, 2.2)
    return p


# ---------------------------------------------------------------- layer 2: head (per hairstyle)

STYLES = ("spiky", "neat", "ponytail", "long")


def head_big(pose: dict, style: str) -> Paint:
    """The head on its own canvas at full painting size (scaled down when placed)."""
    p = Paint(170, 170)
    hx, hy = HB
    sway = pose.get("hood_tip", 0.0) - pose.get("flare", 0.0) * 10

    def lock(root, mid, tip, w0, rot=0.0, w1=0.8):
        pts = rotate(bezier(root, along(root, mid, 0.7), mid, tip, 12), rot, root)
        return p.tapered(pts, w0, w1)

    if style == "spiky":
        back = [lock((hx - 10, hy - 22), (hx - 28, hy - 30), (hx - 40, hy - 24), 18, sway),
                lock((hx - 16, hy - 8), (hx - 34, hy - 10), (hx - 43, hy - 1), 18, sway * 0.8),
                lock((hx - 16, hy + 6), (hx - 30, hy + 10), (hx - 36, hy + 20), 15, sway * 0.6),
                lock((hx - 8, hy + 12), (hx - 20, hy + 20), (hx - 26, hy + 30), 10, sway * 0.4),
                lock((hx - 2, hy - 30), (hx - 6, hy - 42), (hx - 16, hy - 46), 9, sway * 0.5)]
        fringe = [(hx + 31, hy + 6), (hx + 25, hy - 4), (hx + 21, hy + 4), (hx + 16, hy - 7), (hx + 10, hy + 2), (hx + 5, hy - 8),
                  (hx - 1, hy + 2), (hx - 4, hy - 6), (hx - 10, hy + 6), (hx - 13, hy - 2), (hx - 16, hy + 16)]
    elif style == "neat":
        back = [lock((hx - 14, hy - 4), (hx - 26, hy + 4), (hx - 26, hy + 16), 16, sway * 0.3),
                lock((hx - 8, hy + 6), (hx - 16, hy + 16), (hx - 18, hy + 24), 12, sway * 0.2)]
        fringe = [(hx + 30, hy + 2), (hx + 26, hy - 4), (hx + 18, hy - 6), (hx + 8, hy - 6), (hx - 2, hy - 2),
                  (hx - 8, hy + 2), (hx - 14, hy + 4), (hx - 18, hy + 14)]
    elif style == "ponytail":
        tie = (hx - 22, hy - 10)
        back = [lock(tie, (tie[0] - 22, tie[1] + 2 - sway * 0.3), (tie[0] - 34 - sway * 0.2, tie[1] + 26 + sway * 0.3), 16, sway, 3),
                lock((tie[0] - 4, tie[1] + 4), (tie[0] - 18, tie[1] + 14), (tie[0] - 26, tie[1] + 34), 10, sway * 0.8, 2)]
        fringe = [(hx + 31, hy + 4), (hx + 24, hy - 6), (hx + 16, hy - 2), (hx + 8, hy - 10), (hx, hy - 2), (hx - 6, hy - 8),
                  (hx - 12, hy + 2), (hx - 16, hy + 12)]
    else:  # long
        back = [lock((hx - 16, hy - 18), (hx - 30, hy + 4), (hx - 30 - sway * 0.2, hy + 46), 24, sway * 0.5, 8),
                lock((hx - 6, hy - 4), (hx - 16, hy + 20), (hx - 16 - sway * 0.2, hy + 50), 20, sway * 0.4, 6),
                lock((hx + 22, hy - 6), (hx + 28, hy + 14), (hx + 24, hy + 30), 10, -sway * 0.1, 4)]
        fringe = [(hx + 31, hy + 10), (hx + 28, hy - 2), (hx + 20, hy - 10), (hx + 12, hy - 12), (hx + 6, hy - 18),
                  (hx + 2, hy - 8), (hx - 6, hy - 4), (hx - 14, hy + 4), (hx - 18, hy + 16)]
    cap = p.poly(smooth_closed([(hx - 22, hy + 18), (hx - 30, hy + 2), (hx - 28, hy - 16), (hx - 16, hy - 30), (hx + 2, hy - 34),
                                (hx + 20, hy - 28), (hx + 30, hy - 12)] + fringe, 6, 0.45))
    hair = np.maximum.reduce([cap] + back)
    face = p.poly(smooth_closed([(hx - 18, hy - 10), (hx - 6, hy - 22), (hx + 14, hy - 20), (hx + 27, hy - 4), (hx + 27, hy + 10),
                                 (hx + 18, hy + 23), (hx + 8, hy + 29), (hx - 4, hy + 25), (hx - 15, hy + 12)], 10))
    under = p.poly(smooth_closed([(hx - 26, hy - 4), (hx - 8, hy - 20), (hx - 10, hy + 20), (hx - 24, hy + 16)], 6))
    part(p, under, P["hair_dk"], None, None, ink=0)
    part(p, face, P["skin"], P["skin_sh"], P["skin_hi"], sd=(-2.4, 2.2), hd=(2, -1.5))
    part(p, hair, P["hair"], P["hair_sh"], P["hair_hi"], ink=1.4, sd=(1.5, 3.0), hd=(-1.6, -2.2))
    for (a, b, c, d) in (((hx - 6, hy - 26), (hx - 16, hy - 22), (hx - 26, hy - 18), (hx - 36, hy - 18)),
                         ((hx + 14, hy - 18), (hx + 18, hy - 10), (hx + 20, hy - 4), (hx + 21, hy + 2)),
                         ((hx + 4, hy - 22), (hx + 6, hy - 14), (hx + 6, hy - 8), (hx + 5, hy - 4))):
        p.fill(p.tapered(bezier(a, b, c, d, 10), 1.8, 0.4) * hair, P["hair_sh"], 0.9)
    halo = p.tapered(bezier((hx - 22, hy - 16), (hx - 10, hy - 31), (hx + 10, hy - 31), (hx + 24, hy - 18), 18), 2.4, 4.2)
    p.fill(p.blur_mask(halo, 0.5) * hair, P["hair_hi"], 0.95)  # the halo of shine around the crown
    for dx in (-12, -2, 9):  # bright dashes on the halo
        p.fill(p.ellipse(hx + dx, hy - 27 - abs(dx) * 0.15, 3.0, 1.4, -dx * 2) * hair, P["hair_hi"])
    if style == "neat":  # a side-swept fringe with a clear parting
        swoop = p.tapered(bezier((hx - 4, hy - 32), (hx + 10, hy - 26), (hx + 22, hy - 14), (hx + 28, hy + 4), 16), 13, 2)
        part(p, swoop, P["hair"], P["hair_sh"], P["hair_hi"], ink=1.2, sd=(1.2, 2.0), hd=(-1.2, -1.6))
        p.fill(p.tapered(bezier((hx - 2, hy - 30), (hx + 10, hy - 24), (hx + 18, hy - 14), (hx + 22, hy - 4), 12), 1.6, 0.4),
               P["hair_sh"])
        p.fill(p.tapered(bezier((hx - 8, hy - 32), (hx - 14, hy - 26), (hx - 20, hy - 18), (hx - 24, hy - 8), 12), 1.6, 0.4) * hair,
               P["hair_sh"])
    if style == "ponytail":
        band = p.ellipse(hx - 24, hy - 9, 4.5, 5.5, 20)
        part(p, band, dc.SCARF, dc.SCARF_SH, ink=1.0, sd=(1, 1))
    if style == "spiky":  # the kite-shaped hairpin
        pin = p.poly(rotate([(hx - 16, hy - 18), (hx - 12, hy - 24), (hx - 8, hy - 18), (hx - 12, hy - 12)], 15, (hx - 12, hy - 18)))
        part(p, pin, dc.COAT_HI, dc.COAT, rgb("c8fff6"), ink=0.9, sd=(1, 1), hd=(-0.7, -0.7))
    if style != "long":
        ear = p.ellipse(hx - 10, hy + 6, 4.2, 6.0, 10)
        part(p, ear, P["skin"], P["skin_sh"], ink=1.0, sd=(1.2, 1.2))
        p.fill(p.ellipse(hx - 10, hy + 6.5, 1.5, 2.8, 10), P["skin_sh"])
    eyes, mood = pose.get("eyes", "open"), pose.get("mouth", "calm")
    for ex, scale in ((hx + 3, 0.86), (hx + 19, 1.0)):  # big, glossy eyes (the near one a little larger)
        ey = hy + 6
        far = ex < hx + 10
        if eyes == "closed":
            p.fill(p.tapered(bezier((ex - 5 * scale, ey + 1), (ex - 2, ey + 4.4), (ex + 2, ey + 4.4), (ex + 5 * scale, ey + 1), 10),
                             2.0, 1.2), dc.EYE_DK)
        elif eyes == "hurt":
            p.fill(p.tapered([(ex - 4.4 * scale, ey - 4), (ex + 3.6 * scale, ey), (ex - 4.4 * scale, ey + 4)], 2.2, 1.8), dc.EYE_DK)
        else:
            white = p.poly(smooth_closed([(ex - 5.4 * scale, ey - 4.5), (ex + 0.5, ey - 7.2), (ex + 5.6 * scale, ey - 4.8),
                                          (ex + 5.2 * scale, ey + 4.6), (ex, ey + 7.6), (ex - 4.8 * scale, ey + 4.4)], 8, 0.7))
            p.fill(white, rgb("ffffff"))
            p.shade_edge(white, 0, 2.2, rgb("dfe4f0"))  # the lid's shadow on the white
            iris = p.ellipse(ex + 0.6 * scale, ey + 1.0, 4.4 * scale, 6.4) * white
            p.fill(iris, p.linear((0, ey - 5), (0, ey + 7), P["iris_top"], P["iris_bot"]))
            p.shade_edge(iris, 0, 2.6, P["iris_top"], 0.7)  # darker under the lid
            p.fill(p.ellipse(ex + 0.6 * scale, ey + 4.2, 2.6 * scale, 1.6) * iris, P["iris_bot"], 0.9)  # a glow low in the iris
            p.fill(p.ellipse(ex + 0.6 * scale, ey + 0.8, 2.0 * scale, 3.2) * white, dc.EYE_DK)
            p.fill(p.ellipse(ex + 2.0 * scale, ey - 2.0, 1.8 * scale, 2.2), dc.EYE_HI)  # two catch-lights
            p.fill(p.ellipse(ex - 1.6 * scale, ey + 3.6, 0.9 * scale, 1.0), dc.EYE_HI, 0.85)
            p.ink(white, dc.EYE_DK, 0.5)
            # the upper lash line: thick, sweeping out to a little flick at the outer corner
            outer = -1 if far else 1
            lid = p.tapered(bezier((ex - 6.0 * scale, ey - 3.6), (ex - 2.6, ey - 8.4), (ex + 3.2, ey - 8.6), (ex + 6.2 * scale, ey - 4.4), 14),
                            2.0, 3.0)
            p.fill(lid, dc.EYE_DK)
            fx = ex + 6.2 * scale if outer > 0 else ex - 6.0 * scale
            p.fill(p.tapered([(fx - outer * 1.2, ey - 4.6), (fx + outer * 2.4, ey - 6.6)], 1.8, 0.6), dc.EYE_DK)
            p.fill(p.tapered([(ex - 2.6 * scale, ey + 7.4), (ex + 2.8 * scale, ey + 7.2)], 0.6, 0.9), dc.EYE_DK, 0.6)
        tilt = {"shout": 2.2}.get(mood, 0.0) * (1 if ex > hx + 10 else -1)
        if eyes == "hurt":
            tilt = -2.5 * (1 if ex > hx + 10 else -1)
        p.fill(p.tapered(bezier((ex - 4.6 * scale, hy - 5 - tilt * 0.5), (ex - 1, hy - 6.6), (ex + 2, hy - 6.6),
                                (ex + 4.6 * scale, hy - 5.4 + tilt * 0.5), 10), 1.4, 1.0), P["hair_dk"])
    p.fill(p.blur_mask(p.ellipse(hx + 1, hy + 17, 4.4, 2.4), 1.0), dc.BLUSH)
    p.fill(p.blur_mask(p.ellipse(hx + 23, hy + 17, 3.8, 2.2), 1.0), dc.BLUSH)
    p.fill(p.tapered([(hx + 25, hy + 8), (hx + 27.5, hy + 13), (hx + 25, hy + 14)], 1.0, 0.8), P["skin_sh"])  # nose
    if mood == "shout":
        mouth = p.poly(smooth_closed([(hx + 11, hy + 19), (hx + 18, hy + 18.5), (hx + 16.5, hy + 23), (hx + 12.5, hy + 23)], 6, 0.6))
        p.fill(mouth, rgb("6a1f2c"))
        p.ink(mouth, dc.EYE_DK, 0.6)
    else:
        p.fill(p.tapered(bezier((hx + 11, hy + 19.5), (hx + 13, hy + 21.4), (hx + 15.5, hy + 21.4), (hx + 17.5, hy + 19), 8), 1.1, 0.9),
               rgb("7a3a3a"))
    p.outline(OUTLINE, 2.2 / HEAD_SCALE)
    return p


def head(pose: dict, style: str) -> Image.Image:
    big = head_big(pose, style).result()
    size = (round(big.width * HEAD_SCALE), round(big.height * HEAD_SCALE))
    small = big.resize(size, Image.LANCZOS)
    _, _, (hx, hy) = frame_anchors(pose)
    out = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    out.alpha_composite(small, (round(hx - HB[0] * HEAD_SCALE), round(hy - HB[1] * HEAD_SCALE)))
    return out


# ---------------------------------------------------------------- layer 3: front arm and weapon

def front_arm(pose: dict) -> Paint:
    p = Paint(FW, FH)
    hip, sy, _ = frame_anchors(pose)
    hand = arm(p, (hip[0] + 7, sy + 2), pose.get("front_arm", 20), pose.get("front_elbow", 20), back=False)
    dc.draw_weapon(p, hand, math.radians(pose.get("weapon", 140)))
    fist = p.ellipse(hand[0], hand[1], 4.3, 4.3)
    part(p, fist, P["skin"], P["skin_sh"], P["skin_hi"], ink=1.0, sd=(1.4, 1.4), hd=(-1, -1))
    p.outline(OUTLINE, 2.2)
    return p


# ---------------------------------------------------------------- sheets and masks

def poses() -> tuple:
    """The same poses and animations as the first Pell (dc.pell_poses), as pose dicts."""
    captured: list = []
    real = dc.pell
    dc.pell = lambda q: captured.append(q) or _Dummy()
    try:
        _, anims = dc.pell_poses()
    finally:
        dc.pell = real
    return captured, anims


class _Dummy:
    def result(self) -> None:
        return None


def render(layer: str, pose: dict, key: str) -> Image.Image:
    if layer == "body":
        return body(pose).result()
    if layer == "arm":
        return front_arm(pose).result()
    return head(pose, key)


def mask(layer: str, pose: dict, key: str, regions: tuple) -> Image.Image:
    """RGB = how much of each pixel is hair, skin and eyes (found by black and white renders)."""
    chans = []
    for region in ("hair", "skin", "eyes"):
        if region not in regions:
            chans.append(np.zeros((FH, FW), np.float32))
            continue
        palette({region: rgb("ffffff")})
        white = np.asarray(render(layer, pose, key), np.float32)
        palette({region: rgb("000000")})
        black = np.asarray(render(layer, pose, key), np.float32)
        chans.append(np.clip((white[..., :3] - black[..., :3]).mean(axis=2) / 255.0, 0, 1))
    palette()
    m = (np.stack(chans, axis=2) * 255).round().astype(np.uint8)
    return Image.fromarray(np.dstack([m, np.full((FH, FW), 255, np.uint8)]), "RGBA")


def write_layer(name: str, layer: str, key: str, regions: tuple) -> None:
    pose_list, anims = poses()
    palette()
    frames = [render(layer, q, key) for q in pose_list]
    write_sheet(name, frames, 8, anims)
    masks = [mask(layer, q, key, regions) for q in pose_list]
    sheet = Image.new("RGBA", (FW * 8, FH * ((len(masks) + 7) // 8)), (0, 0, 0, 255))
    for i, m in enumerate(masks):
        sheet.paste(m, ((i % 8) * FW, (i // 8) * FH))
    sheet.save(dc_sprites() / name / f"{name}_mask.png", optimize=True)


def dc_sprites():
    from paint import SPRITES
    return SPRITES


if __name__ == "__main__":
    wanted = set(sys.argv[1:]) or {"body", "head", "arm"}
    if "head" in wanted:
        for style in STYLES:
            write_layer(f"pell2_head_{style}", "head", style, ("hair", "skin", "eyes"))
    for job in dc.OUTFITS:
        dc.use_outfit(job)
        if "body" in wanted:
            write_layer(f"pell2_body_{job}", "body", job, ("skin",))
        if "arm" in wanted:
            write_layer(f"pell2_arm_{job}", "arm", job, ("skin",))
