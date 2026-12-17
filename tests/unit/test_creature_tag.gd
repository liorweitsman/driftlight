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
