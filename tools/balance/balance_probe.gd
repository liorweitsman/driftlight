extends SceneTree
## Prints how many hits a typical hero needs to defeat each creature and boss at the level of the maps
## it lives on, and how much of the hero's HP one of its blows takes. Run it after changing creature
## or gear numbers:
##   godot --headless --path . -s res://tools/balance/balance_probe.gd
## The "typical hero" is a fresh character of each class at that level with every ability point in its
## main stat and the strongest weapon and armour it may wear (plain rolls, no scrolls, no buffs).
## With `-- apply` it also writes each field creature's health, blow damage and EXP from the targets below
## into its scene (scenes/enemies/<kind>.tscn), and prints the boss numbers for tools/data/build_bosses.py.

const CLASSES: Array[StringName] = [&"blade", &"wind", &"thief", &"ink"]
const BOSSES: Array[String] = ["prism_warden", "anchor_warden", "galebrow", "hollowhart", "coralback", "sunscarab", "rimeback"]

## Normal hits a field creature takes at its level: HITS_BASE + level * HITS_PER_LEVEL.
const HITS_BASE: float = 4.0
const HITS_PER_LEVEL: float = 0.05
## Share of the hero's HP one creature blow takes: BLOW_BASE + level * BLOW_PER_LEVEL.
const BLOW_BASE: float = 0.15
const BLOW_PER_LEVEL: float = 0.0012
## Kills of creatures at your level per level: KILLS_BASE + level * KILLS_PER_LEVEL.
const KILLS_BASE: float = 8.0
const KILLS_PER_LEVEL: float = 3.0
## Normal hits a boss takes (skills hit 1.5-3x harder): BOSS_HITS_BASE + level * BOSS_HITS_PER_LEVEL.
const BOSS_HITS_BASE: float = 40.0
const BOSS_HITS_PER_LEVEL: float = 0.5
## Share of the hero's HP a boss's body blow and its hazards take.
const BOSS_BLOW: float = 0.26
const BOSS_HAZARD: float = 0.2
## Share of the boss level's EXP bar a boss gives (one gain never gives more than one level anyway).
const BOSS_XP: float = 0.5


var _done: bool = false


func _process(_delta: float) -> bool:
	if not _done:
		_done = true
		_probe()
	return true


func _probe() -> void:
	var state: Node = root.get_node("GameState")
	state.progress_enabled = false
	state.autosave_enabled = false
	var apply: bool = "apply" in OS.get_cmdline_user_args()
	var levels_only: bool = "levels" in OS.get_cmdline_user_args()
	print("kind              Lv     HP  hits(avg of classes)  blow%%HP  xp  kills/level   hits W/A/T/M")
	for row: Array in creature_levels():
		var kind: String = row[0]
		var level: int = row[1]
		var scene: Node = (load("res://scenes/enemies/%s.tscn" % kind) as PackedScene).instantiate()
		var hp: int = int(scene.get_node("Health").get("max_health"))
		var blow: int = _blow(scene)
		var hits: float = 0.0
		var share: float = 0.0
		var xp: int = int(scene.get("xp_reward"))
		if (apply or levels_only) and kind not in BOSSES:
			write_level(kind, level)
		if apply:
			var hit: float = 0.0
			var life: float = 0.0
			for job: StringName in CLASSES:
				setup_hero(state, job, level)
				hit += average_hit(state) / CLASSES.size()
				life += state.max_hp() / (1.0 - state.defense()) / CLASSES.size()
			var boss: bool = kind in BOSSES
			var want_hits: float = BOSS_HITS_BASE + level * BOSS_HITS_PER_LEVEL if boss else HITS_BASE + level * HITS_PER_LEVEL
			var new_hp: int = nice(hit * want_hits)
			var new_blow: int = maxi(1, roundi(life * (BOSS_BLOW if boss else BLOW_BASE + level * BLOW_PER_LEVEL)))
			var bar: float = float(state.xp_to_next(level))
			var new_xp: int = maxi(1, roundi(bar * BOSS_XP if boss else bar / (KILLS_BASE + KILLS_PER_LEVEL * level)))
			if boss:
				print("  boss %s: health=%d, contact=%d, hazard=%d, xp=%d" % [kind, new_hp, new_blow,
					roundi(life * BOSS_HAZARD), new_xp])
			else:
				write_scene(kind, new_hp, new_blow, new_xp)
				hp = new_hp
				blow = new_blow
				xp = new_xp
		hits = 0.0
		share = 0.0
		var each: Array[String] = []
		for job: StringName in CLASSES:
			setup_hero(state, job, level)
			each.append("%.1f" % (hp / average_hit(state)))
			hits += hp / average_hit(state) / CLASSES.size()
			share += blow * (1.0 - state.defense()) / float(state.max_hp()) / CLASSES.size()
		print("%-16s %3d %7d  %6.1f              %5.0f%%  %4d  %6.1f       %s" % [kind, level, hp, hits, share * 100.0, xp,
			float(state.xp_to_next(level)) / maxf(1.0, xp), "/".join(each)])
		scene.free()
	quit()


