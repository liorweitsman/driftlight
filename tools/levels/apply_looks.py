"""Gives the hand-made Rope Shoals rooms (made before roomgen.py) their own look, weather and
light, the same three things generated maps set with `m.look`, `m.weather` and `m.tint`.

    python3 tools/levels/apply_looks.py

Safe to run again: it replaces what it added last time. Looks come from tools/art/draw_map_looks.py,
weather from tools/art/draw_weather.py.
"""
from __future__ import annotations

import re
from pathlib import Path


def godot_color(hex_value: str) -> str:
    """'fff4ec' or 'ffffffb0' -> 'Color(1, 0.957, 0.925, 1)' (how .tscn and .tres files write colours)."""
    h = hex_value.lstrip("#")
    parts = [int(h[i:i + 2], 16) / 255 for i in range(0, len(h), 2)] + ([1.0] if len(h) == 6 else [])
    return "Color(%s)" % ", ".join(f"{v:.4g}" for v in parts)

ROOT = Path(__file__).resolve().parents[2]

# scene -> (look, weather or None, light tint hex or None, music track or None to keep the region's)
ROOMS = {
    "rope_shoals/shoals_01_landing_isle.tscn": ("shoals_dawn", "feathers", None),
    "rope_shoals/shoals_02_frayed_bridge.tscn": ("shoals_noon", "leaves", None),
    "rope_shoals/shoals_03_rope_ladder.tscn": ("shoals_gold", "fluff", "fff2e0"),
    "rope_shoals/shoals_04_wind_hollow.tscn": ("shoals_gale", "leaves", "dde4ea", "shoals_storm"),
    "rope_shoals/shoals_05_kite_shrine.tscn": ("shoals_twilight", "petals", "f0dcec"),
    "rope_shoals/shoals_06_severed_span.tscn": ("shoals_storm", "rain", "b8bcd8", "shoals_storm"),
    "rope_shoals/shoals_07_silent_anchor.tscn": ("shoals_night", "fireflies", "a8b4e0", "silent_tower"),
}
BACKDROP = re.compile(r'path="res://scenes/levels/backdrops/[\w/]+\.tscn" id="9_backdrop"')


def apply(text: str, look: str, weather: str | None, tint: str | None, music: str | None = None) -> str:
    text = BACKDROP.sub(f'path="res://scenes/levels/backdrops/looks/{look}.tscn" id="9_backdrop"', text)
    if music:
        text = re.sub(r'path="res://assets/audio/music/\w+\.ogg"', f'path="res://assets/audio/music/{music}.ogg"', text, count=1)
    # Take out what an earlier run added.
    text = re.sub(r'\[ext_resource type="(PackedScene|Resource)" path="res://(scenes/levels/props/weather\.tscn|data/weather/\w+\.tres)" id="look_\w+"\]\n', "", text)
    text = re.sub(r'\[node name="Weather" parent="\." instance=ExtResource\("look_weather"\)\]\nstyle = ExtResource\("look_style"\)\n\n', "", text)
    text = re.sub(r'\[node name="Light" type="CanvasModulate" parent="\."\]\ncolor = Color\([^)]*\)\n\n', "", text)
    ext, nodes = [], []
    if weather:
        ext += ['[ext_resource type="PackedScene" path="res://scenes/levels/props/weather.tscn" id="look_weather"]',
                f'[ext_resource type="Resource" path="res://data/weather/{weather}.tres" id="look_style"]']
        nodes += ['[node name="Weather" parent="." instance=ExtResource("look_weather")]', 'style = ExtResource("look_style")', ""]
    if tint:
        nodes += ['[node name="Light" type="CanvasModulate" parent="."]', f'color = {godot_color(tint)}', ""]
    if ext:
        last = list(re.finditer(r"\[ext_resource [^\n]*\]\n", text))[-1]
        text = text[:last.end()] + "\n".join(ext) + "\n" + text[last.end():]
    marker = '[node name="Backdrop" parent="." instance=ExtResource("9_backdrop")]\n'
    at = text.index(marker) + len(marker)
    at = text.index("\n[node ", at) + 1  # after the Backdrop node's own lines
    return text[:at] + ("\n".join(nodes) + "\n" if nodes else "") + text[at:]


if __name__ == "__main__":
    for scene, (look, weather, tint, *music) in ROOMS.items():
        path = ROOT / "scenes/levels" / scene
        path.write_text(apply(path.read_text(), look, weather, tint, *music))
        print("looked", scene, look, weather or "-", tint or "-")
