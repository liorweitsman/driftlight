extends GutTest
## Shop services: Bag Expansions, the Lantern Wisp pet and the two reset tomes (GameState.use_service).

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	state.progress_enabled = false
	add_child_autofree(state)


func test_every_service_item_exists_is_expensive_and_has_an_icon() -> void:
	for item_id: StringName in GameState.SERVICE_ITEMS:
		var item: ItemData = ItemData.find(item_id)
		assert_not_null(item, "%s exists" % item_id)
		if item == null:
			continue
		assert_true(item.is_service(), "%s is a service" % item_id)
		assert_true(item.is_usable(), "%s can be used" % item_id)
		assert_gte(item.buy_price, 100000, "%s costs a lot" % item_id)
		assert_lt(item.price, item.buy_price / 10, "%s sells back for little" % item_id)
		assert_not_null(item.icon, "%s has an icon" % item_id)


func test_a_bag_expansion_adds_eight_slots_up_to_the_cap() -> void:
	var bag: ItemData = ItemData.find(&"bag_expansion_use")
	assert_eq(state.use_service(bag), "")
	assert_eq(state.inventory.size_of(ItemData.Kind.USE), 32)
	assert_eq(state.inventory.size_of(ItemData.Kind.EQUIP), 24, "only its own tab grows")
	while state.inventory.size_of(ItemData.Kind.USE) < Inventory.MAX_SLOTS:
		assert_eq(state.use_service(bag), "")
	assert_ne(state.use_service(bag), "", "a full-size tab says no (and the item goes back)")


func test_expanded_slots_hold_items_and_survive_saving() -> void:
	state.inventory.expand(ItemData.Kind.ETC)
	var dict: Dictionary = state.inventory.to_dict()
	assert_eq(int(dict["sizes"]["Etc"]), 32)
	var again := Inventory.new()
	again.from_dict(dict)
	assert_eq(again.size_of(ItemData.Kind.ETC), 32)
	assert_false(Inventory.new().to_dict().has("sizes"), "unexpanded bags save just like before")


func test_the_pet_joins_once() -> void:
	var wisp: ItemData = ItemData.find(&"lantern_wisp")
	watch_signals(state)
	assert_eq(state.use_service(wisp), "")
	assert_eq(state.pet, &"lantern_wisp")
	assert_signal_emitted(state, "pet_changed")
	assert_ne(state.use_service(wisp), "", "a second wisp isn't used up")


func test_the_skill_tome_gives_every_spent_point_back() -> void:
	state.skill_ranks[&"some_skill"] = 3
	state.skill_ranks[&"other_skill"] = 2
	state.skill_points = 1
	state.quick_slots[0] = &"some_skill"
	assert_eq(state.use_service(ItemData.find(&"skill_reset_tome")), "")
	assert_eq(state.skill_points, 6)
	assert_true(state.skill_ranks.is_empty())
	assert_eq(state.quick_slots[0], &"", "forgotten skills leave the quick slots")
	assert_ne(state.use_service(ItemData.find(&"skill_reset_tome")), "", "nothing to give back: not used up")


func test_the_stat_tome_gives_every_spent_point_back() -> void:
	state.ability_points = 5
	for i: int in 3:
		state.add_stat_point(&"might")
	state.add_stat_point(&"focus")
	assert_eq(state.use_service(ItemData.find(&"stat_reset_tome")), "")
	assert_eq(state.ability_points, 5)
	assert_eq(state.base_stat(&"might"), state.starting_stat)
	assert_ne(state.use_service(ItemData.find(&"stat_reset_tome")), "", "nothing to give back: not used up")


func test_the_wisp_gathers_items_near_the_hero() -> void:
	var hero := Node2D.new()
	add_child_autofree(hero)
	var drop: ItemDrop = preload("res://scenes/pickups/item_drop.tscn").instantiate()
	drop.item = ItemData.find(&"kelp_tonic")
	drop.count = 2
	drop.position = Vector2(60, 0)
	add_child_autoqfree(drop)
	drop.set_age(drop.collect_delay + 1.0)
	var pet := LootPet.new()
	pet.hero = hero
	add_child_autofree(pet)
	var before: int = GameState.inventory.count_of(&"kelp_tonic")
	for i: int in 60:
		pet._physics_process(1.0 / 60.0)
	assert_eq(GameState.inventory.count_of(&"kelp_tonic"), before + 2, "the wisp put it in the bag")
	assert_true(not is_instance_valid(drop) or drop.is_queued_for_deletion())
	GameState.inventory.remove(&"kelp_tonic", 2)


func test_star_drops_are_rare_and_fit_the_hero() -> void:
	var hush: Enemy = load("res://scenes/enemies/hush.tscn").instantiate()
	assert_almost_eq(hush.star_drop_chance, 0.005, 0.0001, "0.5% of defeats")
	hush.free()
	assert_eq(Enemy.pick_star(Enemy.STAR_IDS, 1, 0.9).id, &"tinwhirl_stars", "a new hero gets the first stars")
	for roll: float in [0.0, 0.5, 0.99]:
		assert_lte(Enemy.pick_star(Enemy.STAR_IDS, 27, roll).required_level, 27, "never stars above the hero's level")
	assert_eq(Enemy.pick_star(Enemy.STAR_IDS, 99, 0.999).id, &"thunderwing_stars")
	for star_id: StringName in Enemy.STAR_IDS:
		assert_true(ItemData.find(star_id) != null and ItemData.find(star_id).is_star(), "%s is a star" % star_id)
