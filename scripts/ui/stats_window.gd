class_name StatsWindow
extends GameWindow
## The character sheet (C): a header with level, class and experience; tiles with HP, MP, damage,
## critical, defense, speed and jump; and the four stats, each with big buttons to spend ability
## points and a line saying what the next point would give. "Auto" spends every point on the
## class's main stat. Laid out for a finger as much as for a mouse.

const STAT_INFO: Dictionary[StringName, Array] = {
	&"might": ["Might", "Damage for Warriors and Wanderers."],
	&"finesse": ["Finesse", "Steadier hits and more critical hits. Damage for Archers and Thieves."],
	&"focus": ["Focus", "More MP for skills. Damage for Mages."],
	&"vitality": ["Vitality", "More HP."],
}
## Colour of each stat's marker.
const STAT_COLORS: Dictionary[StringName, Color] = {
	&"might": Color(1.0, 0.5, 0.4), &"finesse": Color(0.5, 0.95, 0.6),
	&"focus": Color(0.55, 0.7, 1.0), &"vitality": Color(1.0, 0.75, 0.4),
}
const PLUS: Texture2D = preload("res://assets/ui/plus.png")
const PANEL: Texture2D = preload("res://assets/ui/panel.png")
const BADGE: Texture2D = preload("res://assets/ui/badge.png")
const GAUGE_UNDER: Texture2D = preload("res://assets/ui/gauge_under.png")
const GAUGE_OVER: Texture2D = preload("res://assets/ui/gauge_over.png")
const GAUGE_XP: Texture2D = preload("res://assets/ui/gauge_xp.png")
const MUTED: Color = Color(0.7, 0.72, 0.85)
## Tiles in the summary: [id, label].
const TILES: Array[Array] = [
	[&"hp", "HP"], [&"mp", "MP"], [&"damage", "Damage"], [&"crit", "Critical"],
	[&"defense", "Defense"], [&"speed", "Speed"], [&"jump", "Jump"], [&"embers", "Embers"],
]

@export_group("Layout")
## Height of one stat row (1920x1080 layout pixels).
@export var stat_row_height: float = 104.0
## Size of a "+" button (big enough for a thumb on a phone).
@export var plus_size: float = 72.0

var _name_label: Label
var _class_label: Label
var _level_label: Label
var _xp_bar: TextureProgressBar
var _xp_text: Label
var _tiles: Dictionary[StringName, Label] = {}
var _values: Dictionary[StringName, Label] = {}
var _effects: Dictionary[StringName, Label] = {}
var _main_marks: Dictionary[StringName, Label] = {}
var _buttons: Dictionary[StringName, Array] = {}
var _points: Label
var _auto: Button


func _ready() -> void:
	window_title = "Character"
	super._ready()
	_build_header()
	_build_tiles()
	var y: float = 392.0
	for stat_name: StringName in GameState.STAT_NAMES:
		_add_stat_row(stat_name, y)
		y += stat_row_height
	_build_footer()
	GameState.stats_changed.connect(_refresh)
	GameState.equipment_changed.connect(_refresh)
	GameState.job_changed.connect(func(_j: StringName) -> void: _refresh())
	GameState.xp_changed.connect(func(_l: int, _x: int, _n: int) -> void: _refresh())
	GameState.mana_changed.connect(func(_c: int, _m: int) -> void: _refresh())
	GameState.embers_changed.connect(func(_a: int) -> void: _refresh())
	opened.connect(_refresh)
	_refresh()


static func make_panel(at: Vector2, panel_size: Vector2) -> NinePatchRect:
	var box := NinePatchRect.new()
	box.texture = PANEL
	box.patch_margin_left = 20
	box.patch_margin_top = 20
	box.patch_margin_right = 20
	box.patch_margin_bottom = 20
	box.position = at
	box.size = panel_size
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return box


func _build_header() -> void:
	var badge := TextureRect.new()
	badge.texture = BADGE
	badge.position = Vector2(28, 64)
	badge.size = Vector2(112, 112)
	badge.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	add_child(badge)
	var lv: Label = make_label("LV.", 18, GOLD, 4)
	lv.position = Vector2(0, 16)
	lv.size = Vector2(112, 24)
	lv.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	badge.add_child(lv)
	_level_label = make_label("", 44, Color.WHITE, 7)
	_level_label.position = Vector2(0, 34)
	_level_label.size = Vector2(112, 60)
	_level_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	badge.add_child(_level_label)
	_name_label = make_label("", 38, Color.WHITE, 7)
	_name_label.position = Vector2(160, 62)
	add_child(_name_label)
	_class_label = make_label("", 24, GOLD, 5)
	_class_label.position = Vector2(162, 110)
	add_child(_class_label)
	_xp_bar = TextureProgressBar.new()
	_xp_bar.texture_under = GAUGE_UNDER
	_xp_bar.texture_over = GAUGE_OVER
	_xp_bar.texture_progress = GAUGE_XP
	_xp_bar.nine_patch_stretch = true
	_xp_bar.stretch_margin_left = 16
	_xp_bar.stretch_margin_right = 16
	_xp_bar.stretch_margin_top = 8
	_xp_bar.stretch_margin_bottom = 8
	_xp_bar.position = Vector2(162, 146)
	_xp_bar.size = Vector2(size.x - 200, 36)
	_xp_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_xp_bar)
	_xp_text = make_label("", 20, Color.WHITE, 5)
	_xp_text.size = _xp_bar.size
	_xp_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_xp_text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_xp_bar.add_child(_xp_text)


