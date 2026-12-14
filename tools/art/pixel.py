"""Tiny pixel-art toolkit for Driftlight's self-made art: a canvas with drawing
primitives, automatic outlines, ordered dithering and a PNG writer (no extra libraries).
"""
import struct
import zlib
from pathlib import Path

import numpy as np

ASSETS = Path(__file__).resolve().parents[2] / "assets"


def hex_color(value: str, alpha: int = 255) -> tuple:
    value = value.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), alpha)


# One shared palette keeps everything looking like one game.
PAL = {
    "outline": hex_color("1b1724"),
    "ink": hex_color("2a2333"),
    # Pell: amber kite cloak, teal ribbon
    "cloak_hi": hex_color("f4b35e"),
    "cloak": hex_color("d9893a"),
    "cloak_sh": hex_color("a65a2c"),
    "cloak_dk": hex_color("6e3a26"),
    "hood_in": hex_color("241c2c"),
    "eye": hex_color("fff1c9"),
    "ribbon": hex_color("57c2b6"),
    "ribbon_sh": hex_color("2f8085"),
    "leg": hex_color("3b3550"),
    "boot": hex_color("272233"),
    "spar": hex_color("e8d6a8"),
    "spar_sh": hex_color("a8906a"),
    # the Hush: dusty violet cloth
    "hush_hi": hex_color("9a8fb0"),
    "hush": hex_color("6f6688"),
    "hush_sh": hex_color("4b4562"),
    "hush_dk": hex_color("312d44"),
    "hush_eye": hex_color("d8f0ff"),
    # rock and moss
    "rock_hi": hex_color("5a6478"),
    "rock": hex_color("3c4456"),
    "rock_sh": hex_color("2b3140"),
    "rock_dk": hex_color("1f2330"),
    "moss_hi": hex_color("a9c49a"),
    "moss": hex_color("6f8f6c"),
    "moss_sh": hex_color("46624d"),
    "root": hex_color("5b4a3e"),
    # wood and rope
    "wood_hi": hex_color("b88a5c"),
    "wood": hex_color("8a603e"),
    "wood_sh": hex_color("5e3f2a"),
    "rope": hex_color("d8c79c"),
    "rope_sh": hex_color("9c8b66"),
    # light
    "lamp": hex_color("ffd98a"),
    "lamp_hot": hex_color("fff6d8"),
    "ember": hex_color("ff9a3c"),
    "ember_hot": hex_color("ffe08a"),
    "stone_hi": hex_color("d9d4c8"),
    "stone": hex_color("b3ad9f"),
    "stone_sh": hex_color("837d73"),
    "stripe": hex_color("9a4a3c"),
}

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


class Canvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.px = np.zeros((height, width, 4), dtype=np.uint8)

    def set(self, x: int, y: int, color: tuple) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y, x] = color

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.px[y, x, 3])
        return 0

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: tuple) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, color)

    def line(self, x0: float, y0: float, x1: float, y1: float, color: tuple) -> None:
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(steps + 1):
            t = i / max(steps, 1)
            self.set(int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)), color)

    def polygon(self, points: list, color: tuple) -> None:
        """Even-odd scanline fill, sampled at pixel centers."""
        ys = [p[1] for p in points]
        for y in range(max(int(min(ys)), 0), min(int(max(ys)) + 1, self.h)):
            cy = y + 0.5
            xs = []
            for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
                if (ay <= cy < by) or (by <= cy < ay):
                    xs.append(ax + (cy - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for a, b in zip(xs[0::2], xs[1::2]):
                for x in range(int(np.ceil(a - 0.5)), int(np.floor(b - 0.5)) + 1):
                    self.set(x, y, color)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def outline(self, color: tuple = PAL["outline"]) -> None:
        """Adds a 1-pixel outline around everything drawn (4-neighbour)."""
        alpha = self.px[:, :, 3] > 0
        grown = alpha.copy()
        grown[1:, :] |= alpha[:-1, :]
        grown[:-1, :] |= alpha[1:, :]
        grown[:, 1:] |= alpha[:, :-1]
        grown[:, :-1] |= alpha[:, 1:]
        edge = grown & ~alpha
        self.px[edge] = color

    def recolor_where(self, mask: np.ndarray, color: tuple) -> None:
        self.px[mask] = color

    def blit(self, other: "Canvas", ox: int, oy: int) -> None:
        for y in range(other.h):
            for x in range(other.w):
                if other.px[y, x, 3] > 0:
                    self.set(ox + x, oy + y, tuple(other.px[y, x]))

    def flipped(self) -> "Canvas":
        c = Canvas(self.w, self.h)
        c.px = self.px[:, ::-1].copy()
        return c


def sheet(frames: list, columns: int) -> Canvas:
    """Lays equal-size frames out in a grid."""
    fw, fh = frames[0].w, frames[0].h
    rows = (len(frames) + columns - 1) // columns
    out = Canvas(fw * columns, fh * rows)
    for i, frame in enumerate(frames):
        out.px[(i // columns) * fh:(i // columns + 1) * fh, (i % columns) * fw:(i % columns + 1) * fw] = frame.px
    return out


def save_png(canvas_or_array, path: Path) -> None:
    px = canvas_or_array.px if isinstance(canvas_or_array, Canvas) else canvas_or_array
    px = np.ascontiguousarray(px, dtype=np.uint8)
    h, w = px.shape[:2]
    raw = b"".join(b"\x00" + px[y].tobytes() for y in range(h))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def value_noise(width: int, height: int, scale: float, seed: int, octaves: int = 3, wrap_x: bool = True) -> np.ndarray:
    """Smooth noise in [0, 1], tileable horizontally when wrap_x is set."""
    rng = np.random.default_rng(seed)
    total = np.zeros((height, width))
    amp, norm = 1.0, 0.0
    for o in range(octaves):
        cells_x = max(2, int(width / scale * 2 ** o))
        cells_y = max(2, int(height / scale * 2 ** o) + 2)
        grid = rng.random((cells_y + 1, cells_x + 1))
        if wrap_x:
            grid[:, -1] = grid[:, 0]
        xs = np.linspace(0, cells_x, width, endpoint=False)
        ys = np.linspace(0, cells_y - 1, height)
        x0 = xs.astype(int)
        y0 = ys.astype(int)
        fx = xs - x0
        fy = ys - y0
        fx = fx * fx * (3 - 2 * fx)
        fy = fy * fy * (3 - 2 * fy)
        a = grid[y0][:, x0]
        b = grid[y0][:, x0 + 1]
        c = grid[y0 + 1][:, x0]
        d = grid[y0 + 1][:, x0 + 1]
        top = a + (b - a) * fx[None, :]
        bottom = c + (d - c) * fx[None, :]
        total += (top + (bottom - top) * fy[:, None]) * amp
        norm += amp
        amp *= 0.5
    return total / norm


def dither_mix(c0: tuple, c1: tuple, t: np.ndarray) -> np.ndarray:
    """Picks c0 or c1 per pixel with an ordered (Bayer) dither: a pixel-art gradient."""
    h, w = t.shape
    threshold = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    pick = t > threshold
    out = np.empty((h, w, 4), dtype=np.uint8)
    out[:] = c0
    out[pick] = c1
    return out
