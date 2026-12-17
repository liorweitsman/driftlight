class_name Inventory
extends RefCounted
## What the player carries: three tabs (Equip, Use, Etc) of fixed slots. A slot is an empty
## Dictionary or {"id": StringName, "count": int}, plus "bonus" (a GearRolls roll) and "extra"
## (Upgrades from scrolls) for gear that has them. Items of one kind stack up to max_stack; rolled
## or upgraded gear never stacks.

signal changed

## Slots in each tab at the start (Bag Expansion items add EXPAND_STEP at a time, up to MAX_SLOTS).
const SLOTS: int = 24
const EXPAND_STEP: int = 8
const MAX_SLOTS: int = 96

var _tabs: Dictionary[int, Array] = {}
## How many slots each tab has (kind -> count); saved with the inventory as "sizes".
var _sizes: Dictionary[int, int] = {}


func _init() -> void:
	clear()


func clear() -> void:
	for kind: int in ItemData.Kind.values():
		var slots: Array[Dictionary] = []
		slots.resize(SLOTS)
		_tabs[kind] = slots
		_sizes[kind] = SLOTS
	changed.emit()


## Slots in tab `kind`.
func size_of(kind: int) -> int:
	return _sizes.get(kind, SLOTS)


## Adds EXPAND_STEP slots to tab `kind`. Returns false when it already has MAX_SLOTS.
func expand(kind: int) -> bool:
	if size_of(kind) >= MAX_SLOTS:
		return false
	_resize(kind, mini(size_of(kind) + EXPAND_STEP, MAX_SLOTS))
	changed.emit()
	return true


func _resize(kind: int, count: int) -> void:
	var slots: Array = _tabs[kind]
	var old: int = slots.size()
	slots.resize(count)
	for i: int in range(old, count):
		slots[i] = {}
	_sizes[kind] = count


## Adds `count` of `item`: first onto stacks it already has, then into empty slots. `bonus` is
## a gear roll and `extra` its scroll upgrades; a piece with either gets a slot of its own.
## Returns how many did not fit (0 when everything was added).
func add(item: ItemData, count: int = 1, bonus: Dictionary = {}, extra: Dictionary = {}) -> int:
	if item == null or count <= 0:
		return count
	var slots: Array = _tabs[item.kind]
	var left: int = count
	if not bonus.is_empty() or not extra.is_empty():
		for i: int in slots.size():
			if (slots[i] as Dictionary).is_empty():
				var piece: Dictionary = {"id": item.id, "count": 1}
				if not bonus.is_empty():
					piece["bonus"] = bonus.duplicate()
				if not extra.is_empty():
					piece["extra"] = extra.duplicate(true)
				slots[i] = piece
				changed.emit()
				return count - 1
		return count
	for slot: Dictionary in slots:
		if left > 0 and slot.get("id", &"") == item.id and slot["count"] < item.max_stack \
				and not slot.has("bonus") and not slot.has("extra"):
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


## The scroll upgrades of the item in a slot (empty when it has none).
func extra_at(kind: int, index: int) -> Dictionary:
	return _tabs[kind][index].get("extra", {})


## Sets the scroll upgrades of the gear in a slot (reading a scroll onto it in the bag).
func set_extra(kind: int, index: int, extra: Dictionary) -> void:
	var content: Dictionary = _tabs[kind][index]
	if content.is_empty():
		return
	if extra.is_empty():
		content.erase("extra")
	else:
		content["extra"] = extra
	changed.emit()


## Takes up to `count` from one slot (dropping part of a stack). Returns what was taken: the slot's
## contents with "count" set to the amount (an empty Dictionary if the slot was free).
func take_some(kind: int, index: int, count: int) -> Dictionary:
	var content: Dictionary = _tabs[kind][index]
	if content.is_empty() or count <= 0:
		return {}
	var have: int = int(content["count"])
	if count >= have:
		return take(kind, index)
	var part: Dictionary = content.duplicate(true)
	part["count"] = count
	content["count"] = have - count
	changed.emit()
	return part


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
				[String(s["id"]), int(s["count"]), GearRolls.to_save(s.get("bonus", {})), Upgrades.to_save(s.get("extra", {}))]
				if s.has("bonus") or s.has("extra") else [String(s["id"]), int(s["count"])]))
	var sizes: Dictionary = {}
	for kind: int in _sizes:
		if _sizes[kind] != SLOTS:
			sizes[ItemData.kind_name(kind as ItemData.Kind)] = _sizes[kind]
	if not sizes.is_empty():
		out["sizes"] = sizes
	return out


func from_dict(data: Dictionary) -> void:
	clear()
	var sizes: Variant = data.get("sizes", {})  # save version 3 on; earlier saves have SLOTS in each tab
	for kind: int in _tabs:
		if sizes is Dictionary:
			var wanted: int = int((sizes as Dictionary).get(ItemData.kind_name(kind as ItemData.Kind), SLOTS))
			_resize(kind, clampi(wanted, SLOTS, MAX_SLOTS))
		var saved: Variant = data.get(ItemData.kind_name(kind as ItemData.Kind), [])
		if not saved is Array:
			continue
		for i: int in mini(size_of(kind), (saved as Array).size()):
			var entry: Variant = saved[i]
			if entry is Array and entry.size() >= 2 and ItemData.find(StringName(str(entry[0]))) != null:
				_tabs[kind][i] = {"id": StringName(str(entry[0])), "count": int(entry[1])}
				var bonus: Dictionary = GearRolls.clean(entry[2]) if entry.size() >= 3 else {}
				var extra: Dictionary = Upgrades.clean(entry[3]) if entry.size() >= 4 else {}
				if not bonus.is_empty():
					_tabs[kind][i]["count"] = 1
					_tabs[kind][i]["bonus"] = bonus
				if not extra.is_empty():
					_tabs[kind][i]["count"] = 1
					_tabs[kind][i]["extra"] = extra
	changed.emit()
