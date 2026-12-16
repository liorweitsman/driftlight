class_name HeroPortrait
extends Control
## A still picture of the hero for windows (character slots, character creation, the mirror, the
## equipment window): the same layers and worn gear as in play (PellLook), one frame of an animation,
## scaled to fill the control. Built in code: HeroPortrait.new(), then dress().

var _holder := Node2D.new()
var _sprite := AnimatedSprite2D.new()
var _look := PellLook.new()
var _animation: StringName = &"idle"
var _frame: int = 0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_look.follow_game_state = false
	_sprite.sprite_frames = load(Looks.body_path(Jobs.WANDERER))
	_sprite.add_child(_look)
	_holder.add_child(_sprite)
	add_child(_holder)
	resized.connect(_fit)


func _ready() -> void:
	_fit()
	_show_frame()


## Shows a class, look and gear (slot -> item id) on one frame of an animation.
func dress(job: StringName, look: Dictionary, equipped: Dictionary = {}, animation: StringName = &"idle",
		frame: int = 0) -> void:
	_look.job = job
	_look.look = look
	_look.equipped = equipped
	_animation = animation
	_frame = frame
	if _look.is_node_ready():
		_look.dress(job, look, equipped)
	_show_frame()


## Shows another frame without changing the outfit.
func show_frame(animation: StringName, frame: int) -> void:
	_animation = animation
	_frame = frame
	_show_frame()


func _show_frame() -> void:
	if _sprite.sprite_frames == null or not _sprite.sprite_frames.has_animation(_animation):
		return
	_sprite.animation = _animation
	_sprite.frame = _frame
	_sprite.pause()


func _fit() -> void:
	var frame_size := Vector2(128, 160)
	var fit: float = minf(size.x / frame_size.x, size.y / frame_size.y)
	_sprite.scale = Vector2(fit, fit)
	_holder.position = size / 2.0
