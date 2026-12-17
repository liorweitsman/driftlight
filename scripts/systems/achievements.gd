class_name Achievements
extends RefCounted
## Milestones to strive for. Each watches one counter (see GameState.progress_value) and unlocks when
## it reaches its target, giving its reward at once: embers and sometimes an item. Every
## RENOWN_STEP unlocked achievements raise your Renown rank, which adds to your damage for good.

## [id, title, what to do, counter, target, embers, item id, item count]
const LIST: Array[Array] = [
	[&"lv_10", "Finding Your Feet", "Reach level 10.", &"level", 10, 200, &"scroll_weapon_60", 1],
	[&"lv_20", "Steady Climb", "Reach level 20.", &"level", 20, 600, &"scroll_weapon_60", 2],
	[&"lv_30", "Halfway to the Sky", "Reach level 30.", &"level", 30, 1500, &"scroll_weapon_10", 1],
	[&"lv_40", "High Winds", "Reach level 40.", &"level", 40, 3000, &"scroll_weapon_10", 2],
	[&"lv_50", "Above the Clouds", "Reach level 50.", &"level", 50, 6000, &"scroll_weapon_10", 3],
	[&"job_1", "A Calling", "Choose a class at Corran's.", &"job", 1, 300, &"kelp_tonic", 10],
	[&"path_1", "The Second Path", "Choose your 2nd-job path.", &"path", 1, 2000, &"scroll_weapon_10", 2],
	[&"kills_10", "First Hunt", "Defeat 10 creatures.", &"kills", 10, 50, &"kelp_tonic", 5],
	[&"kills_100", "Field Warden", "Defeat 100 creatures.", &"kills", 100, 250, &"glow_tonic", 5],
	[&"kills_500", "Seasoned Hunter", "Defeat 500 creatures.", &"kills", 500, 800, &"scroll_weapon_60", 1],
	[&"kills_2000", "Scourge of the Wilds", "Defeat 2,000 creatures.", &"kills", 2000, 3000, &"scroll_weapon_10", 1],
	[&"kills_10000", "Legend of the Isles", "Defeat 10,000 creatures.", &"kills", 10000, 15000, &"scroll_weapon_10", 3],
	[&"kinds_5", "Naturalist", "Defeat 5 kinds of creature.", &"kinds", 5, 150, &"glow_tonic", 3],
	[&"kinds_12", "Field Scholar", "Defeat 12 kinds of creature.", &"kinds", 12, 800, &"scroll_hat_60", 1],
	[&"kinds_18", "Bestiary Keeper", "Defeat every kind of field creature (18).", &"kinds", 18, 4000, &"scroll_weapon_10", 2],
	[&"elites_1", "The Bigger They Come", "Defeat an elite creature.", &"elites", 1, 200, &"glow_tonic", 3],
	[&"elites_10", "Elite Breaker", "Defeat 10 elite creatures.", &"elites", 10, 1000, &"scroll_coat_60", 1],
	[&"elites_50", "Champion Slayer", "Defeat 50 elite creatures.", &"elites", 50, 5000, &"scroll_weapon_10", 2],
	[&"boss_anchor", "Keeper's Rest", "Defeat the Anchor Warden on the Anchor Deck.", &"boss:anchor_warden", 1, 300,
		&"scroll_hat_60", 1],
	[&"boss_galebrow", "Shearing Day", "Defeat Galebrow, the Mill Ram.", &"boss:galebrow", 1, 500, &"scroll_coat_60", 1],
	[&"boss_1", "Lightbearer", "Defeat the Prism Warden.", &"boss:prism_warden", 1, 1500, &"scroll_weapon_10", 1],
	[&"boss_hollowhart", "Roots at Rest", "Defeat Hollowhart in the Heartwood Hollow.", &"boss:hollowhart", 1, 2500,
		&"scroll_weapon_10", 1],
	[&"boss_coralback", "Low Tide", "Defeat Coralback, the Tide Hermit.", &"boss:coralback", 1, 4000,
		&"scroll_weapon_10", 1],
	[&"boss_sunscarab", "Sunset", "Defeat Sunscarab, the Dune Sovereign.", &"boss:sunscarab", 1, 6000,
		&"scroll_weapon_10", 2],
	[&"boss_rimeback", "The Great Thaw", "Defeat Rimeback, the Glacier Bear.", &"boss:rimeback", 1, 9000,
		&"scroll_weapon_10", 2],
	[&"boss_all", "Warden of the Isles", "Defeat every area boss (7).", &"boss_kinds", 7, 12000, &"scroll_weapon_10", 3],
	[&"quests_1", "Helping Hand", "Finish a quest.", &"quests", 1, 50, &"kelp_tonic", 5],
	[&"quests_10", "Trusted Traveller", "Finish 10 quests.", &"quests", 10, 400, &"scroll_gloves_60", 1],
	[&"quests_30", "Hero of the Isles", "Finish 30 quests.", &"quests", 30, 1500, &"scroll_shoes_60", 2],
	[&"quests_50", "Storyteller", "Finish 50 quests.", &"quests", 50, 4000, &"scroll_weapon_10", 2],
	[&"rooms_10", "Wanderlust", "Visit 10 places.", &"rooms", 10, 100, &"skyberry_juice", 5],
	[&"rooms_25", "Cartographer", "Visit 25 places.", &"rooms", 25, 600, &"scroll_shoes_60", 1],
	[&"rooms_40", "Far Horizons", "Visit 40 places.", &"rooms", 40, 2500, &"scroll_weapon_10", 1],
	[&"items_10", "Pack Rat", "Find 10 different items.", &"items", 10, 100, &"kelp_tonic", 5],
	[&"items_40", "Collector", "Find 40 different items.", &"items", 40, 700, &"scroll_gloves_60", 1],
	[&"items_80", "Curator", "Find 80 different items.", &"items", 80, 3000, &"scroll_weapon_10", 1],
	[&"embers_1k", "Spark Saver", "Earn 1,000 embers.", &"embers_earned", 1000, 100, &"glow_tonic", 3],
	[&"embers_10k", "Ember Hoard", "Earn 10,000 embers.", &"embers_earned", 10000, 1000, &"scroll_hat_60", 1],
	[&"embers_100k", "Bonfire", "Earn 100,000 embers.", &"embers_earned", 100000, 8000, &"scroll_weapon_10", 2],
	[&"casts_100", "Practice Makes", "Use skills 100 times.", &"casts", 100, 150, &"skyberry_juice", 10],
	[&"casts_2000", "Skill Master", "Use skills 2,000 times.", &"casts", 2000, 2000, &"scroll_weapon_60", 2],
	[&"scrolls_1", "Upgraded", "Upgrade a piece of gear with a scroll.", &"scroll_wins", 1, 150, &"scroll_weapon_60", 1],
	[&"scrolls_10", "Master Smith", "Win 10 scroll upgrades.", &"scroll_wins", 10, 1500, &"scroll_weapon_10", 1],
	[&"daily_1", "Daily Grind", "Finish a daily challenge.", &"dailies", 1, 100, &"glow_tonic", 3],
	[&"daily_15", "Regular", "Finish 15 daily challenges.", &"dailies", 15, 1200, &"scroll_weapon_60", 2],
	[&"daily_60", "Daily Devotion", "Finish 60 daily challenges.", &"dailies", 60, 5000, &"scroll_weapon_10", 3],
	[&"streak_3", "Three Days Running", "Finish all three daily challenges 3 days in a row.", &"best_streak", 3, 800, &"scroll_weapon_60", 1],
	[&"streak_7", "Full Week", "Finish all three daily challenges 7 days in a row.", &"best_streak", 7, 3000, &"scroll_weapon_10", 2],
	[&"deaths_1", "Back on Your Feet", "Get knocked out once (it happens to everyone).", &"deaths", 1, 50, &"kelp_tonic", 5],
	[&"renown_5", "Renowned", "Reach Renown rank 5.", &"renown", 5, 3000, &"scroll_weapon_10", 1],
]

