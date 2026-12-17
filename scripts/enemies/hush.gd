class_name Hush
extends Enemy
## A creature that walks on the ground (the Hush and every other walker). Its `gait` says how:
## - CRAWL: back and forth, turning at walls and ledges (the Hush, the Mossling, the Cactling).
## - HOP: waits, then springs forward in an arc, squashing on landing (the Tufthop, the Snowbun).
## - CHARGE: walks, but when it sees you ahead it paws the ground and rushes (Thornback, Icehorn).
## - SCUTTLE: quick bursts with pauses, sometimes turning on a whim (the Shardling, the Snapclaw).
## - AMBUSH: lies hidden until you come close, bursts out and chases you, then hides again
##   (the Geodite, the Scarabite). While hidden it can't be hit and doesn't hurt.
## - ROLL: rolls along, spinning, and speeds up toward you when it sees you (the Nutling).
## Hurts on touch, drops embers and loot. The squash, stretch and lean are done here in code, on
## top of the sprite's own frames.

enum Gait { CRAWL, HOP, CHARGE, SCUTTLE, AMBUSH, ROLL }

@export var gait: Gait = Gait.CRAWL
## Crawling speed (px/s).
@export var walk_speed: float = 28.0
## Downward acceleration (px/s²).
@export var gravity: float = 900.0
## Cap on falling speed (px/s).
@export var max_fall_speed: float = 400.0
## Direction it starts crawling: -1 left, 1 right.
@export_range(-1, 1, 2) var start_direction: int = -1
## Rocking from side to side while it walks (degrees; 0 = none). A waddle.
@export var waddle_angle: float = 0.0

@export_group("Hop")
## Upward speed of a hop (px/s).
@export var hop_power: float = 230.0
## Sideways speed during a hop (px/s).
@export var hop_speed: float = 60.0
## Seconds it rests between hops.
@export var hop_rest: float = 0.55

@export_group("Charge")
## How far ahead it notices you (px).
@export var sight_range: float = 120.0
## How far above or below it still notices you (px).
@export var sight_height: float = 24.0
## Seconds it paws the ground before rushing.
@export var charge_windup: float = 0.45
## Rushing speed (px/s).
@export var charge_speed: float = 150.0
## Seconds a rush lasts at most.
@export var charge_time: float = 0.9
## Seconds it rests after a rush.
@export var charge_rest: float = 0.8

@export_group("Scuttle")
## Seconds of each burst of running.
@export var scuttle_burst: float = 0.45
## Seconds of each pause.
@export var scuttle_pause: float = 0.5
## Chance (0-1) of turning around after a pause.
@export var scuttle_turn_chance: float = 0.3

@export_group("Ambush")
## It bursts out when you come this close (px).
@export var ambush_range: float = 70.0
## It hides again once you're this far away (px).
@export var ambush_give_up: float = 150.0
## Seconds the burst out of the ground (or back in) takes.
@export var emerge_time: float = 0.3

@export_group("Roll")
## Radius used to turn rolling distance into spin (px).
@export var roll_radius: float = 7.0
## Rolling speed once it has seen you (px/s).
@export var roll_chase_speed: float = 90.0

@export_group("Stand")
## A crawler stops to stand and look about every this many seconds (at random up to twice this).
@export var stand_every: float = 4.0
## Seconds it stands still.
@export var stand_time: float = 1.4

@export_group("Lunge")
## Crawlers, scuttlers and ambushers lunge at you when you're this close ahead (px). 0 = never.
@export var lunge_range: float = 40.0
## Seconds of the angry wind-up before a lunge.
@export var lunge_windup: float = 0.4
## Sideways speed of the lunge (px/s).
@export var lunge_speed: float = 110.0
## Upward speed of the lunge's little leap (px/s).
@export var lunge_lift: float = 130.0
## Seconds before it can lunge again.
@export var lunge_cooldown: float = 2.2

@export_group("Squash")
## How much it squashes on landing or before a hop (0.2 = 20% flatter).
@export var squash_amount: float = 0.22
## How quickly the squash springs back (per second).
@export var squash_recover: float = 7.0

