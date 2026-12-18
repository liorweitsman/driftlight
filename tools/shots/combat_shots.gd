extends "res://tools/shots/ui_shots.gd"
## Combat pictures for docs/combat/ (run it, it quits when done; it plays as a made-up Warrior, so back up
## user:// first if you care):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/combat_shots.tscn -- <tag>
## Writes <tag>_creature_tag.png (a creature's name and health bar after a few hits) and <tag>_swing.png
## (every frame of the geared Warrior's forward swing, in game).

const OUT: String = "res://docs/combat/"
const MEADOW: String = "res://scenes/levels/windlight_meadows/meadow_02_kite_hill.tscn"
const CELL: Vector2i = Vector2i(300, 300)


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	_run.call_deferred()


func _save_crop(image: Image, centre: Vector2, size: Vector2i) -> Image:
	var at := Vector2i(int(centre.x) - size.x / 2, int(centre.y) - size.y / 2)
	at = at.clamp(Vector2i.ZERO, Vector2i(image.get_width(), image.get_height()) - size)
	return image.get_region(Rect2i(at, size))


func _screen_of(node: Node2D) -> Vector2:
	return node.get_global_transform_with_canvas().origin * get_tree().root.get_final_transform().get_scale()


func _run() -> void:
	var tag: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "after"
	_make_hero()
	GameState.job = &"blade"
	GameState.job_path = &""
	GameState.equipped.clear()
	GameState.equipped_bonus.clear()
	GameState.equipped_extra.clear()
	for item: ItemData in _best_gear():
		GameState.give_item(item)
		GameState.equip(item.id)
	GameState.autosave_enabled = false
	Juice.pauses_enabled = false
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	world._load_room(MEADOW)
	await _f(5)
	var player: Player = world.player
	var creature: Enemy = null
	for node: Node in world.current_room.find_children("*", "Enemy", true, false):
		if creature == null:
			creature = node as Enemy
		else:
			node.queue_free()
	world._place_player(creature.global_position + Vector2(-34, -6))
	await _f(40)
	hud.visible = false
	creature.set_physics_process(false)
	creature.health.set_max_health(creature.health.max_health * 20)
	creature.health.restore_full()
	for i: int in 3:
		player.facing = 1.0
		player.call(&"_start_attack", Player.AttackDirection.FORWARD)
		creature._on_hurt(player.attack_hitbox)
		await _f(20)
	await RenderingServer.frame_post_draw
	var image: Image = get_tree().root.get_texture().get_image()
	_save_crop(image, _screen_of(creature) + Vector2(-60, -40), Vector2i(560, 360)).save_png(OUT + tag + "_creature_tag.png")
	print("saved creature tag")
	# The pickup log on the right after a few kills: each creature's EXP, beside what it dropped.
	hud.visible = true
	var kinds: Array[String] = ["Tufthop", "Mossling"]
	for k: int in kinds.size():
		hud.log_xp(creature.xp_reward + k * 3, kinds[k])
	hud.log_pickup(ItemData.find(&"kelp_tonic"), 2)
	creature.health.take_damage(creature.health.current)
	await _f(30)
	await RenderingServer.frame_post_draw
	image = get_tree().root.get_texture().get_image()
	image.get_region(Rect2i(1180, 420, 740, 520)).save_png(OUT + tag + "_kill_log.png")
	print("saved kill log")
	hud.visible = false
	# The swing, frame by frame.
	if is_instance_valid(creature):
		creature.queue_free()
	player.set_physics_process(false)
	var sprite: AnimatedSprite2D = player.get_node("Visual/Sprite")
	var frames: int = sprite.sprite_frames.get_frame_count(&"attack")
	var strip := Image.create(CELL.x * frames, CELL.y, false, Image.FORMAT_RGBA8)
	for f: int in frames:
		sprite.play(&"attack")
		sprite.pause()
		sprite.frame = f
		await _f(3)
		await RenderingServer.frame_post_draw
		var shot: Image = get_tree().root.get_texture().get_image()
		shot.convert(Image.FORMAT_RGBA8)
		strip.blit_rect(_save_crop(shot, _screen_of(player) + Vector2(10, -30), CELL), Rect2i(Vector2i.ZERO, CELL), Vector2i(f * CELL.x, 0))
	strip.save_png(OUT + tag + "_swing.png")
	print("saved swing")
	get_tree().quit()
