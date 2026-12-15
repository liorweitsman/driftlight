extends GutTest
## The Prism Warden, the first boss: its attacks, its arena, its drops, and remembering the win.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_boss_save.json"
const ARENA: String = "res://scenes/levels/glass_reach/glass_07_aurora_heart.tscn"


func after_each() -> void:
	if FileAccess.file_exists(TEST_SAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_SAVE_PATH))


func test_charges_only_when_angry() -> void:
	var calm: Array[int] = []
	var angry: Array[int] = []
	for i: int in 20:
		calm.append(Boss.pick_attack(i / 20.0, false))
		angry.append(Boss.pick_attack(i / 20.0, true))
	assert_does_not_have(calm, Boss.Attack.CHARGE)
	assert_has(calm, Boss.Attack.SLAM)
	assert_has(calm, Boss.Attack.SHARD_RAIN)
	assert_has(angry, Boss.Attack.CHARGE)


func test_warden_is_a_real_boss() -> void:
	var warden: Boss = (load("res://scenes/enemies/prism_warden.tscn") as PackedScene).instantiate() as Boss
	add_child_autofree(warden)
	var shardling: Enemy = (load("res://scenes/enemies/shardling.tscn") as PackedScene).instantiate() as Enemy
	add_child_autofree(shardling)
	assert_eq(warden.kind_id, &"prism_warden")
	assert_gt(warden.health.max_health, shardling.health.max_health * 10)
	assert_gt(warden.xp_reward, shardling.xp_reward * 10)
	assert_not_null(warden.shard_scene)
	assert_not_null(warden.shockwave_scene)
	assert_eq(warden.state, Boss.State.SLEEP, "asleep until you come close")


func test_warden_always_drops_its_core() -> void:
	var loot: LootTable = load("res://data/loot/prism_warden_loot.tres")
	var at: int = loot.item_ids.find(&"warden_core")
	assert_gt(at, -1)
	assert_eq(loot.chances[at], 1.0)
	for item_id: StringName in loot.item_ids:
		assert_not_null(ItemData.find(item_id), item_id)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var gear_seen: int = 0
	for i: int in 40:
		for drop: Array in loot.roll(rng):
			if (drop[0] as ItemData).is_gear():
				gear_seen += 1
	assert_gt(gear_seen, 20, "most fights drop some gear")


func test_arena_keeps_the_boss_out_of_respawning() -> void:
	var arena: Node = (load(ARENA) as PackedScene).instantiate()
	add_child_autofree(arena)
	var warden: Node = arena.find_child("PrismWarden", true, false)
	assert_not_null(warden)
	assert_eq(warden.get_parent().name, &"Boss")
	assert_eq((arena as Room).enemy_template_count(), 0, "field creatures respawn; the boss doesn't")
	assert_not_null(arena.find_child("Lighthouse0", true, false), "a lighthouse to rest at")


func test_boss_attacks_exist() -> void:
	for path: String in ["res://scenes/enemies/falling_shard.tscn", "res://scenes/enemies/shockwave.tscn"]:
		var node: Node = (load(path) as PackedScene).instantiate()
		add_child_autofree(node)
		assert_not_null(node.find_child("Hitbox", true, false), path)


func test_defeat_is_remembered() -> void:
	var state: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	assert_false(state.has_defeated(&"prism_warden"))
	state.record_boss(&"prism_warden")
	assert_true(state.has_defeated(&"prism_warden"))
	assert_eq(state.save_game(TEST_SAVE_PATH), OK)
	var loaded: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(loaded)
	assert_true(loaded.load_game(TEST_SAVE_PATH))
	assert_true(loaded.has_defeated(&"prism_warden"))
