class_name Npc
extends Area2D
## A townsperson. Walk up and press Interact (E) to talk: a dialogue box shows what they say and,
## for a shopkeeper or trainer, what they can do for you. They turn to face you.

## What they offer besides talking (STORAGE: the storage keeper's vault).
enum Role { TALK, SHOP, TRAINER, MIRROR, STORAGE }

@export var display_name: String = "Villager"
@export var role: Role = Role.TALK
@export var frames: SpriteFrames
## Things they say; each talk shows the next one.
@export var lines: Array[String] = []
## Items on sale (shopkeepers only).
@export var shop_items: Array[StringName] = []
## What they do, shown in smaller letters under their name (e.g. "Innkeeper"); empty shows none.
@export var title: String = ""
@export_group("Speech bubbles")
## Short things they say to nobody in particular, now and then, in a bubble over their head.
@export var chatter: Array[String] = []
## Shortest and longest wait between bubbles (seconds).
@export var chatter_gap_min: float = 7.0
@export var chatter_gap_max: float = 16.0
## How long a bubble stays (seconds).
@export var chatter_time: float = 3.6
## They only chatter while the hero is this close (world px).
@export var chatter_range: float = 420.0
## Height of the bubble's bottom above their feet (world px; up is negative).
@export var chatter_height: float = -48.0
@export_group("")
@export_group("Click to talk")
## Size of the clickable area around them (world units), centred above their feet.
@export var click_size: Vector2 = Vector2(28, 44)
## How far away you can be and still click to talk (world units).
@export var click_range: float = 140.0
@export_group("")

var _player_inside: Player = null
var _next_line: int = 0
var _quest_mark := Label.new()
var _title_tag: Label
var _bubble: PanelContainer
var _bubble_text: Label
var _chatter_left: float = 0.0
var _bubble_left: float = 0.0
var _chatter_next: int = 0

@export_group("Quest marker")
## Height of the "!" / "?" above the townsperson's feet (world pixels; up is negative).
@export var quest_mark_height: float = -50.0
## How far the marker bobs up and down (world pixels).
@export var quest_mark_bob: float = 1.5
## Speed of the bob (radians per second; 4.0 is one bob every ~1.6 s).
@export var quest_mark_bob_speed: float = 4.0
## Colour of the mark for an ordinary quest.
@export var quest_mark_color: Color = Color(1.0, 0.86, 0.3)
## Colour of the mark when the quest is part of the main story.
@export var story_mark_color: Color = Color(0.56, 0.83, 1.0)
@export_group("")

@onready var _sprite: AnimatedSprite2D = $Sprite
@onready var _name_tag: Label = $NameTag
@onready var _prompt: Label = $Prompt


func _ready() -> void:
	add_to_group("npcs")
	_sprite.sprite_frames = frames
	_sprite.play(&"idle")
	_name_tag.text = display_name
	_prompt.visible = false
	_build_quest_mark()
	_build_title()
	_build_bubble()
	_chatter_next = absi(hash(display_name)) % maxi(chatter.size(), 1)
	_chatter_left = randf_range(1.0, chatter_gap_max)
	for change: Signal in [GameState.quests_changed, GameState.leveled_up, GameState.inventory.changed]:
		change.connect(_on_progress_changed)
	body_entered.connect(func(body: Node2D) -> void:
		if body is Player:
			_player_inside = body
			_prompt.text = ("%s: Look" if role == Role.MIRROR else "%s: Talk") % KeyBindings.key_text(KeyBindings.primary_key(&"interact"))
			_prompt.visible = true)
	body_exited.connect(func(body: Node2D) -> void:
		if body == _player_inside:
			_player_inside = null
			_prompt.visible = false
			get_tree().call_group("hud", "close_dialogue_with", self))


func _physics_process(_delta: float) -> void:
	if _player_inside == null:
		return
	_sprite.flip_h = _player_inside.global_position.x < global_position.x
	if Input.is_action_just_pressed("interact") and not _player_inside.is_dead():
		get_tree().call_group("hud", "open_dialogue", self)


func _unhandled_input(event: InputEvent) -> void:
	var click: InputEventMouseButton = event as InputEventMouseButton
	if click == null or not click.pressed or click.button_index != MOUSE_BUTTON_LEFT:
		return
	var rect := Rect2(global_position - Vector2(click_size.x / 2.0, click_size.y), click_size)
	if not rect.has_point(get_global_mouse_position()):
		return
	get_viewport().set_input_as_handled()
	var player: Player = get_tree().get_first_node_in_group("player") as Player
	if player == null or player.is_dead():
		return
	if player.global_position.distance_to(global_position) > click_range:
		get_tree().call_group("hud", "show_message", "Walk closer to talk to %s." % display_name, 1.5)
		return
	get_tree().call_group("hud", "open_dialogue", self)


## The next thing they say (they cycle through their lines).
func next_line() -> String:
	if lines.is_empty():
		return "..."
	var line: String = lines[_next_line % lines.size()]
	_next_line += 1
	return line


## The portrait shown in the dialogue box.
func portrait() -> Texture2D:
	return frames.get_frame_texture(&"idle", 0) if frames != null else null


