class_name Hud
extends CanvasLayer
## On-screen info in an RPG status-bar style: level badge, name and class, HP/MP/EXP gauges
## with numbers, embers, quick slots, a location panel, room titles and short messages.
## The layout is built at 1920x1080 inside Root, which is scaled to the 480x270 view.
## Any script can show a message with: get_tree().call_group("hud", "show_message", text, seconds)

## The player's name on the status bar.
@export var player_name: String = "Pell"
## Seconds the room title stays on screen.
@export var room_title_time: float = 2.2
## Seconds a gauge takes to slide to a new value.
@export var gauge_slide_time: float = 0.25
## Seconds a line of the pickup log stays before fading.
@export var pickup_log_time: float = 3.0
## Most lines the pickup log shows at once.
@export var pickup_log_lines: int = 5
## How strongly a rare-or-better pickup line's backing glows in its tier colour (0..1 alpha).
@export var pickup_glow_alpha: float = 0.22
## Colour of the "+12 EXP" line a defeated creature adds to the pickup log.
@export var xp_log_color: Color = Color(0.62, 0.92, 1.0)
@export_group("Health bar")
## Seconds the pale "damage trail" waits on the HP bar before draining to the new HP.
@export var hp_trail_delay: float = 0.35
## Seconds the damage trail takes to drain.
@export var hp_trail_time: float = 0.45
## Colour of the damage trail.
@export var hp_trail_color: Color = Color(1.0, 0.92, 0.8, 0.85)
## Below this share of max HP (0-1) the HP bar pulses as a warning.
@export var low_hp_fraction: float = 0.25
## Seconds of one low-HP pulse.
@export var low_hp_pulse_time: float = 0.45
## Colour the HP bar pulses to when HP is low.
@export var low_hp_color: Color = Color(1.6, 0.75, 0.75)
@export_group("Menu bar")
## Top-right corner of the menu buttons (HUD layout pixels, 1920x1080).
@export var menu_bar_right_top: Vector2 = Vector2(1900, 20)
## Size of each menu button (HUD layout pixels).
@export var menu_button_size: Vector2 = Vector2(150, 56)
## Gap between menu buttons (HUD layout pixels).
@export var menu_button_gap: float = 6.0
## Font size of the menu buttons' names (HUD layout pixels).
@export var menu_font_size: int = 22
## Top of the goal tracker (it sits under the menu bar, right-aligned with it).
@export var goals_top: float = 96.0
## How far the place name moves right on touch screens, to make room for the Menu button (layout px).
@export var touch_menu_room: float = 170.0
@export_group("Minimap")
## Size of the minimap under the area name, legend included (1920x1080 layout pixels).
@export var minimap_size: Vector2 = Vector2(380, 200)
@export_group("Boss bar")
## Where the boss's name and health bar sit (HUD layout pixels, 1920x1080).
@export var boss_bar_rect: Rect2 = Rect2(560, 110, 800, 76)
## Colour of the boss's health.
@export var boss_bar_color: Color = Color(0.86, 0.3, 0.55)
@export_group("Level up")
## Strength of the warm full-screen flash (0..1 alpha).
@export var level_flash_alpha: float = 0.35
## Seconds the flash takes to fade.
@export var level_flash_time: float = 0.45
## Top of the "LEVEL 12" splash, in 1920x1080 layout pixels.
@export var level_splash_y: float = 292.0
## Seconds the splash holds before fading.
@export var level_splash_time: float = 1.8
@export_group("")

## The menu buttons: window to open (or &"pause"), label, action whose key is shown.
const MENU_BUTTONS: Array[Array] = [
	[&"inventory", "Items", &"inventory"], [&"equipment", "Gear", &"equip_window"],
	[&"stats", "Stats", &"stats_window"], [&"map", "Map", &"world_map"],
	[&"skills", "Skills", &"skills_window"], [&"quests", "Quests", &"quest_log"],
	[&"journal", "Journal", &"journal"],
	[&"keys", "Keys", &"keys_window"],
	[&"pause", "Menu", &"pause"],
]

const INVENTORY_SCENE: PackedScene = preload("res://scenes/ui/inventory_window.tscn")
const STATS_SCENE: PackedScene = preload("res://scenes/ui/stats_window.tscn")
const KEYS_SCENE: PackedScene = preload("res://scenes/ui/key_bindings_window.tscn")
const SKILLS_SCENE: PackedScene = preload("res://scenes/ui/skills_window.tscn")
const CLASS_SCENE: PackedScene = preload("res://scenes/ui/class_window.tscn")
const PATH_SCENE: PackedScene = preload("res://scenes/ui/path_window.tscn")
const JOURNAL_SCENE: PackedScene = preload("res://scenes/ui/journal_window.tscn")
const DIALOGUE_SCENE: PackedScene = preload("res://scenes/ui/dialogue_window.tscn")
const EQUIPMENT_SCENE: PackedScene = preload("res://scenes/ui/equipment_window.tscn")
const WORLD_MAP_SCENE: PackedScene = preload("res://scenes/ui/world_map_window.tscn")
const SHOP_SCENE: PackedScene = preload("res://scenes/ui/shop_window.tscn")
const QUEST_LOG_SCENE: PackedScene = preload("res://scenes/ui/quest_log_window.tscn")
const LOOK_SCENE: PackedScene = preload("res://scenes/ui/look_window.tscn")
const STORAGE_SCENE: PackedScene = preload("res://scenes/ui/storage_window.tscn")
const TOUCH_SCENE: PackedScene = preload("res://scenes/ui/touch_controls.tscn")
## Where the first quick slot sits (1920x1080 layout) and the gap to the next.
const QUICK_SLOT_ORIGIN: Vector2 = Vector2(1364, 880)
const QUICK_SLOT_STEP: float = 92.0

