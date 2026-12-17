extends GutTest
## Quality tiers: a piece's rarity lifted by a good roll (ItemData.tier), shown as its colour and glow
## on the ground, in the pickup log, in slots and on the hover card.

const SWORD: StringName = &"anchor_broadsword"  # Uncommon


## A roll with every bonus the item has at its best (plus `extra` on top).
func _best_roll(item: ItemData, extra: Dictionary = {}) -> Dictionary:
	var rolls: GearRolls = GearRolls.get_default()
	var out: Dictionary = extra.duplicate()
	for entry: Array in ItemData.BONUS_FIELDS:
		var base: int = item.gear_value(entry[0])
		if base > 0:
			out[entry[0]] = maxi(rolls.min_spread, roundi(base * rolls.spread))
	return out


func _unused_field(item: ItemData) -> StringName:
	for field: StringName in GearRolls.get_default().extra_fields:
		if item.gear_value(field) <= 0:
			return field
	return &""


func test_plain_and_ordinary_rolls_keep_the_rarity() -> void:
	var sword: ItemData = ItemData.find(SWORD)
	assert_eq(sword.tier(), sword.rarity)
	assert_eq(sword.tier({&"attack": 1}), sword.rarity)
	assert_eq(sword.tier_color(), sword.rarity_color())


func test_good_rolls_lift_the_tier() -> void:
	var sword: ItemData = ItemData.find(SWORD)
	var rolls: GearRolls = GearRolls.get_default()
	var superb: Dictionary = _best_roll(sword)
	assert_eq(rolls.quality_name(sword, superb), "Superb")
	assert_eq(sword.tier(superb), mini(ItemData.Rarity.LEGENDARY, sword.rarity + rolls.superb_step))
	var flawless: Dictionary = _best_roll(sword, {_unused_field(sword): 1})
	assert_eq(rolls.quality_name(sword, flawless), "Flawless")
	assert_eq(sword.tier(flawless), ItemData.Rarity.LEGENDARY, "a flawless roll always shines legendary")


func test_chipped_rolls_never_lower_the_tier() -> void:
	var sword: ItemData = ItemData.find(SWORD)
	var chipped: Dictionary = {}
	for field: StringName in _best_roll(sword):
		chipped[field] = -int(_best_roll(sword)[field])
	assert_eq(GearRolls.get_default().quality_name(sword, chipped), "Chipped")
	assert_eq(sword.tier(chipped), sword.rarity)


func test_card_names_the_lifted_tier() -> void:
	var sword: ItemData = ItemData.find(SWORD)
	var superb: Dictionary = _best_roll(sword)
	var shown: int = sword.tier(superb)
	var rows: Array[Array] = ItemTooltip.rows(sword, superb, {}, 30, &"blade")
	var found: bool = false
	for row: Array in rows:
		if row[0] == "Shines %s: a Superb roll" % ItemData.RARITY_NAMES[shown]:
			found = true
			assert_eq(row[1], ItemData.RARITY_COLORS[shown])
	assert_true(found, "the card says the roll lifted the tier")
	assert_eq(ItemTooltip.card_style(ItemData.Rarity.EPIC).border_color, ItemData.RARITY_COLORS[ItemData.Rarity.EPIC])


func test_slot_glow_shows_from_rare_up() -> void:
	var glow: TierGlow = autofree(TierGlow.new())
	glow.show_tier(ItemData.Rarity.UNCOMMON)
	assert_false(glow.visible)
	glow.show_tier(ItemData.Rarity.RARE)
	assert_true(glow.visible)
	var rare: float = glow.strength[ItemData.Rarity.RARE]
	glow.show_tier(ItemData.Rarity.LEGENDARY)
	assert_gt(glow.strength[ItemData.Rarity.LEGENDARY], rare, "legendary glows brighter than rare")


func test_drop_rolls_on_the_ground_and_keeps_the_roll_when_picked_up() -> void:
	var sword: ItemData = ItemData.find(SWORD)
	var drop: ItemDrop = (load(ItemDrop.SCENE_PATH) as PackedScene).instantiate()
	drop.item = sword
	drop.bonus = _best_roll(sword)
	add_child_autofree(drop)
	assert_eq(drop.tier(), sword.tier(drop.bonus))
	# A roll can land on 0 for every stat (no bonus), so look at a handful of drops: some must show one.
	var rolled: int = 0
	for i: int in 20:
		var unrolled: ItemDrop = (load(ItemDrop.SCENE_PATH) as PackedScene).instantiate()
		unrolled.item = sword
		add_child_autofree(unrolled)
		if not unrolled.bonus.is_empty():
			rolled += 1
	assert_gt(rolled, 0, "a drop's roll is made when it drops")
