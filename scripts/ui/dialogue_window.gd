class_name DialogueWindow
extends GameWindow
## What a townsperson says: their portrait, name and words, and buttons for what they offer
## (shop, class training) plus "Goodbye".

signal shop_requested(npc: Npc)
signal class_requested
signal skills_requested

var npc: Npc = null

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


## Opens the box for `who`, showing their next line and what they offer.
func talk_to(who: Npc) -> void:
	npc = who
	_title_label().text = who.display_name
	_portrait.texture = who.portrait()
	_text.text = who.next_line()
	for child: Node in _buttons.get_children():
		child.queue_free()
	match who.role:
		Npc.Role.SHOP:
			_add_button("Buy and sell", func() -> void: shop_requested.emit(who))
		Npc.Role.TRAINER:
			if GameState.can_choose_job():
				_text.text = "You've grown strong, traveller. It's time to choose your path."
				_add_button("Choose a class", func() -> void: class_requested.emit())
			elif GameState.job == Jobs.WANDERER:
				_text.text += "\n(Come back at level %d to choose a class.)" % Jobs.ADVANCE_LEVEL
			else:
				_add_button("My skills", func() -> void: skills_requested.emit())
	_add_button("Goodbye", close)
	open()


func _add_button(text: String, action: Callable) -> void:
	var button: Button = make_button(text, 24)
	button.custom_minimum_size = Vector2(220, 64)
	button.pressed.connect(action)
	_buttons.add_child(button)


func _title_label() -> Label:
	return get_child(0) as Label
