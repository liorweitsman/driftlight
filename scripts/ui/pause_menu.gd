class_name PauseMenu
extends CanvasLayer
## Pauses the game (Esc / P / Start) and shows the controls.


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		toggle()
		get_viewport().set_input_as_handled()


func toggle() -> void:
	var paused: bool = not get_tree().paused
	get_tree().paused = paused
	visible = paused
