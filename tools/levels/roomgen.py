"""Shared helpers for building field maps (rooms) as Godot scenes from a few lines of Python.

A FieldMap is a grid of 16x16 world tiles: '#' solid earth, '=' a plank you can jump up through,
'.' air. On top of the grid you place ropes, enemies, doorways at the map's edges, portals and
signs; `write()` turns it all into a .tscn that uses the Room script. Region looks (tiles, scenery,
backdrop, music) come from a Region.

Build scripts (build_meadows.py, build_glass_reach.py, ...) describe their maps with this module.
Change those scripts and run them again rather than editing the generated scenes.
"""
from __future__ import annotations

import base64
import struct
from dataclasses import dataclass, field
from pathlib import Path


def godot_color(hex_value: str) -> str:
    """'fff4ec' or 'ffffffb0' -> 'Color(1, 0.957, 0.925, 1)' (how .tscn and .tres files write colours)."""
    h = hex_value.lstrip("#")
    parts = [int(h[i:i + 2], 16) / 255 for i in range(0, len(h), 2)] + ([1.0] if len(h) == 6 else [])
    return "Color(%s)" % ", ".join(f"{v:.4g}" for v in parts)

ROOT = Path(__file__).resolve().parents[2]
T = 16
## The most rows a plain jump climbs (Player.jump_speed and gravity give a 44 px rise). A plank or
## ledge whose top is higher than this above everything under it gets a rope automatically.
## tests/unit/test_reachability.gd checks every doorway can still be reached on foot.
JUMP_ROWS = 2
## No creature starts this close to where the player arrives (px sideways, and within ARRIVAL_CLEAR_Y
## up or down), so nobody is knocked straight back through a doorway. write() moves them further in.
ARRIVAL_CLEAR_X = 128
ARRIVAL_CLEAR_Y = 96
ENEMY_SCENES = {
    "hush": "res://scenes/enemies/hush.tscn",
    "gustling": "res://scenes/enemies/gustling.tscn",
    "shardling": "res://scenes/enemies/shardling.tscn",
    "prism_moth": "res://scenes/enemies/prism_moth.tscn",
    "mossling": "res://scenes/enemies/mossling.tscn",
    "thornback": "res://scenes/enemies/thornback.tscn",
    "sporepuff": "res://scenes/enemies/sporepuff.tscn",
    "nutling": "res://scenes/enemies/nutling.tscn",
    "snapclaw": "res://scenes/enemies/snapclaw.tscn",
    "jellybloom": "res://scenes/enemies/jellybloom.tscn",
    "scarabite": "res://scenes/enemies/scarabite.tscn",
    "cactling": "res://scenes/enemies/cactling.tscn",
    "duneray": "res://scenes/enemies/duneray.tscn",
    "snowbun": "res://scenes/enemies/snowbun.tscn",
    "icehorn": "res://scenes/enemies/icehorn.tscn",
    "frostwisp": "res://scenes/enemies/frostwisp.tscn",
    "tufthop": "res://scenes/enemies/tufthop.tscn",
    "geodite": "res://scenes/enemies/geodite.tscn",
}
# Height above the ground where each kind of enemy is placed (px).
ENEMY_LIFT = {"hush": 6, "gustling": 40, "shardling": 6, "prism_moth": 40, "mossling": 6, "thornback": 6, "sporepuff": 40, "nutling": 6, "snapclaw": 6, "jellybloom": 40, "scarabite": 6, "cactling": 6, "duneray": 40, "snowbun": 6, "icehorn": 6, "frostwisp": 40, "tufthop": 6, "geodite": 6}
FLOATERS = {"gustling", "prism_moth", "sporepuff", "jellybloom", "duneray", "frostwisp"}
# Bosses: placed in their own "Boss" node (not "Enemies"), so they don't come back on a timer.
BOSS_SCENES = {k: f"res://scenes/enemies/{k}.tscn" for k in (
    "prism_warden", "anchor_warden", "galebrow", "hollowhart", "coralback", "sunscarab", "rimeback")}


@dataclass
class Region:
    area_name: str
    music: str
    tiles: str = "res://assets/tiles/rope_shoals_tileset.tres"
    art_tiles: str = "res://assets/tiles/rope_shoals_art_tileset.tres"
    decor: str = "res://assets/sprites/decor/rope_shoals_decor.tres"
    backdrop: str = "res://scenes/levels/backdrops/rope_shoals_backdrop.tscn"


