class_name QuickSlot
extends TextureRect
## A hotkey slot on the HUD (keys 1-4 by default). Drag a potion here from the inventory; press
## its key or click it to use it; right-click to clear it.

const FRAME: Texture2D = preload("res://assets/ui/slot.png")

var index: int = 0

var _icon := TextureRect.new()
var _count: Label
var _key: Label


func _init() -> void:
	texture = FRAME
	size = Vector2(84, 84)
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mouse_filter = Control.MOUSE_FILTER_STOP
	_icon.position = Vector2(10, 10)
	_icon.size = Vector2(64, 64)
	_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_icon)
	_key = GameWindow.make_label("", 20, Color(1, 0.9, 0.6), 6)
	_key.position = Vector2(10, 4)
	add_child(_key)
	_count = GameWindow.make_label("", 22, Color.WHITE, 6)
	_count.position = Vector2(6, 50)
	_count.size = Vector2(72, 30)
	_count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(_count)


func refresh() -> void:
	_key.text = Hud.key_name(StringName("quick_%d" % (index + 1)))
	var item: ItemData = ItemData.find(GameState.quick_slots[index])
	_icon.texture = item.icon if item != null else null
	var have: int = GameState.inventory.count_of(item.id) if item != null else 0
	_count.text = str(have) if item != null else ""
	_icon.modulate = Color.WHITE if have > 0 or item == null else Color(0.35, 0.35, 0.35)


func _gui_input(event: InputEvent) -> void:
	var click: InputEventMouseButton = event as InputEventMouseButton
	if click == null or not click.pressed:
		return
	if click.button_index == MOUSE_BUTTON_RIGHT:
		GameState.set_quick_slot(index, &"")
	elif click.button_index == MOUSE_BUTTON_LEFT:
		get_tree().call_group("player", "use_item", GameState.quick_slots[index])
	accept_event()


func _can_drop_data(_at_position: Vector2, data: Variant) -> bool:
	if not data is Dictionary or not data.has("item_id"):
		return false
	var item: ItemData = ItemData.find(data["item_id"])
	return item != null and item.is_usable()


func _drop_data(_at_position: Vector2, data: Variant) -> void:
	GameState.set_quick_slot(index, data["item_id"])
	Audio.play_sfx(&"ui_click")
