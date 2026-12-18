extends GutTest
## Map looks: every map has its own backdrop, and weather styles are complete.

const FIELD_DIRS: Array[String] = ["res://scenes/levels/rope_shoals/", "res://scenes/levels/windlight_meadows/",
	"res://scenes/levels/glass_reach/", "res://scenes/levels/windward_isles/", "res://scenes/levels/deepwood/",
	"res://scenes/levels/sunfall/", "res://scenes/levels/sandsea/",
	"res://scenes/levels/frostpeak/", "res://scenes/levels/waystones/"]


func test_every_weather_style_has_a_texture_and_sane_numbers() -> void:
	for file: String in DirAccess.get_files_at("res://data/weather/"):
		var style: WeatherStyle = load("res://data/weather/" + file.trim_suffix(".remap"))
		assert_not_null(style.texture, "%s has a sprite" % file)
		assert_gt(style.amount, 0, file)
		assert_gt(style.lifetime, 0.0, file)
		assert_lte(style.speed_min, style.speed_max, file)
		assert_lte(style.scale_min, style.scale_max, file)


func test_no_two_maps_share_a_backdrop() -> void:
	var seen: Dictionary = {}
	for dir: String in FIELD_DIRS:
		for file: String in DirAccess.get_files_at(dir):
			if not file.trim_suffix(".remap").ends_with(".tscn"):
				continue
			var room: Node = (load(dir + file.trim_suffix(".remap")) as PackedScene).instantiate()
			if room.has_node("Walls"):  # indoors: the back wall covers the whole sky
				room.free()
				continue
			var backdrop: String = room.get_node("Backdrop").scene_file_path
			assert_false(seen.has(backdrop), "%s shares its backdrop with %s" % [file, seen.get(backdrop, "")])
			seen[backdrop] = file
			room.free()


func test_weather_follows_its_style() -> void:
	var weather: Weather = (load("res://scenes/levels/props/weather.tscn") as PackedScene).instantiate()
	weather.style = load("res://data/weather/rain.tres")
	add_child_autofree(weather)
	assert_true(weather.particles.emitting)
	assert_eq(weather.particles.amount, weather.style.amount)
	assert_eq(weather.z_index, weather.front_z, "rain falls in front of the world")


func _trees_in(path: String) -> int:
	var room: Room = (load(path) as PackedScene).instantiate() as Room
	add_child(room)
	var trees: Node = room.get_node_or_null("Trees")
	var count: int = trees.get_child_count() if trees != null else 0
	room.free()
	return count


func test_field_maps_grow_trees_and_towns_stay_clear() -> void:
	assert_gt(_trees_in("res://scenes/levels/windlight_meadows/meadow_01_meadow_path.tscn"), 2, "a meadow has trees")
	assert_gt(_trees_in("res://scenes/levels/glass_reach/glass_01_glimmer_path.tscn"), 1, "the Glass Wood has trees")
	assert_eq(_trees_in("res://scenes/levels/windward_isles/windlight.tscn"), 0, "Windlight keeps its buildings clear")
	assert_eq(_trees_in("res://scenes/levels/glass_reach/prism_hollow.tscn"), 0, "Prism Hollow too")
