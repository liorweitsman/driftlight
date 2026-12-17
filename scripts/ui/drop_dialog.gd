class_name DropDialog
extends NinePatchRect
## The small box the Inventory shows before dropping something: for a stack, how many (type a number,
## or use - / + / All); for a Rare or better piece, "Are you sure?". Calls `on_done(count)` when you
## agree, nothing when you cancel. It sits over the inventory window and blocks it while open.

const PANEL: Texture2D = preload("res://assets/ui/panel.png")

@export_group("Layout")
## Size of the box, in layout pixels.
@export var box_size: Vector2 = Vector2(500, 250)
## Font size of the question.
@export var font_size: int = 24

var _item: ItemData
var _bonus: Dictionary = {}
var _have: int = 1
var _count: int = 1
var _on_done: Callable
var _step: StringName = &""
var _title: Label
var _text: Label
var _amount := LineEdit.new()
var _amount_row := HBoxContainer.new()
var _ok: Button
var _cancel: Button


func _ready() -> void:
	texture = PANEL
	patch_margin_left = 20
	patch_margin_top = 20
	patch_margin_right = 20
	patch_margin_bottom = 20
	size = box_size
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	var box := VBoxContainer.new()
	box.position = Vector2(24, 18)
	box.size = box_size - Vector2(48, 36)
	box.add_theme_constant_override("separation", 10)
	add_child(box)
	_title = GameWindow.make_label("", font_size + 2, GameWindow.GOLD, 6)
	box.add_child(_title)
	_text = GameWindow.make_label("", font_size - 3, GameWindow.SOFT, 4)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.custom_minimum_size.x = box_size.x - 48
	box.add_child(_text)
	_amount_row.add_theme_constant_override("separation", 8)
	_amount_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_amount_row.add_child(_small_button("-", func() -> void: _set_count(_count - 1)))
	_amount.custom_minimum_size = Vector2(120, 44)
	_amount.alignment = HORIZONTAL_ALIGNMENT_CENTER
	_amount.add_theme_font_size_override("font_size", font_size)
	_amount.text_changed.connect(func(text: String) -> void:
		if text.is_valid_int():
			_count = clampi(text.to_int(), 1, _have))
	_amount.text_submitted.connect(func(_text_in: String) -> void: _agree())
	_amount_row.add_child(_amount)
	_amount_row.add_child(_small_button("+", func() -> void: _set_count(_count + 1)))
	_amount_row.add_child(_small_button("All", func() -> void: _set_count(_have)))
	box.add_child(_amount_row)
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_CENTER
	buttons.add_theme_constant_override("separation", 20)
	_ok = GameWindow.make_button("Drop", 24)
	_ok.pressed.connect(_agree)
	buttons.add_child(_ok)
	_cancel = GameWindow.make_button("Keep", 24)
	_cancel.pressed.connect(close)
	buttons.add_child(_cancel)
	box.add_child(buttons)


func _small_button(text: String, action: Callable) -> Button:
	var button: Button = GameWindow.make_button(text, 22)
	button.custom_minimum_size = Vector2(56, 44)
	button.pressed.connect(action)
	return button


## True if dropping this piece asks "Are you sure?" first: Rare or better (its shown quality tier).
static func needs_confirm(item: ItemData, bonus: Dictionary) -> bool:
	return item != null and item.tier(bonus) >= ItemData.Rarity.RARE


## Starts asking about dropping `have` x `item`; `on_done(count)` is called when you agree.
func ask(item: ItemData, bonus: Dictionary, have: int, on_done: Callable) -> void:
	_item = item
	_bonus = bonus
	_have = maxi(have, 1)
	_on_done = on_done
	_set_count(_have if _have == 1 else 1)
	visible = true
	if _have > 1:
		_show_amount()
	elif needs_confirm(item, bonus):
		_show_confirm()
	else:
		_finish()


func _show_amount() -> void:
	_step = &"amount"
	_title.text = "Drop how many?"
	_text.text = "%s: you have %s." % [_item.display_name, Fmt.num(_have)]
	_amount_row.visible = true
	_ok.text = "Drop"
	_amount.grab_focus()
	_amount.select_all()


func _show_confirm() -> void:
	_step = &"confirm"
	var tier: int = _item.tier(_bonus)
	_title.text = "Drop %s?" % _item.shown_name(_bonus)
	_title.add_theme_color_override("font_color", ItemData.RARITY_COLORS[tier])
	_text.text = "It's a %s piece. It stays on the ground for a few minutes if you change your mind." % ItemData.RARITY_NAMES[tier]
	_amount_row.visible = false
	_ok.text = "Drop it"


func _set_count(value: int) -> void:
	_count = clampi(value, 1, _have)
	_amount.text = str(_count)  # plain digits: the box is typed into, and "1,000" would not read back


func _agree() -> void:
	if _step == &"amount" and needs_confirm(_item, _bonus):
		_show_confirm()
		return
	_finish()


func _finish() -> void:
	var done: Callable = _on_done
	var count: int = _count
	close()
	if done.is_valid():
		done.call(count)


func close() -> void:
	visible = false
	_step = &""
	_title.remove_theme_color_override("font_color")
	_on_done = Callable()


func is_asking() -> bool:
	return visible


func _gui_input(event: InputEvent) -> void:
	accept_event()  # the inventory under it waits


func _unhandled_key_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed(&"ui_cancel"):
		close()
		get_viewport().set_input_as_handled()
