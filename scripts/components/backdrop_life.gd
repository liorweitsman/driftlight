class_name BackdropLife
extends Node
## Brings a room's painted backdrop to life (World adds one to every room it loads, `attach`):
## cloud and fog layers drift on the wind, foliage strips sway (Sway), a few motes of light float
## through the air between the backdrop and the ground, and the light slowly warms and cools.
## It only touches the backdrop's Parallax2D layers by name, so every region's backdrop gets it.

@export_group("Drift")
## Sideways drift of each layer, by layer name, in px per second (negative = to the left).
@export var drift: Dictionary[StringName, float] = {&"FarClouds": -3.0, &"NearClouds": -7.0, &"Fog": -4.0}
@export_group("Sway")
## Layers whose painted plants sway, and how far their tops move, in texture px.
@export var sway: Dictionary[StringName, float] = {&"Foliage": 5.0, &"Foreground": 4.0}
## Sways per second of the backdrop strips.
@export var sway_speed: float = 0.25
## Whole waves across each strip (so neighbouring repeats meet).
@export var sway_waves: float = 4.0
@export_group("Motes")
## How many motes of light float in view at once.
@export var mote_count: int = 26
## How long one mote lives, in seconds.
@export var mote_life: float = 9.0
## Their colour (alpha = how bright at their brightest).
@export var mote_color: Color = Color(1.0, 0.96, 0.8, 0.55)
## Their size across, in world px (smallest and largest).
@export var mote_size: Vector2 = Vector2(1.5, 3.2)
## How fast they wander, in world px per second.
@export var mote_speed: float = 4.0
## Draw order: behind the terrain, in front of the far backdrop.
@export var mote_z: int = -21
@export_group("Light")
## How long one slow warm-and-cool cycle of the light takes, in seconds.
@export var light_period: float = 38.0
## The warm end of the cycle (multiplies the backdrop's colours).
@export var warm_light: Color = Color(1.05, 1.0, 0.92)
## The cool end of the cycle.
@export var cool_light: Color = Color(0.94, 0.97, 1.04)
@export_group("")

## The motes' picture size, in px.
const DOT_SIZE: int = 8

var backdrop: Node2D = null
var _motes: CPUParticles2D = null
var _time: float = 0.0


## Adds life to `room`'s backdrop (the node holding its Parallax2D layers). Returns null if it has none.
static func attach(room: Node) -> BackdropLife:
	var sky: Node = room.find_child("Sky", true, false)
	var holder: Node2D = sky.get_parent() as Node2D if sky != null else null
	if holder == null:
		for node: Node in room.find_children("*", "Parallax2D", true, false):
			holder = node.get_parent() as Node2D
			break
	if holder == null:
		return null
	var life := BackdropLife.new()
	life.name = "BackdropLife"
	life.backdrop = holder
	holder.add_child(life)
	return life


func _ready() -> void:
	for node: Node in backdrop.find_children("*", "Parallax2D", true, false):
		var layer: Parallax2D = node as Parallax2D
		if drift.has(StringName(layer.name)) and layer.repeat_size.x > 0.0:
			layer.autoscroll = Vector2(drift[StringName(layer.name)], 0.0)
		if sway.has(StringName(layer.name)):
			for child: Node in layer.get_children():
				var sprite: Sprite2D = child as Sprite2D
				if sprite != null and sprite.material == null:
					sprite.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
					sprite.material = Sway.strip_material(sway[StringName(layer.name)], sway_speed, sway_waves)
	_add_motes()


func _add_motes() -> void:
	if mote_count <= 0:
		return
	_motes = CPUParticles2D.new()
	_motes.name = "Motes"
	_motes.amount = mote_count
	_motes.lifetime = mote_life
	_motes.preprocess = mote_life
	_motes.local_coords = false
	_motes.z_index = mote_z
	_motes.z_as_relative = false
	_motes.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_motes.emission_rect_extents = Vector2(300.0, 170.0)
	_motes.direction = Vector2(-1.0, -0.4)
	_motes.spread = 60.0
	_motes.gravity = Vector2.ZERO
	_motes.initial_velocity_min = mote_speed * 0.4
	_motes.initial_velocity_max = mote_speed
	_motes.scale_amount_min = mote_size.x / DOT_SIZE
	_motes.scale_amount_max = mote_size.y / DOT_SIZE
	_motes.texture = _dot()
	var fade := Gradient.new()
	fade.set_color(0, Color(mote_color, 0.0))
	fade.set_color(1, Color(mote_color, 0.0))
	fade.add_point(0.3, mote_color)
	fade.add_point(0.7, mote_color)
	_motes.color_ramp = fade
	_motes.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_motes)


## A small soft round dot, DOT_SIZE px across at scale 1.
static func _dot() -> Texture2D:
	var texture := GradientTexture2D.new()
	texture.width = DOT_SIZE
	texture.height = DOT_SIZE
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	var soft := Gradient.new()
	soft.set_color(0, Color.WHITE)
	soft.set_color(1, Color(1, 1, 1, 0))
	texture.gradient = soft
	return texture


## The light's colour `seconds` into the cycle (warm, through white, to cool and back).
func light_at(seconds: float) -> Color:
	var wave: float = sin(seconds / maxf(light_period, 0.01) * TAU) * 0.5 + 0.5
	return cool_light.lerp(warm_light, wave)


func _process(delta: float) -> void:
	_time += delta
	backdrop.modulate = light_at(_time)
	if _motes != null:
		var camera: Camera2D = get_viewport().get_camera_2d()
		if camera != null:
			_motes.global_position = camera.get_screen_center_position()
