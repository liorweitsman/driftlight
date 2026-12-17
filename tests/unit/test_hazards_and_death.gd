extends GutTest
## Spikes hurt once and throw the hero out (never trap them); dying costs a share of the level's EXP.

const PLAYER_SCENE: PackedScene = preload("res://scenes/player/player.tscn")
const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")


func test_the_throw_goes_up_and_towards_the_nearer_edge() -> void:
	assert_eq(Player.hazard_escape_velocity(10.0, 0.0, 1.0, 160.0, 240.0), Vector2(160, -240), "right of centre: right")
	assert_eq(Player.hazard_escape_velocity(-4.0, 0.0, 1.0, 160.0, 240.0), Vector2(-160, -240))
	assert_eq(Player.hazard_escape_velocity(0.0, 0.0, 1.0, 160.0, 240.0), Vector2(-160, -240), "dead centre: backwards")


func test_standing_on_spikes_hurts_once_and_throws_the_hero_out() -> void:
	var stage := Node2D.new()
	add_child_autofree(stage)
	var floor_body := StaticBody2D.new()
	var floor_shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(400, 20)
	floor_shape.shape = rect
	floor_body.add_child(floor_shape)
	floor_body.position = Vector2(0, 20)
	stage.add_child(floor_body)
	var spikes := Hitbox.new()
	spikes.is_hazard = true
	spikes.damage = 7
	spikes.collision_layer = 16
	spikes.collision_mask = 0
	spikes.monitoring = false
	var spike_shape := CollisionShape2D.new()
	var spike_rect := RectangleShape2D.new()
	spike_rect.size = Vector2(48, 6)
	spike_shape.shape = spike_rect
	spikes.add_child(spike_shape)
	spikes.position = Vector2(0, 7)
	stage.add_child(spikes)
	var player: Player = PLAYER_SCENE.instantiate()
	player.position = Vector2(6, 0)  # feet on the floor, inside the spikes
	stage.add_child(player)
	var full: int = player.health.current
	await wait_seconds(2.5)
	assert_eq(full - player.health.current, 7, "hurt once, not drained")
	assert_gt(absf(player.global_position.x), 24.0 + 4.0, "thrown clear of the spikes")
	assert_false(player.health.is_dead())


func test_dying_costs_a_tenth_of_the_level_bar_but_never_a_level() -> void:
	var state: Node = GAME_STATE_SCRIPT.new()
	state.progress_enabled = false
	add_child_autofree(state)
	state.level = 20
	var bar: int = state.xp_to_next(20)
	state.xp = bar / 2
	var lost: int = state.lose_death_xp()
	assert_eq(lost, int(round(bar * 0.1)))
	assert_eq(state.xp, bar / 2 - lost)
	assert_eq(state.level, 20)
	state.xp = 3
	assert_eq(state.lose_death_xp(), 3, "only what this level has")
	assert_eq(state.xp, 0)
	assert_eq(state.level, 20, "never drops a level")
	assert_eq(state.lose_death_xp(), 0)


## Down + Jump drops through a plank, never through solid ground or the room's bottom row.
func test_drop_through_only_planks_above_the_floor() -> void:
	assert_true(Player.can_drop_through(Room.PLANK_TILES[0], 7, 35), "a plank in the air")
	assert_false(Player.can_drop_through(Vector2i(0, 1), 7, 35), "solid ground")
	assert_false(Player.can_drop_through(Room.PLANK_TILES[0], 35, 35), "the bottom row")
