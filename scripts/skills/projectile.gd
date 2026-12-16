class_name Projectile
extends Hitbox
## A flying skill hit (an ink bolt, an arrow). It flies straight, hits each enemy once, passes
## through `pierce` enemies after the first, and fades at walls or after `max_distance`.

const SCENE: PackedScene = preload("res://scenes/skills/projectile.tscn")

## Seconds it takes to fade out at the end of its flight.
@export var fade_time: float = 0.08
## Physics layers that stop it (1 = world).
@export_flags_2d_physics var wall_mask: int = 1

var velocity: Vector2 = Vector2.ZERO
## Turns per second the sprite spins (throwing stars); 0 = no spin.
var spin: float = 0.0
var max_distance: float = 200.0
var pierce_left: int = 0

var _travelled: float = 0.0
var _ending: bool = false

@onready var _sprite: Sprite2D = $Sprite


## Fires a projectile from `from` with the skill's texture, speed, range and pierce.
static func fire(parent: Node, from: Vector2, direction: float, skill: SkillData, hit_damage: int,
		is_critical: bool) -> Projectile:
	var shot: Projectile = SCENE.instantiate()
	shot.velocity = Vector2(direction * skill.projectile_speed, 0.0)
	shot.max_distance = skill.projectile_range
	shot.pierce_left = skill.pierce
	shot.damage = hit_damage
	shot.critical = is_critical
	parent.add_child(shot)
	shot.global_position = from
	shot._sprite.texture = skill.projectile_texture
	shot._sprite.flip_h = direction < 0.0
	shot._sprite.self_modulate = Color.WHITE.lerp(skill.effect_color, 0.25)
	return shot


## Throws a star: one flying, spinning `star` (its "<id>_thrown" picture) with its element.
static func throw_star(parent: Node, from: Vector2, direction: float, star: ItemData, hit_damage: int,
		is_critical: bool, speed: float, flight_range: float, pierce: int, turns_per_second: float) -> Projectile:
	var shot: Projectile = SCENE.instantiate()
	shot.velocity = Vector2(direction * speed, 0.0)
	shot.max_distance = flight_range
	shot.pierce_left = pierce
	shot.damage = hit_damage
	shot.critical = is_critical
	shot.element = star.element
	shot.spin = turns_per_second * signf(direction)
	parent.add_child(shot)
	shot.global_position = from
	shot._sprite.texture = load("res://assets/items/%s_thrown.png" % star.id)
	return shot


func _ready() -> void:
	landed_hit.connect(_on_landed_hit)


func _physics_process(delta: float) -> void:
	if _ending:
		return
	_sprite.rotation += spin * TAU * delta
	var step: Vector2 = velocity * delta
	var ray := PhysicsRayQueryParameters2D.create(global_position, global_position + step, wall_mask)
	if not get_world_2d().direct_space_state.intersect_ray(ray).is_empty():
		_end()
		return
	global_position += step
	_travelled += step.length()
	if _travelled >= max_distance:
		_end()


func _on_landed_hit(_hurtbox: Area2D) -> void:
	pierce_left -= 1
	if pierce_left < 0:
		_end()


func _end() -> void:
	if _ending:
		return
	_ending = true
	active = false
	var tween: Tween = create_tween()
	tween.tween_property(self, "modulate:a", 0.0, fade_time)
	tween.tween_callback(queue_free)
