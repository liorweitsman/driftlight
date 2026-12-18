class_name World
extends Node2D
## Runs the game: loads rooms, moves the player between them, and handles death and respawn.

## The room a new game starts in.
@export_file("*.tscn") var start_room: String = "res://scenes/levels/rope_shoals/shoals_01_landing_isle.tscn"
## Seconds the death screen shows before respawning.
@export var respawn_delay: float = 1.8
## Seconds after arriving in a room before its doorways react (avoids bouncing back).
@export var exit_cooldown: float = 0.25
## Seconds the player can't be hurt after walking into a room, so a creature near the doorway
## can't knock them straight back out.
@export var arrival_grace: float = 1.5
## How far below a room's bottom edge the player can fall before being sent back (px).
@export var fall_out_margin: float = 48.0
@export_group("Movement milestone")
## Colour of the burst of light when movement skills open (Lv 30) or grow.
@export var milestone_color: Color = Color(1.0, 0.86, 0.45)
## Size of that burst (px).
@export var milestone_burst_size: float = 96.0
## Seconds the burst lasts.
@export var milestone_burst_time: float = 1.2
@export_group("Backdrop")
## How far the bushes behind the terrain sink below the ground line, so their roots stay hidden (px).
@export var foreground_sink: float = 12.0
## Backdrop layers that reach down to the ground (hills, bushes, rocks, mist): fixed to the world up and down
## so they never slide against the terrain when the camera rises or falls (a jump, a rope). Each keeps
## the look it was painted with while you stand on the room's main ground line (_anchor_ground_layers).
@export var ground_layers: Array[StringName] = [&"MidIslands", &"Foliage", &"Fog"]
@export_group("Level up")
## How much the camera pushes in for a moment when you level up (1.06 = 6% closer).
@export var level_up_zoom_punch: float = 1.07
## Seconds the push-in takes to settle back.
@export var level_up_zoom_time: float = 0.6
@export_group("Dropping items")
## How hard an item the hero drops is tossed: forwards and up (world px/s).
@export var drop_toss: Vector2 = Vector2(70.0, 160.0)
@export_group("")
## Load the saved game on start. Turn off to always start fresh while testing.
@export var load_save_on_start: bool = true

var current_room: Room = null
var current_room_path: String = ""

var _exit_cooldown_left: float = 0.0
var _changing_room: bool = false

@onready var player: Player = $Player
@onready var _room_holder: Node2D = $Rooms
@onready var _hud: Hud = $Hud
@onready var _death_screen: DeathScreen = $DeathScreen


## Backdrops drift, sway and shimmer (BackdropLife); off for still pictures.
@export var living_backdrops: bool = true
## The Lantern Wisp following the hero, if they own one (null otherwise).
var pet: LootPet = null


func _ready() -> void:
	add_to_group("world")
	if load_save_on_start:
		GameState.load_game()
	GameState.leveled_up.connect(_on_leveled_up)
	GameState.skills_grew.connect(_on_skills_grew)
	GameState.pet_changed.connect(_sync_pet)
	get_viewport().size_changed.connect(_on_view_resized)
	player.died.connect(_on_player_died)
	_hud.bind_player(player)
	if GameState.location_room != "" and ResourceLoader.exists(GameState.location_room):
		_load_room(GameState.location_room)
		_place_player(current_room.safe_spot(GameState.location_position, Player.FEET_OFFSET))
	elif GameState.checkpoint_room != "" and ResourceLoader.exists(GameState.checkpoint_room):
		_load_room(GameState.checkpoint_room)
		_place_player(current_room.safe_spot(GameState.checkpoint_position, Player.FEET_OFFSET))
	else:
		_load_room(start_room)
		_place_player(current_room.get_player_start())
	_sync_pet()
	if GameState.saved_hp > 0 and GameState.saved_hp < player.health.max_health:
		player.health.take_damage(player.health.max_health - GameState.saved_hp)
	GameState.autosave_enabled = load_save_on_start
	if load_save_on_start and not GameState.look_chosen:  # a new game: choose how Pell looks first
		_hud.look_window.open.call_deferred()