## The field creatures by region, for the collection log (bosses are listed apart).
const CREATURES: Array[Array] = [
	["Windward Isles", [&"hush", &"gustling", &"tufthop"]],
	["Glass Reach", [&"shardling", &"prism_moth", &"geodite"]],
	["Deepwood", [&"mossling", &"thornback", &"sporepuff"]],
	["Sunfall Isles", [&"nutling", &"snapclaw", &"jellybloom"]],
	["Sandsea", [&"scarabite", &"cactling", &"duneray"]],
	["Frostpeak", [&"snowbun", &"icehorn", &"frostwisp"]],
]
## Bosses: [kind id, name].
const BOSSES: Array[Array] = [
	[&"anchor_warden", "The Anchor Warden"],
	[&"galebrow", "Galebrow, the Mill Ram"],
	[&"prism_warden", "The Prism Warden"],
	[&"hollowhart", "Hollowhart"],
	[&"coralback", "Coralback, the Tide Hermit"],
	[&"sunscarab", "Sunscarab, the Dune Sovereign"],
	[&"rimeback", "Rimeback, the Glacier Bear"],
]

## Unlocked achievements per Renown rank.
const RENOWN_STEP: int = 3


static func find(id: StringName) -> Array:
	for entry: Array in LIST:
		if entry[0] == id:
			return entry
	return []


static func title(entry: Array) -> String:
	return entry[1]


static func about(entry: Array) -> String:
	return entry[2]


static func counter(entry: Array) -> StringName:
	return entry[3]


static func target(entry: Array) -> int:
	return entry[4]


static func reward_embers(entry: Array) -> int:
	return entry[5]


static func reward_item(entry: Array) -> StringName:
	return entry[6]


static func reward_count(entry: Array) -> int:
	return entry[7]


## "300 embers, 2 x Weapon Scroll 60%".
static func reward_text(entry: Array) -> String:
	var parts: PackedStringArray = []
	if reward_embers(entry) > 0:
		parts.append("%s embers" % Fmt.num(reward_embers(entry)))
	var item: ItemData = ItemData.find(reward_item(entry))
	if item != null:
		parts.append(("%d x %s" % [reward_count(entry), item.display_name]) if reward_count(entry) > 1 else item.display_name)
	return ", ".join(parts)


## Renown rank for a number of unlocked achievements.
static func renown_rank(unlocked: int) -> int:
	return unlocked / RENOWN_STEP


## A picture of a creature for the collection log (the first frame of its first animation).
static func creature_picture(kind: StringName) -> Texture2D:
	var path: String = "res://assets/sprites/%s/%s_frames.tres" % [kind, kind]
	if not ResourceLoader.exists(path):
		return null
	var frames: SpriteFrames = load(path)
	var names: PackedStringArray = frames.get_animation_names()
	for wanted: String in ["crawl", "float"]:
		if wanted in names:
			return frames.get_frame_texture(wanted, 0)
	return frames.get_frame_texture(names[0], 0) if not names.is_empty() else null


## How far along an achievement is, 0..1.
static func fraction(entry: Array, value: int) -> float:
	return clampf(float(value) / float(target(entry)), 0.0, 1.0)
