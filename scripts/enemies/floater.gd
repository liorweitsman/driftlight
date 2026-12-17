class_name Floater
extends Enemy
## A creature that flies instead of walking. Its `flight` says how:
## - DRIFT: back and forth around where it was placed, bobbing (the Gustling, the Sporepuff).
## - FLUTTER: darting zig-zags, its height jittering like a moth's (the Prism Moth).
## - PULSE: pushes itself along in pulses, squeezing its bell, then coasts and sinks (Jellybloom).
## - SWOOP: glides on patrol, then dives at you when you pass below and climbs back (Duneray).
## - ORBIT: circles its home slowly, spinning as it goes (the Frostwisp).
## Turns at walls or at the end of its patrol. Hurts on touch.

enum Flight { DRIFT, FLUTTER, PULSE, SWOOP, ORBIT }

@export var flight: Flight = Flight.DRIFT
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

@export_group("Flutter")
## Height of the jitter (px).
@export var flutter_height: float = 10.0
## Seconds between new jitter targets.
@export var flutter_interval: float = 0.35

@export_group("Pulse")
## Seconds between pulses.
@export var pulse_interval: float = 1.1
## Speed of a pulse, up and along (px/s).
@export var pulse_power: float = 70.0
## How quickly it slows between pulses (px/s²).
@export var pulse_drag: float = 90.0

@export_group("Swoop")
## It dives when you're within this far sideways (px).
@export var swoop_reach: float = 70.0
## It only dives at you when you're at least this far below it (px).
@export var swoop_min_drop: float = 20.0
## Diving speed (px/s).
@export var swoop_speed: float = 170.0
## Seconds between dives.
@export var swoop_cooldown: float = 2.5

@export_group("Orbit")
## Radius of its circle (px).
@export var orbit_radius: float = 34.0
## Circles per second.
@export var orbit_speed: float = 0.18
## Spin of the sprite (turns per second).
@export var spin_speed: float = 0.35

@export_group("Dart")
## Fliers (except swoopers) dart at you when you're this close (px). 0 = never.
@export var dart_range: float = 48.0
## Seconds of the angry, puffed-up wind-up before a dart.
@export var dart_windup: float = 0.45
## Speed of the dart (px/s).
@export var dart_speed: float = 120.0
## Seconds the dart lasts.
@export var dart_time: float = 0.35
## Seconds before it can dart again.
@export var dart_cooldown: float = 2.5

var direction: float = -1.0
var _dart: int = 0  # 0 none, 1 winding up, 2 darting
var _dart_timer: float = 0.0
var _dart_wait: float = 1.0
var _home: Vector2 = Vector2.ZERO
var _time: float = 0.0
var _timer: float = 0.0
var _jitter: float = 0.0
var _diving: bool = false
var _squeeze: float = 0.0

@onready var _sprite: Node2D = $Visual.get_node_or_null("Sprite") as Node2D


func _ready() -> void:
	super._ready()
	_home = position
	direction = float(start_direction)
	_time = _rng.randf() * 10.0
	_timer = _rng.randf_range(0.2, 1.0)
	_visual.scale.x = direction


func _physics_process(delta: float) -> void:
	_tick_hurt(delta)
	_time += delta
	_timer = maxf(_timer - delta, 0.0)
	_dart_wait = maxf(_dart_wait - delta, 0.0)
	if is_stunned():
		velocity = velocity.move_toward(Vector2.ZERO, knockback_drag * delta)
		_diving = false
		if _dart != 0:
			_end_dart()
	elif _dart != 0 or _should_dart():
		_do_dart(delta)
	else:
		match flight:
			Flight.FLUTTER:
				_flutter()
			Flight.PULSE:
				_pulse(delta)
			Flight.SWOOP:
				_swoop()
			Flight.ORBIT:
				var target: Vector2 = orbit_point(_home, orbit_radius, _time * TAU * orbit_speed * direction)
				velocity = (target - position) * 3.0
			_:
				_drift()
	move_and_slide()
	keep_inside_room()
	if not is_stunned() and is_on_wall() and signf(get_wall_normal().x) == -direction:
		direction = -direction
		_diving = false
	_animate(delta)


## Which way to drift: turn back once past the patrol distance from home.
static func patrol_direction(x: float, home_x: float, current: float, distance: float) -> float:
	if x > home_x + distance:
		return -1.0
	if x < home_x - distance:
		return 1.0
	return current


## A point on a circle of `radius` around `home`, at `angle` (radians).
static func orbit_point(home: Vector2, radius: float, angle: float) -> Vector2:
	return home + Vector2(cos(angle), sin(angle) * 0.6) * radius


## Whether a swooper should dive at something `offset` away (target minus self).
static func should_swoop(offset: Vector2, reach: float, min_drop: float) -> bool:
	return absf(offset.x) <= reach and offset.y >= min_drop


