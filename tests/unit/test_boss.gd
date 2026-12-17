extends GutTest
## The Prism Warden, the first boss: its attacks, its arena, its drops, and remembering the win.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_boss_save.json"
const ARENA: String = "res://scenes/levels/glass_reach/glass_07_aurora_heart.tscn"


func after_each() -> void:
	if FileAccess.file_exists(TEST_SAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_SAVE_PATH))


func test_charges_only_when_angry() -> void:
	var calm: Array[int] = []
	var angry: Array[int] = []
	for i: int in 20:
		calm.append(Boss.pick_attack(i / 20.0, false))
		angry.append(Boss.pick_attack(i / 20.0, true))
	assert_does_not_have(calm, Boss.Attack.CHARGE)
	assert_has(calm, Boss.Attack.SLAM)
	assert_has(calm, Boss.Attack.SHARD_RAIN)
	assert_has(angry, Boss.Attack.CHARGE)


func test_warden_is_a_real_boss() -> void:
	var warden: Boss = (load("res://scenes/enemies/prism_warden.tscn") as PackedScene).instantiate() as Boss
	add_child_autofree(warden)
	var shardling: Enemy = (load("res://scenes/enemies/shardling.tscn") as PackedScene).instantiate() as Enemy
	add_child_autofree(shardling)
	assert_eq(warden.kind_id, &"prism_warden")
	assert_gt(warden.health.max_health, shardling.health.max_health * 10)
	assert_gt(warden.xp_reward, shardling.xp_reward * 10)
	assert_not_null(warden.shard_scene)
	assert_not_null(warden.shockwave_scene)
	assert_eq(warden.state, Boss.State.SLEEP, "asleep until you come close")


func test_warden_always_drops_its_core() -> void:
	var loot: LootTable = load("res://data/loot/prism_warden_loot.tres")
	var at: int = loot.item_ids.find(&"warden_core")
	assert_gt(at, -1)
	assert_eq(loot.chances[at], 1.0)
	for item_id: StringName in loot.item_ids:
		assert_not_null(ItemData.find(item_id), item_id)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var gear_seen: int = 0
	for i: int in 40:
		for drop: Array in loot.roll(rng):
			if (drop[0] as ItemData).is_gear():
				gear_seen += 1
	assert_gt(gear_seen, 20, "most fights drop some gear")


func test_arena_keeps_the_boss_out_of_respawning() -> void:
	var arena: Node = (load(ARENA) as PackedScene).instantiate()
	add_child_autofree(arena)
	var warden: Node = arena.find_child("PrismWarden", true, false)
	assert_not_null(warden)
	assert_eq(warden.get_parent().name, &"Boss")
	assert_eq((arena as Room).enemy_template_count(), 0, "field creatures respawn; the boss doesn't")
	assert_not_null(arena.find_child("Lighthouse0", true, false), "a lighthouse to rest at")


func test_boss_attacks_exist() -> void:
	for path: String in ["res://scenes/enemies/falling_shard.tscn", "res://scenes/enemies/shockwave.tscn"]:
		var node: Node = (load(path) as PackedScene).instantiate()
		add_child_autofree(node)
		assert_not_null(node.find_child("Hitbox", true, false), path)


func test_defeat_is_remembered() -> void:
	var state: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	assert_false(state.has_defeated(&"prism_warden"))
	state.record_boss(&"prism_warden")
	assert_true(state.has_defeated(&"prism_warden"))
	assert_eq(state.save_game(TEST_SAVE_PATH), OK)
	var loaded: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(loaded)
	assert_true(loaded.load_game(TEST_SAVE_PATH))
	assert_true(loaded.has_defeated(&"prism_warden"))


# ---------------------------------------------------------------- the area bosses

const AREA_BOSSES: Array[String] = ["anchor_warden", "galebrow", "hollowhart", "coralback", "sunscarab", "rimeback"]


