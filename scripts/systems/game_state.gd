extends Node
## Progress that lasts between rooms and deaths: level and experience, mana, embers (money),
## abilities, the last lighthouse you rested at, and the embers you dropped when you last died.
## Registered as the autoload "GameState", so any script can use it.

signal embers_changed(amount: int)
signal ability_unlocked(ability: StringName)
signal lost_embers_changed
signal xp_changed(level: int, xp: int, needed: int)
signal leveled_up(level: int)
## A level brought movement skills to a new stage: `unlocked` opened now (the Lv 30 milestone),
## `grown` (learned ones) got stronger.
signal skills_grew(level: int, unlocked: Array[StringName], grown: Array[StringName])
signal mana_changed(current: int, maximum: int)
signal quick_slots_changed
## Stats or ability points changed (HP, MP and damage may have too).
signal stats_changed
## Key bindings changed (HUD key labels refresh).
signal keys_changed
## You chose a class.
signal job_changed(job: StringName)
## Pell's hairstyle or colours changed.
signal look_changed
## The auto-loot pet came or changed.
signal pet_changed
## Skill points or skill ranks changed.
signal skills_changed
## A buff started or ended.
signal buffs_changed
## Gear was put on or taken off.
signal equipment_changed
## A quest was taken, moved forward or finished.
signal quests_changed
## A hunting quest counted a kill: what to show ("Hush defeated: 3/8").
signal quest_progressed(quest: QuestData, text: String)
## An achievement was unlocked (its reward is already given).
signal achievement_unlocked(id: StringName)
## A daily challenge (or the day's bonus chest) was finished: what it was and what it gave.
signal daily_finished(title: String, reward: String)
## Counters, achievements or daily challenges moved.
signal progress_changed

## The four stats, in the order the stats window shows them.
## The most that buffs and gear together can raise movement speed (1.4 = 140%) and jump power (1.23 =
## 123%), so the base run and jump stay the heart of moving around.
const MAX_SPEED: float = 1.4
const MAX_JUMP: float = 1.23
const STAT_NAMES: Array[StringName] = [&"might", &"finesse", &"focus", &"vitality"]

## Number of quick slots on the HUD (keys 1-6 by default).
const QUICK_SLOT_COUNT: int = 6

## The save from before character slots; it becomes slot 1 (see migrate_old_save).
const SAVE_PATH: String = "user://save.json"
## How many characters a player can keep (one save file each).
const SLOT_COUNT: int = 4
## Longest character name, in letters.
const NAME_MAX_LENGTH: int = 14
## 2: adds "boss_times" (when each boss was last defeated); older saves start with none.
## 3: adds the inventory's "sizes" (Bag Expansions) and "pet"; older saves have 24 slots a tab and no pet.
## 4: adds "key_slots" (skills and items put on keyboard keys in the Key Bindings window); older saves have none,
## so their keys work exactly as before (the six quick slots on 1-6).
## 5: the look adds "marks", "mark_color", "accessory", "pattern" and "glow"; older looks keep the kite marking
## every hero wore before, with no accessory, a plain cloak and no glow (Looks.sanitize fills them in).
## 6: adds "storage" (what the Waystone Crossroads' storage keeper holds for this character); older saves start
## with it empty.
const SAVE_VERSION: int = 6
## Slots in each tab of the storage keeper's vault.
const STORAGE_SLOTS: int = 48

@export_group("Leveling")
## Experience needed to go from level 1 to level 2.
@export var xp_base: int = 12
## How much more experience each next level needs (1.2 = 20% more per level).
@export var xp_growth: float = 1.2
## Most of the next level's EXP bar a gain can leave filled after a level-up (0.99 = the bar stops at 99%).
## One kill, quest or reward never gives more than one level (add_xp).
@export var xp_carry_cap: float = 0.99
## Ability points gained per level, spent on stats in the stats window.
@export var ability_points_per_level: int = 5
## Share of the current level's EXP bar lost when you die (0.1 = 10%). Never takes a level away.
@export var death_xp_loss: float = 0.1
## Skill points gained per level once you have a class.
@export var skill_points_per_level: int = 3
## Most damage a defense bonus can block (percent).
@export var max_defense_percent: float = 60.0
@export_group("Stats")
## Each stat's value at the start of the game.
@export var starting_stat: int = 4
## Hit points before Vitality and levels.
@export var base_max_hp: int = 30
## Extra hit points per point of Vitality.
@export var hp_per_vitality: int = 5
## Extra hit points per level gained.
@export var hp_per_level: int = 6
## Mana before Focus and levels. Skills spend it.
@export var base_max_mana: int = 10
## Extra mana per point of Focus.
@export var mp_per_focus: int = 3
## Extra maximum mana per level gained.
@export var mana_per_level: int = 4
@export_group("Damage")
## Attack with no weapon equipped (Pell's old practice blade).
@export var weapon_attack: int = 12
## Extra damage per point of Might (0.08 = +8%).
@export var might_damage_bonus: float = 0.08
## Lowest hit as a share of the highest, before Finesse (0..1).
@export var base_mastery: float = 0.5
## Mastery added per point of Finesse.
@export var mastery_per_finesse: float = 0.03
## Mastery never goes above this.
@export var max_mastery: float = 0.9
## Chance of a critical hit before Finesse (0..1).
@export var base_crit_chance: float = 0.05
## Critical chance added per point of Finesse.
@export var crit_per_finesse: float = 0.01
## A critical hit deals this many times the damage.
@export var crit_multiplier: float = 1.5

var level: int = 1
var xp: int = 0
var mana: int = 10
var embers: int = 0
## Might, Finesse, Focus, Vitality.
var stats: Dictionary[StringName, int] = {}
## Points not yet spent on stats.
var ability_points: int = 0
## Which character slot (1..SLOT_COUNT) is being played; save_game and load_game use it.
var slot: int = 1
## The character's name, chosen at creation (old saves are "Pell").
var character_name: String = "Pell"
## Your class (see Jobs).
var job: StringName = Jobs.WANDERER
## Your 2nd-job path (see Jobs.PATHS), chosen at Jobs.PATH_LEVEL; empty until then.
var job_path: StringName = &""
## The hero's appearance: {"head", "style", "cloth", "hair", "skin", "eyes"} (see Looks).
var look: Dictionary = Looks.default_look()
## False until the player has chosen a look (a new game opens the look window first).
var look_chosen: bool = false
## Points not yet spent on skills.
var skill_points: int = 0
## Rank of each learned skill.
var skill_ranks: Dictionary[StringName, int] = {}
## Running buffs: skill id -> seconds left.
var buffs: Dictionary[StringName, float] = {}
var abilities: Dictionary = {}
var checkpoint_room: String = ""
var checkpoint_position: Vector2 = Vector2.ZERO
var lost_embers: int = 0
var lost_embers_room: String = ""
var lost_embers_position: Vector2 = Vector2.ZERO
## What you carry (Equip / Use / Etc tabs).
## Where you are: room scene path and position, restored when the game starts again.
var location_room: String = ""
var location_position: Vector2 = Vector2.ZERO
## Rooms you've been to (scene paths), shown on the world map.
var visited_rooms: Array[String] = []
## Hit points when last saved (-1 = full).
var saved_hp: int = -1
## The world turns this on while playing; tests leave it off so they never touch the real save.
var autosave_enabled: bool = false
var _save_delay_left: float = -1.0
var _autosave_left: float = 0.0
var inventory: Inventory = Inventory.new()
## What the storage keeper holds for this character (same tabs as the bag, STORAGE_SLOTS in each).
var storage: Inventory = _new_storage()
## Gear worn: ItemData.Slot -> item id.
var equipped: Dictionary[int, StringName] = {}
## The roll of each worn piece of gear that has one (slot -> GearRolls roll).
var equipped_bonus: Dictionary[int, Dictionary] = {}
## The scroll upgrades of each worn piece that has some (slot -> Upgrades dictionary).
var equipped_extra: Dictionary[int, Dictionary] = {}
## Rolls gear bonuses (and anything else random that should be saved with the item).
var _rng := RandomNumberGenerator.new()
## Quests taken: id -> {"state": QUEST_ACTIVE or QUEST_DONE, "kills": int}.
var quests: Dictionary = {}
## How many times each boss has been defeated (boss kind id -> count).
var bosses_defeated: Dictionary = {}
## When each boss was last defeated (boss kind id -> unix seconds): it comes back only after Room.boss_respawn_time.
var boss_times: Dictionary = {}
## The auto-loot pet the hero owns (&"" = none): it follows and picks up items (LootPet).
var pet: StringName = &""
## Skills and items put straight on keyboard keys (Key Bindings window): physical key code -> skill or item id.
## Actions (Jump, Strike...) keep their keys in KeyBindings; a key holds one or the other.
var key_slots: Dictionary[int, StringName] = {}
## The service items shops sell (besides their own stock): Bag Expansions, the pet, resets.
const SERVICE_ITEMS: Array[StringName] = [&"bag_expansion_equip", &"bag_expansion_use", &"bag_expansion_etc",
	&"lantern_wisp", &"skill_reset_tome", &"stat_reset_tome"]

