extends Node
## Pictures of the hero's looks for docs/looks/ (run it, it quits when done):
##   DISPLAY=:99 godot --path . --rendering-driver opengl3 --resolution 1920x1080 res://tools/shots/look_shots.tscn -- <tag>
## Writes <tag>_creation.png (the character-creation screen; with the Details tab also <tag>_creation_details.png),
## <tag>_examples.png (a lineup of example looks, two per class) and <tag>_maskwright.png (a hero at the
## Maskwright in Windlight). It changes no save files.

const OUT: String = "res://docs/looks/"
const TOWN: String = "res://scenes/levels/windward_isles/windlight.tscn"
## Example looks: class, look. Keys an older game doesn't know are ignored by its Looks.sanitize.
const EXAMPLES: Array[Array] = [
	[&"blade", {"head": "horned", "style": "spiky", "cloth": 0, "hair": 5, "skin": 2, "eyes": 5,
		"marks": "fangs", "mark_color": 2, "accessory": "horns", "pattern": "diamonds", "glow": 3}],
	[&"blade", {"head": "round", "style": "long", "cloth": 6, "hair": 2, "skin": 0, "eyes": 3,
		"marks": "stripe", "mark_color": 1, "accessory": "scarf", "pattern": "stripes", "glow": 0}],
	[&"wind", {"head": "oval", "style": "ponytail", "cloth": 3, "hair": 4, "skin": 4, "eyes": 2,
		"marks": "crescent", "mark_color": 4, "accessory": "feather", "pattern": "sparks", "glow": 1}],
	[&"wind", {"head": "cowl", "style": "spiky", "cloth": 0, "hair": 1, "skin": 1, "eyes": 0,
		"marks": "tears", "mark_color": 4, "accessory": "talisman", "pattern": "plain", "glow": 2}],
	[&"thief", {"head": "cowl", "style": "long", "cloth": 5, "hair": 0, "skin": 2, "eyes": 5,
		"marks": "slashes", "mark_color": 2, "accessory": "scarf", "pattern": "plain", "glow": 3}],
	[&"thief", {"head": "oval", "style": "spiky", "cloth": 0, "hair": 3, "skin": 5, "eyes": 1,
		"marks": "none", "mark_color": 0, "accessory": "none", "pattern": "diamonds", "glow": 0}],
	[&"ink", {"head": "round", "style": "ponytail", "cloth": 4, "hair": 6, "skin": 0, "eyes": 4,
		"marks": "rune", "mark_color": 6, "accessory": "talisman", "pattern": "sparks", "glow": 2}],
	[&"ink", {"head": "horned", "style": "long", "cloth": 0, "hair": 0, "skin": 3, "eyes": 6,
		"marks": "kite", "mark_color": 0, "accessory": "feather", "pattern": "stripes", "glow": 1}],
]
const CELL: Vector2 = Vector2(230, 400)

var tag: String = "after"


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if args.size() > 0:
		tag = args[0]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	GameState.autosave_enabled = false
	_run.call_deferred()


func _f(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame


func _save(file: String, crop: Rect2i = Rect2i()) -> void:
	await RenderingServer.frame_post_draw
	var image: Image = get_tree().root.get_texture().get_image()
	if crop.size != Vector2i.ZERO:
		image = image.get_region(crop)
	image.save_png(OUT + "%s_%s.png" % [tag, file])
	print("saved ", file)


func _run() -> void:
	await _creation()
	await _examples()
	await _maskwright()
	get_tree().quit()


func _creation() -> void:
	var start: Node = (load("res://scenes/ui/start_screen.tscn") as PackedScene).instantiate()
	add_child(start)
	await _f(20)
	start.open_creation(4)
	start._choose_class(&"thief")
	start._name_edit.text = "Nightjar"
	start._picker.set_look(EXAMPLES[4][1])
	await _f(30)
	await _save("creation")
	if start._picker.has_method("show_tab"):
		start._picker.show_tab(1)
		await _f(10)
		await _save("creation_details")
	start.queue_free()
	await _f(5)


func _examples() -> void:
	var back := ColorRect.new()
	back.color = Color(0.09, 0.08, 0.14)
	back.size = Vector2(CELL.x * EXAMPLES.size(), CELL.y + 40)
	back.scale = Vector2.ONE * 0.25  # the view is 480 units wide on a 1920-pixel screen
	add_child(back)
	for i: int in EXAMPLES.size():
		var portrait := HeroPortrait.new()
		portrait.position = Vector2(CELL.x * i, 10)
		portrait.size = CELL
		back.add_child(portrait)
		portrait.dress(EXAMPLES[i][0], EXAMPLES[i][1], {}, &"idle", 0)
		var label: Label = GameWindow.make_label(Jobs.name_of(EXAMPLES[i][0]), 22, GameWindow.GOLD)
		label.position = Vector2(CELL.x * i, CELL.y)
		label.size = Vector2(CELL.x, 30)
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		back.add_child(label)
	await _f(20)
	await _save("examples", Rect2i(Vector2i.ZERO, Vector2i(back.size)))
	back.queue_free()
	await _f(5)


func _maskwright() -> void:
	GameState.job = &"thief"
	GameState.look = Looks.sanitize(EXAMPLES[4][1])
	var world: World = (load("res://scenes/levels/world.tscn") as PackedScene).instantiate()
	world.load_save_on_start = false
	add_child(world)
	await _f(5)
	world._hud.visible = false
	world._load_room(TOWN)
	await _f(5)
	var ilse: Node2D = world.current_room.find_child("Ilse", true, false)
	var spot: Vector2 = (ilse.global_position if ilse != null else world.current_room.get_player_start()) + Vector2(-60, -12)
	world._place_player(spot)
	world.player.snap_camera()
	world.player.find_child("NameTag", true, false).visible = false
	await _f(60)
	await _save("maskwright", Rect2i(560, 240, 800, 600))
	world.queue_free()
	await _f(5)