func test_picks_from_its_own_attack_lists() -> void:
	var calm: Array[Boss.Attack] = [Boss.Attack.VOLLEY, Boss.Attack.ERUPT]
	var angry: Array[Boss.Attack] = [Boss.Attack.SUMMON]
	var seen: Array[int] = []
	for i: int in 20:
		seen.append(Boss.pick_attack(i / 20.0, false, calm, angry))
	assert_has(seen, Boss.Attack.VOLLEY)
	assert_has(seen, Boss.Attack.ERUPT)
	assert_does_not_have(seen, Boss.Attack.SLAM)
	assert_eq(Boss.pick_attack(0.99, true, calm, angry), Boss.Attack.SUMMON)


func test_volley_fans_out_around_the_aim() -> void:
	var dirs: Array[Vector2] = Boss.volley_directions(Vector2.RIGHT, 3, 10.0)
	assert_eq(dirs.size(), 3)
	assert_almost_eq(dirs[1].angle(), 0.0, 0.001, "the middle bolt flies straight at you")
	assert_almost_eq(dirs[0].angle(), deg_to_rad(-10.0), 0.001)
	assert_almost_eq(dirs[2].angle(), deg_to_rad(10.0), 0.001)


func test_spikes_start_under_the_player_and_spread_out() -> void:
	var spots: Array[float] = Boss.spike_spots(100.0, 5, 40.0)
	assert_eq(spots, [100.0, 140.0, 60.0, 180.0, 20.0] as Array[float])


func test_a_spike_rises_holds_and_sinks() -> void:
	assert_eq(GroundSpike.height_at(-0.1, 0.1, 0.4, 0.2), 0.0, "hidden during the warning")
	assert_almost_eq(GroundSpike.height_at(0.05, 0.1, 0.4, 0.2), 0.5, 0.001)
	assert_eq(GroundSpike.height_at(0.3, 0.1, 0.4, 0.2), 1.0)
	assert_eq(GroundSpike.height_at(1.0, 0.1, 0.4, 0.2), 0.0, "gone again")


func test_every_area_boss_is_ready_for_its_attacks() -> void:
	var last_health: int = 0
	for id: String in AREA_BOSSES:
		var boss: Boss = (load("res://scenes/enemies/%s.tscn" % id) as PackedScene).instantiate() as Boss
		add_child_autofree(boss)
		assert_eq(String(boss.kind_id), id)
		assert_gt(boss.health.max_health, last_health, "%s is tougher than the boss before" % id)
		last_health = boss.health.max_health
		assert_false(boss.calm_attacks.is_empty(), id)
		assert_false(boss.angry_attacks.is_empty(), id)
		assert_gt(boss.hazard_damage, 0, id)
		for attack: Boss.Attack in boss.calm_attacks + boss.angry_attacks:
			match attack:
				Boss.Attack.SLAM: assert_not_null(boss.shockwave_scene, "%s slams" % id)
				Boss.Attack.SHARD_RAIN: assert_not_null(boss.shard_scene, "%s rains" % id)
				Boss.Attack.VOLLEY: assert_not_null(boss.bolt_scene, "%s throws" % id)
				Boss.Attack.ERUPT: assert_not_null(boss.spike_scene, "%s erupts" % id)
				Boss.Attack.SUMMON: assert_not_null(boss.minion_scene, "%s summons" % id)
		var frames: SpriteFrames = (boss.get_node("Visual/Sprite") as AnimatedSprite2D).sprite_frames
		for anim: StringName in [&"walk", &"windup", &"leap"]:
			assert_true(frames.has_animation(anim), "%s has %s" % [id, anim])


func test_every_area_boss_drops_its_trophy_and_signature() -> void:
	for id: String in AREA_BOSSES:
		var loot: LootTable = load("res://data/loot/%s_loot.tres" % id)
		assert_eq(loot.chances[0], 1.0, "%s always drops its trophy" % id)
		var trophy: ItemData = ItemData.find(loot.item_ids[0])
		assert_not_null(trophy, id)
		var found_signature: bool = false
		for i: int in loot.item_ids.size():
			var item: ItemData = ItemData.find(loot.item_ids[i])
			assert_not_null(item, "%s drops %s" % [id, loot.item_ids[i]])
			if item != null and item.kind == ItemData.Kind.EQUIP and item.rarity == ItemData.Rarity.LEGENDARY:
				found_signature = true
				assert_lt(loot.chances[i], 0.5, "the signature drop is rare")
		assert_true(found_signature, "%s has a signature drop" % id)


