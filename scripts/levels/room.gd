class_name Room
extends Node2D
## One room of the world. The World scene loads rooms and moves the player between them
## through their RoomExits. The room's size (for the camera) comes from its painted tiles.

## Name shown briefly when you enter.
@export var room_title: String = ""
## Region name shown with the title.
@export var area_name: String = "Rope Shoals"
## The area's music. Rooms of one area share a track, so it keeps playing between them.
@export var music: AudioStream

@onready var tiles: TileMapLayer = $Tiles


## The room's rectangle in pixels, used to stop the camera at its edges.
func get_bounds() -> Rect2i:
	var used: Rect2i = tiles.get_used_rect()
	var tile_size: Vector2i = tiles.tile_set.tile_size
	return Rect2i(used.position * tile_size, used.size * tile_size)


func get_exits() -> Array[RoomExit]:
	var exits: Array[RoomExit] = []
	for node: Node in find_children("*", "Area2D", true, false):
		if node is RoomExit:
			exits.append(node)
	return exits


func find_exit(exit_id: StringName) -> RoomExit:
	for exit: RoomExit in get_exits():
		if exit.exit_id == exit_id:
			return exit
	return null


## Where a new game starts in this room (a Marker2D named PlayerStart), or the room's center.
func get_player_start() -> Vector2:
	var marker: Marker2D = get_node_or_null("PlayerStart")
	return marker.global_position if marker != null else Vector2(get_bounds().get_center())
