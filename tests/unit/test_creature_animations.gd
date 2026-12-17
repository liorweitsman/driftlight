extends GutTest
## Every field creature has the fuller set of animations from draw_enemies.py: a smooth walk or float
## cycle, an idle cycle for walkers, a 3-frame hurt and a 7-frame defeat. Pictures: docs/creatures/.

const WALKERS: Array[String] = ["hush", "tufthop", "shardling", "geodite", "mossling", "thornback", "nutling",
	"snapclaw", "scarabite", "cactling", "snowbun", "icehorn"]
const FLYERS: Array[String] = ["gustling", "prism_moth", "sporepuff", "jellybloom", "duneray", "frostwisp"]
## Walkers whose crawl cycle is a hop picked by height (Hush.hop_frame) keep their hop frames.
const HOPPERS: Array[String] = ["tufthop", "snowbun"]


func _frames(kind: String) -> SpriteFrames:
	return load("res://assets/sprites/%s/%s_frames.tres" % [kind, kind]) as SpriteFrames


func test_walkers_have_idle_and_a_smooth_walk() -> void:
	for kind: String in WALKERS:
		var frames: SpriteFrames = _frames(kind)
		assert_true(frames.has_animation(&"idle"), "%s has an idle cycle" % kind)
		assert_gte(frames.get_frame_count(&"idle"), 6, "%s idles with several frames" % kind)
		if not HOPPERS.has(kind):
			assert_gte(frames.get_frame_count(&"crawl"), 8, "%s walks with 8 frames" % kind)


func test_flyers_float_smoothly() -> void:
	for kind: String in FLYERS:
		assert_gte(_frames(kind).get_frame_count(&"float"), 6, "%s floats with 6 frames" % kind)


func test_everyone_flinches_and_falls_over_in_steps() -> void:
	for kind: String in WALKERS + FLYERS:
		var frames: SpriteFrames = _frames(kind)
		assert_eq(frames.get_frame_count(&"hurt"), 3, "%s: recoil, wince, recover" % kind)
		assert_false(frames.get_animation_loop(&"hurt"), "%s's hurt plays once" % kind)
		assert_eq(frames.get_frame_count(&"die"), 7, "%s: jolt, squash, topple, flat" % kind)
		var die_seconds: float = frames.get_frame_count(&"die") / frames.get_animation_speed(&"die")
		var enemy: Enemy = (load("res://scenes/enemies/%s.tscn" % kind) as PackedScene).instantiate()
		assert_lte(die_seconds, enemy.death_time, "%s's defeat frames fit in its defeat" % kind)
		enemy.free()


func test_idle_only_when_standing_calmly() -> void:
	assert_true(Hush.wants_idle(true, false, Hush.Gait.CRAWL, false, false))
	assert_false(Hush.wants_idle(false, false, Hush.Gait.CRAWL, false, false), "walking")
	assert_false(Hush.wants_idle(true, true, Hush.Gait.CRAWL, false, false), "winding up a lunge")
	assert_false(Hush.wants_idle(true, false, Hush.Gait.HOP, false, false), "hoppers show hop frames")
	assert_false(Hush.wants_idle(true, false, Hush.Gait.AMBUSH, true, false), "hiding")
	assert_false(Hush.wants_idle(true, false, Hush.Gait.CRAWL, false, true), "going down")
