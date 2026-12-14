# Milestones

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
  GitHub Pages on every push to `main`.

## Next: Milestone 1, the vertical slice (see the checklist in `docs/design.md`)
Suggested first item: movement feel, meaning variable jump height, coyote time and
jump buffer, all as `@export` values.
