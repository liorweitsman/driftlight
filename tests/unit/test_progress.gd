extends GutTest
## Achievements, Renown, daily challenges, streaks and the collection log.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const SAVE_PATH: String = "user://test_progress.json"

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	state.day_override = "2026-12-16"


func after_each() -> void:
	state.delete_save(SAVE_PATH)


## Today's challenges set by hand: one hunt for `kills` creatures and two pick-ups of `items`.
func _set_day(kills: int, items: int) -> void:
	state.refresh_daily()
	var p: Progress = state.progress
	p.daily_ids.assign([&"hunt", &"gather", &"travel"])
	p.daily_targets.assign([kills, items, 1])
	p.daily_starts.assign([p.count(&"kills"), p.count(&"pickups"), p.count(&"room_entries")])


func test_every_achievement_is_well_formed() -> void:
	var ids: Dictionary = {}
	for entry: Array in Achievements.LIST:
		assert_eq(entry.size(), 8, "%s has 8 fields" % entry[0])
		assert_false(ids.has(entry[0]), "%s is listed once" % entry[0])
		ids[entry[0]] = true
		assert_gt(Achievements.target(entry), 0)
		if Achievements.reward_item(entry) != &"":
			assert_not_null(ItemData.find(Achievements.reward_item(entry)), "%s's reward exists" % entry[0])
		assert_true(Achievements.reward_text(entry) != "")


func test_first_hunt_unlocks_with_its_reward() -> void:
	var before: int = state.inventory.count_of(&"kelp_tonic")
	for i: int in 9:
		state.record_kill(&"hush")
	assert_false(state.is_unlocked(&"kills_10"))
	watch_signals(state)
	state.record_kill(&"hush")
	assert_true(state.is_unlocked(&"kills_10"))
	assert_signal_emitted_with_parameters(state, "achievement_unlocked", [&"kills_10"])
	assert_eq(state.embers, 50, "reward embers")
	assert_eq(state.inventory.count_of(&"kelp_tonic"), before + 5, "reward tonics")
	assert_eq(state.progress.kills_by_kind[&"hush"], 10)


func test_level_and_class_achievements() -> void:
	for i: int in 12:
		state.add_xp(999999)
	assert_true(state.is_unlocked(&"lv_10"))
	assert_false(state.is_unlocked(&"job_1"))
	state.job = &"wind"
	state.check_progress()
	assert_true(state.is_unlocked(&"job_1"))


func test_renown_adds_damage() -> void:
	assert_eq(state.renown_rank(), 0)
	var base: float = state.bonus(&"damage")
	for id: StringName in [&"lv_10", &"kills_10", &"quests_1"]:
		state.progress.unlocked[id] = "2026-12-16"
	assert_eq(state.renown_rank(), 1)
	assert_almost_eq(state.bonus(&"damage"), base + state.renown_damage_percent, 0.001)


func test_creature_kinds_leave_out_bosses() -> void:
	state.record_kill(&"hush")
	state.record_kill(&"gustling")
	state.record_kill(&"prism_warden")
	state.record_boss(&"prism_warden")
	assert_eq(state.progress_value(&"kinds"), 2)


func test_dailies_are_the_same_all_day_and_fit_the_class() -> void:
	assert_eq(Dailies.pick("2026-12-16", &"blade"), Dailies.pick("2026-12-16", &"blade"))
	for day: int in range(1, 29):
		var date: String = "2027-02-%02d" % day
		var wanderer: Array[StringName] = Dailies.pick(date, Jobs.WANDERER)
		assert_eq(wanderer.size(), Dailies.PER_DAY)
		assert_false(&"skills" in wanderer or &"stars" in wanderer, "no class challenges for a Wanderer")
		assert_false(&"stars" in Dailies.pick(date, &"ink"), "stars are for Thieves")
	assert_eq(Dailies.day_before("2027-03-01"), "2027-02-28")


func test_a_challenge_finishes_and_pays_once() -> void:
	state.progress_enabled = true
	_set_day(3, 2)
	var embers: int = state.embers
	state.record_kill(&"hush")
	state.record_kill(&"hush")
	assert_eq(state.daily_lines()[0][1], 2, "2 of 3")
	assert_false(state.daily_lines()[0][3])
	state.record_kill(&"hush")
	assert_true(state.daily_lines()[0][3], "done")
	assert_gt(state.embers, embers, "paid")
	var paid: int = state.embers
	state.record_kill(&"hush")
	assert_eq(state.daily_lines()[0][1], 3, "stays at the goal")
	assert_eq(state.progress.count(&"dailies"), 1)
	assert_true(state.embers - paid < 50, "no second payment (only achievement rewards may add)")


