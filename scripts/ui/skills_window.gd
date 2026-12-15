class_name SkillsWindow
extends GameWindow
## Your class's skills (K): each with its icon, rank, what it does at this rank, and a "+" to spend
## a skill point. Drag an icon onto a quick slot to put the skill on a key. Before level 10 it
## tells you when you can choose a class; at level 10 it offers the class choice.

signal choose_class_requested

const PLUS: Texture2D = preload("res://assets/ui/plus.png")
const PANEL: Texture2D = preload("res://assets/ui/panel.png")
const ROW_HEIGHT: float = 150.0

var _header: Label
var _points: Label
var _rows := Control.new()
var _choose: Button


func _ready() -> void:
	window_title = "Skills"
	super._ready()
	_header = make_label("", 26, SOFT, 0)
	_header.position = Vector2(28, 66)
	_header.size = Vector2(size.x - 56, 40)
	add_child(_header)
	_rows.position = Vector2(20, 112)
	_rows.size = Vector2(size.x - 40, ROW_HEIGHT * 3)
	add_child(_rows)
	_points = make_label("", 26, GOLD, 6)
	_points.position = Vector2(28, size.y - 112)
	add_child(_points)
	var hint: Label = make_label("Drag a skill onto a quick slot (1-6) to use it with that key.", 19,
		Color(0.7, 0.72, 0.85), 0)
	hint.position = Vector2(28, size.y - 70)
	add_child(hint)
	_choose = make_button("Choose your class")
	_choose.position = Vector2(size.x / 2.0 - 170, 300)
	_choose.size = Vector2(340, 72)
	_choose.pressed.connect(func() -> void: choose_class_requested.emit())
	add_child(_choose)
	GameState.skills_changed.connect(_refresh)
	GameState.job_changed.connect(func(_job: StringName) -> void: _refresh())
	GameState.leveled_up.connect(func(_level: int) -> void: _refresh())
	GameState.mana_changed.connect(func(_c: int, _m: int) -> void: _refresh_points())
	opened.connect(_refresh)
	_refresh()


func _refresh() -> void:
	for child: Node in _rows.get_children():
		child.queue_free()
	var skills: Array[StringName] = Jobs.skills_of(GameState.job)
	if skills.is_empty():
		_header.text = "You are a Wanderer.\nAt level %d you choose a class: Blade, Ink or Wind,\neach with its own skills." % Jobs.ADVANCE_LEVEL
		_header.size.y = 120
		_choose.visible = GameState.can_choose_job()
	else:
		_header.text = "%s - %s" % [Jobs.name_of(GameState.job), Jobs.INFO[GameState.job]["role"]]
		_choose.visible = false
		for i: int in skills.size():
			_rows.add_child(_make_row(SkillData.find(skills[i]), i * ROW_HEIGHT))
	_refresh_points()


func _refresh_points() -> void:
	_points.visible = GameState.job != Jobs.WANDERER
	_points.text = "Skill points: %d" % GameState.skill_points


func _make_row(skill: SkillData, y: float) -> Control:
	var rank: int = GameState.skill_rank(skill.id)
	var row := NinePatchRect.new()
	row.texture = PANEL
	row.patch_margin_left = 20
	row.patch_margin_top = 20
	row.patch_margin_right = 20
	row.patch_margin_bottom = 20
	row.position = Vector2(0, y)
	row.size = Vector2(_rows.size.x, ROW_HEIGHT - 12)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var icon := SkillIcon.new()
	icon.skill = skill
	icon.position = Vector2(18, 24)
	icon.size = Vector2(88, 88)
	row.add_child(icon)
	var title: Label = make_label(skill.display_name, 28, Color.WHITE, 6)
	title.position = Vector2(124, 12)
	row.add_child(title)
	var level: Label = make_label("%d / %d" % [rank, skill.max_rank], 26, GOLD, 6)
	level.position = Vector2(row.size.x - 210, 12)
	level.size = Vector2(110, 36)
	level.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	row.add_child(level)
	var about: Label = make_label(skill.description, 18, SOFT, 0)
	about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	about.position = Vector2(124, 50)
	about.size = Vector2(row.size.x - 250, 50)
	row.add_child(about)
	var numbers_text: String = skill.describe(rank) if rank > 0 else "Rank 1: " + skill.describe(1)
	if not skill.is_active():
		numbers_text = "Passive  -  " + numbers_text
	var numbers: Label = make_label(numbers_text, 18,
		Color(0.6, 0.95, 0.7) if rank > 0 else Color(0.62, 0.64, 0.76), 0)
	numbers.position = Vector2(124, 102)
	row.add_child(numbers)
	var plus := TextureButton.new()
	plus.texture_normal = PLUS
	plus.position = Vector2(row.size.x - 84, 40)
	plus.size = Vector2(56, 56)
	plus.ignore_texture_size = true
	plus.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	var can_add: bool = GameState.skill_points > 0 and rank < skill.max_rank
	plus.disabled = not can_add
	plus.modulate = Color.WHITE if can_add else Color(0.4, 0.4, 0.45)
	plus.pressed.connect(func() -> void:
		if GameState.add_skill_point(skill.id):
			Audio.play_sfx(&"ui_click"))
	row.add_child(plus)
	icon.modulate = Color.WHITE if rank > 0 else Color(0.45, 0.45, 0.55)
	return row


## A skill's icon in the window; drag it to a quick slot.
class SkillIcon:
	extends TextureRect

	var skill: SkillData

	func _ready() -> void:
		texture = skill.icon
		expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tooltip_text = skill.display_name

	func _get_drag_data(_at_position: Vector2) -> Variant:
		if not skill.is_active() or GameState.skill_rank(skill.id) <= 0:
			return null
		var preview := TextureRect.new()
		preview.texture = skill.icon
		preview.size = Vector2(64, 64)
		preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		preview.modulate.a = 0.85
		set_drag_preview(preview)
		return {"skill_id": skill.id}
