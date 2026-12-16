extends GutTest
## Upgrade scrolls: reading them onto worn gear, upgrade slots, success and failure, and saving.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_scrolls_save.json"
const SLOTS: Array[String] = ["weapon", "hat", "coat", "gloves", "shoes"]

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	state.progress_enabled = false  # achievement rewards would change the amounts checked here


func after_each() -> void:
	state.delete_save(TEST_SAVE_PATH)


func _wear_sword() -> ItemData:
	var sword: ItemData = ItemData.find(&"driftwood_sword")
	state.inventory.add(sword, 1)
	assert_eq(state.equip(sword.id), "")
	return sword


func _give(scroll_id: StringName, count: int = 1) -> void:
	state.inventory.add(ItemData.find(scroll_id), count)


func test_every_scroll_exists() -> void:
	for slot_name: String in SLOTS:
		for chance: int in [100, 60, 10]:
			var scroll: ItemData = ItemData.find(StringName("scroll_%s_%d" % [slot_name, chance]))
			assert_not_null(scroll, "%s %d" % [slot_name, chance])
			assert_true(scroll.is_scroll())
			assert_eq(scroll.kind, ItemData.Kind.USE)
			assert_eq(scroll.scroll_chance, chance)
			assert_false(scroll.scroll_gains().is_empty())
			assert_not_null(scroll.icon)


func test_riskier_scrolls_give_more() -> void:
	for slot_name: String in SLOTS:
		var safe: Dictionary = ItemData.find(StringName("scroll_%s_100" % slot_name)).scroll_gains()
		var risky: Dictionary = ItemData.find(StringName("scroll_%s_10" % slot_name)).scroll_gains()
		var total: Callable = func(gains: Dictionary) -> int:
			var sum: int = 0
			for field: Variant in gains:
				sum += int(gains[field]) if field != &"max_hp" else int(gains[field]) / 5
			return sum
		assert_gt(total.call(risky), total.call(safe), slot_name)


func test_all_gear_takes_scrolls() -> void:
	for file: String in DirAccess.get_files_at(ItemData.FOLDER):
		var item: ItemData = ItemData.find(StringName(file.trim_suffix(".remap").get_basename()))
		if item != null and item.is_gear():
			assert_gt(item.upgrade_slots, 0, item.id)


func test_upgrade_rules() -> void:
	var scroll: ItemData = ItemData.find(&"scroll_weapon_60")
	var won: Dictionary = Upgrades.apply(scroll, {}, 60)
	assert_eq(won["used"], 1)
	assert_eq(won["wins"], 1)
	assert_eq(won["scroll"], {&"attack": 2})
	var lost: Dictionary = Upgrades.apply(scroll, won, 61)
	assert_eq(lost["used"], 2)
	assert_eq(lost["wins"], 1)
	assert_eq(lost["scroll"], {&"attack": 2}, "a failed scroll adds nothing")
	assert_true(Upgrades.worked({}, won))
	assert_false(Upgrades.worked(won, lost))


func test_scroll_needs_matching_gear() -> void:
	_give(&"scroll_hat_100")
	var result: Dictionary = state.use_scroll(&"scroll_hat_100")
	assert_false(result["ok"])
	assert_eq(state.inventory.count_of(&"scroll_hat_100"), 1, "not used up")


func test_scroll_that_works() -> void:
	var sword: ItemData = _wear_sword()
	_give(&"scroll_weapon_60")
	var attack: int = state.attack_power()
	var result: Dictionary = state.use_scroll(&"scroll_weapon_60", 1)
	assert_true(result["ok"])
	assert_true(result["worked"])
	assert_eq(state.attack_power(), attack + 2)
	assert_eq(state.inventory.count_of(&"scroll_weapon_60"), 0)
	assert_eq(sword.shown_name({}, state.worn_extra(ItemData.Slot.WEAPON)), "Driftwood Sword (+1)")


