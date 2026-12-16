class_name WorldMapWindow
extends GameWindow
## The World Map (M): the painted sky with its continents, a pin for every map you've found, the
## paths between them, and a marker where you are. Hover or tap a pin to see its name and levels.
## Continents you haven't reached show as uncharted.

const MAP_TEXTURE: Texture2D = preload("res://assets/ui/world_map.png")
## Top-left of the painted map inside the window (window pixels).
const MAP_ORIGIN: Vector2 = Vector2(30, 64)

@export_group("Look")
## Radius of a field map's pin (map pixels).
@export var pin_radius: float = 9.0
## Radius of a town's pin (map pixels).
@export var town_pin_radius: float = 14.0
## How close the mouse must be to a pin to show its name (map pixels).
@export var hover_distance: float = 20.0
## How close a tap must land to a pin to pick it, in map pixels (fingers are less precise).
@export var tap_distance: float = 44.0
## "You are here" pulses per second.
@export var marker_pulse_speed: float = 1.2
@export_group("")

var _canvas := Control.new()
var _info: Label
var _labels: Array[Label] = []
var _links: Array[Array] = []
var _hovered: Dictionary = {}
var _time: float = 0.0


func _ready() -> void:
	window_title = "World Map"
	super._ready()
	var art := TextureRect.new()
	art.texture = MAP_TEXTURE
	art.position = MAP_ORIGIN
	art.size = Vector2(1440, 720)
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(art)
	_canvas.position = MAP_ORIGIN
	_canvas.size = Vector2(1440, 720)
	_canvas.mouse_filter = Control.MOUSE_FILTER_STOP
	_canvas.draw.connect(_draw_map)
	_canvas.gui_input.connect(_on_canvas_input)
	add_child(_canvas)
	_info = make_label("", 24, SOFT, 0)
	_info.position = Vector2(34, 792)
	_info.size = Vector2(1432, 34)
	add_child(_info)
	opened.connect(_rebuild)


func _process(delta: float) -> void:
	if visible:
		_time += delta
		_canvas.queue_redraw()


## Re-reads what you've visited and where you are (called each time the window opens).
func _rebuild() -> void:
	if _links.is_empty():
		_links = WorldAtlas.links()
	for label: Label in _labels:
		label.queue_free()
	_labels.clear()
	for continent: Dictionary in WorldAtlas.CONTINENTS:
		var charted: bool = continent["maps"].any(func(m: Dictionary) -> bool: return m["path"] in GameState.visited_rooms)
		var title: String = continent["name"] + ("   Lv " + continent["levels"] if charted else "\n(uncharted)")
		var label: Label = make_label(title, 34 if charted else 30, GOLD if charted else Color(0.85, 0.85, 0.95, 0.75), 8)
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.size = Vector2(440, 90)
		label.position = continent["label_at"] - Vector2(220, 20)
		_canvas.add_child(label)
		_labels.append(label)
	for map: Dictionary in WorldAtlas.all_maps():
		# Towns and where you are get a name; other maps show theirs when you hover the pin.
		if not map["path"] in GameState.visited_rooms or not (map.get("town", false) or map["path"] == _current_room()):
			continue
		var name_label: Label = make_label(map["name"], 22 if map.get("town", false) else 18, Color.WHITE, 6)
		name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		name_label.size = Vector2(200, 28)
		name_label.position = map["at"] + Vector2(-100, (town_pin_radius if map.get("town", false) else pin_radius) + 4)
		_canvas.add_child(name_label)
		_labels.append(name_label)
	_show_info({})