var direction: float = -1.0

var _timer: float = 0.0
var _phase: int = 0  # gait-specific: 0 = normal, 1 = winding up / pausing, 2 = rushing / hidden
var _squash: float = 0.0
var _walk_time: float = 0.0
var _was_on_floor: bool = true
var _hidden: bool = false
var _visual_base: Vector2 = Vector2.ONE
var _stand_wait: float = 3.0
var _stand_left: float = 0.0
var _lunge: int = 0  # 0 none, 1 winding up, 2 in the air
var _lunge_timer: float = 0.0
var _lunge_wait: float = 0.0

@onready var _edge_ray: RayCast2D = $EdgeRay
@onready var _sprite: AnimatedSprite2D = $Visual.get_node_or_null("Sprite") as AnimatedSprite2D
@onready var _contact: Hitbox = get_node_or_null("ContactHitbox") as Hitbox


func _ready() -> void:
	super._ready()
	direction = float(start_direction)
	_timer = _rng.randf_range(0.0, 0.6)
	_stand_wait = _rng.randf_range(stand_every * 0.5, stand_every * 1.5)
	if gait == Gait.AMBUSH:
		_set_hidden(true)
	_face(direction)


func _physics_process(delta: float) -> void:
	_tick_hurt(delta)
	_timer = maxf(_timer - delta, 0.0)
	_lunge_wait = maxf(_lunge_wait - delta, 0.0)
	_standing = false
	if is_stunned():
		velocity.x = move_toward(velocity.x, 0.0, 600.0 * delta)
		if _lunge != 0:
			_end_lunge()
	elif _lunge != 0 or _should_lunge():
		_do_lunge(delta)
	else:
		match gait:
			Gait.HOP:
				_hop()
			Gait.CHARGE:
				_charge()
			Gait.SCUTTLE:
				_scuttle()
			Gait.AMBUSH:
				_ambush()
			Gait.ROLL:
				velocity.x = direction * (roll_chase_speed if _sees_player() else walk_speed)
			_:
				_crawl(delta)
	velocity.y = minf(velocity.y + gravity * delta, max_fall_speed)
	move_and_slide()
	keep_inside_room()
	if is_on_floor() and not _was_on_floor:
		_squash = squash_amount  # landed
	_was_on_floor = is_on_floor()
	if not is_stunned() and is_on_floor() and not _hidden:
		var hit_wall: bool = is_on_wall() and signf(get_wall_normal().x) == -direction
		if should_turn(hit_wall, _edge_ray.is_colliding()):
			direction = -direction
			_face(direction)
			if gait == Gait.CHARGE and _phase == 2:
				_rest_after_charge()
	_animate(delta)


## Turn around at a wall, or when there's no floor ahead.
func should_turn(hit_wall: bool, floor_ahead: bool) -> bool:
	return hit_wall or not floor_ahead


## Whether something `offset` away (target minus self) is in sight: ahead of `facing`, within
## `reach` sideways and `height` up or down.
static func in_sight(offset: Vector2, facing: float, reach: float, height: float) -> bool:
	return signf(offset.x) == signf(facing) and absf(offset.x) <= reach and absf(offset.y) <= height


## What an ambusher should do next: emerge when hidden and the target is within `near`, hide when
## out and the target is beyond `far`; otherwise stay as it is. Returns whether it ends up hidden.
static func ambush_hidden(hidden: bool, distance: float, near: float, far: float) -> bool:
	if hidden and distance <= near:
		return false
	if not hidden and distance > far:
		return true
	return hidden


func _player_offset() -> Vector2:
	var player: Node2D = get_tree().get_first_node_in_group("player") as Node2D
	if player == null:
		return Vector2(INF, INF)
	return player.global_position - global_position


func _sees_player() -> bool:
	return in_sight(_player_offset(), direction, sight_range, sight_height)


