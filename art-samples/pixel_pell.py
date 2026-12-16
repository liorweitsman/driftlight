"""A single pixel-art Pell (Blade class, idle), as a style sample. Not used by the game.

Drawn at native size (64x72) with hard pixels: shapes are filled without anti-aliasing, each part
gets cel shading from the upper left, a 1px dark outline goes round the silhouette, and parts in
front get a darker line where they overlap parts behind. Eyes, blush and hair shine are placed
pixel by pixel. Then it is scaled up with nearest-neighbour.

    python3 art-samples/pixel_pell.py
        -> art-samples/pixel_pell_native.png (64x72)
        -> art-samples/pixel_pell_3x.png
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
W, H = 64, 72


def hexc(h: str) -> tuple:
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


OUTLINE = hexc("2a1820")
# (base, shadow, light) per material
SKIN = (hexc("ffe0c8"), hexc("f0b28e"), hexc("fff4ea"))
HAIR = (hexc("c8582a"), hexc("8a3220"), hexc("f49a58"))
HAIR_DK = hexc("5e1e14")
SCARF = (hexc("ffb238"), hexc("d97a1c"), hexc("ffe08a"))
COAT = (hexc("b8384a"), hexc("7d1f33"), hexc("ee7a7a"))
TRIM = (hexc("f4cf62"), hexc("b98a2c"), hexc("fff3c0"))
SHIRT = (hexc("fff1d6"), hexc("e2c8a4"), hexc("ffffff"))
PANTS = (hexc("2e356a"), hexc("1c2048"), hexc("4a5496"))
BOOT = (hexc("8a5634"), hexc("5a3420"), hexc("b87a4a"))
STEEL = (hexc("d8e4f0"), hexc("8a9ab0"), hexc("ffffff"))
IRIS_TOP, IRIS_BOT, EYE_DK, WHITE = hexc("1f5a7a"), hexc("57d0d6"), hexc("2a1c34"), hexc("ffffff")
BLUSH = hexc("ff9a8a")


class Sprite:
    """Parts painted back to front; each keeps its own mask so shading and lines know the shapes."""

    def __init__(self) -> None:
        self.rgb = np.zeros((H, W, 3), np.uint8)
        self.alpha = np.zeros((H, W), bool)
        self.owner = np.full((H, W), -1, int)  # which part (by order) is on top at each pixel
        self.parts: list = []

    @staticmethod
    def mask(draw_fn) -> np.ndarray:
        im = Image.new("1", (W, H), 0)
        draw_fn(ImageDraw.Draw(im))
        return np.asarray(im, bool)

    def add(self, m: np.ndarray, mat: tuple, shade: int = 2, light: int = 1, line: bool = True) -> np.ndarray:
        """Paints mask `m` with material (base, shadow, light): shadow on the lower-right edge `shade`
        px deep, light on the upper-left edge `light` px deep, and (if `line`) a darker line where it
        lies over another part."""
        base, sh, hi = mat
        idx = len(self.parts)
        layer = np.zeros((H, W, 3), np.uint8)
        layer[:] = base
        if shade:
            inside = m.copy()
            for _ in range(shade):  # a pixel is in shadow if the shape ends just below or right of it
                inside = inside & np.roll(inside, -1, 0) & np.roll(inside, -1, 1)
            layer[m & ~inside] = sh
        if light:
            inside = m.copy()
            for _ in range(light):
                inside = inside & np.roll(inside, 1, 0) & np.roll(inside, 1, 1)
            layer[m & ~inside & ~(m & ~np.roll(np.roll(m, -1, 0), -1, 1))] = hi
        if line:  # where this part covers another one, its edge gets a dark line
            behind = self.alpha.copy()
            edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
            layer[edge & behind] = tuple(int(c * 0.55) for c in sh)
        self.rgb[m] = layer[m]
        self.alpha |= m
        self.owner[m] = idx
        self.parts.append(m)
        return m

    def px(self, pts: list, colour: tuple) -> None:
        for x, y in pts:
            self.rgb[y, x] = colour
            self.alpha[y, x] = True

    def outline(self) -> None:
        a = self.alpha
        grown = a | np.roll(a, 1, 0) | np.roll(a, -1, 0) | np.roll(a, 1, 1) | np.roll(a, -1, 1)
        ring = grown & ~a
        self.rgb[ring] = OUTLINE
        self.alpha |= ring

    def image(self) -> Image.Image:
        out = np.zeros((H, W, 4), np.uint8)
        out[..., :3] = self.rgb
        out[..., 3] = np.where(self.alpha, 255, 0)
        return Image.fromarray(out, "RGBA")


def pell() -> Image.Image:
    s = Sprite()
    M = Sprite.mask
    # --- behind the body: scarf tails flowing back, the back arm, the coat's tail
    s.add(M(lambda d: d.polygon([(27, 42), (20, 44), (14, 47), (10, 51), (13, 51), (17, 49), (22, 48), (27, 46)], 1)), SCARF)
    s.add(M(lambda d: d.polygon([(27, 45), (21, 48), (16, 53), (19, 53), (23, 50), (27, 48)], 1)), SCARF, light=0)
    s.add(M(lambda d: d.polygon([(27, 52), (20, 60), (23, 61), (28, 57)], 1)), COAT, light=0)
    s.add(M(lambda d: (d.line([(28, 46), (25, 50), (25, 53)], 1, width=4))), COAT, light=0)
    s.add(M(lambda d: d.ellipse((23, 52, 27, 56), 1)), SKIN, light=0)
    # --- legs and boots (back leg first)
    s.add(M(lambda d: d.rectangle((28, 55, 31, 63), 1)), PANTS, light=0)
    s.add(M(lambda d: d.polygon([(27, 62), (32, 62), (33, 66), (34, 68), (26, 68)], 1)), BOOT, light=0)
    s.add(M(lambda d: d.rectangle((33, 55, 36, 63), 1)), PANTS)
    s.add(M(lambda d: d.polygon([(32, 62), (37, 62), (38, 65), (41, 66), (41, 68), (32, 68)], 1)), BOOT)
    s.add(M(lambda d: d.rectangle((32, 63, 37, 63), 1)), TRIM, shade=0, light=0)  # boot cuffs
    s.add(M(lambda d: d.rectangle((27, 63, 32, 63), 1)), TRIM, shade=0, light=0)
    # --- torso: coat over a cream shirt, a belt with a gold buckle, flared hem
    s.add(M(lambda d: d.polygon([(26, 44), (38, 44), (39, 50), (38, 54), (40, 58), (25, 58), (27, 54), (26, 50)], 1)), COAT)
    s.add(M(lambda d: d.polygon([(32, 44), (37, 44), (35, 52), (33, 52)], 1)), SHIRT, shade=1, line=False)
    s.add(M(lambda d: d.line([(26, 57), (40, 57)], 1)), TRIM, shade=0, light=0, line=False)  # gold hem
    s.add(M(lambda d: d.rectangle((26, 52, 38, 53), 1)), BOOT, shade=1, light=0, line=False)  # belt
    s.add(M(lambda d: d.rectangle((33, 52, 35, 53), 1)), TRIM, shade=0, light=0, line=False)
    # --- scarf wrapped round the neck, knot at the front
    s.add(M(lambda d: d.polygon([(25, 41), (37, 40), (39, 43), (36, 45), (26, 45)], 1)), SCARF)
    s.add(M(lambda d: d.ellipse((35, 42, 39, 46), 1)), SCARF)
    # --- front arm with a shoulder guard, hand on the sword's hilt
    s.add(M(lambda d: d.line([(37, 47), (39, 51), (40, 54)], 1, width=4)), COAT)
    s.add(M(lambda d: d.rectangle((38, 52, 41, 53), 1)), TRIM, shade=0, light=0)  # gold cuff
    # the sword, pointing down and forward: blade, guard, grip
    s.add(M(lambda d: d.polygon([(43, 56), (45, 55), (54, 66), (55, 69), (52, 68)], 1)), STEEL)
    s.add(M(lambda d: d.line([(39, 57), (45, 52)], 1, width=2)), TRIM, shade=1, light=0)
    s.add(M(lambda d: d.ellipse((38, 52, 43, 57), 1)), SKIN)
    s.add(M(lambda d: d.ellipse((33, 43, 42, 49), 1)), TRIM)  # shoulder guard
    s.add(M(lambda d: d.ellipse((34, 44, 41, 48), 1)), COAT, shade=1, line=False)
    # --- head: back hair, face, ear, front hair with a fringe and spikes
    hair_back = M(lambda d: (d.ellipse((15, 10, 45, 39), 1),
                             d.polygon([(18, 14), (8, 10), (15, 20), (6, 22), (15, 27), (9, 33), (18, 33)], 1),
                             d.polygon([(24, 11), (22, 3), (30, 10)], 1), d.polygon([(30, 10), (35, 4), (36, 12)], 1)))
    s.add(hair_back, HAIR, shade=2)
    face = M(lambda d: d.ellipse((21, 19, 45, 42), 1))
    s.add(face, SKIN, shade=2, light=0)
    s.add(M(lambda d: d.ellipse((20, 28, 25, 35), 1)), SKIN, shade=1, light=0)  # ear
    fringe = M(lambda d: (d.chord((17, 11, 46, 40), 180, 360, 1),
                          d.polygon([(25, 24), (28, 31), (30, 24), (33, 30), (36, 24), (39, 29), (41, 24), (44, 28), (45, 23), (24, 22)], 1),
                          d.polygon([(17, 22), (24, 22), (22, 30), (19, 26)], 1)))
    s.add(fringe, HAIR, shade=1)
    # hair shine: a halo of light streaks round the crown
    s.px([(22, 15), (23, 14), (24, 13), (25, 13), (29, 12), (30, 12), (31, 12), (35, 13), (36, 13), (37, 14), (24, 17), (25, 16),
          (33, 16), (34, 16)], HAIR[2])
    s.px([(14, 21), (12, 30)], HAIR[2])
    # eyes: big and set low, dark lash line on top, iris fading from deep to bright, two catch-lights
    for x0, w in ((28, 4), (36, 5)):
        for x in range(x0, x0 + w):
            s.px([(x, 30)], EYE_DK)                          # lash line
            s.px([(x, 31), (x, 32)], IRIS_TOP)
            s.px([(x, 33), (x, 34)], IRIS_BOT)
            s.px([(x, 35)], IRIS_BOT if 0 < x - x0 < w - 1 else SKIN[1])
        s.px([(x0 + w, 30), (x0 + w, 29)] if w == 5 else [(x0 - 1, 30)], EYE_DK)  # the lash flick at the outer corner
        s.px([(x0 + w - 2, 31), (x0 + w - 2, 32)], WHITE)    # big catch-light
        s.px([(x0 + 1, 34)], WHITE)                          # small one
        s.px([(x0 + w // 2, 32), (x0 + w // 2, 33)], EYE_DK) # pupil
    s.px([(29, 27), (30, 27), (31, 27), (37, 27), (38, 27), (39, 27), (40, 27)], HAIR_DK)  # brows
    s.px([(26, 36), (27, 36), (41, 36), (42, 36)], BLUSH)
    s.px([(34, 38), (35, 39), (36, 39), (37, 38)], hexc("9a4a4a"))  # a small smile
    s.px([(24, 24), (25, 23), (26, 23)], SKIN[2])  # light on the forehead and cheek
    s.px([(39, 37), (40, 37)], SKIN[2])
    s.px([(44, 33)], SKIN[1])                    # the nose's tip
    # sword glint and gem
    s.px([(46, 57), (47, 58), (48, 59)], STEEL[2])
    s.px([(42, 54)], hexc("7ad0ff"))
    s.outline()
    return s.image()


if __name__ == "__main__":
    native = pell()
    native.save(HERE / "pixel_pell_native.png")
    native.resize((W * 3, H * 3), Image.NEAREST).save(HERE / "pixel_pell_3x.png")
    print("wrote", HERE / "pixel_pell_native.png", "and", HERE / "pixel_pell_3x.png")
