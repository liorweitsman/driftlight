# Driftlight (working title)

A single-player 2D action-platformer with light RPG systems, made in Godot 4.8 with GDScript.
See `docs/design.md` for the design and `docs/milestones.md` for progress.

## Play in the browser
Every push to `main` builds a browser version and publishes it at
**https://liorweitsman.github.io/driftlight/** (GitHub Actions → *Web build*; see
`.github/workflows/web.yml`). Click the game once so it gets keyboard focus.

## Requirements
- Godot 4.8, **Standard** build (not .NET), available on your PATH as `godot`.

## Art and music
Everything you see and hear is original and made by scripts in this repo: pixel art in
`tools/art/` and music and sound effects in `tools/audio/` (Python 3 + numpy; audio also needs
ffmpeg). Each folder has a README with the commands.

## Commands (from this folder)
| What | Command |
| --- | --- |
| Import the project (first time) | `godot --headless --path . --import` |
| Run the tests | `godot --headless --path . -s res://addons/gut/gut_cmdln.gd` |
| Play the game | `godot --path .` |
| Open the editor | `godot --path . --editor` |
| Build the web version locally | `godot --headless --path . --export-release "Web" build/web/index.html` (needs the 4.8 export templates: Editor → Manage Export Templates) |

## Controls
| Action | Keyboard | Gamepad |
| --- | --- | --- |
| Move | A/D or ←/→ (W/S or ↑/↓ for up/down) | Left stick or D-pad |
| Jump | Space or Z | A (bottom face button) |
| Attack | J or X | X (left face button) |
| Dash | K, C or Shift | Right shoulder (RB) or right trigger (RT) |
| Interact | E | Y (top face button) |
| Pause | Esc or P | Start |

Hold Up or Down while striking to aim the strike (down only in the air; hitting an enemy
with a down strike bounces you up). Hold Jump while falling to glide once you've found it.
Stand at a lighthouse and press Up or E to rest: it heals you and saves your progress.

## Starting fresh
The game continues from the last lighthouse you rested at. To start over, delete the save:
- Desktop: the Godot editor's **Project → Open User Data Folder**, then delete `save.json`.
- Browser: clear the site data for the game's page.
- While testing in the editor: select the **World** node in `scenes/levels/world.tscn` and
  untick **Load Save On Start**.

`scenes/levels/test_room.tscn` is a sandbox with one enemy for trying out movement and combat
(open it and press F6 to run just that scene).
