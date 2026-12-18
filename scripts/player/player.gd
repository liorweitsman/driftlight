class_name Player
extends CharacterBody2D
## The player character, the hero Pell: runs, jumps, strikes and gets hurt. Each class adds one way to move:
## Archers glide (Kite Glide), Thieves jump again in the air (Air Step), Warriors rush and Mages blink
## (skills cast by SkillCaster).

signal died

enum AttackDirection { FORWARD, UP, DOWN }

@export_group("Run")
## Top horizontal speed, in pixels per second.
@export var run_speed: float = 100.0
## How fast we reach run_speed on the ground (px/s²).
@export var ground_acceleration: float = 900.0
## How fast we stop on the ground when no direction is held (px/s²).
@export var ground_deceleration: float = 1400.0
## Steering strength while in the air (px/s²).
@export var air_acceleration: float = 700.0

@export_group("Jump")
## Upward speed at the start of a jump (px/s). Full jump height ≈ jump_speed² / (2 × gravity).
@export var jump_speed: float = 282.0
## Downward acceleration while rising (px/s²).
@export var gravity: float = 900.0
## Gravity is multiplied by this while falling, so jumps feel snappy instead of floaty (×).
@export var fall_gravity_multiplier: float = 1.6
## When jump is released while still rising, upward speed is multiplied by this (0–1).
## Lower = shorter hops on a tap.
@export var jump_cut_multiplier: float = 0.45
## Cap on falling speed (px/s).
@export var max_fall_speed: float = 420.0
## Seconds after leaving a ledge during which a jump still works.
@export var coyote_time: float = 0.1
## Seconds a jump press is remembered before landing.
@export var jump_buffer_time: float = 0.12
## Down + Jump on a plank: how far the hero slips into it to fall through (px), and the speed they
## start falling at (px/s). Solid ground and the bottom floor never let you through.
@export var plank_drop_nudge: float = 4.0
@export var plank_drop_speed: float = 60.0

@export_group("Animation feel")
## Below this ground speed the hero walks instead of running (px/s).
@export var walk_below: float = 60.0
## Walk and run cycles play at normal speed at this ground speed, faster or slower with it (px/s).
@export var stride_speed: float = 100.0
## Slowest and fastest the walk and run cycles may play (x normal), so feet don't slide.
@export var stride_rate_min: float = 0.7
@export var stride_rate_max: float = 1.45
## Within this vertical speed of the top of a jump the weightless "apex" pose shows (px/s).
@export var apex_speed: float = 40.0
## How long the knees-give landing pose holds after a drop, when standing still (s).
@export var land_time: float = 0.13
## Landing faster than this squashes the hero and plays the landing pose (px/s).
@export var land_min_speed: float = 150.0
## The hero's shape at take-off: narrower and taller (x, y scale).
@export var jump_stretch: Vector2 = Vector2(0.86, 1.16)
## The hero's shape on the hardest landing: wider and shorter (x, y scale).
@export var land_squash: Vector2 = Vector2(1.2, 0.82)
## How fast squash and stretch spring back to normal (per second; higher is snappier).
@export var squash_recover: float = 13.0

## How far the hero leans into a run at full speed (radians), and in the air.
@export var run_lean: float = 0.1
@export var air_lean: float = 0.05
## How fast the lean follows the speed (per second).
@export var lean_follow: float = 10.0
## A puff of dust every this many px of running.
@export var dust_step: float = 22.0
## Size of the dust at take-off and on the hardest landing (1 = a running step).
@export var jump_dust: float = 1.1
@export var land_dust: float = 1.6
## Above this ground speed (x run speed) the hero leaves afterimages (dashes, rushes).
@export var afterimage_speed: float = 1.35
## Seconds between afterimages, and how long each lasts.
@export var afterimage_every: float = 0.035
@export var afterimage_life: float = 0.22
## Colour of the afterimages.
@export var afterimage_tint: Color = Color(0.6, 0.85, 1.0, 0.55)
## When hurt: the game holds still this long (s), and the camera kicks (px).
@export var hurt_pause: float = 0.06
@export var hurt_kick: float = 3.0

@export_group("Hazards")
## Spikes throw you up and out (px/s): straight up...
@export var hazard_bounce_speed: float = 240.0
## ...and sideways, towards the nearer edge of the spikes.
@export var hazard_push_speed: float = 160.0
## Seconds you can't be hurt after touching spikes (they never hit twice in a row).
@export var hazard_invincibility_time: float = 1.2
## Seconds without control while being thrown out.
@export var hazard_stun_time: float = 0.3

@export_group("Glide")
## Falling speed while gliding at full Kite Glide strength (px/s). Gliding needs the Archer's
## Kite Glide skill; its rank sets the strength (GameState.bonus(&"glide"), 100 = full).
@export var glide_fall_speed: float = 40.0
## Falling speed while gliding at the lowest strength, rank 1 (px/s).
@export var glide_fall_speed_weak: float = 110.0
## Extra sideways speed while gliding at full strength (fraction of run speed: 0.25 = +25%).
@export var glide_air_speed_bonus: float = 0.25

@export_group("Air jump")
## Extra jumps in the air before landing, with the Thief's Air Step skill. Its rank sets how high the
## extra jump goes (GameState.bonus(&"air_jump"), percent of a normal jump).
@export var air_jumps: int = 1
## Strongest the Air Step jump gets as it grows with level (1 = as high as a normal jump).
@export var max_air_jump_strength: float = 1.15
## Strongest Kite Glide gets as it grows with level (1 = full; above that it falls slower still).
@export var max_glide_strength: float = 1.4
## Slowest fall while gliding at the strongest glide (px/s).
@export var glide_fall_speed_min: float = 16.0

