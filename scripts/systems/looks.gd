class_name Looks
extends RefCounted
## The hero's appearance, chosen when a character is created and changed at a mirror in town;
## GameState.look saves it as a Dictionary:
##   "head"   head shape: the hood and mask (HEADS)
##   "style"  the hood's windsock tail (STYLES)
##   "cloth"  clothing colour: 0 = the class's own colour, then CLOTH_COLORS
##   "hair"   windsock colour, "skin" mask colour, "eyes" eye colour (the keys are kept from the first Pell)
##   "marks"  painting on the mask (MARKS), "mark_color" its colour: 0 = a darker shade of the mask, then MARK_COLORS
##   "accessory" (ACCESSORIES), "pattern" on the cloak (PATTERNS), "glow" of the eyes (GLOWS)
## Saves from before these four (save version 5) get DEFAULT's values, which look just as those heroes did.
## The hero is drawn in four layers (tools/art/draw_hero.py): tail (per style, behind), body (per class),
## head (per head shape) and arm (per class: front arm, weapon, eyes and helm). The pell_tint shader
## colours the windsock (mask red), mask (green), eyes (blue) and cloth (1 - mask alpha).

const TINT_SHADER: Shader = preload("res://assets/shaders/pell_tint.gdshader")

## Head shape ids (sprite sheets hero_head_<id>) and their names on screen.
const HEADS: Dictionary[StringName, String] = {
	&"oval": "Oval", &"round": "Round", &"cowl": "Cowl", &"broad": "Broad",
}
## Windsock tail ids (sprite sheets hero_tail_<id>; the ids are the first Pell's hairstyles, for old saves)
## and their names on screen.
const STYLES: Dictionary[StringName, String] = {
	&"spiky": "Windsock", &"neat": "Short", &"ponytail": "Long", &"long": "Drooping",
}
## Each class's own clothing colour (the "cloth" 0 choice).
const CLASS_CLOTH: Dictionary[StringName, Color] = {
	&"wanderer": Color("2a2f41"), &"blade": Color("2a2f41"), &"wind": Color("22382c"),
	&"thief": Color("33273c"), &"ink": Color("282659"),
}
## Clothing colours after the class's own (choices 1..).
const CLOTH_COLORS: Array[Color] = [
	Color("2a2f41"), Color("22382c"), Color("33273c"), Color("282659"), Color("4a2028"),
	Color("1e3c44"), Color("4a3a26"), Color("3a3a40"), Color("6a6e7a"),
]
const HAIR_COLORS: Array[Color] = [
	Color("c4592c"), Color("7a4a2e"), Color("3a3440"), Color("e8c070"), Color("e6e8f0"),
	Color("e07a9a"), Color("5a9ee0"), Color("5ec4a0"), Color("9a6ad8"),
]
## Mask colours (saved as "skin").
const SKIN_COLORS: Array[Color] = [
	Color("ece7da"), Color("f6f4f0"), Color("d8d2c8"), Color("e6cfa4"), Color("c4dcd0"), Color("ecc8c8"),
]
const EYE_COLORS: Array[Color] = [
	Color("3a95a8"), Color("8a5a34"), Color("4aa05a"), Color("d09a30"), Color("8a6ad0"), Color("c04858"),
	Color("6a86a8"),
]
## Mask markings (sprite sheets hero_marks_<id>; "none" has none) and their names on screen. "kite" is the
## diamond every hero wore before markings could be chosen.
const MARKS: Dictionary[StringName, String] = {
	&"kite": "Kite", &"none": "Bare", &"stripe": "War Stripe", &"slashes": "Slashes", &"crescent": "Crescent",
	&"tears": "Tears", &"fangs": "Fangs", &"rune": "Rune",
}
## Marking colours after the mask's own shade (choices 1..).
const MARK_COLORS: Array[Color] = [
	Color("1c1c26"), Color("b0283a"), Color("e0a830"), Color("2aa0a8"), Color("f0f0f4"), Color("7a48c8"),
]
## How dark draw_hero.py paints markings, as a share of the mask grey (MARK_GREY / skin reference), so a
## chosen colour comes out as itself.
const MARK_SHADE: float = 0.42
## Accessories (sprite sheets hero_accessory_<id>; "none" has none) and their names on screen.
const ACCESSORIES: Dictionary[StringName, String] = {
	&"none": "None", &"horns": "Horns", &"feather": "Feather", &"talisman": "Talisman", &"scarf": "Scarf",
}
## Accessories that sit on the hood, so a worn hat hides them (like the class helm).
const UNDER_HAT: Array[StringName] = [&"horns", &"feather"]
## Cloak patterns and their names; each but "plain" is one channel of hero_body_<class>_pattern.png.
const PATTERNS: Dictionary[StringName, String] = {
	&"plain": "Plain", &"stripes": "Stripes", &"diamonds": "Diamonds", &"sparks": "Sparks",
}
const PATTERN_CHANNEL: Dictionary[StringName, Vector3] = {
	&"stripes": Vector3(1, 0, 0), &"diamonds": Vector3(0, 1, 0), &"sparks": Vector3(0, 0, 1),
}
## Eye glow choices: names, and the shader's eye_glow strength for each.
const GLOWS: Array[String] = ["Off", "Soft", "Bright", "Blaze"]
const GLOW_STRENGTH: Array[float] = [0.0, 0.5, 1.0, 1.6]
## The default look: what old saves and new games start with.
const DEFAULT: Dictionary = {"head": "oval", "style": "spiky", "cloth": 0, "hair": 0, "skin": 0, "eyes": 0,
	"marks": "kite", "mark_color": 0, "accessory": "none", "pattern": "plain", "glow": 0}


