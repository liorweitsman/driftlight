class_name DustPuff
extends Node2D
## A little cloud of dust kicked up at the feet (steps, take-offs, landings), drawn in code: a few
## soft puffs that drift out sideways, rise a little and fade. Frees itself.

var color: Color = Color(0.95, 0.92, 0.85, 0.85)
## Overall size (1 = a running step).
var size_scale: float = 1.0
## Which way the puffs drift: 0 both ways, 1 right, -1 left.
var drift: float = 0.0
var life: float = 0.4
var _age: float = 0.0
var _puffs: Array[Vector3] = []  # x direction, rise, size


static func spawn(parent: Node, at: Vector2, scale_by: float = 1.0, drift_dir: float = 0.0, tint: Color = Color(0.95, 0.92, 0.85, 0.85)) -> DustPuff:
	if parent == null:
		return null
	var puff := DustPuff.new()
	puff.size_scale = scale_by
	puff.drift = drift_dir
	puff.color = tint
	puff.life = 0.3 + 0.15 * scale_by
	puff.z_index = 2
	var count: int = 3 if scale_by < 1.2 else 5
	for i: int in count:
		var side: float = drift_dir if drift_dir != 0.0 else (-1.0 if i % 2 == 0 else 1.0)
		puff._puffs.append(Vector3(side * randf_range(0.4, 1.0), randf_range(0.3, 1.0), randf_range(0.7, 1.2)))
	parent.add_child(puff)
	puff.global_position = at
	return puff


func _process(delta: float) -> void:
	_age += delta
	if _age >= life:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var t: float = clampf(_age / life, 0.0, 1.0)
	var ease_out: float = 1.0 - (1.0 - t) * (1.0 - t)
	for p: Vector3 in _puffs:
		var at := Vector2(p.x * 9.0 * size_scale * ease_out, -p.y * 4.0 * size_scale * ease_out - 1.0)
		var radius: float = (1.5 + 2.6 * ease_out) * p.z * size_scale
		draw_circle(at, radius, Color(color, color.a * (1.0 - t)))
