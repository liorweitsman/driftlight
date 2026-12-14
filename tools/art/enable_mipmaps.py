"""Turns on mipmaps for every art texture, so art drawn at 4x stays smooth when Godot shows it
smaller (the project's default filter is linear with mipmaps). Run after Godot has imported new
images:  godot --headless --path . --import && python3 tools/art/enable_mipmaps.py && godot --headless --path . --import
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

changed = 0
for folder in ("assets/sprites", "assets/tiles", "assets/backdrops", "assets/ui", "assets/items", "assets/skills"):
    for imp in (ROOT / folder).rglob("*.png.import"):
        if "layout" in imp.name:
            continue
        text = imp.read_text()
        if "mipmaps/generate=false" in text:
            imp.write_text(text.replace("mipmaps/generate=false", "mipmaps/generate=true"))
            changed += 1
print(f"mipmaps turned on for {changed} textures")
