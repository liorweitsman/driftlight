extends GutTest
## Movement skills (Rush, Ink Step, Kite Glide, Air Step, Quickstep, Tailwind, Dusk Step) open at
## Jobs.MOBILITY_LEVEL as a milestone, then grow every few levels (Lior, 2026-12-17).

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const SAVE_PATH: String = "user://test_mobility_save.json"
## Each class's movement skills (the 2nd-job Dusk Runner adds Dusk Step).
const MOVEMENT: Dictionary[StringName, Array] = {
	&"blade": [&"rushing_edge"], &"ink": [&"ink_step"], &"wind": [&"tailwind", &"kite_glide"],
	&"thief": [&"quickstep", &"air_step"],
}

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)


func after_each() -> void:
	state.delete_save(SAVE_PATH)


func _reach_level(target: int) -> void:
	while state.level < target:
		state.add_xp(state.xp_to_next(state.level) - state.xp)


func test_every_class_has_movement_skills_that_open_at_the_milestone() -> void:
	for job: StringName in MOVEMENT:
		var found: Array[StringName] = Jobs.mobility_skills(job)
		for skill_id: StringName in MOVEMENT[job]:
			assert_has(found, skill_id, "%s is a movement skill of %s" % [skill_id, job])
			assert_eq(SkillData.find(skill_id).unlock_level, Jobs.MOBILITY_LEVEL, "%s opens at the milestone" % skill_id)
	assert_eq(SkillData.find(&"dusk_step").unlock_level, Jobs.MOBILITY_LEVEL)
	assert_eq(SkillData.find(&"gale_cleave").unlock_level, 0, "attack skills stay open from the class choice")
	assert_eq(Jobs.MOBILITY_LEVEL, 30)


func test_movement_skills_are_locked_until_level_30() -> void:
	for job: StringName in MOVEMENT:
		state.reset()
		_reach_level(Jobs.ADVANCE_LEVEL)
		assert_true(state.choose_job(job))
		_reach_level(Jobs.MOBILITY_LEVEL - 1)
		for skill_id: StringName in MOVEMENT[job]:
			assert_false(state.add_skill_point(skill_id), "%s is locked at level 29" % skill_id)
			assert_eq(state.skill_rank(skill_id), 0)
		assert_eq(state.bonus(&"glide"), 0.0)
		assert_eq(state.bonus(&"air_jump"), 0.0)
		_reach_level(Jobs.MOBILITY_LEVEL)
		for skill_id: StringName in MOVEMENT[job]:
			assert_true(state.add_skill_point(skill_id), "%s opens at level 30" % skill_id)


func test_the_milestone_is_announced() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"thief")
	_reach_level(Jobs.MOBILITY_LEVEL - 1)
	watch_signals(state)
	_reach_level(Jobs.MOBILITY_LEVEL)
	assert_signal_emitted(state, "skills_grew")
	var params: Array = get_signal_parameters(state, "skills_grew")
	assert_eq(params[0], Jobs.MOBILITY_LEVEL)
	assert_has(params[1], &"air_step", "Air Step opens")
	assert_has(params[1], &"quickstep", "Quickstep opens")
	state.add_skill_point(&"air_step")
	_reach_level(Jobs.MOBILITY_LEVEL + SkillData.GROWTH_LEVELS)
	params = get_signal_parameters(state, "skills_grew")
	assert_eq(params[0], Jobs.MOBILITY_LEVEL + SkillData.GROWTH_LEVELS)
	assert_has(params[2], &"air_step", "a learned movement skill grows")
	assert_does_not_have(params[2], &"quickstep", "an unlearned one doesn't announce growth")


func test_growth_stages() -> void:
	var skill: SkillData = SkillData.find(&"ink_step")
	assert_eq(skill.growth_stage(29), 0)
	assert_eq(skill.growth_stage(30), 1)
	assert_eq(skill.growth_stage(34), 1)
	assert_eq(skill.growth_stage(35), 2)
	assert_eq(skill.growth_stage(65), SkillData.MAX_STAGE)
	assert_eq(skill.growth_stage(200), SkillData.MAX_STAGE, "growth stops at the last stage")
	assert_eq(SkillData.find(&"gale_cleave").growth_stage(60), 0, "attack skills don't grow with level")
	assert_eq(skill.next_growth_level(12), 30)
	assert_eq(skill.next_growth_level(30), 35)
	assert_eq(skill.next_growth_level(65), 0)
	assert_ne(skill.growth_text(30, 35), "", "the next stage is described")