func _build_tiles() -> void:
	var columns: int = 4
	var gap: float = 10.0
	var tile_size := Vector2((size.x - 56 - gap * (columns - 1)) / columns, 92)
	for i: int in TILES.size():
		var at := Vector2(28 + (i % columns) * (tile_size.x + gap), 196 + (i / columns) * (tile_size.y + gap))
		var tile: NinePatchRect = make_panel(at, tile_size)
		add_child(tile)
		var caption: Label = make_label(TILES[i][1], 19, MUTED, 0)
		caption.position = Vector2(16, 8)
		tile.add_child(caption)
		var value: Label = make_label("", 30, Color.WHITE, 5)
		value.position = Vector2(16, 36)
		value.size = Vector2(tile_size.x - 28, 44)
		tile.add_child(value)
		_tiles[TILES[i][0]] = value


func _add_stat_row(stat_name: StringName, y: float) -> void:
	var row: NinePatchRect = make_panel(Vector2(28, y), Vector2(size.x - 56, stat_row_height - 8))
	add_child(row)
	var marker := ColorRect.new()
	marker.color = STAT_COLORS[stat_name]
	marker.position = Vector2(14, 16)
	marker.size = Vector2(8, stat_row_height - 40)
	row.add_child(marker)
	var info: Array = STAT_INFO[stat_name]
	var name_label: Label = make_label(info[0], 30, Color.WHITE, 6)
	name_label.position = Vector2(34, 8)
	row.add_child(name_label)
	var main: Label = make_label("MAIN", 17, Color(0.15, 0.1, 0.02), 0)
	main.position = Vector2(176, 16)
	main.size = Vector2(64, 26)
	main.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var main_back := ColorRect.new()
	main_back.color = GOLD
	main_back.size = main.size
	main_back.show_behind_parent = true
	main.add_child(main_back)
	row.add_child(main)
	_main_marks[stat_name] = main
	var effect: Label = make_label(info[1], 19, MUTED, 0)
	effect.position = Vector2(34, 50)
	effect.size = Vector2(row.size.x - 400, 40)
	effect.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	row.add_child(effect)
	_effects[stat_name] = effect
	row.tooltip_text = "%s: %s" % info
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	var value: Label = make_label("", 34, GOLD, 6)
	value.position = Vector2(row.size.x - 360, 12)
	value.size = Vector2(170, 44)
	value.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	row.add_child(value)
	_values[stat_name] = value
	var plus := TextureButton.new()
	plus.texture_normal = PLUS
	plus.ignore_texture_size = true
	plus.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	plus.position = Vector2(row.size.x - 176, (row.size.y - plus_size) / 2)
	plus.size = Vector2(plus_size, plus_size)
	plus.tooltip_text = "Spend 1 point on %s" % info[0]
	plus.pressed.connect(func() -> void: spend(stat_name, 1))
	row.add_child(plus)
	var five: Button = make_button("+5", 24)
	five.position = Vector2(row.size.x - 96, (row.size.y - plus_size) / 2)
	five.size = Vector2(80, plus_size)
	five.focus_mode = Control.FOCUS_NONE
	five.tooltip_text = "Spend up to 5 points on %s" % info[0]
	five.pressed.connect(func() -> void: spend(stat_name, 5))
	row.add_child(five)
	_buttons[stat_name] = [plus, five]


func _build_footer() -> void:
	var y: float = size.y - 92
	_points = make_label("", 30, GOLD, 6)
	_points.position = Vector2(34, y + 12)
	add_child(_points)
	_auto = make_button("", 22)
	_auto.position = Vector2(size.x - 330, y)
	_auto.size = Vector2(300, 66)
	_auto.focus_mode = Control.FOCUS_NONE
	_auto.tooltip_text = "Puts every ability point into your class's main stat."
	_auto.pressed.connect(func() -> void:
		if GameState.auto_assign() > 0:
			Audio.play_sfx(&"ui_click"))
	add_child(_auto)


