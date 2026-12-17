class_name JournalWindow
extends GameWindow
## Your journal (L): three tabs. Achievements (with Renown, what each pays and how far along you
## are), today's daily challenges (with the bonus chest and your streak) and the collection log
## (every creature you've defeated and every item you've found). Scrolls with the wheel or a drag.

const TAB_ON: Texture2D = preload("res://assets/ui/tab_on.png")
const TAB_OFF: Texture2D = preload("res://assets/ui/tab_off.png")
const TABS: Array[String] = ["Achievements", "Daily", "Collection"]
const DONE: Color = Color(0.6, 0.95, 0.7)
const MUTED: Color = Color(0.62, 0.64, 0.78)
const BAR_BACK: Color = Color(0.12, 0.13, 0.25)

@export_group("Layout")
## Height of one row (achievement or challenge), in 1920x1080 layout pixels.
@export var row_height: float = 104.0
## Size of a creature card in the collection.
@export var creature_size: Vector2 = Vector2(208, 196)
## Size of an item icon in the collection.
@export var item_icon_size: float = 76.0

var tab: int = 0
var _tab_row := Control.new()
var _header: Label
var _scroll := ScrollContainer.new()
var _list := VBoxContainer.new()


func _ready() -> void:
	window_title = "Journal"
	super._ready()
	_tab_row.position = Vector2(28, 66)
	add_child(_tab_row)
	_header = make_label("", 24, GOLD, 5)
	_header.position = Vector2(30, 130)
	_header.size = Vector2(size.x - 60, 64)
	_header.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_header)
	_scroll.position = Vector2(28, 200)
	_scroll.size = Vector2(size.x - 56, size.y - 224)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_scroll)
	_list.add_theme_constant_override("separation", 10)
	_list.custom_minimum_size.x = _scroll.size.x - 24
	_scroll.add_child(_list)
	GameState.progress_changed.connect(func() -> void:
		if visible:
			_refresh())


func open() -> void:
	GameState.refresh_daily()
	super.open()
	_refresh()


func show_tab(index: int) -> void:
	tab = clampi(index, 0, TABS.size() - 1)
	_scroll.scroll_vertical = 0
	_refresh()


func _refresh() -> void:
	if not is_node_ready():
		return
	for child: Node in _tab_row.get_children() + _list.get_children():
		child.get_parent().remove_child(child)
		child.queue_free()
	for i: int in TABS.size():
		_tab_row.add_child(_make_tab(i))
	match tab:
		0: _fill_achievements()
		1: _fill_daily()
		2: _fill_collection()


func _make_tab(index: int) -> Control:
	var box := NinePatchRect.new()
	box.texture = TAB_ON if index == tab else TAB_OFF
	box.patch_margin_left = 16
	box.patch_margin_right = 16
	box.patch_margin_top = 16
	box.position = Vector2(index * 330, 0)
	box.size = Vector2(320, 56)
	box.mouse_filter = Control.MOUSE_FILTER_STOP
	var label: Label = make_label(TABS[index], 26, Color.WHITE, 6)
	label.size = box.size
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	box.add_child(label)
	box.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			Audio.play_sfx(&"ui_click")
			show_tab(index))
	return box


## A row: a title, a line under it, a progress bar with "x / y" and a note on the right.
func _row(title: String, about: String, value: int, goal: int, note: String, finished: bool) -> Control:
	var row: NinePatchRect = StatsWindow.make_panel(Vector2.ZERO, Vector2(_list.custom_minimum_size.x, row_height))
	row.custom_minimum_size = row.size
	var name_label: Label = make_label(title, 28, GOLD if finished else Color.WHITE, 6)
	name_label.position = Vector2(22, 10)
	row.add_child(name_label)
	var about_label: Label = make_label(about, 20, SOFT, 0)
	about_label.position = Vector2(22, 54)
	about_label.size = Vector2(row.size.x - 720, 40)
	about_label.clip_text = true
	row.add_child(about_label)
	var bar_at := Vector2(row.size.x - 680, 26)
	var back := ColorRect.new()
	back.color = BAR_BACK
	back.position = bar_at
	back.size = Vector2(240, 22)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(back)
	var fill := ColorRect.new()
	fill.color = DONE if finished else GOLD
	fill.position = bar_at
	fill.size = Vector2(240 * clampf(float(value) / maxf(1.0, goal), 0.0, 1.0), 22)
	fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(fill)
	var count: Label = make_label("%s / %s" % [Fmt.num(mini(value, goal)), Fmt.num(goal)], 20, DONE if finished else SOFT, 4)
	count.position = bar_at + Vector2(0, 30)
	row.add_child(count)
	var note_label: Label = make_label(note, 19, DONE if finished else GOLD, 0)
	note_label.position = Vector2(row.size.x - 420, 12)
	note_label.size = Vector2(405, row_height - 20)
	note_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(note_label)
	return row


