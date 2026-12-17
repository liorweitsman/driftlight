extends GutTest
## The character (stats) and skills windows: spending points, previews, auto-assign, skill details
## and putting skills on quick slots without dragging.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)


func test_a_point_preview_changes_nothing() -> void:
	state.job = Jobs.THIEF
	var before: Dictionary = state.stats.duplicate()
	var preview: Dictionary = state.preview_stat_point(&"finesse")
	assert_eq(state.stats, before, "the stat is put back")
	assert_gt((preview["after"]["damage"] as Vector2i).y, (preview["before"]["damage"] as Vector2i).y,
		"Finesse is a Thief's damage stat")
	assert_gt(float(preview["after"]["crit"]), float(preview["before"]["crit"]))


func test_the_preview_line_says_what_a_point_gives() -> void:
	var before: Dictionary = {"damage": Vector2i(10, 20), "crit": 0.05, "max_hp": 50, "max_mp": 20}
	var after: Dictionary = {"damage": Vector2i(11, 22), "crit": 0.06, "max_hp": 55, "max_mp": 20}
	assert_eq(StatsWindow.point_effect_text(before, after), "Next point: Damage +1 to +2, Critical +1%, HP +5")
	assert_eq(StatsWindow.point_effect_text(before, before, "Thieves"), "Next point: does nothing for Thieves")


func test_class_names_in_the_plural() -> void:
	assert_eq(Jobs.plural_of(&"thief"), "Thieves")
	assert_eq(Jobs.plural_of(&"blade"), "Warriors")


func test_auto_assign_spends_everything_on_the_main_stat() -> void:
	state.job = &"ink"
	state.ability_points = 7
	var focus: int = state.base_stat(&"focus")
	assert_eq(state.auto_assign(), 7)
	assert_eq(state.ability_points, 0)
	assert_eq(state.base_stat(&"focus"), focus + 7, "a Mage's points go to Focus")


func test_every_class_has_a_skill_tab_and_wanderers_none() -> void:
	assert_true(Jobs.skill_tabs(Jobs.WANDERER).is_empty())
	for job: StringName in Jobs.choosable():
		var tabs: Array[Array] = Jobs.skill_tabs(job)
		assert_false(tabs.is_empty(), "%s has skills" % job)
		for skill_id: StringName in tabs[0][1]:
			assert_true(skill_id in Jobs.skills_of(job))


func test_skill_tooltips_show_now_and_next() -> void:
	var skill: SkillData = SkillData.find(Jobs.skills_of(&"blade")[0])
	var unlearned: String = SkillsWindow.skill_tooltip(skill, 0)
	assert_string_contains(unlearned, "Not learned yet.")
	assert_string_contains(unlearned, "Next (rank 1)")
	var learned: String = SkillsWindow.skill_tooltip(skill, 2)
	assert_string_contains(learned, "Now (rank 2): " + skill.describe(2))
	assert_string_contains(learned, "Next (rank 3): " + skill.describe(3))
	assert_false(SkillsWindow.skill_tooltip(skill, skill.max_rank).contains("Next"), "nothing after the last rank")


func test_the_windows_open_for_every_class() -> void:
	var backup: Dictionary = GameState.to_dict()
	for job: StringName in [Jobs.WANDERER] + Jobs.choosable():
		GameState.job = job
		var stats: StatsWindow = load("res://scenes/ui/stats_window.tscn").instantiate()
		var skills: SkillsWindow = load("res://scenes/ui/skills_window.tscn").instantiate()
		add_child_autofree(stats)
		add_child_autofree(skills)
		stats.open()
		skills.open()
		assert_true(stats.visible and skills.visible, "%s windows open" % job)
		if job != Jobs.WANDERER:
			assert_eq(skills.selected, Jobs.skills_of(job)[0], "the first skill is shown in detail")
	GameState.from_dict(backup)


func test_a_learned_skill_goes_on_a_quick_slot_with_a_tap() -> void:
	var backup: Dictionary = GameState.to_dict()
	GameState.job = &"blade"
	var skill_id: StringName = Jobs.skills_of(&"blade")[0]
	GameState.skill_ranks[skill_id] = 1
	var skills: SkillsWindow = load("res://scenes/ui/skills_window.tscn").instantiate()
	add_child_autofree(skills)
	skills.open()
	skills.select(skill_id)
	skills.put_on_slot(3)
	assert_eq(GameState.quick_slots[3], skill_id)
	skills.put_on_slot(3)
	assert_eq(GameState.quick_slots[3], &"", "tapping the same slot again takes it off")
	GameState.from_dict(backup)