var inventory_window: InventoryWindow
var stats_window: StatsWindow
var keys_window: KeyBindingsWindow
var skills_window: SkillsWindow
var class_window: ClassWindow
var path_window: PathWindow
var journal_window: JournalWindow
var goal_tracker: GoalTracker
var banner: AchievementBanner
var quest_tracker: QuestTracker
var dialogue_window: DialogueWindow
var equipment_window: EquipmentWindow
var world_map_window: WorldMapWindow
var shop_window: ShopWindow
var quest_log_window: QuestLogWindow
var look_window: LookWindow
var storage_window: StorageWindow
var touch_controls: TouchControls
var minimap := Minimap.new()
const MINIMAP_HINT: String = "Click to fold or unfold the minimap"
var _location_x: float = -1.0  # the location panel's x on a computer
var star_slot: TextureRect
var _quick_slots: Array[QuickSlot] = []
var _pickup_log := VBoxContainer.new()
var _buff_row := HBoxContainer.new()
var _buff_labels: Dictionary[StringName, Label] = {}

var _message_tween: Tween = null
var _title_tween: Tween = null

@onready var _hp_bar: TextureProgressBar = $Root/HpBar
@onready var _hp_text: Label = $Root/HpBar/Text
var _hp_trail: TextureProgressBar
var _hp_trail_tween: Tween
var _low_hp_tween: Tween
@onready var _mp_bar: TextureProgressBar = $Root/MpBar
@onready var _mp_text: Label = $Root/MpBar/Text
@onready var _xp_bar: TextureProgressBar = $Root/XpBar
@onready var _xp_text: Label = $Root/XpBar/Text
@onready var _level_label: Label = $Root/Badge/Level
@onready var _embers_label: Label = $Root/Embers
@onready var _area_label: Label = $Root/Location/Area
@onready var _room_label: Label = $Root/Location/Room
@onready var _glide_icon: TextureRect = $Root/Slot2/Icon
@onready var _message: Label = $Root/Message
@onready var _title: Label = $Root/Title


