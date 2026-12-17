extends GutTest
## The hover card for items (ItemTooltip): name, type, requirements, stats with roll and scroll
## notes, and the comparison with what is worn.


func _texts(rows: Array[Array]) -> Array[String]:
	var out: Array[String] = []
	for row: Array in rows:
		out.append(String(row[0]))
	return out


func _color_of(rows: Array[Array], text: String) -> Color:
	for row: Array in rows:
		if row[0] == text:
			return row[1]
	return Color.BLACK


func test_gear_card_lists_type_requirements_and_stats() -> void:
	var sword: ItemData = ItemData.find(&"anchor_broadsword")
	var rows: Array[Array] = ItemTooltip.rows(sword, {&"attack": 2}, {"scroll": {&"attack": 3}, "used": 1}, 12, &"blade")
	var texts: Array[String] = _texts(rows)
	assert_has(texts, "Uncommon Weapon")
	assert_has(texts, "Requires level 10")
	assert_has(texts, "Class: Warrior")
	assert_has(texts, "Attack: 33   (+2 roll, +3 scrolls)")
	assert_has(texts, "Might: +2")
	assert_has(texts, "Upgrades left: %d of %d" % [sword.upgrade_slots - 1, sword.upgrade_slots])
	assert_eq(_color_of(rows, "Requires level 10"), ItemTooltip.SOFT)


func test_unmet_requirements_are_red() -> void:
	var sword: ItemData = ItemData.find(&"aurora_blade")
	var rows: Array[Array] = ItemTooltip.rows(sword, {}, {}, 5, &"ink")
	assert_eq(_color_of(rows, "Requires level 18"), ItemTooltip.LOSS)
	assert_eq(_color_of(rows, "Class: Warrior"), ItemTooltip.LOSS)


func test_compare_shows_gains_and_losses() -> void:
	var better: ItemData = ItemData.find(&"aurora_blade")
	var worn: ItemData = ItemData.find(&"anchor_broadsword")
	var rows: Array[Array] = ItemTooltip.compare_rows(better, {}, {}, worn, {&"attack": 1}, {})
	var texts: Array[String] = _texts(rows)
	assert_has(texts, "Compared with your %s:" % worn.shown_name({&"attack": 1}, {}))
	assert_has(texts, "Attack +19")
	assert_has(texts, "Might +2")
	assert_eq(_color_of(rows, "Attack +19"), ItemTooltip.GAIN)
	var back: Array[Array] = ItemTooltip.compare_rows(worn, {}, {}, better)
	assert_has(_texts(back), "Attack -20")
	assert_eq(_color_of(back, "Attack -20"), ItemTooltip.LOSS)


func test_compare_with_an_empty_slot_and_with_itself() -> void:
	var sword: ItemData = ItemData.find(&"anchor_broadsword")
	assert_has(_texts(ItemTooltip.compare_rows(sword, {}, {}, null)), "Nothing worn in this slot: every stat is a gain.")
	assert_has(_texts(ItemTooltip.compare_rows(sword, {}, {}, sword)), "The same stats")


func test_potions_show_what_they_restore_and_have_no_comparison() -> void:
	var tonic: ItemData = ItemData.find(&"kelp_tonic")
	var texts: Array[String] = _texts(ItemTooltip.rows(tonic, {}, {}, 1, Jobs.WANDERER, 7))
	assert_has(texts, "Restores 30 HP")
	assert_has(texts, "You have 7")
	assert_eq(ItemTooltip.compare_rows(tonic, {}, {}, null).size(), 0)


func test_every_item_has_a_card() -> void:
	var checked: int = 0
	for file: String in DirAccess.get_files_at(ItemData.FOLDER):
		if not file.ends_with(".tres"):
			continue
		var item: ItemData = ItemData.find(StringName(file.get_basename()))
		var rows: Array[Array] = ItemTooltip.rows(item, {}, {}, 1, Jobs.WANDERER)
		assert_gt(rows.size(), 0, file)
		checked += 1
	assert_gt(checked, 50)


func test_inventory_slots_and_quick_slots_offer_their_item() -> void:
	var slot := ItemSlot.new()
	assert_true(slot.has_meta(ItemHover.META))
	slot.free()
	var quick := QuickSlot.new()
	assert_true(quick.has_meta(ItemHover.META))
	quick.free()


func test_plain_tooltips_move_to_the_hover_card() -> void:
	var button := Button.new()
	button.tooltip_text = "Finesse: Steadier hits and more critical hits."
	assert_eq(ItemHover.take_text(button), "Finesse: Steadier hits and more critical hits.")
	assert_eq(button.tooltip_text, "", "Godot's own (oversized) tooltip never opens")
	assert_eq(ItemHover.take_text(button), "Finesse: Steadier hits and more critical hits.")
	button.free()


func test_text_card_is_small_and_wraps() -> void:
	var card := ItemTooltip.new()
	add_child_autofree(card)
	card.show_text("Menu (Esc)")
	assert_lt(card.get_combined_minimum_size().x, 250.0, "a short tip gets a small box")
	card.show_text("Finesse: Steadier hits and more critical hits. Damage for Archers and Thieves. ".repeat(3))
	assert_lt(card.get_combined_minimum_size().x, ItemTooltip.WIDTH + 60.0, "long tips wrap instead of running off screen")
