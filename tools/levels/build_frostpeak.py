"""Builds Frostpeak, the snowy continent (levels 50-60): Hollowfrost, a village of log chalets and
fire pits where the sky ferry from Dunehaven lands, and six field maps climbing from powder
slopes through moonlit pines and frozen falls into ice caves, a blizzard and the summit where the
light thief's tower stands. Home of the Snowbuns (hopping snow-rabbits), Icehorns (crystal-horned
rams) and Frostwisps (floating snowflake spirits).

  Hollowfrost -> Powder Slopes -> Pinewood Hollow -> Frozen Falls -> Blizzard Ridge -> Cold Summit
                                                          |
                                                     Ice Caves (portal)

    python3 tools/levels/build_frostpeak.py   -> scenes/levels/frostpeak/*.tscn

Change this script and run it again rather than editing the scenes by hand.
"""
from roomgen import FieldMap, Region

DIR = "res://scenes/levels/frostpeak/"
TOWN = DIR + "hollowfrost.tscn"
SLOPES, PINES, FALLS, CAVES, RIDGE, SUMMIT = (DIR + n + ".tscn" for n in (
    "frost_01_powder_slopes", "frost_02_pinewood_hollow", "frost_03_frozen_falls", "frost_04_ice_caves",
    "frost_05_blizzard_ridge", "frost_06_cold_summit"))
DUNEHAVEN = "res://scenes/levels/sandsea/dunehaven.tscn"
MUSIC = "res://assets/audio/music/"
ARENA = DIR + "frost_07_glacier_crown.tscn"
CROSSROADS = "res://scenes/levels/waystones/waystone_crossroads.tscn"
REGION = Region(area_name="Frostpeak", music=MUSIC + "frostpeak.ogg",
                art_tiles="res://assets/tiles/frostpeak_art_tileset.tres",
                decor="res://assets/sprites/decor/frostpeak_decor.tres",
                backdrop="res://scenes/levels/backdrops/frostpeak_backdrop.tscn")


def hollowfrost() -> FieldMap:
    m = FieldMap(TOWN, "Hollowfrost", REGION, 100, 20)
    m.look, m.weather, m.tint = "frost_town", "snow", "f8eef0"
    m.trees = False
    m.music = MUSIC + "hollowfrost.ogg"
    m.ground([(0, 17), (14, 16), (52, 15), (62, 14), (86, 15)])
    m.plank(2, 17, 14)  # the ferry pier
    m.ferry("ferry", 9, DUNEHAVEN, "frostpeak", "Sandsea", 120, arrival_dx=64)
    m.npc("Bram", "bram", 236, "TALK", [
        "Back to the desert? A hundred and twenty embers, and I'm not sorry. My beard's frozen solid.",
        "Mind the ice on the pier. I've lost two hats and most of my dignity on it.",
    ], on_planks=True)
    for tex, x in (("sign", 284), ("chalet", 340), ("frost_lamp", 410), ("snow_shop", 520), ("fire_pit", 620),
                   ("snow_cottage", 720), ("frost_lamp", 800), ("frost_lamp", 1060), ("snow_hall", 1180),
                   ("frost_lamp", 1290), ("chalet", 1370)):
        m.building(tex, x)
    m.npc("Pip", "pip", 440, "TALK", [
        "Oh! A visitor! Nobody comes up here unless they're lost or brave. Which are you?",
        "Powder Slopes is east of the hall. The Snowbuns are fluffy. The fluffy ones bite.",
        "Old Halden watches the summit every night. He says the light up there isn't the moon's.",
    ])
    m.npc("Marit", "marit", 520, "SHOP", [
        "Cocoa! Cordial! Mittens! You look cold. Everyone looks cold. Buy mittens.",
        "Fluff, horn, crystals... the mountain gives, and I knit, carve and sell. That's the deal.",
    ], ("hot_cocoa", "berry_cordial", "date_cake", "mint_tea", "knit_beanie", "fur_parka", "woolly_mittens",
        "snowshoe_boots", "icicle_blade", "frostfeather_quill", "pinebough_bow", "icicle_shivs", "glacier_stars", "scroll_weapon_60", "scroll_hat_60",
        "scroll_coat_60", "scroll_gloves_60", "scroll_shoes_60"))
    m.npc("Halden", "halden", 1180, "TALK", [
        "Come in out of the wind. Sit by the fire. Mountains are patient, and so am I.",
        "There is a tower on the summit that was not there last winter. It drinks the sky.",
    ])
    m.npc("Mirror", "mirror", 880, "MIRROR", [
        "A tall mirror in a frame of carved pine, frost creeping round its edges.",
        "Fancy a cosy winter look?",
    ])
    m.exit_right("east", SLOPES, "west")
    m.portal("crossroads", 60, CROSSROADS, "hollowfrost", "Waystone Crossroads")
    m.player_start(22)
    return m


def powder_slopes() -> FieldMap:
    """Levels 50-52: wide snowy slopes with cabins far off; Snowbuns hop everywhere, a few Icehorns."""
    m = FieldMap(SLOPES, "Powder Slopes", REGION, 116, 26)
    m.look, m.weather, m.tint = "frost_slopes", "snow", None
    m.ground([(0, 22), (20, 21), (36, 20), (52, 21), (70, 22), (86, 20), (102, 21)])
    m.plank(8, 18, 18)
    m.plank(26, 36, 16)
    m.plank(44, 54, 17)
    m.ledge(58, 80, 15)
    m.rope(60, 15)
    m.plank(66, 74, 11)
    m.plank(88, 98, 16)
    m.plank(104, 112, 18)
    m.exit_left("west", TOWN, "east")
    m.exit_right("east", PINES, "west")
    for x in (14, 28, 42, 64, 86, 108):
        m.enemy("snowbun", x, direction=1 if x % 4 else -1)
    for x, row in ((66, 15), (76, 15), (30, 0), (94, 0)):
        m.enemy("snowbun", x, row)
    for x in (52, 100):
        m.enemy("icehorn", x)
    m.player_start(3)
    return m


