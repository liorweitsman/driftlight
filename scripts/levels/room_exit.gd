class_name RoomExit
extends Area2D
## A doorway at a room's edge. Touching it takes the player to `target_exit` in `target_room`.

signal player_entered(exit: RoomExit)

## This doorway's name, so other rooms can lead here.
@export var exit_id: StringName = &"a"
## The room this doorway leads to.
@export_file("*.tscn") var target_room: String = ""
## The doorway in the target room where the player arrives.
@export var target_exit: StringName = &"a"
## Where the player appears when arriving through this doorway, relative to it (px).
@export var arrival_offset: Vector2 = Vector2(32, 0)


## A player pushed into the doorway by a hit: held at the door until they walk through themselves.
var _held: Player = null


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(func(body: Node2D) -> void:
		if body == _held:
			_held = null)


func _physics_process(_delta: float) -> void:
	if _held == null:
		return
	if _held.is_knocked_back():
		if is_outward(_held.velocity.x):
			_held.velocity.x = 0.0  # the doorway stops the knock-back like a wall
		return
	if is_outward(_held.velocity.x):
		var player: Player = _held
		_held = null
		player_entered.emit(self)


func get_arrival_position() -> Vector2:
	return global_position + arrival_offset


## True if moving at `speed_x` (px/s) heads out of the room through this doorway.
func is_outward(speed_x: float) -> bool:
	return speed_x != 0.0 and (arrival_offset.x == 0.0 or signf(speed_x) == -signf(arrival_offset.x))


func _on_body_entered(body: Node2D) -> void:
	if not body is Player:
		return
	if (body as Player).is_knocked_back():
		_held = body  # a hit never pushes you through a doorway
		return
	player_entered.emit(self)
