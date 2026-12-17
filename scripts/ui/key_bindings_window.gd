class_name KeyBindingsWindow
extends GameWindow
## Key bindings (O): the whole keyboard. Each key shows what it does: an action (Jump, Strike, Items...),
## a skill or an item. Drag an action, skill or item from the shelf below onto any key; drag a key's skill
## or item onto another key to move it (two keys swap), or off the keyboard to clear it. Actions always
## keep a key: drag one onto another key to move it there. Clicking an action's key and pressing a new key
## works too. Actions are saved for every character (user://keys.json, KeyBindings); skills and items on keys
## belong to the character (GameState.key_slots, in the save).

const KEY_CAP: Texture2D = preload("res://assets/ui/tab_off.png")
const KEY_CAP_ON: Texture2D = preload("res://assets/ui/tab_on.png")
## One key's width and the step between keys, in window pixels.
const UNIT: float = 66.0
const PITCH: float = 72.0
## Where the keyboard starts.
const BOARD_AT: Vector2 = Vector2(40, 72)
## The keyboard, row by row: [key, label, width in keys]; a key of KEY_NONE is a gap.
const ROWS: Array = [
	[[KEY_ESCAPE, "Esc", 1.0], [KEY_NONE, "", 0.6], [KEY_F1, "F1", 1.0], [KEY_F2, "F2", 1.0], [KEY_F3, "F3", 1.0],
		[KEY_F4, "F4", 1.0], [KEY_NONE, "", 0.4], [KEY_F5, "F5", 1.0], [KEY_F6, "F6", 1.0], [KEY_F7, "F7", 1.0],
		[KEY_F8, "F8", 1.0], [KEY_NONE, "", 0.4], [KEY_F9, "F9", 1.0], [KEY_F10, "F10", 1.0], [KEY_F11, "F11", 1.0],
		[KEY_F12, "F12", 1.0]],
	[[KEY_QUOTELEFT, "`", 1.0], [KEY_1, "1", 1.0], [KEY_2, "2", 1.0], [KEY_3, "3", 1.0], [KEY_4, "4", 1.0],
		[KEY_5, "5", 1.0], [KEY_6, "6", 1.0], [KEY_7, "7", 1.0], [KEY_8, "8", 1.0], [KEY_9, "9", 1.0], [KEY_0, "0", 1.0],
		[KEY_MINUS, "-", 1.0], [KEY_EQUAL, "=", 1.0], [KEY_BACKSPACE, "Back", 1.9]],
	[[KEY_TAB, "Tab", 1.45], [KEY_Q, "Q", 1.0], [KEY_W, "W", 1.0], [KEY_E, "E", 1.0], [KEY_R, "R", 1.0],
		[KEY_T, "T", 1.0], [KEY_Y, "Y", 1.0], [KEY_U, "U", 1.0], [KEY_I, "I", 1.0], [KEY_O, "O", 1.0], [KEY_P, "P", 1.0],
		[KEY_BRACKETLEFT, "[", 1.0], [KEY_BRACKETRIGHT, "]", 1.0], [KEY_BACKSLASH, "\\", 1.45]],
	[[KEY_CAPSLOCK, "Caps", 1.75], [KEY_A, "A", 1.0], [KEY_S, "S", 1.0], [KEY_D, "D", 1.0], [KEY_F, "F", 1.0],
		[KEY_G, "G", 1.0], [KEY_H, "H", 1.0], [KEY_J, "J", 1.0], [KEY_K, "K", 1.0], [KEY_L, "L", 1.0],
		[KEY_SEMICOLON, ";", 1.0], [KEY_APOSTROPHE, "'", 1.0], [KEY_ENTER, "Enter", 2.15]],
	[[KEY_SHIFT, "Shift", 2.3], [KEY_Z, "Z", 1.0], [KEY_X, "X", 1.0], [KEY_C, "C", 1.0], [KEY_V, "V", 1.0],
		[KEY_B, "B", 1.0], [KEY_N, "N", 1.0], [KEY_M, "M", 1.0], [KEY_COMMA, ",", 1.0], [KEY_PERIOD, ".", 1.0],
		[KEY_SLASH, "/", 1.0], [KEY_SHIFT, "Shift", 2.6]],
	[[KEY_CTRL, "Ctrl", 1.6], [KEY_NONE, "", 0.25], [KEY_ALT, "Alt", 1.6], [KEY_SPACE, "Space", 6.9],
		[KEY_ALT, "Alt", 1.6], [KEY_NONE, "", 0.25], [KEY_CTRL, "Ctrl", 1.6]],
]
## The block to the right of the main keys: [key, label, column, row].
const SIDE_KEYS: Array = [
	[KEY_INSERT, "Ins", 0, 1], [KEY_HOME, "Home", 1, 1], [KEY_PAGEUP, "PgUp", 2, 1],
	[KEY_DELETE, "Del", 0, 2], [KEY_END, "End", 1, 2], [KEY_PAGEDOWN, "PgDn", 2, 2],
	[KEY_UP, "Up", 1, 4], [KEY_LEFT, "Left", 0, 5], [KEY_DOWN, "Down", 1, 5], [KEY_RIGHT, "Right", 2, 5],
]
const SIDE_AT_X: float = 15.4  # in keys from the left
const SHELF_TABS: Array[String] = ["Actions", "Skills", "Items"]

