class_name ImpactBurst
extends Node2D
## A hit spark drawn in code where a blow lands: a bright flash, a star of streaks flying out and a
## thin ring. Bigger, with more streaks, for critical hits. Frees itself.

var color: Color = Color(1.0, 0.85, 0.45)
## Overall size (1 = a normal hit, about 14 px across).
var size_scale: float = 1.0
## Seconds it lasts.
var life: float = 0.22
var _age: float = 0.0
var _rays: Array[Vector2] = []


static func spawn(parent: Node, at: Vector2, tint: Color, scale_by: float = 1.0, seconds: float = 0.22) -> ImpactBurst:
	if parent == null:
		return null
	var burst := ImpactBurst.new()
	burst.color = tint
	burst.size_scale = scale_by
	burst.life = seconds
	var glow := CanvasItemMaterial.new()
	glow.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	burst.material = glow
	burst.z_index = 6
	var count: int = 6 if scale_by < 1.3 else 9
	var turn: float = randf() * TAU
	for i: int in count:
		var angle: float = turn + TAU * i / count + randf_range(-0.25, 0.25)
		burst._rays.append(Vector2.from_angle(angle) * randf_range(0.7, 1.15))
	parent.add_child(burst)
	burst.global_position = at
	return burst


func _process(delta: float) -> void:
	_age += delta
	if _age >= life:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var t: float = clampf(_age / life, 0.0, 1.0)
	var fade: float = 1.0 - t
	var reach: float = 9.0 * size_scale
	if t < 0.35:  # the flash
		var flash: float = 1.0 - t / 0.35
		draw_circle(Vector2.ZERO, reach * 0.55 * (0.6 + flash * 0.6), Color(1, 1, 1, 0.85 * flash))
	for ray: Vector2 in _rays:
		var tip: Vector2 = ray * reach * (0.45 + t * 0.9)
		var tail: Vector2 = ray * reach * (0.15 + t * 0.75)
		draw_line(tail, tip, Color(color, fade), maxf(2.2 * size_scale * fade, 0.6))
	draw_arc(Vector2.ZERO, reach * (0.3 + t * 0.9), 0.0, TAU, 24, Color(color, 0.7 * fade), 1.2 * size_scale)
