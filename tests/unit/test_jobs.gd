extends GutTest
## Classes (jobs), skill points, passives, buffs and saving them.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_jobs_save.json"

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)


func after_each() -> void:
	state.delete_save(TEST_SAVE_PATH)


func _reach_level(target: int) -> void:
	while state.level < target:
		state.add_xp(state.xp_to_next(state.level) - state.xp)


func test_every_class_skill_exists_with_icon() -> void:
	for job: StringName in Jobs.choosable():
		var skills: Array[StringName] = Jobs.skills_of(job)
		assert_between(skills.size(), 3, 4, "%s has three or four skills" % job)
		for skill_id: StringName in skills:
			var skill: SkillData = SkillData.find(skill_id)
			assert_not_null(skill, "skill %s exists" % skill_id)
			if skill != null:
				assert_eq(skill.job, job)
				assert_not_null(skill.icon, "%s has an icon" % skill_id)


func test_cannot_choose_class_before_level_ten() -> void:
	assert_false(state.can_choose_job())
	assert_false(state.choose_job(&"blade"))
	assert_eq(state.job, Jobs.WANDERER)


func test_choosing_class_gives_skill_points() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	assert_eq(state.skill_points, 0, "wanderers get no skill points")
	assert_true(state.choose_job(&"ink"))
	assert_eq(state.job, &"ink")
	assert_eq(state.skill_points, state.skill_points_per_level)
	assert_false(state.choose_job(&"blade"), "only one class choice")
	state.add_xp(state.xp_to_next(state.level))
	assert_eq(state.skill_points, state.skill_points_per_level * 2)


func test_main_stat_follows_class() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"ink")
	var before: int = state.damage_range().y
	state.ability_points = 1
	state.add_stat_point(&"focus")
	assert_gt(state.damage_range().y, before, "Focus powers Ink hits")


func test_skill_points_only_for_own_class_and_max_rank() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"blade")
	assert_false(state.add_skill_point(&"ink_bolt"), "not a Blade skill")
	assert_true(state.add_skill_point(&"gale_cleave"))
	assert_eq(state.skill_rank(&"gale_cleave"), 1)
	state.skill_points = 100
	var skill: SkillData = SkillData.find(&"gale_cleave")
	while state.add_skill_point(&"gale_cleave"):
		pass
	assert_eq(state.skill_rank(&"gale_cleave"), skill.max_rank)


func test_passive_raises_max_mana() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"ink")
	var before: int = state.max_mana()
	state.add_skill_point(&"deep_well")
	assert_gt(state.max_mana(), before)


func test_buff_adds_bonus_then_wears_off() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"blade")
	state.add_skill_point(&"iron_resolve")
	assert_eq(state.defense(), 0.0, "learned but not active")
	state.apply_buff(&"iron_resolve")
	assert_gt(state.defense(), 0.0)
	state._process(SkillData.find(&"iron_resolve").buff_duration + 1.0)
	assert_eq(state.defense(), 0.0, "buff ended")


func test_tailwind_speed() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"wind")
	state.add_skill_point(&"tailwind")
	state.apply_buff(&"tailwind")
	assert_gt(state.speed_multiplier(), 1.0)


func test_class_and_skills_survive_save() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"wind")
	state.add_skill_point(&"kite_arrow")
	state.add_skill_point(&"kite_arrow")
	assert_eq(state.save_game(TEST_SAVE_PATH), OK)
	state.reset()
	assert_eq(state.job, Jobs.WANDERER)
	assert_true(state.load_game(TEST_SAVE_PATH))
	assert_eq(state.job, &"wind")
	assert_eq(state.skill_rank(&"kite_arrow"), 2)
	assert_eq(state.skill_points, state.skill_points_per_level - 2)


func test_every_class_has_an_outfit() -> void:
	for job: StringName in [Jobs.WANDERER] + Jobs.choosable():
		assert_true(ResourceLoader.exists(Player.outfit_path(job)), "%s outfit exists" % job)
