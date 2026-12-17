class_name SkillsWindow
extends GameWindow
## Your class's skills (K). A tab per job advancement; each tab shows its skills as cards (icon,
## name, rank pips and a big "+" to spend a skill point). Tap or hover a card to see it in the
## detail panel: what it does now and at the next rank, its MP and cooldown, and buttons to put it
## on a quick slot (1-6), which works on a phone where dragging is awkward. You can still drag an
## icon onto a quick slot. Before level 10 it says where to choose a class; a locked 2nd-job tab
## says how to choose a path. The movement skills (open at Lv 30) have their own Mobility tab
## (Jobs.skill_tabs).

const PLUS: Texture2D = preload("res://assets/ui/plus.png")
const TAB_ON: Texture2D = preload("res://assets/ui/tab_on.png")
const TAB_OFF: Texture2D = preload("res://assets/ui/tab_off.png")
const MUTED: Color = Color(0.7, 0.72, 0.85)
const LEARNED: Color = Color(0.6, 0.95, 0.7)
const GROWTH: Color = Color(0.6, 0.85, 1.0)
const LOCKED: Color = Color(0.95, 0.6, 0.5)
const KIND_NAMES: Array[String] = ["Active - strike", "Active - shot", "Active - rush", "Buff", "Passive", "Active - step"]

@export_group("Layout")
## Size of one skill card (1920x1080 layout pixels).
@export var card_size: Vector2 = Vector2(306, 312)
## Gap between cards.
@export var card_gap: float = 14.0
## Size of a card's "+" button (big enough for a thumb).
@export var plus_size: float = 76.0
## Width of a job tab (three fit: 1st job, 2nd job, Mobility).
@export var tab_width: float = 262.0

## The skill shown in the detail panel.
var selected: StringName = &""
var _tab: int = 0
var _tab_row := Control.new()
var _cards := Control.new()
## Holds the cards; scrolls when a tab has more than four skills.
var _card_scroll := ScrollContainer.new()
var _points: Label
var _wanderer: Label
var _detail_icon: TextureRect
var _detail_name: Label
var _detail_kind: Label
var _detail_about: Label
var _detail_now: Label
var _detail_next: Label
var _detail_growth: Label
var _slot_title: Label
var _slot_buttons: Array[Button] = []


func _ready() -> void:
	window_title = "Skills"
	super._ready()
	_tab_row.position = Vector2(28, 66)
	add_child(_tab_row)
	_points = make_label("", 30, GOLD, 6)
	_points.position = Vector2(size.x - 330, 66)
	_points.size = Vector2(300, 60)
	_points.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_points.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(_points)
	_card_scroll.position = Vector2(28, 132)
	_card_scroll.size = Vector2(card_size.x * 2 + card_gap + 12, card_size.y * 2 + card_gap)
	_card_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_card_scroll)
	_cards.custom_minimum_size = Vector2(card_size.x * 2 + card_gap, card_size.y * 2 + card_gap)
	_card_scroll.add_child(_cards)
	_wanderer = make_label("", 28, SOFT, 0)
	_wanderer.position = Vector2(40, 160)
	_wanderer.size = Vector2(size.x - 80, 400)
	_wanderer.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_wanderer)
	_build_detail()
	var hint: Label = make_label("Tap a skill to see it here. Put it on 1-6, or on any key in Key Bindings (O).", 20, MUTED, 0)
	hint.position = Vector2(30, size.y - 52)
	add_child(hint)
	GameState.skills_changed.connect(_refresh)
	GameState.job_changed.connect(func(_job: StringName) -> void:
		_tab = 0
		selected = &""
		_refresh())
	GameState.leveled_up.connect(func(_level: int) -> void: _refresh())
	GameState.quick_slots_changed.connect(_refresh_detail)
	opened.connect(_refresh)
	_refresh()