func test_scroll_that_fails_still_uses_a_slot() -> void:
	var sword: ItemData = _wear_sword()
	_give(&"scroll_weapon_10")
	var attack: int = state.attack_power()
	var result: Dictionary = state.use_scroll(&"scroll_weapon_10", 99)
	assert_true(result["ok"])
	assert_false(result["worked"])
	assert_eq(state.attack_power(), attack)
	assert_eq(Upgrades.slots_left(sword, state.worn_extra(ItemData.Slot.WEAPON)), sword.upgrade_slots - 1)


func test_no_slots_left() -> void:
	var sword: ItemData = _wear_sword()
	_give(&"scroll_weapon_100", sword.upgrade_slots + 2)
	for i: int in sword.upgrade_slots:
		assert_true(state.use_scroll(&"scroll_weapon_100")["ok"])
	assert_eq(state.attack_power(), sword.attack + sword.upgrade_slots, "every 100% scroll worked")
	assert_false(state.use_scroll(&"scroll_weapon_100")["ok"])
	assert_eq(state.inventory.count_of(&"scroll_weapon_100"), 2, "refused scrolls are kept")


func test_upgrades_stay_with_the_piece() -> void:
	var sword: ItemData = _wear_sword()
	_give(&"scroll_weapon_100", 2)
	state.use_scroll(&"scroll_weapon_100")
	state.use_scroll(&"scroll_weapon_100")
	assert_true(state.unequip(ItemData.Slot.WEAPON))
	assert_eq(state.worn_extra(ItemData.Slot.WEAPON), {})
	var index: int = -1
	for i: int in Inventory.SLOTS:
		if state.inventory.slot(ItemData.Kind.EQUIP, i).get("id", &"") == sword.id:
			index = i
	assert_eq(int(state.inventory.extra_at(ItemData.Kind.EQUIP, index)["wins"]), 2)
	state.inventory.add(sword, 1)
	assert_eq(state.inventory.count_of(sword.id), 2, "a plain sword doesn't stack onto the upgraded one")
	assert_eq(state.equip(sword.id, index), "")
	assert_eq(state.attack_power(), sword.attack + 2)


func test_upgrades_are_saved() -> void:
	var sword: ItemData = _wear_sword()
	_give(&"scroll_weapon_100", 3)
	state.use_scroll(&"scroll_weapon_100")
	state.inventory.add(sword, 1, {}, {"scroll": {&"attack": 2}, "used": 3, "wins": 1})
	assert_eq(state.save_game(TEST_SAVE_PATH), OK)
	var loaded: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(loaded)
	assert_true(loaded.load_game(TEST_SAVE_PATH))
	assert_eq(loaded.attack_power(), sword.attack + 1)
	assert_eq(int(loaded.worn_extra(ItemData.Slot.WEAPON)["used"]), 1)
	var bag: Dictionary = {}
	for i: int in Inventory.SLOTS:
		if not loaded.inventory.extra_at(ItemData.Kind.EQUIP, i).is_empty():
			bag = loaded.inventory.extra_at(ItemData.Kind.EQUIP, i)
	assert_eq(bag, {"scroll": {&"attack": 2}, "used": 3, "wins": 1})
	assert_eq(loaded.inventory.count_of(&"scroll_weapon_100"), 2)


func test_scrolls_are_found_and_sold() -> void:
	for table: String in ["hush_loot", "gustling_loot", "shardling_loot", "prism_moth_loot"]:
		var loot: LootTable = load("res://data/loot/%s.tres" % table)
		assert_has(loot.item_ids, &"scroll_weapon_100", table)
		assert_has(loot.item_ids, &"scroll_shoes_10", table)
	var town: Node = (load("res://scenes/levels/windward_isles/windlight.tscn") as PackedScene).instantiate()
	var sold: Array[StringName] = []
	for node: Node in town.find_children("*", "", true, false):
		if node is Npc:
			sold.append_array((node as Npc).shop_items)
	town.free()
	assert_has(sold, &"scroll_weapon_100")
