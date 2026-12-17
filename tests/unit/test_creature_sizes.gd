extends GutTest
## Field creatures are sized against the hero (tools/art/fit_creature_sizes.py, table in
## data/creature_sizes.json): each one's drawn size is its share of the hero's height, within 5%.


func _table() -> Dictionary:
	var file := FileAccess.open("res://data/creature_sizes.json", FileAccess.READ)
	return JSON.parse_string(file.get_as_text()) as Dictionary


## Drawn size (world units) of a creature's first frame: the larger of its height and weighted width.
func _drawn_size(creature: Enemy, wide_weight: float, alpha: int) -> float:
	var sprite: AnimatedSprite2D = creature.body_sprite()
	# The sheet's first frame (top left), as the sizing tool measures it.
	var atlas: AtlasTexture = null
	for animation: StringName in sprite.sprite_frames.get_animation_names():
		var first := sprite.sprite_frames.get_frame_texture(animation, 0) as AtlasTexture
		if first != null and first.region.position == Vector2.ZERO:
			atlas = first
	var image: Image = atlas.atlas.get_image()
	if image.is_compressed():
		image.decompress()
	var region := Rect2i(atlas.region)
	var low := Vector2i(region.end)
	var high := Vector2i(region.position - Vector2i.ONE)
	for y: int in range(region.position.y, region.end.y):
		for x: int in range(region.position.x, region.end.x):
			if image.get_pixel(x, y).a * 255.0 > alpha:
				low = Vector2i(mini(low.x, x), mini(low.y, y))
				high = Vector2i(maxi(high.x, x), maxi(high.y, y))
	var scale: float = absf(sprite.scale.y)
	return maxf((high.y - low.y + 1) * scale, (high.x - low.x + 1) * scale * wide_weight)


func test_every_field_creature_is_its_share_of_the_hero() -> void:
	var table: Dictionary = _table()
	var hero: float = float(table["hero_height"])
	var sizes: Dictionary = table["sizes"]
	assert_eq(sizes.size(), 18, "every field creature has a size")
	for kind: String in sizes:
		var creature: Enemy = (load("res://scenes/enemies/%s.tscn" % kind) as PackedScene).instantiate()
		add_child_autofree(creature)
		var want: float = hero * float(sizes[kind])
		var got: float = _drawn_size(creature, float(table["wide_weight"]), int(table["alpha"]))
		assert_almost_eq(got, want, want * 0.05, "%s is %.1f world units, wants %.1f" % [kind, got, want])


func test_later_regions_are_not_smaller_on_average() -> void:
	# Creatures grow region by region, so the world feels like it gets wilder.
	var sizes: Dictionary = _table()["sizes"]
	var kinds: Array = sizes.keys()
	var last: float = 0.0
	for region: int in kinds.size() / 3:
		var mean: float = 0.0
		for i: int in 3:
			mean += float(sizes[kinds[region * 3 + i]]) / 3.0
		assert_gte(mean, last, "region %d is no smaller than the one before" % region)
		last = mean
