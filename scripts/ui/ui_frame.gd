class_name UiFrame
extends RefCounted
## Fits a UI laid out at 1920x1080 ("layout pixels") to any screen shape. The view keeps its
## 270-unit height and grows sideways on wide screens (ultrawide 21:9 and 32:9) or downwards on
## tall ones (16:10, 4:3), so the layout area grows with it. Each piece of the layout is pinned
## to the side it was drawn near: things in the left third stay at the left edge, the right third
## at the right edge, the middle stays centred (the same for top, middle and bottom). Full-width
## strips (the status bar, titles, backgrounds) stretch. Nothing is stretched out of shape.
## UI scale (from WindowMode) shrinks the whole layout, giving it more room.

## The size the UI was laid out at.
const LAYOUT: Vector2 = Vector2(1920, 1080)
## Layout pixels per view unit at UI scale 1 (the view is 480x270 at 16:9).
const PIXELS_PER_UNIT: float = 4.0
## A strip this wide (or tall) or more stretches with the screen (layout pixels).
const STRETCH_SIZE: float = 1500.0
const META: StringName = &"ui_frame_pinned"


## The layout area for a view of `view_size` units at `ui_scale` (never smaller than 1920x1080).
static func layout_size(view_size: Vector2, ui_scale: float) -> Vector2:
	var size: Vector2 = view_size * PIXELS_PER_UNIT / maxf(ui_scale, 0.1)
	return Vector2(maxf(size.x, LAYOUT.x), maxf(size.y, LAYOUT.y))


## The root's scale for that area, so it exactly fills the view.
static func root_scale(view_size: Vector2, ui_scale: float) -> float:
	return view_size.y / layout_size(view_size, ui_scale).y if view_size.x / view_size.y >= LAYOUT.x / LAYOUT.y \
		else view_size.x / layout_size(view_size, ui_scale).x


## A piece whose gaps to both edges differ by less than this share of the layout stays centred.
const CENTRE_BAND: float = 0.1


## Which edge a piece sits near along one axis: 0 start, 0.5 middle, 1 end, -1 stretch.
static func side(start: float, length: float, full: float) -> float:
	if length >= STRETCH_SIZE * full / LAYOUT.x:
		return -1.0
	var before: float = start
	var after: float = full - start - length
	if absf(before - after) < full * CENTRE_BAND:
		return 0.5
	return 0.0 if before < after else 1.0


## Pins one child (positioned in 1920x1080 layout pixels) to its side of the screen. A plain
## Control that fills the whole layout holds layout-pixel content, so it is centred, not stretched.
static func pin(child: Control) -> void:
	if child.has_meta(META):
		return
	child.set_meta(META, true)
	var rect := Rect2(child.position, child.size)
	var holder: bool = child.get_class() == "Control"
	var h: float = float(child.get_meta(&"ui_pin_x")) if child.has_meta(&"ui_pin_x") else side(rect.position.x, rect.size.x, LAYOUT.x)
	var v: float = float(child.get_meta(&"ui_pin_y")) if child.has_meta(&"ui_pin_y") else side(rect.position.y, rect.size.y, LAYOUT.y)
	if holder:
		h = 0.5 if h < 0.0 else h
		v = 0.5 if v < 0.0 else v
	_pin_axis(child, rect.position.x, rect.size.x, LAYOUT.x, h, SIDE_LEFT, SIDE_RIGHT)
	_pin_axis(child, rect.position.y, rect.size.y, LAYOUT.y, v, SIDE_TOP, SIDE_BOTTOM)


static func _pin_axis(child: Control, start: float, length: float, full: float, at: float, low: Side, high: Side) -> void:
	if at < 0.0:
		child.set_anchor(high, 1.0, false, false)
		child.set_anchor(low, 0.0, false, false)
		child.set_offset(low, start)
		child.set_offset(high, start + length - full)
	else:
		# The far side first: Godot won't move the near anchor past the far one.
		child.set_anchor(high, at, false, false)
		child.set_anchor(low, at, false, false)
		child.set_offset(low, start - at * full)
		child.set_offset(high, start + length - at * full)


## Keeps `root` (a 1920x1080 layout) filling its viewport: pins its children now and as they're
## added, and refits when the window or the UI scale changes.
static func track(root: Control) -> void:
	for child: Node in root.get_children():
		if child is Control:
			pin(child)
	root.child_entered_tree.connect(func(child: Node) -> void:
		if child is Control:
			(func() -> void: if is_instance_valid(child): pin(child)).call_deferred())
	var refit: Callable = func() -> void: if is_instance_valid(root): fit(root)
	root.get_viewport().size_changed.connect(refit)
	var settings: Node = root.get_tree().root.get_node_or_null(^"WindowMode")
	if settings != null and settings.has_signal(&"ui_scale_changed"):
		settings.connect(&"ui_scale_changed", func(_s: float) -> void: refit.call())
	fit(root)


## Sizes and scales `root` for the current view and UI scale.
static func fit(root: Control) -> void:
	var view: Vector2 = root.get_viewport().get_visible_rect().size
	var ui_scale: float = current_ui_scale(root)
	var area: Vector2 = layout_size(view, ui_scale)
	var s: float = root_scale(view, ui_scale)
	root.scale = Vector2(s, s)
	root.position = ((view - area * s) / 2.0).round()
	root.size = area


static func current_ui_scale(node: Node) -> float:
	var settings: Node = node.get_tree().root.get_node_or_null(^"WindowMode") if node.is_inside_tree() else null
	return float(settings.get(&"ui_scale")) if settings != null else 1.0
