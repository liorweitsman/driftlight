"""Worn gear: every equipment piece as it looks on the hero, drawn from the same vector drawing as
its icon (tools/art/draw_gear.py), so the hat, coat, gloves, shoes and weapon on the character match
what the bag shows. Weapons are drawn upright for this (the icons show them tilted).

Writes:
    assets/sprites/worn/<id>.png   one picture per piece (1 px per hero design unit)
    assets/sprites/worn/pieces.json where each piece goes: for every class and frame of the hero's
                                   sheets, the transform of each mount (hat, coat, gloves, shoes,
                                   weapon), and for every piece its anchor and scale

PellLook (scripts/components/pell_look.gd) places the pieces between the hero's layers.

    python3 tools/art/draw_worn.py             # everything
    python3 tools/art/draw_worn.py sheet OUT   # all pieces on a contact sheet, anchors marked
"""
from __future__ import annotations

import json
import math
import sys
from contextlib import contextmanager
from pathlib import Path

from PIL import Image, ImageDraw

import draw_gear as G
import draw_hero as H

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "sprites" / "worn"
sys.path.insert(0, str(ROOT / "tools" / "data"))
import build_gear  # noqa: E402

WEAPON, HAT, COAT, GLOVES, SHOES = 1, 2, 3, 4, 5
RENDER = 4                  # icons are rendered at 4x their 176 px canvas, then scaled to size

# ---------------------------------------------------------------- how big each piece is on the hero
# (hero design units; the hero is 256 x 320 of them, the hood about 110 wide)
HAT_WIDTH = 118
HAT_HEIGHT = 96            # tall hats are scaled down to this
COAT_WIDTH = 82
GLOVE_SIZE = 25
SHOE_WIDTH = 34
WEAPON_LENGTH = {"sword": 88, "greatsword": 172, "dagger": 76, "bow": 186, "pen": 196}
WEAPON_BACK_LENGTH = 62     # the Thief's second dagger, in the back hand
# where along a weapon (0 = tip, 1 = butt) the hand grips it
GRIP = {"sword": 0.86, "greatsword": 0.85, "dagger": 0.84, "bow": 0.5, "pen": 0.62}
# pieces whose drawing needs a nudge: id -> dict(grip=, flip=, dy= (design units), size= (x)).
# Bows are mirrored by default so the string faces the body.
TWEAKS: dict[str, dict] = {}
GRAND_SIZE = 0.05           # each grandeur tier (draw_gear.grandeur) makes a worn piece this much bigger

# ---------------------------------------------------------------- where they go, per class
# Hand centres (design units, in the arm's own frame) and the shoulder each arm turns about.
HAND_B = {"wanderer": (91, 227), "blade": (91, 227), "wind": (91, 231), "thief": (83, 210), "ink": (90, 246)}
HAND_F = {"wanderer": (171, 211), "blade": (197, 175), "wind": (197, 199), "thief": (166, 218), "ink": (197, 199)}
# Where each weapon points from the hand (degrees, 90 = down): swords and daggers hang, bows and pens stand up.
WEAPON_ANGLE = {"wanderer": 90, "blade": 90, "wind": -90, "thief": 90, "ink": -90}
BACK_DAGGER = {"thief": ((83, 210), math.degrees(math.atan2(166 - 205, 57 - 80)))}
SOLE = {"wanderer": (107, 308, 141), "blade": (107, 308, 141), "wind": (107, 308, 141),
        "thief": (100, 306, 148), "ink": (106, 308, 142)}   # back x, sole y, front x
HAT_AT = (124, 90)          # the hat's bottom centre, on the hood above the eyes
COAT_AT = (124, 158)        # the coat's collar, under the chin


def weapon_kind(row: tuple) -> str:
    jobs = set(row[5] or [])
    if jobs == {"thief"}:
        return "dagger"
    if jobs == {"wind"}:
        return "bow"
    if jobs == {"ink"}:
        return "pen"
    if jobs == {"blade"}:
        return "greatsword"
    return "sword"