func _physics_process(delta: float) -> void:
	_exit_cooldown_left = maxf(_exit_cooldown_left - delta, 0.0)
	if not player.is_dead():
		GameState.location_room = current_room_path
		GameState.location_position = player.safe_position()
		GameState.saved_hp = player.health.current
	# Last-resort safety net only: every room has ground all along its bottom (tests/unit/test_no_pits.gd),
	# so this should never happen. If it ever does, put the player back on solid ground.
	if current_room != null and not player.is_dead():
		if player.global_position.y > current_room.get_bounds().end.y + fall_out_margin:
			player.return_to_safe_ground()


## Rooms you have left this session, as Room.snapshot() gave them: creatures, respawn waits and items
## on the ground are put back when you return (not saved to disk).
var room_states: Dictionary[String, Dictionary] = {}


func _load_room(path: String) -> void:
	if current_room != null:
		room_states[current_room_path] = current_room.snapshot()
		_room_holder.remove_child(current_room)
		current_room.queue_free()
	current_room = (load(path) as PackedScene).instantiate()
	current_room_path = path
	QuestPlaces.here_path = path
	GameState.mark_visited(path)
	GameState.record(&"room_entries")
	_room_holder.add_child(current_room)
	if room_states.has(path):
		current_room.restore(room_states[path])
	for exit: RoomExit in current_room.get_exits():
		exit.player_entered.connect(_on_exit_entered)
	_apply_camera_limits(current_room.get_bounds())
	_fit_foreground()
	if living_backdrops:
		BackdropLife.attach(current_room)
	if GameState.has_lost_embers_in(path):
		LostEmbers.spawn(current_room, GameState.lost_embers_position)
	_exit_cooldown_left = exit_cooldown
	_hud.show_room_title(current_room.room_title, current_room.area_name)
	_hud.minimap.show_room(current_room, player)
	_hud.list_people(_hud.minimap.people_text())
	Audio.play_music(current_room.music)


## The backdrop's Foreground layer is a row of dark bushes just behind the terrain, fixed to the world
## vertically: stand it on the room's main ground line, its roots sunk out of sight behind the ground.
func _fit_foreground() -> void:
	var foreground: Node2D = current_room.find_child("Foreground", true, false) as Node2D
	var bushes: Sprite2D = foreground.get_child(0) as Sprite2D if foreground != null and foreground.get_child_count() > 0 else null
	if bushes != null:
		var ground: float = current_room.to_global(Vector2(0, current_room.ground_line_y())).y
		var height: float = bushes.get_rect().size.y * bushes.scale.y
		var parent: Node2D = foreground.get_parent() as Node2D
		var local_ground: float = parent.to_local(Vector2(0, ground)).y if parent != null else ground
		bushes.position.y = local_ground - foreground.position.y + foreground_sink - height
	_anchor_ground_layers()
	_fit_backdrop()


## Parallax2D places a layer at scroll_offset + screen_offset * (1 - scroll_scale), where screen_offset is
## the camera's centre less half the view. A ground layer gets scroll 1 up and down (it moves with the world),
## and the offset that puts it where it was painted to be when the camera frames the hero on the ground line.
func _anchor_ground_layers() -> void:
	var view: Vector2 = get_viewport().get_visible_rect().size
	var bounds: Rect2i = current_room.get_bounds()
	var height: float = view.y / player.camera.zoom.y
	var ground: float = current_room.to_global(Vector2(0, current_room.ground_line_y())).y
	var centre: float = clampf(ground, bounds.position.y + height / 2.0, maxf(bounds.position.y + height / 2.0, bounds.end.y - height / 2.0))
	var screen_offset: float = centre - view.y / 2.0
	for name: StringName in ground_layers:
		var layer: Parallax2D = current_room.find_child(String(name), true, false) as Parallax2D
		if layer == null:
			continue
		if not layer.has_meta(&"painted_scroll"):
			layer.set_meta(&"painted_scroll", layer.scroll_scale)
			layer.set_meta(&"painted_offset", layer.scroll_offset)
		var painted: Vector2 = layer.get_meta(&"painted_scroll")
		var offset: Vector2 = layer.get_meta(&"painted_offset")
		layer.scroll_scale = Vector2(painted.x, 1.0)
		layer.scroll_offset = anchored_offset(offset, painted, screen_offset)


