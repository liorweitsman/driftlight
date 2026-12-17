class_name InventoryWindow
extends GameWindow
## The inventory (I): Equip / Use / Etc tabs, a 6-wide grid of slots (4 rows show; it scrolls when a
## Bag Expansion has made the tab bigger), details of the selected item
## and your embers. Double-click a potion to drink it or gear to wear it; drag a potion onto a quick
## slot for a hotkey, or gear onto the Equipment window.

const TAB_ON: Texture2D = preload("res://assets/ui/tab_on.png")
const TAB_OFF: Texture2D = preload("res://assets/ui/tab_off.png")
const PANEL: Texture2D = preload("res://assets/ui/panel.png")
const EMBER: Texture2D = preload("res://assets/ui/icon_ember.png")
const COLUMNS: int = 6

var current_kind: int = ItemData.Kind.USE

var _tabs: Array[NinePatchRect] = []
var _slots: Array[ItemSlot] = []
var _scroll := ScrollContainer.new()
var _grid := GridContainer.new()
var _selected: int = -1
var _info_icon := TextureRect.new()
var _info_name: Label
var _info_text: Label
var _embers: Label


func _ready() -> void:
	window_title = "Inventory"
	super._ready()
	for kind: int in ItemData.Kind.values():
		_add_tab(kind)
	_scroll.position = Vector2(24, 120)
	_scroll.size = Vector2(574, 374)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_scroll)
	_grid.columns = COLUMNS
	_grid.add_theme_constant_override("h_separation", 8)
	_grid.add_theme_constant_override("v_separation", 8)
	_scroll.add_child(_grid)
	_build_info()
	GameState.inventory.changed.connect(_refresh)
	GameState.embers_changed.connect(func(amount: int) -> void: _embers.text = Fmt.num(amount))
	_embers.text = Fmt.num(GameState.embers)
	_show_tab(current_kind)


func _add_tab(kind: int) -> void:
	var tab := NinePatchRect.new()
	tab.patch_margin_left = 16
	tab.patch_margin_right = 16
	tab.patch_margin_top = 16
	tab.position = Vector2(28 + kind * 182, 66)
	tab.size = Vector2(174, 50)
	tab.mouse_filter = Control.MOUSE_FILTER_STOP
	var label: Label = make_label(ItemData.kind_name(kind as ItemData.Kind), 24, Color.WHITE, 6)
	label.size = tab.size
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	tab.add_child(label)
	tab.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			Audio.play_sfx(&"ui_click")
			_show_tab(kind))
	add_child(tab)
	_tabs.append(tab)


func _build_info() -> void:
	var box := NinePatchRect.new()
	box.texture = PANEL
	box.patch_margin_left = 20
	box.patch_margin_top = 20
	box.patch_margin_right = 20
	box.patch_margin_bottom = 20
	box.position = Vector2(28, 500)
	box.size = Vector2(544, 196)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)
	_info_icon.position = Vector2(16, 20)
	_info_icon.size = Vector2(96, 96)
	_info_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_info_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	box.add_child(_info_icon)
	_info_name = make_label("", 26, GOLD, 6)
	_info_name.position = Vector2(124, 12)
	box.add_child(_info_name)
	_info_text = make_label("", 21, SOFT, 0)
	_info_text.position = Vector2(124, 50)
	_info_text.size = Vector2(404, 138)
	_info_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_info_text)
	var ember := TextureRect.new()
	ember.texture = EMBER
	ember.position = Vector2(28, 708)
	ember.size = Vector2(36, 36)
	ember.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	add_child(ember)
	_embers = make_label("0", 26, GOLD, 6)
	_embers.position = Vector2(70, 708)
	add_child(_embers)
	var hint: Label = make_label("Double-click to use or wear", 19, Color(0.7, 0.72, 0.85), 0)
	hint.position = Vector2(200, 714)
	hint.size = Vector2(372, 30)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(hint)


## Makes as many slots as tab `kind` has.
func _fit_slots(kind: int) -> void:
	var wanted: int = GameState.inventory.size_of(kind)
	while _slots.size() < wanted:
		var slot := ItemSlot.new()
		slot.index = _slots.size()
		slot.kind = kind
		slot.selected.connect(_on_slot_selected)
		slot.activated.connect(_on_slot_activated)
		_grid.add_child(slot)
		_slots.append(slot)
	while _slots.size() > wanted:
		var extra: ItemSlot = _slots.pop_back()
		extra.queue_free()


func _show_tab(kind: int) -> void:
	current_kind = kind
	_fit_slots(kind)
	for k: int in _tabs.size():
		_tabs[k].texture = TAB_ON if k == kind else TAB_OFF
	for slot: ItemSlot in _slots:
		slot.kind = kind
	_selected = -1
	_refresh()


func _refresh() -> void:
	_fit_slots(current_kind)
	if _selected >= _slots.size():
		_selected = -1
	for slot: ItemSlot in _slots:
		slot.refresh()
		slot.set_selected(slot.index == _selected)
	var item: ItemData = ItemData.find(_slots[_selected].item_id()) if _selected >= 0 else null
	_info_icon.texture = item.icon if item != null else null
	var bonus: Dictionary = GameState.inventory.bonus_at(current_kind, _selected) if item != null else {}
	var extra: Dictionary = GameState.inventory.extra_at(current_kind, _selected) if item != null else {}
	_info_name.text = item.shown_name(bonus, extra) if item != null else ""
	_info_name.add_theme_color_override("font_color", item.tier_color(bonus) if item != null and item.is_gear() else GOLD)
	set_fitted_text(_info_text, item.details_text(bonus, extra) if item != null else "Select an item to see what it does.", [21, 19, 17, 15], 138.0)


func _on_slot_selected(slot: ItemSlot) -> void:
	_selected = slot.index
	_refresh()


func _on_slot_activated(slot: ItemSlot) -> void:
	var item: ItemData = ItemData.find(slot.item_id())
	if item != null and item.is_scroll():
		get_tree().call_group("hud", "read_scroll", item.id)
		return
	if item != null and item.is_star():
		var star_problem: String = GameState.choose_star(item.id)
		get_tree().call_group("hud", "show_message", star_problem if star_problem != "" else "You'll throw %s." % item.display_name, 1.5)
		return
	if item != null and item.is_gear():
		var problem: String = GameState.equip(item.id, slot.index)
		if problem != "":
			get_tree().call_group("hud", "show_message", problem, 1.5)
		else:
			Audio.play_sfx(&"ui_click")
		return
	get_tree().call_group("player", "use_item", slot.item_id())
