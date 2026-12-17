class_name QuestLogWindow
extends GameWindow
## The Quest log (Q): a card for each quest you've taken (who gave it, a progress bar with its count,
## where to go next, the rewards) with ready ones first in green, then the quests you've finished.

const STORY: Color = Color(0.56, 0.83, 1.0)
const SIDE: Color = Color(1.0, 0.86, 0.45)
const READY: Color = Color(0.61, 0.96, 0.61)
const DIM: Color = Color(0.72, 0.74, 0.85)

@export_group("Layout")
## Font size of quest names.
@export var title_size: int = 26
## Font size of the other lines on a card.
@export var line_size: int = 21
## Height of a card's progress bar, in layout pixels.
@export var bar_height: float = 14.0

var _scroll := ScrollContainer.new()
var _list := VBoxContainer.new()


func _ready() -> void:
	window_title = "Quests"
	super._ready()
	_scroll.position = Vector2(30, 66)
	_scroll.size = Vector2(size.x - 60, size.y - 96)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_scroll)
	_list.custom_minimum_size.x = _scroll.size.x - 20
	_list.add_theme_constant_override("separation", 10)
	_scroll.add_child(_list)
	GameState.quests_changed.connect(refresh)
	GameState.inventory.changed.connect(refresh)
	GameState.quest_progressed.connect(func(_quest: QuestData, _text_line: String) -> void: refresh())
	opened.connect(refresh)
	refresh()


## The quests you're on, ready to hand in first, then story, then the rest.
static func active_quests() -> Array[QuestData]:
	var ready_ones: Array[QuestData] = []
	var rest: Array[QuestData] = []
	for quest: QuestData in QuestData.in_offer_order():
		if GameState.quest_state(quest.id) == GameState.QUEST_ACTIVE:
			if GameState.quest_ready(quest):
				ready_ones.append(quest)
			else:
				rest.append(quest)
	ready_ones.append_array(rest)
	return ready_ones


## Rebuilds the cards from GameState (cheap: a handful of quests).
func refresh() -> void:
	if not visible and _list.get_child_count() > 0:
		return
	for child: Node in _list.get_children():
		child.queue_free()
	var active: Array[QuestData] = active_quests()
	_list.add_child(_heading("In progress (%d)" % active.size()))
	if active.is_empty():
		var none: Label = make_label("No quests yet. Look for a ! above a townsperson's head (blue = story).", line_size, DIM, 4)
		none.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		none.custom_minimum_size.x = _list.custom_minimum_size.x
		_list.add_child(none)
	for quest: QuestData in active:
		_list.add_child(_card(quest))
	var finished: Array[String] = finished_titles()
	if not finished.is_empty():
		_list.add_child(_heading("Finished (%d)" % finished.size()))
		var done: Label = make_label(", ".join(finished), line_size - 2, DIM, 4)
		done.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		done.custom_minimum_size.x = _list.custom_minimum_size.x
		_list.add_child(done)


static func finished_titles() -> Array[String]:
	var out: Array[String] = []
	for quest: QuestData in QuestData.in_offer_order():
		if GameState.quest_state(quest.id) == GameState.QUEST_DONE:
			out.append(quest.shown_title())
	return out


func _heading(text: String) -> Label:
	return make_label(text, title_size, GOLD, 5)


func _card(quest: QuestData) -> PanelContainer:
	var info: Array = QuestTracker.row_of(quest)
	var is_ready: bool = info[4]
	var colour: Color = READY if is_ready else (STORY if quest.story else SIDE)
	var card := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.1, 0.09, 0.2, 0.85) if not is_ready else Color(0.08, 0.2, 0.12, 0.85)
	style.border_color = Color(colour, 0.8)
	style.border_width_left = 6
	style.set_border_width_all(2)
	style.border_width_left = 6
	style.set_corner_radius_all(8)
	style.set_content_margin_all(12)
	style.content_margin_left = 18
	card.add_theme_stylebox_override("panel", style)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	card.add_child(box)
	var top := HBoxContainer.new()
	var title: Label = make_label(quest.shown_title(), title_size, colour, 5)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(title)
	top.add_child(make_label("from %s  -  Lv %d" % [quest.giver, quest.min_level], line_size - 2, DIM, 4))
	box.add_child(top)
	if quest.kind != QuestData.Kind.DELIVER:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		var bar := ProgressBar.new()
		bar.show_percentage = false
		bar.max_value = 1.0
		bar.step = 0.0
		bar.value = info[2]
		bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		bar.custom_minimum_size.y = bar_height
		var back := StyleBoxFlat.new()
		back.bg_color = Color(0.04, 0.04, 0.1, 0.9)
		back.set_corner_radius_all(5)
		bar.add_theme_stylebox_override("background", back)
		var fill := StyleBoxFlat.new()
		fill.bg_color = colour
		fill.set_corner_radius_all(5)
		bar.add_theme_stylebox_override("fill", fill)
		row.add_child(bar)
		row.add_child(make_label(info[1], line_size, Color.WHITE, 4))
		box.add_child(row)
	var hint: Label = make_label(str(info[3]), line_size, READY if is_ready else SOFT, 4)
	box.add_child(hint)
	var rewards: Label = make_label("Rewards: " + quest.rewards_text(GameState.job),
		line_size - 3, DIM, 4)
	rewards.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rewards.custom_minimum_size.x = _list.custom_minimum_size.x - 40
	box.add_child(rewards)
	return card


## The log as plain text (BBCode), for tests and anything that wants it without drawing.
static func describe() -> String:
	var lines: Array[String] = []
	for quest: QuestData in active_quests():
		var info: Array = QuestTracker.row_of(quest)
		var line: String = "[b]%s[/b]  (from %s)\n   %s" % [quest.shown_title(), quest.giver, quest.progress_line(GameState.quest_progress(quest))]
		if info[4]:
			line += "\n   Done! Go see %s." % quest.turn_in_name()
		else:
			line += "\n   %s. Then see %s." % [info[3], quest.turn_in_name()]
		lines.append(line)
	var out: String = "[b]In progress[/b]\n"
	if lines.is_empty():
		out += "No quests yet. Look for a ! above a townsperson's head (blue = story).\n"
	else:
		out += "\n".join(lines) + "\n"
	var finished: Array[String] = finished_titles()
	if not finished.is_empty():
		out += "\n[b]Finished (%d)[/b]\n%s" % [finished.size(), ", ".join(finished)]
	return out
