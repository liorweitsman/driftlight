"""The boss arenas: one at the end of each area, where its boss waits (the Prism Warden's Aurora
Heart is in build_glass_reach.py). Each is a wide, flat hollow with solid ground all along, a
lighthouse by the entrance to rest at (and come back to), and three planks to jump onto when
shockwaves run along the ground or spikes burst out of it.

    python3 tools/levels/build_arenas.py

The way in is a doorway on the right edge of each area's last map (in its build_<area>.py), or a
portal by the Anchor Lighthouse in the hand-made Silent Anchor room.
"""
from __future__ import annotations

import build_deepwood
import build_frostpeak
import build_meadows
import build_sandsea
import build_sunfall
from roomgen import FieldMap, Region

MUSIC = "res://assets/audio/music/"
SHOALS = Region(area_name="Rope Shoals", music=MUSIC + "boss_anchor_warden.ogg")
SILENT_ANCHOR = "res://scenes/levels/rope_shoals/shoals_07_silent_anchor.tscn"

# path, title, region, look, weather, tint, music, boss, way back (map, its exit id), boss level (for the docs)
ARENAS = [
    ("res://scenes/levels/rope_shoals/shoals_08_anchor_deck.tscn", "Anchor Deck", SHOALS, "shoals_anchor", "feathers",
     "f0d0c8", "boss_anchor_warden", "anchor_warden", (SILENT_ANCHOR, "deck"), "exit"),
    (build_meadows.DIR + "meadow_06_mill_crown.tscn", "Mill Crown", build_meadows.REGION, "meadow_mill", "petals",
     "f4ecf8", "boss_anchor_warden", "galebrow", (build_meadows.HOLLOW, "east"), "edge"),
    (build_deepwood.DIR + "deep_06_heartwood_hollow.tscn", "Heartwood Hollow", build_deepwood.REGION, "deep_heart",
     "spores", "b8d8c8", "boss_prism_warden", "hollowhart", (build_deepwood.ELDER, "east"), "edge"),
    (build_sunfall.DIR + "sun_06_wreck_lagoon.tscn", "Wreck Lagoon", build_sunfall.REGION, "sun_wreck", "sea_spray",
     "c0d4e8", "boss_anchor_warden", "coralback", (build_sunfall.CAPE, "east"), "edge"),
    (build_sandsea.DIR + "sand_06_sun_throne.tscn", "Sun Throne", build_sandsea.REGION, "sand_throne", "motes",
     "ffd8c0", "boss_prism_warden", "sunscarab", (build_sandsea.RUINS, "east"), "edge"),
    (build_frostpeak.DIR + "frost_07_glacier_crown.tscn", "Glacier Crown", build_frostpeak.REGION, "frost_crown",
     "glass_snow", "c8dcf0", "boss_prism_warden", "rimeback", (build_frostpeak.SUMMIT, "east"), "edge"),
]


def arena(path: str, title: str, region: Region, look: str, weather: str, tint: str, music: str, boss: str,
          back: tuple) -> FieldMap:
    m = FieldMap(path, title, region, 68, 24)
    m.look, m.weather, m.tint = look, weather, tint
    m.music = MUSIC + music + ".ogg"
    m.ground([(0, 20)])
    m.plank(18, 26, 16)
    m.plank(42, 50, 16)
    m.plank(29, 39, 12)
    m.exit_left("west", back[0], back[1])
    m.lighthouse(5)
    m.boss(boss, 54)
    m.player_start(3)
    return m


def arena_path(boss: str) -> str:
    return next(a[0] for a in ARENAS if a[7] == boss)


if __name__ == "__main__":
    for path, title, region, look, weather, tint, music, boss, back, _ in ARENAS:
        arena(path, title, region, look, weather, tint, music, boss, back).write()
