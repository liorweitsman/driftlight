extends GutTest
## Inventory stacks, tabs, saving, and loot rolls.

var inventory: Inventory
var tonic: ItemData
var thread: ItemData


func before_each() -> void:
	inventory = Inventory.new()
	tonic = ItemData.find(&"kelp_tonic")
	thread = ItemData.find(&"frayed_thread")


func test_items_are_found_by_id() -> void:
	assert_not_null(tonic)
	assert_eq(tonic.kind, ItemData.Kind.USE)
	assert_true(tonic.is_usable())
	assert_false(thread.is_usable(), "materials can't be drunk")
	assert_null(ItemData.find(&"no_such_item"))


func test_items_stack_and_go_to_their_tab() -> void:
	assert_eq(inventory.add(tonic, 3), 0)
	assert_eq(inventory.add(tonic, 2), 0)
	assert_eq(inventory.count_of(&"kelp_tonic"), 5)
	assert_eq(inventory.slot(ItemData.Kind.USE, 0)["count"], 5, "one stack")
	inventory.add(thread, 1)
	assert_eq(inventory.slot(ItemData.Kind.ETC, 0)["id"], &"frayed_thread")
	assert_true(inventory.slot(ItemData.Kind.USE, 1).is_empty())


func test_a_full_stack_spills_into_the_next_slot_and_a_full_tab_refuses() -> void:
	inventory.add(tonic, tonic.max_stack + 4)
	assert_eq(inventory.slot(ItemData.Kind.USE, 1)["count"], 4)
	var left: int = inventory.add(tonic, tonic.max_stack * Inventory.SLOTS)
	assert_gt(left, 0, "some didn't fit")
	assert_eq(inventory.free_slots(ItemData.Kind.USE), 0)


func test_removing_and_swapping() -> void:
	inventory.add(tonic, 3)
	assert_eq(inventory.remove(&"kelp_tonic", 5), 3, "removes only what is there")
	assert_true(inventory.slot(ItemData.Kind.USE, 0).is_empty())
	inventory.add(thread, 2)
	inventory.swap(ItemData.Kind.ETC, 0, 5)
	assert_eq(inventory.slot(ItemData.Kind.ETC, 5)["count"], 2)


func test_inventory_survives_saving() -> void:
	inventory.add(tonic, 7)
	inventory.add(thread, 2)
	var copy := Inventory.new()
	copy.from_dict(JSON.parse_string(JSON.stringify(inventory.to_dict())))
	assert_eq(copy.count_of(&"kelp_tonic"), 7)
	assert_eq(copy.count_of(&"frayed_thread"), 2)


func test_loot_rolls_follow_their_chances() -> void:
	var table := LootTable.new()
	table.item_ids.assign([&"frayed_thread", &"hush_dust"])
	table.chances.assign([1.0, 0.0])
	table.max_counts.assign([2, 1])
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in 20:
		var drops: Array[Array] = table.roll(rng)
		assert_eq(drops.size(), 1, "always the thread, never the dust")
		assert_between(int(drops[0][1]), 1, 2)


func test_potions_heal_and_quick_slots_start_filled() -> void:
	GameState.reset()
	assert_eq(GameState.quick_slots[0], &"kelp_tonic")
	assert_gt(GameState.inventory.count_of(&"kelp_tonic"), 0, "you start with tonics")
	GameState.mana = 0
	assert_eq(GameState.restore_mana(5), 5)
	assert_false(GameState.spend_mana(99))
	assert_true(GameState.spend_mana(5))
	GameState.set_quick_slot(3, &"kelp_tonic")
	assert_eq(GameState.quick_slots[0], &"", "an item moves, it isn't on two slots")
	assert_eq(GameState.quick_slots[3], &"kelp_tonic")
	GameState.reset()


## A full Equip tab blocks only gear: the tonic lying next to a sword still goes into the Use tab.
func test_full_equip_tab_never_blocks_other_tabs() -> void:
	var sword: ItemData = ItemData.find(&"driftwood_sword")
	assert_not_null(sword)
	for i: int in Inventory.SLOTS:
		inventory.add(sword, 1, {"attack": 1})
	assert_eq(inventory.free_slots(ItemData.Kind.EQUIP), 0)
	var real: Inventory = GameState.inventory
	GameState.inventory = inventory
	var gear_drop: ItemDrop = (load(ItemDrop.SCENE_PATH) as PackedScene).instantiate()
	gear_drop.item = sword
	add_child_autofree(gear_drop)
	var tonic_drop: ItemDrop = (load(ItemDrop.SCENE_PATH) as PackedScene).instantiate()
	tonic_drop.item = tonic
	tonic_drop.count = 2
	add_child_autofree(tonic_drop)
	assert_false(gear_drop.pick_up(false), "no room for gear")
	assert_true(tonic_drop.pick_up(false), "the Use tab has room")
	assert_eq(inventory.count_of(&"kelp_tonic"), 2)
	GameState.inventory = real
