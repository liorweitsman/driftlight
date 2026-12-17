extends GutTest
## Every doorway, portal and ferry in every room can be reached on foot from every place you can
## arrive, with the player's base run and jump (no glide, no speed bonus) and the room's ropes.
## Catches platforms that are too high once the jump changes, and gaps nobody can cross.
##
## The room is read as a grid of 16 px tiles: solid earth and one-way planks. A "stand" is a floor
## tile with room for Pell's body above it. From a stand you can walk or fall to a neighbour, jump
## to any stand you can rise to and carry across, and climb any rope you can touch.

const ROOM_DIRS: Array[String] = ["res://scenes/levels/rope_shoals/", "res://scenes/levels/windward_isles/",
	"res://scenes/levels/windlight_meadows/", "res://scenes/levels/glass_reach/", "res://scenes/levels/deepwood/",
	"res://scenes/levels/sunfall/", "res://scenes/levels/sandsea/", "res://scenes/levels/frostpeak/", "res://scenes/levels/waystones/"]
const T: int = 16
## Room for Pell's body above a floor tile (tiles).
const BODY_ROWS: int = 2
## A jump must clear the ledge by this much to count (px), and only this share of the
## full-speed carry counts (a player isn't frame-perfect).
const RISE_MARGIN: float = 3.0
const CARRY_SHARE: float = 0.8
## How close a stand must be to a doorway to walk into it (px).
const TARGET_REACH: Vector2 = Vector2(40, 48)
## Pell's body width (px): you can stand this far past a tile's edge in total before falling,
## so a gap of N tiles is N * 16 - BODY_WIDTH to jump across.
const BODY_WIDTH: float = 12.0

enum Cell { EMPTY, SOLID, PLANK }

var _rise_px: float
var _player: Player


func before_all() -> void:
	_player = (load("res://scenes/player/player.tscn") as PackedScene).instantiate() as Player
	_rise_px = _player.jump_speed * _player.jump_speed / (2.0 * _player.gravity)


func after_all() -> void:
	_player.free()


func _room_paths() -> Array[String]:
	var paths: Array[String] = []
	for dir: String in ROOM_DIRS:
		for file: String in DirAccess.get_files_at(dir):
			if file.ends_with(".tscn"):
				paths.append(dir + file)
	return paths


## How far sideways (px) a full-speed jump carries you to land `rise` px above where you left
## (negative = lower), or -1 if you can't rise that high.
func carry_px(rise: float) -> float:
	if rise > _rise_px - RISE_MARGIN:
		return -1.0
	var up_time: float = _player.jump_speed / _player.gravity
	var fall: float = _rise_px - rise
	var down_time: float = sqrt(2.0 * fall / (_player.gravity * _player.fall_gravity_multiplier))
	return _player.run_speed * (up_time + down_time) * CARRY_SHARE


class Grid:
	var cells: Dictionary = {}  # Vector2i -> Cell
	var rect: Rect2i

	func at(c: Vector2i) -> int:
		return cells.get(c, 0)

	func is_floor(c: Vector2i) -> bool:
		return at(c) != 0

	func is_stand(c: Vector2i) -> bool:
		if not is_floor(c):
			return false
		for k: int in range(1, 3):  # room for the body (2 tiles)
			if at(c + Vector2i(0, -k)) == 1:
				return false
		return true

	## The first stand at or below `c` in its column (falling), or (-999, -999).
	func land(c: Vector2i) -> Vector2i:
		for y: int in range(c.y, rect.end.y + 1):
			var cell := Vector2i(c.x, y)
			if is_stand(cell):
				return cell
			if at(cell) == 1:
				return Vector2i(-999, -999)
		return Vector2i(-999, -999)


func _grid(room: Node) -> Grid:
	var tiles: TileMapLayer = room.get_node("Tiles")
	var grid := Grid.new()
	grid.rect = tiles.get_used_rect()
	for cell: Vector2i in tiles.get_used_cells():
		var data: TileData = tiles.get_cell_tile_data(cell)
		if data == null or data.get_collision_polygons_count(0) == 0:
			continue
		grid.cells[cell] = Cell.PLANK if data.is_collision_polygon_one_way(0, 0) else Cell.SOLID
	return grid


