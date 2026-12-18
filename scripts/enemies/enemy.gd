class_name Enemy
extends CharacterBody2D
## What every field creature shares: it flashes and is pushed back when hit, shows damage
## numbers, and when defeated drops embers and loot and gives experience. Each kind of creature
## extends this and adds how it moves. Needs Health, Hurtbox and Visual child nodes.

## What kind of creature this is, for hunting quests (e.g. &"hush").
@export var kind_id: StringName = &""
## The creature's level, shown as "Lv. N" on its name tag (0 = not shown). Field creatures get the lowest
## level of the maps they live on (tools/balance/balance_probe.gd `-- levels`), bosses theirs from build_bosses.py.
@export var level: int = 0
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
## How close to the room's edges a knock-back can push it (px).
@export var edge_margin: float = 12.0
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
## Sound played when a blow lands on it; empty = its kind's own, "hit_<kind_id>" (tools/audio/make_sfx.py
## HIT_RECIPES: what it's made of), or the plain "hit" for a kind without one.
@export var hit_sound: StringName = &""
## Loudness of its hit sound (dB).
@export var hit_sound_volume: float = -2.0

@export_group("Impact")
## Seconds the game holds still when a hit lands (a "hit-pause"; 0 = none).
@export var hit_pause: float = 0.035
## Hit-pause for a critical hit (s).
@export var crit_hit_pause: float = 0.07
## Camera kick when a hit lands (px), and for a critical hit.
@export var hit_kick: float = 1.2
@export var crit_kick: float = 2.6
## Seconds the camera kick lasts.
@export var kick_time: float = 0.14
## Size of the hit spark (1 = normal, about 14 px), and for a critical hit.
@export var spark_size: float = 1.2
@export var crit_spark_size: float = 1.9
## How far it tips away from a hit (radians), springing back with the hit squash.
@export var hit_tilt: float = 0.22

@export_group("Life")
## Seconds between idle fidgets (a little hop of the body while it stands), at random up to twice this.
@export var fidget_interval: float = 3.5
## How strong a fidget squash is (0.12 = 12%).
@export var fidget_amount: float = 0.12
## Seconds between blinks, at random from this up to twice this.
@export var blink_interval: float = 2.5
## Seconds a blink lasts.
@export var blink_time: float = 0.14
## How much it swells and settles while breathing when standing still (0.03 = 3%).
@export var breathe_amount: float = 0.035
## Breaths per second.
@export var breathe_speed: float = 0.7

@export_group("Defeat")
## Seconds the defeat takes: pop up, tip over and fade away (long enough for the 7 drawn "die" frames).
@export var death_time: float = 0.8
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

@export_group("Elite")
## Chance that a creature placed on a map is an elite (0.03 = 3 in 100). Bosses never are.
@export_range(0.0, 1.0) var elite_chance: float = 0.03
## An elite's hit points, as a multiple of the normal ones.
@export var elite_health: float = 4.0
## How much bigger an elite is (1.3 = 30%).
@export var elite_size: float = 1.3
## An elite's EXP and embers, as a multiple of the normal ones.
@export var elite_reward: float = 5.0
## How many times an elite rolls its loot table.
@export var elite_loot_rolls: int = 3
## Chance an elite also drops an upgrade scroll.
@export_range(0.0, 1.0) var elite_scroll_chance: float = 0.4
## Chance that scroll is a rare 10% one (the rest are 60%).
@export_range(0.0, 1.0) var elite_rare_scroll_chance: float = 0.15
## An elite's colour (a golden glow).
@export var elite_tint: Color = Color(1.3, 1.1, 0.7)
@export_group("Star drops")
## Chance that any creature also drops a bundle of throwing stars, 0..1 (0.005 = 0.5%).
@export_range(0.0, 1.0) var star_drop_chance: float = 0.005
## How many stars that bundle holds.
@export var star_drop_count: int = 50
@export_group("")

const ELITE_SCROLLS: Array[StringName] = [&"scroll_weapon_60", &"scroll_coat_60", &"scroll_hat_60",
	&"scroll_gloves_60", &"scroll_shoes_60"]
const RARE_ELITE_SCROLLS: Array[StringName] = [&"scroll_weapon_10", &"scroll_coat_10", &"scroll_hat_10",
	&"scroll_gloves_10", &"scroll_shoes_10"]
## Every throwing star (tools/data/build_stars.py), for star drops.
const STAR_IDS: Array[StringName] = [&"tinwhirl_stars", &"gullfeather_stars", &"ember_stars", &"rime_stars",
	&"spark_stars", &"galesteel_stars", &"cinderheart_stars", &"glacier_stars", &"thunderwing_stars"]
const PUFF_FRAMES: SpriteFrames = preload("res://assets/sprites/defeat_puff/defeat_puff_frames.tres")

