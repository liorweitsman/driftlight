class_name QuestData
extends Resource
## One quest a townsperson gives: hunt some creatures, bring some items, or deliver something to
## someone else. Quest files live in data/quests/ and are written by tools/data/build_quests.py.
## Progress is kept in GameState (accept_quest, record_kill, complete_quest).

enum Kind { SLAY, COLLECT, DELIVER }

const FOLDER: String = "res://data/quests/"

@export var id: StringName = &""
@export var title: String = ""
## The townsperson who gives it (their display name).
@export var giver: String = ""
@export var kind: Kind = Kind.SLAY
## What counts: an enemy kind for SLAY (e.g. &"hush"), an item id for COLLECT.
@export var target: StringName = &""
## How many kills or items it needs (DELIVER: 1).
@export var count: int = 1
## The item you're given to carry (DELIVER only).
@export var parcel: StringName = &""
## Who you hand it in to (empty = the giver).
@export var turn_in: String = ""
## Lowest level that can take it.
@export var min_level: int = 1
## A quest that must be finished first (empty = none).
@export var requires: StringName = &""
## Only a hero with a class (not a Wanderer) can take it, e.g. the 2nd-job trial.
@export var needs_class: bool = false
## Part of the main story: offered before other quests, marked in blue, listed first in the log.
@export var story: bool = false
@export_multiline var offer_text: String = ""
@export_multiline var progress_text: String = ""
@export_multiline var done_text: String = ""
@export_group("Rewards")
@export var reward_xp: int = 0
@export var reward_embers: int = 0
@export var reward_items: Array[StringName] = []
@export var reward_counts: Array[int] = []

static var _cache: Dictionary = {}
static var _all: Array[QuestData] = []


static func find(quest_id: StringName) -> QuestData:
	if quest_id == &"":
		return null
	if _cache.has(quest_id):
		return _cache[quest_id]
	var path: String = FOLDER + String(quest_id) + ".tres"
	if not ResourceLoader.exists(path):
		return null
	var quest: QuestData = load(path)
	_cache[quest_id] = quest
	return quest


## Every quest, in file-name order (exported builds list files as name.tres.remap).
static func all() -> Array[QuestData]:
	if _all.is_empty():
		for file: String in DirAccess.get_files_at(FOLDER):
			var name: String = file.trim_suffix(".remap")
			if name.ends_with(".tres"):
				var quest: QuestData = find(StringName(name.get_basename()))
				if quest != null:
					_all.append(quest)
	return _all


## The title as shown in windows and messages, e.g. "[Story] The Dimming Lights".
func shown_title() -> String:
	return "[Story] " + title if story else title


## Every quest, story quests first (each group in file-name order).
static func in_offer_order() -> Array[QuestData]:
	var out: Array[QuestData] = []
	var story: Array[QuestData] = []
	for quest: QuestData in all():
		if quest.story:
			story.append(quest)
	# Story steps in chain order (file names sort "story_10" before "story_2", so follow `requires`).
	story.sort_custom(func(a: QuestData, b: QuestData) -> bool: return _chain_depth(a) < _chain_depth(b))
	out.append_array(story)
	for quest: QuestData in all():
		if not quest.story:
			out.append(quest)
	return out


## How many quests come before this one along its `requires` chain.
static func _chain_depth(quest: QuestData) -> int:
	var depth: int = 0
	var step: QuestData = quest
	while step != null and step.requires != &"" and depth < 100:
		step = find(step.requires)
		depth += 1
	return depth


## The person you hand it in to.
func turn_in_name() -> String:
	return turn_in if turn_in != "" else giver


## e.g. "Hush defeated: 3/8", "Glass Shard: 4/10", "Deliver the parcel to Mira".
func progress_line(progress: int) -> String:
	match kind:
		Kind.SLAY:
			return "%s defeated: %d/%d" % [String(target).capitalize(), mini(progress, count), count]
		Kind.COLLECT:
			var item: ItemData = ItemData.find(target)
			return "%s: %d/%d" % [item.display_name if item != null else String(target), mini(progress, count), count]
	return "Bring it to %s" % turn_in_name()


## e.g. "120 EXP, 40 embers, Glow Tonic x3, and a Thief prize (weapon, gear or scrolls)".
## With `job`, gear that class can't wear is left out, as it is when the quest is handed in.
func rewards_text(job: StringName = &"") -> String:
	var parts: Array[String] = []
	if reward_xp > 0:
		parts.append("%s EXP" % Fmt.num(reward_xp))
	if reward_embers > 0:
		parts.append("%s embers" % Fmt.num(reward_embers))
	for i: int in reward_items.size():
		var item: ItemData = ItemData.find(reward_items[i])
		var n: int = reward_counts[i] if i < reward_counts.size() else 1
		if item != null and not (job != &"" and item.is_gear() and not item.jobs.is_empty() and not job in item.jobs):
			parts.append(item.display_name + (" x%d" % n if n > 1 else ""))
	if job != &"":
		parts.append("a random %s prize (weapon, gear or scrolls)" % Jobs.name_of(job))
	return ", ".join(parts)