ROWS = {row[0]: row for row in build_gear.GEAR}


# ---------------------------------------------------------------- drawing

@contextmanager
def upright():
    """While drawing a weapon: no tilt, and paired blades drawn once."""
    old_tilt, old_pair = G.tilt, G.pair

    @contextmanager
    def flat_tilt(ang: float = 0, scale: float = 1.0, dx: float = 0.0, dy: float = 0.0):
        G.put('<g>')
        yield
        G.put('</g>')

    def one(fn, *_a, **_k) -> None:
        fn(0)
    G.tilt, G.pair = flat_tilt, one
    try:
        yield
    finally:
        G.tilt, G.pair = old_tilt, old_pair


def drawings(ids: list) -> list:
    """The pieces' drawings at RENDER x, cropped to what is drawn."""
    side = G.SIZE + 2 * G.PAD
    svgs = []
    for i in ids:
        if ROWS[i][2] == WEAPON:
            with upright():
                svgs.append((G.svg_of(G.ICONS[i], effects=False), (side, side)))
        else:
            svgs.append((G.svg_of(G.ICONS[i], effects=False), (side, side)))
    out = []
    for img in G.B.render(svgs, RENDER):
        alpha = img.getchannel("A")
        solid = alpha.point(lambda a: 255 if a > 200 else 0).getbbox()
        seen = alpha.point(lambda a: 255 if a > 6 else 0).getbbox()
        out.append((img.crop(seen), (solid[0] - seen[0], solid[1] - seen[1], solid[2] - seen[0], solid[3] - seen[1])))
    return out


def piece(item: str, img: Image.Image, solid: tuple) -> tuple:
    """Scales a drawing to its size on the hero; returns (picture, anchor px, design units per px)."""
    row = ROWS[item]
    tw = TWEAKS.get(item, {})
    sw, sh = solid[2] - solid[0], solid[3] - solid[1]
    slot = row[2]
    if slot == WEAPON:
        kind = weapon_kind(row)
        size = WEAPON_LENGTH[kind] / sh
        anchor = ((solid[0] + solid[2]) / 2, solid[1] + sh * tw.get("grip", GRIP[kind]))
    elif slot == HAT:
        size = min(HAT_WIDTH / sw, HAT_HEIGHT / sh)
        anchor = ((solid[0] + solid[2]) / 2, solid[3])
    elif slot == COAT:
        size = COAT_WIDTH / sw
        anchor = ((solid[0] + solid[2]) / 2, solid[1])
    elif slot == GLOVES:
        size = GLOVE_SIZE / max(sw, sh)
        anchor = ((solid[0] + solid[2]) / 2, (solid[1] + solid[3]) / 2)
    else:
        size = SHOE_WIDTH / sw
        anchor = ((solid[0] + solid[2]) / 2, solid[3])
    size *= tw.get("size", 1.0) * (1.0 + GRAND_SIZE * G.tier_of(item))
    # store at 1 px per design unit
    w, h = max(1, round(img.width * size)), max(1, round(img.height * size))
    small = img.resize((w, h), Image.LANCZOS)
    px = img.width / w     # drawing px per stored px
    return small, (anchor[0] / px, anchor[1] / px), 1.0


# ---------------------------------------------------------------- mounts: one transform per class and frame

def mat_mul(a: tuple, b: tuple) -> tuple:
    return H.mul(a, b)


def place(at: tuple, deg: float = 0.0, flip: bool = False, scale: float = 1.0) -> tuple:
    m = H.mul(H.mul(H.move(*at), H.turn(deg, (0, 0))), (scale, 0, 0, scale, 0, 0))
    if flip:
        m = H.mul(m, (-1, 0, 0, 1, 0, 0))
    return m


def toward(frm: tuple, to: tuple) -> float:
    """The turn (degrees) that points a drawing's top from `frm` towards `to`."""
    return math.degrees(math.atan2(to[1] - frm[1], to[0] - frm[0])) + 90


