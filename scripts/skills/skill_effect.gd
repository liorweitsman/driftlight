class_name SkillEffect
extends Node2D
## A short glowing effect drawn in code for a skill: a sweeping crescent (strike), a ring all
## around (wide strike), speed lines (dash) or a rising ring of light (buff). Frees itself.

enum Style { CRESCENT, RING, RUSH, AURA }

var style: Style = Style.CRESCENT
var color: Color = Color.WHITE
## Size of the area it covers (px).
var extent: Vector2 = Vector2(48, 28)
## Which way it faces (1 right, -1 left).
var direction: float = 1.0
## Seconds it lasts.
var life: float = 0.3

var _age: float = 0.0


static func spawn(parent: Node, at: Vector2, effect_style: Style, tint: Color, size: Vector2,
		facing: float, seconds: float) -> SkillEffect:
	var effect := SkillEffect.new()
	effect.style = effect_style
	effect.color = tint
	effect.extent = size
	effect.direction = facing
	effect.life = seconds
	var glow := CanvasItemMaterial.new()
	glow.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	effect.material = glow
	effect.z_index = 5
	parent.add_child(effect)
	effect.position = at
	return effect


func _process(delta: float) -> void:
	_age += delta
	if _age >= life:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var t: float = clampf(_age / life, 0.0, 1.0)
	var fade: float = 1.0 - t * t
	match style:
		Style.CRESCENT:
			_draw_crescent(t, fade)
		Style.RING:
			_draw_ring(t, fade)
		Style.RUSH:
			_draw_rush(t, fade)
		Style.AURA:
			_draw_aura(t, fade)


func _draw_crescent(t: float, fade: float) -> void:
	var radius: Vector2 = extent * 0.5
	var sweep: float = lerpf(0.35, 1.0, minf(1.0, t * 3.0))
	for layer: int in 3:
		var width: float = [7.0, 3.5, 1.4][layer]
		var tint: Color = color if layer < 2 else Color.WHITE
		tint.a = fade * [0.35, 0.8, 1.0][layer]
		var points := PackedVector2Array()
		for i: int in 21:
			var a: float = lerpf(-PI * 0.55, -PI * 0.55 + PI * 1.1 * sweep, i / 20.0)
			points.append(Vector2(cos(a) * radius.x * direction * (0.55 + 0.45 * sin(i / 20.0 * PI)),
				sin(a) * radius.y))
		draw_polyline(points, tint, width * (1.0 - t * 0.5), true)


func _draw_ring(t: float, fade: float) -> void:
	var radius: Vector2 = extent * 0.5 * lerpf(0.5, 1.05, sqrt(t))
	for k: int in 3:
		var start: float = k * TAU / 3.0 + t * 5.0
		for layer: int in 2:
			var tint: Color = color if layer == 0 else Color.WHITE
			tint.a = fade * (0.6 if layer == 0 else 0.9)
			var points := PackedVector2Array()
			for i: int in 17:
				var a: float = start + i / 16.0 * 1.6
				points.append(Vector2(cos(a) * radius.x, sin(a) * radius.y))
			draw_polyline(points, tint, (6.0 if layer == 0 else 2.0) * fade, true)


func _draw_rush(t: float, fade: float) -> void:
	for i: int in 5:
		var y: float = (i - 2) * extent.y * 0.18
		var length: float = extent.x * (0.6 + 0.4 * sin(i * 1.7 + 1.0))
		var tint: Color = color
		tint.a = fade * 0.85
		var x0: float = -direction * (length * (0.3 + t))
		draw_line(Vector2(x0, y), Vector2(x0 - direction * length, y), tint, 2.0 * fade, true)


func _draw_aura(t: float, fade: float) -> void:
	var rise: float = t * 18.0
	for layer: int in 2:
		var tint: Color = color if layer == 0 else Color.WHITE
		tint.a = fade * (0.55 if layer == 0 else 0.9)
		draw_arc(Vector2(0, -rise), extent.x * 0.5 * (0.6 + t * 0.5), 0.0, TAU, 40, tint,
			(5.0 if layer == 0 else 1.5) * fade, true)
	for i: int in 8:
		var a: float = i * TAU / 8.0 + t * 2.0
		var p: Vector2 = Vector2(cos(a) * extent.x * 0.45, -rise * (1.0 + (i % 3) * 0.4) + sin(a) * 4.0)
		var spark: Color = Color.WHITE.lerp(color, 0.4)
		spark.a = fade
		draw_circle(p, 1.4 * fade + 0.3, spark, true, -1.0, true)
