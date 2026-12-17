class_name ItemData
extends Resource
## One kind of item (a potion, a crafting material, a piece of gear). Items are data files in
## data/items/<id>.tres; find one by id with ItemData.find(&"kelp_tonic").

## Which inventory tab the item goes in.
enum Kind { EQUIP, USE, ETC }
## Where a piece of gear is worn (NONE for items that aren't gear).
enum Slot { NONE, WEAPON, HAT, COAT, GLOVES, SHOES }
## How rare an item is: rarer gear is stronger and drops less often. Shown as the name's colour.
enum Rarity { COMMON, UNCOMMON, RARE, EPIC, LEGENDARY }

## Name colour for each rarity.
const RARITY_COLORS: Array[Color] = [
	Color(0.93, 0.93, 0.96), Color(0.45, 0.9, 0.5), Color(0.4, 0.72, 1.0),
	Color(0.78, 0.5, 1.0), Color(1.0, 0.72, 0.25),
]
const RARITY_NAMES: Array[String] = ["Common", "Uncommon", "Rare", "Epic", "Legendary"]
const SLOT_NAMES: Array[String] = ["", "Weapon", "Hat", "Coat", "Gloves", "Shoes"]
## Gear bonuses an item can give, in the order the tooltip lists them, with their labels.
const BONUS_FIELDS: Array[Array] = [
	[&"attack", "Attack"], [&"defense", "Defense"], [&"might", "Might"], [&"finesse", "Finesse"],
	[&"focus", "Focus"], [&"vitality", "Vitality"], [&"max_hp", "Max HP"], [&"max_mp", "Max MP"],
	[&"speed", "Speed %"], [&"jump", "Jump %"],
]

const FOLDER: String = "res://data/items/"

static var _cache: Dictionary[StringName, ItemData] = {}

## Unique id, also the file name (data/items/<id>.tres).
@export var id: StringName
## Name shown in the inventory and the pickup log.
@export var display_name: String = ""
## One or two sentences for the tooltip.
@export_multiline var description: String = ""
@export var kind: Kind = Kind.ETC
## 96x96 icon, drawn by tools/art/draw_items.py.
@export var icon: Texture2D
## How many fit in one inventory slot.
@export var max_stack: int = 100
@export var rarity: Rarity = Rarity.COMMON
@export_group("Equipment")
## Where it's worn (NONE = not gear).
@export var slot: Slot = Slot.NONE
## Level needed to wear it.
@export var required_level: int = 1
## Classes that can wear it (empty = everyone).
@export var jobs: Array[StringName] = []
## Weapon attack (weapons), or extra attack (other gear).
@export var attack: int = 0
## Defense: each point blocks 1% of incoming damage (up to the game's limit).
@export var defense: int = 0
## Stat bonuses while worn.
@export var might: int = 0
@export var finesse: int = 0
@export var focus: int = 0
@export var vitality: int = 0
## Extra maximum hit points while worn.
@export var max_hp: int = 0
## Extra maximum mana while worn.
@export var max_mp: int = 0
## Extra movement speed while worn (percent).
@export var speed: int = 0
## Extra jump power while worn (percent).
@export var jump: int = 0
## How many upgrade scrolls this piece can take (each try uses one, whether it works or not).
@export var upgrade_slots: int = 5
@export_group("Upgrade scroll")
## Which worn gear a scroll upgrades (NONE = not a scroll). On success it adds this item's own
## bonus fields (attack, defense, ...) to that gear.
@export var scroll_for: Slot = Slot.NONE
## Chance a scroll works (percent).
@export var scroll_chance: int = 100
@export_group("Throwing star")
## Attack a throwing star adds to the weapon's for its throw (0 = not a star). Stars use
## `required_level` and `jobs` from the Equipment group too.
@export var throw_attack: int = 0
## A star's element: &"" (none), &"fire" (burns), &"frost" (freezes) or &"storm" (flies through more enemies).
@export var element: StringName = &""
@export_group("Service")
## What using it does besides healing (bought from shops): &"bag_equip", &"bag_use", &"bag_etc" (8 more
## slots in that tab), &"pet" (the auto-loot Lantern Wisp), &"reset_skills", &"reset_stats". See GameState.use_service.
@export var service: StringName = &""
@export_group("Use effect")
## Hit points restored when used.
@export var heal_hp: int = 0
## Mana restored when used.
@export var heal_mp: int = 0
@export_group("Trade")
## Embers a shop pays for one (shops will sell for more).
@export var price: int = 1
## Embers a shop asks for one (0 = shops don't sell it).
@export var buy_price: int = 0


## The item with this id, or null if there is no such file.
static func find(item_id: StringName) -> ItemData:
	if item_id == &"":
		return null
	if _cache.has(item_id):
		return _cache[item_id]
	var path: String = FOLDER + String(item_id) + ".tres"
	if not ResourceLoader.exists(path):
		return null
	var item: ItemData = load(path)
	_cache[item_id] = item
	return item


