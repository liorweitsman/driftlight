extends GutTest
## 2nd-job paths: two per class with the names from docs/design.md, their skills, Corran's trial, the
## choice, the save and the skills window's 2nd tab.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const SAVE_PATH: String = "user://test_paths.json"
const DESIGN_NAMES: Dictionary = {
	&"blade": ["Bulwark", "Stormcleaver"], &"wind": ["Kiteweaver", "Farsight"],
	&"thief": ["Dusk Runner", "Fanblade"], &"ink": ["Inkwright", "Glyphcaster"],
}

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)


func after_each() -> void:
	state.delete_save(SAVE_PATH)


## A classed hero at the path level who has finished the trial.
func _ready_for_path(job: StringName) -> void:
	state.job = job
	state.level = Jobs.PATH_LEVEL
	state.quests[Jobs.PATH_TRIAL] = {"state": GameState.QUEST_DONE, "kills": 30}


func test_each_class_has_the_two_paths_from_the_design() -> void:
	var design: String = FileAccess.get_file_as_string("res://docs/design.md")
	for job: StringName in Jobs.choosable():
		var names: Array = Jobs.paths_of(job).map(func(p: StringName) -> String: return Jobs.path_name(p))
		assert_eq(names, DESIGN_NAMES[job], "%s's paths" % job)
		for path_name: String in names:
			assert_true(design.contains("**%s**" % path_name), "%s is in docs/design.md" % path_name)
	assert_true(Jobs.paths_of(Jobs.WANDERER).is_empty())


func test_every_path_skill_exists_with_its_icon_and_class() -> void:
	var seen: Dictionary = {}
	for path: StringName in Jobs.PATHS:
		var skills: Array[StringName] = Jobs.skills_of_path(path)
		assert_eq(skills.size(), 3, "%s adds three skills" % path)
		for skill_id: StringName in skills:
			var skill: SkillData = SkillData.find(skill_id)
			assert_not_null(skill, "%s has a skill file" % skill_id)
			if skill == null:
				continue
			assert_eq(skill.job, Jobs.PATHS[path]["job"], "%s belongs to its class" % skill_id)
			assert_not_null(skill.icon, "%s has an icon" % skill_id)
			assert_false(seen.has(skill_id), "%s is in one path only" % skill_id)
			assert_false(skill_id in Jobs.skills_of(skill.job), "%s is not a 1st-job skill" % skill_id)
			seen[skill_id] = true


func test_path_choice_needs_the_level_and_the_trial() -> void:
	state.job = &"blade"
	state.level = Jobs.PATH_LEVEL
	assert_false(state.can_choose_path(), "the trial comes first")
	state.quests[Jobs.PATH_TRIAL] = {"state": GameState.QUEST_DONE, "kills": 30}
	state.level = Jobs.PATH_LEVEL - 1
	assert_false(state.can_choose_path(), "too low")
	state.level = Jobs.PATH_LEVEL
	assert_true(state.can_choose_path())
	assert_false(state.choose_path(&"farsight"), "another class's path")
	assert_true(state.choose_path(&"stormcleaver"))
	assert_eq(state.job_path, &"stormcleaver")
	assert_false(state.can_choose_path(), "a path is for good")
	assert_false(state.choose_path(&"bulwark"))


func test_wanderers_cannot_take_the_trial() -> void:
	var trial: QuestData = QuestData.find(Jobs.PATH_TRIAL)
	assert_not_null(trial)
	assert_eq(trial.giver, "Corran")
	assert_true(trial.needs_class)
	state.level = Jobs.PATH_LEVEL
	assert_false(state.can_take_quest(trial), "a Wanderer can't")
	state.job = &"ink"
	assert_false(state.can_take_quest(trial), "the road to it comes first")
	state.quests[trial.requires] = {"state": GameState.QUEST_DONE, "kills": 0}
	assert_true(state.can_take_quest(trial))
	state.level = Jobs.PATH_LEVEL - 1
	assert_false(state.can_take_quest(trial), "too low")


func test_path_skills_take_points_only_after_choosing() -> void:
	_ready_for_path(&"thief")
	state.skill_points = 5
	assert_false(state.add_skill_point(&"dusk_step"), "not before the path")
	assert_true(state.add_skill_point(&"twin_fang"), "1st-job skills still learn")
	state.choose_path(&"dusk_runner")
	assert_true(state.add_skill_point(&"dusk_step"))
	assert_false(state.add_skill_point(&"returning_fan"), "not the other path's")
	assert_eq(state.skill_rank(&"twin_fang"), 1, "1st-job points are kept")


func test_path_is_saved_and_checked_on_load() -> void:
	_ready_for_path(&"wind")
	state.choose_path(&"kiteweaver")
	assert_eq(state.save_game(SAVE_PATH), OK)
	var other: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(other)
	assert_true(other.load_game(SAVE_PATH))
	assert_eq(other.job_path, &"kiteweaver")
	assert_eq(other.slot_summary(1, SAVE_PATH)["path"], &"kiteweaver")
	var data: Dictionary = other.to_dict()
	data["path"] = "glyphcaster"  # not an Archer's path
	other.from_dict(data)
	assert_eq(other.job_path, &"", "a path from another class is dropped")
	data.erase("path")
	other.from_dict(data)
	assert_eq(other.job_path, &"", "old saves have no path")


