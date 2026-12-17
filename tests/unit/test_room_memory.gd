extends GutTest
## Leaving a map and coming back keeps it as it was: creatures where they stood with their health,
## defeated ones still on their respawn wait, items on the ground; bosses wait 10 minutes after a defeat.

const MEADOW: String = "res://scenes/levels/windlight_meadows/meadow_02_kite_hill.tscn"


func _room() -> Room:
	var room: Room = (load(MEADOW) as PackedScene).instantiate()
	add_child_autofree(room)
	return room


func _creatures(room: Room) -> Array[Enemy]:
	var out: Array[Enemy] = []
	for node: Node in room.get_node("Enemies").get_children():
		if node is Enemy and not (node as Enemy).health.is_dead():
			out.append(node as Enemy)
	return out


func test_creatures_and_respawn_waits_come_back_as_they_were() -> void:
	var room: Room = _room()
	var creatures: Array[Enemy] = _creatures(room)
	assert_gt(creatures.size(), 2)
	creatures[0].health.take_damage(creatures[0].health.current)  # defeated: waits to respawn
	creatures[1].health.current = 1
	creatures[1].position += Vector2(30, 0)
	var moved: Vector2 = creatures[1].position
	var state: Dictionary = room.snapshot()
	assert_eq((state["pending"] as Array).size(), 1, "one creature waiting to come back")
	var again: Room = _room()
	again.restore(state)
	var back: Array[Enemy] = _creatures(again)
	assert_eq(back.size(), creatures.size() - 1, "the defeated one is still gone")
	var hurt: Array[Enemy] = back.filter(func(e: Enemy) -> bool: return e.health.current == 1)
	assert_eq(hurt.size(), 1, "the wounded one keeps its health")
	assert_eq(hurt[0].position, moved, "and stands where it was")


func test_items_on_the_ground_stay_for_their_lifetime() -> void:
	var room: Room = _room()
	var drop: ItemDrop = (load(ItemDrop.SCENE_PATH) as PackedScene).instantiate()
	drop.item = ItemData.find(&"kelp_tonic")
	drop.count = 3
	room.add_child(drop)
	drop.global_position = Vector2(200, 100)
	var state: Dictionary = room.snapshot()
	var again: Room = _room()
	again.restore(state)
	var drops: Array[Node] = again.find_children("*", "ItemDrop", true, false)
	assert_eq(drops.size(), 1)
	assert_eq((drops[0] as ItemDrop).count, 3)
	var stale: ItemDrop = (load(ItemDrop.SCENE_PATH) as PackedScene).instantiate()
	assert_false(stale.set_age(stale.lifetime + 1.0), "an item past its lifetime is gone")
	stale.free()


func test_a_boss_waits_ten_minutes_after_a_defeat() -> void:
	assert_eq(GameState.boss_wait(-1.0, 600.0, 5000.0), 0.0, "never defeated: there")
	assert_eq(GameState.boss_wait(5000.0, 600.0, 5100.0), 500.0, "100 s after: 500 s to go")
	assert_eq(GameState.boss_wait(5000.0, 600.0, 5700.0), 0.0, "after 10 minutes: back")
	assert_eq(GameState.boss_wait(5000.0, 600.0, 1000.0), 600.0, "a clock set back never makes it longer")
	var room: Room = _room()
	assert_eq(room.boss_respawn_time, 600.0)


func test_a_boss_defeated_just_now_is_not_in_its_arena() -> void:
	var path: String = "res://scenes/levels/deepwood/deep_06_heartwood_hollow.tscn"
	var arena: Room = (load(path) as PackedScene).instantiate()
	add_child_autofree(arena)
	var bosses: Array[Node] = arena.get_node("Boss").get_children().filter(func(n: Node) -> bool: return n is Boss)
	assert_eq(bosses.size(), 1, "never defeated: the boss is there")
	var kind: String = String((bosses[0] as Boss).kind_id)
	var saved: Variant = GameState.boss_times.get(kind)
	GameState.boss_times[kind] = Time.get_unix_time_from_system()
	var again: Room = (load(path) as PackedScene).instantiate()
	add_child_autofree(again)
	assert_eq(again.get_node("Boss").get_children().filter(func(n: Node) -> bool: return n is Boss).size(), 0,
		"defeated a moment ago: not back yet")
	if saved == null:
		GameState.boss_times.erase(kind)
	else:
		GameState.boss_times[kind] = saved
