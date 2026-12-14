"""Draws Driftlight's characters as pixel-art sprite sheets: Pell, the Hush, the strike
slash and embers. Each sheet comes with a JSON file that lists its animations; the Godot
side turns those into SpriteFrames.

    python3 tools/art/draw_characters.py
"""
import json
import math

from pixel import ASSETS, PAL, Canvas, save_png, sheet

OUT = ASSETS / "sprites"


# --- Pell -------------------------------------------------------------------------------

def draw_pell(bob: int = 0, legs: tuple = (10, 0, 13, 0), flare: int = 1, lean: int = 0, ribbon_phase: float = 0.0,
              ribbon_len: int = 7, ribbon_lift: float = 0.0, glide: bool = False, spar: str = "none",
              hem_lift: int = 0, hurt: bool = False) -> Canvas:
    """Pell facing right on a 24x32 frame. Feet on the bottom row, centered at x=12."""
    c = Canvas(24, 32)
    y0 = bob

    # Scarf-ribbon streaming behind in the wind (drawn first, behind the body).
    for i in range(ribbon_len):
        x = 9 - i
        y = 18 + y0 + round(math.sin(ribbon_phase + i * 0.7) * 1.4 - i * ribbon_lift)
        c.set(x, y, PAL["ribbon"])
        c.set(x, y + 1, PAL["ribbon_sh"] if i < ribbon_len - 1 else PAL["ribbon"])

    # Legs and boots.
    back_x, back_lift, front_x, front_lift = legs
    for lx, lift, shade in ((back_x, back_lift, PAL["boot"]), (front_x, front_lift, PAL["leg"])):
        top = 26 + y0
        foot = 30 - lift
        c.rect(lx, top, lx + 1, foot, shade)
        c.rect(lx, foot + 1, lx + 2, foot + 1, PAL["boot"])

    if glide:
        # Cloak opened like kite sails, with spars.
        c.polygon([(9, 17 + y0), (0, 20 + y0), (2, 23 + y0), (9, 24 + y0)], PAL["cloak_sh"])
        c.polygon([(15, 17 + y0), (24, 20 + y0), (22, 23 + y0), (15, 24 + y0)], PAL["cloak"])
        c.line(9, 18 + y0, 1, 21 + y0, PAL["spar_sh"])
        c.line(15, 18 + y0, 23, 21 + y0, PAL["spar"])

    # Cloak body: shoulders to a jagged hem that flares back with speed.
    hem = 27 + y0 - hem_lift
    body = [(8 + lean, 16 + y0), (16 + lean, 16 + y0), (17, hem - 1), (16, hem), (14, hem - 1), (12, hem),
            (10, hem - 1), (8, hem), (6 - flare, hem - 1 - flare // 2)]
    c.polygon(body, PAL["cloak"])
    # Shade the back half and the hem; light the front edge.
    for y in range(16 + y0, hem + 1):
        for x in range(0, 24):
            if c.px[y, x, 3] and tuple(c.px[y, x]) == PAL["cloak"]:
                if x < 10 + lean - (y - 16 - y0) // 4:
                    c.set(x, y, PAL["cloak_sh"])
                if y >= hem - 1:
                    c.set(x, y, PAL["cloak_dk"])
    c.line(16 + lean, 17 + y0, 17, hem - 2, PAL["cloak_hi"])

    # Hood with a pointed tip blown back by the wind.
    hood_y = 12 + y0
    c.polygon([(9 + lean, hood_y - 2), (3 + lean, hood_y - 5 + round(math.sin(ribbon_phase) * 0.8)), (8 + lean, hood_y + 2)], PAL["cloak_sh"])
    c.ellipse(12.5 + lean, hood_y + 1.5, 5.2, 4.8, PAL["cloak"])
    c.hline(10 + lean, 15 + lean, hood_y - 3, PAL["cloak_hi"])
    c.hline(9 + lean, 16 + lean, hood_y - 2, PAL["cloak_hi"])
    c.hline(9 + lean, 16 + lean, hood_y + 5, PAL["cloak_sh"])
    # Dark face opening and two warm eyes.
    c.ellipse(14.6 + lean, hood_y + 2.0, 2.6, 2.7, PAL["hood_in"])
    if hurt:
        c.hline(14 + lean, 15 + lean, hood_y + 2, PAL["eye"])
        c.hline(16 + lean, 16 + lean, hood_y + 2, PAL["eye"])
    else:
        c.set(14 + lean, hood_y + 1, PAL["eye"])
        c.set(14 + lean, hood_y + 2, PAL["eye"])
        c.set(16 + lean, hood_y + 1, PAL["eye"])
        c.set(16 + lean, hood_y + 2, PAL["eye"])

    # The kite spar Pell fights with.
    if spar == "windup":
        c.line(10, 19 + y0, 3, 15 + y0, PAL["spar_sh"])
        c.set(3, 15 + y0, PAL["spar"])
    elif spar == "forward":
        c.line(15, 20 + y0, 23, 19 + y0, PAL["spar"])
        c.line(15, 21 + y0, 22, 20 + y0, PAL["spar_sh"])
    elif spar == "up":
        c.line(17, 21 + y0, 19, 2, PAL["spar"])
    elif spar == "down":
        c.line(16, 18 + y0, 17, 31, PAL["spar"])

    c.outline()
    return c


def pell_frames() -> tuple:
    frames, anims = [], {}

    def add(name: str, new_frames: list, fps: float, loop: bool) -> None:
        anims[name] = {"frames": list(range(len(frames), len(frames) + len(new_frames))), "fps": fps, "loop": loop}
        frames.extend(new_frames)

    add("idle", [draw_pell(bob=b, ribbon_phase=p) for b, p in ((0, 0.0), (0, 1.3), (1, 2.6), (1, 3.9))], 5, True)
    run_legs = [(9, 1, 14, 0), (10, 0, 13, 0), (11, 0, 12, 1), (14, 0, 9, 1), (13, 0, 10, 0), (12, 1, 11, 0)]
    add("run", [draw_pell(bob=[0, 1, 1, 0, 1, 1][i], legs=run_legs[i], flare=3, lean=1, ribbon_phase=i * 1.1,
                          ribbon_len=9, ribbon_lift=0.1) for i in range(6)], 12, True)
    add("jump", [draw_pell(legs=(10, 2, 13, 3), flare=1, ribbon_phase=0.5, ribbon_len=8, ribbon_lift=-0.35)], 1, False)
    add("fall", [draw_pell(legs=(10, 0, 13, 1), flare=2, hem_lift=1, ribbon_phase=p, ribbon_len=8, ribbon_lift=0.45)
                 for p in (0.0, 1.6)], 8, True)
    add("glide", [draw_pell(legs=(10, 2, 13, 2), glide=True, ribbon_phase=p, ribbon_len=10, ribbon_lift=0.25)
                  for p in (0.0, 1.5)], 6, True)
    add("attack", [draw_pell(spar="windup", lean=-1, ribbon_phase=1.0), draw_pell(spar="forward", lean=1, flare=2, ribbon_phase=2.0)], 20, False)
    add("attack_up", [draw_pell(spar="up", ribbon_phase=1.0)], 1, False)
    add("attack_down", [draw_pell(spar="down", legs=(10, 2, 13, 2), ribbon_phase=1.0, ribbon_lift=-0.3)], 1, False)
    add("hurt", [draw_pell(hurt=True, lean=-1, flare=0, ribbon_phase=3.0, ribbon_lift=0.3)], 1, False)
    return frames, anims


# --- The Hush ---------------------------------------------------------------------------

def draw_hush(phase: float) -> Canvas:
    """A crawling bundle of cloth and dust, facing right, 24x16 frame, feet on the bottom row."""
    c = Canvas(24, 16)
    hump = round(math.sin(phase) * 1.0)
    top = 4 + hump
    pts = [(4, 15), (3, 11), (5, top + 3), (9, top), (14, top - 1), (18, top + 2), (20, 9), (21, 15)]
    c.polygon(pts, PAL["hush"])
    # Ragged hem that ripples as it crawls.
    for x in range(3, 22):
        ripple = 14 + round(math.sin(phase * 2 + x * 0.9) * 0.8)
        for y in range(ripple, 16):
            if c.px[y, x, 3]:
                c.set(x, y, (0, 0, 0, 0))
        c.set(x, ripple - 1, PAL["hush_dk"])
    for y in range(16):
        for x in range(24):
            if c.px[y, x, 3] and tuple(c.px[y, x]) == PAL["hush"]:
                if y <= top + 1 or (y == top + 2 and 8 < x < 17):
                    c.set(x, y, PAL["hush_hi"])
                elif x < 8:
                    c.set(x, y, PAL["hush_sh"])
    # Folds.
    c.line(8, top + 3, 7, 12, PAL["hush_sh"])
    c.line(13, top + 2, 12, 12, PAL["hush_sh"])
    # Pale, unblinking eyes near the front.
    for ex in (16, 18):
        c.set(ex, top + 4, PAL["hush_eye"])
        c.set(ex, top + 5, PAL["hush_eye"])
    c.outline()
    return c


# --- Effects ----------------------------------------------------------------------------

def draw_slash(stage: int) -> Canvas:
    """A crescent of wind for the forward strike, 32x24, pointing right."""
    c = Canvas(32, 24)
    thickness = [2.0, 4.0, 2.5][stage]
    reach = [10, 14, 15][stage]
    color = [PAL["lamp_hot"], PAL["eye"], PAL["rope"]][stage]
    for y in range(24):
        for x in range(32):
            dx, dy = x - 6, y - 12
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            if abs(ang) < 1.15 and reach - thickness * math.cos(ang) <= r <= reach + 1:
                c.set(x, y, color)
    if stage < 2:
        for y in range(24):
            for x in range(32):
                dx, dy = x - 6, y - 12
                if abs(math.atan2(dy, dx)) < 0.6 and reach <= math.hypot(dx, dy) <= reach + 1:
                    c.set(x, y, PAL["lamp"])
    return c


def draw_ember(phase: int) -> Canvas:
    c = Canvas(8, 8)
    glow = [PAL["ember"][:3] + (90,), PAL["ember"][:3] + (130,), PAL["ember"][:3] + (90,), PAL["ember"][:3] + (60,)][phase]
    c.ellipse(4, 4, 3.6, 3.6, glow)
    c.polygon([(4, 1 + (phase % 2)), (6.5, 4), (4, 7 - (phase % 2)), (1.5, 4)], PAL["ember"])
    c.set(4, 3, PAL["ember_hot"])
    c.set(4, 4, PAL["ember_hot"])
    return c


def write(name: str, frames: list, anims: dict, columns: int = 8) -> None:
    path = OUT / name / f"{name}.png"
    save_png(sheet(frames, columns), path)
    meta = {"frame_size": [frames[0].w, frames[0].h], "columns": columns, "animations": anims}
    (OUT / name / f"{name}.json").write_text(json.dumps(meta, indent=1))
    print(f"{name}: {len(frames)} frames -> {path.relative_to(ASSETS.parent)}")


if __name__ == "__main__":
    write("pell", *pell_frames())
    write("hush", [draw_hush(i * math.pi / 2) for i in range(4)], {"crawl": {"frames": [0, 1, 2, 3], "fps": 6, "loop": True}}, 4)
    write("slash", [draw_slash(i) for i in range(3)], {"slash": {"frames": [0, 1, 2], "fps": 24, "loop": False}}, 3)
    write("ember", [draw_ember(i) for i in range(4)], {"glow": {"frames": [0, 1, 2, 3], "fps": 8, "loop": True}}, 4)
