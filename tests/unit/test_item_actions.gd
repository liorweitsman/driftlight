extends GutTest
## Reading scrolls onto gear in the bag, the stat card's arrows and pips, and dropping items.


func before_each() -> void:
	GameState.reset()
	GameState.progress_enabled = false


func after_each() -> void:
	GameState.reset()
	GameState.progress_enabled = true


func _bag_index(item_id: StringName) -> int:
	var kind: int = ItemData.find(item_id).kind
	for i: int in GameState.inventory.size_of(kind):
		if GameState.inventory.slot(kind, i).get("id", &"") == item_id:
			return i
	return -1


func test_scroll_onto_bag_gear_success_and_fail() -> void:
	var sword: ItemData = ItemData.find(&"driftwood_sword")
	GameState.inventory.add(sword, 1, {&"attack": 1})
	GameState.give_item(ItemData.find(&"scroll_weapon_60"), 2)
	var at: int = _bag_index(&"driftwood_sword")
	var worked: Dictionary = GameState.use_scroll_on(&"scroll_weapon_60", ItemData.Kind.EQUIP, at, 1)
	assert_true(worked["ok"])
	assert_true(worked["worked"])
	var extra: Dictionary = GameState.inventory.extra_at(ItemData.Kind.EQUIP, at)
	assert_eq(int(extra["used"]), 1)
	assert_eq(int(extra["wins"]), 1)
	var failed: Dictionary = GameState.use_scroll_on(&"scroll_weapon_60", ItemData.Kind.EQUIP, at, 100)
	assert_true(failed["ok"])
	assert_false(failed["worked"])
	extra = GameState.inventory.extra_at(ItemData.Kind.EQUIP, at)
	assert_eq(int(extra["used"]), 2)
	assert_eq(int(extra["wins"]), 1)
	assert_eq(GameState.inventory.count_of(&"scroll_weapon_60"), 0, "both scrolls used up")
	assert_eq(GameState.inventory.bonus_at(ItemData.Kind.EQUIP, at), {&"attack": 1}, "the roll is kept")


func test_scroll_refuses_wrong_piece_and_keeps_scroll() -> void:
	GameState.give_item(ItemData.find(&"scroll_coat_60"), 1)
	GameState.inventory.add(ItemData.find(&"driftwood_sword"), 1)
	var result: Dictionary = GameState.use_scroll_on(&"scroll_coat_60", ItemData.Kind.EQUIP, _bag_index(&"driftwood_sword"))
	assert_false(result["ok"])
	assert_eq(GameState.inventory.count_of(&"scroll_coat_60"), 1)


func test_bag_slot_takes_a_dragged_scroll_only_onto_gear() -> void:
	GameState.inventory.add(ItemData.find(&"driftwood_sword"), 1)
	GameState.give_item(ItemData.find(&"scroll_weapon_60"), 1)
	var slot := ItemSlot.new()
	add_child_autofree(slot)
	slot.kind = ItemData.Kind.EQUIP
	slot.index = _bag_index(&"driftwood_sword")
	var scroll_data: Dictionary = {"item_id": &"scroll_weapon_60", "kind": ItemData.Kind.USE, "index": _bag_index(&"scroll_weapon_60")}
	assert_true(slot.takes_scroll(scroll_data))
	assert_true(slot._can_drop_data(Vector2.ZERO, scroll_data))
	slot.index = 20  # empty
	assert_false(slot.takes_scroll(scroll_data))


func test_take_some_splits_a_stack() -> void:
	GameState.inventory.clear()
	GameState.give_item(ItemData.find(&"kelp_tonic"), 10)
	var at: int = _bag_index(&"kelp_tonic")
	var part: Dictionary = GameState.inventory.take_some(ItemData.Kind.USE, at, 4)
	assert_eq(int(part["count"]), 4)
	assert_eq(GameState.inventory.count_of(&"kelp_tonic"), 6)
	var rest: Dictionary = GameState.inventory.take_some(ItemData.Kind.USE, at, 99)
	assert_eq(int(rest["count"]), 6)
	assert_eq(GameState.inventory.count_of(&"kelp_tonic"), 0)


func test_quest_parcels_cannot_be_dropped() -> void:
	GameState.level = 30
	var quest: QuestData = QuestData.find(&"bram_parcel")
	GameState.quests[quest.id] = {"state": GameState.QUEST_ACTIVE, "kills": 0}
	GameState.inventory.add(ItemData.find(quest.parcel), 1)
	var item: ItemData = ItemData.find(quest.parcel)
	var index: int = _bag_index(quest.parcel)
	assert_ne(GameState.drop_problem(item.kind, index), "")
	assert_true(GameState.drop_from_bag(item.kind, index, 1).is_empty())
	assert_eq(GameState.inventory.count_of(quest.parcel), 1)


func test_dropped_gear_keeps_roll_and_scrolls_when_picked_up() -> void:
	var drop: ItemDrop = (load(ItemDrop.SCENE_PATH) as PackedScene).instantiate()
	drop.item = ItemData.find(&"driftwood_sword")
	drop.bonus = {&"attack": 2}
	drop.extra = {"scroll": {&"attack": 3}, "used": 1, "wins": 1}
	drop.from_hero = true
	add_child_autoqfree(drop)
	assert_eq(drop.lifetime, drop.hero_drop_lifetime, "a dropped item lasts longer")
	assert_gte(drop.collect_delay, drop.hero_drop_delay)
	assert_eq(drop.bonus, {&"attack": 2}, "not rolled again")
	assert_true(drop.pick_up(false))
	var at: int = _bag_index(&"driftwood_sword")
	assert_eq(int(GameState.inventory.extra_at(ItemData.Kind.EQUIP, at)["wins"]), 1)


func test_rare_pieces_ask_first() -> void:
	var plain: ItemData = ItemData.find(&"kelp_tonic")
	assert_false(DropDialog.needs_confirm(plain, {}))
	for file: String in DirAccess.get_files_at("res://data/items/"):
		var item: ItemData = load("res://data/items/" + file.trim_suffix(".remap")) as ItemData
		if item != null and item.is_gear() and item.rarity >= ItemData.Rarity.RARE:
			assert_true(DropDialog.needs_confirm(item, {}))
			return
	fail_test("no rare gear found")


func test_card_marks_changes_with_arrows_and_upgrades_with_pips() -> void:
	var sword: ItemData = ItemData.find(&"driftwood_sword")
	var rows: Array[Array] = ItemTooltip.compare_rows(sword, {&"attack": 5}, {}, sword)
	var arrows: Array = rows.filter(func(row: Array) -> bool: return row.size() > 3 and row[3].has("arrow"))
	assert_eq(arrows.size(), 1)
	assert_eq(int(arrows[0][3]["arrow"]), 1)
	var card: Array[Array] = ItemTooltip.rows(sword, {}, {"scroll": {&"attack": 3}, "used": 2, "wins": 1}, 30, &"blade")
	var pips: Array = card.filter(func(row: Array) -> bool: return row.size() > 3 and row[3].has("pips"))
	assert_eq(pips.size(), 1)
	assert_eq(pips[0][3]["pips"], [2, 1, sword.upgrade_slots])
	assert_true(card.any(func(row: Array) -> bool: return String(row[0]).begins_with("Scrolls: 1 of 2 worked")))
