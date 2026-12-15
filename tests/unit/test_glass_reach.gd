extends GutTest
## The Glass Reach: its creatures, their loot, and gear that grows with the continent's levels.

const SWORD_TIER_1: Array[StringName] = [&"driftwood_sword", &"gale_saber", &"anchor_broadsword"]
const SWORD_TIER_2: Array[StringName] = [&"prism_edge", &"aurora_blade"]


func _spawn(path: String) -> Enemy:
	var enemy: Enemy = (load(path) as PackedScene).instantiate() as Enemy
	add_child_autofree(enemy)
	return enemy


func test_shardling_crawls_and_moth_flies() -> void:
	assert_true(_spawn("res://scenes/enemies/shardling.tscn") is Hush, "the Shardling crawls like a Hush")
	assert_true(_spawn("res://scenes/enemies/prism_moth.tscn") is Floater, "the Prism Moth floats")


func test_glass_creatures_are_tougher_and_worth_more() -> void:
	var hush: Enemy = _spawn("res://scenes/enemies/hush.tscn")
	var gustling: Enemy = _spawn("res://scenes/enemies/gustling.tscn")
	for pair: Array in [[_spawn("res://scenes/enemies/shardling.tscn"), hush],
			[_spawn("res://scenes/enemies/prism_moth.tscn"), gustling]]:
		var strong: Enemy = pair[0]
		var weak: Enemy = pair[1]
		assert_gt(strong.get_node("Health").max_health, weak.get_node("Health").max_health)
		assert_gt(strong.xp_reward, weak.xp_reward)
		assert_not_null(strong.loot)


func test_glass_reach_swords_hit_harder_than_windward_swords() -> void:
	var best_old: int = 0
	for id: StringName in SWORD_TIER_1:
		best_old = maxi(best_old, ItemData.find(id).attack)
	for id: StringName in SWORD_TIER_2:
		var item: ItemData = ItemData.find(id)
		assert_gt(item.attack, best_old, "%s is stronger" % id)
		assert_gte(item.required_level, 12, "%s needs level 12+" % id)


func test_vessa_sells_the_new_potions() -> void:
	var town: Node = (load("res://scenes/levels/glass_reach/prism_hollow.tscn") as PackedScene).instantiate()
	add_child_autofree(town)
	var vessa: Npc = town.find_child("Vessa", true, false) as Npc
	assert_not_null(vessa)
	if vessa != null:
		assert_has(vessa.shop_items, &"glow_tonic")
		assert_has(vessa.shop_items, &"crystal_dew")
