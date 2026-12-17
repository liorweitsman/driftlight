extends GutTest
## Combat helpers, hurtbox invincibility, player attack choice and the Hush's turning rule.

const PLAYER_SCENE: PackedScene = preload("res://scenes/player/player.tscn")
const HUSH_SCENE: PackedScene = preload("res://scenes/enemies/hush.tscn")


func test_knockback_pushes_away_from_source() -> void:
	var right: Vector2 = Combat.knockback_velocity(Vector2(0, 0), Vector2(10, 0), 100.0, 50.0)
	var left: Vector2 = Combat.knockback_velocity(Vector2(0, 0), Vector2(-10, 0), 100.0, 50.0)
	assert_eq(right, Vector2(100, -50))
	assert_eq(left, Vector2(-100, -50))


func test_hurtbox_ignores_hits_while_invincible() -> void:
	var hurtbox: Hurtbox = Hurtbox.new()
	hurtbox.invincibility_time = 1.0
	add_child_autofree(hurtbox)
	var hitbox: Hitbox = Hitbox.new()
	add_child_autofree(hitbox)
	watch_signals(hurtbox)
	hurtbox.receive_hit(hitbox)
	assert_true(hurtbox.is_invincible())
	assert_signal_emit_count(hurtbox, "hurt", 1)


func test_hitbox_reports_landed_hits() -> void:
	var hitbox: Hitbox = Hitbox.new()
	add_child_autofree(hitbox)
	var hurtbox: Hurtbox = Hurtbox.new()
	add_child_autofree(hurtbox)
	watch_signals(hitbox)
	hurtbox.receive_hit(hitbox)
	assert_signal_emitted(hitbox, "landed_hit")


func test_attack_direction_rules() -> void:
	var player: Player = autofree(PLAYER_SCENE.instantiate())
	assert_eq(player.choose_attack_direction(true, false, true), Player.AttackDirection.UP)
	assert_eq(player.choose_attack_direction(false, true, false), Player.AttackDirection.DOWN, "down strike in the air")
	assert_eq(player.choose_attack_direction(false, true, true), Player.AttackDirection.FORWARD, "no down strike on the ground")
	assert_eq(player.choose_attack_direction(false, false, false), Player.AttackDirection.FORWARD)


func test_forward_strike_follows_facing() -> void:
	var player: Player = autofree(PLAYER_SCENE.instantiate())
	assert_gt(player.attack_offset(Player.AttackDirection.FORWARD, 1.0, 16.0).x, 0.0)
	assert_lt(player.attack_offset(Player.AttackDirection.FORWARD, -1.0, 16.0).x, 0.0)
	assert_lt(player.attack_offset(Player.AttackDirection.UP, 1.0, 16.0).y, 0.0)
	assert_gt(player.attack_offset(Player.AttackDirection.DOWN, 1.0, 16.0).y, 0.0)


func test_glide_caps_fall_speed() -> void:
	var player: Player = autofree(PLAYER_SCENE.instantiate())
	assert_eq(player.next_vertical_velocity(300.0, 0.016, 1.0), player.glide_fall_speed)
	assert_eq(player.next_vertical_velocity(300.0, 0.016, 0.1), player.glide_fall_cap(0.1))
	assert_gt(player.next_vertical_velocity(300.0, 0.016, 0.0), player.glide_fall_speed_weak)


func test_kite_glide_improves_with_rank() -> void:
	var player: Player = autofree(PLAYER_SCENE.instantiate())
	var skill: SkillData = SkillData.find(&"kite_glide")
	assert_eq(skill.job, &"wind", "gliding belongs to the Wind class")
	assert_true(Jobs.skills_of(&"wind").has(&"kite_glide"))
	assert_false(Jobs.skills_of(&"blade").has(&"kite_glide"))
	var weak: float = player.glide_fall_cap(skill.bonus_at(&"glide", 1) / 100.0)
	var strong: float = player.glide_fall_cap(skill.bonus_at(&"glide", skill.max_rank) / 100.0)
	assert_gt(weak, strong, "higher ranks fall slower")
	assert_eq(strong, player.glide_fall_speed, "full rank reaches the best glide")


func test_hush_turns_at_walls_and_ledges() -> void:
	var hush: Hush = autofree(HUSH_SCENE.instantiate())
	assert_true(hush.should_turn(true, true), "wall ahead")
	assert_true(hush.should_turn(false, false), "no floor ahead")
	assert_false(hush.should_turn(false, true), "open floor")


func test_hush_takes_a_few_strikes() -> void:
	var hush: Hush = HUSH_SCENE.instantiate()
	hush.ember_drop = 0
	hush.xp_reward = 0
	add_child_autofree(hush)
	# A new hero's strong hit is about 25 (tools/balance/balance_probe.gd): four of them, not one.
	for i: int in 3:
		hush.health.take_damage(25)
	assert_false(hush.health.is_dead(), "still alive after three strong hits")
	hush.health.take_damage(25)
	assert_true(hush.health.is_dead(), "defeated by the fourth")


## A creature knocked past the map's edge stops at the edge.
func test_knockback_stops_at_the_room_edge() -> void:
	var room := Rect2(0, 0, 640, 320)
	assert_eq(Enemy.clamp_inside(Vector2(-40, 100), room, 12.0), Vector2(12, 100), "left edge")
	assert_eq(Enemy.clamp_inside(Vector2(700, 100), room, 12.0), Vector2(628, 100), "right edge")
	assert_eq(Enemy.clamp_inside(Vector2(300, 100), room, 12.0), Vector2(300, 100), "inside: untouched")
