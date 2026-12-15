class_name FallingShard
extends Node2D
## A crystal shard dropped by a boss: first a glint shows where it will fall, then it drops and
## hurts whoever it hits. It shatters when it reaches the ground.

## Seconds before it starts glinting (so a rain of shards falls one after another).
@export var delay: float = 0.0
## Seconds the warning glint shows before it falls.
@export var warning_time: float = 0.6
## Falling speed it accelerates to (px/s).
@export var fall_speed: float = 320.0
## Downward acceleration (px/s²).
@export var gravity: float = 1200.0
## Seconds before it disappears even if it never hits anything.
@export var lifetime: float = 3.0

var _age: float = 0.0
var _speed: float = 0.0

@onready var _shard: Node2D = $Shard
@onready var _glint: Node2D = $Glint
@onready var _hitbox: Hitbox = $Shard/Hitbox
@onready var _ground_ray: RayCast2D = $Shard/GroundRay


func _ready() -> void:
	_shard.visible = false
	_hitbox.active = false
	_glint.visible = false


func _physics_process(delta: float) -> void:
	_age += delta
	if _age < delay:
		return
	var since: float = _age - delay
	if since < warning_time:
		_glint.visible = true
		_glint.modulate.a = 0.5 + 0.5 * sin(since * 30.0)
		return
	_glint.visible = false
	_shard.visible = true
	_hitbox.active = true
	_speed = minf(_speed + gravity * delta, fall_speed)
	_shard.position.y += _speed * delta
	if _ground_ray.is_colliding() or since > lifetime:
		queue_free()
