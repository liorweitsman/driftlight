class_name Progress
extends RefCounted
## Long-term progress kept in the save: counters (creatures defeated, items found, quests...),
## creatures defeated per kind, items found per id (the collection log), unlocked achievements and
## the daily challenges. GameState updates it (GameState.record) and gives the rewards.

## Counter name -> amount (e.g. &"kills", &"pickups", &"casts").
var counts: Dictionary = {}
## Creature kind -> how many you've defeated.
var kills_by_kind: Dictionary = {}
## Item id -> how many you've found (picked up or earned).
var items_found: Dictionary = {}
## Achievement id -> the date it was unlocked.
var unlocked: Dictionary = {}
## The date of the current daily challenges ("" = none rolled yet).
var daily_date: String = ""
## The day's challenge ids.
var daily_ids: Array[StringName] = []
## Each challenge's target.
var daily_targets: Array[int] = []
## Each challenge's counter value when the day began.
var daily_starts: Array[int] = []
## Ids finished today.
var daily_done: Array[StringName] = []
## True once today's bonus chest was given.
var daily_chest: bool = false
## Days in a row with all three challenges done, and the last such day.
var streak: int = 0
var last_full_day: String = ""


func count(counter: StringName) -> int:
	return int(counts.get(counter, 0))


func add(counter: StringName, amount: int = 1) -> void:
	if amount > 0:
		counts[counter] = count(counter) + amount


func note_kill(kind: StringName) -> void:
	if kind != &"":
		kills_by_kind[kind] = int(kills_by_kind.get(kind, 0)) + 1


func note_item(item_id: StringName, amount: int) -> void:
	if item_id != &"" and amount > 0:
		items_found[item_id] = int(items_found.get(item_id, 0)) + amount


## How far challenge `i` has come today, given the counter's current value.
func daily_progress(i: int, current: int) -> int:
	return clampi(current - daily_starts[i], 0, daily_targets[i])


func to_dict() -> Dictionary:
	return {
		"counts": counts.duplicate(), "kills": kills_by_kind.duplicate(), "items": items_found.duplicate(),
		"unlocked": unlocked.duplicate(), "daily_date": daily_date,
		"daily_ids": daily_ids.map(func(s: StringName) -> String: return String(s)),
		"daily_targets": daily_targets.duplicate(), "daily_starts": daily_starts.duplicate(),
		"daily_done": daily_done.map(func(s: StringName) -> String: return String(s)),
		"daily_chest": daily_chest, "streak": streak, "last_full_day": last_full_day,
	}


static func from_dict(data: Variant) -> Progress:
	var p := Progress.new()
	if not data is Dictionary:
		return p
	p.counts = _names_to_ints(data.get("counts"))
	p.kills_by_kind = _names_to_ints(data.get("kills"))
	p.items_found = _names_to_ints(data.get("items"))
	var saved_unlocked: Variant = data.get("unlocked")
	if saved_unlocked is Dictionary:
		for id: Variant in saved_unlocked:
			if not Achievements.find(StringName(str(id))).is_empty():
				p.unlocked[StringName(str(id))] = str(saved_unlocked[id])
	p.daily_date = str(data.get("daily_date", ""))
	for id: Variant in _array(data.get("daily_ids")):
		p.daily_ids.append(StringName(str(id)))
	for n: Variant in _array(data.get("daily_targets")):
		p.daily_targets.append(int(n))
	for n: Variant in _array(data.get("daily_starts")):
		p.daily_starts.append(int(n))
	for id: Variant in _array(data.get("daily_done")):
		p.daily_done.append(StringName(str(id)))
	if p.daily_targets.size() != p.daily_ids.size() or p.daily_starts.size() != p.daily_ids.size():
		p.daily_date = ""  # a broken day is rolled again
	p.daily_chest = bool(data.get("daily_chest", false))
	p.streak = int(data.get("streak", 0))
	p.last_full_day = str(data.get("last_full_day", ""))
	return p


static func _array(value: Variant) -> Array:
	return value if value is Array else []


static func _names_to_ints(value: Variant) -> Dictionary:
	var out: Dictionary = {}
	if value is Dictionary:
		for key: Variant in value:
			out[StringName(str(key))] = int(value[key])
	return out
