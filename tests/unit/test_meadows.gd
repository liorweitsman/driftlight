extends GutTest
## Climbing ropes, the flying Gustling's patrol, and the sky ferry.

const MARGIN: float = 6.0


func test_up_grabs_a_rope_you_stand_beside() -> void:
	assert_eq(Player.rope_grab(200.0, 100.0, 220.0, true, false, true, MARGIN), 1)


func test_up_does_not_grab_from_the_top_of_the_rope() -> void:
	assert_eq(Player.rope_grab(100.0, 100.0, 220.0, true, false, true, MARGIN), 0)


func test_up_does_not_grab_far_below_the_rope() -> void:
	assert_eq(Player.rope_grab(260.0, 100.0, 220.0, true, false, true, MARGIN), 0)


func test_down_on_the_ledge_climbs_down_from_the_top() -> void:
	assert_eq(Player.rope_grab(102.0, 100.0, 220.0, false, true, true, MARGIN), -1)


func test_down_in_the_air_does_not_grab() -> void:
	assert_eq(Player.rope_grab(102.0, 100.0, 220.0, false, true, false, MARGIN), 0)


func test_floater_turns_back_at_the_end_of_its_patrol() -> void:
	assert_eq(Floater.patrol_direction(181.0, 100.0, 1.0, 80.0), -1.0)
	assert_eq(Floater.patrol_direction(19.0, 100.0, -1.0, 80.0), 1.0)
	assert_eq(Floater.patrol_direction(120.0, 100.0, -1.0, 80.0), -1.0)


func test_gustling_is_a_floater_with_loot() -> void:
	var gustling: Node = (load("res://scenes/enemies/gustling.tscn") as PackedScene).instantiate()
	add_child_autofree(gustling)
	assert_true(gustling is Floater)
	assert_not_null((gustling as Floater).loot)


func test_the_ferry_prompt_names_the_fare() -> void:
	assert_eq(Ferry.sail_text("Glass Reach", 30), "Sail to Glass Reach (30 embers)")
	assert_eq(Ferry.sail_text("Glass Reach", 0), "Sail to Glass Reach")


func test_the_ferries_cost_embers_both_ways() -> void:
	for path: String in ["res://scenes/levels/windlight_meadows/meadow_04_ferry_landing.tscn",
			"res://scenes/levels/glass_reach/prism_hollow.tscn", "res://scenes/levels/deepwood/mossbell.tscn",
			"res://scenes/levels/sunfall/coralcove.tscn", "res://scenes/levels/sandsea/dunehaven.tscn",
			"res://scenes/levels/frostpeak/hollowfrost.tscn"]:
		var room: Node = (load(path) as PackedScene).instantiate()
		add_child_autofree(room)
		var ferries: Array[Node] = room.find_children("*", "Area2D", true, false).filter(
			func(n: Node) -> bool: return n is Ferry)
		assert_gt(ferries.size(), 0, "%s has a ferry" % path.get_file())
		for ferry: Node in ferries:
			assert_gt((ferry as Ferry).fare, 0)
