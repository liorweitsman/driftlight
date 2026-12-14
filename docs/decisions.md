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