var _rng := RandomNumberGenerator.new()
## True for a rare, stronger creature with better drops (see the Elite exports).
var is_elite: bool = false
var _base_tint: Color = Color.WHITE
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
var _tilt_side: float = 0.0
var _fidget: float = 0.0
var _fidget_wait: float = 2.0
var _frozen_left: float = 0.0
var _burn_ticks_left: int = 0
var _burn_damage: int = 0
var _burn_wait: float = 0.0

@onready var health: Health = $Health
@onready var hurtbox: Hurtbox = $Hurtbox
var _room_rect: Rect2 = Rect2()
@onready var _visual: Node2D = $Visual


func _ready() -> void:
	_visual.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # breathes and tweens every frame
	hurtbox.hurt.connect(_on_hurt)
	health.died.connect(_on_died)
	if not self is Boss and _on_a_map() and _rng.randf() < elite_chance:
		make_elite()


## Keeps the creature inside its room's edges (a knock-back stops at the edge instead of throwing it
## off the map). Call after move_and_slide().
func keep_inside_room() -> void:
	if _room_rect.size.x <= 0.0:
		var room: Room = _find_room()
		if room == null:
			return
		var bounds: Rect2i = room.get_bounds()
		_room_rect = Rect2(Vector2(bounds.position), Vector2(bounds.size))
	var inside: Vector2 = clamp_inside(global_position, _room_rect, edge_margin)
	if inside.x != global_position.x:
		velocity.x = 0.0
	if inside != global_position:
		global_position = inside


## `at` moved inside `rect`, at least `margin` px from its sides and top and bottom.
static func clamp_inside(at: Vector2, rect: Rect2, margin: float) -> Vector2:
	return Vector2(clampf(at.x, rect.position.x + margin, maxf(rect.position.x + margin, rect.end.x - margin)),
		clampf(at.y, rect.position.y + margin, maxf(rect.position.y + margin, rect.end.y - margin)))


func _find_room() -> Room:
	var node: Node = get_parent()
	while node != null:
		if node is Room:
			return node as Room
		node = node.get_parent()
	return null


## True when it stands in a Room (a real map, not a test or a preview).
func _on_a_map() -> bool:
	var node: Node = get_parent()
	while node != null:
		if node is Room:
			return true
		node = node.get_parent()
	return false


## The sound its hits make: `hit_sound`, else its kind's own "hit_<kind_id>" if that sound exists, else "hit".
func hit_sound_name() -> StringName:
	if hit_sound != &"":
		return hit_sound
	var own: StringName = StringName("hit_" + String(kind_id))
	return own if kind_id != &"" and ResourceLoader.exists(Audio.SFX_DIR + String(own) + ".ogg") else &"hit"


## The creature's name for messages ("Prism Moth").
func shown_name() -> String:
	return String(kind_id).capitalize()


## "Lv. 12", or "" when the creature has no level.
static func level_text(creature_level: int) -> String:
	return "Lv. %s" % Fmt.num(creature_level) if creature_level > 0 else ""


## Turns it into an elite: bigger, golden, much tougher and far more rewarding.
func make_elite() -> void:
	if is_elite:
		return
	is_elite = true
	scale *= elite_size
	_base_tint = elite_tint
	health.set_max_health(int(round(health.max_health * elite_health)))
	health.restore_full()
	xp_reward = int(round(xp_reward * elite_reward))
	ember_drop = int(round(ember_drop * elite_reward))
	var tag := Label.new()
	tag.name = "EliteTag"
	tag.text = "Elite"
	tag.add_theme_font_size_override("font_size", 40)
	tag.add_theme_color_override("font_color", Color(1.0, 0.85, 0.35))
	tag.add_theme_color_override("font_outline_color", Color(0.15, 0.08, 0.0))
	tag.add_theme_constant_override("outline_size", 10)
	tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tag.size = Vector2(240, 56)
	tag.scale = Vector2.ONE * 0.25 / elite_size
	tag.position = Vector2(-30, -34) / elite_size
	add_child(tag)
	if is_inside_tree():
		get_tree().call_group.call_deferred("hud", "show_message", "An elite %s is near!" % shown_name(), 2.5)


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
		_visual.modulate = _base_tint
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
	if _fidget > 0.0:
		_fidget = maxf(_fidget - delta * 2.5, 0.0)
	elif _standing and not _dying:
		_fidget_wait -= delta
		if _fidget_wait <= 0.0:
			_fidget = 1.0
			_fidget_wait = _rng.randf_range(fidget_interval, fidget_interval * 2.0)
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


