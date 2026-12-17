class_name StartScreen
extends Control
## The first screen: up to GameState.SLOT_COUNT characters, each in its own save slot.
## Play a character, delete one (press Delete twice), or create a new one in an empty slot:
## name, class (Warrior, Archer, Thief, Mage) and look (head, windsock, clothing and colours).
## Laid out at 1920x1080 inside Root, scaled to the 480x270 view like the HUD.

const WORLD_SCENE: String = "res://scenes/levels/world.tscn"
const CARD_SIZE: Vector2 = Vector2(400, 640)
const CARD_GAP: float = 30.0
const CARD_TOP: float = 250.0
const STAGE: Texture2D = preload("res://assets/ui/preview_stage.png")
const CREATE_RECT: Rect2 = Rect2(150, 110, 1620, 900)

## Music on this screen.
@export var music: AudioStream = preload("res://assets/audio/music/windlight.ogg")
## How fast the backdrop's islands drift, in pixels per second (1920x1080 space).
@export var drift_speed: float = 14.0

var _cards: Array[Control] = []
var _select: Control
var _create: NinePatchRect
var _name_edit: LineEdit
var _class_buttons: Dictionary[StringName, Button] = {}
var _blurb: Label
var _picker: LookPicker
var _new_job: StringName = &"blade"
var _create_slot: int = 1
var _rng := RandomNumberGenerator.new()
var _drift: float = 0.0

@onready var _root: Control = $Root
@onready var _islands: TextureRect = $Root/Islands
@onready var _title: Label = $Root/Title


func _ready() -> void:
	get_tree().paused = false
	_rng.randomize()
	GameState.autosave_enabled = false
	GameState.migrate_old_save()
	if music != null:
		Audio.play_music(music)
	_select = Control.new()
	_select.size = Vector2(1920, 1080)
	_select.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_select)
	var heading: Label = GameWindow.make_label("Choose a character", 34, GameWindow.SOFT, 8)
	heading.position = Vector2(0, 186)
	heading.size = Vector2(1920, 50)
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_select.add_child(heading)
	_build_create_panel()
	var stamp: Label = GameWindow.make_label(BuildInfo.label(), 18, GameWindow.SOFT, 4)
	stamp.name = "BuildStamp"
	stamp.position = Vector2(1500, 1040)
	stamp.size = Vector2(400, 28)
	stamp.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	stamp.modulate.a = 0.7
	_root.add_child(stamp)
	refresh_cards()
	($Root/Sky as TextureRect).stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED  # no stretching on wide screens
	UiFrame.track(_root)


func _process(delta: float) -> void:
	_drift += drift_speed * delta
	_islands.position.x = -fposmod(_drift, float(_islands.texture.get_width()))


## Rebuilds the slot cards from the save files.
func refresh_cards() -> void:
	for card: Control in _cards:
		card.queue_free()
	_cards.clear()
	var width: float = GameState.SLOT_COUNT * CARD_SIZE.x + (GameState.SLOT_COUNT - 1) * CARD_GAP
	var left: float = (1920.0 - width) / 2.0
	var first_button: Button = null
	for i: int in GameState.SLOT_COUNT:
		var card: Control = _make_card(i + 1, GameState.slot_summary(i + 1))
		card.position = Vector2(left + i * (CARD_SIZE.x + CARD_GAP), CARD_TOP)
		_select.add_child(card)
		_cards.append(card)
		if first_button == null:
			first_button = card.get_node("Main") as Button
	if first_button != null and _select.visible:
		first_button.grab_focus.call_deferred()


