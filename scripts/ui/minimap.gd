class_name Minimap
extends Control
## The minimap in the top-left panel (under the area and room names): the room's ground and planks,
## ropes, doorways and portals, townspeople and shops, and the hero's live position, with a legend.
## Secret passages are drawn as rock, so the map never gives them away. Clicking the panel folds it.
## Built in layout pixels like the rest of the HUD, so it scales with the screen (UiFrame).

signal folded_changed(folded: bool)

@export_group("Look")
## Colour of solid ground.
@export var ground_color: Color = Color(0.56, 0.6, 0.78, 0.95)
## Colour of planks and ledges you can jump through.
@export var plank_color: Color = Color(0.85, 0.72, 0.45, 0.95)
## Colour of ropes and ladders.
@export var rope_color: Color = Color(0.85, 0.7, 0.5, 0.8)
## Colour of open air.
@export var sky_color: Color = Color(0.04, 0.05, 0.12, 0.72)
@export var portal_color: Color = Color(0.4, 0.85, 1.0)
@export var npc_color: Color = Color(0.5, 0.95, 0.55)
@export var shop_color: Color = Color(1.0, 0.8, 0.3)
## Colour of doors into buildings.
@export var door_color: Color = Color(0.92, 0.6, 0.36)
@export var hero_color: Color = Color(1.0, 0.35, 0.35)
## Colour of "!" (a quest to take) and of the "Quest area" note.
@export var quest_color: Color = Color(1.0, 0.86, 0.35)
## Colour of "!" for a story quest.
@export var story_color: Color = Color(0.56, 0.83, 1.0)
## Colour of "?" (a quest ready to hand in).
@export var ready_color: Color = Color(0.61, 0.96, 0.61)
## Smallest size of one tile on the map (layout pixels). Rooms too big to fit at this size scroll
## with the hero instead of shrinking to a thin strip.
@export var min_cell: float = 3.2
## Radius of a marker (layout pixels).
@export var marker_radius: float = 6.0
## Pulses per second of the hero's ring.
@export var hero_pulse_speed: float = 1.6
@export_group("Layout")
## Height of the legend row under the map (layout pixels).
@export var legend_height: float = 30.0
@export_group("")

const LEGEND: Array[Array] = [["You", &"hero"], ["Portal", &"portal"], ["Door", &"door"], ["NPC", &"npc"], ["Shop", &"shop"]]

var folded: bool = false
var _room: Room = null
var _player: Node2D = null
var _terrain: ImageTexture = null
var _used := Rect2i()
## Where the room is drawn inside this control, and layout pixels per tile.
var _map_rect := Rect2()
var _cell: float = 1.0
## [kind, cell position] of each fixed marker.
var _markers: Array[Array] = []
## [top cell, bottom cell] of each rope.
var _ropes: Array[Array] = []
var _time: float = 0.0
## Townspeople in the room, for their quest marks.
var _npcs: Array[Npc] = []
## Seconds until quest marks are looked up again.
var _quest_left: float = 0.0
## [mark ("!" or "?"), colour, cell position] of each townsperson with a quest for you.
var _quest_marks: Array[Array] = []
## True if creatures for a quest you're on live in this room.
var _quest_area: bool = false
## "Name (title)" of each townsperson here, west to east: the list under the minimap's hover card.
var people: Array[String] = []
## Marker kinds this room has (the legend shows only those, and always "You").
var _kinds: Dictionary = {}


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST  # crisp tiles, not a blur
	mouse_filter = Control.MOUSE_FILTER_IGNORE  # the panel around it takes the clicks (Hud)


## Shows a new room (the World calls this after loading one).
func show_room(room: Room, player: Node2D) -> void:
	_room = room
	_player = player
	_markers.clear()
	_ropes.clear()
	_npcs.clear()
	_quest_marks.clear()
	people.clear()
	_kinds = {&"hero": true}
	_quest_left = 0.0
	_terrain = null
	if room == null:
		queue_redraw()
		return
	_used = room.tiles.get_used_rect()
	_terrain = ImageTexture.create_from_image(terrain_image(room, ground_color, plank_color))
	for node: Node in room.find_children("*", "Area2D", true, false):
		if node is Portal or node is RoomExit:
			_markers.append([&"door" if node is Portal and (node as Portal).door else &"portal", to_cell(node.global_position)])
		elif node is Rope:
			var rope: Rope = node as Rope
			_ropes.append([to_cell(rope.global_position), to_cell(rope.global_position + Vector2(0, rope.length))])
	for node: Node in room.find_children("*", "Npc", true, false):
		var npc: Npc = node as Npc
		_markers.append([&"shop" if npc.role == Npc.Role.SHOP else &"npc", to_cell(npc.global_position + Vector2(0, -8))])
		_npcs.append(npc)
	var by_x: Array[Npc] = _npcs.duplicate()
	by_x.sort_custom(func(a: Npc, b: Npc) -> bool: return a.global_position.x < b.global_position.x)
	for npc: Npc in by_x:
		people.append(npc.display_name + (" (%s)" % npc.title if npc.title != "" else ""))
	for marker: Array in _markers:
		_kinds[marker[0]] = true
	_fit()
	queue_redraw()


