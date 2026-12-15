class_name QuestLogWindow
extends GameWindow
## The Quest log (Q): the quests you've taken, how far along each one is and who to see when it's
## done, plus a short list of the ones you've finished.

var _text: RichTextLabel


func _ready() -> void:
	window_title = "Quests"
	super._ready()
	_text = RichTextLabel.new()
	_text.bbcode_enabled = true
	_text.position = Vector2(34, 66)
	_text.size = Vector2(size.x - 68, size.y - 100)
	_text.add_theme_font_size_override("normal_font_size", 24)
	_text.add_theme_font_size_override("bold_font_size", 26)
	_text.add_theme_color_override("default_color", SOFT)
	_text.add_theme_color_override("font_outline_color", Color(0.06, 0.05, 0.12))
	_text.add_theme_constant_override("outline_size", 4)
	_text.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(_text)
	GameState.quests_changed.connect(refresh)
	GameState.inventory.changed.connect(refresh)
	GameState.quest_progressed.connect(func(_quest: QuestData, _text_line: String) -> void: refresh())
	opened.connect(refresh)
	refresh()


## Rebuilds the list from GameState (cheap: a handful of quests).
func refresh() -> void:
	if not visible and _text.text != "":
		return
	_text.text = describe()


## The log's text (BBCode), kept separate from drawing so tests can read it.
static func describe() -> String:
	var active: Array[String] = []
	var finished: Array[String] = []
	for quest: QuestData in QuestData.in_offer_order():
		match GameState.quest_state(quest.id):
			GameState.QUEST_ACTIVE:
				var is_ready: bool = GameState.quest_ready(quest)
				var line: String = "[b][color=#%s]%s[/color][/b]  (from %s)\n   %s" % [
					"8fd4ff" if quest.story else "ffdb73", quest.shown_title(), quest.giver, quest.progress_line(GameState.quest_progress(quest))]
				if is_ready:
					line += "\n   [color=#9cf59c]Done! Go see %s.[/color]" % quest.turn_in_name()
				else:
					line += "\n   [color=#b8bdd8]Then see %s.[/color]" % quest.turn_in_name()
				active.append(line)
			GameState.QUEST_DONE:
				finished.append(quest.shown_title())
	var out: String = "[b]In progress[/b]\n"
	if active.is_empty():
		out += "[color=#b8bdd8]No quests yet. Look for a ! above a townsperson's head (blue = story).[/color]\n"
	else:
		out += "\n".join(active) + "\n"
	if not finished.is_empty():
		out += "\n[b]Finished (%d)[/b]\n[color=#b8bdd8]%s[/color]" % [finished.size(), ", ".join(finished)]
	return out