static func default_look() -> Dictionary:
	return DEFAULT.duplicate()


## A valid look from saved data: unknown or missing parts fall back to the default.
static func sanitize(data: Variant) -> Dictionary:
	var look: Dictionary = default_look()
	if not data is Dictionary:
		return look
	var head: StringName = StringName(str(data.get("head", DEFAULT["head"])))
	look["head"] = String(head) if HEADS.has(head) else DEFAULT["head"]
	var style: StringName = StringName(str(data.get("style", DEFAULT["style"])))
	look["style"] = String(style) if STYLES.has(style) else DEFAULT["style"]
	look["cloth"] = clampi(int(data.get("cloth", 0)), 0, CLOTH_COLORS.size())
	look["hair"] = clampi(int(data.get("hair", 0)), 0, HAIR_COLORS.size() - 1)
	look["skin"] = clampi(int(data.get("skin", 0)), 0, SKIN_COLORS.size() - 1)
	look["eyes"] = clampi(int(data.get("eyes", 0)), 0, EYE_COLORS.size() - 1)
	look["marks"] = _pick(data, "marks", MARKS)
	look["mark_color"] = clampi(int(data.get("mark_color", 0)), 0, MARK_COLORS.size())
	look["accessory"] = _pick(data, "accessory", ACCESSORIES)
	look["pattern"] = _pick(data, "pattern", PATTERNS)
	look["glow"] = clampi(int(data.get("glow", 0)), 0, GLOWS.size() - 1)
	return look


static func _pick(data: Dictionary, key: String, options: Dictionary) -> String:
	var id: StringName = StringName(str(data.get(key, DEFAULT[key])))
	return String(id) if options.has(id) else DEFAULT[key]


## A random look (for the "Random" button).
static func random_look(rng: RandomNumberGenerator) -> Dictionary:
	return {
		"head": String(HEADS.keys()[rng.randi_range(0, HEADS.size() - 1)]),
		"style": String(STYLES.keys()[rng.randi_range(0, STYLES.size() - 1)]),
		"cloth": rng.randi_range(0, CLOTH_COLORS.size()),
		"hair": rng.randi_range(0, HAIR_COLORS.size() - 1),
		"skin": rng.randi_range(0, SKIN_COLORS.size() - 1),
		"eyes": rng.randi_range(0, EYE_COLORS.size() - 1),
		"marks": String(MARKS.keys()[rng.randi_range(0, MARKS.size() - 1)]),
		"mark_color": rng.randi_range(0, MARK_COLORS.size()),
		"accessory": String(ACCESSORIES.keys()[rng.randi_range(0, ACCESSORIES.size() - 1)]),
		"pattern": String(PATTERNS.keys()[rng.randi_range(0, PATTERNS.size() - 1)]),
		"glow": rng.randi_range(0, GLOWS.size() - 1),
	}


## The clothing colour a look gives a class.
static func cloth_color(job: StringName, look: Dictionary) -> Color:
	var choice: int = int(look.get("cloth", 0))
	if choice <= 0 or choice > CLOTH_COLORS.size():
		return CLASS_CLOTH.get(job, CLASS_CLOTH[&"wanderer"])
	return CLOTH_COLORS[choice - 1]


## The swatches of the clothing row: the class's own colour first.
static func cloth_swatches(job: StringName) -> Array[Color]:
	var out: Array[Color] = [CLASS_CLOTH.get(job, CLASS_CLOTH[&"wanderer"])]
	out.append_array(CLOTH_COLORS)
	return out


