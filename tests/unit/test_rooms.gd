extends GutTest
## Every room's doorways must lead somewhere real, and arrivals must land inside the room.
## Catches broken links when rooms are edited.

const ROOM_DIRS: Array[String] = ["res://scenes/levels/rope_shoals/", "res://scenes/levels/windward_isles/",
	"res://scenes/levels/windlight_meadows/", "res://scenes/levels/glass_reach/", "res://scenes/levels/deepwood/",
	"res://scenes/levels/sunfall/", "res://scenes/levels/sandsea/", "res://scenes/levels/frostpeak/",
	"res://scenes/levels/waystones/"]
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



func test_rock_tiles_follow_their_open_sides() -> void:
	assert_eq(Room.rock_atlas(Room.OPEN_UP, 0), Vector2i(1, 1), "grass top")
	assert_eq(Room.rock_atlas(Room.OPEN_UP | Room.OPEN_LEFT | Room.OPEN_DOWN | Room.OPEN_RIGHT, 0), Vector2i(7, 2))
	for v: int in 20:
		var interior: Vector2i = Room.rock_atlas(0, v)
		assert_true(interior == Vector2i(0, 1) or interior.y == 3, "interior variants only")


func test_planks_get_rope_ends() -> void:
	assert_eq(Room.plank_atlas(true, true), Vector2i(6, 0))
	assert_eq(Room.plank_atlas(false, false), Vector2i(2, 0))
	assert_true(Room.is_plank(Room.plank_atlas(true, false)))


func test_rooms_grow_scenery_and_keep_it_the_same() -> void:
	var room: Room = (load("res://scenes/levels/rope_shoals/shoals_01_landing_isle.tscn") as PackedScene).instantiate()
	add_child_autofree(room)
	var decor: Node = room.get_node_or_null("Decor")
	assert_not_null(decor, "scenery holder is created")
	assert_gt(decor.get_child_count(), 3, "some bushes, grass or vines")
	assert_eq(Room.cell_hash(Vector2i(3, 7), 1), Room.cell_hash(Vector2i(3, 7), 1), "same cell, same pick")


func test_rooms_remember_their_enemies_to_respawn_them() -> void:
	var room: Room = load("res://scenes/levels/rope_shoals/shoals_04_wind_hollow.tscn").instantiate()
	add_child_autofree(room)
	var enemies: int = room.get_node("Enemies").get_child_count()
	assert_gt(enemies, 0, "Wind Hollow has enemies")
	assert_eq(room.enemy_template_count(), enemies, "every enemy is remembered")
