"""Writes the shop service items (data/items/<id>.tres) from one table: bag expansions for each
bag tab, the Lantern Wisp (a pet that gathers dropped items) and the two reset tomes. They are Use
items with a `service` (handled by GameState.use_service) and cost a lot on purpose: they're things
to save up for. Every general shop lists them (GameState.SERVICE_ITEMS). Icons come from
tools/art/draw_items.py (same ids).

    python3 tools/data/build_services.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# id, name, service, shop price, rarity, description
SERVICES = [
    ("bag_expansion_equip", "Equip Satchel +8", "bag_equip", 150000, 2,
     "Sews 8 more slots into the Equip tab of your bag (up to 96). Double-click to use."),
    ("bag_expansion_use", "Use Satchel +8", "bag_use", 150000, 2,
     "Sews 8 more slots into the Use tab of your bag (up to 96). Double-click to use."),
    ("bag_expansion_etc", "Etc Satchel +8", "bag_etc", 150000, 2,
     "Sews 8 more slots into the Etc tab of your bag (up to 96). Double-click to use."),
    ("lantern_wisp", "Lantern Wisp", "pet", 500000, 3,
     "A sleepy little lantern-spirit that follows you and gathers anything dropped nearby into your bag. "
     "Double-click to call it; it stays with you for good."),
    ("skill_reset_tome", "Tome of Unlearning", "reset_skills", 300000, 2,
     "Gives back every skill point you have spent, so you can choose your skills again. Double-click to use."),
    ("stat_reset_tome", "Tome of Second Nature", "reset_stats", 300000, 2,
     "Gives back every stat point you have spent, so you can place them again. Double-click to use."),
]


def tres(item_id: str, name: str, service: str, buy: int, rarity: int, description: str) -> str:
    lines = [
        '[gd_resource type="Resource" script_class="ItemData" load_steps=3 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/item_data.gd" id="1_script"]',
        f'[ext_resource type="Texture2D" path="res://assets/items/{item_id}.png" id="2_icon"]', "",
        "[resource]", 'script = ExtResource("1_script")', f'id = &"{item_id}"',
        f'display_name = "{name}"', f'description = "{description}"', "kind = 1",
        'icon = ExtResource("2_icon")', "max_stack = 10", f"rarity = {rarity}",
        f'service = &"{service}"', f"price = {buy // 20}", f"buy_price = {buy}",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = ROOT / "data" / "items"
    for row in SERVICES:
        (out / f"{row[0]}.tres").write_text(tres(*row))
        print("wrote", f"data/items/{row[0]}.tres")
