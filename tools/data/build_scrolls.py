"""Writes the upgrade scroll item files (data/items/scroll_<slot>_<chance>.tres) from one table.
A scroll upgrades the gear worn in one slot: with `chance` percent it adds its bonuses; either way
it uses up one of that piece's upgrade slots. Icons come from tools/art/draw_items.py (same ids).

    python3 tools/data/build_scrolls.py

Slot: 1 Weapon, 2 Hat, 3 Coat, 4 Gloves, 5 Shoes.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WEAPON, HAT, COAT, GLOVES, SHOES = 1, 2, 3, 4, 5
SLOT_NAMES = {WEAPON: "Weapon", HAT: "Hat", COAT: "Coat", GLOVES: "Gloves", SHOES: "Shoes"}
SLOT_IDS = {WEAPON: "weapon", HAT: "hat", COAT: "coat", GLOVES: "gloves", SHOES: "shoes"}

# slot, what it improves (for the name), {chance: bonuses}
SCROLLS = [
    (WEAPON, "Attack", {100: {"attack": 1}, 60: {"attack": 2}, 10: {"attack": 5, "might": 1}}),
    (HAT, "Defense", {100: {"defense": 1}, 60: {"defense": 2, "focus": 1}, 10: {"defense": 3, "focus": 3}}),
    (COAT, "Vitality", {100: {"vitality": 1}, 60: {"vitality": 2, "max_hp": 10}, 10: {"vitality": 3, "defense": 2, "max_hp": 25}}),
    (GLOVES, "Attack", {100: {"attack": 1}, 60: {"attack": 2}, 10: {"attack": 3, "finesse": 1}}),
    (SHOES, "Stride", {100: {"speed": 1, "jump": 1}, 60: {"speed": 2, "jump": 1, "finesse": 1},
                       10: {"speed": 4, "jump": 2, "finesse": 2}}),
]
# chance: (rarity, sell price, shop price (0 = only found), stack)
TIERS = {100: (0, 8, 90, 50), 60: (1, 20, 220, 50), 10: (3, 60, 0, 50)}
LABELS = {"attack": "Attack", "defense": "Defense", "might": "Might", "finesse": "Finesse", "focus": "Focus",
          "vitality": "Vitality", "max_hp": "Max HP", "max_mp": "Max MP", "speed": "Speed", "jump": "Jump"}


def scroll_id(slot: int, chance: int) -> str:
    return f"scroll_{SLOT_IDS[slot]}_{chance}"


def tres(slot: int, what: str, chance: int, bonuses: dict) -> str:
    item_id = scroll_id(slot, chance)
    rarity, price, buy_price, stack = TIERS[chance]
    gains = ", ".join(f"{LABELS[k]} +{v}" for k, v in bonuses.items())
    risk = "Never fails." if chance == 100 else f"Works {chance}% of the time."
    description = (f"Upgrades the {SLOT_NAMES[slot].lower()} you're wearing: {gains}. {risk} "
                   "Uses one upgrade slot either way. Double-click, or drag it onto your gear.")
    lines = [
        '[gd_resource type="Resource" script_class="ItemData" load_steps=3 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/item_data.gd" id="1_script"]',
        f'[ext_resource type="Texture2D" path="res://assets/items/{item_id}.png" id="2_icon"]', "",
        "[resource]", 'script = ExtResource("1_script")', f'id = &"{item_id}"',
        f'display_name = "{SLOT_NAMES[slot]} Scroll: {what} {chance}%"',
        f'description = "{description}"', "kind = 1", 'icon = ExtResource("2_icon")',
        f"max_stack = {stack}", f"rarity = {rarity}",
        f"scroll_for = {slot}", f"scroll_chance = {chance}",
    ]
    lines += [f"{key} = {value}" for key, value in bonuses.items()]
    lines += [f"price = {price}", f"buy_price = {buy_price}"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = ROOT / "data" / "items"
    for slot, what, tiers in SCROLLS:
        for chance, bonuses in tiers.items():
            (out / f"{scroll_id(slot, chance)}.tres").write_text(tres(slot, what, chance, bonuses))
            print("wrote", f"data/items/{scroll_id(slot, chance)}.tres")