const QUEST_NONE: int = 0
const QUEST_ACTIVE: int = 1
const QUEST_DONE: int = 2
## Item or skill id on each quick slot ("" = empty).
var quick_slots: Array[StringName] = []
## The throwing stars a Thief chose to throw (double-click in the bag); &"" = the first usable stack.
var star_id: StringName = &""
## Achievements, daily challenges, the collection log and long-term counters (see Progress).
var progress: Progress = Progress.new()
## The date the daily challenges use; empty = today's date on this computer (tests set it).
var day_override: String = ""
var _checking_progress: bool = false
## True while a save is being read: achievements wait until all of it is back (a half-loaded save
## once counted defeated bosses as creature kinds and gave "Naturalist" for free).
var _loading: bool = false

@export_group("Saving")
## Seconds after a change (level, item, skill...) before the game saves itself.
@export var autosave_delay: float = 1.5
## Seconds between saves while playing, even without changes (keeps your position).
@export var autosave_interval: float = 20.0
@export_group("Progress")
## Achievements and daily challenges are checked and rewarded (tests of other rules turn it off).
@export var progress_enabled: bool = true
## Damage bonus per Renown rank (percent). A rank comes with every Achievements.RENOWN_STEP achievements.
@export var renown_damage_percent: float = 1.0
## EXP each finished daily challenge gives, as a share of the current level's EXP (0.06 = 6%).
@export var daily_xp_share: float = 0.06
@export_group("New game")
## Items you start with: id -> count.
@export var starting_items: Dictionary[StringName, int] = {&"kelp_tonic": 5, &"skyberry_juice": 3}
## Items on the quick slots at the start.
@export var starting_quick_slots: Array[StringName] = [&"kelp_tonic", &"skyberry_juice", &"", &"", &"", &""]


func _ready() -> void:
	KeyBindings.load_saved()
	reset()
	for change: Signal in [stats_changed, skills_changed, job_changed, quick_slots_changed, leveled_up,
			embers_changed, ability_unlocked, inventory.changed, quests_changed]:
		change.connect(func(_a: Variant = null) -> void: request_save())


func _notification(what: int) -> void:
	if what in [NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_APPLICATION_FOCUS_OUT,
			NOTIFICATION_APPLICATION_PAUSED]:
		autosave_now()


## Asks for a save soon (changes close together are saved once).
func request_save() -> void:
	if autosave_enabled and _save_delay_left < 0.0:
		_save_delay_left = autosave_delay


## Saves right away if autosave is on.
func autosave_now() -> void:
	if not autosave_enabled:
		return
	_save_delay_left = -1.0
	_autosave_left = autosave_interval
	save_game()


func _process(delta: float) -> void:
	if autosave_enabled:
		_autosave_left -= delta
		if _save_delay_left >= 0.0:
			_save_delay_left -= delta
			if _save_delay_left < 0.0:
				autosave_now()
		elif _autosave_left <= 0.0:
			autosave_now()
	_tick_buffs(delta)


func _tick_buffs(delta: float) -> void:
	if buffs.is_empty():
		return
	var ended: Array[StringName] = []
	for skill_id: StringName in buffs:
		buffs[skill_id] -= delta
		if buffs[skill_id] <= 0.0:
			ended.append(skill_id)
	for skill_id: StringName in ended:
		buffs.erase(skill_id)
	if not ended.is_empty():
		buffs_changed.emit()
		stats_changed.emit()


## Pays embers (at a shop). Returns false, paying nothing, if you don't have enough.
func spend_embers(amount: int) -> bool:
	if amount < 0 or amount > embers:
		return false
	embers -= amount
	embers_changed.emit(embers)
	return true


## Adds embers. `earned` embers count for achievements and daily challenges (not recovered or reward embers).
func add_embers(amount: int, earned: bool = true) -> void:
	if amount <= 0:
		return
	embers += amount
	embers_changed.emit(embers)
	if earned:
		record(&"embers_earned", amount)


## On death, the embers you carry are left where you fell. Any embers you had dropped
## before and never picked up are gone for good: you only get one chance to recover them.
func drop_embers_on_death(room: String, at_position: Vector2) -> void:
	lost_embers = embers
	lost_embers_room = room if embers > 0 else ""
	lost_embers_position = at_position
	embers = 0
	embers_changed.emit(embers)
	lost_embers_changed.emit()
	record(&"deaths")


func has_lost_embers_in(room: String) -> bool:
	return lost_embers > 0 and lost_embers_room == room


## Picks the dropped embers back up and returns how many were recovered.
func recover_lost_embers() -> int:
	var recovered: int = lost_embers
	lost_embers = 0
	lost_embers_room = ""
	lost_embers_changed.emit()
	add_embers(recovered, false)
	return recovered


func unlock_ability(ability: StringName) -> void:
	if has_ability(ability):
		return
	abilities[ability] = true
	ability_unlocked.emit(ability)


func has_ability(ability: StringName) -> bool:
	return abilities.get(ability, false)


## Remembers that you've been to a room (for the world map).
func mark_visited(room: String) -> void:
	if room != "" and not room in visited_rooms:
		visited_rooms.append(room)
		check_progress()


func set_checkpoint(room: String, at_position: Vector2) -> void:
	checkpoint_room = room
	checkpoint_position = at_position


## Experience needed to finish `at_level` (to reach the next level).
func xp_to_next(at_level: int) -> int:
	return int(round(xp_base * pow(xp_growth, at_level - 1)))


func max_mana() -> int:
	var base: int = base_max_mana + mp_per_focus * stat(&"focus") + mana_per_level * (level - 1)
	return int(round(base * (1.0 + bonus(&"max_mp") / 100.0))) + gear_total(&"max_mp")


func max_hp() -> int:
	var base: int = base_max_hp + hp_per_vitality * stat(&"vitality") + hp_per_level * (level - 1)
	return int(round(base * (1.0 + bonus(&"max_hp") / 100.0))) + gear_total(&"max_hp")


## A stat with gear bonuses included.
func stat(stat_name: StringName) -> int:
	return base_stat(stat_name) + gear_total(stat_name)


## A stat from levels and ability points only (no gear).
func base_stat(stat_name: StringName) -> int:
	return stats.get(stat_name, starting_stat)


## Sum of one bonus (an ItemData.BONUS_FIELDS name) over all worn gear.
func gear_total(field: StringName) -> int:
	var total: int = 0
	for worn_slot: int in equipped:
		var item: ItemData = ItemData.find(equipped[worn_slot])
		if item != null and not (field == &"attack" and worn_slot == ItemData.Slot.WEAPON):
			total += item.gear_value(field, worn_changes(worn_slot))
	return total


## The scroll upgrades of the gear worn in `slot` (empty if none).
func worn_extra(slot: int) -> Dictionary:
	return equipped_extra.get(slot, {})


## Everything that changes the worn piece's numbers: its roll plus what scrolls added.
func worn_changes(slot: int) -> Dictionary:
	return ItemData.add_bonuses(worn_bonus(slot), worn_extra(slot).get("scroll", {}))


## Reads an upgrade scroll from the bag onto the gear worn in the scroll's slot.
## Returns {"ok": false, "message": why} if it couldn't be read, else {"ok": true, "worked": bool,
## "message": what happened}. A scroll that was read is used up, whether it worked or not.
func use_scroll(scroll_id: StringName, roll: int = -1) -> Dictionary:
	var scroll: ItemData = ItemData.find(scroll_id)
	if scroll == null or inventory.count_of(scroll_id) <= 0:
		return {"ok": false, "message": "You don't have that scroll."}
	var gear: ItemData = ItemData.find(equipped.get(scroll.scroll_for, &""))
	var before: Dictionary = worn_extra(scroll.scroll_for)
	var why: String = Upgrades.problem(scroll, gear, before)
	if why != "":
		return {"ok": false, "message": why}
	var after: Dictionary = _read_scroll(scroll, before, roll)
	equipped_extra[scroll.scroll_for] = after
	_gear_changed()
	return _scroll_result(gear, before, after)


