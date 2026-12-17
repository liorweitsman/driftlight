class_name EquipmentWindow
extends GameWindow
## Equipment (G): what Pell is wearing, laid out around his portrait: hat on top, weapon and
## gloves at the sides, coat in the middle, shoes below. Double-click a slot to take that piece
## off; drag gear here from the inventory (or double-click it there) to put it on.

const SLOT_FRAME: Texture2D = preload("res://assets/ui/slot.png")
const RING: Texture2D = preload("res://assets/ui/slot_highlight.png")
const PANEL: Texture2D = preload("res://assets/ui/panel.png")
## Where each slot sits in the window (window pixels).
const SLOT_POSITIONS: Dictionary[int, Vector2] = {
	ItemData.Slot.HAT: Vector2(218, 76), ItemData.Slot.WEAPON: Vector2(60, 220),
	ItemData.Slot.COAT: Vector2(218, 250), ItemData.Slot.GLOVES: Vector2(376, 220),
	ItemData.Slot.SHOES: Vector2(218, 420),
}

var _slots: Dictionary[int, TextureRect] = {}
var _glows: Dictionary[int, TierGlow] = {}
var _icons: Dictionary[int, TextureRect] = {}
var _rings: Dictionary[int, TextureRect] = {}
var _selected: int = ItemData.Slot.NONE
## Pell's portrait: body, head and arm layers.
var _portrait := HeroPortrait.new()
var _info_name: Label
var _info_text: Label
var _totals: Label


func _ready() -> void:
	window_title = "Equipment"
	super._ready()
	_portrait.position = Vector2(150, 90)
	_portrait.size = Vector2(240, 420)
	_portrait.modulate = Color(1, 1, 1, 0.45)
	add_child(_portrait)
	GameState.look_changed.connect(_refresh)
	for slot: int in SLOT_POSITIONS:
		_add_slot(slot)
	_build_info()
	GameState.equipment_changed.connect(_refresh)
	GameState.stats_changed.connect(_refresh)
	GameState.job_changed.connect(func(_job: StringName) -> void: _refresh())
	_refresh()


func _add_slot(slot: int) -> void:
	var frame := TextureRect.new()
	frame.texture = SLOT_FRAME
	frame.position = SLOT_POSITIONS[slot]
	frame.size = Vector2(104, 104)
	frame.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	frame.mouse_filter = Control.MOUSE_FILTER_STOP
	var empty: Label = make_label(ItemData.SLOT_NAMES[slot], 19, Color(0.62, 0.65, 0.82), 0)
	empty.size = frame.size
	empty.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	empty.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	empty.name = "Empty"
	frame.add_child(empty)
	var glow := TierGlow.new()
	glow.visible = false
	frame.add_child(glow)
	_glows[slot] = glow
	var icon := TextureRect.new()
	icon.position = Vector2(10, 10)
	icon.size = Vector2(84, 84)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(icon)
	var ring := TextureRect.new()
	ring.texture = RING
	ring.size = frame.size
	ring.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ring.visible = false
	frame.add_child(ring)
	frame.gui_input.connect(func(event: InputEvent) -> void: _on_slot_input(slot, event))
	frame.set_drag_forwarding(Callable(), _can_drop_on_slot.bind(slot), _drop_on_slot.bind(slot))
	frame.set_meta(ItemHover.META, func() -> Dictionary:
		var worn: ItemData = ItemData.find(GameState.equipped.get(slot, &""))
		return {} if worn == null else {"item": worn, "bonus": GameState.worn_bonus(slot), "extra": GameState.worn_extra(slot), "worn": true})
	add_child(frame)
	_slots[slot] = frame
	_icons[slot] = icon
	_rings[slot] = ring


