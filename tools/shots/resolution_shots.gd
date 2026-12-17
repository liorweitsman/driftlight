extends "res://tools/shots/ui_shots.gd"
## Pictures of the game at one screen size for docs/resolutions/ (run once per size; it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 3840x2160 res://tools/shots/resolution_shots.tscn -- 4k [full] [phone]
## Writes <name>_field.jpg; with "full" also the town with a window open, the pause menu's Display
## window and the start screen. It plays as a made-up Thief: back up user:// first if you care.

const OUT: String = "res://docs/resolutions/"


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	_run.call_deferred()


func _snap(file: String) -> void:
	await _f(25)
	await RenderingServer.frame_post_draw
	var image: Image = get_tree().root.get_texture().get_image()
	image.save_jpg(OUT + file + ".jpg", 0.88)
	print("saved ", OUT + file, " ", image.get_size())


func _run() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var name: String = args[0] if args.size() > 0 else "shot"
	var full: bool = "full" in args
	_make_hero()
	GameState.autosave_enabled = false
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	if "phone" in args:
		hud.touch_controls.force_show = true
		hud.set_touch_layout(true)
	world._load_room(FIELD)
	await _f(5)
	world._place_player(Vector2(1460, 300))
	await _f(60)
	await _snap(name + "_field")
	if full:
		world._load_room(TOWN)
		await _f(5)
		world._place_player(Vector2(700, 300))
		await _f(40)
		hud.open_from_menu(&"inventory")
		await _snap(name + "_town_window")
		hud.close_open_windows()
		await _f(30)  # let the window finish fading before the game pauses
		var pause: PauseMenu = get_tree().get_first_node_in_group("pause_menu") as PauseMenu
		pause.toggle()
		pause.open_display()
		await _snap(name + "_display")
		pause.toggle()
		world.queue_free()
		await _f(2)
		add_child((load("res://scenes/ui/start_screen.tscn") as PackedScene).instantiate())
		await _snap(name + "_start")
	get_tree().quit()
