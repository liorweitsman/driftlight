class_name ItemDrop
extends CharacterBody2D
## An item lying on the ground. Pops out of a defeated enemy, lands, bobs gently, and goes into
## the inventory when the player touches it and presses the pickup key. Fades away if left alone.

const SCENE_PATH: String = "res://scenes/pickups/item_drop.tscn"

## Downward acceleration (px/s²).
@export var gravity: float = 700.0
## Horizontal speed lost per second while on the ground (px/s²).
@export var ground_friction: float = 500.0
## Seconds before it can be picked up, so it visibly pops out first.
@export var collect_delay: float = 0.35
## Seconds it stays on the ground before fading away.
@export var lifetime: float = 90.0
## Height of the idle bob (px).
@export var bob_height: float = 1.5
## Bobs per second.
@export var bob_speed: float = 1.2

var item: ItemData
var count: int = 1

var _age: float = 0.0

@onready var _sprite: Sprite2D = $Sprite
@onready var _collector: Area2D = $Collector


## Spawns one drop of `amount` x `what` under `parent`, popping out of `at_position` (global).
static func spawn(parent: Node, at_position: Vector2, what: ItemData, amount: int) -> ItemDrop:
	var drop: ItemDrop = (load(SCENE_PATH) as PackedScene).instantiate()
	drop.item = what
	drop.count = amount
	drop.velocity = Vector2(randf_range(-60.0, 60.0), randf_range(-210.0, -150.0))
	parent.add_child.call_deferred(drop)
	drop.set_deferred("global_position", at_position)
	return drop


func _ready() -> void:
	add_to_group("item_drops")
	if item != null:
		_sprite.texture = item.icon


func _physics_process(delta: float) -> void:
	_age += delta
	velocity.y += gravity * delta
	if is_on_floor():
		velocity.x = move_toward(velocity.x, 0.0, ground_friction * delta)
	move_and_slide()
	_sprite.position.y = -6.0 - (sin(_age * TAU * bob_speed) * 0.5 + 0.5) * bob_height if is_on_floor() else -6.0
	if _age > lifetime:
		modulate.a = maxf(0.0, 1.0 - (_age - lifetime))
		if modulate.a <= 0.0:
			queue_free()


## True when `body` is touching this drop and it has finished popping out.
func can_be_picked_by(body: Node2D) -> bool:
	return _age >= collect_delay and body in _collector.get_overlapping_bodies()


## Puts the item into the inventory. Returns false if there was no room for any of it.
func pick_up() -> bool:
	var left: int = GameState.inventory.add(item, count)
	if left == count:
		get_tree().call_group("hud", "show_message", "Your %s tab is full." % ItemData.kind_name(item.kind), 1.5)
		return false
	get_tree().call_group("hud", "log_pickup", item, count - left)
	Audio.play_sfx(&"pickup", -4.0)
	if left > 0:
		count = left
		return true
	queue_free()
	return true