func is_usable() -> bool:
	return kind == Kind.USE and (heal_hp > 0 or heal_mp > 0 or service != &"")


func is_service() -> bool:
	return service != &""


func is_star() -> bool:
	return throw_attack > 0


## Name of a star's element for the tooltip ("" when it has none).
static func element_name(of_element: StringName) -> String:
	return {&"fire": "Fire", &"frost": "Frost", &"storm": "Storm"}.get(of_element, "")


func is_gear() -> bool:
	return slot != Slot.NONE


func is_scroll() -> bool:
	return scroll_for != Slot.NONE


## What a scroll adds when it works: {field: amount} for each bonus it has.
func scroll_gains() -> Dictionary:
	var out: Dictionary = {}
	for entry: Array in BONUS_FIELDS:
		var value: int = int(get(entry[0]))
		if value != 0:
			out[entry[0]] = value
	return out


## Two sets of bonus changes added together (a roll and scroll upgrades, say).
static func add_bonuses(a: Dictionary, b: Dictionary) -> Dictionary:
	var out: Dictionary = a.duplicate()
	for field: Variant in b:
		out[field] = int(out.get(field, 0)) + int(b[field])
	return out


func rarity_color() -> Color:
	return RARITY_COLORS[rarity]


## The quality tier this piece shows (a Rarity): its rarity, lifted by a good roll (GearRolls.tier_step),
## so a Superb common sword shines like a rare one. Sets the name colour and the glow everywhere.
func tier(bonus: Dictionary = {}) -> int:
	if not is_gear() or bonus.is_empty():
		return rarity
	return mini(Rarity.LEGENDARY, rarity + GearRolls.get_default().tier_step(self, bonus))


## The colour of the piece's quality tier.
func tier_color(bonus: Dictionary = {}) -> Color:
	return RARITY_COLORS[tier(bonus)]


## The value of one gear bonus (a name from BONUS_FIELDS), plus this piece's roll if given.
func gear_value(field: StringName, bonus: Dictionary = {}) -> int:
	return int(get(field)) + int(bonus.get(field, 0))


## The name with the roll's quality word in front ("Superb Prism Edge") and, for upgraded gear,
## how many scrolls worked ("Prism Edge (+3)"). `extra` is the piece's upgrades (see Upgrades).
func shown_name(bonus: Dictionary = {}, extra: Dictionary = {}) -> String:
	var quality: String = GearRolls.get_default().quality_name(self, bonus) if is_gear() else ""
	var text: String = display_name if quality == "" else "%s %s" % [quality, display_name]
	var wins: int = int(extra.get("wins", 0))
	return text if wins <= 0 else "%s (+%d)" % [text, wins]


## Empty when you can wear it; otherwise why not ("Needs level 10", "Warrior / Thief only").
static func wear_problem(item: ItemData, at_level: int, job: StringName) -> String:
	if item == null or not item.is_gear():
		return "That isn't gear."
	if at_level < item.required_level:
		return "Needs level %d." % item.required_level
	if not item.jobs.is_empty() and not job in item.jobs:
		return "%s only." % " / ".join(item.jobs.map(func(j: StringName) -> String: return Jobs.name_of(j)))
	return ""


## Text for the item's details: rarity, slot, bonuses (with this piece's roll, the change from
## the usual value in brackets) and requirements, then the description.
func details_text(bonus: Dictionary = {}, extra: Dictionary = {}) -> String:
	if is_star():
		var star_line: String = "%s Throwing star   (Lv %d, Thief)\nStar attack +%d" % [RARITY_NAMES[rarity], required_level, throw_attack]
		if element != &"":
			star_line += "   " + element_name(element)
		return star_line + "\n" + description
	if not is_gear():
		return description
	bonus = add_bonuses(bonus, extra.get("scroll", {}))
	var parts: Array[String] = []
	for entry: Array in BONUS_FIELDS:
		var value: int = gear_value(entry[0], bonus)
		var change: int = int(bonus.get(entry[0], 0))
		if value != 0:
			var line: String = ("%s %s" if entry[0] == &"attack" or entry[0] == &"defense" else "%s +%s") % [entry[1], Fmt.num(value)]
			if change != 0:
				line += " (%+d)" % change
			parts.append(line)
	var needs: String = "Lv %d" % required_level
	if not jobs.is_empty():
		needs += ", " + " / ".join(jobs.map(func(j: StringName) -> String: return Jobs.name_of(j)))
	var upgrades: String = "Upgrades left: %d of %d" % [upgrade_slots - int(extra.get("used", 0)), upgrade_slots]
	return "%s %s   (%s)\n%s\n%s\n%s" % [RARITY_NAMES[rarity], SLOT_NAMES[slot], needs, "   ".join(parts), upgrades, description]


## Tab name for the inventory window.
static func kind_name(of_kind: Kind) -> String:
	return ["Equip", "Use", "Etc"][of_kind]
