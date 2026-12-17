class_name ShopWindow
extends GameWindow
## A shop: the shopkeeper's goods on the left (Buy 1 / Buy 10), your sellable items on the right
## (Sell 1 / Sell all), and your embers at the bottom.

const PANEL: Texture2D = preload("res://assets/ui/panel.png")
const ROW_HEIGHT: float = 92.0

var _goods: Array[StringName] = []
var _buy_list := VBoxContainer.new()
var _sell_list := VBoxContainer.new()
var _embers: Label


func _ready() -> void:
	window_title = "Shop"
	super._ready()
	for column: int in 2:
		var header: Label = make_label("For sale" if column == 0 else "Your items", 26, GOLD, 6)
		header.position = Vector2(30 + column * 520, 64)
		add_child(header)
		var scroll := ScrollContainer.new()
		scroll.position = Vector2(24 + column * 520, 104)
		scroll.size = Vector2(500, size.y - 196)
		scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		add_child(scroll)
		var list: VBoxContainer = _buy_list if column == 0 else _sell_list
		list.custom_minimum_size = Vector2(486, 0)
		list.add_theme_constant_override("separation", 8)
		scroll.add_child(list)
	_embers = make_label("", 28, Color(1.0, 0.72, 0.35), 6)
	_embers.position = Vector2(30, size.y - 76)
	add_child(_embers)
	GameState.embers_changed.connect(func(_amount: int) -> void: _refresh())
	GameState.inventory.changed.connect(_refresh)


## Opens the shop with these goods; the title becomes the shopkeeper's name.
func open_shop(keeper: String, goods: Array[StringName]) -> void:
	_goods = goods.duplicate()
	for service: StringName in GameState.SERVICE_ITEMS:  # every shop also sells the services
		if not _goods.has(service):
			_goods.append(service)
	title_label().text = "%s's shop" % keeper
	_refresh()
	open()


func _refresh() -> void:
	if not is_node_ready():
		return
	_embers.text = "Embers: %s" % Fmt.num(GameState.embers)
	for child: Node in _buy_list.get_children() + _sell_list.get_children():
		child.queue_free()
	for item_id: StringName in _goods:
		var item: ItemData = ItemData.find(item_id)
		if item != null:
			var actions: Array = [["Buy 1", func() -> void: _buy(item, 1)]]
			if not item.is_gear():  # each piece of gear is rolled on its own: one at a time
				actions.append(["Buy 10", func() -> void: _buy(item, 10)])
			if item.is_star():  # stars go fast: sold by the ten and the hundred
				actions = [["Buy 10", func() -> void: _buy(item, 10)], ["Buy 100", func() -> void: _buy(item, 100)]]
			_buy_list.add_child(_row(item, "%s embers" % Fmt.num(item.buy_price), actions))
	# Gear is listed piece by piece (each has its own roll), everything else by kind.
	for index: int in GameState.inventory.size_of(ItemData.Kind.EQUIP):
		var content: Dictionary = GameState.inventory.slot(ItemData.Kind.EQUIP, index)
		var gear: ItemData = ItemData.find(content.get("id", &""))
		if gear == null or gear.price <= 0:
			continue
		var at: int = index
		_sell_list.add_child(_row(gear, "%s embers" % Fmt.num(gear.price), [
			["Sell", func() -> void: _sell_piece(at)]], content.get("bonus", {}), content.get("extra", {})))
	for item_id: StringName in GameState.inventory.item_ids():
		var item: ItemData = ItemData.find(item_id)
		if item == null or item.price <= 0 or item.kind == ItemData.Kind.EQUIP:
			continue
		var have: int = GameState.inventory.count_of(item_id)
		_sell_list.add_child(_row(item, "x%s   %s each" % [Fmt.num(have), Fmt.num(item.price)], [
			["Sell 1", func() -> void: _sell(item, 1)], ["Sell all", func() -> void: _sell(item, have)]]))


func _row(item: ItemData, detail: String, actions: Array, bonus: Dictionary = {}, extra: Dictionary = {}) -> Control:
	var row := NinePatchRect.new()
	row.texture = PANEL
	row.patch_margin_left = 20
	row.patch_margin_top = 20
	row.patch_margin_right = 20
	row.patch_margin_bottom = 20
	row.custom_minimum_size = Vector2(486, ROW_HEIGHT - 8)
	var icon := TextureRect.new()
	icon.texture = item.icon
	icon.position = Vector2(12, 10)
	icon.size = Vector2(64, 64)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	row.mouse_filter = Control.MOUSE_FILTER_PASS  # so the hover card can find the row
	row.set_meta(ItemHover.META, func() -> Dictionary: return {"item": item, "bonus": bonus, "extra": extra})
	row.add_child(icon)
	var x: float = 486.0 - 12.0
	for k: int in range(actions.size() - 1, -1, -1):
		var button: Button = make_button(actions[k][0], 18)
		button.size = Vector2(96, 52)
		x -= 100.0
		button.position = Vector2(x, 16)
		button.pressed.connect(actions[k][1])
		row.add_child(button)
	# The name gets the room left of the buttons: a smaller font for long names, then "..." if needed.
	var name_width: float = x - 88.0 - 6.0
	var shown: String = item.shown_name(bonus, extra)
	var name_label: Label = make_label(shown, 22, item.rarity_color() if item.is_gear() else Color.WHITE, 5)
	var font: Font = name_label.get_theme_font(&"font")
	for font_size: int in [22, 20, 18]:
		name_label.add_theme_font_size_override("font_size", font_size)
		if font.get_string_size(shown, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x <= name_width:
			break
	name_label.position = Vector2(88, 10)
	name_label.size = Vector2(name_width, 34)
	name_label.clip_text = true
	name_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	row.add_child(name_label)
	var detail_label: Label = make_label(detail, 19, Color(1.0, 0.8, 0.5), 0)
	detail_label.position = Vector2(88, 44)
	row.add_child(detail_label)
	return row


func _buy(item: ItemData, count: int) -> void:
	if Shop.buy(GameState, item, count):
		Audio.play_sfx(&"pickup", -4.0)
	else:
		get_tree().call_group("hud", "show_message",
			"Not enough embers." if GameState.embers < item.buy_price * count else "Your bag is full.", 1.5)


func _sell_piece(index: int) -> void:
	if Shop.sell_at(GameState, ItemData.Kind.EQUIP, index):
		Audio.play_sfx(&"ember", -6.0)


func _sell(item: ItemData, count: int) -> void:
	if Shop.sell(GameState, item.id, count) > 0:
		Audio.play_sfx(&"ember", -6.0)
