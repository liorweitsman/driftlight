class_name Boss
extends Enemy
## A boss: a big creature that sleeps until you come close, then shows its health bar and takes
## turns between walking at you and attacks. Each boss has its own attack lists (`calm_attacks`, and
## `angry_attacks` for below half health, when it is also faster and attacks more often): a leaping
## slam with shockwaves, a rain from the sky, a charge, a volley of thrown bolts, spikes bursting from
## the ground under you, or calling helpers. Every attack is shown first by a wind-up. Unlike field creatures it doesn't come back on a timer: leave and
## re-enter its room to fight it again. Needs Health, Hurtbox,
## Visual/Sprite (animations "walk", "windup", "leap") and a ContactHitbox.

signal woke_up

enum Attack { SLAM, SHARD_RAIN, CHARGE, VOLLEY, ERUPT, SUMMON }
enum State { SLEEP, WALK, WINDUP, LEAP, CHARGE, RECOVER }

const DEFAULT_CALM: Array[Attack] = [Attack.SLAM, Attack.SHARD_RAIN]
const DEFAULT_ANGRY: Array[Attack] = [Attack.SLAM, Attack.SHARD_RAIN, Attack.CHARGE]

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
## The attacks it picks from (equally often) while calm.
@export var calm_attacks: Array[Attack] = [Attack.SLAM, Attack.SHARD_RAIN]
## The attacks it picks from once angry.
@export var angry_attacks: Array[Attack] = [Attack.SLAM, Attack.SHARD_RAIN, Attack.CHARGE]
## Damage of every hazard it makes (shockwaves, shards, bolts, spikes); 0 keeps each scene's own.
@export var hazard_damage: int = 0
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
@export_group("Volley")
## A bolt it throws at the player (a BossBolt scene).
@export var bolt_scene: PackedScene
## Bolts in one volley, and once angry.
@export var bolts_per_volley: int = 3
@export var angry_bolts_per_volley: int = 5
## Bolt speed (px/s).
@export var bolt_speed: float = 170.0
## Angle between the bolts of a volley (degrees).
@export var bolt_spread: float = 14.0
## Where bolts start, from its feet, facing right (px).
@export var bolt_origin: Vector2 = Vector2(24, -40)
@export_group("Erupt")
## Something that bursts out of the ground (a GroundSpike scene).
@export var spike_scene: PackedScene
## Spikes in one eruption, and once angry: one under the player, the rest to both sides.
@export var spikes_per_erupt: int = 3
@export var angry_spikes_per_erupt: int = 5
## Space between the spikes (px).
@export var spike_gap: float = 44.0
## Seconds between one spike and the next, out from the player.
@export var spike_stagger: float = 0.12
@export_group("Summon")
## A creature it calls to help.
@export var minion_scene: PackedScene
## Creatures called at once.
@export var minions_per_summon: int = 2
## Most of its helpers alive at once (it won't call more).
@export var minion_limit: int = 3
## How far to each side of it they appear (px).
@export var minion_spread: float = 50.0
@export_group("")

var state: State = State.SLEEP
var _state_left: float = 0.0
var _attack_left: float = 0.0
var _next_attack: Attack = Attack.SLAM
var _facing: float = -1.0
var _was_in_air: bool = false
var _minions: Array[Node] = []

@onready var _sprite: AnimatedSprite2D = $Visual/Sprite


func _ready() -> void:
	super._ready()
	_attack_left = attack_interval


func is_angry() -> bool:
	return health.current <= int(health.max_health * angry_below)


## Which attack comes next for a random `roll` (0..1): one of the list for its mood, each as likely.
static func pick_attack(roll: float, angry: bool, calm: Array[Attack] = DEFAULT_CALM,
		angered: Array[Attack] = DEFAULT_ANGRY) -> Attack:
	var list: Array[Attack] = angered if angry else calm
	if list.is_empty():
		return Attack.SLAM
	return list[clampi(int(roll * list.size()), 0, list.size() - 1)]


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
				_next_attack = pick_attack(_rng.randf(), is_angry(), calm_attacks, angry_attacks)
				if _next_attack == Attack.SUMMON and not _can_summon():
					_next_attack = Attack.SLAM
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
	keep_inside_room()
	_update_animation()