func _ready() -> void:
	add_to_group("hud")
	_build_hp_trail()
	($Root/Name as Label).text = GameState.character_name if GameState.character_name != "" else player_name
	($Root/Class as Label).text = Jobs.title_of(GameState.job, GameState.job_path)
	GameState.job_changed.connect(func(job: StringName) -> void: ($Root/Class as Label).text = Jobs.title_of(job, GameState.job_path))
	($Root/Slot1/Key as Label).text = key_name(&"attack")
	($Root/Slot2/Key as Label).text = key_name(&"jump")
	GameState.embers_changed.connect(_on_embers_changed)
	GameState.xp_changed.connect(_on_xp_changed)
	GameState.mana_changed.connect(_on_mana_changed)
	GameState.skills_changed.connect(_refresh_slots)
	GameState.job_changed.connect(func(_j: StringName) -> void: _refresh_slots())
	_on_embers_changed(GameState.embers)
	_on_xp_changed(GameState.level, GameState.xp, GameState.xp_to_next(GameState.level))
	_on_mana_changed(GameState.mana, GameState.max_mana())
	_refresh_slots()
	_build_quick_slots()
	_build_pickup_log()
	_build_buff_row()
	inventory_window = INVENTORY_SCENE.instantiate()
	$Root.add_child(inventory_window)
	stats_window = STATS_SCENE.instantiate()
	$Root.add_child(stats_window)
	keys_window = KEYS_SCENE.instantiate()
	$Root.add_child(keys_window)
	world_map_window = WORLD_MAP_SCENE.instantiate()
	$Root.add_child(world_map_window)
	equipment_window = EQUIPMENT_SCENE.instantiate()
	$Root.add_child(equipment_window)
	skills_window = SKILLS_SCENE.instantiate()
	$Root.add_child(skills_window)
	class_window = CLASS_SCENE.instantiate()
	$Root.add_child(class_window)
	path_window = PATH_SCENE.instantiate()
	$Root.add_child(path_window)
	journal_window = JOURNAL_SCENE.instantiate()
	$Root.add_child(journal_window)
	_build_progress_ui()
	dialogue_window = DIALOGUE_SCENE.instantiate()
	$Root.add_child(dialogue_window)
	shop_window = SHOP_SCENE.instantiate()
	$Root.add_child(shop_window)
	quest_log_window = QUEST_LOG_SCENE.instantiate()
	$Root.add_child(quest_log_window)
	look_window = LOOK_SCENE.instantiate()
	$Root.add_child(look_window)
	dialogue_window.look_requested.connect(func() -> void:
		dialogue_window.close()
		look_window.open())
	storage_window = STORAGE_SCENE.instantiate()
	$Root.add_child(storage_window)
	dialogue_window.storage_requested.connect(func() -> void:
		dialogue_window.close()
		storage_window.open())
	GameState.quest_progressed.connect(func(_quest: QuestData, text: String) -> void: show_message(text, 1.6))
	dialogue_window.shop_requested.connect(func(npc: Npc) -> void:
		dialogue_window.close()
		shop_window.open_shop(npc.display_name, npc.shop_items))
	dialogue_window.class_requested.connect(func() -> void:
		dialogue_window.close()
		class_window.open())
	dialogue_window.path_requested.connect(func() -> void:
		dialogue_window.close()
		path_window.open())
	dialogue_window.skills_requested.connect(func() -> void:
		dialogue_window.close()
		skills_window.open())
	GameState.job_changed.connect(func(job: StringName) -> void:
		if job != Jobs.WANDERER:
			class_window.close())
	GameState.leveled_up.connect(func(level: int) -> void:
		if level == Jobs.ADVANCE_LEVEL and GameState.job == Jobs.WANDERER:
			show_message.call_deferred("You can choose a class now! Visit Corran in Windlight.", 4.0)
		elif level == Jobs.PATH_LEVEL and GameState.job != Jobs.WANDERER and GameState.job_path == &"":
			show_message.call_deferred("Corran in Windlight has a trial for you: pass it to choose your 2nd job.", 4.0))
	_build_menu_bar()
	_build_minimap()
	_build_star_slot()
	_build_touch_controls()
	for gauge: String in ["HpLabel", "HpBar", "MpLabel", "MpBar", "XpLabel", "XpBar"]:
		get_node("Root/" + gauge).set_meta(&"ui_pin_x", 0.0)  # the gauges stay together at the left
	UiFrame.track($Root)  # fill any screen shape: pieces stay at their edges
	_refit_touch()
	GameState.keys_changed.connect(_refresh_key_labels)
	_message.modulate.a = 0.0
	_title.modulate.a = 0.0


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("inventory"):
		inventory_window.toggle()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("stats_window"):
		stats_window.toggle()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("keys_window"):
		keys_window.toggle()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("skills_window"):
		skills_window.toggle()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("equip_window"):
		equipment_window.toggle()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("world_map"):
		world_map_window.toggle()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("quest_log"):
		quest_log_window.toggle()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("journal"):
		journal_window.toggle()
		get_viewport().set_input_as_handled()


func _refresh_key_labels() -> void:
	($Root/Slot1/Key as Label).text = key_name(&"attack")
	(star_slot.get_node("Key") as Label).text = key_name(&"throw")
	($Root/Slot2/Key as Label).text = key_name(&"jump")
	_refresh_quick_slots()
	_refresh_menu_bar()


var _menu_bar: HBoxContainer


## A row of buttons in the top-right corner that open the windows, each showing its key, so
## the windows are easy to find with the mouse too.
func _build_menu_bar() -> void:
	_menu_bar = HBoxContainer.new()
	_menu_bar.name = "MenuBar"
	_menu_bar.add_theme_constant_override("separation", int(menu_button_gap))
	var count: int = MENU_BUTTONS.size()
	var width: float = count * menu_button_size.x + (count - 1) * menu_button_gap
	_menu_bar.position = Vector2(menu_bar_right_top.x - width, menu_bar_right_top.y)
	_menu_bar.size = Vector2(width, menu_button_size.y)
	$Root.add_child(_menu_bar)
	for entry: Array in MENU_BUTTONS:
		var icon: StringName = &"inventory" if entry[0] == &"inventory" else entry[0]
		var button: Button = UiStyle.menu_button(entry[1], icon, menu_font_size)
		button.name = String(entry[0]).capitalize()
		button.custom_minimum_size = menu_button_size
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		var cap: NinePatchRect = UiStyle.keycap("")
		button.add_child(cap)
		button.set_meta(&"label", entry[1])
		button.set_meta(&"action", entry[2])
		var target: StringName = entry[0]
		button.pressed.connect(func() -> void: open_from_menu(target))
		_menu_bar.add_child(button)
	_refresh_menu_bar()


