class_name Shockwave
extends Node2D
## A wave of crystal that runs along the ground from where a boss landed. Jump over it.

## -1 runs left, 1 runs right.
@export var direction: float = 1.0
## Speed (px/s).
@export var speed: float = 170.0
## How far it runs before it fades (px).
@export var distance: float = 190.0

var _travelled: float = 0.0

@onready var _visual: Node2D = $Visual


func _ready() -> void:
	_visual.scale.x = direction


func _physics_process(delta: float) -> void:
	var step: float = speed * delta
	position.x += direction * step
	_travelled += step
	modulate.a = clampf((distance - _travelled) / 40.0, 0.0, 1.0)
	if _travelled >= distance:
		queue_free()
