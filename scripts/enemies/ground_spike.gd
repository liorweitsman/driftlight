class_name GroundSpike
extends Node2D
## Something a boss makes burst out of the ground (roots, sand, ice): first a glow on the ground
## shows where, then it shoots up, stays a moment and sinks back. Stand clear of the glow.

## Seconds before the warning starts (so a row of spikes comes up one after another).
@export var delay: float = 0.0
## Seconds the warning glow shows.
@export var warning_time: float = 0.7
## Seconds it takes to shoot up.
@export var rise_time: float = 0.12
## Seconds it stays up.
@export var hold_time: float = 0.45
## Seconds it takes to sink back.
@export var sink_time: float = 0.25

var _age: float = 0.0

@onready var _warning: Node2D = $Warning
@onready var _spike: Node2D = $Spike
@onready var _hitbox: Hitbox = $Spike/Hitbox


func _ready() -> void:
	_warning.visible = false
	_spike.scale.y = 0.0
	_hitbox.active = false


## How far up it is (0 hidden, 1 fully up) `since` seconds after the warning ended.
static func height_at(since: float, rise: float, hold: float, sink: float) -> float:
	if since < 0.0:
		return 0.0
	if since < rise:
		return since / rise
	if since < rise + hold:
		return 1.0
	return clampf(1.0 - (since - rise - hold) / sink, 0.0, 1.0)


func _physics_process(delta: float) -> void:
	_age += delta
	var since: float = _age - delay
	_warning.visible = since >= 0.0 and since < warning_time
	if _warning.visible:
		_warning.modulate.a = 0.45 + 0.45 * sin(since * 24.0)
	var up: float = height_at(since - warning_time, rise_time, hold_time, sink_time)
	_spike.scale.y = up
	_hitbox.active = up > 0.4 and since - warning_time < rise_time + hold_time
	if since > warning_time + rise_time + hold_time + sink_time:
		queue_free()
