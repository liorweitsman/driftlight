"""Turns on mipmaps for every art texture, so art drawn at 4x stays smooth when Godot shows it
smaller (the project's default filter is linear with mipmaps). Also keeps the tint masks' colours
where their alpha is clear (the alpha holds the hero's cloth, see pell_tint.gdshader). Run after Godot has imported new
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
        new = text.replace("mipmaps/generate=false", "mipmaps/generate=true")
        if imp.name.endswith("_mask.png.import"):
            new = new.replace("process/fix_alpha_border=true", "process/fix_alpha_border=false")
        if new != text:
            imp.write_text(new)
            changed += 1
print(f"import settings changed for {changed} textures")
