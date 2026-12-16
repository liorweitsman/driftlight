class_name PathWindow
extends GameWindow
## The 2nd-job choice at Jobs.PATH_LEVEL (after Corran's trial): two cards, one per path of your class,
## each with its role, its three new skills and what it is like. Choosing asks once more, because a
## path can't be changed later. Your class's own skills stay.

const PANEL: Texture2D = preload("res://assets/ui/panel.png")
const CARD_SIZE: Vector2 = Vector2(806, 650)

var _cards := Control.new()
var _confirm: Control
var _confirm_text: Label
var _pending: StringName = &""


func _ready() -> void:
	window_title = "Choose your path"
	super._ready()
	add_child(_cards)
	_build_confirm()
	_refresh()


func open() -> void:
	_refresh()
	super.open()


func _refresh() -> void:
	if not is_node_ready():
		return
	for child: Node in _cards.get_children():
		_cards.remove_child(child)
		child.queue_free()
	var x: float = 30.0
	for path: StringName in Jobs.paths_of(GameState.job):
		_cards.add_child(_make_card(path, Vector2(x, 70)))
		x += CARD_SIZE.x + 28.0


func _make_card(path: StringName, at: Vector2) -> Control:
	var info: Dictionary = Jobs.PATHS[path]
	var colour: Color = ClassWindow.CLASS_COLORS.get(info["job"], GOLD)
	var card := NinePatchRect.new()
	card.name = String(path)
	card.texture = PANEL
	card.patch_margin_left = 20
	card.patch_margin_top = 20
	card.patch_margin_right = 20
	card.patch_margin_bottom = 20
	card.position = at
	card.size = CARD_SIZE
	var name_label: Label = make_label(info["name"], 50, colour, 8)
	name_label.position = Vector2(0, 16)
	name_label.size = Vector2(CARD_SIZE.x, 62)
	name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	card.add_child(name_label)
	var role: Label = make_label("%s  -  2nd job of the %s" % [info["role"], Jobs.name_of(info["job"])], 22, GOLD, 4)
	role.position = Vector2(0, 80)
	role.size = Vector2(CARD_SIZE.x, 34)
	role.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	card.add_child(role)
	var y: float = 130.0
	for skill_id: StringName in Jobs.skills_of_path(path):
		var skill: SkillData = SkillData.find(skill_id)
		var icon := TextureRect.new()
		icon.texture = skill.icon
		icon.position = Vector2(36, y)
		icon.size = Vector2(88, 88)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.tooltip_text = SkillsWindow.skill_tooltip(skill, 0)
		card.add_child(icon)
		var title: Label = make_label("%s  (%s)" % [skill.display_name,
			SkillsWindow.KIND_NAMES[skill.kind].get_slice(" - ", 0)], 26, Color.WHITE, 5)
		title.position = Vector2(140, y)
		card.add_child(title)
		var about: Label = make_label(skill.description, 19, SOFT, 0)
		about.position = Vector2(140, y + 36)
		about.size = Vector2(CARD_SIZE.x - 176, 56)
		about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		card.add_child(about)
		y += 100.0
	var blurb: Label = make_label(info["blurb"], 21, Color.WHITE, 0)
	blurb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	blurb.position = Vector2(36, y + 8)
	blurb.size = Vector2(CARD_SIZE.x - 72, 90)
	card.add_child(blurb)
	var choose: Button = make_button("Walk the %s path" % info["name"])
	choose.name = "Choose"
	choose.position = Vector2(180, CARD_SIZE.y - 94)
	choose.size = Vector2(CARD_SIZE.x - 360, 68)
	choose.pressed.connect(ask.bind(path))
	card.add_child(choose)
	return card


func _build_confirm() -> void:
	_confirm = ColorRect.new()
	(_confirm as ColorRect).color = Color(0.02, 0.03, 0.08, 0.8)
	_confirm.position = Vector2(12, 56)
	_confirm.size = size - Vector2(24, 68)
	_confirm.visible = false
	add_child(_confirm)
	_confirm_text = make_label("", 34, Color.WHITE, 8)
	_confirm_text.position = Vector2(0, 170)
	_confirm_text.size = Vector2(_confirm.size.x, 120)
	_confirm_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_confirm.add_child(_confirm_text)
	var yes: Button = make_button("Yes, I'm sure")
	yes.position = Vector2(_confirm.size.x / 2.0 - 330, 330)
	yes.size = Vector2(300, 72)
	yes.pressed.connect(choose)
	_confirm.add_child(yes)
	var no: Button = make_button("Not yet")
	no.position = Vector2(_confirm.size.x / 2.0 + 30, 330)
	no.size = Vector2(300, 72)
	no.pressed.connect(func() -> void: _confirm.visible = false)
	_confirm.add_child(no)


## Asks "are you sure?" before taking `path`.
func ask(path: StringName) -> void:
	_pending = path
	_confirm_text.text = "Walk the %s path?\nYou can't change your path later." % Jobs.path_name(path)
	_confirm.visible = true


## Takes the path asked about.
func choose() -> void:
	_confirm.visible = false
	if GameState.choose_path(_pending):
		Audio.play_sfx(&"ability")
		get_tree().call_group("hud", "show_message",
			"You walk the %s path! Its skills are on the Skills window's 2nd tab (%s)." % [
				Jobs.path_name(_pending), KeyBindings.key_text(KeyBindings.primary_key(&"skills_window"))], 4.0)
		close()
