extends "res://tools/shots/ui_shots.gd"
## Pictures of the item hover cards for docs/ui/<folder>/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/tooltip_shots.tscn -- tooltips
## Hovers a bag item (compared with the worn piece), a worn piece, a quick-bar potion, a shop row
## and a drop on the ground. It plays as a made-up Thief: back up user:// first.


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
