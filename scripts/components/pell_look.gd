class_name PellLook
extends Node
## Dresses an AnimatedSprite2D as the hero: the sprite shows the body layer for the class, and this adds
## the other layers that follow its animation and frame, with the equipped gear in between (WornGear):
##   tail (behind) | body | shoes, coat, back weapon | back hand, back glove | head | marks | accessory |
##   helm or hat |
##   front arm (eyes too) | weapon | front hand, front glove
## The class's own helm and weapon show only while no hat or weapon is worn. Colours come from
## GameState.look through the pell_tint shader; gear keeps its own colours. Add as a child of the sprite.

## Follow GameState (class, look and equipment) and update when they change. Off for previews.
@export var follow_game_state: bool = true

@export_group("Sparkles")
## Seconds a twinkle from a grand piece lasts.
@export var sparkle_lifetime: float = 0.9
## Size of a twinkle, as a share of its 32 px picture (in the piece's own pixels).
@export var sparkle_scale: float = 0.32
## How far a twinkle drifts up, in the piece's own pixels per second.
@export var sparkle_rise: float = 10.0

var job: StringName = Jobs.WANDERER
var look: Dictionary = Looks.default_look()
## Slot (ItemData.Slot) -> item id of the gear shown.
var equipped: Dictionary = {}

var _tail := AnimatedSprite2D.new()
var _sheets: Dictionary[String, AnimatedSprite2D] = {}
var _pieces: Dictionary[StringName, Sprite2D] = {}
var _paths: Dictionary[String, String] = {}
var _made: Array[Node2D] = []

@onready var _body: AnimatedSprite2D = get_parent() as AnimatedSprite2D


func _ready() -> void:
	_tail.name = "Tail"
	_tail.show_behind_parent = true
	var order: Array[Node2D] = [_tail]
	for entry: String in ["shoe_back", "shoe_front", "coat", "weapon_back", "@weaponb", "@handb", "glove_back",
			"@head", "@marks", "@accessory", "@helm", "hat", "@arm", "weapon", "@weapon", "@hand", "glove_front"]:
		if entry.begins_with("@"):
			var sheet := AnimatedSprite2D.new()
			sheet.name = entry.substr(1).capitalize()
			sheet.centered = _body.centered
			sheet.offset = _body.offset
			_sheets[entry.substr(1)] = sheet
			order.append(sheet)
		else:
			var piece := Sprite2D.new()
			piece.name = "Worn" + entry.to_pascal_case()
			piece.centered = false
			piece.visible = false
			_pieces[StringName(entry)] = piece
			order.append(piece)
	_made = order
	for node: Node2D in order:
		_body.add_child.call_deferred(node)
	_body.animation_changed.connect(_sync)
	_body.frame_changed.connect(_sync)
	if follow_game_state:
		GameState.job_changed.connect(func(_job: StringName) -> void: _from_game_state())
		GameState.look_changed.connect(_from_game_state)
		GameState.equipment_changed.connect(_from_game_state)
		_from_game_state()
	else:
		dress(job, look, equipped)


## Puts on a class's outfit, a look and gear (slot -> item id; ids without a worn drawing are skipped).
func dress(new_job: StringName, new_look: Dictionary, new_equipped: Dictionary = {}) -> void:
	job = new_job
	look = Looks.sanitize(new_look)
	equipped = new_equipped.duplicate()
	if _body == null:
		return
	var wanted: Dictionary[String, String] = {
		"tail": Looks.tail_path(StringName(look["style"])), "body": Looks.body_path(job),
		"head": Looks.head_path(StringName(look["head"])), "arm": Looks.arm_path(job),
		"marks": Looks.marks_path(StringName(look["marks"])),
		"accessory": Looks.accessory_path(StringName(look["accessory"])),
	}
	for layer: String in ["weaponb", "handb", "helm", "weapon", "hand"]:
		wanted[layer] = Looks.class_layer_path(layer, job)
	for layer: String in wanted:
		var sprite: AnimatedSprite2D = _layer(layer)
		var path: String = wanted[layer]
		if path == "" or not ResourceLoader.exists(path):
			if sprite != _body:
				sprite.sprite_frames = null
			continue
		if _paths.get(layer, "") != path:
			var animation: StringName = _body.animation
			sprite.sprite_frames = load(path)
			sprite.material = Looks.make_material(path, look, job)
			if sprite == _body:
				_body.play(animation)
		else:
			Looks.apply_colors(sprite.material as ShaderMaterial, look, job)
	_paths = wanted
	for slot: int in WornGear.SLOT_MOUNTS:
		var item_id: StringName = StringName(equipped.get(slot, &""))
		var shown: bool = item_id != &"" and WornGear.has_piece(item_id)
		for mount: StringName in WornGear.SLOT_MOUNTS[slot]:
			var piece: Sprite2D = _pieces[mount]
			piece.texture = WornGear.texture(item_id) if shown and WornGear.has_mount(job, mount) else null
			_set_sparkles(piece, item_id if piece.texture != null else &"")
	_sync()


