extends GutTest
## Worn gear: every piece of equipment is drawn on the hero (WornGear, PellLook), for every class,
## in every frame, and on the character-slot portraits.


func _gear_ids() -> Array[StringName]:
	var out: Array[StringName] = []
	for path: String in DirAccess.get_files_at("res://data/items"):
		var item: ItemData = load("res://data/items/" + path.trim_suffix(".remap")) as ItemData
		if item != null and item.slot != ItemData.Slot.NONE:
			out.append(item.id)
	return out


func test_every_piece_of_gear_has_a_worn_drawing() -> void:
	var ids: Array[StringName] = _gear_ids()
	assert_gt(ids.size(), 100)
	for id: StringName in ids:
		assert_true(WornGear.has_piece(id), "%s is drawn on the hero" % id)


func test_every_class_has_every_mount_in_every_frame() -> void:
	var frames: int = 0
	for animation: Array in WornGear.data()["animations"].values():
		frames += animation.size()
	for job: StringName in Jobs.INFO:
		for slot: int in WornGear.SLOT_MOUNTS:
			var mount: StringName = WornGear.SLOT_MOUNTS[slot][0]
			assert_true(WornGear.has_mount(job, mount), "%s has a %s mount" % [job, mount])
			assert_eq(WornGear.data()["classes"][String(job)]["mounts"][String(mount)].size(), frames)
	assert_true(WornGear.has_mount(&"thief", &"weapon_back"), "Thieves hold a second dagger")
	assert_false(WornGear.has_mount(&"blade", &"weapon_back"))


func test_climbing_shows_the_back_with_the_weapon_slung() -> void:
	var climb: int = WornGear.sheet_frame(&"climb", 0)
	assert_true(WornGear.from_behind(&"blade", climb), "climbing is seen from behind")
	assert_false(WornGear.from_behind(&"blade", WornGear.sheet_frame(&"run", 0)))
	assert_true(WornGear.shows_mount(&"blade", &"weapon", climb), "the weapon stays on, slung on the back")
	assert_false(WornGear.shows_mount(&"thief", &"weapon_back", climb), "the second dagger is tucked away")
	assert_true(WornGear.shows_mount(&"thief", &"weapon_back", WornGear.sheet_frame(&"attack", 1)))


func test_worn_gear_replaces_the_class_kit_and_follows_the_frame() -> void:
	var sprite := AnimatedSprite2D.new()
	sprite.sprite_frames = load(Looks.body_path(&"blade"))
	var dresser := PellLook.new()
	dresser.follow_game_state = false
	dresser.job = &"blade"
	sprite.add_child(dresser)
	add_child_autofree(sprite)
	await wait_process_frames(2)
	var kit_weapon: AnimatedSprite2D = sprite.get_node("Weapon")
	var helm: AnimatedSprite2D = sprite.get_node("Helm")
	var hat: Sprite2D = sprite.get_node("WornHat")
	var weapon: Sprite2D = sprite.get_node("WornWeapon")
	assert_true(kit_weapon.visible, "with no weapon the Warrior holds the class's own blade")
	assert_true(helm.visible)
	assert_false(hat.visible)
	dresser.dress(&"blade", Looks.default_look(), {ItemData.Slot.WEAPON: &"anchor_broadsword",
		ItemData.Slot.HAT: &"acorn_helm", ItemData.Slot.SHOES: &"kelp_boots"})
	assert_false(kit_weapon.visible, "the equipped weapon replaces the class's own")
	assert_false(helm.visible, "a hat replaces the class's helm")
	assert_true(hat.visible)
	assert_true(weapon.visible)
	assert_true((sprite.get_node("WornShoeBack") as Sprite2D).visible)
	assert_true((sprite.get_node("WornShoeFront") as Sprite2D).visible)
	assert_false((sprite.get_node("WornCoat") as Sprite2D).visible, "nothing in the coat slot")
	var standing: Transform2D = weapon.transform
	sprite.play(&"attack")
	sprite.frame = 1
	assert_ne(weapon.transform, standing, "the weapon moves with the arm")
	var held: Transform2D = weapon.transform
	sprite.play(&"climb")
	assert_true(weapon.visible, "slung on the back while climbing")
	assert_ne(weapon.transform, held)
	assert_true(hat.visible)


func test_slot_summaries_show_saved_gear_and_skip_unknown_items() -> void:
	var path: String = "user://test_worn_slot.json"
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify({"job": "thief", "equipped": {"Weapon": "sandviper_kris", "Hat": "no_such_hat",
		"Coat": "kelp_boots"}}))
	file.close()
	var summary: Dictionary = GameState.slot_summary(1, path)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	assert_eq(summary["equipped"], {ItemData.Slot.WEAPON: &"sandviper_kris"})


func test_old_saves_without_gear_still_have_portraits() -> void:
	var path: String = "user://test_worn_slot_old.json"
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify({"job": "wind", "name": "Old"}))
	file.close()
	var summary: Dictionary = GameState.slot_summary(1, path)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	assert_eq(summary["equipped"], {})
	var portrait := HeroPortrait.new()
	portrait.size = Vector2(200, 250)
	add_child_autofree(portrait)
	portrait.dress(summary["job"], summary["look"], summary["equipped"])
	await wait_process_frames(2)
	assert_true(portrait.get_child_count() > 0)


func test_top_gear_is_drawn_grander_than_starter_gear() -> void:
	for id: StringName in _gear_ids():
		var item: ItemData = ItemData.find(id)
		if item.required_level >= 50:
			assert_gte(WornGear.tier(id), 2, "%s (Lv %d) looks like a top piece" % [id, item.required_level])
		if item.required_level <= 10 and item.rarity <= ItemData.Rarity.UNCOMMON:
			assert_eq(WornGear.tier(id), 0, "%s stays humble" % id)
		if item.rarity >= ItemData.Rarity.EPIC or item.required_level >= 50:
			assert_gt(WornGear.sparkle_amount(id), 0, "%s sparkles when worn" % id)
	assert_gt(WornGear.sparkle_amount(&"frostpeak_tiara"), WornGear.sparkle_amount(&"knit_beanie"))
	assert_eq(WornGear.sparkle_amount(&"driftwood_sword"), 0)


func test_worn_top_pieces_sparkle() -> void:
	var sprite := AnimatedSprite2D.new()
	sprite.sprite_frames = load(Looks.body_path(&"ink"))
	var dresser := PellLook.new()
	dresser.follow_game_state = false
	dresser.job = &"ink"
	dresser.equipped = {ItemData.Slot.HAT: &"frostpeak_tiara", ItemData.Slot.WEAPON: &"reed_brush"}
	sprite.add_child(dresser)
	add_child_autofree(sprite)
	await wait_process_frames(2)
	var hat_sparkles: CPUParticles2D = sprite.get_node("WornHat").get_node_or_null(^"Sparkles")
	assert_not_null(hat_sparkles)
	assert_true(hat_sparkles != null and hat_sparkles.emitting)
	assert_null(sprite.get_node("WornWeapon").get_node_or_null(^"Sparkles"), "a starter brush doesn't sparkle")
