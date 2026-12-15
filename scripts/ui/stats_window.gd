class_name StatsWindow
extends GameWindow
## The character's stats (C): level, class, HP, MP, damage and critical chance, and the four
## stats with a "+" to spend ability points earned by levelling up.

const STAT_INFO: Dictionary[StringName, Array] = {
	&"might": ["Might", "Raises the damage of every hit."],
	&"finesse": ["Finesse", "Steadier hits and more critical hits."],
	&"focus": ["Focus", "More MP for skills."],
	&"vitality": ["Vitality", "More HP."],
}
const PLUS: Texture2D = preload("res://assets/ui/plus.png")
const PANEL: Texture2D = preload("res://assets/ui/panel.png")

var _summary: Label
var _values: Dictionary[StringName, Label] = {}
var _buttons: Dictionary[StringName, TextureButton] = {}
var _points: Label
var _hint: Label


func _ready() -> void:
	window_title = "Character"
	super._ready()
	var box := NinePatchRect.new()
	box.texture = PANEL
	box.patch_margin_left = 20
	box.patch_margin_top = 20
	box.patch_margin_right = 20
	box.patch_margin_bottom = 20
	box.position = Vector2(24, 66)
	box.size = Vector2(size.x - 48, 236)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)
	_summary = make_label("", 24, SOFT, 0)
	_summary.position = Vector2(22, 14)
	_summary.size = box.size - Vector2(44, 20)
	box.add_child(_summary)
	var y: float = 322.0
	for stat_name: StringName in GameState.STAT_NAMES:
		_add_stat_row(stat_name, y)
		y += 76.0
	_points = make_label("", 26, GOLD, 6)
	_points.position = Vector2(28, y + 6)
	add_child(_points)
	_hint = make_label("", 19, Color(0.7, 0.72, 0.85), 0)
	_hint.position = Vector2(28, y + 44)
	_hint.size = Vector2(size.x - 56, 60)
	_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_hint)
	GameState.stats_changed.connect(_refresh)
	GameState.xp_changed.connect(func(_l: int, _x: int, _n: int) -> void: _refresh())
	GameState.mana_changed.connect(func(_c: int, _m: int) -> void: _refresh())
	opened.connect(_refresh)
	_refresh()


func _add_stat_row(stat_name: StringName, y: float) -> void:
	var info: Array = STAT_INFO[stat_name]
	var name_label: Label = make_label(info[0], 28, Color.WHITE, 6)
	name_label.position = Vector2(32, y)
	add_child(name_label)
	var about: Label = make_label(info[1], 18, Color(0.7, 0.72, 0.85), 0)
	about.position = Vector2(32, y + 36)
	add_child(about)
	var value: Label = make_label("", 30, GOLD, 6)
	value.position = Vector2(size.x - 250, y)
	value.size = Vector2(140, 40)
	value.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(value)
	_values[stat_name] = value
	var plus := TextureButton.new()
	plus.texture_normal = PLUS
	plus.position = Vector2(size.x - 88, y - 2)
	plus.size = Vector2(52, 52)
	plus.ignore_texture_size = true
	plus.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	plus.pressed.connect(func() -> void:
		if GameState.add_stat_point(stat_name):
			Audio.play_sfx(&"ui_click"))
	add_child(plus)
	_buttons[stat_name] = plus


func _refresh() -> void:
	var spread: Vector2i = GameState.damage_range()
	var player: Node = get_tree().get_first_node_in_group("player") if is_inside_tree() else null
	var hp_text: String = str(GameState.max_hp())
	if player is Player:
		hp_text = "%d / %d" % [(player as Player).health.current, GameState.max_hp()]
	_summary.text = "Level %d  %s\nHP   %s\nMP   %d / %d\nDamage   %d - %d\nCritical   %d%%   Defense   %d%%\nSpeed   %d%%   Jump   %d%%" % [
		GameState.level, Jobs.name_of(GameState.job), hp_text, GameState.mana, GameState.max_mana(), spread.x, spread.y,
		int(round(GameState.crit_chance() * 100.0)), int(round(GameState.defense() * 100.0)),
		int(round(GameState.speed_multiplier() * 100.0)), int(round(GameState.jump_multiplier() * 100.0))]
	for stat_name: StringName in GameState.STAT_NAMES:
		var from_gear: int = GameState.gear_total(stat_name)
		_values[stat_name].text = str(GameState.stat(stat_name)) + (" (+%d)" % from_gear if from_gear != 0 else "")
		_buttons[stat_name].disabled = GameState.ability_points <= 0
		_buttons[stat_name].modulate = Color.WHITE if GameState.ability_points > 0 else Color(0.4, 0.4, 0.45)
	_points.text = "Ability points: %d" % GameState.ability_points
	_hint.text = "You get %d ability points each level. Click + to spend one." % GameState.ability_points_per_level
