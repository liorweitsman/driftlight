extends GutTest
## The life touches on hits and motion: hit-pause, camera kick, sparks, dust, the hero's lean.


func after_each() -> void:
	Engine.time_scale = 1.0


func test_hit_pause_slows_the_game_then_lets_go() -> void:
	Juice.hit_pause(get_tree(), 0.05)
	assert_almost_eq(Engine.time_scale, Juice.PAUSE_SCALE, 0.001)
	var start: int = Time.get_ticks_msec()
	while Engine.time_scale < 1.0 and Time.get_ticks_msec() - start < 1000:
		await get_tree().process_frame
	assert_eq(Engine.time_scale, 1.0, "the game runs again")


func test_hit_pause_can_be_turned_off() -> void:
	Juice.pauses_enabled = false
	Juice.hit_pause(get_tree(), 0.05)
	assert_eq(Engine.time_scale, 1.0)
	Juice.pauses_enabled = true


func test_camera_kick_settles_back() -> void:
	var camera := Camera2D.new()
	camera.process_callback = Camera2D.CAMERA2D_PROCESS_PHYSICS  # as the hero's camera (physics interpolation)
	add_child_autofree(camera)
	Juice.kick(camera, 3.0, 0.1)
	await wait_seconds(0.3)
	assert_eq(camera.offset, Vector2.ZERO)


func test_sparks_and_dust_free_themselves() -> void:
	var holder := Node2D.new()
	add_child_autofree(holder)
	ImpactBurst.spawn(holder, Vector2.ZERO, Color.WHITE, 1.6, 0.1)
	DustPuff.spawn(holder, Vector2.ZERO, 1.0)
	assert_eq(holder.get_child_count(), 2)
	await wait_seconds(0.8)
	assert_eq(holder.get_child_count(), 0)


func test_the_hero_leans_into_speed() -> void:
	assert_eq(Player.lean_angle(0.0, 100.0, 0.07), 0.0)
	assert_almost_eq(Player.lean_angle(100.0, 100.0, 0.07), 0.07, 0.0001)
	assert_almost_eq(Player.lean_angle(-100.0, 100.0, 0.07), -0.07, 0.0001)
	assert_almost_eq(Player.lean_angle(900.0, 100.0, 0.07), 0.07 * 1.4, 0.0001, "capped on a dash")