@export_group("Climb")
## Climbing speed on ropes (px/s).
@export var climb_speed: float = 64.0
## Upward speed when jumping off a rope (px/s).
@export var climb_jump_speed: float = 220.0
## Sideways speed when jumping off a rope (px/s).
@export var climb_jump_side_speed: float = 100.0
## Seconds after letting go before a rope can be grabbed again.
@export var regrab_delay: float = 0.3
## How far above a rope's bottom you still grab it, and how close to its top counts as standing on it (px).
@export var rope_grab_margin: float = 6.0

@export_group("Attack")
## Seconds from pressing Attack to the blade meeting the target (the wind-up frame of the swing).
@export var attack_windup_time: float = 0.04
## Seconds the strike can hit, after the wind-up.
@export var attack_active_time: float = 0.12
## Seconds between strikes (counted from the start of a strike).
@export var attack_cooldown: float = 0.32
## Distance from the body's center to the center of the strike (px).
@export var attack_reach: float = 16.0
## Upward bounce when a downward strike hits something (px/s).
@export var pogo_speed: float = 300.0
## Push back on the player when a forward strike lands (px/s).
@export var attack_recoil: float = 70.0

@export_group("Hurt")
## Seconds the player can't steer after being hit.
@export var hurt_stun_time: float = 0.2
## Seconds after a hit during which a doorway won't take you through: a knock-back stops at the door.
@export var doorway_guard_time: float = 0.6
## Seconds of invincibility after being hit (blinking).
@export var hurt_invincibility_time: float = 1.0
## Blinks per second while invincible.
@export var blink_rate: float = 12.0

@export_group("Fall damage")
## A fall shorter than this does no harm (px; 16 px = one tile). Every map has ground below, so
## falling never leaves the world: a long fall hurts instead.
@export var fall_safe_height: float = 112.0
## Damage for each tile fallen past the safe height (percent of max HP).
@export var fall_damage_per_tile: float = 4.0
## Most a single fall can take (percent of max HP).
@export var fall_damage_max: float = 50.0
## Whether a fall can take your last hit point.
@export var fall_can_kill: bool = false

@export_group("Regeneration")
## Seconds between small HP and MP refills.
@export var regen_interval: float = 5.0
## HP restored each time (percent of max HP, at least 1).
@export var hp_regen_percent: float = 2.0
## MP restored each time (percent of max MP, at least 1).
@export var mp_regen_percent: float = 4.0
@export_group("Camera")
## How close the camera is: 1 shows 480x270 world units, 1.3 shows about 370x208 (bigger characters).
@export var camera_zoom: float = 1.3
## How quickly the camera catches up with the hero (per second): higher follows tighter, lower floats more.
@export var camera_follow_speed: float = 10.0

@export_group("Throwing stars")
## Seconds between throws.
@export var throw_cooldown: float = 0.4
## A throw's damage, as a percent of a normal hit with the star's attack added to the weapon's.
@export var throw_damage_percent: int = 90
## Flight speed of a thrown star (px/s).
@export var throw_speed: float = 340.0
## How far a star flies before it fades (px).
@export var throw_range: float = 230.0
## Extra enemies a storm star flies through after the first.
@export var storm_pierce: int = 2
## Turns per second a thrown star spins.
@export var star_spin: float = 3.0
## Where a star leaves the hand (px from the player's centre, facing right).
@export var throw_offset: Vector2 = Vector2(10, -4)
@export_group("Items")
## While the pickup key is held, seconds between picking up one item and the next.
@export var pickup_repeat_time: float = 0.12
## Seconds between using two items (stops one key press from drinking a whole stack).
@export var item_use_cooldown: float = 0.25

var facing: float = 1.0
var _keys_down: Dictionary[int, bool] = {}  # key slots held down last frame

var _coyote_left: float = 0.0
var _jump_buffer_left: float = 0.0
var _attack_active_left: float = 0.0
var _windup_left: float = 0.0
var _attack_cooldown_left: float = 0.0
var _attack_direction: AttackDirection = AttackDirection.FORWARD
var _stun_left: float = 0.0
var _doorway_guard_left: float = 0.0
var _safe_position: Vector2 = Vector2.ZERO
var _grounded_time: float = 0.0
var _is_dead: bool = false
var _was_on_floor: bool = true
var _was_gliding: bool = false
var _land_left: float = 0.0
var _lean: float = 0.0
var _dust_run: float = 0.0
var _ghost_left: float = 0.0
var _last_spot := Vector2.INF
## Squash and stretch on top of the facing flip (1, 1 = normal shape).
var _squash: Vector2 = Vector2.ONE
var _rng := RandomNumberGenerator.new()
var _pickup_cooldown_left: float = 0.0
var _item_cooldown_left: float = 0.0
var _throw_cooldown_left: float = 0.0
var _cast_left: float = 0.0
var _rush_left: float = 0.0
var _rush_speed: float = 0.0
var _regen_left: float = 0.0
var _air_jumps_left: int = 0
## The highest point (smallest y) since the player last stood, climbed or glided.
var _fall_top: float = INF
## Ropes the player is touching, and the one being climbed (null when not climbing).
var _ropes: Array[Rope] = []
var _climbing: Rope = null
var _regrab_left: float = 0.0
## Distance from the body's centre down to the feet (px).
const FEET_OFFSET: float = 10.0
## The frame of the attack animation where the weapon meets the target (draw_hero.py: wind-up, arc, strike...).
const STRIKE_FRAME: int = 2

@onready var health: Health = $Health
@onready var hurtbox: Hurtbox = $Hurtbox
@onready var attack_hitbox: Hitbox = $AttackHitbox
@onready var _attack_shape: CollisionShape2D = $AttackHitbox/CollisionShape2D
@onready var _slash: AnimatedSprite2D = $AttackHitbox/Slash
@onready var _body_visual: Node2D = $Visual
@onready var _sprite: AnimatedSprite2D = $Visual/Sprite
@onready var camera: Camera2D = $Camera2D
@onready var skills: SkillCaster = $SkillCaster


