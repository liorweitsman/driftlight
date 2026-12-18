class_name SkillCaster
extends Node2D
## Uses class skills for the player: checks rank, mana and cooldown, spends MP, then makes the
## skill happen (a strike area, projectiles, a rush, a blink step or a buff) with its glowing effect.
## Add it as a child of the Player.

## Emitted when a skill is used (the HUD uses it for cooldowns).
signal skill_used(skill: SkillData)

## Physics layer 1, the world: the only thing a blink is stopped by.
const WORLD_LAYER_MASK: int = 1

## Why a skill can't be used right now.
enum Block { NONE, NOT_LEARNED, NO_MANA, COOLDOWN, BUSY }

@export_group("Timing")
## Seconds after any skill before another skill can start (stops key-mashing two at once).
@export var global_cooldown: float = 0.25
## Seconds a strike area stays active on each hit.
@export var strike_active_time: float = 0.08
## Seconds between the hits of a multi-hit skill.
@export var hit_interval: float = 0.16
## Seconds between projectiles of a multi-shot skill.
@export var shot_interval: float = 0.09
## Seconds the strike glow lasts.
@export var effect_time: float = 0.3
## Seconds the buff glow lasts.
@export var buff_effect_time: float = 0.8
@export_group("Hits")
## Push given to enemies hit by a skill (px/s).
@export var knockback_force: float = 130.0
## Upward push given to enemies hit by a skill (px/s).
@export var knockback_lift: float = 60.0
## Size of the flash at the hero's hands when a skill is cast (1 = a normal hit spark).
@export var cast_flash: float = 1.3
## The hero's shape for a moment as a skill goes off (x, y scale), springing back.
@export var cast_pop: Vector2 = Vector2(1.12, 0.92)
## Height (px) of skill hits and projectiles above the player's centre.
@export var hit_height: float = -3.0
## Vertical gap (px) between projectiles shot together.
@export var shot_spread: float = 7.0
## Steps (px) a blink backs off by when the full distance would end inside a wall.
@export var blink_probe_step: float = 4.0
## Seconds between "Not enough MP" messages.
@export var message_repeat_time: float = 1.0

var _cooldowns: Dictionary[StringName, float] = {}
var _global_left: float = 0.0
var _message_left: float = 0.0
var _rng := RandomNumberGenerator.new()


## Pure check, so it can be tested: can a skill of this rank be used with this much mana now?
static func check(skill: SkillData, rank: int, mana: int, cooldown_left: float, global_left: float) -> Block:
	if skill == null or rank <= 0 or not skill.is_active():
		return Block.NOT_LEARNED
	if cooldown_left > 0.0 or global_left > 0.0:
		return Block.COOLDOWN
	if mana < skill.mp_at(rank):
		return Block.NO_MANA
	return Block.NONE


## Damage of one skill hit from a rolled normal hit (`base`) and the skill's percent.
static func skill_damage(base: int, percent: int) -> int:
	return maxi(1, int(round(base * percent / 100.0)))


func _process(delta: float) -> void:
	_global_left = maxf(_global_left - delta, 0.0)
	_message_left = maxf(_message_left - delta, 0.0)
	for skill_id: StringName in _cooldowns.keys():
		_cooldowns[skill_id] -= delta
		if _cooldowns[skill_id] <= 0.0:
			_cooldowns.erase(skill_id)


func cooldown_left(skill_id: StringName) -> float:
	return _cooldowns.get(skill_id, 0.0)


## 1 just after use, falling to 0 when the skill is ready again.
func cooldown_fraction(skill_id: StringName) -> float:
	var skill: SkillData = SkillData.find(skill_id)
	if skill == null or skill.cooldown_at(GameState.level) <= 0.0:
		return 0.0
	return clampf(cooldown_left(skill_id) / skill.cooldown_at(GameState.level), 0.0, 1.0)


## Tries to use a skill. Returns true if it was used.
func cast(skill_id: StringName) -> bool:
	var player: Player = get_parent() as Player
	var skill: SkillData = SkillData.find(skill_id)
	var rank: int = GameState.skill_rank(skill_id)
	if player == null or player.is_dead() or not player.can_act():
		return false
	match check(skill, rank, GameState.mana, cooldown_left(skill_id), _global_left):
		Block.NOT_LEARNED:
			return false
		Block.COOLDOWN, Block.BUSY:
			return false
		Block.NO_MANA:
			if _message_left <= 0.0:
				_message_left = message_repeat_time
				get_tree().call_group("hud", "show_message", "Not enough MP.", 1.0)
			return false
	GameState.spend_mana(skill.mp_at(rank))
	_cooldowns[skill_id] = skill.cooldown_at(GameState.level)
	_global_left = global_cooldown
	match skill.kind:
		SkillData.Kind.STRIKE:
			_strike(player, skill, rank)
		SkillData.Kind.PROJECTILE:
			_shoot(player, skill, rank)
		SkillData.Kind.DASH:
			_rush(player, skill, rank)
		SkillData.Kind.BLINK:
			_blink(player, skill, rank)
		SkillData.Kind.BUFF:
			GameState.apply_buff(skill_id)
			SkillEffect.spawn(player, Vector2(0, 4), SkillEffect.Style.AURA, skill.effect_color,
				Vector2(34, 34), player.facing, buff_effect_time)
	ImpactBurst.spawn(player.get_parent(), player.global_position + Vector2(player.facing * 8.0, hit_height),
		skill.effect_color, cast_flash, 0.26)
	player.pop_shape(cast_pop)
	Audio.play_sfx(skill.cast_sound, -3.0)
	skill_used.emit(skill)
	GameState.record(&"casts")
	return true


