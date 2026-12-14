class_name Player
extends CharacterBody2D
## The player character, Pell. Handles running and jumping.

@export_group("Run")
## Top horizontal speed, in pixels per second.
@export var run_speed: float = 120.0
## How fast we reach run_speed on the ground (px/s²).
@export var ground_acceleration: float = 900.0
## How fast we stop on the ground when no direction is held (px/s²).
@export var ground_deceleration: float = 1400.0
## Steering strength while in the air (px/s²).
@export var air_acceleration: float = 700.0

@export_group("Jump")
## Upward speed at the start of a jump (px/s). Full jump height ≈ jump_speed² / (2 × gravity).
@export var jump_speed: float = 330.0
## Downward acceleration while rising (px/s²).
@export var gravity: float = 900.0
## Gravity is multiplied by this while falling, so jumps feel snappy instead of floaty (×).
@export var fall_gravity_multiplier: float = 1.6
## When jump is released while still rising, upward speed is multiplied by this (0–1).
## Lower = shorter hops on a tap.
@export var jump_cut_multiplier: float = 0.45
## Cap on falling speed (px/s).
@export var max_fall_speed: float = 420.0
## Seconds after leaving a ledge during which a jump still works.
@export var coyote_time: float = 0.1
## Seconds a jump press is remembered before landing.
@export var jump_buffer_time: float = 0.12

var facing: float = 1.0

var _coyote_left: float = 0.0
var _jump_buffer_left: float = 0.0


func _physics_process(delta: float) -> void:
	var input_dir: float = Input.get_axis("move_left", "move_right")
	if not is_zero_approx(input_dir):
		facing = signf(input_dir)
	velocity.x = next_horizontal_velocity(velocity.x, input_dir, is_on_floor(), delta)
	_update_jump(delta)
	velocity.y = next_vertical_velocity(velocity.y, delta)
	move_and_slide()


func _update_jump(delta: float) -> void:
	_coyote_left = coyote_time if is_on_floor() else tick_timer(_coyote_left, delta)
	if Input.is_action_just_pressed("jump"):
		_jump_buffer_left = jump_buffer_time
	else:
		_jump_buffer_left = tick_timer(_jump_buffer_left, delta)

	if should_jump(_jump_buffer_left, _coyote_left):
		velocity.y = -jump_speed
		_jump_buffer_left = 0.0
		_coyote_left = 0.0
	elif Input.is_action_just_released("jump"):
		velocity.y = cut_jump(velocity.y)


## Returns the new horizontal velocity after one physics step.
func next_horizontal_velocity(current: float, input_dir: float, on_floor: bool, delta: float) -> float:
	var target: float = input_dir * run_speed
	var rate: float
	if not on_floor:
		rate = air_acceleration
	elif is_zero_approx(input_dir):
		rate = ground_deceleration
	else:
		rate = ground_acceleration
	return move_toward(current, target, rate * delta)


## Returns the new vertical velocity after gravity for one physics step.
func next_vertical_velocity(current: float, delta: float) -> float:
	var applied_gravity: float = gravity if current < 0.0 else gravity * fall_gravity_multiplier
	return minf(current + applied_gravity * delta, max_fall_speed)


## Upward speed after jump is released early. Falling speed is left alone.
func cut_jump(vertical_velocity: float) -> float:
	return vertical_velocity * jump_cut_multiplier if vertical_velocity < 0.0 else vertical_velocity


## True when a buffered jump press meets a moment when jumping is allowed.
func should_jump(jump_buffer_left: float, coyote_left: float) -> bool:
	return jump_buffer_left > 0.0 and coyote_left > 0.0


## Counts a timer down by delta, never below zero.
func tick_timer(time_left: float, delta: float) -> float:
	return maxf(time_left - delta, 0.0)