func _ready() -> void:
	add_to_group("player")
	var tag: Label = $NameTag
	tag.text = GameState.character_name
	tag.size.x = maxf(tag.size.x, tag.get_minimum_size().x)
	tag.position.x = -tag.size.x / 2.0
	camera.zoom = Vector2(camera_zoom, camera_zoom)
	camera.position_smoothing_speed = camera_follow_speed
	# With physics interpolation on, the camera moves on physics steps and the engine draws it (and the hero)
	# smoothly between them at any screen refresh rate.
	camera.process_callback = Camera2D.CAMERA2D_PROCESS_PHYSICS
	# Lean, squash and stretch change the visual every frame; it still follows the smoothly drawn body.
	_body_visual.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	snap_camera()
	health.max_health = GameState.max_hp()
	health.current = health.max_health
	GameState.stats_changed.connect(func() -> void: health.set_max_health(GameState.max_hp()))
	_safe_position = global_position
	hurtbox.invincibility_time = hurt_invincibility_time
	hurtbox.hurt.connect(_on_hurt)
	hurtbox.hazard_touched.connect(_bounce_off_hazard)  # still touching while safe: keep pushing out
	attack_hitbox.landed_hit.connect(_on_attack_landed)
	health.died.connect(_on_died)
	_end_attack()


func _physics_process(delta: float) -> void:
	if _is_dead:
		velocity = Vector2.ZERO
		return
	_stun_left = tick_timer(_stun_left, delta)
	_doorway_guard_left = tick_timer(_doorway_guard_left, delta)
	_cast_left = tick_timer(_cast_left, delta)
	_update_regen(delta)
	_land_left = tick_timer(_land_left, delta)
	_squash = _squash.lerp(Vector2.ONE, 1.0 - exp(-squash_recover * delta))
	_tick_motion_touches(delta)
	if _rush_left > 0.0:
		_rush_left = tick_timer(_rush_left, delta)
		velocity = Vector2(_rush_speed, 0.0)
		move_and_slide()
		_update_visuals()
		return
	_regrab_left = tick_timer(_regrab_left, delta)
	if _climbing != null and not is_instance_valid(_climbing):
		let_go_of_rope()
	if _climbing == null and _stun_left <= 0.0:
		_try_grab_rope()
	if _climbing != null:
		_climb(delta)
		return
	var input_dir: float = 0.0 if _stun_left > 0.0 else Input.get_axis("move_left", "move_right")
	if not is_zero_approx(input_dir) and _attack_active_left <= 0.0 and _cast_left <= 0.0:
		facing = signf(input_dir)
	if _stun_left <= 0.0:
		var glide: float = glide_strength() if is_gliding() else 0.0
		velocity.x = next_horizontal_velocity(velocity.x, input_dir, is_on_floor(), delta,
			GameState.speed_multiplier() * (1.0 + glide_air_speed_bonus * glide))
	_update_jump(delta)
	velocity.y = next_vertical_velocity(velocity.y, delta, glide_strength() if is_gliding() else 0.0)
	_update_attack(delta)
	_update_items(delta)
	var fall_speed: float = velocity.y
	move_and_slide()
	_track_fall()
	_play_movement_sounds(fall_speed)
	_track_safe_ground(delta)
	_update_visuals()


func _update_jump(delta: float) -> void:
	_coyote_left = coyote_time if is_on_floor() else tick_timer(_coyote_left, delta)
	if Input.is_action_just_pressed("jump"):
		_jump_buffer_left = jump_buffer_time
	else:
		_jump_buffer_left = tick_timer(_jump_buffer_left, delta)

	if is_on_floor():
		_air_jumps_left = air_jumps + GameState.extra_air_jumps()
	if Input.is_action_pressed("move_down") and Input.is_action_just_pressed("jump") and is_on_floor():
		if _drop_through_plank():
			_jump_buffer_left = 0.0
			_coyote_left = 0.0
			return
	if should_jump(_jump_buffer_left, _coyote_left):
		velocity.y = -jump_speed * GameState.jump_multiplier()
		_jump_buffer_left = 0.0
		_coyote_left = 0.0
		_squash = jump_stretch
		_land_left = 0.0
		if is_on_floor() or _was_on_floor:
			DustPuff.spawn(get_parent(), global_position + Vector2(0, FEET_OFFSET), jump_dust)
		Audio.play_sfx(&"jump", -7.0)
	elif Input.is_action_just_pressed("jump") \
			and can_air_jump(is_on_floor(), _coyote_left, _air_jumps_left, air_jump_strength()):
		velocity.y = -jump_speed * GameState.jump_multiplier() * air_jump_strength()
		_air_jumps_left -= 1
		_jump_buffer_left = 0.0
		_squash = jump_stretch
		_sprite.play(&"jump")
		DustPuff.spawn(get_parent(), global_position + Vector2(0, FEET_OFFSET), 0.9, 0.0, Color(0.85, 0.95, 1.0, 0.6))
		Audio.play_sfx(&"jump", -4.0)
	elif Input.is_action_just_released("jump"):
		velocity.y = cut_jump(velocity.y)


