"""Builds the Sandsea, the desert continent (levels 40-50): Dunehaven, a market town of domed
houses and windcatcher towers where the sky ferry from Coralcove lands, and five field maps of
shimmering dunes, a palm oasis, a temple buried under the sand, a red canyon in a sandstorm and
the ruins where the stars fall. Home of the Scarabites (golden beetles), Cactlings (walking cacti)
and Dunerays (gliding sand rays).

  Dunehaven -> Shimmer Dunes -> Palm Oasis -> Red Canyon -> Starfall Ruins
                                    |
                              Buried Temple (portal)

    python3 tools/levels/build_sandsea.py   -> scenes/levels/sandsea/*.tscn

Change this script and run it again rather than editing the scenes by hand.
"""
from roomgen import FieldMap, Region

DIR = "res://scenes/levels/sandsea/"
TOWN = DIR + "dunehaven.tscn"
DUNES, OASIS, TEMPLE, CANYON, RUINS = (DIR + n + ".tscn" for n in (
    "sand_01_shimmer_dunes", "sand_02_palm_oasis", "sand_03_buried_temple", "sand_04_red_canyon", "sand_05_starfall_ruins"))
CORALCOVE = "res://scenes/levels/sunfall/coralcove.tscn"
HOLLOWFROST = "res://scenes/levels/frostpeak/hollowfrost.tscn"
MUSIC = "res://assets/audio/music/"
ARENA = DIR + "sand_06_sun_throne.tscn"
CARAVAN = DIR + "sand_07_sunken_caravan.tscn"  # the big map (build_big_maps.py)
CROSSROADS = "res://scenes/levels/waystones/waystone_crossroads.tscn"
REGION = Region(area_name="Sandsea", music=MUSIC + "sandsea.ogg",
                art_tiles="res://assets/tiles/sandsea_art_tileset.tres",
                decor="res://assets/sprites/decor/sandsea_decor.tres",
                backdrop="res://scenes/levels/backdrops/sandsea_backdrop.tscn")


def dunehaven() -> FieldMap:
    m = FieldMap(TOWN, "Dunehaven", REGION, 100, 20)
    m.look, m.weather, m.tint = "sand_town", "motes", "fff0d8"
    m.trees = False
    m.music = MUSIC + "dunehaven.ogg"
    m.ground([(0, 17), (14, 16), (50, 15), (60, 14), (86, 15)])
    m.plank(2, 17, 14)  # the ferry pier
    m.ferry("ferry", 9, CORALCOVE, "sandsea", "Sunfall Isles", 100, arrival_dx=64)
    m.ferry("frostpeak", 92, HOLLOWFROST, "ferry", "Frostpeak", 120)
    m.portal("crossroads", 55, CROSSROADS, "dunehaven", "Waystone Crossroads")
    m.npc("Bram", "bram", 236, "TALK", [
        "Back to Coralcove? A hundred embers. Mind the sand in the rigging, it gets everywhere.",
        "Dry as an old biscuit, this place. Lovely tea, though. Try the mint.",
        "The ferry at the far end goes north to Frostpeak. Pack a coat. Pack two.",
    ], on_planks=True)
    for tex, x in (("sign", 284), ("sand_house", 340), ("brass_lantern", 410), ("market_tent", 520), ("windcatcher", 640),
                   ("brass_lantern", 720), ("sand_house", 960), ("brass_lantern", 1060), ("sand_hall", 1180),
                   ("brass_lantern", 1290), ("windcatcher", 1350)):
        m.building(tex, x)
    m.npc("Kesh", "kesh", 440, "TALK", [
        "Welcome to Dunehaven, traveller. Drink water. Then drink more water.",
        "Shimmer Dunes is east past the hall. If the sand starts walking, that's a Scarabite.",
        "Old Tamsin reads the stars. Lately she doesn't like what they say.",
    ])
    m.npc("Leyla", "leyla", 520, "SHOP", [
        "Date cakes, mint tea, linen against the sun! Come, come, look, no charge for looking.",
        "Shells, flowers, scales... bring me what the desert gives you and I'll pay fair.",
    ], ("date_cake", "mint_tea", "coconut_milk", "mango_nectar", "linen_wrap", "nomad_robe", "sandcloth_gloves",
        "dunewalker_boots", "dunecutter", "reedpen_staff", "caravan_bow", "sandviper_kris", "galesteel_stars", "cinderheart_stars", "scroll_weapon_60", "scroll_hat_60",
        "scroll_coat_60", "scroll_gloves_60", "scroll_shoes_60"))
    m.npc("Tamsin", "tamsin", 1180, "TALK", [
        "The desert keeps every secret it is given. Sit, and I'll tell you a few of them.",
        "Each night more stars fall over the old ruins. Stars should stay where they are put.",
    ])
    m.npc("Mirror", "mirror", 820, "MIRROR", [
        "A tall mirror in a frame of carved sandstone, polished by the wind.",
        "Fancy a new look for the desert?",
    ])
    m.exit_right("east", DUNES, "west")
    m.player_start(22)
    return m


