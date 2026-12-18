extends GutTest
## The Waystone Crossroads capital: storage keeper, townspeople with titles and speech bubbles, doors into
## buildings, birds in the sky, and old saved spots from the smaller hub set down safely.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const HUB: String = "res://scenes/levels/waystones/waystone_crossroads.tscn"
const INSIDES: Array[String] = ["res://scenes/levels/waystones/inside_gilded_kite.tscn",
	"res://scenes/levels/waystones/inside_guild_hall.tscn", "res://scenes/levels/waystones/inside_market_hall.tscn"]
## Who must live in the capital (Lior's ask: crafting stations, shops, a storage keeper, a job instructor).
const MUST_LIVE_HERE: Dictionary = {"Smith Brannoc": Npc.Role.SHOP, "Tanner Mabry": Npc.Role.SHOP,
	"Alchemist Quill": Npc.Role.SHOP, "Keeper Dace": Npc.Role.STORAGE, "Instructor Sorrel": Npc.Role.TRAINER}

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	state.progress_enabled = false
	add_child_autofree(state)


func _room(path: String) -> Room:
	var room: Room = (load(path) as PackedScene).instantiate()
	add_child_autofree(room)
	return room


func _npcs(room: Room) -> Array[Npc]:
	var found: Array[Npc] = []
	for node: Node in room.find_children("*", "Npc", true, false):
		found.append(node as Npc)
	return found


func test_storage_round_trip_keeps_the_roll() -> void:
	state.give_item(ItemData.find(&"driftwood_sword"), 1)
	var index: int = -1
	for i: int in state.inventory.size_of(ItemData.Kind.EQUIP):
		if String(state.inventory.slot(ItemData.Kind.EQUIP, i).get("id", &"")) == "driftwood_sword":
			index = i
	assert_gt(index, -1)
	var bonus: Dictionary = state.inventory.slot(ItemData.Kind.EQUIP, index).get("bonus", {})
	assert_eq(state.deposit(ItemData.Kind.EQUIP, index), "")
	assert_true(state.inventory.slot(ItemData.Kind.EQUIP, index).is_empty(), "it left the bag")
	assert_eq(state.storage.count_of(&"driftwood_sword"), 1)
	assert_eq(state.withdraw(ItemData.Kind.EQUIP, 0), "")
	assert_eq(state.storage.count_of(&"driftwood_sword"), 0)
	var back: int = -1
	for i: int in state.inventory.size_of(ItemData.Kind.EQUIP):
		if String(state.inventory.slot(ItemData.Kind.EQUIP, i).get("id", &"")) == "driftwood_sword":
			back = i
	assert_eq(state.inventory.slot(ItemData.Kind.EQUIP, back).get("bonus", {}), bonus)
	assert_ne(state.withdraw(ItemData.Kind.EQUIP, 0), "", "an empty slot can't be taken")


func test_stacks_merge_in_storage_and_survive_a_save() -> void:
	state.give_item(ItemData.find(&"kelp_tonic"), 5)
	var first: int = state.inventory.count_of(&"kelp_tonic")
	assert_eq(state.deposit(ItemData.Kind.USE, 0), "")
	state.give_item(ItemData.find(&"kelp_tonic"), 4)
	assert_eq(state.deposit(ItemData.Kind.USE, 0), "")
	assert_eq(state.storage.count_of(&"kelp_tonic"), first + 4, "one stack in the vault")
	var other: Node = GAME_STATE_SCRIPT.new()
	other.progress_enabled = false
	add_child_autofree(other)
	other.from_dict(state.to_dict())
	assert_eq(other.storage.count_of(&"kelp_tonic"), first + 4)


