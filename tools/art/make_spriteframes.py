"""Turns each sprite sheet (assets/sprites/<name>/<name>.png + .json) into a Godot
SpriteFrames resource (<name>_frames.tres) that an AnimatedSprite2D can play.

Run after draw_characters.py:  python3 tools/art/make_spriteframes.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPRITES = ROOT / "assets" / "sprites"


def build(sheet_dir: Path) -> Path:
    name = sheet_dir.name
    meta = json.loads((sheet_dir / f"{name}.json").read_text())
    fw, fh = meta["frame_size"]
    cols = meta["columns"]
    used = sorted({f for anim in meta["animations"].values() for f in anim["frames"]})

    lines = [f'[gd_resource type="SpriteFrames" load_steps={len(used) + 2} format=3]', ""]
    lines.append(f'[ext_resource type="Texture2D" path="res://assets/sprites/{name}/{name}.png" id="1_sheet"]')
    lines.append("")
    for f in used:
        x, y = (f % cols) * fw, (f // cols) * fh
        lines += [f'[sub_resource type="AtlasTexture" id="frame_{f}"]', 'atlas = ExtResource("1_sheet")',
                  f"region = Rect2({x}, {y}, {fw}, {fh})", ""]

    anims = []
    for anim_name, anim in meta["animations"].items():
        frames = ", ".join('{"duration": 1.0, "texture": SubResource("frame_%d")}' % f for f in anim["frames"])
        loop = "true" if anim["loop"] else "false"
        anims.append('{"frames": [%s], "loop": %s, "name": &"%s", "speed": %.1f}' % (frames, loop, anim_name, anim["fps"]))
    lines += ["[resource]", "animations = [" + ", ".join(anims) + "]", ""]

    out = sheet_dir / f"{name}_frames.tres"
    out.write_text("\n".join(lines))
    return out


if __name__ == "__main__":
    for d in sorted(p for p in SPRITES.iterdir() if (p / f"{p.name}.json").exists()):
        print("wrote", build(d).relative_to(ROOT))
