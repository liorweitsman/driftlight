extends GutTest
## Quests from townspeople: taking them, hunting, collecting, delivering, rewards and saving.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_quests_save.json"
const TOWNS: Array[String] = ["res://scenes/levels/windward_isles/windlight.tscn",
		"res://scenes/levels/deepwood/mossbell.tscn", "res://scenes/levels/sunfall/coralcove.tscn", "res://scenes/levels/sandsea/dunehaven.tscn",
		"res://scenes/levels/frostpeak/hollowfrost.tscn",
	"res://scenes/levels/glass_reach/prism_hollow.tscn"]

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	state.progress_enabled = false  # achievement rewards would change the amounts checked here


func after_each() -> void:
	state.delete_save(TEST_SAVE_PATH)


func test_quests_are_found() -> void:
	assert_gte(QuestData.all().size(), 10)
	var quest: QuestData = QuestData.find(&"tali_quiet_shoals")
	assert_not_null(quest)
	assert_eq(quest.kind, QuestData.Kind.SLAY)
	assert_null(QuestData.find(&"no_such_quest"))


func test_every_quest_points_at_things_that_exist() -> void:
	var people: Array[String] = _townspeople()
	var kinds: Array[StringName] = _enemy_kinds()
	for quest: QuestData in QuestData.all():
		assert_has(people, quest.giver, "%s: giver" % quest.id)
		assert_has(people, quest.turn_in_name(), "%s: hand-in" % quest.id)
		match quest.kind:
			QuestData.Kind.SLAY:
				assert_has(kinds, quest.target, "%s: creature" % quest.id)
			QuestData.Kind.COLLECT:
				assert_not_null(ItemData.find(quest.target), "%s: item" % quest.id)
			QuestData.Kind.DELIVER:
				assert_not_null(ItemData.find(quest.parcel), "%s: parcel" % quest.id)
		for item_id: StringName in quest.reward_items:
			assert_not_null(ItemData.find(item_id), "%s: reward %s" % [quest.id, item_id])
		if quest.requires != &"":
			assert_not_null(QuestData.find(quest.requires), "%s: earlier quest" % quest.id)
		assert_gt(quest.reward_xp, 0)
		assert_ne(quest.offer_text, "")


func test_hunt_counts_kills_up_to_the_goal() -> void:
	var quest: QuestData = QuestData.find(&"tali_quiet_shoals")
	assert_true(state.accept_quest(quest.id))
	assert_false(state.accept_quest(quest.id), "can't take the same quest twice")
	state.record_kill(&"gustling")
	assert_eq(state.quest_progress(quest), 0, "other creatures don't count")
	for i: int in quest.count + 3:
		state.record_kill(&"hush")
	assert_eq(state.quest_progress(quest), quest.count, "capped at the goal")
	assert_true(state.quest_ready(quest))


func test_handing_in_gives_rewards_once() -> void:
	var quest: QuestData = QuestData.find(&"tali_quiet_shoals")
	state.accept_quest(quest.id)
	assert_false(state.complete_quest(quest.id), "not done yet")
	for i: int in quest.count:
		state.record_kill(&"hush")
	var embers: int = state.embers
	var had: int = state.inventory.count_of(quest.reward_items[0])
	assert_true(state.complete_quest(quest.id))
	assert_eq(state.embers, embers + quest.reward_embers)
	assert_gt(state.xp + state.level, 1, "got xp")
	assert_eq(state.inventory.count_of(quest.reward_items[0]), had + quest.reward_counts[0])
	assert_eq(state.quest_state(quest.id), state.QUEST_DONE)
	assert_false(state.complete_quest(quest.id), "only once")
	assert_false(state.accept_quest(quest.id), "finished quests aren't offered again")


func test_collect_takes_the_items() -> void:
	var quest: QuestData = QuestData.find(&"mira_thread")
	state.level = quest.min_level
	state.accept_quest(quest.id)
	state.inventory.add(ItemData.find(quest.target), quest.count - 1)
	assert_false(state.quest_ready(quest))
	state.inventory.add(ItemData.find(quest.target), 3)
	assert_true(state.complete_quest(quest.id))
	assert_eq(state.inventory.count_of(quest.target), 2, "only the asked-for number is taken")


func test_delivery_gives_and_takes_the_parcel() -> void:
	var quest: QuestData = QuestData.find(&"tali_letter")
	state.accept_quest(quest.id)
	assert_eq(state.inventory.count_of(quest.parcel), 1)
	assert_true(state.quest_ready(quest))
	assert_eq(quest.turn_in_name(), "Mira")
	assert_true(state.complete_quest(quest.id))
	assert_eq(state.inventory.count_of(quest.parcel), 0)


func test_level_and_earlier_quest_gate_new_quests() -> void:
	var wisps: QuestData = QuestData.find(&"mira_wisps")
	state.level = wisps.min_level - 1
	assert_false(state.can_take_quest(wisps), "too low")
	state.level = wisps.min_level
	assert_false(state.can_take_quest(wisps), "needs the earlier quest")
	state.quests[wisps.requires] = {"state": state.QUEST_DONE, "kills": 0}
	assert_true(state.can_take_quest(wisps))


func test_quests_are_saved() -> void:
	state.accept_quest(&"tali_quiet_shoals")
	state.record_kill(&"hush")
	state.record_kill(&"hush")
	state.accept_quest(&"tali_letter")
	state.complete_quest(&"tali_letter")
	assert_eq(state.save_game(TEST_SAVE_PATH), OK)
	var loaded: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(loaded)
	assert_true(loaded.load_game(TEST_SAVE_PATH))
	assert_eq(loaded.quest_progress(QuestData.find(&"tali_quiet_shoals")), 2)
	assert_eq(loaded.quest_state(&"tali_letter"), loaded.QUEST_DONE)


