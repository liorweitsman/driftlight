"""Builds the Sunfall Isles, the tropical continent (levels 30-40): Coralcove, a beach town of coral
cottages and huts on stilts where the sky ferry from Mossbell lands, and five field maps of palm
beaches, lagoons, a sunken reef, jungle steps and a stormy cape. Home of the Nutlings (hopping
coconuts), Snapclaws (sand crabs) and Jellyblooms (floating jellyfish).

  Coralcove -> Palm Shore -> Lagoon Falls -> Jungle Steps -> Stormbreak Cape
                                  |
                             Sunken Reef (portal)

    python3 tools/levels/build_sunfall.py   -> scenes/levels/sunfall/*.tscn

Change this script and run it again rather than editing the scenes by hand.
"""
from roomgen import FieldMap, Region

DIR = "res://scenes/levels/sunfall/"
TOWN = DIR + "coralcove.tscn"
SHORE, FALLS, REEF, JUNGLE, CAPE = (DIR + n + ".tscn" for n in (
    "sun_01_palm_shore", "sun_02_lagoon_falls", "sun_03_sunken_reef", "sun_04_jungle_steps", "sun_05_stormbreak_cape"))
MOSSBELL = "res://scenes/levels/deepwood/mossbell.tscn"
DUNEHAVEN = "res://scenes/levels/sandsea/dunehaven.tscn"
MUSIC = "res://assets/audio/music/"
ARENA = DIR + "sun_06_wreck_lagoon.tscn"
CROSSROADS = "res://scenes/levels/waystones/waystone_crossroads.tscn"
REGION = Region(area_name="Sunfall Isles", music=MUSIC + "sunfall.ogg",
                art_tiles="res://assets/tiles/sunfall_art_tileset.tres",
                decor="res://assets/sprites/decor/sunfall_decor.tres",
                backdrop="res://scenes/levels/backdrops/sunfall_backdrop.tscn")


def coralcove() -> FieldMap:
    m = FieldMap(TOWN, "Coralcove", REGION, 100, 20)
    m.look, m.weather, m.tint = "sun_town", "hibiscus", "fff0e0"
    m.trees = False
    m.music = MUSIC + "coralcove.ogg"
    m.ground([(0, 17), (14, 16), (56, 15), (64, 14), (88, 15)])
    m.plank(2, 17, 14)  # the ferry pier
    m.plank(44, 52, 12)
    m.plank(74, 82, 10)
    m.ferry("ferry", 9, MOSSBELL, "sunfall", "Deepwood", 80, arrival_dx=64)
    m.ferry("sandsea", 92, DUNEHAVEN, "ferry", "Sandsea", 100)
    m.portal("crossroads", 60, CROSSROADS, "coralcove", "Waystone Crossroads")
    m.npc("Bram", "bram", 236, "TALK", [
        "Back to the Deepwood? Eighty embers. Long crossing, but the view's worth every coin.",
        "Warmest air in the whole sky. I'd retire here if the crabs would let me.",
        "The other ferry, past the big hall, crosses to the Sandsea. Bring a hat.",
    ], on_planks=True)
    for tex, x in (("beach_cottage", 320), ("tiki_lamp", 400), ("beach_shop", 520), ("stilt_hut", 700), ("tiki_lamp", 620),
                   ("tiki_lamp", 880), ("beach_hall", 1140), ("tiki_lamp", 1040), ("beach_cottage_aqua", 1330),
                   ("tiki_lamp", 1250), ("sign", 284)):
        m.building(tex, x)
    m.npc("Nalu", "nalu", 420, "TALK", [
        "Aloha-ish! Welcome to Coralcove. Sand between your toes yet? Give it a minute.",
        "Palm Shore's right past the hall. The Nutlings look friendly. They are not friendly.",
        "The sea's been glowing at night, out past the reef. Ama won't say why, but Ama knows.",
    ])
    m.npc("Suri", "suri", 520, "SHOP", [
        "Coconut milk, mango nectar, sun hats! Everything a hero needs on a hot day.",
        "Husks, pincers, jelly... I can turn anything the beach throws at you into something useful.",
    ], ("coconut_milk", "mango_nectar", "forest_tonic", "nectar_draught", "straw_sunhat", "breezy_shirt", "pearl_gloves",
        "sandstride_sandals", "coralfang_sabre", "shellfin_brush", "palmstring_bow", "coral_kris", "spark_stars", "galesteel_stars", "scroll_weapon_60", "scroll_hat_60",
        "scroll_coat_60", "scroll_gloves_60", "scroll_shoes_60"))
    m.npc("Ama", "ama", 1160, "TALK", [
        "Sit, sit. The tide brings everyone to Coralcove sooner or later.",
        "The light that leaves the sky has to go somewhere. The sea remembers where.",
    ])
    m.npc("Mirror", "mirror", 780, "MIRROR", [
        "A mirror framed with seashells. Someone has stuck a starfish on the corner.",
        "Fancy a holiday look?",
    ])
    m.exit_right("east", SHORE, "west")
    m.player_start(22)
    return m


