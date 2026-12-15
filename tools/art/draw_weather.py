"""Paints the little particle sprites for map weather (falling leaves, petals, rain, glass flakes,
fireflies...) and writes one WeatherStyle resource per kind, so a map can say `weather="petals"`.

    python3 tools/art/draw_weather.py            -> assets/sprites/weather/<kind>.png
                                                    data/weather/<kind>.tres

Sprites are drawn at 4x and shown at about 0.25 (the style's scale range), like the other art.
Change a style's numbers here and run the script again rather than editing the .tres files.
"""
from __future__ import annotations

from pathlib import Path

from paint import Paint, rgb


def godot_color(hex_value: str) -> str:
    """'fff4ec' or 'ffffffb0' -> 'Color(1, 0.957, 0.925, 1)' (how .tscn and .tres files write colours)."""
    h = hex_value.lstrip("#")
    parts = [int(h[i:i + 2], 16) / 255 for i in range(0, len(h), 2)] + ([1.0] if len(h) == 6 else [])
    return "Color(%s)" % ", ".join(f"{v:.4g}" for v in parts)

ROOT = Path(__file__).resolve().parents[2]


def leaf(body: tuple, shade: tuple, vein: tuple) -> Paint:
    p = Paint(40, 40)
    m = p.poly([(6, 30), (14, 12), (30, 6), (28, 22), (12, 34)])
    m = p.blur_mask(m, 0.6)
    p.fill(m, body)
    p.shade_edge(m, 3, 3, shade, 0.6)
    p.fill(p.line_mask([(8, 32), (18, 20), (29, 8)], 1.4), vein)
    p.outline(rgb("2a2a3a", 0.85), 1.4)
    return p


def petal(body: tuple, tip: tuple) -> Paint:
    p = Paint(32, 32)
    m = p.ellipse(16, 16, 11, 6, 30)
    p.fill(m, body)
    p.fill_inside(m, p.radial(22, 12, 10, tip, rgb("ffffff", 0.0)), 0.8)
    p.outline(rgb("6a3a5a", 0.6), 1.0)
    return p


def mote(core: tuple, halo: tuple, size: float = 6) -> Paint:
    p = Paint(40, 40)
    p.glow(p.ellipse(20, 20, size, size), halo, size * 1.6, 0.9)
    p.fill(p.ellipse(20, 20, size * 0.55, size * 0.55), core)
    return p


def raindrop() -> Paint:
    p = Paint(12, 64)
    p.fill(p.tapered([(6, 2), (6, 62)], 0.4, 2.2), rgb("d8ecff", 0.8))
    return p


def flake() -> Paint:
    """A tiny six-pointed glass flake."""
    p = Paint(36, 36)
    import math
    for k in range(3):
        a = math.pi / 3 * k
        dx, dy = math.cos(a) * 13, math.sin(a) * 13
        p.fill(p.line_mask([(18 - dx, 18 - dy), (18 + dx, 18 + dy)], 2.4), rgb("eaf8ff"))
    p.glow(p.ellipse(18, 18, 4, 4), rgb("bff4ff"), 6, 0.8)
    return p


def snowflake() -> Paint:
    """A soft round snowflake."""
    p = Paint(32, 32)
    p.glow(p.ellipse(16, 16, 6, 6), rgb("ffffff"), 5, 0.7)
    p.fill(p.ellipse(16, 16, 6, 6), rgb("ffffff"))
    return p


def sand_grain() -> Paint:
    """A short streak of blowing sand, drawn upright: aligned particles point their Y axis along
    the way they move, so it ends up lying along the wind."""
    p = Paint(12, 48)
    p.fill(p.tapered([(6, 4), (6, 44)], 0.6, 2.4), rgb("ffe8b8", 0.85))
    return p


def feather() -> Paint:
    p = Paint(48, 48)
    p.fill(p.line_mask([(10, 40), (38, 8)], 1.4), rgb("c8b8a0"))
    vane = p.poly([(12, 36), (16, 22), (28, 10), (37, 9), (34, 18), (24, 30)])
    p.fill(p.blur_mask(vane, 0.8), rgb("fbf8f0"))
    p.shade_edge(vane, 2, 2, rgb("cfc8d8"), 0.7)
    p.outline(rgb("4a4458", 0.7), 1.2)
    return p


