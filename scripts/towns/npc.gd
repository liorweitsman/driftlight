class_name Npc
extends Area2D
## A townsperson. Walk up and press Interact (E) to talk: a dialogue box shows what they say and,
## for a shopkeeper or trainer, what they can do for you. They turn to face you.

## What they offer besides talking.
enum Role { TALK, SHOP, TRAINER }

@export var display_name: String = "Villager"
@export var role: Role = Role.TALK
@export var frames: SpriteFrames
## Things they say; each talk shows the next one.
@export_multiline var lines: PackedStringArray = []
## Items on sale (shopkeepers only).
@export var shop_items: Array[StringName] = []

var _player_inside: Player = null
var _next_line: int = 0

@onready var _sprite: AnimatedSprite2D = $Sprite
@onready var _name_tag: Label = $NameTag
@onready var _prompt: Label = $Prompt


func _ready() -> void:
	add_to_group("npcs")
	_sprite.sprite_frames = frames
	_sprite.play(&"idle")
	_name_tag.text = display_name
	_prompt.visible = false
	body_entered.connect(func(body: Node2D) -> void:
		if body is Player:
			_player_inside = body
			_prompt.text = "%s: Talk" % KeyBindings.key_text(KeyBindings.primary_key(&"interact"))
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
