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

ROOT = Path(__file__).resolve().parents[2]
T = 16
ENEMY_SCENES = {
    "hush": "res://scenes/enemies/hush.tscn",
    "gustling": "res://scenes/enemies/gustling.tscn",
}
# Height above the ground where each kind of enemy is placed (px).
ENEMY_LIFT = {"hush": 6, "gustling": 40}
FLOATERS = {"gustling"}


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

    def ledge(self, x0: int, x1: int, row: int, thick: int = 2) -> None:
        """A floating block of earth (solid): reach its top with a rope."""
        self.fill(x0, row, x1, row + thick)

    def surface_row(self, x_tile: int, from_row: int = 0) -> int:
        """The first row at or below from_row that you can stand on in this column."""
        for r in range(max(0, from_row), self.height):
            if self.grid[r][x_tile] in "#=":
                return r
        return self.height

    def surface_y(self, x_px: float, from_row: int = 0) -> float:
        return self.surface_row(int(x_px // T), from_row) * T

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

    def portal(self, exit_id: str, x_tile: int, target: str, target_exit: str, label: str, from_row: int = 0) -> None:
        x = x_tile * T + T // 2
        self.portals.append((exit_id, x, self.surface_y(x, from_row), target, target_exit, label))

    def player_start(self, x_tile: int, from_row: int = 0) -> None:
        x = x_tile * T + T // 2
        self.start = (x, self.surface_y(x, from_row) - 10)

    # ---------------------------------------------------------------- output
    def rows(self) -> list[str]:
        return ["".join(r) for r in self.grid]

    def tile_data(self) -> str:
        data = bytearray(struct.pack("<H", 0))
        for y, row in enumerate(self.grid):
            for x, ch in enumerate(row):
                if ch == "#":
                    data += struct.pack("<hhhhhh", x, y, 0, 0, 0, 0)
                elif ch == "=":
                    data += struct.pack("<hhhhhh", x, y, 0, 2, 0, 0)
        return base64.b64encode(bytes(data)).decode()

    def write(self) -> None:
        self.close_edges()
        kinds = sorted({e[0] for e in self.enemies})
        ext = [
            ("Script", "res://scripts/levels/room.gd", "room"),
            ("Script", "res://scripts/levels/room_exit.gd", "exit"),
            ("AudioStream", self.region.music, "music"),
            ("TileSet", self.region.tiles, "tiles"),
            ("TileSet", self.region.art_tiles, "art"),
            ("Resource", self.region.decor, "decor"),
            ("PackedScene", self.region.backdrop, "backdrop"),
            ("PackedScene", "res://scenes/levels/props/rope.tscn", "rope"),
            ("PackedScene", "res://scenes/levels/props/portal.tscn", "portal"),
        ] + [("PackedScene", ENEMY_SCENES[k], f"enemy_{k}") for k in kinds]
        out = ["[gd_scene format=3]", ""]
        out += [f'[ext_resource type="{t}" path="{p}" id="{i}"]' for t, p, i in ext]
        out += ["", '[sub_resource type="RectangleShape2D" id="exit_shape"]', "size = Vector2(16, 48)", ""]
        name = Path(self.path).stem.title().replace("_", "")
        out += [f'[node name="{name}" type="Node2D"]', 'script = ExtResource("room")', 'art_tile_set = ExtResource("art")',
                'decor = ExtResource("decor")', f'room_title = "{self.title}"', f'area_name = "{self.region.area_name}"',
                'music = ExtResource("music")', "",
                '[node name="Backdrop" parent="." instance=ExtResource("backdrop")]', "",
                '[node name="Tiles" type="TileMapLayer" parent="."]', f'tile_map_data = PackedByteArray("{self.tile_data()}")',
                'tile_set = ExtResource("tiles")', "",
                '[node name="Ropes" type="Node2D" parent="."]', ""]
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
        for exit_id, x, y, target, target_exit, label in self.portals:
            out += [f'[node name="Portal_{exit_id}" parent="Exits" instance=ExtResource("portal")]', f"position = Vector2({x}, {y})",
                    f'exit_id = &"{exit_id}"', f'target_room = "{target}"', f'target_exit = &"{target_exit}"',
                    f'destination_name = "{label}"', ""]
        out += ['[node name="Enemies" type="Node2D" parent="."]', "z_index = 2", ""]
        for k, (kind, x, y, direction) in enumerate(self.enemies):
            out += [f'[node name="{kind.title()}{k}" parent="Enemies" instance=ExtResource("enemy_{kind}")]',
                    f"position = Vector2({x}, {y})", f"start_direction = {direction}", ""]
        out += ['[node name="PlayerStart" type="Marker2D" parent="."]', f"position = Vector2{self.start}", ""]
        target = ROOT / self.path.replace("res://", "")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(out))
        print("wrote", target.relative_to(ROOT), f"({self.width}x{self.height} tiles, {len(self.enemies)} enemies,"
              f" {len(self.ropes)} ropes)")
