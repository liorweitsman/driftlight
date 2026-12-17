extends GutTest
## The hero's boots stand on the floor: in every class's standing, walking, running and landing frames
## the lowest drawn pixel of the body sheet (the soles) is within a hair of the collision box's bottom.

const PLAYER_SCENE: String = "res://scenes/player/player.tscn"
const CLASSES: Array[String] = ["wanderer", "blade", "wind", "thief", "ink"]
const GROUNDED: Array[String] = ["idle", "walk", "run", "land"]
## How far (world px) the soles may sit above (-) or sink below (+) the floor.
const ABOVE: float = 0.5
const BELOW: float = 0.4


func test_soles_touch_the_floor() -> void:
	var player: Node = (load(PLAYER_SCENE) as PackedScene).instantiate()
	var sprite: AnimatedSprite2D = player.get_node("Visual/Sprite")
	var shape: RectangleShape2D = (player.get_node("CollisionShape2D") as CollisionShape2D).shape
	var floor_y: float = (player.get_node("CollisionShape2D") as Node2D).position.y + shape.size.y / 2.0
	for job: String in CLASSES:
		var base: String = "res://assets/sprites/hero_body_%s/hero_body_%s" % [job, job]
		var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
		var sheet: Image = (load(base + ".png") as Texture2D).get_image()
		if sheet.is_compressed():
			sheet.decompress()
		var fw: int = int(meta["frame_size"][0])
		var fh: int = int(meta["frame_size"][1])
		var columns: int = int(meta["columns"])
		for anim: String in GROUNDED:
			for frame: Variant in meta["animations"][anim]["frames"]:
				var at := Vector2i((int(frame) % columns) * fw, (int(frame) / columns) * fh)
				var low: int = -1
				for y: int in range(fh - 1, -1, -1):
					for x: int in fw:
						if sheet.get_pixel(at.x + x, at.y + y).a > 0.5:
							low = y
							break
					if low >= 0:
						break
				var soles: float = sprite.position.y + (low + 1 - fh / 2.0) * sprite.scale.y
				assert_between(soles - floor_y, -ABOVE, BELOW, "%s %s frame %d: soles at %.2f, floor at %.2f" % [job, anim, int(frame), soles, floor_y])
	player.free()
