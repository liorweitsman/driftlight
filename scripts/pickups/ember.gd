class_name Ember
extends CharacterBody2D
## An ember (the game's money). Pops out of defeated enemies, lands, and is collected on touch.

const SCENE_PATH: String = "res://scenes/pickups/ember.tscn"

## Embers added when collected.
@export var value: int = 1
## Downward acceleration (px/s²).
@export var gravity: float = 700.0
## Seconds before it can be collected, so it visibly pops out first.
@export var collect_delay: float = 0.3
## Horizontal speed lost per second while on the ground (px/s²).
@export var ground_friction: float = 400.0

var _age: float = 0.0

@onready var _collector: Area2D = $Collector


## Spawns `count` embers under `parent` that burst out from `at_position` (global).
static func burst(parent: Node, at_position: Vector2, count: int) -> void:
	var scene: PackedScene = load(SCENE_PATH)
	for i: int in count:
		var ember: Ember = scene.instantiate()
		ember.velocity = Vector2(randf_range(-70.0, 70.0), randf_range(-190.0, -120.0))
		parent.add_child.call_deferred(ember)
		ember.set_deferred("global_position", at_position)


func _physics_process(delta: float) -> void:
	_age += delta
	velocity.y += gravity * delta
	if is_on_floor():
		velocity.x = move_toward(velocity.x, 0.0, ground_friction * delta)
	move_and_slide()
	if _age >= collect_delay:
		for body: Node2D in _collector.get_overlapping_bodies():
			if body is Player:
				GameState.add_embers(value)
				Audio.play_sfx(&"ember", -6.0)
				queue_free()
				return
