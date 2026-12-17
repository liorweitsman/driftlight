"""Builds the big explorable maps and the Waystone Crossroads, the portal hub that links them.

Big maps are several screens wide and tall, with more than one way through: side paths, high routes,
tunnels, hidden passages behind fake rock (`m.secret`, it fades while you're inside) and treasure
chests (`m.chest`, opened once per character). Each has portals at more than one place, so you can
choose your way between areas:

  Gullwing Heights (Windward, Lv 8-12)   Kite Hill <-> Gullwing Heights <-> Breezy Hollow
  Rootdeep Tangle  (Deepwood, Lv 24-30)  Glowcap Hollow (bottom) <-> Rootdeep Tangle <-> Rootbound Ruins (top)
  Sunken Caravan   (Sandsea, Lv 44-50)   Palm Oasis <-> Sunken Caravan <-> Red Canyon

  Waystone Crossroads: a portal from every town leads here; its east wing has a waystone to each training
  ground (tools/levels/build_training.py), open to everyone; its waystones carry you to any town or
  big map you've already reached on foot (Portal.needs_visit), and to nowhere new.

Every map keeps solid ground along its bottom (no pits) and every doorway reachable on foot
(tests/unit/test_reachability.gd, test_no_pits.gd).

    python3 tools/levels/build_big_maps.py   -> the scenes below

Change this script and run it again rather than editing the scenes by hand.
"""
from roomgen import FieldMap, Region

import build_deepwood as deep
import build_meadows as meadows
import build_sandsea as sand

MUSIC = "res://assets/audio/music/"
HEIGHTS = "res://scenes/levels/windlight_meadows/meadow_07_gullwing_heights.tscn"
TANGLE = "res://scenes/levels/deepwood/deep_07_rootdeep_tangle.tscn"
CARAVAN = "res://scenes/levels/sandsea/sand_07_sunken_caravan.tscn"
CROSSROADS = "res://scenes/levels/waystones/waystone_crossroads.tscn"
KITE_HILL = meadows.M2
BREEZY = meadows.HOLLOW
# Towns and where each one's Crossroads portal is (exit id "crossroads" in every town).
TOWNS = [
    ("Windlight", "res://scenes/levels/windward_isles/windlight.tscn"),
    ("Prism Hollow", "res://scenes/levels/glass_reach/prism_hollow.tscn"),
    ("Mossbell", deep.TOWN),
    ("Coralcove", "res://scenes/levels/sunfall/coralcove.tscn"),
    ("Dunehaven", sand.TOWN),
    ("Hollowfrost", "res://scenes/levels/frostpeak/hollowfrost.tscn"),
]
BIG_MAPS = [("Gullwing Heights", HEIGHTS), ("Rootdeep Tangle", TANGLE), ("Sunken Caravan", CARAVAN)]
# The Crossroads' waystone for each place: (exit id here, exit id of the portal there that leads here).
STONE_IDS = {"Windlight": "windlight", "Prism Hollow": "prism_hollow", "Mossbell": "mossbell", "Coralcove": "coralcove",
             "Dunehaven": "dunehaven", "Hollowfrost": "hollowfrost", "Gullwing Heights": "heights",
             "Rootdeep Tangle": "tangle", "Sunken Caravan": "caravan"}
HUB = Region(area_name="Waystone Crossroads", music=MUSIC + "under_clouds.ogg",
             art_tiles="res://assets/tiles/glass_reach_art_tileset.tres",
             decor="res://assets/sprites/decor/glass_reach_decor.tres",
             backdrop="res://scenes/levels/backdrops/glass_reach_backdrop.tscn")