def shimmer_dunes() -> FieldMap:
    """Levels 40-42: rolling golden dunes with wrecked sand-ships; Scarabites and a few Cactlings."""
    m = FieldMap(DUNES, "Shimmer Dunes", REGION, 118, 26)
    m.look, m.weather, m.tint = "sand_dunes", "sand", None
    m.ground([(0, 22), (18, 21), (34, 20), (50, 21), (68, 22), (84, 20), (100, 21)])
    m.plank(8, 18, 18)
    m.plank(26, 36, 16)
    m.plank(44, 54, 17)
    m.ledge(58, 80, 15)
    m.rope(60, 15)
    m.plank(66, 74, 11)
    m.plank(88, 98, 16)
    m.plank(104, 114, 18)
    m.exit_left("west", TOWN, "east")
    m.exit_right("east", OASIS, "west")
    for x in (14, 28, 42, 64, 86, 108):
        m.enemy("scarabite", x, direction=1 if x % 4 else -1)
    for x, row in ((66, 15), (76, 15), (30, 0), (94, 0)):
        m.enemy("scarabite", x, row)
    for x in (52, 100):
        m.enemy("cactling", x)
    m.player_start(3)
    return m


def palm_oasis() -> FieldMap:
    """Levels 41-44: a blue pool ringed with date palms, with Dunerays gliding over the water.
    Steps by the pool lead down into the Buried Temple."""
    m = FieldMap(OASIS, "Palm Oasis", REGION, 110, 30)
    m.look, m.weather, m.tint = "sand_oasis", "motes", "f4fff0"
    m.ground([(0, 26), (16, 27), (34, 28), (60, 27), (80, 26), (96, 25)])
    m.plank(22, 32, 24)
    m.plank(40, 52, 24)
    m.ledge(18, 44, 19)
    m.rope(20, 19)
    m.ledge(56, 88, 20)
    m.rope(86, 20)
    m.plank(46, 56, 15)
    m.plank(64, 76, 16)
    m.plank(28, 38, 15)
    m.exit_left("west", DUNES, "east")
    m.exit_right("east", CANYON, "west")
    m.portal("temple", 8, TEMPLE, "oasis", "Buried Temple")
    m.portal("caravan", 90, CARAVAN, "oasis", "Sunken Caravan", 21)
    for x, row in ((14, 0), (30, 0), (48, 0), (64, 0), (90, 0), (102, 0), (26, 19), (38, 19), (62, 20), (78, 20)):
        m.enemy("scarabite" if x % 3 else "cactling", x, row)
    for x, row in ((34, 10), (52, 8), (70, 10), (90, 12), (42, 22)):
        m.enemy("duneray", x, row)
    m.player_start(3)
    return m


