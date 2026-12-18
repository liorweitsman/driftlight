"""Builds Windlight, the town of the Windward Isles, as a Godot room scene from a text layout.

    python3 tools/levels/build_windlight.py      -> scenes/levels/windward_isles/windlight.tscn

Layout (built by make_layout) characters: '#' ground or rock (solid), '=' wooden planks (stand on them, jump up through),
'.' air. Each character is one 16x16 world tile. Buildings, lamps, townspeople and the portal are
placed by x position (world units) on the ground line of the column they stand in.
Change this script and run it again rather than editing the scene by hand.
"""
from __future__ import annotations

import base64
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "scenes" / "levels" / "windward_isles" / "windlight.tscn"
T = 16

W, H = 96, 17


def make_layout() -> list[str]:
    """Cliff walls at both ends, flat ground, a hill rising to the east, two plank ledges."""
    grid = [["." for _ in range(W)] for _ in range(H)]
    for y in range(H):  # a cliff wall on the west; the east opens onto Windlight Meadows
        for x in (0, 1):
            grid[y][x] = "#"
    for y in range(14, H):
        for x in range(W):
            grid[y][x] = "#"
    for top, x0 in ((11, 63), (12, 59), (13, 57)):  # the hill, in steps
        for y in range(top, 14):
            for x in range(x0, W):
                grid[y][x] = "#"
    for y, x0, x1 in ((10, 41, 48), (8, 66, 75)):
        for x in range(x0, x1):
            grid[y][x] = "="
    return ["".join(r) for r in grid]


# (texture, x) standing on the ground under x; scale 0.25 (drawn at 4x)
BUILDINGS = [("cottage_teal", 196), ("shop", 404), ("cottage_rust", 600), ("hall", 1290), ("cottage_teal", 1460)]
LAMPS = [96, 300, 500, 700, 1120, 1380]
SIGN_X = 132
NPCS = [
    # name, scene id, x, role, frames, lines, shop items
    ("Tali", "tali", 168, "TALK", [
        "Welcome to Windlight! The portal by the cliff goes back to the Rope Shoals.",
        "Train in the fields to grow stronger. Mira sells potions, and old Corran up the hill teaches the classes.",
        "Press M later to see the world map. There's a whole sky out there!",
    ], []),
    ("Mira", "mira", 404, "SHOP", [
        "Fresh tonics, brewed this morning! Need anything for the road?",
        "Kelp Tonic mends wounds; Skyberry Juice clears the mind. Stock up before you head out.",
        "Bring me anything the Hush drop. I'll pay good embers for it.",
    ], ["kelp_tonic", "skyberry_juice", "driftwood_sword", "driftwood_shivs", "tinwhirl_stars", "sailcloth_cap", "patched_vest", "sailmaker_mitts", "kelp_boots", "scroll_weapon_100", "scroll_hat_100", "scroll_coat_100",
        "scroll_gloves_100", "scroll_shoes_100"]),
    ("Mirror", "mirror", 760, "MIRROR", [
        "A tall mirror in a driftwood frame. The glass ripples like water when you lean close.",
        "Your reflection grins back. Fancy a new look?",
    ], []),
    ("Ilse", "ilse", 680, "MIRROR", [
        "I'm Ilse, the Maskwright. Every mask I carve tells a story. Shall we change yours?",
        "A war stripe, a crescent, a little rune... and a cloak to match. Eyes that glow, if you're brave.",
    ], []),
    ("Corran", "corran", 1230, "TRAINER", [
        "The wind teaches four ways: the Warrior, the Archer, the Thief and the Mage. Each asks something different of you.",
        "Patience. Strength comes from many small steps, like a kite climbing.",
    ], []),
]
PORTAL_X = 56
CROSSROADS_X = 880  # the portal to the Waystone Crossroads (build_big_maps.py)
PLAYER_START_X = 92


