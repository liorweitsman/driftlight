class_name Combat
extends RefCounted
## Small combat formulas shared by the player and enemies.


## Velocity that pushes a target at `target_position` away from `source_position`.
static func knockback_velocity(source_position: Vector2, target_position: Vector2, force: float, lift: float) -> Vector2:
	var direction: float = signf(target_position.x - source_position.x)
	if direction == 0.0:
		direction = 1.0
	return Vector2(direction * force, -lift)
