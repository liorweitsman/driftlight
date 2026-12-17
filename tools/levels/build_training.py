"""Builds the training grounds: one map per level range, packed with a single kind of creature, for
grinding (Lior, 2026-12-17). Each is a three-storey stepped hill: a long ground floor and three tiers
above it, each a little shorter than the one below (so walking off a tier's end lands on the next one
down, never a long fall), ropes between the tiers, and around thirty creatures spread over every floor.

They are meant to be a real fight: creatures here are tougher, hit harder and are elites more often than
the same kind out in the field, come back sooner, and give a bit more EXP for it (Room "Training"
exports, set from TRAINING below). The Waystone Crossroads has a waystone to each (no visit needed),
and each has one back.

    python3 tools/levels/build_training.py   -> scenes/levels/training/*.tscn

Change this script and run it again rather than editing the scenes by hand.
"""
from roomgen import FieldMap

import build_big_maps as hub
import build_deepwood as deep
import build_frostpeak as frost
import build_glass_reach as glass
import build_meadows as meadows
import build_sandsea as sand
import build_sunfall as sun

MUSIC = "res://assets/audio/music/"
DIR = "res://scenes/levels/training/"
# How much tougher training creatures are than the same kind in the field (Room "Training" exports).
TRAINING = {"creature_health": 1.5, "creature_damage": 1.3, "creature_xp": 1.25, "creature_elite_chance": 0.1}
# Seconds before a defeated creature comes back (the field's is 7).
RESPAWN = 4.0
WIDTH, HEIGHT = 96, 34
GROUND = 30
# Tiers: (first tile, last tile, row). Each is shorter than the one below, so its ends sit over that tier.
TIERS = [(5, 91, 24), (10, 86, 18), (15, 81, 12)]

# (file name, title, levels, region, creature, look, weather, tint, music, stone id)
GROUNDS = [
    ("train_01_tufthop_warren", "Tufthop Warren", "5-10", meadows.REGION, "tufthop", "meadow_golden", "fluff",
     "fff0dc", "meadow_kites.ogg", "train_tufthop"),
    ("train_02_shardling_quarry", "Shardling Quarry", "10-15", glass.REGION, "shardling", "glass_cave", "cave_dust",
     "c8c0e8", "under_clouds.ogg", "train_shardling"),
    ("train_03_thornback_thicket", "Thornback Thicket", "21-26", deep.REGION, "thornback", "deep_morning", "leaves",
     None, None, "train_thornback"),
    ("train_04_snapclaw_shallows", "Snapclaw Shallows", "30-35", sun.REGION, "snapclaw", "sun_beach", "sea_spray",
     None, None, "train_snapclaw"),
    ("train_05_scarabite_pits", "Scarabite Pits", "40-45", sand.REGION, "scarabite", "sand_dunes", "sand", None, None,
     "train_scarabite"),
    ("train_06_icehorn_ridge", "Icehorn Ridge", "50-55", frost.REGION, "icehorn", "frost_slopes", "snow", None, None,
     "train_icehorn"),
]


def path_of(file_name: str) -> str:
    return DIR + file_name + ".tscn"


def training_ground(file_name, title, levels, region, creature, look, weather, tint, music, stone) -> FieldMap:
    m = FieldMap(path_of(file_name), title, region, WIDTH, HEIGHT)
    m.look, m.weather, m.tint = look, weather, tint
    if music:
        m.music = MUSIC + music
    m.training = dict(TRAINING)
    m.respawn = RESPAWN
    m.ground([(0, GROUND)])
    for x0, x1, row in TIERS:
        m.ledge(x0, x1, row)
    # Ropes up each tier, near both ends and in the middle (each hangs to the floor below it).
    for x0, x1, row in TIERS:
        for x in (x0 + 3, (x0 + x1) // 2, x1 - 4):
            m.rope(x, row)
    m.portal("crossroads", 2, hub.CROSSROADS, stone, "Waystone Crossroads", from_row=GROUND)
    m.lighthouse(93, from_row=GROUND)
    # The creatures: every 7 tiles or so on the ground and on each tier, facing either way.
    spots = [(x, GROUND) for x in range(14, 88, 7)]
    for x0, x1, row in TIERS:
        spots += [(x, row) for x in range(x0 + 6, x1 - 3, 7)]
    for k, (x, row) in enumerate(spots):
        m.enemy(creature, x, row, 1 if k % 2 else -1)
    m.player_start(4, from_row=GROUND)
    return m


if __name__ == "__main__":
    for ground in GROUNDS:
        training_ground(*ground).write()
    print(f"wrote {len(GROUNDS)} training grounds")