func test_hazards_take_the_boss_damage() -> void:
	var boss: Boss = (load("res://scenes/enemies/rimeback.tscn") as PackedScene).instantiate() as Boss
	add_child_autofree(boss)
	var bolt: Node = boss.bolt_scene.instantiate()
	boss._arm(bolt)
	assert_eq((bolt.get_node("Hitbox") as Hitbox).damage, boss.hazard_damage)
	bolt.free()


func test_summoned_helpers_are_capped() -> void:
	var boss: Boss = (load("res://scenes/enemies/galebrow.tscn") as PackedScene).instantiate() as Boss
	add_child_autofree(boss)
	for i: int in 4:
		boss._summon()
	assert_eq(boss._minions.size(), boss.minion_limit)
	assert_false(boss._can_summon())
	for m: Node in boss._minions:
		assert_false((m as Enemy).is_elite, "helpers are never elite")
		m.free()


func test_bolts_and_spikes_appear_in_a_real_arena() -> void:
	var room: Node = (load("res://scenes/levels/frostpeak/frost_07_glacier_crown.tscn") as PackedScene).instantiate()
	add_child_autofree(room)
	await wait_physics_frames(3)
	var boss: Boss = room.find_children("*", "", true, false).filter(func(n: Node) -> bool: return n is Boss)[0]
	var target := Node2D.new()
	room.add_child(target)
	target.global_position = boss.global_position + Vector2(-120, -10)
	boss._throw_volley(target)
	boss._erupt(target)
	var bolts: Array = boss.get_parent().get_children().filter(func(n: Node) -> bool: return n is BossBolt)
	var spikes: Array = boss.get_parent().get_children().filter(func(n: Node) -> bool: return n is GroundSpike)
	assert_eq(bolts.size(), boss.bolts_per_volley)
	assert_eq(spikes.size(), boss.spikes_per_erupt)
	for spike: Node2D in spikes:
		assert_almost_eq(spike.global_position.y, boss.global_position.y, 4.0, "spikes come out of the ground")


## Every boss fights to its own theme (Lior, 2026-12-17): no two boss rooms share a track.
const BOSS_ROOMS: Dictionary[String, String] = {
	"anchor_warden": "res://scenes/levels/rope_shoals/shoals_08_anchor_deck.tscn",
	"prism_warden": "res://scenes/levels/glass_reach/glass_07_aurora_heart.tscn",
	"galebrow": "res://scenes/levels/windlight_meadows/meadow_06_mill_crown.tscn",
	"hollowhart": "res://scenes/levels/deepwood/deep_06_heartwood_hollow.tscn",
	"coralback": "res://scenes/levels/sunfall/sun_06_wreck_lagoon.tscn",
	"sunscarab": "res://scenes/levels/sandsea/sand_06_sun_throne.tscn",
	"rimeback": "res://scenes/levels/frostpeak/frost_07_glacier_crown.tscn",
}


func test_every_boss_has_its_own_theme() -> void:
	var seen: Dictionary[String, String] = {}
	for id: String in BOSS_ROOMS:
		var state: SceneState = (load(BOSS_ROOMS[id]) as PackedScene).get_state()
		var music: AudioStream = null
		for i: int in state.get_node_property_count(0):  # the room's own settings, without building the room
			if state.get_node_property_name(0, i) == &"music":
				music = state.get_node_property_value(0, i)
		assert_not_null(music, "%s's room has music" % id)
		var path: String = music.resource_path if music != null else ""
		assert_eq(path, "res://assets/audio/music/boss_%s.ogg" % id, "%s plays its own theme" % id)
		assert_false(seen.has(path), "%s shares its theme with %s" % [id, seen.get(path, "")])
		seen[path] = id
