extends GutTest
## On-screen touch controls for phones, the toggle guard against double taps, and tapping map pins.

const TOUCH_SCENE: PackedScene = preload("res://scenes/ui/touch_controls.tscn")


func test_every_touch_button_presses_a_real_action() -> void:
	for entry: Array in TouchControls.BUTTONS:
		assert_true(InputMap.has_action(entry[1]), "%s is an input action" % entry[1])
		assert_true(ResourceLoader.exists("res://assets/ui/touch_%s.png" % entry[0]), "art for %s" % entry[0])
		assert_true(ResourceLoader.exists("res://assets/ui/touch_%s_on.png" % entry[0]), "pressed art for %s" % entry[0])


func test_touch_buttons_stay_on_screen() -> void:
	for entry: Array in TouchControls.BUTTONS:
		var centre: Vector2 = entry[2]
		var half: float = TouchControls.BUTTON_SIZE * 0.5
		assert_true(Rect2(0, 0, 1920, 1080).encloses(Rect2(centre - Vector2.ONE * half, Vector2.ONE * half * 2)),
				"%s fits on screen" % entry[0])


func test_menu_grid_offers_every_window() -> void:
	var targets: Array = TouchControls.MENU_ITEMS.map(func(entry: Array) -> StringName: return entry[0])
	for target: StringName in [&"inventory", &"equipment", &"stats", &"skills", &"map", &"quests", &"keys", &"pause"]:
		assert_has(targets, target)


func test_choosing_from_the_grid_asks_for_the_window() -> void:
	var controls: TouchControls = TOUCH_SCENE.instantiate()
	controls.force_show = true
	add_child_autofree(controls)
	watch_signals(controls)
	controls.toggle_menu()
	assert_true(controls.is_menu_open())
	controls.choose(&"map")
	assert_signal_emitted_with_parameters(controls, "menu_chosen", [&"map"])
	assert_false(controls.is_menu_open(), "the grid closes once a window is picked")


func test_a_double_reported_tap_does_not_close_the_window_again() -> void:
	var window: GameWindow = preload("res://scenes/ui/key_bindings_window.tscn").instantiate()
	add_child_autofree(window)
	window.toggle()
	window.toggle()  # the same tap, reported a second time by the browser
	assert_true(window.visible, "still open")
	window._last_toggle_msec -= 1000
	window.toggle()
	assert_false(window.visible, "a later tap closes it")


func test_tapping_near_a_visited_pin_picks_it() -> void:
	var window: WorldMapWindow = preload("res://scenes/ui/world_map_window.tscn").instantiate()
	add_child_autofree(window)
	var map: Dictionary = WorldAtlas.all_maps()[0]
	var visited: Array[String] = GameState.visited_rooms.duplicate()
	if not map["path"] in GameState.visited_rooms:
		GameState.visited_rooms.append(map["path"])
	window.open()
	window.select_pin_near(map["at"] + Vector2(30, 0), window.tap_distance)
	assert_eq(window._hovered.get("path", ""), map["path"])
	GameState.visited_rooms = visited
