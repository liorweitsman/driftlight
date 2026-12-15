"""Writes the gear item files (data/items/<id>.tres) from one table, so gear stays easy to
balance side by side. Icons come from tools/art/draw_items.py (same ids).

    python3 tools/data/build_gear.py

Rarity: 0 Common, 1 Uncommon, 2 Rare, 3 Epic, 4 Legendary.
Slot: 1 Weapon, 2 Hat, 3 Coat, 4 Gloves, 5 Shoes.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WEAPON, HAT, COAT, GLOVES, SHOES = 1, 2, 3, 4, 5
COMMON, UNCOMMON, RARE, EPIC, LEGENDARY = 0, 1, 2, 3, 4
SWORDS = ["wanderer", "blade"]

# id, name, slot, rarity, level, jobs, bonuses, sell price, description
GEAR = [
    ("driftwood_sword", "Driftwood Sword", WEAPON, COMMON, 1, SWORDS, {"attack": 15}, 6,
     "Washed up on the Landing Isle and whittled sharp. Better than nothing, and a little better than that."),
    ("gale_saber", "Gale Saber", WEAPON, RARE, 6, SWORDS, {"attack": 21, "finesse": 2}, 40,
     "A thin curved blade that sings when it cuts the wind."),
    ("anchor_broadsword", "Anchor-Iron Broadsword", WEAPON, UNCOMMON, 10, ["blade"], {"attack": 28, "might": 2}, 45,
     "Forged from an old anchor chain. Heavy enough to stop a ship."),
    ("reed_brush", "Reed Brush", WEAPON, UNCOMMON, 10, ["ink"], {"attack": 26, "focus": 2}, 45,
     "A brush cut from sky-reeds. Its ink glows faintly blue."),
    ("willow_bow", "Willow Bow", WEAPON, UNCOMMON, 10, ["wind"], {"attack": 26, "finesse": 2}, 45,
     "Bends like a willow in a gale and snaps back just as fast."),
    ("sailcloth_cap", "Sailcloth Cap", HAT, COMMON, 1, [], {"defense": 1, "max_hp": 5}, 4,
     "Stitched from an old sail. Keeps the sun and the odd Hush off your head."),
    ("tern_feather_hat", "Tern-Feather Hat", HAT, RARE, 6, [], {"defense": 2, "finesse": 2, "speed": 3}, 36,
     "A sky-blue cap with a tern's long feather. You feel lighter wearing it."),
    ("patched_vest", "Patched Vest", COAT, COMMON, 1, [], {"defense": 2}, 5,
     "More patches than vest by now, but it holds."),
    ("stormweave_coat", "Stormweave Coat", COAT, EPIC, 8, [],
     {"defense": 5, "might": 2, "vitality": 3, "max_hp": 15}, 120,
     "Woven from thread that was spun inside a storm cloud. It crackles when you move."),
    ("rope_gloves", "Rope-Grip Gloves", GLOVES, UNCOMMON, 3, [], {"attack": 1, "finesse": 1}, 12,
     "Worn by kite-rope climbers. Nothing slips from these hands."),
    ("kelp_boots", "Kelp-Soled Boots", SHOES, COMMON, 1, [], {"defense": 1, "speed": 2}, 4,
     "Springy soles made of dried sky-kelp."),
    ("windstep_boots", "Windstep Boots", SHOES, LEGENDARY, 5, [], {"defense": 2, "speed": 8, "finesse": 3}, 300,
     "Little wings at the heels. They say the wind itself walked in these once."),
]


def tres(item_id: str, name: str, slot: int, rarity: int, level: int, jobs: list, bonuses: dict,
         price: int, description: str) -> str:
    lines = [
        '[gd_resource type="Resource" script_class="ItemData" load_steps=3 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/item_data.gd" id="1_script"]',
        f'[ext_resource type="Texture2D" path="res://assets/items/{item_id}.png" id="2_icon"]', "",
        "[resource]", 'script = ExtResource("1_script")', f'id = &"{item_id}"', f'display_name = "{name}"',
        'description = "%s"' % description.replace('"', '\\"'), "kind = 0", 'icon = ExtResource("2_icon")',
        "max_stack = 1", f"rarity = {rarity}", f"slot = {slot}", f"required_level = {level}",
        "jobs = Array[StringName]([%s])" % ", ".join(f'&"{j}"' for j in jobs),
    ]
    lines += [f"{key} = {value}" for key, value in bonuses.items()]
    lines.append(f"price = {price}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = ROOT / "data" / "items"
    for entry in GEAR:
        (out / f"{entry[0]}.tres").write_text(tres(*entry))
        print("wrote", f"data/items/{entry[0]}.tres")
