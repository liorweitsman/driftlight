extends GutTest
## Elite creatures: rare, bigger, tougher, with better rewards; never bosses, never outside maps.

const ROOM: String = "res://scenes/levels/rope_shoals/shoals_01_landing_isle.tscn"


func _spawn(name: String) -> Enemy:
	var enemy: Enemy = load("res://scenes/enemies/%s.tscn" % name).instantiate()
	add_child_autofree(enemy)
	return enemy


func test_an_elite_is_tougher_and_worth_more() -> void:
	var plain: Enemy = _spawn("snapclaw")
	var elite: Enemy = _spawn("snapclaw")
	assert_false(plain.is_elite, "not on a map, so never by chance")
	elite.make_elite()
	assert_true(elite.is_elite)
	assert_eq(elite.health.max_health, int(round(plain.health.max_health * elite.elite_health)))
	assert_eq(elite.health.current, elite.health.max_health, "starts full")
	assert_eq(elite.xp_reward, int(round(plain.xp_reward * elite.elite_reward)))
	assert_gt(elite.ember_drop, plain.ember_drop)
	assert_gt(elite.scale.x, plain.scale.x)
	assert_not_null(elite.get_node_or_null("EliteTag"))
	elite.make_elite()
	assert_eq(elite.xp_reward, int(round(plain.xp_reward * elite.elite_reward)), "only once")


func test_elite_scrolls_exist() -> void:
	for id: StringName in Enemy.ELITE_SCROLLS + Enemy.RARE_ELITE_SCROLLS:
		assert_not_null(ItemData.find(id), "%s exists" % id)


func test_bosses_are_never_elite() -> void:
	var room: Room = load(ROOM).instantiate()
	add_child_autofree(room)
	var boss: Enemy = load("res://scenes/enemies/prism_warden.tscn").instantiate()
	boss.elite_chance = 1.0
	room.add_child(boss)
	assert_false(boss.is_elite)


func test_creatures_on_a_map_can_be_elite() -> void:
	var room: Room = load(ROOM).instantiate()
	add_child_autofree(room)
	var enemy: Enemy = load("res://scenes/enemies/hush.tscn").instantiate()
	enemy.elite_chance = 1.0
	room.add_child(enemy)
	assert_true(enemy.is_elite)
