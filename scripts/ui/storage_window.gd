class_name StorageWindow
extends GameWindow
## The storage keeper's vault (talk to the keeper in the Waystone Crossroads, "Open my storage"): your bag
## on the left, your storage on the right, with Equip / Use / Etc tabs. Click an item to move its whole stack
## across (rolls and scrolls go with it). Quest parcels stay in the bag. Storage is kept per character.

const TAB_ON: Texture2D = preload("res://assets/ui/tab_on.png")
const TAB_OFF: Texture2D = preload("res://assets/ui/tab_off.png")
const COLUMNS: int = 6

var current_kind: int = ItemData.Kind.EQUIP

var _tabs: Array[NinePatchRect] = []
var _bag_slots: Array[ItemSlot] = []
var _vault_slots: Array[ItemSlot] = []
var _bag_grid := GridContainer.new()
var _vault_grid := GridContainer.new()
var _counts: Label


func _ready() -> void:
	window_title = "Storage"
	super._ready()
	for kind: int in ItemData.Kind.values():
		_add_tab(kind)
	for side: int in 2:
		var x: float = 28.0 + side * 620.0
		var heading: Label = make_label("Your bag" if side == 0 else "In storage", 24, GOLD, 6)
		heading.position = Vector2(x, 128)
		heading.size = Vector2(574, 32)
		add_child(heading)
		var scroll := ScrollContainer.new()
		scroll.position = Vector2(x, 166)
		scroll.size = Vector2(590, 466)
		scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		add_child(scroll)
		var grid: GridContainer = _bag_grid if side == 0 else _vault_grid
		grid.columns = COLUMNS
		grid.add_theme_constant_override("h_separation", 8)
		grid.add_theme_constant_override("v_separation", 8)
		scroll.add_child(grid)
	_counts = make_label("", 20, SOFT, 0)
	_counts.position = Vector2(28, size.y - 62)
	_counts.size = Vector2(size.x - 56, 30)
	add_child(_counts)
	var hint: Label = make_label("Click an item to move it across.", 20, Color(0.7, 0.72, 0.85), 0)
	hint.position = Vector2(28, size.y - 62)
	hint.size = Vector2(size.x - 56, 30)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(hint)
	GameState.inventory.changed.connect(_refresh)
	GameState.storage.changed.connect(_refresh)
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


func _fit(slots: Array[ItemSlot], grid: GridContainer, source: Inventory) -> void:
	var wanted: int = (source if source != null else GameState.inventory).size_of(current_kind)
	while slots.size() < wanted:
		var slot := ItemSlot.new()
		slot.index = slots.size()
		slot.source = source
		slot.selected.connect(_on_slot_clicked)
		grid.add_child(slot)
		slots.append(slot)
	while slots.size() > wanted:
		slots.pop_back().queue_free()


func _show_tab(kind: int) -> void:
	current_kind = kind
	for k: int in _tabs.size():
		_tabs[k].texture = TAB_ON if k == kind else TAB_OFF
	_refresh()


func _refresh() -> void:
	_fit(_bag_slots, _bag_grid, null)
	_fit(_vault_slots, _vault_grid, GameState.storage)
	for slot: ItemSlot in _bag_slots + _vault_slots:
		slot.kind = current_kind
		slot.refresh()
	var stored: int = GameState.storage.size_of(current_kind) - GameState.storage.free_slots(current_kind)
	_counts.text = "Storage: %s / %s slots used" % [Fmt.num(stored), Fmt.num(GameState.storage.size_of(current_kind))]


func _on_slot_clicked(slot: ItemSlot) -> void:
	if slot.item_id() == &"":
		return
	var problem: String = GameState.withdraw(slot.kind, slot.index) if slot.source != null \
		else GameState.deposit(slot.kind, slot.index)
	if problem != "":
		Audio.play_sfx(&"hurt", -14.0)
		get_tree().call_group("hud", "show_message", problem, 2.0)
	else:
		Audio.play_sfx(&"ui_click")
