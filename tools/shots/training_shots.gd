extends "res://tools/shots/ui_shots.gd"
## Pictures of the training grounds for docs/training/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/training_shots.tscn
## For each ground: <name>_whole.jpg (the camera pulled back to show the whole map, no HUD) and
## <name>_play.jpg (the hero on the first tier, HUD and minimap on). It plays as a made-up Thief who
## can't be hurt: back up user:// first.

const DIR: String = "res://scenes/levels/training/"
const OUT: String = "res://docs/training/"


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	_make_hero()
	GameState.autosave_enabled = false
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	var files: PackedStringArray = DirAccess.get_files_at(DIR)
	for file: String in files:
		if not file.ends_with(".tscn"):
			continue
		world._load_room(DIR + file)
		await _f(5)
		var player: Player = world.player
		player.hurtbox.set_deferred(&"monitoring", false)  # the pictures are about the map, not about getting bumped
		player.hurtbox.set_deferred(&"monitorable", false)
		var bounds: Rect2i = world.current_room.get_bounds()
		world._place_player(Vector2(bounds.get_center().x - 120, 24 * 16 - 12))
		await _f(120)
		var name: String = file.get_basename()
		hud.visible = true
		await _save(OUT + name + "_play.jpg")
		# Pull the camera back until the whole width shows, the map's floor at the bottom of the picture.
		player.set_physics_process(false)
		var camera: Camera2D = player.camera
		var view: Vector2 = get_viewport().get_visible_rect().size
		var zoom: float = view.x / bounds.size.x
		camera.zoom = Vector2(zoom, zoom)
		camera.limit_top = bounds.end.y - int(view.y / zoom)
		camera.position_smoothing_enabled = false
		hud.visible = false
		# The painted sky is sized for the normal view: show the map over a plain sky instead.
		var backdrop: CanvasItem = world.current_room.get_node_or_null("Backdrop") as CanvasItem
		if backdrop != null:
			backdrop.visible = false
		RenderingServer.set_default_clear_color(Color("9cc0dc"))
		await _f(30)
		await _save(OUT + name + "_whole.jpg")
		player.set_physics_process(true)
	get_tree().quit()


func _save(path: String) -> void:
	await RenderingServer.frame_post_draw
	get_tree().root.get_texture().get_image().save_jpg(path, 0.88)
	print("saved ", path)
