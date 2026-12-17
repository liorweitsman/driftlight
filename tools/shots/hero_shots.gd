extends "res://tools/shots/ui_shots.gd"
## Pictures of the hero on the ground for docs/hero/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/hero_shots.tscn -- <tag>
## Writes <tag>_ground.png (rows: maps from several regions; columns: standing, then walking and running
## frames, close up at the feet) and <tag>_with_monster.png (the hero beside a creature, at play zoom).
## It plays as a made-up Thief: back up user:// first if you care.

const OUT: String = "res://docs/hero/"
## Maps from different regions, to check the feet on each kind of ground.
const MAPS: Array[String] = [
	"res://scenes/levels/windward_isles/windlight.tscn",
	"res://scenes/levels/windlight_meadows/meadow_05_breezy_hollow.tscn",
	"res://scenes/levels/glass_reach/glass_01_glimmer_path.tscn",
	"res://scenes/levels/deepwood/deep_05_elder_grove.tscn",
	"res://scenes/levels/sandsea/sand_02_palm_oasis.tscn",
	"res://scenes/levels/frostpeak/frost_06_cold_summit.tscn",
]
## [animation, frame] of each column.
const COLUMNS: Array[Array] = [["idle", 0], ["walk", 0], ["walk", 2], ["walk", 4], ["walk", 6], ["run", 1], ["run", 3], ["run", 5]]
## Each region's field creatures, in the order you meet them (the sizes picture).
const SIZE_ROWS: Array[Array] = [["hush", "gustling", "tufthop"], ["shardling", "prism_moth", "geodite"],
	["mossling", "thornback", "sporepuff"], ["nutling", "snapclaw", "jellybloom"], ["scarabite", "cactling", "duneray"],
	["snowbun", "icehorn", "frostwisp"]]
## Size of one close-up (screen px).
const CELL: Vector2i = Vector2i(220, 300)


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	_run.call_deferred()


func _run() -> void:
	var tag: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "after"
	_make_hero()
	GameState.equipped.erase(ItemData.Slot.HAT)  # show the hood and mask
	GameState.autosave_enabled = false
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	hud.visible = false
	var player: Player = world.player
	var tag_label: Node = player.find_child("NameTag", true, false)
	if tag_label != null:
		tag_label.visible = false
	var sprite: AnimatedSprite2D = player.get_node("Visual/Sprite")
	if "sizes" in OS.get_cmdline_user_args():
		await _sizes(tag, player, sprite)
		get_tree().quit()
		return
	var sheet := Image.create(CELL.x * COLUMNS.size(), CELL.y * MAPS.size(), false, Image.FORMAT_RGBA8)
	for row: int in MAPS.size():
		world._load_room(MAPS[row])
		await _f(5)
		for enemy: Node in world.current_room.find_children("*", "Enemy", true, false):
			enemy.queue_free()
		world._place_player(world.current_room.get_player_start())
		player.set_physics_process(true)
		await _f(60)
		player.set_physics_process(false)
		for col: int in COLUMNS.size():
			sprite.play(COLUMNS[col][0])
			sprite.pause()
			sprite.frame = COLUMNS[col][1]
			await _f(3)
			await RenderingServer.frame_post_draw
			sheet.blit_rect(_feet_close_up(player), Rect2i(Vector2i.ZERO, CELL), Vector2i(CELL.x * col, CELL.y * row))
	sheet.save_png(OUT + tag + "_ground.png")
	print("saved ", tag, "_ground")
	# Beside a creature, at the zoom you play at.
	world._load_room("res://scenes/levels/windlight_meadows/meadow_05_breezy_hollow.tscn")
	await _f(5)
	player.set_physics_process(true)
	for enemy: Node in world.current_room.find_children("*", "Enemy", true, false):
		enemy.queue_free()
	world._place_player(world.current_room.get_player_start() + Vector2(60, -10))
	await _f(40)
	# A meadow creature on the same floor, a step away, frozen once it has settled (before it can wander off).
	var creature: Enemy = (load("res://scenes/enemies/mossling.tscn") as PackedScene).instantiate()
	world.current_room.add_child(creature)
	creature.global_position = player.global_position + Vector2(56, -6)
	await _f(8)
	creature.set_physics_process(false)
	creature.set_process(false)
	player.set_physics_process(false)
	if tag_label != null:
		tag_label.visible = false
	sprite.play(&"idle")
	await _f(10)
	await RenderingServer.frame_post_draw
	var shot: Image = get_tree().root.get_texture().get_image()
	var feet: Vector2 = get_viewport().get_final_transform() * player.get_global_transform_with_canvas().origin
	var size := Vector2i(900, 520)
	var at := Vector2i(int(feet.x) - 300, int(feet.y) - 340).clamp(Vector2i.ZERO, shot.get_size() - size)
	shot.get_region(Rect2i(at, size)).save_png(OUT + tag + "_with_monster.png")
	print("saved ", tag, "_with_monster")
	get_tree().quit()


