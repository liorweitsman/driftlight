class_name UiStyle
extends RefCounted
## Shared builders for the UI's look, so the menu bar, the phone Menu grid and the pause menu match:
## slim dark menu buttons with an icon, and keycap badges for key hints. (Windows use GameWindow;
## scroll bars, text boxes and tooltips come from assets/ui/hud_theme.tres.)

const GOLD: Color = Color(1.0, 0.86, 0.45)
const SOFT: Color = Color(0.86, 0.88, 1.0)
const INK: Color = Color(0.08, 0.09, 0.19)
const KEYCAP: Texture2D = preload("res://assets/ui/keycap.png")


## The icon for a menu entry ("inventory", "equipment", "stats", "map", "skills", "quests", "journal",
## "keys" or "pause"), or null.
static func menu_icon(name: StringName) -> Texture2D:
	var path: String = "res://assets/ui/menu_%s.png" % name
	return load(path) if ResourceLoader.exists(path) else null


## A stylebox from one of the menu button pictures (nine-patch, margins 18).
static func menu_box(state: String, pad: Vector4 = Vector4(14, 6, 16, 8)) -> StyleBoxTexture:
	var box := StyleBoxTexture.new()
	box.texture = load("res://assets/ui/menu_button_%s.png" % state)
	for side: Side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		box.set_texture_margin(side, 18)
	box.content_margin_left = pad.x
	box.content_margin_top = pad.y
	box.content_margin_right = pad.z
	box.content_margin_bottom = pad.w
	return box


## A slim, dark, gold-rimmed button with an icon on the left and its name.
static func menu_button(text: String, icon_name: StringName, font_size: int = 22, icon_size: int = 34) -> Button:
	var button := Button.new()
	button.text = text
	button.icon = menu_icon(icon_name)
	button.expand_icon = false
	button.add_theme_constant_override("icon_max_width", icon_size)
	button.add_theme_constant_override("h_separation", 8)
	button.add_theme_font_size_override("font_size", font_size)
	button.add_theme_constant_override("outline_size", 6)
	button.add_theme_color_override("font_outline_color", INK)
	button.add_theme_color_override("font_color", SOFT)
	button.add_theme_color_override("font_hover_color", Color.WHITE)
	button.add_theme_color_override("font_pressed_color", GOLD)
	button.add_theme_stylebox_override("normal", menu_box("normal"))
	button.add_theme_stylebox_override("hover", menu_box("hover"))
	button.add_theme_stylebox_override("pressed", menu_box("pressed"))
	button.add_theme_stylebox_override("hover_pressed", menu_box("pressed"))
	button.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	button.focus_mode = Control.FOCUS_NONE  # so Space/Enter keep controlling the game
	button.mouse_entered.connect(func() -> void: button.create_tween().tween_property(button, "position:y", -2.0, 0.08).as_relative())
	button.mouse_exited.connect(func() -> void: button.create_tween().tween_property(button, "position:y", 2.0, 0.08).as_relative())
	button.pressed.connect(func() -> void: Audio.play_sfx(&"ui_click"))
	return button


## A keyboard-key badge showing `text` (e.g. "I", "Esc").
static func keycap(text: String, font_size: int = 16, height: float = 26.0) -> NinePatchRect:
	var cap := NinePatchRect.new()
	cap.name = "Keycap"
	cap.texture = KEYCAP
	for side: Side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		cap.set_patch_margin(side, 10)
	cap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var label := Label.new()
	label.name = "Text"
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", INK)
	label.add_theme_constant_override("outline_size", 0)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.set_anchors_preset(Control.PRESET_FULL_RECT)
	label.offset_bottom = -2.0
	cap.add_child(label)
	set_keycap(cap, text, font_size, height)
	return cap


## Changes a keycap's text and fits its width to it.
static func set_keycap(cap: NinePatchRect, text: String, font_size: int = 16, height: float = 26.0) -> void:
	var label: Label = cap.get_node("Text")
	label.text = text
	var font: Font = ThemeDB.fallback_font if label.get_theme_font(&"font") == null else label.get_theme_font(&"font")
	var width: float = font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	cap.custom_minimum_size = Vector2(maxf(height, width + 14.0), height)
	cap.size = cap.custom_minimum_size
