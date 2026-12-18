extends GutTest
## Frozen copies of real save files from earlier versions of the game (tests/fixtures/saves/).
## Every future version must keep loading them without losing progress: when the save format
## changes, migrate old data in GameState.from_dict, keep these files as they are, and add a
## new fixture for the new format (Lior's standing rule, 2026-12-17).

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const FIXTURES: String = "res://tests/fixtures/saves/"
const EARLY: String = FIXTURES + "v1_early_wanderer.json"
const THIEF: String = FIXTURES + "v1_thief_lv45.json"
const RESAVE_PATH: String = "user://test_old_saves_resave.json"

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	state.progress_enabled = false
	add_child_autofree(state)


func after_each() -> void:
	state.delete_save(RESAVE_PATH)


func test_every_fixture_is_a_save_file() -> void:
	var names: PackedStringArray = DirAccess.get_files_at(FIXTURES)
	assert_gt(names.size(), 1)
	for file_name: String in names:
		if file_name.ends_with(".json"):
			assert_true(state.load_game(FIXTURES + file_name), file_name + " must load")


func test_an_early_save_loads() -> void:
	assert_true(state.load_game(EARLY))
	assert_eq(state.character_name, "Pell")
	assert_eq(state.job, Jobs.WANDERER)
	assert_eq(state.level, 1)
	assert_eq(state.location_room, "res://scenes/levels/rope_shoals/shoals_01_landing_isle.tscn")
	assert_eq(String(state.quick_slots[0]), "kelp_tonic")
	assert_eq(state.job_path, &"", "saves from before 2nd job have no path")
	assert_true(ResourceLoader.exists(state.location_room), "the saved room still exists")


func test_a_classed_save_keeps_everything() -> void:
	assert_true(state.load_game(THIEF))
	_assert_thief_progress(state)


func test_an_old_save_survives_saving_and_loading_again() -> void:
	assert_true(state.load_game(THIEF))
	assert_eq(state.save_game(RESAVE_PATH), OK)
	var other: Node = GAME_STATE_SCRIPT.new()
	other.progress_enabled = false
	add_child_autofree(other)
	assert_true(other.load_game(RESAVE_PATH))
	_assert_thief_progress(other)


func _assert_thief_progress(s: Node) -> void:
	assert_eq(s.character_name, "Fixture")
	assert_eq(s.level, 45)
	assert_eq(s.job, &"thief")
	assert_eq(s.job_path, &"dusk_runner")
	assert_eq(s.embers, 123456)
	assert_eq(s.equipped.values().has(&"gullwing_daggers"), true, "worn gear stays on")
	assert_eq(s.inventory.count_of(&"ember_stars"), 50)
	assert_eq(s.star_id, &"ember_stars")
	assert_true(s.bosses_defeated.has("coralback"))
	assert_eq(s.progress.count(&"kills"), 500)
	assert_true(s.look_chosen)


func test_boss_times_load_and_old_saves_have_none() -> void:
	assert_true(state.load_game(FIXTURES + "v2_boss_times.json"))
	assert_eq(state.character_name, "Fixture Two")
	assert_almost_eq(float(state.boss_times["coralback"]), 1797500000.0, 0.5)
	assert_true(state.load_game(THIEF))
	assert_true(state.boss_times.is_empty(), "a version 1 save: no boss is waiting")


func test_bag_sizes_and_pet_load_and_old_saves_keep_24_slots() -> void:
	assert_true(state.load_game(FIXTURES + "v3_bag_sizes_pet.json"))
	assert_eq(state.character_name, "Fixture Three")
	assert_eq(state.inventory.size_of(ItemData.Kind.USE), 32, "the expanded Use tab stays expanded")
	assert_eq(String(state.inventory.slot(ItemData.Kind.USE, 30).get("id", "")), "kelp_tonic", "items past slot 24 stay")
	assert_eq(state.inventory.size_of(ItemData.Kind.EQUIP), 24)
	assert_eq(state.pet, &"lantern_wisp")
	assert_true(state.load_game(THIEF))
	assert_eq(state.inventory.size_of(ItemData.Kind.USE), 24, "older saves: 24 slots a tab")
	assert_eq(state.pet, &"", "older saves: no pet")


func test_key_slots_load_and_old_saves_have_none() -> void:
	assert_true(state.load_game(FIXTURES + "v4_key_slots.json"))
	assert_eq(state.character_name, "Fixture Four")
	assert_eq(state.key_slots.get(KEY_Q, &""), &"dagger_fan")
	assert_eq(state.key_slots.get(KEY_V, &""), &"kelp_tonic")
	assert_eq(state.key_slots.size(), 2, "unknown ids are dropped")
	assert_eq(state.inventory.size_of(ItemData.Kind.USE), 32, "version 3 data still loads")
	assert_true(state.load_game(FIXTURES + "v3_bag_sizes_pet.json"))
	assert_true(state.key_slots.is_empty(), "older saves: nothing extra on keys")


func test_look_details_load_and_old_looks_keep_the_kite() -> void:
	assert_true(state.load_game(FIXTURES + "v5_look_details.json"))
	assert_eq(state.look["marks"], "fangs")
	assert_eq(state.look["mark_color"], 2)
	assert_eq(state.look["accessory"], "horns")
	assert_eq(state.look["pattern"], "diamonds")
	assert_eq(state.look["glow"], 2)
	assert_true(state.load_game(FIXTURES + "v4_key_slots.json"))
	assert_eq(state.look["marks"], "kite", "older heroes keep the diamond they always wore")
	assert_eq(state.look["accessory"], "none")
	assert_eq(state.look["pattern"], "plain")
	assert_eq(state.look["glow"], 0)
	assert_eq(state.look["cloth"], 3, "the old colours stay")


func test_storage_loads_and_old_saves_start_with_an_empty_vault() -> void:
	assert_true(state.load_game(FIXTURES + "v6_storage.json"))
	assert_eq(String(state.storage.slot(ItemData.Kind.EQUIP, 0).get("id", &"")), "driftwood_shivs")
	assert_eq(state.storage.slot(ItemData.Kind.EQUIP, 0).get("bonus", {}), {"attack": -1}, "the roll stays")
	assert_eq(int(state.storage.slot(ItemData.Kind.USE, 0).get("count", 0)), 19)
	assert_eq(state.storage.size_of(ItemData.Kind.USE), GameState.STORAGE_SLOTS)
	assert_true(state.load_game(FIXTURES + "v5_look_details.json"))
	for kind: int in [ItemData.Kind.EQUIP, ItemData.Kind.USE, ItemData.Kind.ETC]:
		assert_eq(state.storage.size_of(kind), GameState.STORAGE_SLOTS, "older saves get the whole vault")
		assert_eq(state.storage.free_slots(kind), GameState.STORAGE_SLOTS, "and it starts empty")
	assert_eq(String(state.inventory.slot(ItemData.Kind.USE, 0).get("id", &"")), "ember_stars", "the bag is untouched")
