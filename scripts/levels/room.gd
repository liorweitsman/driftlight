class_name Room
extends Node2D
## One room of the world. The World scene loads rooms and moves the player between them
## through their RoomExits. The room's size (for the camera) comes from its painted tiles.

## Name shown briefly when you enter.
@export var room_title: String = ""
## Region name shown with the title.
@export var area_name: String = "Rope Shoals"
## This map's music. Neighbouring maps that share a track keep it playing as you walk between them.
@export var music: AudioStream

## Build the painted ground when the room loads: each collision tile gets the art tile that fits
## its neighbours (edges, corners, variants), so rooms are painted with just four base tiles.
@export var decorate_tiles: bool = true
## The area's painted ground tiles (drawn at higher resolution than the 16-unit grid and scaled down).
@export var art_tile_set: TileSet
## Scenery scattered along the platforms when the room loads (bushes, grass, vines).
@export var decor: DecorSet
## Plant the decor set's big trees (towns turn this off to keep their buildings clear).
@export var plant_trees: bool = true

@export_group("Secrets")
## How see-through fake rock (the "Secret" layer: hidden passages) becomes while you're in it (0-1).
@export var secret_open_alpha: float = 0.25
## How fast fake rock fades out and back in (alpha per second).
@export var secret_fade_speed: float = 3.0
## Fake rock opens when you're within this many tiles of it.
@export var secret_reach: int = 1

@export_group("Enemies")
## Seconds after an enemy is defeated before a fresh one appears where it started.
@export var respawn_time: float = 7.0
## An enemy waits to reappear while the player is closer than this to its start (px).
@export var respawn_clear_distance: float = 72.0
## Seconds a respawned enemy takes to fade in.
@export var respawn_fade_time: float = 0.5

@export_group("Training")
## Training maps make their creatures tougher than the same kind elsewhere (1 = as usual).
## Their hit points are multiplied by this.
@export var creature_health: float = 1.0
## Their body blows hit this many times harder.
@export var creature_damage: float = 1.0
## They give this many times their usual EXP (for the extra effort).
@export var creature_xp: float = 1.0
## Chance that a creature here is an elite (0..1; below 0 = the creature's own chance).
@export var creature_elite_chance: float = -1.0

## Open-side bits used to pick a rock tile (see tools/art/draw_tiles.py).
const OPEN_UP: int = 1
const OPEN_RIGHT: int = 2
const OPEN_DOWN: int = 4
const OPEN_LEFT: int = 8
const PLANK_TILES: Array[Vector2i] = [Vector2i(2, 0), Vector2i(4, 0), Vector2i(5, 0), Vector2i(6, 0)]

@onready var tiles: TileMapLayer = $Tiles
## Fake rock you can walk through (optional): drawn like the real rock, it fades while you're inside.
@onready var secret: TileMapLayer = get_node_or_null("Secret")


## Copies of the room's enemies as they were placed, used to bring them back.
var _enemy_templates: Array[Node2D] = []
## Cells of fake rock, and the painted layer that shows them.
var _secret_cells: Dictionary[Vector2i, bool] = {}
var _secret_art: TileMapLayer = null


func _ready() -> void:
	if secret != null:
		for cell: Vector2i in secret.get_used_cells():
			_secret_cells[cell] = true
	if decorate_tiles:
		_decorate()
	_track_enemies()


func _process(delta: float) -> void:
	if _secret_art == null:
		return
	var target: float = secret_open_alpha if is_secret_open() else 1.0
	_secret_art.modulate.a = move_toward(_secret_art.modulate.a, target, secret_fade_speed * delta)


## True while the player is in (or right next to) fake rock.
func is_secret_open() -> bool:
	var player: Node2D = get_tree().get_first_node_in_group("player") as Node2D
	if player == null:
		return false
	var cell: Vector2i = tiles.local_to_map(tiles.to_local(player.global_position + Vector2(0, -8)))
	for dy: int in range(-secret_reach - 1, secret_reach + 1):
		for dx: int in range(-secret_reach, secret_reach + 1):
			if _secret_cells.has(cell + Vector2i(dx, dy)):
				return true
	return false


## Remembers every enemy under the "Enemies" node so it can respawn after being defeated,
## like the creatures in a field map.
func _track_enemies() -> void:
	var holder: Node = get_node_or_null("Enemies")
	if holder == null:
		return
	for enemy: Node in holder.get_children():
		if enemy is Node2D and enemy.has_node("Health"):
			var template: Node2D = enemy.duplicate()
			_enemy_templates.append(template)
			toughen(enemy)
			_watch(enemy, template)


