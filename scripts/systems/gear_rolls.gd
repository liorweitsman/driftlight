class_name GearRolls
extends Resource
## How gear bonuses are rolled when a piece of gear is found, bought or given as a reward, so two
## copies of the same item can be a little better or worse. The tuning lives in
## data/gear_rolls.tres; a roll is a Dictionary of changes, e.g. {&"attack": 2, &"might": -1}.

const PATH: String = "res://data/gear_rolls.tres"
## Quality words, from worst to best, chosen by how good the roll is (see quality_name).
const QUALITY_NAMES: Array[String] = ["Chipped", "", "Fine", "Superb", "Flawless"]
## (Flawless: every bonus at its best plus an extra line.)

static var _default: GearRolls

@export_group("Rolling the item's own bonuses")
## How far each bonus the item already has can move, as a fraction of it (0.2 = up to 20% either way).
@export var spread: float = 0.2
## Smallest move for a bonus, so small bonuses can roll too (points).
@export var min_spread: int = 1
@export_group("Extra bonus line")
## Chance of one extra stat line, by rarity (Common .. Legendary), from 0 to 1.
@export var extra_line_chance: Array[float] = [0.12, 0.2, 0.3, 0.45, 0.65]
## Stats an extra line can add.
@export var extra_fields: Array[StringName] = [&"might", &"finesse", &"focus", &"vitality", &"max_hp", &"max_mp"]
## Each extra stat's points are multiplied by this (same order as extra_fields; HP and MP come in bigger numbers).
@export var extra_scales: Array[int] = [1, 1, 1, 1, 5, 5]
## Largest extra line: 1 point plus 1 more for each this many levels the item needs (levels).
@export var extra_level_step: int = 6
@export_group("Quality words")
## How much an extra line adds to a roll's score (1.0 = as much as one bonus rolled to its best).
@export var extra_line_weight: float = 0.5
## Score (from -1 to 1) needed for "Fine".
@export var fine_score: float = 0.3
## Score needed for "Superb".
@export var superb_score: float = 0.8
## Score at or below which a roll is "Chipped".
@export var chipped_score: float = -0.34
@export_group("Quality tier")
## Rarity steps a "Fine" roll lifts a piece's shown tier (its name colour and glow), so good rolls stand out.
@export var fine_step: int = 1
## Rarity steps a "Superb" roll lifts the shown tier.
@export var superb_step: int = 2
## Rarity steps a "Flawless" roll lifts the shown tier (4 = always Legendary).
@export var flawless_step: int = 4
@export_group("")


static func get_default() -> GearRolls:
	if _default == null:
		_default = load(PATH) as GearRolls
	return _default


## A new roll for `item` (empty for anything that isn't gear).
func roll(item: ItemData, rng: RandomNumberGenerator) -> Dictionary:
	var out: Dictionary = {}
	if item == null or not item.is_gear():
		return out
	for entry: Array in ItemData.BONUS_FIELDS:
		var field: StringName = entry[0]
		var base: int = item.gear_value(field)
		if base <= 0:
			continue
		var reach: int = _reach(base)
		var change: int = rng.randi_range(maxi(-reach, 1 - base), reach)
		if change != 0:
			out[field] = change
	if rng.randf() < extra_line_chance[clampi(item.rarity, 0, extra_line_chance.size() - 1)]:
		var pick: int = rng.randi_range(0, extra_fields.size() - 1)
		var field: StringName = extra_fields[pick]
		var amount: int = rng.randi_range(1, extra_line_max(item)) * extra_scales[pick]
		out[field] = int(out.get(field, 0)) + amount
	return out


## Biggest extra line (before scaling) an item of this level can roll.
func extra_line_max(item: ItemData) -> int:
	return 1 + item.required_level / maxi(1, extra_level_step)


## How good a roll is, from -1 (every bonus at its lowest) to 1 (every bonus at its highest).
## An extra line counts as `extra_line_weight` of a full step up.
func score(item: ItemData, bonus: Dictionary) -> float:
	var total: float = 0.0
	var lines: int = 0
	for entry: Array in ItemData.BONUS_FIELDS:
		var field: StringName = entry[0]
		var base: int = item.gear_value(field)
		if base > 0:
			lines += 1
			total += float(bonus.get(field, 0)) / float(_reach(base))
		elif int(bonus.get(field, 0)) > 0:
			total += extra_line_weight
	return clampf(total / float(maxi(lines, 1)), -1.0, 1.0)


## A word for how good a roll is ("" for an ordinary one), shown before the item's name.
func quality_name(item: ItemData, bonus: Dictionary) -> String:
	if bonus.is_empty():
		return ""
	var value: float = score(item, bonus)
	if value <= chipped_score:
		return QUALITY_NAMES[0]
	if is_flawless(item, bonus):
		return QUALITY_NAMES[4]
	if value >= superb_score:
		return QUALITY_NAMES[3]
	if value >= fine_score:
		return QUALITY_NAMES[2]
	return QUALITY_NAMES[1]


## How many rarity steps this roll lifts the piece's shown tier (0 for ordinary or chipped rolls).
func tier_step(item: ItemData, bonus: Dictionary) -> int:
	match quality_name(item, bonus):
		"Fine":
			return fine_step
		"Superb":
			return superb_step
		"Flawless":
			return flawless_step
	return 0


## Every bonus the item has rolled to its best, plus an extra line: the rarest roll.
func is_flawless(item: ItemData, bonus: Dictionary) -> bool:
	var extra: bool = false
	for entry: Array in ItemData.BONUS_FIELDS:
		var field: StringName = entry[0]
		var base: int = item.gear_value(field)
		if base > 0 and int(bonus.get(field, 0)) < _reach(base):
			return false
		if base <= 0 and int(bonus.get(field, 0)) > 0:
			extra = true
	return extra


func _reach(base: int) -> int:
	return maxi(min_spread, roundi(base * spread))


## A roll read back from a save file: only known bonus names, whole numbers, no zeros.
static func clean(data: Variant) -> Dictionary:
	var out: Dictionary = {}
	if not data is Dictionary:
		return out
	var known: Array = ItemData.BONUS_FIELDS.map(func(e: Array) -> StringName: return e[0])
	for key: Variant in data:
		var field := StringName(str(key))
		if field in known and int(data[key]) != 0:
			out[field] = int(data[key])
	return out


## A roll ready for a save file (String keys).
static func to_save(bonus: Dictionary) -> Dictionary:
	var out: Dictionary = {}
	for field: Variant in bonus:
		out[String(field)] = int(bonus[field])
	return out
