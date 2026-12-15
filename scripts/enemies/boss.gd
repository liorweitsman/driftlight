class_name Boss
extends Enemy
## A boss: a big creature that sleeps until you come close, then shows its health bar and takes
## turns between walking at you and attacks. Below half health it gets angry: faster, attacks more
## often and adds a charge. Unlike field creatures it doesn't come back on a timer: leave and
## re-enter its room to fight it again. Needs Health, Hurtbox,
## Visual/Sprite (animations "walk", "windup", "leap") and a ContactHitbox.

signal woke_up

enum Attack { SLAM, SHARD_RAIN, CHARGE }
enum State { SLEEP, WALK, WINDUP, LEAP, CHARGE, RECOVER }

## Name shown above its health bar.
@export var display_name: String = "Boss"
## Bosses' kind ids are remembered in GameState when defeated (for quests and the story).
@export_group("Waking")
## How close the player must come to wake it (px).
@export var wake_distance: float = 210.0
@export_group("Moving")
## Walking speed (px/s).
@export var walk_speed: float = 30.0
## Walking speed once angry (px/s).
@export var angry_walk_speed: float = 46.0
## Downward acceleration (px/s²).
@export var gravity: float = 900.0
## Health left (fraction of the maximum, 0..1) at which it gets angry.
@export var angry_below: float = 0.5
@export_group("Attacks")
## Seconds between attacks.
@export var attack_interval: float = 2.6
## Seconds between attacks once angry.
@export var angry_attack_interval: float = 1.6
## Seconds it shakes and glows before an attack, so you can see it coming.
@export var windup_time: float = 0.7
## Seconds it rests after an attack (a good moment to hit it).
@export var recover_time: float = 0.9
## Upward speed of the slam's leap (px/s).
@export var leap_speed: float = 280.0
## Sideways speed of the leap, towards the player (px/s).
@export var leap_drift: float = 110.0
## Shockwave sent along the ground both ways when it lands.
@export var shockwave_scene: PackedScene
## Crystal shards dropped from the sky during a shard rain.
@export var shard_scene: PackedScene
## Shards in one rain.
@export var shards_per_rain: int = 5
## Shards in one rain once angry.
@export var angry_shards_per_rain: int = 8
## How far from the player shards can fall (px, each side).
@export var shard_spread: float = 150.0
## Height above the player the shards start (px).
@export var shard_height: float = 140.0
## Charging speed (px/s), angry only.
@export var charge_speed: float = 230.0
## Seconds a charge lasts.
@export var charge_time: float = 1.1
## How hard the screen shakes when it lands (px) and for how long (s).
@export var shake_strength: float = 4.0
@export var shake_time: float = 0.35
@export_group("")

var state: State = State.SLEEP
var _state_left: float = 0.0
var _attack_left: float = 0.0
var _next_attack: Attack = Attack.SLAM
var _facing: float = -1.0
var _was_in_air: bool = false

@onready var _sprite: AnimatedSprite2D = $Visual/Sprite


func _ready() -> void:
	super._ready()
	_attack_left = attack_interval


func is_angry() -> bool:
	return health.current <= int(health.max_health * angry_below)


## Which attack comes next for a random `roll` (0..1). The charge only once angry.
static func pick_attack(roll: float, angry: bool) -> Attack:
	if angry:
		return Attack.SLAM if roll < 0.35 else (Attack.SHARD_RAIN if roll < 0.7 else Attack.CHARGE)
	return Attack.SLAM if roll < 0.5 else Attack.SHARD_RAIN


func _physics_process(delta: float) -> void:
	_tick_hurt(delta)
	var player: Node2D = get_tree().get_first_node_in_group("player") as Node2D
	velocity.y = minf(velocity.y + gravity * delta, 600.0)
	match state:
		State.SLEEP:
			velocity.x = 0.0
			if player != null and player.global_position.distance_to(global_position) < wake_distance:
				_wake()
		State.WALK:
			_face_towards(player)
			velocity.x = _facing * (angry_walk_speed if is_angry() else walk_speed)
			_attack_left -= delta
			if _attack_left <= 0.0:
				_next_attack = pick_attack(_rng.randf(), is_angry())
				_enter(State.WINDUP, windup_time)
		State.WINDUP:
			velocity.x = 0.0
			_visual.position.x = sin(_state_left * 70.0) * 1.5
			if _tick_state(delta):
				_visual.position.x = 0.0
				_start_attack(player)
		State.LEAP:
			if is_on_floor() and _was_in_air:
				_land()
			_was_in_air = not is_on_floor()
		State.CHARGE:
			velocity.x = _facing * charge_speed
			if _tick_state(delta) or is_on_wall():
				_enter(State.RECOVER, recover_time)
		State.RECOVER:
			velocity.x = move_toward(velocity.x, 0.0, 600.0 * delta)
			if _tick_state(delta):
				_attack_left = angry_attack_interval if is_angry() else attack_interval
				_enter(State.WALK, 0.0)
	move_and_slide()
	_update_animation()


