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
