class_name Portal
extends RoomExit
## A swirling portal between maps. Unlike a doorway at a room's edge, you stand in it and press Up
## to travel. Its label names where it leads.

## Shown above the portal, e.g. "Windlight".
@export var destination_name: String = ""
## A waystone: it only carries you to a place you've already reached on foot (so the Crossroads can
## link every town without letting a new hero skip ahead).
@export var needs_visit: bool = false
## A door into (or out of) a building: no swirl or glow, just the prompt ("Up: Enter The Gilded Kite").
@export var door: bool = false
## Seconds the "not found yet" message shows.
@export var locked_message_time: float = 2.5

var _player_inside: Player = null

@onready var _prompt: Label = $Prompt


func _ready() -> void:
	_prompt.visible = false
	if door:
		$Sprite.visible = false
		$Glow.visible = false
	if not is_open():
		modulate = Color(0.55, 0.55, 0.7, 0.85)  # a dark waystone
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
	if door:
		return destination_name if destination_name.begins_with("Leave") else "Enter " + destination_name
	return destination_name if is_open() else destination_name + " (not found yet)"


## False for a waystone whose destination you haven't reached yet.
func is_open() -> bool:
	return not needs_visit or target_room in GameState.visited_rooms


## Called when the player presses Up inside it.
func try_travel() -> void:
	if not is_open():
		Audio.play_sfx(&"hurt", -14.0)
		get_tree().call_group("hud", "show_message",
			"This waystone is dark. Reach %s on foot first, then it will carry you there." % destination_name,
			locked_message_time)
		return
	Audio.play_sfx(&"portal", -6.0)
	player_entered.emit(self)
