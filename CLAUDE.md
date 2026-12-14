# Driftlight: instructions for Claude Code

Driftlight is a single-player 2D action-platformer with light RPG systems, built in
**Godot 4.8 (Standard, not .NET) with GDScript**. The full design is in `docs/design.md`
(written in Hebrew). Progress is in `docs/milestones.md`, and decisions with their
reasons are in `docs/decisions.md`. Read both at the start of a session.

The owner is new to game development: briefly explain what you do and why, in plain words.

## Workflow
- Lior approved (2026-12-14) working through milestones end to end without stopping for
  approval between features. Still plan each feature before coding it, keep every step playable,
  and stop to ask before anything outside the repo: repo settings or visibility, purchases,
  sign-ups, or third-party assets.
- **Small commits:** commit after each step that works, with a message that says what
  changed and why. Use a separate branch for experiments that may be thrown away.
- Before saying you're done: run the tests and launch the game headless (commands below),
  and fix any errors or warnings.
- At the end of a session, update `docs/milestones.md` and `docs/decisions.md`.
- **Never download assets** (art, sound, fonts) from the internet without asking. Use
  placeholder shapes (ColorRect, Polygon2D) until real art exists.

## GDScript conventions
- **Typed GDScript everywhere:** type every variable, parameter and return value
  (`var speed: float = 120.0`, `func hit(amount: int) -> void:`). Use `:=` only when the type
  is obvious from the right-hand side.
- **Every value that affects game feel is an `@export`** (speeds, gravity, timings, damage,
  knockback, camera smoothing…), grouped with `@export_group` and documented with a `##` comment
  that gives its unit. No magic numbers in the logic.
- **One script per scene**, attached to the scene's root node. The script lives under `scripts/`
  in the folder that mirrors the scene (`scenes/player/player.tscn` → `scripts/player/player.gd`).
  Reusable behaviour (health, hitbox, hurtbox) is a component: a node with a `class_name`
  script in `scripts/components/`, added as a child inside the scene that uses it.
- Give scripts that other code refers to a `class_name`.
- Naming: `snake_case` files, variables and functions; `PascalCase` classes and nodes;
  `UPPER_SNAKE_CASE` constants.
- Put game logic that can be tested in functions that take plain values (see
  `Player.next_horizontal_velocity`) so GUT can test it without simulating input.
- Use the input actions (`move_left`, `move_right`, `move_up`, `move_down`, `jump`, `attack`,
  `dash`, `interact`, `pause`), never raw keys or buttons.

## Project layout
```
scenes/    player/ enemies/ levels/ towns/ ui/   (.tscn)
scripts/   mirrors scenes/, plus components/ and systems/ (save, xp, loot, quests)
data/      .tres resources: items, enemies, classes, quests
assets/    sprites/ tiles/ audio/ fonts/
tests/     GUT tests: files named test_*.gd, extending GutTest
addons/gut GUT 9.7.1 (do not edit)
```

## How the game is put together
- `scenes/levels/world.tscn` is the main scene. It holds the Player, HUD, death screen and
  pause menu, and loads one room at a time (`World._load_room`).
- Each room is a scene under `scenes/levels/<region>/` with the `Room` script on its root, a
  `Tiles` TileMapLayer (the room's size comes from its painted tiles), and `RoomExit` doorways that
  name the room and doorway they lead to. `tests/unit/test_rooms.gd` checks every link.
- `GameState` (autoload, `scripts/systems/game_state.gd`) holds progress: embers, abilities,
  checkpoint, dropped embers; it saves to `user://save.json`.
- Physics layers: 1 world, 2 player, 3 enemies, 4 player_attacks, 5 enemy_attacks, 6 interactables.
- HUD messages from anywhere: `get_tree().call_group("hud", "show_message", text, seconds)`.
- Keep on-screen text plain ASCII until a custom font exists (the web build's font lacks symbols).

## Display
480×270 internal resolution, `viewport` stretch mode with `integer` scaling, nearest texture
filtering, 2D transforms snapped to whole pixels. Renderer: Compatibility.

## Commands (run from the project folder; `godot` is the Godot 4.8 binary on PATH)
- First time, or after adding files outside the editor: `godot --headless --path . --import`
- Run all tests: `godot --headless --path . -s res://addons/gut/gut_cmdln.gd`
  (settings in `.gutconfig.json`; exits with code 0 when all tests pass)
- Launch the game: `godot --path .`
- Smoke-launch headless (checks for script errors): `godot --headless --path . --quit-after 120`
- Open the editor: `godot --path . --editor`
- Web export (needs 4.8 export templates): `godot --headless --path . --export-release "Web" build/web/index.html`

## Browser build
`.github/workflows/web.yml` runs the tests, exports the "Web" preset (`export_presets.cfg`) and
publishes it to GitHub Pages on every push to `main`. If tests fail, nothing is published. Keep
the Web preset single-threaded (`variant/thread_support=false`): GitHub Pages can't send the
headers a multi-threaded build needs.
