extends Node
## Takes pictures of the whole UI for docs/ui/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/ui_shots.tscn -- <folder> [phone]
## <folder> is under res://docs/ui/ (e.g. "after"). With "phone" it shoots the phone layout instead
## (run it with a phone-shaped --resolution such as 2340x1080).
## With "quests" it only shoots the quest screens: tracker, ready notice, log, world map, minimap markers.
## With "keys" it only shoots the keyboard Key Bindings window and each class's Skills window (passives, buffs).
## With "items" it only shoots the item screens: hover cards against worn gear, the equipment window,
## scrolls dragged onto gear (success and fail) and dropping items from the bag.
## With "services" it only shoots the shop services (shop list, a stitched-out bag, the Lantern Wisp).
## It writes a mid-game Thief into all four character slots: back up user:// first if you care.

const TOWN: String = "res://scenes/levels/windward_isles/windlight.tscn"
const FIELD: String = "res://scenes/levels/windlight_meadows/meadow_07_gullwing_heights.tscn"
const HERO_LEVEL: int = 34

var folder: String = "after"
var phone: bool = false
var world: World
var hud: Hud


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if args.size() > 0:
		folder = args[0]
	phone = "phone" in args
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://docs/ui/" + folder))
	_run.call_deferred()


func _f(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame


func _shot(file: String) -> void:
	await _f(25)  # let open animations finish
	await RenderingServer.frame_post_draw
	var path: String = "res://docs/ui/%s/%s.png" % [folder, file]
	get_tree().root.get_texture().get_image().save_png(path)
	print("saved ", path)


## Best gear this hero can wear, per slot.
func _best_gear() -> Array[ItemData]:
	var best: Dictionary = {}
	for file: String in DirAccess.get_files_at("res://data/items/"):
		var item: ItemData = load("res://data/items/" + file.trim_suffix(".remap")) as ItemData
		if item == null or item.slot == ItemData.Slot.NONE:
			continue
		if ItemData.wear_problem(item, HERO_LEVEL, &"thief") != "":
			continue
		var have: ItemData = best.get(item.slot)
		if have == null or item.required_level > have.required_level or (item.required_level == have.required_level and item.rarity > have.rarity):
			best[item.slot] = item
	var out: Array[ItemData] = []
	out.assign(best.values())
	return out


func _make_hero() -> void:
	GameState.reset()
	GameState.character_name = "Mira"
	GameState.job = &"thief"
	GameState.job_path = &"dusk_runner"
	GameState.level = HERO_LEVEL
	GameState.embers = 48250
	GameState.look = Looks.sanitize({})
	GameState.add_xp(GameState.xp_to_next(HERO_LEVEL) * 6 / 10)
	for item: ItemData in _best_gear():
		GameState.give_item(item)
		GameState.equip(item.id)
	for id: StringName in [&"cinderheart_stars", &"date_cake", &"scroll_weapon_10", &"scroll_shoes_60",
			&"spineguard_bracers", &"heatwave_striders", &"sandsea_crown"]:
		var item: ItemData = ItemData.find(id)
		if item != null:
			GameState.give_item(item, 5 if item.slot == ItemData.Slot.NONE else 1)
	GameState.skill_points = GameState.skill_points_per_level * (1 + HERO_LEVEL - Jobs.ADVANCE_LEVEL)
	for skill_id: StringName in Jobs.learnable(&"thief", &"dusk_runner"):
		for i: int in 3:
			GameState.add_skill_point(skill_id)
	GameState.auto_assign()
	var taken: int = 0
	for quest: QuestData in QuestData.all():
		if taken < 4 and GameState.can_take_quest(quest) and GameState.accept_quest(quest.id):
			taken += 1
	for map: Dictionary in WorldAtlas.all_maps():
		GameState.mark_visited(map["path"])
	for i: int in 40:
		GameState.record(&"kills")


func _rng(seed_value: int) -> RandomNumberGenerator:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	return rng


func _run() -> void:
	_make_hero()
	for slot: int in range(1, GameState.SLOT_COUNT + 1):
		GameState.slot = slot
		if slot == 2:
			GameState.character_name = "Bram"
			GameState.job = &"blade"
			GameState.job_path = &""
			GameState.level = 12
			GameState.look = Looks.random_look(_rng(2))
			GameState.equipped.clear()  # a beginner in plain clothes
		elif slot == 3:
			GameState.character_name = "Suri"
			GameState.job = &"ink"
			GameState.level = 41
			GameState.look = Looks.random_look(_rng(3))
			GameState.equipped.clear()
			GameState.equipped_bonus.clear()
			GameState.equipped_extra.clear()
		if slot < 4:
			GameState.save_game()
		else:
			GameState.delete_save()
	_make_hero()
	GameState.slot = 1
	if "services" in OS.get_cmdline_user_args():
		await _service_screens()
		get_tree().quit()
		return
	if "quests" in OS.get_cmdline_user_args():
		await _quest_screens()
		get_tree().quit()
		return
	if "items" in OS.get_cmdline_user_args():
		await _item_screens()
		get_tree().quit()
		return
	if "keys" in OS.get_cmdline_user_args():
		await _key_screens()
		get_tree().quit()
		return
	if not phone:
		await _start_screens()
	await _world_screens()
	get_tree().quit()


func _start_screens() -> void:
	var start: Node = (load("res://scenes/ui/start_screen.tscn") as PackedScene).instantiate()
	add_child(start)
	await _f(30)
	await _shot("start_screen")
	start.open_creation(4)
	await _f(10)
	await _shot("character_creation")
	start.queue_free()
	await _f(5)


func _world_screens() -> void:
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	world._load_room(TOWN)
	await _f(5)
	world._place_player(Vector2(700, 300))
	if phone:
		hud.touch_controls.force_show = true
		hud.set_touch_layout(true)
	await _f(60)
	var p: String = "phone_" if phone else ""
	await _shot(p + "hud_town")
	if phone:
		hud.touch_controls.toggle_menu()
		await _shot("phone_menu")
		hud.touch_controls.toggle_menu()
		await _f(5)
	var windows: Array[Array] = [[&"inventory", "items"], [&"equipment", "gear"], [&"stats", "stats"],
		[&"skills", "skills"], [&"map", "map"], [&"quests", "quests"], [&"journal", "journal"], [&"keys", "keys"]]
	if phone:
		windows = [[&"inventory", "items"], [&"skills", "skills"], [&"stats", "stats"]]
	for entry: Array in windows:
		hud.open_from_menu(entry[0])
		await _shot(p + "window_" + entry[1])
		hud.open_from_menu(entry[0])
		await _f(20)
	if phone:
		return
	get_tree().call_group("pause_menu", "toggle")
	await _shot("menu")
	get_tree().call_group("pause_menu", "toggle")
	await _f(10)
	hud.shop_window.open_shop("Hollis", [&"date_cake", &"cinderheart_stars", &"scroll_weapon_10", &"heatwave_striders",
		&"spineguard_bracers"] as Array[StringName])
	await _shot("window_shop")
	hud.shop_window.close()
	var npc: Npc = _find_npc(world.current_room)
	if npc != null:
		hud.open_dialogue(npc)
		await _shot("window_dialogue")
		hud.dialogue_window.close()
	world._load_room(FIELD)
	await _f(5)
	world._place_player(Vector2(1700, 700))
	await _f(60)
	await _shot("hud_field")


func _find_npc(node: Node) -> Npc:
	for child: Node in node.get_children():
		if child is Npc and (child as Npc).role == Npc.Role.TALK:
			return child
		var found: Npc = _find_npc(child)
		if found != null:
			return found
	return null


## The shop services: what a shop sells besides its own stock, a Use tab grown to 40 slots, and the
## Lantern Wisp gathering dropped items beside the hero.
func _service_screens() -> void:
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	world._load_room(FIELD)
	await _f(5)
	world._place_player(world.current_room.get_player_start())
	await _f(60)
	GameState.embers = 1250000
	hud.shop_window.open_shop("Hollis", [] as Array[StringName])
	await _shot("services_shop")
	hud.shop_window.close()
	await _f(20)
	GameState.inventory.expand(ItemData.Kind.USE)
	GameState.inventory.expand(ItemData.Kind.USE)
	for item_id: StringName in [&"kelp_tonic", &"date_cake", &"scroll_weapon_60", &"cinderheart_stars"]:
		GameState.give_item(ItemData.find(item_id), 5)
	for item_id: StringName in GameState.SERVICE_ITEMS:
		GameState.give_item(ItemData.find(item_id), 1)
	hud.open_from_menu(&"inventory")
	hud.inventory_window._show_tab(ItemData.Kind.USE)
	await _shot("services_bag_40_slots")
	hud.open_from_menu(&"inventory")
	await _f(20)
	GameState.pet = &"lantern_wisp"
	GameState.pet_changed.emit()
	var at: Vector2 = world.player.global_position
	for i: int in 4:
		var drop: ItemDrop = ItemDrop.spawn(world.current_room, at + Vector2(50 + i * 22, -6),
			ItemData.find([&"kelp_tonic", &"scroll_coat_60", &"date_cake", &"ember_stars"][i]), 1)
		drop.set_age(0.0)
	await _f(50)
	await _shot("services_wisp_gathering")


## The keyboard Key Bindings window with skills and items on keys, then every class's skills (1st job and
## 2nd job tabs) with its passives and buffs learned.
func _key_screens() -> void:
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	world._load_room(TOWN)
	await _f(5)
	world._place_player(Vector2(700, 300))
	await _f(40)
	for job: StringName in Jobs.choosable():
		GameState.job = job
		GameState.job_path = Jobs.paths_of(job)[0]
		GameState.skill_ranks.clear()
		for skill_id: StringName in Jobs.learnable(job, GameState.job_path):
			var skill: SkillData = SkillData.find(skill_id)
			if skill != null and GameState.level >= skill.unlock_level:
				GameState.skill_ranks[skill_id] = mini(5, skill.max_rank)
		GameState.skills_changed.emit()
		hud.open_from_menu(&"skills")
		hud.skills_window.show_tab(0)
		await _shot("skills_%s_1st_job" % job)
		hud.skills_window.show_tab(1)
		await _shot("skills_%s_2nd_job" % job)
		hud.open_from_menu(&"skills")
		await _f(20)
	GameState.job = &"thief"
	GameState.job_path = &"dusk_runner"
	GameState.skill_ranks.clear()
	for skill_id: StringName in Jobs.learnable(&"thief", &"dusk_runner"):
		GameState.skill_ranks[skill_id] = 5
	GameState.key_slots.clear()
	for entry: Array in [[KEY_R, &"twin_fang"], [KEY_T, &"dagger_fan"], [KEY_F, &"nightcut_flurry"],
			[KEY_Y, &"smoke_veil"], [KEY_V, &"kelp_tonic"], [KEY_B, &"skyberry_juice"]]:
		GameState.key_slots[entry[0]] = entry[1]
	GameState.skills_changed.emit()
	hud.open_from_menu(&"keys")
	await _shot("keys_keyboard_actions")
	hud.keys_window._show_shelf(1)
	await _shot("keys_keyboard_skills")
	hud.keys_window._show_shelf(2)
	await _shot("keys_keyboard_items")
	hud.open_from_menu(&"keys")


## Quests in three states (half done, ready to hand in, collecting) for the quest screens.
func _quest_screens() -> void:
	GameState.quests.clear()
	for quest_id: StringName in [&"corran_test", &"corran_gusts", &"mira_dust"]:
		GameState.quests[quest_id] = {"state": GameState.QUEST_ACTIVE, "kills": 0}
	GameState.quests[&"corran_test"]["kills"] = 12
	GameState.quests[&"corran_gusts"]["kills"] = 9
	GameState.inventory.add(ItemData.find(&"hush_dust"), 4)
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	world._load_room(FIELD)
	await _f(5)
	world._place_player(world.current_room.get_player_start())
	await _f(60)
	await _shot("quests_field_tracker")
	GameState.record_kill(&"gustling")  # the 10th: ready to hand in
	await _f(12)
	await _shot("quests_ready_notice")
	hud.open_from_menu(&"quests")
	await _shot("quests_log")
	hud.open_from_menu(&"quests")
	await _f(20)
	hud.open_from_menu(&"map")
	await _shot("quests_world_map")
	hud.open_from_menu(&"map")
	await _f(20)
	world._load_room(TOWN)
	await _f(5)
	world._place_player(Vector2(700, 300))
	await _f(60)
	await _shot("quests_town_minimap")


## Item screens: a bag piece's hover card against the worn one, a worn piece's card in the
## Equipment window, and (when the game has them) scrolls dragged onto gear and dropping items.
func _item_screens() -> void:
	GameState.equipped_extra[ItemData.Slot.WEAPON] = {"scroll": {&"attack": 6, &"dex": 2}, "used": 3, "wins": 2}
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	world._load_room(TOWN)
	await _f(5)
	world._place_player(Vector2(700, 300))
	await _f(60)
	for item_id: StringName in [&"scroll_weapon_60", &"scroll_weapon_10", &"kelp_tonic"]:
		GameState.give_item(ItemData.find(item_id), 12)
	var weapon: ItemData = ItemData.find(GameState.equipped.get(ItemData.Slot.WEAPON, &""))
	var rival: ItemData = null
	for file: String in DirAccess.get_files_at("res://data/items/"):
		var item: ItemData = load("res://data/items/" + file.trim_suffix(".remap")) as ItemData
		if item != null and item.slot == ItemData.Slot.WEAPON and item != weapon and &"thief" in item.jobs \
				and absi(item.required_level - HERO_LEVEL) <= 8:
			rival = item
			break
	if rival != null:
		GameState.give_item(rival)
	hud.open_from_menu(&"inventory")
	hud.inventory_window._show_tab(ItemData.Kind.EQUIP)
	await _f(20)
	var bag_slot: ItemSlot = _bag_slot_of(rival.id if rival != null else &"")
	if bag_slot != null:
		await _hover_control(bag_slot)
		await _f(30)
		await _shot("items_card_vs_worn")
	hud.open_from_menu(&"equipment")
	await _f(20)
	var worn_slot: Control = _equipment_slot(ItemData.Slot.WEAPON)
	if worn_slot != null:
		await _hover_control(worn_slot)
		await _f(30)
		await _shot("items_equipment_card")
	hud.open_from_menu(&"equipment")
	await _f(20)
	hud.inventory_window._show_tab(ItemData.Kind.USE)
	var scroll_slot: ItemSlot = _bag_slot_of(&"scroll_weapon_60")
	if scroll_slot != null:
		hud.inventory_window._on_slot_selected(scroll_slot)
		await _hover_control(scroll_slot)
		await _f(30)
		await _shot("items_scroll_in_bag")
	if "items_before" not in folder:
		await _item_screens_after(rival)


func _bag_slot_of(item_id: StringName) -> ItemSlot:
	for node: Node in hud.inventory_window.find_children("*", "ItemSlot", true, false):
		var slot: ItemSlot = node as ItemSlot
		if slot.item_id() == item_id and item_id != &"":
			return slot
	return null


func _equipment_slot(slot: int) -> Control:
	var slots: Variant = hud.equipment_window.get(&"_slots")
	if slots is Dictionary and (slots as Dictionary).has(slot):
		return slots[slot]
	if slots is Array and slot < (slots as Array).size():
		return slots[slot]
	return null


func _hover_control(control: Control) -> void:
	var at: Vector2 = control.get_global_transform_with_canvas() * (control.size * 0.5)
	var motion := InputEventMouseMotion.new()
	motion.position = at
	motion.global_position = at
	get_viewport().warp_mouse(at)
	get_viewport().push_input(motion)
	await _f(5)


## After pictures: a scroll dragged over a piece, a success and a failure, the right-click menu,
## the "how many" box for a stack, the "are you sure" box for a rare piece, and the items on the ground.
func _item_screens_after(rival: ItemData) -> void:
	var window: InventoryWindow = hud.inventory_window
	var scroll_slot: ItemSlot = _bag_slot_of(&"scroll_weapon_60")
	var preview := TextureRect.new()
	preview.texture = ItemData.find(&"scroll_weapon_60").icon
	preview.size = Vector2(68, 68)
	preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	preview.position = Vector2(-34, -34)
	var holder := Control.new()
	holder.add_child(preview)
	holder.scale = scroll_slot.get_global_transform_with_canvas().get_scale()
	scroll_slot.force_drag({"item_id": &"scroll_weapon_60", "kind": ItemData.Kind.USE, "index": scroll_slot.index}, holder)
	window._show_tab(ItemData.Kind.EQUIP)
	await _f(10)
	var target: ItemSlot = _bag_slot_of(rival.id)
	await _hover_control(target)
	await _f(20)
	await _shot("items_scroll_dragging")
	var release := InputEventMouseButton.new()
	release.button_index = MOUSE_BUTTON_RIGHT
	release.pressed = false
	get_viewport().push_input(release)
	get_viewport().gui_cancel_drag()
	await _f(10)
	await _mouse_away()
	for result: Array in [[1, "items_scroll_success"], [100, "items_scroll_fail"]]:
		var outcome: Dictionary = GameState.use_scroll_on(&"scroll_weapon_60", ItemData.Kind.EQUIP, target.index, result[0])
		hud.show_message(outcome["message"], 2.5)
		ScrollBurst.play(target, outcome["worked"])
		await get_tree().create_timer(0.3 if outcome["worked"] else 0.4).timeout
		await RenderingServer.frame_post_draw
		get_tree().root.get_texture().get_image().save_png("res://docs/ui/%s/%s.png" % [folder, result[1]])
		print("saved ", result[1])
		await _f(60)
	await _hover_control(target)
	await _f(30)
	await _shot("items_card_after_scrolls")
	window._show_tab(ItemData.Kind.USE)
	await _f(5)
	var tonic: ItemSlot = _bag_slot_of(&"kelp_tonic")
	window._on_slot_selected(tonic)
	window._on_slot_menu(tonic)
	await _mouse_away()
	await _shot("items_right_click_menu")
	window.ask_drop(ItemData.Kind.USE, tonic.index)
	window.drop_dialog._set_count(5)
	await _shot("items_drop_how_many")
	window.drop_dialog._agree()
	await _f(10)
	var rare: ItemData = null
	for file: String in DirAccess.get_files_at("res://data/items/"):
		var item: ItemData = load("res://data/items/" + file.trim_suffix(".remap")) as ItemData
		if item != null and item.is_gear() and item.rarity == ItemData.Rarity.EPIC and &"thief" in item.jobs:
			rare = item
			break
	if rare != null:
		GameState.inventory.add(rare, 1, {})
		window._show_tab(ItemData.Kind.EQUIP)
		await _f(5)
		window.ask_drop(ItemData.Kind.EQUIP, _bag_slot_of(rare.id).index)
		await _shot("items_drop_are_you_sure")
		window.drop_dialog._agree()
	hud.open_from_menu(&"inventory")
	await _f(80)
	await _shot("items_dropped_on_ground")


## Moves the mouse off every window so no hover card covers what is shot.
func _mouse_away() -> void:
	var away := InputEventMouseMotion.new()
	away.position = Vector2(300, 760)
	away.global_position = away.position
	get_viewport().warp_mouse(away.position)
	get_viewport().push_input(away)
	await _f(5)