func _update_items(delta: float) -> void:
	_pickup_cooldown_left = tick_timer(_pickup_cooldown_left, delta)
	_item_cooldown_left = tick_timer(_item_cooldown_left, delta)
	if Input.is_action_pressed("pickup") and _pickup_cooldown_left <= 0.0:
		var blocked: ItemDrop = null
		for drop: Node in get_tree().get_nodes_in_group("item_drops"):
			if drop is ItemDrop and (drop as ItemDrop).can_be_picked_by(self):
				# A full tab only blocks items of that tab: try the next drop underfoot.
				if (drop as ItemDrop).pick_up(false):
					blocked = null
					_pickup_cooldown_left = pickup_repeat_time
					break
				if blocked == null:
					blocked = drop as ItemDrop
		if blocked != null:
			blocked.say_tab_full()
			_pickup_cooldown_left = pickup_repeat_time
	if Input.is_action_just_pressed("dash"):
		for move_skill: StringName in Jobs.dash_skills(GameState.job, GameState.job_path):
			if GameState.skill_rank(move_skill) > 0:
				skills.cast(move_skill)
				break
	for i: int in GameState.QUICK_SLOT_COUNT:
		var action: StringName = StringName("quick_%d" % (i + 1))
		var id: StringName = GameState.quick_slots[i]
		# Skills repeat while the key is held; potions need a fresh press.
		if SkillData.find(id) != null:
			if Input.is_action_pressed(action):
				use_quick_slot(i)
		elif Input.is_action_just_pressed(action):
			use_quick_slot(i)
	_use_key_slots()


## Skills and items put straight on keys (GameState.key_slots): skills repeat while the key is held,
## items need a fresh press. Nothing while a text box has the keyboard.
func _use_key_slots() -> void:
	if GameState.key_slots.is_empty():
		_keys_down.clear()
		return
	var typing: bool = get_viewport().gui_get_focus_owner() is LineEdit
	for key: int in GameState.key_slots:
		var down: bool = not typing and Input.is_physical_key_pressed(key as Key)
		var id: StringName = GameState.key_slots[key]
		if down and SkillData.find(id) != null:
			skills.cast(id)
		elif down and not _keys_down.has(key):
			use_item(id)
		if down:
			_keys_down[key] = true
		else:
			_keys_down.erase(key)


## Uses whatever sits on a quick slot: a skill or a potion.
func use_quick_slot(index: int) -> bool:
	if index < 0 or index >= GameState.QUICK_SLOT_COUNT:
		return false
	var id: StringName = GameState.quick_slots[index]
	if SkillData.find(id) != null:
		return skills.cast(id)
	return use_item(id)


## True when the player is free to start an attack or a skill.
func can_act() -> bool:
	return not _is_dead and _stun_left <= 0.0 and _rush_left <= 0.0 and _attack_active_left <= 0.0 and _climbing == null


## Called by a Rope when the player starts or stops touching it.
func touch_rope(rope: Rope, touching: bool) -> void:
	if touching and not rope in _ropes:
		_ropes.append(rope)
	elif not touching:
		_ropes.erase(rope)


func is_climbing() -> bool:
	return _climbing != null


## Up grabs a rope you're touching (from below its top); Down grabs it while you stand at its top.
func _try_grab_rope() -> void:
	_ropes = _ropes.filter(func(r: Rope) -> bool: return is_instance_valid(r))
	if _ropes.is_empty() or _regrab_left > 0.0:
		return
	var rope: Rope = _ropes[-1]
	var grab: int = rope_grab(global_position.y + FEET_OFFSET, rope.top_y(), rope.bottom_y(),
		Input.is_action_pressed("move_up"), Input.is_action_pressed("move_down"), is_on_floor(), rope_grab_margin)
	if grab == 0:
		return
	_climbing = rope
	_air_jumps_left = air_jumps + GameState.extra_air_jumps()
	velocity = Vector2.ZERO
	global_position.x = rope.global_position.x
	if grab < 0:  # climbing down from the ledge: start just below its edge
		global_position.y = rope.top_y() + rope_grab_margin + 2.0 - FEET_OFFSET


## Whether a rope gets grabbed: 1 = from below (Up), -1 = from its top (Down), 0 = not.
static func rope_grab(feet_y: float, top: float, bottom: float, up: bool, down: bool, on_floor: bool,
		margin: float) -> int:
	if up and feet_y > top + margin and feet_y <= bottom + margin:
		return 1
	if down and on_floor and absf(feet_y - top) <= margin:
		return -1
	return 0


func _climb(delta: float) -> void:
	var rope: Rope = _climbing
	var dir: float = Input.get_axis("move_up", "move_down")
	velocity = Vector2.ZERO
	global_position.x = rope.global_position.x
	global_position.y += dir * climb_speed * delta
	_update_items(delta)
	var feet: float = global_position.y + FEET_OFFSET
	if feet <= rope.top_y():
		global_position.y = rope.top_y() - FEET_OFFSET - 0.5  # step onto the ledge it hangs from
		let_go_of_rope()
	elif feet >= rope.bottom_y() and dir > 0.0:
		let_go_of_rope()
	elif Input.is_action_just_pressed("jump"):
		var side: float = Input.get_axis("move_left", "move_right")
		if not is_zero_approx(side):
			let_go_of_rope()
			facing = signf(side)
			velocity = Vector2(side * climb_jump_side_speed, -climb_jump_speed)
			_jump_buffer_left = 0.0
			_coyote_left = 0.0
			Audio.play_sfx(&"jump", -7.0)
	if _climbing != null:
		if _sprite.animation != &"climb" and _sprite.sprite_frames.has_animation(&"climb"):
			_sprite.play(&"climb")
		if is_zero_approx(dir):
			_sprite.pause()
		elif not _sprite.is_playing():
			_sprite.play()
		_sprite.speed_scale = 1.0
		_squash = Vector2.ONE
		_apply_squash()


func let_go_of_rope() -> void:
	if _climbing != null:
		_regrab_left = regrab_delay
	_climbing = null
	if _sprite.animation == &"climb":
		_sprite.play(&"fall")


## SpriteFrames of the body layer for a class's outfit (PellLook adds the head and weapon arm).
static func outfit_path(job: StringName) -> String:
	return Looks.body_path(job)


## Plays the strike pose for a skill and keeps facing fixed for `seconds`.
func play_cast_animation(seconds: float) -> void:
	_cast_left = seconds
	_sprite.play(attack_animation(AttackDirection.FORWARD))
	_sprite.frame = 0


