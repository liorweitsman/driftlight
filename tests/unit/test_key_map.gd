extends GutTest
## The keyboard Key Bindings window: actions, skills and items on any key (KeyBindingsWindow.place_on_key),
## the new class passives and buffs, and key slots in saves.

const KEYS_PATH: String = "user://test_key_map_keys.json"

var _saved_slots: Dictionary[int, StringName] = {}
var _keys_file: String = ""  # the real keys file, put back after each test


func before_each() -> void:
	_keys_file = FileAccess.get_file_as_string(KeyBindings.SAVE_PATH) if FileAccess.file_exists(KeyBindings.SAVE_PATH) else ""
	InputMap.load_from_project_settings()
	_saved_slots = GameState.key_slots.duplicate()
	GameState.key_slots.clear()


func after_each() -> void:
	GameState.key_slots = _saved_slots
	if _keys_file != "":
		var file: FileAccess = FileAccess.open(KeyBindings.SAVE_PATH, FileAccess.WRITE)
		file.store_string(_keys_file)
		file.close()
	elif FileAccess.file_exists(KeyBindings.SAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(KeyBindings.SAVE_PATH))
	InputMap.load_from_project_settings()
	KeyBindings.load_saved()


func _free_key() -> int:
	for key: int in [KEY_F7, KEY_F8, KEY_F9, KEY_V, KEY_B, KEY_N]:
		if KeyBindings.action_on(key as Key) == &"":
			return key
	return KEY_F10


func test_a_skill_goes_on_any_free_key() -> void:
	var key: int = _free_key()
	KeyBindingsWindow.place_on_key({"kind": "skill", "id": &"gale_cleave", "from_key": KEY_NONE}, key)
	assert_eq(GameState.key_slots.get(key, &""), &"gale_cleave")


func test_moving_a_key_slot_swaps_with_what_was_there() -> void:
	GameState.key_slots[KEY_F7] = &"gale_cleave"
	GameState.key_slots[KEY_F8] = &"kelp_tonic"
	KeyBindingsWindow.place_on_key({"kind": "skill", "id": &"gale_cleave", "from_key": KEY_F7}, KEY_F8)
	assert_eq(GameState.key_slots.get(KEY_F8, &""), &"gale_cleave")
	assert_eq(GameState.key_slots.get(KEY_F7, &""), &"kelp_tonic", "the two keys swapped")


func test_dragging_a_slot_off_the_keyboard_clears_it_but_actions_stay() -> void:
	GameState.key_slots[KEY_F7] = &"kelp_tonic"
	KeyBindingsWindow.take_off({"kind": "item", "id": &"kelp_tonic", "from_key": KEY_F7})
	assert_false(GameState.key_slots.has(KEY_F7))
	var jump_key: Key = KeyBindings.primary_key(&"jump")
	assert_ne(KeyBindingsWindow.take_off({"kind": "action", "id": &"jump", "from_key": jump_key}), "")
	assert_true(jump_key in KeyBindings.keys_of(&"jump"), "an action can't be dragged off")


func test_a_needed_action_keeps_its_only_key() -> void:
	var keys: Array[Key] = KeyBindings.keys_of(&"jump")
	for extra: Key in keys.slice(1):
		KeyBindings.remove_key(&"jump", extra)
	var only: Key = KeyBindings.primary_key(&"jump")
	var said: String = KeyBindingsWindow.place_on_key({"kind": "skill", "id": &"gale_cleave", "from_key": KEY_NONE}, only)
	assert_string_contains(said, "needs that key")
	assert_false(GameState.key_slots.has(only))
	assert_eq(KeyBindings.primary_key(&"jump"), only)


func test_a_skill_can_take_a_key_from_an_optional_action() -> void:
	var key: Key = KeyBindings.primary_key(&"journal")
	assert_ne(key, KEY_NONE)
	KeyBindingsWindow.place_on_key({"kind": "skill", "id": &"gale_cleave", "from_key": KEY_NONE}, key)
	assert_eq(GameState.key_slots.get(int(key), &""), &"gale_cleave")
	assert_false(key in KeyBindings.keys_of(&"journal"), "the key isn't doing two things")


