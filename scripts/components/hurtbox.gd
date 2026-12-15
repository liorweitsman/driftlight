class_name Hurtbox
extends Area2D
## An area that receives hits from active Hitboxes, then ignores hits for a short time.
## Its owner connects to `hurt` and decides what a hit does (damage, knockback…).

signal hurt(hitbox: Hitbox)
## Emitted when touching a hazard while invincible: no damage, but the owner can still react
## (the player is sent back to safe ground, so it can't fall through the world).
signal hazard_touched(hitbox: Hitbox)

## Seconds of invincibility after each hit.
@export var invincibility_time: float = 0.25

var _invincible_left: float = 0.0


func _physics_process(delta: float) -> void:
	_invincible_left = maxf(_invincible_left - delta, 0.0)
	if not monitoring:
		return  # switched off (e.g. a creature hiding underground)
	for area: Area2D in get_overlapping_areas():
		var hitbox: Hitbox = area as Hitbox
		if hitbox == null or not hitbox.active:
			continue
		if hitbox.once_per_target:
			if not hitbox.has_hit(self):
				receive_hit(hitbox)
			continue
		if not is_invincible():
			receive_hit(hitbox)
			return
		if hitbox.is_hazard:
			hazard_touched.emit(hitbox)
			return


func receive_hit(hitbox: Hitbox) -> void:
	_invincible_left = invincibility_time
	hitbox.register_hit(self)
	hurt.emit(hitbox)


func make_invincible(seconds: float) -> void:
	_invincible_left = maxf(_invincible_left, seconds)


func is_invincible() -> bool:
	return _invincible_left > 0.0
