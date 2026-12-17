extends GutTest
## The level-up celebration (LevelUpBurst) and the hero's new animations.


func test_the_burst_plays_on_the_hero_and_cleans_up() -> void:
	var hero := Node2D.new()
	var visual := Node2D.new()
	visual.name = "Visual"
	hero.add_child(visual)
	add_child_autofree(hero)
	var burst: LevelUpBurst = LevelUpBurst.spawn(hero, 12)
	burst.life = 0.3
	assert_eq(burst.get_parent(), hero, "it follows the hero")
	assert_eq(burst.level, 12)
	await wait_process_frames(2)
	assert_gt(visual.modulate.r, 1.0, "the hero shines")
	await wait_seconds(0.5)
	assert_false(is_instance_valid(burst), "gone once it has played")


func test_the_hero_has_every_movement_animation() -> void:
	for job: StringName in Jobs.INFO:
		var frames: SpriteFrames = load(Looks.body_path(job))
		for animation: StringName in [&"idle", &"walk", &"run", &"jump", &"apex", &"fall", &"land", &"climb"]:
			assert_true(frames.has_animation(animation), "%s has %s" % [job, animation])
		assert_eq(frames.get_frame_count(&"run"), 8, "a full run cycle")
		assert_false(frames.get_animation_loop(&"land"), "landing plays once")