def mounts(job: str) -> dict:
    back_x, sole_y, front_x = SOLE[job]
    out = {
        "hat": ("head", place(HAT_AT)),
        "coat": ("torso", place(COAT_AT)),
        "shoe_back": ("legB", place((back_x, sole_y), flip=True)),
        "shoe_front": ("legF", place((front_x, sole_y))),
        "glove_back": ("armB", place(HAND_B[job], toward(H.PIVOT["armB"], HAND_B[job]))),
        "glove_front": ("armF", place(HAND_F[job], toward(H.PIVOT["armF"], HAND_F[job]))),
        "weapon": ("armF", place(HAND_F[job], WEAPON_ANGLE[job] + 90)),
    }
    if job in BACK_DAGGER:
        at, ang = BACK_DAGGER[job]
        out["weapon_back"] = ("armB", place(at, ang + 90, scale=WEAPON_BACK_LENGTH / WEAPON_LENGTH["dagger"]))
    return out


def rig() -> dict:
    data = {}
    for job in H.CLASSES:
        qs = H.poses_for(job)
        frames = {}
        for name, (group, local) in mounts(job).items():
            frames[name] = [[round(v, 4) for v in mat_mul(H.matrices(q)[group], local)] for q in qs]
        data[job] = {"mounts": frames, "hide_weapon": [bool(q["hide_weapon"]) for q in qs]}
    return data


def write_all() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ids = [i for i in ROWS if i in G.ICONS]
    pieces = {}
    for item, (img, solid) in zip(ids, drawings(ids)):
        small, anchor, _ = piece(item, img, solid)
        small.save(OUT / f"{item}.png", optimize=True)
        tw = TWEAKS.get(item, {})
        bow = ROWS[item][2] == WEAPON and weapon_kind(ROWS[item]) == "bow"
        pieces[item] = {"slot": ROWS[item][2], "anchor": [round(anchor[0], 2), round(anchor[1] + tw.get("dy", 0), 2)],
                        "flip": bool(tw.get("flip", bow)), "tier": G.tier_of(item), "rarity": ROWS[item][3]}
    spark = Image.new("RGBA", (32, 32), (0, 0, 0, 0))   # the twinkle grand pieces shed in play
    from PIL import ImageDraw as D
    d = D.Draw(spark)
    d.polygon([(16, 0), (19, 13), (32, 16), (19, 19), (16, 32), (13, 19), (0, 16), (13, 13)], fill=(255, 255, 255, 255))
    spark.save(OUT / "_spark.png")
    _, anims = H.poses()
    data = {"frame_size": [H.FW, H.FH], "design_scale": H.FW / H.W,
            "animations": {k: v["frames"] for k, v in anims.items()}, "classes": rig(), "pieces": pieces}
    (OUT / "pieces.json").write_text(json.dumps(data, separators=(",", ":")))
    print(f"wrote {len(pieces)} worn pieces and pieces.json")


def sheet(out: str) -> None:
    ids = [i for i in ROWS if i in G.ICONS]
    cells = []
    for item, (img, solid) in zip(ids, drawings(ids)):
        small, anchor, _ = piece(item, img, solid)
        cell = Image.new("RGBA", (200, 200), (40, 44, 60, 255))
        cell.alpha_composite(small, (100 - round(anchor[0]), 100 - round(anchor[1])))
        d = ImageDraw.Draw(cell)
        d.ellipse((96, 96, 104, 104), outline=(255, 60, 60, 255), width=2)
        d.text((4, 4), item, fill=(255, 255, 255, 255))
        cells.append(cell)
    cols = 12
    big = Image.new("RGBA", (200 * cols, 200 * ((len(cells) + cols - 1) // cols)), (20, 20, 30, 255))
    for k, c in enumerate(cells):
        big.alpha_composite(c, ((k % cols) * 200, (k // cols) * 200))
    big.save(out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["sheet"]:
        sheet(sys.argv[2])
    else:
        write_all()
