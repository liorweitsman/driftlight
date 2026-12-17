class_name Upgrades
extends RefCounted
## Upgrade scrolls on one piece of gear. A piece's upgrades are a Dictionary kept next to its roll:
## {"scroll": {field: amount} added by scrolls that worked, "used": upgrade slots used,
## "wins": scrolls that worked}. An empty Dictionary means it was never scrolled.

## Why `scroll` can't be read onto `gear` with these upgrades ("" if it can).
static func problem(scroll: ItemData, gear: ItemData, extra: Dictionary) -> String:
	if scroll == null or not scroll.is_scroll():
		return "That isn't a scroll."
	if gear == null:
		return "Wear %s first, or drag the scroll onto one in your bag." % ItemData.SLOT_NAMES[scroll.scroll_for].to_lower()
	if gear.slot != scroll.scroll_for:
		return "This scroll is for %s." % ItemData.SLOT_NAMES[scroll.scroll_for].to_lower()
	if slots_left(gear, extra) <= 0:
		return "%s has no upgrade slots left." % gear.display_name
	return ""


static func slots_left(gear: ItemData, extra: Dictionary) -> int:
	return gear.upgrade_slots - int(extra.get("used", 0))


## Reads a scroll onto gear. `roll` is a number from 1 to 100; the scroll works when it is at most
## the scroll's chance. Returns the new upgrades (the old ones are not changed).
static func apply(scroll: ItemData, extra: Dictionary, roll: int) -> Dictionary:
	var out: Dictionary = {"scroll": (extra.get("scroll", {}) as Dictionary).duplicate(),
		"used": int(extra.get("used", 0)) + 1, "wins": int(extra.get("wins", 0))}
	if roll <= scroll.scroll_chance:
		out["scroll"] = ItemData.add_bonuses(out["scroll"], scroll.scroll_gains())
		out["wins"] = int(out["wins"]) + 1
	return out


## True if the last apply() worked (it added a win).
static func worked(before: Dictionary, after: Dictionary) -> bool:
	return int(after.get("wins", 0)) > int(before.get("wins", 0))


## Upgrades read back from a save file.
static func clean(data: Variant) -> Dictionary:
	if not data is Dictionary:
		return {}
	var used: int = maxi(0, int(data.get("used", 0)))
	if used == 0:
		return {}
	return {"scroll": GearRolls.clean(data.get("scroll", {})), "used": used,
		"wins": clampi(int(data.get("wins", 0)), 0, used)}


## Upgrades ready for a save file.
static func to_save(extra: Dictionary) -> Dictionary:
	if extra.is_empty():
		return {}
	return {"scroll": GearRolls.to_save(extra.get("scroll", {})), "used": int(extra.get("used", 0)),
		"wins": int(extra.get("wins", 0))}