## Spends up to `count` ability points on a stat. Returns how many were spent.
func spend(stat_name: StringName, count: int) -> int:
	var spent: int = 0
	while spent < count and GameState.add_stat_point(stat_name):
		spent += 1
	if spent > 0:
		Audio.play_sfx(&"ui_click")
	return spent


## What one more point changes, as a short line: "Next point: Damage +3 to +4, Critical +1%".
static func point_effect_text(before: Dictionary, after: Dictionary, job_name: String = "your class") -> String:
	var parts: Array[String] = []
	var low: int = (after["damage"] as Vector2i).x - (before["damage"] as Vector2i).x
	var high: int = (after["damage"] as Vector2i).y - (before["damage"] as Vector2i).y
	if low != 0 or high != 0:
		parts.append("Damage +%s" % Fmt.num(high) if low == high else "Damage +%s to +%s" % [Fmt.num(mini(low, high)), Fmt.num(maxi(low, high))])
	var crit: float = (float(after["crit"]) - float(before["crit"])) * 100.0
	if crit > 0.05:
		parts.append("Critical +%s%%" % String.num(crit, 1).trim_suffix(".0"))
	if int(after["max_hp"]) != int(before["max_hp"]):
		parts.append("HP +%s" % Fmt.num(int(after["max_hp"]) - int(before["max_hp"])))
	if int(after["max_mp"]) != int(before["max_mp"]):
		parts.append("MP +%s" % Fmt.num(int(after["max_mp"]) - int(before["max_mp"])))
	return "Next point: " + (", ".join(parts) if not parts.is_empty() else "does nothing for " + job_name)


func _refresh() -> void:
	if not is_node_ready():
		return
	_name_label.text = GameState.character_name
	var role: String = Jobs.INFO.get(GameState.job, {}).get("role", "")
	if Jobs.path_belongs(GameState.job, GameState.job_path):  # "Bulwark  -  Warrior, Shield and guard"
		role = Jobs.name_of(GameState.job) + ", " + Jobs.PATHS[GameState.job_path]["role"]
	_class_label.text = Jobs.title_of(GameState.job, GameState.job_path) + ("  -  " + role if role != "" else "")
	_level_label.text = str(GameState.level)
	var needed: int = GameState.xp_to_next(GameState.level)
	_xp_bar.max_value = maxi(1, needed)
	_xp_bar.value = GameState.xp
	_xp_text.text = "EXP  %s / %s  (%.1f%%)" % [Fmt.num(GameState.xp), Fmt.num(needed), 100.0 * GameState.xp / maxf(1.0, needed)]
	var spread: Vector2i = GameState.damage_range()
	var player: Node = get_tree().get_first_node_in_group("player") if is_inside_tree() else null
	_tiles[&"hp"].text = "%s / %s" % [Fmt.num((player as Player).health.current), Fmt.num(GameState.max_hp())] if player is Player else Fmt.num(GameState.max_hp())
	_tiles[&"mp"].text = "%s / %s" % [Fmt.num(GameState.mana), Fmt.num(GameState.max_mana())]
	_tiles[&"damage"].text = "%s - %s" % [Fmt.num(spread.x), Fmt.num(spread.y)]
	_tiles[&"crit"].text = "%d%%" % int(round(GameState.crit_chance() * 100.0))
	_tiles[&"defense"].text = "%d%%" % int(round(GameState.defense() * 100.0))
	_tiles[&"speed"].text = "%d%%" % int(round(GameState.speed_multiplier() * 100.0))
	_tiles[&"jump"].text = "%d%%" % int(round(GameState.jump_multiplier() * 100.0))
	_tiles[&"embers"].text = Fmt.num(GameState.embers)
	var main: StringName = Jobs.main_stat(GameState.job)
	var has_points: bool = GameState.ability_points > 0
	for stat_name: StringName in GameState.STAT_NAMES:
		var from_gear: int = GameState.gear_total(stat_name)
		_values[stat_name].text = Fmt.num(GameState.stat(stat_name)) + (" (+%s)" % Fmt.num(from_gear) if from_gear != 0 else "")
		_main_marks[stat_name].visible = stat_name == main
		var preview: Dictionary = GameState.preview_stat_point(stat_name)
		_effects[stat_name].text = point_effect_text(preview["before"], preview["after"], Jobs.plural_of(GameState.job))
		_effects[stat_name].add_theme_color_override("font_color", Color(0.6, 0.95, 0.7) if has_points else MUTED)
		for button: BaseButton in _buttons[stat_name]:
			button.disabled = not has_points
			button.modulate = Color.WHITE if has_points else Color(0.45, 0.45, 0.5)
	_points.text = "Ability points: %d" % GameState.ability_points
	_auto.text = "Auto: all to %s" % STAT_INFO[main][0]
	_auto.disabled = not has_points
