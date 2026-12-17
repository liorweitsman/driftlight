class_name ItemTooltip
extends PanelContainer
## The card that pops up while the mouse rests on an item (bag, equipment, quick bar, shop, a drop
## on the ground): name in its rarity colour, rarity and type, what it needs (level, class; red when
## the hero doesn't meet it), every stat and bonus (with the roll and scroll upgrades), and, for gear
## and stars, how it compares with what is worn now (green gains, red losses).
## ItemHover shows it; `rows()` and `compare_rows()` hold the text so tests can check it.

const THEME: Theme = preload("res://assets/ui/hud_theme.tres")
## Width of the card's text (layout pixels).
const WIDTH: float = 470.0
## Font size of plain text tips (layout pixels).
const TEXT_SIZE: int = 22
const WHITE: Color = Color(1, 0.98, 0.93)
const SOFT: Color = Color(0.78, 0.8, 0.92)
const DIM: Color = Color(0.62, 0.65, 0.8)
const GOLD: Color = Color(1.0, 0.84, 0.45)
const GAIN: Color = Color(0.45, 0.95, 0.5)
const LOSS: Color = Color(1.0, 0.45, 0.42)
const ROLL: Color = Color(0.55, 0.85, 1.0)

var _box := VBoxContainer.new()


func _init() -> void:
	theme = THEME
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_stylebox_override("panel", card_style())
	_box.add_theme_constant_override("separation", 2)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_box)


## A solid dark card with a gold rim, so busy windows and scenery don't show through. Cards for
## rare, epic and legendary pieces (`tier`, an ItemData.Rarity) take the tier's colour on the rim and a glow.
static func card_style(tier: int = 0) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.07, 0.08, 0.17, 0.96)
	style.border_color = Color(0.85, 0.68, 0.32)
	style.set_border_width_all(3)
	style.set_corner_radius_all(14)
	style.set_content_margin_all(16)
	style.shadow_color = Color(0, 0, 0, 0.45)
	style.shadow_size = 10
	if tier >= ItemData.Rarity.RARE:
		style.border_color = ItemData.RARITY_COLORS[tier]
		style.shadow_color = Color(ItemData.RARITY_COLORS[tier], 0.35)
		style.set_border_width_all(4)
	return style


## A plain text tip (a stat, a skill, a button), wrapped at WIDTH, the box no wider than the text.
func show_text(text: String) -> void:
	_clear()
	var label: Label = _label(text, TEXT_SIZE, WHITE)
	var font: Font = THEME.default_font
	var widest: float = 0.0
	for line: String in text.split("\n"):
		widest = maxf(widest, font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, TEXT_SIZE).x)
	label.custom_minimum_size.x = minf(WIDTH, ceilf(widest) + 4.0)
	_box.add_child(label)
	reset_size()


func _clear() -> void:
	add_theme_stylebox_override("panel", card_style())
	for child: Node in _box.get_children():
		_box.remove_child(child)
		child.queue_free()
	size = Vector2.ZERO


## Fills the card for one item. `tip` is what ItemHover got from the hovered thing:
## {"item": ItemData, "bonus": {}, "extra": {}, "count": int, "worn": bool}.
func show_item(tip: Dictionary) -> void:
	_clear()
	var item: ItemData = tip.get("item") as ItemData
	if item == null:
		return
	var bonus: Dictionary = tip.get("bonus", {})
	var extra: Dictionary = tip.get("extra", {})
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 12)
	header.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var icon := TextureRect.new()
	icon.texture = item.icon
	icon.custom_minimum_size = Vector2(64, 64)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	header.add_child(icon)
	var shown: int = item.tier(bonus)
	var name_label: Label = _label(item.shown_name(bonus, extra), 26, ItemData.RARITY_COLORS[shown])
	add_theme_stylebox_override("panel", card_style(shown))
	name_label.custom_minimum_size.x = WIDTH - 76.0
	name_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	header.add_child(name_label)
	_box.add_child(header)
	for row: Array in rows(item, bonus, extra, GameState.level, GameState.job, int(tip.get("count", 1)), bool(tip.get("worn", false))):
		_add_row(row)
	if not bool(tip.get("worn", false)):
		var against: Dictionary = worn_against(item)
		var compare: Array[Array] = compare_rows(item, bonus, extra, against.get("item") as ItemData,
			against.get("bonus", {}), against.get("extra", {}))
		for row: Array in compare:
			_add_row(row)
	reset_size()