func _draw_map() -> void:
	var maps: Dictionary = {}
	for map: Dictionary in WorldAtlas.all_maps():
		maps[map["path"]] = map
	for link: Array in _links:
		var a: Dictionary = maps.get(link[0], {})
		var b: Dictionary = maps.get(link[1], {})
		if a.is_empty() or b.is_empty():
			continue
		var known: bool = a["path"] in GameState.visited_rooms or b["path"] in GameState.visited_rooms
		if known:
			_canvas.draw_dashed_line(a["at"], b["at"], Color(1, 0.9, 0.6, 0.85), 4.0, 10.0)
	for map: Dictionary in maps.values():
		var visited: bool = map["path"] in GameState.visited_rooms
		var near_known: bool = visited or _links.any(func(l: Array) -> bool:
			return (l[0] == map["path"] and l[1] in GameState.visited_rooms) or (l[1] == map["path"] and l[0] in GameState.visited_rooms))
		if not near_known:
			continue
		var at: Vector2 = map["at"]
		var town: bool = map.get("town", false)
		var radius: float = town_pin_radius if town else pin_radius
		var fill: Color = (Color(1, 0.82, 0.35) if town else Color(0.55, 0.85, 1.0)) if visited else Color(0.55, 0.55, 0.65)
		if town:
			var diamond := PackedVector2Array([at + Vector2(0, -radius - 3), at + Vector2(radius + 3, 0),
				at + Vector2(0, radius + 3), at + Vector2(-radius - 3, 0)])
			_canvas.draw_colored_polygon(diamond, Color(0.12, 0.1, 0.2))
			_canvas.draw_colored_polygon(_shrink(diamond, at, 0.72), fill)
		else:
			_canvas.draw_circle(at, radius + 3, Color(0.12, 0.1, 0.2))
			_canvas.draw_circle(at, radius, fill)
			_canvas.draw_circle(at + Vector2(-radius * 0.3, -radius * 0.3), radius * 0.35, Color(1, 1, 1, 0.6))
		if not visited:
			_canvas.draw_string(get_theme_default_font(), at + Vector2(-5, 7), "?", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color.WHITE)
		if not _hovered.is_empty() and _hovered["path"] == map["path"]:
			_canvas.draw_arc(at, radius + 7, 0, TAU, 32, Color(1, 1, 1, 0.9), 3.0)
	var here: Dictionary = maps.get(_current_room(), {})
	if not here.is_empty():
		var pulse: float = 0.5 + 0.5 * sin(_time * TAU * marker_pulse_speed)
		var at: Vector2 = here["at"]
		_canvas.draw_arc(at, 22 + pulse * 8, 0, TAU, 40, Color(1, 0.45, 0.35, 1.0 - pulse * 0.6), 4.0)
		var bob: float = -pulse * 5.0
		var arrow := PackedVector2Array([at + Vector2(-11, -42 + bob), at + Vector2(11, -42 + bob), at + Vector2(0, -24 + bob)])
		_canvas.draw_colored_polygon(arrow, Color(1, 0.45, 0.35))
		_canvas.draw_polyline(arrow + PackedVector2Array([arrow[0]]), Color(0.15, 0.08, 0.1), 3.0)


static func _shrink(points: PackedVector2Array, center: Vector2, factor: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	for point: Vector2 in points:
		out.append(center + (point - center) * factor)
	return out


func _current_room() -> String:
	var world: Node = get_tree().get_first_node_in_group("world") if is_inside_tree() else null
	if world != null and world.get("current_room_path") != null:
		return str(world.get("current_room_path"))
	return GameState.location_room


func _on_canvas_input(event: InputEvent) -> void:
	# Hovering with a mouse, or tapping on a phone (a tap arrives as a mouse press), picks a pin.
	var at: Vector2
	var reach: float = hover_distance
	if event is InputEventMouseMotion:
		at = (event as InputEventMouseMotion).position
	elif event is InputEventMouseButton and (event as InputEventMouseButton).pressed:
		at = (event as InputEventMouseButton).position
		reach = tap_distance
	else:
		return
	select_pin_near(at, reach)


## Shows the name of the visited pin nearest to a point on the map, if one is within reach.
func select_pin_near(at: Vector2, reach: float) -> void:
	var best: Dictionary = {}
	var best_distance: float = reach
	for map: Dictionary in WorldAtlas.all_maps():
		var distance: float = (map["at"] as Vector2).distance_to(at)
		if distance < best_distance and map["path"] in GameState.visited_rooms:
			best = map
			best_distance = distance
	if best != _hovered:
		_hovered = best
		_show_info(best)


func _show_info(map: Dictionary) -> void:
	if map.is_empty():
		var here: Dictionary = WorldAtlas.find_map(_current_room())
		_info.text = "You are in %s.   Hover or tap a pin to see its name." % here["name"] if not here.is_empty() else ""
		return
	var continent: String = ""
	for c: Dictionary in WorldAtlas.CONTINENTS:
		if c["id"] == map["continent"]:
			continent = c["name"]
	var levels: String = "Town" if map.get("town", false) else "Levels " + map["levels"]
	_info.text = "%s   -   %s   -   %s" % [map["name"], continent, levels]
