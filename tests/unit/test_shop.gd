extends GutTest
## Buying and selling with embers, and townspeople.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)


func test_buying_costs_embers() -> void:
	var tonic: ItemData = ItemData.find(&"kelp_tonic")
	var before: int = state.inventory.count_of(&"kelp_tonic")
	state.add_embers(tonic.buy_price * 2)
	assert_true(Shop.buy(state, tonic, 2))
	assert_eq(state.embers, 0)
	assert_eq(state.inventory.count_of(&"kelp_tonic"), before + 2)


func test_cannot_buy_without_enough_embers() -> void:
	var tonic: ItemData = ItemData.find(&"kelp_tonic")
	var before: int = state.inventory.count_of(&"kelp_tonic")
	state.add_embers(tonic.buy_price - 1)
	assert_false(Shop.buy(state, tonic, 1))
	assert_eq(state.embers, tonic.buy_price - 1, "nothing paid")
	assert_eq(state.inventory.count_of(&"kelp_tonic"), before)


func test_selling_gives_embers() -> void:
	var dust: ItemData = ItemData.find(&"hush_dust")
	state.inventory.add(dust, 3)
	assert_eq(Shop.sell(state, &"hush_dust", 5), 3, "only sells what you have")
	assert_eq(state.embers, dust.price * 3)
	assert_eq(state.inventory.count_of(&"hush_dust"), 0)


func test_spend_embers_refuses_more_than_you_have() -> void:
	state.add_embers(5)
	assert_false(state.spend_embers(6))
	assert_true(state.spend_embers(5))
	assert_eq(state.embers, 0)


func test_town_has_a_shopkeeper_and_a_trainer() -> void:
	var town: Node = autofree(load("res://scenes/levels/windward_isles/windlight.tscn").instantiate())
	var roles: Array = []
	for npc: Node in town.get_node("Npcs").get_children():
		roles.append((npc as Npc).role)
		if (npc as Npc).role == Npc.Role.SHOP:
			for item_id: StringName in (npc as Npc).shop_items:
				assert_gt(ItemData.find(item_id).buy_price, 0, "%s has a price" % item_id)
	assert_has(roles, Npc.Role.SHOP)
	assert_has(roles, Npc.Role.TRAINER)
