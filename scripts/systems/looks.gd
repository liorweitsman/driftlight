class_name Looks
extends RefCounted
## The hero's appearance: the hood's windsock tail (style) and the colours of the windsock, the mask
## and the eyes. The player chooses them when a new game starts and can change them at a mirror in town;
## GameState.look saves them. (The save keys "hair", "skin" and "eyes" are kept from the first Pell.)
## The hero is drawn in three layers (tools/art/draw_hero.py): body (per class), tail (per style, drawn
## behind the body) and front arm with the weapon (per class). The pell_tint shader colours windsock
## (its hair channel), mask (skin channel) and eyes.

const TINT_SHADER: Shader = preload("res://assets/shaders/pell_tint.gdshader")

## Windsock tail ids (sprite sheets hero_tail_<id>; the ids are the first Pell's hairstyles, for old saves)
## and their names on screen.
const STYLES: Dictionary[StringName, String] = {
	&"spiky": "Windsock", &"neat": "Short", &"ponytail": "Long", &"long": "Drooping",
}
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
const DEFAULT: Dictionary = {"style": "spiky", "hair": 0, "skin": 0, "eyes": 0}


static func default_look() -> Dictionary:
	return DEFAULT.duplicate()


## A valid look from saved data: unknown or missing parts fall back to the first Pell's.
static func sanitize(data: Variant) -> Dictionary:
	var look: Dictionary = default_look()
	if not data is Dictionary:
		return look
	var style: StringName = StringName(str(data.get("style", DEFAULT["style"])))
	look["style"] = String(style) if STYLES.has(style) else DEFAULT["style"]
	look["hair"] = clampi(int(data.get("hair", 0)), 0, HAIR_COLORS.size() - 1)
	look["skin"] = clampi(int(data.get("skin", 0)), 0, SKIN_COLORS.size() - 1)
	look["eyes"] = clampi(int(data.get("eyes", 0)), 0, EYE_COLORS.size() - 1)
	return look


## A random look (for the "Random" button).
static func random_look(rng: RandomNumberGenerator) -> Dictionary:
	return {
		"style": String(STYLES.keys()[rng.randi_range(0, STYLES.size() - 1)]),
		"hair": rng.randi_range(0, HAIR_COLORS.size() - 1),
		"skin": rng.randi_range(0, SKIN_COLORS.size() - 1),
		"eyes": rng.randi_range(0, EYE_COLORS.size() - 1),
	}


## SpriteFrames of the body layer for a class (its outfit, hood and mask).
static func body_path(job: StringName) -> String:
	return _frames_path("hero_body_%s" % job)


## SpriteFrames of the tail layer (the hood's windsock) for a style; it is drawn behind the body.
static func head_path(style: StringName) -> String:
	return _frames_path("hero_tail_%s" % style)


## SpriteFrames of the front arm and weapon for a class.
static func arm_path(job: StringName) -> String:
	return _frames_path("hero_arm_%s" % job)


## The mask sheet that goes with a layer's SpriteFrames (see pell_tint.gdshader).
static func mask_path(frames_path: String) -> String:
	return frames_path.replace("_frames.tres", "_mask.png")


## The three layers, back to front, for a class and look: [frames path, ...].
static func layer_paths(job: StringName, look: Dictionary) -> Array[String]:
	return [body_path(job), head_path(StringName(look.get("style", DEFAULT["style"]))), arm_path(job)]


## A material that colours one layer for a look.
static func make_material(frames_path: String, look: Dictionary) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = TINT_SHADER
	material.set_shader_parameter(&"mask", load(mask_path(frames_path)))
	apply_colors(material, look)
	return material


static func apply_colors(material: ShaderMaterial, look: Dictionary) -> void:
	material.set_shader_parameter(&"hair_color", HAIR_COLORS[int(look.get("hair", 0))])
	material.set_shader_parameter(&"skin_color", SKIN_COLORS[int(look.get("skin", 0))])
	material.set_shader_parameter(&"eye_color", EYE_COLORS[int(look.get("eyes", 0))])


## Fills three stacked TextureRects (body, tail, arm) with one frame of the hero, for portraits.
## The tail's rect is moved behind the body's.
static func dress_portrait(rects: Array[TextureRect], job: StringName, look: Dictionary,
		animation: StringName = &"idle", frame: int = 0) -> void:
	var paths: Array[String] = layer_paths(job, look)
	if rects.size() > 1 and rects[0].get_parent() != null and rects[1].get_parent() == rects[0].get_parent() \
			and rects[1].get_index() > rects[0].get_index():
		rects[0].get_parent().move_child(rects[1], rects[0].get_index())
	for i: int in mini(rects.size(), paths.size()):
		var frames: SpriteFrames = load(paths[i]) as SpriteFrames
		rects[i].texture = frames.get_frame_texture(animation, frame) if frames != null else null
		rects[i].material = make_material(paths[i], look)


static func _frames_path(name: String) -> String:
	return "res://assets/sprites/%s/%s_frames.tres" % [name, name]
