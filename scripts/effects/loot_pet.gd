class_name LootPet
extends Node2D
## The Lantern Wisp (GameState.pet): a little lantern-spirit that floats behind the hero and, when
## something lies on the ground nearby, drifts over and puts it in the bag. Built in code by World
## (`World._sync_pet`), so it has no scene of its own. Items that don't fit are left where they are.

@export_group("Follow")
## Where it hovers, relative to the hero's feet, when facing right (mirrored when facing left), in world px.
@export var hover_offset: Vector2 = Vector2(-18.0, -34.0)
## How quickly it catches up with the hero (higher = snappier), per second.
@export var follow_rate: float = 5.0
## How far up and down it bobs while it floats, in world px.
@export var bob_height: float = 2.5
## How fast it bobs, in cycles per second.
@export var bob_speed: float = 0.8
@export_group("Gathering")
## How far from the hero it notices items on the ground, in world px.
@export var reach: float = 140.0
## How fast it flies to an item, in world px per second.
@export var fetch_speed: float = 260.0
## How close it must get to an item to pick it up, in world px.
@export var grab_distance: float = 10.0
## How long it leaves an item alone after finding it doesn't fit in the bag, in seconds.
@export var full_bag_wait: float = 4.0
@export_group("Look")
## Size of the icon art on screen (the icons are drawn at 96 px).
@export var art_scale: float = 0.12
## Radius of the warm glow around it, in world px.
@export var glow_radius: float = 6.0
## The warm glow around it.
@export var glow_color: Color = Color(1.0, 0.82, 0.45, 0.35)
@export_group("")

var hero: Node2D = null
var _target: ItemDrop = null
var _skip_until: Dictionary = {}  # ItemDrop instance id -> time (s) to try again
var _time: float = 0.0
var _sprite: Sprite2D = null


func _ready() -> void:
	z_index = 5
	var item: ItemData = ItemData.find(GameState.pet)
	_sprite = Sprite2D.new()
	_sprite.texture = item.icon if item != null else null
	_sprite.scale = Vector2.ONE * art_scale
	_sprite.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # bobs every frame
	add_child(_sprite)
	snap_to_hero()


## Puts it straight beside the hero (after a teleport or a room change).
func snap_to_hero() -> void:
	_target = null
	if hero != null:
		global_position = hover_point()
		reset_physics_interpolation()


## Where it floats when it has nothing to fetch.
func hover_point() -> Vector2:
	var turned: Variant = hero.get("facing")
	var facing: float = -1.0 if turned is float and turned < 0.0 else 1.0
	return hero.global_position + Vector2(hover_offset.x * facing, hover_offset.y)


func _process(delta: float) -> void:
	_time += delta
	_sprite.position.y = sin(_time * TAU * bob_speed) * bob_height
	queue_redraw()


func _draw() -> void:
	draw_circle(_sprite.position, glow_radius, glow_color)


func _physics_process(delta: float) -> void:
	if hero == null:
		return
	if _target == null or not is_instance_valid(_target) or _target.is_queued_for_deletion():
		_target = _find_item()
	if _target == null:
		global_position = global_position.lerp(hover_point(), 1.0 - exp(-follow_rate * delta))
		return
	global_position = global_position.move_toward(_target.global_position, fetch_speed * delta)
	if global_position.distance_to(_target.global_position) <= grab_distance:
		if not _target.pick_up(false):
			_skip_until[_target.get_instance_id()] = Time.get_ticks_msec() / 1000.0 + full_bag_wait
		_target = null


func _find_item() -> ItemDrop:
	var now: float = Time.get_ticks_msec() / 1000.0
	var best: ItemDrop = null
	var best_distance: float = reach
	for node: Node in get_tree().get_nodes_in_group("item_drops"):
		var drop := node as ItemDrop
		if drop == null or drop.is_queued_for_deletion() or drop.age() < drop.collect_delay or drop.from_hero:
			continue
		if _skip_until.get(drop.get_instance_id(), 0.0) > now:
			continue
		var distance: float = drop.global_position.distance_to(hero.global_position)
		if distance < best_distance:
			best = drop
			best_distance = distance
	return best
