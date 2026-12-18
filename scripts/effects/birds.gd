class_name Birds
extends Node2D
## Flocks of birds that fly across the sky now and then, behind the town (the Waystone Crossroads). Each
## flock is a loose V of small flapping wings drawn in code; it starts just off one side of the view and
## crosses it in the upper part of the screen.

## Colour of the birds (dark against a sunset).
@export var bird_color: Color = Color(0.16, 0.1, 0.2, 0.85)
@export_group("Flocks")
## Seconds between flocks (shortest and longest).
@export var gap_min: float = 5.0
@export var gap_max: float = 12.0
## Birds in a flock (fewest and most).
@export var flock_min: int = 3
@export var flock_max: int = 7
## How fast a flock flies (world px per second).
@export var speed_min: float = 38.0
@export var speed_max: float = 62.0
## How high in the view flocks fly: 0 is the top edge, 1 the bottom.
@export var height_min: float = 0.08
@export var height_max: float = 0.42
@export_group("Wings")
## Wingspan of one bird (world px).
@export var wingspan: float = 7.0
## Wing beats per second.
@export var flap_rate: float = 3.2
@export_group("")

var _flocks: Array[Dictionary] = []
var _next_in: float = 1.5
var _time: float = 0.0


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF


func _process(delta: float) -> void:
	_time += delta
	var view: Rect2 = _view_rect()
	_next_in -= delta
	if _next_in <= 0.0:
		_next_in = randf_range(gap_min, gap_max)
		_flocks.append(new_flock(view, randf() < 0.5))
	for flock: Dictionary in _flocks:
		flock["position"] += flock["velocity"] * delta
	_flocks = _flocks.filter(func(f: Dictionary) -> bool:
		return f["position"].x > view.position.x - 200.0 and f["position"].x < view.end.x + 200.0)
	queue_redraw()


## A flock entering the view from the left (or the right with `from_right`).
func new_flock(view: Rect2, from_right: bool) -> Dictionary:
	var count: int = randi_range(flock_min, flock_max)
	var offsets: Array[Vector2] = []
	for k: int in count:
		var side: float = -1.0 if k % 2 == 1 else 1.0
		var rank: float = ceilf(k / 2.0)
		offsets.append(Vector2(-rank * 9.0, rank * 5.0 * side) + Vector2(randf_range(-2, 2), randf_range(-2, 2)))
	var direction: float = -1.0 if from_right else 1.0
	var start_x: float = view.end.x + 60.0 if from_right else view.position.x - 60.0
	var y: float = view.position.y + view.size.y * randf_range(height_min, height_max)
	return {"position": Vector2(start_x, y), "velocity": Vector2(direction * randf_range(speed_min, speed_max),
		randf_range(-4.0, 4.0)), "offsets": offsets, "direction": direction, "phase": randf() * TAU}


## How many flocks are in the sky.
func flock_count() -> int:
	return _flocks.size()


func _view_rect() -> Rect2:
	var camera: Camera2D = get_viewport().get_camera_2d()
	var size: Vector2 = get_viewport_rect().size
	if camera == null:
		return Rect2(Vector2.ZERO, size)
	var shown: Vector2 = size / camera.zoom
	return Rect2(camera.get_screen_center_position() - shown / 2.0, shown)


func _draw() -> void:
	for flock: Dictionary in _flocks:
		var offsets: Array[Vector2] = flock["offsets"]
		for k: int in offsets.size():
			var at: Vector2 = to_local(flock["position"]) + offsets[k] * Vector2(flock["direction"], 1.0)
			var beat: float = sin(_time * flap_rate * TAU + flock["phase"] + k * 0.9)
			var tip: float = beat * wingspan * 0.45
			var half: float = wingspan / 2.0
			draw_polyline(PackedVector2Array([at + Vector2(-half, -tip), at + Vector2(-half * 0.4, -tip * 0.2 - 1.0), at,
				at + Vector2(half * 0.4, -tip * 0.2 - 1.0), at + Vector2(half, -tip)]), bird_color, 1.2, true)
