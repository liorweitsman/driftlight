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


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func get_arrival_position() -> Vector2:
	return global_position + arrival_offset


func _on_body_entered(body: Node2D) -> void:
	if body is Player:
		player_entered.emit(self)
