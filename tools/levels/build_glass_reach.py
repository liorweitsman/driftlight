"""Builds the Glass Reach, the second continent (levels 10-22): Prism Hollow, its town, where the sky
ferry from the Windward Isles lands (and another leaves for the Deepwood), and the Glass Wood: six field maps east of town, home of the
Shardlings (crystal beetles that crawl) and Prism Moths (glass-winged moths that flutter).

  Prism Hollow -> Glimmer Path -> Shard Hollow -> Crystal Stair -> Aurora Deep
                                      |               |
                                 Lantern Grove    Moth Glade (portal at the top of the stair)

    python3 tools/levels/build_glass_reach.py   -> scenes/levels/glass_reach/*.tscn

Change this script and run it again rather than editing the scenes by hand.
"""
from roomgen import FieldMap, Region

DIR = "res://scenes/levels/glass_reach/"
TOWN = DIR + "prism_hollow.tscn"
GW1, GW2, GW3, GROVE, GLADE, DEEP = (DIR + n + ".tscn" for n in (
    "glass_01_glimmer_path", "glass_02_shard_hollow", "glass_03_crystal_stair", "glass_04_lantern_grove",
    "glass_05_moth_glade", "glass_06_aurora_deep"))
HEART = DIR + "glass_07_aurora_heart.tscn"
CROSSROADS = "res://scenes/levels/waystones/waystone_crossroads.tscn"
FERRY_LANDING = "res://scenes/levels/windlight_meadows/meadow_04_ferry_landing.tscn"
MOSSBELL = "res://scenes/levels/deepwood/mossbell.tscn"
REGION = Region(area_name="Glass Reach", music="res://assets/audio/music/glass_wood.ogg",
                art_tiles="res://assets/tiles/glass_reach_art_tileset.tres",
                decor="res://assets/sprites/decor/glass_reach_decor.tres",
                backdrop="res://scenes/levels/backdrops/glass_reach_backdrop.tscn")


def prism_hollow() -> FieldMap:
    m = FieldMap(TOWN, "Prism Hollow", REGION, 104, 20)
    m.look, m.weather, m.tint = "prism_town", "motes", None
    m.trees = False
    m.music = "res://assets/audio/music/prism_hollow.ogg"
    m.ground([(0, 17), (14, 16), (60, 15), (66, 14), (92, 15)])
    m.plank(2, 17, 14)  # the ferry pier
    m.plank(48, 57, 13)
    m.plank(78, 85, 11)
    m.ferry("ferry", 9, FERRY_LANDING, "ferry", "Windward Isles", 30, arrival_dx=64)
    m.npc("Bram", "bram", 236, "TALK", [
        "Back to the Windward Isles? Same fare: thirty embers.",
        "I've sailed this route forty years. The glass folk still won't tell me how they light their lamps.",
    ], on_planks=True)
    for tex, x in (("glass_cottage", 330), ("glass_shop", 500), ("glass_cottage_lilac", 690), ("glass_hall", 1180),
                   ("glass_cottage", 1420), ("crystal_lamp", 420), ("crystal_lamp", 610),
                   ("crystal_lamp", 900), ("crystal_lamp", 1080), ("crystal_lamp", 1320), ("sign", 284)):
        m.building(tex, x)
    m.npc("Oren", "oren", 400, "TALK", [
        "Welcome to Prism Hollow! You came on Bram's ferry? Then you've crossed the whole cloud sea.",
        "Every lamp in town is a crystal grown in the Glass Wood. I light them all at dusk.",
        "The Glass Wood lies east, past the hall. It's beautiful, but the creatures there are sharp.",
    ])
    m.npc("Vessa", "vessa", 500, "SHOP", [
        "Tonics in glass bottles, the finest in the Reach. What can I get you?",
        "Glass Wood creatures drop shards and dust. I'll buy whatever you bring back.",
    ], ("kelp_tonic", "skyberry_juice", "glow_tonic", "crystal_dew", "glasswing_hood", "shardcloth_robe", "glassweave_gloves", "glassstep_boots", "scroll_weapon_60", "scroll_hat_60",
        "scroll_coat_60", "scroll_gloves_60", "scroll_shoes_60"))
    m.npc("Mirror", "mirror", 790, "MIRROR", [
        "A mirror framed in grown glass. Your reflection shimmers in every colour.",
        "Fancy a new look before the Glass Wood?",
    ])
    m.ferry("deepwood", 94, MOSSBELL, "ferry", "Deepwood", 60)
    m.portal("crossroads", 61, CROSSROADS, "prism_hollow", "Waystone Crossroads")
    m.exit_right("east", GW1, "west")
    m.player_start(22)
    return m


