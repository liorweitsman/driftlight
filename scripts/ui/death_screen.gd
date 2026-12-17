class_name DeathScreen
extends CanvasLayer
## Fades the screen out with a message when the player dies, then back in on respawn.

## Seconds to fade out.
@export var fade_in_time: float = 0.6
## Seconds to fade back in after respawning.
@export var fade_out_time: float = 0.5
## How dark the screen gets (0–1).
@export var max_darkness: float = 0.9

var _tween: Tween = null
var _base_text: String = ""

@onready var _shade: ColorRect = $Shade
@onready var _label: Label = $Label


func _ready() -> void:
	_shade.color.a = 0.0
	_label.modulate.a = 0.0


## Fades out with the message; `note` adds a second line under it (what the death cost).
func play(note: String = "") -> void:
	if _base_text == "":
		_base_text = _label.text
	_label.text = _base_text + ("\n" + note if note != "" else "")
	_restart_tween()
	_tween.tween_property(_shade, "color:a", max_darkness, fade_in_time)
	_tween.tween_property(_label, "modulate:a", 1.0, fade_in_time)


func clear() -> void:
	_restart_tween()
	_tween.tween_property(_shade, "color:a", 0.0, fade_out_time)
	_tween.tween_property(_label, "modulate:a", 0.0, fade_out_time * 0.5)


func _restart_tween() -> void:
	if _tween != null:
		_tween.kill()
	_tween = create_tween().set_parallel()
