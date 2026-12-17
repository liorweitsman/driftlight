class_name ScrollBurst
extends Control
## What you see when a scroll is read onto gear, drawn over the piece's slot. Success: a gold flash,
## rings and sparks flying out, and "Success!" rising. Failure: the scroll's paper crumbles into grey
## smoke with a crack across the slot, a shake, and "Failed" sinking. Code-drawn, so it needs no art.
## `play(slot, worked)` adds one to the slot's window and plays the sound.

const GOLD: Color = Color(1.0, 0.86, 0.4)
const SPARK: Color = Color(1.0, 0.97, 0.75)
const SMOKE: Color = Color(0.42, 0.42, 0.5)
const FAIL: Color = Color(1.0, 0.45, 0.42)

@export_group("Timing")
## How long the whole effect lasts, in seconds.
@export var duration: float = 1.3
@export_group("Look")
## How far sparks and smoke spread from the slot's centre, in layout pixels.
@export var spread: float = 90.0
## How many sparks (success) or smoke puffs (failure).
@export var particle_count: int = 14
## How far the slot shakes on a failure, in layout pixels.
@export var shake: float = 6.0

var worked: bool = true
var _time: float = 0.0
var _angles: PackedFloat32Array = []
var _speeds: PackedFloat32Array = []
var _target: Control = null
var _target_home: Vector2 = Vector2.ZERO


## Plays the effect over `slot` (a bag or equipment slot) and the matching sound.
static func play(slot: Control, success: bool) -> ScrollBurst:
	Audio.play_sfx(&"scroll_success" if success else &"scroll_fail", -2.0)
	var burst := ScrollBurst.new()
	burst.worked = success
	burst.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Drawn on the window, not the slot: the bag grid scrolls and would clip it.
	var host: Control = slot
	while host.get_parent() is Control and not host is GameWindow:
		host = host.get_parent() as Control
	host.add_child(burst)
	burst.size = slot.size
	burst.global_position = slot.global_position
	burst.pivot_offset = slot.size / 2.0
	burst._target = slot
	burst._target_home = slot.position
	return burst


func _ready() -> void:
	z_index = 50
	var rng := RandomNumberGenerator.new()
	for i: int in particle_count:
		_angles.append(TAU * i / particle_count + rng.randf_range(-0.2, 0.2))
		_speeds.append(rng.randf_range(0.6, 1.0))


func _process(delta: float) -> void:
	_time += delta
	if not worked and is_instance_valid(_target):
		var left: float = clampf(1.0 - _time / 0.45, 0.0, 1.0)
		_target.position = _target_home + Vector2(sin(_time * 70.0) * shake * left, 0)
	if _time >= duration:
		if is_instance_valid(_target):
			_target.position = _target_home
		queue_free()
		return
	queue_redraw()


## 0..1 through the effect.
func progress() -> float:
	return clampf(_time / duration, 0.0, 1.0)


func _draw() -> void:
	var centre: Vector2 = size / 2.0
	var p: float = progress()
	var fade: float = 1.0 - p
	var font: Font = get_theme_default_font()
	if worked:
		# Flash, two rings, sparks.
		var flash: float = clampf(1.0 - _time / 0.25, 0.0, 1.0)
		draw_circle(centre, size.x * 0.55, Color(GOLD, 0.55 * flash))
		for ring: int in 2:
			var r: float = size.x * 0.4 + spread * ease(clampf(p * 1.6 - ring * 0.2, 0.0, 1.0), 0.4)
			draw_arc(centre, r, 0.0, TAU, 40, Color(GOLD, 0.9 * fade), 4.0 - ring * 1.5, true)
		for i: int in _angles.size():
			var reach: float = spread * _speeds[i] * ease(p, 0.35)
			var at: Vector2 = centre + Vector2.RIGHT.rotated(_angles[i]) * (size.x * 0.3 + reach) + Vector2(0, -20.0 * p)
			var r2: float = 5.0 * fade + 1.0
			draw_colored_polygon(PackedVector2Array([at + Vector2(0, -r2 * 2), at + Vector2(r2 * 0.6, 0), at + Vector2(0, r2 * 2),
				at + Vector2(-r2 * 0.6, 0)]), Color(SPARK, fade))
			draw_colored_polygon(PackedVector2Array([at + Vector2(-r2 * 2, 0), at + Vector2(0, r2 * 0.6), at + Vector2(r2 * 2, 0),
				at + Vector2(0, -r2 * 0.6)]), Color(SPARK, fade))
		_draw_word(font, "Success!", GOLD, centre + Vector2(0, -size.y * 0.6 - 40.0 * ease(p, 0.5)), fade)
	else:
		# Crack, smoke puffs drifting up, a dark tint.
		var crack: float = clampf(_time / 0.15, 0.0, 1.0)
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.04, 0.08, 0.45 * fade))
		var points := PackedVector2Array([Vector2(size.x * 0.2, 0), Vector2(size.x * 0.45, size.y * 0.35),
			Vector2(size.x * 0.32, size.y * 0.55), Vector2(size.x * 0.6, size.y * 0.8), Vector2(size.x * 0.55, size.y)])
		var shown := PackedVector2Array()
		for i: int in points.size():
			if float(i) / (points.size() - 1) <= crack:
				shown.append(points[i])
		if shown.size() > 1:
			draw_polyline(shown, Color(0.02, 0.02, 0.04, fade), 5.0, true)
			draw_polyline(shown, Color(FAIL, 0.8 * fade), 2.0, true)
		for i: int in _angles.size():
			var reach: float = spread * 0.6 * _speeds[i] * ease(p, 0.5)
			var at: Vector2 = centre + Vector2.RIGHT.rotated(_angles[i]) * reach * Vector2(1.0, 0.5) + Vector2(0, -50.0 * p * _speeds[i])
			draw_circle(at, 8.0 + 14.0 * p * _speeds[i], Color(SMOKE, 0.55 * fade))
		_draw_word(font, "Failed", FAIL, centre + Vector2(0, -size.y * 0.6 + 16.0 * ease(p, 0.5)), fade)


func _draw_word(font: Font, text: String, colour: Color, at: Vector2, alpha: float) -> void:
	var font_size: int = 30
	var width: float = font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	var base: Vector2 = at + Vector2(-width / 2.0, 0)
	draw_string_outline(font, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 8, Color(0.03, 0.02, 0.06, alpha))
	draw_string(font, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(colour, alpha))
