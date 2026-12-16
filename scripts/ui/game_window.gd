class_name GameWindow
extends NinePatchRect
## Base for the game's windows (inventory, stats, key bindings): a gold-trimmed frame with a
## title bar you can drag, and a close button. Windows don't pause the game, like the menus of a
## classic side-scrolling MMO. Laid out in the HUD's 1920x1080 space.

signal opened
signal closed

const FRAME: Texture2D = preload("res://assets/ui/window.png")
const CLOSE: Texture2D = preload("res://assets/ui/close.png")
const TITLE_HEIGHT: float = 52.0
const GOLD: Color = Color(1.0, 0.86, 0.45)
const SOFT: Color = Color(0.86, 0.88, 1.0)

## Text in the title bar.
@export var window_title: String = "Window"
## A second toggle within this many seconds is ignored, so one tap that a phone browser reports
## twice (as a touch and as a click) doesn't open the window and close it again at once.
@export var toggle_guard: float = 0.3

var _last_toggle_msec: int = -100000


func _ready() -> void:
	texture = FRAME
	patch_margin_left = 36
	patch_margin_top = 56
	patch_margin_right = 36
	patch_margin_bottom = 36
	mouse_filter = Control.MOUSE_FILTER_STOP
	var title: Label = make_label(window_title, 30, GOLD, 8)
	title.position = Vector2(24, 6)
	title.size = Vector2(size.x - 100, 44)
	title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(title)
	var close_button := TextureButton.new()
	close_button.texture_normal = CLOSE
	close_button.position = Vector2(size.x - 54, 5)
	close_button.size = Vector2(44, 44)
	close_button.pressed.connect(close)
	add_child(close_button)
	visible = false


func toggle() -> void:
	var now: int = Time.get_ticks_msec()
	if now - _last_toggle_msec < int(toggle_guard * 1000.0):
		return
	_last_toggle_msec = now
	if visible:
		close()
	else:
		open()


func open() -> void:
	if visible:
		return
	visible = true
	move_to_front()
	Audio.play_sfx(&"ui_open", -6.0)
	opened.emit()


func close() -> void:
	if not visible:
		return
	visible = false
	Audio.play_sfx(&"ui_open", -10.0)
	closed.emit()


func _gui_input(event: InputEvent) -> void:
	var motion: InputEventMouseMotion = event as InputEventMouseMotion
	if motion != null and (motion.button_mask & MOUSE_BUTTON_MASK_LEFT) and motion.position.y - motion.relative.y < TITLE_HEIGHT:
		var area: Vector2 = (get_parent() as Control).size if get_parent() is Control else Vector2(1920, 1080)
		position = (position + motion.relative).clamp(Vector2.ZERO, area - size)
		accept_event()
	var click: InputEventMouseButton = event as InputEventMouseButton
	if click != null and click.pressed:
		move_to_front()


## Sets a wrapping label's text, shrinking its font (largest first from `font_sizes`) until it fits
## in `max_height` (window pixels).
static func set_fitted_text(label: Label, text: String, font_sizes: Array[int], max_height: float) -> void:
	label.text = text
	var font: Font = label.get_theme_font(&"font")
	for font_size: int in font_sizes:
		label.add_theme_font_size_override("font_size", font_size)
		var needed: Vector2 = font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, label.size.x, font_size,
			-1, TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND)
		if needed.y <= max_height:
			return


## A label in the windows' style. `outline` is the dark outline size (0 for none).
static func make_label(text: String, font_size: int, color: Color = SOFT, outline: int = 5) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", color)
	label.add_theme_constant_override("outline_size", outline)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return label


## A gold-rimmed green button with white bold text.
static func make_button(text: String, font_size: int = 26) -> Button:
	var button := Button.new()
	button.text = text
	button.add_theme_font_size_override("font_size", font_size)
	button.add_theme_color_override("font_color", Color.WHITE)
	button.add_theme_color_override("font_hover_color", Color.WHITE)
	button.add_theme_color_override("font_pressed_color", Color(1, 0.95, 0.75))
	button.add_theme_color_override("font_disabled_color", Color(0.6, 0.62, 0.75))
	button.add_theme_constant_override("outline_size", 5)
	for state: String in ["normal", "hover", "pressed", "disabled", "focus"]:
		var file: String = {"hover": "hover", "pressed": "hover", "disabled": "disabled"}.get(state, "normal")
		var box := StyleBoxTexture.new()
		box.texture = load("res://assets/ui/button_%s.png" % file)
		box.texture_margin_left = 22
		box.texture_margin_right = 22
		box.texture_margin_top = 22
		box.texture_margin_bottom = 22
		box.content_margin_left = 24
		box.content_margin_right = 24
		box.content_margin_top = 8
		box.content_margin_bottom = 10
		if state == "focus":
			box = null
		button.add_theme_stylebox_override(state, box if box != null else StyleBoxEmpty.new())
	button.pressed.connect(func() -> void: Audio.play_sfx(&"ui_click"))
	return button