def gullwing_heights() -> FieldMap:
    """Levels 8-12: wide windy uplands over the sea of clouds, three storeys high. Low meadows, a
    middle storey of floating turf isles, and a sky path along the top. A stepped hill hides a cave,
    and a high sod bank has a hollow you can walk into."""
    m = FieldMap(HEIGHTS, "Gullwing Heights", meadows.REGION, 220, 60)
    m.look, m.weather, m.tint = "meadow_heights", "feathers", None
    m.music = MUSIC + "meadow_kites.ogg"
    m.ground([(0, 54), (20, 53), (44, 52), (70, 53), (96, 51), (124, 52), (146, 52), (180, 53), (200, 54)])
    # The stepped hill (2-row steps you can jump), and the cave hidden in its foot.
    for k, (x0, x1) in enumerate(((150, 178), (152, 176), (154, 174), (156, 172), (158, 170))):
        m.fill(x0, 50 - 2 * k, x1, 52)
    m.secret(150, 48, 172, 51)
    m.chest("hill_cave", 166, 320, ("gustgrip_gloves", "kelp_tonic"), (1, 5), from_row=48)
    # The lower storey: planks over the meadow.
    for x0, x1, row in ((8, 18, 50), (26, 38, 48), (48, 58, 49), (64, 76, 47), (84, 94, 48), (104, 116, 47),
                        (128, 140, 48), (184, 196, 49), (204, 214, 50)):
        m.plank(x0, x1, row)
    # The middle storey: floating turf isles (roomgen ties ropes to the ones too high to jump).
    for x0, x1, row in ((14, 30, 40), (40, 54, 38), (62, 80, 39), (90, 102, 37), (112, 128, 39), (136, 148, 38),
                        (184, 200, 40), (204, 216, 38)):
        m.ledge(x0, x1, row)
    m.plank(156, 166, 34)
    # The sky path: planks with short gaps from end to end, a chest at each end.
    for x0 in range(10, 206, 14):
        m.plank(x0, x0 + 11, 26 if (x0 // 14) % 2 else 28)
    m.ledge(4, 12, 22)
    m.chest("sky_west", 7, 260, ("scroll_weapon_60", "skyberry_juice"), (1, 5), from_row=20)
    m.ledge(206, 216, 22)
    m.chest("sky_east", 211, 260, ("bellwright_helm",), (1,), from_row=20)
    # A thick sod bank high in the middle, hollow inside: walk in from the plank on its right.
    m.ledge(100, 124, 16, thick=5)
    m.secret(104, 17, 124, 20)
    m.plank(124, 130, 20)
    m.chest("sod_hollow", 108, 400, ("stormweave_coat", "scroll_coat_60"), (1, 1), from_row=17)
    m.rope(128, 20)  # from that plank down to the sky path, so no movement skill is needed to get in
    m.lighthouse(30, from_row=44)
    m.portal("kite", 6, KITE_HILL, "heights", "Kite Hill", from_row=44)
    m.portal("crossroads", 112, CROSSROADS, "heights", "Waystone Crossroads", from_row=48)
    m.portal("breezy", 213, BREEZY, "heights", "Breezy Hollow", from_row=51)
    for x, row in ((16, 44), (36, 44), (58, 50), (80, 44), (100, 48), (122, 48), (140, 44), (186, 50), (196, 50), (60, 41),
                   (110, 42), (190, 44)):
        m.enemy("tufthop" if x % 3 else "hush", x, row, 1 if x % 4 else -1)
    for x, row in ((20, 40), (46, 38), (70, 39), (96, 37), (118, 39), (140, 38), (190, 40), (210, 38)):
        m.enemy("hush" if x % 2 else "tufthop", x, row)
    for x, row in ((30, 30), (64, 22), (92, 30), (130, 22), (170, 28), (200, 30), (150, 14), (40, 12)):
        m.enemy("gustling", x, row)
    m.player_start(14, from_row=44)
    return m


def rootdeep_tangle() -> FieldMap:
    """Levels 24-30: the inside of a hollow giant, climbed from the roots to the canopy. Shelves of
    bark spiral up both walls; the walls themselves hide two hollows, and the canopy hides a third."""
    m = FieldMap(TANGLE, "Rootdeep Tangle", deep.REGION, 120, 100)
    m.look, m.weather, m.tint = "deep_tangle", "spores", "c0d0c8"
    m.music = MUSIC + "deep_glow.ogg"
    m.ground([(0, 94), (22, 93), (46, 94), (76, 93), (100, 94)])
    m.fill(0, 0, 10, 94)     # the trunk's west wall
    m.fill(110, 0, 120, 94)  # and its east wall
    # Bark shelves up the trunk, on alternate sides, overlapping in the middle where a chain of ropes
    # climbs from each shelf to the next. Short planks stick out of the walls as side perches.
    for k in range(10):
        row = 86 - 8 * k
        if k % 2:
            m.ledge(10, 62, row)
            m.plank(84, 96, row + 2)
        else:
            m.ledge(58, 110, row)
            m.plank(24, 36, row + 2)
        m.rope(60, row)
    # Fake bark in the walls: a hollow in each, level with a shelf (walk straight in).
    m.secret(4, 72, 10, 78)
    m.chest("west_hollow", 6, 380, ("fernstep_boots", "forest_tonic"), (1, 5), from_row=72)
    m.secret(110, 32, 116, 38)
    m.chest("east_hollow", 113, 420, ("thorn_knuckles", "scroll_gloves_60"), (1, 1), from_row=32)
    # The canopy: two crowns of branches, and between them a leafy bank you can walk into.
    m.ledge(10, 44, 8)
    m.ledge(76, 110, 8)
    m.rope(100, 8)  # down to the shelf below the canopy
    m.fill(44, 9, 76, 10)
    m.secret(44, 4, 76, 9)
    m.chest("canopy", 60, 600, ("eldergrove_circlet", "scroll_hat_60"), (1, 1), from_row=4)
    m.lighthouse(30, from_row=88)
    m.portal("glow", 20, deep.GLOW, "tangle", "Glowcap Hollow", from_row=88)
    m.portal("crossroads", 50, CROSSROADS, "tangle", "Waystone Crossroads", from_row=40)
    m.portal("ruins", 100, deep.RUINS, "tangle", "Rootbound Ruins", from_row=0)
    for x in (26, 50, 70, 90):
        m.enemy("mossling", x, 88)
    for k in range(10):
        row = 86 - 8 * k
        x = 30 if k % 2 else 88
        m.enemy("thornback" if k % 3 else "mossling", x, row - 1)
        if k % 2 == 0:
            m.enemy("sporepuff", 36 if k % 4 else 84, row - 5)
    m.player_start(36, from_row=88)
    return m


def sunken_caravan() -> FieldMap:
    """Levels 44-50: dunes where a whole caravan sank into the sand. Its wagons stick out of the
    dunes; under them runs a long buried road, reached by stairs at both ends, its ceiling held up
    by pillars - one of them hollow."""
    m = FieldMap(CARAVAN, "Sunken Caravan", sand.REGION, 240, 64)
    m.look, m.weather, m.tint = "sand_caravan", "sand", None
    m.ground([(0, 40), (24, 39), (52, 40), (80, 38), (110, 39), (140, 40), (170, 38), (200, 40), (226, 40)])
    # The buried road: rows 44-57 hollowed out under the dunes, floor at row 58, with open stairwells
    # (2-row steps) down at the west end and up at the east end.
    m.fill(46, 44, 190, 58, ".")
    for k in range(8):
        m.fill(22 + 3 * k, 30, 25 + 3 * k, 42 + 2 * k, ".")
        m.fill(211 - 3 * k, 30, 214 - 3 * k, 42 + 2 * k, ".")
    for px in (60, 96, 132, 168):  # beams of the old road's roof, hanging over the way
        m.fill(px, 44, px + 6, 51)
    m.secret(110, 58, 120, 60)  # loose sand over a buried strongbox
    m.chest("strongbox", 115, 700, ("spineguard_bracers", "scroll_weapon_10"), (1, 1), from_row=58)
    for x0, x1, row in ((48, 58, 53), (74, 88, 52), (124, 130, 53), (146, 160, 52), (176, 186, 53)):
        m.plank(x0, x1, row)
    m.chest("road", 182, 500, ("cinderheart_stars", "scroll_shoes_60"), (1, 1), from_row=54)
    # A well shaft from the dunes down to the road, with a rope: the way up to the wagons on foot.
    m.fill(72, 40, 73, 44, ".")
    m.plank(72, 73, 40)  # a board over its mouth: climb up through it, walk over it without falling in
    m.rope(72, 40)
    # Sunken wagons on the dunes, planks of the caravan's awnings above them.
    for x0, x1, row in ((40, 54, 34), (88, 104, 33), (150, 166, 34), (184, 198, 33)):
        m.ledge(x0, x1, row, thick=3)
    for x0, x1, row in ((60, 72, 30), (110, 124, 28), (128, 140, 24), (170, 180, 28), (204, 216, 30)):
        m.plank(x0, x1, row)
    m.ledge(130, 146, 16)
    m.chest("lookout", 138, 600, ("sandsea_crown",), (1,), from_row=14)
    m.rope(138, 24)  # the awning under the lookout, down to the dune
    # A wagon half-buried in a dune, climbed by its fallen boards: its cabin roof is fake sand you drop through.
    m.fill(216, 34, 232, 40)
    m.secret(220, 34, 232, 36)
    m.plank(209, 214, 38)  # each board 2 rows above the last: dune (40) -> 38 -> 36 -> wagon roof (34)
    m.plank(212, 216, 36)
    m.plank(232, 237, 38)  # and one on the far side, so you can climb in from Red Canyon too
    m.chest("wagon", 228, 450, ("heatwave_striders", "date_cake"), (1, 5), from_row=35)
    m.lighthouse(14)
    m.portal("oasis", 6, sand.OASIS, "caravan", "Palm Oasis")
    m.portal("crossroads", 84, CROSSROADS, "caravan", "Waystone Crossroads", from_row=53)
    m.portal("canyon", 236, sand.CANYON, "caravan", "Red Canyon")
    for x, row in ((14, 0), (36, 30), (70, 30), (92, 30), (116, 30), (150, 30), (176, 30), (200, 30), (46, 30), (96, 30),
                   (158, 30), (190, 30)):
        m.enemy("scarabite" if x % 3 else "cactling", x, row, 1 if x % 4 else -1)
    for x in (44, 80, 116, 150, 186, 206):
        m.enemy("scarabite" if x % 4 else "cactling", x, 46)
    for x, row in ((34, 24), (78, 22), (118, 18), (164, 22), (200, 24), (120, 48), (80, 48), (176, 48)):
        m.enemy("duneray", x, row)
    m.player_start(14)
    return m


def waystone_crossroads() -> FieldMap:
    """The hub: an island of old waystones adrift above the clouds. One waystone for each town and
    big map, each dark until you've reached that place on foot. Every town has a portal here."""
    import build_training as training  # (it imports this file for CROSSROADS)
    m = FieldMap(CROSSROADS, "Waystone Crossroads", HUB, 176, 26)
    m.look, m.weather, m.tint = "waystone_hub", "motes", "d8d0f0"
    m.trees = False
    m.ground([(0, 22), (8, 21), (36, 20), (76, 21), (104, 22), (110, 21)])
    m.plank(40, 72, 15)
    m.npc("Wayfarer Ilse", "tamsin", 120, "TALK", [
        "Lost? Good. Everyone who ends up here was lost once.",
        "Each waystone remembers one place. Walk there yourself first, and the stone will remember you too.",
        "The dark ones? Places you haven't been. Go and find them - then come back and travel in style.",
    ])
    stones = TOWNS + BIG_MAPS
    for k, (name, path) in enumerate(stones):
        x = 14 + k * 10
        m.portal(STONE_IDS[name], x, path, "crossroads", name, from_row=16, needs_visit=True)
    # The training wing, east of the stones: a waystone to each training ground, open from the start.
    m.npc("Drillmaster Fen", "fennel", 116 * 16, "TALK", [
        "Want to get stronger? Then fight. Lots. These stones go to the training grounds.",
        "One kind of creature per ground, packed tight, tougher than out in the wild - and they come back fast.",
        "Each stone says which levels it's meant for. Pick one at your level. Bring drinks.",
    ])
    for k, ground in enumerate(training.GROUNDS):
        file_name, title, levels, stone = ground[0], ground[1], ground[2], ground[-1]
        m.portal(stone, 122 + k * 9, training.path_of(file_name), "crossroads", f"{title} (Lv {levels})")
    m.lighthouse(6)
    m.player_start(10)
    return m


if __name__ == "__main__":
    for build in (gullwing_heights, rootdeep_tangle, sunken_caravan, waystone_crossroads):
        build().write()