## Rushes at `speed` (px/s, negative = left) for `seconds`, untouchable while rushing.
func start_rush(speed: float, seconds: float) -> void:
	_rush_speed = speed
	_rush_left = seconds
	hurtbox.make_invincible(seconds + 0.1)


func _update_regen(delta: float) -> void:
	_regen_left -= delta
	if _regen_left > 0.0:
		return
	_regen_left = regen_interval
	if health.current < health.max_health:
		health.heal(regen_amount(health.max_health, hp_regen_percent))
	if GameState.mana < GameState.max_mana():
		GameState.restore_mana(regen_amount(GameState.max_mana(), mp_regen_percent))


## How much a regeneration tick restores: `percent` of `maximum`, at least 1.
static func regen_amount(maximum: int, percent: float) -> int:
	return maxi(1, int(round(maximum * percent / 100.0)))


## Damage left after defense (a share from 0 to 1) blocks part of it; at least 1.
static func reduced_damage(amount: int, defense_share: float) -> int:
	return maxi(1, int(round(amount * (1.0 - clampf(defense_share, 0.0, 1.0)))))


## Uses one of an item from the inventory (drinks a potion). Returns true if it was used.
func use_item(item_id: StringName) -> bool:
	var item: ItemData = ItemData.find(item_id)
	if item == null or not item.is_usable() or _is_dead or _item_cooldown_left > 0.0:
		return false
	if GameState.inventory.count_of(item_id) <= 0:
		get_tree().call_group("hud", "show_message", "You have no %s left." % item.display_name, 1.2)
		return false
	GameState.inventory.remove(item_id, 1)
	_item_cooldown_left = item_use_cooldown
	if item.is_service():
		var problem: String = GameState.use_service(item)
		if problem != "":
			GameState.inventory.add(item, 1)  # it wasn't used: back in the bag
			get_tree().call_group("hud", "show_message", problem, 2.0)
			return false
		get_tree().call_group("hud", "show_message", GameState.service_done_text(item), 3.0)
		Audio.play_sfx(&"rare_find")
		return true
	if item.heal_hp > 0:
		var healed: int = health.heal(item.heal_hp)
		if healed > 0:
			DamageNumber.spawn(get_parent(), global_position + Vector2(0, -30), healed, Color(0.45, 1.0, 0.5))
	if item.heal_mp > 0:
		var restored: int = GameState.restore_mana(item.heal_mp)
		if restored > 0:
			DamageNumber.spawn(get_parent(), global_position + Vector2(8, -24), restored, Color(0.45, 0.75, 1.0))
	Audio.play_sfx(&"potion", -3.0)
	return true


func _update_attack(delta: float) -> void:
	_attack_cooldown_left = tick_timer(_attack_cooldown_left, delta)
	if _windup_left > 0.0:
		_windup_left = tick_timer(_windup_left, delta)
		if _windup_left <= 0.0:
			_release_strike()
	if _attack_active_left > 0.0:
		_attack_active_left = tick_timer(_attack_active_left, delta)
		if _attack_active_left <= 0.0:
			_end_attack()
	if Input.is_action_just_pressed("attack") and _attack_cooldown_left <= 0.0 and _stun_left <= 0.0 \
			and _cast_left <= 0.0 and _rush_left <= 0.0:
		var up: bool = Input.is_action_pressed("move_up")
		var down: bool = Input.is_action_pressed("move_down")
		_start_attack(choose_attack_direction(up, down, is_on_floor()))
	_throw_cooldown_left = tick_timer(_throw_cooldown_left, delta)
	if Input.is_action_just_pressed("throw"):
		throw_star()


## Falls through the plank underfoot, if it is one (never solid ground, never the room's bottom row).
func _drop_through_plank() -> bool:
	for i: int in get_slide_collision_count():
		var hit: KinematicCollision2D = get_slide_collision(i)
		var tiles: TileMapLayer = hit.get_collider() as TileMapLayer
		if tiles == null or hit.get_normal().y > -0.7:
			continue
		var cell: Vector2i = tiles.local_to_map(tiles.to_local(hit.get_position() + Vector2(0, 1)))
		if not can_drop_through(tiles.get_cell_atlas_coords(cell), cell.y, tiles.get_used_rect().end.y - 1):
			return false
		global_position.y += plank_drop_nudge
		velocity.y = plank_drop_speed
		return true
	return false


## A plank (one-way tile) above the room's bottom row can be dropped through; nothing else can.
static func can_drop_through(atlas: Vector2i, row: int, bottom_row: int) -> bool:
	return Room.is_plank(atlas) and row < bottom_row


## Damage of one thrown star from a rolled hit (with the star's attack in it) and the throw percent.
static func throw_damage(rolled: int, percent: int) -> int:
	return maxi(1, int(round(rolled * percent / 100.0)))


## Throws one of the current stars forward (Thieves only). Returns true if a star flew.
func throw_star() -> bool:
	if _throw_cooldown_left > 0.0 or _cast_left > 0.0 or _rush_left > 0.0 or _stun_left > 0.0 \
			or _attack_active_left > 0.0 or _climbing != null or _is_dead:
		return false
	if GameState.job != Jobs.THIEF:
		return false
	var star: ItemData = GameState.current_star()
	if star == null:
		get_tree().call_group("hud", "show_message", "No throwing stars. Shops in town sell them.", 1.4)
		_throw_cooldown_left = throw_cooldown
		return false
	GameState.inventory.remove(star.id, 1)
	GameState.record(&"stars_thrown")
	_throw_cooldown_left = throw_cooldown
	var hit: Array = GameState.roll_damage(_rng, star.throw_attack)
	var pierce: int = storm_pierce if star.element == &"storm" else 0
	Projectile.throw_star(get_parent(), global_position + Vector2(throw_offset.x * facing, throw_offset.y), facing, star,
		throw_damage(hit[0], throw_damage_percent), hit[1], throw_speed, throw_range, pierce, star_spin)
	_sprite.play(&"attack")
	_sprite.frame = STRIKE_FRAME
	Audio.play_sfx(&"strike", -6.0)
	return true