func _crawl(delta: float) -> void:
	if _stand_left > 0.0:
		_stand_left -= delta
		_standing = true
		velocity.x = 0.0
		if _stand_left <= 0.0 and _rng.randf() < 0.4:
			direction = -direction  # looked about, and goes the other way
			_face(direction)
		return
	_stand_wait -= delta
	if _stand_wait <= 0.0 and is_on_floor():
		_stand_wait = _rng.randf_range(stand_every, stand_every * 2.0)
		_stand_left = stand_time
	velocity.x = direction * walk_speed


func _should_lunge() -> bool:
	if lunge_range <= 0.0 or _lunge_wait > 0.0 or not is_on_floor() or _hidden:
		return false
	if not (gait == Gait.CRAWL or gait == Gait.SCUTTLE or gait == Gait.AMBUSH):
		return false
	if gait == Gait.AMBUSH and _timer > 0.0:
		return false
	return in_sight(_player_offset(), direction, lunge_range, sight_height)


## The lunge: an angry wind-up on the spot (trembling), a short leap at you, then back to normal.
func _do_lunge(delta: float) -> void:
	_lunge_timer -= delta
	match _lunge:
		0:
			_lunge = 1
			_lunge_timer = lunge_windup
			_play_body(&"attack")
			velocity.x = 0.0
		1:
			velocity.x = 0.0
			_squash = maxf(_squash, squash_amount * 0.6)
			if _lunge_timer <= 0.0:
				_lunge = 2
				velocity = Vector2(direction * lunge_speed, -lunge_lift)
				_play_body(&"strike")
				_lunge_timer = 0.15
		2:
			if is_on_floor() and _lunge_timer <= 0.0:
				_end_lunge()


func _end_lunge() -> void:
	_lunge = 0
	_lunge_wait = lunge_cooldown
	_play_body(&"crawl")


func _hop() -> void:
	if not is_on_floor():
		return  # keep the arc's sideways speed
	_standing = true
	velocity.x = 0.0
	if _timer <= 0.0:
		if not _edge_ray.is_colliding():
			direction = -direction
			_face(direction)
		velocity = Vector2(direction * hop_speed, -hop_power)
		_timer = hop_rest
	elif _timer < 0.15:
		_squash = maxf(_squash, squash_amount)  # crouch before springing


func _charge() -> void:
	match _phase:
		0:
			velocity.x = direction * walk_speed
			if is_on_floor() and _timer <= 0.0 and _sees_player():
				_phase = 1
				_timer = charge_windup
				_play_body(&"attack")
		1:
			velocity.x = 0.0
			if _timer <= 0.0:
				_phase = 2
				_timer = charge_time
				_play_body(&"strike")
		2:
			velocity.x = direction * charge_speed
			if _timer <= 0.0:
				_rest_after_charge()


func _rest_after_charge() -> void:
	_phase = 0
	_timer = charge_rest
	_play_body(&"crawl")


func _scuttle() -> void:
	if _timer <= 0.0:
		if _phase == 0:
			_phase = 1
			_timer = scuttle_pause
		else:
			_phase = 0
			_timer = scuttle_burst
			if _rng.randf() < scuttle_turn_chance:
				direction = -direction
				_face(direction)
	_standing = _phase == 1
	velocity.x = 0.0 if _phase == 1 else direction * walk_speed


func _ambush() -> void:
	var offset: Vector2 = _player_offset()
	var hide: bool = ambush_hidden(_hidden, offset.length(), ambush_range, ambush_give_up)
	if hide != _hidden and _timer <= 0.0:
		_set_hidden(hide)
		_timer = emerge_time
		_squash = -squash_amount  # a stretch as it pops up (or ducks)
	if _hidden or _timer > 0.0:
		velocity.x = 0.0
		return
	if absf(offset.x) > 4.0 and signf(offset.x) != direction:
		direction = signf(offset.x)
		_face(direction)
	velocity.x = direction * walk_speed