## A ground layer's new scroll offset: with up-and-down scroll 1 it sits, when the camera frames the ground
## line (screen offset `screen_offset_y`), exactly where its painted offset and scroll put it.
static func anchored_offset(painted_offset: Vector2, painted_scroll: Vector2, screen_offset_y: float) -> Vector2:
	return Vector2(painted_offset.x, painted_offset.y + screen_offset_y * (1.0 - painted_scroll.y))


## Backdrops were painted for a 16:9 screen. On wider (or taller) screens, the fixed sky is scaled
## up to cover the view (keeping its shape) and the scrolling layers repeat enough times to reach
## both edges.
func _fit_backdrop() -> void:
	var view: Vector2 = get_viewport().get_visible_rect().size
	var cover: float = maxf(view.x / BASE_VIEW.x, view.y / BASE_VIEW.y)
	for node: Node in current_room.find_children("*", "Parallax2D", true, false):
		var layer: Parallax2D = node as Parallax2D
		if layer.repeat_size.x > 0.0:
			if not layer.has_meta(&"base_repeat_times"):
				layer.set_meta(&"base_repeat_times", layer.repeat_times)
			var needed: int = ceili(view.x / player.camera.zoom.x / layer.repeat_size.x / maxf(layer.scale.x, 0.01)) + 2
			layer.repeat_times = maxi(int(layer.get_meta(&"base_repeat_times")), needed)
			if layer.scroll_scale.y == 0.0:  # fixed to the screen's height: keep it on the bottom edge
				if not layer.has_meta(&"base_scroll_offset"):
					layer.set_meta(&"base_scroll_offset", layer.scroll_offset)
				layer.scroll_offset = (layer.get_meta(&"base_scroll_offset") as Vector2) \
					+ Vector2(0.0, (view.y - BASE_VIEW.y) / player.camera.zoom.y / maxf(layer.scale.y, 0.01))
		elif layer.scroll_scale == Vector2.ZERO:
			for child: Node in layer.get_children():
				var sprite: Node2D = child as Node2D
				if sprite == null:
					continue
				if not sprite.has_meta(&"base_scale"):
					sprite.set_meta(&"base_scale", sprite.scale)
				sprite.scale = (sprite.get_meta(&"base_scale") as Vector2) * maxf(1.0, cover)


## The view the backdrops were painted for (view units, 16:9).
const BASE_VIEW: Vector2 = Vector2(480, 270)


## The camera zoom for a view of `view_size` units on a room of `room_size` units: the player's
## usual zoom, or closer when the room is narrower (or shorter) than the view, so a very wide
## screen never sees past a small room's edges.
static func fit_zoom(base_zoom: float, view_size: Vector2, room_size: Vector2) -> float:
	var zoom: float = base_zoom
	if room_size.x > 0.0:
		zoom = maxf(zoom, view_size.x / room_size.x)
	if room_size.y > 0.0:
		zoom = maxf(zoom, view_size.y / room_size.y)
	return zoom


## Refits the camera when the window changes shape.
func _on_view_resized() -> void:
	if current_room != null and is_instance_valid(current_room):
		_apply_camera_limits(current_room.get_bounds())
		_fit_foreground()


func _apply_camera_limits(bounds: Rect2i) -> void:
	var camera: Camera2D = player.camera
	var zoom: float = fit_zoom(player.camera_zoom, get_viewport().get_visible_rect().size, Vector2(bounds.size))
	camera.zoom = Vector2(zoom, zoom)
	camera.limit_left = bounds.position.x
	camera.limit_top = bounds.position.y
	camera.limit_right = bounds.end.x
	camera.limit_bottom = bounds.end.y


func _place_player(at_position: Vector2) -> void:
	player.let_go_of_rope()
	player.global_position = at_position
	player.forget_motion()
	player.set_safe_position(at_position)
	player.snap_camera()
	if pet != null:
		pet.snap_to_hero()


## Puts what the hero dropped from the bag (GameState.drop_from_bag) on the ground in front of them.
## It keeps its roll and scroll upgrades, lasts ItemDrop.hero_drop_lifetime and the Wisp leaves it.
func drop_from_hero(content: Dictionary) -> ItemDrop:
	var item: ItemData = ItemData.find(content.get("id", &""))
	if item == null or current_room == null:
		return null
	var drop: ItemDrop = ItemDrop.spawn(current_room, player.global_position + Vector2(0, -12), item, int(content.get("count", 1)))
	drop.bonus = content.get("bonus", {})
	drop.extra = content.get("extra", {})
	drop.from_hero = true
	drop.velocity = Vector2(player.facing * drop_toss.x, -drop_toss.y)
	Audio.play_sfx(&"pickup", -8.0)
	return drop