## Every stand you can get to from `start`.
func _reachable(grid: Grid, ropes: Array, start: Vector2i) -> Dictionary:
	var stands: Array[Vector2i] = _stands(grid)
	var seen: Dictionary = {start: true}
	var queue: Array[Vector2i] = [start]
	while not queue.is_empty():
		var s: Vector2i = queue.pop_back()
		for n: Vector2i in _moves(grid, ropes, stands, s):
			if not seen.has(n):
				seen[n] = true
				queue.append(n)
	return seen


func _stands(grid: Grid) -> Array[Vector2i]:
	var stands: Array[Vector2i] = []
	for c: Vector2i in grid.cells:
		if grid.is_stand(c):
			stands.append(c)
	return stands


## The stands you can get to in one move from stand `s`: walk, fall, drop through, jump or climb.
func _moves(grid: Grid, ropes: Array, stands: Array[Vector2i], s: Vector2i) -> Array[Vector2i]:
	var next: Array[Vector2i] = []
	for dx: int in [-1, 1]:  # walk, or walk off an edge and fall
		var side := Vector2i(s.x + dx, s.y)
		if grid.at(side + Vector2i(0, -1)) != 1 and grid.at(side + Vector2i(0, -2)) != 1:
			next.append(grid.land(Vector2i(side.x, s.y)))
	next.append(grid.land(Vector2i(s.x, s.y + 1)) if grid.at(s) == 2 else Vector2i(-999, -999))  # drop through a plank
	for t: Vector2i in stands:  # jumps
		var carry: float = carry_px(float(s.y - t.y) * T)
		if carry < 0.0 or (absi(t.x - s.x) - 1) * T - BODY_WIDTH > carry:
			continue
		if t.y < s.y and not _head_clear(grid, s, s.y - t.y):
			continue
		next.append(t)
	for rope: Array in ropes:  # touch a rope from here, then climb to its top or bottom
		var col: int = rope[0]
		var reach_top: float = s.y * T - _rise_px - 20.0
		if absi(col - s.x) * T > carry_px(0.0) + T or rope[2] * T < reach_top or rope[1] * T > s.y * T:
			continue
		next.append(grid.land(Vector2i(col, rope[1])))
		next.append(grid.land(Vector2i(col, rope[2])))
	var out: Array[Vector2i] = []
	for n: Vector2i in next:
		if n.x != -999:
			out.append(n)
	return out


func _head_clear(grid: Grid, s: Vector2i, rows: int) -> bool:
	for k: int in range(BODY_ROWS + 1, BODY_ROWS + rows + 1):
		if grid.at(Vector2i(s.x, s.y - k)) == 1:
			return false
	return true


## A node's position in the room (the room isn't in the scene tree, so add up the parents).
func _pos(node: Node, room: Node) -> Vector2:
	var at := Vector2.ZERO
	var n: Node = node
	while n != room and n != null:
		if n is Node2D:
			at = (n as Node2D).transform * at
		n = n.get_parent()
	return at


func _ropes(room: Node) -> Array:
	var out: Array = []
	for rope: Node in room.find_children("*", "Area2D", true, false):
		if rope is Rope:
			var r: Rope = rope
			var top: Vector2 = _pos(r, room)
			out.append([int(floor(top.x / T)), int(round(top.y / T)), int(round((top.y + r.length) / T))])
	return out


func _stand_under(grid: Grid, at: Vector2) -> Vector2i:
	return grid.land(Vector2i(int(floor(at.x / T)), int(floor(at.y / T))))


func _can_reach(seen: Dictionary, target: Vector2) -> bool:
	for s: Vector2i in seen:
		var feet := Vector2(s.x * T + T / 2.0, s.y * T)
		if absf(feet.x - target.x) <= TARGET_REACH.x and absf(feet.y - target.y) <= TARGET_REACH.y:
			return true
	return false