## Why the item in bag slot `index` of tab `kind` can't be dropped ("" if it can): a parcel you're
## carrying for a quest stays with you.
func drop_problem(kind: int, index: int) -> String:
	var item_id: StringName = inventory.slot(kind, index).get("id", &"")
	if item_id == &"":
		return "That slot is empty."
	for quest_id: StringName in quests:
		var quest: QuestData = QuestData.find(quest_id)
		if quest != null and quest.parcel == item_id and quest_state(quest_id) == QUEST_ACTIVE:
			return "You're carrying that for a quest."
	return ""


static func _new_storage() -> Inventory:
	var vault := Inventory.new()
	_grow_storage(vault)
	return vault


static func _grow_storage(vault: Inventory) -> void:
	for kind: int in ItemData.Kind.values():
		while vault.size_of(kind) < STORAGE_SLOTS and vault.expand(kind):
			pass


func _empty_storage() -> void:
	storage.clear()
	_grow_storage(storage)


## Why the item in a bag slot can't go into storage ("" if it can): quest parcels stay with you.
func store_problem(kind: int, index: int) -> String:
	return drop_problem(kind, index)


## Moves the whole stack in a bag slot into storage (roll and scrolls kept). Returns "" or why not.
func deposit(kind: int, index: int) -> String:
	var problem: String = store_problem(kind, index)
	if problem != "":
		return problem
	return _move_slot(inventory, storage, kind, index, "Storage is full.")


## Moves the whole stack in a storage slot back into the bag. Returns "" or why not.
func withdraw(kind: int, index: int) -> String:
	if storage.slot(kind, index).is_empty():
		return "That slot is empty."
	return _move_slot(storage, inventory, kind, index, "Your bag is full.")


func _move_slot(from: Inventory, to: Inventory, kind: int, index: int, full_message: String) -> String:
	var content: Dictionary = from.slot(kind, index).duplicate(true)
	var item: ItemData = ItemData.find(content.get("id", &""))
	if item == null:
		return "That slot is empty."
	var count: int = int(content.get("count", 1))
	if to.free_slots(kind) == 0 and (content.has("bonus") or content.has("extra") or to.count_of(item.id) == 0):
		return full_message
	var left: int = to.add(item, count, content.get("bonus", {}), content.get("extra", {}))
	var moved: int = count - left
	if moved <= 0:
		return full_message
	from.take_some(kind, index, moved)
	request_save()
	return "" if left == 0 else full_message


## Takes `count` of the item in a bag slot out to drop on the ground (World.drop_from_hero puts it
## there). Returns the slot's contents with "count" set ({} if nothing could be dropped).
func drop_from_bag(kind: int, index: int, count: int) -> Dictionary:
	if drop_problem(kind, index) != "":
		return {}
	var taken: Dictionary = inventory.take_some(kind, index, count)
	if not taken.is_empty():
		record(&"items_dropped")
	return taken


## Reads an upgrade scroll from the bag onto the gear in bag slot `index` of tab `kind` (dragging a
## scroll onto it). Returns what use_scroll returns.
func use_scroll_on(scroll_id: StringName, kind: int, index: int, roll: int = -1) -> Dictionary:
	var scroll: ItemData = ItemData.find(scroll_id)
	if scroll == null or inventory.count_of(scroll_id) <= 0:
		return {"ok": false, "message": "You don't have that scroll."}
	if index < 0 or index >= inventory.size_of(kind):
		return {"ok": false, "message": "Drop the scroll onto a piece of gear."}
	var gear: ItemData = ItemData.find(inventory.slot(kind, index).get("id", &""))
	if gear == null or not gear.is_gear():
		return {"ok": false, "message": "Drop the scroll onto a piece of gear."}
	var before: Dictionary = inventory.extra_at(kind, index)
	var why: String = Upgrades.problem(scroll, gear, before)
	if why != "":
		return {"ok": false, "message": why}
	var after: Dictionary = _read_scroll(scroll, before, roll)
	inventory.set_extra(kind, index, after)
	return _scroll_result(gear, before, after)


## Uses up one scroll and rolls it onto `before` (a piece's upgrades). Returns the new upgrades.
func _read_scroll(scroll: ItemData, before: Dictionary, roll: int) -> Dictionary:
	inventory.remove(scroll.id, 1)
	var after: Dictionary = Upgrades.apply(scroll, before, roll if roll > 0 else _rng.randi_range(1, 100))
	if Upgrades.worked(before, after):
		record(&"scroll_wins")
	return after


func _scroll_result(gear: ItemData, before: Dictionary, after: Dictionary) -> Dictionary:
	var worked: bool = Upgrades.worked(before, after)
	var left: int = Upgrades.slots_left(gear, after)
	var message: String = ("The scroll worked! %s is now +%d." % [gear.display_name, int(after["wins"])]) if worked \
		else "The scroll failed. Nothing happened to %s." % gear.display_name
	return {"ok": true, "worked": worked, "message": "%s (%d upgrade%s left)" % [message, left, "" if left == 1 else "s"]}


## The roll of the gear worn in `slot` (empty if none).
func worn_bonus(slot: int) -> Dictionary:
	return equipped_bonus.get(slot, {})


## A fresh bonus roll for a piece of gear (empty for other items).
func roll_gear(item: ItemData) -> Dictionary:
	return GearRolls.get_default().roll(item, _rng)


## Puts items in the bag, rolling bonuses for each piece of gear. Returns how many didn't fit.
func give_item(item: ItemData, count: int = 1) -> int:
	if item == null or not item.is_gear():
		return inventory.add(item, count)
	var left: int = count
	while left > 0:
		if inventory.add(item, 1, roll_gear(item)) > 0:
			break
		left -= 1
	return left


## Attack of the weapon in hand plus attack from other gear.
func attack_power() -> int:
	var weapon: ItemData = ItemData.find(equipped.get(ItemData.Slot.WEAPON, &""))
	var weapon_power: int = weapon.gear_value(&"attack", worn_changes(ItemData.Slot.WEAPON)) if weapon != null else weapon_attack
	return weapon_power + gear_total(&"attack")


## Puts on gear from the inventory (the piece in Equip slot `index`, or the first one with this id);
## what was worn there goes back to the inventory. Returns "" on success, or why it can't be worn.
func equip(item_id: StringName, index: int = -1) -> String:
	var item: ItemData = ItemData.find(item_id)
	var problem: String = ItemData.wear_problem(item, level, job)
	if problem != "":
		return problem
	if index < 0:
		for i: int in inventory.size_of(ItemData.Kind.EQUIP):
			if inventory.slot(ItemData.Kind.EQUIP, i).get("id", &"") == item_id:
				index = i
				break
	if index < 0 or index >= inventory.size_of(ItemData.Kind.EQUIP) or inventory.slot(ItemData.Kind.EQUIP, index).get("id", &"") != item_id:
		return "You don't have that."
	var taken: Dictionary = inventory.take(ItemData.Kind.EQUIP, index)
	var old: StringName = equipped.get(item.slot, &"")
	var old_bonus: Dictionary = worn_bonus(item.slot)
	var old_extra: Dictionary = worn_extra(item.slot)
	equipped[item.slot] = item_id
	_set_worn_bonus(item.slot, taken.get("bonus", {}))
	_set_worn_extra(item.slot, taken.get("extra", {}))
	if old != &"":
		inventory.add(ItemData.find(old), 1, old_bonus, old_extra)
	_gear_changed()
	return ""


func _set_worn_extra(slot: int, extra: Dictionary) -> void:
	if extra.is_empty():
		equipped_extra.erase(slot)
	else:
		equipped_extra[slot] = extra


func _set_worn_bonus(slot: int, bonus: Dictionary) -> void:
	if bonus.is_empty():
		equipped_bonus.erase(slot)
	else:
		equipped_bonus[slot] = bonus