## The item worn in a slot, or &"" (only gear that has a worn drawing counts).
func worn(slot: int) -> StringName:
	var item_id: StringName = StringName(equipped.get(slot, &""))
	return item_id if item_id != &"" and WornGear.has_piece(item_id) else &""


## Grand, epic and legendary pieces shed twinkles in their rarity colour (WornGear.sparkle_amount).
func _set_sparkles(piece: Sprite2D, item_id: StringName) -> void:
	var sparkles: CPUParticles2D = piece.get_node_or_null(^"Sparkles") as CPUParticles2D
	var amount: int = WornGear.sparkle_amount(item_id) if item_id != &"" else 0
	if amount == 0:
		if sparkles != null:
			sparkles.emitting = false
			sparkles.visible = false
		return
	if sparkles == null:
		sparkles = CPUParticles2D.new()
		sparkles.name = "Sparkles"
		sparkles.texture = load(WornGear.SPARK_PATH)
		sparkles.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		sparkles.gravity = Vector2.ZERO
		sparkles.direction = Vector2.UP
		sparkles.spread = 30.0
		var fade := Gradient.new()
		fade.set_color(0, Color(1, 1, 1, 0))
		fade.add_point(0.3, Color(1, 1, 1, 1))
		fade.set_color(fade.get_point_count() - 1, Color(1, 1, 1, 0))
		sparkles.color_ramp = fade
		piece.add_child(sparkles)
	var size: Vector2 = piece.texture.get_size()
	sparkles.position = size / 2.0
	sparkles.emission_rect_extents = size / 2.0
	sparkles.amount = amount
	sparkles.lifetime = sparkle_lifetime
	sparkles.scale_amount_min = sparkle_scale * 0.6
	sparkles.scale_amount_max = sparkle_scale * 1.3
	sparkles.initial_velocity_min = sparkle_rise * 0.5
	sparkles.initial_velocity_max = sparkle_rise
	sparkles.color = WornGear.SPARK_COLORS[clampi(WornGear.rarity(item_id), 0, 4)]
	sparkles.visible = true
	sparkles.emitting = true


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		if _made.is_empty():
			_made.append(_tail)
		for node: Node2D in _made:
			if is_instance_valid(node) and node.get_parent() == null:
				node.free()


func _layer(layer: String) -> AnimatedSprite2D:
	if layer == "body":
		return _body
	if layer == "tail":
		return _tail
	return _sheets[layer]


func _from_game_state() -> void:
	dress(GameState.job, GameState.look, GameState.equipped)


## The layers and pieces copy the body's animation and frame (they never play on their own).
func _sync() -> void:
	var has_weapon: bool = worn(ItemData.Slot.WEAPON) != &""
	var has_hat: bool = worn(ItemData.Slot.HAT) != &""
	for layer: String in ["tail"] + _sheets.keys():
		var sprite: AnimatedSprite2D = _layer(layer)
		sprite.visible = not ((layer == "weapon" or layer == "weaponb") and has_weapon) and not (layer == "helm" and has_hat) \
			and not (layer == "accessory" and has_hat and Looks.hidden_by_hat(StringName(look["accessory"])))
		if sprite.sprite_frames == null or not sprite.sprite_frames.has_animation(_body.animation):
			continue
		if sprite.animation != _body.animation:
			sprite.animation = _body.animation
		sprite.frame = _body.frame
		sprite.pause()
	var index: int = WornGear.sheet_frame(_body.animation, _body.frame)
	var behind: bool = WornGear.from_behind(job, index)
	# Seen from behind both arms reach up over the hood, so the back glove goes on top with them.
	_pieces[&"glove_back"].z_index = 1 if behind else 0
	for slot: int in WornGear.SLOT_MOUNTS:
		var item_id: StringName = worn(slot)
		for mount: StringName in WornGear.SLOT_MOUNTS[slot]:
			var piece: Sprite2D = _pieces[mount]
			piece.visible = piece.texture != null and (slot != ItemData.Slot.WEAPON or WornGear.shows_mount(job, mount, index))
			if piece.visible:
				piece.transform = WornGear.piece_transform(job, mount, index, item_id)
