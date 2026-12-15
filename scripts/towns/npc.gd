class_name Npc
extends Area2D
## A townsperson. Walk up and press Interact (E) to talk: a dialogue box shows what they say and,
## for a shopkeeper or trainer, what they can do for you. They turn to face you.

## What they offer besides talking.
enum Role { TALK, SHOP, TRAINER, MIRROR }

@export var display_name: String = "Villager"
@export var role: Role = Role.TALK
@export var frames: SpriteFrames
## Things they say; each talk shows the next one.
@export var lines: Array[String] = []
## Items on sale (shopkeepers only).
@export var shop_items: Array[StringName] = []
@export_group("Click to talk")
## Size of the clickable area around them (world units), centred above their feet.
@export var click_size: Vector2 = Vector2(28, 44)
## How far away you can be and still click to talk (world units).
@export var click_range: float = 140.0
@export_group("")

var _player_inside: Player = null
var _next_line: int = 0
var _quest_mark := Label.new()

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


func _process(_delta: float) -> void:
	if _quest_mark.text != "":
		_quest_mark.position.y = quest_mark_height + sin(Time.get_ticks_msec() / 1000.0 * quest_mark_bob_speed) * quest_mark_bob
