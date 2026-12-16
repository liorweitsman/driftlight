extends GutTest
## Big maps: treasure chests open once and are remembered, hidden passages have no collision,
## and the Waystone Crossroads' stones stay dark until you've reached their place on foot.

const CHEST_SCENE: PackedScene = preload("res://scenes/levels/props/chest.tscn")
const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const CROSSROADS: String = "res://scenes/levels/waystones/waystone_crossroads.tscn"
const BIG_MAPS: Array[String] = ["res://scenes/levels/windlight_meadows/meadow_07_gullwing_heights.tscn",
	"res://scenes/levels/deepwood/deep_07_rootdeep_tangle.tscn",
	"res://scenes/levels/sandsea/sand_07_sunken_caravan.tscn"]
## Towns with a waystone to the Crossroads.
const TOWNS: Array[String] = ["res://scenes/levels/windward_isles/windlight.tscn",
	"res://scenes/levels/glass_reach/prism_hollow.tscn", "res://scenes/levels/deepwood/mossbell.tscn",
	"res://scenes/levels/sunfall/coralcove.tscn", "res://scenes/levels/sandsea/dunehaven.tscn",
	"res://scenes/levels/frostpeak/hollowfrost.tscn"]

var _saved: Dictionary = {}


func before_each() -> void:
	_saved = GameState.to_dict()
	GameState.progress_enabled = false


func after_each() -> void:
	GameState.from_dict(_saved)
	GameState.progress_enabled = true


func _rooms(paths: Array[String]) -> Array[Node]:
	var rooms: Array[Node] = []
	for path: String in paths:
		var room: Node = (load(path) as PackedScene).instantiate()
		autofree(room)
		rooms.append(room)
	return rooms


func test_every_big_map_has_chests_and_secrets() -> void:
	for room: Node in _rooms(BIG_MAPS):
		var chests: Node = room.get_node_or_null("Chests")
		assert_not_null(chests, "%s has chests" % room.name)
		if chests == null:
			continue
		assert_gte(chests.get_child_count(), 3, "%s has at least 3 chests" % room.name)
		var secret: TileMapLayer = room.get_node_or_null("Secret")
		assert_not_null(secret, "%s has a hidden passage" % room.name)


func test_chests_hold_real_things_and_sit_on_ground() -> void:
	for room: Node in _rooms(BIG_MAPS):
		var tiles: TileMapLayer = room.get_node("Tiles")
		var ids: Dictionary = {}
		for chest: Chest in room.get_node("Chests").get_children():
			assert_false(ids.has(chest.chest_id), "%s: chest %s is named once" % [room.name, chest.chest_id])
			ids[chest.chest_id] = true
			for id: StringName in chest.items:
				assert_not_null(ItemData.find(id), "%s: chest %s holds %s, which exists" % [room.name, chest.chest_id, id])
			var below: Vector2i = tiles.local_to_map(chest.position + Vector2(0, 4))
			assert_ne(tiles.get_cell_source_id(below), -1, "%s: chest %s stands on ground or a plank" % [room.name, chest.chest_id])


func test_hidden_passages_have_no_collision_and_no_solid_rock() -> void:
	for room: Node in _rooms(BIG_MAPS):
		var secret: TileMapLayer = room.get_node("Secret")
		var tiles: TileMapLayer = room.get_node("Tiles")
		assert_false(secret.collision_enabled, "%s: you walk through fake rock" % room.name)
		assert_false(secret.visible, "%s: the data layer is not drawn (Room paints it)" % room.name)
		for cell: Vector2i in secret.get_used_cells():
			assert_eq(tiles.get_cell_source_id(cell), -1, "%s: %s is hollow behind the fake rock" % [room.name, cell])


func test_a_chest_opens_once_and_the_save_remembers_it() -> void:
	var chest: Chest = CHEST_SCENE.instantiate()
	chest.chest_id = &"test_chest"
	chest.embers = 250
	chest.items.assign([&"date_cake"])
	chest.counts.assign([3])
	add_child_autofree(chest)
	var embers: int = GameState.embers
	assert_false(chest.is_open())
	chest.open()
	assert_true(chest.is_open())
	assert_eq(GameState.embers, embers + 250)
	chest.open()
	assert_eq(GameState.embers, embers + 250, "a chest gives its treasure only once")
	var loaded: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(loaded)
	loaded.from_dict(GameState.to_dict())
	assert_gt(loaded.progress.count(Chest.counter_name("", &"test_chest")), 0, "the opened chest is saved")


func test_waystones_stay_dark_until_you_have_been_there() -> void:
	var crossroads: Node = _rooms([CROSSROADS])[0]
	var stones: Array[Portal] = []
	for child: Node in crossroads.get_node("Exits").get_children():
		if child is Portal and child.needs_visit:
			stones.append(child)
	assert_eq(stones.size(), 9, "one waystone per town and big map")
	GameState.visited_rooms.clear()
	for stone: Portal in stones:
		assert_false(stone.is_open(), "%s is dark before you've walked there" % stone.name)
	GameState.visited_rooms.append(stones[0].target_room)
	assert_true(stones[0].is_open(), "it lights up once you've been there")


func test_every_town_has_a_waystone_to_the_crossroads() -> void:
	for town: Node in _rooms(TOWNS):
		var found: bool = false
		for child: Node in town.get_node("Exits").get_children():
			if child is Portal and child.target_room == CROSSROADS:
				found = true
				assert_false(child.needs_visit, "%s's waystone to the hub always works" % town.name)
		assert_true(found, "%s has a waystone to the Crossroads" % town.name)
