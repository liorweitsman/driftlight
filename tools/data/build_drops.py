"""Writes the creature drops, potions and loot tables for the biome continents from the Sunfall
Isles on (data/items/<id>.tres, data/loot/<creature>_loot.tres), so each region's drops sit side by
side. Gear comes from build_gear.py; icons from tools/art/draw_items.py (same ids).

    python3 tools/data/build_drops.py

A loot table lists (item, chance per kill, most dropped at once). Every creature also drops the
shared upgrade scrolls (SCROLL_DROPS).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ETC, POTION = 2, 1

# id, name, description, sell price
ETC_ITEMS = [
    ("coconut_husk", "Coconut Husk", "A hairy scrap of husk from a Nutling. It still smells faintly of milk.", 20),
    ("snapclaw_pincer", "Snapclaw Pincer", "A hard red claw tip. Hold it carefully, it remembers how to pinch.", 24),
    ("jelly_drop", "Jelly Drop", "A wobbly drop of Jellybloom jelly that glows softly in the dark.", 22),
    ("scarab_shell", "Scarab Shell", "A shiny golden wing case from a Scarabite. Jewellers love these.", 30),
    ("cactus_flower", "Cactus Flower", "A bright pink flower from a Cactling's head. It never wilts.", 32),
    ("snow_fluff", "Snow Fluff", "A soft tuft from a Snowbun. It never melts, even by the fire.", 40),
    ("ice_horn_shard", "Ice Horn Shard", "A clear chip of Icehorn horn, cold enough to keep a drink chilled all day.", 46),
    ("frost_crystal", "Frost Crystal", "A perfect six-pointed crystal left behind by a Frostwisp.", 43),
    ("ray_scale", "Ray Scale", "A smooth sandy scale from a Duneray. It is always warm.", 31),
]
# id, name, description, heal_hp, heal_mp, sell price
POTIONS = [
    ("coconut_milk", "Coconut Milk", "Cool, sweet coconut milk from Coralcove. Restores 220 HP.", 220, 0, 42),
    ("mango_nectar", "Mango Nectar", "Thick golden mango juice with a pinch of sea salt. Restores 130 MP.", 0, 130, 50),
    ("date_cake", "Date Cake", "A sticky cake of pressed dates and honey from Dunehaven. Restores 320 HP.", 320, 0, 60),
    ("mint_tea", "Mint Tea", "Sweet hot mint tea, poured from high up. Restores 190 MP.", 0, 190, 70),
    ("hot_cocoa", "Hot Cocoa", "A mug of thick hot cocoa from Hollowfrost, with a marshmallow. Restores 450 HP.", 450, 0, 80),
    ("berry_cordial", "Snowberry Cordial", "Warm cordial of red snowberries and spice. Restores 260 MP.", 0, 260, 90),
]
SCROLL_DROPS = [(f"scroll_{slot}_{rate}", chance, 1) for rate, chance in ((100, 0.012), (60, 0.006), (10, 0.0008))
                for slot in ("weapon", "hat", "coat", "gloves", "shoes")]
LOOT = {
    "nutling": [("coconut_husk", 0.6, 2), ("coconut_milk", 0.1, 1), ("mango_nectar", 0.05, 1), ("straw_sunhat", 0.015, 1),
                ("breezy_shirt", 0.012, 1), ("sandstride_sandals", 0.012, 1), ("coralfang_sabre", 0.012, 1),
                ("shellfin_brush", 0.012, 1), ("palmstring_bow", 0.012, 1), ("coral_kris", 0.012, 1), ("pearl_gloves", 0.012, 1),
                ("turtleshell_mail", 0.005, 1), ("sunfall_diadem", 0.0005, 1),
               ("spark_stars", 0.03, 15)],
    "snapclaw": [("snapclaw_pincer", 0.6, 2), ("coconut_milk", 0.12, 1), ("mango_nectar", 0.06, 1), ("tidebreaker", 0.008, 1),
                 ("squidink_quill", 0.006, 1), ("trade_wind_bow", 0.006, 1), ("undertow_fangs", 0.006, 1), ("pincer_gauntlets", 0.003, 1),
                 ("turtleshell_mail", 0.006, 1), ("surfskimmer_boots", 0.002, 1), ("pearl_gloves", 0.012, 1),
                 ("sandstride_sandals", 0.012, 1), ("sunfall_diadem", 0.0008, 1),
                ("galesteel_stars", 0.025, 15)],
    "jellybloom": [("jelly_drop", 0.6, 2), ("mango_nectar", 0.1, 1), ("coconut_milk", 0.06, 1), ("hibiscus_crown", 0.006, 1),
                   ("squidink_quill", 0.006, 1), ("shellfin_brush", 0.012, 1), ("palmstring_bow", 0.012, 1), ("coral_kris", 0.012, 1),
                   ("straw_sunhat", 0.015, 1), ("surfskimmer_boots", 0.002, 1), ("trade_wind_bow", 0.006, 1), ("undertow_fangs", 0.006, 1),
                   ("sunfall_diadem", 0.0005, 1),
                  ("spark_stars", 0.02, 12), ("galesteel_stars", 0.02, 12)],
    "scarabite": [("scarab_shell", 0.6, 2), ("date_cake", 0.1, 1), ("mint_tea", 0.05, 1), ("linen_wrap", 0.015, 1),
                  ("nomad_robe", 0.012, 1), ("dunewalker_boots", 0.012, 1), ("dunecutter", 0.012, 1),
                  ("reedpen_staff", 0.012, 1), ("caravan_bow", 0.012, 1), ("sandviper_kris", 0.012, 1), ("scarab_circlet", 0.006, 1),
                  ("scarabshell_cuirass", 0.005, 1), ("sandsea_crown", 0.0005, 1),
                 ("cinderheart_stars", 0.015, 12)],
    "cactling": [("cactus_flower", 0.6, 2), ("date_cake", 0.12, 1), ("mint_tea", 0.06, 1), ("sunforged_glaive", 0.008, 1),
                 ("starchart_quill", 0.006, 1), ("mirage_bow", 0.006, 1), ("mirage_fangs", 0.006, 1), ("spineguard_bracers", 0.003, 1),
                 ("scarabshell_cuirass", 0.006, 1), ("sandcloth_gloves", 0.012, 1), ("dunewalker_boots", 0.012, 1),
                 ("sandsea_crown", 0.0008, 1),
                ("cinderheart_stars", 0.015, 12)],
    "duneray": [("ray_scale", 0.6, 2), ("mint_tea", 0.1, 1), ("date_cake", 0.06, 1), ("scarab_circlet", 0.006, 1),
                ("starchart_quill", 0.006, 1), ("reedpen_staff", 0.012, 1), ("caravan_bow", 0.012, 1), ("sandviper_kris", 0.012, 1),
                ("linen_wrap", 0.015, 1), ("heatwave_striders", 0.002, 1), ("mirage_bow", 0.006, 1), ("mirage_fangs", 0.006, 1),
                ("sandcloth_gloves", 0.012, 1), ("sandsea_crown", 0.0005, 1),
               ("cinderheart_stars", 0.01, 12), ("galesteel_stars", 0.02, 15)],
    "snowbun": [("snow_fluff", 0.6, 2), ("hot_cocoa", 0.1, 1), ("berry_cordial", 0.05, 1), ("knit_beanie", 0.015, 1),
                ("fur_parka", 0.012, 1), ("snowshoe_boots", 0.012, 1), ("icicle_blade", 0.012, 1),
                ("frostfeather_quill", 0.012, 1), ("pinebough_bow", 0.012, 1), ("icicle_shivs", 0.012, 1), ("woolly_mittens", 0.012, 1),
                ("icehorn_plate", 0.005, 1), ("frostpeak_tiara", 0.0005, 1),
               ("glacier_stars", 0.015, 12)],
    "icehorn": [("ice_horn_shard", 0.6, 2), ("hot_cocoa", 0.12, 1), ("berry_cordial", 0.06, 1), ("glacier_cleaver", 0.008, 1),
                ("aurora_scribe", 0.006, 1), ("northwind_bow", 0.006, 1), ("frostbite_fangs", 0.006, 1), ("ramhorn_gauntlets", 0.003, 1),
                ("icehorn_plate", 0.006, 1), ("woolly_mittens", 0.012, 1), ("snowshoe_boots", 0.012, 1),
                ("frostpeak_tiara", 0.0008, 1),
               ("glacier_stars", 0.015, 12), ("thunderwing_stars", 0.004, 10)],
    "frostwisp": [("frost_crystal", 0.6, 2), ("berry_cordial", 0.1, 1), ("hot_cocoa", 0.06, 1), ("snowflake_circlet", 0.006, 1),
                  ("aurora_scribe", 0.006, 1), ("frostfeather_quill", 0.012, 1), ("pinebough_bow", 0.012, 1), ("icicle_shivs", 0.012, 1),
                  ("knit_beanie", 0.015, 1), ("glidewind_skates", 0.002, 1), ("northwind_bow", 0.006, 1), ("frostbite_fangs", 0.006, 1),
                  ("woolly_mittens", 0.012, 1), ("frostpeak_tiara", 0.0005, 1),
                 ("thunderwing_stars", 0.005, 10)],
}


def header(item_id: str) -> list:
    return ['[gd_resource type="Resource" script_class="ItemData" load_steps=3 format=3]', "",
            '[ext_resource type="Script" path="res://scripts/systems/item_data.gd" id="1_script"]',
            f'[ext_resource type="Texture2D" path="res://assets/items/{item_id}.png" id="2_icon"]', "",
            "[resource]", 'script = ExtResource("1_script")', f'id = &"{item_id}"']


def etc_tres(item_id: str, name: str, description: str, price: int) -> str:
    return "\n".join(header(item_id) + [f'display_name = "{name}"', f'description = "{description}"', f"kind = {ETC}",
                                        'icon = ExtResource("2_icon")', "max_stack = 200", f"price = {price}"]) + "\n"


def potion_tres(item_id: str, name: str, description: str, hp: int, mp: int, price: int) -> str:
    lines = header(item_id) + [f'display_name = "{name}"', f'description = "{description}"', f"kind = {POTION}",
                               'icon = ExtResource("2_icon")', "max_stack = 20"]
    if hp:
        lines.append(f"heal_hp = {hp}")
    if mp:
        lines.append(f"heal_mp = {mp}")
    lines += [f"buy_price = {price * 3}", f"price = {price}"]
    return "\n".join(lines) + "\n"


def loot_tres(rows: list) -> str:
    rows = rows + SCROLL_DROPS
    return "\n".join([
        '[gd_resource type="Resource" script_class="LootTable" load_steps=2 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/loot_table.gd" id="1_script"]', "",
        "[resource]", 'script = ExtResource("1_script")',
        "item_ids = Array[StringName]([%s])" % ", ".join(f'&"{r[0]}"' for r in rows),
        "chances = Array[float]([%s])" % ", ".join(str(r[1]) for r in rows),
        "max_counts = Array[int]([%s])" % ", ".join(str(r[2]) for r in rows)]) + "\n"


if __name__ == "__main__":
    items, loot = ROOT / "data" / "items", ROOT / "data" / "loot"
    for row in ETC_ITEMS:
        (items / f"{row[0]}.tres").write_text(etc_tres(*row))
    for row in POTIONS:
        (items / f"{row[0]}.tres").write_text(potion_tres(*row))
    for creature, rows in LOOT.items():
        (loot / f"{creature}_loot.tres").write_text(loot_tres(rows))
    print(f"wrote {len(ETC_ITEMS)} drops, {len(POTIONS)} potions and {len(LOOT)} loot tables")