## SpriteFrames of the body layer for a class (its outfit).
static func body_path(job: StringName) -> String:
	return _frames_path("hero_body_%s" % job)


## SpriteFrames of the tail layer (the hood's windsock) for a style; it is drawn behind the body.
static func tail_path(style: StringName) -> String:
	return _frames_path("hero_tail_%s" % style)


## SpriteFrames of the head layer (hood and mask) for a head shape.
static func head_path(head: StringName) -> String:
	return _frames_path("hero_head_%s" % head)


## SpriteFrames of the mask marking layer, or "" for a bare mask.
static func marks_path(marks: StringName) -> String:
	return "" if marks == &"none" or not MARKS.has(marks) else _frames_path("hero_marks_%s" % marks)


## SpriteFrames of the accessory layer, or "" for none.
static func accessory_path(accessory: StringName) -> String:
	return "" if accessory == &"none" or not ACCESSORIES.has(accessory) else _frames_path("hero_accessory_%s" % accessory)


## Whether a worn hat hides an accessory.
static func hidden_by_hat(accessory: StringName) -> bool:
	return UNDER_HAT.has(accessory)


## The colour a look paints its mask marking with (the mask's own shade for choice 0).
static func mark_color(look: Dictionary) -> Color:
	var choice: int = int(look.get("mark_color", 0))
	if choice <= 0 or choice > MARK_COLORS.size():
		return SKIN_COLORS[int(look.get("skin", 0))]
	var c: Color = MARK_COLORS[choice - 1]
	return Color(c.r / MARK_SHADE, c.g / MARK_SHADE, c.b / MARK_SHADE)


## SpriteFrames of the arm layer for a class: front arm and weapon, with the class's eyes and helm.
static func arm_path(job: StringName) -> String:
	return _frames_path("hero_arm_%s" % job)


## SpriteFrames of one of a class's other layers: "handb" (back hand), "helm" (its own helm, shown
## without a hat), "hand" (front hand, over the weapon), "weapon" and "weaponb" (its own weapon, shown
## with no weapon equipped). Empty when the class has no such layer.
static func class_layer_path(layer: String, job: StringName) -> String:
	var path: String = _frames_path("hero_%s_%s" % [layer, job])
	return path if ResourceLoader.exists(path) else ""


## The mask sheet that goes with a layer's SpriteFrames (see pell_tint.gdshader).
static func mask_path(frames_path: String) -> String:
	return frames_path.replace("_frames.tres", "_mask.png")


## The four layers for a class and look, in drawing order: [tail, body, head, arm] frames paths.
static func layer_paths(job: StringName, look: Dictionary) -> Array[String]:
	return [tail_path(StringName(look.get("style", DEFAULT["style"]))), body_path(job),
		head_path(StringName(look.get("head", DEFAULT["head"]))), arm_path(job)]


## A material that colours one layer for a class and look.
static func make_material(frames_path: String, look: Dictionary, job: StringName) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = TINT_SHADER
	material.set_shader_parameter(&"mask", load(mask_path(frames_path)))
	var pattern: String = frames_path.replace("_frames.tres", "_pattern.png")
	if ResourceLoader.exists(pattern):
		material.set_shader_parameter(&"pattern_tex", load(pattern))
		material.set_meta(&"patterned", true)
	material.set_meta(&"marks", frames_path.contains("hero_marks_"))
	apply_colors(material, look, job)
	return material


static func apply_colors(material: ShaderMaterial, look: Dictionary, job: StringName) -> void:
	material.set_shader_parameter(&"hair_color", HAIR_COLORS[int(look.get("hair", 0))])
	material.set_shader_parameter(&"skin_color", SKIN_COLORS[int(look.get("skin", 0))])
	material.set_shader_parameter(&"eye_color", EYE_COLORS[int(look.get("eyes", 0))])
	material.set_shader_parameter(&"cloth_color", cloth_color(job, look))
	if bool(material.get_meta(&"marks", false)):
		material.set_shader_parameter(&"skin_color", mark_color(look))
	var pick: Vector3 = PATTERN_CHANNEL.get(StringName(str(look.get("pattern", "plain"))), Vector3.ZERO)
	material.set_shader_parameter(&"pattern_pick", pick if bool(material.get_meta(&"patterned", false)) else Vector3.ZERO)
	material.set_shader_parameter(&"pattern_color", HAIR_COLORS[int(look.get("hair", 0))])
	material.set_shader_parameter(&"eye_glow", GLOW_STRENGTH[clampi(int(look.get("glow", 0)), 0, GLOW_STRENGTH.size() - 1)])


static func _frames_path(name: String) -> String:
	return "res://assets/sprites/%s/%s_frames.tres" % [name, name]
