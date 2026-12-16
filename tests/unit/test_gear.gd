extends GutTest
## Gear: wearing and taking off, requirements, stat bonuses, saving, and rarity in loot.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_gear_save.json"
## Every gear id that saves may hold. Items were renamed (2026-12-16) by display name only, so saved
## gear keeps loading: never take an id off this list; give a new item a new id instead.
const SAVED_GEAR_IDS: Array[StringName] = [
	&"acorn_helm", &"anchor_broadsword", &"aurora_blade", &"aurora_mantle", &"aurora_quill", &"aurora_scribe",
	&"aurora_striders", &"barkplate_vest", &"bellwright_helm", &"bramble_shivs", &"breezy_shirt",
	&"briarwood_brush", &"caravan_bow", &"coral_kris", &"coralback_crushers", &"coralfang_sabre",
	&"crystal_gauntlets", &"driftwalker_sandals", &"driftwood_shivs", &"driftwood_sword", &"dunecutter",
	&"dunewalker_boots", &"elderbranch_bow", &"eldergrove_circlet", &"fernstep_boots", &"frostbite_fangs",
	&"frostfeather_quill", &"frostpeak_tiara", &"fur_parka", &"gale_saber", &"galebrow_fleece",
	&"glacier_cleaver", &"glassstep_boots", &"glassweave_gloves", &"glasswing_hood", &"glidewind_skates",
	&"glowcap_antler_crown", &"gull_bandana", &"gullwing_daggers", &"gustgrip_gloves", &"halo_circlet",
	&"heartglass_bow", &"heartshard_fangs", &"heatwave_striders", &"hibiscus_crown", &"icehorn_plate",
	&"icicle_blade", &"icicle_shivs", &"kelp_boots", &"knit_beanie", &"leafcrown_hood", &"linen_wrap",
	&"lumen_bow", &"mirage_bow", &"mirage_fangs", &"mossbark_blade", &"mossweave_cloak", &"mothsilk_gloves",
	&"nomad_robe", &"northwind_bow", &"palmstring_bow", &"patched_vest", &"pearl_gloves", &"pincer_gauntlets",
	&"pinebough_bow", &"prism_edge", &"prism_mail", &"prism_visor", &"ramhorn_gauntlets", &"reed_brush",
	&"reedpen_staff", &"rimeback_mantle", &"rootwalker_boots", &"rope_gloves", &"sailcloth_cap",
	&"sailmaker_mitts", &"sandcloth_gloves", &"sandsea_crown", &"sandstride_sandals", &"sandviper_kris",
	&"scarab_circlet", &"scarabshell_cuirass", &"seawind_longbow", &"shardcloth_robe", &"shardglass_brush",
	&"shardglass_shivs", &"shellfin_brush", &"snowflake_circlet", &"snowshoe_boots", &"sovereign_sunstriders",
	&"spineguard_bracers", &"spore_quill", &"squall_fangs", &"squidink_quill", &"starchart_quill",
	&"stormcaller_brush", &"stormweave_coat", &"straw_sunhat", &"sunfall_diadem", &"sunforged_glaive",
	&"surfskimmer_boots", &"tern_feather_hat", &"tern_talon_daggers", &"thorn_knuckles", &"thornfang_daggers",
	&"thornheart_greatsword", &"tidebreaker", &"tidecloth_tunic", &"trade_wind_bow", &"turtleshell_mail",
	&"undertow_fangs", &"vinegrip_gloves", &"warden_edge", &"wardenglass_crown", &"willow_bow",
	&"windstep_boots", &"woolly_mittens", &"yewheart_bow",
	&"rudder_cleaver",
]

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)


func after_each() -> void:
	state.delete_save(TEST_SAVE_PATH)


func _give(item_id: StringName) -> void:
	state.inventory.add(ItemData.find(item_id), 1)


func _reach_level(target: int) -> void:
	while state.level < target:
		state.add_xp(state.xp_to_next(state.level) - state.xp)


func test_every_gear_item_has_an_icon_a_slot_and_one_per_stack() -> void:
	for file: String in DirAccess.get_files_at("res://data/items/"):
		var item: ItemData = load("res://data/items/" + file)
		if item.kind == ItemData.Kind.EQUIP:
			assert_true(item.is_gear(), "%s has a slot" % item.id)
			assert_not_null(item.icon, "%s has an icon" % item.id)
			assert_eq(item.max_stack, 1, "%s doesn't stack" % item.id)


func test_every_gear_id_a_save_can_hold_still_loads() -> void:
	for item_id: StringName in SAVED_GEAR_IDS:
		var item: ItemData = ItemData.find(item_id)
		assert_not_null(item, "%s still exists" % item_id)
		if item != null:
			assert_true(item.is_gear(), "%s is still gear" % item_id)


func test_every_gear_icon_is_its_own_drawing() -> void:
	var seen: Dictionary = {}
	for file: String in DirAccess.get_files_at("res://data/items/"):
		var item: ItemData = load("res://data/items/" + file)
		if item.is_gear():
			var md5: String = FileAccess.get_md5(item.icon.resource_path)
			assert_false(seen.has(md5), "%s has the same icon as %s" % [item.id, seen.get(md5, "")])
			seen[md5] = item.id
	assert_gt(seen.size(), 100)


