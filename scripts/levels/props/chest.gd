class_name Chest
extends Area2D
## A treasure chest hidden somewhere in a field map: stand by it and press Up or Interact to open it,
## once per character. It gives embers and items, and stays open for good (the save remembers it as
## the counter "chest:<room file>:<chest id>"; GameState.record also counts &"chests").

## Unique within its room: names this chest in the save.
@export var chest_id: StringName = &"a"
## Embers inside.
@export var embers: int = 100
## Items inside (ids), each with the count at the same place in `counts` (default 1).
@export var items: Array[StringName] = []
@export var counts: Array[int] = []
## Seconds the "found" message stays on screen.
@export var message_time: float = 3.0

var _player_inside: Player = null

@onready var _sprite: AnimatedSprite2D = $Sprite
@onready var _glow: Sprite2D = $Glow
@onready var _prompt: Label = $Prompt


func _ready() -> void:
	_prompt.visible = false
	body_entered.connect(func(body: Node2D) -> void:
		if body is Player and not is_open():
			_player_inside = body
			_prompt.visible = true)
	body_exited.connect(func(body: Node2D) -> void:
		if body == _player_inside:
			_player_inside = null
			_prompt.visible = false)
	_show(is_open())


func _physics_process(_delta: float) -> void:
	if _player_inside == null or _player_inside.is_dead() or is_open():
		return
	if Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("move_up"):
		open()


## The save's name for this chest.
static func counter_name(room_path: String, id: StringName) -> StringName:
	return StringName("chest:%s:%s" % [room_path.get_file().get_basename(), id])


func is_open() -> bool:
	return GameState.progress.count(counter_name(_room_path(), chest_id)) > 0


## Opens the chest: gives what's inside (gear gets its random roll) and remembers it.
func open() -> void:
	if is_open():
		return
	GameState.record(counter_name(_room_path(), chest_id))
	GameState.record(&"chests")
	var found: PackedStringArray = []
	if embers > 0:
		GameState.add_embers(embers)
		found.append("%s embers" % Fmt.num(embers))
	for i: int in items.size():
		var item: ItemData = ItemData.find(items[i])
		if item == null:
			continue
		var amount: int = counts[i] if i < counts.size() else 1
		GameState.give_item(item, amount)
		GameState.progress.note_item(item.id, amount)
		found.append(item.display_name if amount == 1 else "%d x %s" % [amount, item.display_name])
	Audio.play_sfx(&"rare_find", -3.0)
	get_tree().call_group("hud", "show_message", "Treasure!  " + ", ".join(found), message_time)
	_prompt.visible = false
	_show(true)
	GameState.request_save()


func _show(opened: bool) -> void:
	_sprite.play(&"open" if opened else &"closed")
	_glow.visible = not opened


func _room_path() -> String:
	return owner.scene_file_path if owner != null else ""