func test_all_three_give_a_chest_and_a_streak() -> void:
	_set_day(1, 1)
	state.record_kill(&"hush")
	state.record_pickup(ItemData.find(&"hush_dust"), 1)
	assert_false(state.progress.daily_chest)
	state.record(&"room_entries")
	assert_true(state.progress.daily_chest)
	assert_eq(state.progress.streak, 1)
	state.day_override = "2026-12-17"
	_set_day(1, 1)
	assert_eq(state.progress.daily_done.size(), 0, "a new day starts fresh")
	state.record_kill(&"hush")
	state.record_pickup(ItemData.find(&"hush_dust"), 1)
	state.record(&"room_entries")
	assert_eq(state.progress.streak, 2, "two days in a row")
	state.day_override = "2026-12-20"
	_set_day(1, 1)
	state.record_kill(&"hush")
	state.record_pickup(ItemData.find(&"hush_dust"), 1)
	state.record(&"room_entries")
	assert_eq(state.progress.streak, 1, "a missed day starts the streak again")
	assert_eq(state.progress.count(&"best_streak"), 2)


func test_loading_a_save_gives_no_rewards() -> void:
	# Five bosses down (they don't count as creature kinds), then save and load: nothing new unlocks.
	for boss: StringName in [&"anchor_warden", &"galebrow", &"prism_warden", &"hollowhart", &"coralback"]:
		state.record_kill(boss)
		state.record_boss(boss)
	state.mark_visited("res://scenes/levels/windward_isles/windlight.tscn")
	var embers: int = state.embers
	var unlocked: int = state.progress.unlocked.size()
	var data: Dictionary = JSON.parse_string(JSON.stringify(state.to_dict()))
	state.from_dict(data)
	assert_eq(state.embers, embers, "loading a save must not pay out rewards again")
	assert_eq(state.progress.unlocked.size(), unlocked)
	assert_false(state.is_unlocked(&"kinds_5"))


func test_progress_is_saved_and_old_saves_load() -> void:
	state.record_kill(&"hush")
	state.record_pickup(ItemData.find(&"hush_dust"), 3)
	state.progress.unlocked[&"lv_10"] = "2026-12-16"
	assert_eq(state.save_game(SAVE_PATH), OK)
	var other: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(other)
	other.day_override = state.day_override  # the same day, so loading doesn't roll new dailies
	assert_true(other.load_game(SAVE_PATH))
	assert_eq(other.progress.count(&"kills"), 1)
	assert_eq(other.progress.items_found[&"hush_dust"], 3)
	assert_true(other.is_unlocked(&"lv_10"))
	assert_eq(other.progress.daily_date, "2026-12-16", "the day's dailies are saved")
	var data: Dictionary = other.to_dict()
	data.erase("progress")
	other.from_dict(data)
	assert_eq(other.progress.count(&"kills"), 0, "an old save starts with no progress")
	assert_true(other.progress.unlocked.is_empty())


func test_recovered_embers_do_not_count_as_earned() -> void:
	state.add_embers(10)
	state.drop_embers_on_death("room", Vector2.ZERO)
	state.recover_lost_embers()
	assert_eq(state.progress.count(&"embers_earned"), 10)


func test_hud_has_the_journal_and_goals() -> void:
	var hud: Node = load("res://scenes/ui/hud.tscn").instantiate()
	add_child_autofree(hud)
	assert_not_null(hud.journal_window)
	assert_not_null(hud.goal_tracker)
	for i: int in JournalWindow.TABS.size():
		hud.journal_window.open()
		hud.journal_window.show_tab(i)
		assert_gt(hud.journal_window._list.get_child_count(), 0, "tab %d shows something" % i)
	hud.journal_window.close()
	var lines: Array[String] = GoalTracker.goal_lines()
	assert_gt(lines.size(), 1)
	assert_true(lines[0].length() > 0)


func test_journal_is_on_a_key_and_in_the_touch_menu() -> void:
	assert_true(InputMap.has_action(&"journal"))
	assert_true(&"journal" in KeyBindings.action_names())
	var targets: Array = TouchControls.MENU_ITEMS.map(func(entry: Array) -> StringName: return entry[0])
	assert_true(&"journal" in targets)
