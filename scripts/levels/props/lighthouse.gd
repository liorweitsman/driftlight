class_name Lighthouse
extends Area2D
## A small wind lighthouse: rest here (Up or Interact) to heal, save, and respawn here after dying.

## How fast the lamp's glow breathes once lit (cycles per second).
@export var glow_pulse_speed: float = 0.6
## How much the glow's brightness varies while breathing (0 to 1).
@export var glow_pulse_amount: float = 0.2
## Where the player stands when respawning, relative to the lighthouse (px).
@export var respawn_offset: Vector2 = Vector2(0, -10)

var _player_inside: Player = null

@onready var _sprite: AnimatedSprite2D = $Visual/Sprite
@onready var _glow: Sprite2D = $Visual/Glow
@onready var _prompt: Label = $Prompt


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	_prompt.visible = false
	_set_lit(_is_current_checkpoint())


func _process(_delta: float) -> void:
	if _glow.visible:
		var breath: float = sin(Time.get_ticks_msec() / 1000.0 * glow_pulse_speed * TAU)
		_glow.self_modulate.a = 1.0 - glow_pulse_amount * (0.5 + 0.5 * breath)


func _physics_process(_delta: float) -> void:
	if _player_inside == null or _player_inside.is_dead():
		return
	if Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("move_up"):
		rest()


## Heals the player, makes this the respawn point and saves the game.
func rest() -> void:
	GameState.set_checkpoint(_room_path(), global_position + respawn_offset)
	if _player_inside != null:
		_player_inside.health.restore_full()
	GameState.save_game()
	_set_lit(true)
	Audio.play_sfx(&"rest", -4.0)
	get_tree().call_group("hud", "show_message", "Rested. Progress saved.", 2.0)


func _room_path() -> String:
	return owner.scene_file_path if owner != null else ""


func _is_current_checkpoint() -> bool:
	return GameState.checkpoint_room != "" and GameState.checkpoint_room == _room_path()


func _set_lit(lit: bool) -> void:
	_sprite.play(&"lit" if lit else &"unlit")
	_glow.visible = lit


func _on_body_entered(body: Node2D) -> void:
	if body is Player:
		_player_inside = body
		_prompt.visible = true


func _on_body_exited(body: Node2D) -> void:
	if body == _player_inside:
		_player_inside = null
		_prompt.visible = false
