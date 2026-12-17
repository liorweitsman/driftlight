class_name ItemHover
extends CanvasLayer
## Shows an ItemTooltip while the mouse rests on an item: any UI piece that carries the meta
## `ItemHover.META` (a Callable returning {"item": ItemData, "bonus", "extra", "count", "worn"},
## or {} when it holds nothing), or a drop lying on the ground. The Hud adds one of these.
## The card follows the mouse, flips to stay on screen and is sized like the rest of the UI.

## Meta name a UI piece sets to a Callable that tells what item it holds.
const META: StringName = &"item_tip"

@export_group("Feel")
## Seconds the mouse rests on an item before its card shows.
@export var delay: float = 0.12
## Gap between the mouse pointer and the card (view units).
@export var gap: Vector2 = Vector2(5, 5)
## How close the mouse must be to a drop on the ground to show it (world px).
@export var drop_radius: float = 11.0
@export_group("")

var _card := ItemTooltip.new()
var _shown_for: Variant = null
var _wait: float = 0.0


func _ready() -> void:
	layer = 100
	_card.visible = false
	add_child(_card)


func _process(delta: float) -> void:
	var tip: Dictionary = {} if get_viewport().gui_is_dragging() else hovered_tip()
	if tip.is_empty() or tip.get("item") == null:
		_card.visible = false
		_shown_for = null
		_wait = 0.0
		return
	var key: Array = [tip.get("item"), tip.get("bonus", {}), tip.get("extra", {}), tip.get("count", 1), tip.get("worn", false)]
	if key != _shown_for:
		_shown_for = key
		_wait = 0.0
		_card.visible = false
		_card.show_item(tip)
	_wait += delta
	if _wait >= delay:
		_card.visible = true
		_place()


## What the mouse is resting on: a UI piece's item first, else a drop on the ground.
func hovered_tip() -> Dictionary:
	var node: Node = get_viewport().gui_get_hovered_control()
	if node != null:
		while node != null and node is Control:
			if node.has_meta(META):
				var source: Callable = node.get_meta(META)
				return source.call() if source.is_valid() else {}
			node = node.get_parent()
		return {}  # over some other UI: no drop shows through it
	var mouse: Vector2 = get_viewport().get_canvas_transform().affine_inverse() * get_viewport().get_mouse_position()
	var best: ItemDrop = null
	var best_distance: float = drop_radius
	for drop: Node in get_tree().get_nodes_in_group("item_drops"):
		var item_drop: ItemDrop = drop as ItemDrop
		if item_drop == null or item_drop.item == null:
			continue
		var distance: float = item_drop.global_position.distance_to(mouse + Vector2(0, 5))
		if distance < best_distance:
			best = item_drop
			best_distance = distance
	return {"item": best.item, "count": best.count} if best != null else {}


func _place() -> void:
	var view: Rect2 = get_viewport().get_visible_rect()
	var ui_scale: float = UiFrame.current_ui_scale(self)
	var s: float = UiFrame.root_scale(view.size, ui_scale)
	_card.scale = Vector2(s, s)
	var size: Vector2 = _card.size * s
	var mouse: Vector2 = get_viewport().get_mouse_position()
	var at: Vector2 = mouse + gap
	if at.x + size.x > view.end.x:
		at.x = mouse.x - gap.x - size.x
	if at.y + size.y > view.end.y:
		at.y = mouse.y - gap.y - size.y
	_card.position = at.clamp(view.position, (view.end - size).max(view.position))