## Every cap showing each key (Shift, Ctrl and Alt appear twice).
var _caps: Dictionary[int, Array] = {}
var _listening_action: StringName = &""
var _listening_key: int = KEY_NONE
var _status: Label
var _shelf: GridContainer
var _shelf_tab: int = 0
var _tabs: Array[NinePatchRect] = []


func _ready() -> void:
	window_title = "Key Bindings"
	super._ready()
	process_mode = Node.PROCESS_MODE_ALWAYS
	for row: int in ROWS.size():
		var x: float = 0.0
		for entry: Array in ROWS[row]:
			if entry[0] != KEY_NONE:
				_add_key(entry[0], entry[1], Vector2(x, _row_y(row)), entry[2])
			x += entry[2] * PITCH
	for entry: Array in SIDE_KEYS:
		_add_key(entry[0], entry[1], Vector2(SIDE_AT_X * PITCH + entry[2] * PITCH, _row_y(entry[3])), 1.0)
	_build_shelf()
	_status = make_label("", 21, Color(0.75, 0.78, 0.92), 0)
	_status.position = Vector2(40, size.y - 70)
	_status.size = Vector2(size.x - 380, 50)
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_status)
	var reset: NinePatchRect = _make_cap("Reset to defaults", Vector2(size.x - 310, size.y - 78), Vector2(270, 52), 22)
	reset.gui_input.connect(func(event: InputEvent) -> void:
		if _is_click(event):
			KeyBindings.reset_to_defaults()
			GameState.key_slots.clear()
			GameState.request_save()
			_changed("Back to the default keys."))
	add_child(reset)
	# Dropping a key's skill or item anywhere off the keyboard takes it off that key.
	set_drag_forwarding(Callable(), _can_drop_off, _drop_off)
	opened.connect(func() -> void:
		_stop_listening()
		_show_shelf(_shelf_tab)
		_refresh()
		_status.text = "Drag actions, skills and items onto any key. Drag a skill or item off the keyboard to clear it.")
	closed.connect(_stop_listening)
	GameState.keys_changed.connect(_refresh)
	GameState.skills_changed.connect(func() -> void:
		if visible and _shelf_tab == 1:
			_show_shelf(1))
	GameState.inventory.changed.connect(func() -> void:
		if visible:
			_refresh_counts())
	_refresh()


static func _row_y(row: int) -> float:
	return row * PITCH + (14.0 if row > 0 else 0.0)


## Where the shelf of things to drag starts (below the keyboard).
func _shelf_y() -> float:
	return BOARD_AT.y + _row_y(ROWS.size()) + 14.0