func _start_attack(direction: AttackDirection) -> void:
	_attack_direction = direction
	_attack_active_left = attack_active_time + attack_windup_time
	_windup_left = attack_windup_time
	_attack_cooldown_left = attack_cooldown
	var hit: Array = GameState.roll_damage(_rng)
	attack_hitbox.damage = hit[0]
	attack_hitbox.critical = hit[1]
	var offset: Vector2 = attack_offset(direction, facing, attack_reach)
	attack_hitbox.position = offset
	var shape: RectangleShape2D = _attack_shape.shape as RectangleShape2D
	shape.size = Vector2(24, 14) if direction == AttackDirection.FORWARD else Vector2(16, 24)
	_slash.rotation = slash_rotation(direction)
	_slash.flip_v = direction != AttackDirection.FORWARD and facing < 0.0
	_slash.flip_h = direction == AttackDirection.FORWARD and facing < 0.0
	_sprite.play(attack_animation(direction))
	_sprite.frame = 0
	if attack_windup_time <= 0.0:
		_release_strike()


## The blade meets the target: the hitbox turns on, the slash shows and the swing sounds.
func _release_strike() -> void:
	_windup_left = 0.0
	_slash.visible = true
	_slash.play(Jobs.attack_effect(GameState.job))
	attack_hitbox.active = true
	Audio.play_sfx(&"strike", -3.0)


func _end_attack() -> void:
	_windup_left = 0.0
	attack_hitbox.active = false
	_slash.visible = false


func _on_attack_landed(hurtbox: Area2D) -> void:
	if not hurtbox.get_parent() is Enemy:  # creatures play their own hit sound (Enemy.hit_sound_name)
		Audio.play_sfx(&"hit")
	match _attack_direction:
		AttackDirection.DOWN:
			velocity.y = -pogo_speed
		AttackDirection.FORWARD:
			velocity.x = -facing * attack_recoil


func _on_hurt(hitbox: Hitbox) -> void:
	if _is_dead:
		return
	let_go_of_rope()
	var dealt: int = health.take_damage(reduced_damage(hitbox.damage, GameState.defense()))
	DamageNumber.spawn(get_parent(), global_position + Vector2(0, -14), dealt, Color(0.9, 0.45, 1.0))
	ImpactBurst.spawn(get_parent(), global_position.lerp(hitbox.global_position, 0.3) + Vector2(0, -6),
		Color(1.0, 0.4, 0.5), 1.2)
	Juice.hit_pause(get_tree(), hurt_pause)
	Juice.kick(camera, hurt_kick, 0.2)
	Audio.play_sfx(&"hurt")
	if health.is_dead():
		return
	_stun_left = hurt_stun_time
	_doorway_guard_left = doorway_guard_time
	if hitbox.is_hazard:
		hurtbox.make_invincible(hazard_invincibility_time)
		_bounce_off_hazard(hitbox)
		return
	velocity = Combat.knockback_velocity(hitbox.global_position, global_position, hitbox.knockback_force, hitbox.knockback_lift)


## Spikes hurt once, then throw the hero up and out towards their nearer edge (no teleport, so they
## can't trap you). While still touching them during the safe time, this keeps pushing out, without damage.
func _bounce_off_hazard(hitbox: Hitbox) -> void:
	if _is_dead:
		return
	let_go_of_rope()
	velocity = hazard_escape_velocity(global_position.x, hitbox.global_position.x, facing, hazard_push_speed,
		hazard_bounce_speed)
	_stun_left = maxf(_stun_left, hazard_stun_time)
	_doorway_guard_left = maxf(_doorway_guard_left, doorway_guard_time)
	_grounded_time = 0.0
	reset_fall()  # the bounce isn't a fall


## The throw out of spikes: up, and sideways away from their centre (backwards if dead centre).
static func hazard_escape_velocity(hero_x: float, hazard_x: float, facing_dir: float, push: float,
		bounce: float) -> Vector2:
	var side: float = signf(hero_x - hazard_x)
	if is_zero_approx(side):
		side = -facing_dir
	return Vector2(side * push, -bounce)


## True for a moment after a hit: doorways don't take you through while you're being knocked back.
func is_knocked_back() -> bool:
	return _doorway_guard_left > 0.0


func _on_died() -> void:
	_is_dead = true
	_rush_left = 0.0
	_end_attack()
	died.emit()


## After a jump to a new place (a doorway, a respawn): draw the hero there at once (no streak across the
## screen) and put the camera on them.
func snap_camera() -> void:
	reset_physics_interpolation()
	camera.reset_smoothing()


## Brings the player back to life at `at_position` with full health.
func respawn(at_position: Vector2) -> void:
	forget_motion()
	_is_dead = false
	global_position = at_position
	_safe_position = at_position
	reset_fall()
	velocity = Vector2.ZERO
	health.restore_full()
	hurtbox.make_invincible(hurt_invincibility_time)
	snap_camera()


## Moves the player to the last solid ground they stood on (after spikes or a fall).
func return_to_safe_ground() -> void:
	forget_motion()
	global_position = _safe_position
	_fall_top = global_position.y
	velocity = Vector2.ZERO
	snap_camera()


## Called when entering a room so hazards send the player back to the room's entrance.
## The last spot where the player stood safely on the ground (used to save your location).
func safe_position() -> Vector2:
	return _safe_position


func set_safe_position(at_position: Vector2) -> void:
	_safe_position = at_position
	_grounded_time = 0.0
	reset_fall()


## Forgets where the current fall started (after a teleport, a blink or a new room).
func reset_fall() -> void:
	_fall_top = global_position.y


