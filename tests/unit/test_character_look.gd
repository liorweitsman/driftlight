extends GutTest
## Pell's look: the layered sprites, the tint masks, saving the look, and the mirrors in town.

const GAME_STATE_SCRIPT: GDScript = preload("res://scripts/systems/game_state.gd")
const TEST_SAVE_PATH: String = "user://test_look_save.json"
const TOWNS: Array[String] = [
	"res://scenes/levels/windward_isles/windlight.tscn",
	"res://scenes/levels/glass_reach/prism_hollow.tscn",
	"res://scenes/levels/deepwood/mossbell.tscn",
	"res://scenes/levels/sunfall/coralcove.tscn",
	"res://scenes/levels/sandsea/dunehaven.tscn",
	"res://scenes/levels/frostpeak/hollowfrost.tscn",
]

var state: Node


func before_each() -> void:
	state = GAME_STATE_SCRIPT.new()
	add_child_autofree(state)


func after_each() -> void:
	state.delete_save(TEST_SAVE_PATH)


func _all_layer_paths() -> Array[String]:
	var paths: Array[String] = []
	for job: StringName in Jobs.INFO:
		paths.append(Looks.body_path(job))
		paths.append(Looks.arm_path(job))
		for layer: String in ["handb", "hand", "weapon", "weaponb", "helm"]:
			if Looks.class_layer_path(layer, job) != "":
				paths.append(Looks.class_layer_path(layer, job))
	for style: StringName in Looks.STYLES:
		paths.append(Looks.tail_path(style))
	for head: StringName in Looks.HEADS:
		paths.append(Looks.head_path(head))
	return paths


func test_every_layer_has_frames_and_a_mask_matching_the_body() -> void:
	var body: SpriteFrames = load(Looks.body_path(Jobs.WANDERER))
	for path: String in _all_layer_paths():
		var frames: SpriteFrames = load(path) as SpriteFrames
		assert_not_null(frames, "%s exists" % path)
		if frames == null:
			continue
		var mask: Texture2D = load(Looks.mask_path(path)) as Texture2D
		assert_not_null(mask, "%s has a mask" % path)
		var sheet: Texture2D = (frames.get_frame_texture(&"idle", 0) as AtlasTexture).atlas
		if mask != null:
			assert_eq(mask.get_size(), sheet.get_size(), "%s mask lines up with its sheet" % path)
		for animation: StringName in body.get_animation_names():
			assert_true(frames.has_animation(animation), "%s has %s" % [path, animation])
			assert_eq(frames.get_frame_count(animation), body.get_frame_count(animation), "%s %s frames" % [path, animation])


func test_sanitize_fixes_bad_looks() -> void:
	assert_eq(Looks.sanitize(null), Looks.default_look())
	var fixed: Dictionary = Looks.sanitize({"style": "mohawk", "hair": 99, "skin": -3, "eyes": "2", "head": "x",
		"cloth": 99})
	assert_eq(fixed["head"], "oval")
	assert_eq(fixed["cloth"], Looks.CLOTH_COLORS.size())
	assert_eq(fixed["style"], "spiky")
	assert_eq(fixed["hair"], Looks.HAIR_COLORS.size() - 1)
	assert_eq(fixed["skin"], 0)
	assert_eq(fixed["eyes"], 2)


func test_random_looks_are_valid() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i: int in 20:
		var look: Dictionary = Looks.random_look(rng)
		assert_eq(Looks.sanitize(look), look)


func test_new_game_asks_for_a_look() -> void:
	state.reset()
	assert_false(state.look_chosen)
	assert_eq(state.look, Looks.default_look())


func test_look_is_saved_and_loaded() -> void:
	watch_signals(state)
	var look: Dictionary = {"head": "cowl", "style": "ponytail", "cloth": 5, "hair": 3, "skin": 4, "eyes": 5,
		"marks": "rune", "mark_color": 3, "accessory": "scarf", "pattern": "sparks", "glow": 3}
	state.set_look(look)
	assert_signal_emitted(state, "look_changed")
	assert_true(state.look_chosen)
	assert_eq(state.save_game(TEST_SAVE_PATH), OK)
	state.reset()
	assert_true(state.load_game(TEST_SAVE_PATH))
	assert_eq(state.look, look)
	assert_true(state.look_chosen)


func test_old_saves_keep_the_first_look_without_asking() -> void:
	var data: Dictionary = state.to_dict()
	data.erase("look")
	data.erase("look_chosen")
	state.from_dict(data)
	assert_eq(state.look, Looks.default_look())
	assert_true(state.look_chosen, "an old save doesn't open the look window")