func _make_card(slot_number: int, summary: Dictionary) -> Control:
	var card := NinePatchRect.new()
	card.texture = GameWindow.FRAME
	card.patch_margin_left = 36
	card.patch_margin_top = 56
	card.patch_margin_right = 36
	card.patch_margin_bottom = 36
	card.size = CARD_SIZE
	var slot_label: Label = GameWindow.make_label("Slot %d" % slot_number, 24, GameWindow.GOLD, 6)
	slot_label.position = Vector2(24, 8)
	slot_label.size = Vector2(300, 40)
	card.add_child(slot_label)
	var main: Button
	if summary.is_empty():
		var stage := TextureRect.new()  # an empty stage, waiting for a hero
		stage.texture = STAGE
		stage.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		stage.stretch_mode = TextureRect.STRETCH_SCALE
		stage.position = Vector2(50, 66)
		stage.size = Vector2(300, 400)
		stage.modulate = Color(1, 1, 1, 0.7)
		stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.add_child(stage)
		var plus: Label = GameWindow.make_label("+", 150, Color(1.0, 0.86, 0.45, 0.7), 10)
		plus.position = Vector2(0, 150)
		plus.size = Vector2(CARD_SIZE.x, 200)
		plus.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		plus.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		card.add_child(plus)
		var empty: Label = GameWindow.make_label("New hero", 30, Color(0.78, 0.8, 0.92))
		empty.position = Vector2(0, 476)
		empty.size = Vector2(CARD_SIZE.x, 50)
		empty.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		card.add_child(empty)
		main = GameWindow.make_button("Create", 28)
		main.pressed.connect(func() -> void: open_creation(slot_number))
	else:
		var stage := TextureRect.new()
		stage.texture = STAGE
		stage.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		stage.stretch_mode = TextureRect.STRETCH_SCALE
		stage.position = Vector2(50, 60)
		stage.size = Vector2(300, 372)
		stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.add_child(stage)
		var portrait := HeroPortrait.new()
		portrait.position = Vector2(60, 66)
		portrait.size = Vector2(280, 360)
		card.add_child(portrait)
		portrait.dress(summary["job"], summary["look"], summary["equipped"])
		var name_label: Label = GameWindow.make_label(summary["name"], 32, Color.WHITE, 7)
		name_label.position = Vector2(0, 430)
		name_label.size = Vector2(CARD_SIZE.x, 46)
		name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		card.add_child(name_label)
		var info: Label = GameWindow.make_label("Level %d %s" % [summary["level"], Jobs.title_of(summary["job"], summary["path"])], 24)
		info.position = Vector2(0, 476)
		info.size = Vector2(CARD_SIZE.x, 36)
		info.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		card.add_child(info)
		main = GameWindow.make_button("Play", 28)
		main.pressed.connect(func() -> void: play(slot_number))
		var delete: Button = GameWindow.make_button("Delete", 20)
		delete.name = "Delete"
		delete.position = Vector2(CARD_SIZE.x - 150, 8)
		delete.pressed.connect(func() -> void:
			if delete.text == "Delete":
				delete.text = "Sure?"
				Audio.play_sfx(&"ui_click")
				return
			GameState.delete_save(GameState.slot_path(slot_number))
			refresh_cards())
		card.add_child(delete)
	main.name = "Main"
	main.custom_minimum_size = Vector2(220, 64)
	main.position = Vector2((CARD_SIZE.x - 220) / 2.0, CARD_SIZE.y - 104)
	card.add_child(main)
	return card


## Loads a slot's character and goes into the world.
func play(slot_number: int) -> void:
	GameState.slot = slot_number
	if not GameState.load_game():
		return
	Audio.play_sfx(&"ui_click")
	get_tree().change_scene_to_file.call_deferred(WORLD_SCENE)


## Shows the creation panel for an empty slot.
func open_creation(slot_number: int) -> void:
	_create_slot = slot_number
	_name_edit.text = ""
	_choose_class(Jobs.choosable()[_rng.randi_range(0, Jobs.choosable().size() - 1)])
	_picker.set_look(Looks.random_look(_rng))
	_select.visible = false
	_title.visible = false
	_create.visible = true
	_name_edit.grab_focus.call_deferred()


## Makes the character shown in the creation panel, saves it in its slot and starts playing.
func create_character() -> void:
	GameState.slot = _create_slot
	GameState.start_new_character(_name_edit.text, _new_job, _picker.get_look())
	GameState.save_game()
	Audio.play_sfx(&"ui_click")
	get_tree().change_scene_to_file.call_deferred(WORLD_SCENE)


func _close_creation() -> void:
	_create.visible = false
	_select.visible = true
	_title.visible = true
	refresh_cards()


