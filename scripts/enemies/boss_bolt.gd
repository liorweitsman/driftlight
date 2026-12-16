class_name BossBolt
extends Node2D
## Something a boss throws (a rivet, a gust, a bubble, a frost shard): it flies along `velocity`,
## maybe curving down, hurts whoever it hits and breaks on walls and the ground.

## Speed and direction, set by the boss when it throws (px/s).
@export var velocity: Vector2 = Vector2(150, 0)
## Downward pull, so it flies in an arc (px/s²; 0 flies straight).
@export var gravity: float = 0.0
## Turns of the picture per second, for things that spin (turns/s).
@export var spin: float = 0.0
## Seconds before it disappears even if it never hits anything.
@export var lifetime: float = 4.0
## Seconds before it can break on the ground (so it can leave the boss's feet).
@export var grace_time: float = 0.15

var _age: float = 0.0

@onready var _visual: Node2D = $Visual


func _physics_process(delta: float) -> void:
	_age += delta
	velocity.y += gravity * delta
	position += velocity * delta
	if spin != 0.0:
		_visual.rotation += spin * TAU * delta
	else:
		_visual.rotation = velocity.angle()
	if _age > lifetime or (_age > grace_time and _in_wall()):
		queue_free()


func _in_wall() -> bool:
	var query := PhysicsPointQueryParameters2D.new()
	query.position = global_position
	query.collision_mask = 1
	return not get_world_2d().direct_space_state.intersect_point(query, 1).is_empty()
