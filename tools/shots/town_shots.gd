extends "res://tools/shots/ui_shots.gd"
## Pictures of a town for docs/town/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/town_shots.tscn -- <tag> [room.tscn]
## Writes <tag>_wide.jpg (the whole map, stitched from camera views at zoom 1, shown at a quarter size) and
## <tag>_close_<n>.jpg close-ups at play zoom: the start, then each spot in SPOTS that lies inside the map.
## It plays as a made-up Thief: back up user:// first.

const OUT: String = "res://docs/town/"
const HUB: String = "res://scenes/levels/waystones/waystone_crossroads.tscn"
## Close-up spots (world px, where the hero stands) after the start: names of townspeople to stand beside.
const SPOTS: Array[String] = ["Matron Orla", "Smith Brannoc", "Keeper Dace", "Guildmaster Sable", "Wayfarer Ilse",
	"Lamplighter Wren"]
## Size of the wide picture compared to the screen pixels (1 world unit = 4 screen px at zoom 1).
const WIDE_SCALE: float = 0.25


func _run() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var tag: String = args[0] if args.size() > 0 else "after"
	var room_path: String = args[1] if args.size() > 1 else HUB
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	_make_hero()
	GameState.autosave_enabled = false
	for path: String in [HUB]:
		GameState.visited_rooms.append(path)
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	world._hud.visible = false
	world._load_room(room_path)
	await _f(10)
	var player: Player = world.player
	var tag_label: Node = player.find_child("NameTag", true, false)
	if tag_label != null:
		tag_label.visible = false
	await _wide(tag, player)
	var spots: Array[Vector2] = [world.current_room.get_player_start()]
	for npc_name: String in SPOTS:
		var npc: Node2D = world.current_room.find_child(npc_name, true, false) as Node2D
		if npc != null:
			spots.append(npc.global_position + Vector2(-44, -10))
	player.camera.zoom = Vector2.ONE * player.camera_zoom
	for k: int in spots.size():
		world._place_player(spots[k])
		player.set_physics_process(true)
		player.snap_camera()
		await _f(90)
		await RenderingServer.frame_post_draw
		get_tree().root.get_texture().get_image().save_jpg(OUT + "%s_close_%d.jpg" % [tag, k], 0.9)
		print("saved close ", k)
	get_tree().quit()


## Moves the camera over the whole map and pastes each view where it belongs.
func _wide(tag: String, player: Player) -> void:
	var bounds: Rect2 = Rect2(world.current_room.get_bounds())
	player.camera.zoom = Vector2.ONE
	world._fit_backdrop()
	player.get_node("Visual").visible = false
	var view: Vector2 = Vector2(get_viewport().get_visible_rect().size)  # world units at zoom 1
	var px: float = 1920.0 / view.x
	var canvas := Image.create(int(bounds.size.x * px * WIDE_SCALE), int(bounds.size.y * px * WIDE_SCALE), false,
		Image.FORMAT_RGB8)
	var y: float = bounds.position.y + view.y / 2.0
	while true:
		var x: float = bounds.position.x + view.x / 2.0
		while true:
			player.set_physics_process(false)
			player.global_position = Vector2(x, y)
			player.camera.global_position = Vector2(x, y)
			player.snap_camera()
			await _f(8)
			await RenderingServer.frame_post_draw
			var shot: Image = get_tree().root.get_texture().get_image()
			shot.resize(int(shot.get_width() * WIDE_SCALE), int(shot.get_height() * WIDE_SCALE), Image.INTERPOLATE_BILINEAR)
			shot.convert(Image.FORMAT_RGB8)
			var top_left: Vector2 = player.camera.get_screen_center_position() - view / 2.0 - bounds.position
			canvas.blit_rect(shot, Rect2i(Vector2i.ZERO, shot.get_size()), Vector2i(top_left * px * WIDE_SCALE))
			if x + view.x / 2.0 >= bounds.end.x:
				break
			x = minf(x + view.x * 0.9, bounds.end.x - view.x / 2.0)
		if y + view.y / 2.0 >= bounds.end.y:
			break
		y = minf(y + view.y * 0.9, bounds.end.y - view.y / 2.0)
	player.get_node("Visual").visible = true
	canvas.save_jpg(OUT + "%s_wide.jpg" % tag, 0.9)
	print("saved wide ", canvas.get_size())