## Takes off the gear in `slot` into the inventory. Returns false if the Equip tab is full.
func unequip(slot: int) -> bool:
	var item: ItemData = ItemData.find(equipped.get(slot, &""))
	if item == null:
		return false
	if inventory.add(item, 1, worn_bonus(slot), worn_extra(slot)) > 0:
		return false
	equipped.erase(slot)
	equipped_bonus.erase(slot)
	equipped_extra.erase(slot)
	_gear_changed()
	return true


func _gear_changed() -> void:
	mana = mini(mana, max_mana())
	mana_changed.emit(mana, max_mana())
	equipment_changed.emit()
	stats_changed.emit()


## Takes off gear the current class can't wear (after choosing a class, or loading an old save).
func _remove_unwearable_gear() -> void:
	for worn_slot: int in equipped.keys():
		if ItemData.wear_problem(ItemData.find(equipped[worn_slot]), level, job) != "":
			unequip(worn_slot)


## Spends one ability point on a stat. Returns false if there are no points or no such stat.
func add_stat_point(stat_name: StringName) -> bool:
	if ability_points <= 0 or not stat_name in STAT_NAMES:
		return false
	ability_points -= 1
	stats[stat_name] = base_stat(stat_name) + 1
	if stat_name == &"focus":
		mana = mini(mana + mp_per_focus, max_mana())
		mana_changed.emit(mana, max_mana())
	stats_changed.emit()
	return true


## What one more point in a stat would change, without spending it: {"damage": Vector2i, "crit": float,
## "max_hp": int, "max_mp": int} for now ("before") and with the point ("after").
func preview_stat_point(stat_name: StringName) -> Dictionary:
	var before: Dictionary = _stat_snapshot()
	stats[stat_name] = base_stat(stat_name) + 1
	var after: Dictionary = _stat_snapshot()
	stats[stat_name] = base_stat(stat_name) - 1
	return {"before": before, "after": after}


func _stat_snapshot() -> Dictionary:
	return {"damage": damage_range(), "crit": crit_chance(), "max_hp": max_hp(), "max_mp": max_mana()}


## Spends every ability point on the class's main stat (the one that powers its damage). Returns
## how many were spent.
func auto_assign() -> int:
	var spent: int = 0
	var main: StringName = Jobs.main_stat(job)
	while ability_points > 0 and add_stat_point(main):
		spent += 1
	return spent


## Lowest and highest damage of a normal hit with the current stats. Your class decides which
## stat powers it (Might for Wanderers and Warriors, Focus for Mages, Finesse for Archers and Thieves).
## `extra_attack` is added to the weapon's attack (a throwing star's).
func damage_range(extra_attack: int = 0) -> Vector2i:
	var power: float = 1.0 + might_damage_bonus * stat(Jobs.main_stat(job))
	var high: int = int(round((attack_power() + extra_attack) * power * (1.0 + bonus(&"damage") / 100.0)))
	var mastery: float = minf(max_mastery, base_mastery + mastery_per_finesse * stat(&"finesse"))
	return Vector2i(maxi(1, int(round(high * mastery))), high)


func crit_chance() -> float:
	return clampf(base_crit_chance + crit_per_finesse * stat(&"finesse") + bonus(&"crit") / 100.0, 0.0, 1.0)


## Share of incoming damage blocked by buffs (0..max_defense_percent/100).
func defense() -> float:
	return clampf(bonus(&"defense") + gear_total(&"defense"), 0.0, max_defense_percent) / 100.0


## Movement speed multiplier from buffs and gear (1 = normal), never above MAX_SPEED.
func speed_multiplier() -> float:
	return minf(1.0 + (bonus(&"speed") + gear_total(&"speed")) / 100.0, MAX_SPEED)


## Jump power multiplier from buffs and gear (1 = normal), never above MAX_JUMP.
func jump_multiplier() -> float:
	return minf(1.0 + (bonus(&"jump") + gear_total(&"jump")) / 100.0, MAX_JUMP)


## Total bonus (percent) to `stat` from learned passives and running buffs.
func bonus(stat_name: StringName) -> float:
	var total: float = 0.0
	for skill_id: StringName in skill_ranks:
		var skill: SkillData = SkillData.find(skill_id)
		if skill == null:
			continue
		if skill.kind == SkillData.Kind.PASSIVE or (skill.kind == SkillData.Kind.BUFF and buffs.has(skill_id)):
			total += skill.bonus_at(stat_name, skill_ranks[skill_id], level)
	if stat_name == &"damage":
		total += renown_rank() * renown_damage_percent
	return total


func can_choose_job() -> bool:
	return job == Jobs.WANDERER and level >= Jobs.ADVANCE_LEVEL


## True once a classed hero at Jobs.PATH_LEVEL has finished Corran's trial and has no path yet.
func can_choose_path() -> bool:
	return job != Jobs.WANDERER and job_path == &"" and level >= Jobs.PATH_LEVEL \
		and quest_state(Jobs.PATH_TRIAL) == QUEST_DONE


## Takes one of your class's two paths (the 2nd job). Its skills join your class's; you keep every point spent.
func choose_path(new_path: StringName) -> bool:
	if not can_choose_path() or not Jobs.path_belongs(job, new_path):
		return false
	job_path = new_path
	check_progress.call_deferred()
	job_changed.emit(job)
	skills_changed.emit()
	stats_changed.emit()
	request_save()
	return true


## Becomes a Warrior (blade), Archer (wind), Thief or Mage (ink). You get skill points for this level and any levels past it.
func choose_job(new_job: StringName) -> bool:
	if not can_choose_job() or not new_job in Jobs.choosable():
		return false
	job = new_job
	check_progress.call_deferred()
	skill_points += skill_points_per_level * (1 + level - Jobs.ADVANCE_LEVEL)
	_remove_unwearable_gear()
	job_changed.emit(job)
	skills_changed.emit()
	stats_changed.emit()
	return true


## Changes Pell's look (hairstyle and colours) and saves it.
func set_look(new_look: Dictionary) -> void:
	look = Looks.sanitize(new_look)
	look_chosen = true
	look_changed.emit()
	request_save()


func skill_rank(skill_id: StringName) -> int:
	return skill_ranks.get(skill_id, 0)


## Spends a skill point on one of your class's skills. Returns false if you can't.
func add_skill_point(skill_id: StringName) -> bool:
	var skill: SkillData = SkillData.find(skill_id)
	if skill == null or skill_points <= 0 or not skill_id in Jobs.learnable(job, job_path):
		return false
	if skill.is_locked(level) or skill_rank(skill_id) >= skill.max_rank:
		return false
	skill_points -= 1
	skill_ranks[skill_id] = skill_rank(skill_id) + 1
	if skill_ranks[skill_id] == 1 and skill.is_active() and not skill_id in quick_slots:
		var empty: int = quick_slots.find(&"")
		if empty >= 0:
			set_quick_slot(empty, skill_id)
	skills_changed.emit()
	stats_changed.emit()
	mana_changed.emit(mini(mana, max_mana()), max_mana())
	return true


## The key slots as saved: {"<key code>": "<id>"}.
func key_slots_to_save() -> Dictionary:
	var out: Dictionary = {}
	for key: int in key_slots:
		out[str(key)] = String(key_slots[key])
	return out


## Reads saved key slots, keeping only real keys and skills or items that still exist.
static func key_slots_from_save(saved: Variant) -> Dictionary[int, StringName]:
	var out: Dictionary[int, StringName] = {}
	if not saved is Dictionary:
		return out
	for code: Variant in saved:
		var key: int = int(str(code)) if str(code).is_valid_int() else 0
		var id := StringName(str(saved[code]))
		if key > 0 and (SkillData.find(id) != null or ItemData.find(id) != null):
			out[key] = id
	return out


## Puts a skill or item on keyboard key `key` (&"" clears it).
func set_key_slot(key: int, id: StringName) -> void:
	if id == &"":
		key_slots.erase(key)
	else:
		key_slots[key] = id
	keys_changed.emit()
	request_save()