func _add_key(key: int, label: String, at: Vector2, width: float) -> void:
	var cap: NinePatchRect = _make_cap("", BOARD_AT + at, Vector2(UNIT + (width - 1.0) * PITCH, UNIT), 15)
	cap.set_meta(&"key", key)
	var name_label: Label = make_label(label, 15, SOFT, 4)
	name_label.position = Vector2(8, 2)
	name_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cap.add_child(name_label)
	var icon := TextureRect.new()
	icon.name = "Icon"
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.size = Vector2(44, 44)
	icon.position = Vector2((cap.size.x - 44) / 2.0, 16)
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cap.add_child(icon)
	var count: Label = make_label("", 14, Color.WHITE, 5)
	count.name = "Count"
	count.position = Vector2(cap.size.x - 40, cap.size.y - 24)
	count.size = Vector2(34, 20)
	count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cap.add_child(count)
	var what: Label = cap.get_child(0) as Label
	what.position = Vector2(2, 20)
	what.size = Vector2(cap.size.x - 4, cap.size.y - 22)
	what.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if key == KEY_ESCAPE:
		cap.modulate = Color(1, 1, 1, 0.55)
		what.text = "Menu"
		cap.tooltip_text = "Esc always opens the menu."
	else:
		cap.gui_input.connect(func(event: InputEvent) -> void:
			if _is_click(event) and KeyBindings.action_on(key as Key) != &"":
				Audio.play_sfx(&"ui_click")
				_listening_action = KeyBindings.action_on(key as Key)
				_listening_key = key
				_refresh()
				_status.text = "Press the new key for %s (Esc cancels)." % _title_of(_listening_action))
		cap.set_drag_forwarding(func(_at: Vector2) -> Variant: return _drag_from_key(cap, key),
			func(_at: Vector2, data: Variant) -> bool: return data is Dictionary and data.has("kind"),
			func(_at: Vector2, data: Variant) -> void: place(data, key))
	if not _caps.has(key):
		_caps[key] = []
	_caps[key].append(cap)
	add_child(cap)


func _make_cap(text: String, at: Vector2, cap_size: Vector2, font_size: int = 24) -> NinePatchRect:
	var cap := NinePatchRect.new()
	cap.texture = KEY_CAP
	cap.patch_margin_left = 16
	cap.patch_margin_right = 16
	cap.patch_margin_top = 16
	cap.patch_margin_bottom = 4
	cap.position = at
	cap.size = cap_size
	cap.mouse_filter = Control.MOUSE_FILTER_STOP
	var label: Label = make_label(text, font_size, GOLD, 5)
	label.size = cap_size
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cap.add_child(label)
	return cap


# ---------------------------------------------------------------- the shelf of things to drag

func _build_shelf() -> void:
	var y: float = _shelf_y()
	for i: int in SHELF_TABS.size():
		var tab: NinePatchRect = _make_cap(SHELF_TABS[i], Vector2(40 + i * 190, y), Vector2(180, 50), 22)
		var index: int = i
		tab.gui_input.connect(func(event: InputEvent) -> void:
			if _is_click(event):
				Audio.play_sfx(&"ui_click")
				_show_shelf(index))
		add_child(tab)
		_tabs.append(tab)
	var scroll := ScrollContainer.new()
	scroll.position = Vector2(40, y + 60)
	scroll.size = Vector2(size.x - 80, size.y - (y + 60) - 86)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.set_drag_forwarding(Callable(), _can_drop_off, _drop_off)
	add_child(scroll)
	_shelf = GridContainer.new()
	_shelf.columns = 16
	_shelf.add_theme_constant_override("h_separation", 8)
	_shelf.add_theme_constant_override("v_separation", 8)
	scroll.add_child(_shelf)


func _show_shelf(tab: int) -> void:
	_shelf_tab = tab
	for i: int in _tabs.size():
		_tabs[i].texture = KEY_CAP_ON if i == tab else KEY_CAP
	for child: Node in _shelf.get_children():
		_shelf.remove_child(child)
		child.queue_free()
	for entry: Array in shelf_entries(tab):
		_shelf.add_child(_shelf_chip(entry[0], entry[1]))


