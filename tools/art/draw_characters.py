"""Draws Driftlight's characters in the smooth, hand-drawn 2D style: Pell (the player), the Hush,
the slash effect and embers. Each frame is posed from a few numbers (limb angles, bob, cloak
flare), so animations stay consistent. Sprites are drawn at 4x world size (world_scale 4) and
shown at scale 0.25 in Godot.

Run:  python3 tools/art/draw_characters.py && python3 tools/art/make_spriteframes.py
"""
from __future__ import annotations

import math

from paint import Paint, bezier, ellipse_points, mix, rgb, rotate, smooth_closed, write_sheet

OUTLINE = rgb("2a1d24")

# Pell: amber kite-cloak, teal ribbon, warm skin, dark navy trousers
SKIN, SKIN_SH, BLUSH = rgb("ffe0c4"), rgb("f0b897"), rgb("ff9f8a", 0.45)
HAIR, HAIR_SH = rgb("5b3a2e"), rgb("3d261f")
CLOAK_HI, CLOAK, CLOAK_SH, CLOAK_IN = rgb("ffc46b"), rgb("f0952f"), rgb("c4661f"), rgb("8c3f1c")
TUNIC, TUNIC_SH = rgb("f6efdc"), rgb("cfc4a8")
RIBBON, RIBBON_SH = rgb("4fd1c0"), rgb("2a9393")
PANTS, PANTS_SH = rgb("3a3f66"), rgb("272a48")
BOOT, BOOT_HI = rgb("6b4632"), rgb("8e6246")
EYE, EYE_HI = rgb("2a2340"), rgb("ffffff")
SPAR, SPAR_SH, SPAR_HI = rgb("eadbb4"), rgb("b39a6a"), rgb("fff8e6")

FW, FH = 96, 128


def limb(p: Paint, root: tuple, angle: float, bend: float, upper: float, lower: float, w0: float, w1: float,
         color: tuple, shade: tuple) -> tuple:
    """A two-segment limb from `root`. angle 0 points down, positive swings forward (+x)."""
    a = math.radians(angle)
    knee = (root[0] + math.sin(a) * upper, root[1] + math.cos(a) * upper)
    b = math.radians(angle + bend)
    end = (knee[0] + math.sin(b) * lower, knee[1] + math.cos(b) * lower)
    m = p.tapered([root, knee, end], w0, w1)
    p.fill(m, color)
    p.shade_edge(m, 1.6, 0, shade)
    return end