## One pixel per tile: rock, planks and (for secret passages) rock again; air is clear.
static func terrain_image(room: Room, ground: Color, plank: Color) -> Image:
	var used: Rect2i = room.tiles.get_used_rect()
	var image: Image = Image.create(maxi(used.size.x, 1), maxi(used.size.y, 1), false, Image.FORMAT_RGBA8)
	var secret: TileMapLayer = room.get_node_or_null(^"Secret") as TileMapLayer
	for y: int in used.size.y:
		for x: int in used.size.x:
			var cell := Vector2i(used.position.x + x, used.position.y + y)
			if room.tiles.get_cell_source_id(cell) != -1:
				image.set_pixel(x, y, plank if Room.is_plank(room.tiles.get_cell_atlas_coords(cell)) else ground)
			elif secret != null and secret.get_cell_source_id(cell) != -1:
				image.set_pixel(x, y, ground)
	return image


## A world position as a (fractional) tile position inside the room's used rectangle.
func to_cell(at: Vector2) -> Vector2:
	if _room == null:
		return Vector2.ZERO
	var local: Vector2 = _room.tiles.to_local(at)
	return local / Vector2(_room.tiles.tile_set.tile_size) - Vector2(_used.position)


func set_folded(on: bool) -> void:
	folded = on
	folded_changed.emit(on)
	queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		_fit()


## Fits the room into the map area (above the legend), keeping its shape: whole and centred when
## it fits at `min_cell` or more, else at `min_cell` and scrolled to keep the hero in view.
func _fit() -> void:
	if _used.size.x <= 0 or _used.size.y <= 0:
		return
	var area: Rect2 = _area()
	_cell = maxf(minf(area.size.x / _used.size.x, area.size.y / _used.size.y), min_cell)
	var drawn: Vector2 = Vector2(_used.size) * _cell
	var at: Vector2 = area.position + (area.size - drawn) / 2.0
	if _player != null and is_instance_valid(_player):
		var focus: Vector2 = area.get_center() - to_cell(_player.global_position) * _cell
		for axis: int in 2:
			if drawn[axis] > area.size[axis]:
				at[axis] = clampf(focus[axis], area.end[axis] - drawn[axis], area.position[axis])
	_map_rect = Rect2(at, drawn)


func _area() -> Rect2:
	return Rect2(Vector2.ZERO, Vector2(size.x, size.y - legend_height))


func _process(delta: float) -> void:
	_time += delta
	_quest_left -= delta
	if _quest_left <= 0.0:
		_quest_left = 0.5
		refresh_quests()
	if visible and not folded:
		queue_redraw()


func _draw() -> void:
	if folded or _terrain == null:
		return
	_fit()
	var area: Rect2 = _area()
	draw_rect(area, sky_color)
	# Only the part of the room inside the map area (big rooms scroll).
	var shown: Rect2 = _map_rect.intersection(area)
	var source := Rect2((shown.position - _map_rect.position) / _cell, shown.size / _cell)
	draw_texture_rect_region(_terrain, shown, source)
	for rope: Array in _ropes:
		var top: Vector2 = _at(rope[0]).clamp(area.position, area.end)
		var bottom: Vector2 = _at(rope[1]).clamp(area.position, area.end)
		if top.x > area.position.x and top.x < area.end.x and top != bottom:
			draw_line(top, bottom, rope_color, 2.0)
	for marker: Array in _markers:
		_draw_marker(marker[0], _at(marker[1]))
	for mark: Array in _quest_marks:
		_draw_quest_mark(mark[0], mark[1], _at(mark[2]))
	if _quest_area:
		_draw_note("Quest area", quest_color, area.position + Vector2(6, 4))
	if _player != null and is_instance_valid(_player):
		_draw_marker(&"hero", _at(to_cell(_player.global_position + Vector2(0, -10))))
	_draw_legend()


func _at(cell: Vector2) -> Vector2:
	return _map_rect.position + cell * _cell