func test_layers_follow_the_body_animation() -> void:
	var sprite := AnimatedSprite2D.new()
	sprite.sprite_frames = load(Looks.body_path(Jobs.WANDERER))
	var dresser := PellLook.new()
	dresser.follow_game_state = false
	dresser.look = {"head": "broad", "style": "long", "hair": 2, "skin": 1, "eyes": 1}
	sprite.add_child(dresser)
	add_child_autofree(sprite)
	await wait_process_frames(2)
	var head: AnimatedSprite2D = sprite.get_node("Head")
	var arm: AnimatedSprite2D = sprite.get_node("Arm")
	var tail: AnimatedSprite2D = sprite.get_node("Tail")
	assert_eq(tail.sprite_frames.resource_path, Looks.tail_path(&"long"))
	assert_true(tail.show_behind_parent, "the windsock is drawn behind the body")
	assert_eq(head.sprite_frames.resource_path, Looks.head_path(&"broad"))
	sprite.play(&"run")
	sprite.frame = 3
	assert_eq(head.animation, &"run")
	assert_eq(head.frame, 3)
	assert_eq(arm.frame, 3)
	assert_true(sprite.material is ShaderMaterial, "the body is tinted too")
	dresser.dress(&"ink", dresser.look)
	assert_eq(arm.sprite_frames.resource_path, Looks.arm_path(&"ink"))
	assert_eq(sprite.sprite_frames.resource_path, Looks.body_path(&"ink"))


func test_clothing_colour_defaults_to_the_class_colour() -> void:
	var look: Dictionary = Looks.default_look()
	assert_eq(Looks.cloth_color(&"wind", look), Looks.CLASS_CLOTH[&"wind"])
	assert_ne(Looks.cloth_color(&"wind", look), Looks.cloth_color(&"ink", look))
	look["cloth"] = 3
	assert_eq(Looks.cloth_color(&"wind", look), Looks.CLOTH_COLORS[2])
	assert_eq(Looks.cloth_color(&"ink", look), Looks.CLOTH_COLORS[2])


func test_both_towns_have_a_mirror() -> void:
	for town: String in TOWNS:
		var room: Node = (load(town) as PackedScene).instantiate()
		var found: bool = false
		for npc: Node in room.get_node("Npcs").get_children():
			if npc is Npc and (npc as Npc).role == Npc.Role.MIRROR:
				found = true
		assert_true(found, "%s has a mirror" % town)
		room.free()


func test_old_looks_get_the_details_every_hero_had() -> void:
	var old: Dictionary = {"head": "cowl", "style": "ponytail", "cloth": 5, "hair": 3, "skin": 4, "eyes": 5}
	var look: Dictionary = Looks.sanitize(old)
	for key: String in old:
		assert_eq(look[key], old[key], key + " stays")
	assert_eq(look["marks"], "kite", "the diamond every hero wore before")
	assert_eq(look["accessory"], "none")
	assert_eq(look["pattern"], "plain")
	assert_eq(look["glow"], 0)
	var odd: Dictionary = Looks.sanitize({"marks": "nope", "accessory": 7, "pattern": "", "glow": 99, "mark_color": -3})
	assert_eq(odd["marks"], "kite")
	assert_eq(odd["accessory"], "none")
	assert_eq(odd["pattern"], "plain")
	assert_eq(odd["glow"], Looks.GLOWS.size() - 1)
	assert_eq(odd["mark_color"], 0)


func test_every_marking_and_accessory_has_art() -> void:
	for marks: StringName in Looks.MARKS:
		var path: String = Looks.marks_path(marks)
		assert_true(marks == &"none" or ResourceLoader.exists(path), "marking art: " + String(marks))
	for accessory: StringName in Looks.ACCESSORIES:
		var path: String = Looks.accessory_path(accessory)
		assert_true(accessory == &"none" or ResourceLoader.exists(path), "accessory art: " + String(accessory))
	for job: StringName in [&"wanderer", &"blade", &"wind", &"thief", &"ink"]:
		assert_true(ResourceLoader.exists("res://assets/sprites/hero_body_%s/hero_body_%s_pattern.png" % [job, job]), "pattern sheet: " + job)


func test_the_picker_steps_through_details() -> void:
	var picker := LookPicker.new()
	add_child_autofree(picker)
	await get_tree().process_frame
	picker.show_tab(1)
	assert_eq(picker.current_tab(), 1)
	picker._step("glow", LookPicker.glow_options(), -1)
	assert_eq(picker.get_look()["glow"], Looks.GLOWS.size() - 1, "eye glow wraps round")
	picker._step("marks", Looks.MARKS, 1)
	assert_eq(picker.get_look()["marks"], "none")
	picker._step("accessory", Looks.ACCESSORIES, 1)
	assert_eq(picker.get_look()["accessory"], "horns")