def ground_y(x: float, rows: list[str]) -> float:
    col = int(x // T)
    for r, row in enumerate(rows):
        if row[col] == "#":
            return r * T
    return len(rows) * T


def tile_data(rows: list[str]) -> str:
    data = bytearray(struct.pack("<H", 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                data += struct.pack("<hhhhhh", x, y, 0, 0, 0, 0)
            elif ch == "=":
                data += struct.pack("<hhhhhh", x, y, 0, 2, 0, 0)
    return base64.b64encode(bytes(data)).decode()


def main() -> None:
    rows = make_layout()
    assert len({len(r) for r in rows}) == 1, "all layout rows must be the same width"
    ext = [
        ("Script", "res://scripts/levels/room.gd", "room"),
        ("AudioStream", "res://assets/audio/music/windlight.ogg", "music"),
        ("TileSet", "res://assets/tiles/rope_shoals_tileset.tres", "tiles"),
        ("TileSet", "res://assets/tiles/rope_shoals_art_tileset.tres", "art"),
        ("Resource", "res://assets/sprites/decor/rope_shoals_decor.tres", "decor"),
        ("PackedScene", "res://scenes/levels/backdrops/looks/windlight_town.tscn", "backdrop"),
        ("PackedScene", "res://scenes/levels/props/weather.tscn", "weather"),
        ("Resource", "res://data/weather/petals.tres", "weather_style"),
        ("PackedScene", "res://scenes/levels/props/portal.tscn", "portal"),
        ("PackedScene", "res://scenes/towns/npc.tscn", "npc"),
        ("Script", "res://scripts/levels/room_exit.gd", "exit"),
    ]
    textures = sorted({b for b, _ in BUILDINGS} | {"lamp", "sign"})
    ext += [("Texture2D", f"res://assets/sprites/town/{t}.png", f"tex_{t}") for t in textures]
    ext += [("SpriteFrames", f"res://assets/sprites/npc_{n}/npc_{n}_frames.tres", f"npc_{n}") for _, n, *_ in NPCS]

    out = ["[gd_scene format=3]", ""]
    out += [f'[ext_resource type="{t}" path="{p}" id="{i}"]' for t, p, i in ext]
    out += ["", '[sub_resource type="RectangleShape2D" id="exit_shape"]', "size = Vector2(16, 48)"]
    out += ["", "[node name=\"Windlight\" type=\"Node2D\"]", 'script = ExtResource("room")',
            'art_tile_set = ExtResource("art")', 'decor = ExtResource("decor")', 'room_title = "Windlight"',
            'area_name = "Windward Isles"', 'music = ExtResource("music")', "plant_trees = false", "",
            '[node name="Backdrop" parent="." instance=ExtResource("backdrop")]', "",
            '[node name="Weather" parent="." instance=ExtResource("weather")]', 'style = ExtResource("weather_style")', "",
            '[node name="Buildings" type="Node2D" parent="."]', "z_index = -1", ""]
    sizes = {"cottage_teal": (400, 360), "cottage_rust": (400, 360), "hall": (440, 440), "shop": (360, 300),
             "lamp": (80, 240), "sign": (140, 160)}
    placed = [(b, x) for b, x in BUILDINGS] + [("lamp", x) for x in LAMPS] + [("sign", SIGN_X)]
    for k, (tex, x) in enumerate(placed):
        h = sizes[tex][1] * 0.25
        y = ground_y(x, rows) - h / 2 + 1
        out += [f'[node name="{tex.title().replace("_", "")}{k}" type="Sprite2D" parent="Buildings"]',
                f"position = Vector2({x}, {y})", "scale = Vector2(0.25, 0.25)", f'texture = ExtResource("tex_{tex}")', ""]
    out += ['[node name="Tiles" type="TileMapLayer" parent="."]', f'tile_map_data = PackedByteArray("{tile_data(rows)}")',
            'tile_set = ExtResource("tiles")', "",
            '[node name="Exits" type="Node2D" parent="."]', "",
            '[node name="Portal_shoals" parent="Exits" instance=ExtResource("portal")]',
            f"position = Vector2({PORTAL_X}, {ground_y(PORTAL_X, rows)})", 'exit_id = &"shoals"',
            'target_room = "res://scenes/levels/rope_shoals/shoals_01_landing_isle.tscn"', 'target_exit = &"town"',
            'destination_name = "Rope Shoals"', "",
            '[node name="Portal_crossroads" parent="Exits" instance=ExtResource("portal")]',
            f"position = Vector2({CROSSROADS_X}, {ground_y(CROSSROADS_X, rows)})", 'exit_id = &"crossroads"',
            'target_room = "res://scenes/levels/waystones/waystone_crossroads.tscn"', 'target_exit = &"windlight"',
            'destination_name = "Waystone Crossroads"', "",
            '[node name="Exit_meadow" type="Area2D" parent="Exits"]',
            f"position = Vector2({W * T}, {ground_y(W * T - 8, rows) - 24})", "collision_layer = 0", "collision_mask = 2",
            "monitorable = false", 'script = ExtResource("exit")', 'exit_id = &"meadow"',
            'target_room = "res://scenes/levels/windlight_meadows/meadow_01_meadow_path.tscn"', 'target_exit = &"west"',
            "arrival_offset = Vector2(-40, 14)", "",
            '[node name="CollisionShape2D" type="CollisionShape2D" parent="Exits/Exit_meadow"]',
            'shape = SubResource("exit_shape")', "",
            '[node name="Npcs" type="Node2D" parent="."]', ""]
    for name, nid, x, role, lines, goods in NPCS:
        role_index = {"TALK": 0, "SHOP": 1, "TRAINER": 2, "MIRROR": 3}[role]
        packed = ", ".join('"%s"' % l.replace('"', '\\"') for l in lines)
        items = ", ".join(f'&"{g}"' for g in goods)
        out += [f'[node name="{name}" parent="Npcs" instance=ExtResource("npc")]', f"position = Vector2({x}, {ground_y(x, rows)})",
                f'display_name = "{name}"', f"role = {role_index}", f'frames = ExtResource("npc_{nid}")',
                f"lines = Array[String]([{packed}])", f"shop_items = Array[StringName]([{items}])", ""]
    out += ['[node name="Enemies" type="Node2D" parent="."]', "",
            '[node name="PlayerStart" type="Marker2D" parent="."]',
            f"position = Vector2({PLAYER_START_X}, {ground_y(PLAYER_START_X, rows) - 10})", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(out))
    print("wrote", OUT.relative_to(ROOT), f"({len(rows[0])}x{len(rows)} tiles)")


if __name__ == "__main__":
    main()
