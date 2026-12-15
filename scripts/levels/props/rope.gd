class_name Rope
extends Area2D
## A rope hanging down from its node position (the top, where it's tied on). Press Up while
## touching it to grab it, or Down while standing at its top; then Up/Down climbs, and Jump with
## a direction lets go. Reaching the top puts you on the ledge it hangs from.

const STRIP: Texture2D = preload("res://assets/sprites/fx/rope.png")
const KNOT: Texture2D = preload("res://assets/sprites/fx/rope_top.png")

## How far the rope hangs down from its top (px).
@export var length: float = 64.0
## Width of the area you can grab (px).
@export var grab_width: float = 10.0

## The grab area reaches this far above the top, so you can grab it from the ledge (px).
const TOP_REACH: float = 14.0


func _ready() -> void:
	collision_layer = 32
	collision_mask = 2
	monitorable = false
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(grab_width, length + TOP_REACH)
	shape.shape = rect
	shape.position = Vector2(0, (length - TOP_REACH) / 2.0)
	add_child(shape)
	var strip := TextureRect.new()
	strip.texture = STRIP
	strip.stretch_mode = TextureRect.STRETCH_TILE
	strip.position = Vector2(-4, 0)
	strip.size = Vector2(32, length * 4.0)
	strip.scale = Vector2(0.25, 0.25)
	strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip.z_index = -1
	add_child(strip)
	var knot := Sprite2D.new()
	knot.texture = KNOT
	knot.scale = Vector2(0.25, 0.25)
	knot.position = Vector2(0, 1)
	knot.z_index = -1
	add_child(knot)
	body_entered.connect(func(body: Node2D) -> void:
		if body is Player:
			(body as Player).touch_rope(self, true))
	body_exited.connect(func(body: Node2D) -> void:
		if body is Player:
			(body as Player).touch_rope(self, false))


func top_y() -> float:
	return global_position.y


func bottom_y() -> float:
	return global_position.y + length
