class_name PauseMenu
extends CanvasLayer
## Pauses the game (Esc / P / Start) and shows the controls, with a button that saves and goes back
## to the character-select screen.

const START_SCENE: String = "res://scenes/ui/start_screen.tscn"


func _ready() -> void:
	add_to_group("pause_menu")
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	var root := Control.new()  # laid out at 1920x1080 like the HUD
	root.size = Vector2(1920, 1080)
	root.scale = Vector2(0.25, 0.25)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	var characters: Button = GameWindow.make_button("Characters", 24)
	characters.name = "Characters"
	characters.custom_minimum_size = Vector2(260, 60)
	characters.position = Vector2((1920 - 260) / 2.0, 990)
	characters.pressed.connect(back_to_characters)
	root.add_child(characters)


## Saves and returns to the character-select screen.
func back_to_characters() -> void:
	if GameState.autosave_enabled:
		GameState.save_game()
	GameState.autosave_enabled = false
	get_tree().paused = false
	get_tree().change_scene_to_file.call_deferred(START_SCENE)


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
		($Controls as Label).text = controls_text()


## The controls as currently bound, e.g. "Move: A / D   Jump: Space ...".
static func controls_text() -> String:
	var k: Callable = func(action: StringName) -> String: return KeyBindings.key_text(KeyBindings.primary_key(action))
	return "\n".join([
		"Move: %s / %s   Jump: %s (hold to jump higher)" % [k.call(&"move_left"), k.call(&"move_right"), k.call(&"jump")],
		"Strike: %s (hold %s / %s to aim)   Pick up: %s" % [k.call(&"attack"), k.call(&"move_up"), k.call(&"move_down"), k.call(&"pickup")],
		"Glide: hold %s while falling (once found)   Rest at a lighthouse / use a portal: %s   Talk: %s" % [
			k.call(&"jump"), k.call(&"move_up"), k.call(&"interact")],
		"Inventory: %s   Equipment: %s   Character: %s   Skills: %s   Key bindings: %s" % [
			k.call(&"inventory"), k.call(&"equip_window"), k.call(&"stats_window"), k.call(&"skills_window"),
			k.call(&"keys_window")],
		"World map: %s   Quest log: %s" % [k.call(&"world_map"), k.call(&"quest_log")],
		"Quick slots (potions and skills): %s %s %s %s %s %s" % [
			k.call(&"quick_1"), k.call(&"quick_2"), k.call(&"quick_3"), k.call(&"quick_4"),
			k.call(&"quick_5"), k.call(&"quick_6")],
		"Gamepad: stick or D-pad, A jump, X strike, Y interact",
		"",
		"Esc / P / Start to resume"])
