class_name Health
extends Node
## Hit points for anything that can be hurt. Add it as a child and connect its signals.

signal changed(current: int, maximum: int)
signal died

## Hit points when full.
@export var max_health: int = 5

var current: int = 0


func _ready() -> void:
	current = max_health


## Removes up to `amount` hit points and returns how many were actually removed.
func take_damage(amount: int) -> int:
	if is_dead() or amount <= 0:
		return 0
	var dealt: int = mini(amount, current)
	current -= dealt
	changed.emit(current, max_health)
	if current == 0:
		died.emit()
	return dealt


## Adds up to `amount` hit points (never above max_health) and returns how many were added.
func heal(amount: int) -> int:
	if amount <= 0:
		return 0
	var healed: int = mini(amount, max_health - current)
	current += healed
	if healed > 0:
		changed.emit(current, max_health)
	return healed


## Changes the maximum (a stat changed or you levelled up). Gaining maximum hit points also
## adds them to the current ones; losing some never kills.
func set_max_health(value: int) -> void:
	var gained: int = value - max_health
	max_health = maxi(1, value)
	current = clampi(current + maxi(gained, 0), 1 if current > 0 else 0, max_health)
	changed.emit(current, max_health)


func restore_full() -> void:
	current = max_health
	changed.emit(current, max_health)


func is_dead() -> bool:
	return current <= 0
