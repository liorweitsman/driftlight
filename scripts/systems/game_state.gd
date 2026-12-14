extends Node
## Progress that lasts between rooms and deaths: level and experience, mana, embers (money),
## abilities, the last lighthouse you rested at, and the embers you dropped when you last died.
## Registered as the autoload "GameState", so any script can use it.

signal embers_changed(amount: int)
signal ability_unlocked(ability: StringName)
signal lost_embers_changed
signal xp_changed(level: int, xp: int, needed: int)
signal leveled_up(level: int)
signal mana_changed(current: int, maximum: int)
signal quick_slots_changed
## Stats or ability points changed (HP, MP and damage may have too).
signal stats_changed
## Key bindings changed (HUD key labels refresh).
signal keys_changed

## The four stats, in the order the stats window shows them.
const STAT_NAMES: Array[StringName] = [&"might", &"finesse", &"focus", &"vitality"]

## Number of quick slots on the HUD (keys 1-4 by default).
const QUICK_SLOT_COUNT: int = 4

const SAVE_PATH: String = "user://save.json"
const SAVE_VERSION: int = 1

@export_group("Leveling")
## Experience needed to go from level 1 to level 2.
@export var xp_base: int = 15
## How much more experience each next level needs (1.4 = 40% more per level).
@export var xp_growth: float = 1.4
## Ability points gained per level, spent on stats in the stats window.
@export var ability_points_per_level: int = 5
@export_group("Stats")
## Each stat's value at the start of the game.
@export var starting_stat: int = 4
## Hit points before Vitality and levels.
@export var base_max_hp: int = 30
## Extra hit points per point of Vitality.
@export var hp_per_vitality: int = 5
## Extra hit points per level gained.
@export var hp_per_level: int = 6
## Mana before Focus and levels. Skills spend it.
@export var base_max_mana: int = 10
## Extra mana per point of Focus.
@export var mp_per_focus: int = 3
## Extra maximum mana per level gained.
@export var mana_per_level: int = 4
@export_group("Damage")
## Attack of the weapon in hand (the bare Wanderer's blade until gear exists).
@export var weapon_attack: int = 12
## Extra damage per point of Might (0.08 = +8%).
@export var might_damage_bonus: float = 0.08
## Lowest hit as a share of the highest, before Finesse (0..1).
@export var base_mastery: float = 0.5
## Mastery added per point of Finesse.
@export var mastery_per_finesse: float = 0.03
## Mastery never goes above this.
@export var max_mastery: float = 0.9
## Chance of a critical hit before Finesse (0..1).
@export var base_crit_chance: float = 0.05
## Critical chance added per point of Finesse.
@export var crit_per_finesse: float = 0.01
## A critical hit deals this many times the damage.
@export var crit_multiplier: float = 1.5

var level: int = 1
var xp: int = 0
var mana: int = 10
var embers: int = 0
## Might, Finesse, Focus, Vitality.
var stats: Dictionary[StringName, int] = {}
## Points not yet spent on stats.
var ability_points: int = 0
var abilities: Dictionary = {}
var checkpoint_room: String = ""
var checkpoint_position: Vector2 = Vector2.ZERO
var lost_embers: int = 0
var lost_embers_room: String = ""
var lost_embers_position: Vector2 = Vector2.ZERO
## What you carry (Equip / Use / Etc tabs).
var inventory: Inventory = Inventory.new()
## Item id on each quick slot ("" = empty).
var quick_slots: Array[StringName] = []

@export_group("New game")
## Items you start with: id -> count.
@export var starting_items: Dictionary[StringName, int] = {&"kelp_tonic": 5, &"skyberry_juice": 3}
## Items on the quick slots at the start.
@export var starting_quick_slots: Array[StringName] = [&"kelp_tonic", &"skyberry_juice", &"", &""]


func _ready() -> void:
	KeyBindings.load_saved()
	reset()


func add_embers(amount: int) -> void:
	if amount <= 0:
		return
	embers += amount
	embers_changed.emit(embers)


