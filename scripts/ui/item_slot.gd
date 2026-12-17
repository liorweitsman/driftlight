class_name ItemSlot
extends TextureRect
## One slot of the inventory grid: shows an item's icon and count. Click to select, double-click
## to use, drag onto another slot to move it or onto a quick slot to put it on a hotkey.

signal selected(slot: ItemSlot)
signal activated(slot: ItemSlot)

const FRAME: Texture2D = preload("res://assets/ui/slot.png")
const RING: Texture2D = preload("res://assets/ui/slot_highlight.png")

var kind: int = ItemData.Kind.USE
var index: int = 0

var _icon := TextureRect.new()
var _count: Label
var _ring := TextureRect.new()
var _glow := TierGlow.new()


func _init() -> void:
	texture = FRAME
	custom_minimum_size = Vector2(84, 84)
	size = Vector2(84, 84)
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mouse_filter = Control.MOUSE_FILTER_STOP
	_glow.visible = false
	add_child(_glow)
	_icon.position = Vector2(8, 8)
	_icon.size = Vector2(68, 68)
	_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_icon)
	_count = GameWindow.make_label("", 22, Color.WHITE, 6)
	_count.position = Vector2(6, 50)
	_count.size = Vector2(72, 30)
	_count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(_count)
	_ring.texture = RING
	_ring.size = Vector2(84, 84)
	_ring.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ring.visible = false
	add_child(_ring)
	set_meta(ItemHover.META, _tip)


## What this slot holds, for the hover card (ItemHover).
func _tip() -> Dictionary:
	var content: Dictionary = GameState.inventory.slot(kind, index)
	var item: ItemData = ItemData.find(content.get("id", &""))
	if item == null:
		return {}
	return {"item": item, "bonus": content.get("bonus", {}), "extra": content.get("extra", {}), "count": int(content.get("count", 1))}


func item_id() -> StringName:
	return GameState.inventory.slot(kind, index).get("id", &"")


func refresh() -> void:
	var content: Dictionary = GameState.inventory.slot(kind, index)
	var item: ItemData = ItemData.find(content.get("id", &""))
	_icon.texture = item.icon if item != null else null
	# Gear frames take the colour of their quality tier (rarity lifted by a good roll), and rare,
	# epic and legendary pieces glow, so good finds stand out in the grid.
	var shown: int = item.tier(content.get("bonus", {})) if item != null and item.is_gear() else 0
	self_modulate = ItemData.RARITY_COLORS[shown].lerp(Color.WHITE, 0.25) if shown >= ItemData.Rarity.UNCOMMON else Color.WHITE
	_glow.show_tier(shown)
	_count.text = Fmt.num(int(content["count"])) if item != null and int(content["count"]) > 1 else ""


func set_selected(on: bool) -> void:
	_ring.visible = on


func _gui_input(event: InputEvent) -> void:
	var click: InputEventMouseButton = event as InputEventMouseButton
	if click != null and click.pressed and click.button_index == MOUSE_BUTTON_LEFT:
		selected.emit(self)
		if click.double_click:
			activated.emit(self)


func _get_drag_data(_at_position: Vector2) -> Variant:
	var id: StringName = item_id()
	if id == &"":
		return null
	var preview := TextureRect.new()
	preview.texture = _icon.texture
	preview.size = Vector2(68, 68)
	preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	preview.modulate.a = 0.85
	var holder := Control.new()
	holder.add_child(preview)
	preview.position = Vector2(-34, -34)
	holder.scale = get_global_transform_with_canvas().get_scale()
	set_drag_preview(holder)
	return {"item_id": id, "kind": kind, "index": index}


func _can_drop_data(_at_position: Vector2, data: Variant) -> bool:
	return data is Dictionary and data.get("kind", -1) == kind and data.has("index")


func _drop_data(_at_position: Vector2, data: Variant) -> void:
	GameState.inventory.swap(kind, int(data["index"]), index)
	selected.emit(self)
