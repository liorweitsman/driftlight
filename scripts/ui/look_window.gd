class_name LookWindow
extends GameWindow
## Choose the hero's look: windsock tail, windsock colour, mask colour and eye colour, with a live preview.
## Opens by itself when a new game starts, and from a mirror in town.

const SWATCH_SIZE: Vector2 = Vector2(54, 54)
const PREVIEW_SIZE: Vector2 = Vector2(300, 440)

## Seconds per frame of the preview's idle animation.
@export var preview_frame_time: float = 0.22

var _look: Dictionary = Looks.default_look()
var _layers: Array[TextureRect] = []
var _style_label: Label
var _swatch_rows: Dictionary[String, HBoxContainer] = {}
var _frame: int = 0
var _frame_left: float = 0.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	window_title = "Your look"
	super._ready()
	_rng.randomize()
	var stage := Panel.new()
	stage.position = Vector2(30, 70)
	stage.size = PREVIEW_SIZE + Vector2(20, 20)
	stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(stage)
	for i: int in 3:
		var rect := TextureRect.new()
		rect.position = stage.position + Vector2(10, 10)
		rect.size = PREVIEW_SIZE
		rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(rect)
		_layers.append(rect)
	var x: float = 370.0
	var y: float = 74.0
	_add_heading("Windsock", Vector2(x, y))
	var previous: Button = make_button("<", 24)
	previous.position = Vector2(x, y + 40)
	previous.pressed.connect(func() -> void: _step_style(-1))
	add_child(previous)
	_style_label = make_label("", 26, Color.WHITE)
	_style_label.position = Vector2(x + 70, y + 46)
	_style_label.size = Vector2(250, 40)
	_style_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(_style_label)
	var next: Button = make_button(">", 24)
	next.position = Vector2(x + 330, y + 40)
	next.pressed.connect(func() -> void: _step_style(1))
	add_child(next)
	y += 110.0
	for row: Array in [["hair", "Windsock colour", Looks.HAIR_COLORS], ["skin", "Mask", Looks.SKIN_COLORS],
			["eyes", "Eyes", Looks.EYE_COLORS]]:
		_add_heading(row[1], Vector2(x, y))
		_swatch_rows[row[0]] = _add_swatches(row[0], row[2], Vector2(x, y + 40))
		y += 110.0
	var random: Button = make_button("Random")
	random.position = Vector2(x, size.y - 84)
	random.pressed.connect(func() -> void: _show(Looks.random_look(_rng)))
	add_child(random)
	var done: Button = make_button("Done")
	done.position = Vector2(size.x - 160, size.y - 84)
	done.pressed.connect(func() -> void:
		GameState.set_look(_look)
		close())
	add_child(done)
	opened.connect(func() -> void: _show(GameState.look))
	closed.connect(func() -> void:
		if not GameState.look_chosen:  # closing the first time keeps the look shown
			GameState.set_look(_look))
	GameState.job_changed.connect(func(_job: StringName) -> void: _refresh())


## The look being tried on (not saved until Done).
func shown_look() -> Dictionary:
	return _look.duplicate()


## Shows a look in the preview and selects its options.
func _show(look: Dictionary) -> void:
	_look = Looks.sanitize(look)
	_refresh()


func _refresh() -> void:
	Looks.dress_portrait(_layers, GameState.job, _look, &"idle", _frame)
	_style_label.text = Looks.STYLES[StringName(_look["style"])]
	for key: String in _swatch_rows:
		var buttons: Array[Node] = _swatch_rows[key].get_children()
		for i: int in buttons.size():
			(buttons[i].get_node("Ring") as Control).visible = i == int(_look[key])


func _step_style(step: int) -> void:
	var styles: Array = Looks.STYLES.keys()
	var at: int = styles.find(StringName(_look["style"]))
	_look["style"] = String(styles[posmod(at + step, styles.size())])
	Audio.play_sfx(&"ui_click")
	_refresh()


func _add_heading(text: String, at: Vector2) -> void:
	var label: Label = make_label(text, 24, GOLD)
	label.position = at
	label.size = Vector2(400, 34)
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
		ring_box.border_color = GOLD
		ring_box.set_border_width_all(4)
		ring_box.set_corner_radius_all(14)
		ring.add_theme_stylebox_override("panel", ring_box)
		swatch.add_child(ring)
		swatch.pressed.connect(func() -> void:
			_look[key] = i
			Audio.play_sfx(&"ui_click")
			_refresh())
		row.add_child(swatch)
	return row


func _process(delta: float) -> void:
	if not visible:
		return
	_frame_left -= delta
	if _frame_left <= 0.0:
		_frame_left = preview_frame_time
		_frame = (_frame + 1) % 4
		_refresh()
