class_name Room
extends Node2D
## One room of the world. The World scene loads rooms and moves the player between them
## through their RoomExits. The room's size (for the camera) comes from its painted tiles.

## Name shown briefly when you enter.
@export var room_title: String = ""
## Region name shown with the title.
@export var area_name: String = "Rope Shoals"
## The area's music. Rooms of one area share a track, so it keeps playing between them.
@export var music: AudioStream

## Build the painted ground when the room loads: each collision tile gets the art tile that fits
## its neighbours (edges, corners, variants), so rooms are painted with just four base tiles.
@export var decorate_tiles: bool = true
## The area's painted ground tiles (drawn at higher resolution than the 16-unit grid and scaled down).
@export var art_tile_set: TileSet

## Open-side bits used to pick a rock tile (see tools/art/draw_tiles.py).
const OPEN_UP: int = 1
const OPEN_RIGHT: int = 2
const OPEN_DOWN: int = 4
const OPEN_LEFT: int = 8
const PLANK_TILES: Array[Vector2i] = [Vector2i(2, 0), Vector2i(4, 0), Vector2i(5, 0), Vector2i(6, 0)]

@onready var tiles: TileMapLayer = $Tiles


func _ready() -> void:
	if decorate_tiles:
		_decorate()


## Rock tile for a cell whose open (air) sides are `open_mask`. Solid interior cells use one
## of five variants, chosen by `variant` (any whole number, e.g. a hash of the cell).
static func rock_atlas(open_mask: int, variant: int) -> Vector2i:
	if open_mask == 0:
		var pick: int = posmod(variant, 5)
		return Vector2i(0, 1) if pick == 4 else Vector2i(pick, 3)
	return Vector2i(open_mask % 8, 1 + open_mask / 8)


## Plank tile: rope-bound ends where the plank row stops.
static func plank_atlas(left_end: bool, right_end: bool) -> Vector2i:
	if left_end and right_end:
		return Vector2i(6, 0)
	if left_end:
		return Vector2i(4, 0)
	if right_end:
		return Vector2i(5, 0)
	return Vector2i(2, 0)


static func is_plank(atlas: Vector2i) -> bool:
	return atlas in PLANK_TILES


func _decorate() -> void:
	var used: Rect2i = tiles.get_used_rect()
	var picks: Dictionary[Vector2i, Vector2i] = {}
	for cell: Vector2i in tiles.get_used_cells():
		var atlas: Vector2i = tiles.get_cell_atlas_coords(cell)
		if is_plank(atlas):
			var left_end: bool = not _is_plank_at(cell + Vector2i.LEFT)
			var right_end: bool = not _is_plank_at(cell + Vector2i.RIGHT)
			picks[cell] = plank_atlas(left_end, right_end)
		else:
			var mask: int = 0
			if not _is_rock_at(cell + Vector2i.UP, used): mask |= OPEN_UP
			if not _is_rock_at(cell + Vector2i.RIGHT, used): mask |= OPEN_RIGHT
			if not _is_rock_at(cell + Vector2i.DOWN, used): mask |= OPEN_DOWN
			if not _is_rock_at(cell + Vector2i.LEFT, used): mask |= OPEN_LEFT
			picks[cell] = rock_atlas(mask, (cell.x * 7919 + cell.y * 104729) / 3)
	if art_tile_set == null:
		return
	var art := TileMapLayer.new()
	art.name = "TilesArt"
	art.tile_set = art_tile_set
	art.scale = Vector2(tiles.tile_set.tile_size) / Vector2(art_tile_set.tile_size)
	art.z_index = tiles.z_index
	art.collision_enabled = false
	for cell: Vector2i in picks:
		art.set_cell(cell, 0, picks[cell])
	add_child(art)
	move_child(art, tiles.get_index() + 1)
	tiles.visible = false  # still collides; the art layer is what you see


func _is_plank_at(cell: Vector2i) -> bool:
	return tiles.get_cell_source_id(cell) != -1 and is_plank(tiles.get_cell_atlas_coords(cell))


## Cells outside the painted area count as rock, so the room's outer walls show no edge.
func _is_rock_at(cell: Vector2i, used: Rect2i) -> bool:
	if not used.has_point(cell):
		return true
	return tiles.get_cell_source_id(cell) != -1 and not is_plank(tiles.get_cell_atlas_coords(cell))


## The room's rectangle in pixels, used to stop the camera at its edges.
func get_bounds() -> Rect2i:
	var used: Rect2i = tiles.get_used_rect()
	var tile_size: Vector2i = tiles.tile_set.tile_size
	return Rect2i(used.position * tile_size, used.size * tile_size)


func get_exits() -> Array[RoomExit]:
	var exits: Array[RoomExit] = []
	for node: Node in find_children("*", "Area2D", true, false):
		if node is RoomExit:
			exits.append(node)
	return exits


func find_exit(exit_id: StringName) -> RoomExit:
	for exit: RoomExit in get_exits():
		if exit.exit_id == exit_id:
			return exit
	return null


## Where a new game starts in this room (a Marker2D named PlayerStart), or the room's center.
func get_player_start() -> Vector2:
	var marker: Marker2D = get_node_or_null("PlayerStart")
	return marker.global_position if marker != null else Vector2(get_bounds().get_center())
