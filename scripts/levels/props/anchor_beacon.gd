class_name AnchorBeacon
extends Area2D
## The dark Anchor Lighthouse at the end of Rope Shoals. Its keeper machine, the Anchor Warden, waits on the
## Anchor Deck below (through the portal beside it).

## Shown when the player reaches it.
@export_multiline var reached_message: String = "The Anchor Lighthouse stands dark and silent.\nSomething old and heavy stirs on the deck below: the portal leads down to it."
## How long the message stays (seconds).
@export var message_time: float = 6.0

var _reached: bool = false


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if body is Player and not _reached:
		_reached = true
		get_tree().call_group("hud", "show_message", reached_message, message_time)
