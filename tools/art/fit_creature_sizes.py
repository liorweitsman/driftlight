"""Sizes field creatures against the hero: each creature's drawn size is a share of the hero's height,
small on the first islands and growing region by region (Lior, 2026-12-17: the hero got smaller, so the
creatures were re-fitted to look right beside him).

    python3 tools/art/fit_creature_sizes.py          # rescale the creature scenes that are off
    python3 tools/art/fit_creature_sizes.py check    # only print sizes

A creature's size is the larger of its height and WIDE_WEIGHT x its width (a flat crab or ray reads as big
as a taller creature). The scene is scaled as a whole: the sprite's scale and offset, its collision, hurt and
contact shapes and the ground-check rays, so its feet stay on the floor. Behaviour ranges stay as they are.
Bosses are left out: they are meant to tower over the hero. data/creature_sizes.json keeps the table and the
hero's height for test_creature_sizes.gd. Run it again after redrawing a creature or the hero.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
# Share of the hero's height, in the order you meet them (region by region).
SIZES = {
    # Windward Isles
    "hush": 0.55, "gustling": 0.52, "tufthop": 0.55,
    # Glass Reach
    "shardling": 0.58, "prism_moth": 0.62, "geodite": 0.62,
    # Deepwood
    "mossling": 0.64, "thornback": 0.64, "sporepuff": 0.58,
    # Sunfall Isles
    "nutling": 0.62, "snapclaw": 0.66, "jellybloom": 0.68,
    # Sandsea
    "scarabite": 0.62, "cactling": 0.72, "duneray": 0.70,
    # Frostpeak
    "snowbun": 0.68, "icehorn": 0.82, "frostwisp": 0.62,
}
WIDE_WEIGHT = 0.7
ALPHA = 40  # pixels fainter than this don't count as drawn
HERO_LAYERS = ("hero_body_blade", "hero_head_round", "hero_arm_blade")


def opaque_box(img: Image.Image) -> tuple:
    return img.getchannel("A").point(lambda v: 255 if v > ALPHA else 0).getbbox()


def hero_height() -> float:
    """The hero's standing height in world units (first idle frame, body + head + arm)."""
    scene = (ROOT / "scenes/player/player.tscn").read_text()
    scale = float(re.search(r'\[node name="Sprite"[^\]]*\]\n(?:[^\[]*?)scale = Vector2\(([\d.]+)', scene).group(1))
    boxes = []
    for layer in HERO_LAYERS:
        meta = json.loads((ROOT / f"assets/sprites/{layer}/{layer}.json").read_text())
        img = Image.open(ROOT / f"assets/sprites/{layer}/{layer}.png")
        w, h = meta.get("frame_size", [128, 160]) if isinstance(meta, dict) else (128, 160)
        boxes.append(opaque_box(img.crop((0, 0, w, h))))
    return (max(b[3] for b in boxes) - min(b[1] for b in boxes)) * scale


def sprite_scale(scene: str) -> float:
    return float(re.search(r'\[node name="Sprite"[^\]]*\]\n(?:[^\[]*?)scale = Vector2\(([\d.]+)', scene).group(1))


def creature_size(name: str, scene: str) -> float:
    """World-unit size of a creature's first frame at its current scale."""
    frames_path = re.search(r'path="res://(assets/sprites/[^"]+_frames\.tres)"', scene).group(1)
    tres = (ROOT / frames_path).read_text()
    png = re.search(r'path="res://([^"]+\.png)"', tres).group(1)
    x, y, w, h = (float(v) for v in re.search(r"region = Rect2\(([^)]+)\)", tres).group(1).split(","))
    box = opaque_box(Image.open(ROOT / png).crop((int(x), int(y), int(x + w), int(y + h))))
    s = sprite_scale(scene)
    return max((box[3] - box[1]) * s, (box[2] - box[0]) * s * WIDE_WEIGHT)


def _num(v: float) -> str:
    return f"{round(v, 3):g}"


def rescale(scene: str, k: float) -> str:
    """Scales every child offset, shape and ray of a creature scene by k."""
    def vec(m: re.Match) -> str:
        return f"{m.group(1)} = Vector2({_num(float(m.group(2)) * k)}, {_num(float(m.group(3)) * k)})"
    out = re.sub(r"^(position|size|target_position|scale) = Vector2\(([-\d.e]+), ([-\d.e]+)\)$", vec, scene, flags=re.M)
    out = re.sub(r"^radius = ([-\d.e]+)$", lambda m: f"radius = {_num(float(m.group(1)) * k)}", out, flags=re.M)
    return out


def main() -> None:
    check = "check" in sys.argv[1:]
    hero = hero_height()
    print(f"hero height {hero:.1f}")
    for name, share in SIZES.items():
        path = ROOT / f"scenes/enemies/{name}.tscn"
        scene = path.read_text()
        now = creature_size(name, scene)
        want = hero * share
        k = want / now
        print(f"{name:12s} {now:5.1f} -> {want:5.1f}  x{k:.3f}")
        if not check and abs(k - 1.0) > 0.01:
            path.write_text(rescale(scene, k))
    if not check:
        (ROOT / "data/creature_sizes.json").write_text(json.dumps(
            {"hero_height": round(hero, 2), "wide_weight": WIDE_WEIGHT, "alpha": ALPHA, "sizes": SIZES}, indent=1) + "\n")


if __name__ == "__main__":
    main()