## Uses a service item (already taken from the bag by the caller). Returns "" when it worked, or why it
## can't be used (then the item should go back). Bag Expansions add slots, the pet comes along, the
## tomes give back every skill or ability point to spend again.
func use_service(item: ItemData) -> String:
	match item.service:
		&"bag_equip", &"bag_use", &"bag_etc":
			var kind: int = {&"bag_equip": ItemData.Kind.EQUIP, &"bag_use": ItemData.Kind.USE, &"bag_etc": ItemData.Kind.ETC}[item.service]
			if not inventory.expand(kind):
				return "Your %s tab can't grow any bigger." % ItemData.kind_name(kind as ItemData.Kind)
			request_save()
			return ""
		&"pet":
			if pet == item.id:
				return "Your %s is already with you." % item.display_name
			pet = item.id
			pet_changed.emit()
			request_save()
			return ""
		&"reset_skills":
			var spent: int = reset_skills()
			if spent == 0:
				return "You have no skill points spent."
			request_save()
			return ""
		&"reset_stats":
			var spent: int = reset_stats()
			if spent == 0:
				return "You have no ability points spent."
			request_save()
			return ""
	return "Nothing happens."


## What the HUD says after a service item worked.
func service_done_text(item: ItemData) -> String:
	match item.service:
		&"bag_equip", &"bag_use", &"bag_etc":
			var kind: int = {&"bag_equip": ItemData.Kind.EQUIP, &"bag_use": ItemData.Kind.USE, &"bag_etc": ItemData.Kind.ETC}[item.service]
			return "Your %s tab now holds %s items." % [ItemData.kind_name(kind as ItemData.Kind), Fmt.num(inventory.size_of(kind))]
		&"pet":
			return "A %s joins you! It picks up what you leave behind." % item.display_name
		&"reset_skills":
			return "Your skill points are back: %s to spend." % Fmt.num(skill_points)
		&"reset_stats":
			return "Your ability points are back: %s to spend." % Fmt.num(ability_points)
	return ""


## Gives back every skill point spent, to spend again. Returns how many came back.
func reset_skills() -> int:
	var back: int = 0
	for skill_id: StringName in skill_ranks.keys():
		back += skill_ranks[skill_id]
		skill_ranks.erase(skill_id)
		buffs.erase(skill_id)
		for i: int in QUICK_SLOT_COUNT:
			if quick_slots[i] == skill_id:
				quick_slots[i] = &""
		for key: int in key_slots.keys():
			if key_slots[key] == skill_id:
				key_slots.erase(key)
	skill_points += back
	quick_slots_changed.emit()
	skills_changed.emit()
	stats_changed.emit()
	mana = mini(mana, max_mana())
	mana_changed.emit(mana, max_mana())
	return back


## Gives back every ability point put into stats (each stat goes back to its start). Returns how many.
func reset_stats() -> int:
	var back: int = 0
	for stat_name: StringName in STAT_NAMES:
		back += maxi(0, base_stat(stat_name) - starting_stat)
		stats[stat_name] = starting_stat
	ability_points += back
	stats_changed.emit()
	mana = mini(mana, max_mana())
	mana_changed.emit(mana, max_mana())
	return back


## Extra jumps in the air from learned skills (Air Step gets one more at a high level).
func extra_air_jumps() -> int:
	var total: int = 0
	for skill_id: StringName in skill_ranks:
		var skill: SkillData = SkillData.find(skill_id)
		if skill != null and skill_ranks[skill_id] > 0 and skill.bonus_stat == &"air_jump":
			total += skill.extra_uses(level)
	return total


## Skills too high for the character's level give their points back (old saves from before movement
## skills opened at Jobs.MOBILITY_LEVEL): the points return, the skill leaves the quick slots.
func _refund_locked_skills() -> void:
	for skill_id: StringName in skill_ranks.keys():
		var skill: SkillData = SkillData.find(skill_id)
		if skill == null or not skill.is_locked(level):
			continue
		skill_points += skill_ranks[skill_id]
		skill_ranks.erase(skill_id)
		buffs.erase(skill_id)
		for i: int in QUICK_SLOT_COUNT:
			if quick_slots[i] == skill_id:
				quick_slots[i] = &""


## Announces movement skills that open or grow at `new_level` (see skills_grew).
func _announce_growth(new_level: int) -> void:
	var unlocked: Array[StringName] = []
	var grown: Array[StringName] = []
	for skill_id: StringName in Jobs.mobility_skills(job, job_path):
		var skill: SkillData = SkillData.find(skill_id)
		if skill.unlock_level == new_level:
			unlocked.append(skill_id)
		elif skill_rank(skill_id) > 0 and (skill.growth_stage(new_level) > skill.growth_stage(new_level - 1)
				or skill.extra_uses(new_level) > skill.extra_uses(new_level - 1)):
			grown.append(skill_id)
	if not unlocked.is_empty() or not grown.is_empty():
		skills_grew.emit(new_level, unlocked, grown)


## Starts (or refreshes) a buff skill.
func apply_buff(skill_id: StringName) -> void:
	var skill: SkillData = SkillData.find(skill_id)
	if skill == null or skill.kind != SkillData.Kind.BUFF:
		return
	buffs[skill_id] = skill.duration_at(level)
	buffs_changed.emit()
	stats_changed.emit()


## Rolls one hit: [damage, is_critical].
func roll_damage(rng: RandomNumberGenerator, extra_attack: int = 0) -> Array:
	var spread: Vector2i = damage_range(extra_attack)
	var amount: int = rng.randi_range(spread.x, spread.y)
	var critical: bool = rng.randf() < crit_chance()
	if critical:
		amount = int(round(amount * crit_multiplier))
	return [amount, critical]


## Empty when these stars can be thrown now; otherwise why not.
func star_problem(star: ItemData) -> String:
	if star == null or not star.is_star():
		return "Those aren't throwing stars."
	if job != Jobs.THIEF:
		return "Only Thieves can throw stars."
	if level < star.required_level:
		return "Needs level %d." % star.required_level
	return ""


## The stars the next throw uses: the chosen ones while you have them, else the first stack in the
## bag you can throw. Null when there are none.
func current_star() -> ItemData:
	var chosen: ItemData = ItemData.find(star_id)
	if chosen != null and inventory.count_of(star_id) > 0 and star_problem(chosen) == "":
		return chosen
	for item_id: StringName in inventory.item_ids():
		var item: ItemData = ItemData.find(item_id)
		if item != null and item.is_star() and star_problem(item) == "":
			return item
	return null


## Chooses which stars to throw. Returns "" on success, or why not.
func choose_star(item_id: StringName) -> String:
	var problem: String = star_problem(ItemData.find(item_id))
	if problem == "":
		star_id = item_id
		quick_slots_changed.emit()  # the HUD's star counter listens
	return problem


## Adds up to `amount` mana (never above the maximum). Returns how much was added.
func restore_mana(amount: int) -> int:
	var added: int = clampi(amount, 0, max_mana() - mana)
	if added > 0:
		mana += added
		mana_changed.emit(mana, max_mana())
	return added


## Spends `amount` mana if there is enough. Returns false (and spends nothing) otherwise.
func spend_mana(amount: int) -> bool:
	if amount > mana:
		return false
	mana -= amount
	mana_changed.emit(mana, max_mana())
	return true


func set_quick_slot(index: int, item_id: StringName) -> void:
	if index < 0 or index >= QUICK_SLOT_COUNT:
		return
	for i: int in QUICK_SLOT_COUNT:  # an item sits on one slot at a time
		if quick_slots[i] == item_id:
			quick_slots[i] = &""
	quick_slots[index] = item_id
	quick_slots_changed.emit()


## Dying costs death_xp_loss of this level's EXP bar, but EXP never goes below 0, so no level is lost.
## Returns how much was lost.
func lose_death_xp() -> int:
	var lost: int = mini(xp, death_xp_penalty(level))
	if lost <= 0:
		return 0
	xp -= lost
	xp_changed.emit(level, xp, xp_to_next(level))
	return lost


## The most EXP a death can cost at `at_level` (a share of that level's bar, at least 1).
func death_xp_penalty(at_level: int) -> int:
	if death_xp_loss <= 0.0:
		return 0
	return maxi(1, int(round(xp_to_next(at_level) * death_xp_loss)))


## Adds experience and levels up as many times as it fills the bar. Returns levels gained.
func add_xp(amount: int) -> int:
	if amount <= 0:
		return 0
	xp += amount
	var gained: int = 0
	# One gain gives at most one level; what's left over stops just short of the next one.
	if xp >= xp_to_next(level):
		xp = mini(xp - xp_to_next(level), carry_limit(level + 1))
		level += 1
		gained = 1
		ability_points += ability_points_per_level
		if job != Jobs.WANDERER and level >= Jobs.ADVANCE_LEVEL:
			skill_points += skill_points_per_level
		mana = max_mana()
		leveled_up.emit(level)
		_announce_growth(level)
	xp_changed.emit(level, xp, xp_to_next(level))
	if gained > 0:
		mana_changed.emit(mana, max_mana())
		stats_changed.emit()
		if job != Jobs.WANDERER:
			skills_changed.emit()
		check_progress()
	return gained


