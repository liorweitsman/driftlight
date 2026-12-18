extends GutTest
## Every kind of creature (and every boss) has its own hit sound, made from what it's made of
## (tools/audio/make_sfx.py HIT_RECIPES), and a defeat sound that exists.

const ENEMY_DIR: String = "res://scenes/enemies/"


func _creatures() -> Array[Enemy]:
	var found: Array[Enemy] = []
	for file: String in DirAccess.get_files_at(ENEMY_DIR):
		file = file.trim_suffix(".remap")
		if not file.ends_with(".tscn"):
			continue
		var node: Node = (load(ENEMY_DIR + file) as PackedScene).instantiate()
		if node is Enemy and (node as Enemy).kind_id != &"":
			found.append(autofree(node))
		else:
			node.free()
	return found


func test_every_creature_has_its_own_hit_sound() -> void:
	var creatures: Array[Enemy] = _creatures()
	assert_gte(creatures.size(), 25, "18 field creatures and 7 bosses")
	var by_sound: Dictionary = {}
	for creature: Enemy in creatures:
		var sound: StringName = creature.hit_sound_name()
		assert_eq(String(sound), "hit_" + String(creature.kind_id), "%s has its own hit sound" % creature.kind_id)
		var path: String = Audio.SFX_DIR + String(sound) + ".ogg"
		assert_true(ResourceLoader.exists(path), path)
		var md5: String = FileAccess.get_md5(path)
		assert_false(by_sound.has(md5), "%s sounds the same as %s" % [creature.kind_id, by_sound.get(md5, "")])
		by_sound[md5] = creature.kind_id


func test_every_defeat_sound_exists() -> void:
	for creature: Enemy in _creatures():
		assert_true(ResourceLoader.exists(Audio.SFX_DIR + String(creature.death_sound) + ".ogg"),
			"%s: %s" % [creature.kind_id, creature.death_sound])
	for sound: String in ["ember", "pickup", "hush_die", "defeat_air"]:
		assert_true(ResourceLoader.exists(Audio.SFX_DIR + sound + ".ogg"), sound)


func test_a_kind_without_its_own_sound_uses_the_plain_hit() -> void:
	var creature: Enemy = autofree(Enemy.new())
	creature.kind_id = &"no_such_creature"
	assert_eq(creature.hit_sound_name(), &"hit")
	creature.hit_sound = &"hit_hush"
	assert_eq(creature.hit_sound_name(), &"hit_hush", "an explicit sound wins")
