class_name WeatherStyle
extends Resource
## How one kind of map weather looks and moves (falling leaves, rain, fireflies...).
## Files live in data/weather/ and are written by tools/art/draw_weather.py.

## The particle sprite (drawn at 4x; see the scale range).
@export var texture: Texture2D
## Particles alive at once.
@export var amount: int = 20
## Seconds each particle lives.
@export var lifetime: float = 6.0
## Main direction particles start moving in.
@export var direction: Vector2 = Vector2(1, 0.4)
## Random spread around the direction (degrees).
@export var spread: float = 25.0
## Starting speed range (px/s).
@export var speed_min: float = 20.0
@export var speed_max: float = 40.0
## Downward pull range (px/s^2); negative floats upward.
@export var gravity_min: float = 6.0
@export var gravity_max: float = 12.0
## Spin range (degrees/s).
@export var spin_min: float = -90.0
@export var spin_max: float = 90.0
## Sideways wobble (px/s^2).
@export var sway: float = 20.0
## Sprite scale range.
@export var scale_min: float = 0.2
@export var scale_max: float = 0.3
## Tint and opacity.
@export var color: Color = Color.WHITE
## Drawn in front of the world (leaves, rain) or just behind it (fireflies, dust).
@export var in_front: bool = true
## Points each particle along its motion (rain streaks).
@export var align_to_motion: bool = false
## Fades in and out like a twinkle instead of only at the ends.
@export var pulse: bool = false
