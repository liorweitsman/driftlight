extends Node
## Display settings (autoload `WindowMode`): window mode and window size on computers, and the UI
## scale everywhere. F11 or Alt+Enter (the `fullscreen` action) switch fullscreen; the Display
## window in the pause menu sets the rest. Choices are kept in user://settings.cfg and used again
## at the next start. The browser and phones only use the UI scale.

const SETTINGS_PATH: String = "user://settings.cfg"
enum Mode { WINDOWED, FULLSCREEN, EXCLUSIVE }
const MODE_NAMES: Array[String] = ["Window", "Fullscreen (borderless)", "Fullscreen (exclusive)"]
## Window sizes offered (pixels); ones larger than the screen are left out.
const WINDOW_SIZES: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(1600, 900), Vector2i(1920, 1080),
	Vector2i(2560, 1080), Vector2i(2560, 1440), Vector2i(3440, 1440), Vector2i(3840, 2160)]
## UI scales offered: smaller numbers make the HUD and windows smaller, leaving more of the world in view.
const UI_SCALES: Array[float] = [0.7, 0.8, 0.9, 1.0]

## Emitted after switching window mode, with true for fullscreen.
signal changed(fullscreen: bool)
## Emitted when the UI scale changes.
signal ui_scale_changed(ui_scale: float)

## How big the HUD and windows are (1.0 = as designed).
var ui_scale: float = 1.0
var mode: Mode = Mode.WINDOWED


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS  # works in the pause menu too
	var config := ConfigFile.new()
	if config.load(SETTINGS_PATH) != OK:
		return
	ui_scale = clampf(float(config.get_value("display", "ui_scale", 1.0)), UI_SCALES[0], 1.0)
	if not available():
		return
	var saved_size: Vector2i = config.get_value("display", "window_size", Vector2i.ZERO)
	if saved_size != Vector2i.ZERO and fits_screen(saved_size):
		_resize_window(saved_size)
	# Old settings files only have "fullscreen".
	var saved_mode: int = int(config.get_value("display", "mode", Mode.FULLSCREEN if config.get_value("display", "fullscreen", false) else Mode.WINDOWED))
	set_mode(clampi(saved_mode, 0, Mode.size() - 1) as Mode, false)


## True where the game runs in its own window (Windows, macOS, Linux builds).
static func available() -> bool:
	return OS.has_feature("pc") and not OS.has_feature("web") and DisplayServer.get_name() != "headless"


func is_fullscreen() -> bool:
	var now: DisplayServer.WindowMode = DisplayServer.window_get_mode()
	return now == DisplayServer.WINDOW_MODE_FULLSCREEN or now == DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN


## Switches between fullscreen (borderless) and a window, and remembers it.
func toggle() -> void:
	set_mode(Mode.WINDOWED if is_fullscreen() else Mode.FULLSCREEN)


func set_mode(new_mode: Mode, remember: bool = true) -> void:
	mode = new_mode
	if available():
		DisplayServer.window_set_mode([DisplayServer.WINDOW_MODE_WINDOWED, DisplayServer.WINDOW_MODE_FULLSCREEN,
			DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN][new_mode])
	if remember:
		_save(&"mode", int(new_mode))
	changed.emit(new_mode != Mode.WINDOWED)


## Window sizes that fit on this screen.
func window_sizes() -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for size: Vector2i in WINDOW_SIZES:
		if fits_screen(size):
			out.append(size)
	return out


func fits_screen(size: Vector2i) -> bool:
	if not available():
		return false
	var screen: Vector2i = DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen()).size
	return size.x <= screen.x and size.y <= screen.y


## Puts the game in a window of `size` pixels, centred on the screen.
func set_window_size(size: Vector2i) -> void:
	if not available():
		return
	set_mode(Mode.WINDOWED)
	_resize_window(size)
	_save(&"window_size", size)


func set_ui_scale(value: float) -> void:
	ui_scale = clampf(value, UI_SCALES[0], 1.0)
	_save(&"ui_scale", ui_scale)
	ui_scale_changed.emit(ui_scale)


func _resize_window(size: Vector2i) -> void:
	DisplayServer.window_set_size(size)
	var screen: Rect2i = DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen())
	DisplayServer.window_set_position(screen.position + (screen.size - size) / 2)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"fullscreen") and not event.is_echo():
		toggle()
		get_viewport().set_input_as_handled()


func _save(key: StringName, value: Variant) -> void:
	var config := ConfigFile.new()
	config.load(SETTINGS_PATH)
	config.set_value("display", String(key), value)
	config.save(SETTINGS_PATH)