def fluff() -> Paint:
    """A dandelion seed: a soft round puff on a little stalk."""
    p = Paint(40, 40)
    p.fill(p.line_mask([(20, 20), (20, 36)], 1.2), rgb("e8e0c8"))
    p.glow(p.ellipse(20, 16, 8, 8), rgb("ffffff"), 5, 0.6)
    p.fill(p.ellipse(20, 16, 7, 7), rgb("ffffff", 0.85))
    return p


# kind -> sprite painter and particle numbers. Units: amount = particles alive at once, lifetime and
# preprocess in seconds, speeds in px/s, gravity in px/s^2, spin in degrees/s, sway = sideways
# wobble in px/s^2, scale = sprite scale range (art is at 4x), front = drawn in front of the world.
STYLES = {
    "leaves": dict(art=lambda: leaf(rgb("8acb5a"), rgb("4f8a3a"), rgb("e8f4b0")), amount=18, lifetime=7.0,
                   direction=(1, 0.4), spread=25, speed=(30, 55), gravity=(6, 14), spin=(-90, 90), sway=30,
                   scale=(0.22, 0.32), color="ffffff", front=True),
    "autumn": dict(art=lambda: leaf(rgb("f0a040"), rgb("c0602a"), rgb("ffe6a0")), amount=20, lifetime=7.0,
                   direction=(1, 0.5), spread=30, speed=(25, 50), gravity=(8, 16), spin=(-120, 120), sway=34,
                   scale=(0.22, 0.32), color="ffffff", front=True),
    "petals": dict(art=lambda: petal(rgb("ffc8dc"), rgb("ffffff")), amount=26, lifetime=8.0,
                   direction=(1, 0.3), spread=30, speed=(18, 40), gravity=(4, 10), spin=(-160, 160), sway=26,
                   scale=(0.2, 0.3), color="ffffff", front=True),
    "feathers": dict(art=feather, amount=8, lifetime=10.0, direction=(1, 0.25), spread=20, speed=(10, 24),
                     gravity=(2, 6), spin=(-40, 40), sway=18, scale=(0.22, 0.3), color="ffffff", front=True),
    "fluff": dict(art=fluff, amount=22, lifetime=9.0, direction=(1, -0.15), spread=35, speed=(14, 30),
                  gravity=(-3, 2), spin=(-30, 30), sway=16, scale=(0.18, 0.28), color="ffffff", front=True),
    "rain": dict(art=raindrop, amount=120, lifetime=1.1, direction=(0.18, 1), spread=3, speed=(380, 460),
                 gravity=(0, 0), spin=(0, 0), sway=0, scale=(0.22, 0.3), color="ffffffb0", front=True,
                 align=True),
    "fireflies": dict(art=lambda: mote(rgb("fff8b0"), rgb("d8f070")), amount=22, lifetime=6.0,
                      direction=(0, -1), spread=180, speed=(4, 14), gravity=(0, 0), spin=(0, 0), sway=22,
                      scale=(0.14, 0.24), color="ffffff", front=False, pulse=True),
    "spores": dict(art=lambda: mote(rgb("fbffd0"), rgb("a8e060"), 5), amount=34, lifetime=9.0, direction=(0.2, -1),
                   spread=50, speed=(3, 10), gravity=(0, -1.5), spin=(0, 0), sway=20, scale=(0.12, 0.22),
                   color="ffffff", front=False, pulse=True),
    "motes": dict(art=lambda: mote(rgb("ffffff"), rgb("bff4ff")), amount=24, lifetime=7.0, direction=(0, -1),
                  spread=60, speed=(4, 12), gravity=(0, -2), spin=(0, 0), sway=12, scale=(0.1, 0.2),
                  color="ffffff", front=False, pulse=True),
    "glass_snow": dict(art=flake, amount=40, lifetime=8.0, direction=(0.3, 1), spread=20, speed=(16, 32),
                       gravity=(0, 4), spin=(-60, 60), sway=14, scale=(0.14, 0.24), color="ffffff", front=True),
    "aurora_sparks": dict(art=lambda: mote(rgb("e8fff4"), rgb("6ad8a8")), amount=30, lifetime=5.0,
                          direction=(0, -1), spread=40, speed=(10, 26), gravity=(0, -4), spin=(0, 0), sway=18,
                          scale=(0.12, 0.22), color="ffffff", front=False, pulse=True),
    "cave_dust": dict(art=lambda: mote(rgb("f0e8ff"), rgb("a88ad8"), 4), amount=30, lifetime=9.0,
                      direction=(0, 1), spread=50, speed=(3, 8), gravity=(0, 1), spin=(0, 0), sway=8,
                      scale=(0.1, 0.16), color="ffffffc0", front=False, pulse=True),
    "snow": dict(art=snowflake, amount=60, lifetime=9.0, direction=(0.15, 1), spread=15, speed=(18, 34),
                 gravity=(0, 3), spin=(0, 0), sway=16, scale=(0.12, 0.26), color="ffffff", front=True),
    "blizzard": dict(art=snowflake, amount=140, lifetime=2.6, direction=(1, 0.35), spread=10, speed=(170, 240),
                     gravity=(0, 10), spin=(0, 0), sway=30, scale=(0.1, 0.22), color="ffffffd0", front=True),
    "sand": dict(art=sand_grain, amount=70, lifetime=2.2, direction=(1, 0.05), spread=6, speed=(160, 240),
                 gravity=(0, 4), spin=(0, 0), sway=20, scale=(0.16, 0.3), color="ffffffc0", front=True, align=True),
    "hibiscus": dict(art=lambda: petal(rgb("ff6a8a"), rgb("ffd0a0")), amount=18, lifetime=8.0,
                     direction=(1, 0.3), spread=30, speed=(20, 42), gravity=(4, 10), spin=(-160, 160), sway=26,
                     scale=(0.22, 0.32), color="ffffff", front=True),
    "sea_spray": dict(art=lambda: mote(rgb("ffffff"), rgb("a8f0ff"), 4), amount=28, lifetime=5.0,
                      direction=(0.4, -1), spread=40, speed=(8, 20), gravity=(0, -2), spin=(0, 0), sway=14,
                      scale=(0.1, 0.18), color="ffffff", front=False, pulse=True),
}