func test_wearing_a_weapon_raises_damage_and_swaps_the_old_one_back() -> void:
	var bare: Vector2i = state.damage_range()
	_give(&"driftwood_sword")
	assert_eq(state.equip(&"driftwood_sword"), "")
	assert_eq(state.inventory.count_of(&"driftwood_sword"), 0, "it left the inventory")
	assert_gt(state.damage_range().y, bare.y)
	_reach_level(6)
	_give(&"gale_saber")
	assert_eq(state.equip(&"gale_saber"), "")
	assert_eq(state.inventory.count_of(&"driftwood_sword"), 1, "the old sword came back")
	assert_eq(state.attack_power(), ItemData.find(&"gale_saber").attack)


func test_requirements_level_and_class() -> void:
	_give(&"gale_saber")
	assert_eq(state.equip(&"gale_saber"), "Needs level 6.")
	_reach_level(10)
	_give(&"reed_brush")
	assert_eq(state.equip(&"reed_brush"), "Mage only.")
	state.choose_job(&"ink")
	assert_eq(state.equip(&"reed_brush"), "")


func test_choosing_a_class_takes_off_a_weapon_it_cannot_use() -> void:
	_give(&"driftwood_sword")
	state.equip(&"driftwood_sword")
	_reach_level(10)
	state.choose_job(&"wind")
	assert_false(state.equipped.has(ItemData.Slot.WEAPON))
	assert_eq(state.inventory.count_of(&"driftwood_sword"), 1)


func test_gear_bonuses_add_to_stats_defense_hp_and_speed() -> void:
	_reach_level(8)
	var might: int = state.stat(&"might")
	var hp: int = state.max_hp()
	_give(&"stormweave_coat")
	state.equip(&"stormweave_coat")
	assert_eq(state.stat(&"might"), might + 2)
	assert_eq(state.base_stat(&"might"), might - 0, "base stat unchanged")
	assert_eq(state.max_hp(), hp + 15 + 3 * state.hp_per_vitality)
	assert_almost_eq(state.defense(), 0.05, 0.001)
	_give(&"windstep_boots")
	state.equip(&"windstep_boots")
	assert_almost_eq(state.speed_multiplier(), 1.08, 0.001)


func test_spending_a_point_doesnt_bake_in_gear() -> void:
	_reach_level(8)
	_give(&"stormweave_coat")
	state.equip(&"stormweave_coat")
	var base: int = state.base_stat(&"might")
	state.add_stat_point(&"might")
	assert_eq(state.base_stat(&"might"), base + 1)
	state.unequip(ItemData.Slot.COAT)
	assert_eq(state.stat(&"might"), base + 1)


func test_taking_off_needs_room() -> void:
	_give(&"sailcloth_cap")
	state.equip(&"sailcloth_cap")
	var filler: ItemData = ItemData.find(&"patched_vest")
	while state.inventory.free_slots(ItemData.Kind.EQUIP) > 0:
		state.inventory.add(filler, 1)
	assert_false(state.unequip(ItemData.Slot.HAT))
	assert_true(state.equipped.has(ItemData.Slot.HAT))


func test_worn_gear_is_saved() -> void:
	_give(&"kelp_boots")
	state.equip(&"kelp_boots")
	state.save_game(TEST_SAVE_PATH)
	state.reset()
	assert_true(state.equipped.is_empty())
	assert_true(state.load_game(TEST_SAVE_PATH))
	assert_eq(state.equipped.get(ItemData.Slot.SHOES, &""), &"kelp_boots")


func test_rarer_gear_drops_less_often() -> void:
	for path: String in ["res://data/loot/hush_loot.tres", "res://data/loot/gustling_loot.tres",
			"res://data/loot/shardling_loot.tres", "res://data/loot/prism_moth_loot.tres"]:
		_check_rarity_order(load(path) as LootTable)


func _check_rarity_order(table: LootTable) -> void:
	var by_rarity: Dictionary[int, float] = {}
	for i: int in table.item_ids.size():
		var item: ItemData = ItemData.find(table.item_ids[i])
		assert_not_null(item, "loot item %s exists" % table.item_ids[i])
		if item.is_gear():
			by_rarity[item.rarity] = maxf(by_rarity.get(item.rarity, 0.0), table.chances[i])
	var rarities: Array[int] = by_rarity.keys()
	rarities.sort()
	for k: int in range(1, rarities.size()):
		assert_lt(by_rarity[rarities[k]], by_rarity[rarities[k - 1]], "rarity %d is rarer" % rarities[k])


func test_details_text_lists_bonuses_and_needs() -> void:
	var text: String = ItemData.find(&"reed_brush").details_text()
	assert_string_contains(text, "Uncommon Weapon")
	assert_string_contains(text, "Attack 26")
	assert_string_contains(text, "Focus +2")
	assert_string_contains(text, "Mage")


