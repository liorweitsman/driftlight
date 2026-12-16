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
@export_group("Rarity glow")
## Radius of the soft glow under uncommon and rarer drops (px).
@export var glow_radius: float = 14.0
## Height of the light pillar above rare and rarer drops (px).
@export var pillar_height: float = 46.0
## Width of the light pillar (px).
@export var pillar_width: float = 9.0
## Glow pulses per second.
@export var glow_pulse_speed: float = 0.8
@export_group("")

var item: ItemData
var count: int = 1

var _age: float = 0.0
var _glow: Node2D = null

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
		if item.rarity >= ItemData.Rarity.UNCOMMON:
			_add_glow()


## A soft coloured glow (and, for rare and rarer finds, a pillar of light) so good drops stand out.
func _add_glow() -> void:
	_glow = Node2D.new()
	_glow.z_index = -1
	var additive := CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	var color: Color = item.rarity_color()
	var halo := Sprite2D.new()
	halo.texture = _gradient_texture(GradientTexture2D.FILL_RADIAL, Vector2(0.5, 0.5), Vector2(1.0, 0.5))
	halo.scale = Vector2.ONE * glow_radius * 2.0 / 64.0
	halo.position = Vector2(0, -6)
	halo.modulate = color
	halo.material = additive
	_glow.add_child(halo)
	if item.rarity >= ItemData.Rarity.RARE:
		var pillar := Sprite2D.new()
		pillar.texture = _gradient_texture(GradientTexture2D.FILL_LINEAR, Vector2(0.5, 1.0), Vector2(0.5, 0.0))
		pillar.scale = Vector2(pillar_width / 64.0, pillar_height / 64.0)
		pillar.position = Vector2(0, -pillar_height / 2.0)
		pillar.modulate = color
		pillar.material = additive
		_glow.add_child(pillar)
	add_child(_glow)
	move_child(_glow, 0)


static func _gradient_texture(fill: GradientTexture2D.Fill, from: Vector2, to: Vector2) -> GradientTexture2D:
	var gradient := Gradient.new()
	gradient.set_color(0, Color(1, 1, 1, 1.0))
	gradient.set_color(1, Color(1, 1, 1, 0.0))
	var texture := GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = fill
	texture.fill_from = from
	texture.fill_to = to
	texture.width = 64
	texture.height = 64
	return texture


func _physics_process(delta: float) -> void:
	_age += delta
	velocity.y += gravity * delta
	if is_on_floor():
		velocity.x = move_toward(velocity.x, 0.0, ground_friction * delta)
	move_and_slide()
	_sprite.position.y = -6.0 - (sin(_age * TAU * bob_speed) * 0.5 + 0.5) * bob_height if is_on_floor() else -6.0
	if _glow != null:
		_glow.modulate.a = 0.7 + 0.3 * sin(_age * TAU * glow_pulse_speed)
	if _age > lifetime:
		modulate.a = maxf(0.0, 1.0 - (_age - lifetime))
		if modulate.a <= 0.0:
			queue_free()


## True when `body` is touching this drop and it has finished popping out.
func can_be_picked_by(body: Node2D) -> bool:
	return _age >= collect_delay and body in _collector.get_overlapping_bodies()


## Puts the item into the inventory. Returns false if there was no room for any of it.
func pick_up() -> bool:
	var bonus: Dictionary = GameState.roll_gear(item)
	var left: int = GameState.inventory.add(item, count, bonus) if not bonus.is_empty() else GameState.give_item(item, count)
	if left == count:
		get_tree().call_group("hud", "show_message", "Your %s tab is full." % ItemData.kind_name(item.kind), 1.5)
		return false
	get_tree().call_group("hud", "log_pickup", item, count - left, bonus)
	GameState.record_pickup(item, count - left)
	Audio.play_sfx(&"rare_find" if item.rarity >= ItemData.Rarity.RARE else &"pickup", -4.0)
	if left > 0:
		count = left
		return true
	queue_free()
	return true