## Calls the Lantern Wisp when the hero owns one (GameState.pet), or sends it away.
func _sync_pet() -> void:
	if GameState.pet == &"" and pet != null:
		pet.queue_free()
		pet = null
	elif GameState.pet != &"" and pet == null:
		pet = LootPet.new()
		pet.hero = player
		add_child(pet)


func _on_exit_entered(exit: RoomExit) -> void:
	if _exit_cooldown_left > 0.0 or _changing_room or player.is_dead():
		return
	_changing_room = true
	Audio.play_sfx(&"door", -6.0)
	_go_through.call_deferred(exit.target_room, exit.target_exit)


func _go_through(target_room: String, target_exit: StringName) -> void:
	_load_room(target_room)
	var arrival: RoomExit = current_room.find_exit(target_exit)
	if arrival != null:
		_place_player(arrival.get_arrival_position())
	else:
		push_warning("Exit '%s' not found in %s" % [target_exit, target_room])
		_place_player(current_room.get_player_start())
	player.velocity = Vector2.ZERO
	player.hurtbox.make_invincible(arrival_grace)
	_changing_room = false
	GameState.location_room = current_room_path
	GameState.location_position = player.global_position
	GameState.request_save()


func _on_player_died() -> void:
	GameState.drop_embers_on_death(current_room_path, player.global_position)
	var lost_xp: int = GameState.lose_death_xp()
	Audio.play_sfx(&"death")
	_death_screen.play("Lost %s EXP" % Fmt.num(lost_xp) if lost_xp > 0 else "")
	await get_tree().create_timer(respawn_delay).timeout
	_respawn()


func _respawn() -> void:
	var room_path: String = GameState.checkpoint_room
	var spawn_position: Vector2
	if room_path == "" or not ResourceLoader.exists(room_path):
		_load_room(start_room)
		spawn_position = current_room.get_player_start()
	else:
		_load_room(room_path)
		spawn_position = current_room.safe_spot(GameState.checkpoint_position, Player.FEET_OFFSET)
	player.respawn(spawn_position)
	player.set_safe_position(spawn_position)
	_death_screen.clear()


## Movement skills opened (the Lv 30 milestone) or grew a stage: a banner and a burst of light.
func _on_skills_grew(level: int, unlocked: Array[StringName], grown: Array[StringName]) -> void:
	var names: Callable = func(ids: Array[StringName]) -> String:
		return ", ".join(ids.map(func(id: StringName) -> String: return SkillData.find(id).display_name))
	if not unlocked.is_empty():
		_hud.banner.announce("Level %d milestone" % level, "Movement skills open!",
			"%s: spend skill points on them (%s)" % [names.call(unlocked), Hud.key_name(&"skills_window")])
	for skill_id: StringName in grown:
		var skill: SkillData = SkillData.find(skill_id)
		_hud.banner.announce("Level %d" % level, "%s grows stronger" % skill.display_name,
			skill.growth_text(level - 1, level))
	SkillEffect.spawn(player, Vector2(0, 4), SkillEffect.Style.RING, milestone_color,
		Vector2.ONE * milestone_burst_size, player.facing, milestone_burst_time)
	Audio.play_sfx(&"ability", -2.0)


func _on_leveled_up(level: int) -> void:
	player.health.restore_full()
	Audio.play_sfx(&"level_up_fanfare", -2.0)
	LevelUpBurst.spawn(player, level)
	_punch_camera()
	_hud.celebrate_level(level, "+%d ability points: press %s to spend them" % [
		GameState.ability_points_per_level, Hud.key_name(&"stats_window")])


## The camera pushes in a little and eases back (the level-up celebration).
func _punch_camera() -> void:
	var camera: Camera2D = player.camera
	var settled: Vector2 = camera.zoom
	var punch := camera.create_tween()
	punch.tween_property(camera, "zoom", settled * level_up_zoom_punch, level_up_zoom_time * 0.25) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	punch.tween_property(camera, "zoom", settled, level_up_zoom_time * 0.75) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