func _refresh_menu_bar() -> void:
	if _menu_bar == null:
		return
	for button: Button in _menu_bar.get_children():
		var key: String = key_name(button.get_meta(&"action"))
		button.text = button.get_meta(&"label")
		button.tooltip_text = "%s (%s)" % [button.get_meta(&"label"), "Esc" if key == "Escape" else key]
		var cap: NinePatchRect = button.get_node("Keycap")
		UiStyle.set_keycap(cap, "Esc" if key == "Escape" else key)
		cap.position = Vector2(menu_button_size.x - cap.size.x - 6.0, -8.0)


## Opens (or closes) a window from the menu bar: inventory, stats, skills, keys or pause.
func open_from_menu(target: StringName) -> void:
	match target:
		&"inventory": inventory_window.toggle()
		&"equipment": equipment_window.toggle()
		&"map": world_map_window.toggle()
		&"stats": stats_window.toggle()
		&"skills": skills_window.toggle()
		&"keys": keys_window.toggle()
		&"quests": quest_log_window.toggle()
		&"journal": journal_window.toggle()
		&"pause": get_tree().call_group("pause_menu", "toggle")


## For Thieves, a slot beside Strike (where the Archer's glide slot is) showing the throwing stars
## the Throw key uses and how many are left.
## The goal tracker (top right, under the menu bar) and the achievement banner (top centre).
func _build_progress_ui() -> void:
	goal_tracker = GoalTracker.new()
	goal_tracker.name = "Goals"
	$Root.add_child(goal_tracker)
	$Root.move_child(goal_tracker, 0)  # under the windows
	goal_tracker.position = Vector2(menu_bar_right_top.x - goal_tracker.panel_width, goals_top)
	goal_tracker.pressed.connect(func() -> void: journal_window.open())
	quest_tracker = QuestTracker.new()
	quest_tracker.name = "Quests"
	quest_tracker.panel_width = goal_tracker.panel_width
	goal_tracker.add_child(quest_tracker)
	quest_tracker.pressed.connect(func() -> void: quest_log_window.open())
	banner = AchievementBanner.new()
	banner.name = "Banner"
	$Root.add_child(banner)
	GameState.achievement_unlocked.connect(func(id: StringName) -> void:
		var entry: Array = Achievements.find(id)
		Audio.play_sfx(&"level_up", -4.0)
		var rank_line: String = ""
		if GameState.progress.unlocked.size() % Achievements.RENOWN_STEP == 0:
			rank_line = "   Renown rank %d!" % GameState.renown_rank()
		banner.announce("Achievement unlocked", Achievements.title(entry),
			"Reward: " + Achievements.reward_text(entry) + rank_line))
	GameState.daily_finished.connect(func(title: String, reward: String) -> void:
		Audio.play_sfx(&"rare_find", -4.0)
		banner.announce("Daily challenge", title, reward))
	quest_tracker.became_ready.connect(func(quest: QuestData) -> void:
		Audio.play_sfx(&"quest_ready", -2.0)
		banner.announce("Quest ready to hand in", quest.shown_title(), QuestPlaces.get_places().hint(quest)))
	GameState.check_progress.call_deferred()


func _build_star_slot() -> void:
	star_slot = $Root/Slot1.duplicate()
	star_slot.name = "StarSlot"
	star_slot.position = ($Root/Slot2 as Control).position
	$Root.add_child(star_slot)
	(star_slot.get_node("Key") as Label).text = key_name(&"throw")
	GameState.inventory.changed.connect(refresh_star_slot)
	GameState.quick_slots_changed.connect(refresh_star_slot)
	GameState.job_changed.connect(func(_j: StringName) -> void: refresh_star_slot())
	GameState.leveled_up.connect(func(_l: int) -> void: refresh_star_slot())
	refresh_star_slot()


func refresh_star_slot() -> void:
	if star_slot == null:
		return
	star_slot.visible = GameState.job == Jobs.THIEF
	var star: ItemData = GameState.current_star()
	var icon: TextureRect = star_slot.get_node("Icon")
	icon.texture = star.icon if star != null else load("res://assets/items/tinwhirl_stars.png")
	icon.modulate = Color.WHITE if star != null else Color(1, 1, 1, 0.3)
	(star_slot.get_node("Name") as Label).text = "x%s" % Fmt.num(GameState.inventory.count_of(star.id)) if star != null else "No stars"


## On a touch screen: on-screen buttons, and a Menu button in place of the (small) menu bar.
func _build_touch_controls() -> void:
	touch_controls = TOUCH_SCENE.instantiate()
	add_child(touch_controls)  # after Root, so the Menu grid shows above open windows
	get_viewport().size_changed.connect(_refit_touch, CONNECT_DEFERRED)
	WindowMode.ui_scale_changed.connect(func(_s: float) -> void: _refit_touch.call_deferred())
	touch_controls.menu_chosen.connect(open_from_menu)
	set_touch_layout(touch_controls.visible)


## Keeps the touch buttons on the same layout area as the rest of the HUD.
func _refit_touch() -> void:
	var root: Control = $Root
	UiFrame.fit(root)
	if touch_controls != null:
		touch_controls.fit_to(root.size, root.scale.x, root.position)


