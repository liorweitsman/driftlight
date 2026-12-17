class_name Sway
extends RefCounted
## Gives plants the sway shader (assets/shaders/sway.gdshader): decor pieces in rooms (Room._add_piece)
## and the backdrops' foliage strips (BackdropLife). Rocks, crystals, posts and the like stay still.

const SHADER: Shader = preload("res://assets/shaders/sway.gdshader")
## Words in a decor picture's file name that mean it's a plant and may sway.
const PLANT_WORDS: Array[String] = ["bush", "fern", "tuft", "tree", "vine", "pine", "palm", "banana", "plant", "grass"]

static var _standing: ShaderMaterial = null
static var _hanging: ShaderMaterial = null


## True if the decor picture `texture` is a plant (by its file name).
static func wanted(texture: Texture2D) -> bool:
	if texture == null:
		return false
	var file: String = texture.resource_path.get_file().to_lower()
	for word: String in PLANT_WORDS:
		if word in file:
			return true
	return false


## The shared material for single decor pieces: rooted at the bottom, or (hanging) at the top.
static func piece_material(hanging: bool) -> ShaderMaterial:
	if hanging:
		if _hanging == null:
			_hanging = _make(5.0, 0.3, true)
		return _hanging
	if _standing == null:
		_standing = _make(4.0, 0.35, false)
	return _standing


## A material for a backdrop strip that repeats side by side.
static func strip_material(amplitude: float, speed: float, waves: float) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter(&"amplitude", amplitude)
	material.set_shader_parameter(&"speed", speed)
	material.set_shader_parameter(&"waves", waves)
	material.set_shader_parameter(&"wrap", true)
	return material


static func _make(amplitude: float, speed: float, hanging: bool) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter(&"amplitude", amplitude)
	material.set_shader_parameter(&"speed", speed)
	material.set_shader_parameter(&"anchor_top", hanging)
	material.set_shader_parameter(&"phase_from_world", true)
	return material
