extends GutTest
## Character slots: names, slot summaries, moving the old save into slot 1, creating a character
## as a class, and the start screen.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const START_SCENE: PackedScene = preload("res://scenes/ui/start_screen.tscn")
const OLD_PATH: String = "user://test_slots_old.json"
const NEW_PATH: String = "user://test_slots_new.json"

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)


func after_each() -> void:
	state.delete_save(OLD_PATH)
	state.delete_save(NEW_PATH)


func test_each_slot_has_its_own_file() -> void:
	var paths: Dictionary = {}
	for i: int in GameState.SLOT_COUNT:
		paths[GameState.slot_path(i + 1)] = true
	assert_eq(paths.size(), 4, "four separate slot files")
	assert_eq(GameState.SLOT_COUNT, 4)


func test_names_are_cleaned() -> void:
	assert_eq(GameState.clean_name("  Mira  "), "Mira")
	assert_eq(GameState.clean_name(""), "Pell", "an empty name falls back to Pell")
	assert_eq(GameState.clean_name("A very long name indeed"), "A very long na")
	assert_eq(GameState.clean_name("Roén"), "Ron", "only plain ASCII, the web font has no other letters")


func test_new_character_starts_as_its_class_with_its_look() -> void:
	var look: Dictionary = {"head": "cowl", "style": "long", "cloth": 5, "hair": 2, "skin": 3, "eyes": 1,
		"marks": "crescent", "mark_color": 0, "accessory": "talisman", "pattern": "stripes", "glow": 1}
	state.start_new_character("Mira", &"thief", look)
	assert_eq(state.job, &"thief")
	assert_eq(state.character_name, "Mira")
	assert_eq(state.look, look)
	assert_true(state.look_chosen, "the look window doesn't open again in the world")
	assert_eq(state.level, 1)
	assert_eq(state.skill_points, 0)


func test_a_new_character_cannot_start_as_a_wanderer_or_unknown_class() -> void:
	state.start_new_character("Mira", &"nobody", Looks.default_look())
	assert_eq(state.job, Jobs.WANDERER)


func test_class_skill_points_start_at_the_advance_level() -> void:
	state.start_new_character("Mira", &"blade", Looks.default_look())
	while state.level < Jobs.ADVANCE_LEVEL - 1:
		state.add_xp(state.xp_to_next(state.level))
	assert_eq(state.skill_points, 0, "no skill points before level 10")
	state.add_xp(state.xp_to_next(state.level))
	assert_eq(state.level, Jobs.ADVANCE_LEVEL)
	assert_eq(state.skill_points, state.skill_points_per_level,
		"the same points as a Wanderer who chooses a class at level 10")


func test_slot_summary_reads_name_class_level_and_look() -> void:
	state.start_new_character("Mira", &"ink", {"head": "round", "style": "neat"})
	state.add_xp(state.xp_to_next(1))
	assert_eq(state.save_game(NEW_PATH), OK)
	var summary: Dictionary = state.slot_summary(1, NEW_PATH)
	assert_eq(summary["name"], "Mira")
	assert_eq(summary["job"], &"ink")
	assert_eq(summary["level"], 2)
	assert_eq(summary["look"]["head"], "round")
	assert_eq(state.slot_summary(1, "user://no_such_slot.json"), {}, "an empty slot")


func test_name_is_saved() -> void:
	state.start_new_character("Mira", &"wind", Looks.default_look())
	state.save_game(NEW_PATH)
	state.reset()
	assert_eq(state.character_name, "Pell")
	assert_true(state.load_game(NEW_PATH))
	assert_eq(state.character_name, "Mira")


func test_old_save_moves_into_slot_one() -> void:
	state.start_new_character("Old", &"blade", Looks.default_look())
	state.save_game(OLD_PATH)
	state.migrate_old_save(OLD_PATH, NEW_PATH)
	assert_false(FileAccess.file_exists(OLD_PATH))
	assert_eq(state.slot_summary(1, NEW_PATH)["name"], "Old")


func test_old_save_never_overwrites_a_slot() -> void:
	state.start_new_character("Old", &"blade", Looks.default_look())
	state.save_game(OLD_PATH)
	state.start_new_character("New", &"ink", Looks.default_look())
	state.save_game(NEW_PATH)
	state.migrate_old_save(OLD_PATH, NEW_PATH)
	assert_eq(state.slot_summary(1, NEW_PATH)["name"], "New")


func test_saves_without_a_name_are_pell() -> void:
	var file: FileAccess = FileAccess.open(NEW_PATH, FileAccess.WRITE)
	file.store_string(JSON.stringify({"level": 3, "job": "blade"}))
	file.close()
	assert_eq(state.slot_summary(1, NEW_PATH)["name"], "Pell")


func test_start_screen_shows_four_slots_and_opens_creation() -> void:
	var screen: StartScreen = START_SCENE.instantiate()
	add_child_autofree(screen)
	await wait_process_frames(1)
	var cards: int = 0
	for card: Node in screen.get_node("Root").find_children("Main", "Button", true, false):
		cards += 1
	assert_eq(cards, GameState.SLOT_COUNT)
	screen.open_creation(2)
	var picker: LookPicker = screen.find_children("*", "LookPicker", true, false)[0]
	assert_true(picker.is_visible_in_tree())
	assert_true(picker.job in Jobs.choosable(), "creation picks one of the four classes")
