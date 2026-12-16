class_name ClassWindow
extends GameWindow
## The class choice at level 10: four cards (Warrior, Archer, Thief, Mage) with what each does, its main
## stat and its skills. Choosing asks once more, because a class can't be changed later.

const PANEL: Texture2D = preload("res://assets/ui/panel.png")
const CARD_SIZE: Vector2 = Vector2(392, 650)
## Tint of each card's name.
const CLASS_COLORS: Dictionary[StringName, Color] = {
	&"blade": Color(1.0, 0.62, 0.55), &"ink": Color(0.75, 0.66, 1.0), &"wind": Color(0.6, 0.95, 0.72),
	&"thief": Color(1.0, 0.72, 0.85),
}

var _confirm: Control
var _confirm_text: Label
var _pending: StringName = &""


func _ready() -> void:
	window_title = "Choose your class"
	super._ready()
	var x: float = 30.0
	for job: StringName in Jobs.choosable():
		add_child(_make_card(job, Vector2(x, 70)))
		x += CARD_SIZE.x + 18.0
	_build_confirm()


func _make_card(job: StringName, at: Vector2) -> Control:
	var info: Dictionary = Jobs.INFO[job]
	var card := NinePatchRect.new()
	card.texture = PANEL
	card.patch_margin_left = 20
	card.patch_margin_top = 20
	card.patch_margin_right = 20
	card.patch_margin_bottom = 20
	card.position = at
	card.size = CARD_SIZE
	var name_label: Label = make_label(info["name"], 44, CLASS_COLORS[job], 8)
	name_label.position = Vector2(0, 16)
	name_label.size = Vector2(CARD_SIZE.x, 56)
	name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	card.add_child(name_label)
	var role: Label = make_label("%s  -  powered by %s" % [info["role"], String(info["main_stat"]).capitalize()],
		18, GOLD, 4)
	role.position = Vector2(0, 74)
	role.size = Vector2(CARD_SIZE.x, 30)
	role.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	card.add_child(role)
	var icons := HBoxContainer.new()
	icons.alignment = BoxContainer.ALIGNMENT_CENTER
	icons.add_theme_constant_override("separation", 10)
	icons.position = Vector2(0, 118)
	icons.size = Vector2(CARD_SIZE.x, 100)
	for skill_id: StringName in Jobs.skills_of(job):
		var skill: SkillData = SkillData.find(skill_id)
		var icon := TextureRect.new()
		icon.texture = skill.icon
		icon.custom_minimum_size = Vector2(84, 84)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.tooltip_text = "%s\n%s" % [skill.display_name, skill.description]
		icons.add_child(icon)
	card.add_child(icons)
	var names: Label = make_label("\n".join(Jobs.skills_of(job).map(
		func(id: StringName) -> String: return SkillData.find(id).display_name)), 20, Color.WHITE, 4)
	names.position = Vector2(0, 220)
	names.size = Vector2(CARD_SIZE.x, 128)
	names.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	card.add_child(names)
	var blurb: Label = make_label(info["blurb"], 18, SOFT, 0)
	blurb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	blurb.position = Vector2(26, 360)
	blurb.size = Vector2(CARD_SIZE.x - 52, 180)
	card.add_child(blurb)
	var choose: Button = make_button("Become %s %s" % [_article(info["name"]), info["name"]])
	choose.position = Vector2(50, CARD_SIZE.y - 94)
	choose.size = Vector2(CARD_SIZE.x - 100, 68)
	choose.pressed.connect(_ask.bind(job))
	card.add_child(choose)
	return card


func _build_confirm() -> void:
	_confirm = ColorRect.new()
	(_confirm as ColorRect).color = Color(0.02, 0.03, 0.08, 0.75)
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
	yes.pressed.connect(_choose)
	_confirm.add_child(yes)
	var no: Button = make_button("Not yet")
	no.position = Vector2(_confirm.size.x / 2.0 + 30, 330)
	no.size = Vector2(300, 72)
	no.pressed.connect(func() -> void: _confirm.visible = false)
	_confirm.add_child(no)


func _ask(job: StringName) -> void:
	_pending = job
	var job_name: String = Jobs.name_of(job)
	_confirm_text.text = "Become %s %s?\nYou can't change your class later." % [_article(job_name), job_name]
	_confirm.visible = true


func _choose() -> void:
	_confirm.visible = false
	if GameState.choose_job(_pending):
		Audio.play_sfx(&"ability")
		get_tree().call_group("hud", "show_message",
			"You are now %s %s! Spend skill points in the Skills window (%s)." % [
				_article(Jobs.name_of(_pending)), Jobs.name_of(_pending),
				KeyBindings.key_text(KeyBindings.primary_key(&"skills_window"))], 4.0)
		close()


static func _article(word: String) -> String:
	return "an" if word.substr(0, 1).to_lower() in ["a", "e", "i", "o", "u"] else "a"