## The card's lines after the name: [text, colour, font size]. Pure, so tests can read them.
static func rows(item: ItemData, bonus: Dictionary, extra: Dictionary, level: int, job: StringName,
		count: int = 1, worn: bool = false) -> Array[Array]:
	var out: Array[Array] = []
	out.append([type_line(item), DIM, 20])
	var shown: int = item.tier(bonus)
	if shown > item.rarity:
		out.append(["Shines %s: a %s roll" % [ItemData.RARITY_NAMES[shown], GearRolls.get_default().quality_name(item, bonus)],
			ItemData.RARITY_COLORS[shown], 20])
	if worn:
		out.append(["Equipped", GOLD, 20])
	if item.is_gear() or item.is_star():
		out.append(["Requires level %d" % item.required_level, LOSS if level < item.required_level else SOFT, 20])
		var classes: String = "Any class" if item.jobs.is_empty() else " / ".join(item.jobs.map(func(j: StringName) -> String: return Jobs.name_of(j)))
		var class_ok: bool = item.jobs.is_empty() or job in item.jobs
		out.append(["Class: " + classes, SOFT if class_ok else LOSS, 20])
	if item.is_gear():
		out.append(["", SOFT, 8])
		var changes: Dictionary = ItemData.add_bonuses(bonus, extra.get("scroll", {}))
		for entry: Array in ItemData.BONUS_FIELDS:
			var value: int = item.gear_value(entry[0], changes)
			if value == 0:
				continue
			var text: String = "%s: %s" % [entry[1], ("+" if value > 0 and _is_plus(entry[0]) else "") + Fmt.num(value)]
			var rolled: int = int(bonus.get(entry[0], 0))
			var scrolled: int = int(extra.get("scroll", {}).get(entry[0], 0))
			var notes: Array[String] = []
			if rolled != 0:
				notes.append("%s roll" % _signed(rolled))
			if scrolled != 0:
				notes.append("%s scrolls" % _signed(scrolled))
			if not notes.is_empty():
				text += "   (%s)" % ", ".join(notes)
			out.append([text, ROLL if rolled > 0 or scrolled > 0 else (LOSS if rolled < 0 else WHITE), 22])
		var used: int = int(extra.get("used", 0))
		if used > 0:
			var gains: Array[String] = []
			for entry: Array in ItemData.BONUS_FIELDS:
				var added: int = int(extra.get("scroll", {}).get(entry[0], 0))
				if added != 0:
					gains.append("%s %s" % [entry[1], _signed(added)])
			out.append(["Scrolls: %d of %d worked%s" % [int(extra.get("wins", 0)), used,
				(": " + ", ".join(gains)) if not gains.is_empty() else ""], ROLL, 19])
		if item.upgrade_slots > 0:
			out.append(["Upgrades left: %d of %d" % [Upgrades.slots_left(item, extra), item.upgrade_slots], DIM, 19,
				{"pips": [used, int(extra.get("wins", 0)), item.upgrade_slots]}])
	elif item.is_star():
		out.append(["", SOFT, 8])
		out.append(["Star attack: +%s" % Fmt.num(item.throw_attack), WHITE, 22])
		if item.element != &"":
			out.append(["Element: " + ItemData.element_name(item.element), WHITE, 22])
	elif item.is_scroll():
		out.append(["", SOFT, 8])
		out.append(["For: %s   Success: %d%%" % [ItemData.SLOT_NAMES[item.scroll_for], item.scroll_chance], WHITE, 22])
		var gains: Array[String] = []
		for entry: Array in ItemData.BONUS_FIELDS:
			var value: int = int(item.get(entry[0]))
			if value != 0:
				gains.append("%s %s" % [entry[1], _signed(value)])
		if not gains.is_empty():
			out.append(["On success: " + ", ".join(gains), GAIN, 20])
		out.append(["Drag it onto %s to read it." % ItemData.SLOT_NAMES[item.scroll_for].to_lower(), DIM, 18])
	if item.heal_hp > 0:
		out.append(["Restores %s HP" % Fmt.num(item.heal_hp), WHITE, 22])
	if item.heal_mp > 0:
		out.append(["Restores %s MP" % Fmt.num(item.heal_mp), WHITE, 22])
	if count > 1:
		out.append(["You have %s" % Fmt.num(count), SOFT, 19])
	if item.description != "":
		out.append(["", SOFT, 6])
		out.append([item.description, DIM, 19])
	if item.price > 0:
		out.append(["Sells for %s embers" % Fmt.num(item.price), GOLD, 18])
	return out


