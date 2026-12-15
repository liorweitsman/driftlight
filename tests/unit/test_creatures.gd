extends GutTest
## Every region has its own creatures, each moving its own way, and the movement rules.

## Each region's creatures (scene names under scenes/enemies/).
const REGIONS: Dictionary = {
	"Windward Isles": ["hush", "gustling", "tufthop"],
	"Glass Reach": ["shardling", "prism_moth", "geodite"],
	"Deepwood": ["mossling", "thornback", "sporepuff"],
	"Sunfall Isles": ["nutling", "snapclaw", "jellybloom"],
	"Sandsea": ["scarabite", "cactling", "duneray"],
	"Frostpeak": ["snowbun", "icehorn", "frostwisp"],
}


func _spawn(name: String) -> Enemy:
	var scene: PackedScene = load("res://scenes/enemies/%s.tscn" % name)
	return autofree(scene.instantiate()) as Enemy


## How a creature moves, as a short word: "walk 2" (a Hush gait) or "fly 3" (a Floater flight).
func _movement(enemy: Enemy) -> String:
	if enemy is Hush:
		return "walk %d" % (enemy as Hush).gait
	if enemy is Floater:
		return "fly %d" % (enemy as Floater).flight
	return "other"


func test_each_region_has_three_creatures_that_move_differently() -> void:
	var everyone: Array[String] = []
	for region: String in REGIONS:
		var seen: Array[String] = []
		for name: String in REGIONS[region]:
			assert_false(everyone.has(name), "%s belongs to one region only" % name)
			everyone.append(name)
			var enemy: Enemy = _spawn(name)
			assert_eq(String(enemy.kind_id), name)
			assert_not_null(enemy.loot, "%s drops something" % name)
			var how: String = _movement(enemy)
			assert_false(seen.has(how), "%s moves unlike the rest of %s" % [name, region])
			seen.append(how)
		assert_eq(seen.size(), 3, "%s has three creatures" % region)


func test_every_region_mixes_walkers_and_fliers() -> void:
	for region: String in REGIONS:
		var walkers: int = 0
		for name: String in REGIONS[region]:
			walkers += 1 if _spawn(name) is Hush else 0
		assert_between(walkers, 1, 2, "%s has both ground and air creatures" % region)


func test_sight_only_looks_ahead() -> void:
	assert_true(Hush.in_sight(Vector2(60, 0), 1.0, 100.0, 20.0))
	assert_false(Hush.in_sight(Vector2(-60, 0), 1.0, 100.0, 20.0), "not behind")
	assert_false(Hush.in_sight(Vector2(160, 0), 1.0, 100.0, 20.0), "not too far")
	assert_false(Hush.in_sight(Vector2(60, -40), 1.0, 100.0, 20.0), "not far above")


func test_ambusher_hides_and_emerges() -> void:
	assert_false(Hush.ambush_hidden(true, 50.0, 60.0, 130.0), "bursts out when you come close")
	assert_true(Hush.ambush_hidden(true, 90.0, 60.0, 130.0), "stays hidden while you're not close")
	assert_false(Hush.ambush_hidden(false, 100.0, 60.0, 130.0), "keeps chasing nearby")
	assert_true(Hush.ambush_hidden(false, 200.0, 60.0, 130.0), "hides again once you're gone")


func test_hop_frames_follow_the_arc() -> void:
	assert_eq(Hush.hop_frame(true, 0.0, 200.0), 0)
	assert_eq(Hush.hop_frame(false, -180.0, 200.0), 1)
	assert_eq(Hush.hop_frame(false, 10.0, 200.0), 2)
	assert_eq(Hush.hop_frame(false, 180.0, 200.0), 3)


func test_swoop_and_orbit() -> void:
	assert_true(Floater.should_swoop(Vector2(30, 60), 70.0, 20.0), "dives at you below")
	assert_false(Floater.should_swoop(Vector2(30, -10), 70.0, 20.0), "not at you above")
	assert_false(Floater.should_swoop(Vector2(120, 60), 70.0, 20.0), "not when far to the side")
	var home := Vector2(100, 50)
	assert_almost_eq(Floater.orbit_point(home, 30.0, 0.0), Vector2(130, 50), Vector2(0.01, 0.01))
	assert_almost_eq(Floater.orbit_point(home, 30.0, PI), Vector2(70, 50), Vector2(0.01, 0.01))


func test_ambushers_start_hidden_and_cannot_be_hit() -> void:
	var geodite: Hush = _spawn("geodite") as Hush
	add_child(geodite)
	await wait_physics_frames(2)
	assert_false(geodite.hurtbox.monitoring, "hidden in the ground, so it can't be hit yet")