def palm_shore() -> FieldMap:
    """Levels 30-32: a long white beach under leaning palms; Nutlings everywhere, a few Snapclaws."""
    m = FieldMap(SHORE, "Palm Shore", REGION, 116, 26)
    m.look, m.weather, m.tint = "sun_beach", "hibiscus", None
    m.ground([(0, 22), (20, 21), (38, 22), (56, 20), (78, 21), (98, 22)])
    m.plank(8, 18, 18)
    m.plank(28, 38, 17)
    m.plank(46, 56, 16)
    m.ledge(60, 80, 14)
    m.rope(62, 14)
    m.plank(66, 74, 10)
    m.plank(86, 96, 17)
    m.plank(102, 112, 18)
    m.exit_left("west", TOWN, "east")
    m.exit_right("east", FALLS, "west")
    for x in (14, 30, 44, 66, 88, 106):
        m.enemy("nutling", x, direction=1 if x % 4 else -1)
    for x, row in ((66, 14), (76, 14), (32, 0), (92, 0)):
        m.enemy("nutling", x, row)
    for x in (52, 98):
        m.enemy("snapclaw", x)
    m.player_start(3)
    return m


def lagoon_falls() -> FieldMap:
    """Levels 31-34: a lagoon under a tall waterfall, with stepping stones up the cliff and
    Jellyblooms drifting in the spray. A portal by the water leads down to the Sunken Reef."""
    m = FieldMap(FALLS, "Lagoon Falls", REGION, 110, 30)
    m.look, m.weather, m.tint = "sun_lagoon", "sea_spray", "eafaff"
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
    m.exit_left("west", SHORE, "east")
    m.exit_right("east", JUNGLE, "west")
    m.portal("reef", 8, REEF, "falls", "Sunken Reef")
    for x, row in ((14, 0), (30, 0), (48, 0), (64, 0), (90, 0), (102, 0), (26, 19), (38, 19), (62, 20), (78, 20)):
        m.enemy("nutling" if x % 3 else "snapclaw", x, row)
    for x, row in ((34, 10), (52, 8), (70, 10), (90, 12), (42, 22)):
        m.enemy("jellybloom", x, row)
    m.player_start(3)
    return m


def sunken_reef() -> FieldMap:
    """Levels 33-36: a dusky reef of coral arches where the tide has gone out, full of Jellyblooms."""
    m = FieldMap(REEF, "Sunken Reef", REGION, 88, 26)
    m.look, m.weather, m.tint = "sun_reef", "sea_spray", "f0d0e0"
    m.music = MUSIC + "sun_dusk.ogg"
    m.ground([(0, 22), (16, 21), (34, 22), (52, 21), (70, 22)])
    m.plank(10, 20, 18)
    m.plank(26, 36, 17)
    m.plank(44, 54, 18)
    m.plank(62, 72, 17)
    m.ledge(30, 52, 12)
    m.rope(32, 12)
    m.plank(38, 46, 8)
    m.portal("falls", 5, FALLS, "reef", "Lagoon Falls")
    for x, row in ((14, 14), (24, 13), (34, 14), (44, 15), (52, 13), (62, 14), (72, 13), (80, 15), (40, 6), (48, 4)):
        m.enemy("jellybloom", x, row)
    for x, row in ((28, 0), (48, 0), (66, 0), (36, 12), (46, 12)):
        m.enemy("snapclaw", x, row)
    m.player_start(9)
    return m


def jungle_steps() -> FieldMap:
    """Levels 34-37: terraces climbing through the jungle past huge carved stone faces."""
    m = FieldMap(JUNGLE, "Jungle Steps", REGION, 104, 36)
    m.look, m.weather, m.tint = "sun_jungle", "leaves", "e8f8e0"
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
    m.exit_left("west", FALLS, "east")
    m.exit_right("east", CAPE, "west")
    for x, row in ((12, 0), (30, 0), (46, 0), (62, 0), (78, 0), (96, 0), (14, 25), (22, 25), (40, 19), (48, 19),
                   (64, 23), (74, 23), (72, 14), (84, 14)):
        m.enemy("snapclaw" if x % 3 else "nutling", x, row)
    for x, row in ((26, 14), (58, 10), (88, 20), (40, 6)):
        m.enemy("jellybloom", x, row)
    m.player_start(3)
    return m


def stormbreak_cape() -> FieldMap:
    """Levels 36-40: a windswept headland at the end of the isles where storms roll in off the sea."""
    m = FieldMap(CAPE, "Stormbreak Cape", REGION, 112, 28)
    m.look, m.weather, m.tint = "sun_storm", "rain", "b8c4c8"
    m.music = MUSIC + "sun_dusk.ogg"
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
    m.exit_left("west", JUNGLE, "east")
    m.exit_right("east", ARENA, "west")  # the boss arena (build_arenas.py)
    for x, row in ((12, 0), (28, 0), (44, 0), (62, 0), (80, 0), (98, 0), (64, 15), (74, 15), (98, 16), (104, 16)):
        m.enemy("snapclaw", x, row)
    for x, row in ((20, 14), (38, 13), (52, 14), (70, 6), (86, 12), (100, 10)):
        m.enemy("jellybloom", x, row)
    for x, row in ((34, 0), (88, 0)):
        m.enemy("nutling", x, row)
    m.player_start(3)
    return m


if __name__ == "__main__":
    for build in (coralcove, palm_shore, lagoon_falls, sunken_reef, jungle_steps, stormbreak_cape):
        build().write()