func _build_detail() -> void:
	var x: float = _card_scroll.position.x + _card_scroll.size.x + 12
	var box: NinePatchRect = StatsWindow.make_panel(Vector2(x, 132), Vector2(size.x - x - 28, _card_scroll.size.y))
	box.name = "Detail"
	add_child(box)
	var inner: float = box.size.x - 48
	_detail_icon = TextureRect.new()
	_detail_icon.position = Vector2(24, 24)
	_detail_icon.size = Vector2(112, 112)
	_detail_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	box.add_child(_detail_icon)
	_detail_name = make_label("", 34, Color.WHITE, 6)
	_detail_name.position = Vector2(152, 28)
	_detail_name.size = Vector2(box.size.x - 176, 80)
	_detail_name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_detail_name)
	_detail_kind = make_label("", 22, GOLD, 4)
	_detail_kind.position = Vector2(154, 100)
	box.add_child(_detail_kind)
	_detail_about = make_label("", 23, SOFT, 0)
	_detail_about.position = Vector2(24, 152)
	_detail_about.size = Vector2(inner, 110)
	_detail_about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_detail_about)
	_detail_now = make_label("", 22, LEARNED, 0)
	_detail_now.position = Vector2(24, 268)
	_detail_now.size = Vector2(inner, 64)
	_detail_now.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_detail_now)
	_detail_next = make_label("", 22, Color(1.0, 0.85, 0.5), 0)
	_detail_next.position = Vector2(24, 336)
	_detail_next.size = Vector2(inner, 64)
	_detail_next.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_detail_next)
	_detail_growth = make_label("", 21, GROWTH, 0)
	_detail_growth.name = "Growth"
	_detail_growth.position = Vector2(24, 408)
	_detail_growth.size = Vector2(inner, box.size.y - 130 - 412)
	_detail_growth.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_detail_growth)
	_slot_title = make_label("Put on quick slot:", 22, MUTED, 0)
	_slot_title.position = Vector2(24, box.size.y - 130)
	box.add_child(_slot_title)
	var step: float = minf(76.0, (inner + 8) / GameState.QUICK_SLOT_COUNT)
	for i: int in GameState.QUICK_SLOT_COUNT:
		var button: Button = make_button(str(i + 1), 28)
		button.position = Vector2(24 + i * step, box.size.y - 94)
		button.size = Vector2(step - 8, 70)
		button.focus_mode = Control.FOCUS_NONE
		button.toggle_mode = true
		var index: int = i
		button.pressed.connect(func() -> void: put_on_slot(index))
		box.add_child(button)
		_slot_buttons.append(button)


func _refresh() -> void:
	if not is_node_ready():
		return
	for child: Node in _tab_row.get_children() + _cards.get_children():
		child.get_parent().remove_child(child)  # now, so the new cards keep their names
		child.queue_free()
	var tabs: Array[Array] = Jobs.skill_tabs(GameState.job, GameState.job_path)
	_wanderer.visible = tabs.is_empty()
	_card_scroll.visible = not tabs.is_empty()
	get_node("Detail").visible = not tabs.is_empty()
	_points.visible = not tabs.is_empty()
	if tabs.is_empty():
		_wanderer.text = ("You are a Wanderer.\n\nAt level %d, visit Corran the trainer in Windlight to choose a class: " +
			"Warrior, Archer, Thief or Mage. Each class brings its own skills, and a skill point every level.") % Jobs.ADVANCE_LEVEL
		return
	_tab = clampi(_tab, 0, tabs.size() - 1)
	for i: int in tabs.size():
		_tab_row.add_child(_make_tab(i, tabs[i][0]))
	var skills: Array = tabs[_tab][1]
	_points.text = points_text(GameState.skill_points, GameState.level)
	_points.add_theme_font_size_override("font_size", 22 if _points.text.contains("\n") else 30)
	if skills.is_empty():  # a locked advancement: say how to open it
		_card_scroll.visible = false
		get_node("Detail").visible = false
		_wanderer.visible = true
		_wanderer.text = tabs[_tab][2]
		return
	if selected == &"" or not selected in skills:
		selected = skills[0]
	for i: int in skills.size():
		var at := Vector2((i % 2) * (card_size.x + card_gap), (i / 2) * (card_size.y + card_gap))
		_cards.add_child(_make_card(SkillData.find(skills[i]), at))
	var rows: int = (skills.size() + 1) / 2
	_cards.custom_minimum_size = Vector2(card_size.x * 2 + card_gap, maxf(card_size.y * 2 + card_gap,
		rows * (card_size.y + card_gap) - card_gap))
	_refresh_detail()


## The skill-point counter: the count, or before the first point when they start coming.
static func points_text(points: int, level: int) -> String:
	if level < Jobs.ADVANCE_LEVEL and points <= 0:
		return "No skill points yet:\n1 per level from Lv %d" % Jobs.ADVANCE_LEVEL
	return "Skill points: %s" % Fmt.num(points)