def pinewood_hollow() -> FieldMap:
    """Levels 51-54: a deep pine forest at night under green and violet aurora, Frostwisps drifting."""
    m = FieldMap(PINES, "Pinewood Hollow", REGION, 108, 30)
    m.look, m.weather, m.tint = "frost_pines", "snow", "c8d8f0"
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
    m.exit_left("west", SLOPES, "east")
    m.exit_right("east", FALLS, "west")
    for x, row in ((14, 0), (30, 0), (48, 0), (64, 0), (90, 0), (102, 0), (26, 19), (38, 19), (62, 20), (78, 20)):
        m.enemy("snowbun" if x % 3 else "icehorn", x, row)
    for x, row in ((34, 10), (52, 8), (70, 10), (90, 12), (42, 22)):
        m.enemy("frostwisp", x, row)
    m.player_start(3)
    return m


def frozen_falls() -> FieldMap:
    """Levels 53-56: a cliff where a waterfall froze mid-fall. A crack in the ice leads into the caves."""
    m = FieldMap(FALLS, "Frozen Falls", REGION, 104, 36)
    m.look, m.weather, m.tint = "frost_falls", "snow", "eef4ff"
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
    m.exit_left("west", PINES, "east")
    m.exit_right("east", RIDGE, "west")
    m.portal("caves", 4, CAVES, "falls", "Ice Caves")
    for x, row in ((14, 0), (30, 0), (46, 0), (62, 0), (78, 0), (96, 0), (14, 25), (22, 25), (40, 19), (48, 19),
                   (64, 23), (74, 23), (72, 14), (84, 14)):
        m.enemy("icehorn" if x % 3 else "snowbun", x, row)
    for x, row in ((26, 14), (58, 10), (88, 20), (40, 6)):
        m.enemy("frostwisp", x, row)
    m.player_start(9)
    return m


def ice_caves() -> FieldMap:
    """Levels 55-58: blue caverns under the falls, arches of glowing ice and Frostwisps everywhere."""
    m = FieldMap(CAVES, "Ice Caves", REGION, 90, 26)
    m.look, m.weather, m.tint = "frost_caves", "glass_snow", "d0e4ff"
    m.music = MUSIC + "frost_summit.ogg"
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
    m.portal("falls", 5, FALLS, "caves", "Frozen Falls")
    for x, row in ((14, 14), (24, 13), (34, 14), (44, 15), (52, 13), (62, 14), (76, 6), (80, 15), (40, 4)):
        m.enemy("frostwisp", x, row)
    for x, row in ((22, 0), (40, 0), (58, 0), (74, 0), (36, 12), (46, 12), (78, 13)):
        m.enemy("icehorn", x, row)
    m.player_start(9)
    return m


def blizzard_ridge() -> FieldMap:
    """Levels 56-59: a knife-edge ridge in a howling blizzard."""
    m = FieldMap(RIDGE, "Blizzard Ridge", REGION, 112, 28)
    m.look, m.weather, m.tint = "frost_blizzard", "blizzard", "c8d0e0"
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
    m.exit_left("west", FALLS, "east")
    m.exit_right("east", SUMMIT, "west")
    for x, row in ((12, 0), (28, 0), (44, 0), (62, 0), (80, 0), (98, 0), (64, 15), (74, 15), (98, 16), (104, 16)):
        m.enemy("icehorn" if x % 4 else "snowbun", x, row)
    for x, row in ((20, 14), (38, 13), (52, 14), (70, 6), (86, 12), (100, 10)):
        m.enemy("frostwisp", x, row)
    m.player_start(3)
    return m


def cold_summit() -> FieldMap:
    """Levels 58-60: the top of the world, under a violet sky, facing the thief's dark tower."""
    m = FieldMap(SUMMIT, "Cold Summit", REGION, 96, 30)
    m.look, m.weather, m.tint = "frost_summit", "glass_snow", "d0c0e0"
    m.music = MUSIC + "frost_summit.ogg"
    m.ground([(0, 26), (14, 25), (30, 24), (46, 23), (62, 22), (78, 21)])
    m.plank(8, 16, 21)
    m.plank(22, 30, 20)
    m.ledge(34, 52, 17)
    m.rope(36, 17)
    m.plank(40, 48, 12)
    m.plank(56, 66, 17)
    m.ledge(70, 90, 15)
    m.rope(88, 15)
    m.exit_left("west", RIDGE, "east")
    m.exit_right("east", ARENA, "west")  # the boss arena (build_arenas.py)
    for x, row in ((12, 0), (24, 0), (40, 0), (54, 0), (68, 0), (40, 17), (48, 17), (74, 15), (80, 15)):
        m.enemy("icehorn" if x % 3 else "snowbun", x, row)
    for x, row in ((20, 12), (44, 6), (60, 10), (76, 6)):
        m.enemy("frostwisp", x, row)
    m.player_start(3)
    return m


if __name__ == "__main__":
    for build in (hollowfrost, powder_slopes, pinewood_hollow, frozen_falls, ice_caves, blizzard_ridge, cold_summit):
        build().write()
