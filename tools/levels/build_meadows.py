"""Builds Windlight Meadows: the fields east of Windlight (levels 5-12), five maps with ropes,
plank ledges, Hush and Gustlings, ending at the Ferry Landing.

    python3 tools/levels/build_meadows.py   -> scenes/levels/windlight_meadows/*.tscn

Grid rows count down from the top; the player jumps about 4 tiles high, so planks sit 3-4 rows
above what's below them, and taller ledges get a rope.
"""
from roomgen import FieldMap, Region

DIR = "res://scenes/levels/windlight_meadows/"
TOWN = "res://scenes/levels/windward_isles/windlight.tscn"
M1, M2, M3, M4, HOLLOW = (DIR + n + ".tscn" for n in
                          ("meadow_01_meadow_path", "meadow_02_kite_hill", "meadow_03_windmill_rise",
                           "meadow_04_ferry_landing", "meadow_05_breezy_hollow"))
PRISM_HOLLOW = "res://scenes/levels/glass_reach/prism_hollow.tscn"
ARENA = DIR + "meadow_06_mill_crown.tscn"
HEIGHTS = DIR + "meadow_07_gullwing_heights.tscn"  # the big map (build_big_maps.py)
REGION = Region(area_name="Windlight Meadows", music="res://assets/audio/music/windlight_meadows.ogg",
                backdrop="res://scenes/levels/backdrops/windlight_meadows_backdrop.tscn")


def meadow_path() -> FieldMap:
    m = FieldMap(M1, "Meadow Path", REGION, 120, 26)
    m.look, m.weather, m.tint = "meadow_morning", "leaves", None
    m.ground([(0, 22), (30, 21), (52, 20), (78, 21), (100, 22)])
    m.plank(8, 18, 18)
    m.plank(34, 46, 17)
    m.plank(60, 72, 16)
    m.plank(86, 98, 17)
    m.ledge(40, 60, 11)
    m.rope(42, 11)
    m.plank(46, 56, 7)
    m.ledge(84, 104, 10)
    m.rope(101, 10)
    m.exit_left("west", TOWN, "meadow")
    m.exit_right("east", M2, "west")
    for x in (14, 26, 66, 92, 112):
        m.enemy("tufthop" if x in (26, 92) else "hush", x, direction=1 if x % 2 else -1)
    for x, row in ((48, 11), (56, 11), (90, 10), (96, 10)):
        m.enemy("hush", x, row)
    for x in (38, 70, 108):
        m.enemy("gustling", x, 14)
    m.player_start(3)
    return m


def kite_hill() -> FieldMap:
    m = FieldMap(M2, "Kite Hill", REGION, 100, 36)
    m.look, m.weather, m.tint = "meadow_kites", "petals", None
    m.music = "res://assets/audio/music/meadow_kites.ogg"
    m.ground([(0, 32), (24, 31), (46, 29), (70, 27), (86, 26)])
    m.ledge(8, 30, 24)
    m.rope(10, 24)
    m.plank(32, 42, 27)
    m.ledge(34, 58, 18)
    m.rope(56, 18)
    m.plank(22, 32, 20)
    m.ledge(60, 84, 12)
    m.rope(62, 12)
    m.plank(70, 90, 7)
    m.plank(46, 54, 14)
    m.exit_left("west", M1, "east")
    m.exit_right("east", M3, "west")
    m.portal("hollow", 86, HOLLOW, "kite", "Breezy Hollow", 7)
    m.portal("heights", 44, HEIGHTS, "kite", "Gullwing Heights", 26)
    for x, row in ((6, 0), (20, 26), (16, 24), (26, 24), (40, 18), (50, 18), (66, 12), (78, 12), (60, 28), (80, 27)):
        m.enemy("tufthop" if (x, row) in ((40, 18), (78, 12)) else "hush", x, row)
    for x, row in ((14, 18), (44, 12), (72, 22), (30, 12), (88, 20), (76, 4)):
        m.enemy("gustling", x, row)
    m.player_start(3)
    return m


