class_name Player
extends CharacterBody2D
## Placeholder player for Milestone 0: runs left/right and jumps.
## Variable jump height, coyote time and jump buffer come in Milestone 1.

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
## Upward speed at the start of a jump (px/s). Jump height ≈ jump_speed² / (2 × gravity).
@export var jump_speed: float = 320.0
## Downward acceleration (px/s²).
@export var gravity: float = 800.0
## Cap on falling speed (px/s).
@export var max_fall_speed: float = 420.0


func _physics_process(delta: float) -> void:
	var input_dir: float = Input.get_axis("move_left", "move_right")
	velocity.x = next_horizontal_velocity(velocity.x, input_dir, is_on_floor(), delta)

	if not is_on_floor():
		velocity.y = minf(velocity.y + gravity * delta, max_fall_speed)
	elif Input.is_action_just_pressed("jump"):
		velocity.y = -jump_speed

	move_and_slide()


## Returns the new horizontal velocity after one physics step.
## Kept separate from input so it can be unit tested.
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
