extends GutTest
## GameState: embers, dropping and recovering them once, abilities and saving.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_save.json"

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	state.progress_enabled = false  # achievement rewards would change the amounts checked here


func after_each() -> void:
	state.delete_save(TEST_SAVE_PATH)


func test_add_embers() -> void:
	state.add_embers(3)
	state.add_embers(2)
	assert_eq(state.embers, 5)


func test_death_drops_all_carried_embers() -> void:
	state.add_embers(7)
	state.drop_embers_on_death("room_a", Vector2(10, 20))
	assert_eq(state.embers, 0)
	assert_true(state.has_lost_embers_in("room_a"))
	assert_false(state.has_lost_embers_in("room_b"))


func test_recover_lost_embers_once() -> void:
	state.add_embers(7)
	state.drop_embers_on_death("room_a", Vector2.ZERO)
	assert_eq(state.recover_lost_embers(), 7)
	assert_eq(state.embers, 7)
	assert_false(state.has_lost_embers_in("room_a"), "can't recover twice")


func test_dying_again_loses_the_first_drop() -> void:
	state.add_embers(7)
	state.drop_embers_on_death("room_a", Vector2.ZERO)
	state.add_embers(2)
	state.drop_embers_on_death("room_b", Vector2.ZERO)
	assert_false(state.has_lost_embers_in("room_a"), "first drop is gone")
	assert_eq(state.lost_embers, 2)


func test_abilities() -> void:
	assert_false(state.has_ability(&"glide"))
	state.unlock_ability(&"glide")
	assert_true(state.has_ability(&"glide"))


func test_save_and_load_round_trip() -> void:
	state.add_embers(12)
	state.unlock_ability(&"glide")
	state.set_checkpoint("res://scenes/levels/rope_shoals/shoals_01.tscn", Vector2(64, 128))
	assert_eq(state.save_game(TEST_SAVE_PATH), OK)
	var loaded: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(loaded)
	assert_true(loaded.load_game(TEST_SAVE_PATH))
	assert_eq(loaded.embers, 12)
	assert_true(loaded.has_ability(&"glide"))
	assert_eq(loaded.checkpoint_position, Vector2(64, 128))


func test_level_and_xp_survive_saving() -> void:
	state.add_xp(state.xp_to_next(1) + 3)
	assert_eq(state.save_game(TEST_SAVE_PATH), OK)
	var loaded: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(loaded)
	assert_true(loaded.load_game(TEST_SAVE_PATH))
	assert_eq(loaded.level, 2)
	assert_eq(loaded.xp, 3)


func test_each_level_needs_more_xp() -> void:
	assert_eq(state.xp_to_next(1), state.xp_base)
	assert_gt(state.xp_to_next(2), state.xp_to_next(1))
	assert_gt(state.xp_to_next(5), state.xp_to_next(4))


func test_xp_fills_the_bar_and_levels_up() -> void:
	assert_eq(state.level, 1)
	assert_eq(state.add_xp(state.xp_to_next(1) - 1), 0, "one short: no level yet")
	assert_eq(state.add_xp(1), 1, "now level 2")
	assert_eq(state.level, 2)
	assert_eq(state.xp, 0, "the leftover carries over")
	var big: int = state.xp_to_next(2) + state.xp_to_next(3) + 2
	assert_eq(state.add_xp(big), 1, "a big reward gives one level at most")
	assert_eq(state.level, 3)
	assert_eq(state.xp, state.carry_limit(3), "the rest stops at 99% of the next bar")
	assert_lt(state.xp, state.xp_to_next(3))
	assert_eq(state.add_xp(1), 1, "one more point and it's the next level")
	assert_eq(state.xp, 0)
	assert_eq(state.mana, state.max_mana(), "leveling refills mana")


func test_load_without_save_returns_false() -> void:
	assert_false(state.load_game("user://does_not_exist.json"))


func test_levels_give_ability_points_and_stats_shape_the_character() -> void:
	var state: Node = load("res://scripts/systems/game_state.gd").new()
	add_child_autofree(state)
	state.reset()
	assert_eq(state.max_hp(), 30 + 5 * 4, "base plus Vitality")
	assert_eq(state.ability_points, 0)
	assert_false(state.add_stat_point(&"might"), "no points to spend yet")
	state.add_xp(state.xp_to_next(1))
	assert_eq(state.ability_points, state.ability_points_per_level)
	var hp_before: int = state.max_hp()
	assert_true(state.add_stat_point(&"vitality"))
	assert_eq(state.max_hp(), hp_before + state.hp_per_vitality)
	var high_before: int = state.damage_range().y
	assert_true(state.add_stat_point(&"might"))
	assert_gt(state.damage_range().y, high_before, "Might raises damage")
	var crit_before: float = state.crit_chance()
	state.add_stat_point(&"finesse")
	assert_gt(state.crit_chance(), crit_before, "Finesse raises critical chance")
	var copy: Node = load("res://scripts/systems/game_state.gd").new()
	add_child_autofree(copy)
	copy.from_dict(JSON.parse_string(JSON.stringify(state.to_dict())))
	assert_eq(copy.stat(&"vitality"), state.stat(&"vitality"), "stats survive saving")
	assert_eq(copy.ability_points, state.ability_points)


func test_damage_rolls_stay_in_range() -> void:
	var state: Node = load("res://scripts/systems/game_state.gd").new()
	add_child_autofree(state)
	state.reset()
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var spread: Vector2i = state.damage_range()
	assert_lt(spread.x, spread.y)
	for i in 200:
		var hit: Array = state.roll_damage(rng)
		var top: int = int(round(spread.y * state.crit_multiplier)) if hit[1] else spread.y
		assert_between(int(hit[0]), spread.x, top)


func test_rebinding_a_used_key_swaps_the_two_actions() -> void:
	var inventory_key: Key = KeyBindings.primary_key(&"inventory")
	var stats_key: Key = KeyBindings.primary_key(&"stats_window")
	var swapped: StringName = KeyBindings.rebind(&"inventory", stats_key)
	assert_eq(swapped, &"stats_window")
	assert_eq(KeyBindings.primary_key(&"inventory"), stats_key)
	assert_eq(KeyBindings.primary_key(&"stats_window"), inventory_key, "the other action gets the old key")
	var path: String = "user://test_keys.json"
	KeyBindings.save(path)
	InputMap.load_from_project_settings()
	assert_eq(KeyBindings.primary_key(&"inventory"), inventory_key, "defaults again")
	KeyBindings.load_saved(path)
	assert_eq(KeyBindings.primary_key(&"inventory"), stats_key, "saved bindings come back")
	KeyBindings.reset_to_defaults(path)
	assert_eq(KeyBindings.primary_key(&"inventory"), inventory_key)
	assert_false(FileAccess.file_exists(path))


func test_rebinding_keeps_the_other_keys_of_an_action() -> void:
	var keys: Array[Key] = KeyBindings.keys_of(&"move_left")
	assert_gt(keys.size(), 1, "move left has a letter key and an arrow")
	KeyBindings.rebind(&"move_left", KEY_H)
	assert_eq(KeyBindings.keys_of(&"move_left")[0], KEY_H)
	assert_true(keys[1] in KeyBindings.keys_of(&"move_left"), "the arrow still works")
	InputMap.load_from_project_settings()