## "Rare Weapon", "Uncommon Throwing star", "Use item", "Upgrade scroll", "Etc item".
static func type_line(item: ItemData) -> String:
	var rarity: String = ItemData.RARITY_NAMES[item.rarity]
	if item.is_gear():
		return "%s %s" % [rarity, ItemData.SLOT_NAMES[item.slot]]
	if item.is_star():
		return "%s Throwing star" % rarity
	if item.is_scroll():
		return "%s Upgrade scroll" % rarity
	return "%s %s item" % [rarity, ItemData.kind_name(item.kind)]


## What the hovered item is measured against: the gear worn in its slot, or the star chosen for
## throwing. {} when there is nothing to compare.
static func worn_against(item: ItemData) -> Dictionary:
	if item.is_gear():
		var worn_id: StringName = GameState.equipped.get(item.slot, &"")
		return {"item": ItemData.find(worn_id), "bonus": GameState.worn_bonus(item.slot),
			"extra": GameState.worn_extra(item.slot)}
	if item.is_star():
		var star: ItemData = GameState.current_star()
		return {"item": star} if star != null and star != item else {}
	return {}


## Lines comparing an item with the one worn now: a heading, then each stat that changes
## ("Attack +4" green, "Defense -2" red). Empty for items that aren't worn or thrown.
static func compare_rows(item: ItemData, bonus: Dictionary, extra: Dictionary, worn: ItemData,
		worn_bonus: Dictionary = {}, worn_extra: Dictionary = {}) -> Array[Array]:
	var out: Array[Array] = []
	if not item.is_gear() and not item.is_star():
		return out
	out.append(["", SOFT, 8])
	if item.is_star():
		if worn == null:
			return []
		out.append(["Compared with %s:" % worn.display_name, GOLD, 20])
		var change: int = item.throw_attack - worn.throw_attack
		out.append(["Star attack %s" % _signed(change), _change_color(change), 22,
			{"arrow": signi(change), "from": worn.throw_attack, "to": item.throw_attack}] if change != 0 else ["Same star attack", SOFT, 20])
		return out
	if worn == null:
		out.append(["Nothing worn in this slot: every stat is a gain.", GOLD, 20])
		return out
	out.append(["Compared with your %s:" % worn.shown_name(worn_bonus, worn_extra), GOLD, 20])
	var mine: Dictionary = ItemData.add_bonuses(bonus, extra.get("scroll", {}))
	var theirs: Dictionary = ItemData.add_bonuses(worn_bonus, worn_extra.get("scroll", {}))
	var any: bool = false
	for entry: Array in ItemData.BONUS_FIELDS:
		var now: int = worn.gear_value(entry[0], theirs)
		var then: int = item.gear_value(entry[0], mine)
		var change: int = then - now
		if change != 0:
			out.append(["%s %s" % [entry[1], _signed(change)], _change_color(change), 22,
				{"arrow": signi(change), "from": now, "to": then}])
			any = true
	if not any:
		out.append(["The same stats", SOFT, 20])
	return out


static func _is_plus(field: StringName) -> bool:
	return field != &"attack" and field != &"defense"


static func _signed(value: int) -> String:
	return ("+" if value > 0 else "-") + Fmt.num(absi(value))


