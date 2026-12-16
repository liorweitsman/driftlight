extends SceneTree
func _initialize() -> void:
	for name: String in ["shoals_02_frayed_bridge", "shoals_06_severed_span", "shoals_04_wind_hollow"]:
		var room: Node = load("res://scenes/levels/rope_shoals/%s.tscn" % name).instantiate()
		var tiles: TileMapLayer = room.get_node("Tiles")
		var used: Rect2i = tiles.get_used_rect()
		print(name, " ", used)
		for y: int in range(used.position.y, used.end.y):
			var line: String = "%2d " % y
			for x: int in range(used.position.x, used.end.x):
				var d: TileData = tiles.get_cell_tile_data(Vector2i(x, y))
				if d == null:
					line += "."
				elif d.get_collision_polygons_count(0) > 0:
					line += "#" if not d.is_collision_polygon_one_way(0, 0) else "="
				else:
					line += "-"
			print(line)
		for h: Node in room.find_children("*", "Area2D", true, false):
			if h.get("is_hazard"):
				print("hazard ", h.name, " at ", (h as Node2D).position, " shape ", (h.get_node("CollisionShape2D") as CollisionShape2D).shape.get_rect())
		for r: Node in room.find_children("*", "", true, false):
			if r.get_script() != null and str(r.get_script().resource_path).ends_with("rope.gd"):
				print("rope ", r.name, " ", (r as Node2D).position)
		room.free()
	quit()
