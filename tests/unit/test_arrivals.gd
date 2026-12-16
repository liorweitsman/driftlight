extends GutTest
## Arriving in a room must be safe: no creature starts right where the player appears (it could knock
## them straight back through the doorway), and nobody arrives inside rock.

## Sideways and up/down distance (px) kept clear of creatures around every arrival point.
const CLEAR_X: float = 112.0
const CLEAR_Y: float = 64.0


func _room_paths() -> Array[String]:
	var out: Array[String] = []
	for map: Dictionary in WorldAtlas.all_maps():
		out.append(map["path"])
	return out


func _arrivals(room: Node) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for node: Node in room.find_children("*", "Area2D", true, false):
		if node is RoomExit:
			var exit: RoomExit = node
			var at: Vector2 = (exit.get_parent() as Node2D).position + exit.position + exit.arrival_offset
			out.append(at)
	return out


func test_no_creature_waits_by_a_doorway() -> void:
	for path: String in _room_paths():
		var room: Node = (load(path) as PackedScene).instantiate()
		var holder: Node2D = room.get_node_or_null("Enemies")
		if holder != null:
			for at: Vector2 in _arrivals(room):
				for enemy: Node in holder.get_children():
					var pos: Vector2 = holder.position + (enemy as Node2D).position
					assert_false(absf(pos.x - at.x) < CLEAR_X and absf(pos.y - at.y) < CLEAR_Y,
						"%s: %s starts %d px from an arrival point" % [path.get_file(), enemy.name, absf(pos.x - at.x)])
		room.free()


func test_nobody_arrives_inside_rock() -> void:
	for path: String in _room_paths():
		var room: Node = (load(path) as PackedScene).instantiate()
		var tiles: TileMapLayer = room.get_node("Tiles")
		for at: Vector2 in _arrivals(room):
			for lift: float in [6.0, 20.0]:
				var cell: Vector2i = tiles.local_to_map(at - Vector2(0, lift))
				var solid: bool = tiles.get_cell_source_id(cell) != -1 and not Room.is_plank(tiles.get_cell_atlas_coords(cell))
				assert_false(solid, "%s: arrival point %s is inside rock" % [path.get_file(), at])
		room.free()


func test_a_hit_never_knocks_you_through_a_doorway() -> void:
	var exit: RoomExit = RoomExit.new()
	exit.arrival_offset = Vector2(40, 14)  # a west doorway: arrivals step in to the right, leaving is moving left
	add_child_autofree(exit)
	var player: Player = autofree(load("res://scenes/player/player.tscn").instantiate())
	assert_true(exit.is_outward(-50.0))
	assert_false(exit.is_outward(50.0))
	watch_signals(exit)
	player._doorway_guard_left = player.doorway_guard_time
	player.velocity = Vector2(-180, -100)
	exit._on_body_entered(player)
	exit._physics_process(0.016)
	assert_signal_not_emitted(exit, "player_entered", "knocked into the doorway: you stay in the room")
	assert_eq(player.velocity.x, 0.0, "the doorway stops the knock-back")
	player._doorway_guard_left = 0.0
	exit._physics_process(0.016)
	assert_signal_not_emitted(exit, "player_entered", "standing still in the doorway after the hit")
	player.velocity.x = -100.0
	exit._physics_process(0.016)
	assert_signal_emitted(exit, "player_entered", "walking out yourself still takes you through")


func test_walking_into_a_doorway_takes_you_through() -> void:
	var exit: RoomExit = RoomExit.new()
	add_child_autofree(exit)
	var player: Player = autofree(load("res://scenes/player/player.tscn").instantiate())
	watch_signals(exit)
	exit._on_body_entered(player)
	assert_signal_emitted(exit, "player_entered")
