# Driftlight art tools

All of Driftlight's art is original pixel art drawn by these Python scripts (numpy only, no
third-party images). Run from the project folder, then let Godot re-import
(`godot --headless --path . --import`):

    python3 tools/art/draw_characters.py   # Pell, the Hush, slash, embers
    python3 tools/art/draw_props.py        # lighthouse, shrine, relic, Anchor Lighthouse, glow
    python3 tools/art/make_spriteframes.py # sheets + JSON -> Godot SpriteFrames (.tres)
    python3 tools/art/draw_tiles.py        # Rope Shoals tiles + TileSet
    python3 tools/art/draw_backdrops.py    # Rope Shoals parallax layers

- `pixel.py`: a tiny canvas (rect, line, polygon, ellipse, outline), a palette (`PAL`), dithering
  and a PNG writer.
- A character or prop is a function that draws one frame; `write()` lays frames out in a sheet and
  writes `<name>.json` with the frame size and animations (frames, fps, loop).
- Tiles: rooms are painted with four base tiles; `Room._decorate` picks edge, corner and variant
  tiles at load. The atlas layout is described at the top of `draw_tiles.py`.
- Don't edit the generated PNGs by hand: change the script and run it again.