func test_an_action_dropped_on_a_key_moves_there_and_clears_a_slot() -> void:
	var key: int = _free_key()
	GameState.key_slots[key] = &"kelp_tonic"
	var old: Key = KeyBindings.primary_key(&"journal")
	KeyBindingsWindow.place_on_key({"kind": "action", "id": &"journal", "from_key": old}, key)
	assert_true((key as Key) in KeyBindings.keys_of(&"journal"))
	assert_false(old in KeyBindings.keys_of(&"journal"))
	assert_false(GameState.key_slots.has(key))


func test_actions_swap_keys() -> void:
	var journal: Key = KeyBindings.primary_key(&"journal")
	var inventory: Key = KeyBindings.primary_key(&"inventory")
	KeyBindingsWindow.place_on_key({"kind": "action", "id": &"journal", "from_key": journal}, inventory)
	assert_true(inventory in KeyBindings.keys_of(&"journal"))
	assert_true(journal in KeyBindings.keys_of(&"inventory"))


func test_esc_is_never_rebound() -> void:
	assert_ne(KeyBindingsWindow.place_on_key({"kind": "skill", "id": &"gale_cleave", "from_key": KEY_NONE}, KEY_ESCAPE), "")
	assert_false(GameState.key_slots.has(KEY_ESCAPE))


func test_key_slots_survive_saving_and_drop_unknown_ids() -> void:
	var saved: Dictionary = {str(KEY_Q): "gale_cleave", str(KEY_W): "kelp_tonic", str(KEY_E): "no_such_thing", "x": "gale_cleave"}
	var back: Dictionary[int, StringName] = GameState.key_slots_from_save(saved)
	assert_eq(back.size(), 2)
	assert_eq(back[KEY_Q], &"gale_cleave")
	assert_eq(GameState.key_slots_from_save("junk").size(), 0)


func test_every_class_has_passives_and_buffs_of_its_own() -> void:
	for job: StringName in Jobs.choosable():
		var passives: int = 0
		var buffs: int = 0
		for skill_id: StringName in Jobs.learnable(job):
			var skill: SkillData = SkillData.find(skill_id)
			assert_not_null(skill, "%s exists" % skill_id)
			if skill == null or skill.unlock_level > 0:
				continue  # movement skills don't count
			if skill.kind == SkillData.Kind.PASSIVE:
				passives += 1
			elif skill.kind == SkillData.Kind.BUFF:
				buffs += 1
			assert_not_null(skill.icon, "%s has an icon" % skill_id)
		assert_gte(passives, 1, "%s has a 1st-job passive" % job)
		assert_gte(buffs, 1, "%s has a 1st-job buff" % job)


func test_a_max_hp_passive_raises_max_hp() -> void:
	var state: Node = preload("res://scripts/systems/game_state.gd").new()
	state.progress_enabled = false
	add_child_autofree(state)
	state.job = &"ink"
	state.level = 20
	var before: int = state.max_hp()
	state.skill_ranks[&"quiet_mind"] = 10
	assert_gt(state.max_hp(), before, "Quiet Mind adds life")


func test_no_two_actions_share_a_default_key() -> void:
	var seen: Dictionary = {}
	for action: StringName in KeyBindings.action_names():
		for key: Key in KeyBindings.keys_of(action):
			assert_false(seen.has(key), "%s is on %s and %s" % [KeyBindings.key_text(key), seen.get(key, ""), action])
			seen[key] = action


func test_an_old_keys_file_with_a_shared_key_is_settled() -> void:
	var file: FileAccess = FileAccess.open(KEYS_PATH, FileAccess.WRITE)
	file.store_string(JSON.stringify({"dash": [KEY_L, KEY_SHIFT], "journal": [KEY_L]}))
	file.close()
	KeyBindings.load_saved(KEYS_PATH)
	assert_eq(KeyBindings.action_on(KEY_L), &"dash")
	assert_false(KEY_L in KeyBindings.keys_of(&"journal"), "L does one thing")
	assert_true(KEY_U in KeyBindings.keys_of(&"journal"), "the Journal gets its free default key back")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(KEYS_PATH))