func _build_info() -> void:
	var box := NinePatchRect.new()
	box.texture = PANEL
	box.patch_margin_left = 20
	box.patch_margin_top = 20
	box.patch_margin_right = 20
	box.patch_margin_bottom = 20
	box.position = Vector2(28, 540)
	box.size = Vector2(504, 186)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)
	_info_name = make_label("", 25, GOLD, 6)
	_info_name.position = Vector2(18, 10)
	box.add_child(_info_name)
	_info_text = make_label("", 20, SOFT, 0)
	_info_text.position = Vector2(18, 46)
	_info_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_info_text.size = Vector2(468, 134)
	box.add_child(_info_text)
	_totals = make_label("", 22, GOLD, 6)
	_totals.position = Vector2(28, 736)
	_totals.size = Vector2(504, 32)
	add_child(_totals)


func _refresh() -> void:
	_portrait.dress(GameState.job, GameState.look, GameState.equipped)
	for slot: int in _slots:
		var item: ItemData = ItemData.find(GameState.equipped.get(slot, &""))
		_icons[slot].texture = item.icon if item != null else null
		var shown: int = item.tier(GameState.worn_bonus(slot)) if item != null else 0
		_slots[slot].self_modulate = ItemData.RARITY_COLORS[shown].lerp(Color.WHITE, 0.25) if shown >= ItemData.Rarity.UNCOMMON else Color.WHITE
		_glows[slot].show_tier(shown)
		(_slots[slot].get_node("Empty") as Label).visible = item == null
		_rings[slot].visible = slot == _selected
	var chosen: ItemData = ItemData.find(GameState.equipped.get(_selected, &""))
	if chosen != null:
		_info_name.text = chosen.shown_name(GameState.worn_bonus(_selected), GameState.worn_extra(_selected))
		_info_name.add_theme_color_override("font_color", chosen.tier_color(GameState.worn_bonus(_selected)))
		set_fitted_text(_info_text, chosen.details_text(GameState.worn_bonus(_selected), GameState.worn_extra(_selected)), [20, 18, 16, 15], 134.0)
	else:
		_info_name.text = ""
		set_fitted_text(_info_text, "Double-click gear in your inventory (or drag it here) to wear it. Double-click a slot here to take it off.", [20, 18, 16, 15], 134.0)
	var damage: Vector2i = GameState.damage_range()
	_totals.text = "Attack %s    Damage %s-%s    Defense %d%%" % [
		Fmt.num(GameState.attack_power()), Fmt.num(damage.x), Fmt.num(damage.y), int(round(GameState.defense() * 100.0))]


func _on_slot_input(slot: int, event: InputEvent) -> void:
	var click: InputEventMouseButton = event as InputEventMouseButton
	if click == null or not click.pressed or click.button_index != MOUSE_BUTTON_LEFT:
		return
	_selected = slot
	if click.double_click and GameState.equipped.has(slot):
		if GameState.unequip(slot):
			Audio.play_sfx(&"ui_click")
		else:
			get_tree().call_group("hud", "show_message", "Your Equip tab is full.", 1.5)
	_refresh()


func _can_drop_on_slot(_at: Vector2, data: Variant, slot: int) -> bool:
	if not data is Dictionary or not data.has("item_id"):
		return false
	var item: ItemData = ItemData.find(data["item_id"])
	return item != null and (item.slot == slot or item.scroll_for == slot)


func _drop_on_slot(_at: Vector2, data: Variant, slot: int) -> void:
	var dropped: ItemData = ItemData.find(data["item_id"])
	if dropped != null and dropped.is_scroll():
		var result: Dictionary = GameState.use_scroll(dropped.id)
		get_tree().call_group("hud", "show_message", result["message"], 2.5)
		if result["ok"]:
			ScrollBurst.play(_slots[slot], result["worked"])
		_selected = slot
		_refresh()
		return
	var problem: String = GameState.equip(data["item_id"], int(data.get("index", -1)))
	if problem != "":
		get_tree().call_group("hud", "show_message", problem, 1.5)
	else:
		Audio.play_sfx(&"ui_click")
		_selected = slot
		_refresh()
