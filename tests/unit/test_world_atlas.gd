extends GutTest
## The world map's atlas lists every room, pins sit on the painted map, and paths only join
## listed rooms.

const ROOM_DIRS: Array[String] = ["res://scenes/levels/rope_shoals/", "res://scenes/levels/windward_isles/",
	"res://scenes/levels/windlight_meadows/", "res://scenes/levels/glass_reach/", "res://scenes/levels/deepwood/",
	"res://scenes/levels/sunfall/", "res://scenes/levels/sandsea/", "res://scenes/levels/frostpeak/",
	"res://scenes/levels/waystones/"]


func test_every_room_is_on_the_world_map() -> void:
	for dir: String in ROOM_DIRS:
		for file: String in DirAccess.get_files_at(dir):
			if file.ends_with(".tscn"):
				assert_false(WorldAtlas.find_map(dir + file).is_empty(), "%s is in WorldAtlas" % file)


func test_every_listed_map_exists_and_its_pin_is_on_the_map() -> void:
	var paths: Array[String] = []
	for map: Dictionary in WorldAtlas.all_maps():
		assert_true(ResourceLoader.exists(map["path"]), map["path"])
		assert_true(Rect2(0, 0, 1440, 720).has_point(map["at"]), "%s pin on the map" % map["name"])
		assert_false(map["path"] in paths, "%s listed once" % map["name"])
		paths.append(map["path"])


func test_paths_join_listed_rooms() -> void:
	var links: Array[Array] = WorldAtlas.links()
	assert_gt(links.size(), 5)
	for link: Array in links:
		assert_false(WorldAtlas.find_map(link[1]).is_empty(), "%s leads to a listed room" % link[0])


func test_visited_rooms_are_saved() -> void:
	var state: Node = (load("res://scripts/systems/game_state.gd") as GDScript).new()
	add_child_autofree(state)
	state.mark_visited("res://scenes/levels/windward_isles/windlight.tscn")
	state.mark_visited("res://scenes/levels/windward_isles/windlight.tscn")
	assert_eq(state.visited_rooms.size(), 1)
	var data: Dictionary = state.to_dict()
	state.reset()
	state.from_dict(data)
	assert_eq(state.visited_rooms, ["res://scenes/levels/windward_isles/windlight.tscn"])