func _wake() -> void:
	_enter(State.WALK, 0.0)
	Audio.play_sfx(&"rare_find", -2.0)
	var shown: String = display_name if level <= 0 else "%s  %s" % [Enemy.level_text(level), display_name]
	get_tree().call_group("hud", "show_boss", shown, health)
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
		Attack.VOLLEY:
			_face_towards(player)
			_throw_volley(player)
			_enter(State.RECOVER, recover_time)
		Attack.ERUPT:
			_erupt(player)
			_enter(State.RECOVER, recover_time)
		Attack.SUMMON:
			_summon()
			_enter(State.RECOVER, recover_time)


func _land() -> void:
	velocity.x = 0.0
	Audio.play_sfx(&"land", 2.0)
	_shake_camera()
	if shockwave_scene != null:
		for side: float in [-1.0, 1.0]:
			var wave: Node2D = shockwave_scene.instantiate() as Node2D
			wave.set("direction", side)
			_arm(wave)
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
		_arm(shard)
		get_parent().add_child(shard)
		var offset: float = lerpf(-shard_spread, shard_spread, (i + _rng.randf()) / count)
		shard.global_position = player.global_position + Vector2(offset, -shard_height)
		shard.set("delay", 0.1 * i)


## The directions of a volley's bolts: `count` of them fanned `spread_deg` apart around `aim`.
static func volley_directions(aim: Vector2, count: int, spread_deg: float) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for i: int in count:
		var offset: float = (i - (count - 1) / 2.0) * spread_deg
		out.append(aim.normalized().rotated(deg_to_rad(offset)))
	return out


## Where an eruption's spikes come up: one at `centre_x`, the rest alternating out to both sides.
static func spike_spots(centre_x: float, count: int, gap: float) -> Array[float]:
	var out: Array[float] = [centre_x]
	var k: int = 1
	while out.size() < count:
		out.append(centre_x + gap * ceili(k / 2.0) * (1 if k % 2 == 1 else -1))
		k += 1
	return out


func _throw_volley(player: Node2D) -> void:
	if bolt_scene == null or player == null:
		return
	Audio.play_sfx(&"ability", -4.0)
	var origin: Vector2 = global_position + Vector2(bolt_origin.x * _facing, bolt_origin.y)
	var count: int = angry_bolts_per_volley if is_angry() else bolts_per_volley
	var aim: Vector2 = (player.global_position + Vector2(0, -12) - origin)
	for dir: Vector2 in volley_directions(aim, count, bolt_spread):
		var bolt: Node2D = bolt_scene.instantiate() as Node2D
		bolt.set("velocity", dir * bolt_speed)
		_arm(bolt)
		get_parent().add_child(bolt)
		bolt.global_position = origin


func _erupt(player: Node2D) -> void:
	if spike_scene == null or player == null:
		return
	Audio.play_sfx(&"ability", -4.0)
	var floor_y: float = _ground_under(player.global_position)
	var count: int = angry_spikes_per_erupt if is_angry() else spikes_per_erupt
	var spots: Array[float] = spike_spots(player.global_position.x, count, spike_gap)
	for i: int in spots.size():
		var spike: Node2D = spike_scene.instantiate() as Node2D
		spike.set("delay", spike_stagger * ceili(i / 2.0))
		_arm(spike)
		get_parent().add_child(spike)
		spike.global_position = Vector2(spots[i], floor_y)


## The height of the first solid ground under a point (its own feet if none is found).
func _ground_under(point: Vector2) -> float:
	var query := PhysicsRayQueryParameters2D.create(point + Vector2(0, -4), point + Vector2(0, 400), 1)
	var hit: Dictionary = get_world_2d().direct_space_state.intersect_ray(query)
	return (hit["position"] as Vector2).y if not hit.is_empty() else global_position.y


func _can_summon() -> bool:
	_minions = _minions.filter(func(m: Node) -> bool: return is_instance_valid(m) and not m.is_queued_for_deletion())
	return minion_scene != null and _minions.size() < minion_limit


func _summon() -> void:
	if not _can_summon():
		return
	Audio.play_sfx(&"rare_find", -6.0)
	for i: int in mini(minions_per_summon, minion_limit - _minions.size()):
		var minion: Node2D = minion_scene.instantiate() as Node2D
		minion.set("elite_chance", 0.0)
		get_parent().add_child(minion)
		var side: float = -1.0 if i % 2 == 0 else 1.0
		minion.global_position = global_position + Vector2(side * minion_spread * (1 + floori(i / 2.0)), -6)
		_minions.append(minion)


## Gives a hazard this boss's damage (every Hitbox inside it), when it has one.
func _arm(hazard: Node) -> void:
	if hazard_damage <= 0:
		return
	for node: Node in hazard.find_children("*", "Hitbox", true, false):
		(node as Hitbox).damage = hazard_damage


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