## The most EXP a gain may leave on `at_level`'s bar (xp_carry_cap of it), so the next level needs more play.
func carry_limit(at_level: int) -> int:
	return int(floor(xp_to_next(at_level) * xp_carry_cap))


func reset() -> void:
	star_id = &""
	progress = Progress.new()
	quests.clear()
	bosses_defeated.clear()
	boss_times.clear()
	pet = &""
	key_slots.clear()
	quests_changed.emit()
	level = 1
	xp = 0
	stats.clear()
	for stat_name: StringName in STAT_NAMES:
		stats[stat_name] = starting_stat
	ability_points = 0
	job = Jobs.WANDERER
	job_path = &""
	character_name = "Pell"
	look = Looks.default_look()
	look_chosen = false
	look_changed.emit()
	skill_points = 0
	skill_ranks.clear()
	buffs.clear()
	equipped.clear()
	equipped_bonus.clear()
	equipped_extra.clear()
	equipment_changed.emit()
	stats_changed.emit()
	job_changed.emit(job)
	skills_changed.emit()
	buffs_changed.emit()
	mana = max_mana()
	xp_changed.emit(level, xp, xp_to_next(level))
	mana_changed.emit(mana, max_mana())
	embers = 0
	abilities = {}
	checkpoint_room = ""
	checkpoint_position = Vector2.ZERO
	location_room = ""
	location_position = Vector2.ZERO
	visited_rooms.clear()
	saved_hp = -1
	lost_embers = 0
	lost_embers_room = ""
	lost_embers_position = Vector2.ZERO
	embers_changed.emit(embers)
	lost_embers_changed.emit()
	inventory.clear()
	_empty_storage()
	for item_id: StringName in starting_items:
		inventory.add(ItemData.find(item_id), starting_items[item_id])
	quick_slots.assign(starting_quick_slots)
	quick_slots.resize(QUICK_SLOT_COUNT)
	quick_slots_changed.emit()


func to_dict() -> Dictionary:
	return {
		"version": SAVE_VERSION,
		"level": level,
		"xp": xp,
		"mana": mana,
		"stats": stats.duplicate(),
		"ability_points": ability_points,
		"name": character_name,
		"job": String(job),
		"path": String(job_path),
		"look": look.duplicate(),
		"look_chosen": look_chosen,
		"skill_points": skill_points,
		"skill_ranks": skill_ranks.duplicate(),
		"embers": embers,
		"abilities": abilities.keys().map(func(a: Variant) -> String: return str(a)),
		"checkpoint_room": checkpoint_room,
		"checkpoint_position": [checkpoint_position.x, checkpoint_position.y],
		"location_room": location_room,
		"location_position": [location_position.x, location_position.y],
		"visited_rooms": visited_rooms.duplicate(),
		"hp": saved_hp,
		"lost_embers": lost_embers,
		"lost_embers_room": lost_embers_room,
		"lost_embers_position": [lost_embers_position.x, lost_embers_position.y],
		"inventory": inventory.to_dict(),
		"storage": storage.to_dict(),
		"equipped": _equipped_to_dict(),
		"equipped_bonus": _equipped_bonus_to_dict(),
		"equipped_extra": _equipped_extra_to_dict(),
		"quick_slots": quick_slots.map(func(q: StringName) -> String: return String(q)),
		"quests": _quests_to_dict(),
		"bosses": bosses_defeated.duplicate(),
		"boss_times": boss_times.duplicate(),
		"pet": String(pet),
		"key_slots": key_slots_to_save(),
		"star": String(star_id),
		"progress": progress.to_dict(),
	}


func from_dict(data: Dictionary) -> void:
	reset()
	_loading = true
	level = maxi(1, int(data.get("level", 1)))
	xp = int(data.get("xp", 0))
	var saved_stats: Variant = data.get("stats")
	if saved_stats is Dictionary:
		for stat_name: StringName in STAT_NAMES:
			stats[stat_name] = int(saved_stats.get(String(stat_name), starting_stat))
	ability_points = int(data.get("ability_points", 0))
	progress = Progress.from_dict(data.get("progress"))
	var saved_job: StringName = StringName(str(data.get("job", Jobs.WANDERER)))
	job = saved_job if Jobs.INFO.has(saved_job) else Jobs.WANDERER
	var saved_path: StringName = StringName(str(data.get("path", "")))
	job_path = saved_path if Jobs.path_belongs(job, saved_path) else &""
	character_name = clean_name(str(data.get("name", "Pell")))
	# Saves from before looks existed keep the first Pell's look and don't ask again.
	look = Looks.sanitize(data.get("look"))
	look_chosen = bool(data.get("look_chosen", true))
	look_changed.emit()
	skill_points = int(data.get("skill_points", 0))
	var saved_ranks: Variant = data.get("skill_ranks")
	if saved_ranks is Dictionary:
		for skill_id: Variant in saved_ranks:
			if SkillData.find(StringName(str(skill_id))) != null:
				skill_ranks[StringName(str(skill_id))] = int(saved_ranks[skill_id])
	stats_changed.emit()
	job_changed.emit(job)
	skills_changed.emit()
	mana = clampi(int(data.get("mana", max_mana())), 0, max_mana())
	xp_changed.emit(level, xp, xp_to_next(level))
	mana_changed.emit(mana, max_mana())
	embers = int(data.get("embers", 0))
	for ability: Variant in data.get("abilities", []):
		abilities[StringName(str(ability))] = true
	checkpoint_room = str(data.get("checkpoint_room", ""))
	checkpoint_position = _to_vector(data.get("checkpoint_position", [0, 0]))
	location_room = str(data.get("location_room", ""))
	var saved_visits: Variant = data.get("visited_rooms")
	if saved_visits is Array:
		for room: Variant in saved_visits:
			mark_visited(str(room))
	location_position = _to_vector(data.get("location_position", [0, 0]))
	saved_hp = int(data.get("hp", -1))
	lost_embers = int(data.get("lost_embers", 0))
	lost_embers_room = str(data.get("lost_embers_room", ""))
	lost_embers_position = _to_vector(data.get("lost_embers_position", [0, 0]))
	embers_changed.emit(embers)
	lost_embers_changed.emit()
	if data.get("inventory") is Dictionary:
		inventory.from_dict(data["inventory"])
	_empty_storage()
	if data.get("storage") is Dictionary:  # save version 6 on
		storage.from_dict(data["storage"])
	var saved_gear: Variant = data.get("equipped")
	if saved_gear is Dictionary:
		for slot_name: Variant in saved_gear:
			var at: int = ItemData.SLOT_NAMES.find(str(slot_name))
			var item: ItemData = ItemData.find(StringName(str(saved_gear[slot_name])))
			if at > 0 and item != null and item.slot == at:
				equipped[at] = item.id
		var saved_rolls: Variant = data.get("equipped_bonus")
		if saved_rolls is Dictionary:
			for slot_name: Variant in saved_rolls:
				var at: int = ItemData.SLOT_NAMES.find(str(slot_name))
				if equipped.has(at):
					_set_worn_bonus(at, GearRolls.clean(saved_rolls[slot_name]))
		var saved_upgrades: Variant = data.get("equipped_extra")
		if saved_upgrades is Dictionary:
			for slot_name: Variant in saved_upgrades:
				var at: int = ItemData.SLOT_NAMES.find(str(slot_name))
				if equipped.has(at):
					_set_worn_extra(at, Upgrades.clean(saved_upgrades[slot_name]))
		_gear_changed()
		# Gear the class can no longer wear goes back in the bag (Thieves' swords from before their daggers).
		_remove_unwearable_gear()
	var saved_slots: Variant = data.get("quick_slots")
	if saved_slots is Array:
		for i: int in mini(QUICK_SLOT_COUNT, (saved_slots as Array).size()):
			quick_slots[i] = StringName(str(saved_slots[i]))
	_refund_locked_skills()
	quick_slots_changed.emit()
	skills_changed.emit()
	star_id = StringName(str(data.get("star", "")))
	var saved_bosses: Variant = data.get("bosses")
	if saved_bosses is Dictionary:
		for boss_id: Variant in saved_bosses:
			bosses_defeated[StringName(str(boss_id))] = maxi(0, int(saved_bosses[boss_id]))
	key_slots = key_slots_from_save(data.get("key_slots", {}))  # version 4 on
	pet = StringName(str(data.get("pet", "")))  # version 3 on
	if pet != &"" and ItemData.find(pet) == null:
		pet = &""
	var saved_times: Variant = data.get("boss_times")  # version 2 on; earlier saves: no boss is waiting
	if saved_times is Dictionary:
		for boss_id: Variant in saved_times:
			boss_times[str(boss_id)] = float(saved_times[boss_id])
	var saved_quests: Variant = data.get("quests")
	if saved_quests is Dictionary:
		for quest_id: Variant in saved_quests:
			var entry: Variant = saved_quests[quest_id]
			if QuestData.find(StringName(str(quest_id))) != null and entry is Dictionary:
				quests[StringName(str(quest_id))] = {"state": clampi(int(entry.get("state", QUEST_NONE)), QUEST_NONE, QUEST_DONE),
					"kills": maxi(0, int(entry.get("kills", 0)))}
		quests_changed.emit()
	_loading = false
	check_progress()