@dataclass
class FieldMap:
    path: str                      # res:// path of the scene to write
    title: str
    region: Region
    width: int                     # in tiles
    height: int                    # in tiles
    grid: list = field(default_factory=list)
    ropes: list = field(default_factory=list)      # (x_px, top_px, length_px)
    enemies: list = field(default_factory=list)    # (kind, x_px, y_px, direction)
    exits: list = field(default_factory=list)      # (exit_id, x_px, y_px, target, target_exit, arrival_dx)
    portals: list = field(default_factory=list)    # (exit_id, x_px, y_px, target, target_exit, label)
    ferries: list = field(default_factory=list)    # (exit_id, x_px, y_px, target, target_exit, label, fare, arrival_dx)
    buildings: list = field(default_factory=list)  # (texture name, x_px, y_px of its centre)
    npcs: list = field(default_factory=list)       # (name, sprite id, x_px, y_px, role, lines, goods)
    music: str | None = None                       # this map's own music (default: the region's)
    bosses: list = field(default_factory=list)     # (kind, x_px, y_px of its feet)
    lighthouses: list = field(default_factory=list)  # (x_px, y_px of the ground)
    look: str | None = None        # this map's own backdrop (tools/art/draw_map_looks.py), e.g. "shoals_dawn"
    weather: str | None = None     # falling or floating particles (tools/art/draw_weather.py), e.g. "petals"
    tint: str | None = None        # light colour over the whole map (hex), e.g. "a8b8e8" for moonlight
    trees: bool = True             # plant the region's big trees (towns turn this off)
    chests: list = field(default_factory=list)     # (chest_id, x_px, y_px of the ground, embers, items, counts)
    training: dict = field(default_factory=dict)   # Room "Training" exports, e.g. {"creature_health": 1.4}
    respawn: float | None = None   # seconds before a defeated creature comes back (default: Room's)
    start: tuple = (0, 0)

    def __post_init__(self) -> None:
        self.grid = [["." for _ in range(self.width)] for _ in range(self.height)]
        self.start = (48, 0)

    # ---------------------------------------------------------------- terrain
    def fill(self, x0: int, y0: int, x1: int, y1: int, ch: str = "#") -> None:
        """Fills tiles x0..x1-1, y0..y1-1."""
        for y in range(max(0, y0), min(self.height, y1)):
            for x in range(max(0, x0), min(self.width, x1)):
                self.grid[y][x] = ch

    def ground(self, steps: list) -> None:
        """Solid ground to the bottom of the map. `steps` is [(x0, top_row), ...]: from x0 on, the
        ground's surface is at top_row (until the next step)."""
        for k, (x0, top) in enumerate(steps):
            x1 = steps[k + 1][0] if k + 1 < len(steps) else self.width
            self.fill(x0, top, x1, self.height)

    def cliff(self, side: str, down_to: int | None = None, thick: int = 2) -> None:
        """A rock wall on the "left" or "right" edge, from the top of the map down to row `down_to`
        (default: the bottom). write() adds these itself: see close_edges."""
        x0 = 0 if side == "left" else self.width - thick
        self.fill(x0, 0, x0 + thick, self.height if down_to is None else down_to)

    def close_edges(self, gap: int = 6) -> None:
        """Both edges get a cliff from the top of the map: down to the ground where the edge has no
        doorway, and down to `gap` rows above the path where it has one. This keeps the player in,
        and makes the room as tall as the map (a room's size comes from its painted tiles)."""
        for side, edge_x in (("left", 0), ("right", self.width * T)):
            doors = [e for e in self.exits if e[1] == edge_x]
            if doors:
                path_row = int((doors[0][2] + 24) // T)
                self.cliff(side, path_row - gap)
            else:
                self.cliff(side)

    def plank(self, x0: int, x1: int, row: int) -> None:
        """A row of planks you can jump up through and stand on."""
        self.fill(x0, row, x1, row + 1, "=")

    def secret(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Fake rock over tiles x0..x1-1, y0..y1-1: it looks like the rock around it, but you walk
        straight through it, and it fades while you're inside (a hidden passage or room)."""
        self.fill(x0, y0, x1, y1, "?")

    def chest(self, chest_id: str, x_tile: int, embers: int, items: tuple = (), counts: tuple = (),
              from_row: int = 0) -> None:
        """A treasure chest on the surface under x_tile, opened once per character."""
        x = x_tile * T + T // 2
        self.chests.append((chest_id, x, self.surface_y(x, from_row, True), embers, list(items), list(counts)))

    def ledge(self, x0: int, x1: int, row: int, thick: int = 2) -> None:
        """A floating block of earth (solid): reach its top with a rope."""
        self.fill(x0, row, x1, row + thick)

    def surface_row(self, x_tile: int, from_row: int = 0, solid_only: bool = False) -> int:
        """The first row at or below from_row that you can stand on in this column (with solid_only,
        the first solid earth: planks are skipped)."""
        for r in range(max(0, from_row), self.height):
            if self.grid[r][x_tile] in ("#" if solid_only else "#="):
                return r
        return self.height

    def surface_y(self, x_px: float, from_row: int = 0, solid_only: bool = False) -> float:
        return self.surface_row(int(x_px // T), from_row, solid_only) * T

    # ---------------------------------------------------------------- things
    def rope(self, x_tile: int, top_row: int, bottom_row: int | None = None) -> None:
        """A rope tied at the top of top_row in column x_tile, hanging down to the next surface
        below it (or to bottom_row). Its top should be the surface of a ledge or plank."""
        if bottom_row is None:
            below = top_row
            while below < self.height and self.grid[below][x_tile] in "#=":
                below += 1  # out through the bottom of the ledge it hangs from
            bottom_row = self.surface_row(x_tile, below)
        self.ropes.append((x_tile * T + T // 2, top_row * T, (bottom_row - top_row) * T))

    def enemy(self, kind: str, x_tile: int, from_row: int = 0, direction: int = -1) -> None:
        """An enemy standing (or floating) over the first surface at or below from_row."""
        x = x_tile * T + T // 2
        y = self.surface_y(x, from_row) - ENEMY_LIFT[kind]
        self.enemies.append((kind, x, y, direction))

    def exit_left(self, exit_id: str, target: str, target_exit: str) -> None:
        y = self.surface_y(T // 2)
        self.exits.append((exit_id, 0, y - 24, target, target_exit, 40))

    def exit_right(self, exit_id: str, target: str, target_exit: str) -> None:
        y = self.surface_y(self.width * T - T // 2)
        self.exits.append((exit_id, self.width * T, y - 24, target, target_exit, -40))

    def portal(self, exit_id: str, x_tile: int, target: str, target_exit: str, label: str, from_row: int = 0,
               needs_visit: bool = False) -> None:
        """A portal on the surface under x_tile (Up travels). With needs_visit it's a waystone: dark until
        you've reached its destination on foot."""
        x = x_tile * T + T // 2
        self.portals.append((exit_id, x, self.surface_y(x, from_row), target, target_exit, label, needs_visit))

    def ferry(self, exit_id: str, x_tile: int, target: str, target_exit: str, label: str, fare: int,
              arrival_dx: int = -56, from_row: int = 0) -> None:
        """The sky ferry, moored on the surface under x_tile: Up sails to target_exit in target."""
        x = x_tile * T + T // 2
        self.ferries.append((exit_id, x, self.surface_y(x, from_row), target, target_exit, label, fare, arrival_dx))

    def building(self, texture: str, x_px: int, from_row: int = 0) -> None:
        """A building or street prop from assets/sprites/town/<texture>.png, standing on the solid
        ground under x_px, never on a plank (drawn at 4x, shown at 0.25)."""
        from PIL import Image
        h = Image.open(ROOT / "assets" / "sprites" / "town" / f"{texture}.png").height * 0.25
        self.buildings.append((texture, x_px, self.surface_y(x_px, from_row, True) - h / 2 + 1))

    def npc(self, name: str, sprite: str, x_px: int, role: str, lines: list, goods: tuple = (), from_row: int = 0,
            on_planks: bool = False) -> None:
        """A townsperson (role TALK, SHOP, TRAINER, or MIRROR for a mirror) standing on the ground under x_px (or on a plank
        there, with on_planks: e.g. a ferry captain on a pier)."""
        y = self.surface_y(x_px, from_row, not on_planks)
        self.npcs.append((name, sprite, x_px, y, role, lines, list(goods)))

    def boss(self, kind: str, x_tile: int, from_row: int = 0) -> None:
        """A boss standing on the surface under x_tile. It wakes when the player comes near."""
        x = x_tile * T + T // 2
        self.bosses.append((kind, x, self.surface_y(x, from_row)))

    def lighthouse(self, x_tile: int, from_row: int = 0) -> None:
        """A lighthouse to rest at (heals, and you come back here after falling in battle)."""
        x = x_tile * T + T // 2
        self.lighthouses.append((x, self.surface_y(x, from_row, True)))

    def player_start(self, x_tile: int, from_row: int = 0) -> None:
        x = x_tile * T + T // 2
        self.start = (x, self.surface_y(x, from_row) - 10)

    # ---------------------------------------------------------------- output
    def rows(self) -> list[str]:
        return ["".join(r) for r in self.grid]

    def tile_data(self, secret: bool = False) -> str:
        """The Tiles layer (earth and planks), or with `secret` the fake-rock layer."""
        data = bytearray(struct.pack("<H", 0))
        for y, row in enumerate(self.grid):
            for x, ch in enumerate(row):
                if secret:
                    if ch == "?":
                        data += struct.pack("<hhhhhh", x, y, 0, 0, 0, 0)
                elif ch == "#":
                    data += struct.pack("<hhhhhh", x, y, 0, 0, 0, 0)
                elif ch == "=":
                    data += struct.pack("<hhhhhh", x, y, 0, 2, 0, 0)
        return base64.b64encode(bytes(data)).decode()

    def add_missing_ropes(self) -> None:
        """Hangs a rope from every plank or ledge you can't jump onto from the ground under it
        (or from right beside it), so the whole map stays reachable without gliding."""
        tied = {(x // T, top // T) for x, top, _ in self.ropes}
        for r in range(1, self.height):
            c = 0
            while c < self.width:
                if self.grid[r][c] not in "#=" or self.grid[r - 1][c] in "#=":
                    c += 1
                    continue
                c0 = c
                while c < self.width and self.grid[r][c] in "#=" and self.grid[r - 1][c] not in "#=":
                    c += 1
                gaps = {}
                for x in range(c0, c):
                    below = r
                    while below < self.height and self.grid[below][x] in "#=":
                        below += 1
                    gaps[x] = self.surface_row(x, below) - r
                if all(g >= self.height - r for g in gaps.values()):
                    continue  # nothing under it: the ground itself, or floating over the void
                if min(gaps.values()) <= JUMP_ROWS:
                    continue
                if any(self.surface_row(x, max(0, r - 8)) <= r + JUMP_ROWS for x in (c0 - 1, c) if 0 <= x < self.width):
                    continue  # you can step or drop onto it from right beside it
                if any(c0 <= tx < c and ty == r for tx, ty in tied):
                    continue
                inner = [x for x in range(c0 + 1, c - 1)] or list(range(c0, c))
                x = min(inner, key=lambda col: (gaps[col], col))
                self.rope(x, r)
                tied.add((x, r))

    def arrivals(self) -> list[tuple[float, float]]:
        """Where the player appears: by each doorway, portal and ferry (px, feet)."""
        out = [(x + dx, y + 24) for _, x, y, _, _, dx in self.exits]
        out += [(p[1], p[2]) for p in self.portals]
        out += [(x + dx, y) for _, x, y, _, _, _, _, dx in self.ferries]
        return out

    def clear_arrivals(self) -> None:
        """Moves creatures that start near an arrival point further into the map (keeping their kind,
        side and facing), onto the surface there."""
        moved = []
        for kind, x, y, direction in self.enemies:
            feet = y + ENEMY_LIFT[kind]
            for ax, ay in self.arrivals():
                if abs(x - ax) < ARRIVAL_CLEAR_X and abs(feet - ay) < ARRIVAL_CLEAR_Y:
                    side = 1 if (x > ax if x != ax else ax < self.width * T / 2) else -1
                    x = min(max(ax + side * (ARRIVAL_CLEAR_X + T), 3 * T), self.width * T - 3 * T)
                    feet = self.surface_y(x, max(0, int(feet // T) - 1))
            moved.append((kind, x, feet - ENEMY_LIFT[kind], direction))
        self.enemies = moved

    def write(self) -> None:
        self.close_edges()
        self.add_missing_ropes()
        self.clear_arrivals()
        kinds = sorted({e[0] for e in self.enemies})
        ext = [
            ("Script", "res://scripts/levels/room.gd", "room"),
            ("Script", "res://scripts/levels/room_exit.gd", "exit"),
            ("AudioStream", self.music or self.region.music, "music"),
            ("TileSet", self.region.tiles, "tiles"),
            ("TileSet", self.region.art_tiles, "art"),
            ("Resource", self.region.decor, "decor"),
            ("PackedScene", f"res://scenes/levels/backdrops/looks/{self.look}.tscn" if self.look else self.region.backdrop,
             "backdrop"),
            ("PackedScene", "res://scenes/levels/props/rope.tscn", "rope"),
            ("PackedScene", "res://scenes/levels/props/portal.tscn", "portal"),
        ] + [("PackedScene", ENEMY_SCENES[k], f"enemy_{k}") for k in kinds]
        ext += [("PackedScene", BOSS_SCENES[k], f"boss_{k}") for k in sorted({b[0] for b in self.bosses})]
        if self.weather:
            ext += [("PackedScene", "res://scenes/levels/props/weather.tscn", "weather"),
                    ("Resource", f"res://data/weather/{self.weather}.tres", "weather_style")]
        if self.lighthouses:
            ext.append(("PackedScene", "res://scenes/levels/props/lighthouse.tscn", "lighthouse"))
        if self.ferries:
            ext.append(("PackedScene", "res://scenes/levels/props/ferry.tscn", "ferry"))
        if self.npcs:
            ext.append(("PackedScene", "res://scenes/towns/npc.tscn", "npc"))
        if self.chests:
            ext.append(("PackedScene", "res://scenes/levels/props/chest.tscn", "chest"))
        ext += [("SpriteFrames", f"res://assets/sprites/npc_{s}/npc_{s}_frames.tres", f"npc_{s}")
                for s in sorted({n[1] for n in self.npcs})]
        ext += [("Texture2D", f"res://assets/sprites/town/{b}.png", f"tex_{b}") for b in sorted({b[0] for b in self.buildings})]
        out = ["[gd_scene format=3]", ""]
        out += [f'[ext_resource type="{t}" path="{p}" id="{i}"]' for t, p, i in ext]
        out += ["", '[sub_resource type="RectangleShape2D" id="exit_shape"]', "size = Vector2(16, 48)", ""]
        name = Path(self.path).stem.title().replace("_", "")
        out += [f'[node name="{name}" type="Node2D"]', 'script = ExtResource("room")', 'art_tile_set = ExtResource("art")',
                'decor = ExtResource("decor")', f'room_title = "{self.title}"', f'area_name = "{self.region.area_name}"',
                'music = ExtResource("music")'] + ([] if self.trees else ["plant_trees = false"]) + \
            [f"{k} = {v}" for k, v in self.training.items()] + \
            ([f"respawn_time = {self.respawn}"] if self.respawn is not None else []) + ["",
                '[node name="Backdrop" parent="." instance=ExtResource("backdrop")]', ""]
        if self.weather:
            out += ['[node name="Weather" parent="." instance=ExtResource("weather")]', 'style = ExtResource("weather_style")', ""]
        if self.tint:
            out += ['[node name="Light" type="CanvasModulate" parent="."]', f'color = {godot_color(self.tint)}', ""]
        if self.buildings:
            out += ['[node name="Buildings" type="Node2D" parent="."]', "z_index = -1", ""]
            for k, (tex, x, y) in enumerate(self.buildings):
                out += [f'[node name="{tex.title().replace("_", "")}{k}" type="Sprite2D" parent="Buildings"]',
                        f"position = Vector2({x}, {y})", "scale = Vector2(0.25, 0.25)", f'texture = ExtResource("tex_{tex}")', ""]
        out += ['[node name="Tiles" type="TileMapLayer" parent="."]', f'tile_map_data = PackedByteArray("{self.tile_data()}")',
                'tile_set = ExtResource("tiles")', ""]
        if any("?" in r for r in self.rows()):
            out += ['[node name="Secret" type="TileMapLayer" parent="."]', "visible = false",
                    f'tile_map_data = PackedByteArray("{self.tile_data(True)}")', 'tile_set = ExtResource("tiles")',
                    "collision_enabled = false", ""]
        out += ['[node name="Ropes" type="Node2D" parent="."]', ""]
        for k, (x, top, length) in enumerate(self.ropes):
            out += [f'[node name="Rope{k}" parent="Ropes" instance=ExtResource("rope")]', f"position = Vector2({x}, {top})",
                    f"length = {float(length)}", ""]
        out += ['[node name="Exits" type="Node2D" parent="."]', ""]
        for exit_id, x, y, target, target_exit, dx in self.exits:
            out += [f'[node name="Exit_{exit_id}" type="Area2D" parent="Exits"]', f"position = Vector2({x}, {y})",
                    "collision_layer = 0", "collision_mask = 2", "monitorable = false", 'script = ExtResource("exit")',
                    f'exit_id = &"{exit_id}"', f'target_room = "{target}"', f'target_exit = &"{target_exit}"',
                    f"arrival_offset = Vector2({dx}, 14)", "",
                    f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Exits/Exit_{exit_id}"]',
                    'shape = SubResource("exit_shape")', ""]
        for exit_id, x, y, target, target_exit, label, needs_visit in self.portals:
            out += [f'[node name="Portal_{exit_id}" parent="Exits" instance=ExtResource("portal")]', f"position = Vector2({x}, {y})",
                    f'exit_id = &"{exit_id}"', f'target_room = "{target}"', f'target_exit = &"{target_exit}"',
                    f'destination_name = "{label}"'] + (["needs_visit = true"] if needs_visit else []) + [""]
        for exit_id, x, y, target, target_exit, label, fare, dx in self.ferries:
            out += [f'[node name="Ferry_{exit_id}" parent="Exits" instance=ExtResource("ferry")]', f"position = Vector2({x}, {y})",
                    f'exit_id = &"{exit_id}"', f'target_room = "{target}"', f'target_exit = &"{target_exit}"',
                    f'destination_name = "{label}"', f"arrival_offset = Vector2({dx}, -12)", f"fare = {fare}", ""]
        if self.npcs:
            out += ['[node name="Npcs" type="Node2D" parent="."]', ""]
            for name, sprite, x, y, role, lines, goods in self.npcs:
                role_index = {"TALK": 0, "SHOP": 1, "TRAINER": 2, "MIRROR": 3}[role]
                said = ", ".join('"%s"' % line.replace('"', '\\"') for line in lines)
                items = ", ".join(f'&"{g}"' for g in goods)
                out += [f'[node name="{name}" parent="Npcs" instance=ExtResource("npc")]', f"position = Vector2({x}, {y})",
                        f'display_name = "{name}"', f"role = {role_index}", f'frames = ExtResource("npc_{sprite}")',
                        f"lines = Array[String]([{said}])", f"shop_items = Array[StringName]([{items}])", ""]
        out += ['[node name="Enemies" type="Node2D" parent="."]', "z_index = 2", ""]
        for k, (kind, x, y, direction) in enumerate(self.enemies):
            out += [f'[node name="{kind.title()}{k}" parent="Enemies" instance=ExtResource("enemy_{kind}")]',
                    f"position = Vector2({x}, {y})", f"start_direction = {direction}", ""]
        if self.chests:
            out += ['[node name="Chests" type="Node2D" parent="."]', ""]
            for chest_id, x, y, embers, items, counts in self.chests:
                names = ", ".join(f'&"{i}"' for i in items)
                out += [f'[node name="Chest_{chest_id}" parent="Chests" instance=ExtResource("chest")]',
                        f"position = Vector2({x}, {y})", f'chest_id = &"{chest_id}"', f"embers = {embers}",
                        f"items = Array[StringName]([{names}])", f"counts = Array[int]([{', '.join(map(str, counts))}])", ""]
        if self.lighthouses:
            out += ['[node name="Props" type="Node2D" parent="."]', ""]
            for k, (x, y) in enumerate(self.lighthouses):
                out += [f'[node name="Lighthouse{k}" parent="Props" instance=ExtResource("lighthouse")]',
                        f"position = Vector2({x}, {y})", ""]
        if self.bosses:
            out += ['[node name="Boss" type="Node2D" parent="."]', "z_index = 2", ""]
            for kind, x, y in self.bosses:
                out += [f'[node name="{kind.title().replace("_", "")}" parent="Boss" instance=ExtResource("boss_{kind}")]',
                        f"position = Vector2({x}, {y})", ""]
        out += ['[node name="PlayerStart" type="Marker2D" parent="."]', f"position = Vector2{self.start}", ""]
        target = ROOT / self.path.replace("res://", "")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(out))
        print("wrote", target.relative_to(ROOT), f"({self.width}x{self.height} tiles, {len(self.enemies)} enemies,"
              f" {len(self.ropes)} ropes)")
