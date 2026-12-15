class_name ItemData
extends Resource
## One kind of item (a potion, a crafting material, a piece of gear). Items are data files in
## data/items/<id>.tres; find one by id with ItemData.find(&"kelp_tonic").

## Which inventory tab the item goes in.
enum Kind { EQUIP, USE, ETC }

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
	return kind == Kind.USE and (heal_hp > 0 or heal_mp > 0)


## Tab name for the inventory window.
static func kind_name(of_kind: Kind) -> String:
	return ["Equip", "Use", "Etc"][of_kind]
