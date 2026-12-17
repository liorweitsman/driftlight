extends GutTest
## The dark bushes of each backdrop's Foreground layer stay behind the terrain and fixed to the world
## vertically, on every map (they used to cover cliff faces and bob with the camera).


func _effective_z(node: CanvasItem) -> int:
	var z: int = node.z_index
	var parent: Node = node.get_parent()
	while node.z_as_relative and parent is CanvasItem:
		node = parent as CanvasItem
		z += node.z_index
		parent = node.get_parent()
	return z


func test_every_map_keeps_its_bushes_behind_the_terrain() -> void:
	var checked: int = 0
	for map: Dictionary in WorldAtlas.all_maps():
		var room: Room = load(map["path"]).instantiate()
		var tiles: TileMapLayer = room.get_node("Tiles")
		for node: Node in room.find_children("Foreground", "Parallax2D", true, false):
			var layer: Parallax2D = node as Parallax2D
			var name: String = String(map["path"]).get_file()
			assert_lt(_effective_z(layer), _effective_z(tiles), "%s: behind the ground" % name)
			assert_eq(layer.scroll_scale.y, 1.0, "%s: fixed to the world vertically" % name)
			var bushes: Sprite2D = layer.get_child(0) as Sprite2D
			assert_true(bushes.region_enabled, "%s: only the plant row (no hanging vines)" % name)
			checked += 1
		room.free()
	assert_gt(checked, 40, "every map with a backdrop is checked")


func test_the_ground_line_is_the_middle_floor_height() -> void:
	var values: Array[int] = [10, 4, 10, 10, 2]
	assert_eq(Room.middle_value(values), 10)
	var even: Array[int] = [3, 7]
	assert_eq(Room.middle_value(even), 3)
	var none: Array[int] = []
	assert_eq(Room.middle_value(none), 0)


## Hills, bushes and mist just behind the terrain used to scroll up and down at a fraction of the camera,
## so they jumped with the hero. Anchored, they move with the world and still sit where they were painted.
func test_ground_layers_move_with_the_world() -> void:
	var painted_offset := Vector2(0, -40)
	var painted_scroll := Vector2(0.6, 0.24)
	var screen_offset: float = 300.0
	var before: float = painted_offset.y + screen_offset * (1.0 - painted_scroll.y)
	var anchored: Vector2 = World.anchored_offset(painted_offset, painted_scroll, screen_offset)
	assert_almost_eq(anchored.y, before, 0.001, "same place when the hero stands on the ground")
	assert_eq(anchored.x, painted_offset.x, "sideways parallax kept")
	var world: World = load("res://scenes/levels/world.tscn").instantiate()
	assert_true(world.ground_layers.has(&"Foliage"), "dark grass and bushes")
	assert_true(world.ground_layers.has(&"MidIslands"), "dark rocks and hills")
	assert_true(world.ground_layers.has(&"Fog"))
	world.free()
