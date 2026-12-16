class_name Enemy
extends CharacterBody2D
## What every field creature shares: it flashes and is pushed back when hit, shows damage
## numbers, and when defeated drops embers and loot and gives experience. Each kind of creature
## extends this and adds how it moves. Needs Health, Hurtbox and Visual child nodes.

## What kind of creature this is, for hunting quests (e.g. &"hush").
@export var kind_id: StringName = &""
## Embers dropped when defeated.
@export var ember_drop: int = 3
## Items it may drop when defeated.
@export var loot: LootTable
## Experience the player gets for defeating it.
@export var xp_reward: int = 4
## Seconds it stops moving after being hit.
@export var hurt_stun_time: float = 0.3
## How much of a hit's knockback it takes (0 = none, 1 = full).
@export var knockback_taken: float = 1.0
## Seconds it flashes after being hit.
@export var flash_time: float = 0.1
## Seconds it shows its hurt face after a hit (at least).
@export var hurt_face_time: float = 0.3
## How hard a hit squashes it (0.25 = 25% wider and 20% flatter for an instant).
@export var hit_squash: float = 0.25
## How quickly the hit squash springs back (per second).
@export var hit_squash_recover: float = 6.0
## Sound played when it's defeated.
@export var death_sound: StringName = &"hush_die"

@export_group("Life")
## Seconds between blinks, at random from this up to twice this.
@export var blink_interval: float = 2.5
## Seconds a blink lasts.
@export var blink_time: float = 0.14
## How much it swells and settles while breathing when standing still (0.03 = 3%).
@export var breathe_amount: float = 0.035
## Breaths per second.
@export var breathe_speed: float = 0.7

@export_group("Defeat")
## Seconds the defeat takes: pop up, tip over and fade away.
@export var death_time: float = 0.6
## How high it pops when defeated (px).
@export var death_pop: float = 8.0
## How far it tips over as it falls (radians).
@export var death_tilt: float = 0.7
## Size of the cloud-and-stars puff (1 = sized for a small creature).
@export var puff_scale: float = 1.0

@export_group("Elements")
## Burn ticks a fire star's hit leaves behind.
@export var burn_ticks: int = 3
## Seconds between burn ticks.
@export var burn_interval: float = 0.8
## Damage of each burn tick, as a share of the hit that lit it (0.25 = a quarter).
@export_range(0.0, 1.0) var burn_share: float = 0.25
## Seconds a frost star's hit freezes it in place.
@export var freeze_time: float = 0.9
## Colour it takes on while frozen.
@export var frozen_tint: Color = Color(0.62, 0.86, 1.35)
## Colour it takes on while burning.
@export var burning_tint: Color = Color(1.35, 0.82, 0.62)

const PUFF_FRAMES: SpriteFrames = preload("res://assets/sprites/defeat_puff/defeat_puff_frames.tres")

var _rng := RandomNumberGenerator.new()
var _dying: bool = false
var _hurt_face_left: float = 0.0
var _anim_before_hurt: StringName = &""
var _punch: float = 0.0
## True while it stands still (set by each kind of creature): it breathes, and blinks show.
var _standing: bool = false
var _blink_wait: float = 1.0
var _blink_left: float = 0.0
var _blink_return: StringName = &""
var _life_time: float = 0.0
var _stun_left: float = 0.0
var _flash_left: float = 0.0
var _frozen_left: float = 0.0
var _burn_ticks_left: int = 0
var _burn_damage: int = 0
var _burn_wait: float = 0.0

@onready var health: Health = $Health
@onready var hurtbox: Hurtbox = $Hurtbox
@onready var _visual: Node2D = $Visual


func _ready() -> void:
	hurtbox.hurt.connect(_on_hurt)
	health.died.connect(_on_died)


## Counts down the stun and flash timers; call once per physics step.
func _tick_hurt(delta: float) -> void:
	_stun_left = maxf(_stun_left - delta, 0.0)
	_flash_left = maxf(_flash_left - delta, 0.0)
	_frozen_left = maxf(_frozen_left - delta, 0.0)
	_tick_burn(delta)
	if _flash_left > 0.0:
		_visual.modulate = Color(3, 3, 3)
	elif _frozen_left > 0.0:
		_visual.modulate = frozen_tint
	elif _burn_ticks_left > 0:
		_visual.modulate = burning_tint
	else:
		_visual.modulate = Color.WHITE
	_punch = move_toward(_punch, 0.0, hit_squash_recover * delta)
	_tick_life(delta)
	if _hurt_face_left > 0.0:
		_hurt_face_left -= delta
		if _hurt_face_left <= 0.0:
			_end_hurt_face()


