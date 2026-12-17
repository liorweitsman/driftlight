class_name Dailies
extends RefCounted
## Daily challenges: each day gives three, picked from TEMPLATES by the date (the same three all
## day, new ones tomorrow). A challenge counts a counter from where it stood when the day's
## challenges were rolled. Finishing all three gives a bonus chest and grows your streak.

## [id, text (%d = target), counter, base target, extra per level, needs]
## needs: "" anyone, "class" a hero with a class, "thief" Thieves only.
const TEMPLATES: Array[Array] = [
	[&"hunt", "Defeat %s creatures", &"kills", 40, 1.0, ""],
	[&"elite", "Defeat %s elite creatures", &"elites", 2, 0.0, ""],
	[&"gather", "Pick up %s items", &"pickups", 20, 0.2, ""],
	[&"embers", "Earn %s embers", &"embers_earned", 100, 20.0, ""],
	[&"quest", "Finish %s quest", &"quests", 1, 0.0, ""],
	[&"skills", "Use skills %s times", &"casts", 40, 0.5, "class"],
	[&"travel", "Enter %s maps", &"room_entries", 12, 0.0, ""],
	[&"stars", "Throw %s stars", &"stars_thrown", 80, 1.0, "thief"],
]
## Challenges a day.
const PER_DAY: int = 3
## The bonus chest for finishing all three: one of these scrolls...
const CHEST_SCROLLS: Array[StringName] = [&"scroll_weapon_60", &"scroll_weapon_60", &"scroll_coat_60",
	&"scroll_hat_60", &"scroll_gloves_60", &"scroll_shoes_60", &"scroll_weapon_10"]


static func find(id: StringName) -> Array:
	for entry: Array in TEMPLATES:
		if entry[0] == id:
			return entry
	return []


static func eligible(entry: Array, job: StringName) -> bool:
	match String(entry[5]):
		"class":
			return job != Jobs.WANDERER
		"thief":
			return job == Jobs.THIEF
	return true


## The day's challenge ids for a date ("2026-12-16") and class: always the same for the same inputs.
static func pick(date: String, job: StringName) -> Array[StringName]:
	var pool: Array[StringName] = []
	for entry: Array in TEMPLATES:
		if eligible(entry, job):
			pool.append(entry[0])
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(date)
	var out: Array[StringName] = []
	while out.size() < PER_DAY and not pool.is_empty():
		out.append(pool.pop_at(rng.randi_range(0, pool.size() - 1)))
	return out


static func target_for(entry: Array, level: int) -> int:
	return int(entry[3] + floorf(entry[4] * level))


static func text(entry: Array, target: int) -> String:
	var line: String = entry[1] % Fmt.num(target)
	return line + "s" if target > 1 and line.ends_with("quest") else line


## Embers for one finished challenge.
static func reward_embers(level: int) -> int:
	return 60 + 15 * level


## The day before `date` ("2026-12-16" -> "2026-12-15").
static func day_before(date: String) -> String:
	var unix: int = Time.get_unix_time_from_datetime_string(date + "T12:00:00")
	return Time.get_date_string_from_unix_time(unix - 86400)