## Applies this map's Training settings to a creature that has just appeared here.
func toughen(enemy: Node) -> void:
	var creature: Enemy = enemy as Enemy
	if creature == null:
		return
	if not is_equal_approx(creature_health, 1.0):
		creature.health.set_max_health(maxi(1, roundi(creature.health.max_health * creature_health)))
		creature.health.restore_full()
	if not is_equal_approx(creature_damage, 1.0):
		var blow: Hitbox = creature.get_node_or_null("ContactHitbox") as Hitbox
		if blow != null:
			blow.damage = maxi(1, roundi(blow.damage * creature_damage))
	creature.xp_reward = maxi(1, roundi(creature.xp_reward * creature_xp))
	if creature_elite_chance >= 0.0 and not creature.is_elite and randf() < creature_elite_chance:
		creature.make_elite()


func _watch(enemy: Node, template: Node2D) -> void:
	var health: Health = enemy.get_node("Health")
	health.died.connect(_respawn_later.bind(template), CONNECT_ONE_SHOT)


func _respawn_later(template: Node2D) -> void:
	await get_tree().create_timer(respawn_time, false).timeout
	while is_inside_tree() and _player_near(template.position):
		await get_tree().create_timer(1.0, false).timeout
	if not is_inside_tree():
		return
	var enemy: Node2D = template.duplicate()
	enemy.modulate.a = 0.0
	get_node("Enemies").add_child(enemy)
	toughen(enemy)
	_watch(enemy, template)
	create_tween().tween_property(enemy, "modulate:a", 1.0, respawn_fade_time)


func enemy_template_count() -> int:
	return _enemy_templates.size()


func _player_near(local_position: Vector2) -> bool:
	for body: Node in get_tree().get_nodes_in_group("player"):
		if body is Node2D and (body as Node2D).global_position.distance_to(to_global(local_position)) < respawn_clear_distance:
			return true
	return false


func _exit_tree() -> void:
	for template: Node2D in _enemy_templates:
		template.free()
	_enemy_templates.clear()


## Rock tile for a cell whose open (air) sides are `open_mask`. Solid interior cells use one
## of five variants, chosen by `variant` (any whole number, e.g. a hash of the cell).
## The room's main ground line (local y of the floor's top along the bottom of the map): for each column,
## the top of the solid run that rises from the bottom row; the middle value of all columns. The row of
## dark bushes behind the terrain (World._fit_foreground) stands on it.
func ground_line_y() -> float:
	var used: Rect2i = tiles.get_used_rect()
	var tops: Array[int] = []
	for x: int in range(used.position.x, used.end.x):
		var y: int = used.end.y - 1
		while y >= used.position.y and tiles.get_cell_source_id(Vector2i(x, y)) != -1 \
				and not is_plank(tiles.get_cell_atlas_coords(Vector2i(x, y))):
			y -= 1
		tops.append(y + 1)
	return tiles.map_to_local(Vector2i(0, middle_value(tops))).y - tiles.tile_set.tile_size.y / 2.0


## The middle value of a list (the lower middle for an even count); 0 when empty.
static func middle_value(values: Array[int]) -> int:
	if values.is_empty():
		return 0
	var sorted: Array[int] = values.duplicate()
	sorted.sort()
	return sorted[(sorted.size() - 1) / 2]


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
	if not _secret_cells.is_empty():
		_paint_secret(used)
	if decor != null:
		_scatter_decor(used)


## Paints the fake rock like the real rock around it, on its own layer in front of the player.
func _paint_secret(used: Rect2i) -> void:
	_secret_art = TileMapLayer.new()
	_secret_art.name = "SecretArt"
	_secret_art.tile_set = art_tile_set
	_secret_art.scale = Vector2(tiles.tile_set.tile_size) / Vector2(art_tile_set.tile_size)
	_secret_art.z_index = 4  # over the player and creatures, so what's inside stays hidden
	_secret_art.collision_enabled = false
	for cell: Vector2i in _secret_cells:
		var mask: int = 0
		if not _is_rock_at(cell + Vector2i.UP, used): mask |= OPEN_UP
		if not _is_rock_at(cell + Vector2i.RIGHT, used): mask |= OPEN_RIGHT
		if not _is_rock_at(cell + Vector2i.DOWN, used): mask |= OPEN_DOWN
		if not _is_rock_at(cell + Vector2i.LEFT, used): mask |= OPEN_LEFT
		_secret_art.set_cell(cell, 0, rock_atlas(mask, (cell.x * 7919 + cell.y * 104729) / 3))
	add_child(_secret_art)


## A fixed pseudo-random number for a cell, so a room's scenery is the same every visit.
static func cell_hash(cell: Vector2i, salt: int = 0) -> int:
	var h: int = (cell.x * 73856093) ^ (cell.y * 19349663) ^ (salt * 83492791)
	h = (h ^ (h >> 13)) * 1274126177
	return absi(h ^ (h >> 16))


