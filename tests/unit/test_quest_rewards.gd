extends GutTest
## Every quest adds a random prize the hero's class can use, sized to the quest's level.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const CLASSES: Array[StringName] = [&"wanderer", &"blade", &"wind", &"thief", &"ink"]

var rewards: QuestRewards


func before_each() -> void:
	rewards = QuestRewards.get_default()


func _usable(item: ItemData, job: StringName) -> bool:
	return item.is_scroll() or (item.is_gear() and (item.jobs.is_empty() or job in item.jobs))


func test_every_prize_fits_the_class_for_every_quest() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for quest: QuestData in QuestData.all():
		for job: StringName in CLASSES:
			for i: int in 6:
				var prize: Array = rewards.pick(job, quest.min_level, quest.min_level, rng)
				var item: ItemData = prize[0]
				assert_not_null(item, "%s gave nothing" % quest.id)
				if item == null:
					continue
				assert_true(_usable(item, job), "%s gave %s to a %s" % [quest.id, item.id, job])
				if item.is_gear():
					assert_lte(item.required_level, quest.min_level, "%s: %s is too high to wear" % [quest.id, item.id])
					assert_gte(item.required_level, quest.min_level - rewards.level_window, "%s: %s is too weak" % [quest.id, item.id])
				assert_gt(int(prize[1]), 0)


func test_class_weapons_come_from_quests() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	for job: StringName in [&"blade", &"wind", &"thief", &"ink"]:
		var weapons: int = 0
		for i: int in 60:
			var item: ItemData = rewards.pick(job, 30, 30, rng)[0]
			if item.slot == ItemData.Slot.WEAPON:
				weapons += 1
				assert_true(job in item.jobs, "%s weapon %s" % [job, item.id])
		assert_gt(weapons, 5, "%s gets class weapons" % job)


func test_prize_level_follows_the_quest() -> void:
	assert_eq(rewards.prize_level(20, 10), 20)
	assert_eq(rewards.prize_level(20, 22), 22)
	assert_eq(rewards.prize_level(20, 60), 20 + rewards.level_reach)
	assert_gt(rewards.scroll_count(50), rewards.scroll_count(5), "late quests give more scrolls")


func test_handing_in_gives_a_class_prize() -> void:
	var state: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	state.progress_enabled = false
	state.job = &"ink"
	state.level = 20
	var quest: QuestData = QuestData.find(&"tali_letter")
	state.accept_quest(quest.id)
	assert_true(state.complete_quest(quest.id))
	assert_eq(state.last_quest_prize.size(), 2)
	var item: ItemData = state.last_quest_prize[0]
	assert_true(_usable(item, &"ink"), "a Mage prize: %s" % item.id)
	assert_gt(state.inventory.count_of(item.id), 0, "it is in the bag")
	assert_string_contains(quest.rewards_text(&"ink"), "Mage prize")


func test_thousands_separators() -> void:
	assert_eq(Fmt.num(0), "0")
	assert_eq(Fmt.num(999), "999")
	assert_eq(Fmt.num(1000), "1,000")
	assert_eq(Fmt.num(12500), "12,500")
	assert_eq(Fmt.num(1234567), "1,234,567")
	assert_eq(Fmt.num(-45000), "-45,000")
	assert_eq(Dailies.text(Dailies.find(&"embers"), 2500), "Earn 2,500 embers")