def pell(pose: dict) -> Paint:
    p = Paint(FW, FH)
    bob = pose.get("bob", 0.0)
    lean = pose.get("lean", 0.0)
    flare = pose.get("flare", 0.0)
    hip = (46.0, 92.0 + bob)
    shoulder_y = 74.0 + bob
    head_c = (50.0 + lean * 0.3, 50.0 + bob + pose.get("head_dy", 0.0))

    # cloak back panel (behind everything), flaring with speed
    tail = [(36, shoulder_y - 4), (28 - flare * 14, shoulder_y + 10 + flare * 2),
            (22 - flare * 20, shoulder_y + 30 - flare * 8), (34 - flare * 6, shoulder_y + 34 - flare * 4),
            (44, shoulder_y + 26), (52, shoulder_y + 6)]
    cm = p.poly(smooth_closed(tail, 8))
    p.fill(cm, CLOAK_SH)
    p.shade_edge(cm, -2.0, -1.5, CLOAK_IN, 0.9)

    # back arm and back leg (darker, behind the body)
    back_hand = limb(p, (44, shoulder_y + 2), pose.get("back_arm", -20), pose.get("back_elbow", -20), 9, 9,
                     6.5, 5.5, mix(TUNIC_SH, CLOAK_SH, 0.3), CLOAK_IN)
    p.fill(p.ellipse(*back_hand, 3.4, 3.4), SKIN_SH)
    foot = limb(p, (hip[0] - 2, hip[1]), pose.get("back_leg", -10), pose.get("back_knee", 10), 13, 13,
                8, 6.5, PANTS_SH, rgb("1c1e36"))
    boot = p.poly(ellipse_points(foot[0] + 2.5, foot[1] + 0.5, 6.2, 3.8, pose.get("back_foot_tilt", 0)))
    p.fill(boot, mix(BOOT, rgb("000000"), 0.25))

    # body: tunic with a ribbon belt
    torso = smooth_closed([(38, shoulder_y - 2), (56, shoulder_y - 3), (59, hip[1] + 2), (48, hip[1] + 6),
                           (35, hip[1] + 2)], 8)
    tm = p.poly(torso)
    p.fill(tm, TUNIC)
    p.shade_edge(tm, 2.5, 0, TUNIC_SH)
    belt = p.poly([(35, hip[1] - 3), (59, hip[1] - 4), (59.5, hip[1]), (35, hip[1] + 1)])
    p.fill(belt, RIBBON)
    p.fill(p.poly([(35, hip[1] - 1), (59.5, hip[1] - 2), (59.5, hip[1]), (35, hip[1] + 1)]), RIBBON_SH)

    # front leg
    foot = limb(p, (hip[0] + 4, hip[1]), pose.get("front_leg", 10), pose.get("front_knee", 10), 13, 13,
                8.5, 7, PANTS, PANTS_SH)
    boot = p.poly(ellipse_points(foot[0] + 2.5, foot[1] + 0.5, 6.6, 4.0, pose.get("front_foot_tilt", 0)))
    p.fill(boot, BOOT)
    p.shade_edge(boot, 0, -1.6, BOOT_HI)

    # head: kite-tip of the hood, hood, face, fringe
    hx, hy = head_c
    tip_angle = pose.get("hood_tip", 0.0) + flare * -18
    hood_tip = rotate([(hx - 18, hy - 20), (hx - 36, hy - 30), (hx - 26, hy - 8)], tip_angle, (hx - 16, hy - 12))
    ht = p.poly(smooth_closed(hood_tip, 6, 0.3))
    p.fill(ht, CLOAK)
    p.shade_edge(ht, 0, 2, CLOAK_SH)
    hood = p.ellipse(hx - 1, hy - 1, 26, 24)
    p.fill(hood, CLOAK)
    p.shade_edge(hood, 3, 3, CLOAK_SH)
    p.shade_edge(hood, -2, -2.5, CLOAK_HI, 0.9)
    face = p.poly(smooth_closed([(hx - 6, hy - 12), (hx + 18, hy - 12), (hx + 21, hy + 6), (hx + 10, hy + 17),
                                 (hx - 4, hy + 15), (hx - 9, hy + 2)], 8))
    p.fill(face, CLOAK_IN)
    face_skin = p.poly(smooth_closed([(hx - 3, hy - 9), (hx + 17, hy - 9), (hx + 19, hy + 6), (hx + 9, hy + 15),
                                      (hx - 2, hy + 13), (hx - 6, hy + 2)], 8))
    p.fill(face_skin, SKIN)
    p.shade_edge(face_skin, -2.2, 0, SKIN_SH)
    fringe = p.poly(smooth_closed([(hx - 6, hy - 13), (hx + 20, hy - 13), (hx + 18, hy - 5), (hx + 12, hy - 8),
                                   (hx + 7, hy - 3), (hx + 2, hy - 8), (hx - 4, hy - 2)], 6, 0.35))
    p.fill(fringe, HAIR)
    p.shade_edge(fringe, 0, 1.5, HAIR_SH)
    eyes = pose.get("eyes", "open")
    for ex in (hx + 3, hx + 13):
        if eyes == "closed":
            p.fill(p.line_mask(bezier((ex - 3, hy + 1), (ex - 1, hy + 3), (ex + 1, hy + 3), (ex + 3, hy + 1), 8), 1.4),
                   EYE)
        elif eyes == "hurt":
            p.fill(p.line_mask([(ex - 3, hy - 2), (ex + 3, hy + 2)], 1.5), EYE)
            p.fill(p.line_mask([(ex - 3, hy + 2), (ex + 3, hy - 2)], 1.5), EYE)
        else:
            p.fill(p.ellipse(ex, hy + 1, 2.9, 4.4), EYE)
            p.fill(p.ellipse(ex, hy + 3.5, 2.2, 1.6), rgb("3f6fa0"))
            p.fill(p.ellipse(ex + 0.9, hy - 1.2, 1.2, 1.4), EYE_HI)
    p.fill(p.ellipse(hx + 1, hy + 7, 3, 1.8), BLUSH)
    p.fill(p.ellipse(hx + 16, hy + 7, 2.6, 1.6), BLUSH)
    if pose.get("mouth", "calm") == "shout":
        p.fill(p.ellipse(hx + 9, hy + 10, 2.2, 2.0), rgb("7a2a32"))
    else:
        p.fill(p.line_mask(bezier((hx + 7, hy + 10), (hx + 8.5, hy + 11.2), (hx + 10, hy + 11.2), (hx + 11.5, hy + 10), 6),
                           1.0), rgb("8a4a44"))
    rim = p.tapered(bezier((hx - 8, hy - 15), (hx + 4, hy - 20), (hx + 22, hy - 16), (hx + 24, hy + 2), 14), 3.2, 2)
    p.fill(rim, CLOAK_HI)
    tie = p.poly(smooth_closed([(hx - 2, hy + 16), (hx + 12, hy + 15), (hx + 8, hy + 20), (hx + 1, hy + 21)], 5))
    p.fill(tie, RIBBON)
    p.fill(p.tapered(bezier((hx, hy + 19), (hx - 6, hy + 22 + flare * 2), (hx - 12 - flare * 6, hy + 21),
                            (hx - 18 - flare * 10, hy + 24 - flare * 4), 10), 3.5, 1.5), RIBBON_SH)

    # front arm with the spar (a wooden kite-spar blade)
    hand = limb(p, (54, shoulder_y + 2), pose.get("front_arm", 20), pose.get("front_elbow", 20), 9, 9, 7, 6,
                TUNIC, TUNIC_SH)
    wa = math.radians(pose.get("weapon", 140))
    base = (hand[0] - math.sin(wa) * 5, hand[1] - math.cos(wa) * 5)
    tipp = (hand[0] + math.sin(wa) * 30, hand[1] + math.cos(wa) * 30)
    blade = p.tapered([base, ((base[0] + tipp[0]) / 2, (base[1] + tipp[1]) / 2), tipp], 4.6, 1.2)
    p.fill(blade, SPAR)
    p.shade_edge(blade, 1.0, 1.0, SPAR_SH)
    p.shade_edge(blade, -0.8, -0.8, SPAR_HI)
    p.fill(p.tapered([base, (hand[0] + math.sin(wa) * 4, hand[1] + math.cos(wa) * 4)], 5, 5), RIBBON_SH)
    p.fill(p.ellipse(hand[0], hand[1], 3.6, 3.6), SKIN)
    p.outline(OUTLINE, 1.3)
    return p


