class_name Lighthouse
extends Area2D
## A small wind lighthouse: rest here (Up or Interact) to heal, save, and respawn here after dying.

## Color of the lamp once lit.
@export var lit_color: Color = Color(1.0, 0.78, 0.42)
## Color of the lamp before you first rest here.
@export var unlit_color: Color = Color(0.35, 0.33, 0.3)
## Where the player stands when respawning, relative to the lighthouse (px).
@export var respawn_offset: Vector2 = Vector2(0, -10)

var _player_inside: Player = null

@onready var _lamp: ColorRect = $Visual/Lamp
@onready var _glow: ColorRect = $Visual/Glow
@onready var _prompt: Label = $Prompt


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	_prompt.visible = false
	_set_lit(_is_current_checkpoint())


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
	_lamp.color = lit_color if lit else unlit_color
	_glow.visible = lit


func _on_body_entered(body: Node2D) -> void:
	if body is Player:
		_player_inside = body
		_prompt.visible = true


func _on_body_exited(body: Node2D) -> void:
	if body == _player_inside:
		_player_inside = null
		_prompt.visible = false
