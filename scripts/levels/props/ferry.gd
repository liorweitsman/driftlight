class_name Ferry
extends Portal
## The sky ferry between continents. Stand by it and press Up to sail; the trip costs embers.
## It rocks gently at its mooring.

@export_group("Fare")
## Embers the trip costs (0 = free).
@export var fare: int = 30
@export_group("Bobbing")
## How far the boat rises and sinks (world units).
@export var bob_height: float = 1.5
## Bobs per second.
@export var bob_speed: float = 0.35
@export_group("")

var _time: float = 0.0

@onready var _boat: Sprite2D = $Boat
@onready var _boat_rest: Vector2 = _boat.position


func _ready() -> void:
	super()
	_boat.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # bobs every frame


func _process(delta: float) -> void:
	_time += delta
	_boat.position = _boat_rest + Vector2(0, sin(_time * TAU * bob_speed) * bob_height)
	_boat.rotation = sin(_time * TAU * bob_speed * 0.7) * 0.012


func prompt_action() -> String:
	return sail_text(destination_name, fare)


func try_travel() -> void:
	if not GameState.spend_embers(fare):
		get_tree().call_group("hud", "show_message", short_text(fare, GameState.embers), 2.0)
		return
	Audio.play_sfx(&"portal", -8.0)
	player_entered.emit(self)


## The prompt, e.g. "Sail to Glass Reach (30 embers)".
static func sail_text(destination: String, cost: int) -> String:
	return "Sail to %s (%s embers)" % [destination, Fmt.num(cost)] if cost > 0 else "Sail to %s" % destination


## What the captain says when you can't pay.
static func short_text(cost: int, have: int) -> String:
	return "The ferry costs %s embers. You have %s." % [Fmt.num(cost), Fmt.num(have)]
