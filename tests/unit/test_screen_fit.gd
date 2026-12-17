extends GutTest
## Every screen shape: the UI layout area, which edge each piece sticks to, and the camera zoom.


func test_layout_grows_with_the_screen_shape() -> void:
	assert_eq(UiFrame.layout_size(Vector2(480, 270), 1.0), Vector2(1920, 1080), "16:9 (1080p, 1440p, 4K)")
	assert_eq(UiFrame.layout_size(Vector2(640, 270), 1.0), Vector2(2560, 1080), "21:9 is wider")
	assert_eq(UiFrame.layout_size(Vector2(960, 270), 1.0), Vector2(3840, 1080), "32:9 is twice as wide")
	assert_eq(UiFrame.layout_size(Vector2(480, 300), 1.0), Vector2(1920, 1200), "16:10 is taller")
	assert_almost_eq(UiFrame.root_scale(Vector2(960, 270), 1.0), 0.25, 0.0001, "never stretched")
	assert_eq(UiFrame.layout_size(Vector2(480, 270), 0.8), Vector2(2400, 1350), "a smaller UI has more room")
	assert_almost_eq(UiFrame.root_scale(Vector2(480, 270), 0.8), 0.2, 0.0001)


func test_pieces_stick_to_their_edges() -> void:
	assert_eq(UiFrame.side(20, 420, 1920), 0.0, "location panel: left")
	assert_eq(UiFrame.side(1000, 900, 1920), 1.0, "menu bar: right")
	assert_eq(UiFrame.side(440, 1040, 1920), 0.5, "pause panel: centre")
	assert_eq(UiFrame.side(0, 1920, 1920), -1.0, "status bar: stretches")
	assert_eq(UiFrame.side(988, 92, 1080), 1.0, "status bar: bottom")


func test_pinned_piece_moves_with_a_wider_screen() -> void:
	var root := Control.new()
	root.size = UiFrame.LAYOUT
	add_child_autofree(root)
	var right := Control.new()
	right.position = Vector2(1800, 20)
	right.size = Vector2(100, 40)
	root.add_child(right)
	var bar := ColorRect.new()
	bar.position = Vector2(0, 988)
	bar.size = Vector2(1920, 92)
	root.add_child(bar)
	UiFrame.pin(right)
	UiFrame.pin(bar)
	root.size = Vector2(3840, 1080)
	assert_eq(right.position, Vector2(3720, 20), "same gap to the right edge")
	assert_eq(bar.size.x, 3840.0, "the bar spans the whole width")
	assert_eq(bar.position.y, 988.0)


func test_camera_never_sees_past_a_small_room() -> void:
	assert_eq(World.fit_zoom(1.3, Vector2(480, 270), Vector2(2000, 600)), 1.3, "big room: usual zoom")
	assert_almost_eq(World.fit_zoom(1.3, Vector2(960, 270), Vector2(600, 600)), 1.6, 0.0001, "32:9 on a narrow room zooms in")
	assert_almost_eq(World.fit_zoom(1.3, Vector2(480, 360), Vector2(2000, 240)), 1.5, 0.0001, "4:3 on a low room")


func test_display_choices() -> void:
	assert_true(WindowMode.UI_SCALES.has(1.0))
	assert_eq(WindowMode.MODE_NAMES.size(), WindowMode.Mode.size())
	assert_false(WindowMode.available(), "tests run headless: no window to change")


## Bodies move 60 times a second; the screen may refresh 144 times. The engine draws them between steps,
## and the camera follows where the hero is drawn, so nothing stutters.
func test_movement_is_drawn_smoothly_between_physics_steps() -> void:
	assert_true(ProjectSettings.get_setting("physics/common/physics_interpolation"), "physics interpolation on")
	assert_eq(ProjectSettings.get_setting("physics/common/physics_jitter_fix"), 0.0, "no jitter fix with interpolation")
	assert_true(ProjectSettings.get_setting("input_devices/buffering/agile_event_flushing"), "keys reach every step")
	var player: Player = load("res://scenes/player/player.tscn").instantiate()
	assert_eq(player.get_node("Camera2D").process_callback, Camera2D.CAMERA2D_PROCESS_PHYSICS, "camera steps with physics")
	player.free()


## The start screen shows which build is running ("dev" locally; CI writes the commit and date).
func test_build_stamp_is_shown() -> void:
	assert_true(BuildInfo.label().begins_with("Build "))
	assert_ne(BuildInfo.STAMP, "", "never empty")