func test_the_capital_has_its_people() -> void:
	var room: Room = _room(HUB)
	var names: Dictionary = {}
	for npc: Npc in _npcs(room):
		names[npc.display_name] = npc
		assert_ne(npc.title, "", npc.display_name + " has a title under the name")
	assert_gte(names.size(), 15, "a capital is busy")
	for name: String in MUST_LIVE_HERE:
		assert_true(names.has(name), name + " lives in the capital")
		if names.has(name):
			assert_eq((names[name] as Npc).role, MUST_LIVE_HERE[name])
	for shop: String in ["Smith Brannoc", "Tanner Mabry", "Alchemist Quill"]:
		for id: StringName in (names[shop] as Npc).shop_items:
			assert_not_null(ItemData.find(id), "%s sells %s" % [shop, id])


func test_townspeople_chatter_in_turn() -> void:
	var room: Room = _room(HUB)
	var crier: Npc = null
	for npc: Npc in _npcs(room):
		if npc.display_name == "Crier Hollis":
			crier = npc
	assert_not_null(crier)
	var first: String = crier.next_chatter()
	var second: String = crier.next_chatter()
	assert_true(first in crier.chatter and second in crier.chatter)
	assert_ne(first, second, "they don't repeat themselves straight away")
	crier.say(first)
	assert_true(crier.is_saying())


func test_doors_lead_in_and_back_out() -> void:
	var hub: Room = _room(HUB)
	var doors: Dictionary = {}
	for node: Node in hub.find_children("*", "Area2D", true, false):
		if node is Portal and (node as Portal).door:
			doors[String((node as Portal).target_room)] = node
	for inside: String in INSIDES:
		assert_true(doors.has(inside), "a door into " + inside)
		var room: Room = _room(inside)
		var back: bool = false
		for node: Node in room.find_children("*", "Area2D", true, false):
			if node is Portal and String((node as Portal).target_room) == HUB:
				back = true
		assert_true(back, inside + " has a door back out")
		assert_gt(_npcs(room).size(), 0, inside + " has someone inside")


func test_birds_fly_in_from_the_edges() -> void:
	var room: Room = _room(HUB)
	var birds: Birds = room.get_node_or_null("Birds") as Birds
	assert_not_null(birds, "the capital's sky has birds")
	var view := Rect2(0, 0, 480, 270)
	var left: Dictionary = birds.new_flock(view, false)
	var right: Dictionary = birds.new_flock(view, true)
	assert_lt(left["position"].x, 0.0)
	assert_gt(left["velocity"].x, 0.0)
	assert_gt(right["position"].x, 480.0)
	assert_lt(right["velocity"].x, 0.0)
	assert_gte((left["offsets"] as Array).size(), birds.flock_min)


func test_old_hub_spots_are_set_down_safely() -> void:
	var room: Room = _room(HUB)
	var bounds: Rect2 = Rect2(room.get_bounds())
	# Where heroes used to stand in the old one-street hub (its ground was 20-22 rows down, 176 tiles wide).
	for old: Vector2 in [Vector2(104, 326), Vector2(1936, 326), Vector2(2700, 342), Vector2(40, 40)]:
		var spot: Vector2 = room.safe_spot(old, Player.FEET_OFFSET)
		assert_true(bounds.has_point(spot), "inside the room")
		var feet: Vector2i = room.tiles.local_to_map(spot + Vector2(0, Player.FEET_OFFSET + 2))
		var body: Vector2i = room.tiles.local_to_map(spot)
		assert_ne(room.tiles.get_cell_source_id(feet), -1, "%s: on a floor" % old)
		assert_eq(room.tiles.get_cell_source_id(body), -1, "%s: not inside rock" % old)
	var inside_rock: Vector2 = Vector2(100 * 16, 42 * 16)
	assert_eq(room.safe_spot(inside_rock, Player.FEET_OFFSET), room.get_player_start(), "rock sends you to the start")
	var standing: Vector2 = Vector2(41 * 16, 40 * 16 - Player.FEET_OFFSET)
	assert_eq(room.safe_spot(standing, Player.FEET_OFFSET), standing, "a good spot is kept as it is")
