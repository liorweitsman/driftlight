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
	var leftover: int = state.give_item(item, count)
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


## Sells the one item in a bag slot (a particular piece of gear). Returns false if it can't be sold.
static func sell_at(state: Node, kind: int, index: int) -> bool:
	var inventory: Inventory = state.inventory
	var item: ItemData = ItemData.find(inventory.slot(kind, index).get("id", &""))
	if item == null or item.price <= 0:
		return false
	var count: int = int(inventory.take(kind, index)["count"])
	state.add_embers(count * item.price)
	return true