## What the shelf offers on `tab` (0 actions, 1 skills, 2 items): [kind, id] pairs.
static func shelf_entries(tab: int) -> Array[Array]:
	var out: Array[Array] = []
	match tab:
		0:
			for action: StringName in KeyBindings.action_names():
				out.append(["action", action])
		1:
			for skill_id: StringName in Jobs.learnable(GameState.job, GameState.job_path):
				var skill: SkillData = SkillData.find(skill_id)
				if skill != null and skill.is_active() and GameState.skill_rank(skill_id) > 0:
					out.append(["skill", skill_id])
		2:
			for item_id: StringName in GameState.inventory.item_ids():
				var item: ItemData = ItemData.find(item_id)
				if item != null and item.kind == ItemData.Kind.USE and item.is_usable() and not item.is_service():
					out.append(["item", item_id])
	return out


func _shelf_chip(kind: String, id: StringName) -> Control:
	var chip: NinePatchRect = _make_cap("", Vector2.ZERO, Vector2(UNIT, UNIT), 15)
	chip.custom_minimum_size = Vector2(UNIT, UNIT)
	_paint(chip, kind, id)
	chip.set_drag_forwarding(func(_at: Vector2) -> Variant: return _drag_data(chip, kind, id, KEY_NONE),
		func(_at: Vector2, data: Variant) -> bool: return _can_drop_off(_at, data),
		func(_at: Vector2, data: Variant) -> void: _drop_off(_at, data))
	return chip


# ---------------------------------------------------------------- dragging and dropping

func _drag_from_key(cap: Control, key: int) -> Variant:
	var slot: StringName = GameState.key_slots.get(key, &"")
	if slot != &"":
		return _drag_data(cap, "skill" if SkillData.find(slot) != null else "item", slot, key)
	var action: StringName = KeyBindings.action_on(key as Key)
	if action != &"":
		return _drag_data(cap, "action", action, key)
	return null


func _drag_data(from: Control, kind: String, id: StringName, key: int) -> Dictionary:
	var preview: NinePatchRect = _make_cap("", Vector2.ZERO, Vector2(UNIT, UNIT), 15)
	_paint(preview, kind, id)
	preview.modulate = Color(1, 1, 1, 0.85)
	from.set_drag_preview(preview)
	return {"kind": kind, "id": id, "from_key": key}


func _can_drop_off(_at: Vector2, data: Variant) -> bool:
	return data is Dictionary and data.has("kind")


func _drop_off(_at: Vector2, data: Variant) -> void:
	var message: String = take_off(data)
	if message != "":
		_changed(message)


## Takes what was dragged off the keyboard away from its key. Returns what to tell the player ("" = nothing).
static func take_off(data: Dictionary) -> String:
	var key: int = int(data.get("from_key", KEY_NONE))
	if key == KEY_NONE:
		return ""
	if data["kind"] == "action":
		return "Actions always keep a key: drop %s on another key to move it." % _title_of(data["id"])
	GameState.set_key_slot(key, &"")
	return "%s is off the %s key." % [_name_of(data["kind"], data["id"]), KeyBindings.key_text(key as Key)]


## Puts what was dragged (`data`: kind, id, from_key) on `key`. Returns what to tell the player.
func place(data: Dictionary, key: int) -> String:
	var message: String = place_on_key(data, key)
	_changed(message)
	return message


## The rules of dropping onto a key, without the window (tests use this too).
static func place_on_key(data: Dictionary, key: int) -> String:
	var kind: String = data["kind"]
	var id: StringName = data["id"]
	var from: int = int(data.get("from_key", KEY_NONE))
	var key_name: String = KeyBindings.key_text(key as Key)
	if key == KEY_ESCAPE:
		return "Esc always opens the menu."
	if from == key:
		return ""
	var old_slot: StringName = GameState.key_slots.get(key, &"")
	if kind == "action":
		if old_slot != &"":
			GameState.set_key_slot(key, &"")
		var swapped: StringName = KeyBindings.move_key(id, from as Key, key as Key) if from != KEY_NONE \
			else KeyBindings.rebind(id, key as Key)
		KeyBindings.save()
		if swapped != &"":
			return "%s is now on %s (swapped with %s)." % [_title_of(id), key_name, _title_of(swapped)]
		return "%s is now on %s." % [_title_of(id), key_name]
	var other: StringName = KeyBindings.action_on(key as Key)
	var note: String = ""
	if other != &"":
		if other in KeyBindings.NEEDED and KeyBindings.keys_of(other).size() <= 1:
			return "%s needs that key: drag %s to another key first." % [_title_of(other), _title_of(other)]
		KeyBindings.remove_key(other, key as Key)
		KeyBindings.save()
		note = " (%s has no key now: find it under Actions)" % _title_of(other) if KeyBindings.keys_of(other).is_empty() else ""
	if from != KEY_NONE:
		GameState.set_key_slot(from, old_slot)  # the two keys swap (or the old key is cleared)
	GameState.set_key_slot(key, id)
	return "%s is now on %s%s." % [_name_of(kind, id), key_name, note]


