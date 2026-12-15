class_name Shop
extends RefCounted
## Buying and selling with embers. Works on any GameState-like node (so tests can use their own).


## Buys `count` of an item. Fails (and changes nothing) without enough embers or bag space.
static func buy(state: Node, item: ItemData, count: int) -> bool:
	if item == null or count <= 0 or item.buy_price <= 0:
		return false
	var cost: int = item.buy_price * count
	if state.embers < cost:
		return false
	var inventory: Inventory = state.inventory
	var leftover: int = inventory.add(item, count)
	if leftover > 0:
		inventory.remove(item.id, count - leftover)
		return false
	state.spend_embers(cost)
	return true


## Sells up to `count` of an item for its price each. Returns how many were sold.
static func sell(state: Node, item_id: StringName, count: int) -> int:
	var item: ItemData = ItemData.find(item_id)
	if item == null or count <= 0:
		return 0
	var inventory: Inventory = state.inventory
	var sold: int = inventory.remove(item_id, count)
	state.add_embers(sold * item.price)
	return sold