def buried_temple() -> FieldMap:
    """Levels 43-46: the sand-filled halls of a sunken temple, columns and old carvings in the gloom."""
    m = FieldMap(TEMPLE, "Buried Temple", REGION, 90, 26)
    m.look, m.weather, m.tint = "sand_temple", "cave_dust", "f0d8b8"
    m.music = MUSIC + "sand_night.ogg"
    m.ground([(0, 22), (16, 21), (34, 22), (52, 21), (70, 22)])
    m.plank(10, 20, 18)
    m.plank(26, 36, 17)
    m.plank(44, 54, 18)
    m.plank(62, 72, 17)
    m.ledge(30, 52, 12)
    m.rope(32, 12)
    m.plank(38, 46, 8)
    m.ledge(70, 86, 13)
    m.rope(84, 13)
    m.portal("oasis", 5, OASIS, "temple", "Palm Oasis")
    for x, row in ((22, 0), (36, 0), (50, 0), (64, 0), (80, 0), (36, 12), (46, 12), (74, 13), (80, 13)):
        m.enemy("cactling" if x % 4 else "scarabite", x, row)
    for x, row in ((18, 14), (40, 4), (58, 13), (76, 6)):
        m.enemy("duneray", x, row)
    m.player_start(9)
    return m


def red_canyon() -> FieldMap:
    """Levels 45-48: a deep red-rock canyon where a sandstorm howls between the cliffs."""
    m = FieldMap(CANYON, "Red Canyon", REGION, 106, 36)
    m.look, m.weather, m.tint = "sand_storm", "sand", "f8dcc0"
    m.ground([(0, 32), (16, 31), (32, 32), (50, 30), (68, 31), (86, 32)])
    m.ledge(8, 26, 25)
    m.rope(10, 25)
    m.plank(28, 38, 27)
    m.ledge(34, 54, 19)
    m.rope(52, 19)
    m.plank(18, 28, 21)
    m.ledge(58, 80, 23)
    m.rope(60, 23)
    m.ledge(66, 92, 14)
    m.rope(90, 14)
    m.plank(42, 52, 15)
    m.exit_left("west", OASIS, "east")
    m.exit_right("east", RUINS, "west")
    m.portal("caravan", 44, CARAVAN, "canyon", "Sunken Caravan", 28)
    for x, row in ((12, 0), (30, 0), (46, 0), (62, 0), (78, 0), (96, 0), (14, 25), (22, 25), (40, 19), (48, 19),
                   (64, 23), (74, 23), (72, 14), (84, 14)):
        m.enemy("cactling" if x % 3 else "scarabite", x, row)
    for x, row in ((26, 14), (58, 10), (88, 20), (40, 6)):
        m.enemy("duneray", x, row)
    m.player_start(3)
    return m


def starfall_ruins() -> FieldMap:
    """Levels 47-50: the ruins of a city the dunes swallowed, under a sky where stars keep falling."""
    m = FieldMap(RUINS, "Starfall Ruins", REGION, 112, 28)
    m.look, m.weather, m.tint = "sand_night", "fireflies", "c8c8f0"
    m.music = MUSIC + "sand_night.ogg"
    m.ground([(0, 24), (18, 23), (38, 24), (56, 22), (76, 23), (94, 24)])
    m.plank(8, 18, 20)
    m.plank(26, 36, 19)
    m.plank(44, 54, 20)
    m.ledge(58, 78, 15)
    m.rope(60, 15)
    m.plank(64, 74, 11)
    m.plank(84, 94, 19)
    m.ledge(94, 108, 16)
    m.rope(106, 16)
    m.exit_left("west", CANYON, "east")
    m.exit_right("east", ARENA, "west")  # the boss arena (build_arenas.py)
    for x, row in ((12, 0), (28, 0), (44, 0), (62, 0), (80, 0), (98, 0), (64, 15), (74, 15), (98, 16), (104, 16)):
        m.enemy("cactling" if x % 4 else "scarabite", x, row)
    for x, row in ((20, 14), (38, 13), (52, 14), (70, 6), (86, 12), (100, 10)):
        m.enemy("duneray", x, row)
    m.player_start(3)
    return m


if __name__ == "__main__":
    for build in (dunehaven, shimmer_dunes, palm_oasis, buried_temple, red_canyon, starfall_ruins):
        build().write()
