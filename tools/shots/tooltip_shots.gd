extends "res://tools/shots/ui_shots.gd"
## Pictures of the item hover cards for docs/ui/<folder>/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/tooltip_shots.tscn -- tooltips
## Hovers a bag item (compared with the worn piece), a worn piece, a quick-bar potion, a shop row
## and a drop on the ground. It plays as a made-up Thief: back up user:// first.
## With `-- <folder> quality` it shoots quality tiers: drops on the ground with pickup lines, bag slots
## and a worn piece (quality_*.jpg).
## With `-- <folder> skills` it shoots the Skills window's tabs (skills_*.jpg).
## With `-- <folder> text <tag>` it shoots plain text tips instead (a stat, a skill, a menu button,
## a bag item) as text_<tag>_*.jpg: run it once per --resolution to check every screen size.


func _run() -> void:
	_make_hero()
	GameState.autosave_enabled = false
	GameState.set_quick_slot(0, &"date_cake")
	world = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	hud = world._hud
	world._load_room(TOWN)
	await _f(5)
	world._place_player(Vector2(700, 300))
	await _f(60)
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if args.size() >= 2 and args[1] == "quality":
		await _quality_tiers()
		get_tree().quit()
		return
	if args.size() >= 2 and args[1] == "skills":
		await _skills_tabs()
		get_tree().quit()
		return
	if args.size() >= 3 and args[1] == "text":
		await _text_tips(args[2])
		get_tree().quit()
		return
	var inventory: InventoryWindow = hud.inventory_window
	hud.open_from_menu(&"inventory")
	inventory._show_tab(ItemData.Kind.EQUIP)
	await _f(25)
	await _hover(_bag_slot(inventory, &"heatwave_striders"))
	await _shot("tooltip_bag_compare")
	await _hover(_bag_slot(inventory, &"sandsea_crown"))
	await _shot("tooltip_bag_compare_hat")
	hud.open_from_menu(&"inventory")
	hud.open_from_menu(&"equipment")
	await _f(25)
	await _hover(hud.equipment_window._slots[ItemData.Slot.WEAPON])
	await _shot("tooltip_worn_weapon")
	hud.open_from_menu(&"equipment")
	await _f(20)
	await _hover(hud._quick_slots[0])
	await _shot("tooltip_quick_bar")
	hud.shop_window.open_shop("Hollis", [&"date_cake", &"cinderheart_stars", &"scroll_weapon_10", &"heatwave_striders",
		&"spineguard_bracers"] as Array[StringName])
	await _f(25)
	await _hover(_find_row(hud.shop_window, "Cinderheart"))
	await _shot("tooltip_shop_star")
	hud.shop_window.close()
	await _f(20)
	# Lay a rare sword on the grass in view (held in place: this picture is about the card).
	var ground: Vector2 = get_viewport().get_canvas_transform().affine_inverse() * Vector2(150, 208)
	var drop: ItemDrop = ItemDrop.spawn(world.current_room, ground, ItemData.find(&"aurora_blade"), 1)
	await _f(3)
	drop.set_physics_process(false)
	drop.global_position = ground
	await _f(60)
	var spot: Vector2 = get_viewport().get_canvas_transform() * (drop.global_position + Vector2(0, -6))
	_move_mouse(spot)
	await _f(10)
	await _shot("tooltip_drop")
	get_tree().quit()


func _text_tips(tag: String) -> void:
	hud.open_from_menu(&"stats")
	await _f(25)
	await _hover(_find_row(hud.stats_window, "Finesse"))
	await _save_jpg("text_%s_stat" % tag)
	hud.open_from_menu(&"stats")
	hud.open_from_menu(&"skills")
	await _f(25)
	var card: Control = null
	for node: Node in hud.skills_window.find_children("*", "Control", true, false):
		if node.has_meta(&"skill_id"):
			card = node
			break
	await _hover(card)
	await _save_jpg("text_%s_skill" % tag)
	hud.open_from_menu(&"skills")
	await _f(20)
	var button: Control = null
	for node: Node in hud.find_children("*", "Control", true, false):
		if node.has_meta(&"label") and (node as Control).is_visible_in_tree():
			button = node
	await _hover(button)
	await _save_jpg("text_%s_button" % tag)
	hud.open_from_menu(&"inventory")
	hud.inventory_window._show_tab(ItemData.Kind.EQUIP)
	await _f(25)
	await _hover(_bag_slot(hud.inventory_window, &"heatwave_striders"))
	await _save_jpg("text_%s_item" % tag)


## The Skills window: the 1st-job tab, the Mobility tab, and the counter of a low-level hero.
func _skills_tabs() -> void:
	hud.open_from_menu(&"skills")
	var window: SkillsWindow = hud.skills_window
	window.show_tab(0)
	await _save_jpg("skills_job_tab")
	window.show_tab(2)
	await _save_jpg("skills_mobility_tab")
	GameState.level = 8
	GameState.skill_points = 0
	window.show_tab(0)
	await _save_jpg("skills_low_level")


