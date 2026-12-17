extends "res://tools/shots/ui_shots.gd"
## Pictures of the hero's movement for docs/motion/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/motion_shots.tscn -- <tag>
## Writes <tag>_<animation>.png strips (every frame of the walk, run, jump-to-landing and climb animations,
## close up on a geared Thief in a field) and <tag>_level_up.jpg (the screen a moment after a level-up).
## It plays as a made-up Thief: back up user:// first if you care.

const OUT: String = "res://docs/motion/"
## The animations shown, in order; those a version of the game lacks are skipped.
const STRIPS: Array[Array] = [["idle"], ["walk"], ["run"], ["jump", "apex", "fall", "land"], ["climb"]]
## Size of one close-up (screen px) and how much the camera zooms in for them.
const CELL: Vector2i = Vector2i(220, 250)
const CLOSE_ZOOM: float = 1.0


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	_run.call_deferred()


func _run() -> void:
	var tag: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "after"
	_make_hero()
	GameState.autosave_enabled = false
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	world._load_room(FIELD)
	await _f(5)
	var rope: Rope = _find_rope(world.current_room)
	var player: Player = world.player
	world._place_player(Vector2(1460, 300))
	await _f(60)
	var ground: Vector2 = player.global_position
	var zoom: Vector2 = player.camera.zoom
	player.camera.zoom = zoom * CLOSE_ZOOM
	player.set_physics_process(false)
	hud.visible = false
	var sprite: AnimatedSprite2D = player.get_node("Visual/Sprite")
	for group: Array in STRIPS:
		var cells: Array[Image] = []
		for anim: String in group:
			if not sprite.sprite_frames.has_animation(anim):
				continue
			if anim == "climb" and rope != null:
				player.global_position = Vector2(rope.global_position.x, (rope.top_y() + rope.bottom_y()) / 2.0)
			else:
				player.global_position = ground
			player.camera.reset_smoothing()
			for k: int in sprite.sprite_frames.get_frame_count(anim):
				sprite.play(anim)
				sprite.pause()
				sprite.frame = k
				await _f(3)
				await RenderingServer.frame_post_draw
				cells.append(_close_up(player))
		if cells.is_empty():
			continue
		var strip := Image.create(CELL.x * cells.size(), CELL.y, false, Image.FORMAT_RGBA8)
		for i: int in cells.size():
			strip.blit_rect(cells[i], Rect2i(Vector2i.ZERO, CELL), Vector2i(CELL.x * i, 0))
		strip.save_png(OUT + "%s_%s.png" % [tag, group[0]])
		print("saved ", tag, "_", group[0], " (", cells.size(), " frames)")
	# The level-up moment, on the whole screen.
	player.camera.zoom = zoom
	hud.visible = true
	player.global_position = ground
	player.set_physics_process(true)
	player.camera.reset_smoothing()
	await _f(30)
	GameState.add_xp(GameState.xp_to_next(GameState.level))
	await _f(22)
	await RenderingServer.frame_post_draw
	get_tree().root.get_texture().get_image().save_jpg(OUT + tag + "_level_up.jpg", 0.9)
	print("saved ", tag, "_level_up")
	get_tree().quit()


func _close_up(player: Node2D) -> Image:
	var shot: Image = get_tree().root.get_texture().get_image()
	var feet: Vector2 = get_viewport().get_final_transform() * player.get_global_transform_with_canvas().origin
	var at := Vector2i(int(feet.x) - CELL.x / 2, int(feet.y) - CELL.y + 50)
	at = at.clamp(Vector2i.ZERO, shot.get_size() - CELL)
	return shot.get_region(Rect2i(at, CELL))


func _find_rope(node: Node) -> Rope:
	if node is Rope:
		return node
	for child: Node in node.get_children():
		var found: Rope = _find_rope(child)
		if found != null:
			return found
	return null