func _choose_class(new_job: StringName) -> void:
	_new_job = new_job
	for job_id: StringName in _class_buttons:
		var chosen: bool = job_id == new_job
		_class_buttons[job_id].button_pressed = chosen
		_class_buttons[job_id].modulate = Color.WHITE if chosen else Color(0.62, 0.64, 0.74)
		_class_buttons[job_id].add_theme_color_override("font_color", GameWindow.GOLD if chosen else Color.WHITE)
	_blurb.text = Jobs.INFO[new_job]["blurb"]
	_picker.job = new_job


func _build_create_panel() -> void:
	_create = NinePatchRect.new()
	_create.texture = GameWindow.FRAME
	_create.patch_margin_left = 36
	_create.patch_margin_top = 56
	_create.patch_margin_right = 36
	_create.patch_margin_bottom = 36
	_create.position = CREATE_RECT.position
	_create.size = CREATE_RECT.size
	_create.visible = false
	_root.add_child(_create)
	var title: Label = GameWindow.make_label("New character", 30, GameWindow.GOLD, 8)
	title.position = Vector2(24, 6)
	title.size = Vector2(600, 44)
	_create.add_child(title)
	var name_title: Label = GameWindow.make_label("Name", 24, GameWindow.GOLD)
	name_title.position = Vector2(44, 84)
	_create.add_child(name_title)
	_name_edit = LineEdit.new()
	_name_edit.position = Vector2(160, 74)
	_name_edit.size = Vector2(420, 56)
	_name_edit.max_length = GameState.NAME_MAX_LENGTH
	_name_edit.placeholder_text = "Pell"
	_name_edit.add_theme_font_size_override("font_size", 28)
	_create.add_child(_name_edit)
	var class_title: Label = GameWindow.make_label("Class", 24, GameWindow.GOLD)
	class_title.position = Vector2(44, 164)
	_create.add_child(class_title)
	var group := ButtonGroup.new()
	var x: float = 160.0
	for job_id: StringName in Jobs.choosable():
		var button: Button = GameWindow.make_button(Jobs.name_of(job_id), 24)
		button.toggle_mode = true
		button.button_group = group
		button.position = Vector2(x, 152)
		button.custom_minimum_size = Vector2(190, 60)
		button.pressed.connect(func() -> void:
			Audio.play_sfx(&"ui_click")
			_choose_class(job_id))
		_create.add_child(button)
		_class_buttons[job_id] = button
		x += 206.0
	_blurb = GameWindow.make_label("", 20, GameWindow.SOFT, 4)
	_blurb.position = Vector2(44, 224)
	_blurb.size = Vector2(CREATE_RECT.size.x - 88, 64)
	_blurb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_create.add_child(_blurb)
	var note: Label = GameWindow.make_label("Class skills open at level %d." % Jobs.ADVANCE_LEVEL, 20,
		Color(0.7, 0.72, 0.85), 4)
	note.position = Vector2(1040, 84)
	note.size = Vector2(540, 40)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_create.add_child(note)
	_picker = LookPicker.new()
	_picker.position = Vector2(44, 300)
	_create.add_child(_picker)
	var buttons_y: float = CREATE_RECT.size.y - 96
	var random: Button = GameWindow.make_button("Random look")
	random.position = Vector2(LookPicker.COLUMN_X + 44, buttons_y)
	random.pressed.connect(func() -> void: _picker.set_look(Looks.random_look(_rng)))
	_create.add_child(random)
	var back: Button = GameWindow.make_button("Back")
	back.position = Vector2(CREATE_RECT.size.x - 400, buttons_y)
	back.pressed.connect(_close_creation)
	_create.add_child(back)
	var create: Button = GameWindow.make_button("Create")
	create.name = "Create"
	create.position = Vector2(CREATE_RECT.size.x - 220, buttons_y)
	create.pressed.connect(create_character)
	_create.add_child(create)
	_name_edit.text_submitted.connect(func(_text: String) -> void: create.grab_focus())


func _unhandled_input(event: InputEvent) -> void:
	if _create.visible and event.is_action_pressed("pause"):
		_close_creation()
		get_viewport().set_input_as_handled()
