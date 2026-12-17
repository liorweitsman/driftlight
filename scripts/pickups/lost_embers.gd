class_name LostEmbers
extends Area2D
## The embers you dropped when you died. Touch them to get them back (only one chance).

const SCENE_PATH: String = "res://scenes/pickups/lost_embers.tscn"

## Pulses per second of the glow.
@export var pulse_speed: float = 3.0
## Seconds before it can be picked up, so it isn't collected by the respawning player.
@export var arm_delay: float = 0.5

var _age: float = 0.0

@onready var _glow: Sprite2D = $Glow


static func spawn(parent: Node, at_position: Vector2) -> LostEmbers:
	var pile: LostEmbers = (load(SCENE_PATH) as PackedScene).instantiate()
	parent.add_child(pile)
	pile.global_position = at_position
	return pile


func _process(_delta: float) -> void:
	_glow.self_modulate.a = 0.5 + 0.5 * sin(Time.get_ticks_msec() / 1000.0 * pulse_speed * TAU)


func _physics_process(delta: float) -> void:
	_age += delta
	if _age < arm_delay:
		return
	for body: Node2D in get_overlapping_bodies():
		if body is Player and not (body as Player).is_dead():
			var recovered: int = GameState.recover_lost_embers()
			Audio.play_sfx(&"ember")
			get_tree().call_group("hud", "show_message", "Recovered %s embers." % Fmt.num(recovered), 2.0)
			queue_free()
			return
