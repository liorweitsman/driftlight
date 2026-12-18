class_name DialogueWindow
extends GameWindow
## What a townsperson says: their portrait, name and words, and buttons for what they offer
## (shop, class training) plus "Goodbye".

signal shop_requested(npc: Npc)
signal class_requested
signal path_requested
signal skills_requested
## The player wants to change their look (a mirror).
signal look_requested
signal storage_requested

var npc: Npc = null
## Font sizes to try for what they say, largest first, until it fits above the buttons (points).
@export var text_sizes: Array[int] = [26, 23, 20, 18]

var _portrait := TextureRect.new()
var _text: Label
var _buttons := HBoxContainer.new()


func _ready() -> void:
	window_title = "Talk"
	super._ready()
	_portrait.position = Vector2(26, 64)
	_portrait.size = Vector2(176, 220)
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	add_child(_portrait)
	_text = make_label("", 26, Color.WHITE, 0)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.position = Vector2(224, 70)
	_text.size = Vector2(size.x - 260, 140)
	add_child(_text)
	_buttons.position = Vector2(224, size.y - 96)
	_buttons.size = Vector2(size.x - 260, 70)
	_buttons.add_theme_constant_override("separation", 16)
	add_child(_buttons)


## Opens the box for `who`, showing their next line and what they offer (quests first).
func talk_to(who: Npc) -> void:
	npc = who
	_title_label().text = who.display_name
	_portrait.texture = who.portrait()
	_say(who.next_line())
	_clear_buttons()
	var to_hand_in: QuestData = who.quest_to_complete()
	var offer: QuestData = who.quest_to_offer()
	if to_hand_in != null:
		_say("%s\n\n[?] %s: ready to hand in." % [to_hand_in.progress_text, to_hand_in.shown_title()])
		_add_button("Hand in", func() -> void: _hand_in(to_hand_in))
	elif offer != null:
		_say(_text.text + "\n\n[!] %s has a quest: %s" % [who.display_name, offer.shown_title()])
		_add_button("Quest", func() -> void: _show_offer(offer))
	else:
		for quest: QuestData in who.quests_in_progress():
			_say("%s\n%s: %s" % [quest.progress_text, quest.shown_title(), quest.progress_line(GameState.quest_progress(quest))])
			break
	match who.role:
		Npc.Role.SHOP:
			_add_button("Buy and sell", func() -> void: shop_requested.emit(who))
		Npc.Role.MIRROR:
			_add_button("Change my look", func() -> void: look_requested.emit())
		Npc.Role.STORAGE:
			_add_button("Open my storage", func() -> void: storage_requested.emit())
		Npc.Role.TRAINER:
			if GameState.can_choose_job():
				_say("You've grown strong, traveller. It's time to choose your path.")
				_add_button("Choose a class", func() -> void: class_requested.emit())
			elif GameState.job == Jobs.WANDERER:
				_say(_text.text + "\n(Come back at level %d to choose a class.)" % Jobs.ADVANCE_LEVEL)
			else:
				if GameState.can_choose_path():
					_say("You passed my trial. Two paths open before you now. Choose one.")
					_add_button("Choose your path", func() -> void: path_requested.emit())
				_add_button("My skills", func() -> void: skills_requested.emit())
	_add_button("Goodbye", close)
	open()


func _show_offer(quest: QuestData) -> void:
	_say("%s\nReward: %s" % [quest.offer_text, quest.rewards_text(GameState.job)])
	_clear_buttons()
	_add_button("Accept", func() -> void:
		if GameState.accept_quest(quest.id):
			Audio.play_sfx(&"ui_open", -4.0)
			get_tree().call_group("hud", "show_message", "New quest: %s  (Q: quest log)" % quest.shown_title(), 3.0)
		_say("%s\n%s" % [quest.progress_text, quest.progress_line(GameState.quest_progress(quest))])
		_clear_buttons()
		_add_button("Goodbye", close))
	_add_button("Not now", func() -> void: talk_to(npc))


func _hand_in(quest: QuestData) -> void:
	if not GameState.complete_quest(quest.id):
		return
	Audio.play_sfx(&"level_up", -6.0)
	get_tree().call_group("hud", "show_message", "Quest complete: %s" % quest.shown_title(), 3.0)
	var reward: String = quest.rewards_text()
	var prize: Array = GameState.last_quest_prize
	if not prize.is_empty():
		var prize_item: ItemData = prize[0]
		var prize_name: String = prize_item.display_name + (" x%d" % int(prize[1]) if int(prize[1]) > 1 else "")
		reward += (", " if reward != "" else "") + prize_name
		get_tree().call_group("hud", "show_message", "Quest prize: %s" % prize_name, 4.0)
	_say("%s\nReward: %s" % [quest.done_text, reward])
	_clear_buttons()
	if npc.quest_to_complete() != null or npc.quest_to_offer() != null or GameState.can_choose_path():
		_add_button("More", func() -> void: talk_to(npc))
	_add_button("Goodbye", close)


## Shows their words, shrinking the font when a long quest text would run into the buttons.
func _say(text: String) -> void:
	set_fitted_text(_text, text, text_sizes, _buttons.position.y - _text.position.y - 6.0)


func _clear_buttons() -> void:
	for child: Node in _buttons.get_children():
		_buttons.remove_child(child)
		child.queue_free()


func _add_button(text: String, action: Callable) -> void:
	var button: Button = make_button(text, 24)
	button.custom_minimum_size = Vector2(220, 64)
	button.pressed.connect(action)
	_buttons.add_child(button)


func _title_label() -> Label:
	return title_label()
