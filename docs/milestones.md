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

## Milestone 1: vertical slice, Rope Shoals
- [ ] Movement feel: variable jump height, faster fall, coyote time, jump buffer
- [ ] Combat: forward, up and down strikes, hitbox and hurtbox, knockback, invincibility, pogo, damage numbers
- [ ] One enemy, the Hush crawler: turns at edges, hurts on touch, dies after 3 hits, drops embers
- [ ] HP and a death screen, small lighthouse to save and respawn, embers that drop and are recovered once
- [ ] Rope Shoals: 6 to 8 connected rooms, with one passage that only opens after the glide
- [ ] Glide ability: found in a shrine, needed to reach the last room
- [ ] GUT tests for damage, health, embers and ability state

## Milestone 2: RPG core
XP and levels, the four stats and a stats screen, MP and potions, a save/load system.

## Milestone 3: loot and gear
Drop tables, rarities with random bonuses, five gear slots, an inventory screen. Items are data (`data/*.tres`).

## Milestone 4: Windlight town and quests
Hub town with NPCs and dialogue, shop, quest board (slay, gather, deliver), story quests, world map.

## Milestone 5: classes, skills and the first boss
Class choice at level 10 (Blade, Ink, Wind), skill bar and skill points, the Anchor Warden boss.

## Milestone 6: the wider world and polish
Glass Wood (dash) and Under the Clouds (grapple), new enemies, menus and settings, audio, art pass.