## Scale for breathing (and now and then a little fidget hop) while it stands still (1, 1 while moving).
func life_scale() -> Vector2:
	if not _standing:
		return Vector2.ONE
	var b: float = sin(_life_time * TAU * breathe_speed) * breathe_amount
	var f: float = sin(_fidget * PI * 2.0) * fidget_amount if _fidget > 0.0 else 0.0
	return Vector2(1.0 - b * 0.5 + f * 0.6, 1.0 + b - f)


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
	if health.is_dead():
		return
	var dealt: int = health.take_damage(hitbox.damage)
	if hitbox.critical:
		DamageNumber.spawn(get_parent(), global_position + Vector2(0, -14), dealt, Color(1.0, 0.45, 0.2), 1.45)
	else:
		DamageNumber.spawn(get_parent(), global_position + Vector2(0, -12), dealt, Color(1.0, 0.78, 0.25))
	_flash_left = flash_time
	_stun_left = hurt_stun_time
	_punch = 1.0
	_tilt_side = signf(global_position.x - hitbox.global_position.x)
	_show_impact(hitbox)
	Audio.play_sfx(hit_sound_name(), hit_sound_volume)
	_show_hurt_face()
	velocity = Combat.knockback_velocity(hitbox.global_position, global_position, hitbox.knockback_force, hitbox.knockback_lift) * knockback_taken
	apply_element(hitbox.element, dealt)
	if not self is Boss:
		CreatureTag.show_on(self, head_y())


## Height of the top of the creature's head above its origin (local px, negative is up), from its sprite.
func head_y() -> float:
	var sprite: AnimatedSprite2D = body_sprite()
	if sprite == null or sprite.sprite_frames == null or not sprite.sprite_frames.has_animation(sprite.animation):
		return -16.0
	var texture: Texture2D = sprite.sprite_frames.get_frame_texture(sprite.animation, 0)
	if texture == null:
		return -16.0
	var height: float = texture.get_height() * absf(sprite.scale.y) * absf(_visual.scale.y)
	var centre: float = _visual.position.y + sprite.position.y * absf(_visual.scale.y) + sprite.offset.y * absf(sprite.scale.y * _visual.scale.y)
	return centre - (height / 2.0 if sprite.centered else 0.0)


## The spark where the blow landed, a hit-pause and a camera kick (bigger for critical hits).
func _show_impact(hitbox: Hitbox) -> void:
	var at: Vector2 = global_position.lerp(hitbox.global_position, 0.35) + Vector2(0, -8)
	var crit: bool = hitbox.critical
	var tint: Color = Color(1.0, 0.55, 0.25) if crit else Color(1.0, 0.88, 0.5)
	ImpactBurst.spawn(get_parent(), at, tint, crit_spark_size if crit else spark_size)
	Juice.hit_pause(get_tree(), crit_hit_pause if crit else hit_pause)
	Juice.kick(Juice.player_camera(get_tree()), crit_kick if crit else hit_kick, kick_time)


## Rotation that tips it away from the last hit, springing back with the hit squash.
func hit_angle() -> float:
	return _tilt_side * hit_tilt * _punch


func _on_died() -> void:
	Audio.play_sfx(death_sound)
	Ember.burst(get_parent(), global_position + Vector2(0, -6), ember_drop)
	if loot != null:
		for i: int in (elite_loot_rolls if is_elite else 1):
			for drop: Array in loot.roll(_rng):
				ItemDrop.spawn(get_parent(), global_position + Vector2(0, -6), drop[0], drop[1])
	if is_elite:
		_drop_elite_scroll()
	_drop_stars()
	GameState.record_kill(kind_id)
	if is_elite:
		GameState.record(&"elites")
	GameState.add_xp(xp_reward)
	get_tree().call_group("hud", "log_xp", xp_reward, shown_name())
	_play_defeat()


## Now and then (`star_drop_chance`) a bundle of throwing stars the hero is high enough to throw.
func _drop_stars() -> void:
	if _rng.randf() >= star_drop_chance:
		return
	var star: ItemData = pick_star(STAR_IDS, GameState.level, _rng.randf())
	if star != null:
		ItemDrop.spawn(get_parent(), global_position + Vector2(0, -8), star, star_drop_count)


## Which star drops for a hero of `hero_level`: one of the stars they can throw, chosen by `roll`
## (0..1); below the first star's level, the first star.
static func pick_star(star_ids: Array[StringName], hero_level: int, roll: float) -> ItemData:
	var usable: Array[ItemData] = []
	var lowest: ItemData = null
	for star_id: StringName in star_ids:
		var star: ItemData = ItemData.find(star_id)
		if star == null:
			continue
		if lowest == null or star.required_level < lowest.required_level:
			lowest = star
		if star.required_level <= hero_level:
			usable.append(star)
	if usable.is_empty():
		return lowest
	return usable[mini(int(roll * usable.size()), usable.size() - 1)]


func _drop_elite_scroll() -> void:
	if _rng.randf() >= elite_scroll_chance:
		return
	var pool: Array[StringName] = RARE_ELITE_SCROLLS if _rng.randf() < elite_rare_scroll_chance else ELITE_SCROLLS
	var scroll: ItemData = ItemData.find(pool[_rng.randi_range(0, pool.size() - 1)])
	if scroll != null:
		ItemDrop.spawn(get_parent(), global_position + Vector2(0, -8), scroll, 1)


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
