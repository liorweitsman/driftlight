class_name CreatureTag
extends Node2D
## The name and health bar shown above a creature while you fight it: appears on a hit, follows the
## creature, and fades a few seconds after the last hit. Drawn in code (world units), the name with a
## Label at 4x for crisp text. Bosses use the HUD's big bar instead.

## Seconds the tag stays after the last hit, and how long it takes to fade out.
@export var show_time: float = 4.0
@export var fade_time: float = 0.6
## Size of the bar (world px) and the gap between the bar and the creature's head (px).
@export var bar_size: Vector2 = Vector2(30, 3.5)
@export var head_gap: float = 4.0
## How fast the pale "just lost" part of the bar drains to the real health (fraction of the bar per second).
@export var drain_speed: float = 0.8
## Colours: full health, low health, the drained part, the frame.
@export var full_color: Color = Color(0.95, 0.3, 0.28)
@export var low_color: Color = Color(1.0, 0.62, 0.2)
@export var drain_color: Color = Color(1.0, 0.92, 0.75, 0.9)
@export var frame_color: Color = Color(0.08, 0.06, 0.1, 0.85)
## The name's colour, and an elite's.
@export var name_color: Color = Color(1.0, 0.97, 0.9)
@export var elite_color: Color = Color(1.0, 0.82, 0.3)

const TEXT_SCALE: float = 0.25

var _health: Health
var _shown: float = 0.0
var _left: float = 0.0
var _label: Label


## Puts a tag on `creature` (once) and shows it; called when the creature is hit.
static func show_on(creature: Enemy, head_y: float) -> void:
	var tag: CreatureTag = creature.get_node_or_null("CreatureTag") as CreatureTag
	if tag == null:
		tag = CreatureTag.new()
		tag.name = "CreatureTag"
		tag._health = creature.health
		tag._shown = health_fraction(creature.health.current, creature.health.max_health)
		creature.add_child(tag)
		tag.z_index = 20
	tag.position = Vector2(0, head_y - tag.head_gap)
	tag.set_title(("Elite " if creature.is_elite else "") + creature.shown_name(), creature.is_elite)
	tag.ping()


func _ready() -> void:
	_label = Label.new()
	_label.add_theme_font_size_override("font_size", 30)
	_label.add_theme_constant_override("outline_size", 8)
	_label.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.08))
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_label.scale = Vector2.ONE * TEXT_SCALE
	add_child(_label)


func set_title(text: String, elite: bool) -> void:
	_label.text = text
	_label.add_theme_color_override("font_color", elite_color if elite else name_color)
	_label.reset_size()
	_label.position = Vector2(-_label.size.x * TEXT_SCALE / 2.0, -bar_size.y - _label.size.y * TEXT_SCALE)


## Shows the tag again for show_time seconds.
func ping() -> void:
	_left = show_time + fade_time
	modulate.a = 1.0
	visible = true


## The fraction of the bar drawn as health (0..1).
static func health_fraction(current: int, most: int) -> float:
	return clampf(float(current) / float(maxi(most, 1)), 0.0, 1.0)


func _process(delta: float) -> void:
	if _health == null:
		return
	var real: float = health_fraction(_health.current, _health.max_health)
	_shown = move_toward(_shown, real, drain_speed * delta) if _shown > real else real
	_left -= delta
	modulate.a = clampf(_left / fade_time, 0.0, 1.0)
	visible = _left > 0.0 and not _health.is_dead()
	# The creature flips and squashes its visual, not this node; keep the tag upright and unmirrored.
	global_scale = Vector2.ONE
	global_rotation = 0.0
	queue_redraw()


func _draw() -> void:
	if _health == null:
		return
	var real: float = health_fraction(_health.current, _health.max_health)
	var origin := Vector2(-bar_size.x / 2.0, -bar_size.y)
	draw_rect(Rect2(origin - Vector2(1, 1), bar_size + Vector2(2, 2)), frame_color)
	draw_rect(Rect2(origin, Vector2(bar_size.x * _shown, bar_size.y)), drain_color)
	draw_rect(Rect2(origin, Vector2(bar_size.x * real, bar_size.y)), low_color if real < 0.3 else full_color)
