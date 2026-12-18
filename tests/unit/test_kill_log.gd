extends GutTest
## Defeating a creature puts its EXP in the pickup log on the right ("+12 EXP"), next to the items it dropped.

const HUSH_SCENE: PackedScene = preload("res://scenes/enemies/hush.tscn")

var hud: Node
var saved: Dictionary


func before_each() -> void:
	saved = {"level": GameState.level, "xp": GameState.xp, "progress": GameState.progress_enabled}
	GameState.progress_enabled = false
	hud = load("res://scenes/ui/hud.tscn").instantiate()
	add_child_autofree(hud)


func after_each() -> void:
	GameState.level = saved["level"]
	GameState.xp = saved["xp"]
	GameState.progress_enabled = saved["progress"]


func _xp_lines() -> Array[Node]:
	var lines: Array[Node] = []
	for line: Node in hud._pickup_log.get_children():
		if line.name.begins_with("XpLine") and not line.is_queued_for_deletion():
			lines.append(line)
	return lines


func _text(line: Node) -> String:
	return " ".join(line.get_children().map(func(label: Node) -> String: return (label as Label).text))


func test_log_xp_adds_a_line() -> void:
	hud.log_xp(1250, "Tufthop")
	var lines: Array[Node] = _xp_lines()
	assert_eq(lines.size(), 1)
	assert_string_contains(_text(lines[0]), "+1,250 EXP")
	assert_string_contains(_text(lines[0]), "Tufthop")
	hud.log_xp(0, "Nothing")
	assert_eq(_xp_lines().size(), 1, "no line for nothing")


func test_the_log_keeps_only_its_last_lines() -> void:
	for i: int in hud.pickup_log_lines + 3:
		hud.log_xp(i + 1, "Hush")
	assert_eq(hud._pickup_log.get_child_count(), hud.pickup_log_lines)


func test_a_defeated_creature_logs_its_exp() -> void:
	var hush: Enemy = HUSH_SCENE.instantiate()
	hush.ember_drop = 0
	hush.loot = null
	hush.star_drop_chance = 0.0
	add_child_autofree(hush)
	hush.health.take_damage(hush.health.current)
	var lines: Array[Node] = _xp_lines()
	assert_eq(lines.size(), 1, "one EXP line for one kill")
	if lines.size() == 1:
		assert_string_contains(_text(lines[0]), "+%s EXP" % Fmt.num(hush.xp_reward))
		assert_string_contains(_text(lines[0]), hush.shown_name())
