class_name Looks
extends RefCounted
## The hero's appearance, chosen when a character is created and changed at a mirror in town;
## GameState.look saves it as a Dictionary:
##   "head"   head shape: the hood and mask (HEADS)
##   "style"  the hood's windsock tail (STYLES)
##   "cloth"  clothing colour: 0 = the class's own colour, then CLOTH_COLORS
##   "hair"   windsock colour, "skin" mask colour, "eyes" eye colour (the keys are kept from the first Pell)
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
## The default look: what old saves and new games start with.
const DEFAULT: Dictionary = {"head": "oval", "style": "spiky", "cloth": 0, "hair": 0, "skin": 0, "eyes": 0}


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
	return look


## A random look (for the "Random" button).
static func random_look(rng: RandomNumberGenerator) -> Dictionary:
	return {
		"head": String(HEADS.keys()[rng.randi_range(0, HEADS.size() - 1)]),
		"style": String(STYLES.keys()[rng.randi_range(0, STYLES.size() - 1)]),
		"cloth": rng.randi_range(0, CLOTH_COLORS.size()),
		"hair": rng.randi_range(0, HAIR_COLORS.size() - 1),
		"skin": rng.randi_range(0, SKIN_COLORS.size() - 1),
		"eyes": rng.randi_range(0, EYE_COLORS.size() - 1),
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


## SpriteFrames of the arm layer for a class: front arm and weapon, with the class's eyes and helm.
static func arm_path(job: StringName) -> String:
	return _frames_path("hero_arm_%s" % job)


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
	apply_colors(material, look, job)
	return material


static func apply_colors(material: ShaderMaterial, look: Dictionary, job: StringName) -> void:
	material.set_shader_parameter(&"hair_color", HAIR_COLORS[int(look.get("hair", 0))])
	material.set_shader_parameter(&"skin_color", SKIN_COLORS[int(look.get("skin", 0))])
	material.set_shader_parameter(&"eye_color", EYE_COLORS[int(look.get("eyes", 0))])
	material.set_shader_parameter(&"cloth_color", cloth_color(job, look))


## Fills four stacked TextureRects (tail, body, head, arm, back to front) with one frame of the hero,
## for portraits.
static func dress_portrait(rects: Array[TextureRect], job: StringName, look: Dictionary,
		animation: StringName = &"idle", frame: int = 0) -> void:
	var paths: Array[String] = layer_paths(job, look)
	for i: int in mini(rects.size(), paths.size()):
		var frames: SpriteFrames = load(paths[i]) as SpriteFrames
		rects[i].texture = frames.get_frame_texture(animation, frame) if frames != null else null
		rects[i].material = make_material(paths[i], look, job)


## Makes four stacked TextureRects for a portrait inside `parent`, filling `rect`.
static func make_portrait(parent: Control, rect: Rect2) -> Array[TextureRect]:
	var out: Array[TextureRect] = []
	for i: int in 4:
		var layer := TextureRect.new()
		layer.position = rect.position
		layer.size = rect.size
		layer.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		layer.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
		parent.add_child(layer)
		out.append(layer)
	return out


static func _frames_path(name: String) -> String:
	return "res://assets/sprites/%s/%s_frames.tres" % [name, name]
