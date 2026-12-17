# Driftlight art tools

All of Driftlight's art is original, drawn by these Python scripts (Pillow + numpy, no third-party
images) in a smooth, hand-drawn-looking 2D style. Run from the project folder:

    python3 tools/art/draw_characters.py   # attack effects (sword slash, Thief stab), embers
    python3 tools/art/draw_hero.py         # the hero (vector SVG, rendered by Chromium): body per class, windsock tail per style, arm+weapon; plus tint masks (~30 s)
    python3 tools/art/draw_hero.py preview out.png   # every class and frame on one sheet, to check poses (walk/run strides, jumps, back-view climb)
    python3 tools/art/draw_npcs.py [names] # townspeople (Mira, Corran, Tali, Bram, Oren, Vessa)
    python3 tools/art/draw_props.py        # lighthouse, shrine, relic, Anchor Lighthouse, glow, cloud sea, spikes
    python3 tools/art/make_spriteframes.py # sheets + JSON -> Godot SpriteFrames (.tres)
    python3 tools/art/draw_decor.py        # scenery scattered on platforms (bushes, grass, vines...)
    python3 tools/art/draw_ui.py           # HUD and windows: status bar, gauges, badge, slots, icons, frames, tabs
    python3 tools/art/draw_items.py        # item icons (potions, materials, throwing stars and their <id>_thrown flying star) -> assets/items/ (names: only those)
    python3 tools/art/draw_worn.py         # equipment as worn on the hero (from draw_gear.py drawings) -> assets/sprites/worn/ + pieces.json (`sheet out.png`: all pieces, anchors marked)
    python3 tools/art/draw_gear.py         # equipment icons, vector art, one object per piece -> assets/items/ (names: only those; `sheets`: docs/equips/; `pro`: docs/pro_gear/icons.png, starter vs top pieces)
    python3 tools/art/draw_skills.py       # skill icons and projectiles -> assets/skills/
    python3 tools/art/draw_path_skills.py  # 2nd-job (path) skill icons -> assets/skills/
    python3 tools/art/draw_backdrops.py [rope_shoals|windlight_meadows|glass_reach]   # parallax layers (minutes)
    python3 tools/art/draw_tiles.py [rope_shoals|glass_reach]   # ground tiles per area theme
    python3 tools/art/draw_town.py [names...]   # buildings, lamps, the sky ferry, the portal
    python3 tools/art/draw_props.py rope    # the climbable rope strip and its knot
    godot --headless --path . --import && python3 tools/art/enable_mipmaps.py && godot --headless --path . --import

- `paint.py`: shapes become masks that are filled with colours or gradients; everything is drawn
  at 3x and shrunk for smooth edges. `shade_edge` adds cel shading, `outline` a dark contour,
  `glow` a soft light. Curves: `bezier`, `smooth_closed`, `tapered` strokes.
- Characters are posed from a few numbers per frame (limb angles, bob, cloak flare) in
  `draw_characters.py`; `write_sheet` lays frames out and writes `<name>.json` (frame size,
  animations with frames, fps, loop).
- Scale: sprites and tiles are drawn at 4x world size and shown at scale 0.25 in Godot;
  backdrops at 2x, shown at 0.5.
- Ground: rooms are painted with four base tiles on a 16-unit collision layer
  (`rope_shoals_tileset.tres`, using the small `rope_shoals_layout.png`); `Room._decorate` builds
  the 64 px art layer. The atlas layout is described at the top of `draw_tiles.py`.
- Don't edit the generated PNGs by hand: change the script and run it again.
