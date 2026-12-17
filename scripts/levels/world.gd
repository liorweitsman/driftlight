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


func _ready() -> void:
	add_to_group("world")
	if load_save_on_start:
		GameState.load_game()
	GameState.leveled_up.connect(_on_leveled_up)
	GameState.skills_grew.connect(_on_skills_grew)
	player.died.connect(_on_player_died)
	_hud.bind_player(player)
	if GameState.location_room != "" and ResourceLoader.exists(GameState.location_room):
		_load_room(GameState.location_room)
		_place_player(GameState.location_position)
	elif GameState.checkpoint_room != "" and ResourceLoader.exists(GameState.checkpoint_room):
		_load_room(GameState.checkpoint_room)
		_place_player(GameState.checkpoint_position)
	else:
		_load_room(start_room)
		_place_player(current_room.get_player_start())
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


func _load_room(path: String) -> void:
	if current_room != null:
		_room_holder.remove_child(current_room)
		current_room.queue_free()
	current_room = (load(path) as PackedScene).instantiate()
	current_room_path = path
	GameState.mark_visited(path)
	GameState.record(&"room_entries")
	_room_holder.add_child(current_room)
	for exit: RoomExit in current_room.get_exits():
		exit.player_entered.connect(_on_exit_entered)
	_apply_camera_limits(current_room.get_bounds())
	_fit_foreground()
	if GameState.has_lost_embers_in(path):
		LostEmbers.spawn(current_room, GameState.lost_embers_position)
	_exit_cooldown_left = exit_cooldown
	_hud.show_room_title(current_room.room_title, current_room.area_name)
	Audio.play_music(current_room.music)


## The backdrop's Foreground layer is fixed to the screen (one screen high at zoom 1); scale it back
## by the camera zoom so its plants stay along the bottom edge of the screen.
func _fit_foreground() -> void:
	var foreground: Node2D = current_room.find_child("Foreground", true, false) as Node2D
	if foreground != null:
		foreground.scale = Vector2.ONE / player.camera.zoom


func _apply_camera_limits(bounds: Rect2i) -> void:
	var camera: Camera2D = player.camera
	camera.limit_left = bounds.position.x
	camera.limit_top = bounds.position.y
	camera.limit_right = bounds.end.x
	camera.limit_bottom = bounds.end.y


func _place_player(at_position: Vector2) -> void:
	player.let_go_of_rope()
	player.global_position = at_position
	player.set_safe_position(at_position)
	player.camera.reset_smoothing()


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
	Audio.play_sfx(&"death")
	_death_screen.play()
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
		spawn_position = GameState.checkpoint_position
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
	Audio.play_sfx(&"level_up", -4.0)
	_hud.show_message("Level up!  You reached level %d.\n+%d ability points: press %s to spend them." % [
		level, GameState.ability_points_per_level, Hud.key_name(&"stats_window")], 3.5)
