class_name Weather
extends Node2D
## A map's weather: particles (leaves, petals, rain, fireflies...) that fill the view wherever the
## camera goes. The look and motion come from a WeatherStyle (data/weather/*.tres).

## What falls or floats here (none = no weather).
@export var style: WeatherStyle:
	set(value):
		style = value
		if is_node_ready():
			_build()
## Size of the area particles appear in around the camera centre (px); a little bigger than the view.
@export var area: Vector2 = Vector2(620, 380)
## Layer when drawn in front of the world, and when drawn just behind it.
@export var front_z: int = 6
@export var back_z: int = -20

var particles := CPUParticles2D.new()


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # follows the camera every frame
	add_child(particles)
	_build()


func _build() -> void:
	particles.emitting = style != null
	if style == null:
		return
	particles.texture = style.texture
	particles.amount = style.amount
	particles.lifetime = style.lifetime
	particles.preprocess = style.lifetime
	particles.local_coords = false
	particles.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	particles.emission_rect_extents = area * 0.5
	particles.direction = style.direction.normalized()
	particles.spread = style.spread
	particles.initial_velocity_min = style.speed_min
	particles.initial_velocity_max = style.speed_max
	particles.gravity = Vector2(0, (style.gravity_min + style.gravity_max) * 0.5)
	particles.linear_accel_min = style.gravity_min - particles.gravity.y
	particles.linear_accel_max = style.gravity_max - particles.gravity.y
	particles.tangential_accel_min = -style.sway
	particles.tangential_accel_max = style.sway
	particles.angular_velocity_min = style.spin_min
	particles.angular_velocity_max = style.spin_max
	particles.angle_min = 0.0 if style.align_to_motion else -180.0
	particles.angle_max = 0.0 if style.align_to_motion else 180.0
	particles.particle_flag_align_y = style.align_to_motion
	particles.scale_amount_min = style.scale_min
	particles.scale_amount_max = style.scale_max
	particles.color = style.color
	particles.color_ramp = _fade(style.pulse)
	z_index = front_z if style.in_front else back_z


## Fades each particle in and out; a twinkle fades in and out twice.
static func _fade(pulse: bool) -> Gradient:
	var ramp := Gradient.new()
	ramp.offsets = PackedFloat32Array([0.0, 0.15, 0.85, 1.0])
	ramp.colors = PackedColorArray([Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)])
	if pulse:
		ramp.offsets = PackedFloat32Array([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
		ramp.colors = PackedColorArray([Color(1, 1, 1, 0), Color.WHITE, Color(1, 1, 1, 0.3), Color.WHITE,
			Color(1, 1, 1, 0.6), Color(1, 1, 1, 0)])
	return ramp


func _process(_delta: float) -> void:
	var camera: Camera2D = get_viewport().get_camera_2d()
	if camera != null:
		global_position = camera.get_screen_center_position()
