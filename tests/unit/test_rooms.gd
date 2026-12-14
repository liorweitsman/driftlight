extends GutTest
## Every room's doorways must lead somewhere real, and arrivals must land inside the room.
## Catches broken links when rooms are edited.

const ROOM_DIRS: Array[String] = ["res://scenes/levels/rope_shoals/"]
const MIN_ROOM_SIZE: Vector2i = Vector2i(480, 270)


func _room_paths() -> Array[String]:
	var paths: Array[String] = []
	for dir: String in ROOM_DIRS:
		for file: String in DirAccess.get_files_at(dir):
			if file.ends_with(".tscn"):
				paths.append(dir + file)
	return paths


func _load_room(path: String) -> Room:
	var room: Room = (load(path) as PackedScene).instantiate()
	add_child_autofree(room)
	return room


func test_there_are_rooms() -> void:
	assert_gte(_room_paths().size(), 6, "Rope Shoals has 6 to 8 rooms")


func test_rooms_fill_the_screen() -> void:
	for path: String in _room_paths():
		var bounds: Rect2i = _load_room(path).get_bounds()
		assert_true(bounds.size.x >= MIN_ROOM_SIZE.x and bounds.size.y >= MIN_ROOM_SIZE.y, "%s is at least one screen (%s)" % [path, bounds.size])


func test_every_exit_leads_to_a_matching_exit() -> void:
	for path: String in _room_paths():
		var room: Room = _load_room(path)
		for exit: RoomExit in room.get_exits():
			var label: String = "%s exit %s" % [path.get_file(), exit.exit_id]
			assert_true(ResourceLoader.exists(exit.target_room), label + " → target room exists")
			if not ResourceLoader.exists(exit.target_room):
				continue
			var target: Room = _load_room(exit.target_room)
			var arrival: RoomExit = target.find_exit(exit.target_exit)
			assert_not_null(arrival, label + " → matching exit exists")
			if arrival == null:
				continue
			assert_eq(arrival.target_room, path, label + " → leads back here")
			assert_true(Rect2(target.get_bounds()).has_point(arrival.get_arrival_position()), label + " → arrival is inside the room")

