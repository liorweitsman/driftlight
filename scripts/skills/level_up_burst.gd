class_name LevelUpBurst
extends Node2D
## The level-up celebration around the hero: a pillar of light shoots up, a sunburst of rays turns behind
## them, two rings of light sweep out along the ground, a fountain of sparks bursts out and motes keep
## rising, and the hero flashes bright (the HUD shows "LEVEL UP!" on screen). Made in code; World spawns it
## as a child of the player (so it follows them) with LevelUpBurst.spawn(player, level).

const SPARK: Texture2D = preload("res://assets/sprites/worn/_spark.png")

@export_group("Look")
## Main colour of the light (warm gold).
@export var gold: Color = Color(1.0, 0.82, 0.38)
## Colour of the bright core and the sparks' first moments.
@export var core: Color = Color(1.0, 0.98, 0.86)
## Pillar width and height (world px; the hero is about 30 px tall).
@export var pillar_size: Vector2 = Vector2(40.0, 170.0)
## Longest sunburst ray (world px).
@export var ray_length: float = 70.0
## Number of sunburst rays.
@export var ray_count: int = 14
## How far the ground rings sweep out (world px).
@export var ring_reach: float = 90.0

@export_group("Timing")
## Seconds the whole celebration lasts.
@export var life: float = 2.8
## Seconds the pillar takes to shoot up to full height.
@export var pillar_rise: float = 0.18
## Sunburst turning speed (degrees per second).
@export var ray_spin: float = 40.0
## Seconds the hero shines bright.
@export var flash_time: float = 0.5

@export_group("Sparks")
## Sparks in the first burst.
@export var burst_sparks: int = 56
## Motes that keep rising afterwards.
@export var rising_motes: int = 28
## Speed of the burst sparks (world px/s).
@export var spark_speed: float = 150.0

var level: int = 1
var _age: float = 0.0


## Starts the celebration on `hero` (any Node2D; the player in play).
static func spawn(hero: Node2D, new_level: int) -> LevelUpBurst:
	var burst := LevelUpBurst.new()
	burst.level = new_level
	burst.z_index = 6
	hero.add_child(burst)
	burst.position = Vector2(0, 10)  # at the feet
	return burst


func _ready() -> void:
	_add_sparks()
	_flash_hero()


func _process(delta: float) -> void:
	_age += delta
	if _age >= life:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var fade: float = clampf((life - _age) / (life * 0.45), 0.0, 1.0)
	# Sunburst: rays turning behind the hero, growing out then fading.
	var grow: float = ease(minf(_age / 0.4, 1.0), 0.4)
	var centre := Vector2(0, -16)
	for i: int in ray_count:
		var angle: float = deg_to_rad(_age * ray_spin) + TAU * i / ray_count
		var length: float = ray_length * grow * (1.0 if i % 2 == 0 else 0.65)
		var side: float = 0.09
		var tip: Vector2 = centre + Vector2.from_angle(angle) * length
		draw_colored_polygon(PackedVector2Array([centre, centre + Vector2.from_angle(angle - side) * length * 0.9, tip,
			centre + Vector2.from_angle(angle + side) * length * 0.9]), Color(gold, 0.3 * fade))
	# Pillar: shoots up, holds, then narrows away.
	var up: float = ease(minf(_age / pillar_rise, 1.0), 0.3)
	var narrow: float = clampf(1.0 - (_age - 0.5) / 1.2, 0.0, 1.0)
	if narrow > 0.0:
		var w: float = pillar_size.x * (0.4 + 0.6 * narrow)
		var h: float = pillar_size.y * up
		for k: int in 4:  # soft edges: wide and faint to narrow and bright
			var share: float = 1.0 - k * 0.25
			draw_rect(Rect2(-w * share * 0.5, -h, w * share, h), Color(gold if k < 2 else core, 0.16 + 0.14 * k) * Color(1, 1, 1, narrow))
	# Rings sweeping out along the ground (flattened circles), the second a little later.
	for r: int in 2:
		var t: float = (_age - r * 0.22) / 0.9
		if t <= 0.0 or t >= 1.0:
			continue
		var radius: float = ring_reach * ease(t, 0.35)
		_draw_ellipse(Vector2.ZERO, Vector2(radius, radius * 0.28), Color(core if r == 0 else gold, (1.0 - t) * 0.8),
			3.0 * (1.0 - t) + 1.0)
	# A glow on the ground under the hero.
	draw_circle(Vector2.ZERO, 22.0 * grow, Color(gold, 0.25 * fade))


func _draw_ellipse(at: Vector2, radii: Vector2, colour: Color, width: float) -> void:
	var points := PackedVector2Array()
	for i: int in 41:
		points.append(at + Vector2(cos(TAU * i / 40.0) * radii.x, sin(TAU * i / 40.0) * radii.y))
	draw_polyline(points, colour, width, true)


func _add_sparks() -> void:
	var fade := Gradient.new()
	fade.set_color(0, core)
	fade.add_point(0.35, gold)
	fade.set_color(fade.get_point_count() - 1, Color(gold, 0.0))
	var burst := _particles(burst_sparks, 1.1, fade)
	burst.one_shot = true
	burst.explosiveness = 0.92
	burst.direction = Vector2.UP
	burst.spread = 75.0
	burst.initial_velocity_min = spark_speed * 0.5
	burst.initial_velocity_max = spark_speed
	burst.gravity = Vector2(0, 160)
	burst.position = Vector2(0, -14)
	var motes := _particles(rising_motes, 1.4, fade)
	motes.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	motes.emission_rect_extents = Vector2(18, 4)
	motes.direction = Vector2.UP
	motes.spread = 10.0
	motes.initial_velocity_min = 25.0
	motes.initial_velocity_max = 55.0
	motes.gravity = Vector2.ZERO
	var stop := create_tween()  # bound to this node, so it ends with it
	stop.tween_interval(maxf(life - 1.4, 0.1))
	stop.tween_property(motes, "emitting", false, 0.0)


func _particles(amount: int, lifetime: float, fade: Gradient) -> CPUParticles2D:
	var p := CPUParticles2D.new()
	p.texture = SPARK
	p.amount = amount
	p.lifetime = lifetime
	p.scale_amount_min = 0.12
	p.scale_amount_max = 0.3
	p.color_ramp = fade
	p.local_coords = false
	add_child(p)
	p.emitting = true
	return p


func _flash_hero() -> void:
	var hero: CanvasItem = get_parent().get_node_or_null(^"Visual") as CanvasItem
	if hero == null:
		return
	var shine := hero.create_tween()
	shine.tween_method(func(v: float) -> void:
		hero.modulate = Color(v, v, 1.0 + (v - 1.0) * 0.6, hero.modulate.a), 2.2, 1.0, flash_time)