# ---------------------------------------------------------------- quests

## The first quest they can give you right now (story quests first), or null.
func quest_to_offer() -> QuestData:
	for quest: QuestData in QuestData.in_offer_order():
		if quest.giver == display_name and GameState.can_take_quest(quest):
			return quest
	return null


## The first quest you can hand in to them right now, or null.
func quest_to_complete() -> QuestData:
	for quest: QuestData in QuestData.in_offer_order():
		if quest.turn_in_name() == display_name and GameState.quest_ready(quest):
			return quest
	return null


## Quests you've taken that they're waiting on (not finished yet).
func quests_in_progress() -> Array[QuestData]:
	var out: Array[QuestData] = []
	for quest: QuestData in QuestData.all():
		if quest.turn_in_name() == display_name and GameState.quest_state(quest.id) == GameState.QUEST_ACTIVE \
				and not GameState.quest_ready(quest):
			out.append(quest)
	return out


## A "!" above their head when they have a quest for you, a "?" when you can hand one in
## (gold for ordinary quests, blue for the story).
func _build_quest_mark() -> void:
	_quest_mark.add_theme_font_size_override("font_size", 16)
	_quest_mark.add_theme_color_override("font_outline_color", Color(0.25, 0.12, 0.02))
	_quest_mark.add_theme_constant_override("outline_size", 4)
	_quest_mark.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_quest_mark.position = Vector2(-10, quest_mark_height)
	_quest_mark.size = Vector2(20, 18)
	add_child(_quest_mark)
	_refresh_quest_mark()


func _on_progress_changed(_value: Variant = null) -> void:
	_refresh_quest_mark()


func _refresh_quest_mark() -> void:
	var quest: QuestData = quest_to_complete()
	_quest_mark.text = "?"
	if quest == null:
		quest = quest_to_offer()
		_quest_mark.text = "!"
	if quest == null:
		_quest_mark.text = ""
		return
	_quest_mark.add_theme_color_override("font_color", story_mark_color if quest.story else quest_mark_color)


func _build_title() -> void:
	if title == "":
		return
	_title_tag = Label.new()
	_title_tag.name = "TitleTag"
	_title_tag.text = title
	_title_tag.add_theme_font_size_override("font_size", 4)
	_title_tag.add_theme_color_override("font_color", Color(0.82, 0.86, 1.0))
	_title_tag.add_theme_color_override("font_outline_color", Color(0.05, 0.05, 0.12))
	_title_tag.add_theme_constant_override("outline_size", 2)
	_title_tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_title_tag.size = Vector2(80, 6)
	_title_tag.position = Vector2(-40, 9.5)
	_title_tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_title_tag)


func _build_bubble() -> void:
	_bubble = PanelContainer.new()
	_bubble.name = "Bubble"
	var box := StyleBoxFlat.new()
	box.bg_color = Color(1.0, 0.98, 0.92, 0.94)
	box.border_color = Color(0.2, 0.14, 0.22)
	box.set_border_width_all(1)
	box.set_corner_radius_all(4)
	box.content_margin_left = 3
	box.content_margin_right = 3
	box.content_margin_top = 1
	box.content_margin_bottom = 1
	_bubble.add_theme_stylebox_override("panel", box)
	_bubble_text = Label.new()
	_bubble_text.add_theme_font_size_override("font_size", 5)
	_bubble_text.add_theme_color_override("font_color", Color(0.18, 0.12, 0.2))
	_bubble_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_bubble_text.custom_minimum_size = Vector2(64, 0)
	_bubble.add_child(_bubble_text)
	_bubble.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bubble.visible = false
	_bubble.z_index = 3
	add_child(_bubble)


## Shows a speech bubble over their head for chatter_time seconds.
func say(text: String) -> void:
	_bubble_text.text = text
	_bubble.visible = true
	_bubble.reset_size()
	_bubble.position = Vector2(-_bubble.size.x / 2.0, chatter_height - _bubble.size.y)
	_bubble_left = chatter_time


## Whether a speech bubble is showing.
func is_saying() -> bool:
	return _bubble.visible


## The next chatter line (they take turns through them), or "" with none.
func next_chatter() -> String:
	if chatter.is_empty():
		return ""
	var line: String = chatter[_chatter_next % chatter.size()]
	_chatter_next += 1
	return line


func _update_chatter(delta: float) -> void:
	if _bubble.visible:
		_bubble_left -= delta
		if _bubble_left <= 0.0:
			_bubble.visible = false
	if chatter.is_empty() or _player_inside != null:
		return
	_chatter_left -= delta
	if _chatter_left > 0.0:
		return
	_chatter_left = randf_range(chatter_gap_min, chatter_gap_max)
	var player: Node2D = get_tree().get_first_node_in_group("player") as Node2D
	if player != null and player.global_position.distance_to(global_position) <= chatter_range:
		say(next_chatter())


func _process(delta: float) -> void:
	_update_chatter(delta)
	if _quest_mark.text != "":
		_quest_mark.position.y = quest_mark_height + sin(Time.get_ticks_msec() / 1000.0 * quest_mark_bob_speed) * quest_mark_bob