def glimmer_path() -> FieldMap:
    """Levels 10-12: a long, gentle path with a few ledges, mostly Shardlings."""
    m = FieldMap(GW1, "Glimmer Path", REGION, 116, 24)
    m.look, m.weather, m.tint = "glass_day", "motes", None
    m.ground([(0, 20), (22, 19), (40, 20), (58, 18), (80, 19), (100, 20)])
    m.plank(10, 20, 16)
    m.plank(28, 38, 15)
    m.plank(46, 56, 16)
    m.ledge(62, 80, 11)
    m.rope(64, 11)
    m.plank(86, 96, 15)
    m.plank(70, 78, 7)
    m.exit_left("west", TOWN, "east")
    m.exit_right("east", GW2, "west")
    for x in (16, 30, 48, 70, 90, 106):
        m.enemy("geodite" if x in (48, 90) else "shardling", x, direction=1 if x % 4 else -1)
    for x, row in ((66, 11), (76, 11)):
        m.enemy("shardling", x, row)
    for x, row in ((36, 11), (84, 12), (100, 14)):
        m.enemy("prism_moth", x, row)
    m.player_start(3)
    return m


def shard_hollow() -> FieldMap:
    """Levels 11-13: a dip full of Shardlings, with a portal to the Lantern Grove."""
    m = FieldMap(GW2, "Shard Hollow", REGION, 104, 30)
    m.look, m.weather, m.tint = "glass_cave", "cave_dust", "c8c0e8"
    m.music = "res://assets/audio/music/under_clouds.ogg"
    m.ground([(0, 22), (14, 24), (30, 26), (54, 25), (72, 23), (90, 22)])
    m.plank(16, 26, 21)
    m.plank(34, 44, 22)
    m.plank(48, 58, 21)
    m.ledge(24, 42, 15)
    m.rope(26, 15)
    m.plank(30, 38, 11)
    m.ledge(62, 84, 16)
    m.rope(82, 16)
    m.plank(66, 76, 12)
    m.exit_left("west", GW1, "east")
    m.exit_right("east", GW3, "west")
    m.portal("grove", 36, GROVE, "hollow", "Lantern Grove", 11)
    for x, row in ((8, 0), (20, 0), (34, 0), (44, 0), (60, 0), (78, 0), (96, 0), (30, 15), (38, 15), (66, 16), (76, 16)):
        m.enemy("geodite" if (x, row) in ((34, 0), (78, 0)) else "shardling", x, row)
    for x, row in ((24, 16), (50, 16), (70, 10), (88, 15), (40, 6)):
        m.enemy("prism_moth", x, row)
    m.player_start(3)
    return m


def crystal_stair() -> FieldMap:
    """Levels 12-15: a tall climb of ledges and ropes; Moth Glade's portal waits at the top."""
    m = FieldMap(GW3, "Crystal Stair", REGION, 90, 44)
    m.look, m.weather, m.tint = "glass_ice", "glass_snow", "e4eeff"
    m.music = "res://assets/audio/music/glass_ice.ogg"
    m.ground([(0, 40), (20, 39), (44, 40), (64, 38), (78, 39)])
    m.ledge(8, 28, 33)
    m.rope(10, 33)
    m.plank(30, 40, 35)
    m.ledge(36, 56, 26)
    m.rope(54, 26)
    m.plank(20, 30, 29)
    m.ledge(14, 34, 19)
    m.rope(16, 19)
    m.plank(58, 68, 22)
    m.ledge(50, 74, 12)
    m.rope(72, 12)
    m.plank(38, 48, 15)
    m.plank(56, 66, 8)
    m.exit_left("west", GW2, "east")
    m.exit_right("east", DEEP, "west")
    m.portal("glade", 60, GLADE, "stair", "Moth Glade", 8)
    for x, row in ((14, 0), (32, 0), (50, 0), (70, 0), (84, 0), (14, 33), (24, 33), (40, 26), (50, 26),
                   (20, 19), (30, 19), (56, 12), (68, 12)):
        m.enemy("geodite" if (x, row) in ((50, 0), (40, 26)) else "shardling", x, row)
    for x, row in ((22, 26), (46, 20), (64, 30), (30, 10), (80, 24), (60, 4)):
        m.enemy("prism_moth", x, row)
    m.player_start(3)
    return m


