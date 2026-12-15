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


def highlight() -> Paint:
    """Selection ring drawn over a slot (84x84)."""
    p = Paint(84, 84)
    ring = p.poly(rounded_rect(0, 0, 84, 84, (13, 13, 13, 13))) - p.poly(rounded_rect(5, 5, 79, 79, (10, 10, 10, 10)))
    p.glow(ring.clip(0, 1), rgb("fff0a0", 0.9), 3)
    p.fill(ring.clip(0, 1), rgb("fff3b8"))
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