func test_every_doorway_can_be_reached_on_foot() -> void:
	var checked: int = 0
	for path: String in _room_paths():
		var room: Node = (load(path) as PackedScene).instantiate()
		var grid: Grid = _grid(room)
		var ropes: Array = _ropes(room)
		var exits: Array[RoomExit] = []
		for node: Node in room.find_children("*", "Area2D", true, false):
			if node is RoomExit:
				exits.append(node)
		for from: RoomExit in exits:
			var start: Vector2i = _stand_under(grid, _pos(from, room) + from.arrival_offset)
			if start.x == -999:
				fail_test("%s: nowhere to stand when arriving through %s" % [path.get_file(), from.exit_id])
				continue
			var seen: Dictionary = _reachable(grid, ropes, start)
			for to: RoomExit in exits:
				checked += 1
				var target: Vector2 = _pos(to, room)
				assert_true(_can_reach(seen, target), "%s: from %s you can reach %s (at %s)" % [
					path.get_file(), from.exit_id, to.exit_id, target])
		room.free()
	assert_gt(checked, 100, "checked the doorways of every room")


func test_nowhere_you_can_reach_is_a_trap() -> void:
	# From every place you can get to, some doorway can still be reached: no pit too deep to climb
	# out of, no ledge you can drop onto but never leave (a softlock in a room without pits).
	for path: String in _room_paths():
		var room: Node = (load(path) as PackedScene).instantiate()
		var grid: Grid = _grid(room)
		var ropes: Array = _ropes(room)
		var stands: Array[Vector2i] = _stands(grid)
		var back: Dictionary = {}  # stand -> stands that can move onto it
		for s: Vector2i in stands:
			for n: Vector2i in _moves(grid, ropes, stands, s):
				if not back.has(n):
					back[n] = []
				back[n].append(s)
		var exits: Array[Vector2] = []
		var arrivals: Array[Vector2i] = []
		for node: Node in room.find_children("*", "Area2D", true, false):
			if node is RoomExit:
				exits.append(_pos(node, room))
				arrivals.append(_stand_under(grid, _pos(node, room) + (node as RoomExit).arrival_offset))
		var escape: Dictionary = {}  # stands from which a doorway can be reached
		var queue: Array[Vector2i] = []
		for s: Vector2i in stands:
			if _can_reach({s: true}, exits[0]) or exits.any(func(e: Vector2) -> bool: return _can_reach({s: true}, e)):
				escape[s] = true
				queue.append(s)
		while not queue.is_empty():
			var t: Vector2i = queue.pop_back()
			for s: Vector2i in back.get(t, []):
				if not escape.has(s):
					escape[s] = true
					queue.append(s)
		var traps: Array[Vector2i] = []
		for start: Vector2i in arrivals:
			if start.x == -999:
				continue
			for s: Vector2i in _reachable(grid, ropes, start):
				if not escape.has(s) and not s in traps:
					traps.append(s)
		assert_eq(traps.size(), 0, "%s: once here you can't get out (tiles): %s" % [path.get_file(), traps.slice(0, 6)])
		room.free()


## Movement skills open only at Jobs.MOBILITY_LEVEL (Lior, 2026-12-17), so everything a hero below it
## needs - chests, townspeople (quests, shops, trainers), lighthouses and relic shrines - must be
## reachable with the base run and jump from where you arrive.
func test_everything_you_need_can_be_reached_on_foot() -> void:
	var checked: int = 0
	for path: String in _room_paths():
		var room: Node = (load(path) as PackedScene).instantiate()
		var exits: Array[RoomExit] = []
		var targets: Array[Node] = []
		for node: Node in room.find_children("*", "", true, false):
			if node is RoomExit:
				exits.append(node)
			elif node is Chest or node is Npc or node is Lighthouse or node is AbilityShrine:
				targets.append(node)
		if exits.is_empty() or targets.is_empty():
			room.free()
			continue
		var grid: Grid = _grid(room)
		var start: Vector2i = _stand_under(grid, _pos(exits[0], room) + exits[0].arrival_offset)
		var seen: Dictionary = _reachable(grid, _ropes(room), start)
		for target: Node in targets:
			checked += 1
			assert_true(_can_reach(seen, _pos(target, room)), "%s: %s can be reached on foot" % [
				path.get_file(), target.name])
		room.free()
	assert_gt(checked, 40, "checked the chests, townspeople, lighthouses and shrines of every room")
