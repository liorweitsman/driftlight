extends GutTest
## Milestone 0 smoke tests: the player scene loads and its run math behaves.

const PLAYER_SCENE: PackedScene = preload("res://scenes/player/player.tscn")


func test_player_accelerates_toward_run_speed_on_ground() -> void:
	var player: Player = autofree(PLAYER_SCENE.instantiate())
	var next: float = player.next_horizontal_velocity(0.0, 1.0, true, 0.1)
	assert_almost_eq(next, player.ground_acceleration * 0.1, 0.001, "first step speeds up by accel × delta")
	assert_lte(next, player.run_speed, "never exceeds run_speed")