## Switches between the computer layout (menu bar) and the phone layout (on-screen buttons, and the
## Menu button in the top-left corner, with the location panel moved aside to make room for it).
func set_touch_layout(on: bool) -> void:
	touch_controls.visible = on
	_menu_bar.visible = not on
	var location: Control = $Root/Location
	if _location_x < 0.0:
		_location_x = location.position.x
	location.position.x = _location_x + (touch_menu_room if on else 0.0)
	touch_controls.set_blocked(false)


func _all_windows() -> Array[GameWindow]:
	return [world_map_window, inventory_window, equipment_window, stats_window, keys_window, skills_window,
			class_window, path_window, journal_window, dialogue_window, shop_window, quest_log_window, look_window,
			storage_window]


func any_window_open() -> bool:
	return _all_windows().any(func(window: GameWindow) -> bool: return window.visible)


## Closes every open window. Returns true if one was open (so Esc closes windows before pausing).
func close_open_windows() -> bool:
	var any: bool = false
	for window: GameWindow in _all_windows():
		if window.visible:
			window.close()
			any = true
	return any


## The minimap sits inside the location panel, under the area and room names, so the two never
## overlap; the panel grows to hold it. Click the panel to fold the map away (and back).
func _build_minimap() -> void:
	var location: NinePatchRect = $Root/Location
	var header: float = location.size.y
	minimap.name = "Minimap"
	minimap.position = Vector2((location.size.x - minimap_size.x) / 2.0, header - 6.0)
	minimap.size = minimap_size
	location.add_child(minimap)
	location.size.y = header + minimap_size.y + 8.0
	location.mouse_filter = Control.MOUSE_FILTER_STOP
	location.tooltip_text = MINIMAP_HINT
	location.gui_input.connect(func(event: InputEvent) -> void:
		var click: InputEventMouseButton = event as InputEventMouseButton
		if click != null and click.pressed and click.button_index == MOUSE_BUTTON_LEFT:
			minimap.set_folded(not minimap.folded)
			location.accept_event())
	minimap.folded_changed.connect(func(on: bool) -> void:
		minimap.visible = not on
		location.size.y = header if on else header + minimap_size.y + 8.0)


func _build_quick_slots() -> void:
	for i: int in GameState.QUICK_SLOT_COUNT:
		var slot := QuickSlot.new()
		slot.index = i
		slot.position = QUICK_SLOT_ORIGIN + Vector2(i * QUICK_SLOT_STEP, 0)
		$Root.add_child(slot)
		_quick_slots.append(slot)
	GameState.quick_slots_changed.connect(_refresh_quick_slots)
	GameState.inventory.changed.connect(_refresh_quick_slots)
	_refresh_quick_slots()


func _refresh_quick_slots() -> void:
	for slot: QuickSlot in _quick_slots:
		slot.refresh()


func _build_buff_row() -> void:
	_buff_row.position = Vector2(1300, 24)
	_buff_row.size = Vector2(596, 96)
	_buff_row.alignment = BoxContainer.ALIGNMENT_END
	_buff_row.add_theme_constant_override("separation", 10)
	_buff_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	$Root.add_child(_buff_row)
	GameState.buffs_changed.connect(_rebuild_buffs)
	GameState.skills_changed.connect(_refresh_quick_slots)


## One icon per running buff, with the seconds it has left.
func _rebuild_buffs() -> void:
	for child: Node in _buff_row.get_children():
		child.queue_free()
	_buff_labels.clear()
	for skill_id: StringName in GameState.buffs:
		var skill: SkillData = SkillData.find(skill_id)
		if skill == null:
			continue
		var icon := TextureRect.new()
		icon.texture = skill.icon
		icon.custom_minimum_size = Vector2(64, 64)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.tooltip_text = skill.display_name
		var seconds: Label = GameWindow.make_label("", 20, Color.WHITE, 6)
		seconds.position = Vector2(0, 62)
		seconds.size = Vector2(64, 28)
		seconds.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		icon.add_child(seconds)
		_buff_row.add_child(icon)
		_buff_labels[skill_id] = seconds


func _process(_delta: float) -> void:
	goal_tracker.visible = not any_window_open()
	if touch_controls.visible:
		touch_controls.set_blocked(any_window_open())
	for skill_id: StringName in _buff_labels:
		if GameState.buffs.has(skill_id):
			_buff_labels[skill_id].text = "%ds" % ceili(GameState.buffs[skill_id])


func _build_pickup_log() -> void:
	_pickup_log.position = Vector2(1360, 560)
	_pickup_log.size = Vector2(540, 300)
	_pickup_log.alignment = BoxContainer.ALIGNMENT_END
	_pickup_log.mouse_filter = Control.MOUSE_FILTER_IGNORE
	$Root.add_child(_pickup_log)


