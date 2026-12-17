extends "res://tools/shots/ui_shots.gd"
## Pictures of rooms for docs/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/room_shots.tscn -- <folder> <tag> <room.tscn> ...
## For each room: <tag>_<room>_ground.jpg at the room's start and <tag>_<room>_air.jpg with the hero 48 px higher
## (the camera follows), to check what moves with the camera. It plays as a made-up Thief: back up user:// first.


func _ready() -> void:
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
		world.player.set_physics_process(true)
	get_tree().quit()


func _save(path: String) -> void:
	await RenderingServer.frame_post_draw
	get_tree().root.get_texture().get_image().save_jpg(path, 0.88)
	print("saved ", path)
