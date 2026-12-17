"""Draws the field creatures beyond the Hush, in the same smooth style. Each is a small sprite sheet
drawn at 4x world size; run make_spriteframes.py afterwards.

    python3 tools/art/draw_enemies.py            # all of them
    python3 tools/art/draw_enemies.py gustling   # only those named

Windward Isles: the Gustling (a stray puff of wind that floats about).
Glass Reach: the Shardling (a crystal-backed beetle that crawls) and the Prism Moth (a moth with
glassy rainbow wings that flutters about).
Deepwood: the Mossling (a stump with a sprout on its head that waddles), the Thornback (a squat
boar with a back of brambles) and the Sporepuff (a floating puffball that sheds spores).
Sunfall Isles: the Nutling (a coconut that hops on little feet under a palm-leaf tuft), the
Snapclaw (a sand crab with stalk eyes and a big claw) and the Jellybloom (a floating jellyfish with
glowing tentacles).
Sandsea: the Scarabite (a gold-shelled scarab beetle), the Cactling (a little walking cactus
with a flower on its head) and the Duneray (a sand-coloured ray that glides on the hot air).
New with the varied creatures: the Tufthop (Windward: a hopping dandelion puff with a ribbon tail)
and the Geodite (Glass Reach: a boulder that hides in the ground and cracks open on crystals).
Frostpeak: the Snowbun (a round snow-rabbit puffball with ice-blue ears), the Icehorn (a stocky
mountain ram with crystal horns) and the Frostwisp (a floating snowflake spirit).
All face right; the game flips them.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import draw_characters
from draw_characters import angry_face, blink_face, hurt_face, hush, ko_face, part
from PIL import Image, ImageDraw, ImageFilter
from paint import Paint, bezier, mix, rgb, smooth_closed
from paint import write_sheet as _write_sheet

draw_characters.RICH = True  # creatures get the richer four-tone shading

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


# ---------------------------------------------------------------- the Prism Warden (boss)
WARDEN_GLASS, WARDEN_SH, WARDEN_HI = rgb("6a5ca8"), rgb("3a3070"), rgb("b8acf0")
WARDEN_DARK = rgb("2a2450")
WARDEN_SPIRES = (rgb("a8e4f4"), rgb("c8b8f4"), rgb("a8f0dc"))


def _crystal(p: Paint, base: tuple, height: float, lean: float, width: float, color: tuple, glow: float = 0.55) -> None:
    """One crystal spire: a long faceted point with a lit face and a shaded face."""
    bx, by = base
    tip = (bx + lean, by - height)
    spire = p.poly([(bx - width, by), (bx - width * 0.7 + lean * 0.6, by - height * 0.62), tip,
                    (bx + width * 0.7 + lean * 0.6, by - height * 0.62), (bx + width, by)])
    p.glow(spire, color[:3] + (glow,), 6)
    p.fill(spire, p.linear((bx - width, by - height), (bx + width, by), rgb("f4feff"), color))
    p.fill(p.poly([(bx, by), (bx + lean * 0.6, by - height * 0.62), tip, (bx + width * 0.7 + lean * 0.6, by - height * 0.62),
                   (bx + width, by)]), rgb("5c6ec8"), 0.45)
    p.ink(spire, INK, 1.3)


def prism_warden(pose: str, phase: int = 0, frames: int = 4) -> Paint:
    """The Prism Warden: a hulking golem of smoky violet glass that guards the heart of the Glass
    Wood. Crystal spires grow from its shoulders and back, its fists are crystal clubs, and an aurora
    burns in its chest. Poses: "walk" (4 frames), "windup" (crouched, glowing), "leap" (arms up).
    Faces right. Drawn at 4x on a 320x340 canvas, feet on y = 328."""
    p = Paint(320, 340)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    ground = 328.0
    crouch = 16.0 if pose == "windup" else 0.0
    lift = -10.0 if pose == "leap" else 0.0
    bob = abs(s) * 3.0 if pose == "walk" else 0.0
    top = ground - 200 + crouch + lift - bob
    # legs: short, thick pillars of dark glass
    for k, (x, sh) in enumerate(((128, 0.35), (176, 0.0))):
        step = (s if k else -s) * 10 if pose == "walk" else 0.0
        leg_top = top + 140
        leg = p.poly(smooth_closed([(x - 22 + step * 0.3, leg_top), (x + 22 + step * 0.3, leg_top),
                                    (x + 26 + step, ground - 14), (x + 30 + step, ground),
                                    (x - 26 + step, ground), (x - 22 + step, ground - 14)], 6))
        part(p, leg, mix(WARDEN_DARK, rgb("000000"), sh), mix(WARDEN_DARK, rgb("000000"), 0.4), WARDEN_SH,
             ink=1.4, sd=(3, 3))
    # back arm (behind the body)
    arm_up = pose == "leap"
    arm_swing = -s * 14 if pose == "walk" else 0.0

    def arm(shoulder: tuple, dx: float, shade: float) -> None:
        if arm_up:
            elbow, fist = (shoulder[0] + dx * 0.3, shoulder[1] - 50), (shoulder[0] + dx * 0.6, shoulder[1] - 96)
        elif pose == "windup":
            elbow, fist = (shoulder[0] + dx + 10, shoulder[1] + 34), (shoulder[0] + dx + 30, shoulder[1] + 78)
        else:
            elbow, fist = (shoulder[0] + dx + arm_swing * 0.4, shoulder[1] + 52), (shoulder[0] + dx * 1.2 + arm_swing, shoulder[1] + 100)
        limb = p.tapered([shoulder, elbow, fist], 30, 24)
        part(p, limb, mix(WARDEN_GLASS, rgb("000000"), shade), WARDEN_SH, WARDEN_HI, ink=1.4, sd=(3, 3))
        club = p.poly(smooth_closed([(fist[0] - 22, fist[1] - 14), (fist[0] + 18, fist[1] - 20), (fist[0] + 30, fist[1] + 6),
                                     (fist[0] + 12, fist[1] + 30), (fist[0] - 20, fist[1] + 22)], 6))
        p.glow(club, rgb("a8e4f4", 0.5), 6)
        p.fill(club, p.linear((fist[0] - 20, fist[1] - 20), (fist[0] + 30, fist[1] + 30), rgb("e8fbff"),
                              mix(rgb("6ab8e0"), rgb("000000"), shade)))
        p.ink(club, INK, 1.3)

    arm((112, top + 62), -22, 0.35)
    # back spires
    for k, (bx, h, lean) in enumerate(((112, 96, -26), (140, 120, -12), (168, 104, 4), (196, 80, 16))):
        _crystal(p, (bx, top + 40 + abs(bx - 150) * 0.12), h + (12 if pose == "windup" else 0), lean, 16,
                 WARDEN_SPIRES[k % 3], 0.75 if pose == "windup" else 0.5)
    # body: a big rounded block of smoky glass, leaning forward
    body = p.poly(smooth_closed([(96, top + 50), (128, top + 24), (196, top + 22), (232, top + 50), (238, top + 110),
                                 (214, top + 148), (120, top + 150), (94, top + 112)], 12))
    p.glow(body, rgb("b8acf0", 0.35), 6)
    part(p, body, WARDEN_GLASS, WARDEN_SH, WARDEN_HI, ink=1.6, sd=(5, 6), hd=(-4, -4))
    # facets on the body
    for a, b in (((130, top + 40), (150, top + 90)), ((150, top + 90), (126, top + 136)), ((196, top + 38), (214, top + 96))):
        p.fill(p.line_mask([a, b], 2.0), WARDEN_SH, 0.6)
    # the aurora heart in its chest
    core_r = 22 + (6 if pose == "windup" else 0)
    core = p.ellipse(186, top + 88, core_r * 0.85, core_r)
    p.glow(core, rgb("8ff0c8", 0.95), 16 if pose == "windup" else 10)
    p.fill(core, p.radial(186, top + 84, core_r, rgb("ffffff"), rgb("6ad8a8")))
    p.fill(p.ellipse(180, top + 80, 6, 9), rgb("e0b8ff"), 0.7)
    p.ink(core, INK, 1.2)
    # head: small, low between the shoulders, a heavy brow and two glowing eyes
    head = p.poly(smooth_closed([(214, top + 22), (254, top + 18), (272, top + 38), (266, top + 62), (222, top + 64)], 8))
    part(p, head, WARDEN_DARK, mix(WARDEN_DARK, rgb("000000"), 0.4), WARDEN_SH, ink=1.4, sd=(3, 3))
    for ex in (242, 258):
        if pose == "walk" and phase == frames - 1:
            p.fill(p.tapered([(ex - 5, top + 38), (ex + 5, top + 38)], 2.4, 2.4), rgb("bff4ff"))
            continue
        eye = p.ellipse(ex, top + 38, 4.5, 5.5)
        p.glow(eye, rgb("ff9ad8" if pose == "windup" else "8ff0ff", 0.95), 6)
        p.fill(eye, rgb("ffffff"))
    _crystal(p, (246, top + 22), 30, 12, 7, WARDEN_SPIRES[0])  # a horn of crystal
    # front shoulder spire and front arm
    _crystal(p, (196, top + 46), 48 + (10 if pose == "windup" else 0), 8, 12, WARDEN_SPIRES[2])
    arm((214, top + 64), 18, 0.0)
    p.outline(rgb("1c1a34"), 2.0)
    return p


def warden_shard() -> Paint:
    """A falling crystal shard: a long point, tip down, trailing light. 64x128 (shown at 16x32)."""
    p = Paint(64, 128)
    shard = p.poly([(32, 124), (18, 60), (24, 18), (32, 6), (42, 20), (46, 60)])
    p.glow(shard, rgb("a8e4f4", 0.8), 6)
    p.fill(shard, p.linear((18, 10), (46, 124), rgb("f4feff"), rgb("8ab8f0")))
    p.fill(p.poly([(32, 124), (32, 6), (42, 20), (46, 60)]), rgb("5c6ec8"), 0.45)
    p.ink(shard, INK, 1.2)
    p.outline(rgb("1c1a34"), 1.4)
    return p


def warden_glint() -> Paint:
    """The warning glint where a shard will fall: a four-pointed star of light. 64x64."""
    p = Paint(64, 64)
    star = p.poly([(32, 2), (37, 27), (62, 32), (37, 37), (32, 62), (27, 37), (2, 32), (27, 27)])
    p.glow(star, rgb("ffe8a8", 0.9), 8)
    p.fill(star, p.radial(32, 32, 30, rgb("ffffff"), rgb("ffd04a")))
    return p


def warden_shockwave() -> Paint:
    """A wave of crystal spikes bursting out of the ground, running right. 192x96 (48x24)."""
    p = Paint(192, 96)
    for k, (x, h) in enumerate(((150, 70), (118, 56), (88, 44), (58, 32), (30, 20))):
        _crystal(p, (x, 92), h, 10 - k * 2, 14 - k, WARDEN_SPIRES[k % 3], 0.6)
    return p


def mossling(phase: int, frames: int = 6) -> Paint:
    """A Mossling: a little tree stump that woke up, with mossy shoulders, root feet that shuffle,
    a leafy sprout on top and two round, sleepy eyes in a hollow."""
    p = Paint(112, 112)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    ground = 106.0
    bark, bark_sh, bark_hi = rgb("9a7050"), rgb("5a3e28"), rgb("c8a07a")
    for k, d in enumerate((-1, 1)):  # root feet
        step = s * 4 * d
        foot = p.tapered(bezier((56 + d * 10, ground - 14), (56 + d * 16 + step, ground - 6), (56 + d * 20 + step, ground - 1),
                                (56 + d * 26 + step, ground), 8), 9, 5)
        part(p, foot, mix(bark, bark_sh, 0.3 if d < 0 else 0), bark_sh, ink=1.0, sd=(1, 1.4))
    bob = abs(s) * 2
    body = p.poly(smooth_closed([(30, ground - 12), (32, ground - 60 - bob), (44, ground - 70 - bob), (70, ground - 70 - bob),
                                 (82, ground - 58 - bob), (84, ground - 12), (56, ground - 6)], 8, 0.7))
    part(p, body, bark, bark_sh, bark_hi, ink=1.2, sd=(4, 2), hd=(-2.4, -1.4))
    for k in range(4):  # bark grooves
        gx = 38 + k * 12
        p.fill(p.tapered([(gx, ground - 58 - bob), (gx + 2, ground - 34), (gx, ground - 14)], 1.8, 1.0) * body, bark_sh, 0.6)
    top = p.ellipse(57, ground - 68 - bob, 25, 6)
    p.fill(top, rgb("e8c898"))
    p.ink(p.ellipse(57, ground - 68 - bob, 15, 3.4), rgb("a8805a"), 1.0)
    p.ink(top, INK, 1.0)
    moss = p.poly(smooth_closed([(28, ground - 56 - bob), (46, ground - 66 - bob), (60, ground - 60 - bob), (48, ground - 48),
                                 (32, ground - 40)], 8))
    part(p, moss * body, rgb("6abf4a"), rgb("2f7a34"), rgb("b8f070"), ink=0.8, sd=(1.5, 2))
    sprout = p.tapered(bezier((60, ground - 68 - bob), (62, ground - 78 - bob), (60 + s * 2, ground - 84 - bob),
                              (62 + s * 3, ground - 90 - bob), 8), 3, 2)
    p.fill(sprout, rgb("4a9a3a"))
    for d in (-1, 1):
        leaf = p.ellipse(62 + s * 3 + d * 9, ground - 92 - bob - d * 2, 10, 5, d * 25 + s * 8)
        part(p, leaf, rgb("7ad050"), rgb("3a8a3a"), rgb("d8ff90"), ink=1.0, sd=(1, 1.2))
    hollow = p.ellipse(68, ground - 40 - bob, 13, 11)
    p.fill(hollow, rgb("3a2418"))
    blink = phase == frames - 1
    for ex in (63, 74):
        if blink:
            p.fill(p.tapered([(ex - 3, ground - 40 - bob), (ex + 3, ground - 40 - bob)], 1.6, 1.6), rgb("f8f0a0"))
            continue
        eye = p.ellipse(ex, ground - 40 - bob, 3.4, 4.0)
        p.glow(eye, rgb("f8f0a0", 0.6), 3)
        p.fill(eye, rgb("fffbd8"))
    p.outline(rgb("201a12"), 1.4)
    return p


def thornback(phase: int, frames: int = 6) -> Paint:
    """A Thornback: a squat forest boar with a mane of bramble thorns down its back, little tusks
    and a stubborn glare. Trots on short legs."""
    p = Paint(144, 104)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    ground = 98.0
    fur, fur_sh, fur_hi = rgb("7a5a48"), rgb("4a3428"), rgb("a8806a")
    for k, x in enumerate((44, 60, 92, 106)):  # legs
        step = math.sin(t + (k % 2) * math.pi) * 6
        back = k in (1, 3)
        leg = p.tapered([(x, ground - 24), (x + step * 0.5, ground - 10), (x + step, ground)], 10, 7)
        part(p, leg, mix(fur, fur_sh, 0.45 if back else 0.1), fur_sh, ink=1.0, sd=(1.4, 0))
        p.fill(p.ellipse(x + step, ground - 2, 5.5, 3.2), rgb("2a1e18"))
    bob = abs(s) * 1.5
    body = p.poly(smooth_closed([(28, ground - 30), (36, ground - 56 - bob), (70, ground - 66 - bob), (104, ground - 60 - bob),
                                 (122, ground - 46 - bob), (130, ground - 30), (112, ground - 20), (40, ground - 20)], 10, 0.8))
    part(p, body, fur, fur_sh, fur_hi, ink=1.2, sd=(3, 4), hd=(-2, -2.4))
    for k in range(7):  # bramble thorns along the back
        x = 38 + k * 11
        base = ground - 58 - bob + abs(x - 76) * 0.12
        h = 16 - abs(k - 3) * 2 + (k % 2) * 3
        lean = -6 + k * 0.8
        thorn = p.poly([(x - 6, base + 6), (x + lean, base - h), (x + 6, base + 6)])
        part(p, thorn, rgb("6a8a3a"), rgb("3a5a24"), rgb("b8d870"), ink=0.9, sd=(1.2, 1.2))
    vine = p.tapered(bezier((36, ground - 50 - bob), (60, ground - 62 - bob), (90, ground - 62 - bob), (118, ground - 46 - bob), 20), 4, 3)
    p.fill(vine * body, rgb("4a7a30"))
    snout = p.ellipse(128, ground - 36 - bob, 10, 8)
    part(p, snout, rgb("c89a80"), rgb("8a6050"), ink=1.0, sd=(1.2, 1.2))
    for k in (-1, 1):
        p.fill(p.ellipse(130, ground - 36 - bob + k * 3, 1.6, 1.8), rgb("3a2418"))
    tusk = p.tapered(bezier((122, ground - 30 - bob), (126, ground - 28 - bob), (130, ground - 34 - bob), (131, ground - 42 - bob), 8), 3.2, 1.0)
    part(p, tusk, rgb("fff4e0"), rgb("c8b898"), ink=0.8, sd=(0.6, 0.6))
    blink = phase == frames - 1
    eye_y = ground - 48 - bob
    p.fill(p.tapered([(106, eye_y - 6), (118, eye_y - 3)], 2.6, 2.0), rgb("2a1e18"))  # a glaring brow
    if blink:
        p.fill(p.tapered([(110, eye_y), (116, eye_y)], 1.6, 1.6), rgb("2a1e18"))
    else:
        p.fill(p.ellipse(113, eye_y, 3.2, 3.4), rgb("fff0c0"))
        p.fill(p.ellipse(114, eye_y, 1.6, 2.2), rgb("2a1e18"))
    ear = p.poly(smooth_closed([(100, ground - 58 - bob), (104, ground - 72 - bob), (110, ground - 58 - bob)], 5, 0.5))
    part(p, ear, fur, fur_sh, ink=1.0)
    p.outline(rgb("1e1612"), 1.4)
    return p


def sporepuff(phase: int, frames: int = 4) -> Paint:
    """A Sporepuff: a round puffball mushroom that floats like a balloon, with a frilled skirt, a
    sleepy smile and a ring of glowing spores drifting round it."""
    p = Paint(112, 112)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    cx, cy = 56, 52 + s * 2.5
    cap, cap_sh, cap_hi = rgb("e8d0f0"), rgb("a088c0"), rgb("ffffff")
    skirt = p.poly(smooth_closed([(cx - 24, cy + 12), (cx - 18, cy + 26 + s), (cx - 8, cy + 22), (cx, cy + 28 - s), (cx + 8, cy + 22),
                                  (cx + 18, cy + 26 + s), (cx + 24, cy + 12)], 8, 0.7))
    part(p, skirt, rgb("c8b0e0"), rgb("7a60a0"), ink=1.0, sd=(0, 2))
    body = p.ellipse(cx, cy, 30, 27)
    part(p, body, cap, cap_sh, cap_hi, ink=1.2, sd=(3, 4), hd=(-3, -3))
    for k, (dx, dy, r) in enumerate(((-12, -12, 5), (6, -18, 4), (14, -6, 3.4), (-18, 2, 3))):
        spot = p.ellipse(cx + dx, cy + dy, r, r * 0.9)
        p.fill(spot, rgb("b090d8"))
    for ex in (cx + 4, cx + 16):
        p.fill(p.tapered(bezier((ex - 3.5, cy + 2), (ex - 1.5, cy + 4.5), (ex + 1.5, cy + 4.5), (ex + 3.5, cy + 2), 8), 1.8, 1.4),
               rgb("3a2a4a"))
    p.fill(p.tapered(bezier((cx + 6, cy + 10), (cx + 8, cy + 12.5), (cx + 12, cy + 12.5), (cx + 14, cy + 10), 8), 1.6, 1.4), rgb("3a2a4a"))
    for bx in (cx - 1, cx + 21):
        p.fill(p.ellipse(bx, cy + 8, 3.4, 2), rgb("ff9fc8", 0.6))
    for k in range(5):  # spores circling
        a = t * 0.5 + k * 2 * math.pi / 5
        spore = p.ellipse(cx + math.cos(a) * 42, cy + math.sin(a) * 30, 2.6, 2.6)
        p.glow(spore, rgb("e8ffa0", 0.8), 4)
        p.fill(spore, rgb("fbffe0"))
    p.outline(rgb("241a34"), 1.3)
    return p


def write_single(name: str, art: Paint) -> None:
    write_sheet(name, [art.result()], 1, {"default": {"frames": [0], "fps": 1, "loop": False}})


def nutling(phase: int, frames: int = 6) -> Paint:
    """A Nutling: a round coconut with a crack for a grin, two bright eyes, a tuft of palm leaves
    sprouting on top and stubby feet it hops along on."""
    p = Paint(112, 112)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    hop = max(0.0, s) * 9
    ground = 106.0
    shell, shell_sh, shell_hi = rgb("a8744a"), rgb("5e3a22"), rgb("d8a878")
    for d in (-1, 1):  # feet
        foot = p.ellipse(56 + d * 13 + (s * 2 if d > 0 else -s * 2), ground - 4 - hop * 0.4, 9, 5)
        part(p, foot, rgb("f0c890"), rgb("b08458"), ink=1.0, sd=(1, 1.2))
    cy = ground - 36 - hop
    squash = 1.0 + (0.06 if hop < 1 else -0.03)
    body = p.ellipse(56, cy, 30 * squash, 29 / squash)
    part(p, body, shell, shell_sh, shell_hi, ink=1.3, sd=(4, 4), hd=(-3, -3))
    for k in range(9):  # coconut fibres
        a = -2.4 + k * 0.42
        x0, y0 = 56 + math.cos(a) * 12, cy + math.sin(a) * 12
        x1, y1 = 56 + math.cos(a) * 27, cy + math.sin(a) * 26
        p.fill(p.tapered([(x0, y0), (x1, y1)], 1.4, 0.8) * body, shell_sh, 0.55)
    for k, ang in enumerate((-60, -20, 20, 60, 0)):  # leaf tuft
        a = math.radians(ang - 90)
        tip = (58 + math.cos(a) * 26 + s * 2, cy - 26 + math.sin(a) * 18)
        leaf = p.tapered(bezier((58, cy - 26), (58 + math.cos(a) * 10, cy - 34), tip, tip, 10), 6, 1)
        part(p, leaf, rgb("6ad050") if k % 2 else rgb("4ab048"), rgb("2a7a3a"), ink=0.9, sd=(0.8, 1))
    for ex in (60, 74):  # eyes
        eye = p.ellipse(ex, cy - 4, 5, 6)
        p.fill(eye, rgb("ffffff"))
        p.fill(p.ellipse(ex + 1.5, cy - 3, 2.6, 3.4), rgb("2a1e18"))
        p.fill(p.ellipse(ex + 0.5, cy - 5, 1.1, 1.1), rgb("ffffff"))
        p.ink(eye, INK, 0.9)
    grin = p.tapered(bezier((58, cy + 10), (64, cy + 15), (72, cy + 15), (78, cy + 9), 10), 2.2, 1.4)
    p.fill(grin, rgb("3a2010"))
    p.fill(p.ellipse(54, cy + 7, 3.6, 2.2), rgb("ff9a7a", 0.5))
    p.outline(rgb("2a1a10"), 1.4)
    return p


def snapclaw(phase: int, frames: int = 6) -> Paint:
    """A Snapclaw: a sand crab with a coral-red shell, eyes on stalks and one big claw it snaps
    while it scuttles sideways on six pointy legs."""
    p = Paint(144, 104)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    ground = 98.0
    shell, shell_sh, shell_hi = rgb("f06a4a"), rgb("a8382a"), rgb("ffb090")
    for k in range(6):  # legs, three each side
        side = -1 if k < 3 else 1
        j = k % 3
        x0 = 72 + side * (14 + j * 8)
        step = math.sin(t + k * 1.3) * 5
        knee = (x0 + side * (14 + j * 4), ground - 34 - step * 0.4)
        foot = (x0 + side * (22 + j * 5) + step * 0.6, ground)
        leg = np.maximum(p.tapered([(x0, ground - 26), knee], 6, 5), p.tapered([knee, foot], 5, 2))
        part(p, leg, mix(shell, shell_sh, 0.3 if side < 0 else 0), shell_sh, ink=1.0, sd=(1, 1))
    bob = abs(s) * 1.5
    body = p.poly(smooth_closed([(36, ground - 28 - bob), (48, ground - 52 - bob), (72, ground - 58 - bob), (96, ground - 52 - bob),
                                 (108, ground - 28 - bob), (72, ground - 20 - bob)], 10, 0.8))
    part(p, body, shell, shell_sh, shell_hi, ink=1.3, sd=(3, 4), hd=(-2, -3))
    for k in range(4):  # shell spots
        p.fill(p.ellipse(54 + k * 12, ground - 44 - bob - (k % 2) * 4, 3, 2.4) * body, rgb("ffd0b8"))
    snap = (math.sin(t * 2) + 1) * 0.5  # big claw opening and closing
    arm = p.tapered(bezier((100, ground - 36 - bob), (114, ground - 44), (120, ground - 52), (124, ground - 58), 10), 8, 7)
    part(p, arm, shell, shell_sh, ink=1.0, sd=(1, 1.4))
    upper = p.poly(smooth_closed([(116, ground - 58), (128, ground - 74 - snap * 6), (140, ground - 70 - snap * 6), (136, ground - 60),
                                  (126, ground - 56)], 6, 0.7))
    lower = p.poly(smooth_closed([(116, ground - 56), (138, ground - 54 + snap * 4), (140, ground - 46 + snap * 4), (124, ground - 48)], 6, 0.7))
    part(p, lower, shell, shell_sh, ink=1.1, sd=(1.4, 1.4))
    part(p, upper, shell, shell_sh, shell_hi, ink=1.1, sd=(1.4, 1.4), hd=(-1, -1.4))
    small = p.ellipse(42, ground - 34 - bob, 8, 6, 30)
    part(p, small, shell, shell_sh, ink=1.0)
    for ex in (66, 82):  # stalk eyes
        sway = s * 2
        p.fill(p.tapered([(ex, ground - 54 - bob), (ex + sway, ground - 72 - bob)], 2.6, 2.2), shell_sh)
        eye = p.ellipse(ex + sway, ground - 76 - bob, 5, 5.4)
        p.fill(eye, rgb("ffffff"))
        p.fill(p.ellipse(ex + sway + 1.5, ground - 76 - bob, 2.6, 3), rgb("1e1414"))
        p.ink(eye, INK, 0.9)
    p.fill(p.tapered(bezier((66, ground - 40 - bob), (72, ground - 36 - bob), (78, ground - 36 - bob), (84, ground - 40 - bob), 8), 1.8, 1.4),
           rgb("5a1a14"))
    p.outline(rgb("2a1210"), 1.4)
    return p


def jellybloom(phase: int, frames: int = 4) -> Paint:
    """A Jellybloom: a see-through pink jellyfish that drifts through the warm air, its bell pulsing
    and its glowing tentacles trailing below."""
    p = Paint(112, 128)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    cx, cy = 56, 46 + s * 2
    pulse = 1.0 + s * 0.06
    for k in range(5):  # tentacles
        x0 = cx - 18 + k * 9
        pts = bezier((x0, cy + 10), (x0 + math.sin(t + k) * 6, cy + 34), (x0 - math.sin(t + k) * 6, cy + 54),
                     (x0 + math.sin(t + k + 1) * 5, cy + 72 - abs(k - 2) * 6), 16)
        ten = p.tapered(pts, 3.2, 1.0)
        p.glow(ten, rgb("ffb0e0", 0.4), 3)
        p.fill(ten, rgb("ffc8ec", 0.9))
    for k in range(3):  # frilly inner arms
        x0 = cx - 8 + k * 8
        p.fill(p.tapered(bezier((x0, cy + 10), (x0 + 4, cy + 22), (x0 - 4, cy + 30), (x0 + 2, cy + 40), 10), 5, 2), rgb("f070b0", 0.8))
    bell = p.poly(smooth_closed([(cx - 30 * pulse, cy + 12), (cx - 28 * pulse, cy - 12), (cx - 14, cy - 28 / pulse), (cx + 14, cy - 28 / pulse),
                                 (cx + 28 * pulse, cy - 12), (cx + 30 * pulse, cy + 12), (cx + 18, cy + 8), (cx, cy + 12), (cx - 18, cy + 8)],
                                8, 0.75))
    p.glow(bell, rgb("ffa0d8", 0.5), 8)
    p.fill(bell, p.linear((cx, cy - 28), (cx, cy + 12), rgb("ffe0f4", 0.95), rgb("f890c8", 0.85)))
    p.shade_edge(bell, 2, 3, rgb("c8508a"), 0.6, soft=1.5)
    p.fill(p.ellipse(cx - 12, cy - 16, 8, 4, -20) * bell, rgb("ffffff", 0.8))
    for k in range(4):  # glowing dots round the rim
        d = p.ellipse(cx - 20 + k * 13, cy + 5, 2.2, 2.2)
        p.glow(d, rgb("fff0a0", 0.8), 3)
        p.fill(d, rgb("fffbe0"))
    for ex in (cx + 2, cx + 14):
        p.fill(p.ellipse(ex, cy - 4, 2.6, 3.2), rgb("4a1a3a"))
    p.fill(p.tapered(bezier((cx + 4, cy + 3), (cx + 7, cy + 5.5), (cx + 11, cy + 5.5), (cx + 13, cy + 3), 8), 1.4, 1.2), rgb("4a1a3a"))
    p.ink(bell, rgb("6a2a5a"), 1.2)
    return p


def scarabite(phase: int, frames: int = 6) -> Paint:
    """A Scarabite: a round scarab beetle with a shining gold-and-teal shell, a horn and six busy legs."""
    p = Paint(136, 100)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    ground = 94.0
    shell, shell_sh, shell_hi = rgb("e8b840"), rgb("9a6a18"), rgb("fff0a0")
    for k in range(3):  # legs
        for side in (-1, 1):
            x0 = 54 + k * 14
            step = math.sin(t + k * 2.1 + (0 if side > 0 else math.pi)) * 5
            leg = p.tapered([(x0, ground - 22), (x0 + step - 6, ground - 12), (x0 + step - 2, ground)], 4.5, 2.5)
            part(p, leg, mix(rgb("3a2a2a"), rgb("000000"), 0.3 if side < 0 else 0), rgb("1a1010"), ink=0.9, sd=(0.6, 0.6))
    bob = abs(s) * 1.5
    head = p.ellipse(104, ground - 30 - bob, 16, 13)
    part(p, head, rgb("3a4a4a"), rgb("1a2424"), rgb("6a8080"), ink=1.1, sd=(2, 2))
    horn = p.tapered(bezier((112, ground - 40 - bob), (120, ground - 50 - bob), (122, ground - 60 - bob), (118, ground - 68 - bob), 10), 6, 1.5)
    part(p, horn, rgb("3a4a4a"), rgb("1a2424"), ink=1.0, sd=(1, 1))
    body = p.ellipse(66, ground - 36 - bob, 42, 30)
    part(p, body, shell, shell_sh, shell_hi, ink=1.3, sd=(4, 4), hd=(-3, -3))
    p.fill(p.tapered([(66, ground - 64 - bob), (66, ground - 8 - bob)], 2.4, 2.4) * body, shell_sh)
    for x, y in ((48, 48), (84, 48), (56, 30), (76, 30)):  # teal enamel spots
        spot = p.ellipse(x, ground - y - bob + 12, 7, 5)
        part(p, spot * body, rgb("3ac0b0"), rgb("1a7a70"), ink=0.8, sd=(1, 1))
    p.fill(p.ellipse(52, ground - 52 - bob, 12, 5, -20) * body, rgb("ffffff", 0.6))
    eye = p.ellipse(110, ground - 32 - bob, 4, 4.5)
    p.fill(eye, rgb("fff0c0"))
    p.fill(p.ellipse(111, ground - 32 - bob, 2, 2.6), rgb("1a1010"))
    p.outline(rgb("201810"), 1.4)
    return p


def cactling(phase: int, frames: int = 6) -> Paint:
    """A Cactling: a small round cactus that waddles on two stubby roots, arms out, a pink flower
    on its head and a determined little frown."""
    p = Paint(112, 120)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    ground = 114.0
    green, green_sh, green_hi = rgb("7ac860"), rgb("2f7a40"), rgb("c8f090")
    for d in (-1, 1):
        foot = p.ellipse(56 + d * 12 + s * 3 * d, ground - 5, 10, 6)
        part(p, foot, rgb("c88a5a"), rgb("8a5a34"), ink=1.0, sd=(1, 1))
    bob = abs(s) * 2.5
    lean = s * 3
    for d in (-1, 1):  # arms
        arm = p.tapered(bezier((56 + d * 20, ground - 44 - bob), (56 + d * 32, ground - 46 - bob), (56 + d * 34, ground - 56 - bob),
                               (56 + d * 32 + lean, ground - 66 - bob), 10), 9, 8)
        part(p, arm, green, green_sh, ink=1.1, sd=(1.5, 1.5))
    body = p.poly(smooth_closed([(36, ground - 10), (32, ground - 50 - bob), (42, ground - 78 - bob), (56 + lean, ground - 86 - bob),
                                 (70, ground - 78 - bob), (80, ground - 50 - bob), (76, ground - 10)], 8, 0.8))
    part(p, body, green, green_sh, green_hi, ink=1.3, sd=(4, 2), hd=(-3, -2))
    for k in (-1, 0, 1):  # ribs
        p.fill(p.tapered([(56 + k * 12, ground - 12), (56 + k * 10 + lean, ground - 80 - bob)], 1.8, 1.0) * body, green_sh, 0.6)
    for k in range(14):  # spines
        a = k * 0.9
        x = 56 + math.cos(a) * 20 + lean * 0.5
        y = ground - 46 - bob + math.sin(a) * 30
        p.fill(p.tapered([(x, y), (x + math.cos(a) * 5, y + math.sin(a) * 5)], 1.2, 0.4), rgb("fff8d8"))
    for a in range(5):  # flower
        ang = a * 2 * math.pi / 5 + s * 0.2
        p.fill(p.ellipse(56 + lean + math.cos(ang) * 7, ground - 90 - bob + math.sin(ang) * 6, 6, 5), rgb("ff7ab0"))
    p.fill(p.ellipse(56 + lean, ground - 90 - bob, 3.4, 3.4), rgb("ffe060"))
    for ex in (60, 72):
        p.fill(p.ellipse(ex, ground - 54 - bob, 3, 3.6), rgb("1e2a14"))
        p.fill(p.tapered([(ex - 4, ground - 61 - bob), (ex + 3, ground - 59 - bob + (1 if ex > 64 else -1))], 1.6, 1.4), rgb("1e2a14"))
    p.fill(p.tapered([(62, ground - 44 - bob), (70, ground - 45 - bob)], 1.6, 1.4), rgb("1e2a14"))
    p.outline(rgb("16240e"), 1.4)
    return p


def duneray(phase: int, frames: int = 4) -> Paint:
    """A Duneray: a flat sand-coloured ray that glides on the rising heat, wings rippling, a long
    whip tail and a sleepy, superior look."""
    p = Paint(144, 96)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    cx, cy = 74, 46
    tail = p.tapered(bezier((cx - 20, cy + 4), (cx - 44, cy + 8 + s * 6), (cx - 60, cy - 4 - s * 6), (cx - 70, cy + 2), 16), 5, 1)
    part(p, tail, rgb("d8a868"), rgb("8a6030"), ink=1.0, sd=(0.8, 0.8))
    flap = s * 10
    wing = p.poly(smooth_closed([(cx - 24, cy), (cx - 4, cy - 14 - flap), (cx + 16, cy - 18 - flap * 1.4), (cx + 30, cy - 6),
                                 (cx + 40, cy + 2), (cx + 30, cy + 10), (cx + 10, cy + 18 + flap * 0.6), (cx - 10, cy + 12)], 10, 0.8))
    part(p, wing, rgb("f0c888"), rgb("a8783e"), rgb("fff0c8"), ink=1.3, sd=(3, 4), hd=(-2, -3))
    for k in range(5):  # sand-ripple markings
        x = cx - 14 + k * 9
        p.fill(p.tapered([(x, cy - 10 - flap * 0.5), (x + 4, cy + 10)], 1.6, 1.0) * wing, rgb("c89858"), 0.6)
    for k in range(3):
        p.fill(p.ellipse(cx + 2 + k * 8, cy - 2 + (k % 2) * 5, 2.6, 2.2) * wing, rgb("fff4d8"))
    eye = p.ellipse(cx + 30, cy - 3, 3.6, 2.6)
    p.fill(eye, rgb("fffbe8"))
    p.fill(p.ellipse(cx + 31, cy - 2.5, 1.8, 1.8), rgb("2a1a10"))
    p.fill(p.tapered([(cx + 26, cy - 6), (cx + 34, cy - 5.5)], 1.8, 1.4), rgb("8a6030"))  # heavy lid
    p.fill(p.blur_mask(p.ellipse(cx, cy + 36, 34, 4), 3), rgb("ffe8c0", 0.4))  # heat shimmer below
    p.outline(rgb("2a1a10"), 1.3)
    return p


def snowbun(phase: int, frames: int = 6) -> Paint:
    """A Snowbun: a round, fluffy snowball of a rabbit with long ice-blue ears that hops everywhere."""
    p = Paint(112, 140)
    t = phase / frames
    hop = math.sin(t * math.pi) * 14
    squash = 1 + 0.12 * math.cos(t * 2 * math.pi)
    ground = 134.0
    cy = ground - 30 - hop
    p.fill(p.blur_mask(p.ellipse(56, ground - 2, 26 - hop * 0.6, 4), 2), rgb("4a6a8a", 0.35))
    for d, lean in ((-1, -0.3), (1, 0.15)):  # ears
        ear = p.tapered(bezier((56 + d * 8, cy - 22), (56 + d * 10 + lean * 20, cy - 44), (56 + d * 4 + lean * 30, cy - 60),
                               (56 + d * 2 + lean * 34, cy - 66), 10), 9, 5)
        part(p, ear, rgb("f8fcff"), rgb("b8cce0"), ink=1.1, sd=(1.5, 1.5))
        p.fill(p.tapered(bezier((56 + d * 8, cy - 26), (56 + d * 10 + lean * 20, cy - 44), (56 + d * 4 + lean * 30, cy - 56),
                                (56 + d * 3 + lean * 32, cy - 60), 10), 4, 2), rgb("8ad0f8"))
    body = p.ellipse(56, cy, 32 * (2 - squash), 30 * squash)
    part(p, body, rgb("ffffff"), rgb("b8cce0"), rgb("ffffff"), ink=1.3, sd=(4, 4), hd=(-3, -3))
    for k in range(10):  # fluff on the outline
        a = k / 10 * 2 * math.pi
        p.fill(p.ellipse(56 + math.cos(a) * 30, cy + math.sin(a) * 28, 6, 5), rgb("ffffff"))
    p.fill(p.ellipse(28, cy + 8, 7, 6), rgb("ffffff"))  # tail
    for ex in (66, 80):
        p.fill(p.ellipse(ex, cy - 4, 3.4, 4.4), rgb("1a2a4a"))
        p.fill(p.ellipse(ex + 1, cy - 6, 1.3, 1.3), rgb("ffffff"))
    for ex in (62, 86):
        p.fill(p.ellipse(ex, cy + 4, 4, 2.4), rgb("ffb0c8", 0.7))
    p.fill(p.ellipse(74, cy + 3, 2, 1.6), rgb("ff8aa8"))
    p.outline(rgb("1e2a40"), 1.4)
    return p


def icehorn(phase: int, frames: int = 6) -> Paint:
    """An Icehorn: a stocky mountain ram in a thick snowy fleece, with curling horns of clear ice."""
    p = Paint(144, 116)
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    ground = 110.0
    for k, x0 in enumerate((40, 54, 86, 100)):  # legs
        step = math.sin(t + (0 if k % 2 else math.pi)) * 5
        leg = p.tapered([(x0, ground - 26), (x0 + step, ground - 4)], 9, 8)
        part(p, leg, rgb("5a6a80") if k in (0, 2) else rgb("6a7a90"), rgb("3a4a5a"), ink=1.0, sd=(1, 1))
        p.fill(p.ellipse(x0 + step, ground - 3, 6, 4), rgb("2a3040"))
    bob = abs(s) * 1.5
    body = p.ellipse(70, ground - 40 - bob, 46, 28)
    part(p, body, rgb("f4f8ff"), rgb("b0c0d8"), rgb("ffffff"), ink=1.3, sd=(4, 4), hd=(-3, -3))
    for k in range(16):  # curly fleece
        a = k / 16 * 2 * math.pi
        p.fill(p.ellipse(70 + math.cos(a) * 38, ground - 40 - bob + math.sin(a) * 20, 7, 6) * body, rgb("dbe6f4"))
    head = p.ellipse(114, ground - 54 - bob, 16, 15)
    part(p, head, rgb("6a7a90"), rgb("3a4a5a"), rgb("8a9ab0"), ink=1.2, sd=(2, 2))
    horn = p.tapered(bezier((106, ground - 62 - bob), (84, ground - 92 - bob), (128, ground - 108 - bob), (128, ground - 80 - bob), 20)
                     + bezier((128, ground - 80 - bob), (128, ground - 66 - bob), (114, ground - 70 - bob), (116, ground - 80 - bob), 10)[1:], 13, 3)
    p.glow(horn, rgb("bff4ff", 0.6), 6)
    part(p, horn, rgb("d8f8ff"), rgb("6ab8e0"), rgb("ffffff"), ink=1.2, sd=(2, 2))
    p.fill(p.ellipse(119, ground - 56 - bob, 3, 3.6), rgb("101820"))
    p.fill(p.ellipse(120, ground - 57.5 - bob, 1.2, 1.2), rgb("ffffff"))
    p.fill(p.tapered([(116, ground - 61 - bob), (124, ground - 59 - bob)], 1.6, 1.4), rgb("2a3040"))  # stern brow
    p.fill(p.ellipse(127, ground - 48 - bob, 3, 2), rgb("2a3040"))
    p.outline(rgb("1a2030"), 1.4)
    return p


def frostwisp(phase: int, frames: int = 4) -> Paint:
    """A Frostwisp: a floating six-pointed snowflake spirit with a sleepy face, trailing ice glitter."""
    p = Paint(112, 112)
    t = phase / frames * 2 * math.pi
    cx, cy = 56, 50 + math.sin(t) * 3
    spin = t / 6
    for k in range(6):  # arms
        a = spin + k * math.pi / 3
        x1, y1 = cx + math.cos(a) * 40, cy + math.sin(a) * 40
        arm = p.tapered([(cx, cy), (x1, y1)], 7, 3)
        p.glow(arm, rgb("bff4ff", 0.5), 6)
        part(p, arm, rgb("e8fbff"), rgb("7ab8e0"), ink=1.0, sd=(1, 1))
        for f in (0.55, 0.78):
            bx, by = cx + math.cos(a) * 40 * f, cy + math.sin(a) * 40 * f
            for d in (-1, 1):
                b = a + d * 0.9
                p.fill(p.tapered([(bx, by), (bx + math.cos(b) * 10, by + math.sin(b) * 10)], 3, 1.2), rgb("e8fbff"))
    core = p.ellipse(cx, cy, 20, 20)
    p.glow(core, rgb("bff4ff", 0.7), 10)
    part(p, core, rgb("f4feff"), rgb("8ac8f0"), rgb("ffffff"), ink=1.2, sd=(2, 2), hd=(-2, -2))
    for ex in (cx - 2, cx + 10):  # sleepy closed eyes
        p.fill(p.tapered(bezier((ex - 4, cy - 1), (ex - 2, cy + 2), (ex + 2, cy + 2), (ex + 4, cy - 1), 8), 1.6, 1.6), rgb("2a4a6a"))
    p.fill(p.ellipse(cx + 4, cy + 7, 2.4, 1.6), rgb("2a4a6a"))
    for k in range(5):  # glitter trail
        p.fill(p.ellipse(cx - 30 - k * 8, cy + 24 + (k % 2) * 6 + math.sin(t + k) * 3, 2.4 - k * 0.3, 2.4 - k * 0.3), rgb("ffffff", 0.9 - k * 0.15))
    p.outline(rgb("1a3050"), 1.2)
    return p


def scarabite_buried(phase: int) -> Paint:
    """The Scarabite lying in wait: a low mound of sand with its horn tip and two eyes peeking out."""
    p = Paint(136, 100)
    ground = 94.0
    wig = (phase % 2) * 1.5
    mound = p.poly(smooth_closed([(30, ground), (44, ground - 12), (66, ground - 18 - wig), (90, ground - 13), (106, ground)], 10, 0.8))
    part(p, mound, rgb("e8c890"), rgb("b08a50"), rgb("fff0c8"), ink=1.2, sd=(3, 3), hd=(-2, -2))
    for k in range(6):  # sand grains
        p.fill(p.ellipse(42 + k * 11, ground - 6 - (k % 3) * 3, 1.6, 1.2), rgb("a07a40", 0.8))
    horn = p.tapered(bezier((84, ground - 12), (90, ground - 20), (92, ground - 28 - wig), (88, ground - 34 - wig), 8), 5, 1.4)
    part(p, horn, rgb("3a4a4a"), rgb("1a2424"), ink=1.0, sd=(1, 1))
    for ex in (68, 78):
        p.fill(p.ellipse(ex, ground - 15 - wig, 3.2, 2.6), rgb("fff0c0"))
        p.fill(p.ellipse(ex + 1, ground - 15 - wig, 1.6, 1.8), rgb("1a1010"))
    p.outline(rgb("201810"), 1.3)
    return p


def tufthop(phase: int) -> Paint:
    """A Tufthop: a dandelion clock that grew two leaf feet and a kite-ribbon tail, and bounds
    across the Windward meadows. Frames: 0 crouched, 1 rising, 2 at the top, 3 coming down."""
    p = Paint(120, 128)
    ground = 122.0
    squash = {0: 0.82, 1: 1.14, 2: 1.0, 3: 1.06}[phase]
    lift = {0: 0, 1: 8, 2: 12, 3: 8}[phase]
    cy = ground - 40 * squash - lift
    p.fill(p.blur_mask(p.ellipse(60, ground - 2, 22 - lift, 4), 2), rgb("4a6a8a", 0.3))
    sway = {0: 0, 1: -6, 2: 4, 3: 8}[phase]
    ribbon = p.tapered(bezier((40, cy + 14), (22, cy + 22 + sway), (12, cy + 4 - sway), (2, cy + 12 + sway), 14), 5, 2)
    part(p, ribbon, rgb("ff9a4a"), rgb("c0602a"), ink=1.0, sd=(0.8, 0.8))
    for d in (-1, 1):  # leaf feet
        spread = 10 if phase == 0 else 4
        foot = p.poly(smooth_closed([(60 + d * spread - 10, ground - 2 - lift), (60 + d * spread, ground - 10 - lift),
                                     (60 + d * spread + 12, ground - 4 - lift), (60 + d * spread + 2, ground - lift)], 8, 0.7))
        part(p, foot, rgb("8ad06a"), rgb("3a8040"), ink=1.0, sd=(1, 1))
    stem = p.tapered([(60, ground - 8 - lift), (60, cy + 10)], 7, 5)
    part(p, stem, rgb("9ad878"), rgb("4a9050"), ink=1.0, sd=(1, 0))
    puff = p.ellipse(60, cy - 6, 34 / squash ** 0.5, 30 * squash ** 0.5)
    part(p, puff, rgb("fffbf0"), rgb("d8d0c0"), rgb("ffffff"), ink=1.2, sd=(3, 3), hd=(-3, -3))
    for k in range(16):  # seed tufts on the rim
        a = k / 16 * 2 * math.pi
        x, y = 60 + math.cos(a) * 32 / squash ** 0.5, cy - 6 + math.sin(a) * 28 * squash ** 0.5
        p.fill(p.ellipse(x, y, 5, 4), rgb("ffffff"))
        p.fill(p.tapered([(x, y), (x + math.cos(a) * 7, y + math.sin(a) * 7)], 1.0, 0.4), rgb("e8e0c8"))
    if phase in (1, 2):  # a few seeds shaken loose
        for k in range(3):
            sx, sy = 28 + k * 30, cy - 42 - k * 4
            p.fill(p.tapered([(sx, sy), (sx, sy + 8)], 0.8, 0.6), rgb("c0b8a0"))
            p.fill(p.ellipse(sx, sy, 3, 2), rgb("ffffff"))
    eyes_open = phase != 0
    for ex in (66, 80):
        if eyes_open:
            p.fill(p.ellipse(ex, cy - 4, 3.4, 4.4), rgb("2a3048"))
            p.fill(p.ellipse(ex + 1, cy - 6, 1.3, 1.3), rgb("ffffff"))
        else:
            p.fill(p.tapered(bezier((ex - 4, cy - 4), (ex - 2, cy - 1), (ex + 2, cy - 1), (ex + 4, cy - 4), 6), 1.6, 1.6), rgb("2a3048"))
    p.fill(p.ellipse(60, cy + 2, 4, 2.4), rgb("ffb0a0", 0.7))
    p.fill(p.ellipse(88, cy + 2, 4, 2.4), rgb("ffb0a0", 0.7))
    p.fill(p.tapered(bezier((70, cy + 5), (73, cy + 9), (77, cy + 9), (80, cy + 5), 6), 1.4, 1.4), rgb("2a3048"))
    p.outline(rgb("1e2a40"), 1.4)
    return p


def geodite(phase: int, frames: int = 6, buried: bool = False) -> Paint:
    """A Geodite: a grey boulder on stubby legs whose top has cracked open on a nest of glowing
    violet crystals, two eyes shining from the dark split. Buried, it's only the boulder's top."""
    p = Paint(132, 112)
    ground = 106.0
    t = phase / frames * 2 * math.pi
    s = math.sin(t)
    rock, rock_sh, rock_hi = rgb("8e8aa0"), rgb("4a4660"), rgb("c8c4d8")
    if buried:
        cy = ground - 4
        top = p.ellipse(66, cy, 40, 22) * p.poly([(0, 0), (132, 0), (132, ground), (0, ground)])
        part(p, top, rock, rock_sh, rock_hi, ink=1.3, sd=(3, 3), hd=(-3, -3))
        p.fill(p.tapered([(46, cy - 14), (58, cy - 8), (66, cy - 18), (80, cy - 10)], 1.8, 1.4), rgb("3a3650"))
        glint = p.ellipse(64, cy - 14, 2.4 + phase, 2.4 + phase)
        p.glow(glint, rgb("d8a8ff", 0.8), 4)
        p.fill(glint, rgb("ffffff"))
        p.outline(rgb("1e1a30"), 1.3)
        return p
    for d in (-1, 1):  # stubby legs
        step = s * 5 * d
        leg = p.ellipse(66 + d * 18 + step, ground - 7, 10, 8)
        part(p, leg, rock_sh, rgb("2e2a40"), ink=1.1, sd=(1, 1))
    bob = abs(s) * 2
    cy = ground - 38 - bob
    body = p.ellipse(66, cy, 42, 32)
    part(p, body, rock, rock_sh, rock_hi, ink=1.3, sd=(4, 4), hd=(-3, -3))
    for x, y, r in ((40, cy + 12, 5), (86, cy + 16, 4), (54, cy + 22, 3)):  # pits in the stone
        p.fill(p.ellipse(x, y, r, r * 0.7) * body, rock_sh, 0.7)
    split = p.poly(smooth_closed([(36, cy - 12), (52, cy - 26), (66, cy - 20), (82, cy - 28), (96, cy - 12), (66, cy - 2)], 8, 0.6))
    p.fill(split * body, rgb("241c3a"))
    for k, (x, h, lean) in enumerate(((48, 22, -0.3), (58, 30, -0.1), (68, 36, 0.05), (78, 28, 0.2), (88, 18, 0.35))):
        hue = (rgb("c890ff"), rgb("8ac8ff"), rgb("e8b0ff"), rgb("90f0e0"), rgb("b890ff"))[k]
        base_y = cy - 12
        crystal = p.poly([(x - 5, base_y), (x - 3 + lean * h, base_y - h), (x + lean * h, base_y - h - 7),
                          (x + 4 + lean * h, base_y - h), (x + 5, base_y)])
        p.glow(crystal, mix(hue, rgb("ffffff", 0.5), 0.3), 3)
        part(p, crystal, hue, mix(hue, rgb("302050"), 0.45), mix(hue, rgb("ffffff"), 0.6), ink=1.0, sd=(1.5, 0), hd=(-1, 0))
    for ex in (70, 84):
        eye = p.ellipse(ex, cy - 4, 3.6, 3)
        p.glow(eye, rgb("ffe0ff", 0.7), 2)
        p.fill(eye, rgb("fff4ff"))
    p.outline(rgb("1e1a30"), 1.4)
    return p


def defeat_puff(phase: int, frames: int = 6) -> Paint:
    """The burst when a creature is defeated: a ring of soft cloud puffs that swells and thins out,
    with little four-pointed stars flying outward. Shown at 0.25, centred on the creature."""
    p = Paint(160, 160)
    t = (phase + 1) / frames
    cx, cy = 80, 84
    fade = 1.0 - t ** 1.6
    for k in range(9):
        a = k / 9 * 2 * math.pi + 0.3
        r = 18 + 40 * t
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.8
        size = (16 - 8 * t) * (0.8 + 0.3 * (k % 3) / 2)
        puff = p.ellipse(x, y, size, size * 0.9)
        p.fill(puff, rgb("ffffff", 0.9 * fade))
        p.shade_edge(puff, 2, 2, rgb("c8d4e8", 0.8 * fade))
    if phase < 2:  # the bright pop at the middle
        core = p.ellipse(cx, cy, 22 - phase * 6, 22 - phase * 6)
        p.glow(core, rgb("fff6d0", 0.9), 6)
        p.fill(core, rgb("ffffff", 0.95))
    for k in range(5):
        a = k / 5 * 2 * math.pi + 1.0
        r = 24 + 56 * t
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r - 10 * t
        arm = 9 * (1.0 - 0.5 * t)
        star = p.poly([(x, y - arm), (x + arm * 0.28, y - arm * 0.28), (x + arm, y), (x + arm * 0.28, y + arm * 0.28),
                       (x, y + arm), (x - arm * 0.28, y + arm * 0.28), (x - arm, y), (x - arm * 0.28, y - arm * 0.28)])
        p.glow(star, rgb("ffe890", 0.7 * fade), 2)
        p.fill(star, rgb("fff8d8", fade))
    return p


# Where each creature's eyes are in its first frame (x, y, rx, ry, side), the frame its hurt face is
# drawn on, and the ink for the squeezed-shut eyes. Side-view creatures have one eye ("L").
HURT_FACES = {
    "hush": (lambda: hush(0), [(79, 48, 3.4, 5.2, "L"), (91, 48, 3.4, 5.2, "R")], rgb("8fe6ff")),
    "gustling": (lambda: gustling(0), [(66, 52, 4.6, 6.4, "L"), (80, 52, 4.6, 6.4, "R")], rgb("2a3a6a")),
    "shardling": (lambda: shardling(0), [(96, 57, 3, 4, "L"), (105, 57, 3, 4, "R")], rgb("1a2040")),
    "prism_moth": (lambda: prism_moth(0), [(84, 57, 2.6, 3.4, "L"), (90, 57, 2.6, 3.4, "R")], rgb("3a3460")),
    "mossling": (lambda: mossling(0), [(63, 66, 3.4, 4, "L"), (74, 66, 3.4, 4, "R")], rgb("f8f0a0")),
    "thornback": (lambda: thornback(0), [(113, 50, 3.2, 3.4, "L")], rgb("2a1e18")),
    "sporepuff": (lambda: sporepuff(0), [(60, 54, 3.5, 2.5, "L"), (72, 54, 3.5, 2.5, "R")], rgb("4a2a5a")),
    "nutling": (lambda: nutling(0), [(60, 66, 5, 6, "L"), (74, 66, 5, 6, "R")], rgb("2a1e18")),
    "snapclaw": (lambda: snapclaw(0), [(66, 22, 5, 5.4, "L"), (82, 22, 5, 5.4, "R")], rgb("1e1414")),
    "jellybloom": (lambda: jellybloom(0), [(58, 42, 2.6, 3.2, "L"), (70, 42, 2.6, 3.2, "R")], rgb("4a1a3a")),
    "scarabite": (lambda: scarabite(0), [(110, 62, 4, 4.5, "L")], rgb("1a1010")),
    "cactling": (lambda: cactling(0), [(60, 60, 3, 3.6, "L"), (72, 60, 3, 3.6, "R")], rgb("1e2a14")),
    "duneray": (lambda: duneray(0), [(104, 43, 3.6, 2.6, "L")], rgb("2a1a10")),
    "snowbun": (lambda: snowbun(0), [(66, 100, 3.4, 4.4, "L"), (80, 100, 3.4, 4.4, "R")], rgb("1a2a4a")),
    "icehorn": (lambda: icehorn(0), [(119, 54, 3, 3.6, "L")], rgb("101820")),
    "frostwisp": (lambda: frostwisp(0), [(54, 49, 4, 2.5, "L"), (66, 49, 4, 2.5, "R")], rgb("2a4a6a")),
    "tufthop": (lambda: tufthop(2), [(66, 66, 3.4, 4.4, "L"), (80, 66, 3.4, 4.4, "R")], rgb("2a3048")),
    "geodite": (lambda: geodite(0), [(70, 64, 3.6, 3, "L"), (84, 64, 3.6, 3, "R")], rgb("fff4ff")),
}


def posed(img: Image.Image, sx: float = 1.0, sy: float = 1.0, shear: float = 0.0, dx: float = 0.0,
          tilt: float = 0.0, fit: float = 0.92) -> Image.Image:
    """A new pose made from a drawn frame, keeping its feet on the ground line (the bottom middle):
    stretched by (sx, sy), its top leaning forward by `shear` (a fraction of the height, + = toward
    where it faces), slid `dx` (fraction of the width) and tipped back by `tilt` degrees. `fit`
    shrinks it a little so the pose stays inside the frame."""
    w, h = img.size
    pre = img.convert("RGBa")
    ax, ay = w / 2, h * 0.97  # the anchor: feet
    out = pre
    if tilt:
        out = out.rotate(tilt, resample=Image.Resampling.BICUBIC, center=(ax, ay))
    kx, ky = sx * fit, sy * fit
    # output (u, v) -> input (x, y): x = ax + (u - ax - dx*w + shear*(ay - v)) / kx ; y = ay + (v - ay) / ky
    a = 1 / kx
    b = shear / kx
    c = ax - (ax + dx * w) / kx - shear * ay / kx
    d, e, f = 0.0, 1 / ky, ay - ay / ky
    out = out.transform((w, h), Image.Transform.AFFINE, (a, b, c, d, e, f), resample=Image.Resampling.BICUBIC)
    return out.convert("RGBA")


def swoosh(img: Image.Image, colour: tuple = (255, 255, 255)) -> Image.Image:
    """Speed arcs in front of a creature lunging forward (to the right, where the art faces)."""
    w, h = img.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    box = img.getbbox() or (0, 0, w, h)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    half = min((box[2] - box[0]) / 2, w - 2 - cx)
    for k, r in enumerate((0.78, 0.98)):
        rr = half * r
        d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -55, 55, fill=colour + (200 - k * 70,), width=max(2, int(h * 0.035)))
    layer = layer.filter(ImageFilter.GaussianBlur(h * 0.006))
    out = img.copy()
    out.alpha_composite(layer)
    return out


def stars(img: Image.Image, phase: int) -> Image.Image:
    """Little dizzy stars circling above a knocked-out creature."""
    w, h = img.size
    out = img.copy()
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    box = img.getbbox() or (0, 0, w, h)
    cx, cy = (box[0] + box[2]) / 2, max(box[1] - h * 0.02, h * 0.1)
    rx, ry, size = (box[2] - box[0]) * 0.3, h * 0.05, h * 0.055
    for k in range(3):
        a = phase * 1.1 + k * 2 * math.pi / 3
        x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        pts = []
        for j in range(10):
            r = size if j % 2 == 0 else size * 0.42
            ang = -math.pi / 2 + j * math.pi / 5
            pts.append((x + math.cos(ang) * r, y + math.sin(ang) * r))
        d.polygon(pts, fill=(255, 226, 92, 255), outline=(120, 70, 20, 255))
    out.alpha_composite(layer)
    return out


def write_sheet(name: str, frames: list, columns: int, animations: dict) -> None:
    """Writes a creature's sheet with its extra poses, all made from its first frame:
    idle (walkers: peering forward, a blink, settling back), hurt (recoil, wince, recover), blink,
    attack (angry, crouched back to wind up), strike (stretched forward in a lunge, with speed arcs,
    then easing back) and die (a jolt, squashed, then knocked out with X eyes, tipping over and going
    flat with stars circling)."""
    if name in HURT_FACES:
        draw, eyes, ink = HURT_FACES[name]
        n = len(frames)
        base = frames[0]
        hurt = hurt_face(draw(), eyes, ink).result()
        blink = blink_face(draw(), eyes, ink).result()
        angry = angry_face(draw(), eyes, ink).result()
        ko = ko_face(draw(), eyes, ink).result()
        extra = [
            posed(hurt, 1.12, 0.86, shear=-0.1),                     # n     hurt: recoil
            hurt,                                                    # n + 1 hurt: wince
            posed(hurt, 1.03, 0.98, fit=0.98),                       # n + 2 hurt: recovering
            blink,                                                   # n + 3 blink
            posed(angry, 1.1, 0.88, shear=-0.12, dx=-0.03),          # n + 4 attack: wind-up
            swoosh(posed(angry, 1.14, 0.94, shear=0.18, dx=0.05)),   # n + 5 strike
            posed(angry, 1.04, 0.98, shear=0.06, dx=0.02),           # n + 6 strike: easing back
            posed(hurt, 0.9, 1.12, shear=-0.06),                     # n + 7 die: jolt
            posed(hurt, 1.12, 0.88),                                 # n + 8
            stars(posed(ko, 1.0, 0.95, tilt=10, fit=0.86), 0),       # n + 9
            stars(posed(ko, 1.05, 0.82, tilt=18, fit=0.84), 1),      # n + 10
            stars(posed(ko, 1.1, 0.68, tilt=24, fit=0.82), 2),       # n + 11
            stars(posed(ko, 1.16, 0.56, tilt=27, fit=0.8), 3),       # n + 12
            stars(posed(ko, 1.2, 0.48, tilt=29, fit=0.78), 4),       # n + 13
        ]
        anims = {"hurt": {"frames": [n, n + 1, n + 2], "fps": 12, "loop": False},
                 "blink": {"frames": [n + 3], "fps": 1, "loop": True},
                 "attack": {"frames": [n + 4], "fps": 1, "loop": True},
                 "strike": {"frames": [n + 5, n + 6], "fps": 7, "loop": False},
                 "die": {"frames": list(range(n + 7, n + 14)), "fps": 11, "loop": False}}
        if "crawl" in animations:  # walkers stand about; flyers never stop floating
            k = n + len(extra)
            extra += [
                posed(base, shear=0.04, fit=1.0),                    # k     idle: peering forward
                posed(base, shear=0.075, fit=1.0),                   # k + 1
                posed(blink, shear=0.06, fit=1.0),                   # k + 2 a blink
                posed(base, shear=0.02, fit=1.0),                    # k + 3
                posed(base, shear=-0.035, fit=1.0),                  # k + 4 settling back
            ]
            # Peers forward, blinks, eases back past upright and settles: 10 steps at 6 per second.
            anims["idle"] = {"frames": [0, k, k + 1, k + 2, k + 1, k + 3, 0, k + 4, k + 4, 0], "fps": 6, "loop": True}
        frames = frames + extra
        animations = {**animations, **anims}
        columns = len(frames)
    _write_sheet(name, frames, columns, animations)


WALK_FRAMES = 8   # frames in a walker's crawl cycle
FLOAT_FRAMES = 6  # frames in a flyer's float cycle

CREATURES = {
    "hush": lambda: write_sheet("hush", [hush(i, WALK_FRAMES).result() for i in range(WALK_FRAMES)], WALK_FRAMES,
                                {"crawl": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "fps": 11, "loop": True}}),
    "mossling": lambda: write_sheet("mossling", [mossling(i, WALK_FRAMES).result() for i in range(WALK_FRAMES)], WALK_FRAMES,
                                    {"crawl": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "fps": 11, "loop": True}}),
    "thornback": lambda: write_sheet("thornback", [thornback(i, WALK_FRAMES).result() for i in range(WALK_FRAMES)], WALK_FRAMES,
                                     {"crawl": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "fps": 13, "loop": True}}),
    "nutling": lambda: write_sheet("nutling", [nutling(i, WALK_FRAMES).result() for i in range(WALK_FRAMES)], WALK_FRAMES,
                                   {"crawl": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "fps": 12, "loop": True}}),
    "snapclaw": lambda: write_sheet("snapclaw", [snapclaw(i, WALK_FRAMES).result() for i in range(WALK_FRAMES)], WALK_FRAMES,
                                    {"crawl": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "fps": 13, "loop": True}}),
    "jellybloom": lambda: write_sheet("jellybloom", [jellybloom(i, FLOAT_FRAMES).result() for i in range(FLOAT_FRAMES)], FLOAT_FRAMES,
                                      {"float": {"frames": [0, 1, 2, 3, 4, 5], "fps": 8, "loop": True}}),
    # Hoppers keep their hop frames: Hush.hop_frame picks 0-3 by height.
    "snowbun": lambda: write_sheet("snowbun", [snowbun(i).result() for i in range(6)], 6,
                                   {"crawl": {"frames": [0, 1, 2, 3, 4, 5], "fps": 9, "loop": True}}),
    "icehorn": lambda: write_sheet("icehorn", [icehorn(i, WALK_FRAMES).result() for i in range(WALK_FRAMES)], WALK_FRAMES,
                                   {"crawl": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "fps": 12, "loop": True}}),
    "frostwisp": lambda: write_sheet("frostwisp", [frostwisp(i, FLOAT_FRAMES).result() for i in range(FLOAT_FRAMES)], FLOAT_FRAMES,
                                     {"float": {"frames": [0, 1, 2, 3, 4, 5], "fps": 9, "loop": True}}),
    "scarabite": lambda: write_sheet("scarabite", [scarabite(i, WALK_FRAMES).result() for i in range(WALK_FRAMES)]
                                     + [scarabite_buried(i).result() for i in range(2)], WALK_FRAMES + 2,
                                     {"crawl": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "fps": 15, "loop": True},
                                      "hidden": {"frames": [8, 9], "fps": 2, "loop": True}}),
    "tufthop": lambda: write_sheet("tufthop", [tufthop(i).result() for i in range(4)], 4,
                                   {"crawl": {"frames": [0, 1, 2, 3], "fps": 6, "loop": True}}),
    "geodite": lambda: write_sheet("geodite", [geodite(i, WALK_FRAMES).result() for i in range(WALK_FRAMES)]
                                   + [geodite(i, buried=True).result() for i in range(2)], WALK_FRAMES + 2,
                                   {"crawl": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "fps": 11, "loop": True},
                                    "hidden": {"frames": [8, 9], "fps": 2, "loop": True}}),
    "cactling": lambda: write_sheet("cactling", [cactling(i, WALK_FRAMES).result() for i in range(WALK_FRAMES)], WALK_FRAMES,
                                    {"crawl": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "fps": 11, "loop": True}}),
    "duneray": lambda: write_sheet("duneray", [duneray(i, FLOAT_FRAMES).result() for i in range(FLOAT_FRAMES)], FLOAT_FRAMES,
                                   {"float": {"frames": [0, 1, 2, 3, 4, 5], "fps": 8, "loop": True}}),
    "sporepuff": lambda: write_sheet("sporepuff", [sporepuff(i, FLOAT_FRAMES).result() for i in range(FLOAT_FRAMES)], FLOAT_FRAMES,
                                     {"float": {"frames": [0, 1, 2, 3, 4, 5], "fps": 8, "loop": True}}),
    "prism_warden": lambda: write_sheet(
        "prism_warden", [prism_warden("walk", i).result() for i in range(4)]
        + [prism_warden("windup").result(), prism_warden("leap").result()], 3,
        {"walk": {"frames": [0, 1, 2, 3], "fps": 5, "loop": True},
         "windup": {"frames": [4], "fps": 1, "loop": True},
         "leap": {"frames": [5], "fps": 1, "loop": True}}),
    "defeat_puff": lambda: write_sheet("defeat_puff", [defeat_puff(i).result() for i in range(6)], 6,
                                       {"puff": {"frames": [0, 1, 2, 3, 4, 5], "fps": 16, "loop": False}}),
    "warden_shard": lambda: write_single("warden_shard", warden_shard()),
    "warden_glint": lambda: write_single("warden_glint", warden_glint()),
    "warden_shockwave": lambda: write_single("warden_shockwave", warden_shockwave()),
    "shardling": lambda: write_sheet("shardling", [shardling(i, WALK_FRAMES).result() for i in range(WALK_FRAMES)], WALK_FRAMES,
                                     {"crawl": {"frames": [0, 1, 2, 3, 4, 5, 6, 7], "fps": 11, "loop": True}}),
    "prism_moth": lambda: write_sheet("prism_moth", [prism_moth(i, FLOAT_FRAMES).result() for i in range(FLOAT_FRAMES)], FLOAT_FRAMES,
                                      {"float": {"frames": [0, 1, 2, 3, 4, 5], "fps": 12, "loop": True}}),
    "gustling": lambda: write_sheet("gustling", [gustling(i, FLOAT_FRAMES).result() for i in range(FLOAT_FRAMES)], FLOAT_FRAMES,
                                    {"float": {"frames": [0, 1, 2, 3, 4, 5], "fps": 9, "loop": True}}),
}

if __name__ == "__main__":
    wanted = set(sys.argv[1:])
    for name, draw in CREATURES.items():
        if not wanted or name in wanted:
            draw()
