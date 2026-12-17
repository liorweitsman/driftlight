class_name TierGlow
extends Control
## A soft glow behind an item's icon in a slot (bag, equipment), in the colour of the piece's
## quality tier (ItemData.tier), so rare, epic and legendary finds stand out in the grid.
## Rare glows softly, epic brighter, legendary brightest with a slow shimmer. Fill the slot with it
## and put it under the icon.

## Glow strength by tier (Common .. Legendary), from 0 (none) to 1.
@export var strength: Array[float] = [0.0, 0.0, 0.45, 0.7, 0.95]
## Pulses per second.
@export var pulse_speed: float = 0.7
## How much the glow pulses (fraction of its strength).
@export var pulse_amount: float = 0.25
## Width of the coloured rim inside the slot (px).
@export var rim_width: float = 3.0
## Rim corner radius (px).
@export var rim_radius: float = 12.0

static var _gradient: GradientTexture2D

var tier: int = 0
var _color: Color = Color.WHITE
var _age: float = 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var additive := CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	material = additive
	set_process(false)


## Shows the glow for a piece of `item_tier` (an ItemData.Rarity); hides it below rare.
func show_tier(item_tier: int) -> void:
	tier = clampi(item_tier, 0, strength.size() - 1)
	_color = ItemData.RARITY_COLORS[tier]
	visible = strength[tier] > 0.0
	set_process(visible)
	queue_redraw()


## How bright the glow is right now (0..1).
func brightness() -> float:
	return strength[tier] * (1.0 - pulse_amount * (0.5 + 0.5 * sin(_age * TAU * pulse_speed)))


func _process(delta: float) -> void:
	_age += delta
	queue_redraw()


func _draw() -> void:
	var glow: float = brightness()
	if glow <= 0.0:
		return
	var color := Color(_color, glow)
	draw_texture_rect(_glow_texture(), Rect2(Vector2.ZERO, size), false, color)
	var rim := StyleBoxFlat.new()
	rim.draw_center = false
	rim.border_color = Color(_color, glow * 0.9)
	rim.set_border_width_all(int(rim_width))
	rim.set_corner_radius_all(int(rim_radius))
	draw_style_box(rim, Rect2(Vector2.ONE * 4.0, size - Vector2.ONE * 8.0))


static func _glow_texture() -> GradientTexture2D:
	if _gradient == null:
		var gradient := Gradient.new()
		gradient.set_color(0, Color(1, 1, 1, 0.9))
		gradient.add_point(0.55, Color(1, 1, 1, 0.35))
		gradient.set_color(gradient.get_point_count() - 1, Color(1, 1, 1, 0.0))
		_gradient = GradientTexture2D.new()
		_gradient.gradient = gradient
		_gradient.fill = GradientTexture2D.FILL_RADIAL
		_gradient.fill_from = Vector2(0.5, 0.5)
		_gradient.fill_to = Vector2(1.0, 0.5)
		_gradient.width = 64
		_gradient.height = 64
	return _gradient