def tres(kind: str, s: dict) -> str:
    dx, dy = s["direction"]
    return "\n".join([
        '[gd_resource type="Resource" script_class="WeatherStyle" load_steps=3 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/levels/props/weather_style.gd" id="1_script"]',
        f'[ext_resource type="Texture2D" path="res://assets/sprites/weather/{kind}.png" id="2_tex"]', "",
        "[resource]", 'script = ExtResource("1_script")', 'texture = ExtResource("2_tex")',
        f"amount = {s['amount']}", f"lifetime = {s['lifetime']}", f"direction = Vector2({dx}, {dy})",
        f"spread = {float(s['spread'])}", f"speed_min = {float(s['speed'][0])}", f"speed_max = {float(s['speed'][1])}",
        f"gravity_min = {float(s['gravity'][0])}", f"gravity_max = {float(s['gravity'][1])}",
        f"spin_min = {float(s['spin'][0])}", f"spin_max = {float(s['spin'][1])}", f"sway = {float(s['sway'])}",
        f"scale_min = {s['scale'][0]}", f"scale_max = {s['scale'][1]}", f'color = {godot_color(s["color"])}',
        f"in_front = {'true' if s['front'] else 'false'}", f"align_to_motion = {'true' if s.get('align') else 'false'}",
        f"pulse = {'true' if s.get('pulse') else 'false'}", ""])


if __name__ == "__main__":
    import sys
    wanted = set(sys.argv[1:])
    art_dir = ROOT / "assets" / "sprites" / "weather"
    data_dir = ROOT / "data" / "weather"
    art_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    for kind, style in STYLES.items():
        if wanted and kind not in wanted:
            continue
        style["art"]().result().save(art_dir / f"{kind}.png", optimize=True)
        (data_dir / f"{kind}.tres").write_text(tres(kind, style))
        print("wrote", kind)
