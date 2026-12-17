extends "res://tools/shots/ui_shots.gd"
## Pictures of the item hover cards for docs/ui/<folder>/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/tooltip_shots.tscn -- tooltips
## Hovers a bag item (compared with the worn piece), a worn piece, a quick-bar potion, a shop row
## and a drop on the ground. It plays as a made-up Thief: back up user:// first.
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