## On death, the embers you carry are left where you fell. Any embers you had dropped
## before and never picked up are gone for good: you only get one chance to recover them.
func drop_embers_on_death(room: String, at_position: Vector2) -> void:
	lost_embers = embers
	lost_embers_room = room if embers > 0 else ""
	lost_embers_position = at_position
	embers = 0
	embers_changed.emit(embers)
	lost_embers_changed.emit()


func has_lost_embers_in(room: String) -> bool:
	return lost_embers > 0 and lost_embers_room == room


## Picks the dropped embers back up and returns how many were recovered.
func recover_lost_embers() -> int:
	var recovered: int = lost_embers
	lost_embers = 0
	lost_embers_room = ""
	lost_embers_changed.emit()
	add_embers(recovered)
	return recovered


func unlock_ability(ability: StringName) -> void:
	if has_ability(ability):
		return
	abilities[ability] = true
	ability_unlocked.emit(ability)


func has_ability(ability: StringName) -> bool:
	return abilities.get(ability, false)


func set_checkpoint(room: String, at_position: Vector2) -> void:
	checkpoint_room = room
	checkpoint_position = at_position


## Experience needed to finish `at_level` (to reach the next level).
func xp_to_next(at_level: int) -> int:
	return int(round(xp_base * pow(xp_growth, at_level - 1)))


func max_mana() -> int:
	return base_max_mana + mp_per_focus * stat(&"focus") + mana_per_level * (level - 1)


func max_hp() -> int:
	return base_max_hp + hp_per_vitality * stat(&"vitality") + hp_per_level * (level - 1)


func stat(stat_name: StringName) -> int:
	return stats.get(stat_name, starting_stat)


## Spends one ability point on a stat. Returns false if there are no points or no such stat.
func add_stat_point(stat_name: StringName) -> bool:
	if ability_points <= 0 or not stat_name in STAT_NAMES:
		return false
	ability_points -= 1
	stats[stat_name] = stat(stat_name) + 1
	if stat_name == &"focus":
		mana = mini(mana + mp_per_focus, max_mana())
		mana_changed.emit(mana, max_mana())
	stats_changed.emit()
	return true


## Lowest and highest damage of a normal hit with the current stats.
func damage_range() -> Vector2i:
	var high: int = int(round(weapon_attack * (1.0 + might_damage_bonus * stat(&"might"))))
	var mastery: float = minf(max_mastery, base_mastery + mastery_per_finesse * stat(&"finesse"))
	return Vector2i(maxi(1, int(round(high * mastery))), high)


func crit_chance() -> float:
	return clampf(base_crit_chance + crit_per_finesse * stat(&"finesse"), 0.0, 1.0)


## Rolls one hit: [damage, is_critical].
func roll_damage(rng: RandomNumberGenerator) -> Array:
	var spread: Vector2i = damage_range()
	var amount: int = rng.randi_range(spread.x, spread.y)
	var critical: bool = rng.randf() < crit_chance()
	if critical:
		amount = int(round(amount * crit_multiplier))
	return [amount, critical]


## Adds up to `amount` mana (never above the maximum). Returns how much was added.
func restore_mana(amount: int) -> int:
	var added: int = clampi(amount, 0, max_mana() - mana)
	if added > 0:
		mana += added
		mana_changed.emit(mana, max_mana())
	return added


## Spends `amount` mana if there is enough. Returns false (and spends nothing) otherwise.
func spend_mana(amount: int) -> bool:
	if amount > mana:
		return false
	mana -= amount
	mana_changed.emit(mana, max_mana())
	return true


func set_quick_slot(index: int, item_id: StringName) -> void:
	if index < 0 or index >= QUICK_SLOT_COUNT:
		return
	for i: int in QUICK_SLOT_COUNT:  # an item sits on one slot at a time
		if quick_slots[i] == item_id:
			quick_slots[i] = &""
	quick_slots[index] = item_id
	quick_slots_changed.emit()


## Adds experience and levels up as many times as it fills the bar. Returns levels gained.
func add_xp(amount: int) -> int:
	if amount <= 0:
		return 0
	xp += amount
	var gained: int = 0
	while xp >= xp_to_next(level):
		xp -= xp_to_next(level)
		level += 1
		gained += 1
		ability_points += ability_points_per_level
		mana = max_mana()
		leveled_up.emit(level)
	xp_changed.emit(level, xp, xp_to_next(level))
	if gained > 0:
		mana_changed.emit(mana, max_mana())
		stats_changed.emit()
	return gained


