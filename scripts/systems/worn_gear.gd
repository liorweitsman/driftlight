class_name WornGear
extends RefCounted
## Where equipped gear is drawn on the hero. tools/art/draw_worn.py draws every piece from its icon's
## drawing (assets/sprites/worn/<id>.png) and writes pieces.json: for each class and frame of the hero's
## sheets, the transform of each mount (hat, coat, gloves, shoes, weapon), and each piece's anchor.
## PellLook puts the pieces between the hero's layers with these transforms.

const DATA_PATH: String = "res://assets/sprites/worn/pieces.json"
const PIECE_PATH: String = "res://assets/sprites/worn/%s.png"

## The mounts each slot uses (gloves and shoes are a pair; Thieves hold a second dagger).
const SLOT_MOUNTS: Dictionary[int, Array] = {
	ItemData.Slot.WEAPON: [&"weapon", &"weapon_back"],
	ItemData.Slot.HAT: [&"hat"],
	ItemData.Slot.COAT: [&"coat"],
	ItemData.Slot.GLOVES: [&"glove_back", &"glove_front"],
	ItemData.Slot.SHOES: [&"shoe_back", &"shoe_front"],
}

const SPARK_PATH: String = "res://assets/sprites/worn/_spark.png"
## Sparkle colours by rarity (common, uncommon, rare, epic, legendary).
const SPARK_COLORS: Array[Color] = [Color(1, 1, 1), Color(0.6, 1, 0.65), Color(0.55, 0.8, 1), Color(0.85, 0.62, 1),
	Color(1, 0.84, 0.4)]

static var _data: Dictionary = {}


static func data() -> Dictionary:
	if _data.is_empty() and FileAccess.file_exists(DATA_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(DATA_PATH))
		if parsed is Dictionary:
			_data = parsed
	return _data


## True when a piece of gear has a worn drawing.
static func has_piece(item_id: StringName) -> bool:
	return data().get("pieces", {}).has(String(item_id)) and ResourceLoader.exists(PIECE_PATH % item_id)


static func texture(item_id: StringName) -> Texture2D:
	return load(PIECE_PATH % item_id) as Texture2D


## How grand a piece is: 0 humble .. 3 top (from its level and rarity; draw_gear.grandeur).
static func tier(item_id: StringName) -> int:
	return int(data().get("pieces", {}).get(String(item_id), {}).get("tier", 0))


static func rarity(item_id: StringName) -> int:
	return int(data().get("pieces", {}).get(String(item_id), {}).get("rarity", 0))


## How many twinkles a worn piece sheds at once: grand pieces and every epic or legendary sparkle.
static func sparkle_amount(item_id: StringName) -> int:
	var grand: int = tier(item_id)
	if grand < 2 and rarity(item_id) < 3:
		return 0
	return 2 + grand * 2


## True when a class holds the mount (only Thieves have a weapon in the back hand).
static func has_mount(job: StringName, mount: StringName) -> bool:
	return _class(job).get("mounts", {}).has(String(mount))


## The sheet frame an animation's frame shows (the frames are numbered as in the hero's sheets).
static func sheet_frame(animation: StringName, frame: int) -> int:
	var frames: Array = data().get("animations", {}).get(String(animation), [])
	return int(frames[clampi(frame, 0, frames.size() - 1)]) if not frames.is_empty() else 0


## False on frames that put the weapon away. Climbing (seen from behind) the weapon is slung on the back
## instead, so it stays shown there; only the Thief's second dagger is put away (see shows_mount).
static func weapon_shown(job: StringName, sheet_index: int) -> bool:
	var hidden: Array = _class(job).get("hide_weapon", [])
	return sheet_index >= hidden.size() or not bool(hidden[sheet_index])


## True on frames that show the hero from behind (climbing a rope or ladder).
static func from_behind(job: StringName, sheet_index: int) -> bool:
	var back: Array = _class(job).get("back", [])
	return sheet_index < back.size() and bool(back[sheet_index])


## Whether a weapon mount is drawn on a frame: the second dagger is tucked away while seen from behind.
static func shows_mount(job: StringName, mount: StringName, sheet_index: int) -> bool:
	if mount == &"weapon_back" and from_behind(job, sheet_index):
		return false
	return weapon_shown(job, sheet_index)


## A piece's transform in the hero sprite's own space (its frame pixels, centred), for one mount and frame.
static func piece_transform(job: StringName, mount: StringName, sheet_index: int, item_id: StringName) -> Transform2D:
	var frames: Array = _class(job).get("mounts", {}).get(String(mount), [])
	var piece: Dictionary = data().get("pieces", {}).get(String(item_id), {})
	if frames.is_empty() or piece.is_empty():
		return Transform2D()
	var m: Array = frames[clampi(sheet_index, 0, frames.size() - 1)]
	var at_mount := Transform2D(Vector2(m[0], m[1]), Vector2(m[2], m[3]), Vector2(m[4], m[5]))
	var anchor := Vector2(piece["anchor"][0], piece["anchor"][1])
	var own := Transform2D(Vector2.RIGHT, Vector2.DOWN, -anchor)
	if bool(piece.get("flip", false)):
		own = Transform2D(Vector2.LEFT, Vector2.DOWN, Vector2.ZERO) * own
	return _design_to_sprite() * at_mount * own


static func _design_to_sprite() -> Transform2D:
	var size: Array = data().get("frame_size", [128, 160])
	var scale: float = float(data().get("design_scale", 0.5))
	return Transform2D(Vector2(scale, 0), Vector2(0, scale), Vector2(-float(size[0]) / 2.0, -float(size[1]) / 2.0))


static func _class(job: StringName) -> Dictionary:
	var classes: Dictionary = data().get("classes", {})
	return classes.get(String(job), classes.get("wanderer", {}))
