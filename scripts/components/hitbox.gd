class_name Hitbox
extends Area2D
## An area that deals damage to any Hurtbox it overlaps while `active` is true.
## Put it on the "player_attacks" or "enemy_attacks" physics layer.

## Emitted when a Hurtbox accepts a hit from this hitbox (used for pogo and recoil).
signal landed_hit(hurtbox: Area2D)

## Damage dealt per hit (hit points).
@export var damage: int = 10
## Horizontal push given to whoever is hit (px/s).
@export var knockback_force: float = 160.0
## Upward push given to whoever is hit (px/s).
@export var knockback_lift: float = 120.0
## Only active hitboxes deal damage (an attack switches this on briefly).
@export var active: bool = true
## Hazards (spikes, the cloud sea) also send the player back to safe ground.
@export var is_hazard: bool = false

## Set by an attack that rolled a critical hit (shown as a bigger, orange number).
var critical: bool = false


func register_hit(hurtbox: Area2D) -> void:
	landed_hit.emit(hurtbox)
