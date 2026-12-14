# Milestones

Each milestone ends with something playable, passing tests, and a push to `main`.
(The design doc's roadmap diagram didn't survive the Markdown export. This roadmap replaces it
and follows the scope addendum at the end of `docs/design.md`.)

## Milestone 0: project setup ✅ (2026-12-14)
- Godot 4.8 project with the folder layout from `docs/design.md`.
- 480×270 internal resolution, integer scaling, nearest filtering, pixel-snapped 2D.
- Input actions (keyboard and gamepad): move_left, move_right, move_up, move_down, jump,
  attack, dash, interact, pause.
- `CLAUDE.md` with project conventions.
- GUT 9.7.1 installed, with one passing test (`tests/unit/test_player.gd`).
- Test room (`scenes/levels/test_room.tscn`): floor, two one-way platforms, side walls,
  and a placeholder player that runs and jumps, with a following camera.

## Extra: browser build ✅ (2026-12-14)
- Web export preset and a GitHub Actions workflow that tests, builds and publishes to
  GitHub Pages on every push to `main` (publishing waits on Lior turning Pages on).

## Milestone 1: vertical slice, Rope Shoals ✅ (2026-12-14)
- [x] Movement feel: variable jump height, faster fall, coyote time, jump buffer
- [x] Combat: forward, up and down strikes, hitbox and hurtbox, knockback, invincibility, pogo, damage numbers
- [x] One enemy, the Hush crawler: turns at edges, hurts on touch, dies after 3 hits, drops embers
- [x] HP and a death screen, small lighthouse to save and respawn, embers that drop and are recovered once
- [x] Rope Shoals: 7 connected rooms, with one passage that only opens after the glide
- [x] Glide ability: found in the Kite Shrine, needed to cross the Severed Span to the last room
- [x] GUT tests for damage, health, embers, saving, abilities and room links (30 tests)

Map: Landing Isle ↔ Frayed Bridge ↔ Rope Ladder ↔ Wind Hollow ↔ Kite Shrine (glide).
Rope Ladder (bottom right) ↔ Severed Span (glide across) ↔ Silent Anchor (goal).

Known limits: enemies respawn whenever you re-enter a room; no title menu yet
(the game continues from your last lighthouse; see README to start fresh).

## Extra: original soundtrack and art pass ✅ (2026-12-14)
- [x] A theme for each area (Windlight, Rope Shoals, Glass Wood, Under the Clouds, Silent Tower,
      Anchor Warden), plus 12 sound effects, all made with our own synthesizer (`tools/audio/`)
- [x] Music crossfades between areas and keeps playing between rooms of one area
- [x] Art direction changed to smooth, hand-drawn-style 2D at full screen resolution (Lior's
      feedback: "more serious, less pixelated, closer to MapleStory"); gameplay unchanged
- [x] Animated chibi Pell (20 frames: idle, run, jump, fall, glide, 3 attacks, hurt), the Hush,
      the slash and embers (`tools/art/`)
- [x] Rope Shoals ground: grass-topped stone with rounded edges and depth shading, picked
      automatically per cell; rope-lashed planks; cloud-sea surface and spikes
- [x] Painted six-layer parallax backdrop for Rope Shoals (dusk sky, islands, cloud sea, fog)
- [x] Props: wind lighthouse (unlit/lit with a breathing glow), kite shrine and relic, Anchor Lighthouse
- [x] RPG-style HUD: status bar with level, name and class, HP/MP/EXP gauges with numbers, embers,
      quick slots, location panel; bold combat text; name tag under Pell
- [x] Denser scenery: bushes, flowers, ferns, rocks, kite posts and vines scattered along
      platforms; a foliage layer of trees and bushes in the backdrop
- [ ] Still plain: menus (pause, death screen); no particles yet (wind streaks, dust on landing).
      These come with Milestone 6's polish.

## Milestone 2: RPG core
Started early: levels, EXP and mana in `GameState`, EXP from enemies, the HUD gauges.
Still to do: XP and levels balance, the four stats and a stats screen, MP and potions, a save/load system.

## Milestone 3: loot and gear
Drop tables, rarities with random bonuses, five gear slots, an inventory screen. Items are data (`data/*.tres`).

## Milestone 4: Windlight town and quests
Hub town with NPCs and dialogue, shop, quest board (slay, gather, deliver), story quests, world map.

## Milestone 5: classes, skills and the first boss
Class choice at level 10 (Blade, Ink, Wind), skill bar and skill points, the Anchor Warden boss.

## Milestone 6: the wider world and polish
Glass Wood (dash) and Under the Clouds (grapple), new enemies, menus and settings, audio, art pass.