func _scatter_decor(used: Rect2i) -> void:
	var holder := Node2D.new()
	holder.name = "Decor"
	add_child(holder)
	move_child(holder, tiles.get_index() + 2)
	var size: Vector2 = Vector2(tiles.tile_set.tile_size)
	if plant_trees and not decor.trees.is_empty():
		_plant_trees(used, size)
	for cell: Vector2i in tiles.get_used_cells():
		if is_plank(tiles.get_cell_atlas_coords(cell)):
			continue
		var above: Vector2i = cell + Vector2i.UP
		var below: Vector2i = cell + Vector2i.DOWN
		if used.has_point(above) and tiles.get_cell_source_id(above) == -1 and not _secret_cells.has(above) \
				and not decor.ground.is_empty():
			if (cell_hash(cell, 1) % 1000) / 1000.0 < decor.ground_chance:
				var tex: Texture2D = decor.ground[cell_hash(cell, 2) % decor.ground.size()]
				var x: float = (cell.x + 0.5) * size.x + _jitter(cell)
				_add_piece(holder, tex, Vector2(x, cell.y * size.y + decor.sink), true, cell)
		if used.has_point(below) and tiles.get_cell_source_id(below) == -1 and not _secret_cells.has(below) \
				and not decor.hanging.is_empty():
			if (cell_hash(cell, 3) % 1000) / 1000.0 < decor.hanging_chance:
				var tex: Texture2D = decor.hanging[cell_hash(cell, 4) % decor.hanging.size()]
				var x: float = (cell.x + 0.5) * size.x + _jitter(cell)
				_add_piece(holder, tex, Vector2(x, (cell.y + 1) * size.y - 1.0), false, cell)


## Big trees go in their own layer behind the ground, on open ground with room above them,
## at least tree_spacing tiles apart (left to right, so a room always gets the same trees).
func _plant_trees(used: Rect2i, size: Vector2) -> void:
	var holder := Node2D.new()
	holder.name = "Trees"
	add_child(holder)
	move_child(holder, tiles.get_index())
	var cells: Array[Vector2i] = tiles.get_used_cells()
	cells.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return a.x < b.x or (a.x == b.x and a.y < b.y))
	var last_x: Dictionary[int, int] = {}  # surface row -> column of the last tree there
	for cell: Vector2i in cells:
		if is_plank(tiles.get_cell_atlas_coords(cell)) or cell.x <= used.position.x + 1 or cell.x >= used.end.x - 2:
			continue
		if not _open_above(cell, decor.tree_clearance, used):
			continue
		var band: int = cell.y / 4
		if last_x.has(band) and cell.x - last_x[band] < decor.tree_spacing:
			continue
		if (cell_hash(cell, 7) % 1000) / 1000.0 >= decor.tree_chance:
			continue
		last_x[band] = cell.x
		var tex: Texture2D = decor.trees[cell_hash(cell, 8) % decor.trees.size()]
		var x: float = (cell.x + 0.5) * size.x + _jitter(cell)
		_add_piece(holder, tex, Vector2(x, cell.y * size.y + decor.tree_sink), true, cell)


func _open_above(cell: Vector2i, rows: int, used: Rect2i) -> bool:
	for k: int in range(1, rows + 1):
		var above: Vector2i = cell + Vector2i(0, -k)
		if not used.has_point(above) or tiles.get_cell_source_id(above) != -1 or _secret_cells.has(above):
			return false
	return true


func _jitter(cell: Vector2i) -> float:
	return ((cell_hash(cell, 5) % 1000) / 500.0 - 1.0) * decor.jitter


func _add_piece(holder: Node2D, tex: Texture2D, at: Vector2, standing: bool, cell: Vector2i) -> void:
	var sprite := Sprite2D.new()
	sprite.texture = tex
	sprite.scale = Vector2.ONE * decor.art_scale
	sprite.offset = Vector2(0, -tex.get_height() / 2.0 if standing else tex.get_height() / 2.0)
	sprite.flip_h = cell_hash(cell, 6) % 2 == 0
	sprite.position = at
	holder.add_child(sprite)


func _is_plank_at(cell: Vector2i) -> bool:
	return tiles.get_cell_source_id(cell) != -1 and is_plank(tiles.get_cell_atlas_coords(cell))


## Cells outside the painted area count as rock, so the room's outer walls show no edge.
func _is_rock_at(cell: Vector2i, used: Rect2i) -> bool:
	if not used.has_point(cell) or _secret_cells.has(cell):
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
