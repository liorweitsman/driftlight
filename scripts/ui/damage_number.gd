class_name DamageNumber
extends Node2D
## A number that floats up and fades out where a hit landed.

const SCENE_PATH: String = "res://scenes/ui/damage_number.tscn"

## How far the number rises (px).
@export var rise_distance: float = 14.0
## How long it stays on screen (seconds).
@export var lifetime: float = 0.7
## Size it pops in at before settling to normal size (1 = no pop).
@export var pop_scale: float = 1.6
## Seconds the pop takes to settle.
@export var pop_time: float = 0.12
## Most it drifts sideways as it rises (px), so numbers from quick hits fan out instead of stacking.
@export var drift: float = 7.0
## Most it tilts as it pops (radians).
@export var pop_tilt: float = 0.18

@onready var _label: Label = $Label


## Creates a damage number under `parent` at `at_position` (global). `size` 1.4 or so makes
## it stand out (critical hits).
static func spawn(parent: Node, at_position: Vector2, amount: int, color: Color = Color.WHITE, size: float = 1.0) -> void:
	var number: DamageNumber = (load(SCENE_PATH) as PackedScene).instantiate()
	parent.add_child(number)
	number.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # floats up every frame
	number.global_position = at_position
	number.scale = Vector2.ONE * size
	number.show_amount(amount, color)


func show_amount(amount: int, color: Color) -> void:
	_label.text = Fmt.num(amount)
	_label.modulate = color
	_label.scale = Vector2.ONE * pop_scale
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(_label, "scale", Vector2.ONE, pop_time).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_property(self, "position:y", position.y - rise_distance, lifetime).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(self, "position:x", position.x + randf_range(-drift, drift), lifetime).set_ease(Tween.EASE_OUT)
	_label.pivot_offset = _label.size / 2.0
	_label.rotation = randf_range(-pop_tilt, pop_tilt)
	tween.tween_property(_label, "rotation", 0.0, pop_time * 2.0).set_ease(Tween.EASE_OUT)
	tween.tween_property(self, "modulate:a", 0.0, lifetime).set_delay(lifetime * 0.5)
	tween.chain().tween_callback(queue_free)