func test_skills_window_tabs() -> void:
	var locked: Array[Array] = Jobs.skill_tabs(&"ink")
	assert_eq(locked.size(), 3, "1st job, locked 2nd job, Mobility")
	assert_true((locked[1][1] as Array).is_empty(), "the 2nd tab is locked before a path")
	assert_true(str(locked[1][2]).contains("Inkwright") and str(locked[1][2]).contains("Glyphcaster"))
	var open: Array[Array] = Jobs.skill_tabs(&"ink", &"glyphcaster")
	assert_eq(open[1][0], "2nd job: Glyphcaster")
	for skill_id: StringName in open[1][1]:
		assert_true(skill_id in Jobs.skills_of_path(&"glyphcaster"))
	assert_eq(Jobs.skill_tabs(&"ink", &"bulwark")[1][1], [] as Array[StringName], "a wrong path is ignored")


func test_titles_and_dash() -> void:
	assert_eq(Jobs.title_of(&"thief"), "Thief")
	assert_eq(Jobs.title_of(&"thief", &"dusk_runner"), "Dusk Runner")
	assert_eq(Jobs.dash_skills(&"thief", &"dusk_runner"), [&"dusk_step"] as Array[StringName])
	assert_eq(Jobs.dash_skills(&"ink", &"glyphcaster"), [&"ink_step"] as Array[StringName])
	assert_eq(Jobs.dash_skills(&"blade"), [&"rushing_edge"] as Array[StringName])


func test_the_road_to_the_trial() -> void:
	var trial: QuestData = QuestData.find(Jobs.PATH_TRIAL)
	var second: QuestData = QuestData.find(trial.requires)
	assert_not_null(second)
	assert_eq(second.giver, "Rowan")
	var first: QuestData = QuestData.find(second.requires)
	assert_not_null(first)
	assert_eq(first.giver, "Corran")
	assert_true(first.needs_class and second.needs_class)
	assert_lt(first.min_level, second.min_level)
	assert_lt(second.min_level, trial.min_level)


func test_goal_tracker_follows_the_road() -> void:
	GameState.reset()
	GameState.progress_enabled = false
	assert_string_contains(GoalTracker.main_goal(), "choose a class")
	GameState.job = &"blade"
	assert_string_contains(GoalTracker.main_goal(), "Warrior skills open", "a new classed hero aims at Lv 10 first")
	GameState.level = 20
	assert_string_contains(GoalTracker.main_goal(), "Lv 25")
	GameState.level = 27
	GameState.quests[&"path_1_bristles"] = {"state": GameState.QUEST_DONE, "kills": 0}
	assert_string_contains(GoalTracker.main_goal(), "Rowan")
	GameState.quests[&"path_2_spores"] = {"state": GameState.QUEST_DONE, "kills": 0}
	assert_string_contains(GoalTracker.main_goal(), "Lv 30")
	GameState.level = 30
	GameState.quests[Jobs.PATH_TRIAL] = {"state": GameState.QUEST_DONE, "kills": 30}
	assert_string_contains(GoalTracker.main_goal(), "path")
	GameState.progress_enabled = true
	GameState.reset()


func test_mobility_skills_have_their_own_tab() -> void:
	for job: StringName in Jobs.choosable():
		var tabs: Array[Array] = Jobs.skill_tabs(job)
		var moves: Array[StringName] = Jobs.mobility_skills(job)
		assert_false(moves.is_empty(), "%s has a movement skill" % job)
		assert_eq(tabs[-1][0], "Mobility (Lv %d)" % Jobs.MOBILITY_LEVEL)
		assert_eq(tabs[-1][1], moves as Array)
		for skill_id: StringName in moves:
			assert_false(skill_id in (tabs[0][1] as Array), "%s is not in the 1st-job tab" % skill_id)
		var all: Array[StringName] = []
		for tab: Array in tabs:
			for skill_id: StringName in tab[1]:
				all.append(skill_id)
		assert_eq(all.size(), Jobs.learnable(job).size(), "every learnable skill shows once")
	var path_tabs: Array[Array] = Jobs.skill_tabs(&"thief", &"dusk_runner")
	assert_eq(path_tabs.size(), 3)
	for skill_id: StringName in Jobs.mobility_skills(&"thief", &"dusk_runner"):
		assert_false(skill_id in (path_tabs[1][1] as Array))


func test_skill_points_counter_before_level_ten() -> void:
	assert_eq(SkillsWindow.points_text(0, 5), "No skill points yet:\n1 per level from Lv %d" % Jobs.ADVANCE_LEVEL)
	assert_eq(SkillsWindow.points_text(12, 34), "Skill points: 12")
