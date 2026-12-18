extends GutTest
## The minimap: every map draws (ground, planks), shows its doorways and townspeople, hides secrets,
## and maps the hero's position inside the room.


func test_every_map_has_a_minimap_with_its_doorways() -> void:
	var checked: int = 0
	for map: Dictionary in WorldAtlas.all_maps():
		var room: Room = load(map["path"]).instantiate()
		add_child(room)
		var minimap := Minimap.new()
		minimap.size = Vector2(380, 200)
		add_child(minimap)
		minimap.show_room(room, null)
		var name: String = String(map["path"]).get_file()
		var kinds: Array = minimap._markers.map(func(m: Array) -> StringName: return m[0])
		assert_true(&"portal" in kinds or &"door" in kinds, "%s: its doorways are on the map" % name)
		var image: Image = Minimap.terrain_image(room, Color.RED, Color.BLUE)
		var used: Rect2i = room.tiles.get_used_rect()
		assert_eq(image.get_size(), used.size, name)
		assert_eq(image.get_pixel(0, used.size.y - 1), Color.RED, "%s: the bottom row is ground" % name)
		minimap.free()
		room.free()
		checked += 1
	assert_gt(checked, 40)


func test_towns_show_shops_and_people() -> void:
	var room: Room = load("res://scenes/levels/windward_isles/windlight.tscn").instantiate()
	add_child(room)
	var minimap := Minimap.new()
	add_child(minimap)
	minimap.show_room(room, null)
	var kinds: Array = minimap._markers.map(func(m: Array) -> StringName: return m[0])
	assert_true(&"shop" in kinds)
	assert_true(&"npc" in kinds)
	minimap.free()
	room.free()


func test_positions_map_to_tiles() -> void:
	var room: Room = load("res://scenes/levels/windward_isles/windlight.tscn").instantiate()
	add_child(room)
	var minimap := Minimap.new()
	add_child(minimap)
	minimap.show_room(room, null)
	var used: Rect2i = room.tiles.get_used_rect()
	var cell := Vector2i(used.position.x + 3, used.position.y + 2)
	var centre: Vector2 = room.tiles.to_global(room.tiles.map_to_local(cell))
	assert_almost_eq(minimap.to_cell(centre), Vector2(3.5, 2.5), Vector2(0.01, 0.01))
	minimap.free()
	room.free()
