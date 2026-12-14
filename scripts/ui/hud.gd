class_name Hud
extends CanvasLayer
## On-screen info in an RPG status-bar style: level badge, name and class, HP/MP/EXP gauges
## with numbers, embers, quick slots, a location panel, room titles and short messages.
## The layout is built at 1920x1080 inside Root, which is scaled to the 480x270 view.
## Any script can show a message with: get_tree().call_group("hud", "show_message", text, seconds)

## The player's name on the status bar.
@export var player_name: String = "Pell"
## Class shown under the name until a class is chosen at level 10.
@export var class_title: String = "Wanderer"
## Seconds the room title stays on screen.
@export var room_title_time: float = 2.2
## Seconds a gauge takes to slide to a new value.
@export var gauge_slide_time: float = 0.25
## Brightness of a quick slot whose ability isn't learned yet (0 to 1).
@export var locked_slot_brightness: float = 0.3

var _message_tween: Tween = null
var _title_tween: Tween = null

@onready var _hp_bar: TextureProgressBar = $Root/HpBar
@onready var _hp_text: Label = $Root/HpBar/Text
@onready var _mp_bar: TextureProgressBar = $Root/MpBar
@onready var _mp_text: Label = $Root/MpBar/Text
@onready var _xp_bar: TextureProgressBar = $Root/XpBar
@onready var _xp_text: Label = $Root/XpBar/Text
@onready var _level_label: Label = $Root/Badge/Level
@onready var _embers_label: Label = $Root/Embers
@onready var _area_label: Label = $Root/Location/Area
@onready var _room_label: Label = $Root/Location/Room
@onready var _glide_icon: TextureRect = $Root/Slot2/Icon
@onready var _message: Label = $Root/Message
@onready var _title: Label = $Root/Title


func _ready() -> void:
	add_to_group("hud")
	($Root/Name as Label).text = player_name
	($Root/Class as Label).text = class_title
	($Root/Slot1/Key as Label).text = key_name(&"attack")
	($Root/Slot2/Key as Label).text = key_name(&"jump")
	GameState.embers_changed.connect(_on_embers_changed)
	GameState.xp_changed.connect(_on_xp_changed)
	GameState.mana_changed.connect(_on_mana_changed)
	GameState.ability_unlocked.connect(func(_a: StringName) -> void: _refresh_slots())
	_on_embers_changed(GameState.embers)
	_on_xp_changed(GameState.level, GameState.xp, GameState.xp_to_next(GameState.level))
	_on_mana_changed(GameState.mana, GameState.max_mana())
	_refresh_slots()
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
	_area_label.text = area
	_room_label.text = title
	_title.text = "%s\n%s" % [title, area]
	if _title_tween != null:
		_title_tween.kill()
	_title.modulate.a = 0.0
	_title_tween = create_tween()
	_title_tween.tween_property(_title, "modulate:a", 1.0, 0.4)
	_title_tween.tween_interval(room_title_time)
	_title_tween.tween_property(_title, "modulate:a", 0.0, 0.6)


## Text for a gauge, e.g. "37 / 50".
static func gauge_text(current: int, maximum: int) -> String:
	return "%d / %d" % [current, maximum]


## Text for the EXP gauge, e.g. "6 / 15  [40.0%]".
static func xp_text(xp: int, needed: int) -> String:
	var percent: float = 100.0 * xp / maxf(1.0, needed)
	return "%d / %d  [%.1f%%]" % [xp, needed, percent]


## The first keyboard key bound to `action`, for slot labels ("X", "Space").
static func key_name(action: StringName) -> String:
	for event: InputEvent in InputMap.action_get_events(action):
		var key: InputEventKey = event as InputEventKey
		if key == null:
			continue
		var code: Key = key.physical_keycode if key.physical_keycode != KEY_NONE else key.keycode
		return OS.get_keycode_string(code)
	return ""


func _slide(bar: TextureProgressBar, value: float, maximum: float) -> void:
	bar.max_value = maxf(1.0, maximum)
	create_tween().tween_property(bar, "value", value, gauge_slide_time)


func _on_health_changed(current: int, maximum: int) -> void:
	_slide(_hp_bar, current, maximum)
	_hp_text.text = gauge_text(current, maximum)


func _on_mana_changed(current: int, maximum: int) -> void:
	_slide(_mp_bar, current, maximum)
	_mp_text.text = gauge_text(current, maximum)


func _on_xp_changed(level: int, xp: int, needed: int) -> void:
	_slide(_xp_bar, xp, needed)
	_xp_text.text = xp_text(xp, needed)
	_level_label.text = str(level)


func _refresh_slots() -> void:
	var b: float = 1.0 if GameState.has_ability(&"glide") else locked_slot_brightness
	_glide_icon.modulate = Color(b, b, b, 1.0)


func _on_embers_changed(amount: int) -> void:
	_embers_label.text = str(amount)
