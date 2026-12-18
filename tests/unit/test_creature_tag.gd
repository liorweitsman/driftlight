extends GutTest
## A creature you hit shows its name and a health bar above its head; bosses keep the HUD's bar instead.


func test_hit_creature_shows_name_and_health() -> void:
	var creature: Enemy = (load("res://scenes/enemies/hush.tscn") as PackedScene).instantiate()
	add_child_autofree(creature)
	assert_null(creature.get_node_or_null("CreatureTag"), "no tag before a fight")
	var blow := Hitbox.new()
	blow.damage = 1
	add_child_autofree(blow)
	creature._on_hurt(blow)
	var tag: CreatureTag = creature.get_node_or_null("CreatureTag") as CreatureTag
	assert_not_null(tag, "a hit shows the tag")
	assert_lt(tag.position.y, -8.0, "above the head")
	assert_true(tag._label.text.length() > 0, "with its name")
	assert_almost_eq(CreatureTag.health_fraction(15, 60), 0.25, 0.001)
	assert_eq(CreatureTag.health_fraction(-5, 60), 0.0)


func test_tag_shows_the_creature_level() -> void:
	var creature: Enemy = (load("res://scenes/enemies/mossling.tscn") as PackedScene).instantiate()
	add_child_autofree(creature)
	var blow := Hitbox.new()
	blow.damage = 1
	add_child_autofree(blow)
	creature._on_hurt(blow)
	var tag: CreatureTag = creature.get_node("CreatureTag") as CreatureTag
	assert_eq(tag._level_label.text, "Lv. %d" % creature.level, "the level shows")
	assert_true(tag._level_label.visible)
	assert_lt(tag._level_label.position.x, tag._label.position.x, "before the name")
	assert_almost_eq(tag._level_label.position.y, tag._label.position.y, 0.01, "on the same line")
	tag.set_title("Mossling", false, 0, 1)
	assert_false(tag._level_label.visible, "no level, no label")


func test_level_colour_follows_the_gap() -> void:
	var tag := CreatureTag.new()
	add_child_autofree(tag)
	assert_eq(tag.level_color(20, 20), tag.level_even_color)
	assert_eq(tag.level_color(23, 20), tag.level_high_color)
	assert_eq(tag.level_color(30, 20), tag.level_danger_color)
	assert_eq(tag.level_color(5, 20), tag.level_low_color)
	assert_eq(Enemy.level_text(0), "")
	assert_eq(Enemy.level_text(12), "Lv. 12")


func test_every_creature_has_a_level() -> void:
	var dir: DirAccess = DirAccess.open("res://scenes/enemies")
	var checked: int = 0
	for file: String in dir.get_files():
		if not file.ends_with(".tscn"):
			continue
		var scene: Node = (load("res://scenes/enemies/" + file) as PackedScene).instantiate()
		if scene is Enemy:
			assert_gt((scene as Enemy).level, 0, "%s has a level" % file)
			checked += 1
		scene.free()
	assert_gt(checked, 20, "creatures and bosses checked")
