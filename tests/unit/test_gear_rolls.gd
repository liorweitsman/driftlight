extends GutTest
## Gear bonus rolls: each found piece can be a bit better or worse than the usual numbers.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_gear_rolls_save.json"

var state: Node
var rolls: GearRolls
var rng := RandomNumberGenerator.new()


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	rolls = GearRolls.get_default()
	rng.seed = 1234


func after_each() -> void:
	state.delete_save(TEST_SAVE_PATH)


func _sword() -> ItemData:
	return ItemData.find(&"driftwood_sword")


func test_rolls_stay_within_reach() -> void:
	var sword: ItemData = _sword()
	var reach: int = maxi(rolls.min_spread, roundi(sword.attack * rolls.spread))
	var seen_up: bool = false
	var seen_down: bool = false
	for i: int in 300:
		var change: int = int(rolls.roll(sword, rng).get(&"attack", 0))
		assert_between(change, -reach, reach)
		seen_up = seen_up or change > 0
		seen_down = seen_down or change < 0
	assert_true(seen_up and seen_down, "rolls go both ways")


func test_only_gear_rolls() -> void:
	assert_eq(rolls.roll(ItemData.find(&"kelp_tonic"), rng), {})


func test_rarer_gear_gets_extra_lines_more_often() -> void:
	var plain: ItemData = _sword()
	var legendary: ItemData = ItemData.find(&"halo_circlet")
	var extra_plain: int = 0
	var extra_legend: int = 0
	for i: int in 400:
		for field: StringName in rolls.roll(plain, rng):
			if plain.gear_value(field) == 0:
				extra_plain += 1
		for field: StringName in rolls.roll(legendary, rng):
			if legendary.gear_value(field) == 0:
				extra_legend += 1
	assert_gt(extra_legend, extra_plain)


func test_quality_words() -> void:
	var sword: ItemData = _sword()
	var reach: int = maxi(rolls.min_spread, roundi(sword.attack * rolls.spread))
	assert_eq(sword.shown_name({}), sword.display_name)
	assert_eq(rolls.quality_name(sword, {&"attack": reach}), "Superb")
	assert_eq(rolls.quality_name(sword, {&"attack": reach, &"might": 1}), "Flawless")
	assert_eq(rolls.quality_name(sword, {&"attack": -reach}), "Chipped")
	assert_string_starts_with(sword.shown_name({&"attack": reach, &"might": 1}), "Flawless ")
	assert_string_contains(sword.details_text({&"attack": 2}), "(+2)")


func test_rolled_gear_keeps_its_own_slot() -> void:
	var sword: ItemData = _sword()
	state.inventory.add(sword, 1, {&"attack": 2})
	state.inventory.add(sword, 1, {&"attack": -1})
	assert_eq(state.inventory.count_of(sword.id), 2)
	assert_eq(state.inventory.bonus_at(ItemData.Kind.EQUIP, 0), {&"attack": 2})
	assert_eq(state.inventory.bonus_at(ItemData.Kind.EQUIP, 1), {&"attack": -1})


func test_wearing_uses_the_roll() -> void:
	var sword: ItemData = _sword()
	state.inventory.add(sword, 1, {&"attack": -2})
	state.inventory.add(sword, 1, {&"attack": 3, &"might": 2})
	var might: int = state.gear_total(&"might")
	assert_eq(state.equip(sword.id, 1), "")
	assert_eq(state.attack_power(), sword.attack + 3)
	assert_eq(state.gear_total(&"might"), might + 2)
	assert_eq(state.equip(sword.id, 0), "", "swap for the other one")
	assert_eq(state.attack_power(), sword.attack - 2)
	var back: int = 0 if state.inventory.slot(ItemData.Kind.EQUIP, 0).get("id", &"") == sword.id else 1
	assert_eq(state.inventory.bonus_at(ItemData.Kind.EQUIP, back), {&"attack": 3, &"might": 2}, "the first one keeps its roll")
	assert_true(state.unequip(ItemData.Slot.WEAPON))
	assert_eq(state.worn_bonus(ItemData.Slot.WEAPON), {})


func test_rolls_are_saved() -> void:
	var sword: ItemData = _sword()
	state.inventory.add(sword, 1, {&"attack": 3})
	state.inventory.add(sword, 1, {&"finesse": 1})
	state.equip(sword.id, 0)
	assert_eq(state.save_game(TEST_SAVE_PATH), OK)
	var loaded: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(loaded)
	assert_true(loaded.load_game(TEST_SAVE_PATH))
	assert_eq(loaded.worn_bonus(ItemData.Slot.WEAPON), {&"attack": 3})
	assert_eq(loaded.inventory.bonus_at(ItemData.Kind.EQUIP, 1), {&"finesse": 1})


func test_bad_saved_rolls_are_dropped() -> void:
	assert_eq(GearRolls.clean({"attack": 2, "wings": 9, "might": 0}), {&"attack": 2})
	assert_eq(GearRolls.clean("nonsense"), {})


func test_found_gear_is_rolled() -> void:
	var halo: ItemData = ItemData.find(&"halo_circlet")
	var rolled: int = 0
	for i: int in 20:
		state.inventory.clear()
		state.give_item(halo, 1)
		if not state.inventory.bonus_at(ItemData.Kind.EQUIP, 0).is_empty():
			rolled += 1
	assert_gt(rolled, 10, "most pieces come out with some difference")


func test_selling_one_piece() -> void:
	var sword: ItemData = _sword()
	state.inventory.add(sword, 1, {&"attack": 3})
	state.inventory.add(sword, 1, {&"attack": -3})
	var embers: int = state.embers
	assert_true(Shop.sell_at(state, ItemData.Kind.EQUIP, 1))
	assert_eq(state.embers, embers + sword.price)
	assert_eq(state.inventory.bonus_at(ItemData.Kind.EQUIP, 0), {&"attack": 3}, "the other piece stays")
	assert_false(Shop.sell_at(state, ItemData.Kind.EQUIP, 1), "nothing left there")