## Rounds to two significant digits (1234 -> 1200), so the numbers read cleanly.
static func nice(value: float) -> int:
	var step: float = pow(10.0, maxf(0.0, floorf(log(maxf(value, 1.0)) / log(10.0)) - 1.0))
	return maxi(1, int(roundf(value / step) * step))


## Writes a field creature's level (shown on its name tag) into its scene file, just before its EXP.
static func write_level(kind: String, level: int) -> void:
	var path: String = "res://scenes/enemies/%s.tscn" % kind
	var text: String = FileAccess.get_file_as_string(path)
	var line: RegEx = RegEx.create_from_string("(?m)^level = \\d+\n")
	text = line.sub(text, "")
	text = RegEx.create_from_string("(?m)^xp_reward = ").sub(text, "level = %d\nxp_reward = " % level)
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)


## Writes a creature's health, contact damage and EXP into its scene file.
static func write_scene(kind: String, hp: int, blow: int, xp: int) -> void:
	var path: String = "res://scenes/enemies/%s.tscn" % kind
	var text: String = FileAccess.get_file_as_string(path)
	text = RegEx.create_from_string("(?m)^max_health = \\d+").sub(text, "max_health = %d" % hp)
	text = RegEx.create_from_string("(?m)^xp_reward = \\d+").sub(text, "xp_reward = %d" % xp)
	# The ContactHitbox block runs from its [node] line to the next blank line: set or add its damage.
	var start: int = text.find("[node name=\"ContactHitbox\"")
	if start >= 0:
		var end: int = text.find("\n\n", start)
		var block: String = text.substr(start, end - start)
		var damage: RegEx = RegEx.create_from_string("(?m)^damage = \\d+")
		block = damage.sub(block, "damage = %d" % blow) if damage.search(block) != null else block + "\ndamage = %d" % blow
		text = text.substr(0, start) + block + text.substr(end)
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)


## Each creature kind with the lowest level of the maps it's placed on, lowest first.
static func creature_levels() -> Array[Array]:
	var found: Dictionary = {}
	for entry: Dictionary in WorldAtlas.all_maps():
		var levels: String = String(entry.get("levels", ""))
		if not levels.substr(0, 1).is_valid_int():
			continue
		var low: int = int(levels.split("-")[0])
		var text: String = FileAccess.get_file_as_string(entry["path"])
		for match_at: RegExMatch in RegEx.create_from_string("scenes/enemies/([a-z_]+)\\.tscn").search_all(text):
			var kind: String = match_at.get_string(1)
			found[kind] = mini(int(found.get(kind, 999)), low)
	var out: Array[Array] = []
	for kind: String in found:
		out.append([kind, found[kind]])
	out.sort_custom(func(a: Array, b: Array) -> bool: return a[1] < b[1])
	return out


## A fresh hero of `job` at `level`: points in the main stat, best gear it can wear.
static func setup_hero(state: Node, job: StringName, level: int) -> void:
	state.reset()
	state.progress_enabled = false
	state.job = job if level >= Jobs.ADVANCE_LEVEL else Jobs.WANDERER
	state.level = level
	state.ability_points = state.ability_points_per_level * (level - 1)
	state.auto_assign()
	var best: Dictionary = {}
	for file: String in DirAccess.get_files_at(ItemData.FOLDER):
		var item: ItemData = ItemData.find(StringName(file.get_basename().replace(".remap", "")))
		if item == null or not item.is_gear() or item.required_level > level:
			continue
		if ItemData.wear_problem(item, level, state.job) != "":
			continue
		var score: int = item.attack * 10 + item.defense + item.gear_value(Jobs.main_stat(state.job))
		if score > int(best.get(item.slot, [-1])[0]):
			best[item.slot] = [score, item]
	for slot: int in best:
		var item: ItemData = best[slot][1]
		state.equipped[slot] = item.id


## The average normal hit, crits included.
static func average_hit(state: Node) -> float:
	var spread: Vector2i = state.damage_range()
	var crit: float = state.crit_chance()
	return (spread.x + spread.y) / 2.0 * (1.0 + crit * (state.crit_multiplier - 1.0))


## Damage of the creature's body blow (its Hitbox).
static func _blow(scene: Node) -> int:
	for child: Node in scene.find_children("*", "", true, false):
		if child is Hitbox:
			return (child as Hitbox).damage
	return 0
