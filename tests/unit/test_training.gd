extends GutTest
## Training grounds (tools/levels/build_training.py): one per level range, packed with a single kind
## of creature that is tougher here than in the field, each reached from the Waystone Crossroads.

const DIR: String = "res://scenes/levels/training/"
const CROSSROADS: String = "res://scenes/levels/waystones/waystone_crossroads.tscn"


func _grounds() -> Array[String]:
	var out: Array[String] = []
	for file: String in DirAccess.get_files_at(DIR):
		if file.ends_with(".tscn"):
			out.append(DIR + file)
	out.sort()
	return out


func test_six_grounds_one_creature_each_densely_packed() -> void:
	var grounds: Array[String] = _grounds()
	assert_eq(grounds.size(), 6)
	var kinds: Array[StringName] = []
	for path: String in grounds:
		var room: Room = (load(path) as PackedScene).instantiate()
		var found: Dictionary = {}
		for enemy: Node in room.get_node("Enemies").get_children():
			found[(enemy as Enemy).kind_id] = true
		assert_eq(found.size(), 1, "%s holds one kind of creature" % path)
		assert_gte(room.get_node("Enemies").get_child_count(), 30, "%s is packed" % path)
		assert_false(found.keys()[0] in kinds, "each ground has its own creature")
		kinds.append(found.keys()[0])
		assert_gt(room.creature_health, 1.0, "tougher than in the field")
		assert_gt(room.creature_damage, 1.0, "hits harder than in the field")
		assert_gt(room.creature_elite_chance, 0.03, "more elites than in the field")
		assert_lt(room.respawn_time, 7.0, "comes back sooner")
		assert_false(WorldAtlas.find_map(path).is_empty(), "%s is on the world map" % path)
		room.free()


func test_crossroads_and_grounds_link_both_ways() -> void:
	var from_hub: Array[String] = WorldAtlas.neighbours(CROSSROADS)
	for path: String in _grounds():
		assert_has(from_hub, path, "a waystone at the Crossroads goes to %s" % path)
		assert_has(WorldAtlas.neighbours(path), CROSSROADS, "%s has a way back" % path)


func test_training_creatures_are_toughened_on_the_map() -> void:
	var path: String = _grounds()[0]
	var room: Room = (load(path) as PackedScene).instantiate()
	var enemy: Enemy = room.get_node("Enemies").get_child(0) as Enemy
	var plain: Enemy = (load(enemy.scene_file_path) as PackedScene).instantiate()
	var base_health: int = plain.get_node("Health").max_health
	var base_xp: int = plain.xp_reward
	plain.free()
	room.creature_elite_chance = 0.0
	add_child_autofree(room)
	enemy = room.get_node("Enemies").get_child(0) as Enemy
	assert_eq(enemy.health.max_health, roundi(base_health * room.creature_health))
	assert_eq(enemy.xp_reward, roundi(base_xp * room.creature_xp))