static func _change_color(change: int) -> Color:
	return GAIN if change > 0 else LOSS


func _add_row(row: Array) -> void:
	var label: Label = _label(row[0], int(row[2]), row[1])
	var marks: Dictionary = row[3] if row.size() > 3 else {}
	if marks.has("arrow"):
		# A drawn arrow (green up, red down), the change, then "now -> with this" in grey.
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 8)
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		line.add_child(ChangeArrow.make(int(marks["arrow"]), int(row[2])))
		label.custom_minimum_size.x = 0
		label.autowrap_mode = TextServer.AUTOWRAP_OFF
		line.add_child(label)
		line.add_child(_label("(%s -> %s)" % [Fmt.num(int(marks["from"])), Fmt.num(int(marks["to"]))], int(row[2]) - 4, DIM))
		(line.get_child(2) as Label).custom_minimum_size.x = 0
		(line.get_child(2) as Label).autowrap_mode = TextServer.AUTOWRAP_OFF
		line.get_child(2).size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_box.add_child(line)
		return
	if marks.has("pips"):
		_box.add_child(label)
		_box.add_child(UpgradePips.make(marks["pips"][0], marks["pips"][1], marks["pips"][2]))
		return
	if row[0] == "":
		label.custom_minimum_size.y = float(row[2])
		label.add_theme_font_size_override("font_size", 4)
	_box.add_child(label)


func _label(text: String, font_size: int, color: Color) -> Label:
	var label: Label = GameWindow.make_label(text, font_size, color, 6)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.custom_minimum_size.x = WIDTH
	return label



## A small drawn triangle: up in green for a gain, down in red for a loss (the web font has no arrows).
class ChangeArrow extends Control:
	var up: bool = true

	static func make(direction: int, font_size: int) -> ChangeArrow:
		var arrow := ChangeArrow.new()
		arrow.up = direction > 0
		arrow.custom_minimum_size = Vector2(font_size * 0.8, font_size * 1.1)
		arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
		return arrow

	func _draw() -> void:
		var w: float = size.x
		var h: float = minf(size.y, w)
		var top: float = (size.y - h) / 2.0
		var points: PackedVector2Array = PackedVector2Array([Vector2(w / 2.0, top), Vector2(w, top + h), Vector2(0, top + h)]) if up \
			else PackedVector2Array([Vector2(0, top), Vector2(w, top), Vector2(w / 2.0, top + h)])
		var outline: PackedVector2Array = points.duplicate()
		outline.append(points[0])
		draw_colored_polygon(points, GAIN if up else LOSS)
		draw_polyline(outline, Color(0.05, 0.04, 0.1), 2.0, true)


## A row of little gems, one per upgrade slot: gold for a scroll that worked, dark red for one that
## failed (the slot is used up either way), hollow for one still free.
class UpgradePips extends Control:
	var used: int = 0
	var wins: int = 0
	var total: int = 0

	static func make(used_slots: int, worked: int, slots: int) -> UpgradePips:
		var pips := UpgradePips.new()
		pips.used = used_slots
		pips.wins = worked
		pips.total = slots
		pips.custom_minimum_size = Vector2(WIDTH, 20)
		pips.mouse_filter = Control.MOUSE_FILTER_IGNORE
		return pips

	func _draw() -> void:
		var step: float = minf(26.0, WIDTH / maxf(total, 1))
		for i: int in total:
			var at := Vector2(10 + i * step, 10)
			var gem := PackedVector2Array([at + Vector2(0, -8), at + Vector2(7, 0), at + Vector2(0, 8), at + Vector2(-7, 0)])
			var fill: Color = GOLD if i < wins else (Color(0.55, 0.16, 0.18) if i < used else Color(0.14, 0.13, 0.26))
			draw_colored_polygon(gem, fill)
			var rim: PackedVector2Array = gem.duplicate()
			rim.append(gem[0])
			draw_polyline(rim, Color(1, 1, 1, 0.55) if i >= used else Color(0.05, 0.04, 0.1), 1.5, true)
