class_name QuestTracker
extends NinePatchRect
## The quests you're on, on screen under the goal tracker (top right): each quest's name, a bar and
## its count ("Hush defeated 12/25"), and a hint on where to go (QuestPlaces.hint). A quest that is
## ready to hand in turns green, and `became_ready` fires once so the HUD can announce it.
## It is a child of the GoalTracker, so it hides with it while a window is open.
## Click it to open the Quest log.

signal pressed
## A quest you're on has everything it needs: go hand it in.
signal became_ready(quest: QuestData)

const PANEL: Texture2D = preload("res://assets/ui/panel.png")
const STORY: Color = Color(0.56, 0.83, 1.0)
const SIDE: Color = Color(1.0, 0.86, 0.45)
const READY: Color = Color(0.61, 0.96, 0.61)
const SOFT: Color = Color(0.74, 0.76, 0.86)
const BAR_BACK: Color = Color(0.08, 0.07, 0.16, 0.9)

@export_group("Layout")
## Width of the panel, in 1920x1080 layout pixels.
@export var panel_width: float = 560.0
## Gap under the goal tracker, in layout pixels.
@export var gap: float = 8.0
## Most quests shown at once (story first, then ready ones, then the rest).
@export var max_rows: int = 4
## Font size of quest names and counts.
@export var font_size: int = 21
## Font size of the hint line.
@export var hint_size: int = 17
## Height of each progress bar, in layout pixels.
@export var bar_height: float = 9.0
## Seconds between refreshes while playing.
@export var refresh_interval: float = 0.5

var _box := VBoxContainer.new()
var _refresh_left: float = 0.0
## Quest id -> whether it was ready at the last refresh (null before the first one).
var _was_ready: Variant = null


func _ready() -> void:
	texture = PANEL
	patch_margin_left = 20
	patch_margin_top = 20
	patch_margin_right = 20
	patch_margin_bottom = 20
	self_modulate = Color(1, 1, 1, 0.85)
	mouse_filter = Control.MOUSE_FILTER_STOP
	tooltip_text = "Open the Quest log"
	_box.position = Vector2(20, 12)
	_box.add_theme_constant_override("separation", 6)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_box)
	GameState.quests_changed.connect(refresh)
	GameState.quest_progressed.connect(func(_quest: QuestData, _line: String) -> void: refresh())
	GameState.inventory.changed.connect(refresh)
	refresh()


func _process(delta: float) -> void:
	var parent: Control = get_parent() as Control
	if parent != null:
		position = Vector2(0, parent.size.y + gap)
	_refresh_left -= delta
	if _refresh_left <= 0.0 and is_visible_in_tree():
		_refresh_left = refresh_interval
		refresh()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		pressed.emit()


## The quests shown, most useful first: story, then ready to hand in, then the rest (log order).
static func shown_quests(limit: int) -> Array[QuestData]:
	var story: Array[QuestData] = []
	var ready_ones: Array[QuestData] = []
	var rest: Array[QuestData] = []
	for quest: QuestData in QuestData.in_offer_order():
		if GameState.quest_state(quest.id) != GameState.QUEST_ACTIVE:
			continue
		if quest.story:
			story.append(quest)
		elif GameState.quest_ready(quest):
			ready_ones.append(quest)
		else:
			rest.append(quest)
	var out: Array[QuestData] = story.duplicate()
	out.append_array(ready_ones)
	out.append_array(rest)
	return out.slice(0, limit)


## What a row says: [title, count text ("12/25" or ""), fraction 0..1, hint, ready].
static func row_of(quest: QuestData) -> Array:
	var is_ready: bool = GameState.quest_ready(quest)
	var have: int = mini(GameState.quest_progress(quest), quest.count)
	var what: String = ""
	match quest.kind:
		QuestData.Kind.SLAY:
			what = String(quest.target).capitalize() + " "
		QuestData.Kind.COLLECT:
			var item: ItemData = ItemData.find(quest.target)
			what = (item.display_name if item != null else String(quest.target)) + " "
	var count: String = "" if quest.kind == QuestData.Kind.DELIVER else "%s%s/%s" % [what, Fmt.num(have), Fmt.num(quest.count)]
	var fraction: float = 1.0 if is_ready else (float(have) / float(maxi(quest.count, 1)) if quest.kind != QuestData.Kind.DELIVER else 0.0)
	var hint: String = QuestPlaces.get_places().hint(quest)
	if is_ready:
		hint = "Ready! " + hint
	return [quest.shown_title(), count, fraction, hint, is_ready]


func refresh() -> void:
	var quests: Array[QuestData] = shown_quests(max_rows)
	_check_ready()
	visible = not quests.is_empty()
	while _box.get_child_count() < quests.size():
		_box.add_child(_make_row())
	for i: int in _box.get_child_count():
		var row: VBoxContainer = _box.get_child(i)
		row.visible = i < quests.size()
		if row.visible:
			_fill_row(row, quests[i])
	size = Vector2(panel_width, _box.get_combined_minimum_size().y + 24)


## Fires `became_ready` for quests that just became ready (not on the first look, so loading a
## game with a finished hunt doesn't announce it).
func _check_ready() -> void:
	var now: Dictionary = {}
	for quest: QuestData in QuestData.all():
		if GameState.quest_state(quest.id) == GameState.QUEST_ACTIVE:
			now[quest.id] = GameState.quest_ready(quest)
	if _was_ready is Dictionary:
		for quest_id: StringName in now:
			if now[quest_id] and not bool((_was_ready as Dictionary).get(quest_id, false)):
				became_ready.emit(QuestData.find(quest_id))
	_was_ready = now


func _make_row() -> VBoxContainer:
	var row := VBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 1)
	var top := HBoxContainer.new()
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var title: Label = GameWindow.make_label("", font_size, SIDE, 5)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.clip_text = true
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	title.custom_minimum_size.x = 120
	top.add_child(title)
	var count: Label = GameWindow.make_label("", font_size, Color.WHITE, 5)
	count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	top.add_child(count)
	row.add_child(top)
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(panel_width - 40, bar_height)
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.max_value = 1.0
	bar.step = 0.0
	var back := StyleBoxFlat.new()
	back.bg_color = BAR_BACK
	back.set_corner_radius_all(4)
	back.border_color = Color(1, 1, 1, 0.18)
	back.set_border_width_all(1)
	bar.add_theme_stylebox_override("background", back)
	var fill := StyleBoxFlat.new()
	fill.set_corner_radius_all(4)
	bar.add_theme_stylebox_override("fill", fill)
	row.add_child(bar)
	var hint: Label = GameWindow.make_label("", hint_size, SOFT, 4)
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.custom_minimum_size.x = panel_width - 40
	row.add_child(hint)
	return row


func _fill_row(row: VBoxContainer, quest: QuestData) -> void:
	var info: Array = row_of(quest)
	var top: HBoxContainer = row.get_child(0)
	var title: Label = top.get_child(0)
	var count: Label = top.get_child(1)
	var bar: ProgressBar = row.get_child(1)
	var hint: Label = row.get_child(2)
	var colour: Color = READY if info[4] else (STORY if quest.story else SIDE)
	title.text = info[0]
	title.add_theme_color_override("font_color", colour)
	count.text = info[1]
	count.add_theme_color_override("font_color", READY if info[4] else Color.WHITE)
	bar.visible = quest.kind != QuestData.Kind.DELIVER
	bar.value = info[2]
	(bar.get_theme_stylebox("fill") as StyleBoxFlat).bg_color = READY if info[4] else colour.darkened(0.1)
	hint.text = info[3]
	hint.add_theme_color_override("font_color", READY if info[4] else SOFT)
