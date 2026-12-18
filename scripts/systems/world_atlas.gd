class_name WorldAtlas
extends RefCounted
## The world as the World Map window (M) shows it: continents, and on each the maps (rooms) with
## where their pin sits on the painted map (assets/ui/world_map.png, 1440x720) and the levels
## they suit. Paths between maps are read from the rooms' own doorways, so they never drift.
## Every room scene must be listed here (tests/unit/test_world_atlas.gd checks).

const CONTINENTS: Array[Dictionary] = [
	{
		"id": &"windward", "name": "Windward Isles", "levels": "1-12", "label_at": Vector2(330, 215),
		"maps": [
			{"path": "res://scenes/levels/windward_isles/windlight.tscn", "name": "Windlight", "town": true,
				"at": Vector2(330, 300), "levels": "Town"},
			{"path": "res://scenes/levels/training/train_01_tufthop_warren.tscn", "name": "Tufthop Warren (training)",
				"at": Vector2(390, 330), "levels": "5-10"},
			{"path": "res://scenes/levels/rope_shoals/shoals_01_landing_isle.tscn", "name": "Landing Isle",
				"at": Vector2(250, 408), "levels": "1-2"},
			{"path": "res://scenes/levels/rope_shoals/shoals_02_frayed_bridge.tscn", "name": "Frayed Bridge",
				"at": Vector2(168, 414), "levels": "2-3"},
			{"path": "res://scenes/levels/rope_shoals/shoals_03_rope_ladder.tscn", "name": "Rope Ladder",
				"at": Vector2(160, 246), "levels": "3-4"},
			{"path": "res://scenes/levels/rope_shoals/shoals_04_wind_hollow.tscn", "name": "Wind Hollow",
				"at": Vector2(212, 232), "levels": "4-5"},
			{"path": "res://scenes/levels/rope_shoals/shoals_05_kite_shrine.tscn", "name": "Kite Shrine",
				"at": Vector2(118, 238), "levels": "4-5"},
			{"path": "res://scenes/levels/rope_shoals/shoals_06_severed_span.tscn", "name": "Severed Span",
				"at": Vector2(438, 404), "levels": "5-6"},
			{"path": "res://scenes/levels/rope_shoals/shoals_07_silent_anchor.tscn", "name": "Silent Anchor",
				"at": Vector2(498, 400), "levels": "6-8"},
			{"path": "res://scenes/levels/windlight_meadows/meadow_01_meadow_path.tscn", "name": "Meadow Path",
				"at": Vector2(430, 222), "levels": "5-7"},
			{"path": "res://scenes/levels/windlight_meadows/meadow_02_kite_hill.tscn", "name": "Kite Hill",
				"at": Vector2(470, 205), "levels": "6-8"},
			{"path": "res://scenes/levels/windlight_meadows/meadow_03_windmill_rise.tscn", "name": "Windmill Rise",
				"at": Vector2(520, 210), "levels": "7-9"},
			{"path": "res://scenes/levels/windlight_meadows/meadow_04_ferry_landing.tscn", "name": "Ferry Landing",
				"at": Vector2(565, 224), "levels": "8-10"},
			{"path": "res://scenes/levels/windlight_meadows/meadow_05_breezy_hollow.tscn", "name": "Breezy Hollow",
				"at": Vector2(505, 190), "levels": "9-12"},
			{"path": "res://scenes/levels/rope_shoals/shoals_08_anchor_deck.tscn", "name": "Anchor Deck (boss)",
				"at": Vector2(536, 414), "levels": "8"},
			{"path": "res://scenes/levels/windlight_meadows/meadow_07_gullwing_heights.tscn", "name": "Gullwing Heights (big map)",
				"at": Vector2(488, 166), "levels": "8-12"},
			{"path": "res://scenes/levels/waystones/waystone_crossroads.tscn", "name": "Waystone Crossroads", "town": true,
				"at": Vector2(340, 375), "levels": "Portals"},
			{"path": "res://scenes/levels/waystones/inside_gilded_kite.tscn", "name": "The Gilded Kite (inn)",
				"at": Vector2(322, 384), "levels": "Inn"},
			{"path": "res://scenes/levels/waystones/inside_market_hall.tscn", "name": "Market Hall",
				"at": Vector2(334, 390), "levels": "Shop"},
			{"path": "res://scenes/levels/waystones/inside_guild_hall.tscn", "name": "Guild Hall",
				"at": Vector2(356, 366), "levels": "Guild"},
			{"path": "res://scenes/levels/windlight_meadows/meadow_06_mill_crown.tscn", "name": "Mill Crown (boss)",
				"at": Vector2(545, 176), "levels": "12"},
		],
	},
	{
		"id": &"glass", "name": "Glass Reach", "levels": "10-22", "label_at": Vector2(1000, 90),
		"maps": [
			{"path": "res://scenes/levels/glass_reach/prism_hollow.tscn", "name": "Prism Hollow", "town": true,
				"at": Vector2(905, 212), "levels": "Town"},
			{"path": "res://scenes/levels/training/train_02_shardling_quarry.tscn", "name": "Shardling Quarry (training)",
				"at": Vector2(940, 260), "levels": "10-15"},
			{"path": "res://scenes/levels/glass_reach/glass_01_glimmer_path.tscn", "name": "Glimmer Path",
				"at": Vector2(955, 214), "levels": "10-12"},
			{"path": "res://scenes/levels/glass_reach/glass_02_shard_hollow.tscn", "name": "Shard Hollow",
				"at": Vector2(1005, 222), "levels": "11-13"},
			{"path": "res://scenes/levels/glass_reach/glass_04_lantern_grove.tscn", "name": "Lantern Grove",
				"at": Vector2(1000, 262), "levels": "13-15"},
			{"path": "res://scenes/levels/glass_reach/glass_03_crystal_stair.tscn", "name": "Crystal Stair",
				"at": Vector2(1065, 212), "levels": "12-15"},
			{"path": "res://scenes/levels/glass_reach/glass_05_moth_glade.tscn", "name": "Moth Glade",
				"at": Vector2(1170, 154), "levels": "14-17"},
			{"path": "res://scenes/levels/glass_reach/glass_06_aurora_deep.tscn", "name": "Aurora Deep",
				"at": Vector2(1200, 292), "levels": "16-20"},
			{"path": "res://scenes/levels/glass_reach/glass_07_aurora_heart.tscn", "name": "Aurora Heart (boss)",
				"at": Vector2(1248, 318), "levels": "20"},
		],
	},
	{
		"id": &"deepwood", "name": "Deepwood", "levels": "20-30", "label_at": Vector2(330, 650),
		"maps": [
			{"path": "res://scenes/levels/deepwood/mossbell.tscn", "name": "Mossbell", "town": true,
				"at": Vector2(200, 505), "levels": "Town"},
			{"path": "res://scenes/levels/training/train_03_thornback_thicket.tscn", "name": "Thornback Thicket (training)",
				"at": Vector2(240, 560), "levels": "21-26"},
			{"path": "res://scenes/levels/deepwood/deep_01_mossy_trail.tscn", "name": "Mossy Trail",
				"at": Vector2(275, 502), "levels": "20-22"},
			{"path": "res://scenes/levels/deepwood/deep_02_fallen_giant.tscn", "name": "Fallen Giant",
				"at": Vector2(355, 500), "levels": "21-24"},
			{"path": "res://scenes/levels/deepwood/deep_03_glowcap_hollow.tscn", "name": "Glowcap Hollow",
				"at": Vector2(385, 552), "levels": "23-26"},
			{"path": "res://scenes/levels/deepwood/deep_04_rootbound_ruins.tscn", "name": "Rootbound Ruins",
				"at": Vector2(530, 536), "levels": "24-27"},
			{"path": "res://scenes/levels/deepwood/deep_05_elder_grove.tscn", "name": "Elder Grove",
				"at": Vector2(605, 532), "levels": "26-30"},
			{"path": "res://scenes/levels/deepwood/deep_07_rootdeep_tangle.tscn", "name": "Rootdeep Tangle (big map)",
				"at": Vector2(458, 590), "levels": "24-30"},
			{"path": "res://scenes/levels/deepwood/deep_06_heartwood_hollow.tscn", "name": "Heartwood Hollow (boss)",
				"at": Vector2(652, 548), "levels": "30"},
		],
	},
	{
		"id": &"sunfall", "name": "Sunfall Isles", "levels": "30-40", "label_at": Vector2(770, 300),
		"maps": [
			{"path": "res://scenes/levels/sunfall/coralcove.tscn", "name": "Coralcove", "town": true,
				"at": Vector2(690, 382), "levels": "Town"},
			{"path": "res://scenes/levels/training/train_04_snapclaw_shallows.tscn", "name": "Snapclaw Shallows (training)",
				"at": Vector2(720, 430), "levels": "30-35"},
			{"path": "res://scenes/levels/sunfall/sun_01_palm_shore.tscn", "name": "Palm Shore",
				"at": Vector2(745, 376), "levels": "30-32"},
			{"path": "res://scenes/levels/sunfall/sun_02_lagoon_falls.tscn", "name": "Lagoon Falls",
				"at": Vector2(800, 372), "levels": "31-34"},
			{"path": "res://scenes/levels/sunfall/sun_03_sunken_reef.tscn", "name": "Sunken Reef",
				"at": Vector2(790, 420), "levels": "33-36"},
			{"path": "res://scenes/levels/sunfall/sun_04_jungle_steps.tscn", "name": "Jungle Steps",
				"at": Vector2(860, 410), "levels": "34-37"},
			{"path": "res://scenes/levels/sunfall/sun_05_stormbreak_cape.tscn", "name": "Stormbreak Cape",
				"at": Vector2(905, 404), "levels": "36-40"},
			{"path": "res://scenes/levels/sunfall/sun_06_wreck_lagoon.tscn", "name": "Wreck Lagoon (boss)",
				"at": Vector2(948, 422), "levels": "40"},
		],
	},
	{
		"id": &"sandsea", "name": "Sandsea", "levels": "40-50", "label_at": Vector2(690, 52),
		"maps": [
			{"path": "res://scenes/levels/sandsea/dunehaven.tscn", "name": "Dunehaven", "town": true,
				"at": Vector2(706, 140), "levels": "Town"},
			{"path": "res://scenes/levels/training/train_05_scarabite_pits.tscn", "name": "Scarabite Pits (training)",
				"at": Vector2(740, 205), "levels": "40-45"},
			{"path": "res://scenes/levels/sandsea/sand_01_shimmer_dunes.tscn", "name": "Shimmer Dunes",
				"at": Vector2(650, 146), "levels": "40-42"},
			{"path": "res://scenes/levels/sandsea/sand_02_palm_oasis.tscn", "name": "Palm Oasis",
				"at": Vector2(610, 104), "levels": "41-44"},
			{"path": "res://scenes/levels/sandsea/sand_03_buried_temple.tscn", "name": "Buried Temple",
				"at": Vector2(580, 120), "levels": "43-46"},
			{"path": "res://scenes/levels/sandsea/sand_04_red_canyon.tscn", "name": "Red Canyon",
				"at": Vector2(752, 156), "levels": "45-48"},
			{"path": "res://scenes/levels/sandsea/sand_05_starfall_ruins.tscn", "name": "Starfall Ruins",
				"at": Vector2(772, 88), "levels": "47-50"},
			{"path": "res://scenes/levels/sandsea/sand_07_sunken_caravan.tscn", "name": "Sunken Caravan (big map)",
				"at": Vector2(682, 180), "levels": "44-50"},
			{"path": "res://scenes/levels/sandsea/sand_06_sun_throne.tscn", "name": "Sun Throne (boss)",
				"at": Vector2(812, 70), "levels": "50"},
		],
	},
	{
		"id": &"frostpeak", "name": "Frostpeak", "levels": "50-60", "label_at": Vector2(420, 24),
		"maps": [
			{"path": "res://scenes/levels/frostpeak/hollowfrost.tscn", "name": "Hollowfrost", "town": true,
				"at": Vector2(170, 92), "levels": "Town"},
			{"path": "res://scenes/levels/training/train_06_icehorn_ridge.tscn", "name": "Icehorn Ridge (training)",
				"at": Vector2(150, 175), "levels": "50-55"},
			{"path": "res://scenes/levels/frostpeak/frost_01_powder_slopes.tscn", "name": "Powder Slopes",
				"at": Vector2(330, 96), "levels": "50-52"},
			{"path": "res://scenes/levels/frostpeak/frost_02_pinewood_hollow.tscn", "name": "Pinewood Hollow",
				"at": Vector2(414, 70), "levels": "51-54"},
			{"path": "res://scenes/levels/frostpeak/frost_03_frozen_falls.tscn", "name": "Frozen Falls",
				"at": Vector2(96, 122), "levels": "53-56"},
			{"path": "res://scenes/levels/frostpeak/frost_04_ice_caves.tscn", "name": "Ice Caves",
				"at": Vector2(110, 140), "levels": "55-58"},
			{"path": "res://scenes/levels/frostpeak/frost_05_blizzard_ridge.tscn", "name": "Blizzard Ridge",
				"at": Vector2(280, 64), "levels": "56-59"},
			{"path": "res://scenes/levels/frostpeak/frost_06_cold_summit.tscn", "name": "Cold Summit",
				"at": Vector2(237, 40), "levels": "58-60"},
			{"path": "res://scenes/levels/frostpeak/frost_07_glacier_crown.tscn", "name": "Glacier Crown (boss)",
				"at": Vector2(192, 30), "levels": "60"},
		],
	},
	{"id": &"cloudfloor", "name": "Cloudfloor", "levels": "60+", "label_at": Vector2(1060, 640), "maps": []},
]


