extends GutTest
## Throwing stars: the items, which stack a throw uses, the extra damage, the elements, where they
## come from, and saving the chosen stack.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)


func _all_stars() -> Array[ItemData]:
	var out: Array[ItemData] = []
	for file: String in DirAccess.get_files_at("res://data/items/"):
		var item: ItemData = load("res://data/items/" + file.trim_suffix(".remap"))
		if item.is_star():
			out.append(item)
	return out


func _make_thief(at_level: int) -> void:
	state.job = Jobs.THIEF
	state.level = at_level


func test_there_are_several_tiers_and_every_element() -> void:
	var stars: Array[ItemData] = _all_stars()
	assert_gte(stars.size(), 8)
	var by_element: Dictionary = {}
	for star: ItemData in stars:
		by_element[star.element] = int(by_element.get(star.element, 0)) + 1
		assert_eq(star.kind, ItemData.Kind.USE, "%s goes in the Use tab" % star.id)
		assert_eq(star.jobs, [Jobs.THIEF] as Array[StringName], "%s is for Thieves" % star.id)
		assert_gt(star.max_stack, 100, "%s stacks high" % star.id)
		assert_not_null(star.icon, "%s has an icon" % star.id)
		assert_true(ResourceLoader.exists("res://assets/items/%s_thrown.png" % star.id), "%s has a flying picture" % star.id)
	for element: StringName in [&"", &"fire", &"frost", &"storm"]:
		assert_gte(int(by_element.get(element, 0)), 2, "at least two tiers of '%s' stars" % element)


func test_stronger_stars_need_a_higher_level() -> void:
	var stars: Array[ItemData] = _all_stars()
	stars.sort_custom(func(a: ItemData, b: ItemData) -> bool: return a.required_level < b.required_level)
	assert_eq(stars[0].required_level, Jobs.ADVANCE_LEVEL, "the first stars come with the Thief class")
	for i: int in range(1, stars.size()):
		assert_gte(stars[i].throw_attack, stars[i - 1].throw_attack, "%s is no weaker than %s" % [stars[i].id, stars[i - 1].id])


func test_every_star_drops_or_is_sold() -> void:
	var found: Dictionary = {}
	for file: String in DirAccess.get_files_at("res://data/loot/"):
		var table: LootTable = load("res://data/loot/" + file.trim_suffix(".remap"))
		for item_id: StringName in table.item_ids:
			found[item_id] = true
	for star: ItemData in _all_stars():
		assert_true(found.has(star.id) or star.buy_price > 0, "%s can be found or bought" % star.id)
		assert_true(found.has(star.id), "%s drops from a creature" % star.id)


func test_only_thieves_of_the_right_level_throw() -> void:
	var star: ItemData = ItemData.find(&"ember_stars")
	assert_ne(state.star_problem(star), "", "a Wanderer can't throw")
	_make_thief(star.required_level - 1)
	assert_eq(state.star_problem(star), "Needs level %d." % star.required_level)
	_make_thief(star.required_level)
	assert_eq(state.star_problem(star), "")


func test_a_throw_uses_the_chosen_stars_then_any_others() -> void:
	_make_thief(30)
	assert_null(state.current_star(), "no stars, nothing to throw")
	state.give_item(ItemData.find(&"tinwhirl_stars"), 50)
	state.give_item(ItemData.find(&"rime_stars"), 5)
	assert_eq(state.current_star().id, &"tinwhirl_stars", "the first stack by default")
	assert_eq(state.choose_star(&"rime_stars"), "")
	assert_eq(state.current_star().id, &"rime_stars", "the chosen stack")
	state.inventory.remove(&"rime_stars", 5)
	assert_eq(state.current_star().id, &"tinwhirl_stars", "back to the others when it runs out")


func test_stars_too_high_for_you_are_skipped() -> void:
	_make_thief(12)
	state.give_item(ItemData.find(&"glacier_stars"), 10)
	assert_null(state.current_star())
	assert_ne(state.choose_star(&"glacier_stars"), "")


func test_star_attack_adds_to_the_hit() -> void:
	_make_thief(20)
	assert_gt(state.damage_range(10).y, state.damage_range().y)
	assert_eq(Player.throw_damage(100, 90), 90)
	assert_eq(Player.throw_damage(1, 10), 1, "always at least 1")


func test_the_chosen_stars_are_saved() -> void:
	_make_thief(20)
	state.give_item(ItemData.find(&"ember_stars"), 20)
	state.choose_star(&"ember_stars")
	var data: Dictionary = state.to_dict()
	state.from_dict({})
	assert_eq(state.star_id, &"")
	state.from_dict(data)
	assert_eq(state.star_id, &"ember_stars")
	assert_eq(state.inventory.count_of(&"ember_stars"), 20)


func test_a_thrown_star_carries_its_element() -> void:
	var star: ItemData = ItemData.find(&"spark_stars")
	var shot: Projectile = Projectile.throw_star(self, Vector2.ZERO, -1.0, star, 30, false, 300.0, 200.0, 2, 3.0)
	autofree(shot)
	assert_eq(shot.element, &"storm")
	assert_eq(shot.pierce_left, 2)
	assert_eq(shot.velocity, Vector2(-300, 0))
	assert_lt(shot.spin, 0.0, "spins the way it flies")


func test_fire_burns_and_frost_freezes() -> void:
	var enemy: Enemy = load("res://scenes/enemies/hush.tscn").instantiate()
	add_child_autofree(enemy)
	var before: int = enemy.health.current
	enemy.apply_element(&"fire", 8)
	assert_true(enemy.is_burning())
	for i: int in enemy.burn_ticks:
		enemy._tick_burn(enemy.burn_interval)
	assert_false(enemy.is_burning(), "burning ends")
	assert_eq(enemy.health.current, maxi(0, before - enemy.burn_ticks * Enemy.burn_damage(8, enemy.burn_share)))
	enemy.apply_element(&"frost", 8)
	assert_true(enemy.is_frozen())
	assert_true(enemy.is_stunned(), "a frozen creature can't move")


func test_thieves_get_a_throw_key_and_touch_button() -> void:
	assert_true(InputMap.has_action(&"throw"))
	assert_has(KeyBindings.action_names(), &"throw")
	var actions: Array = TouchControls.BUTTONS.map(func(entry: Array) -> StringName: return entry[1])
	assert_has(actions, &"throw")
