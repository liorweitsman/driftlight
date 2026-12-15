class_name Hush
extends Enemy
## The Hush crawler: a bundle of cloth and dust filled by the Silence.
## Crawls back and forth, turns at walls and ledges, hurts on touch, drops embers.

## Crawling speed (px/s).
@export var walk_speed: float = 28.0
## Downward acceleration (px/s²).
@export var gravity: float = 900.0
## Cap on falling speed (px/s).
@export var max_fall_speed: float = 400.0
## Direction it starts crawling: -1 left, 1 right.
@export_range(-1, 1, 2) var start_direction: int = -1

var direction: float = -1.0

@onready var _edge_ray: RayCast2D = $EdgeRay


func _ready() -> void:
	super._ready()
	direction = float(start_direction)
	_face(direction)


func _physics_process(delta: float) -> void:
	_tick_hurt(delta)
	if is_stunned():
		velocity.x = move_toward(velocity.x, 0.0, 600.0 * delta)
	else:
		velocity.x = direction * walk_speed
	velocity.y = minf(velocity.y + gravity * delta, max_fall_speed)
	move_and_slide()
	if not is_stunned() and is_on_floor():
		var hit_wall: bool = is_on_wall() and signf(get_wall_normal().x) == -direction
		if should_turn(hit_wall, _edge_ray.is_colliding()):
			direction = -direction
			_face(direction)


## Turn around at a wall, or when there's no floor ahead.
func should_turn(hit_wall: bool, floor_ahead: bool) -> bool:
	return hit_wall or not floor_ahead


func _face(dir: float) -> void:
	_visual.scale.x = dir
	_edge_ray.position.x = 8.0 * dir