## Reads an upgrade scroll onto worn gear and tells the player how it went.
func read_scroll(scroll_id: StringName) -> void:
	var result: Dictionary = GameState.use_scroll(scroll_id)
	if not result["ok"]:
		show_message(result["message"], 2.0)
		return
	Audio.play_sfx(&"scroll_success" if result["worked"] else &"scroll_fail", -2.0)
	show_message(result["message"], 2.5)


## Adds a line like "+2 Frayed Kite-String" above the quick slots.
func log_pickup(item: ItemData, count: int, bonus: Dictionary = {}) -> void:
	var line := HBoxContainer.new()
	line.alignment = BoxContainer.ALIGNMENT_END
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var shown: int = item.tier(bonus)
	var color: Color = ItemData.RARITY_COLORS[shown] if item.is_gear() or shown > 0 else Color(1, 0.95, 0.8)
	var label: Label = GameWindow.make_label("+%s %s" % [Fmt.num(count), item.shown_name(bonus)], 24 if shown < ItemData.Rarity.RARE else 27, color, 8)
	if shown >= ItemData.Rarity.RARE:
		# Rare and better finds get a glowing backing in their tier colour, so they stand out in the log.
		var backing := StyleBoxFlat.new()
		backing.bg_color = Color(color, pickup_glow_alpha)
		backing.set_corner_radius_all(10)
		backing.set_content_margin_all(4)
		backing.content_margin_left = 12
		backing.content_margin_right = 12
		backing.shadow_color = Color(color, pickup_glow_alpha * 1.6)
		backing.shadow_size = 8
		label.add_theme_stylebox_override("normal", backing)
	line.add_child(label)
	var icon := TextureRect.new()
	icon.texture = item.icon
	icon.custom_minimum_size = Vector2(40, 40)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	line.add_child(icon)
	_add_log_line(line)
	if shown >= ItemData.Rarity.RARE:
		show_message("%s find: %s!" % [ItemData.RARITY_NAMES[shown], item.shown_name(bonus)], 2.5)


## Adds a line like "+12 EXP  Tufthop" to the pickup log when a creature is defeated (called by Enemy).
func log_xp(amount: int, source: String = "") -> void:
	if amount <= 0:
		return
	var line := HBoxContainer.new()
	line.name = "XpLine"
	line.alignment = BoxContainer.ALIGNMENT_END
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if source != "":
		line.add_child(GameWindow.make_label(source, 20, Color(0.85, 0.88, 0.95, 0.85), 8))
	line.add_child(GameWindow.make_label("+%s EXP" % Fmt.num(amount), 24, xp_log_color, 8))
	_add_log_line(line)


## Puts a line at the bottom of the pickup log; the oldest go when it's full, and each fades after a while.
func _add_log_line(line: Control) -> void:
	_pickup_log.add_child(line)
	while _pickup_log.get_child_count() > pickup_log_lines:
		_pickup_log.get_child(0).free()
	var fade: Tween = line.create_tween()
	fade.tween_interval(pickup_log_time)
	fade.tween_property(line, "modulate:a", 0.0, 0.5)
	fade.tween_callback(line.queue_free)


## Opens the dialogue box for a townsperson (called by Npc).
func open_dialogue(npc: Npc) -> void:
	if dialogue_window.visible and dialogue_window.npc == npc:
		return
	dialogue_window.talk_to(npc)


## Closes the dialogue box and their shop when you walk away from them.
func close_dialogue_with(npc: Npc) -> void:
	if dialogue_window.npc == npc:
		dialogue_window.close()
		shop_window.close()


func bind_player(player: Player) -> void:
	player.health.changed.connect(_on_health_changed)
	_on_health_changed(player.health.current, player.health.max_health)


var _boss_bar: Control
var _boss_fill: ProgressBar
var _boss_name: Label
var _boss_health: Health


## Shows a boss's name and health bar across the top of the screen until hide_boss().
func show_boss(boss_name: String, boss_health: Health) -> void:
	if _boss_bar == null:
		_build_boss_bar()
	if _boss_health != null and _boss_health.changed.is_connected(_on_boss_health):
		_boss_health.changed.disconnect(_on_boss_health)
	_boss_health = boss_health
	_boss_name.text = boss_name
	boss_health.changed.connect(_on_boss_health)
	_on_boss_health(boss_health.current, boss_health.max_health)
	_boss_bar.visible = true
	boss_health.tree_exiting.connect(hide_boss, CONNECT_ONE_SHOT)


func hide_boss() -> void:
	if _boss_bar != null:
		_boss_bar.visible = false


func _on_boss_health(current: int, maximum: int) -> void:
	_boss_fill.max_value = maximum
	_boss_fill.value = current


