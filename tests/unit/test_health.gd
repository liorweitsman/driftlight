extends GutTest
## Health: damage, healing, and dying exactly once.

var health: Health


func before_each() -> void:
	health = Health.new()
	health.max_health = 5
	add_child_autofree(health)


func test_starts_full() -> void:
	assert_eq(health.current, 5)


func test_damage_reduces_and_reports_amount() -> void:
	assert_eq(health.take_damage(2), 2)
	assert_eq(health.current, 3)


func test_damage_never_goes_below_zero() -> void:
	assert_eq(health.take_damage(99), 5, "only the remaining hit points count as dealt")
	assert_eq(health.current, 0)
	assert_true(health.is_dead())


func test_died_is_emitted_once() -> void:
	watch_signals(health)
	health.take_damage(5)
	health.take_damage(1)
	assert_signal_emit_count(health, "died", 1)


func test_heal_caps_at_max() -> void:
	health.take_damage(3)
	assert_eq(health.heal(10), 3)
	assert_eq(health.current, 5)


func test_restore_full_revives() -> void:
	health.take_damage(5)
	health.restore_full()
	assert_eq(health.current, 5)
	assert_false(health.is_dead())