## Blinks now and then. A blink only starts on the first frame of its moving loop, which is the pose
## the blink frame was drawn on, so the body doesn't jump.
func _tick_life(delta: float) -> void:
	_life_time += delta
	var sprite: AnimatedSprite2D = body_sprite()
	if sprite == null or sprite.sprite_frames == null or _dying or not sprite.sprite_frames.has_animation(&"blink"):
		return
	if _blink_left > 0.0:
		_blink_left -= delta
		if _blink_left <= 0.0 and sprite.animation == &"blink":
			sprite.play(_blink_return)
			sprite.frame = 0 if _standing else mini(1, sprite.sprite_frames.get_frame_count(_blink_return) - 1)
		return
	_blink_wait -= delta
	if _blink_wait <= 0.0 and sprite.animation in [&"crawl", &"float"] and sprite.frame == 0:
		_blink_return = sprite.animation
		sprite.play(&"blink")
		_blink_left = blink_time
		_blink_wait = _rng.randf_range(blink_interval, blink_interval * 2.0)


## Scale for breathing while it stands still (1, 1 while moving).
func life_scale() -> Vector2:
	if not _standing:
		return Vector2.ONE
	var b: float = sin(_life_time * TAU * breathe_speed) * breathe_amount
	return Vector2(1.0 - b * 0.5, 1.0 + b)


## Plays `anim` on the body sprite if it has it (and isn't showing its hurt face).
func _play_body(anim: StringName) -> void:
	var sprite: AnimatedSprite2D = body_sprite()
	if sprite == null or sprite.sprite_frames == null or not sprite.sprite_frames.has_animation(anim):
		return
	if sprite.animation == &"hurt" and _hurt_face_left > 0.0:
		_anim_before_hurt = anim
		return
	if sprite.animation != anim:
		sprite.play(anim)


## Scale to multiply the creature's look by right after a hit: wider and flatter, springing back.
func hit_scale() -> Vector2:
	return Vector2(1.0 + hit_squash * _punch, 1.0 - hit_squash * 0.8 * _punch)


## The sprite showing the creature, if it has one.
func body_sprite() -> AnimatedSprite2D:
	return _visual.get_node_or_null("Sprite") as AnimatedSprite2D


func _show_hurt_face() -> void:
	var sprite: AnimatedSprite2D = body_sprite()
	if sprite == null or sprite.sprite_frames == null or not sprite.sprite_frames.has_animation(&"hurt"):
		return
	if sprite.animation != &"hurt":
		_anim_before_hurt = sprite.animation
	sprite.play(&"hurt")
	_hurt_face_left = maxf(hurt_face_time, hurt_stun_time)


func _end_hurt_face() -> void:
	var sprite: AnimatedSprite2D = body_sprite()
	if sprite != null and sprite.animation == &"hurt" and _anim_before_hurt != &"" and not _dying:
		sprite.play(_anim_before_hurt)


## A throwing star's element taking hold after a hit that dealt `dealt` damage: fire burns for a few
## more small hits, frost freezes the creature in place for a moment.
func apply_element(element: StringName, dealt: int) -> void:
	if _dying or health.is_dead():
		return
	match element:
		&"fire":
			_burn_damage = burn_damage(dealt, burn_share)
			_burn_ticks_left = burn_ticks
			_burn_wait = burn_interval
		&"frost":
			_frozen_left = freeze_time
			_stun_left = maxf(_stun_left, freeze_time)


## Damage of one burn tick: `share` (0..1) of the hit that lit it, at least 1.
static func burn_damage(hit: int, share: float) -> int:
	return maxi(1, int(round(hit * share)))


