class_name QuestRewards
extends Resource
## The prize every quest adds on top of its fixed rewards: a random weapon, piece of gear or upgrade
## scrolls, always one the hero's class can use (there is no trading, so nothing else is any good),
## sized to the quest's level. Tuned in data/quest_rewards.tres; picked when the quest is handed in.

const PATH: String = "res://data/quest_rewards.tres"
const GEAR_FOLDER: String = "res://data/items/"
## The kinds of prize, in the order of the `kind_chances` export.
enum Prize { WEAPON, GEAR, SCROLLS }

static var _default: QuestRewards
static var _gear: Array[ItemData] = []

@export_group("What kind of prize")
## Chance of each kind of prize: a class weapon, a piece of armour, upgrade scrolls (relative weights).
@export var kind_chances: Array[float] = [0.4, 0.35, 0.25]
@export_group("Gear level")
## The prize's level can rise above the quest's level by up to this many levels when you are higher (levels).
@export var level_reach: int = 5
## Gear is picked from pieces needing at most this many levels less than the prize level (levels).
@export var level_window: int = 12
## How much more likely each rarity is (Common .. Legendary): rarer pieces come by luck.
@export var rarity_weights: Array[float] = [1.0, 0.8, 0.45, 0.2, 0.08]
@export_group("Scrolls")
## One scroll, plus one more for every this many quest levels (levels).
@export var scroll_level_step: int = 20
## Scroll ids by how strong they are: safe (100%), even (60%) and risky (10%).
@export var scroll_tiers: Array[String] = ["100", "60", "10"]
## Quest level from which 60% and 10% scrolls can come (levels; same order as scroll_tiers).
@export var scroll_tier_levels: Array[int] = [1, 12, 35]
## Weapon scrolls are this many times as likely as each other slot's.
@export var weapon_scroll_weight: float = 2.0
@export_group("")


static func get_default() -> QuestRewards:
	if _default == null:
		_default = load(PATH) as QuestRewards
	return _default


## The level a quest's prize is made for: the quest's own level, or up to `level_reach` more if the hero is higher.
func prize_level(quest_level: int, hero_level: int) -> int:
	return clampi(hero_level, quest_level, quest_level + level_reach)


## Gear of this slot kind (weapons or the rest) the class can wear at `level`, close to it.
func gear_choices(job: StringName, level: int, weapons: bool) -> Array[ItemData]:
	var out: Array[ItemData] = []
	for item: ItemData in all_gear():
		if (item.slot == ItemData.Slot.WEAPON) != weapons:
			continue
		if item.required_level > level or item.required_level < level - level_window:
			continue
		if ItemData.wear_problem(item, level, job) == "":
			out.append(item)
	return out


## Picks a prize: [ItemData, count]. Always something the class can use.
func pick(job: StringName, quest_level: int, hero_level: int, rng: RandomNumberGenerator) -> Array:
	var level: int = prize_level(quest_level, hero_level)
	var kind: Prize = _weighted(kind_chances, rng) as Prize
	if kind != Prize.SCROLLS:
		var choices: Array[ItemData] = gear_choices(job, level, kind == Prize.WEAPON)
		if choices.is_empty():
			choices = gear_choices(job, level, kind != Prize.WEAPON)
		if not choices.is_empty():
			return [_pick_gear(choices, level, rng), 1]
	return [_pick_scroll(quest_level, rng), scroll_count(quest_level)]


## How many scrolls a scroll prize holds.
func scroll_count(quest_level: int) -> int:
	return 1 + quest_level / maxi(1, scroll_level_step)


## Higher-level and commoner pieces are likelier; rare ones come by luck.
func _pick_gear(choices: Array[ItemData], level: int, rng: RandomNumberGenerator) -> ItemData:
	var weights: Array[float] = []
	for item: ItemData in choices:
		var closeness: float = 1.0 + float(level_window - (level - item.required_level)) / float(maxi(1, level_window))
		weights.append(closeness * rarity_weights[clampi(item.rarity, 0, rarity_weights.size() - 1)])
	return choices[_weighted(weights, rng)]


func _pick_scroll(quest_level: int, rng: RandomNumberGenerator) -> ItemData:
	var tiers: Array[String] = []
	for i: int in scroll_tiers.size():
		if quest_level >= scroll_tier_levels[i]:
			tiers.append(scroll_tiers[i])
	var tier: String = tiers[rng.randi_range(0, tiers.size() - 1)]
	var slots: Array[String] = ["weapon", "hat", "coat", "gloves", "shoes"]
	var weights: Array[float] = [weapon_scroll_weight, 1.0, 1.0, 1.0, 1.0]
	return ItemData.find(StringName("scroll_%s_%s" % [slots[_weighted(weights, rng)], tier]))


static func _weighted(weights: Array[float], rng: RandomNumberGenerator) -> int:
	var total: float = 0.0
	for w: float in weights:
		total += maxf(w, 0.0)
	var roll: float = rng.randf() * total
	for i: int in weights.size():
		roll -= maxf(weights[i], 0.0)
		if roll < 0.0:
			return i
	return weights.size() - 1


## Every piece of gear in the game (exported builds list files as name.tres.remap).
static func all_gear() -> Array[ItemData]:
	if _gear.is_empty():
		for file: String in DirAccess.get_files_at(GEAR_FOLDER):
			var name: String = file.trim_suffix(".remap")
			if not name.ends_with(".tres"):
				continue
			var item: ItemData = ItemData.find(StringName(name.get_basename()))
			if item != null and item.is_gear() and item.price > 0:
				_gear.append(item)
	return _gear
