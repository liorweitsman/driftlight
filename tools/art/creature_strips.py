"""Pictures of every field creature's animations, read from the sheets in assets/sprites/:

    python3 tools/art/creature_strips.py <tag> [sheets_root]

writes docs/creatures/<tag>_animations.png (one row per creature: idle, walk or float, hurt and die frames,
each group labelled) and docs/creatures/<tag>_alive.gif (all creatures playing idle, walk, hurt and die in turn,
at their own speeds). Run it before and after changing draw_enemies.py to compare; sheets_root reads the
sheets from another checkout (e.g. a git worktree of the old commit).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SHEETS = ROOT  # where assets/sprites/ is read from
CREATURES = ["hush", "gustling", "tufthop", "shardling", "prism_moth", "geodite", "mossling", "thornback", "sporepuff",
             "nutling", "snapclaw", "jellybloom", "scarabite", "cactling", "duneray", "snowbun", "icehorn", "frostwisp"]
GROUPS = [("idle", ("idle",)), ("walk", ("crawl", "float")), ("hurt", ("hurt",)), ("die", ("die",))]
CELL = 64        # px per frame in the pictures
LABEL_W = 92
BG = (38, 42, 58)


def frames_of(name: str) -> tuple:
    meta = json.loads((SHEETS / f"assets/sprites/{name}/{name}.json").read_text())
    sheet = Image.open(SHEETS / f"assets/sprites/{name}/{name}.png").convert("RGBA")
    fw, fh = meta["frame_size"]
    cols = meta["columns"]

    def frame(i: int) -> Image.Image:
        img = sheet.crop(((i % cols) * fw, (i // cols) * fh, (i % cols + 1) * fw, (i // cols + 1) * fh))
        scale = CELL / max(fw, fh)
        img = img.resize((max(1, round(fw * scale)), max(1, round(fh * scale))), Image.Resampling.LANCZOS)
        cell = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
        cell.alpha_composite(img, ((CELL - img.width) // 2, CELL - img.height))
        return cell
    return meta["animations"], frame


def contact_sheet(tag: str) -> Image.Image:
    rows = []
    width = 0
    for name in CREATURES:
        anims, frame = frames_of(name)
        x = LABEL_W
        row = Image.new("RGBA", (2400, CELL + 18), BG + (255,))
        d = ImageDraw.Draw(row)
        d.text((6, CELL // 2), name, fill=(230, 230, 240))
        for label, keys in GROUPS:
            anim = next((anims[k] for k in keys if k in anims), None)
            d.text((x + 2, 2), label + (f" ({len(anim['frames'])})" if anim else " (none)"), fill=(250, 214, 120))
            if anim is None:
                x += 70
                continue
            for i in anim["frames"]:
                row.alpha_composite(frame(i), (x, 16))
                x += CELL
            x += 14
        width = max(width, x)
        rows.append(row)
    out = Image.new("RGBA", (width, len(rows) * (CELL + 18)), BG + (255,))
    for k, row in enumerate(rows):
        out.alpha_composite(row.crop((0, 0, width, CELL + 18)), (0, k * (CELL + 18)))
    return out


def alive_gif(tag: str) -> None:
    """Every creature in a 6x3 grid playing each group in turn for 1.5 s (the hurt and die once, then held)."""
    step_ms = 70
    per_group = 1500
    cols, size = 6, CELL * 3 // 2
    grid_w, grid_h = cols * size, 3 * size
    data = [frames_of(name) for name in CREATURES]
    shots = []
    for label, keys in GROUPS:
        for t in range(0, per_group, step_ms):
            img = Image.new("RGBA", (grid_w, grid_h + 20), BG + (255,))
            d = ImageDraw.Draw(img)
            d.text((8, 4), f"{tag}: {label}", fill=(250, 214, 120))
            for k, (anims, frame) in enumerate(data):
                anim = next((anims[a] for a in keys if a in anims), None) or anims.get("crawl") or anims.get("float")
                n = int(t / 1000 * anim["fps"])
                n = n % len(anim["frames"]) if anim["loop"] else min(n, len(anim["frames"]) - 1)
                cell = frame(anim["frames"][n]).resize((size, size), Image.Resampling.LANCZOS)
                img.alpha_composite(cell, ((k % cols) * size, 20 + (k // cols) * size))
            shots.append(img.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE, colors=128))
    out = ROOT / f"docs/creatures/{tag}_alive.gif"
    shots[0].save(out, save_all=True, append_images=shots[1:], duration=step_ms, loop=0, optimize=True)


def main() -> None:
    global SHEETS
    tag = sys.argv[1] if len(sys.argv) > 1 else "after"
    if len(sys.argv) > 2:
        SHEETS = Path(sys.argv[2]).resolve()
    (ROOT / "docs/creatures").mkdir(parents=True, exist_ok=True)
    contact_sheet(tag).convert("RGB").save(ROOT / f"docs/creatures/{tag}_animations.png")
    alive_gif(tag)
    print("wrote docs/creatures/%s_animations.png and %s_alive.gif" % (tag, tag))


if __name__ == "__main__":
    main()