func _build_boss_bar() -> void:
	_boss_bar = Control.new()
	_boss_bar.name = "BossBar"
	_boss_bar.position = Vector2(boss_bar_rect.position)
	_boss_bar.size = boss_bar_rect.size
	_boss_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	$Root.add_child(_boss_bar)
	_boss_name = GameWindow.make_label("", 30, GameWindow.GOLD, 8)
	_boss_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_boss_name.size = Vector2(boss_bar_rect.size.x, 40)
	_boss_bar.add_child(_boss_name)
	_boss_fill = ProgressBar.new()
	_boss_fill.show_percentage = false
	_boss_fill.position = Vector2(0, 44)
	_boss_fill.size = Vector2(boss_bar_rect.size.x, boss_bar_rect.size.y - 44)
	var back := StyleBoxFlat.new()
	back.bg_color = Color(0.08, 0.06, 0.14, 0.85)
	back.border_color = GameWindow.GOLD
	back.set_border_width_all(3)
	back.set_corner_radius_all(10)
	var fill := StyleBoxFlat.new()
	fill.bg_color = boss_bar_color
	fill.set_corner_radius_all(8)
	fill.set_expand_margin_all(-3)
	_boss_fill.add_theme_stylebox_override("background", back)
	_boss_fill.add_theme_stylebox_override("fill", fill)
	_boss_bar.add_child(_boss_fill)


## The level-up splash in the middle of the screen: a warm flash, then "LEVEL 12" pops in with a glow,
## the hint underneath, and both fade away (World calls it with the level-up burst on the hero).
func celebrate_level(level: int, hint: String) -> void:
	var flash := ColorRect.new()
	flash.color = Color(1.0, 0.9, 0.6, level_flash_alpha)
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	flash.size = $Root.size
	$Root.add_child(flash)
	$Root.move_child(flash, 0)
	flash.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var fade_flash := flash.create_tween()
	fade_flash.tween_property(flash, "color:a", 0.0, level_flash_time)
	fade_flash.tween_callback(flash.queue_free)
	var splash := Control.new()
	splash.name = "LevelSplash"
	splash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	splash.size = Vector2(1000, 176)
	splash.position = Vector2((1920.0 - splash.size.x) / 2.0, level_splash_y)
	splash.pivot_offset = splash.size / 2.0
	var glow := TextureRect.new()
	var shine := GradientTexture2D.new()
	shine.fill = GradientTexture2D.FILL_RADIAL
	shine.fill_from = Vector2(0.5, 0.5)
	shine.fill_to = Vector2(0.5, 0.0)
	var ramp := Gradient.new()
	ramp.set_color(0, Color(1.0, 0.8, 0.35, 0.6))
	ramp.set_color(1, Color(1.0, 0.8, 0.35, 0.0))
	shine.gradient = ramp
	glow.texture = shine
	glow.stretch_mode = TextureRect.STRETCH_SCALE
	glow.size = splash.size
	splash.add_child(glow)
	var rows: Array[Array] = [["LEVEL UP!", 46, Color(1.0, 0.86, 0.42), 0.0],
		["Level %s" % Fmt.num(level), 80, Color(1.0, 0.96, 0.78), 42.0], [hint, 26, Color(0.95, 0.97, 1.0), 134.0]]
	for row: Array in rows:
		var label: Label = GameWindow.make_label(row[0], row[1], row[2], 12 if row[1] > 40 else 7)
		if row[1] > 40:
			label.add_theme_color_override("font_outline_color", Color(0.42, 0.2, 0.04))
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.position = Vector2(0, row[3])
		label.size = Vector2(splash.size.x, row[1] + 16)
		splash.add_child(label)
	$Root.add_child(splash)
	splash.scale = Vector2(0.3, 0.3)
	splash.modulate.a = 0.0
	var pop := splash.create_tween()
	pop.tween_property(splash, "modulate:a", 1.0, 0.15)
	pop.parallel().tween_property(splash, "scale", Vector2.ONE * 1.12, 0.22) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.tween_property(splash, "scale", Vector2.ONE, 0.15)
	pop.tween_interval(level_splash_time)
	pop.tween_property(splash, "modulate:a", 0.0, 0.5)
	pop.parallel().tween_property(splash, "position:y", splash.position.y - 40.0, 0.5)
	pop.tween_callback(splash.queue_free)


func show_message(text: String, seconds: float = 2.0) -> void:
	_message.text = text
	if _message_tween != null:
		_message_tween.kill()
	_message.modulate.a = 1.0
	_message_tween = create_tween()
	_message_tween.tween_interval(seconds)
	_message_tween.tween_property(_message, "modulate:a", 0.0, 0.5)


## Who lives in this room, in the minimap's hover card (under the fold hint).
func list_people(text: String) -> void:
	($Root/Location as Control).tooltip_text = MINIMAP_HINT + ("\n\n" + text if text != "" else "")


func show_room_title(title: String, area: String) -> void:
	if title == "":
		return
	_area_label.text = area
	_room_label.text = title
	_title.text = "%s\n%s" % [title, area]
	if _title_tween != null:
		_title_tween.kill()
	_title.modulate.a = 0.0
	_title_tween = create_tween()
	_title_tween.tween_property(_title, "modulate:a", 1.0, 0.4)
	_title_tween.tween_interval(room_title_time)
	_title_tween.tween_property(_title, "modulate:a", 0.0, 0.6)


