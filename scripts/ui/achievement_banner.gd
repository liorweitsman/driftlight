class_name AchievementBanner
extends NinePatchRect
## A banner that drops in at the top of the screen when you unlock an achievement or finish a
## daily challenge, then slides away. Several in a row wait their turn. The HUD makes one.

const PANEL: Texture2D = preload("res://assets/ui/panel.png")

@export_group("Feel")
## Seconds a banner stays.
@export var show_time: float = 3.2
## Seconds it takes to slide in or out.
@export var slide_time: float = 0.25
## Where it rests (top centre), in 1920x1080 layout pixels.
@export var rest_y: float = 140.0

var _queue: Array[Array] = []
var _busy: bool = false
var _kind: Label
var _title: Label
var _reward: Label


func _ready() -> void:
	texture = PANEL
	patch_margin_left = 20
	patch_margin_top = 20
	patch_margin_right = 20
	patch_margin_bottom = 20
	size = Vector2(900, 150)
	position = Vector2((1920 - size.x) * 0.5, -size.y - 20)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_kind = _label(22, GameWindow.GOLD, 14)
	_title = _label(40, Color.WHITE, 44)
	_reward = _label(22, Color(0.6, 0.95, 0.7), 102)
	visible = false


func _label(font_size: int, colour: Color, y: float) -> Label:
	var label: Label = GameWindow.make_label("", font_size, colour, 6)
	label.position = Vector2(20, y)
	label.size = Vector2(size.x - 40, font_size + 16)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(label)
	return label


## Queues a banner: a small heading ("Achievement unlocked"), a big title and a reward line.
func announce(kind: String, title: String, reward: String) -> void:
	_queue.append([kind, title, reward])
	if not _busy:
		_next()


func _next() -> void:
	if _queue.is_empty():
		_busy = false
		visible = false
		return
	_busy = true
	var entry: Array = _queue.pop_front()
	_kind.text = entry[0]
	_title.text = entry[1]
	_reward.text = entry[2]
	visible = true
	position.y = -size.y - 20
	var t: Tween = create_tween()
	t.tween_property(self, "position:y", rest_y, slide_time).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.tween_interval(show_time)
	t.tween_property(self, "position:y", -size.y - 20, slide_time).set_ease(Tween.EASE_IN)
	t.tween_callback(_next)