func _player_offset() -> Vector2:
	var player: Node2D = get_tree().get_first_node_in_group("player") as Node2D
	if player == null:
		return Vector2(INF, INF)
	return player.global_position - global_position


func _should_dart() -> bool:
	if dart_range <= 0.0 or _dart_wait > 0.0 or flight == Flight.SWOOP:
		return false
	return _player_offset().length() <= dart_range


## The dart: stops and puffs up with an angry face, then shoots at where you are, then carries on.
func _do_dart(delta: float) -> void:
	_dart_timer -= delta
	match _dart:
		0:
			_dart = 1
			_dart_timer = dart_windup
			_play_body(&"attack")
		1:
			velocity = velocity.move_toward(Vector2.ZERO, knockback_drag * delta)
			if _dart_timer <= 0.0:
				var offset: Vector2 = _player_offset()
				if offset.x != INF:
					direction = signf(offset.x) if absf(offset.x) > 1.0 else direction
					velocity = offset.normalized() * dart_speed
				_dart = 2
				_dart_timer = dart_time
				_play_body(&"strike")
		2:
			if _dart_timer <= 0.0:
				_end_dart()


func _end_dart() -> void:
	_dart = 0
	_dart_wait = dart_cooldown
	_play_body(&"float")


func _drift() -> void:
	direction = patrol_direction(position.x, _home.x, direction, patrol_distance)
	var target_y: float = _home.y + sin(_time * TAU * bob_speed) * bob_height
	velocity = Vector2(direction * float_speed, (target_y - position.y) * 4.0)


func _flutter() -> void:
	direction = patrol_direction(position.x, _home.x, direction, patrol_distance)
	if _timer <= 0.0:
		_timer = flutter_interval * _rng.randf_range(0.6, 1.4)
		_jitter = _rng.randf_range(-flutter_height, flutter_height)
	var target_y: float = _home.y + _jitter + sin(_time * TAU * bob_speed) * bob_height
	var dart: float = 1.0 + 0.6 * sin(_time * 9.0)
	velocity = Vector2(direction * float_speed * dart, (target_y - position.y) * 7.0)


func _pulse(delta: float) -> void:
	direction = patrol_direction(position.x, _home.x, direction, patrol_distance)
	if _timer <= 0.0:
		_timer = pulse_interval
		var climb: float = clampf((position.y - _home.y) / maxf(bob_height, 1.0), -1.0, 1.5)
		velocity = Vector2(direction * pulse_power, -pulse_power * (0.4 + 0.4 * climb))
		_squeeze = 1.0
	else:
		velocity = velocity.move_toward(Vector2(0.0, 14.0), pulse_drag * delta)  # coast, then sink


func _swoop() -> void:
	var player: Node2D = get_tree().get_first_node_in_group("player") as Node2D
	if _diving:
		if player == null or _timer <= 0.0 or position.y > _home.y + 90.0:
			_diving = false
			_timer = swoop_cooldown
		else:
			velocity = (player.global_position - global_position).normalized() * swoop_speed
			direction = signf(velocity.x) if absf(velocity.x) > 1.0 else direction
		return
	if player != null and _timer <= 0.0 and should_swoop(player.global_position - global_position, swoop_reach, swoop_min_drop):
		_diving = true
		_timer = 0.9
		return
	if position.y > _home.y + 2.0:  # climb back up to its glide height
		direction = patrol_direction(position.x, _home.x, direction, patrol_distance)
		velocity = Vector2(direction * float_speed, (_home.y - position.y) * 2.0)
		return
	_drift()


func _animate(delta: float) -> void:
	_squeeze = move_toward(_squeeze, 0.0, delta * 2.5)
	var sx: float = 1.0
	var sy: float = 1.0
	var angle: float = 0.0
	match flight:
		Flight.PULSE:
			sx = 1.0 - 0.22 * _squeeze  # squeezes thin as it pushes
			sy = 1.0 + 0.18 * _squeeze
		Flight.SWOOP:
			angle = clampf(velocity.y / 300.0, -0.5, 0.6) * direction  # tilts into the dive
		Flight.FLUTTER:
			angle = sin(_time * 14.0) * 0.08
		Flight.ORBIT:
			if _sprite != null:
				_sprite.rotation += TAU * spin_speed * delta
	if _dart == 1:  # puffs up and shivers
		var grow: float = 1.0 - clampf(_dart_timer / maxf(dart_windup, 0.01), 0.0, 1.0)
		sx *= 1.0 + 0.15 * grow
		sy *= 1.0 + 0.15 * grow
		angle = sin(_time * 60.0) * 0.05
	elif _dart == 2:
		angle = clampf(velocity.y / 300.0, -0.4, 0.4) * direction
	var hit: Vector2 = hit_scale() * life_scale()
	_visual.scale = Vector2(direction * sx * hit.x, sy * hit.y)  # the art faces right
	_visual.rotation = angle + hit_angle()