## Gear the hero can wear, of `rarity` (an ItemData.Rarity), lowest level first.
func _gear_of(rarity: int, count: int) -> Array[ItemData]:
	var out: Array[ItemData] = []
	for file: String in DirAccess.get_files_at(ItemData.FOLDER):
		if not file.ends_with(".tres"):
			continue
		var item: ItemData = ItemData.find(StringName(file.get_basename()))
		if item != null and item.is_gear() and item.rarity == rarity and (item.jobs.is_empty() or &"thief" in item.jobs):
			out.append(item)
	out.sort_custom(func(a: ItemData, b: ItemData) -> bool: return a.required_level < b.required_level)
	return out.slice(0, count)


## A roll with each of the item's bonuses at `share` of its best (1.0 = Superb), plus an extra line if `flawless`.
func _roll(item: ItemData, share: float, flawless: bool = false) -> Dictionary:
	var rolls: GearRolls = GearRolls.get_default()
	var out: Dictionary = {}
	for entry: Array in ItemData.BONUS_FIELDS:
		var base: int = item.gear_value(entry[0])
		if base > 0:
			out[entry[0]] = maxi(1, ceili(maxi(rolls.min_spread, roundi(base * rolls.spread)) * share))
	if flawless:
		for field: StringName in rolls.extra_fields:
			if item.gear_value(field) <= 0:
				out[field] = 2
				break
	return out


## Five drops in a row, one per tier, with their pickup lines; then the bag and the equipment window.
func _quality_tiers() -> void:
	# Common, Uncommon and Rare with ordinary rolls; an Uncommon with a Superb roll (shines Epic) and a
	# Common with a Flawless one (shines Legendary).
	var picks: Array = [
		[_gear_of(ItemData.Rarity.COMMON, 1)[0], 0.0],
		[_gear_of(ItemData.Rarity.UNCOMMON, 1)[0], 0.0],
		[_gear_of(ItemData.Rarity.RARE, 1)[0], 0.0],
		[_gear_of(ItemData.Rarity.UNCOMMON, 2)[1], 1.0],
		[_gear_of(ItemData.Rarity.COMMON, 2)[1], -1.0],
	]
	var drops: Array[ItemDrop] = []
	var at: Vector2 = get_viewport().get_canvas_transform().affine_inverse() * Vector2(150, 208)
	for i: int in picks.size():
		var item: ItemData = picks[i][0]
		var share: float = picks[i][1]
		# An ordinary roll ({attack: 0}) so the drop doesn't roll its own.
		var bonus: Dictionary = {&"attack": 0} if share == 0.0 else _roll(item, absf(share), share < 0.0)
		var drop: ItemDrop = (load(ItemDrop.SCENE_PATH) as PackedScene).instantiate()
		drop.item = item
		drop.bonus = bonus
		world.current_room.add_child(drop)
		drop.global_position = at + Vector2(i * 34.0, 0)
		drops.append(drop)
	await _f(30)
	hud.pickup_log_time = 60.0  # the shot runs slower than the game: keep the lines up
	for drop: ItemDrop in drops:
		drop.set_physics_process(false)
		hud.log_pickup(drop.item, 1, drop.bonus)
		GameState.inventory.add(drop.item, 1, drop.bonus)
		print("tier ", drop.item.id, " ", ItemData.RARITY_NAMES[drop.tier()], " ", drop.bonus)
	await _f(20)
	await _save_jpg("quality_pickups")
	_move_mouse(get_viewport().get_canvas_transform() * (drops[4].global_position + Vector2(0, -6)))
	await _f(10)
	await _save_jpg("quality_ground")
	hud.open_from_menu(&"inventory")
	hud.inventory_window._show_tab(ItemData.Kind.EQUIP)
	await _f(25)
	await _hover(_bag_slot(hud.inventory_window, drops[3].item.id))
	await _save_jpg("quality_bag")
	hud.open_from_menu(&"inventory")
	var weapon: ItemData = ItemData.find(GameState.equipped.get(ItemData.Slot.WEAPON, &""))
	GameState._set_worn_bonus(ItemData.Slot.WEAPON, _roll(weapon, 1.0))
	GameState.stats_changed.emit()
	hud.open_from_menu(&"equipment")
	await _f(25)
	await _hover(hud.equipment_window._slots[ItemData.Slot.WEAPON])
	await _save_jpg("quality_worn")


func _save_jpg(file: String) -> void:
	await _f(25)
	await RenderingServer.frame_post_draw
	var path: String = "res://docs/ui/%s/%s.jpg" % [folder, file]
	get_tree().root.get_texture().get_image().save_jpg(path, 0.88)
	print("saved ", path)


func _bag_slot(window: InventoryWindow, id: StringName) -> Control:
	for slot: ItemSlot in window._slots:
		if slot.item_id() == id:
			return slot
	return window._slots[0]


func _find_row(node: Node, text: String) -> Control:
	for child: Node in node.find_children("*", "Label", true, false):
		if (child as Label).text.contains(text):
			return child.get_parent() as Control
	return null


func _hover(control: Control) -> void:
	var rect: Rect2 = control.get_global_rect()
	_move_mouse(control.get_global_transform_with_canvas() * (control.size * Vector2(0.5, 0.5)))
	await _f(10)


func _move_mouse(at: Vector2) -> void:
	var motion := InputEventMouseMotion.new()
	motion.position = at
	motion.global_position = at
	get_viewport().warp_mouse(at)
	get_viewport().push_input(motion)