func _quests_to_dict() -> Dictionary:
	var out: Dictionary = {}
	for quest_id: StringName in quests:
		out[String(quest_id)] = quests[quest_id].duplicate()
	return out


# ---------------------------------------------------------------- quests

func quest_state(quest_id: StringName) -> int:
	return int(quests.get(quest_id, {}).get("state", QUEST_NONE))


## True if `quest` can be taken now: not taken yet, level high enough, earlier quest finished.
func can_take_quest(quest: QuestData) -> bool:
	return quest_state(quest.id) == QUEST_NONE and level >= quest.min_level \
		and (quest.requires == &"" or quest_state(quest.requires) == QUEST_DONE) \
		and (not quest.needs_class or job != Jobs.WANDERER)


## Takes a quest; a delivery puts the parcel in your bag. Returns false if it can't be taken.
func accept_quest(quest_id: StringName) -> bool:
	var quest: QuestData = QuestData.find(quest_id)
	if quest == null or not can_take_quest(quest):
		return false
	quests[quest_id] = {"state": QUEST_ACTIVE, "kills": 0}
	if quest.kind == QuestData.Kind.DELIVER and quest.parcel != &"":
		inventory.add(ItemData.find(quest.parcel), 1)
	quests_changed.emit()
	return true


## How far along an active quest is: kills for a hunt, items in the bag for the others.
func quest_progress(quest: QuestData) -> int:
	match quest.kind:
		QuestData.Kind.SLAY:
			return int(quests.get(quest.id, {}).get("kills", 0))
		QuestData.Kind.COLLECT:
			return inventory.count_of(quest.target)
	return mini(inventory.count_of(quest.parcel), 1)


func quest_ready(quest: QuestData) -> bool:
	return quest_state(quest.id) == QUEST_ACTIVE and quest_progress(quest) >= quest.count


## Remembers that a boss was defeated (it also counts for hunting quests through record_kill).
func record_boss(boss_id: StringName) -> void:
	if boss_id == &"":
		return
	bosses_defeated[boss_id] = int(bosses_defeated.get(boss_id, 0)) + 1
	boss_times[String(boss_id)] = Time.get_unix_time_from_system()
	quests_changed.emit()
	record(&"bosses")


## Seconds until boss `boss_id` can be fought again, `period` seconds after its last defeat (0 = now).
func boss_wait_left(boss_id: StringName, period: float) -> float:
	return boss_wait(boss_times.get(String(boss_id), -1.0), period, Time.get_unix_time_from_system())


## Wait left from a defeat at `defeated_at` (unix s, negative = never). A clock set back never makes it longer.
static func boss_wait(defeated_at: float, period: float, now: float) -> float:
	if defeated_at < 0.0:
		return 0.0
	return clampf(defeated_at + period - now, 0.0, period)


func has_defeated(boss_id: StringName) -> bool:
	return int(bosses_defeated.get(boss_id, 0)) > 0


## Counts a defeated creature for every active hunt that wants it (and for achievements and challenges).
func record_kill(enemy_kind: StringName) -> void:
	if enemy_kind == &"":
		return
	progress.note_kill(enemy_kind)
	record(&"kills")
	for quest_id: StringName in quests:
		var quest: QuestData = QuestData.find(quest_id)
		if quest == null or quest.kind != QuestData.Kind.SLAY or quest.target != enemy_kind:
			continue
		var entry: Dictionary = quests[quest_id]
		if int(entry["state"]) != QUEST_ACTIVE or int(entry["kills"]) >= quest.count:
			continue
		entry["kills"] = int(entry["kills"]) + 1
		quest_progressed.emit(quest, quest.progress_line(int(entry["kills"])))
		quests_changed.emit()


## The class prize the last handed-in quest gave: [ItemData, count] (empty if the bag was full).
var last_quest_prize: Array = []


## Hands in a finished quest: takes the items it asked for and gives the rewards.
func complete_quest(quest_id: StringName) -> bool:
	var quest: QuestData = QuestData.find(quest_id)
	if quest == null or not quest_ready(quest):
		return false
	match quest.kind:
		QuestData.Kind.COLLECT:
			inventory.remove(quest.target, quest.count)
		QuestData.Kind.DELIVER:
			inventory.remove(quest.parcel, 1)
	quests[quest_id]["state"] = QUEST_DONE
	last_quest_prize = []
	for i: int in quest.reward_items.size():
		var item: ItemData = ItemData.find(quest.reward_items[i])
		# Gear this class can't wear is no use without trading, so it is left out.
		if item != null and not (item.is_gear() and not item.jobs.is_empty() and not job in item.jobs):
			var amount: int = quest.reward_counts[i] if i < quest.reward_counts.size() else 1
			give_item(item, amount)
			progress.note_item(item.id, amount)
	var prize: Array = QuestRewards.get_default().pick(job, quest.min_level, level, _rng)
	var prize_item: ItemData = prize[0]
	if prize_item != null:
		var left: int = give_item(prize_item, int(prize[1]))
		if left < int(prize[1]):
			progress.note_item(prize_item.id, int(prize[1]) - left)
			last_quest_prize = [prize_item, int(prize[1]) - left]
		if left > 0:
			add_embers(prize_item.price * left)
	add_embers(quest.reward_embers)
	quests_changed.emit()
	add_xp(quest.reward_xp)
	record(&"quests")
	return true


func _equipped_extra_to_dict() -> Dictionary:
	var out: Dictionary = {}
	for worn_slot: int in equipped_extra:
		out[ItemData.SLOT_NAMES[worn_slot]] = Upgrades.to_save(equipped_extra[worn_slot])
	return out


func _equipped_bonus_to_dict() -> Dictionary:
	var out: Dictionary = {}
	for worn_slot: int in equipped_bonus:
		out[ItemData.SLOT_NAMES[worn_slot]] = GearRolls.to_save(equipped_bonus[worn_slot])
	return out


func _equipped_to_dict() -> Dictionary:
	var out: Dictionary = {}
	for worn_slot: int in equipped:
		out[ItemData.SLOT_NAMES[worn_slot]] = String(equipped[worn_slot])
	return out


## The save file of a character slot (1..SLOT_COUNT).
static func slot_path(slot_number: int) -> String:
	return "user://save_slot_%d.json" % slot_number


## A tidy character name: trimmed, plain letters, digits and spaces, at most NAME_MAX_LENGTH long;
## empty becomes "Pell".
static func clean_name(text: String) -> String:
	var out: String = ""
	for letter: String in text.strip_edges():
		var code: int = letter.unicode_at(0)
		if code >= 32 and code < 127:
			out += letter
	out = out.strip_edges().left(NAME_MAX_LENGTH).strip_edges()
	return out if out != "" else "Pell"


## Moves the save from before character slots into slot 1 (if slot 1 is still empty).
func migrate_old_save(old_path: String = SAVE_PATH, new_path: String = slot_path(1)) -> void:
	if FileAccess.file_exists(old_path) and not FileAccess.file_exists(new_path):
		DirAccess.rename_absolute(ProjectSettings.globalize_path(old_path), ProjectSettings.globalize_path(new_path))