func _play_movement_sounds(fall_speed: float) -> void:
	if is_on_floor() and not _was_on_floor and fall_speed > 120.0:
		Audio.play_sfx(&"land", -8.0)
	if is_on_floor() and not _was_on_floor and fall_speed > land_min_speed:
		_land_left = land_time
		var hard: float = clampf((fall_speed - land_min_speed) / maxf(max_fall_speed - land_min_speed, 1.0), 0.3, 1.0)
		_squash = Vector2.ONE.lerp(land_squash, hard)
		DustPuff.spawn(get_parent(), global_position + Vector2(0, FEET_OFFSET), lerpf(0.8, land_dust, hard))
	var gliding: bool = is_gliding()
	if gliding and not _was_gliding:
		Audio.play_sfx(&"glide", -6.0)
	_was_on_floor = is_on_floor()
	_was_gliding = gliding


## Remembers where a fall started and hurts on landing after a long one.
func _track_fall() -> void:
	if not is_on_floor() and _climbing == null and not is_gliding():
		_fall_top = minf(_fall_top, global_position.y)
		return
	if is_on_floor() and not _was_on_floor:
		var hurt: int = fall_damage(global_position.y - _fall_top, health.max_health, fall_safe_height,
			fall_damage_per_tile, fall_damage_max)
		if not fall_can_kill:
			hurt = mini(hurt, health.current - 1)
		if hurt > 0:
			health.take_damage(hurt)
			DamageNumber.spawn(get_parent(), global_position + Vector2(0, -14), hurt, Color(0.9, 0.45, 1.0))
			Audio.play_sfx(&"hurt")
	_fall_top = global_position.y


## Damage from a fall of `drop` px: nothing up to `safe` px, then `per_tile` percent of `max_hp`
## for each 16 px tile past it, at most `most` percent.
static func fall_damage(drop: float, max_hp: int, safe: float, per_tile: float, most: float) -> int:
	if drop <= safe:
		return 0
	var percent: float = minf((drop - safe) / 16.0 * per_tile, most)
	return ceili(max_hp * percent / 100.0)


func _track_safe_ground(delta: float) -> void:
	if is_on_floor() and _stun_left <= 0.0 and not _touching_hazard():
		_grounded_time += delta
		if _grounded_time > 0.25:
			_safe_position = global_position
	else:
		_grounded_time = 0.0


func _update_visuals() -> void:
	_apply_squash()
	var attack_anim_playing: bool = _sprite.is_playing() and String(_sprite.animation).begins_with("attack")
	var attacking: bool = _attack_active_left > 0.0 or _cast_left > 0.0 or attack_anim_playing
	var wanted: StringName = choose_animation(is_on_floor(), velocity, is_gliding(), attacking, _stun_left > 0.0,
		_land_left > 0.0)
	if wanted != &"" and wanted != _sprite.animation and _sprite.sprite_frames.has_animation(wanted):
		_sprite.play(wanted)
	_sprite.speed_scale = stride_rate(velocity.x) if _sprite.animation in [&"walk", &"run"] else 1.0
	if hurtbox.is_invincible() and not _is_dead:
		var blink_on: bool = int(Time.get_ticks_msec() / 1000.0 * blink_rate) % 2 == 0
		_body_visual.modulate.a = 0.35 if blink_on else 1.0
	else:
		_body_visual.modulate.a = 1.0


func _touching_hazard() -> bool:
	for area: Area2D in hurtbox.get_overlapping_areas():
		if area is Hitbox and (area as Hitbox).is_hazard:
			return true
	return false


func is_gliding() -> bool:
	return glide_strength() > 0.0 and not is_on_floor() and velocity.y > 0.0 \
		and Input.is_action_pressed("jump")


## Strength of the Air Step jump, 0 (can't) to 1 (as high as a normal jump), from the skill's rank.
func air_jump_strength() -> float:
	return clampf(GameState.bonus(&"air_jump") / 100.0, 0.0, max_air_jump_strength)


## True when a jump press in the air becomes an Air Step: off the ground, past the coyote time,
## with an air jump left and the skill learned.
static func can_air_jump(on_floor: bool, coyote_left: float, jumps_left: int, strength: float) -> bool:
	return not on_floor and coyote_left <= 0.0 and jumps_left > 0 and strength > 0.0


## How well you glide, 0 (can't) to 1 (full), from the Kite Glide skill's rank.
func glide_strength() -> float:
	return clampf(GameState.bonus(&"glide") / 100.0, 0.0, max_glide_strength)


## Falling speed cap while gliding at `strength` (0-1): slower as the skill ranks up.
func glide_fall_cap(strength: float) -> float:
	# Past full strength (a high-level Archer's glide) the fall keeps slowing, down to glide_fall_speed_min.
	return maxf(glide_fall_speed_min, lerpf(glide_fall_speed_weak, glide_fall_speed, clampf(strength, 0.0, max_glide_strength)))


func is_dead() -> bool:
	return _is_dead


## Returns the new horizontal velocity after one physics step.
## `speed_multiplier` comes from buffs such as Tailwind (1 = normal speed).
func next_horizontal_velocity(current: float, input_dir: float, on_floor: bool, delta: float,
		speed_multiplier: float = 1.0) -> float:
	var target: float = input_dir * run_speed * speed_multiplier
	var rate: float
	if not on_floor:
		rate = air_acceleration
	elif is_zero_approx(input_dir):
		rate = ground_deceleration
	else:
		rate = ground_acceleration
	return move_toward(current, target, rate * delta)


## Returns the new vertical velocity after gravity for one physics step.
## `glide` is the glide strength (0-1) while gliding, or 0 when not gliding.
func next_vertical_velocity(current: float, delta: float, glide: float = 0.0) -> float:
	var gliding: bool = glide > 0.0
	var applied_gravity: float = gravity if current < 0.0 else gravity * fall_gravity_multiplier
	var cap: float = glide_fall_cap(glide) if gliding else max_fall_speed
	var next: float = current + applied_gravity * delta
	if gliding and current > cap:
		return cap
	return minf(next, cap)