## Every map, each with "continent" (the continent's id) added.
static func all_maps() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for continent: Dictionary in CONTINENTS:
		for entry: Dictionary in continent["maps"]:
			var map: Dictionary = entry.duplicate()
			map["continent"] = continent["id"]
			out.append(map)
	return out


## The map entry for a room scene path, or an empty Dictionary.
static func find_map(path: String) -> Dictionary:
	for map: Dictionary in all_maps():
		if map["path"] == path:
			return map
	return {}


## Rooms a room's doorways lead to (read from the scene file without building the room).
static func neighbours(path: String) -> Array[String]:
	var out: Array[String] = []
	var scene: PackedScene = load(path) as PackedScene
	if scene == null:
		return out
	var state: SceneState = scene.get_state()
	for i: int in state.get_node_count():
		for j: int in state.get_node_property_count(i):
			if state.get_node_property_name(i, j) == &"target_room":
				var target: String = str(state.get_node_property_value(i, j))
				if target != "" and not target in out:
					out.append(target)
	return out


## Each path between two maps once, as [path_a, path_b].
static func links() -> Array[Array]:
	var out: Array[Array] = []
	var seen: Dictionary = {}
	for map: Dictionary in all_maps():
		for other: String in neighbours(map["path"]):
			var key: String = "|".join([map["path"], other] if map["path"] < other else [other, map["path"]])
			if not seen.has(key):
				seen[key] = true
				out.append([map["path"], other])
	return out