func _set_hidden(value: bool) -> void:
	_hidden = value
	hurtbox.set_deferred("monitoring", not value)
	if _contact != null:
		_contact.set_deferred("monitorable", not value)
	if _sprite != null and _sprite.sprite_frames != null:
		var anim: StringName = &"hidden" if value and _sprite.sprite_frames.has_animation(&"hidden") else &"crawl"
		if _sprite.sprite_frames.has_animation(anim):
			_sprite.play(anim)


## Squash and stretch, leaning, waddling and rolling, layered on the sprite's frames.
func _animate(delta: float) -> void:
	_squash = move_toward(_squash, 0.0, squash_recover * delta * maxf(absf(_squash), 0.05))
	var stretch: float = 0.0
	if gait == Gait.HOP and not is_on_floor():
		stretch = clampf(-velocity.y / hop_power, -1.0, 1.0) * squash_amount * 0.6
	var sy: float = 1.0 - _squash + stretch
	var sx: float = 1.0 + _squash * 0.8 - stretch * 0.5
	if gait == Gait.AMBUSH and _hidden and (_sprite == null or not _sprite.sprite_frames.has_animation(&"hidden")):
		sy *= 0.35
	var hit: Vector2 = hit_scale() * life_scale()
	_visual.scale = Vector2(direction * sx * hit.x, sy * hit.y)
	var moving: bool = absf(velocity.x) > 1.0 and is_on_floor()
	_walk_time += delta if moving else 0.0
	var angle: float = 0.0
	if waddle_angle > 0.0 and moving:
		angle = sin(_walk_time * TAU * 2.0) * deg_to_rad(waddle_angle)
	match gait:
		Gait.CHARGE:
			if _phase == 1:
				angle = -0.12 * direction + sin(_timer * 60.0) * 0.04  # rears back and stamps
			elif _phase == 2:
				angle = 0.1 * direction  # leans into the rush
		_ when _lunge == 1:
			angle = sin(_lunge_timer * 70.0) * 0.06  # trembles with anger before the leap
		Gait.ROLL:
			if _sprite != null:  # spin the sprite about its own middle
				_sprite.rotation += velocity.x * delta / maxf(roll_radius, 1.0)
	_visual.rotation = angle + hit_angle()
	if _sprite != null:
		var fast: bool = (gait == Gait.CHARGE and _phase == 2) or (gait == Gait.ROLL and absf(velocity.x) > walk_speed + 1.0)
		var still: bool = _standing or _lunge == 1
		_show_idle(wants_idle(still, _lunge == 1, gait, _hidden, _dying))
		if _sprite.animation == &"idle":
			_sprite.speed_scale = 1.0
		else:
			_sprite.speed_scale = 0.0 if still else (2.2 if fast else 1.0)
		if gait == Gait.HOP and _sprite.animation == &"crawl":
			_sprite.speed_scale = 0.0
			_sprite.frame = hop_frame(is_on_floor(), velocity.y, hop_power)


## Whether a walker should play its idle cycle (peering about, blinking): standing still, not winding up
## a lunge, not hiding, not hopping (hoppers show their hop frames) and not going down.
static func wants_idle(still: bool, winding_up: bool, how: Gait, hidden: bool, dying: bool) -> bool:
	return still and not winding_up and how != Gait.HOP and not hidden and not dying


## Swaps the walk cycle for the idle cycle while standing, and back when it moves (only those two:
## hurt, attack and strike faces are left alone).
func _show_idle(on: bool) -> void:
	if _sprite == null or not _sprite.sprite_frames.has_animation(&"idle"):
		return
	if on and _sprite.animation == &"crawl":
		_sprite.play(&"idle")
	elif not on and _sprite.animation == &"idle":
		_sprite.play(&"crawl")


## Which hop frame to show: 0 on the ground, 1 rising, 2 near the top, 3 coming down.
static func hop_frame(on_floor: bool, vertical_speed: float, power: float) -> int:
	if on_floor:
		return 0
	if absf(vertical_speed) < power * 0.3:
		return 2
	return 1 if vertical_speed < 0.0 else 3


func _face(dir: float) -> void:
	_visual.scale.x = absf(_visual.scale.x) * dir
	_edge_ray.position.x = 8.0 * dir
