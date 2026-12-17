"""Draws the HUD pieces in the smooth 2D style: the status bar, HP/MP/EXP gauges, the level badge,
quick slots, icons and a rounded info panel. The HUD is laid out at 1920x1080 and scaled to the
480x270 view, so these are drawn at that full size (1 px here = 1 screen pixel at 1080p).

Writes assets/ui/*.png.  Run:  python3 tools/art/draw_ui.py
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from draw_tiles import rounded_rect
from paint import Paint, bezier, rgb, smooth_closed

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "ui"
GOLD_HI, GOLD, GOLD_SH = rgb("ffe7a0"), rgb("e0b04e"), rgb("8a5f22")
NAVY_HI, NAVY, NAVY_DK = rgb("3e4682"), rgb("252a55"), rgb("141730")


def save(p: Paint, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    p.result().save(OUT / f"{name}.png", optimize=True)
    print("wrote", name)


def bar_panel() -> Paint:
    """The bottom status bar (stretched sideways as a nine-patch)."""
    p = Paint(96, 92)
    body = p.poly([(0, 6), (96, 6), (96, 92), (0, 92)])
    p.fill(body, p.linear((0, 6), (0, 92), NAVY_HI, NAVY_DK))
    p.fill(p.poly([(0, 6), (96, 6), (96, 30), (0, 30)]), rgb("ffffff", 0.07))
    p.fill(p.poly([(0, 2), (96, 2), (96, 8), (0, 8)]), p.linear((0, 2), (0, 8), GOLD_HI, GOLD_SH))
    p.fill(p.poly([(0, 8), (96, 8), (96, 10), (0, 10)]), rgb("0b0c1c", 0.8))
    return p


def gauge(kind: str) -> Paint:
    """128x34 pieces for a TextureProgressBar: 'under' (empty slot), 'over' (frame and gloss),
    or a fill colour (hp, mp, xp)."""
    p = Paint(128, 34)
    shape = p.poly(rounded_rect(2, 2, 126, 32, (14, 14, 14, 14)))
    if kind == "under":
        p.fill(shape, p.linear((0, 2), (0, 32), rgb("0b0c1c"), rgb("2a2d4e")))
        p.shade_edge(shape, 0, -5, rgb("000000"), 0.5, soft=2)
    elif kind == "over":
        ring = shape - p.poly(rounded_rect(5, 5, 123, 29, (11, 11, 11, 11)))
        p.fill(np.clip(ring, 0, 1), p.linear((0, 2), (0, 32), GOLD_HI, GOLD_SH))
        gloss = p.poly(rounded_rect(8, 6, 120, 15, (6, 6, 3, 3)))
        p.fill(gloss, rgb("ffffff", 0.28))
    else:
        top, mid, bot = {"hp": (rgb("ff9a8a"), rgb("e8343f"), rgb("8c1023")),
                         "mp": (rgb("9ad8ff"), rgb("2f7fe8"), rgb("13357e")),
                         "xp": (rgb("fff3a0"), rgb("f2c02e"), rgb("9a6a10"))}[kind]
        inner = p.poly(rounded_rect(4, 4, 124, 30, (12, 12, 12, 12)))
        p.fill(inner, p.linear((0, 4), (0, 17), top, mid))
        p.fill(inner * p.poly([(0, 17), (128, 17), (128, 34), (0, 34)]), p.linear((0, 17), (0, 30), mid, bot))
    return p


def badge() -> Paint:
    """The round level medallion: gold rim, deep blue face, a faint kite emblem."""
    p = Paint(124, 124)
    rim = p.ellipse(62, 62, 58, 58)
    p.fill(rim, p.linear((20, 10), (100, 114), GOLD_HI, GOLD_SH))
    face = p.ellipse(62, 62, 48, 48)
    p.fill(face, p.radial(52, 46, 60, NAVY_HI, NAVY_DK))
    kite = p.poly([(62, 24), (90, 58), (62, 98), (34, 58)])
    p.fill(kite * face, rgb("ffffff", 0.06))
    p.shade_edge(face, 0, -4, rgb("ffffff"), 0.18, soft=2)
    p.outline(rgb("0b0c1c"), 2)
    return p


def slot() -> Paint:
    p = Paint(84, 84)
    outer = p.poly(rounded_rect(2, 2, 82, 82, (12, 12, 12, 12)))
    p.fill(outer, p.linear((0, 2), (0, 82), GOLD_HI, GOLD_SH))
    inner = p.poly(rounded_rect(6, 6, 78, 78, (9, 9, 9, 9)))
    p.fill(inner, p.linear((0, 6), (0, 78), rgb("1d2146", 0.92), rgb("0e1026", 0.92)))
    p.shade_edge(inner, 0, -6, rgb("000000"), 0.4, soft=2)
    return p


def panel() -> Paint:
    """A rounded, see-through dark panel with a thin light rim (nine-patch, margins 20)."""
    p = Paint(64, 64)
    outer = p.poly(rounded_rect(1, 1, 63, 63, (16, 16, 16, 16)))
    p.fill(outer, rgb("e8d8b0", 0.75))
    inner = p.poly(rounded_rect(3, 3, 61, 61, (14, 14, 14, 14)))
    p.img[..., 3] *= 1 - inner * 0  # keep rim
    p.fill(inner, p.linear((0, 3), (0, 61), rgb("23284f", 0.88), rgb("12142c", 0.88)), 1.0)
    p.img[..., 3] = np.where(inner > 0.5, np.minimum(p.img[..., 3], 0.88), p.img[..., 3])
    return p


def icon_attack() -> Paint:
    p = Paint(64, 64)
    blade = p.tapered([(14, 52), (32, 32), (52, 10)], 9, 3)
    p.fill(blade, p.linear((14, 52), (52, 10), rgb("b39a6a"), rgb("fff8e6")))
    p.fill(p.tapered([(10, 58), (20, 46)], 8, 8), rgb("2a9393"))
    arc = [(32 + math.cos(a) * 26, 34 + math.sin(a) * 26) for a in np.linspace(-2.4, -0.2, 20)]
    p.fill(p.tapered(arc, 1, 5), rgb("bff6ff", 0.9))
    p.outline(rgb("0b0c1c"), 1.6)
    return p


def icon_glide() -> Paint:
    p = Paint(64, 64)
    kite = p.poly([(32, 4), (58, 28), (32, 50), (6, 28)])
    p.fill(kite, p.linear((18, 8), (46, 48), rgb("ffc46b"), rgb("c4661f")))
    p.fill(p.poly([(32, 4), (58, 28), (32, 28)]), rgb("ffd88e", 0.7))
    p.fill(p.line_mask([(32, 4), (32, 50)], 2.4), rgb("eadbb4"))
    p.fill(p.line_mask([(6, 28), (58, 28)], 2.4), rgb("eadbb4"))
    p.fill(p.tapered(bezier((32, 50), (42, 55), (24, 58), (36, 63), 12), 5, 2), rgb("4fd1c0"))
    p.outline(rgb("0b0c1c"), 1.6)
    return p


def icon_ember() -> Paint:
    p = Paint(48, 48)
    core = p.poly(smooth_closed([(24, 6), (38, 24), (24, 42), (10, 24)], 5, 0.25))
    p.glow(core, rgb("ff9a3c", 0.8), 4)
    p.fill(core, p.radial(21, 19, 18, rgb("fff2b8"), rgb("ff8a2a")))
    p.shade_edge(core, 2, 2, rgb("d4561c"))
    p.fill(p.ellipse(20, 18, 3, 4.5, -30), rgb("ffffff", 0.9))
    p.outline(rgb("3a1c10"), 1.4)
    return p


def window() -> Paint:
    """Window frame (nine-patch, margins 36): a gold rim, a navy body and a lighter title band
    across the top 56 px. Shared by every window (inventory, stats, key bindings)."""
    p = Paint(128, 128)
    outer = p.poly(rounded_rect(1, 1, 127, 127, (20, 20, 20, 20)))
    p.fill(outer, p.linear((0, 1), (0, 127), GOLD_HI, GOLD_SH))
    p.shade_edge(outer, 0, 2, rgb("5a3a12"), 0.8)
    inner = p.poly(rounded_rect(6, 6, 122, 122, (15, 15, 15, 15)))
    p.fill(inner, p.linear((0, 6), (0, 122), rgb("2c3266", 0.97), rgb("12152e", 0.97)))
    band = inner * p.poly([(0, 0), (128, 0), (128, 52), (0, 52)])
    p.fill(band, p.linear((0, 6), (0, 52), rgb("4a5296", 0.95), rgb("2f3670", 0.95)))
    p.fill(p.poly([(6, 50), (122, 50), (122, 53), (6, 53)]), p.linear((0, 50), (0, 53), GOLD_HI, GOLD_SH))
    p.shade_edge(inner, 0, -3, rgb("ffffff"), 0.10)
    return p


def tab(on: bool) -> Paint:
    """A tab button (nine-patch, margins 16)."""
    p = Paint(64, 48)
    body = p.poly(rounded_rect(1, 1, 63, 48, (12, 12, 0, 0)))
    p.fill(body, p.linear((0, 1), (0, 48), GOLD_HI if on else rgb("8a8fb8"), GOLD_SH if on else rgb("3a3f6a")))
    inner = p.poly(rounded_rect(4, 4, 60, 48, (9, 9, 0, 0)))
    top, bottom = (rgb("5c66b8"), rgb("2c3266")) if on else (rgb("2a2f5a"), rgb("181b38"))
    p.fill(inner, p.linear((0, 4), (0, 48), top, bottom))
    return p


def close_button() -> Paint:
    p = Paint(44, 44)
    disc = p.ellipse(22, 22, 20, 20)
    p.fill(disc, p.linear((0, 2), (0, 42), GOLD_HI, GOLD_SH))
    p.fill(p.ellipse(22, 22, 16.5, 16.5), p.linear((0, 6), (0, 38), rgb("d0485a"), rgb("8a1f33")))
    for a, b in (((15, 15), (29, 29)), ((29, 15), (15, 29))):
        p.fill(p.line_mask([a, b], 4.2), rgb("fff4e6"))
    return p


def plus_button() -> Paint:
    """The round gold "+" for spending a point."""
    p = Paint(52, 52)
    disc = p.ellipse(26, 26, 24, 24)
    p.fill(disc, p.linear((0, 2), (0, 50), GOLD_HI, GOLD_SH))
    inner = p.ellipse(26, 26, 19.5, 19.5)
    p.fill(inner, p.linear((0, 8), (0, 44), rgb("5cc48a"), rgb("1f7a4a")))
    p.shade_edge(inner, 0, -2.5, rgb("ffffff"), 0.25)
    for a, b in (((26, 15), (26, 37)), ((15, 26), (37, 26))):
        p.fill(p.line_mask([a, b], 5.4), rgb("fffbea"))
    return p


def button(state: str) -> Paint:
    """A wide gold-rimmed button (nine-patch, margins 22): 'normal', 'hover' or 'disabled'."""
    p = Paint(96, 64)
    rim = p.poly(rounded_rect(1, 1, 95, 63, (20, 20, 20, 20)))
    if state == "disabled":
        p.fill(rim, p.linear((0, 1), (0, 63), rgb("8a8fb8"), rgb("3a3f6a")))
    else:
        p.fill(rim, p.linear((0, 1), (0, 63), GOLD_HI, GOLD_SH))
    inner = p.poly(rounded_rect(5, 5, 91, 59, (16, 16, 16, 16)))
    top, bottom = {"normal": (rgb("3f9a6a"), rgb("1c5a3c")), "hover": (rgb("56c088"), rgb("267850")),
                   "disabled": (rgb("3a3f62"), rgb("23263f"))}[state]
    p.fill(inner, p.linear((0, 5), (0, 59), top, bottom))
    p.fill(inner * p.poly([(0, 0), (96, 0), (96, 24), (0, 30)]), rgb("ffffff", 0.12))
    return p


def touch_button(icon: str, pressed: bool = False) -> Paint:
    """A round, see-through on-screen button for phones (160x160), gold-rimmed, with a white icon:
    left, right, up, down (arrows), jump, strike, dash, talk, pickup or menu."""
    size = 160
    p = Paint(size, size)
    c = size / 2
    rim = p.ellipse(c, c, 76, 76)
    p.fill(rim, p.linear((0, 4), (0, 156), rgb("ffe7a0", 0.75), rgb("8a5f22", 0.75)))
    face = p.ellipse(c, c, 69, 69)
    top, bottom = (rgb("56c088", 0.75), rgb("267850", 0.75)) if pressed else (rgb("2e3566", 0.55), rgb("141730", 0.6))
    p.fill(face, p.linear((0, 12), (0, 148), top, bottom))
    p.fill(face * p.poly([(0, 0), (size, 0), (size, 62), (0, 72)]), rgb("ffffff", 0.10))
    white = rgb("fff8ec", 0.95)

    def arrow(points: list) -> None:
        m = p.poly(points)
        p.fill(m, white)
        p.ink(m, rgb("141730"), 2.0, 0.6)

    if icon in ("left", "right", "up", "down"):
        pts = [(c + 26, c - 30), (c + 26, c + 30), (c - 30, c)]  # pointing left
        if icon == "right":
            pts = [(2 * c - x, y) for x, y in pts]
        elif icon == "up":
            pts = [(y, x) for x, y in pts]
        elif icon == "down":
            pts = [(y, 2 * c - x) for x, y in pts]
        arrow(pts)
    elif icon == "jump":
        arrow([(c, c - 40), (c + 34, c - 4), (c + 14, c - 4), (c + 14, c + 22), (c - 14, c + 22), (c - 14, c - 4),
               (c - 34, c - 4)])
        p.fill(p.poly([(c - 30, c + 32), (c + 30, c + 32), (c + 30, c + 40), (c - 30, c + 40)]), white)
    elif icon == "strike":
        blade = p.tapered([(c - 30, c + 30), (c + 34, c - 34)], 14, 2)
        p.fill(blade, white)
        p.ink(blade, rgb("141730"), 2.0, 0.6)
        p.fill(p.line_mask([(c - 36, c + 8), (c - 8, c + 36)], 9), rgb("ffd27a"))
        p.fill(p.line_mask([(c - 42, c + 42), (c - 30, c + 30)], 9), rgb("ffd27a"))
    elif icon == "dash":
        for dx in (-22, 14):
            arrow([(c + dx - 16, c - 32), (c + dx + 22, c), (c + dx - 16, c + 32), (c + dx - 4, c)])
        for k, y in enumerate((-18, 0, 18)):
            p.fill(p.line_mask([(c - 56, c + y), (c - 40 + k * 4, c + y)], 4), rgb("bff6ff", 0.8))
    elif icon == "talk":
        bubble = p.poly(smooth_closed([(c - 42, c - 30), (c + 42, c - 30), (c + 42, c + 18), (c - 6, c + 18),
                                       (c - 26, c + 38), (c - 20, c + 18), (c - 42, c + 18)], 6, 0.3))
        p.fill(bubble, white)
        p.ink(bubble, rgb("141730"), 2.0, 0.6)
        for dx in (-20, 0, 20):
            p.fill(p.ellipse(c + dx, c - 6, 5, 5), rgb("2e3566"))
    elif icon == "pickup":
        hand = p.poly(smooth_closed([(c - 34, c + 6), (c + 34, c + 6), (c + 26, c + 34), (c - 26, c + 34)], 6, 0.3))
        p.fill(hand, white)
        p.ink(hand, rgb("141730"), 2.0, 0.6)
        gem = p.poly([(c, c - 40), (c + 18, c - 16), (c, c + 2), (c - 18, c - 16)])
        p.fill(gem, rgb("ffb04a"))
        p.ink(gem, rgb("141730"), 2.0, 0.6)
    elif icon == "throw":
        pts = []
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            b = a + math.pi / 4
            pts += [(c + math.cos(a - 0.3) * 20, c + math.sin(a - 0.3) * 20), (c + math.cos(a) * 46, c + math.sin(a) * 46),
                    (c + math.cos(b) * 12, c + math.sin(b) * 12)]
        arrow(pts)
        p.fill(p.ellipse(c, c, 8, 8), rgb("2e3566"))
        for k, y in enumerate((-16, 0, 16)):
            p.fill(p.line_mask([(c - 66, c + y), (c - 50 + k * 4, c + y)], 4), rgb("bff6ff", 0.8))
    elif icon == "menu":
        for row in (-1, 1):
            for col in (-1, 1):
                sq = p.poly(rounded_rect(c + col * 22 - 17, c + row * 22 - 17, c + col * 22 + 17, c + row * 22 + 17,
                                         (7, 7, 7, 7)))
                p.fill(sq, white)
    return p


def highlight() -> Paint:
    """Selection ring drawn over a slot (84x84)."""
    p = Paint(84, 84)
    ring = p.poly(rounded_rect(0, 0, 84, 84, (13, 13, 13, 13))) - p.poly(rounded_rect(5, 5, 79, 79, (10, 10, 10, 10)))
    p.glow(ring.clip(0, 1), rgb("fff0a0", 0.9), 3)
    p.fill(ring.clip(0, 1), rgb("fff3b8"))
    return p


# ---- UI polish (2026-12-16): menu bar, keycaps, window shadow, scroll bars, text field, preview stage

def menu_button(state: str) -> Paint:
    """A slim menu-bar button (nine-patch, margins 18): dark glass with a thin gold rim.
    'normal', 'hover' (brighter, gold glow) or 'pressed'."""
    p = Paint(80, 56)
    rim = p.poly(rounded_rect(1, 1, 79, 55, (16, 16, 16, 16)))
    rim_top, rim_bot = (rgb("fff0b8"), rgb("b07a2a")) if state != "normal" else (rgb("d8bd7a"), rgb("6a4c22"))
    p.fill(rim, p.linear((0, 1), (0, 55), rim_top, rim_bot))
    inner = p.poly(rounded_rect(3.5, 3.5, 76.5, 52.5, (13, 13, 13, 13)))
    top, bot = {"normal": (rgb("2c3368", 0.94), rgb("161a3a", 0.94)),
                "hover": (rgb("414b96", 0.97), rgb("22285a", 0.97)),
                "pressed": (rgb("1c2148", 0.97), rgb("2c3368", 0.97))}[state]
    p.fill(inner, p.linear((0, 3), (0, 53), top, bot), 1.0)
    p.img[..., 3] = np.where(inner > 0.5, np.minimum(p.img[..., 3], 0.97), p.img[..., 3])
    if state != "pressed":
        p.fill(inner * p.poly([(0, 0), (80, 0), (80, 20), (0, 24)]), rgb("ffffff", 0.08 if state == "normal" else 0.14))
    return p


def keycap() -> Paint:
    """A small keyboard-key badge (nine-patch, margins 10) for key hints."""
    p = Paint(32, 32)
    body = p.poly(rounded_rect(1, 1, 31, 31, (8, 8, 8, 8)))
    p.fill(body, p.linear((0, 1), (0, 31), rgb("f4e2b0"), rgb("9a7436")))
    top = p.poly(rounded_rect(3, 2.5, 29, 26, (6, 6, 6, 6)))
    p.fill(top, p.linear((0, 3), (0, 26), rgb("fff6dc"), rgb("e8cf94")))
    return p


def window_shadow() -> Paint:
    """A soft dark shadow drawn under every window (nine-patch, margins 48, 24 px of blur outside the frame)."""
    p = Paint(144, 144)
    body = p.poly(rounded_rect(26, 30, 118, 122, (20, 20, 20, 20)))
    p.glow(body, rgb("05060f", 0.55), 20)
    p.fill(body, rgb("05060f", 0.55))
    return p


def scroll_track() -> Paint:
    """Scroll bar groove (nine-patch, margins 8)."""
    p = Paint(20, 40)
    groove = p.poly(rounded_rect(4, 2, 16, 38, (6, 6, 6, 6)))
    p.fill(groove, rgb("0b0c1c", 0.55))
    return p


def scroll_grabber(hover: bool) -> Paint:
    """Scroll bar handle (nine-patch, margins 9): a gold pill."""
    p = Paint(20, 40)
    pill = p.poly(rounded_rect(3, 2, 17, 38, (7, 7, 7, 7)))
    p.fill(pill, p.linear((3, 0), (17, 0), GOLD_HI if hover else rgb("ecd08a"), GOLD if hover else GOLD_SH))
    p.fill(p.poly(rounded_rect(6, 5, 10, 35, (2, 2, 2, 2))), rgb("ffffff", 0.35))
    return p


def text_field(focus: bool) -> Paint:
    """A text box (nine-patch, margins 14): sunken navy with a gold rim that brightens on focus."""
    p = Paint(48, 48)
    rim = p.poly(rounded_rect(1, 1, 47, 47, (12, 12, 12, 12)))
    p.fill(rim, p.linear((0, 1), (0, 47), GOLD_HI if focus else rgb("b89a5a"), GOLD if focus else rgb("5a4422")))
    inner = p.poly(rounded_rect(4, 4, 44, 44, (9, 9, 9, 9)))
    p.fill(inner, p.linear((0, 4), (0, 44), rgb("0b0d22"), rgb("1c2048")))
    p.shade_edge(inner, 0, 4, rgb("000000"), 0.5, soft=2)
    return p


def preview_stage() -> Paint:
    """The backdrop of the character preview: a soft sky-glow arch with a lit pedestal."""
    w, h = 320, 460
    p = Paint(w, h)
    arch = p.poly(rounded_rect(2, 2, w - 2, h - 2, (150, 150, 22, 22)))
    p.fill(arch, p.linear((0, 2), (0, h - 2), GOLD_HI, GOLD_SH))
    inner = p.poly(rounded_rect(7, 7, w - 7, h - 7, (145, 145, 18, 18)))
    p.fill(inner, p.linear((0, 7), (0, h - 7), rgb("3a4690"), rgb("141836")))
    halo = p.ellipse(w / 2, 170, 130, 130) * inner
    p.fill(halo, p.radial(w / 2, 170, 130, rgb("a8c0ff", 0.35), rgb("a8c0ff", 0.0)))
    rng = np.random.default_rng(7)
    for _ in range(26):
        x, y = float(rng.uniform(30, w - 30)), float(rng.uniform(40, h - 140))
        r = float(rng.uniform(1.2, 2.6))
        p.fill(p.ellipse(x, y, r, r) * inner, rgb("ffffff", float(rng.uniform(0.3, 0.8))))
    disc = p.ellipse(w / 2, h - 66, 118, 26)
    p.glow(disc, rgb("ffd88a", 0.5), 10)
    p.fill(disc, p.linear((0, h - 92), (0, h - 40), rgb("f4d690"), rgb("8a6428")))
    p.fill(p.ellipse(w / 2, h - 70, 104, 18), p.linear((0, h - 88), (0, h - 52), rgb("4a5296"), rgb("23285a")))
    return p


def menu_icon(name: str) -> Paint:
    """48x48 icons for the menu bar and the phone Menu grid."""
    p = Paint(48, 48)
    cream, gold, ink = rgb("fff4dc"), rgb("f2c05a"), rgb("141730")

    def shape(mask, color) -> None:
        p.fill(mask, color)
        p.ink(mask, ink, 1.8, 0.9)

    if name == "inventory":  # a satchel
        shape(p.poly(rounded_rect(8, 16, 40, 42, (8, 8, 8, 8))), p.linear((0, 16), (0, 42), rgb("d89a5a"), rgb("8a5426")))
        shape(p.poly(rounded_rect(8, 16, 40, 28, (8, 8, 4, 4))), p.linear((0, 16), (0, 28), rgb("f0b878"), rgb("b87436")))
        p.fill(p.line_mask(bezier((16, 17), (16, 6), (32, 6), (32, 17), 12), 3), ink)
        shape(p.poly(rounded_rect(21, 24, 27, 32, (2, 2, 2, 2))), gold)
    elif name == "equipment":  # a helm
        dome = p.poly(smooth_closed([(8, 34), (10, 16), (24, 7), (38, 16), (40, 34)], 4, 0.3))
        shape(dome, p.linear((0, 7), (0, 34), rgb("e4ecff"), rgb("7a86b0")))
        shape(p.poly(rounded_rect(6, 32, 42, 40, (3, 3, 3, 3))), gold)
        p.fill(p.poly([(22, 10), (26, 10), (26, 30), (22, 30)]), rgb("f2c05a", 0.9))
    elif name == "stats":  # rising bars
        for k, (x, top) in enumerate(((8, 28), (19, 20), (30, 10))):
            shape(p.poly(rounded_rect(x, top, x + 9, 42, (3, 3, 1, 1))), [rgb("7ad8a0"), rgb("8ac8ff"), gold][k])
    elif name == "map":  # a folded map with a route
        shape(p.poly([(6, 12), (18, 8), (30, 12), (42, 8), (42, 38), (30, 42), (18, 38), (6, 42)]),
              p.linear((0, 8), (0, 42), rgb("f6e6bc"), rgb("d4b678")))
        p.fill(p.line_mask([(18, 8), (18, 38)], 1.5), rgb("8a6428", 0.6))
        p.fill(p.line_mask([(30, 12), (30, 42)], 1.5), rgb("8a6428", 0.6))
        p.fill(p.line_mask(bezier((11, 34), (18, 20), (26, 34), (36, 16), 14), 2.4), rgb("d0485a"))
        shape(p.ellipse(36, 16, 3.5, 3.5), rgb("d0485a"))
    elif name == "skills":  # a four-point spark
        star = p.poly([(24, 4), (29, 19), (44, 24), (29, 29), (24, 44), (19, 29), (4, 24), (19, 19)])
        p.glow(star, rgb("8ad8ff", 0.7), 4)
        shape(star, p.radial(24, 24, 20, rgb("ffffff"), rgb("8ac8ff")))
    elif name == "quests":  # a scroll with a mark
        shape(p.poly(rounded_rect(10, 8, 38, 40, (4, 4, 4, 4))), p.linear((0, 8), (0, 40), rgb("fbefcc"), rgb("dcc088")))
        shape(p.poly(rounded_rect(7, 5, 41, 11, (3, 3, 3, 3))), rgb("c89a52"))
        shape(p.poly(rounded_rect(7, 37, 41, 43, (3, 3, 3, 3))), rgb("c89a52"))
        p.fill(p.poly(rounded_rect(22, 14, 26, 28, (2, 2, 2, 2))), rgb("d0485a"))
        p.fill(p.ellipse(24, 33, 2.4, 2.4), rgb("d0485a"))
    elif name == "journal":  # a book with a ribbon
        shape(p.poly(rounded_rect(9, 6, 39, 42, (4, 4, 4, 4))), p.linear((9, 0), (39, 0), rgb("4a8ac8"), rgb("2a4a8a")))
        p.fill(p.poly(rounded_rect(13, 6, 15, 42, (1, 1, 1, 1))), rgb("1c2e5a"))
        shape(p.poly([(28, 6), (34, 6), (34, 22), (31, 19), (28, 22)]), rgb("d0485a"))
        shape(p.poly(smooth_closed([(20, 24), (24, 18), (28, 24), (24, 32)], 3, 0.3)), gold)
    elif name == "keys":  # a key
        shape(p.ellipse(15, 24, 9, 9), gold)
        p.fill(p.ellipse(15, 24, 3.5, 3.5), ink)
        shape(p.poly([(22, 21), (42, 21), (42, 27), (38, 27), (38, 32), (34, 32), (34, 27), (22, 27)]), gold)
    elif name == "pause":  # a cog
        teeth = []
        for k in range(16):
            a = k * math.pi / 8
            r = 20 if k % 2 == 0 else 15
            teeth.append((24 + math.cos(a) * r, 24 + math.sin(a) * r))
        shape(p.poly(smooth_closed(teeth, 2, 0.15)), p.linear((0, 4), (0, 44), rgb("e4ecff"), rgb("8a96c0")))
        shape(p.ellipse(24, 24, 6, 6), rgb("2c3368"))
    elif name == "resume":  # a play arrow
        tri = p.poly(smooth_closed([(14, 8), (40, 24), (14, 40)], 3, 0.25))
        p.glow(tri, rgb("8ad8a0", 0.6), 3)
        shape(tri, p.linear((0, 8), (0, 40), rgb("c8f8d8"), rgb("4aa870")))
    elif name == "fullscreen":  # a screen with its corners pushed outwards
        shape(p.poly(rounded_rect(10, 13, 38, 35, (3, 3, 3, 3))), p.linear((0, 13), (0, 35), rgb("8ac8ff"), rgb("3a5aa8")))
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            cx, cy = 24 + sx * 19, 24 + sy * 19
            shape(p.poly([(cx, cy), (cx - sx * 10, cy), (cx - sx * 10, cy - sy * 3.5), (cx - sx * 3.5, cy - sy * 3.5),
                          (cx - sx * 3.5, cy - sy * 10), (cx, cy - sy * 10)]), gold)
    elif name == "characters":  # two hooded heads
        for cx, cy, top, bot in ((31, 20, "c8d0f0", "6a74a8"), (18, 25, "fff4dc", "c8a070")):
            shape(p.poly(smooth_closed([(cx - 11, cy + 20), (cx - 10, cy - 4), (cx, cy - 12), (cx + 10, cy - 4), (cx + 11, cy + 20)], 4, 0.3)),
                  p.linear((0, cy - 12), (0, cy + 20), rgb(top), rgb(bot)))
            p.fill(p.ellipse(cx, cy, 5.5, 4), ink)
    return p


if __name__ == "__main__":
    save(window(), "window")
    save(plus_button(), "plus")
    save(tab(True), "tab_on")
    save(tab(False), "tab_off")
    save(close_button(), "close")
    save(highlight(), "slot_highlight")
    for state in ("normal", "hover", "disabled"):
        save(button(state), f"button_{state}")
    save(bar_panel(), "bar_panel")
    for kind in ("under", "over", "hp", "mp", "xp"):
        save(gauge(kind), f"gauge_{kind}")
    save(badge(), "badge")
    save(slot(), "slot")
    save(panel(), "panel")
    save(icon_attack(), "icon_attack")
    save(icon_glide(), "icon_glide")
    save(icon_ember(), "icon_ember")
    for icon in ("left", "right", "up", "down", "jump", "strike", "dash", "talk", "pickup", "throw", "menu"):
        save(touch_button(icon), f"touch_{icon}")
        save(touch_button(icon, pressed=True), f"touch_{icon}_on")
    for state in ("normal", "hover", "pressed"):
        save(menu_button(state), f"menu_button_{state}")
    save(keycap(), "keycap")
    save(window_shadow(), "window_shadow")
    save(scroll_track(), "scroll_track")
    save(scroll_grabber(False), "scroll_grabber")
    save(scroll_grabber(True), "scroll_grabber_hover")
    save(text_field(False), "text_field")
    save(text_field(True), "text_field_focus")
    save(preview_stage(), "preview_stage")
    for icon in ("inventory", "equipment", "stats", "map", "skills", "quests", "journal", "keys", "pause", "resume", "characters", "fullscreen"):
        save(menu_icon(icon), f"menu_{icon}")