def pell_poses() -> tuple:
    frames, anims = [], {}

    def add(name: str, poses: list, fps: float, loop: bool) -> None:
        anims[name] = {"frames": list(range(len(frames), len(frames) + len(poses))), "fps": fps, "loop": loop}
        frames.extend(pell(q).result() for q in poses)

    idle = []
    for i in range(4):
        breathe = math.sin(i / 4 * 2 * math.pi)
        idle.append(dict(bob=breathe * 1.0, front_leg=6, back_leg=-8, front_knee=-4, back_knee=6,
                         front_arm=10 + breathe * 3, front_elbow=-60, weapon=150, back_arm=-12 - breathe * 3,
                         eyes="closed" if i == 3 else "open"))
    add("idle", idle, 5, True)
    run = []
    for i in range(6):
        t = i / 6 * 2 * math.pi
        s = math.sin(t)
        run.append(dict(bob=-abs(math.cos(t)) * 3 + 1, lean=4, flare=0.6 + 0.2 * abs(s),
                        front_leg=s * 42, front_knee=max(0, -s) * 60 - 10, back_leg=-s * 42, back_knee=max(0, s) * 60 - 10,
                        front_arm=-s * 30 + 5, front_elbow=-50, weapon=125, back_arm=s * 35 - 5, back_elbow=-30))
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
    add("hurt", [dict(bob=1, lean=-6, flare=-0.5, front_leg=-20, front_knee=30, back_leg=-35, back_knee=30,
                      front_arm=-90, front_elbow=40, weapon=200, back_arm=-100, eyes="hurt", mouth="shout",
                      hood_tip=15)], 1, False)
    return frames, anims


# ---------------------------------------------------------------- the Hush

HUSH_HI, HUSH_SH, HUSH_DK = rgb("c3b7dc"), rgb("665a88"), rgb("413962")
HUSH_EYE = rgb("eaf6ff")


def hush(phase: int) -> Paint:
    """A hush: a lost, dust-grey shroud that creeps along the ground, two pale lights for eyes."""
    p = Paint(96, 64)
    t = phase / 4 * 2 * math.pi
    squash = math.sin(t) * 2.5
    ground = 62
    body = [(14, ground - 2), (12, ground - 16 - squash * 0.3), (22, ground - 34 - squash), (44, ground - 44 - squash),
            (66, ground - 40 - squash * 0.6), (80, ground - 24), (86, ground - 6), (74, ground - 1)]
    m = p.poly(smooth_closed(body, 10))
    p.fill(m, p.linear((0, ground - 46), (0, ground), HUSH_HI, HUSH_SH))
    p.shade_edge(m, -4, -3, HUSH_DK, 0.75, soft=1.5)
    for k in range(6):  # ragged hem: cloth tongues that shuffle forward
        x = 18 + k * 11 + math.sin(t + k) * 2
        tongue = p.poly(smooth_closed([(x - 5, ground - 6), (x + 5, ground - 6), (x + 1 + math.sin(t + k * 1.7) * 2, ground)],
                                      4, 0.3))
        p.fill(tongue, HUSH_SH)
    for x in (34, 50):  # fold lines
        p.fill(p.tapered(bezier((x, ground - 38 - squash), (x - 4, ground - 26), (x + 2, ground - 16), (x - 2, ground - 6), 10),
                         2.2, 0.8), HUSH_DK, 0.6)
    p.fill(p.ellipse(64, ground - 26 - squash * 0.5, 11, 8), rgb("231c36"))  # the hollow, facing right
    for ex in (60, 69):
        eye = p.ellipse(ex, ground - 26 - squash * 0.5, 2.2, 3.2)
        p.glow(eye, rgb("9fd8ff", 0.9), 2.5)
        p.fill(eye, HUSH_EYE)
    p.outline(rgb("241a33"), 1.3)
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
    frames, anims = pell_poses()
    write_sheet("pell", frames, 8, anims)
    write_sheet("hush", [hush(i).result() for i in range(4)], 4, {"crawl": {"frames": [0, 1, 2, 3], "fps": 6, "loop": True}})
    write_sheet("slash", [slash(i).result() for i in range(3)], 3, {"slash": {"frames": [0, 1, 2], "fps": 24, "loop": False}})
    write_sheet("ember", [ember(i).result() for i in range(4)], 4, {"glow": {"frames": [0, 1, 2, 3], "fps": 8, "loop": True}})
