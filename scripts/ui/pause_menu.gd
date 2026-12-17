class_name PauseMenu
extends CanvasLayer
## Pauses the game (Esc / P / Start): a framed panel with the hero's name and class, the controls as
## key badges (read from the current key bindings, so they follow rebinding), and buttons to resume,
## open the key bindings or save and go back to the character-select screen.

const START_SCENE: String = "res://scenes/ui/start_screen.tscn"
const THEME: Theme = preload("res://assets/ui/hud_theme.tres")

@export_group("Layout")
## Size of the panel (HUD pixels, 1920x1080 space).
@export var panel_size: Vector2 = Vector2(1040, 620)
## Height of one controls row (HUD pixels).
@export var row_height: float = 40.0
## Font size of the controls list.
@export var row_font_size: int = 22
## Width of the buttons column on the right (HUD pixels).
@export var button_width: float = 280.0
## Size of the Display window (HUD pixels).
@export var display_size: Vector2 = Vector2(760, 420)
@export_group("")

var panel: GameWindow
## The Display settings window (window mode, window size, UI scale).
var display_panel: GameWindow
var _display_buttons: Dictionary[StringName, Button] = {}
var _rows: VBoxContainer
var _subtitle: Label


func _ready() -> void:
	add_to_group("pause_menu")
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	var root := Control.new()  # laid out at 1920x1080 like the HUD
	root.name = "Root"
	root.size = Vector2(1920, 1080)
	root.scale = Vector2(0.25, 0.25)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = THEME
	add_child(root)
	panel = GameWindow.new()
	panel.name = "Panel"
	panel.window_title = "Paused"
	panel.size = panel_size
	panel.position = ((Vector2(1920, 1080) - panel_size) / 2.0).round()
	panel.toggle_guard = 0.0
	root.add_child(panel)
	panel.closed.connect(_on_panel_closed)
	_subtitle = GameWindow.make_label("", 24, GameWindow.SOFT)
	_subtitle.position = Vector2(36, 66)
	_subtitle.size = Vector2(panel_size.x - 72, 34)
	panel.add_child(_subtitle)
	var heading: Label = GameWindow.make_label("Controls", 22, GameWindow.GOLD)
	heading.position = Vector2(36, 108)
	panel.add_child(heading)
	_rows = VBoxContainer.new()
	_rows.name = "Controls"
	_rows.position = Vector2(36, 144)
	_rows.size = Vector2(panel_size.x - button_width - 100, panel_size.y - 180)
	_rows.add_theme_constant_override("separation", 2)
	_rows.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(_rows)
	var divider := ColorRect.new()
	divider.color = Color(1, 0.86, 0.45, 0.25)
	divider.position = Vector2(panel_size.x - button_width - 58, 112)
	divider.size = Vector2(2, panel_size.y - 150)
	divider.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(divider)
	var buttons := VBoxContainer.new()
	buttons.name = "Buttons"
	buttons.position = Vector2(panel_size.x - button_width - 36, 112)
	buttons.size = Vector2(button_width, 300)
	buttons.add_theme_constant_override("separation", 14)
	panel.add_child(buttons)
	var entries: Array[Array] = [["Resume", &"resume", resume], ["Key bindings", &"keys", open_key_bindings]]
	entries.append(["Display", &"fullscreen", open_display])
	entries.append(["Characters", &"characters", back_to_characters])
	for entry: Array in entries:
		var button: Button = UiStyle.menu_button(entry[0], entry[1], 26, 40)
		button.name = String(entry[0]).replace(" ", "")
		button.custom_minimum_size = Vector2(button_width, 68)
		button.pressed.connect(entry[2])
		buttons.add_child(button)
	var hint: Label = GameWindow.make_label("Your progress is saved when you go back to Characters.", 18,
		Color(0.7, 0.72, 0.85))
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.position = Vector2(panel_size.x - button_width - 36, 112 + entries.size() * 82 + 20)
	hint.size = Vector2(button_width, 80)
	panel.add_child(hint)
	_build_display(root)
	UiFrame.track(root)


## Saves and returns to the character-select screen.
func back_to_characters() -> void:
	if GameState.autosave_enabled:
		GameState.save_game()
	GameState.autosave_enabled = false
	get_tree().paused = false
	get_tree().change_scene_to_file.call_deferred(START_SCENE)


## Opens the Display window over the pause panel.
func open_display() -> void:
	_refresh_display()
	display_panel.open()
	display_panel.move_to_front()


func _build_display(root: Control) -> void:
	display_panel = GameWindow.new()
	display_panel.name = "Display"
	display_panel.window_title = "Display"
	display_panel.size = display_size
	display_panel.position = ((Vector2(1920, 1080) - display_size) / 2.0).round()
	display_panel.toggle_guard = 0.0
	display_panel.visible = false
	root.add_child(display_panel)
	var rows := VBoxContainer.new()
	rows.position = Vector2(40, 90)
	rows.size = Vector2(display_size.x - 80, display_size.y - 130)
	rows.add_theme_constant_override("separation", 18)
	display_panel.add_child(rows)
	var desktop: bool = WindowMode.available()
	for entry: Array in [[&"mode", "Screen", desktop], [&"size", "Window size", desktop], [&"ui", "UI scale", true]]:
		if not entry[2]:
			continue
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 16)
		var label: Label = GameWindow.make_label(entry[1], 26)
		label.custom_minimum_size = Vector2(220, 64)
		label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		line.add_child(label)
		var button: Button = GameWindow.make_button("", 26)
		button.custom_minimum_size = Vector2(display_size.x - 80 - 236, 64)
		var key: StringName = entry[0]
		button.pressed.connect(func() -> void: _cycle_display(key))
		line.add_child(button)
		_display_buttons[key] = button
		rows.add_child(line)
	var note: Label = GameWindow.make_label("Click a setting to change it. F11 or Alt+Enter: fullscreen." if desktop
		else "Smaller UI leaves more of the world in view.", 20, Color(0.7, 0.72, 0.85))
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.custom_minimum_size = Vector2(display_size.x - 80, 0)
	rows.add_child(note)
	WindowMode.changed.connect(func(_on: bool) -> void: _refresh_display())