func _make_hitbox(player: Player, skill: SkillData, offset: Vector2) -> Hitbox:
	var hitbox := Hitbox.new()
	hitbox.collision_layer = 8
	hitbox.collision_mask = 0
	hitbox.monitoring = false
	hitbox.once_per_target = true
	hitbox.active = false
	hitbox.knockback_force = knockback_force
	hitbox.knockback_lift = knockback_lift
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = skill.area_size
	shape.shape = rect
	hitbox.add_child(shape)
	hitbox.landed_hit.connect(func(hurtbox: Area2D) -> void:
		if not hurtbox.get_parent() is Enemy:  # creatures play their own hit sound
			Audio.play_sfx(&"hit", -2.0))
	player.add_child(hitbox)
	hitbox.position = offset
	return hitbox


func _roll(skill: SkillData, rank: int, hitbox: Hitbox) -> void:
	var hit: Array = GameState.roll_damage(_rng)
	hitbox.damage = skill_damage(hit[0], skill.damage_at(rank))
	hitbox.critical = hit[1]


func _strike(player: Player, skill: SkillData, rank: int) -> void:
	var offset := Vector2(player.facing * skill.reach, hit_height)
	var hitbox: Hitbox = _make_hitbox(player, skill, offset)
	var style: SkillEffect.Style = SkillEffect.Style.RING if is_zero_approx(skill.reach) else SkillEffect.Style.CRESCENT
	player.play_cast_animation(effect_time)
	for i: int in skill.hit_count:
		if not is_instance_valid(hitbox):
			return
		SkillEffect.spawn(player, offset, style, skill.effect_color, skill.area_size, player.facing, effect_time)
		_roll(skill, rank, hitbox)
		hitbox.clear_targets()
		hitbox.active = true
		await get_tree().create_timer(strike_active_time, false, true).timeout
		if not is_instance_valid(hitbox):
			return
		hitbox.active = false
		if i < skill.hit_count - 1:
			await get_tree().create_timer(hit_interval, false, true).timeout
	if is_instance_valid(hitbox):
		hitbox.queue_free()


func _shoot(player: Player, skill: SkillData, rank: int) -> void:
	player.play_cast_animation(effect_time)
	var direction: float = player.facing
	for i: int in skill.projectile_count:
		if not is_instance_valid(player) or player.is_dead():
			return
		var spread: float = (i - (skill.projectile_count - 1) / 2.0) * shot_spread
		var hit: Array = GameState.roll_damage(_rng)
		var from: Vector2 = player.global_position + Vector2(direction * 10.0, hit_height + spread)
		Projectile.fire(player.get_parent(), from, direction, skill, skill_damage(hit[0], skill.damage_at(rank)), hit[1])
		if i > 0:
			Audio.play_sfx(skill.cast_sound, -6.0)
		if i < skill.projectile_count - 1:
			await get_tree().create_timer(shot_interval, false, true).timeout


func _rush(player: Player, skill: SkillData, rank: int) -> void:
	var offset := Vector2(player.facing * skill.reach, hit_height)
	var hitbox: Hitbox = _make_hitbox(player, skill, offset)
	_roll(skill, rank, hitbox)
	hitbox.active = true
	var rush_time: float = skill.dash_time_at(GameState.level)
	player.start_rush(player.facing * skill.dash_speed, rush_time)
	player.play_cast_animation(rush_time)
	SkillEffect.spawn(player, Vector2(0, hit_height), SkillEffect.Style.RUSH, skill.effect_color,
		Vector2(40, 28), player.facing, rush_time + 0.15)
	await get_tree().create_timer(rush_time, false, true).timeout
	if is_instance_valid(hitbox):
		hitbox.queue_free()


## How far a blink can really go: the full `distance` if it's clear, else the furthest clear spot
## found by backing off `step` at a time. `blocked` says whether a move of that length hits a wall.
static func blink_reach(distance: float, step: float, blocked: Callable) -> float:
	var reach: float = distance
	while reach > 0.0 and blocked.call(reach):
		reach -= step
	return maxf(reach, 0.0)


func _blink(player: Player, skill: SkillData, rank: int) -> void:
	var start: Vector2 = player.global_position
	var mask: int = player.collision_mask
	player.collision_mask = WORLD_LAYER_MASK  # step through enemies, stop at walls
	var reach: float = blink_reach(skill.blink_at(rank, GameState.level), blink_probe_step, func(d: float) -> bool:
		return player.test_move(player.global_transform, Vector2(player.facing * d, 0.0)))
	player.collision_mask = mask
	SkillEffect.spawn(player.get_parent(), start, SkillEffect.Style.AURA, skill.effect_color,
		Vector2(26, 30), player.facing, effect_time)
	player.global_position = start + Vector2(player.facing * reach, 0.0)
	player.reset_physics_interpolation()  # appear at once, not slide across
	player.reset_fall()
	player.velocity.y = minf(player.velocity.y, 0.0)
	SkillEffect.spawn(player, Vector2(0, hit_height), SkillEffect.Style.AURA, skill.effect_color,
		Vector2(26, 30), player.facing, effect_time)

