extends GutTest
## GameState: embers, dropping and recovering them once, abilities and saving.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_save.json"

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)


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
	assert_eq(state.add_xp(big), 2, "a big reward can give two levels")
	assert_eq(state.xp, 2)
	assert_eq(state.mana, state.max_mana(), "leveling refills mana")


func test_load_without_save_returns_false() -> void:
	assert_false(state.load_game("user://does_not_exist.json"))