## <tag>_sizes.png: one row per region, the hero beside that region's three field creatures, at play zoom.
func _sizes(tag: String, player: Player, sprite: AnimatedSprite2D) -> void:
	var rows: Array[Image] = []
	for region: Array in SIZE_ROWS:
		world._load_room("res://scenes/levels/windward_isles/windlight.tscn")
		await _f(5)
		for other: Node in world.current_room.find_children("*", "Enemy", true, false) \
				+ world.current_room.find_children("*", "Npc", true, false):
			other.queue_free()
		world._place_player(world.current_room.get_player_start())
		player.set_physics_process(true)
		await _f(40)
		player.set_physics_process(false)
		var creatures: Array[Enemy] = []
		var floor_y: float = player.global_position.y + Player.FEET_OFFSET
		for i: int in region.size():
			var creature: Enemy = (load("res://scenes/enemies/%s.tscn" % region[i]) as PackedScene).instantiate()
			creature.elite_chance = 0.0
			var body: CollisionShape2D = creature.get_node_or_null("CollisionShape2D") as CollisionShape2D
			# Walkers stand on the hero's floor; flyers hover at the hero's chest height.
			var lift: float = body.position.y + body.shape.get_rect().end.y if body != null and body.shape != null else 22.0
			world.current_room.add_child(creature)
			creature.process_mode = Node.PROCESS_MODE_DISABLED
			creature.global_position = Vector2(player.global_position.x + 42 + 40 * i, floor_y - lift)
			creatures.append(creature)
		await _f(3)
		sprite.play(&"idle")
		await _f(5)
		await RenderingServer.frame_post_draw
		var shot: Image = get_tree().root.get_texture().get_image()
		var feet: Vector2 = get_viewport().get_final_transform() * player.get_global_transform_with_canvas().origin
		var size := Vector2i(840, 240)
		var at := Vector2i(int(feet.x) - 90, int(feet.y) - 190).clamp(Vector2i.ZERO, shot.get_size() - size)
		rows.append(shot.get_region(Rect2i(at, size)))
		for creature: Enemy in creatures:
			creature.queue_free()
	var sheet := Image.create(840, 240 * rows.size(), false, Image.FORMAT_RGBA8)
	for i: int in rows.size():
		sheet.blit_rect(rows[i], Rect2i(Vector2i.ZERO, rows[i].get_size()), Vector2i(0, 240 * i))
	sheet.save_png(OUT + tag + "_sizes.png")
	print("saved ", tag, "_sizes")


func _feet_close_up(player: Node2D) -> Image:
	var shot: Image = get_tree().root.get_texture().get_image()
	var feet: Vector2 = get_viewport().get_final_transform() * player.get_global_transform_with_canvas().origin
	var at := Vector2i(int(feet.x) - CELL.x / 2, int(feet.y) - CELL.y + 90)
	at = at.clamp(Vector2i.ZERO, shot.get_size() - CELL)
	if "debug" in OS.get_cmdline_user_args():
		# A red line where the collision box's bottom (the floor) is, to check the soles against it.
		var floor_at: Vector2 = get_viewport().get_final_transform() * (player.get_global_transform_with_canvas() * Vector2(0, Player.FEET_OFFSET))
		shot.fill_rect(Rect2i(int(feet.x) - 60, int(floor_at.y), 120, 1), Color.RED)
	return shot.get_region(Rect2i(at, CELL))