def windmill_rise() -> FieldMap:
    m = FieldMap(M3, "Windmill Rise", REGION, 110, 28)
    m.look, m.weather, m.tint = "meadow_golden", "fluff", "fff0dc"
    m.music = "res://assets/audio/music/meadow_kites.ogg"
    m.ground([(0, 24), (16, 23), (34, 24), (50, 22), (64, 20), (84, 22), (98, 24)])
    m.plank(6, 14, 20)
    m.plank(20, 30, 19)
    m.plank(38, 48, 20)
    m.plank(54, 62, 18)
    m.ledge(66, 82, 13)
    m.rope(68, 13)
    m.plank(70, 80, 9)
    m.plank(88, 100, 18)
    m.ledge(18, 34, 12)
    m.rope(31, 12, 19)
    m.exit_left("west", M2, "east")
    m.exit_right("east", M4, "west")
    for x, row in ((10, 0), (24, 0), (42, 0), (58, 0), (90, 0), (104, 0), (22, 12), (28, 12), (72, 13), (78, 13)):
        m.enemy("tufthop" if (x, row) in ((24, 0), (90, 0), (72, 13)) else "hush", x, row)
    for x, row in ((14, 14), (36, 14), (60, 12), (86, 14), (96, 10), (74, 5)):
        m.enemy("gustling", x, row)
    m.player_start(3)
    return m


def ferry_landing() -> FieldMap:
    m = FieldMap(M4, "Ferry Landing", REGION, 72, 22)
    m.look, m.weather, m.tint = "meadow_sunset", "feathers", "ffe4d8"
    m.music = "res://assets/audio/music/meadow_dusk.ogg"
    m.ground([(0, 18), (40, 17), (56, 18)])
    m.plank(14, 24, 14)
    m.plank(30, 38, 13)
    m.plank(58, 70, 15)  # the old ferry dock
    m.exit_left("west", M3, "east")
    m.ferry("ferry", 66, PRISM_HOLLOW, "ferry", "Glass Reach", 30)
    m.npc("Bram", "bram", 952, "TALK", [
        "All aboard for the Glass Reach! Thirty embers and she'll carry you over the cloud sea.",
        "Over there the trees are made of glass and the moss glows at night. Mind the shards.",
        "Folk in Prism Hollow trade in crystal. Bring embers, and bring potions.",
    ], on_planks=True)
    for x in (10, 22, 46):
        m.enemy("tufthop" if x == 22 else "hush", x)
    for x, row in ((18, 10), (34, 9), (52, 12)):
        m.enemy("gustling", x, row)
    m.player_start(3)
    return m


def breezy_hollow() -> FieldMap:
    m = FieldMap(HOLLOW, "Breezy Hollow", REGION, 80, 26)
    m.look, m.weather, m.tint = "meadow_evening", "fireflies", "c4c8f0"
    m.music = "res://assets/audio/music/meadow_dusk.ogg"
    m.ground([(0, 22), (20, 21), (44, 22), (60, 21)])
    m.plank(8, 18, 18)
    m.plank(26, 36, 17)
    m.plank(46, 56, 18)
    m.plank(64, 74, 17)
    m.ledge(14, 30, 11)
    m.rope(16, 11)
    m.ledge(50, 66, 11)
    m.rope(64, 11)
    m.portal("kite", 6, M2, "hollow", "Kite Hill")
    m.portal("heights", 40, HEIGHTS, "breezy", "Gullwing Heights", 19)
    m.exit_right("east", ARENA, "west")  # the boss arena (build_arenas.py)
    for x, row in ((22, 0), (40, 0), (70, 0), (20, 11), (56, 11)):
        m.enemy("tufthop" if (x, row) in ((40, 0), (56, 11)) else "hush", x, row)
    for x, row in ((12, 14), (24, 13), (34, 12), (44, 14), (54, 13), (68, 12), (30, 6), (58, 6)):
        m.enemy("gustling", x, row)
    m.player_start(8)
    return m


if __name__ == "__main__":
    for build in (meadow_path, kite_hill, windmill_rise, ferry_landing, breezy_hollow):
        build().write()
