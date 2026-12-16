class_name PellLook
extends Node
## Dresses an AnimatedSprite2D as the hero: the sprite shows the body layer for the class, and this adds
## the other layers that follow its animation and frame, with the equipped gear in between (WornGear):
##   tail (behind) | body | shoes, coat, back weapon | back hand, back glove | head | helm or hat |
##   front arm (eyes too) | weapon | front hand, front glove
## The class's own helm and weapon show only while no hat or weapon is worn. Colours come from
## GameState.look through the pell_tint shader; gear keeps its own colours. Add as a child of the sprite.

## Follow GameState (class, look and equipment) and update when they change. Off for previews.
@export var follow_game_state: bool = true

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
			"@head", "@helm", "hat", "@arm", "weapon", "@weapon", "@hand", "glove_front"]:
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
	_sync()


## The item worn in a slot, or &"" (only gear that has a worn drawing counts).
func worn(slot: int) -> StringName:
	var item_id: StringName = StringName(equipped.get(slot, &""))
	return item_id if item_id != &"" and WornGear.has_piece(item_id) else &""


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
		sprite.visible = not ((layer == "weapon" or layer == "weaponb") and has_weapon) and not (layer == "helm" and has_hat)
		if sprite.sprite_frames == null or not sprite.sprite_frames.has_animation(_body.animation):
			continue
		if sprite.animation != _body.animation:
			sprite.animation = _body.animation
		sprite.frame = _body.frame
		sprite.pause()
	var index: int = WornGear.sheet_frame(_body.animation, _body.frame)
	var weapon_out: bool = WornGear.weapon_shown(job, index)
	for slot: int in WornGear.SLOT_MOUNTS:
		var item_id: StringName = worn(slot)
		for mount: StringName in WornGear.SLOT_MOUNTS[slot]:
			var piece: Sprite2D = _pieces[mount]
			piece.visible = piece.texture != null and (slot != ItemData.Slot.WEAPON or weapon_out)
			if piece.visible:
				piece.transform = WornGear.piece_transform(job, mount, index, item_id)
