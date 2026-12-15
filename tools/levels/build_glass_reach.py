"""Builds the Glass Reach, the second continent (levels 10-22): Prism Hollow, its town, where the sky
ferry from the Windward Isles lands. (The Glass Wood fields east of town come next.)

    python3 tools/levels/build_glass_reach.py   -> scenes/levels/glass_reach/*.tscn

Change this script and run it again rather than editing the scenes by hand.
"""
from roomgen import FieldMap, Region

DIR = "res://scenes/levels/glass_reach/"
TOWN = DIR + "prism_hollow.tscn"
FERRY_LANDING = "res://scenes/levels/windlight_meadows/meadow_04_ferry_landing.tscn"
REGION = Region(area_name="Glass Reach", music="res://assets/audio/music/glass_wood.ogg",
                art_tiles="res://assets/tiles/glass_reach_art_tileset.tres",
                decor="res://assets/sprites/decor/glass_reach_decor.tres",
                backdrop="res://scenes/levels/backdrops/glass_reach_backdrop.tscn")


def prism_hollow() -> FieldMap:
    m = FieldMap(TOWN, "Prism Hollow", REGION, 104, 20)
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
    ], ("kelp_tonic", "skyberry_juice"))
    m.player_start(22)
    return m


if __name__ == "__main__":
    for build in (prism_hollow,):
        build().write()