func _make_tab(index: int, title: String) -> Control:
	var tab := NinePatchRect.new()
	tab.texture = TAB_ON if index == _tab else TAB_OFF
	tab.patch_margin_left = 16
	tab.patch_margin_right = 16
	tab.patch_margin_top = 16
	tab.position = Vector2(index * (tab_width + 8.0), 0)
	tab.size = Vector2(tab_width, 56)
	tab.mouse_filter = Control.MOUSE_FILTER_STOP
	var label: Label = make_label(title, 22, Color.WHITE, 6)
	label.size = tab.size
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	tab.add_child(label)
	tab.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			Audio.play_sfx(&"ui_click")
			show_tab(index))
	return tab


func show_tab(index: int) -> void:
	_tab = index
	selected = &""
	_refresh()


func _make_card(skill: SkillData, at: Vector2) -> Control:
	var rank: int = GameState.skill_rank(skill.id)
	var card: NinePatchRect = StatsWindow.make_panel(at, card_size)
	card.name = String(skill.id)
	card.set_meta(&"skill_id", skill.id)
	card.mouse_filter = Control.MOUSE_FILTER_STOP
	card.tooltip_text = skill_tooltip(skill, rank)
	var frame := Panel.new()
	frame.name = "Frame"
	var style := StyleBoxFlat.new()
	style.draw_center = false
	style.set_border_width_all(5)
	style.border_color = GOLD
	style.set_corner_radius_all(14)
	frame.add_theme_stylebox_override("panel", style)
	frame.position = Vector2(2, 2)
	frame.size = card_size - Vector2(4, 4)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.visible = skill.id == selected
	card.add_child(frame)
	card.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			select(skill.id))
	card.mouse_entered.connect(func() -> void: select(skill.id))
	var icon := SkillIcon.new()
	icon.skill = skill
	icon.position = Vector2(18, 18)
	icon.size = Vector2(104, 104)
	icon.modulate = Color.WHITE if rank > 0 else Color(0.45, 0.45, 0.55)
	card.add_child(icon)
	var title: Label = make_label(skill.display_name, 27, Color.WHITE, 6)
	title.position = Vector2(134, 16)
	title.size = Vector2(card_size.x - 150, 70)
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	card.add_child(title)
	var kind: Label = make_label(KIND_NAMES[skill.kind].get_slice(" - ", 0), 19, GOLD, 4)
	kind.position = Vector2(136, 90)
	card.add_child(kind)
	var locked: bool = skill.is_locked(GameState.level)
	var numbers: Label = make_label(skill.describe(rank, GameState.level), 19, LEARNED if rank > 0 else MUTED, 0)
	numbers.position = Vector2(18, 134)
	numbers.size = Vector2(card_size.x - 36, 56)
	numbers.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	card.add_child(numbers)
	var rank_label: Label = make_label("Unlocks at Lv %d" % skill.unlock_level if locked
		else "Rank %d / %d" % [rank, skill.max_rank], 24, LOCKED if locked else GOLD, 5)
	rank_label.name = "Rank"
	rank_label.position = Vector2(18, card_size.y - 118)
	card.add_child(rank_label)
	var pips := HBoxContainer.new()
	pips.position = Vector2(18, card_size.y - 78)
	pips.add_theme_constant_override("separation", 3)
	pips.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pip_width: float = (card_size.x - 36 - plus_size - 12 - 3 * (skill.max_rank - 1)) / skill.max_rank
	for i: int in skill.max_rank:
		var pip := ColorRect.new()
		pip.custom_minimum_size = Vector2(pip_width, 22)
		pip.color = GOLD if i < rank else Color(0.2, 0.22, 0.36)
		pip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pips.add_child(pip)
	card.add_child(pips)
	var plus := TextureButton.new()
	plus.name = "Plus"
	plus.texture_normal = PLUS
	plus.ignore_texture_size = true
	plus.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	plus.position = Vector2(card_size.x - plus_size - 14, card_size.y - plus_size - 14)
	plus.size = Vector2(plus_size, plus_size)
	var can_add: bool = GameState.skill_points > 0 and rank < skill.max_rank and not locked
	plus.disabled = not can_add
	plus.modulate = Color.WHITE if can_add else Color(0.4, 0.4, 0.45)
	plus.tooltip_text = "Opens at level %d" % skill.unlock_level if locked else "Learn a rank of %s" % skill.display_name
	plus.pressed.connect(func() -> void:
		selected = skill.id
		if GameState.add_skill_point(skill.id):
			Audio.play_sfx(&"ui_click"))
	card.add_child(plus)
	return card


