extends GutTest
## Player movement math: running, gravity, jump cut, coyote time and jump buffer.

const PLAYER_SCENE: PackedScene = preload("res://scenes/player/player.tscn")

var player: Player


func before_each() -> void:
	player = autofree(PLAYER_SCENE.instantiate())


func test_player_accelerates_toward_run_speed_on_ground() -> void:
	var next: float = player.next_horizontal_velocity(0.0, 1.0, true, 0.1)
	assert_almost_eq(next, player.ground_acceleration * 0.1, 0.001, "first step speeds up by accel × delta")
	assert_lte(next, player.run_speed, "never exceeds run_speed")


func test_falling_uses_stronger_gravity_than_rising() -> void:
	var rising_change: float = player.next_vertical_velocity(-100.0, 0.1) - -100.0
	var falling_change: float = player.next_vertical_velocity(100.0, 0.1) - 100.0
	assert_gt(falling_change, rising_change, "falling accelerates faster than rising slows")


func test_fall_speed_is_capped() -> void:
	assert_eq(player.next_vertical_velocity(player.max_fall_speed, 1.0), player.max_fall_speed)


func test_releasing_jump_cuts_only_upward_speed() -> void:
	assert_almost_eq(player.cut_jump(-300.0), -300.0 * player.jump_cut_multiplier, 0.001)
	assert_eq(player.cut_jump(200.0), 200.0, "falling speed is not changed")


func test_jump_needs_both_a_buffered_press_and_coyote_time() -> void:
	assert_true(player.should_jump(0.05, 0.05), "pressed recently, recently grounded")
	assert_false(player.should_jump(0.0, 0.1), "no press")
	assert_false(player.should_jump(0.1, 0.0), "pressed but too long off the ground")


func test_timer_counts_down_to_zero_and_stops() -> void:
	assert_almost_eq(player.tick_timer(0.1, 0.03), 0.07, 0.0001)
	assert_eq(player.tick_timer(0.02, 0.05), 0.0)


func test_animation_follows_state() -> void:
	assert_eq(player.choose_animation(true, Vector2.ZERO, false, false, false), &"idle")
	assert_eq(player.choose_animation(true, Vector2(80, 0), false, false, false), &"run")
	assert_eq(player.choose_animation(false, Vector2(0, -200), false, false, false), &"jump")
	assert_eq(player.choose_animation(false, Vector2(0, 50), false, false, false), &"fall")
	assert_eq(player.choose_animation(false, Vector2(0, 40), true, false, false), &"glide")
	assert_eq(player.choose_animation(true, Vector2.ZERO, false, true, false), &"", "attack animation keeps playing")
	assert_eq(player.choose_animation(true, Vector2.ZERO, false, true, true), &"hurt", "getting hit wins")
	assert_eq(player.choose_animation(true, Vector2(30, 0), false, false, false), &"walk", "slow steps walk")
	assert_eq(player.choose_animation(false, Vector2(0, -10), false, false, false), &"apex", "the top of a jump")
	assert_eq(player.choose_animation(true, Vector2.ZERO, false, false, false, true), &"land", "knees give")
	assert_eq(player.choose_animation(true, Vector2(90, 0), false, false, false, true), &"run",
		"running on after a landing keeps the stride")
	assert_almost_eq(player.stride_rate(player.stride_speed), 1.0, 0.001)
	assert_eq(player.stride_rate(1000.0), player.stride_rate_max, "feet never blur")


func test_slash_points_where_the_attack_goes() -> void:
	assert_eq(player.attack_animation(Player.AttackDirection.UP), &"attack_up")
	assert_almost_eq(player.slash_rotation(Player.AttackDirection.DOWN), PI / 2.0, 0.001)
	assert_almost_eq(player.slash_rotation(Player.AttackDirection.FORWARD), 0.0, 0.001)
