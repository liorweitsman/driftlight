class_name Juice
extends RefCounted
## Small shared touches that make hits feel solid: a hit-pause (the whole game holds still for a few
## hundredths of a second) and a camera kick. Callers pass their own exported timings.

## Real time (ms) the current hit-pause ends at.
static var _pause_until: int = 0
## Turn hit-pauses off (tests that count frames can).
static var pauses_enabled: bool = true
## How slow the game runs during a hit-pause (0.05 = nearly still).
const PAUSE_SCALE: float = 0.05


## Holds the game nearly still for `seconds` of real time. Overlapping pauses extend, never stack.
static func hit_pause(tree: SceneTree, seconds: float) -> void:
	if not pauses_enabled or seconds <= 0.0 or tree == null:
		return
	var until: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	if until <= _pause_until:
		return
	_pause_until = until
	Engine.time_scale = PAUSE_SCALE
	_release_later(tree, seconds)


## Lets the game run again once the pause is over (timers can fire a little early: check, re-arm).
static func _release_later(tree: SceneTree, seconds: float) -> void:
	tree.create_timer(maxf(seconds, 0.005), true, false, true).timeout.connect(func() -> void:
		var left: int = _pause_until - Time.get_ticks_msec()
		if left > 0:
			_release_later(tree, left / 1000.0)
		else:
			Engine.time_scale = 1.0)


## Shakes `camera` by `strength` px for `seconds`, settling back to no offset.
static func kick(camera: Camera2D, strength: float, seconds: float) -> void:
	if camera == null or strength <= 0.0 or seconds <= 0.0:
		return
	if camera.has_meta(&"kick_tween"):
		var old: Tween = camera.get_meta(&"kick_tween") as Tween
		if old != null and old.is_valid():
			old.kill()
	var tween: Tween = camera.create_tween()
	camera.set_meta(&"kick_tween", tween)
	var steps: int = 4
	for i: int in steps:
		var fade: float = 1.0 - float(i) / steps
		var offset := Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)).normalized() * strength * fade
		tween.tween_property(camera, "offset", offset, seconds / (steps + 1))
	tween.tween_property(camera, "offset", Vector2.ZERO, seconds / (steps + 1))


## The player's camera, if there is one.
static func player_camera(tree: SceneTree) -> Camera2D:
	var player: Node = tree.get_first_node_in_group("player") if tree != null else null
	return player.get(&"camera") as Camera2D if player != null else null