func _tick_burn(delta: float) -> void:
	if _burn_ticks_left <= 0 or _dying:
		return
	_burn_wait -= delta
	if _burn_wait > 0.0:
		return
	_burn_wait = burn_interval
	_burn_ticks_left -= 1
	var dealt: int = health.take_damage(_burn_damage)
	if dealt > 0:
		DamageNumber.spawn(get_parent(), global_position + Vector2(0, -12), dealt, Color(1.0, 0.5, 0.2), 0.8)


func is_frozen() -> bool:
	return _frozen_left > 0.0


func is_burning() -> bool:
	return _burn_ticks_left > 0


func is_stunned() -> bool:
	return _stun_left > 0.0


func _on_hurt(hitbox: Hitbox) -> void:
	var dealt: int = health.take_damage(hitbox.damage)
	if hitbox.critical:
		DamageNumber.spawn(get_parent(), global_position + Vector2(0, -14), dealt, Color(1.0, 0.45, 0.2), 1.45)
	else:
		DamageNumber.spawn(get_parent(), global_position + Vector2(0, -12), dealt, Color(1.0, 0.78, 0.25))
	_flash_left = flash_time
	_stun_left = hurt_stun_time
	_punch = 1.0
	_show_hurt_face()
	velocity = Combat.knockback_velocity(hitbox.global_position, global_position, hitbox.knockback_force, hitbox.knockback_lift) * knockback_taken
	apply_element(hitbox.element, dealt)


func _on_died() -> void:
	Audio.play_sfx(death_sound)
	Ember.burst(get_parent(), global_position + Vector2(0, -6), ember_drop)
	if loot != null:
		for drop: Array in loot.roll(_rng):
			ItemDrop.spawn(get_parent(), global_position + Vector2(0, -6), drop[0], drop[1])
	GameState.record_kill(kind_id)
	GameState.add_xp(xp_reward)
	_play_defeat()


func is_dying() -> bool:
	return _dying


## The defeat: it stops, can't hurt or be hit, flashes, pops up, tips over and squashes while a
## puff of cloud and stars bursts, then fades out and is removed.
func _play_defeat() -> void:
	_dying = true
	set_physics_process(false)
	collision_layer = 0
	collision_mask = 0
	hurtbox.set_deferred("monitoring", false)
	var contact: Area2D = get_node_or_null("ContactHitbox") as Area2D
	if contact != null:
		contact.set_deferred("monitorable", false)
	var sprite: AnimatedSprite2D = body_sprite()
	if sprite != null and sprite.sprite_frames != null:
		for anim: StringName in [&"die", &"hurt"]:
			if sprite.sprite_frames.has_animation(anim):
				sprite.play(anim)
				break
		# "die" is drawn as a few frames (hurt, then knocked out and tipping over); "hurt" is one frame.
		sprite.speed_scale = 1.0 if sprite.sprite_frames.has_animation(&"die") else 0.0
	_spawn_puff()
	var facing: float = signf(_visual.scale.x) if not is_zero_approx(_visual.scale.x) else 1.0
	var size: Vector2 = Vector2(absf(_visual.scale.x), absf(_visual.scale.y))
	_visual.modulate = Color(3, 3, 3)
	var t: Tween = create_tween()
	t.tween_property(_visual, "modulate", Color.WHITE, death_time * 0.15)
	t.parallel().tween_property(_visual, "position:y", _visual.position.y - death_pop, death_time * 0.3) \
		.set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	t.parallel().tween_property(_visual, "rotation", -death_tilt * facing, death_time * 0.6)
	t.tween_property(_visual, "position:y", _visual.position.y + death_pop * 0.25, death_time * 0.7) \
		.set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	t.parallel().tween_property(_visual, "scale", Vector2(size.x * 1.2 * facing, size.y * 0.55), death_time * 0.7)
	t.parallel().tween_property(_visual, "modulate:a", 0.0, death_time * 0.6).set_delay(death_time * 0.1)
	t.tween_callback(queue_free)


func _spawn_puff() -> void:
	var holder: Node = get_parent()
	if holder == null:
		return
	var puff := AnimatedSprite2D.new()
	puff.sprite_frames = PUFF_FRAMES
	puff.scale = Vector2.ONE * 0.25 * puff_scale
	puff.z_index = 4
	holder.add_child(puff)
	puff.global_position = global_position + Vector2(0, -6)
	puff.play(&"puff")
	puff.animation_finished.connect(puff.queue_free)
