class_name LookPicker
extends Control
## The hero's look editor: a live preview and two tabs. "Shape & Colour": head shape, windsock, clothing
## colour, windsock colour, mask colour and eye colour. "Details": mask marking and its colour, accessory,
## cloak pattern and eye glow. Used by the mirror's LookWindow and the character-creation screen.
## Built in code; add it with LookPicker.new() and set `job` and `look`.

signal look_edited

const SWATCH_SIZE: Vector2 = Vector2(46, 46)
const PREVIEW_SIZE: Vector2 = Vector2(300, 440)
const COLUMN_X: float = 360.0
const ROW_HEIGHT: float = 84.0
## Where the rows start, under the tab buttons.
const ROWS_TOP: float = 56.0
## The space the picker needs.
const PICKER_SIZE: Vector2 = Vector2(940, 480)
const TABS: Array[String] = ["Shape & Colour", "Details"]

## Seconds per frame of the preview's idle animation.
@export var preview_frame_time: float = 0.22

## The class whose outfit the preview wears.
var job: StringName = &"wanderer":
	set(value):
		job = value
		if is_node_ready():
			_rebuild_cloth_row()
			_refresh()

var _look: Dictionary = Looks.default_look()
var _portrait := HeroPortrait.new()
## Gear shown on the preview (slot -> item id); the mirror passes what is worn.
var equipped: Dictionary = {}
var _stepper_labels: Dictionary[String, Label] = {}
var _swatch_rows: Dictionary[String, HBoxContainer] = {}
## Each tab's controls (shown only while its tab is open) and its button.
var _tab_pages: Array[Control] = []
var _tab_buttons: Array[Button] = []
var _page: Control
var _frame: int = 0
var _frame_left: float = 0.0


func _ready() -> void:
	custom_minimum_size = PICKER_SIZE
	size = PICKER_SIZE
	var stage := TextureRect.new()  # a starry arch with a gold pedestal behind the hero
	stage.texture = preload("res://assets/ui/preview_stage.png")
	stage.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stage.stretch_mode = TextureRect.STRETCH_SCALE
	stage.size = PREVIEW_SIZE + Vector2(20, 20)
	stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(stage)
	_portrait.position = Vector2(10, 10)
	_portrait.size = PREVIEW_SIZE
	add_child(_portrait)
	for i: int in TABS.size():
		var tab: Button = GameWindow.make_button(TABS[i], 20)
		tab.name = "Tab%d" % i
		tab.position = Vector2(COLUMN_X + 250 * i, 0)
		tab.custom_minimum_size = Vector2(236, 44)
		tab.size = Vector2(236, 44)
		tab.toggle_mode = true
		tab.pressed.connect(func() -> void:
			Audio.play_sfx(&"ui_click")
			show_tab(i))
		add_child(tab)
		_tab_buttons.append(tab)
		var page := Control.new()
		page.name = "Page%d" % i
		page.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(page)
		_tab_pages.append(page)
	_page = _tab_pages[0]
	var y: float = ROWS_TOP
	_add_stepper("head", "Head", Looks.HEADS, Vector2(COLUMN_X, y))
	_add_stepper("style", "Windsock", Looks.STYLES, Vector2(COLUMN_X + 300, y))
	y += ROW_HEIGHT
	_add_heading("Clothing", Vector2(COLUMN_X, y))
	_swatch_rows["cloth"] = _add_swatches("cloth", Looks.cloth_swatches(job), Vector2(COLUMN_X, y + 36))
	y += ROW_HEIGHT
	for row: Array in [["hair", "Windsock colour", Looks.HAIR_COLORS], ["skin", "Mask colour", Looks.SKIN_COLORS],
			["eyes", "Eyes", Looks.EYE_COLORS]]:
		_add_heading(row[1], Vector2(COLUMN_X, y))
		_swatch_rows[row[0]] = _add_swatches(row[0], row[2], Vector2(COLUMN_X, y + 36))
		y += ROW_HEIGHT
	_page = _tab_pages[1]
	y = ROWS_TOP
	_add_stepper("marks", "Mask marking", Looks.MARKS, Vector2(COLUMN_X, y))
	_add_stepper("accessory", "Accessory", Looks.ACCESSORIES, Vector2(COLUMN_X + 300, y))
	y += ROW_HEIGHT
	_add_heading("Marking colour", Vector2(COLUMN_X, y))
	_swatch_rows["mark_color"] = _add_swatches("mark_color", _mark_swatches(), Vector2(COLUMN_X, y + 36))
	y += ROW_HEIGHT
	_add_stepper("pattern", "Cloak pattern", Looks.PATTERNS, Vector2(COLUMN_X, y))
	_add_stepper("glow", "Eye glow", glow_options(), Vector2(COLUMN_X + 300, y))
	y += ROW_HEIGHT
	var note: Label = GameWindow.make_label("Pattern takes the windsock colour.", 18, GameWindow.SOFT)
	note.position = Vector2(COLUMN_X, y + 6)
	note.size = Vector2(560, 30)
	_page.add_child(note)
	show_tab(0)
	_refresh()


## The eye glow choices as a stepper's options (index -> name).
static func glow_options() -> Dictionary:
	var options: Dictionary = {}
	for i: int in Looks.GLOWS.size():
		options[i] = Looks.GLOWS[i]
	return options


