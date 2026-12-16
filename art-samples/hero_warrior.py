"""Art sample: the cloaked hero as a Warrior, drawn as vector art (SVG).

Every shape is a bezier path. Shading is cel style with light from the upper left:
each part is filled with its rim colour, then copies of the same path, shifted
towards the light, are laid on top in deep, shadow and base tones (clipped to the
part), so the shade bands always follow the shape. Outlines use two fixed widths.
Chromium (Playwright) renders the SVG at 4x and Pillow scales it down.

Run: python3 art-samples/hero_warrior.py   (writes hero_warrior.svg/.png and the comparison)
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 256, 320            # design units = 2x a 128x160 game frame
SS = 4                     # render at 4x, then scale down
INK = "#14151d"
LINE = 2.6                 # outer outline
FINE = 1.3                 # inner detail lines
RIM = "#9cc3da"            # cool rim light (right side, away from the key light)

CLOTH = dict(deep="#141722", shadow="#1d2130", base="#2a2f41", light="#3b4259")
STEEL = dict(deep="#323946", shadow="#4a5260", base="#6b7584", light="#9aa5b3", spec="#e4ebf2")
BRASS = dict(deep="#7a5a26", shadow="#a27b37", base="#cca253", light="#f0d283")
BONE = dict(deep="#b2a892", shadow="#d2c9b6", base="#ece7da", light="#fbf9f2")
LEATHER = dict(deep="#24170f", shadow="#33231a", base="#4a3426", light="#6a4c37")

defs = []
body = []
_n = [0]


def mirror(d):
    """Mirror a path given in absolute 'x,y' pairs around the centre line x = 124."""
    out = []
    for tok in d.split():
        if "," in tok:
            x, y = tok.split(",")
            out.append(f"{248 - float(x):g},{y}")
        else:
            out.append(tok)
    return " ".join(out)


def part(d, pal, shift=(5, 4), rim=True, line=LINE, extra="", spec=None):
    """A filled path with banded cel shading, a rim light and an outline."""
    _n[0] += 1
    cid = f"c{_n[0]}"
    defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
    sx, sy = shift
    layers = [f'<path d="{d}" fill="{RIM if rim else pal["deep"]}"/>',
              f'<path d="{d}" fill="{pal["deep"]}" transform="translate(-1.6,-0.6)"/>',
              f'<path d="{d}" fill="{pal["shadow"]}" transform="translate({-sx * .45:.2f},{-sy * .45:.2f})"/>',
              f'<path d="{d}" fill="{pal["base"]}" transform="translate({-sx:.2f},{-sy:.2f})"/>']
    if spec:
        layers.append(spec)
    body.append(f'<g clip-path="url(#{cid})">{"".join(layers)}{extra}</g>')
    body.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{line}" '
                'stroke-linejoin="round" stroke-linecap="round"/>')


def detail(d, color=INK, width=FINE, fill="none"):
    body.append(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width}" '
                'stroke-linejoin="round" stroke-linecap="round"/>')


def flat(d, color):
    body.append(f'<path d="{d}" fill="{color}"/>')


# ---- glow behind the kite ---------------------------------------------------
defs.append('<radialGradient id="glow"><stop offset="0" stop-color="#ffd27a" stop-opacity=".55"/>'
            '<stop offset=".45" stop-color="#ffc35c" stop-opacity=".18"/>'
            '<stop offset="1" stop-color="#ffc35c" stop-opacity="0"/></radialGradient>')
body.append('<circle cx="38" cy="30" r="32" fill="url(#glow)"/>')

# ---- cape (behind everything), blown to the left -----------------------------
CAPE = ("M 96,166 C 80,176 60,200 44,236 C 40,246 34,254 26,260 C 38,262 46,258 52,254 "
        "C 52,264 54,272 62,276 C 64,268 70,262 76,260 C 78,270 84,278 94,280 "
        "C 94,272 100,266 108,266 L 150,268 C 156,268 162,272 166,278 "
        "C 170,268 170,256 166,246 C 162,218 160,190 152,166 Z")
part(CAPE, CLOTH, shift=(10, 6),
     extra='<path d="M 70,214 C 64,234 60,250 62,270 M 90,206 C 86,232 84,252 86,272" '
           f'fill="none" stroke="{CLOTH["deep"]}" stroke-width="3" stroke-linecap="round"/>'
           '<path d="M 66,212 C 60,230 56,246 54,258" fill="none" stroke="#3f4760" '
           'stroke-width="1.6" stroke-linecap="round"/>')

# ---- legs and boots ----------------------------------------------------------
LEG = "M 106,258 L 120,258 L 120,296 L 106,296 Z"
part(LEG, CLOTH, shift=(4, 2), rim=False)
part(mirror(LEG), CLOTH, shift=(4, 2))
BOOT = "M 120,290 L 120,308 L 94,308 C 96,302 100,300 104,298 L 105,290 Z"
part(BOOT, STEEL, shift=(4, 3), rim=False,
     spec='<path d="M 104,296 L 116,296" stroke="#c7d0da" stroke-width="1.4"/>')
part(mirror(BOOT), STEEL, shift=(4, 3))

# ---- plate skirt (tassets) ---------------------------------------------------
TASSET = "M 99,232 L 124,232 L 124,264 C 112,266 100,264 90,260 Z"
part(TASSET, STEEL, shift=(5, 4), rim=False,
     spec='<path d="M 98,240 L 120,240" stroke="#b5c0cc" stroke-width="1.4"/>')
part(mirror(TASSET), STEEL, shift=(5, 4))
detail("M 96,246 C 104,248 114,249 124,249 C 134,249 144,248 152,246")

# ---- breastplate -------------------------------------------------------------
CHEST = ("M 100,172 C 112,165 136,165 148,172 C 153,194 153,214 150,232 "
         "L 98,232 C 95,214 95,194 100,172 Z")
part(CHEST, STEEL, shift=(9, 7),
     spec='<path d="M 104,178 C 108,173 116,171 122,171 L 122,200 C 114,196 106,192 102,186 Z" '
          f'fill="{STEEL["light"]}"/>'
          '<path d="M 105,180 C 109,176 114,174 119,174" fill="none" stroke="#e4ebf2" '
          'stroke-width="1.8" stroke-linecap="round"/>')
detail("M 124,168 L 124,226")
# brass kite emblem on the chest
KITE_EMB = "M 124,186 L 132,198 L 124,214 L 116,198 Z"
part(KITE_EMB, BRASS, shift=(2.5, 2.5), rim=False, line=FINE)
detail("M 124,187 L 124,213 M 117,198 L 131,198", BRASS["deep"], 1.0)

# ---- belt --------------------------------------------------------------------
BELT = "M 96,226 C 114,229 134,229 152,226 L 153,236 C 134,239 114,239 95,236 Z"
part(BELT, LEATHER, shift=(3, 3), rim=False)
part("M 124,225 L 131,231 L 124,238 L 117,231 Z", BRASS, shift=(2, 2), rim=False, line=FINE)

# ---- left arm (viewer's left): hangs, holding the kite thread ----------------
ARM_L = "M 98,184 C 92,198 88,210 86,222 L 99,225 C 100,212 104,200 108,190 Z"
part(ARM_L, CLOTH, shift=(3, 3), rim=False)

# ---- kite thread (from the kite down into the fist) ---------------------------
detail("M 41,50 C 42,120 62,180 90,226", INK, 2.4)
detail("M 41,50 C 42,120 62,180 90,226", "#f3d48a", 1.0)

FIST_L = "M 82,222 C 82,216 98,215 100,221 L 100,232 C 98,238 84,238 82,232 Z"
part(FIST_L, STEEL, shift=(4, 3), rim=False)
detail("M 83,227 L 99,227")

# ---- sword, planted point-down on the right ----------------------------------
BLADE = "M 187,196 L 205,196 L 204,296 L 196,308 L 188,296 Z"
part(BLADE, STEEL, shift=(0, 0),
     spec=f'<path d="M 187,196 L 196,196 L 196,308 L 188,296 Z" fill="{STEEL["light"]}"/>'
          f'<path d="M 196,196 L 205,196 L 204,296 L 196,308 Z" fill="{STEEL["base"]}"/>'
          '<path d="M 190,200 L 190,292" stroke="#eef3f8" stroke-width="1.6" stroke-linecap="round"/>')
detail("M 196,202 L 196,288", STEEL["deep"], 1.4)
GUARD = "M 172,189 C 182,186 210,186 220,189 L 222,197 C 210,200 182,200 170,197 Z"
part(GUARD, BRASS, shift=(3, 3))
GRIP = "M 192,166 L 200,166 L 200,189 L 192,189 Z"
part(GRIP, LEATHER, shift=(2, 0), rim=False)
POMMEL = "M 196,146 L 204,156 L 196,167 L 188,156 Z"
part(POMMEL, BRASS, shift=(3, 3), line=FINE * 1.6)

# ---- right arm reaching to the sword grip ------------------------------------
ARM_R = "M 144,182 C 158,178 172,172 186,170 L 189,184 C 174,186 160,192 150,198 Z"
part(ARM_R, CLOTH, shift=(3, 4))
BRACER = "M 160,176 C 168,173 176,171 184,170 L 186,184 C 178,185 170,188 163,191 Z"
part(BRACER, STEEL, shift=(3, 3), line=FINE * 1.6)
FIST_R = "M 186,168 C 186,162 206,162 208,168 L 208,182 C 206,188 188,188 186,182 Z"
part(FIST_R, STEEL, shift=(4, 4))
detail("M 187,174 L 207,174 M 187,179 L 207,179")

# ---- pauldrons (wide shoulders are the warrior's shape) -----------------------
PAUL_LOW = "M 82,186 C 80,176 92,170 106,174 C 110,182 108,190 102,196 C 94,198 86,194 82,186 Z"
PAUL = "M 76,178 C 74,160 92,150 110,156 C 118,166 114,180 104,188 C 94,190 82,188 76,178 Z"
part(PAUL_LOW, STEEL, shift=(4, 4), rim=False)
part(PAUL, STEEL, shift=(7, 6), rim=False,
     spec=f'<path d="M 80,170 C 82,160 92,155 102,156" fill="none" stroke="{STEEL["spec"]}" '
          'stroke-width="2.2" stroke-linecap="round"/>')
detail("M 80,176 C 88,182 98,183 106,180", BRASS["base"], 2.2)
part(mirror(PAUL_LOW), STEEL, shift=(4, 4))
part(mirror(PAUL), STEEL, shift=(7, 6),
     spec=f'<path d="M 140,160 C 146,156 154,156 160,160" fill="none" stroke="{STEEL["light"]}" '
          'stroke-width="2.2" stroke-linecap="round"/>')
detail(mirror("M 80,176 C 88,182 98,183 106,180"), BRASS["base"], 2.2)

# ---- hood tail: a windsock streaming left -------------------------------------
TAIL = ("M 88,68 C 74,62 56,66 42,76 C 34,82 26,82 22,86 C 18,92 22,100 30,99 "
        "C 44,98 56,92 70,96 C 76,98 80,100 84,102 Z")
part(TAIL, CLOTH, shift=(3, 4),
     extra=f'<path d="M 62,66 C 58,76 58,86 62,94 M 44,74 C 40,82 40,90 44,98" fill="none" '
           f'stroke="#cfd6e2" stroke-width="4.4"/>')

# ---- hood ---------------------------------------------------------------------
HOOD = ("M 124,50 C 158,50 178,78 178,110 C 178,140 160,164 124,166 "
        "C 88,164 70,140 70,110 C 70,78 90,50 124,50 Z")
part(HOOD, CLOTH, shift=(12, 10),
     spec='<path d="M 84,96 C 86,74 102,60 120,57" fill="none" stroke="#4a5270" '
          'stroke-width="3" stroke-linecap="round"/>')
OPENING = ("M 124,74 C 150,74 162,96 160,120 C 158,144 142,158 124,158 "
           "C 106,158 90,144 88,120 C 86,96 98,74 124,74 Z")
flat(OPENING, "#0b0c12")
detail(OPENING, INK, FINE)

# ---- mask: symmetric, smooth, pale -------------------------------------------
MASK = ("M 124,82 C 145,82 153,99 152,118 C 151,137 139,149 124,154 "
        "C 109,149 97,137 96,118 C 95,99 103,82 124,82 Z")
part(MASK, BONE, shift=(6, 6), rim=False,
     spec=f'<path d="M 103,104 C 105,94 112,88 120,87" fill="none" stroke="{BONE["light"]}" '
          'stroke-width="3" stroke-linecap="round"/>')
EYE = "M 131,113 L 148,107 C 150,116 146,124 139,124 C 133,124 130,119 131,113 Z"
for d in (EYE, mirror(EYE)):
    flat(d, "#101119")
    detail(d, INK, FINE)
for cx in (136.5, 111.5):
    body.append(f'<ellipse cx="{cx}" cy="114.5" rx="1.9" ry="1.6" fill="#f4f6fa"/>')
# a painted kite mark on the brow
detail("M 124,92 L 127,97 L 124,103 L 121,97 Z", "#9a8f7a", 1.0, "#c9bfa9")

# ---- steel brow rim of the hood (the warrior's helm) --------------------------
RIM_BAND = ("M 86,114 C 85,86 102,68 124,68 C 146,68 163,86 162,114 "
            "L 155,114 C 155,92 142,78 124,78 C 106,78 93,92 93,114 Z")
part(RIM_BAND, STEEL, shift=(4, 4),
     spec=f'<path d="M 92,96 C 96,84 106,74 118,72" fill="none" stroke="{STEEL["spec"]}" '
          'stroke-width="1.6" stroke-linecap="round"/>')
for x, y in ((96, 92), (124, 73), (152, 92)):
    body.append(f'<circle cx="{x}" cy="{y}" r="1.8" fill="{BRASS["light"]}" stroke="{BRASS["deep"]}" stroke-width=".8"/>')

# ---- the mark: a kite of light, flying downwind ------------------------------
body.append('<g transform="rotate(-14 38 30)">')
KITE = "M 38,8 L 53,28 L 38,52 L 23,28 Z"
part(KITE, dict(deep="#c9792a", shadow="#e39a3c", base="#f6bf55", light="#ffe39a"),
     shift=(5, 5), rim=False,
     spec='<path d="M 38,8 L 23,28 L 38,28 Z" fill="#ffe7a4"/>')
detail("M 38,9 L 38,51 M 24,28 L 52,28", "#a8601f", 1.1)
body.append('</g>')
# its tail with three small bows
detail("M 34,50 C 28,58 22,52 16,58 C 11,63 7,60 4,64", INK, 1.2)
for x, y in ((27, 55), (17, 57), (8, 62)):
    detail(f"M {x},{y} L {x - 4},{y - 3} L {x - 4},{y + 3} Z M {x},{y} L {x + 4},{y - 3} L {x + 4},{y + 3} Z",
           INK, 0.9, "#f4c25f")
for x, y, r in ((14, 16, 1.4), (62, 12, 1.1), (60, 46, 1.2), (12, 40, 0.9)):
    body.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffe7a8" opacity=".9"/>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * SS}" height="{H * SS}" '
       f'viewBox="0 0 {W} {H}"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>')
svg_path = os.path.join(HERE, "hero_warrior.svg")
with open(svg_path, "w") as f:
    f.write(svg)

# ---- render at 4x with Chromium, then scale down ------------------------------
big = os.path.join(tempfile.gettempdir(), "hero_warrior_4x.png")
js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage({{ viewport: {{ width: {W * SS}, height: {H * SS} }} }});
  await p.setContent(`<html><body style="margin:0;background:transparent">${{require('fs').readFileSync({svg_path!r}, 'utf8')}}</body></html>`);
  await p.screenshot({{ path: {big!r}, omitBackground: true, clip: {{ x: 0, y: 0, width: {W * SS}, height: {H * SS} }} }});
  await b.close();
}})();
"""
subprocess.run(["node", "-e", js], check=True)
hi = Image.open(big).convert("RGBA")
hero2x = hi.resize((W, H), Image.LANCZOS)            # 2x a game frame, for the comparison
hero1x = hi.resize((W // 2, H // 2), Image.LANCZOS)  # game-frame size 128x160
hero1x.save(os.path.join(HERE, "hero_warrior.png"))

# ---- comparison: earlier hero sample vs the Warrior, same frame and scale -------
old = Image.open(os.path.join(HERE, "hero_mark.png")).convert("RGBA").resize((W, H), Image.LANCZOS)
pad, gap, top = 40, 60, 50
sheet = Image.new("RGBA", (pad * 2 + W * 2 + gap, top + H + 20), (232, 238, 242, 255))
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
except OSError:
    font = ImageFont.load_default()
for x, im, label in ((pad, old, "Earlier hero sample"), (pad + W + gap, hero2x, "Warrior (vector)")):
    sheet.alpha_composite(im, (x, top))
    tw = d.textlength(label, font=font)
    d.text((x + (W - tw) / 2, 16), label, fill=(60, 64, 80, 255), font=font)
sheet.convert("RGB").save(os.path.join(HERE, "hero_warrior_vs_hero_mark.png"))
print("wrote", svg_path)