## What the character-select screen shows for a slot: {} when empty, else name, job, level and look.
func slot_summary(slot_number: int, path: String = "") -> Dictionary:
	var file_path: String = path if path != "" else slot_path(slot_number)
	if not FileAccess.file_exists(file_path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(file_path))
	if not parsed is Dictionary:
		return {}
	var saved_job: StringName = StringName(str(parsed.get("job", Jobs.WANDERER)))
	var saved_path: StringName = StringName(str(parsed.get("path", "")))
	return {
		"path": saved_path if Jobs.path_belongs(saved_job, saved_path) else &"",
		"name": clean_name(str(parsed.get("name", "Pell"))),
		"job": saved_job if Jobs.INFO.has(saved_job) else Jobs.WANDERER,
		"level": maxi(1, int(parsed.get("level", 1))),
		"look": Looks.sanitize(parsed.get("look")),
		"equipped": _saved_equipment(parsed.get("equipped")),
	}


## The gear a save says is worn (slot -> item id), keeping only items that exist and fit their slot.
static func _saved_equipment(saved: Variant) -> Dictionary:
	var out: Dictionary = {}
	if saved is Dictionary:
		for slot_name: Variant in saved:
			var at: int = ItemData.SLOT_NAMES.find(str(slot_name))
			var item: ItemData = ItemData.find(StringName(str(saved[slot_name])))
			if at > 0 and item != null and item.slot == at:
				out[at] = item.id
	return out


## Starts a new character: a fresh game as the chosen class, look and name.
## Class skills open at level ADVANCE_LEVEL, as they would for a Wanderer who chose then.
func start_new_character(new_name: String, new_job: StringName, new_look: Dictionary) -> void:
	reset()
	character_name = clean_name(new_name)
	if new_job in Jobs.choosable():
		job = new_job
		job_changed.emit(job)
		skills_changed.emit()
	set_look(new_look)


func save_game(path: String = "") -> Error:
	if path == "":
		path = slot_path(slot)
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify(to_dict(), "\t"))
	return OK


## Loads a save if one exists. Returns false when there is no valid save.
func load_game(path: String = "") -> bool:
	if path == "":
		path = slot_path(slot)
	if not FileAccess.file_exists(path):
		return false
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		return false
	from_dict(parsed)
	return true


func delete_save(path: String = "") -> void:
	if path == "":
		path = slot_path(slot)
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))


func _to_vector(value: Variant) -> Vector2:
	if value is Array and value.size() == 2:
		return Vector2(float(value[0]), float(value[1]))
	return Vector2.ZERO


# ---- Progress: achievements, daily challenges, the collection log ----

## The value an achievement or challenge counter stands at now.
func progress_value(counter: StringName) -> int:
	match counter:
		&"level":
			return level
		&"job":
			return 0 if job == Jobs.WANDERER else 1
		&"path":
			return 1 if job_path != &"" else 0
		&"rooms":
			return visited_rooms.size()
		&"kinds":
			return progress.kills_by_kind.keys().filter(func(k: Variant) -> bool:
				return not bosses_defeated.has(String(k)) and not bosses_defeated.has(k)).size()
		&"items":
			return progress.items_found.size()
		&"renown":
			return renown_rank()
		&"boss_kinds":
			return bosses_defeated.keys().filter(func(k: Variant) -> bool: return int(bosses_defeated[k]) > 0).size()
	if String(counter).begins_with("boss:"):
		var boss_id: String = String(counter).trim_prefix("boss:")
		return int(bosses_defeated.get(boss_id, bosses_defeated.get(StringName(boss_id), 0)))
	return progress.count(counter)


## Adds to a counter (kills, pickups, casts...) and gives any achievements or challenges it finishes.
func record(counter: StringName, amount: int = 1) -> void:
	progress.add(counter, amount)
	check_progress()


## Counts items found on the ground (the collection log and the "pick up" challenge).
func record_pickup(item: ItemData, amount: int) -> void:
	if item == null or amount <= 0:
		return
	progress.note_item(item.id, amount)
	record(&"pickups", amount)


func renown_rank() -> int:
	return Achievements.renown_rank(progress.unlocked.size())


func is_unlocked(achievement_id: StringName) -> bool:
	return progress.unlocked.has(achievement_id)


func today() -> String:
	return day_override if day_override != "" else Time.get_date_string_from_system()


## Rolls today's three challenges if the day has changed.
func refresh_daily() -> void:
	var day: String = today()
	if progress.daily_date == day:
		return
	progress.daily_date = day
	progress.daily_ids = Dailies.pick(day, job)
	progress.daily_targets.clear()
	progress.daily_starts.clear()
	for id: StringName in progress.daily_ids:
		var entry: Array = Dailies.find(id)
		progress.daily_targets.append(Dailies.target_for(entry, level))
		progress.daily_starts.append(progress_value(entry[2]))
	progress.daily_done.clear()
	progress.daily_chest = false
	progress_changed.emit()


## [text, done, target, finished] for each of today's challenges.
func daily_lines() -> Array[Array]:
	refresh_daily()
	var out: Array[Array] = []
	for i: int in progress.daily_ids.size():
		var entry: Array = Dailies.find(progress.daily_ids[i])
		var now: int = progress.daily_progress(i, progress_value(entry[2]))
		out.append([Dailies.text(entry, progress.daily_targets[i]), now, progress.daily_targets[i],
			progress.daily_ids[i] in progress.daily_done])
	return out


## Unlocks reached achievements and finished challenges and gives their rewards. Safe to call often.
func check_progress() -> void:
	if _checking_progress or _loading or not progress_enabled:
		return
	_checking_progress = true
	refresh_daily()
	var changed: bool = true
	var any: bool = false
	while changed:
		changed = _check_achievements() or _check_dailies()
		any = any or changed
	_checking_progress = false
	if any:
		request_save()
	progress_changed.emit()


func _check_achievements() -> bool:
	var found: bool = false
	for entry: Array in Achievements.LIST:
		var id: StringName = entry[0]
		if progress.unlocked.has(id) or progress_value(Achievements.counter(entry)) < Achievements.target(entry):
			continue
		progress.unlocked[id] = today()
		found = true
		add_embers(Achievements.reward_embers(entry), false)
		var item: ItemData = ItemData.find(Achievements.reward_item(entry))
		if item != null:
			give_item(item, Achievements.reward_count(entry))
		achievement_unlocked.emit(id)
	return found


func _check_dailies() -> bool:
	var found: bool = false
	for i: int in progress.daily_ids.size():
		var id: StringName = progress.daily_ids[i]
		var entry: Array = Dailies.find(id)
		if id in progress.daily_done or entry.is_empty():
			continue
		if progress.daily_progress(i, progress_value(entry[2])) < progress.daily_targets[i]:
			continue
		progress.daily_done.append(id)
		progress.add(&"dailies")
		found = true
		var gift: int = Dailies.reward_embers(level)
		var gained_xp: int = int(xp_to_next(level) * daily_xp_share)
		add_embers(gift, false)
		add_xp(gained_xp)
		daily_finished.emit(Dailies.text(entry, progress.daily_targets[i]) + ": done!",
			"+%s embers, +%s EXP" % [Fmt.num(gift), Fmt.num(gained_xp)])
	if not progress.daily_ids.is_empty() and progress.daily_done.size() == progress.daily_ids.size() \
			and not progress.daily_chest:
		progress.daily_chest = true
		found = true
		var day: String = today()
		progress.streak = progress.streak + 1 if progress.last_full_day == Dailies.day_before(day) else 1
		progress.last_full_day = day
		progress.counts[&"best_streak"] = maxi(progress.count(&"best_streak"), progress.streak)
		var scroll: ItemData = ItemData.find(Dailies.CHEST_SCROLLS[_rng.randi_range(0, Dailies.CHEST_SCROLLS.size() - 1)])
		give_item(scroll, 1)
		var tonic: ItemData = ItemData.find(&"forest_tonic" if level >= 25 else &"glow_tonic")
		give_item(tonic, 5)
		daily_finished.emit("All three done! Bonus chest", "%s and 5 x %s.  Streak: %d day%s" % [
			scroll.display_name, tonic.display_name, progress.streak, "" if progress.streak == 1 else "s"])
	return found
