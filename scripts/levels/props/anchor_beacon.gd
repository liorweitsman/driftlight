class_name AnchorBeacon
extends Area2D
## The dark Anchor Lighthouse at the end of Rope Shoals: the goal of the vertical slice.

## Shown when the player reaches it.
@export_multiline var reached_message: String = "The Anchor Lighthouse stands dark and silent.\nEnd of the Rope Shoals slice. Thank you for playing!"
## How long the message stays (seconds).
@export var message_time: float = 6.0

var _reached: bool = false


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if body is Player and not _reached:
		_reached = true
		get_tree().call_group("hud", "show_message", reached_message, message_time)
