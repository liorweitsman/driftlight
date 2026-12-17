class_name QuestPlaces
extends Resource
## Where things are, for quest hints and map markers: which maps each creature lives on, which creatures
## drop each item, and which map each townsperson stands in. Built from the rooms by
## `tools/data/build_quest_places.gd` into data/quest_places.tres (test_quest_ui.gd checks it is current),
## because reading every room while playing would be slow.

const PATH: String = "res://data/quest_places.tres"

## Creature kind_id -> map paths (in WorldAtlas order).
@export var creature_rooms: Dictionary = {}
## Item id -> creature kind_ids that drop it.
@export var drop_creatures: Dictionary = {}
## Townsperson display_name -> map path.
@export var npc_rooms: Dictionary = {}

static var _loaded: QuestPlaces = null


static func get_places() -> QuestPlaces:
	if _loaded == null:
		_loaded = load(PATH) as QuestPlaces if ResourceLoader.exists(PATH) else QuestPlaces.new()
	return _loaded


## Builds the index from every map in WorldAtlas (slow: loads every room and creature).
static func build() -> QuestPlaces:
	var places := QuestPlaces.new()
	var creatures: Dictionary = {}  # enemy scene path -> [kind_id, drops]
	for map: Dictionary in WorldAtlas.all_maps():
		var path: String = map["path"]
		var scene: PackedScene = load(path) as PackedScene
		if scene == null:
			continue
		var state: SceneState = scene.get_state()
		for i: int in state.get_node_count():
			var instance: PackedScene = state.get_node_instance(i)
			if instance != null and instance.resource_path.begins_with("res://scenes/enemies/"):
				if not creatures.has(instance.resource_path):
					creatures[instance.resource_path] = _creature_info(instance)
				var kind: String = creatures[instance.resource_path][0]
				if kind != "":
					var rooms: Array = places.creature_rooms.get(kind, [])
					if not path in rooms:
						rooms.append(path)
					places.creature_rooms[kind] = rooms
			for p: int in state.get_node_property_count(i):
				if state.get_node_property_name(i, p) == &"display_name":
					var who: String = str(state.get_node_property_value(i, p))
					if who != "" and not places.npc_rooms.has(who):
						places.npc_rooms[who] = path
	for info: Array in creatures.values():
		for item_id: String in info[1]:
			var kinds: Array = places.drop_creatures.get(item_id, [])
			if not info[0] in kinds:
				kinds.append(info[0])
			places.drop_creatures[item_id] = kinds
	return places


static func _creature_info(scene: PackedScene) -> Array:
	var node: Node = scene.instantiate()
	var kind: String = str(node.get("kind_id")) if node.get("kind_id") != null else ""
	var drops: Array[String] = []
	var loot: LootTable = node.get("loot") as LootTable
	if loot != null:
		for item_id: StringName in loot.item_ids:
			drops.append(String(item_id))
	node.free()
	return [kind, drops]


## Maps where creatures of `kind` live.
func rooms_of(kind: StringName) -> Array[String]:
	var out: Array[String] = []
	out.assign(creature_rooms.get(String(kind), []))
	return out


## Maps where something that drops `item_id` lives.
func rooms_dropping(item_id: StringName) -> Array[String]:
	var out: Array[String] = []
	for kind: String in drop_creatures.get(String(item_id), []):
		for path: String in rooms_of(StringName(kind)):
			if not path in out:
				out.append(path)
	return out


## The map a townsperson stands in ("" if unknown).
func room_of_npc(who: String) -> String:
	return str(npc_rooms.get(who, ""))


# ---------------------------------------------------------------- hints

## The map the hero is in now (World._load_room sets it), so hints can say "here".
static var here_path: String = ""


## Maps that help with `quest` now: where to hunt or find its drops, or where to hand it in.
func quest_rooms(quest: QuestData) -> Array[String]:
	var out: Array[String] = []
	if quest.kind == QuestData.Kind.DELIVER or GameState.quest_ready(quest):
		var who: String = room_of_npc(quest.turn_in_name())
		if who != "":
			out.append(who)
		return out
	if quest.kind == QuestData.Kind.SLAY:
		return rooms_of(quest.target)
	return rooms_dropping(quest.target)


## The best of `rooms` for a hero of `level`: the one they're in, else the first whose levels suit them,
## else the closest below, else the first.
static func best_room(rooms: Array[String], level: int, here: String = "") -> String:
	if rooms.is_empty():
		return ""
	if here in rooms:
		return here
	var best: String = rooms[0]
	var best_gap: int = 1 << 20
	for path: String in rooms:
		var span: Vector2i = level_span(WorldAtlas.find_map(path).get("levels", ""))
		if span.x < 0:
			continue
		var gap: int = 0 if level >= span.x and level <= span.y else (span.x - level if level < span.x else (level - span.y) * 2)
		if gap < best_gap:
			best_gap = gap
			best = path
	return best


## "5-7" -> (5, 7), "60" -> (60, 60), "60+" -> (60, 999); towns and unknowns -> (-1, -1).
static func level_span(text: String) -> Vector2i:
	var parts: PackedStringArray = text.trim_suffix("+").split("-")
	if parts.is_empty() or not parts[0].is_valid_int():
		return Vector2i(-1, -1)
	var low: int = parts[0].to_int()
	var high: int = parts[1].to_int() if parts.size() > 1 and parts[1].is_valid_int() else (999 if text.ends_with("+") else low)
	return Vector2i(low, high)


## The shown name of a map ("Kite Hill"), without notes like "(boss)".
static func room_name(path: String) -> String:
	var name: String = str(WorldAtlas.find_map(path).get("name", ""))
	var cut: int = name.find(" (")
	return name.substr(0, cut) if cut > 0 else name


## One short line on where to go next, e.g. "Hunt them in Kite Hill", "See Corran in Windlight".
func hint(quest: QuestData) -> String:
	var who: String = quest.turn_in_name()
	if quest.kind == QuestData.Kind.DELIVER or GameState.quest_ready(quest):
		var town: String = room_name(room_of_npc(who))
		var verb: String = "Bring it to" if quest.kind == QuestData.Kind.DELIVER and not GameState.quest_ready(quest) else "See"
		if room_of_npc(who) == here_path and here_path != "":
			return "%s %s here" % [verb, who]
		return "%s %s in %s" % [verb, who, town] if town != "" else "%s %s" % [verb, who]
	var place: String = best_room(quest_rooms(quest), GameState.level, here_path)
	if place == "":
		return "Then see %s" % who
	var where: String = "here" if place == here_path else "in " + room_name(place)
	if quest.kind == QuestData.Kind.SLAY:
		return "Hunt them " + where
	return "Dropped by creatures " + where
