extends "res://tools/shots/ui_shots.gd"
## Pictures of the life touches for docs/motion/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/life_shots.tscn -- <tag>
## Writes <tag>_life.jpg: rows of moments around the hero in a field: running (lean, dust), a critical
## hit on a creature (spark, tilt, number), a dash (afterimages) and a skill going off (cast flash).
## It plays as a made-up Thief: back up user:// first if you care.

const OUT: String = "res://docs/motion/"
## Size of one moment (screen px).
const CELL: Vector2i = Vector2i(560, 360)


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
	var player: Player = world.player
	world._place_player(Vector2(1300, 300))
	await _f(120)
	hud.visible = false
	player.hurtbox.set_deferred(&"monitoring", false)  # the pictures are about the touches, not about getting bumped
	player.hurtbox.set_deferred(&"monitorable", false)
	var rows: Array[Array] = []
	# Running: lean and dust.
	Input.action_press(&"move_right")
	var run: Array[Image] = []
	for i: int in 3:
		await _f(14)
		run.append(await _moment(player))
	Input.action_release(&"move_right")
	rows.append(run)
	await _f(40)
	# A critical hit on a creature right in front.
	var creature: Enemy = _nearest_enemy(player)
	var hit: Array[Image] = []
	if creature != null:
		creature.global_position = player.global_position + Vector2(40, -2)
		creature.set_physics_process(false)
		await _f(10)
		var blow := Hitbox.new()
		blow.damage = 64
		blow.critical = true
		add_child(blow)
		blow.global_position = player.global_position + Vector2(12, -4)
		creature._on_hurt(blow)
		for wait: int in [1, 4, 9]:
			await _f(wait)
			hit.append(await _moment(player))
		blow.queue_free()
		creature.queue_free()  # out of the way, so it can't bump the hero during the dash
	rows.append(hit)
	await _f(30)
	# A dash: afterimages (a rush, seen from where it started).
	var dash: Array[Image] = []
	var origin: Vector2 = player.global_position
	var start: Vector2 = origin + Vector2(50, 0)
	for wait: int in [2, 3, 4]:  # the same rush, caught later and later
		player.global_position = origin
		player.facing = 1.0
		player.forget_motion()
		await _f(2)
		player._rush_speed = 360.0
		player._rush_left = 0.3
		await _f(wait)
		dash.append(await _moment(player, start))
		await _f(30)
	rows.append(dash)
	await _f(50)
	# A skill going off: the cast flash and the body pop.
	var cast: Array[Image] = []
	for skill_id: StringName in Jobs.skills_of(GameState.job):
		var skill: SkillData = SkillData.find(skill_id)
		if skill != null and skill.kind == SkillData.Kind.STRIKE and player.skills.cast(skill_id):
			break
	for wait: int in [1, 4, 8]:
		await _f(wait)
		cast.append(await _moment(player))
	rows.append(cast)
	var sheet := Image.create(CELL.x * 3, CELL.y * rows.size(), false, Image.FORMAT_RGBA8)
	for r: int in rows.size():
		for c: int in rows[r].size():
			var cell: Image = rows[r][c]
			cell.convert(Image.FORMAT_RGBA8)
			sheet.blit_rect(cell, Rect2i(Vector2i.ZERO, CELL), Vector2i(CELL.x * c, CELL.y * r))
	sheet.save_jpg(OUT + tag + "_life.jpg", 0.88)
	print("saved ", OUT + tag + "_life.jpg")
	get_tree().quit()


func _moment(player: Node2D, around: Vector2 = Vector2.INF) -> Image:
	await RenderingServer.frame_post_draw
	var shot: Image = get_tree().root.get_texture().get_image()
	var spot: Vector2 = player.global_position if around == Vector2.INF else around
	var feet: Vector2 = get_viewport().get_final_transform() * (get_viewport().get_canvas_transform() * spot)
	var at := Vector2i(int(feet.x) - CELL.x / 2 + 60, int(feet.y) - CELL.y + 90)
	at = at.clamp(Vector2i.ZERO, shot.get_size() - CELL)
	return shot.get_region(Rect2i(at, CELL))


func _nearest_enemy(player: Node2D) -> Enemy:
	var best: Enemy = null
	for node: Node in world.current_room.find_children("*", "Enemy", true, false):
		var enemy: Enemy = node as Enemy
		if enemy != null and not enemy is Boss and (best == null or
				enemy.global_position.distance_to(player.global_position) < best.global_position.distance_to(player.global_position)):
			best = enemy
	return best