func _wake() -> void:
	_enter(State.WALK, 0.0)
	Audio.play_sfx(&"rare_find", -2.0)
	get_tree().call_group("hud", "show_boss", display_name, health)
	woke_up.emit()


func _start_attack(player: Node2D) -> void:
	match _next_attack:
		Attack.SLAM:
			_face_towards(player)
			velocity = Vector2(_facing * leap_drift, -leap_speed)
			_was_in_air = false
			_enter(State.LEAP, 0.0)
		Attack.SHARD_RAIN:
			_rain_shards(player)
			_enter(State.RECOVER, recover_time)
		Attack.CHARGE:
			_face_towards(player)
			_enter(State.CHARGE, charge_time)


func _land() -> void:
	velocity.x = 0.0
	Audio.play_sfx(&"land", 2.0)
	_shake_camera()
	if shockwave_scene != null:
		for side: float in [-1.0, 1.0]:
			var wave: Node2D = shockwave_scene.instantiate() as Node2D
			wave.set("direction", side)
			get_parent().add_child(wave)
			wave.global_position = global_position + Vector2(side * 20.0, 0.0)
	_enter(State.RECOVER, recover_time)


func _rain_shards(player: Node2D) -> void:
	if shard_scene == null or player == null:
		return
	Audio.play_sfx(&"ability", -4.0)
	var count: int = angry_shards_per_rain if is_angry() else shards_per_rain
	for i: int in count:
		var shard: Node2D = shard_scene.instantiate() as Node2D
		get_parent().add_child(shard)
		var offset: float = lerpf(-shard_spread, shard_spread, (i + _rng.randf()) / count)
		shard.global_position = player.global_position + Vector2(offset, -shard_height)
		shard.set("delay", 0.1 * i)


func _shake_camera() -> void:
	var camera: Camera2D = get_viewport().get_camera_2d()
	if camera == null:
		return
	var tween: Tween = camera.create_tween()
	for i: int in 6:
		tween.tween_property(camera, "offset", Vector2(_rng.randf_range(-1, 1), _rng.randf_range(-1, 1)) * shake_strength,
			shake_time / 6.0)
	tween.tween_property(camera, "offset", Vector2.ZERO, 0.05)


func _enter(next: State, seconds: float) -> void:
	state = next
	_state_left = seconds


## Counts down the current state; true when it's over.
func _tick_state(delta: float) -> bool:
	_state_left -= delta
	return _state_left <= 0.0


func _face_towards(player: Node2D) -> void:
	if player != null and absf(player.global_position.x - global_position.x) > 4.0:
		_facing = signf(player.global_position.x - global_position.x)
	_visual.scale.x = _facing  # the art faces right


func _update_animation() -> void:
	var wanted: StringName = &"walk"
	match state:
		State.WINDUP, State.SLEEP: wanted = &"windup" if state == State.WINDUP else &"walk"
		State.LEAP: wanted = &"leap"
	if _sprite.animation != wanted:
		_sprite.play(wanted)
	_sprite.speed_scale = 0.0 if state == State.SLEEP else (1.6 if state == State.CHARGE else 1.0)
	if state == State.WINDUP and _flash_left <= 0.0:
		_visual.modulate = Color(1.4, 1.4, 1.8)


func _on_hurt(hitbox: Hitbox) -> void:
	super._on_hurt(hitbox)
	if state == State.SLEEP:
		_wake()


func _on_died() -> void:
	GameState.record_boss(kind_id)
	get_tree().call_group("hud", "show_message", "%s is defeated!" % display_name, 3.5)
	get_tree().call_group("hud", "hide_boss")
	super._on_died()
