"""Paints the parallax backdrop layers for each area (horizontally tileable PNGs).

Rope Shoals: a dusk sky above an endless cloud sea, with drifting islands at three depths.
Writes assets/backdrops/rope_shoals/<layer>.png.  Run:  python3 tools/art/draw_backdrops.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from pixel import BAYER4, hex_color, save_png, value_noise

ROOT = Path(__file__).resolve().parents[2]
W, H = 480, 270


def ramp(colors: list, t: np.ndarray, sharp: float = 1.0) -> np.ndarray:
    """Dithered multi-colour gradient: t in [0, 1] runs through `colors` in order.
    `sharp` > 1 narrows the dithered zone between two colours into crisper bands."""
    h, w = t.shape
    n = len(colors) - 1
    pos = np.clip(t, 0.0, 0.9999) * n
    idx = pos.astype(int)
    frac = np.clip((pos - idx - 0.5) * sharp + 0.5, 0.0, 1.0)
    threshold = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    idx = np.where(frac > threshold, np.minimum(idx + 1, n), idx)
    palette = np.array(colors, dtype=np.uint8)
    return palette[idx]


def blank(w: int = W, h: int = H) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def paint(img: np.ndarray, mask: np.ndarray, colors: np.ndarray) -> None:
    img[mask] = colors[mask]


# ---------------------------------------------------------------- Rope Shoals

SKY = [hex_color(c) for c in ("161a33", "1f2547", "2c3160", "463d72", "6b4d7c", "9a5f7d", "c97b78", "e8a27f", "f6c99a")]
HAZE_FAR = hex_color("7c6f95")
HAZE_FAR_RIM = hex_color("b893a6")
MID = hex_color("473f68")
MID_SH = hex_color("362f52")
MID_RIM = hex_color("9a7a9c")
CLOUD = [hex_color(c) for c in ("5d5479", "7f6f93", "a68ea8", "cfa9b0", "efc8b8")]
FOG = hex_color("d9b8c0", 70)


def sky() -> np.ndarray:
    y = np.linspace(0, 1, H)[:, None].repeat(W, 1)
    # the low sun, softly glowing, sitting in the cloud sea: its glow warms the gradient
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy = 330, 186
    d = np.hypot(xx - cx, (yy - cy) * 1.3)
    glow = np.clip(1 - d / 170, 0, 1) ** 2.2
    img = ramp(SKY, np.clip(y ** 1.15 + glow * 0.45, 0, 1), sharp=1.6)
    disc = d < 17
    img[disc] = hex_color("fff1d6")
    img[(d >= 17) & (d < 18.5)] = hex_color("ffe0b0")
    # stars in the upper sky, fewer near the glow
    rng = np.random.default_rng(7)
    for _ in range(70):
        sx, sy = int(rng.integers(0, W)), int(rng.integers(0, 110))
        if glow[sy, sx] > 0.05:
            continue
        img[sy, sx] = hex_color("e9e4f7") if rng.random() < 0.3 else hex_color("8f8ab8")
    # thin horizontal cloud streaks across the glow
    for sy, x0, ln in ((150, 250, 140), (163, 190, 90), (172, 330, 120), (120, 40, 110), (132, 60, 60)):
        for k in range(ln):
            x = (x0 + k) % W
            img[sy, x] = hex_color("f2b98f") if glow[sy, x] > 0.2 else hex_color("7a5d86")
    img[..., 3] = 255
    return img


def island(img: np.ndarray, cx: int, top: int, half_w: int, depth: int, body, rim, shade, rng, roots: bool) -> None:
    """A floating island: lumpy top, tapering jagged underside, rim light, optional hanging roots."""
    w = img.shape[1]
    tops = value_noise(2 * half_w + 1, 1, 6, int(rng.integers(0, 1 << 30)), 2, False)[0]
    for i, x in enumerate(range(cx - half_w, cx + half_w + 1)):
        u = (x - cx) / half_w  # -1..1
        edge = 1 - abs(u) ** 2.2
        t = top + int((1 - edge) * 5 - tops[i] * 4)
        bottom = top + int(depth * (1 - abs(u)) ** 1.4 * (0.75 + 0.25 * tops[(i * 7) % len(tops)])) + 3
        px = x % w
        for y in range(max(t, 0), min(bottom, img.shape[0])):
            frac = (y - t) / max(1, bottom - t)
            img[y, px] = shade if frac > 0.55 or (frac > 0.4 and (x + y) % 2) or u > 0.55 else body
        if 0 <= t < img.shape[0]:
            img[t, px] = rim
            if t + 1 < img.shape[0] and u < 0.2:
                img[t + 1, px] = rim if (x % 3) else body
    if roots:
        for _ in range(int(half_w / 6)):
            rx = cx + int(rng.integers(-half_w // 2, half_w // 2))
            u = (rx - cx) / half_w
            y0 = top + int(depth * (1 - abs(u)) ** 1.4 * 0.8)
            for k in range(int(rng.integers(4, 14))):
                y = y0 + k
                if 0 <= y < img.shape[0]:
                    img[y, (rx + (k // 5) * (1 if u > 0 else -1)) % w] = shade


def far_islands() -> np.ndarray:
    img = blank(W * 2)
    rng = np.random.default_rng(21)
    for cx, top, hw, d in ((60, 128, 34, 46), (250, 104, 22, 34), (420, 140, 40, 52), (600, 96, 26, 40),
                           (760, 126, 48, 60), (900, 112, 18, 26)):
        island(img, cx, top, hw, d, HAZE_FAR, HAZE_FAR_RIM, hex_color("6b5f86"), rng, True)
    return img


def cloud_band(base: int, amp: int, seed: int, colors: list, w: int = W) -> np.ndarray:
    """A billowing cloud bank whose tops sit around `base`, filling everything below."""
    img = blank(w)
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:w]
    inside = np.zeros((H, w), bool)
    light = np.zeros((H, w))
    x = 0
    while x < w:
        r = int(rng.integers(amp // 2, amp + 1))
        cy = base + int(rng.integers(-amp // 3, amp // 3 + 1)) + r // 3
        for shift in (-w, 0, w):  # wrap so the band tiles
            dx = xx - (x + shift)
            d = np.hypot(dx / 1.7, (yy - cy) / 0.75)
            puff = d < r
            inside |= puff
            # lit from the upper right (the sun)
            lit = np.clip(((cy - yy) * 0.8 + dx * 0.35) / r, -1, 1) * 0.5 + 0.5
            light = np.where(puff, np.maximum(light, lit * (1 - d / r * 0.35)), light)
        x += int(r * rng.uniform(1.2, 2.2))
    inside |= yy > base + amp
    depth = np.clip((yy - base) / 120.0, 0, 1)
    t = np.clip(light * 0.85 + 0.15 - depth * 0.55, 0, 1)
    paint(img, inside, ramp(colors, t, sharp=2.5))
    return img


def mid_islands() -> np.ndarray:
    img = blank(W * 2)
    rng = np.random.default_rng(42)
    for cx, top, hw, d in ((120, 150, 56, 80), (430, 120, 30, 50), (690, 160, 70, 90)):
        island(img, cx, top, hw, d, MID, MID_RIM, MID_SH, rng, True)
    # a far lighthouse on the widest island, and a kite rope strung between two of them
    lx, ly = 700, 160
    img[ly - 22:ly - 2, lx - 2:lx + 2] = MID_SH
    img[ly - 22:ly - 2, lx - 2] = MID_RIM
    img[ly - 26:ly - 22, lx - 3:lx + 3] = MID_SH
    img[ly - 25:ly - 23, lx - 1:lx + 1] = hex_color("ffd98a")
    for k in range(0, 200):
        x = 150 + k
        y = int(150 + 8 * np.sin(np.pi * k / 200) + k * -0.12)
        img[y, x % img.shape[1]] = MID_SH
        if k in (60, 110, 160):  # little prayer-flag kites
            img[y + 1:y + 4, x:x + 2] = hex_color("c97b78") if k != 110 else hex_color("57c2b6")
    return img


def fog() -> np.ndarray:
    img = blank()
    n = value_noise(W, H, 60, 99, 3)
    yy = np.linspace(0, 1, H)[:, None]
    band = np.exp(-((yy - 0.78) / 0.12) ** 2)
    a = np.clip((n - 0.45) * 3.0, 0, 1) * band
    threshold = np.tile(BAYER4, (H // 4 + 1, W // 4 + 1))[:H, :W]
    img[a > threshold * 0.9 + 0.05] = FOG
    return img


def rope_shoals() -> dict:
    return {
        "sky": sky(),
        "far_islands": far_islands(),
        "far_clouds": cloud_band(184, 18, 5, CLOUD[:4]),
        "mid_islands": mid_islands(),
        "near_clouds": cloud_band(236, 22, 9, CLOUD[1:]),
        "fog": fog(),
    }


def pad_bottom(img: np.ndarray, rows: int) -> np.ndarray:
    """Repeats the last row so a layer that scrolls up a little in tall rooms never shows a gap."""
    return np.concatenate([img, np.repeat(img[-1:], rows, axis=0)], axis=0)


if __name__ == "__main__":
    out_dir = ROOT / "assets" / "backdrops" / "rope_shoals"
    for name, img in rope_shoals().items():
        if "clouds" in name:
            img = pad_bottom(img, 90)
        save_png(img, out_dir / f"{name}.png")
        print("wrote", (out_dir / f"{name}.png").relative_to(ROOT))
