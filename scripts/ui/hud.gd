class_name Hud
extends CanvasLayer
## On-screen info: health pips, ember count, room titles and short messages.
## Any script can show a message with: get_tree().call_group("hud", "show_message", text, seconds)

## Size of one health pip (px).
@export var pip_size: Vector2 = Vector2(7, 9)
## Color of a full health pip.
@export var pip_full_color: Color = Color(0.95, 0.9, 0.8)
## Color of an empty health pip.
@export var pip_empty_color: Color = Color(0.25, 0.24, 0.3)
## Seconds the room title stays on screen.
@export var room_title_time: float = 2.2

var _pips: Array[ColorRect] = []
var _message_tween: Tween = null
var _title_tween: Tween = null

@onready var _pip_row: HBoxContainer = $Margin/Top/Pips
@onready var _embers_label: Label = $Margin/Top/EmberRow/Embers
@onready var _message: Label = $Message
@onready var _title: Label = $Title


func _ready() -> void:
	add_to_group("hud")
	GameState.embers_changed.connect(_on_embers_changed)
	_on_embers_changed(GameState.embers)
	_message.modulate.a = 0.0
	_title.modulate.a = 0.0


func bind_player(player: Player) -> void:
	player.health.changed.connect(_on_health_changed)
	_on_health_changed(player.health.current, player.health.max_health)


func show_message(text: String, seconds: float = 2.0) -> void:
	_message.text = text
	if _message_tween != null:
		_message_tween.kill()
	_message.modulate.a = 1.0
	_message_tween = create_tween()
	_message_tween.tween_interval(seconds)
	_message_tween.tween_property(_message, "modulate:a", 0.0, 0.5)


func show_room_title(title: String, area: String) -> void:
	if title == "":
		return
	_title.text = "%s\n%s" % [title, area]
	if _title_tween != null:
		_title_tween.kill()
	_title.modulate.a = 0.0
	_title_tween = create_tween()
	_title_tween.tween_property(_title, "modulate:a", 1.0, 0.4)
	_title_tween.tween_interval(room_title_time)
	_title_tween.tween_property(_title, "modulate:a", 0.0, 0.6)


func _on_health_changed(current: int, maximum: int) -> void:
	while _pips.size() < maximum:
		var pip: ColorRect = ColorRect.new()
		pip.custom_minimum_size = pip_size
		pip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_pip_row.add_child(pip)
		_pips.append(pip)
	for i: int in _pips.size():
		_pips[i].visible = i < maximum
		_pips[i].color = pip_full_color if i < current else pip_empty_color


func _on_embers_changed(amount: int) -> void:
	_embers_label.text = str(amount)
