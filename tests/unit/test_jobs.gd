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
		assert_between(skills.size(), 5, 6, "%s has five or six 1st-job skills (attacks, movement, a passive, a buff)" % job)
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
	assert_false(state.add_skill_point(&"tailwind"), "Tailwind opens at level %d" % Jobs.MOBILITY_LEVEL)
	_reach_level(Jobs.MOBILITY_LEVEL)
	state.add_skill_point(&"tailwind")
	state.apply_buff(&"tailwind")
	assert_gt(state.speed_multiplier(), 1.0)
	assert_gt(state.jump_multiplier(), 1.0, "Tailwind lifts your jump too")


func test_speed_and_jump_are_capped() -> void:
	assert_eq(state.speed_multiplier(), 1.0, "base speed with no buffs or gear")
	assert_eq(state.jump_multiplier(), 1.0, "base jump with no buffs or gear")
	_reach_level(Jobs.ADVANCE_LEVEL)
	state.choose_job(&"wind")
	state.skill_ranks[&"tailwind"] = 100  # far past max rank, to push past the caps
	state.apply_buff(&"tailwind")
	assert_eq(state.speed_multiplier(), state.MAX_SPEED)
	assert_eq(state.jump_multiplier(), state.MAX_JUMP)


func test_every_class_has_a_way_to_move() -> void:
	var moves: Dictionary = {&"blade": SkillData.Kind.DASH, &"ink": SkillData.Kind.BLINK}
	for job: StringName in moves:
		var found: bool = false
		for skill_id: StringName in Jobs.skills_of(job):
			found = found or SkillData.find(skill_id).kind == moves[job]
		assert_true(found, "%s has a movement skill" % job)
	assert_true(Jobs.skills_of(&"wind").has(&"kite_glide"))


func test_blink_stops_short_of_walls() -> void:
	var step: SkillData = SkillData.find(&"ink_step")
	assert_gt(step.blink_at(10), step.blink_at(1), "Ink Step reaches farther with rank")
	var open_floor: Callable = func(_d: float) -> bool: return false
	var wall_at_30: Callable = func(d: float) -> bool: return d > 30.0
	assert_eq(SkillCaster.blink_reach(64.0, 4.0, open_floor), 64.0)
	assert_eq(SkillCaster.blink_reach(64.0, 4.0, wall_at_30), 28.0)


func test_shoes_give_speed_and_jump() -> void:
	for id: StringName in [&"kelp_boots", &"windstep_boots", &"glidewind_skates"]:
		var shoes: ItemData = ItemData.find(id)
		assert_gt(shoes.speed, 0)
		assert_gt(shoes.jump, 0, "%s gives jump" % id)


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


func test_every_class_has_one_way_to_move() -> void:
	var moves: Dictionary = {&"blade": &"rushing_edge", &"ink": &"ink_step", &"wind": &"kite_glide",
		&"thief": &"air_step"}
	for job: StringName in Jobs.choosable():
		assert_true(moves.has(job), "%s has a movement skill" % job)
		assert_true(Jobs.skills_of(job).has(moves[job]), "%s learns %s" % [job, moves[job]])
	assert_eq(SkillData.find(&"rushing_edge").kind, SkillData.Kind.DASH)
	assert_eq(SkillData.find(&"ink_step").kind, SkillData.Kind.BLINK)
	assert_eq(SkillData.find(&"kite_glide").bonus_stat, &"glide")
	assert_eq(SkillData.find(&"air_step").bonus_stat, &"air_jump")


func test_thief_air_step_and_quickstep() -> void:
	_reach_level(Jobs.ADVANCE_LEVEL)
	assert_true(state.choose_job(&"thief"))
	assert_eq(state.bonus(&"air_jump"), 0.0, "no air jump before learning Air Step")
	assert_false(state.add_skill_point(&"air_step"), "Air Step opens at level %d" % Jobs.MOBILITY_LEVEL)
	_reach_level(Jobs.MOBILITY_LEVEL)
	assert_true(state.add_skill_point(&"air_step"))
	assert_gt(state.bonus(&"air_jump"), 0.0)
	assert_lte(state.bonus(&"air_jump"), 100.0)
	assert_eq(SkillData.find(&"quickstep").kind, SkillData.Kind.BUFF)
	assert_gt(SkillData.find(&"quickstep").bonus_at(&"speed", 1), 0.0, "Quickstep is a speed buff")


func test_air_jump_only_in_the_air_with_a_jump_left() -> void:
	assert_true(Player.can_air_jump(false, 0.0, 1, 0.6))
	assert_false(Player.can_air_jump(true, 0.0, 1, 0.6), "on the ground it's a normal jump")
	assert_false(Player.can_air_jump(false, 0.05, 1, 0.6), "coyote time still gives a normal jump")
	assert_false(Player.can_air_jump(false, 0.0, 0, 0.6), "air jump used up")
	assert_false(Player.can_air_jump(false, 0.0, 1, 0.0), "Air Step not learned")


func test_class_names() -> void:
	assert_eq(Jobs.name_of(&"blade"), "Warrior")
	assert_eq(Jobs.name_of(&"wind"), "Archer")
	assert_eq(Jobs.name_of(&"thief"), "Thief")
	assert_eq(Jobs.name_of(&"ink"), "Mage")


func test_dash_key_uses_the_warrior_and_mage_moves() -> void:
	assert_eq(Jobs.dash_skill(&"blade"), &"rushing_edge")
	assert_eq(Jobs.dash_skill(&"ink"), &"ink_step")
	assert_eq(Jobs.dash_skill(&"wind"), &"", "Archers glide with Jump")
	assert_eq(Jobs.dash_skill(&"thief"), &"", "Thieves jump again with Jump")