## Shows a skill in the detail panel.
func select(skill_id: StringName) -> void:
	if selected == skill_id:
		return
	selected = skill_id
	for card: Node in _cards.get_children():
		(card.get_node("Frame") as CanvasItem).visible = card.get_meta(&"skill_id") == skill_id
	_refresh_detail()


func _refresh_detail() -> void:
	var skill: SkillData = SkillData.find(selected)
	if skill == null or not is_node_ready():
		return
	var rank: int = GameState.skill_rank(skill.id)
	_detail_icon.texture = skill.icon
	_detail_icon.modulate = Color.WHITE if rank > 0 else Color(0.5, 0.5, 0.6)
	_detail_name.text = skill.display_name
	var kind_text: String = KIND_NAMES[skill.kind]
	if skill.is_active() and skill.cooldown_at(GameState.level) >= 1.0:
		kind_text += "   Cooldown %ss" % String.num(skill.cooldown_at(GameState.level), 1).trim_suffix(".0")
	_detail_kind.text = kind_text
	_detail_about.text = skill.description
	var level: int = GameState.level
	_detail_now.text = "Now (rank %d): %s" % [rank, skill.describe(rank, level)] if rank > 0 else "Not learned yet."
	_detail_next.text = "Next (rank %d): %s" % [rank + 1, skill.describe(rank + 1, level)] if rank < skill.max_rank else "Mastered!"
	_detail_growth.text = growth_line(skill, level)
	var on_keys: bool = skill.is_active() and rank > 0
	_slot_title.text = "Put on quick slot:" if on_keys else ("Always on once learned." if not skill.is_active() else "Learn it to put it on a key.")
	for i: int in _slot_buttons.size():
		_slot_buttons[i].visible = on_keys
		_slot_buttons[i].set_pressed_no_signal(GameState.quick_slots[i] == skill.id)


## Puts the selected skill on quick slot `index` (or takes it off if it's already there).
func put_on_slot(index: int) -> void:
	var skill: SkillData = SkillData.find(selected)
	if skill == null or not skill.is_active() or GameState.skill_rank(skill.id) <= 0:
		return
	if GameState.quick_slots[index] == skill.id:
		GameState.quick_slots[index] = &""
		GameState.quick_slots_changed.emit()
	else:
		GameState.set_quick_slot(index, skill.id)
	Audio.play_sfx(&"ui_click")


## Everything about a skill in a few lines, for a hover tooltip.
static func skill_tooltip(skill: SkillData, rank: int) -> String:
	var level: int = GameState.level
	var lines: Array[String] = ["%s  (%s)" % [skill.display_name, KIND_NAMES[skill.kind]], skill.description]
	lines.append("Now (rank %d): %s" % [rank, skill.describe(rank, level)] if rank > 0 else "Not learned yet.")
	if rank < skill.max_rank:
		lines.append("Next (rank %d): %s" % [rank + 1, skill.describe(rank + 1, level)])
	if skill.is_active() and skill.cooldown_at(level) >= 1.0:
		lines.append("Cooldown %ss" % String.num(skill.cooldown_at(level), 1).trim_suffix(".0"))
	if skill.grows():
		lines.append(growth_line(skill, level))
	return "\n".join(lines)


## For movement skills: when it opens, or its growth stage and what the next one brings.
static func growth_line(skill: SkillData, level: int) -> String:
	if not skill.grows():
		return ""
	if skill.is_locked(level):
		return "Movement skill: opens at level %d, then grows stronger every %d levels." % [
			skill.unlock_level, SkillData.GROWTH_LEVELS]
	var stage: int = skill.growth_stage(level)
	var next: int = skill.next_growth_level(level)
	if next == 0:
		return "Grows with your level: stage %d of %d, fully grown." % [stage, SkillData.MAX_STAGE]
	return "Grows with your level: stage %d of %d.\nAt level %d: %s." % [stage, SkillData.MAX_STAGE, next,
		skill.growth_text(level, next)]


## A skill's icon in the window; drag it to a quick slot.
class SkillIcon:
	extends TextureRect

	var skill: SkillData

	func _ready() -> void:
		texture = skill.icon
		expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		mouse_filter = Control.MOUSE_FILTER_PASS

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
