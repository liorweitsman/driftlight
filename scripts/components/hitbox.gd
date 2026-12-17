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
## Hazards (spikes): they hurt once, then throw the player up and out of them (Player Hazards exports).
@export var is_hazard: bool = false

## Skills: hit each target at most once per activation (call clear_targets() to hit again),
## and ignore the target's invincibility, so one skill can hit many enemies, many times.
@export var once_per_target: bool = false

## A throwing star's element (&"fire", &"frost", &"storm" or &""): enemies react to it (see Enemy).
var element: StringName = &""

## Set by an attack that rolled a critical hit (shown as a bigger, orange number).
var critical: bool = false

var _hit_targets: Array[Area2D] = []


func register_hit(hurtbox: Area2D) -> void:
	if once_per_target:
		_hit_targets.append(hurtbox)
	landed_hit.emit(hurtbox)


func has_hit(hurtbox: Area2D) -> bool:
	return hurtbox in _hit_targets


## Lets a once_per_target hitbox hit everything again (the next pulse of a multi-hit skill).
func clear_targets() -> void:
	_hit_targets.clear()
