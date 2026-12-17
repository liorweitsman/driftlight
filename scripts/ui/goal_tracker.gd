class_name GoalTracker
extends NinePatchRect
## Goals on screen (top right): your next big step (class, 2nd job), the story quest you're on,
## the achievement you're closest to, and today's challenges. Tap or click it to open the Journal.
## The HUD makes one and hides it while a window is open.

signal pressed

const PANEL: Texture2D = preload("res://assets/ui/panel.png")
const MAIN: Color = Color(1.0, 0.86, 0.45)
const LINE: Color = Color(0.9, 0.92, 1.0)

@export_group("Layout")
## Width of the panel, in 1920x1080 layout pixels.
@export var panel_width: float = 560.0
## Font size of the goal lines.
@export var font_size: int = 22
## Seconds between refreshes while playing (counters change all the time).
@export var refresh_interval: float = 0.5

var _box := VBoxContainer.new()
var _refresh_left: float = 0.0


func _ready() -> void:
	texture = PANEL
	patch_margin_left = 20
	patch_margin_top = 20
	patch_margin_right = 20
	patch_margin_bottom = 20
	self_modulate = Color(1, 1, 1, 0.85)
	mouse_filter = Control.MOUSE_FILTER_STOP
	tooltip_text = "Open the Journal"
	_box.position = Vector2(20, 12)
	_box.add_theme_constant_override("separation", 2)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_box)
	refresh()


func _process(delta: float) -> void:
	_refresh_left -= delta
	if _refresh_left <= 0.0 and visible:
		_refresh_left = refresh_interval
		refresh()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		pressed.emit()


func refresh() -> void:
	var lines: Array[String] = goal_lines()
	while _box.get_child_count() < lines.size():
		var label: Label = GameWindow.make_label("", font_size, LINE, 5)
		label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		label.custom_minimum_size.x = panel_width - 40
		_box.add_child(label)
	for i: int in _box.get_child_count():
		var label: Label = _box.get_child(i)
		label.visible = i < lines.size()
		if label.visible:
			label.text = lines[i]
			label.add_theme_color_override("font_color", MAIN if i == 0 else LINE)
	size = Vector2(panel_width, _box.get_combined_minimum_size().y + 24)


## The goal lines shown, most important first.
static func goal_lines() -> Array[String]:
	var lines: Array[String] = [main_goal()]
	var story: String = story_goal()
	if story != "":
		lines.append(story)
	var near: String = nearest_achievement()
	if near != "":
		lines.append(near)
	var daily: Array[Array] = GameState.daily_lines()
	var done: int = daily.filter(func(line: Array) -> bool: return line[3]).size()
	if done < daily.size():
		for line: Array in daily:
			if not line[3]:
				lines.append("Daily %d/%d: %s (%s/%s)" % [done, daily.size(), line[0], Fmt.num(int(line[1])), Fmt.num(int(line[2]))])
				break
	else:
		lines.append("Daily: all done! Streak %d. New ones tomorrow." % GameState.progress.streak)
	return lines


## The next big step for this character.
static func main_goal() -> String:
	var level: int = GameState.level
	if GameState.job == Jobs.WANDERER:
		if level < Jobs.ADVANCE_LEVEL:
			return "Reach Lv %d to choose a class (Lv %d now)" % [Jobs.ADVANCE_LEVEL, level]
		return "Choose a class: talk to Corran in Windlight"
	if level < Jobs.ADVANCE_LEVEL:
		return "Reach Lv %d: your %s skills open (Lv %d now)" % [Jobs.ADVANCE_LEVEL, Jobs.name_of(GameState.job), level]
	if GameState.job_path == &"":
		var trial: QuestData = QuestData.find(Jobs.PATH_TRIAL)
		match GameState.quest_state(Jobs.PATH_TRIAL):
			GameState.QUEST_ACTIVE:
				if GameState.quest_ready(trial):
					return "Trial done: go back to Corran in Windlight"
				return "2nd job trial: " + trial.progress_line(GameState.quest_progress(trial))
			GameState.QUEST_DONE:
				return "Choose your 2nd-job path: talk to Corran"
		var step: QuestData = first_unfinished(trial)
		if step != trial:
			if GameState.quest_state(step.id) == GameState.QUEST_ACTIVE:
				if GameState.quest_ready(step):
					return "Road to the 2nd job: bring it to %s" % step.turn_in_name()
				return "Road to the 2nd job: " + step.progress_line(GameState.quest_progress(step))
			if level < step.min_level:
				return "Road to the 2nd job: starts at Lv %d (Corran)" % step.min_level
			return "Road to the 2nd job: talk to %s (\"%s\")" % [step.giver, step.title]
		if level < Jobs.PATH_LEVEL:
			return "Lv %d: Corran's trial for the 2nd job (Lv %d now)" % [Jobs.PATH_LEVEL, level]
		return "Take Corran's 2nd-job trial in Windlight"
	var rank: int = GameState.renown_rank()
	var to_next: int = Achievements.RENOWN_STEP - GameState.progress.unlocked.size() % Achievements.RENOWN_STEP
	return "%s: Renown %d -> %d in %d achievement%s" % [Jobs.title_of(GameState.job, GameState.job_path), rank,
		rank + 1, to_next, "" if to_next == 1 else "s"]


## The earliest quest along `quest`'s `requires` chain that isn't finished (`quest` itself if all are).
static func first_unfinished(quest: QuestData) -> QuestData:
	var step: QuestData = quest
	var earliest: QuestData = quest
	while step != null and step.requires != &"":
		step = QuestData.find(step.requires)
		if step != null and GameState.quest_state(step.id) != GameState.QUEST_DONE:
			earliest = step
	return earliest


## The story quest you're on, or where the next one starts.
static func story_goal() -> String:
	var waiting: QuestData = null
	for quest: QuestData in QuestData.in_offer_order():
		if not quest.story:
			continue
		match GameState.quest_state(quest.id):
			GameState.QUEST_ACTIVE:
				if GameState.quest_ready(quest):
					return "Story: hand in \"%s\" to %s" % [quest.title, quest.turn_in_name()]
				return "Story: " + quest.progress_line(GameState.quest_progress(quest))
			GameState.QUEST_NONE:
				if waiting == null:
					waiting = quest
	if waiting == null:
		return ""
	if GameState.can_take_quest(waiting):
		return "Story: talk to %s (\"%s\")" % [waiting.giver, waiting.title]
	if GameState.level < waiting.min_level:
		return "Story: next chapter at Lv %d" % waiting.min_level
	return ""


## The achievement you're closest to.
static func nearest_achievement() -> String:
	var best: Array = []
	var best_fraction: float = -1.0
	for entry: Array in Achievements.LIST:
		if GameState.is_unlocked(entry[0]):
			continue
		var f: float = Achievements.fraction(entry, GameState.progress_value(Achievements.counter(entry)))
		if f > best_fraction:
			best_fraction = f
			best = entry
	if best.is_empty():
		return ""
	return "Achievement: %s (%s/%s)" % [Achievements.title(best),
		Fmt.num(mini(GameState.progress_value(Achievements.counter(best)), Achievements.target(best))), Fmt.num(Achievements.target(best))]
