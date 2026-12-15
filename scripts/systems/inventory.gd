class_name Inventory
extends RefCounted
## What the player carries: three tabs (Equip, Use, Etc) of fixed slots. A slot is an empty
## Dictionary or {"id": StringName, "count": int}, plus "bonus" (a GearRolls roll) for gear with
## rolled bonuses. Items of one kind stack up to max_stack; rolled gear never stacks.

signal changed

## Slots in each tab.
const SLOTS: int = 24

var _tabs: Dictionary[int, Array] = {}


func _init() -> void:
	clear()


func clear() -> void:
	for kind: int in ItemData.Kind.values():
		var slots: Array[Dictionary] = []
		slots.resize(SLOTS)
		_tabs[kind] = slots
	changed.emit()


## Adds `count` of `item`: first onto stacks it already has, then into empty slots. `bonus` is
## a gear roll; a piece with one gets a slot of its own.
## Returns how many did not fit (0 when everything was added).
func add(item: ItemData, count: int = 1, bonus: Dictionary = {}) -> int:
	if item == null or count <= 0:
		return count
	var slots: Array = _tabs[item.kind]
	var left: int = count
	if not bonus.is_empty():
		for i: int in slots.size():
			if (slots[i] as Dictionary).is_empty():
				slots[i] = {"id": item.id, "count": 1, "bonus": bonus.duplicate()}
				changed.emit()
				return count - 1
		return count
	for slot: Dictionary in slots:
		if left > 0 and slot.get("id", &"") == item.id and slot["count"] < item.max_stack and not slot.has("bonus"):
			var put: int = mini(left, item.max_stack - int(slot["count"]))
			slot["count"] += put
			left -= put
	for i: int in slots.size():
		if left > 0 and (slots[i] as Dictionary).is_empty():
			var put: int = mini(left, item.max_stack)
			slots[i] = {"id": item.id, "count": put}
			left -= put
	if left != count:
		changed.emit()
	return left


## Removes up to `count` of the item with this id. Returns how many were removed.
func remove(item_id: StringName, count: int = 1) -> int:
	var removed: int = 0
	for kind: int in _tabs:
		var slots: Array = _tabs[kind]
		for i in range(slots.size() - 1, -1, -1):
			var slot: Dictionary = slots[i]
			if removed < count and slot.get("id", &"") == item_id:
				var take: int = mini(count - removed, int(slot["count"]))
				slot["count"] -= take
				removed += take
				if slot["count"] <= 0:
					slots[i] = {}
	if removed > 0:
		changed.emit()
	return removed


func count_of(item_id: StringName) -> int:
	var total: int = 0
	for kind: int in _tabs:
		for slot: Dictionary in _tabs[kind]:
			if slot.get("id", &"") == item_id:
				total += int(slot["count"])
	return total


## Every different item you carry, in tab and slot order.
func item_ids() -> Array[StringName]:
	var ids: Array[StringName] = []
	for kind: int in _tabs:
		for entry: Dictionary in _tabs[kind]:
			var id: StringName = entry.get("id", &"")
			if id != &"" and not id in ids:
				ids.append(id)
	return ids


## Empties one slot and returns what was in it (an empty Dictionary if it was free).
func take(kind: int, index: int) -> Dictionary:
	var content: Dictionary = _tabs[kind][index]
	if content.is_empty():
		return content
	_tabs[kind][index] = {}
	changed.emit()
	return content


## The gear roll of the item in a slot (empty when it has none).
func bonus_at(kind: int, index: int) -> Dictionary:
	return _tabs[kind][index].get("bonus", {})


## The slot at `index` of a tab (an empty Dictionary when it's free).
func slot(kind: int, index: int) -> Dictionary:
	return _tabs[kind][index]


## Swaps two slots of one tab (dragging an item to another slot).
func swap(kind: int, a: int, b: int) -> void:
	if a == b:
		return
	var slots: Array = _tabs[kind]
	var held: Dictionary = slots[a]
	slots[a] = slots[b]
	slots[b] = held
	changed.emit()


func free_slots(kind: int) -> int:
	return _tabs[kind].filter(func(s: Dictionary) -> bool: return s.is_empty()).size()


func to_dict() -> Dictionary:
	var out: Dictionary = {}
	for kind: int in _tabs:
		out[ItemData.kind_name(kind as ItemData.Kind)] = _tabs[kind].map(
			func(s: Dictionary) -> Variant: return null if s.is_empty() else (
				[String(s["id"]), int(s["count"]), GearRolls.to_save(s["bonus"])] if s.has("bonus")
				else [String(s["id"]), int(s["count"])]))
	return out


func from_dict(data: Dictionary) -> void:
	clear()
	for kind: int in _tabs:
		var saved: Variant = data.get(ItemData.kind_name(kind as ItemData.Kind), [])
		if not saved is Array:
			continue
		for i: int in mini(SLOTS, (saved as Array).size()):
			var entry: Variant = saved[i]
			if entry is Array and entry.size() >= 2 and ItemData.find(StringName(str(entry[0]))) != null:
				_tabs[kind][i] = {"id": StringName(str(entry[0])), "count": int(entry[1])}
				var bonus: Dictionary = GearRolls.clean(entry[2]) if entry.size() >= 3 else {}
				if not bonus.is_empty():
					_tabs[kind][i]["count"] = 1
					_tabs[kind][i]["bonus"] = bonus
	changed.emit()