## Steps a Display setting to its next choice.
func _cycle_display(key: StringName) -> void:
	match key:
		&"mode":
			WindowMode.set_mode(((WindowMode.mode + 1) % WindowMode.Mode.size()) as WindowMode.Mode)
		&"size":
			var sizes: Array[Vector2i] = WindowMode.window_sizes()
			if not sizes.is_empty():
				var now: int = sizes.find(DisplayServer.window_get_size())
				WindowMode.set_window_size(sizes[(now + 1) % sizes.size()])
		&"ui":
			var scales: Array[float] = WindowMode.UI_SCALES
			var at: int = scales.find(WindowMode.ui_scale)
			WindowMode.set_ui_scale(scales[(at + 1) % scales.size()])
	_refresh_display()


func _refresh_display() -> void:
	if _display_buttons.has(&"mode"):
		_display_buttons[&"mode"].text = WindowMode.MODE_NAMES[WindowMode.mode]
	if _display_buttons.has(&"size"):
		var size: Vector2i = DisplayServer.window_get_size()
		_display_buttons[&"size"].text = "%d x %d" % [size.x, size.y] if WindowMode.mode == WindowMode.Mode.WINDOWED \
			else "%d x %d (fullscreen)" % [size.x, size.y]
	_display_buttons[&"ui"].text = "%d%%" % roundi(WindowMode.ui_scale * 100.0)


## Closes the menu and opens the key bindings window.
func open_key_bindings() -> void:
	resume()
	var hud: Hud = get_tree().get_first_node_in_group("hud") as Hud
	if hud != null:
		hud.open_from_menu(&"keys")


func resume() -> void:
	if get_tree().paused:
		toggle()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		# Esc first closes any open window; only with none open does it pause.
		var hud: Hud = get_tree().get_first_node_in_group("hud") as Hud
		if not get_tree().paused and hud != null and hud.close_open_windows():
			get_viewport().set_input_as_handled()
			return
		toggle()
		get_viewport().set_input_as_handled()


func toggle() -> void:
	var paused: bool = not get_tree().paused
	get_tree().paused = paused
	visible = paused
	if paused:
		_subtitle.text = "%s  -  Lv %d %s" % [GameState.character_name if GameState.character_name != "" else "Pell",
			GameState.level, Jobs.title_of(GameState.job, GameState.job_path)]
		_fill_rows()
		panel.open()
	else:
		panel.visible = false
		display_panel.visible = false


## The panel's close button resumes the game.
func _on_panel_closed() -> void:
	if get_tree().paused:
		get_tree().paused = false
		visible = false


func _fill_rows() -> void:
	for child: Node in _rows.get_children():
		child.free()
	for row: Array in control_rows(GameState.job):
		var line := HBoxContainer.new()
		line.custom_minimum_size = Vector2(0, row_height)
		line.add_theme_constant_override("separation", 6)
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var label: Label = GameWindow.make_label(row[0], row_font_size)
		label.custom_minimum_size = Vector2(250, 0)
		label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		line.add_child(label)
		for part: String in row[1]:
			if part.begins_with("+"):  # plain words between the keys
				var words: Label = GameWindow.make_label(part.substr(1), row_font_size - 2, Color(0.7, 0.72, 0.85))
				words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
				line.add_child(words)
			else:
				var cap: NinePatchRect = UiStyle.keycap(part, row_font_size - 4, row_height - 10)
				var holder := CenterContainer.new()
				holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
				holder.add_child(cap)
				line.add_child(holder)
		_rows.add_child(line)


## The controls list for a class: [name, [key text, or "+words"]...] rows, using the current bindings.
static func control_rows(job: StringName) -> Array[Array]:
	var k: Callable = func(action: StringName) -> String: return KeyBindings.key_text(KeyBindings.primary_key(action))
	var rows: Array[Array] = [
		["Move", [k.call(&"move_left"), k.call(&"move_right")]],
		["Jump", [k.call(&"jump"), "+hold to jump higher"]],
		["Strike", [k.call(&"attack"), "+aim with", k.call(&"move_up"), k.call(&"move_down")]],
	]
	match job:
		&"wind": rows.append(["Glide", ["+hold", k.call(&"jump"), "+while falling"]])
		&"thief":
			rows.append(["Air step", [k.call(&"jump"), "+again in the air"]])
			rows.append(["Throw star", [k.call(&"throw")]])
		&"blade", &"ink": rows.append([Jobs.name_of(job) + " move", [k.call(&"dash"), "+once learned"]])
	rows.append_array([
		["Pick up / talk", [k.call(&"pickup"), k.call(&"interact")]],
		["Portal / rest", [k.call(&"move_up"), "+at a portal or lighthouse"]],
		["Quick slots", [k.call(&"quick_1"), k.call(&"quick_2"), k.call(&"quick_3"), k.call(&"quick_4"),
			k.call(&"quick_5"), k.call(&"quick_6")]],
		["Windows", [k.call(&"inventory"), k.call(&"equip_window"), k.call(&"stats_window"),
			k.call(&"skills_window"), k.call(&"world_map"), k.call(&"quest_log"), k.call(&"journal")]],
		["Gamepad", ["+stick, A jump, X strike, Y interact"]],
	])
	return rows
