"""Writes the Thief's throwing star items (data/items/<id>.tres) from one table.
Stars are ammo: a Thief throws one with the Throw key and it is used up. A star adds its
`throw_attack` to the weapon's attack for that throw; an element adds an effect on the enemy hit
(fire: burns for a few more hits, frost: freezes it for a moment, storm: flies on through more enemies).
Icons and the spinning star in flight come from tools/art/draw_items.py (STARS, same ids).

    python3 tools/data/build_stars.py

Where they drop is in tools/data/build_drops.py (Sunfall Isles on) and the hand-written loot tables
in data/loot/ (Glass Reach and Deepwood creatures); shops list them in the town scenes.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMMON, UNCOMMON, RARE, EPIC = 0, 1, 2, 3
USE = 1

ELEMENT_TEXT = {
    "": "",
    "fire": " Fire: the enemy hit keeps burning for a few more small hits.",
    "frost": " Frost: the enemy hit freezes for a moment.",
    "storm": " Storm: flies on through two more enemies.",
}

# id, name, level, star attack, element, rarity, shop price (0 = only found), sell price, description
STARS = [
    ("tinwhirl_stars", "Tinwhirl Stars", 10, 4, "", COMMON, 3, 1,
     "Cheap tin throwing stars, cut by Windlight's tinsmith for new Thieves."),
    ("gullfeather_stars", "Gullfeather Stars", 15, 6, "", COMMON, 5, 1,
     "Light, sharp stars that sail on the wind like a gull's feather."),
    ("ember_stars", "Ember Stars", 20, 8, "fire", UNCOMMON, 8, 2,
     "Stars forged with a coal in their hub: they glow, and so does whatever they hit."),
    ("rime_stars", "Rime Stars", 25, 8, "frost", UNCOMMON, 8, 2,
     "Six-pointed stars cold enough to frost your fingers."),
    ("spark_stars", "Spark Stars", 30, 10, "storm", UNCOMMON, 12, 3,
     "Stars that crackle with a stormcloud's charge."),
    ("galesteel_stars", "Galesteel Stars", 35, 13, "", RARE, 14, 3,
     "Heavy steel stars that keep their speed in any wind."),
    ("cinderheart_stars", "Cinderheart Stars", 45, 16, "fire", RARE, 22, 5,
     "Dark stars with a molten heart, from the forges under the Sandsea."),
    ("glacier_stars", "Glacier Stars", 50, 16, "frost", RARE, 26, 6,
     "Clear stars of never-melting ice from Frostpeak's glaciers."),
    ("thunderwing_stars", "Thunderwing Stars", 55, 20, "storm", EPIC, 0, 12,
     "Rare stars that crack like thunder in flight. Found only on Frostpeak."),
]


def tres(row: tuple) -> str:
    item_id, name, level, attack, element, rarity, buy, sell, text = row
    description = f"Throwing stars for Thieves (Lv {level}). Star attack +{attack}.{ELEMENT_TEXT[element]} " \
                  f"{text} Throw with the Throw key; double-click to choose which stars you throw."
    lines = [
        '[gd_resource type="Resource" script_class="ItemData" load_steps=3 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/item_data.gd" id="1_script"]',
        f'[ext_resource type="Texture2D" path="res://assets/items/{item_id}.png" id="2_icon"]', "",
        "[resource]", 'script = ExtResource("1_script")', f'id = &"{item_id}"',
        f'display_name = "{name}"', f'description = "{description}"', f"kind = {USE}",
        'icon = ExtResource("2_icon")', "max_stack = 500", f"rarity = {rarity}",
        f"required_level = {level}", 'jobs = Array[StringName]([&"thief"])',
        f"throw_attack = {attack}", f'element = &"{element}"',
        f"price = {sell}", f"buy_price = {buy}",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    for row in STARS:
        (ROOT / "data" / "items" / f"{row[0]}.tres").write_text(tres(row))
        print("wrote", f"data/items/{row[0]}.tres")
