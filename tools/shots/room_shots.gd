extends "res://tools/shots/ui_shots.gd"
## Pictures of rooms for docs/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/room_shots.tscn -- <folder> <tag> <room.tscn> ...
## For each room: <tag>_<room>_ground.jpg at the room's start and <tag>_<room>_air.jpg with the hero 48 px higher
## (the camera follows), to check what moves with the camera. Add "motion" for <tag>_<room>_motion.jpg too:
## four moments two seconds apart (drifting clouds, swaying plants, motes, light). It plays as a made-up Thief: back up user:// first.


## Also shoot a 2x2 sheet of moments in time ("motion" among the arguments).
var motion: bool = false
## Seconds between the moments in the motion sheet.
var motion_gap: float = 2.0


func _ready() -> void:
	motion = "motion" in OS.get_cmdline_user_args()
	_run.call_deferred()


func _run() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = "res://docs/%s/" % args[0]
	var tag: String = args[1]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	_make_hero()
	GameState.autosave_enabled = false
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	for i: int in range(2, args.size()):
		var path: String = args[i]
		if not path.ends_with(".tscn"):
			continue
		world._load_room(path)
		await _f(5)
		var start: Vector2 = world.current_room.get_player_start()
		world._place_player(start)
		await _f(90)
		world.player.set_physics_process(false)
		var name: String = path.get_file().get_basename()
		await _save(out + "%s_%s_ground.jpg" % [tag, name])
		world.player.global_position = start + Vector2(0, -48)
		await _f(90)
		await _save(out + "%s_%s_air.jpg" % [tag, name])
		if motion:
			world.player.global_position = start
			await _f(60)
			await _save_motion(out + "%s_%s_motion.jpg" % [tag, name])
		world.player.set_physics_process(true)
	get_tree().quit()


## Four moments `motion_gap` seconds apart in a 2x2 sheet (each at half size), to show what moves.
func _save_motion(path: String) -> void:
	var sheet: Image = null
	for i: int in 4:
		if i > 0:
			await get_tree().create_timer(motion_gap).timeout
		await RenderingServer.frame_post_draw
		var frame: Image = get_tree().root.get_texture().get_image()
		frame.resize(frame.get_width() / 2, frame.get_height() / 2, Image.INTERPOLATE_BILINEAR)
		if sheet == null:
			sheet = Image.create(frame.get_width() * 2, frame.get_height() * 2, false, frame.get_format())
		sheet.blit_rect(frame, Rect2i(Vector2i.ZERO, frame.get_size()), Vector2i(i % 2, i / 2) * frame.get_size())
	sheet.save_jpg(path, 0.88)
	print("saved ", path)


func _save(path: String) -> void:
	await RenderingServer.frame_post_draw
	get_tree().root.get_texture().get_image().save_jpg(path, 0.88)
	print("saved ", path)
