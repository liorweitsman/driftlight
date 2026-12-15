extends GutTest
## Using skills: the cast check, skill damage, once-per-target hits, defense, regen, autosave.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_skills_save.json"


func test_cast_check() -> void:
	var bolt: SkillData = SkillData.find(&"ink_bolt")
	var mp: int = bolt.mp_at(1)
	assert_eq(SkillCaster.check(bolt, 0, 100, 0.0, 0.0), SkillCaster.Block.NOT_LEARNED)
	assert_eq(SkillCaster.check(bolt, 1, mp - 1, 0.0, 0.0), SkillCaster.Block.NO_MANA)
	assert_eq(SkillCaster.check(bolt, 1, mp, 0.3, 0.0), SkillCaster.Block.COOLDOWN)
	assert_eq(SkillCaster.check(bolt, 1, mp, 0.0, 0.1), SkillCaster.Block.COOLDOWN, "global cooldown")
	assert_eq(SkillCaster.check(bolt, 1, mp, 0.0, 0.0), SkillCaster.Block.NONE)
	assert_eq(SkillCaster.check(SkillData.find(&"deep_well"), 1, 100, 0.0, 0.0), SkillCaster.Block.NOT_LEARNED,
		"passives can't be used")


func test_skill_damage_scales_by_percent() -> void:
	assert_eq(SkillCaster.skill_damage(10, 150), 15)
	assert_eq(SkillCaster.skill_damage(1, 10), 1, "always at least 1")


func test_once_per_target_hitbox_hits_through_invincibility_once() -> void:
	var hurtbox := Hurtbox.new()
	hurtbox.invincibility_time = 5.0
	add_child_autofree(hurtbox)
	var first := Hitbox.new()
	add_child_autofree(first)
	hurtbox.receive_hit(first)
	assert_true(hurtbox.is_invincible())
	var skill := Hitbox.new()
	skill.once_per_target = true
	add_child_autofree(skill)
	assert_false(skill.has_hit(hurtbox))
	hurtbox.receive_hit(skill)
	assert_true(skill.has_hit(hurtbox))
	skill.clear_targets()
	assert_false(skill.has_hit(hurtbox), "next pulse can hit again")


func test_defense_reduces_damage() -> void:
	assert_eq(Player.reduced_damage(20, 0.0), 20)
	assert_eq(Player.reduced_damage(20, 0.25), 15)
	assert_eq(Player.reduced_damage(1, 0.6), 1)


func test_regen_amount() -> void:
	assert_eq(Player.regen_amount(100, 2.0), 2)
	assert_eq(Player.regen_amount(10, 2.0), 1, "at least 1")


func test_speed_multiplier_raises_run_speed() -> void:
	var player: Player = autofree(preload("res://scenes/player/player.tscn").instantiate())
	var normal: float = player.next_horizontal_velocity(player.run_speed, 1.0, true, 1.0)
	var fast: float = player.next_horizontal_velocity(player.run_speed, 1.0, true, 1.0, 1.2)
	assert_gt(fast, normal)


func test_learning_a_skill_puts_it_on_a_free_quick_slot() -> void:
	var state: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	while state.level < Jobs.ADVANCE_LEVEL:
		state.add_xp(state.xp_to_next(state.level) - state.xp)
	state.choose_job(&"wind")
	state.add_skill_point(&"kite_arrow")
	assert_has(state.quick_slots, &"kite_arrow")
	state.add_skill_point(&"kite_arrow")
	assert_eq(state.quick_slots.count(&"kite_arrow"), 1, "only once")


func test_location_and_hp_are_saved() -> void:
	var state: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	state.location_room = "res://scenes/levels/rope_shoals/landing.tscn"
	state.location_position = Vector2(120, 64)
	state.saved_hp = 17
	assert_eq(state.save_game(TEST_SAVE_PATH), OK)
	state.reset()
	assert_true(state.load_game(TEST_SAVE_PATH))
	assert_eq(state.location_room, "res://scenes/levels/rope_shoals/landing.tscn")
	assert_eq(state.location_position, Vector2(120, 64))
	assert_eq(state.saved_hp, 17)
	state.delete_save(TEST_SAVE_PATH)


func test_autosave_is_off_unless_the_world_turns_it_on() -> void:
	var state: Node = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)
	assert_false(state.autosave_enabled)
	state.request_save()
	assert_lt(state._save_delay_left, 0.0, "no save queued")
