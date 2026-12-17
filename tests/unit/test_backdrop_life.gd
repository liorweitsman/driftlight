extends GutTest
## Living backdrops (BackdropLife, Sway): clouds drift, plants sway, motes float, the light shifts.


func test_every_map_backdrop_comes_alive() -> void:
	var checked: int = 0
	for entry: Dictionary in WorldAtlas.all_maps():
		var room: Node = (load(entry["path"]) as PackedScene).instantiate()
		if room.find_child("Sky", true, false) == null:
			room.free()
			continue
		add_child(room)
		var life: BackdropLife = BackdropLife.attach(room)
		assert_not_null(life, "%s has a backdrop" % entry["path"])
		var drifting: int = 0
		var swaying: int = 0
		for node: Node in room.find_children("*", "Parallax2D", true, false):
			var layer: Parallax2D = node as Parallax2D
			if layer.autoscroll.x != 0.0:
				drifting += 1
				assert_gt(layer.repeat_size.x, 0.0, "%s: only repeating layers drift (no gaps)" % layer.name)
			for child: Node in layer.get_children():
				if child is Sprite2D and (child as Sprite2D).material is ShaderMaterial:
					swaying += 1
		assert_gt(drifting, 0, "%s: some clouds drift" % entry["path"])
		assert_gt(swaying, 0, "%s: some foliage sways" % entry["path"])
		assert_not_null(life.find_child("Motes", false, false), "%s: motes float" % entry["path"])
		room.free()
		checked += 1
	assert_gt(checked, 20, "checked the maps")


func test_the_light_shifts_slowly_between_warm_and_cool() -> void:
	var life := BackdropLife.new()
	autofree(life)
	var quarter: float = life.light_period / 4.0
	assert_true(life.light_at(quarter).is_equal_approx(life.warm_light), "warmest a quarter of the way")
	assert_true(life.light_at(quarter * 3.0).is_equal_approx(life.cool_light), "coolest three quarters of the way")
	var step: Color = life.light_at(1.0) - life.light_at(0.0)
	assert_lt(absf(step.r) + absf(step.g) + absf(step.b), 0.03, "a gentle change from second to second")


func test_only_plants_sway() -> void:
	for path: String in ["res://assets/sprites/decor/bush_big.png", "res://assets/sprites/decor/tree_round.png",
			"res://assets/sprites/decor/vine_long.png", "res://assets/sprites/decor/palm.png"]:
		if ResourceLoader.exists(path):
			assert_true(Sway.wanted(load(path)), "%s sways" % path)
	for path: String in ["res://assets/sprites/decor/rock.png", "res://assets/sprites/decor/crystal_big.png",
			"res://assets/sprites/decor/kite_post.png", "res://assets/sprites/decor/cactus.png"]:
		if ResourceLoader.exists(path):
			assert_false(Sway.wanted(load(path)), "%s stays still" % path)
	assert_true(Sway.piece_material(true).get_shader_parameter(&"anchor_top"), "vines hang from the top")
