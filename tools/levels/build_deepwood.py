"""Builds the Deepwood, the forest continent (levels 20-30): Mossbell, a village of log cabins and a
toadstool house where the sky ferry from Prism Hollow lands (and another leaves for the Sunfall Isles), and five field maps under giant trees,
home of the Mosslings (walking stumps), Thornbacks (bramble boars) and Sporepuffs (floating puffballs).

  Mossbell -> Mossy Trail -> Fallen Giant -> Rootbound Ruins -> Elder Grove
                                  |
                           Glowcap Hollow (portal)

    python3 tools/levels/build_deepwood.py   -> scenes/levels/deepwood/*.tscn

Change this script and run it again rather than editing the scenes by hand.
"""
from roomgen import FieldMap, Region

DIR = "res://scenes/levels/deepwood/"
TOWN = DIR + "mossbell.tscn"
TRAIL, GIANT, GLOW, RUINS, ELDER = (DIR + n + ".tscn" for n in (
    "deep_01_mossy_trail", "deep_02_fallen_giant", "deep_03_glowcap_hollow", "deep_04_rootbound_ruins",
    "deep_05_elder_grove"))
PRISM_HOLLOW = "res://scenes/levels/glass_reach/prism_hollow.tscn"
CORALCOVE = "res://scenes/levels/sunfall/coralcove.tscn"
ARENA = DIR + "deep_06_heartwood_hollow.tscn"
TANGLE = DIR + "deep_07_rootdeep_tangle.tscn"  # the big map (build_big_maps.py)
CROSSROADS = "res://scenes/levels/waystones/waystone_crossroads.tscn"
REGION = Region(area_name="Deepwood", music="res://assets/audio/music/deepwood.ogg",
                art_tiles="res://assets/tiles/deepwood_art_tileset.tres",
                decor="res://assets/sprites/decor/deepwood_decor.tres",
                backdrop="res://scenes/levels/backdrops/deepwood_backdrop.tscn")


def mossbell() -> FieldMap:
    m = FieldMap(TOWN, "Mossbell", REGION, 100, 20)
    m.look, m.weather, m.tint = "deep_town", "fireflies", "fff0e0"
    m.trees = False
    m.music = "res://assets/audio/music/mossbell.ogg"
    m.ground([(0, 17), (14, 16), (56, 15), (64, 14), (88, 15)])
    m.plank(2, 17, 14)  # the ferry pier
    m.plank(44, 52, 12)
    m.plank(74, 82, 10)
    m.ferry("ferry", 9, PRISM_HOLLOW, "deepwood", "Glass Reach", 60, arrival_dx=64)
    m.npc("Bram", "bram", 236, "TALK", [
        "Back to Prism Hollow? Sixty embers, the long way round the cloud sea.",
        "Smell that? Moss and rain. Best air on any island, if you don't mind the boars.",
    ], on_planks=True)
    for tex, x in (("moss_cottage", 320), ("branch_lamp", 400), ("moss_shop", 500), ("toad_house", 680), ("branch_lamp", 600),
                   ("branch_lamp", 860), ("moss_hall", 1140), ("branch_lamp", 1040), ("moss_cottage_bark", 1400),
                   ("branch_lamp", 1300), ("sign", 284)):
        m.building(tex, x)
    m.npc("Fennel", "fennel", 420, "TALK", [
        "Welcome to Mossbell! You came all the way from the Glass Reach? Then the trees already like you.",
        "The Deepwood starts past the hall. Mosslings are shy, Thornbacks are not. Watch your ankles.",
        "Something is waking under the Elder Tree. The forest has felt restless all season.",
    ])
    m.npc("Hazel", "hazel", 500, "SHOP", [
        "Honey tonics and nectar, straight from the hives in the branches. What'll it be?",
        "Bring me bark, bristles and spore dust. I turn them into things people actually want.",
    ], ("forest_tonic", "nectar_draught", "kelp_tonic", "skyberry_juice", "acorn_helm", "barkplate_vest", "vinegrip_gloves",
        "rootwalker_boots", "mossbark_blade", "briarwood_brush", "yewheart_bow", "bramble_shivs", "ember_stars", "rime_stars", "scroll_weapon_60", "scroll_hat_60",
        "scroll_coat_60", "scroll_gloves_60", "scroll_shoes_60"))
    m.npc("Rowan", "rowan", 1160, "TALK", [
        "I have watched these trees for eighty years, and they have watched me for longer.",
        "The Elder Tree is the oldest thing in the sky. When it stirs, all of us listen.",
    ])
    m.npc("Mirror", "mirror", 760, "MIRROR", [
        "A mirror in a frame of living bark. A little moss has crept onto the glass.",
        "Fancy a new look for the forest?",
    ])
    m.ferry("sunfall", 90, CORALCOVE, "ferry", "Sunfall Isles", 80)
    m.portal("crossroads", 60, CROSSROADS, "mossbell", "Waystone Crossroads")
    m.exit_right("east", TRAIL, "west")
    m.player_start(22)
    return m