func _fill_achievements() -> void:
	var unlocked: int = GameState.progress.unlocked.size()
	var rank: int = GameState.renown_rank()
	var to_next: int = Achievements.RENOWN_STEP - unlocked % Achievements.RENOWN_STEP
	_header.text = "Renown rank %d (+%d%% damage)   -   %d of %d achievements   -   %d more for the next rank" % [
		rank, int(rank * GameState.renown_damage_percent), unlocked, Achievements.LIST.size(), to_next]
	# The ones you're closest to first, then the rest, then what you've already unlocked.
	var open_ones: Array[Array] = []
	var done_ones: Array[Array] = []
	for entry: Array in Achievements.LIST:
		(done_ones if GameState.is_unlocked(entry[0]) else open_ones).append(entry)
	open_ones.sort_custom(func(a: Array, b: Array) -> bool:
		return Achievements.fraction(a, GameState.progress_value(a[3])) > Achievements.fraction(b, GameState.progress_value(b[3])))
	for entry: Array in open_ones + done_ones:
		var finished: bool = GameState.is_unlocked(entry[0])
		var note: String = ("Unlocked %s" % GameState.progress.unlocked[entry[0]]) if finished \
			else "Reward: " + Achievements.reward_text(entry)
		_list.add_child(_row(Achievements.title(entry), Achievements.about(entry),
			GameState.progress_value(Achievements.counter(entry)), Achievements.target(entry), note, finished))


func _fill_daily() -> void:
	var p: Progress = GameState.progress
	var lines: Array[Array] = GameState.daily_lines()
	var done: int = lines.filter(func(line: Array) -> bool: return line[3]).size()
	_header.text = "Today (%s): %d of %d done.   Streak: %d day%s (best %d).   New challenges every day." % [
		p.daily_date, done, lines.size(), p.streak, "" if p.streak == 1 else "s", p.count(&"best_streak")]
	var pay: String = "+%s embers, +%d%% of a level's EXP" % [Fmt.num(Dailies.reward_embers(GameState.level)),
		int(GameState.daily_xp_share * 100)]
	for line: Array in lines:
		_list.add_child(_row(line[0], "Daily challenge", line[1], line[2], "Done!" if line[3] else pay, line[3]))
	var chest_note: String = "Opened!" if p.daily_chest else "An upgrade scroll and 5 tonics"
	_list.add_child(_row("Bonus chest", "Finish all three today. Doing it on days in a row grows your streak.",
		done, lines.size(), chest_note, p.daily_chest))


func _fill_collection() -> void:
	var p: Progress = GameState.progress
	var known: int = 0
	var total: int = 0
	for region: Array in Achievements.CREATURES:
		for kind: StringName in region[1]:
			total += 1
			known += 1 if p.kills_by_kind.has(kind) else 0
	_header.text = "Creatures: %d of %d   -   Items found: %d   -   Elites defeated: %d" % [
		known, total, p.items_found.size(), p.count(&"elites")]
	for region: Array in Achievements.CREATURES:
		_list.add_child(make_label(region[0], 26, GOLD, 5))
		var grid := HBoxContainer.new()
		grid.add_theme_constant_override("separation", 12)
		for kind: StringName in region[1]:
			grid.add_child(_creature_card(kind, int(p.kills_by_kind.get(kind, 0))))
		_list.add_child(grid)
	_list.add_child(make_label("Bosses", 26, GOLD, 5))
	for boss: Array in Achievements.BOSSES:
		var times: int = int(GameState.bosses_defeated.get(boss[0], GameState.bosses_defeated.get(String(boss[0]), 0)))
		_list.add_child(make_label("%s:  %s" % [boss[1], ("defeated %d time%s" % [times, "" if times == 1 else "s"]) if times > 0
			else "not yet defeated"], 22, DONE if times > 0 else MUTED, 0))
	_list.add_child(make_label("Items found", 26, GOLD, 5))
	var items := HFlowContainer.new()
	items.add_theme_constant_override("h_separation", 8)
	items.add_theme_constant_override("v_separation", 8)
	items.custom_minimum_size.x = _list.custom_minimum_size.x
	var ids: Array = p.items_found.keys()
	ids.sort()
	for id: Variant in ids:
		var item: ItemData = ItemData.find(StringName(str(id)))
		if item == null or item.icon == null:
			continue
		var icon := TextureRect.new()
		icon.texture = item.icon
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.custom_minimum_size = Vector2.ONE * item_icon_size
		icon.tooltip_text = "%s  (found %s)" % [item.display_name, Fmt.num(int(p.items_found[id]))]
		items.add_child(icon)
	if ids.is_empty():
		_list.add_child(make_label("Pick things up to fill this page.", 22, MUTED, 0))
	_list.add_child(items)


func _creature_card(kind: StringName, kills: int) -> Control:
	var card: NinePatchRect = StatsWindow.make_panel(Vector2.ZERO, creature_size)
	card.custom_minimum_size = creature_size
	var picture := TextureRect.new()
	picture.texture = Achievements.creature_picture(kind)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.position = Vector2(24, 12)
	picture.size = Vector2(creature_size.x - 48, 112)
	picture.modulate = Color.WHITE if kills > 0 else Color(0, 0, 0, 0.55)
	card.add_child(picture)
	var name_label: Label = make_label(String(kind).capitalize() if kills > 0 else "???", 22, Color.WHITE, 5)
	name_label.position = Vector2(0, 126)
	name_label.size = Vector2(creature_size.x, 30)
	name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	card.add_child(name_label)
	var count: Label = make_label(("Defeated: %s" % Fmt.num(kills)) if kills > 0 else "Not met yet", 18, DONE if kills > 0 else MUTED, 0)
	count.position = Vector2(0, 158)
	count.size = Vector2(creature_size.x, 26)
	count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	card.add_child(count)
	return card
