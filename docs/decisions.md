# Decisions

Format: date · decision · why.

- **2026-12-14 · Godot 4.8 Standard + GDScript.** Recommended in the design doc: all files are text,
  it's strong at 2D, and it runs headless so tests run in the terminal.
- **2026-12-14 · Compatibility renderer.** A 2D pixel-art game needs none of Forward+'s features;
  Compatibility runs on more (and older) hardware.
- **2026-12-14 · Window 1440×810 (×3), 480×270 internal.** Fits on most laptop screens; full
  screen at 1080p gives an exact ×4.
- **2026-12-14 · Platforms are one-way.** You can jump up through them from below and land on
  top, the usual feel in this genre. Floors and walls stay solid.
- **2026-12-14 · GUT 9.7.1.** Newest GUT release. It's built for Godot 4.7, and its tests
  pass on 4.8. Switch to a 4.8 release of GUT when one comes out.
- **2026-12-14 · Starting movement values** (player.gd): run 120 px/s, jump speed 320 px/s,
  gravity 800 px/s², so a jump is about 64 px high. These are placeholders, to be tuned in
  Milestone 1.
- **2026-12-14 · Browser build on GitHub Pages.** So progress can be played from any computer
  without installing Godot. GitHub Actions builds it on every push to `main`, after the tests pass.
- **2026-12-14 · Single-threaded web export.** Multi-threaded web builds need special server
  headers that GitHub Pages can't send; single-threaded works everywhere and is plenty for this game.
- **2026-12-14 · Full scope confirmed.** Lior wants a dark, hand-crafted metroidvania feel plus a deep
  MMO-style RPG layer, all original (see the addendum at the end of `docs/design.md`). Lior approved
  building milestone after milestone without stopping between features.
- **2026-12-14 · Components are nodes, not scenes.** Health, Hitbox and Hurtbox are nodes with a
  `class_name` script, added directly inside the scenes that use them. Fewer files, and they're
  still easy to find in the editor's "Add Node" dialog.

## Open decision for Lior: art at commercial quality
Everything so far is placeholder art that Claude draws in code or generates itself: shapes, flat colors,
simple self-made tiles. That's enough to build and tune the game, but it isn't Steam-quality art.
Realistically, the options are:
1. **Hire a pixel artist** (freelance) once the slice feels good. This gives the best results.
   A full game is roughly 300 to 600+ sprites and animations, tilesets for 5 regions, UI and portraits.
   Expect weeks to months of paid work. Budget is Lior's call.
2. **Buy commercial asset packs** (itch.io, the Unity Asset Store with licenses that allow Godot use).
   This is cheap and fast, but the game looks less unique, and packs rarely match each other.
   Read each license.
3. **Learn pixel art** (Aseprite) and draw it yourself, region by region. This is free but slow,
   and the quality grows over time.
4. **AI-generated art.** Results vary, consistency across animations is hard, and storefront and
   legal rules for AI art keep changing. Steam requires disclosing it.

A common path is (3) or (2) for an early public demo, then (1) for the final look.
Claude won't download or add third-party art without Lior's explicit OK.
