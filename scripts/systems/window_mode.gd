extends Node
## Fullscreen or windowed play on computers (autoload `WindowMode`). F11 or Alt+Enter (the
## `fullscreen` action) or the pause menu's button switch it; the choice is kept in
## user://settings.cfg and used again at the next start. The browser and phones are left alone.

const SETTINGS_PATH: String = "user://settings.cfg"

## Emitted after switching, with true for fullscreen.
signal changed(fullscreen: bool)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS  # works in the pause menu too
	if available() and _load_choice():
		_apply(true)


## True where the game runs in its own window (Windows, macOS, Linux builds).
static func available() -> bool:
	return OS.has_feature("pc") and not OS.has_feature("web") and DisplayServer.get_name() != "headless"


func is_fullscreen() -> bool:
	var mode: DisplayServer.WindowMode = DisplayServer.window_get_mode()
	return mode == DisplayServer.WINDOW_MODE_FULLSCREEN or mode == DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN


## Switches between fullscreen and a window, and remembers it.
func toggle() -> void:
	if not available():
		return
	var on: bool = not is_fullscreen()
	_apply(on)
	var config := ConfigFile.new()
	config.load(SETTINGS_PATH)
	config.set_value("display", "fullscreen", on)
	config.save(SETTINGS_PATH)
	changed.emit(on)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"fullscreen") and not event.is_echo():
		toggle()
		get_viewport().set_input_as_handled()


func _apply(on: bool) -> void:
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)


func _load_choice() -> bool:
	var config := ConfigFile.new()
	if config.load(SETTINGS_PATH) != OK:
		return false
	return bool(config.get_value("display", "fullscreen", false))
