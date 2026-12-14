class_name LootTable
extends Resource
## What an enemy can drop. Entry i drops item_ids[i] with probability chances[i] (0..1),
## between 1 and max_counts[i] of it. Kept as three plain arrays so the .tres stays readable.

## Item ids (data/items/<id>.tres).
@export var item_ids: Array[StringName] = []
## Chance of each drop, 0..1.
@export var chances: Array[float] = []
## Most of each item one drop can give (at least 1).
@export var max_counts: Array[int] = []


## Rolls every entry. Returns [[ItemData, count], ...] for the drops that happened.
func roll(rng: RandomNumberGenerator) -> Array[Array]:
	var drops: Array[Array] = []
	for i: int in item_ids.size():
		var chance: float = chances[i] if i < chances.size() else 0.0
		if rng.randf() >= chance:
			continue
		var item: ItemData = ItemData.find(item_ids[i])
		if item == null:
			continue
		var most: int = maxi(1, max_counts[i] if i < max_counts.size() else 1)
		drops.append([item, rng.randi_range(1, most)])
	return drops
