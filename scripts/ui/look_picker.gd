class_name LookPicker
extends Control
## The hero's look editor: a live preview plus head shape, windsock, clothing colour, windsock colour,
## mask colour and eye colour. Used by the mirror's LookWindow and the character-creation screen.
## Built in code; add it with LookPicker.new() and set `job` and `look`.

signal look_edited

const SWATCH_SIZE: Vector2 = Vector2(46, 46)
const PREVIEW_SIZE: Vector2 = Vector2(300, 440)
const COLUMN_X: float = 360.0
const ROW_HEIGHT: float = 92.0
## The space the picker needs.
const PICKER_SIZE: Vector2 = Vector2(940, 470)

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
	var y: float = 0.0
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
	_refresh()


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
	for key: String in _swatch_rows:
		var buttons: Array[Node] = _swatch_rows[key].get_children()
		for i: int in buttons.size():
			(buttons[i].get_node("Ring") as Control).visible = i == int(_look[key])


func _rebuild_cloth_row() -> void:
	var old: HBoxContainer = _swatch_rows["cloth"]
	_swatch_rows["cloth"] = _add_swatches("cloth", Looks.cloth_swatches(job), old.position)
	old.queue_free()


func _step(key: String, options: Dictionary, step: int) -> void:
	var ids: Array = options.keys()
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
	add_child(previous)
	var label: Label = GameWindow.make_label("", 24, Color.WHITE)
	label.position = at + Vector2(56, 42)
	label.size = Vector2(160, 36)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(label)
	_stepper_labels[key] = label
	var next: Button = GameWindow.make_button(">", 22)
	next.position = at + Vector2(226, 36)
	next.pressed.connect(func() -> void: _step(key, options, 1))
	add_child(next)


func _add_heading(text: String, at: Vector2) -> void:
	var label: Label = GameWindow.make_label(text, 22, GameWindow.GOLD)
	label.position = at
	label.size = Vector2(400, 32)
	add_child(label)


func _add_swatches(key: String, colors: Array[Color], at: Vector2) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.position = at
	row.add_theme_constant_override("separation", 8)
	add_child(row)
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