func test_each_movement_skill_gets_stronger_with_level() -> void:
	var blink: SkillData = SkillData.find(&"ink_step")
	assert_gt(blink.blink_at(1, 50), blink.blink_at(1, 30), "Ink Step goes further")
	assert_lt(blink.cooldown_at(50), blink.cooldown_at(30), "Ink Step is ready sooner")
	var dusk: SkillData = SkillData.find(&"dusk_step")
	assert_gt(dusk.blink_at(1, 50), dusk.blink_at(1, 30), "Dusk Step goes further")
	var rush: SkillData = SkillData.find(&"rushing_edge")
	assert_gt(rush.dash_time_at(50), rush.dash_time_at(30), "Rushing Edge rushes further")
	assert_lt(rush.cooldown_at(50), rush.cooldown_at(30))
	var glide: SkillData = SkillData.find(&"kite_glide")
	assert_gt(glide.bonus_at(&"glide", 10, 60), glide.bonus_at(&"glide", 10, 30), "Kite Glide grows past full rank")
	var air: SkillData = SkillData.find(&"air_step")
	assert_gt(air.bonus_at(&"air_jump", 1, 40), air.bonus_at(&"air_jump", 1, 30))
	for buff_id: StringName in [&"quickstep", &"tailwind"]:
		var buff: SkillData = SkillData.find(buff_id)
		assert_gt(buff.bonus_at(&"speed", 1, 50), buff.bonus_at(&"speed", 1, 30), "%s is faster" % buff_id)
		assert_gt(buff.duration_at(50), buff.duration_at(30), "%s lasts longer" % buff_id)


func test_air_step_gets_a_second_air_jump_at_50() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"thief")
	_reach_level(Jobs.MOBILITY_LEVEL)
	assert_true(state.add_skill_point(&"air_step"))
	assert_eq(state.extra_air_jumps(), 0)
	_reach_level(49)
	assert_eq(state.extra_air_jumps(), 0)
	_reach_level(50)
	assert_eq(state.extra_air_jumps(), 1, "one more jump in the air at level 50")


func test_the_level_sets_the_bonus_in_play() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"wind")
	_reach_level(Jobs.MOBILITY_LEVEL)
	state.add_skill_point(&"kite_glide")
	var at_30: float = state.bonus(&"glide")
	_reach_level(Jobs.MOBILITY_LEVEL + 2 * SkillData.GROWTH_LEVELS)
	assert_gt(state.bonus(&"glide"), at_30, "the glide grew with the level")


func test_old_saves_below_30_give_the_points_back() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"thief")
	_reach_level(25)
	var data: Dictionary = state.to_dict()
	# An old save from before the lock: points already spent on Air Step and Quickstep, Quickstep on a key.
	data["skill_ranks"] = {"air_step": 3, "quickstep": 2, "twin_fang": 4}
	data["skill_points"] = 1
	var slots: Array = data["quick_slots"]
	slots[0] = "quickstep"
	slots[1] = "twin_fang"
	data["quick_slots"] = slots
	state.from_dict(data)
	assert_eq(state.skill_rank(&"air_step"), 0, "Air Step is locked again")
	assert_eq(state.skill_rank(&"quickstep"), 0)
	assert_eq(state.skill_rank(&"twin_fang"), 4, "attack skills keep their ranks")
	assert_eq(state.skill_points, 1 + 3 + 2, "the points come back to spend")
	assert_eq(state.quick_slots[0], &"", "the locked skill leaves its key")
	assert_eq(state.quick_slots[1], &"twin_fang")
	assert_eq(state.bonus(&"air_jump"), 0.0)


func test_old_saves_at_30_and_above_keep_them() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"ink")
	_reach_level(34)
	var data: Dictionary = state.to_dict()
	data["skill_ranks"] = {"ink_step": 5}
	var points: int = int(data["skill_points"])
	state.from_dict(data)
	assert_eq(state.skill_rank(&"ink_step"), 5, "a level 34 Mage keeps Ink Step")
	assert_eq(state.skill_points, points)
	assert_eq(state.save_game(SAVE_PATH), OK)
	assert_true(state.load_game(SAVE_PATH))
	assert_eq(state.skill_rank(&"ink_step"), 5, "and still after saving and loading")


func test_skills_window_shows_the_lock_and_the_next_stage() -> void:
	var skill: SkillData = SkillData.find(&"ink_step")
	assert_string_contains(SkillsWindow.growth_line(skill, 20), "level 30")
	var line: String = SkillsWindow.growth_line(skill, 32)
	assert_string_contains(line, "stage 1 of %d" % SkillData.MAX_STAGE)
	assert_string_contains(line, "At level 35")
	assert_string_contains(SkillsWindow.growth_line(skill, 70), "fully grown")
	assert_eq(SkillsWindow.growth_line(SkillData.find(&"ink_bolt"), 40), "", "other skills have no growth line")
