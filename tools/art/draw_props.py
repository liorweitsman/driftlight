"""Draws the Rope Shoals props: the wind lighthouse (rest point), the kite shrine and its relic,
the dark Anchor Lighthouse, and a soft glow used for lamps.

Writes sheets in the same format as draw_characters.py; run make_spriteframes.py afterwards.
Run:  python3 tools/art/draw_props.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from pixel import PAL, Canvas, hex_color, save_png, sheet

ROOT = Path(__file__).resolve().parents[2]
SPRITES = ROOT / "assets" / "sprites"


def write(name: str, frames: list, columns: int, animations: dict) -> None:
    d = SPRITES / name
    save_png(sheet(frames, columns), d / f"{name}.png")
    meta = {"frame_size": [frames[0].w, frames[0].h], "columns": columns, "animations": animations}
    (d / f"{name}.json").write_text(json.dumps(meta, indent=1))
    print(f"{name}: {len(frames)} frames")


def tapered(c: Canvas, cx: float, y_top: int, y_bottom: int, w_top: float, w_bottom: float, colors: dict) -> None:
    """A tapered stone tower body, lit from the left."""
    for y in range(y_top, y_bottom + 1):
        t = (y - y_top) / max(1, y_bottom - y_top)
        half = (w_top + (w_bottom - w_top) * t) / 2
        x0, x1 = int(round(cx - half)), int(round(cx + half)) - 1
        c.hline(x0, x1, y, colors["mid"])
        c.hline(x0, x0 + 1, y, colors["hi"])
        c.hline(x1 - 2, x1, y, colors["sh"])


def pennant(c: Canvas, x: int, y: int, phase: int) -> None:
    """A little teal ribbon flapping from a pole top."""
    wave = [0, 1, 0, -1][phase % 4]
    for k in range(6):
        dy = int(round(np.sin((k + phase) * 1.1) * 1.2)) + (wave if k > 3 else 0)
        c.set(x + 1 + k, y + dy, PAL["ribbon"] if k < 4 else PAL["ribbon_sh"])
        if k < 3:
            c.set(x + 1 + k, y + dy + 1, PAL["ribbon_sh"])


def lighthouse(lit: bool, phase: int) -> Canvas:
    c = Canvas(24, 48)
    stone = {"hi": PAL["stone_hi"], "mid": PAL["stone"], "sh": PAL["stone_sh"]}
    # rock footing
    c.rect(4, 44, 19, 47, PAL["rock"])
    c.hline(5, 18, 44, PAL["rock_hi"])
    c.rect(16, 45, 19, 47, PAL["rock_sh"])
    tapered(c, 12, 18, 43, 9, 14, stone)
    for y0 in (24, 34):  # red bands
        for y in range(y0, y0 + 3):
            row = np.nonzero(c.px[y, :, 3])[0]
            c.hline(int(row.min()), int(row.max()), y, PAL["stripe"])
            c.set(int(row.max()), y, hex_color("6e3630"))
    c.rect(10, 38, 13, 43, PAL["ink"])  # door
    c.set(10, 38, PAL["outline"]); c.set(13, 38, PAL["outline"])
    c.set(12, 30, PAL["ink"]); c.set(12, 31, PAL["ink"])  # window
    c.rect(6, 16, 17, 17, PAL["wood_sh"])  # gallery
    for x in range(6, 18, 2):
        c.set(x, 15, PAL["wood"])
    c.hline(6, 17, 14, PAL["wood"])
    glass = (PAL["lamp_hot"], PAL["lamp"]) if lit else (hex_color("3a3f55"), hex_color("2a2d40"))
    c.rect(8, 9, 15, 13, glass[1])  # lamp room
    if lit:
        c.rect(10, 10, 13, 12, glass[0] if phase % 2 == 0 else PAL["lamp"])
        c.set(11, 11, (255, 255, 255, 255))
    else:
        c.set(9, 10, hex_color("5d6478"))
    for x in (8, 11, 15):  # mullions
        c.rect(x, 9, x, 13, PAL["ink"])
    c.polygon([(6, 9), (18, 9), (12, 3)], hex_color("4b4562"))  # roof
    c.line(7, 8, 12, 3, hex_color("6f6688"))
    c.rect(12, 0, 12, 3, PAL["ink"])  # pole
    pennant(c, 12, 1, phase)
    c.outline()
    return c


def shrine() -> Canvas:
    c = Canvas(32, 32)
    stone = {"hi": PAL["stone"], "mid": PAL["stone_sh"], "sh": hex_color("5f5a55")}
    tapered(c, 16, 14, 31, 16, 20, stone)
    c.rect(5, 11, 26, 14, PAL["stone"])  # top slab
    c.hline(5, 26, 11, PAL["stone_hi"])
    c.rect(23, 12, 26, 14, PAL["stone_sh"])
    # carved wind spiral
    for (x, y) in ((15, 19), (16, 19), (17, 20), (17, 21), (16, 22), (15, 22), (14, 21), (14, 20), (13, 19),
                   (13, 23), (18, 23), (19, 22), (19, 18), (12, 18)):
        c.set(x, y, hex_color("57c2b6") if (x + y) % 3 else PAL["ink"])
    c.rect(4, 29, 27, 31, PAL["rock"])  # mossy base
    c.hline(4, 27, 29, PAL["moss"])
    c.set(6, 28, PAL["moss_hi"]); c.set(24, 28, PAL["moss_hi"])
    c.outline()
    return c


def relic() -> Canvas:
    """The Kite Cloak, folded like a kite, with its trailing ribbon."""
    c = Canvas(16, 16)
    c.polygon([(8, 1), (14, 7), (8, 12), (2, 7)], PAL["cloak"])
    c.polygon([(8, 1), (14, 7), (8, 7)], PAL["cloak_hi"])
    c.polygon([(8, 7), (8, 12), (2, 7)], PAL["cloak_sh"])
    c.line(8, 1, 8, 12, PAL["spar"])
    c.line(2, 7, 14, 7, PAL["spar"])
    for k in range(4):
        c.set(8 + (k % 2), 13 + k // 2 + (k % 2), PAL["ribbon"])
    c.outline()
    return c


def anchor_beacon() -> Canvas:
    c = Canvas(48, 120)
    dark = {"hi": hex_color("6a6478"), "mid": hex_color("4a4558"), "sh": hex_color("332f40")}
    c.rect(8, 112, 39, 119, PAL["rock"])
    c.hline(9, 38, 112, PAL["rock_hi"])
    tapered(c, 24, 34, 111, 18, 28, dark)
    for y0 in (52, 76, 98):
        for y in range(y0, y0 + 5):
            row = np.nonzero(c.px[y, :, 3])[0]
            c.hline(int(row.min()), int(row.max()), y, hex_color("5a3438"))
            c.set(int(row.max()), y, hex_color("3c2428"))
    c.rect(21, 100, 26, 111, PAL["outline"])  # sealed door
    c.rect(23, 64, 24, 68, PAL["outline"])
    c.rect(23, 86, 24, 90, PAL["outline"])
    c.rect(12, 31, 35, 34, hex_color("332f40"))  # gallery
    for x in range(12, 36, 3):
        c.rect(x, 27, x, 30, hex_color("4a4558"))
    c.hline(12, 35, 26, hex_color("4a4558"))
    c.rect(16, 14, 31, 26, hex_color("1f2133"))  # dark lantern room
    for x in (16, 21, 26, 31):
        c.rect(x, 14, x, 26, PAL["ink"])
    c.set(18, 16, hex_color("3a3f55")); c.set(19, 17, hex_color("3a3f55"))
    c.polygon([(12, 14), (36, 14), (24, 2)], hex_color("2a2638"))
    c.line(13, 13, 24, 2, hex_color("4a4558"))
    # a broken anchor chain hanging from the gallery
    for k in range(18):
        x, y = 36 + (k // 6), 35 + k
        c.set(x, y, hex_color("8c8496") if k % 2 else hex_color("5e5868"))
    c.outline()
    return c


def glow(size: int = 48) -> Canvas:
    """Soft round light in four stepped rings (tinted and blended additively in Godot)."""
    c = Canvas(size, size)
    yy, xx = np.mgrid[0:size, 0:size]
    d = np.hypot(xx - (size - 1) / 2, yy - (size - 1) / 2) / (size / 2)
    a = np.clip(1 - d, 0, 1) ** 1.6
    stepped = np.floor(a * 5) / 5
    c.px[..., :3] = 255
    c.px[..., 3] = (stepped * 200).astype(np.uint8)
    return c


if __name__ == "__main__":
    write("lighthouse", [lighthouse(False, p) for p in range(4)] + [lighthouse(True, p) for p in range(4)], 4, {
        "unlit": {"frames": [0, 1, 2, 3], "fps": 6, "loop": True},
        "lit": {"frames": [4, 5, 6, 7], "fps": 6, "loop": True},
    })
    write("shrine", [shrine()], 1, {"idle": {"frames": [0], "fps": 1, "loop": False}})
    write("relic", [relic()], 1, {"idle": {"frames": [0], "fps": 1, "loop": False}})
    write("anchor_beacon", [anchor_beacon()], 1, {"idle": {"frames": [0], "fps": 1, "loop": False}})
    g = glow()
    save_png(g, SPRITES / "fx" / "glow.png")
    print("glow written")
