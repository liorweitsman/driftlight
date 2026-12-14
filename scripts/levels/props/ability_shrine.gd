class_name AbilityShrine
extends Area2D
## A shrine holding an ability. Touch it to learn the ability for good.

## The ability this shrine gives (see GameState.has_ability).
@export var ability: StringName = &"glide"
## Shown when the ability is found.
@export_multiline var found_message: String = "You found the Kite Cloak!\nHold Jump while falling to glide."
## How long the message stays (seconds).
@export var message_time: float = 4.0
## Height the relic floats at above the shrine's base (px, negative is up).
@export var relic_height: float = -32.0
## How far the relic bobs up and down (px).
@export var relic_bob: float = 2.0

@onready var _relic: Node2D = $Visual/Relic


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	_relic.visible = not GameState.has_ability(ability)


func _process(_delta: float) -> void:
	if _relic.visible:
		_relic.position.y = relic_height + sin(Time.get_ticks_msec() / 300.0) * relic_bob


func _on_body_entered(body: Node2D) -> void:
	if not body is Player or GameState.has_ability(ability):
		return
	GameState.unlock_ability(ability)
	GameState.save_game()
	Audio.play_sfx(&"ability")
	_relic.visible = false
	get_tree().call_group("hud", "show_message", found_message, message_time)
