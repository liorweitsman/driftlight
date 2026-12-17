extends GutTest
## Fights take several hits and levels come slowly (Lior, 2026-12-17): every field creature takes a
## typical hero of its level 3-9 normal hits, bosses 35+, a blow hurts, and no boss or quest hands out
## a whole level. The numbers come from tools/balance/balance_probe.gd (run it with `-- apply`).

const Probe = preload("res://tools/balance/balance_probe.gd")

var state: Node


func before_each() -> void:
	state = load("res://scripts/systems/game_state.gd").new()
	state.progress_enabled = false
	add_child_autofree(state)


func _stats(kind: String, level: int) -> Dictionary:
	var scene: Node = (load("res://scenes/enemies/%s.tscn" % kind) as PackedScene).instantiate()
	var hp: int = int(scene.get_node("Health").get("max_health"))
	var blow: int = Probe._blow(scene)
	var xp: int = int(scene.get("xp_reward"))
	scene.free()
	var hits: float = 0.0
	var share: float = 0.0
	for job: StringName in Probe.CLASSES:
		Probe.setup_hero(state, job, level)
		hits += hp / Probe.average_hit(state) / Probe.CLASSES.size()
		share += blow * (1.0 - state.defense()) / float(state.max_hp()) / Probe.CLASSES.size()
	return {"hits": hits, "share": share, "xp": xp, "bar": state.xp_to_next(level)}


func test_every_creature_takes_several_hits_and_hurts() -> void:
	var rows: Array[Array] = Probe.creature_levels()
	assert_gt(rows.size(), 15)
	for row: Array in rows:
		var numbers: Dictionary = _stats(row[0], row[1])
		if row[0] in Probe.BOSSES:
			assert_gt(numbers["hits"], 35.0, "%s is a long fight" % row[0])
			assert_lt(numbers["xp"], numbers["bar"], "%s gives less than a level" % row[0])
		else:
			assert_between(numbers["hits"], 3.0, 9.0, "%s at level %d takes several hits" % row)
			assert_gt(numbers["share"], 0.1, "%s's blow takes over 10%% of your HP" % row[0])


func test_quests_give_at_most_a_third_of_a_level() -> void:
	for quest: QuestData in QuestData.all():
		var bar: int = state.xp_to_next(maxi(1, quest.min_level))
		assert_lte(quest.reward_xp, int(ceil(bar * 0.35)) + 1, "%s's EXP" % quest.id)


func test_a_boss_kill_never_gives_two_levels() -> void:
	state.reset()
	state.level = 8
	assert_eq(state.add_xp(1000000), 1, "one level at most")
	assert_eq(state.level, 9)
	assert_eq(state.xp, state.carry_limit(9), "the bar stops at 99%")
	assert_almost_eq(float(state.xp) / state.xp_to_next(9), 0.99, 0.01)