## Opens a tab (0 Shape & Colour, 1 Details).
func show_tab(index: int) -> void:
	for i: int in _tab_pages.size():
		_tab_pages[i].visible = i == index
		_tab_buttons[i].set_pressed_no_signal(i == index)
		_tab_buttons[i].modulate = Color.WHITE if i == index else Color(0.72, 0.72, 0.8)


## The open tab.
func current_tab() -> int:
	for i: int in _tab_pages.size():
		if _tab_pages[i].visible:
			return i
	return 0


func _mark_swatches() -> Array[Color]:
	var colors: Array[Color] = [Looks.SKIN_COLORS[int(_look.get("skin", 0))] * Looks.MARK_SHADE]
	colors[0].a = 1.0
	colors.append_array(Looks.MARK_COLORS)
	return colors


## The look being edited.
func get_look() -> Dictionary:
	return _look.duplicate()


## Shows a look in the preview and selects its options.
func set_look(look: Dictionary) -> void:
	_look = Looks.sanitize(look)
	if is_node_ready():
		_refresh()


func _refresh() -> void:
	_portrait.dress(job, _look, equipped, &"idle", _frame)
	_stepper_labels["head"].text = Looks.HEADS[StringName(_look["head"])]
	_stepper_labels["style"].text = Looks.STYLES[StringName(_look["style"])]
	_stepper_labels["marks"].text = Looks.MARKS[StringName(_look["marks"])]
	_stepper_labels["accessory"].text = Looks.ACCESSORIES[StringName(_look["accessory"])]
	_stepper_labels["pattern"].text = Looks.PATTERNS[StringName(_look["pattern"])]
	_stepper_labels["glow"].text = Looks.GLOWS[int(_look["glow"])]
	var shade: Color = _mark_swatches()[0]  # the first marking swatch follows the mask colour
	var first: Button = _swatch_rows["mark_color"].get_child(0)
	(first.get_theme_stylebox("normal") as StyleBoxFlat).bg_color = shade
	for key: String in _swatch_rows:
		var buttons: Array[Node] = _swatch_rows[key].get_children()
		for i: int in buttons.size():
			(buttons[i].get_node("Ring") as Control).visible = i == int(_look[key])


func _rebuild_cloth_row() -> void:
	var old: HBoxContainer = _swatch_rows["cloth"]
	_page = old.get_parent()
	_swatch_rows["cloth"] = _add_swatches("cloth", Looks.cloth_swatches(job), old.position)
	old.queue_free()


func _step(key: String, options: Dictionary, step: int) -> void:
	var ids: Array = options.keys()
	if ids[0] is int:  # index choices (eye glow)
		_look[key] = posmod(int(_look[key]) + step, ids.size())
	else:
		var at: int = ids.find(StringName(_look[key]))
		_look[key] = String(ids[posmod(at + step, ids.size())])
	Audio.play_sfx(&"ui_click")
	_refresh()
	look_edited.emit()


func _add_stepper(key: String, title: String, options: Dictionary, at: Vector2) -> void:
	_add_heading(title, at)
	var previous: Button = GameWindow.make_button("<", 22)
	previous.position = at + Vector2(0, 36)
	previous.pressed.connect(func() -> void: _step(key, options, -1))
	_page.add_child(previous)
	var label: Label = GameWindow.make_label("", 24, Color.WHITE)
	label.position = at + Vector2(56, 42)
	label.size = Vector2(160, 36)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_page.add_child(label)
	_stepper_labels[key] = label
	var next: Button = GameWindow.make_button(">", 22)
	next.position = at + Vector2(226, 36)
	next.pressed.connect(func() -> void: _step(key, options, 1))
	_page.add_child(next)


func _add_heading(text: String, at: Vector2) -> void:
	var label: Label = GameWindow.make_label(text, 22, GameWindow.GOLD)
	label.position = at
	label.size = Vector2(400, 32)
	_page.add_child(label)


func _add_swatches(key: String, colors: Array[Color], at: Vector2) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.position = at
	row.add_theme_constant_override("separation", 8)
	_page.add_child(row)
	for i: int in colors.size():
		var swatch := Button.new()
		swatch.custom_minimum_size = SWATCH_SIZE
		swatch.focus_mode = Control.FOCUS_NONE
		var box := StyleBoxFlat.new()
		box.bg_color = colors[i]
		box.set_corner_radius_all(10)
		box.border_color = Color(0.14, 0.09, 0.12)
		box.set_border_width_all(3)
		for state: String in ["normal", "hover", "pressed"]:
			swatch.add_theme_stylebox_override(state, box)
		var ring := Panel.new()
		ring.name = "Ring"
		ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ring.position = Vector2(-5, -5)
		ring.size = SWATCH_SIZE + Vector2(10, 10)
		var ring_box := StyleBoxFlat.new()
		ring_box.draw_center = false
		ring_box.border_color = GameWindow.GOLD
		ring_box.set_border_width_all(4)
		ring_box.set_corner_radius_all(14)
		ring.add_theme_stylebox_override("panel", ring_box)
		swatch.add_child(ring)
		swatch.pressed.connect(func() -> void:
			_look[key] = i
			Audio.play_sfx(&"ui_click")
			_refresh()
			look_edited.emit())
		row.add_child(swatch)
	return row


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_frame_left -= delta
	if _frame_left <= 0.0:
		_frame_left = preview_frame_time
		_frame = (_frame + 1) % 4
		_refresh()