func test_quest_log_lists_active_quests() -> void:
	GameState.reset()
	assert_string_contains(QuestLogWindow.describe(), "No quests yet")
	GameState.accept_quest(&"tali_quiet_shoals")
	assert_string_contains(QuestLogWindow.describe(), "Quiet")
	GameState.reset()


func test_townsperson_offers_then_waits() -> void:
	GameState.reset()
	var town: Node = (load(TOWNS[0]) as PackedScene).instantiate()
	add_child_autofree(town)
	var tali: Npc = null
	for npc: Npc in _npcs(town):
		if npc.display_name == "Tali":
			tali = npc
	assert_not_null(tali)
	assert_not_null(tali.quest_to_offer())
	var first: QuestData = tali.quest_to_offer()
	GameState.accept_quest(first.id)
	assert_ne(tali.quest_to_offer(), first, "the taken quest isn't offered again")
	GameState.reset()


func test_story_quests_form_one_chain_and_come_first() -> void:
	var story: Array[QuestData] = []
	for quest: QuestData in QuestData.in_offer_order():
		if quest.story:
			story.append(quest)
		else:
			break  # every story quest is listed before any other quest
	assert_gte(story.size(), 6)
	for k: int in range(1, story.size()):
		assert_eq(story[k].requires, story[k - 1].id, "%s follows %s" % [story[k].id, story[k - 1].id])
	assert_string_starts_with(story[0].shown_title(), "[Story] ")
	assert_eq(QuestData.find(&"tali_letter").shown_title(), QuestData.find(&"tali_letter").title)


func test_townsperson_offers_the_story_first_with_a_blue_mark() -> void:
	GameState.reset()
	# Tali has both a story quest and side quests at level 1
	var town: Node = (load(TOWNS[0]) as PackedScene).instantiate()
	add_child_autofree(town)
	var tali: Npc = null
	for npc: Npc in _npcs(town):
		if npc.display_name == "Tali":
			tali = npc
	assert_true(tali.quest_to_offer().story)
	assert_eq(tali._quest_mark.get_theme_color("font_color"), tali.story_mark_color)
	GameState.reset()


func test_defeating_the_warden_counts_for_the_story() -> void:
	state.quests[&"story_5_warden"] = {"state": state.QUEST_ACTIVE, "kills": 0}
	state.record_kill(&"prism_warden")
	assert_true(state.quest_ready(QuestData.find(&"story_5_warden")))


func _npcs(root: Node) -> Array[Npc]:
	var out: Array[Npc] = []
	for node: Node in root.find_children("*", "", true, false):
		if node is Npc:
			out.append(node as Npc)
	return out


func _townspeople() -> Array[String]:
	var names: Array[String] = []
	for path: String in TOWNS:
		var town: Node = (load(path) as PackedScene).instantiate()
		for npc: Npc in _npcs(town):
			names.append(npc.display_name)
		town.free()
	return names


func _enemy_kinds() -> Array[StringName]:
	var kinds: Array[StringName] = []
	for path: String in ["res://scenes/enemies/hush.tscn", "res://scenes/enemies/gustling.tscn",
			"res://scenes/enemies/shardling.tscn", "res://scenes/enemies/prism_moth.tscn",
			"res://scenes/enemies/prism_warden.tscn", "res://scenes/enemies/mossling.tscn",
			"res://scenes/enemies/thornback.tscn", "res://scenes/enemies/sporepuff.tscn", "res://scenes/enemies/nutling.tscn",
			"res://scenes/enemies/snapclaw.tscn", "res://scenes/enemies/jellybloom.tscn",
			"res://scenes/enemies/scarabite.tscn", "res://scenes/enemies/cactling.tscn", "res://scenes/enemies/duneray.tscn",
			"res://scenes/enemies/snowbun.tscn", "res://scenes/enemies/icehorn.tscn", "res://scenes/enemies/frostwisp.tscn",
			"res://scenes/enemies/anchor_warden.tscn", "res://scenes/enemies/galebrow.tscn",
			"res://scenes/enemies/hollowhart.tscn", "res://scenes/enemies/coralback.tscn",
			"res://scenes/enemies/sunscarab.tscn", "res://scenes/enemies/rimeback.tscn"]:
		var enemy: Enemy = (load(path) as PackedScene).instantiate() as Enemy
		kinds.append(enemy.kind_id)
		enemy.free()
	return kinds


func test_every_quest_can_be_finished_in_order() -> void:
	# Plays the whole quest list: take what can be taken, meet its goal, hand it in, until nothing
	# changes. Every quest must end up done (no chain waits on a quest that can never finish).
	state.level = 60
	state.job = &"blade"
	var changed: bool = true
	while changed:
		changed = false
		for quest: QuestData in QuestData.all():
			if not state.accept_quest(quest.id):
				continue
			match quest.kind:
				QuestData.Kind.SLAY:
					for i: int in quest.count:
						state.record_kill(quest.target)
				QuestData.Kind.COLLECT:
					state.inventory.add(ItemData.find(quest.target), quest.count)
			assert_true(state.complete_quest(quest.id), "%s could not be handed in" % quest.id)
			state.level = 60  # rewards may level the hero up; keep every quest open
			changed = true
	for quest: QuestData in QuestData.all():
		assert_eq(state.quest_state(quest.id), state.QUEST_DONE, "%s can never be finished" % quest.id)