def lantern_grove() -> FieldMap:
    """Levels 13-15: a quiet side grove, all Prism Moths drawn to the glow."""
    m = FieldMap(GROVE, "Lantern Grove", REGION, 84, 26)
    m.look, m.weather, m.tint = "glass_lanterns", "fireflies", "c8c4e4"
    m.music = "res://assets/audio/music/glass_night.ogg"
    m.ground([(0, 22), (18, 21), (36, 22), (56, 21), (70, 22)])
    m.plank(10, 20, 18)
    m.plank(26, 34, 17)
    m.plank(42, 52, 18)
    m.plank(60, 70, 17)
    m.ledge(30, 50, 11)
    m.rope(32, 11)
    m.portal("hollow", 6, GW2, "grove", "Shard Hollow")
    for x, row in ((14, 14), (22, 13), (30, 14), (40, 15), (48, 13), (58, 14), (66, 13), (74, 15), (36, 6), (46, 6)):
        m.enemy("prism_moth", x, row)
    for x, row in ((44, 0), (64, 0), (36, 11), (46, 11)):
        m.enemy("geodite" if (x, row) == (64, 0) else "shardling", x, row)
    m.player_start(9)
    return m


def moth_glade() -> FieldMap:
    """Levels 14-17: a high glade above the canopy, thick with moths."""
    m = FieldMap(GLADE, "Moth Glade", REGION, 96, 28)
    m.look, m.weather, m.tint = "glass_moths", "petals", "f0dcf0"
    m.music = "res://assets/audio/music/glass_night.ogg"
    m.ground([(0, 24), (20, 23), (40, 24), (60, 22), (80, 23)])
    m.plank(12, 22, 20)
    m.plank(30, 40, 19)
    m.plank(48, 58, 20)
    m.plank(66, 76, 18)
    m.ledge(22, 40, 13)
    m.rope(24, 13)
    m.ledge(60, 80, 12)
    m.rope(78, 12)
    m.plank(44, 54, 10)
    m.portal("stair", 6, GW3, "glade", "Crystal Stair")
    for x, row in ((14, 16), (26, 15), (36, 16), (46, 14), (56, 16), (68, 13), (84, 16), (30, 7), (50, 5), (70, 6)):
        m.enemy("prism_moth", x, row)
    for x, row in ((32, 0), (52, 0), (72, 0), (88, 0), (28, 13), (36, 13), (66, 12), (74, 12)):
        m.enemy("geodite" if (x, row) == (72, 0) else "shardling", x, row)
    m.player_start(9)
    return m


def aurora_deep() -> FieldMap:
    """Levels 16-20: the deepest part of the Wood so far, under the brightest aurora."""
    m = FieldMap(DEEP, "Aurora Deep", REGION, 112, 30)
    m.look, m.weather, m.tint = "glass_aurora", "aurora_sparks", "b8c4e8"
    m.music = "res://assets/audio/music/glass_aurora.ogg"
    m.ground([(0, 26), (16, 25), (34, 26), (52, 24), (70, 25), (90, 26)])
    m.plank(8, 18, 22)
    m.plank(24, 34, 21)
    m.plank(40, 50, 22)
    m.ledge(54, 72, 17)
    m.rope(56, 17)
    m.plank(60, 70, 13)
    m.plank(78, 88, 21)
    m.ledge(86, 106, 15)
    m.rope(104, 15)
    m.plank(90, 100, 11)
    m.exit_left("west", GW3, "east")
    m.exit_right("east", HEART, "west")
    for x, row in ((10, 0), (26, 0), (42, 0), (58, 0), (76, 0), (96, 0), (60, 17), (68, 17), (90, 15), (100, 15)):
        m.enemy("geodite" if (x, row) in ((42, 0), (96, 0)) else "shardling", x, row)
    for x, row in ((20, 16), (38, 15), (50, 14), (66, 8), (82, 14), (96, 6), (74, 10)):
        m.enemy("prism_moth", x, row)
    m.player_start(3)
    return m


def aurora_heart() -> FieldMap:
    """The boss arena at the end of the Glass Wood: a wide hollow under the aurora where the Prism
    Warden guards the Wood's heart. A lighthouse by the entrance to rest at (and return to). Two low
    planks to jump to when crystal shockwaves run along the ground."""
    m = FieldMap(HEART, "Aurora Heart", REGION, 64, 24)
    m.look, m.weather, m.tint = "glass_heart", "aurora_sparks", "c8e4dc"
    m.music = "res://assets/audio/music/boss_prism_warden.ogg"
    m.ground([(0, 20)])
    m.plank(18, 26, 16)
    m.plank(38, 46, 16)
    m.plank(27, 37, 12)
    m.exit_left("west", DEEP, "east")
    m.lighthouse(5)
    m.boss("prism_warden", 48)
    m.player_start(3)
    return m


if __name__ == "__main__":
    for build in (prism_hollow, glimmer_path, shard_hollow, crystal_stair, lantern_grove, moth_glade, aurora_deep,
                  aurora_heart):
        build().write()
