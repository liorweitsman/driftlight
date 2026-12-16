class_name TouchControls
extends Node2D
## On-screen buttons for phones and tablets: a direction pad on the left, action buttons on the
## right, and a Menu button that opens a grid of big buttons for the windows (Items, Stats, Map…).
## Each button presses one of the game's input actions, so the player and the HUD don't need to know
## about touch at all. Shown only on touch screens. Laid out in the HUD's 1920x1080 space.

## Asks the HUD to open (or close) a window: the same targets as the HUD's menu bar.
signal menu_chosen(target: StringName)

## Every button: [texture name, input action, centre in the 1920x1080 layout].
const BUTTONS: Array[Array] = [
	[&"left", &"move_left", Vector2(110, 760)],
	[&"right", &"move_right", Vector2(390, 760)],
	[&"up", &"move_up", Vector2(250, 620)],
	[&"down", &"move_down", Vector2(250, 900)],
	[&"strike", &"attack", Vector2(1780, 700)],
	[&"jump", &"jump", Vector2(1600, 780)],
	[&"dash", &"dash", Vector2(1780, 520)],
	[&"talk", &"interact", Vector2(1600, 600)],
	[&"pickup", &"pickup", Vector2(1440, 700)],
	[&"throw", &"throw", Vector2(1430, 520)],
]
## Buttons only one class gets: action -> class id.
const CLASS_ONLY: Dictionary[StringName, StringName] = {&"throw": Jobs.THIEF}
## The windows in the Menu grid: [target, label].
const MENU_ITEMS: Array[Array] = [
	[&"inventory", "Items"], [&"equipment", "Gear"], [&"stats", "Stats"], [&"skills", "Skills"],
	[&"map", "Map"], [&"quests", "Quests"], [&"journal", "Journal"], [&"keys", "Keys"], [&"pause", "Pause"],
]
const BUTTON_SIZE: float = 160.0

@export_group("Layout")
## Show the buttons even without a touch screen (for testing on a computer).
@export var force_show: bool = false
## Centre of the Menu button, in 1920x1080 layout pixels. Top left: no window has its close button there.
@export var menu_button_centre: Vector2 = Vector2(96, 96)
## Size of one button in the Menu grid, in layout pixels.
@export var grid_button_size: Vector2 = Vector2(300, 150)
## Gap between the Menu grid's buttons, in layout pixels.
@export var grid_gap: float = 24.0
## How see-through the buttons are while not pressed (0 = invisible, 1 = solid).
@export_range(0.1, 1.0) var idle_opacity: float = 0.75

var _action_buttons: Array[TouchScreenButton] = []
var _menu_button: TouchScreenButton
var _grid: Control


func _ready() -> void:
	scale = Vector2(0.25, 0.25)
	for entry: Array in BUTTONS:
		var button: TouchScreenButton = _make_button(entry[0], entry[2])
		button.action = entry[1]
		button.passby_press = true  # sliding a thumb from left to right switches direction
		_action_buttons.append(button)
	_menu_button = _make_button(&"menu", menu_button_centre)
	_menu_button.released.connect(toggle_menu)
	_build_grid()
	visible = force_show or wanted()
	set_blocked(false)


## True on devices with a touch screen (phones, tablets, the browser on a phone).
static func wanted() -> bool:
	return DisplayServer.is_touchscreen_available()


func _make_button(icon: StringName, centre: Vector2) -> TouchScreenButton:
	var button := TouchScreenButton.new()
	button.name = String(icon).capitalize()
	button.texture_normal = load("res://assets/ui/touch_%s.png" % icon)
	button.texture_pressed = load("res://assets/ui/touch_%s_on.png" % icon)
	var shape := CircleShape2D.new()
	shape.radius = BUTTON_SIZE * 0.5
	button.shape = shape
	button.shape_centered = true
	button.position = centre - Vector2.ONE * BUTTON_SIZE * 0.5
	button.modulate.a = idle_opacity
	add_child(button)
	return button


func _build_grid() -> void:
	_grid = Control.new()
	_grid.name = "MenuGrid"
	_grid.size = Vector2(1920, 1080)
	_grid.mouse_filter = Control.MOUSE_FILTER_STOP  # a tap outside the buttons closes the grid
	_grid.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed:
			close_menu())
	var shade := ColorRect.new()
	shade.color = Color(0.03, 0.04, 0.1, 0.6)
	shade.size = _grid.size
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_grid.add_child(shade)
	var columns: int = 5
	var rows: int = ceili(MENU_ITEMS.size() / float(columns))
	var width: float = columns * grid_button_size.x + (columns - 1) * grid_gap
	var height: float = rows * grid_button_size.y + (rows - 1) * grid_gap
	var origin := Vector2((1920 - width) * 0.5, (1080 - height) * 0.5)
	for i: int in MENU_ITEMS.size():
		var target: StringName = MENU_ITEMS[i][0]
		var button: Button = GameWindow.make_button(MENU_ITEMS[i][1], 40)
		button.name = String(target).capitalize()
		button.focus_mode = Control.FOCUS_NONE
		button.position = origin + Vector2(i % columns, i / columns) * (grid_button_size + Vector2.ONE * grid_gap)
		button.size = grid_button_size
		button.pressed.connect(func() -> void: choose(target))
		_grid.add_child(button)
	_grid.visible = false
	add_child(_grid)


func toggle_menu() -> void:
	if _grid.visible:
		close_menu()
	else:
		_grid.visible = true
		for button: TouchScreenButton in _action_buttons:
			button.visible = false


func close_menu() -> void:
	_grid.visible = false
	set_blocked(false)


func is_menu_open() -> bool:
	return _grid.visible


## Picks a window from the Menu grid: closes the grid and asks the HUD to open the window.
func choose(target: StringName) -> void:
	_grid.visible = false
	menu_chosen.emit(target)


## Hides the action buttons while a window is open, so tapping inside a window doesn't also jump
## or attack. The Menu button stays.
func set_blocked(blocked: bool) -> void:
	for button: TouchScreenButton in _action_buttons:
		var only: StringName = CLASS_ONLY.get(button.action, &"")
		button.visible = not blocked and not _grid.visible and (only == &"" or only == GameState.job)