func _input(event: InputEvent) -> void:
	if _listening_action == &"" or not visible:
		return
	var key_event: InputEventKey = event as InputEventKey
	if key_event == null or not key_event.pressed or key_event.echo:
		return
	get_viewport().set_input_as_handled()
	var key: Key = key_event.physical_keycode if key_event.physical_keycode != KEY_NONE else key_event.keycode
	var data: Dictionary = {"kind": "action", "id": _listening_action, "from_key": _listening_key}
	_stop_listening()
	if key == KEY_ESCAPE:
		_refresh()
		_status.text = "Cancelled."
		return
	place(data, key)


func _stop_listening() -> void:
	_listening_action = &""
	_listening_key = KEY_NONE


func _changed(message: String) -> void:
	Audio.play_sfx(&"ui_click")
	GameState.keys_changed.emit()
	_refresh()
	if message != "":
		_status.text = message


# ---------------------------------------------------------------- drawing

func _refresh() -> void:
	for key: int in _caps:
		if key == KEY_ESCAPE:
			continue
		var slot: StringName = GameState.key_slots.get(key, &"")
		for cap: NinePatchRect in _caps[key]:
			cap.texture = KEY_CAP_ON if key == _listening_key else KEY_CAP
			if key == _listening_key:
				_paint(cap, "", &"")
				(cap.get_child(0) as Label).text = "..."
			elif slot != &"":
				_paint(cap, "skill" if SkillData.find(slot) != null else "item", slot)
			else:
				var action: StringName = KeyBindings.action_on(key as Key)
				_paint(cap, "action" if action != &"" else "", action)


func _refresh_counts() -> void:
	for key: int in GameState.key_slots:
		if _caps.has(key) and ItemData.find(GameState.key_slots[key]) != null:
			for cap: NinePatchRect in _caps[key]:
				_paint(cap, "item", GameState.key_slots[key])


## Shows an action's short name, or a skill's or item's icon (and an item's count), on a cap or chip.
func _paint(cap: NinePatchRect, kind: String, id: StringName) -> void:
	var what: Label = cap.get_child(0) as Label
	var icon: TextureRect = cap.get_node_or_null("Icon") as TextureRect
	var count: Label = cap.get_node_or_null("Count") as Label
	if icon == null:  # shelf chips and drag previews have no key name: make room for the icon
		icon = TextureRect.new()
		icon.name = "Icon"
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.size = Vector2(50, 50)
		icon.position = (cap.size - icon.size) / 2.0
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		cap.add_child(icon)
	what.text = KeyBindings.SHORT.get(id, _title_of(id)) if kind == "action" else ""
	icon.texture = null
	cap.tooltip_text = _name_of(kind, id) if kind != "" else ""
	if count != null:
		count.text = ""
	match kind:
		"skill":
			var skill: SkillData = SkillData.find(id)
			icon.texture = skill.icon if skill != null else null
		"item":
			var item: ItemData = ItemData.find(id)
			icon.texture = item.icon if item != null else null
			if count != null:
				count.text = Fmt.num(GameState.inventory.count_of(id))


static func _name_of(kind: String, id: StringName) -> String:
	match kind:
		"action":
			return _title_of(id)
		"skill":
			var skill: SkillData = SkillData.find(id)
			return skill.display_name if skill != null else String(id)
		"item":
			var item: ItemData = ItemData.find(id)
			return item.display_name if item != null else String(id)
	return ""


static func _title_of(action: StringName) -> String:
	for entry: Array in KeyBindings.ACTIONS:
		if entry[0] == action:
			return entry[1]
	return String(action)


static func _is_click(event: InputEvent) -> bool:
	return event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