func test_every_area_drops_gear_for_every_slot() -> void:
	var areas: Dictionary = {
		"Windward Isles": ["res://data/loot/hush_loot.tres", "res://data/loot/gustling_loot.tres"],
		"Glass Reach": ["res://data/loot/shardling_loot.tres", "res://data/loot/prism_moth_loot.tres"],
	}
	for area: String in areas:
		var slots: Dictionary = {}
		for path: String in areas[area]:
			var table: LootTable = load(path)
			for item_id: StringName in table.item_ids:
				var item: ItemData = ItemData.find(item_id)
				if item.is_gear():
					slots[item.slot] = true
		for slot: int in [ItemData.Slot.WEAPON, ItemData.Slot.HAT, ItemData.Slot.COAT,
				ItemData.Slot.GLOVES, ItemData.Slot.SHOES]:
			assert_true(slots.has(slot), "%s drops something for slot %d" % [area, slot])


func test_gear_bought_in_a_shop_is_rolled_and_costs_more_than_it_sells_for() -> void:
	var cap: ItemData = ItemData.find(&"sailcloth_cap")
	assert_gt(cap.buy_price, cap.price)
	const BOUGHT: int = 8
	state.embers = cap.buy_price * BOUGHT
	var rolled: int = 0
	for k: int in BOUGHT:
		assert_true(Shop.buy(state, cap, 1))
	assert_eq(state.embers, 0)
	for k: int in BOUGHT:
		var slot: Dictionary = state.inventory.slot(ItemData.Kind.EQUIP, k)
		assert_eq(slot.get("id"), &"sailcloth_cap", "each bought piece is its own slot")
		rolled += 1 if slot.has("bonus") else 0
	# A roll can land exactly on the base values (then nothing is stored); eight in a row almost never do.
	assert_gt(rolled, 0, "bought pieces are rolled")


func _all_weapons() -> Array[ItemData]:
	var out: Array[ItemData] = []
	for file: String in DirAccess.get_files_at("res://data/items/"):
		var item: ItemData = load("res://data/items/" + file.trim_suffix(".remap"))
		if item.kind == ItemData.Kind.EQUIP and item.slot == ItemData.Slot.WEAPON:
			out.append(item)
	return out


func _only(item: ItemData, job: StringName) -> bool:
	return item.jobs.size() == 1 and item.jobs[0] == job


func test_thieves_wield_daggers_not_swords() -> void:
	assert_eq(ItemData.wear_problem(ItemData.find(&"driftwood_shivs"), 1, &"thief"), "")
	assert_ne(ItemData.wear_problem(ItemData.find(&"driftwood_sword"), 1, &"thief"), "", "swords are not for Thieves")
	assert_ne(ItemData.wear_problem(ItemData.find(&"driftwood_shivs"), 1, &"blade"), "", "daggers are Thief only")
	for item: ItemData in _all_weapons():
		if &"thief" in item.jobs:
			assert_true(_only(item, &"thief"), "%s: Thief weapons are daggers" % item.id)


func test_every_bow_has_a_dagger_pair_at_the_same_level_and_rarity() -> void:
	var daggers: Dictionary = {}
	for item: ItemData in _all_weapons():
		if _only(item, &"thief"):
			daggers["%d/%d/%d" % [item.required_level, item.rarity, item.attack]] = item.id
	for item: ItemData in _all_weapons():
		if _only(item, &"wind"):
			var key: String = "%d/%d/%d" % [item.required_level, item.rarity, item.attack]
			assert_true(daggers.has(key), "a dagger pair matches %s (level/rarity/attack %s)" % [item.id, key])


func test_every_dagger_drops_somewhere() -> void:
	var dropped: Dictionary = {}
	for file: String in DirAccess.get_files_at("res://data/loot/"):
		var table: LootTable = load("res://data/loot/" + file.trim_suffix(".remap"))
		for item_id: StringName in table.item_ids:
			dropped[item_id] = true
	for item: ItemData in _all_weapons():
		if &"thief" in item.jobs:
			assert_true(dropped.has(item.id), "%s drops from a creature" % item.id)


func test_a_thief_save_with_a_sword_puts_the_sword_in_the_bag() -> void:
	var data: Dictionary = state.to_dict()
	data["job"] = "thief"
	data["equipped"] = {ItemData.SLOT_NAMES[ItemData.Slot.WEAPON]: "driftwood_sword"}
	state.from_dict(data)
	assert_false(state.equipped.has(ItemData.Slot.WEAPON), "the old sword comes off")
	assert_eq(state.inventory.count_of(&"driftwood_sword"), 1, "and goes in the bag")


func test_thieves_strike_with_a_dagger_stab() -> void:
	assert_eq(Jobs.attack_effect(&"thief"), &"stab")
	assert_eq(Jobs.attack_effect(&"blade"), &"slash")
	var frames: SpriteFrames = load("res://assets/sprites/slash/slash_frames.tres")
	assert_true(frames.has_animation(&"stab") and frames.has_animation(&"slash"))