## Upward speed after jump is released early. Falling speed is left alone.
func cut_jump(vertical_velocity: float) -> float:
	return vertical_velocity * jump_cut_multiplier if vertical_velocity < 0.0 else vertical_velocity


## True when a buffered jump press meets a moment when jumping is allowed.
func should_jump(jump_buffer_left: float, coyote_left: float) -> bool:
	return jump_buffer_left > 0.0 and coyote_left > 0.0


## Counts a timer down by delta, never below zero.
func tick_timer(time_left: float, delta: float) -> float:
	return maxf(time_left - delta, 0.0)


## Up strikes when up is held; down strikes only in the air; otherwise forward.
func choose_attack_direction(up_held: bool, down_held: bool, on_floor: bool) -> AttackDirection:
	if up_held:
		return AttackDirection.UP
	if down_held and not on_floor:
		return AttackDirection.DOWN
	return AttackDirection.FORWARD


## Where the strike's center sits relative to the player.
func attack_offset(direction: AttackDirection, facing_dir: float, reach: float) -> Vector2:
	match direction:
		AttackDirection.UP:
			return Vector2(0.0, -reach - 4.0)
		AttackDirection.DOWN:
			return Vector2(0.0, reach + 4.0)
	return Vector2(facing_dir * reach, -2.0)


## Flips the body to face the way we go and squashes or stretches it from the feet (jumps and landings).
func _apply_squash() -> void:
	_body_visual.scale = Vector2(facing * _squash.x, _squash.y)
	_body_visual.rotation = _lean
	_body_visual.position.y = FEET_OFFSET * (1.0 - _squash.y)


## Lean into the motion, dust under running feet, afterimages at dash speeds and where a blink left from.
func _tick_motion_touches(delta: float) -> void:
	var running: bool = is_on_floor() and _climbing == null
	var target: float = 0.0
	if _climbing == null and _stun_left <= 0.0:
		target = lean_angle(velocity.x, run_speed, run_lean if running else air_lean)
	_lean = lerpf(_lean, target, 1.0 - exp(-lean_follow * delta))
	if running and absf(velocity.x) > walk_below:
		_dust_run += absf(velocity.x) * delta
		if _dust_run >= dust_step:
			_dust_run = 0.0
			DustPuff.spawn(get_parent(), global_position + Vector2(-facing * 4.0, FEET_OFFSET), 0.75, -signf(velocity.x))
	else:
		_dust_run = dust_step * 0.6  # the first step after a stop puffs soon
	var fast: bool = absf(velocity.x) > run_speed * afterimage_speed
	var jumped: bool = _last_spot != Vector2.INF and _last_spot.distance_to(global_position) > 28.0 \
		and _last_spot.distance_to(global_position) < 200.0
	if jumped:  # a blink: leave a ghost where you were
		_spawn_afterimage(_last_spot)
	_ghost_left = tick_timer(_ghost_left, delta)
	if fast and _ghost_left <= 0.0:
		_ghost_left = afterimage_every
		_spawn_afterimage(global_position)
	_last_spot = global_position


## Squashes or stretches the hero for a moment (a skill going off), springing back.
func pop_shape(shape: Vector2) -> void:
	_squash = shape


## Forgets the last position, so being placed somewhere (a new room, a respawn) leaves no afterimage.
func forget_motion() -> void:
	_last_spot = Vector2.INF


## How far to lean at a sideways speed: `most` at full run speed, a little more when faster.
static func lean_angle(speed_x: float, full_speed: float, most: float) -> float:
	return clampf(speed_x / maxf(full_speed, 1.0), -1.4, 1.4) * most


## A see-through copy of the hero's current pose that fades where it stands.
func _spawn_afterimage(at: Vector2) -> void:
	var parent: Node = get_parent()
	if parent == null:
		return
	var ghost: Node2D = _body_visual.duplicate(0) as Node2D
	parent.add_child(ghost)
	ghost.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	ghost.global_position = at + _body_visual.position
	ghost.z_index = z_index - 1
	ghost.modulate = afterimage_tint
	var tween: Tween = ghost.create_tween()
	tween.tween_property(ghost, "modulate:a", 0.0, afterimage_life)
	tween.tween_callback(ghost.queue_free)


## Picks the body animation for the current state. Returns "" to keep the attack animation playing.
## `landing` is true just after a drop: standing still, the knees give before the idle pose.
func choose_animation(on_floor: bool, vel: Vector2, gliding: bool, attacking: bool, stunned: bool,
		landing: bool = false) -> StringName:
	if stunned:
		return &"hurt"
	if attacking:
		return &""
	if gliding:
		return &"glide"
	if not on_floor:
		if vel.y < -apex_speed:
			return &"jump"
		return &"apex" if vel.y < apex_speed else &"fall"
	var speed: float = absf(vel.x)
	if speed <= 10.0:
		return &"land" if landing else &"idle"
	return &"walk" if speed < walk_below else &"run"


## How fast the walk or run cycle plays at a ground speed, so the feet keep pace with the ground.
func stride_rate(speed_x: float) -> float:
	return clampf(absf(speed_x) / stride_speed, stride_rate_min, stride_rate_max)


## Body animation for an attack in `direction`.
func attack_animation(direction: AttackDirection) -> StringName:
	match direction:
		AttackDirection.UP:
			return &"attack_up"
		AttackDirection.DOWN:
			return &"attack_down"
	return &"attack"


## Rotation (radians) of the slash effect, which is drawn facing right.
func slash_rotation(direction: AttackDirection) -> float:
	match direction:
		AttackDirection.UP:
			return -PI / 2.0
		AttackDirection.DOWN:
			return PI / 2.0
	return 0.0
