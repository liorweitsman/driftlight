class_name Portal
extends RoomExit
## A swirling portal between maps. Unlike a doorway at a room's edge, you stand in it and press Up
## to travel. Its label names where it leads.

## Shown above the portal, e.g. "Windlight".
@export var destination_name: String = ""

var _player_inside: Player = null

@onready var _prompt: Label = $Prompt


func _ready() -> void:
	_prompt.visible = false
	body_entered.connect(func(body: Node2D) -> void:
		if body is Player:
			_player_inside = body
			_prompt.text = "%s: %s" % [KeyBindings.key_text(KeyBindings.primary_key(&"move_up")), prompt_action()]
			_prompt.visible = true)
	body_exited.connect(func(body: Node2D) -> void:
		if body == _player_inside:
			_player_inside = null
			_prompt.visible = false)


func _physics_process(_delta: float) -> void:
	if _player_inside != null and not _player_inside.is_dead() and Input.is_action_just_pressed("move_up"):
		try_travel()


## What the prompt above it says after the key, e.g. "Windlight".
func prompt_action() -> String:
	return destination_name


## Called when the player presses Up inside it.
func try_travel() -> void:
	Audio.play_sfx(&"portal", -6.0)
	player_entered.emit(self)
