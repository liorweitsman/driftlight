# Driftlight (working title)

A single-player 2D action-platformer with light RPG systems, made in Godot 4.8 with GDScript.
See `docs/design.md` for the design and `docs/milestones.md` for progress.

## Requirements
- Godot 4.8, **Standard** build (not .NET), available on your PATH as `godot`.

## Commands (from this folder)
| What | Command |
| --- | --- |
| Import the project (first time) | `godot --headless --path . --import` |
| Run the tests | `godot --headless --path . -s res://addons/gut/gut_cmdln.gd` |
| Play the game | `godot --path .` |
| Open the editor | `godot --path . --editor` |

## Controls
| Action | Keyboard | Gamepad |
| --- | --- | --- |
| Move | A/D or ←/→ (W/S or ↑/↓ for up/down) | Left stick or D-pad |
| Jump | Space or Z | A (bottom face button) |
| Attack | J or X | X (left face button) |
| Dash | K, C or Shift | Right shoulder (RB) or right trigger (RT) |
| Interact | E | Y (top face button) |
| Pause | Esc or P | Start |

In Milestone 0, only moving left and right and jumping do anything.
