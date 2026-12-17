class_name QuickSlot
extends TextureRect
## A hotkey slot on the HUD (keys 1-6 by default). Drag a potion here from the inventory or a skill
## from the skills window; press its key or click it to use it; right-click to clear it.
## A skill shows a dark shade that shrinks while it cools down.

const FRAME: Texture2D = preload("res://assets/ui/slot.png")
## Shade over a skill that is cooling down.
const COOLDOWN_SHADE: Color = Color(0.02, 0.02, 0.08, 0.7)

var index: int = 0

var _icon := TextureRect.new()
var _shade := ColorRect.new()
var _count: Label
var _key: Label
var _player: Player = null


func _init() -> void:
	texture = FRAME
	size = Vector2(84, 84)
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mouse_filter = Control.MOUSE_FILTER_STOP
	_icon.position = Vector2(10, 10)
	_icon.size = Vector2(64, 64)
	_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_icon)
	_shade.color = COOLDOWN_SHADE
	_shade.position = Vector2(10, 10)
	_shade.size = Vector2(64, 0)
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_shade)
	_key = GameWindow.make_label("", 20, Color(1, 0.9, 0.6), 6)
	_key.position = Vector2(10, 4)
	add_child(_key)
	_count = GameWindow.make_label("", 22, Color.WHITE, 6)
	_count.position = Vector2(6, 50)
	_count.size = Vector2(72, 30)
	_count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(_count)
	set_meta(ItemHover.META, func() -> Dictionary:
		var item: ItemData = ItemData.find(GameState.quick_slots[index])
		return {} if item == null else {"item": item, "count": GameState.inventory.count_of(item.id)})


func refresh() -> void:
	_key.text = Hud.key_name(StringName("quick_%d" % (index + 1)))
	remove_meta(ItemHover.TEXT_META)  # drop a skill's text the hover layer took over earlier
	var id: StringName = GameState.quick_slots[index]
	var skill: SkillData = SkillData.find(id)
	if skill != null:
		_icon.texture = skill.icon
		_count.text = ""
		tooltip_text = "%s\n%s" % [skill.display_name, skill.describe(GameState.skill_rank(id))]
		return
	var item: ItemData = ItemData.find(id)
	_icon.texture = item.icon if item != null else null
	var have: int = GameState.inventory.count_of(item.id) if item != null else 0
	_count.text = Fmt.num(have) if item != null else ""
	_icon.modulate = Color.WHITE if have > 0 or item == null else Color(0.35, 0.35, 0.35)
	tooltip_text = ""  # items get the full hover card (ItemHover)


func _process(_delta: float) -> void:
	var id: StringName = GameState.quick_slots[index]
	var skill: SkillData = SkillData.find(id)
	if skill == null:
		_shade.size.y = 0.0
		return
	if _player == null or not is_instance_valid(_player):
		_player = get_tree().get_first_node_in_group("player") as Player
	var fraction: float = _player.skills.cooldown_fraction(id) if _player != null else 0.0
	_shade.size.y = 64.0 * fraction
	_shade.position.y = 10.0 + 64.0 * (1.0 - fraction)
	var usable: bool = GameState.mana >= skill.mp_at(GameState.skill_rank(id))
	_icon.modulate = Color.WHITE if usable else Color(0.45, 0.45, 0.6)


func _gui_input(event: InputEvent) -> void:
	var click: InputEventMouseButton = event as InputEventMouseButton
	if click == null or not click.pressed:
		return
	if click.button_index == MOUSE_BUTTON_RIGHT:
		GameState.set_quick_slot(index, &"")
	elif click.button_index == MOUSE_BUTTON_LEFT:
		get_tree().call_group("player", "use_quick_slot", index)
	accept_event()


func _can_drop_data(_at_position: Vector2, data: Variant) -> bool:
	if not data is Dictionary:
		return false
	if data.has("skill_id"):
		var skill: SkillData = SkillData.find(data["skill_id"])
		return skill != null and skill.is_active() and GameState.skill_rank(skill.id) > 0
	if not data.has("item_id"):
		return false
	var item: ItemData = ItemData.find(data["item_id"])
	return item != null and item.is_usable()


func _drop_data(_at_position: Vector2, data: Variant) -> void:
	GameState.set_quick_slot(index, data["skill_id"] if data.has("skill_id") else data["item_id"])
	Audio.play_sfx(&"ui_click")
