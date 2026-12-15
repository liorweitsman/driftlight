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
## Sound played when it's defeated.
@export var death_sound: StringName = &"hush_die"

var _rng := RandomNumberGenerator.new()
var _stun_left: float = 0.0
var _flash_left: float = 0.0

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
	_visual.modulate = Color(3, 3, 3) if _flash_left > 0.0 else Color.WHITE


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
	velocity = Combat.knockback_velocity(hitbox.global_position, global_position, hitbox.knockback_force, hitbox.knockback_lift) * knockback_taken


func _on_died() -> void:
	Audio.play_sfx(death_sound)
	Ember.burst(get_parent(), global_position + Vector2(0, -6), ember_drop)
	if loot != null:
		for drop: Array in loot.roll(_rng):
			ItemDrop.spawn(get_parent(), global_position + Vector2(0, -6), drop[0], drop[1])
	GameState.record_kill(kind_id)
	GameState.add_xp(xp_reward)
	queue_free()