func reset() -> void:
	level = 1
	xp = 0
	stats.clear()
	for stat_name: StringName in STAT_NAMES:
		stats[stat_name] = starting_stat
	ability_points = 0
	stats_changed.emit()
	mana = max_mana()
	xp_changed.emit(level, xp, xp_to_next(level))
	mana_changed.emit(mana, max_mana())
	embers = 0
	abilities = {}
	checkpoint_room = ""
	checkpoint_position = Vector2.ZERO
	lost_embers = 0
	lost_embers_room = ""
	lost_embers_position = Vector2.ZERO
	embers_changed.emit(embers)
	lost_embers_changed.emit()
	inventory.clear()
	for item_id: StringName in starting_items:
		inventory.add(ItemData.find(item_id), starting_items[item_id])
	quick_slots.assign(starting_quick_slots)
	quick_slots.resize(QUICK_SLOT_COUNT)
	quick_slots_changed.emit()


func to_dict() -> Dictionary:
	return {
		"version": SAVE_VERSION,
		"level": level,
		"xp": xp,
		"mana": mana,
		"stats": stats.duplicate(),
		"ability_points": ability_points,
		"embers": embers,
		"abilities": abilities.keys().map(func(a: Variant) -> String: return str(a)),
		"checkpoint_room": checkpoint_room,
		"checkpoint_position": [checkpoint_position.x, checkpoint_position.y],
		"lost_embers": lost_embers,
		"lost_embers_room": lost_embers_room,
		"lost_embers_position": [lost_embers_position.x, lost_embers_position.y],
		"inventory": inventory.to_dict(),
		"quick_slots": quick_slots.map(func(q: StringName) -> String: return String(q)),
	}


func from_dict(data: Dictionary) -> void:
	reset()
	level = maxi(1, int(data.get("level", 1)))
	xp = int(data.get("xp", 0))
	var saved_stats: Variant = data.get("stats")
	if saved_stats is Dictionary:
		for stat_name: StringName in STAT_NAMES:
			stats[stat_name] = int(saved_stats.get(String(stat_name), starting_stat))
	ability_points = int(data.get("ability_points", 0))
	stats_changed.emit()
	mana = clampi(int(data.get("mana", max_mana())), 0, max_mana())
	xp_changed.emit(level, xp, xp_to_next(level))
	mana_changed.emit(mana, max_mana())
	embers = int(data.get("embers", 0))
	for ability: Variant in data.get("abilities", []):
		abilities[StringName(str(ability))] = true
	checkpoint_room = str(data.get("checkpoint_room", ""))
	checkpoint_position = _to_vector(data.get("checkpoint_position", [0, 0]))
	lost_embers = int(data.get("lost_embers", 0))
	lost_embers_room = str(data.get("lost_embers_room", ""))
	lost_embers_position = _to_vector(data.get("lost_embers_position", [0, 0]))
	embers_changed.emit(embers)
	lost_embers_changed.emit()
	if data.get("inventory") is Dictionary:
		inventory.from_dict(data["inventory"])
	var saved_slots: Variant = data.get("quick_slots")
	if saved_slots is Array:
		for i: int in mini(QUICK_SLOT_COUNT, (saved_slots as Array).size()):
			quick_slots[i] = StringName(str(saved_slots[i]))
		quick_slots_changed.emit()


func save_game(path: String = SAVE_PATH) -> Error:
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify(to_dict(), "\t"))
	return OK


## Loads a save if one exists. Returns false when there is no valid save.
func load_game(path: String = SAVE_PATH) -> bool:
	if not FileAccess.file_exists(path):
		return false
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		return false
	from_dict(parsed)
	return true


func delete_save(path: String = SAVE_PATH) -> void:
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))


func _to_vector(value: Variant) -> Vector2:
	if value is Array and value.size() == 2:
		return Vector2(float(value[0]), float(value[1]))
	return Vector2.ZERO