def mossy_trail() -> FieldMap:
    """Levels 20-22: a winding path under the first giant trees; Mosslings and a few Sporepuffs."""
    m = FieldMap(TRAIL, "Mossy Trail", REGION, 116, 26)
    m.look, m.weather, m.tint = "deep_morning", "leaves", None
    m.ground([(0, 22), (18, 21), (36, 22), (54, 20), (76, 21), (96, 22)])
    m.plank(8, 18, 18)
    m.plank(26, 36, 17)
    m.plank(44, 54, 16)
    m.ledge(58, 78, 13)
    m.rope(60, 13)
    m.plank(66, 74, 9)
    m.plank(84, 94, 17)
    m.plank(100, 110, 18)
    m.exit_left("west", TOWN, "east")
    m.exit_right("east", GIANT, "west")
    for x in (14, 28, 42, 64, 86, 104):
        m.enemy("mossling", x, direction=1 if x % 4 else -1)
    for x, row in ((64, 13), (74, 13), (30, 0), (90, 0)):
        m.enemy("mossling", x, row)
    for x, row in ((36, 12), (80, 12), (106, 14)):
        m.enemy("sporepuff", x, row)
    m.player_start(3)
    return m


def fallen_giant() -> FieldMap:
    """Levels 21-24: a long fallen tree makes a high bridge over a rainy hollow. A portal by the
    roots leads down to Glowcap Hollow."""
    m = FieldMap(GIANT, "Fallen Giant", REGION, 110, 32)
    m.look, m.weather, m.tint = "deep_rain", "rain", "c4d0cc"
    m.ground([(0, 26), (14, 28), (34, 29), (62, 28), (82, 27), (96, 26)])
    m.ledge(18, 90, 18)  # the fallen trunk, end to end
    m.rope(20, 18)
    m.rope(88, 18)
    m.plank(28, 40, 24)
    m.plank(56, 68, 24)
    m.plank(40, 52, 14)
    m.plank(66, 78, 14)
    m.exit_left("west", TRAIL, "east")
    m.exit_right("east", RUINS, "west")
    m.portal("glow", 8, GLOW, "giant", "Glowcap Hollow")
    for x, row in ((16, 0), (30, 0), (46, 0), (60, 0), (74, 0), (100, 0)):
        m.enemy("mossling", x, row)
    for x, row in ((26, 18), (40, 18), (54, 18), (70, 18), (84, 18)):
        m.enemy("thornback", x, row)
    for x, row in ((48, 8), (72, 6), (36, 22)):
        m.enemy("sporepuff", x, row)
    m.player_start(3)
    return m


def glowcap_hollow() -> FieldMap:
    """Levels 23-26: a dark side hollow lit by giant glowing mushrooms, full of Sporepuffs."""
    m = FieldMap(GLOW, "Glowcap Hollow", REGION, 88, 26)
    m.look, m.weather, m.tint = "deep_glow", "spores", "b8c8e0"
    m.music = "res://assets/audio/music/deep_glow.ogg"
    m.ground([(0, 22), (16, 21), (34, 22), (52, 21), (70, 22)])
    m.plank(10, 20, 18)
    m.plank(26, 36, 17)
    m.plank(44, 54, 18)
    m.plank(62, 72, 17)
    m.ledge(30, 52, 11)
    m.rope(32, 11)
    m.plank(38, 46, 7)
    m.portal("giant", 5, GIANT, "glow", "Fallen Giant")
    m.portal("tangle", 82, TANGLE, "glow", "Rootdeep Tangle", 19)
    for x, row in ((14, 14), (24, 13), (34, 14), (44, 15), (52, 13), (62, 14), (72, 13), (80, 15), (40, 6), (48, 4)):
        m.enemy("sporepuff", x, row)
    for x, row in ((28, 0), (48, 0), (66, 0), (36, 11), (46, 11)):
        m.enemy("mossling", x, row)
    m.player_start(9)
    return m


def rootbound_ruins() -> FieldMap:
    """Levels 24-27: old stone arches strangled by roots, a stepped climb; Thornback country."""
    m = FieldMap(RUINS, "Rootbound Ruins", REGION, 104, 36)
    m.look, m.weather, m.tint = "deep_ruins", "autumn", "ffe8d0"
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
    m.exit_left("west", GIANT, "east")
    m.exit_right("east", ELDER, "west")
    m.portal("tangle", 44, TANGLE, "ruins", "Rootdeep Tangle", 28)
    for x, row in ((12, 0), (30, 0), (46, 0), (62, 0), (78, 0), (96, 0), (14, 25), (22, 25), (40, 19), (48, 19),
                   (64, 23), (74, 23), (72, 14), (84, 14)):
        m.enemy("thornback" if x % 3 else "mossling", x, row)
    for x, row in ((26, 14), (58, 10), (88, 20), (40, 6)):
        m.enemy("sporepuff", x, row)
    m.player_start(3)
    return m


def elder_grove() -> FieldMap:
    """Levels 26-30: the grove round the Elder Tree at dusk, the forest's oldest and fiercest."""
    m = FieldMap(ELDER, "Elder Grove", REGION, 112, 28)
    m.look, m.weather, m.tint = "deep_elder", "fireflies", "c0c8e0"
    m.music = "res://assets/audio/music/deep_glow.ogg"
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
    m.exit_left("west", RUINS, "east")
    m.exit_right("east", ARENA, "west")  # the boss arena (build_arenas.py)
    for x, row in ((12, 0), (28, 0), (44, 0), (62, 0), (80, 0), (98, 0), (64, 15), (74, 15), (98, 16), (104, 16)):
        m.enemy("thornback", x, row)
    for x, row in ((20, 14), (38, 13), (52, 14), (70, 6), (86, 12), (100, 10)):
        m.enemy("sporepuff", x, row)
    for x, row in ((34, 0), (88, 0)):
        m.enemy("mossling", x, row)
    m.player_start(3)
    return m


if __name__ == "__main__":
    for build in (mossbell, mossy_trail, fallen_giant, glowcap_hollow, rootbound_ruins, elder_grove):
        build().write()
