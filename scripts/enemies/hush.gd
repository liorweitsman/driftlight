class_name Hush
extends CharacterBody2D
## The Hush crawler: a bundle of cloth and dust filled by the Silence.
## Crawls back and forth, turns at walls and ledges, hurts on touch, drops embers.

## Crawling speed (px/s).
@export var walk_speed: float = 28.0
## Downward acceleration (px/s²).
@export var gravity: float = 900.0
## Cap on falling speed (px/s).
@export var max_fall_speed: float = 400.0
## Direction it starts crawling: -1 left, 1 right.
@export_range(-1, 1, 2) var start_direction: int = -1
## Embers dropped when defeated.
@export var ember_drop: int = 3
## Items it may drop when defeated.
@export var loot: LootTable
## Experience the player gets for defeating it.
@export var xp_reward: int = 4
## Seconds it stops crawling after being hit.
@export var hurt_stun_time: float = 0.3
## How much of a hit's knockback it takes (0 = none, 1 = full).
@export var knockback_taken: float = 1.0
## Seconds it flashes after being hit.
@export var flash_time: float = 0.1

var direction: float = -1.0

var _rng := RandomNumberGenerator.new()
var _stun_left: float = 0.0
var _flash_left: float = 0.0

@onready var health: Health = $Health
@onready var hurtbox: Hurtbox = $Hurtbox
@onready var _edge_ray: RayCast2D = $EdgeRay
@onready var _visual: Node2D = $Visual


func _ready() -> void:
	direction = float(start_direction)
	hurtbox.hurt.connect(_on_hurt)
	health.died.connect(_on_died)
	_face(direction)


func _physics_process(delta: float) -> void:
	_stun_left = maxf(_stun_left - delta, 0.0)
	_flash_left = maxf(_flash_left - delta, 0.0)
	if _stun_left > 0.0:
		velocity.x = move_toward(velocity.x, 0.0, 600.0 * delta)
	else:
		velocity.x = direction * walk_speed
	velocity.y = minf(velocity.y + gravity * delta, max_fall_speed)
	move_and_slide()
	if _stun_left <= 0.0 and is_on_floor():
		var hit_wall: bool = is_on_wall() and signf(get_wall_normal().x) == -direction
		if should_turn(hit_wall, _edge_ray.is_colliding()):
			direction = -direction
			_face(direction)
	_visual.modulate = Color(3, 3, 3) if _flash_left > 0.0 else Color.WHITE


## Turn around at a wall, or when there's no floor ahead.
func should_turn(hit_wall: bool, floor_ahead: bool) -> bool:
	return hit_wall or not floor_ahead


func _face(dir: float) -> void:
	_visual.scale.x = dir
	_edge_ray.position.x = 8.0 * dir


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
	Audio.play_sfx(&"hush_die")
	Ember.burst(get_parent(), global_position + Vector2(0, -6), ember_drop)
	if loot != null:
		for drop: Array in loot.roll(_rng):
			ItemDrop.spawn(get_parent(), global_position + Vector2(0, -6), drop[0], drop[1])
	GameState.add_xp(xp_reward)
	queue_free()