## A marker; on the map (`on_map`) one outside the shown part waits at its edge.
func _draw_marker(kind: StringName, at: Vector2, on_map: bool = true) -> void:
	if on_map:
		var shown: Rect2 = _map_rect.intersection(_area())
		at = at.clamp(shown.position, shown.end)
	var r: float = marker_radius
	var outline := Color(0.02, 0.02, 0.06, 0.9)
	match kind:
		&"portal":
			draw_circle(at, r + 2.0, outline)
			draw_arc(at, r, 0.0, TAU, 20, portal_color, 3.0)
		&"npc":
			draw_circle(at, r + 2.0, outline)
			draw_circle(at, r - 0.5, npc_color)
		&"door":
			draw_rect(Rect2(at - Vector2(r, r + 2.0), Vector2(r * 2.0, r * 2.0 + 4.0)), outline)
			draw_rect(Rect2(at - Vector2(r - 2.0, r), Vector2(r * 2.0 - 4.0, r * 2.0 + 2.0)), door_color)
		&"shop":
			draw_rect(Rect2(at - Vector2(r + 2.0, r + 2.0), Vector2(r + 2.0, r + 2.0) * 2.0), outline)
			draw_rect(Rect2(at - Vector2(r - 0.5, r - 0.5), Vector2(r - 0.5, r - 0.5) * 2.0), shop_color)
		&"hero":
			var pulse: float = 0.5 + 0.5 * sin(_time * TAU * hero_pulse_speed)
			draw_arc(at, r + 3.0 + pulse * 5.0, 0.0, TAU, 24, Color(hero_color, 0.75 - 0.5 * pulse), 2.5)
			draw_circle(at, r + 2.5, outline)
			draw_circle(at, r + 0.5, hero_color)
			draw_circle(at, r * 0.4, Color(1, 0.95, 0.9))


## The text under the minimap's hover card: who lives in this room.
func people_text() -> String:
	if people.is_empty():
		return ""
	return "People here:\n" + "\n".join(people.map(func(p: String) -> String: return "- " + p))


## Looks up which townspeople have a quest for you (! to take, ? to hand in) and whether a quest's
## creatures live here.
func refresh_quests() -> void:
	_quest_marks.clear()
	for npc: Npc in _npcs:
		if not is_instance_valid(npc):
			continue
		var at: Vector2 = to_cell(npc.global_position + Vector2(0, -8))
		var done: QuestData = npc.quest_to_complete()
		if done != null:
			_quest_marks.append(["?", ready_color, at])
			continue
		var offer: QuestData = npc.quest_to_offer()
		if offer != null:
			_quest_marks.append(["!", story_color if offer.story else quest_color, at])
	_quest_area = false
	if _room != null:
		var places: QuestPlaces = QuestPlaces.get_places()
		for quest: QuestData in QuestData.all():
			if GameState.quest_state(quest.id) == GameState.QUEST_ACTIVE and not GameState.quest_ready(quest) \
					and quest.kind != QuestData.Kind.DELIVER and QuestPlaces.here_path in places.quest_rooms(quest):
				_quest_area = true
				break


## A quest mark above a townsperson's dot: a bobbing "!" or "?" in a dark bubble.
func _draw_quest_mark(mark: String, colour: Color, at: Vector2) -> void:
	var shown: Rect2 = _map_rect.intersection(_area())
	at = at.clamp(shown.position, shown.end)
	var font: Font = get_theme_font(&"font", &"Label")
	var font_size: int = 26
	var bob: float = sin(_time * TAU * 1.2) * 2.0
	var centre: Vector2 = at + Vector2(0, -marker_radius - 12.0 + bob)
	draw_circle(centre, 11.0, Color(0.02, 0.02, 0.06, 0.92))
	draw_arc(centre, 11.0, 0.0, TAU, 20, colour, 2.0)
	var width: float = font.get_string_size(mark, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	draw_string(font, centre + Vector2(-width / 2.0, font_size * 0.36), mark, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, colour)


func _draw_note(text: String, colour: Color, at: Vector2) -> void:
	var font: Font = get_theme_font(&"font", &"Label")
	var font_size: int = 18
	var base: Vector2 = at + Vector2(0, font_size)
	draw_string_outline(font, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 5, Color(0.02, 0.02, 0.06))
	draw_string(font, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, colour)


func _draw_legend() -> void:
	var font: Font = get_theme_font(&"font", &"Label")
	var font_size: int = 19
	var x: float = 6.0
	var y: float = size.y - legend_height / 2.0
	for entry: Array in LEGEND:
		if not _kinds.has(entry[1]):
			continue
		_draw_marker(entry[1], Vector2(x + marker_radius, y), false)
		x += marker_radius * 2.0 + 6.0
		draw_string_outline(font, Vector2(x, y + font_size * 0.35), entry[0], HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 5, Color(0.02, 0.02, 0.06))
		draw_string(font, Vector2(x, y + font_size * 0.35), entry[0], HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(0.9, 0.92, 1.0))
		x += font.get_string_size(entry[0], HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x + 16.0