## Text for a gauge, e.g. "37 / 50".
static func gauge_text(current: int, maximum: int) -> String:
	return "%s / %s" % [Fmt.num(current), Fmt.num(maximum)]


## Text for the EXP gauge, e.g. "6 / 15  [40.0%]".
static func xp_text(xp: int, needed: int) -> String:
	var percent: float = 100.0 * xp / maxf(1.0, needed)
	return "%s / %s  [%.1f%%]" % [Fmt.num(xp), Fmt.num(needed), percent]


## The first keyboard key bound to `action`, for slot labels ("X", "Space").
static func key_name(action: StringName) -> String:
	for event: InputEvent in InputMap.action_get_events(action):
		var key: InputEventKey = event as InputEventKey
		if key == null:
			continue
		var code: Key = key.physical_keycode if key.physical_keycode != KEY_NONE else key.keycode
		return OS.get_keycode_string(code)
	return ""


func _slide(bar: TextureProgressBar, value: float, maximum: float) -> void:
	bar.max_value = maxf(1.0, maximum)
	create_tween().tween_property(bar, "value", value, gauge_slide_time)


func _on_health_changed(current: int, maximum: int) -> void:
	var before: float = _hp_bar.value
	_slide(_hp_bar, current, maximum)
	_hp_text.text = gauge_text(current, maximum)
	_update_hp_trail(before, current, maximum)
	_set_low_hp(maximum > 0 and current > 0 and current <= maximum * low_hp_fraction)


## A pale copy of the HP bar behind it: after a hit it keeps showing the HP you had, then drains,
## so you can see how much the hit took.
func _build_hp_trail() -> void:
	_hp_trail = TextureProgressBar.new()
	_hp_trail.name = "HpTrail"
	_hp_trail.position = _hp_bar.position
	_hp_trail.size = _hp_bar.size
	_hp_trail.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hp_trail.nine_patch_stretch = true
	_hp_trail.stretch_margin_left = _hp_bar.stretch_margin_left
	_hp_trail.stretch_margin_top = _hp_bar.stretch_margin_top
	_hp_trail.stretch_margin_right = _hp_bar.stretch_margin_right
	_hp_trail.stretch_margin_bottom = _hp_bar.stretch_margin_bottom
	_hp_trail.texture_under = _hp_bar.texture_under
	_hp_trail.texture_progress = _hp_bar.texture_progress
	_hp_trail.tint_progress = hp_trail_color
	_hp_trail.max_value = _hp_bar.max_value
	_hp_trail.value = _hp_bar.value
	_hp_bar.texture_under = null  # the trail draws the empty bar now
	_hp_bar.add_sibling(_hp_trail)
	_hp_bar.get_parent().move_child(_hp_trail, _hp_bar.get_index())


func _update_hp_trail(before: float, current: int, maximum: int) -> void:
	if _hp_trail_tween != null:
		_hp_trail_tween.kill()
	_hp_trail.max_value = maxf(1.0, maximum)
	if current >= before or not is_inside_tree():  # healing: the trail jumps along
		_hp_trail.value = current
		return
	_hp_trail.value = maxf(_hp_trail.value, before)
	_hp_trail_tween = create_tween()
	_hp_trail_tween.tween_interval(hp_trail_delay)
	_hp_trail_tween.tween_property(_hp_trail, "value", float(current), hp_trail_time).set_ease(Tween.EASE_IN)


## Pulses the HP bar while HP is low.
func _set_low_hp(low: bool) -> void:
	if low == (_low_hp_tween != null):
		return
	if _low_hp_tween != null:
		_low_hp_tween.kill()
		_low_hp_tween = null
	_hp_bar.self_modulate = Color.WHITE
	if low and is_inside_tree():
		_low_hp_tween = create_tween().set_loops()
		_low_hp_tween.tween_property(_hp_bar, "self_modulate", low_hp_color, low_hp_pulse_time).set_trans(Tween.TRANS_SINE)
		_low_hp_tween.tween_property(_hp_bar, "self_modulate", Color.WHITE, low_hp_pulse_time).set_trans(Tween.TRANS_SINE)


func _on_mana_changed(current: int, maximum: int) -> void:
	_slide(_mp_bar, current, maximum)
	_mp_text.text = gauge_text(current, maximum)


func _on_xp_changed(level: int, xp: int, needed: int) -> void:
	_slide(_xp_bar, xp, needed)
	_xp_text.text = xp_text(xp, needed)
	_level_label.text = str(level)


func _refresh_slots() -> void:
	# The glide slot only shows once the Archer's Kite Glide is learned.
	($Root/Slot2 as Control).visible = GameState.bonus(&"glide") > 0.0
	_glide_icon.modulate = Color.WHITE


func _on_embers_changed(amount: int) -> void:
	_embers_label.text = Fmt.num(amount)
