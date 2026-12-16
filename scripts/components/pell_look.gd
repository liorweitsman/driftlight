class_name PellLook
extends Node
## Dresses an AnimatedSprite2D as the hero: the sprite shows the body layer for the class, and this adds
## the other layers that follow its animation and frame: the hood's windsock tail (behind), the head
## (hood and mask) and the arm (front arm, weapon, eyes and helm) on top. Colours come from
## GameState.look through the pell_tint shader. Add as a child of the sprite.

## Follow GameState (class and look) and update when they change. Off for previews that set their own.
@export var follow_game_state: bool = true

var job: StringName = Jobs.WANDERER
var look: Dictionary = Looks.default_look()

var _tail := AnimatedSprite2D.new()
var _head := AnimatedSprite2D.new()
var _arm := AnimatedSprite2D.new()
var _paths: Array[String] = []

@onready var _body: AnimatedSprite2D = get_parent() as AnimatedSprite2D


func _ready() -> void:
	for layer: AnimatedSprite2D in [_tail, _head, _arm]:
		layer.centered = _body.centered
		layer.offset = _body.offset
		_body.add_child.call_deferred(layer)
	_tail.name = "Tail"
	_tail.show_behind_parent = true
	_head.name = "Head"
	_arm.name = "Arm"
	_body.animation_changed.connect(_sync)
	_body.frame_changed.connect(_sync)
	if follow_game_state:
		GameState.job_changed.connect(func(_job: StringName) -> void: _from_game_state())
		GameState.look_changed.connect(_from_game_state)
		_from_game_state()
	else:
		dress(job, look)


## Puts on a class's outfit and a look.
func dress(new_job: StringName, new_look: Dictionary) -> void:
	job = new_job
	look = Looks.sanitize(new_look)
	var paths: Array[String] = Looks.layer_paths(job, look)
	var sprites: Array[AnimatedSprite2D] = [_tail, _body, _head, _arm]
	for i: int in sprites.size():
		if not ResourceLoader.exists(paths[i]):
			continue
		var sprite: AnimatedSprite2D = sprites[i]
		if _paths.size() != paths.size() or _paths[i] != paths[i]:
			var animation: StringName = _body.animation
			sprite.sprite_frames = load(paths[i])
			sprite.material = Looks.make_material(paths[i], look, job)
			if sprite == _body:
				_body.play(animation)
		else:
			Looks.apply_colors(sprite.material as ShaderMaterial, look, job)
	_paths = paths
	_sync()


func _from_game_state() -> void:
	dress(GameState.job, GameState.look)


## The layers copy the body's animation and frame (they never play on their own).
func _sync() -> void:
	for layer: AnimatedSprite2D in [_tail, _head, _arm]:
		if layer.sprite_frames == null or not layer.sprite_frames.has_animation(_body.animation):
			continue
		if layer.animation != _body.animation:
			layer.animation = _body.animation
		layer.frame = _body.frame
		layer.pause()
