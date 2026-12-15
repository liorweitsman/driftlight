class_name KeyBindingsWindow
extends GameWindow
## Key bindings (O): every action with its key. Click a key, then press the new one (Esc
## cancels). If that key was used by another action, the two swap. Saved automatically.

const KEY_CAP: Texture2D = preload("res://assets/ui/tab_off.png")
const KEY_CAP_ON: Texture2D = preload("res://assets/ui/tab_on.png")
const ROWS_PER_COLUMN: int = 7

var _caps: Dictionary[StringName, NinePatchRect] = {}
var _cap_labels: Dictionary[StringName, Label] = {}
var _listening: StringName = &""
var _status: Label


func _ready() -> void:
	window_title = "Key Bindings"
	super._ready()
	process_mode = Node.PROCESS_MODE_ALWAYS
	var i: int = 0
	for entry: Array in KeyBindings.ACTIONS:
		var column: int = i / ROWS_PER_COLUMN
		var row: int = i % ROWS_PER_COLUMN
		_add_row(entry[0], entry[1], Vector2(30 + column * 400, 74 + row * 64))
		i += 1
	_status = make_label("", 21, Color(0.75, 0.78, 0.92), 0)
	_status.position = Vector2(30, 600)
	_status.size = Vector2(size.x - 60, 34)
	add_child(_status)
	var reset: NinePatchRect = _make_cap("Reset to defaults", Vector2(size.x - 290, size.y - 78), Vector2(260, 50))
	reset.gui_input.connect(func(event: InputEvent) -> void:
		if _is_click(event):
			KeyBindings.reset_to_defaults()
			_changed("Back to the default keys."))
	add_child(reset)
	opened.connect(func() -> void:
		_listening = &""
		_refresh()
		_status.text = "Click a key, then press the new key. Esc cancels.")
	closed.connect(func() -> void: _listening = &"")
	_refresh()


func _add_row(action: StringName, title: String, at: Vector2) -> void:
	var label: Label = make_label(title, 24, Color.WHITE, 6)
	label.position = at + Vector2(0, 8)
	add_child(label)
	var cap: NinePatchRect = _make_cap("", at + Vector2(206, 0), Vector2(160, 52))
	cap.gui_input.connect(func(event: InputEvent) -> void:
		if _is_click(event):
			Audio.play_sfx(&"ui_click")
			_listening = action
			_refresh()
			_status.text = "Press the new key for %s (Esc cancels)." % title)
	add_child(cap)
	_caps[action] = cap
	_cap_labels[action] = cap.get_child(0)


func _make_cap(text: String, at: Vector2, cap_size: Vector2) -> NinePatchRect:
	var cap := NinePatchRect.new()
	cap.texture = KEY_CAP
	cap.patch_margin_left = 16
	cap.patch_margin_right = 16
	cap.patch_margin_top = 16
	cap.patch_margin_bottom = 4
	cap.position = at
	cap.size = cap_size
	cap.mouse_filter = Control.MOUSE_FILTER_STOP
	var label: Label = make_label(text, 24, GOLD, 6)
	label.size = cap_size
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	cap.add_child(label)
	return cap


func _input(event: InputEvent) -> void:
	if _listening == &"" or not visible:
		return
	var key_event: InputEventKey = event as InputEventKey
	if key_event == null or not key_event.pressed or key_event.echo:
		return
	get_viewport().set_input_as_handled()
	var key: Key = key_event.physical_keycode if key_event.physical_keycode != KEY_NONE else key_event.keycode
	var action: StringName = _listening
	_listening = &""
	if key == KEY_ESCAPE:
		_refresh()
		_status.text = "Cancelled."
		return
	var swapped: StringName = KeyBindings.rebind(action, key)
	KeyBindings.save()
	if swapped != &"":
		_changed("%s is now %s (swapped with %s)." % [_title_of(action), KeyBindings.key_text(key), _title_of(swapped)])
	else:
		_changed("%s is now %s." % [_title_of(action), KeyBindings.key_text(key)])


func _changed(message: String) -> void:
	Audio.play_sfx(&"ui_click")
	GameState.keys_changed.emit()
	_refresh()
	_status.text = message


func _refresh() -> void:
	for action: StringName in _caps:
		var listening: bool = action == _listening
		_caps[action].texture = KEY_CAP_ON if listening else KEY_CAP
		_cap_labels[action].text = "..." if listening else KeyBindings.key_text(KeyBindings.primary_key(action))


static func _title_of(action: StringName) -> String:
	for entry: Array in KeyBindings.ACTIONS:
		if entry[0] == action:
			return entry[1]
	return String(action)


static func _is_click(event: InputEvent) -> bool:
	return event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
