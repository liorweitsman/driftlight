class_name LookWindow
extends GameWindow
## Change the hero's look at a mirror in town (head shape, windsock, clothing, colours), with a live preview.
## The editing itself is a LookPicker.

var _picker: LookPicker
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	window_title = "Your look"
	super._ready()
	_rng.randomize()
	_picker = LookPicker.new()
	_picker.position = Vector2(34, 72)
	_picker.job = GameState.job
	_picker.equipped = GameState.equipped
	add_child(_picker)
	var random: Button = make_button("Random")
	random.position = Vector2(LookPicker.COLUMN_X + 34, size.y - 84)
	random.pressed.connect(func() -> void: _picker.set_look(Looks.random_look(_rng)))
	add_child(random)
	var done: Button = make_button("Done")
	done.position = Vector2(size.x - 160, size.y - 84)
	done.pressed.connect(func() -> void:
		GameState.set_look(_picker.get_look())
		close())
	add_child(done)
	opened.connect(func() -> void:
		_picker.job = GameState.job
		_picker.equipped = GameState.equipped
		_picker.set_look(GameState.look))
	closed.connect(func() -> void:
		if not GameState.look_chosen:  # closing the first time keeps the look shown
			GameState.set_look(_picker.get_look()))
	GameState.job_changed.connect(func(new_job: StringName) -> void: _picker.job = new_job)


## The look being tried on (not saved until Done).
func shown_look() -> Dictionary:
	return _picker.get_look()


## Shows a look in the preview (for tests and the Random button).
func _show(look: Dictionary) -> void:
	_picker.set_look(look)
