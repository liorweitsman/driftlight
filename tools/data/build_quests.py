"""Writes the quest files (data/quests/<id>.tres) and the parcels you carry for deliveries
(data/items/<parcel>.tres) from one table, so quests are easy to read and balance side by side.

    python3 tools/data/build_quests.py

Kinds: SLAY (defeat `count` creatures of kind `target`), COLLECT (bring `count` of item `target`;
they're taken when you hand it in), DELIVER (carry the parcel to `turn_in`).
Rewards are about one level's worth of EXP at the quest's level.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SLAY, COLLECT, DELIVER = 0, 1, 2

# parcel id, name, description (icons are drawn by tools/art/draw_items.py)
PARCELS = [
    ("tali_letter", "Tali's Letter", "A folded letter sealed with a kite stamp, addressed to Mira."),
    ("bram_parcel", "Bram's Parcel", "A heavy little box wrapped in sailcloth. It clinks. For Mira, in Windlight."),
]

QUESTS = [
    dict(id="tali_quiet_shoals", title="Quiet the Shoals", giver="Tali", kind=SLAY, target="hush", count=8, level=1,
         offer="The Hush have crept all over the Rope Shoals. Could you clear out eight of them? Then the kite-runners can"
               " practise again.",
         progress="Still Hush out on the Shoals? Keep at it!",
         done="You did it! Listen... you can hear the wind again. Here, take these tonics.",
         xp=30, embers=30, items=[("kelp_tonic", 3)]),
    dict(id="tali_letter", title="A Letter for Mira", giver="Tali", kind=DELIVER, parcel="tali_letter", turn_in="Mira",
         level=1,
         offer="Would you take this letter to Mira at the shop? I'd go, but I promised to watch the kites.",
         progress="Mira's shop is just down the road.",
         done="A letter from Tali? She still writes with a kite stamp. Thank you, dear, here's something for the walk.",
         xp=15, embers=20),
    dict(id="mira_thread", title="Thread for Mending", giver="Mira", kind=COLLECT, target="frayed_thread", count=5,
         level=2,
         offer="My tonic bags keep tearing. The Hush drop frayed kite thread. Could you bring me five pieces?",
         progress="Five pieces of frayed thread, dear. The Hush on the Shoals carry it.",
         done="Lovely, that's plenty for mending. Take some Skyberry Juice for your trouble.",
         xp=40, embers=40, items=[("skyberry_juice", 3)]),
    dict(id="corran_gusts", title="Restless Winds", giver="Corran", kind=SLAY, target="gustling", count=10, level=5,
         offer="The Gustlings in the Meadows grow restless and knock the kites from the sky. Calm ten of them,"
               " and learn something of the wind while you do.",
         progress="The Gustlings drift east of town, in Windlight Meadows.",
         done="Well done. The wind remembers kindness and firmness both. These gloves served me once.",
         xp=90, embers=80, items=[("rope_gloves", 1)]),
    dict(id="mira_wisps", title="Bottled Breezes", giver="Mira", kind=COLLECT, target="gust_wisp", count=6, level=6,
         requires="mira_thread",
         offer="I've an idea for a new tonic: a breath of wind in every bottle. Bring me six Gust Wisps from the"
               " Gustlings?",
         progress="Six Gust Wisps, dear. The Gustlings in the Meadows have them.",
         done="Oh, they're tugging at the jar! Perfect. Here, a few tonics to keep you on your feet.",
         xp=110, embers=90, items=[("kelp_tonic", 5)]),
    dict(id="oren_lamp_crystals", title="Lamp Crystals", giver="Oren", kind=COLLECT, target="glass_shard", count=10,
         level=10,
         offer="Three lamps went dark last night. Shardlings grow the right kind of crystal on their backs."
               " Could you bring me ten Glass Shards?",
         progress="Ten Glass Shards. The Shardlings on the Glimmer Path drop them.",
         done="These will glow for a year! Prism Hollow thanks you. Take some Glow Tonic, it's what I drink on long"
              " nights.",
         xp=180, embers=120, items=[("glow_tonic", 3)]),
    dict(id="vessa_dust", title="Dust for the Furnace", giver="Vessa", kind=COLLECT, target="prism_dust", count=8,
         level=11,
         offer="My glass furnace needs Prism Dust to make colours. The moths shed it. Eight pinches, please?",
         progress="Prism Moths, out in the Glass Wood. Their wings shed the dust.",
         done="Look at that sparkle! I'll make something beautiful. Here, I sewed this hood from moth silk.",
         xp=200, embers=150, items=[("glasswing_hood", 1)]),
    dict(id="bram_parcel", title="Over the Cloud Sea", giver="Bram", kind=DELIVER, parcel="bram_parcel", turn_in="Mira",
         level=10,
         offer="Got a parcel for Mira in Windlight, but I can't leave the boat. Carry it over for me? The fare's on"
               " me when you get back... well, half of it.",
         progress="Mira's shop is in Windlight, on the Windward Isles. Take the ferry back over.",
         done="From Bram? He remembered! It's the glass vials I ordered. Thank you for carrying it all that way.",
         xp=120, embers=60),
    dict(id="oren_swarm", title="Shardling Swarm", giver="Oren", kind=SLAY, target="shardling", count=15, level=12,
         requires="oren_lamp_crystals",
         offer="Too many Shardlings now. They've started climbing the Crystal Stair and chewing the lamp posts. Thin"
               " them out? Fifteen should do it.",
         progress="The Shardlings swarm the Shard Hollow and the Crystal Stair.",
         done="The paths are safe again. You're a true lamplighter now. Take these, you've earned them.",
         xp=320, embers=200, items=[("crystal_dew", 3)]),
    dict(id="vessa_moths", title="Moths at the Window", giver="Vessa", kind=SLAY, target="prism_moth", count=12,
         level=14, requires="vessa_dust",
         offer="The moths have found my shop's light and they're cracking the windows! Could you chase off twelve?",
         progress="They come from the Lantern Grove and the Moth Glade.",
         done="Quiet at last. Take these tonics, and come back for more whenever you like.",
         xp=450, embers=250, items=[("glow_tonic", 5)]),
]


def esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def quest_tres(q: dict) -> str:
    items = q.get("items", [])
    lines = [
        '[gd_resource type="Resource" script_class="QuestData" load_steps=2 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/quest_data.gd" id="1_script"]', "",
        "[resource]", 'script = ExtResource("1_script")', f'id = &"{q["id"]}"', f'title = "{esc(q["title"])}"',
        f'giver = "{q["giver"]}"', f"kind = {q['kind']}", f'target = &"{q.get("target", "")}"', f"count = {q.get('count', 1)}",
        f'parcel = &"{q.get("parcel", "")}"', f'turn_in = "{q.get("turn_in", "")}"', f"min_level = {q['level']}",
        f'requires = &"{q.get("requires", "")}"', f'offer_text = "{esc(q["offer"])}"',
        f'progress_text = "{esc(q["progress"])}"', f'done_text = "{esc(q["done"])}"',
        f"reward_xp = {q['xp']}", f"reward_embers = {q['embers']}",
        "reward_items = Array[StringName]([%s])" % ", ".join(f'&"{i}"' for i, _ in items),
        "reward_counts = Array[int]([%s])" % ", ".join(str(n) for _, n in items),
    ]
    return "\n".join(lines) + "\n"


def parcel_tres(item_id: str, name: str, description: str) -> str:
    return "\n".join([
        '[gd_resource type="Resource" script_class="ItemData" load_steps=3 format=3]', "",
        '[ext_resource type="Script" path="res://scripts/systems/item_data.gd" id="1_script"]',
        f'[ext_resource type="Texture2D" path="res://assets/items/{item_id}.png" id="2_icon"]', "",
        "[resource]", 'script = ExtResource("1_script")', f'id = &"{item_id}"', f'display_name = "{name}"',
        f'description = "{esc(description)} (Quest item.)"', "kind = 2", 'icon = ExtResource("2_icon")',
        "max_stack = 1", "price = 0", ""])


if __name__ == "__main__":
    folder = ROOT / "data" / "quests"
    folder.mkdir(parents=True, exist_ok=True)
    for q in QUESTS:
        (folder / f"{q['id']}.tres").write_text(quest_tres(q))
    for item_id, name, description in PARCELS:
        (ROOT / "data" / "items" / f"{item_id}.tres").write_text(parcel_tres(item_id, name, description))
    print(f"wrote {len(QUESTS)} quests and {len(PARCELS)} parcels")
