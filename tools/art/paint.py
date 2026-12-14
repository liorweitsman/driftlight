"""A small smooth-painting toolkit for Driftlight's hand-drawn-style 2D art.

Everything is drawn at SS times the output size and then shrunk, so edges come out smooth
(anti-aliased). Shapes become masks (float arrays 0..1) that are filled with flat colours or
gradients; `shade_edge` adds soft cel shading and `outline` a clean dark contour.
Only Pillow and numpy are needed. Coordinates are in output pixels.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
SPRITES = ROOT / "assets" / "sprites"


def rgb(value: str, alpha: float = 1.0) -> tuple:
    value = value.lstrip("#")
    return (int(value[0:2], 16) / 255, int(value[2:4], 16) / 255, int(value[4:6], 16) / 255, alpha)


def mix(c0: tuple, c1: tuple, t: float) -> tuple:
    return tuple(a + (b - a) * t for a, b in zip(c0, c1))


def bezier(p0, p1, p2, p3, n: int = 20) -> list:
    """Points along a cubic Bezier curve (for organic outlines)."""
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return pts


def smooth_closed(points: list, n: int = 10, tension: float = 1.0) -> list:
    """A smooth closed curve through `points` (Catmull-Rom), for blobs, cloaks and leaves.
    `tension` blends from straight lines (0) to a fully rounded curve (1)."""
    out = []
    k = len(points)
    for i in range(k):
        p0, p1, p2, p3 = points[i - 1], points[i], points[(i + 1) % k], points[(i + 2) % k]
        for s in range(n):
            t = s / n
            t2, t3 = t * t, t * t * t
            pt = []
            for j in range(2):
                curve = 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                               + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)
                straight = p1[j] + (p2[j] - p1[j]) * t
                pt.append(tension * curve + (1 - tension) * straight)
            out.append(tuple(pt))
    return out


def rotate(points: list, angle_deg: float, origin: tuple) -> list:
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    ox, oy = origin
    return [(ox + (x - ox) * ca - (y - oy) * sa, oy + (x - ox) * sa + (y - oy) * ca) for x, y in points]


def ellipse_points(cx: float, cy: float, rx: float, ry: float, angle: float = 0.0, n: int = 48) -> list:
    pts = [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return rotate(pts, angle, (cx, cy)) if angle else pts


class Paint:
    def __init__(self, width: int, height: int, ss: int = 3):
        self.w, self.h, self.ss = width, height, ss
        self.W, self.H = width * ss, height * ss
        self.img = np.zeros((self.H, self.W, 4), dtype=np.float32)  # straight alpha, 0..1

    # ---- masks
    def _draw(self, fn) -> np.ndarray:
        im = Image.new("L", (self.W, self.H), 0)
        fn(ImageDraw.Draw(im))
        return np.asarray(im, dtype=np.float32) / 255.0

    def _s(self, pts: list) -> list:
        return [(x * self.ss, y * self.ss) for x, y in pts]

    def poly(self, pts: list) -> np.ndarray:
        return self._draw(lambda d: d.polygon(self._s(pts), fill=255))

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, angle: float = 0.0) -> np.ndarray:
        return self.poly(ellipse_points(cx, cy, rx, ry, angle))

    def line_mask(self, pts: list, width: float) -> np.ndarray:
        s = self._s(pts)
        r = width * self.ss / 2

        def fn(d: ImageDraw.ImageDraw) -> None:
            d.line(s, fill=255, width=max(1, int(round(width * self.ss))), joint="curve")
            for x, y in (s[0], s[-1]):
                d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        return self._draw(fn)

    def tapered(self, pts: list, w0: float, w1: float) -> np.ndarray:
        """A stroke whose width goes from w0 to w1 along the path (hair, ribbons, grass, roots)."""
        left, right = [], []
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            ax, ay = pts[max(0, i - 1)]
            bx, by = pts[min(n - 1, i + 1)]
            dx, dy = bx - ax, by - ay
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            w = (w0 + (w1 - w0) * i / max(1, n - 1)) / 2
            left.append((x + nx * w, y + ny * w))
            right.append((x - nx * w, y - ny * w))
        return self.poly(left + right[::-1])

    # ---- colour sources
    def linear(self, p0: tuple, p1: tuple, c0: tuple, c1: tuple) -> np.ndarray:
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32) / self.ss
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        t = np.clip(((xx - p0[0]) * dx + (yy - p0[1]) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)[..., None]
        return np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t

    def radial(self, cx: float, cy: float, r: float, c0: tuple, c1: tuple, power: float = 1.0) -> np.ndarray:
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32) / self.ss
        t = np.clip(np.hypot(xx - cx, yy - cy) / r, 0, 1) ** power
        t = t[..., None]
        return np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t

    # ---- painting
    def fill(self, mask: np.ndarray, color, opacity: float = 1.0) -> None:
        """Paints `color` (a tuple or an HxWx4 array) through `mask`, over what is there."""
        src = np.broadcast_to(np.asarray(color, np.float32), self.img.shape)
        a = src[..., 3] * mask * opacity
        dst_a = self.img[..., 3]
        out_a = a + dst_a * (1 - a)
        safe = np.maximum(out_a, 1e-6)[..., None]
        self.img[..., :3] = (src[..., :3] * a[..., None] + self.img[..., :3] * (dst_a * (1 - a))[..., None]) / safe
        self.img[..., 3] = out_a

    def fill_inside(self, mask: np.ndarray, color, opacity: float = 1.0) -> None:
        """Like fill, but only where something is already painted (keeps the silhouette)."""
        self.fill(mask * (self.img[..., 3] > 0.01), color, opacity)

    @staticmethod
    def shift(mask: np.ndarray, dx: int, dy: int) -> np.ndarray:
        out = np.zeros_like(mask)
        h, w = mask.shape
        ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
        xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
        out[yd, xd] = mask[ys, xs]
        return out

    def shade_edge(self, mask: np.ndarray, dx: float, dy: float, color: tuple, opacity: float = 1.0,
                   soft: float = 0.0) -> None:
        """Cel shading: paints `color` on the band of `mask` along its edge in direction (dx, dy),
        as wide as that offset. (3, 3) shades the lower-right edge (light from the upper left)."""
        sx, sy = -int(round(dx * self.ss)), -int(round(dy * self.ss))
        band = np.clip(mask - self.shift(mask, sx, sy), 0, 1)
        if soft > 0:
            band = self.blur_mask(band, soft) * mask
        self.fill(band, color, opacity)

    def blur_mask(self, mask: np.ndarray, radius: float) -> np.ndarray:
        im = Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8))
        im = im.filter(ImageFilter.GaussianBlur(radius * self.ss))
        return np.asarray(im, dtype=np.float32) / 255.0

    def silhouette(self) -> np.ndarray:
        return self.img[..., 3].copy()

    def outline(self, color: tuple, width: float = 1.2) -> None:
        """Draws a dark contour around everything painted so far (behind it)."""
        alpha = Image.fromarray((self.img[..., 3] * 255).astype(np.uint8))
        size = max(3, int(round(width * self.ss)) * 2 + 1)
        grown = np.asarray(alpha.filter(ImageFilter.MaxFilter(size)), dtype=np.float32) / 255.0
        under = Paint(self.w, self.h, self.ss)
        under.img[...] = 0
        under.fill(grown, color)
        under.fill(np.ones_like(grown), self.img)  # current drawing on top
        self.img = under.img

    def ink(self, mask: np.ndarray, color: tuple, width: float = 1.0, opacity: float = 1.0) -> None:
        """Line art: paints a contour of `width` just inside the edge of `mask` (on top), so each
        part of a character (hair, sleeve, boot) gets its own clean dark line."""
        im = Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8))
        size = max(3, int(round(width * self.ss)) * 2 + 1)
        eroded = np.asarray(im.filter(ImageFilter.MinFilter(size)), dtype=np.float32) / 255.0
        self.fill(np.clip(mask - eroded, 0, 1), color, opacity)

    def glow(self, mask: np.ndarray, color: tuple, radius: float, opacity: float = 1.0) -> None:
        self.fill(self.blur_mask(mask, radius), color, opacity)

    def paste(self, other: "Paint", ox: float = 0.0, oy: float = 0.0) -> None:
        sx, sy = int(round(ox * self.ss)), int(round(oy * self.ss))
        canvas = np.zeros_like(self.img)
        h, w = other.img.shape[:2]
        y0, x0 = max(0, sy), max(0, sx)
        y1, x1 = min(self.H, sy + h), min(self.W, sx + w)
        if y1 > y0 and x1 > x0:
            canvas[y0:y1, x0:x1] = other.img[y0 - sy:y1 - sy, x0 - sx:x1 - sx]
        self.fill(np.ones((self.H, self.W), np.float32), canvas)

    # ---- output
    def result(self) -> Image.Image:
        """Shrinks the supersampled drawing to output size (premultiplied, so no dark fringes)."""
        pre = self.img.copy()
        pre[..., :3] *= pre[..., 3:4]
        big = Image.fromarray((np.clip(pre, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
        small = np.asarray(big.resize((self.w, self.h), Image.Resampling.BOX), dtype=np.float32) / 255.0
        a = small[..., 3:4]
        small[..., :3] = np.where(a > 0, small[..., :3] / np.maximum(a, 1e-6), 0)
        return Image.fromarray((np.clip(small, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def write_sheet(name: str, frames: list, columns: int, animations: dict, world_scale: int = 4) -> None:
    """Lays frames (PIL images, all one size) out in a sheet and writes <name>.png and <name>.json."""
    fw, fh = frames[0].size
    rows = (len(frames) + columns - 1) // columns
    sheet = Image.new("RGBA", (fw * columns, fh * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, ((i % columns) * fw, (i // columns) * fh))
    d = SPRITES / name
    d.mkdir(parents=True, exist_ok=True)
    sheet.save(d / f"{name}.png", optimize=True)
    meta = {"frame_size": [fw, fh], "columns": columns, "world_scale": world_scale, "animations": animations}
    (d / f"{name}.json").write_text(json.dumps(meta, indent=1))
    print(f"{name}: {len(frames)} frames of {fw}x{fh}")
