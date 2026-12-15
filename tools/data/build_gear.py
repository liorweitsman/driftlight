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
# Upgrade slots (how many scrolls a piece can take): by slot, plus a little more for rarer gear.
UPGRADE_SLOTS = {WEAPON: 7, HAT: 5, COAT: 7, GLOVES: 5, SHOES: 5}
RARITY_EXTRA_SLOTS = {COMMON: 0, UNCOMMON: 0, RARE: 1, EPIC: 1, LEGENDARY: 2}
SWORDS = ["wanderer", "blade"]
BUY_MARKUP = 5  # a shop asks this many times what it pays for a piece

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
    ("sailmaker_mitts", "Sailmaker's Mitts", GLOVES, COMMON, 1, [], {"attack": 1, "defense": 1}, 4,
     "Thick canvas mitts with a leather palm, good for hauling rope and swatting Hushes."),
    ("gull_bandana", "Gull-Wing Bandana", HAT, UNCOMMON, 4, [], {"defense": 2, "max_hp": 10}, 14,
     "A sky-blue bandana knotted like a pair of gull wings."),
    ("tidecloth_tunic", "Tidecloth Tunic", COAT, UNCOMMON, 5, [], {"defense": 4, "max_hp": 10}, 16,
     "Woven from salt-stiff sailcloth dyed the green of shallow water."),
    ("driftwalker_sandals", "Driftwalker Sandals", SHOES, UNCOMMON, 6, [], {"defense": 1, "speed": 4}, 18,
     "Cork-soled sandals that never slip on wet planks."),
    ("gustgrip_gloves", "Gustgrip Gloves", GLOVES, RARE, 8, [], {"attack": 2, "finesse": 2}, 50,
     "Fingerless gloves stitched with a Gustling's whirl. Your grip feels lighter than air."),
    ("tidebreaker", "Tidebreaker", WEAPON, RARE, 10, ["blade"], {"attack": 32, "might": 3}, 70,
     "A wide sea-green blade. Waves are said to part around it."),
    ("stormcaller_brush", "Stormcaller Brush", WEAPON, RARE, 10, ["ink"], {"attack": 30, "focus": 3}, 70,
     "Its bristles crackle. Ink drawn with it smells of rain."),
    ("seawind_longbow", "Seawind Longbow", WEAPON, RARE, 10, ["wind"], {"attack": 30, "finesse": 3}, 70,
     "A tall bow of pale driftwood, wrapped in blue sail-ribbon."),
    # Glass Reach (levels 12-20)
    ("prism_edge", "Prism Edge", WEAPON, UNCOMMON, 12, SWORDS, {"attack": 34, "might": 2}, 70,
     "A blade of clear crystal. Light bends around its edge, and so do Shardlings."),
    ("aurora_blade", "Aurora Blade", WEAPON, EPIC, 18, ["blade"], {"attack": 48, "might": 4, "finesse": 2}, 320,
     "Grown in the deep Glass Wood under the northern lights. Its edge shimmers green and violet."),
    ("shardglass_brush", "Shardglass Brush", WEAPON, UNCOMMON, 14, ["ink"], {"attack": 38, "focus": 3}, 80,
     "Its bristles are threads of spun glass. The ink it leaves glows for hours."),
    ("lumen_bow", "Lumen Bow", WEAPON, UNCOMMON, 14, ["wind"], {"attack": 38, "finesse": 3}, 80,
     "Pale stone limbs strung with a thread of light. Arrows leave a faint trail."),
    ("glasswing_hood", "Glasswing Hood", HAT, UNCOMMON, 12, [], {"defense": 3, "max_mp": 10}, 40,
     "Woven from moth silk and lined with glass beads. Surprisingly warm."),
    ("halo_circlet", "Halo Circlet", HAT, LEGENDARY, 16, [], {"defense": 4, "focus": 4, "max_mp": 30, "speed": 4}, 600,
     "A ring of golden light that sits just above your head. No one in Prism Hollow knows who made it."),
    ("prism_mail", "Prism Mail", COAT, RARE, 14, [], {"defense": 8, "vitality": 3, "max_hp": 20}, 150,
     "Overlapping scales of violet glass. It rings softly when you walk."),
    ("crystal_gauntlets", "Crystal Gauntlets", GLOVES, RARE, 15, [], {"attack": 3, "might": 2}, 130,
     "Heavy, cold and clear. Your punches leave little rainbows."),
    ("glassstep_boots", "Glassstep Boots", SHOES, UNCOMMON, 12, [], {"defense": 2, "speed": 4}, 40,
     "Light lilac boots with crystal heels. They click on the glass paths of the Wood."),
    ("glassweave_gloves", "Glassweave Gloves", GLOVES, UNCOMMON, 12, [], {"attack": 2, "defense": 1}, 40,
     "Soft gloves woven with threads of spun glass that shimmer when you move."),
    ("shardcloth_robe", "Shardcloth Robe", COAT, UNCOMMON, 12, [], {"defense": 6, "max_mp": 15}, 45,
     "A long robe sewn with tiny shards that catch the aurora light."),
    ("prism_visor", "Prism Visor", HAT, RARE, 15, [], {"defense": 4, "finesse": 2, "max_hp": 15}, 140,
     "A crystal brim that splits the glare of the Glass Wood into gentle colours."),
    ("aurora_striders", "Aurora Striders", SHOES, RARE, 16, [], {"defense": 3, "speed": 6, "finesse": 1}, 150,
     "Boots that leave faint green footprints of light for a moment after each step."),
    ("mothsilk_gloves", "Mothsilk Gloves", GLOVES, EPIC, 18, [], {"attack": 5, "focus": 3, "finesse": 2}, 300,
     "Spun from the wings of Prism Moths. They glow softly in the dark."),
    ("aurora_mantle", "Aurora Mantle", COAT, EPIC, 18, [], {"defense": 12, "vitality": 4, "max_hp": 40}, 330,
     "A heavy cloak that ripples with northern lights, even with no wind."),
    # Deepwood (levels 20-30)
    ("mossbark_blade", "Mossbark Blade", WEAPON, UNCOMMON, 21, SWORDS, {"attack": 60, "might": 3}, 120,
     "A steel blade with a handle of living bark. Moss keeps creeping up the guard."),
    ("thornheart_greatsword", "Thornheart Greatsword", WEAPON, RARE, 26, ["blade"], {"attack": 74, "might": 5, "vitality": 2}, 260,
     "Its edge is lined with Thornback bristles. It bites twice."),
    ("briarwood_brush", "Briarwood Brush", WEAPON, UNCOMMON, 21, ["ink"], {"attack": 56, "focus": 4}, 120,
     "A brush cut from briar, its bristles dipped in green sap. The ink smells of rain on leaves."),
    ("spore_quill", "Spore Quill", WEAPON, RARE, 26, ["ink"], {"attack": 70, "focus": 6}, 260,
     "Each stroke leaves a trail of glowing spores that drift and burst."),
    ("yewheart_bow", "Yewheart Bow", WEAPON, UNCOMMON, 21, ["wind"], {"attack": 56, "finesse": 4}, 120,
     "Carved from the heart of an old yew. Light, quiet and patient."),
    ("elderbranch_bow", "Elderbranch Bow", WEAPON, RARE, 26, ["wind"], {"attack": 70, "finesse": 6}, 260,
     "A branch that fell from the Elder Tree. Fireflies follow its arrows."),
    ("acorn_helm", "Acorn Helm", HAT, COMMON, 20, [], {"defense": 5, "max_hp": 25}, 30,
     "A polished cap shaped like an acorn's top. The Mossbell children all want one."),
    ("leafcrown_hood", "Leafcrown Hood", HAT, RARE, 24, [], {"defense": 6, "focus": 3, "max_mp": 20}, 220,
     "A hood of overlapping leaves that never wilt. You hear the forest whisper in it."),
    ("barkplate_vest", "Barkplate Vest", COAT, UNCOMMON, 20, [], {"defense": 13, "max_hp": 30}, 90,
     "Plates of hard bark laced over quilted cloth. Light, and tougher than it looks."),
    ("mossweave_cloak", "Mossweave Cloak", COAT, RARE, 25, [], {"defense": 16, "vitality": 4, "max_hp": 50}, 280,
     "Soft living moss woven on a frame of vines. It grows back when torn."),
    ("vinegrip_gloves", "Vinegrip Gloves", GLOVES, UNCOMMON, 21, [], {"attack": 4, "defense": 2}, 90,
     "Gloves wrapped in fine vines. Ropes and bowstrings stick to them like friends."),
    ("thorn_knuckles", "Thorn Knuckles", GLOVES, EPIC, 27, [], {"attack": 9, "might": 3, "finesse": 2}, 420,
     "Leather gloves studded with Thornback bristles. Not for shaking hands."),
    ("rootwalker_boots", "Rootwalker Boots", SHOES, UNCOMMON, 20, [], {"defense": 4, "speed": 5}, 90,
     "Boots with root-grip soles. They hold on mossy logs like they grew there."),
    ("fernstep_boots", "Fernstep Boots", SHOES, EPIC, 26, [], {"defense": 6, "speed": 9, "finesse": 3}, 420,
     "Feather-light boots with fern fronds at the heel. You barely bend the grass."),
    ("eldergrove_circlet", "Eldergrove Circlet", HAT, LEGENDARY, 28, [],
     {"defense": 8, "might": 3, "finesse": 3, "focus": 3, "vitality": 3, "max_hp": 50, "max_mp": 30}, 900,
     "A ring of golden leaves from the Elder Tree's crown. They say it chose who wore it."),
    # Sunfall Isles (levels 30-40)
    ("coralfang_sabre", "Coralfang Sabre", WEAPON, UNCOMMON, 31, SWORDS, {"attack": 84, "might": 4}, 180,
     "A curved blade with a guard of pink coral. It never rusts, however long it lies in the surf."),
    ("tidebreaker", "Tidebreaker", WEAPON, RARE, 36, ["blade"], {"attack": 102, "might": 6, "vitality": 3}, 380,
     "A heavy greatsword forged from an old anchor. Each swing sounds like a wave breaking."),
    ("shellfin_brush", "Shellfin Brush", WEAPON, UNCOMMON, 31, ["ink"], {"attack": 78, "focus": 5}, 180,
     "A brush with a mother-of-pearl handle. Its ink shimmers like the inside of a shell."),
    ("squidink_quill", "Squid-ink Quill", WEAPON, RARE, 36, ["ink"], {"attack": 96, "focus": 8}, 380,
     "The ink never runs dry. It is a little bit alive, and a little bit grumpy."),
    ("palmstring_bow", "Palmstring Bow", WEAPON, UNCOMMON, 31, ["wind"], {"attack": 78, "finesse": 5}, 180,
     "A springy bow of palm wood strung with twisted coconut fibre."),
    ("trade_wind_bow", "Trade Wind Bow", WEAPON, RARE, 36, ["wind"], {"attack": 96, "finesse": 8}, 380,
     "Sailors swear its arrows ride the warm wind halfway round the world."),
    ("straw_sunhat", "Straw Sunhat", HAT, COMMON, 30, [], {"defense": 7, "max_hp": 35}, 45,
     "A wide-brimmed hat woven from palm straw. Keeps the sun off and the breeze in."),
    ("hibiscus_crown", "Hibiscus Crown", HAT, RARE, 34, [], {"defense": 8, "focus": 4, "max_mp": 30}, 320,
     "A ring of red hibiscus that stays fresh for ever. It smells like summer."),
    ("breezy_shirt", "Breezy Shirt", COAT, UNCOMMON, 30, [], {"defense": 17, "max_hp": 40}, 130,
     "A loose shirt printed with palm leaves. Practically armour, in the right mood."),
    ("turtleshell_mail", "Turtleshell Mail", COAT, RARE, 35, [], {"defense": 22, "vitality": 5, "max_hp": 70}, 400,
     "Plates from shells the old turtles shed, laced with sea-grass. Sturdy and kind."),
    ("pearl_gloves", "Pearl Gloves", GLOVES, UNCOMMON, 31, [], {"attack": 6, "defense": 3}, 130,
     "Soft gloves sewn with tiny river pearls along the knuckles."),
    ("pincer_gauntlets", "Pincer Gauntlets", GLOVES, EPIC, 37, [], {"attack": 13, "might": 4, "finesse": 3}, 600,
     "Gauntlets shaped from Snapclaw claws. They snap shut with a satisfying click."),
    ("sandstride_sandals", "Sandstride Sandals", SHOES, UNCOMMON, 30, [], {"defense": 5, "speed": 6}, 130,
     "Flat sandals that never sink into the sand. Great for running on the beach."),
    ("surfskimmer_boots", "Surfskimmer Boots", SHOES, EPIC, 36, [], {"defense": 8, "speed": 11, "finesse": 4}, 600,
     "Light boots with fins at the heel. On a calm day you could almost run on water."),
    ("sunfall_diadem", "Sunfall Diadem", HAT, LEGENDARY, 38, [],
     {"defense": 11, "might": 4, "finesse": 4, "focus": 4, "vitality": 4, "max_hp": 70, "max_mp": 45}, 1300,
     "A gold band set with a stone that holds the last light of every sunset it has seen."),
    # Dropped only by the Prism Warden, the boss of the Glass Wood
    ("wardenglass_crown", "Wardenglass Crown", HAT, LEGENDARY, 18, [],
     {"defense": 6, "might": 3, "finesse": 3, "focus": 3, "vitality": 3, "max_hp": 40}, 800,
     "Grown from the spires on the Prism Warden's back. It hums when danger is near."),
    ("warden_edge", "Warden's Edge", WEAPON, EPIC, 20, ["blade"], {"attack": 58, "might": 5}, 400,
     "A great blade cut from the Warden's crystal fist. It never chips."),
    ("aurora_quill", "Aurora Quill", WEAPON, EPIC, 20, ["ink"], {"attack": 54, "focus": 5}, 400,
     "A brush whose bristles are threads of aurora light. Its ink shifts from green to violet."),
    ("heartglass_bow", "Heartglass Bow", WEAPON, EPIC, 20, ["wind"], {"attack": 54, "finesse": 5}, 400,
     "Strung with a strand of the Warden's core. Its arrows glow like falling stars."),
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
        f"upgrade_slots = {UPGRADE_SLOTS[slot] + RARITY_EXTRA_SLOTS[rarity]}",
    ]
    lines += [f"{key} = {value}" for key, value in bonuses.items()]
    lines.append(f"price = {price}")
    # Only common and uncommon gear is stocked in shops, but every piece gets a fair asking price.
    lines.append(f"buy_price = {price * BUY_MARKUP}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = ROOT / "data" / "items"
    for entry in GEAR:
        (out / f"{entry[0]}.tres").write_text(tres(*entry))
        print("wrote", f"data/items/{entry[0]}.tres")
