extends GutTest
## No bottomless pits: every map has solid ground all along its bottom row, so the player can
## never fall out of the world, and nothing in a pit sends the player away. A long fall hurts
## instead (Player.fall_damage).


func _rooms() -> Array[String]:
	var paths: Array[String] = []
	for map: Dictionary in WorldAtlas.all_maps():
		paths.append(map["path"])
	return paths


func test_every_room_has_ground_all_along_the_bottom() -> void:
	var rooms: Array[String] = _rooms()
	assert_gt(rooms.size(), 40, "every map is checked")
	for path: String in rooms:
		var room: Node = load(path).instantiate()
		var tiles: TileMapLayer = room.get_node("Tiles")
		var used: Rect2i = tiles.get_used_rect()
		var holes: Array[int] = []
		for x: int in range(used.position.x, used.end.x):
			var data: TileData = tiles.get_cell_tile_data(Vector2i(x, used.end.y - 1))
			if data == null or data.get_collision_polygons_count(0) == 0 or data.is_collision_polygon_one_way(0, 0):
				holes.append(x)
		assert_true(holes.is_empty(), "%s: no floor under columns %s" % [path.get_file(), holes])
		room.free()


func test_no_hazard_sends_the_player_away_from_a_pit() -> void:
	for path: String in _rooms():
		var room: Node = load(path).instantiate()
		var bottom: float = (room as Room).get_node("Tiles").get_used_rect().end.y * 16.0
		for node: Node in room.find_children("*", "Area2D", true, false):
			if node is Hitbox and (node as Hitbox).is_hazard:
				assert_lt((node as Node2D).position.y, bottom - 32.0,
					"%s: %s sits in the bottom of the map like a kill zone" % [path.get_file(), node.name])
		room.free()


func test_falls_hurt_only_past_the_safe_height() -> void:
	assert_eq(Player.fall_damage(100.0, 200, 112.0, 4.0, 50.0), 0, "a short drop is free")
	assert_eq(Player.fall_damage(112.0, 200, 112.0, 4.0, 50.0), 0)
	assert_eq(Player.fall_damage(112.0 + 16.0 * 5, 200, 112.0, 4.0, 50.0), 40, "5 tiles past: 20% of 200")
	assert_eq(Player.fall_damage(5000.0, 200, 112.0, 4.0, 50.0), 100, "never more than half")
	assert_eq(Player.fall_damage(-50.0, 200, 112.0, 4.0, 50.0), 0, "going up is no fall")
