class_name Floater
extends Enemy
## A creature that floats instead of walking (the Gustling): drifts back and forth around where it
## was placed, bobbing up and down, and turns at walls or at the end of its patrol. Hurts on touch.

## Drifting speed (px/s).
@export var float_speed: float = 26.0
## How far it drifts to each side of where it was placed (px).
@export var patrol_distance: float = 80.0
## Height of the bob (px).
@export var bob_height: float = 6.0
## Bobs per second.
@export var bob_speed: float = 0.6
## How quickly it slows after being knocked back (px/s²).
@export var knockback_drag: float = 500.0
## Direction it starts drifting: -1 left, 1 right.
@export_range(-1, 1, 2) var start_direction: int = -1

var direction: float = -1.0
var _home: Vector2 = Vector2.ZERO
var _time: float = 0.0


func _ready() -> void:
	super._ready()
	_home = position
	direction = float(start_direction)
	_time = _rng.randf() * 10.0
	_visual.scale.x = direction


func _physics_process(delta: float) -> void:
	_tick_hurt(delta)
	_time += delta
	if is_stunned():
		velocity = velocity.move_toward(Vector2.ZERO, knockback_drag * delta)
	else:
		direction = patrol_direction(position.x, _home.x, direction, patrol_distance)
		var target_y: float = _home.y + sin(_time * TAU * bob_speed) * bob_height
		velocity = Vector2(direction * float_speed, (target_y - position.y) * 4.0)
	move_and_slide()
	if not is_stunned() and is_on_wall() and signf(get_wall_normal().x) == -direction:
		direction = -direction
	_visual.scale.x = direction  # the art faces right


## Which way to drift: turn back once past the patrol distance from home.
static func patrol_direction(x: float, home_x: float, current: float, distance: float) -> float:
	if x > home_x + distance:
		return -1.0
	if x < home_x - distance:
		return 1.0
	return current
