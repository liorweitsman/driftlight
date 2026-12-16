"""Art sample: the cloaked, masked hero in four classes: Warrior, Archer, Thief, Mage.

The same vector technique as hero_warrior.py: every shape is a bezier path; cel shading
with light from the upper left (each part is filled with its rim colour, then copies of
the same path, shifted towards the light, are laid on top in deep, shadow and base
tones, clipped to the part); a cool rim light on the right; two fixed line weights.
Chromium (Playwright) renders each SVG at 4x and Pillow scales it down.

Run: python3 art-samples/hero_classes.py
Writes hero_<class>.svg and .png (128x160 game frame) and hero_classes.png (all four).
"""
import json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 256, 320            # design units = 2x a 128x160 game frame
SS = 4                     # render at 4x, then scale down
INK = "#14151d"
LINE = 2.6                 # outer outline
FINE = 1.3                 # inner detail lines
RIM = "#9cc3da"            # cool rim light

NAVY = dict(deep="#141722", shadow="#1d2130", base="#2a2f41", light="#3b4259")
MOSS = dict(deep="#111c17", shadow="#18281f", base="#22382c", light="#31503f")
PLUM = dict(deep="#1a1320", shadow="#251b2c", base="#33273c", light="#473853")
INDIGO = dict(deep="#14132e", shadow="#1c1a42", base="#282659", light="#3a3878")
RED = dict(deep="#3e1620", shadow="#5c222d", base="#82323d", light="#a84a55")
PALE = dict(deep="#8e96a8", shadow="#b3bbca", base="#d8dde7", light="#f2f4f8")
STEEL = dict(deep="#323946", shadow="#4a5260", base="#6b7584", light="#9aa5b3", spec="#e4ebf2")
BRASS = dict(deep="#7a5a26", shadow="#a27b37", base="#cca253", light="#f0d283")
BONE = dict(deep="#b2a892", shadow="#d2c9b6", base="#ece7da", light="#fbf9f2")
LEATHER = dict(deep="#24170f", shadow="#33231a", base="#4a3426", light="#6a4c37")
TAN = dict(deep="#3a2618", shadow="#563a25", base="#77533a", light="#9a7151")
CRYSTAL = dict(deep="#3f8fb0", shadow="#62b4d0", base="#9fe0f0", light="#e6fbff")
KITE_GOLD = dict(deep="#c9792a", shadow="#e39a3c", base="#f6bf55", light="#ffe39a")


class Fig:
    def __init__(self):
        self.defs, self.body, self.n = [], [], 0


F = Fig()


def mirror(d):
    """Mirror a path written as absolute 'x,y' pairs around the centre line x = 124."""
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
    F.n += 1
    cid = f"c{F.n}"
    F.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
    sx, sy = shift
    layers = [f'<path d="{d}" fill="{RIM if rim else pal["deep"]}"/>',
              f'<path d="{d}" fill="{pal["deep"]}" transform="translate(-1.6,-0.6)"/>',
              f'<path d="{d}" fill="{pal["shadow"]}" transform="translate({-sx * .45:.2f},{-sy * .45:.2f})"/>',
              f'<path d="{d}" fill="{pal["base"]}" transform="translate({-sx:.2f},{-sy:.2f})"/>']
    if spec:
        layers.append(spec)
    F.body.append(f'<g clip-path="url(#{cid})">{"".join(layers)}{extra}</g>')
    F.body.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{line}" '
                  'stroke-linejoin="round" stroke-linecap="round"/>')


def detail(d, color=INK, width=FINE, fill="none"):
    F.body.append(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width}" '
                  'stroke-linejoin="round" stroke-linecap="round"/>')


def flat(d, color):
    F.body.append(f'<path d="{d}" fill="{color}"/>')


def raw(s):
    F.body.append(s)


def stroke_part(d, wood, width):
    """A long thin piece (bow limb, staff) drawn as an outlined stroke with a lit edge."""
    detail(d, INK, width + LINE * 2)
    detail(d, wood["shadow"], width)
    F.body.append(f'<path d="{d}" fill="none" stroke="{wood["light"]}" stroke-width="{width * .4:.2f}" '
                  f'stroke-linecap="round" transform="translate(-{width * .25:.2f},-{width * .2:.2f})"/>')


# ---- shared pieces -----------------------------------------------------------

def kite_glow():
    F.defs.append('<radialGradient id="glow"><stop offset="0" stop-color="#ffd27a" stop-opacity=".55"/>'
                  '<stop offset=".45" stop-color="#ffc35c" stop-opacity=".18"/>'
                  '<stop offset="1" stop-color="#ffc35c" stop-opacity="0"/></radialGradient>')
    raw('<circle cx="38" cy="30" r="32" fill="url(#glow)"/>')


def kite_thread(x, y):
    """The thread from the kite down to the hand (or knot) at x, y."""
    d = f"M 41,50 C 42,120 {x - 28},{y - 46} {x},{y}"
    detail(d, INK, 2.4)
    detail(d, "#f3d48a", 1.0)


def kite():
    raw('<g transform="rotate(-14 38 30)">')
    part("M 38,8 L 53,28 L 38,52 L 23,28 Z", KITE_GOLD, shift=(5, 5), rim=False,
         spec='<path d="M 38,8 L 23,28 L 38,28 Z" fill="#ffe7a4"/>')
    detail("M 38,9 L 38,51 M 24,28 L 52,28", "#a8601f", 1.1)
    raw('</g>')
    detail("M 34,50 C 28,58 22,52 16,58 C 11,63 7,60 4,64", INK, 1.2)
    for x, y in ((27, 55), (17, 57), (8, 62)):
        detail(f"M {x},{y} L {x - 4},{y - 3} L {x - 4},{y + 3} Z M {x},{y} L {x + 4},{y - 3} L {x + 4},{y + 3} Z",
               INK, 0.9, "#f4c25f")
    for x, y, r in ((14, 16, 1.4), (62, 12, 1.1), (60, 46, 1.2), (12, 40, 0.9)):
        raw(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffe7a8" opacity=".9"/>')


TAIL = ("M 88,68 C 74,62 56,66 42,76 C 34,82 26,82 22,86 C 18,92 22,100 30,99 "
        "C 44,98 56,92 70,96 C 76,98 80,100 84,102 Z")
TAIL_SHORT = ("M 88,70 C 78,66 66,70 58,78 C 52,84 46,86 42,90 C 40,96 46,100 52,98 "
              "C 62,96 72,96 84,102 Z")
TAIL_LONG = ("M 88,66 C 72,56 50,60 34,70 C 24,76 14,76 8,80 C 4,88 10,96 18,95 "
             "C 36,94 54,88 70,94 C 76,96 80,100 84,102 Z")
HOOD = ("M 124,50 C 158,50 178,78 178,110 C 178,140 160,164 124,166 "
        "C 88,164 70,140 70,110 C 70,78 90,50 124,50 Z")
OPENING = ("M 124,74 C 150,74 162,96 160,120 C 158,144 142,158 124,158 "
           "C 106,158 90,144 88,120 C 86,96 98,74 124,74 Z")
MASK = ("M 124,82 C 145,82 153,99 152,118 C 151,137 139,149 124,154 "
        "C 109,149 97,137 96,118 C 95,99 103,82 124,82 Z")
EYES = {  # the viewer's-right eye; the other is its mirror
    "stern": "M 131,113 L 148,107 C 150,116 146,124 139,124 C 133,124 130,119 131,113 Z",
    "calm": "M 131,111 C 137,106 146,107 149,112 C 147,120 140,123 135,121 C 131,119 129,115 131,111 Z",
    "slit": "M 130,115 L 150,108 C 150,114 146,118 139,119 C 134,119 130,118 130,115 Z",
    "round": "M 139,106 C 144,106 147,110 147,115 C 147,120 144,124 139,124 "
             "C 134,124 131,120 131,115 C 131,110 134,106 139,106 Z",
}
RIM_BAND = ("M 86,114 C 85,86 102,68 124,68 C 146,68 163,86 162,114 "
            "L 155,114 C 155,92 142,78 124,78 C 106,78 93,92 93,114 Z")
RIM_THIN = ("M 88,114 C 87,88 103,71 124,71 C 145,71 161,88 160,114 "
            "L 156,114 C 156,92 143,76 124,76 C 105,76 92,92 92,114 Z")


def head(cloth, tail=TAIL, eyes="stern", rim=None, face_wrap=None):
    part(tail, cloth, shift=(3, 4),
         extra='<path d="M 62,66 C 58,76 58,86 62,94 M 44,74 C 40,82 40,90 44,98" fill="none" '
               'stroke="#cfd6e2" stroke-width="4.4"/>')
    part(HOOD, cloth, shift=(12, 10),
         spec=f'<path d="M 84,96 C 86,74 102,60 120,57" fill="none" stroke="{cloth["light"]}" '
              'stroke-width="3" stroke-linecap="round" opacity=".9"/>')
    flat(OPENING, "#0b0c12")
    detail(OPENING, INK, FINE)
    part(MASK, BONE, shift=(6, 6), rim=False,
         spec=f'<path d="M 103,104 C 105,94 112,88 120,87" fill="none" stroke="{BONE["light"]}" '
              'stroke-width="3" stroke-linecap="round"/>')
    for d in (EYES[eyes], mirror(EYES[eyes])):
        flat(d, "#101119")
        detail(d, INK, FINE)
    gy = 114.5 if eyes != "slit" else 113
    for cx in (136.5, 111.5):
        raw(f'<ellipse cx="{cx}" cy="{gy}" rx="1.9" ry="1.6" fill="#f4f6fa"/>')
    detail("M 124,92 L 127,97 L 124,103 L 121,97 Z", "#9a8f7a", 1.0, "#c9bfa9")
    if face_wrap:
        face_wrap()
    if rim == "steel":
        part(RIM_BAND, STEEL, shift=(4, 4),
             spec=f'<path d="M 92,96 C 96,84 106,74 118,72" fill="none" stroke="{STEEL["spec"]}" '
                  'stroke-width="1.6" stroke-linecap="round"/>')
        for x, y in ((96, 92), (124, 73), (152, 92)):
            raw(f'<circle cx="{x}" cy="{y}" r="1.8" fill="{BRASS["light"]}" stroke="{BRASS["deep"]}" stroke-width=".8"/>')
    elif rim == "brass":
        part(RIM_THIN, BRASS, shift=(3, 3), line=FINE * 1.6)
    elif rim:
        part(RIM_THIN, rim, shift=(3, 3), line=FINE * 1.6)


def boots(pal, x0=0):
    BOOT = "M 120,290 L 120,308 L 94,308 C 96,302 100,300 104,298 L 105,290 Z"
    part(BOOT, pal, shift=(4, 3), rim=False)
    part(mirror(BOOT), pal, shift=(4, 3))


def legs(pal):
    LEG = "M 106,252 L 120,252 L 120,296 L 106,296 Z"
    part(LEG, pal, shift=(4, 2), rim=False)
    part(mirror(LEG), pal, shift=(4, 2))


# ---- Warrior -----------------------------------------------------------------

def warrior():
    kite_glow()
    part("M 96,166 C 80,176 60,200 44,236 C 40,246 34,254 26,260 C 38,262 46,258 52,254 "
         "C 52,264 54,272 62,276 C 64,268 70,262 76,260 C 78,270 84,278 94,280 "
         "C 94,272 100,266 108,266 L 150,268 C 156,268 162,272 166,278 "
         "C 170,268 170,256 166,246 C 162,218 160,190 152,166 Z", NAVY, shift=(10, 6),
         extra='<path d="M 70,214 C 64,234 60,250 62,270 M 90,206 C 86,232 84,252 86,272" '
               f'fill="none" stroke="{NAVY["deep"]}" stroke-width="3" stroke-linecap="round"/>')
    legs(NAVY)
    part("M 120,290 L 120,308 L 94,308 C 96,302 100,300 104,298 L 105,290 Z", STEEL, shift=(4, 3), rim=False,
         spec='<path d="M 104,296 L 116,296" stroke="#c7d0da" stroke-width="1.4"/>')
    part(mirror("M 120,290 L 120,308 L 94,308 C 96,302 100,300 104,298 L 105,290 Z"), STEEL, shift=(4, 3))
    TASSET = "M 99,232 L 124,232 L 124,264 C 112,266 100,264 90,260 Z"
    part(TASSET, STEEL, shift=(5, 4), rim=False,
         spec='<path d="M 98,240 L 120,240" stroke="#b5c0cc" stroke-width="1.4"/>')
    part(mirror(TASSET), STEEL, shift=(5, 4))
    detail("M 96,246 C 104,248 114,249 124,249 C 134,249 144,248 152,246")
    part("M 100,172 C 112,165 136,165 148,172 C 153,194 153,214 150,232 L 98,232 C 95,214 95,194 100,172 Z",
         STEEL, shift=(9, 7),
         spec='<path d="M 104,178 C 108,173 116,171 122,171 L 122,200 C 114,196 106,192 102,186 Z" '
              f'fill="{STEEL["light"]}"/>'
              '<path d="M 105,180 C 109,176 114,174 119,174" fill="none" stroke="#e4ebf2" '
              'stroke-width="1.8" stroke-linecap="round"/>')
    detail("M 124,168 L 124,226")
    part("M 124,186 L 132,198 L 124,214 L 116,198 Z", BRASS, shift=(2.5, 2.5), rim=False, line=FINE)
    detail("M 124,187 L 124,213 M 117,198 L 131,198", BRASS["deep"], 1.0)
    part("M 96,226 C 114,229 134,229 152,226 L 153,236 C 134,239 114,239 95,236 Z", LEATHER, shift=(3, 3), rim=False)
    part("M 124,225 L 131,231 L 124,238 L 117,231 Z", BRASS, shift=(2, 2), rim=False, line=FINE)
    part("M 98,184 C 92,198 88,210 86,222 L 99,225 C 100,212 104,200 108,190 Z", NAVY, shift=(3, 3), rim=False)
    kite_thread(90, 226)
    part("M 82,222 C 82,216 98,215 100,221 L 100,232 C 98,238 84,238 82,232 Z", STEEL, shift=(4, 3), rim=False)
    detail("M 83,227 L 99,227")
    part("M 187,196 L 205,196 L 204,296 L 196,308 L 188,296 Z", STEEL, shift=(0, 0),
         spec=f'<path d="M 187,196 L 196,196 L 196,308 L 188,296 Z" fill="{STEEL["light"]}"/>'
              f'<path d="M 196,196 L 205,196 L 204,296 L 196,308 Z" fill="{STEEL["base"]}"/>'
              '<path d="M 190,200 L 190,292" stroke="#eef3f8" stroke-width="1.6" stroke-linecap="round"/>')
    detail("M 196,202 L 196,288", STEEL["deep"], 1.4)
    part("M 172,189 C 182,186 210,186 220,189 L 222,197 C 210,200 182,200 170,197 Z", BRASS, shift=(3, 3))
    part("M 192,166 L 200,166 L 200,189 L 192,189 Z", LEATHER, shift=(2, 0), rim=False)
    part("M 196,146 L 204,156 L 196,167 L 188,156 Z", BRASS, shift=(3, 3), line=FINE * 1.6)
    part("M 144,182 C 158,178 172,172 186,170 L 189,184 C 174,186 160,192 150,198 Z", NAVY, shift=(3, 4))
    part("M 160,176 C 168,173 176,171 184,170 L 186,184 C 178,185 170,188 163,191 Z", STEEL, shift=(3, 3), line=FINE * 1.6)
    part("M 186,168 C 186,162 206,162 208,168 L 208,182 C 206,188 188,188 186,182 Z", STEEL, shift=(4, 4))
    detail("M 187,174 L 207,174 M 187,179 L 207,179")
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
    head(NAVY, TAIL, "stern", rim="steel")
    kite()


# ---- Archer: light, a scalloped leaf capelet, a quiver and a tall recurve bow --

def archer():
    kite_glow()
    # quiver on the back, arrows showing over the left shoulder
    for d in ("M 70,150 C 64,140 64,130 68,122 C 74,128 76,138 74,150 Z",
              "M 78,146 C 74,136 76,126 82,120 C 86,128 86,138 82,148 Z",
              "M 64,156 C 56,148 54,140 56,132 C 63,136 66,146 66,156 Z"):
        part(d, PALE, shift=(2, 2), line=FINE * 1.6)
    detail("M 72,150 L 78,162 M 80,148 L 84,162 M 66,156 L 74,166", "#6a4c37", 1.6)
    part("M 68,156 L 86,150 L 108,236 L 92,242 Z", TAN, shift=(4, 3),
         extra=f'<path d="M 72,170 L 90,164 M 86,222 L 102,216" stroke="{TAN["deep"]}" stroke-width="2.4"/>')
    legs(MOSS)
    boots(TAN)
    detail("M 104,292 L 120,292 M 128,292 L 144,292", TAN["deep"], 1.6)
    part("M 100,196 L 148,196 L 154,254 C 134,258 114,258 94,254 Z", TAN, shift=(6, 5),
         extra=f'<path d="M 124,200 L 124,254" stroke="{TAN["deep"]}" stroke-width="1.6"/>')
    part("M 96,234 C 114,237 134,237 152,234 L 153,243 C 134,246 114,246 95,243 Z", LEATHER, shift=(3, 3), rim=False)
    part("M 120,232 L 128,232 L 128,245 L 120,245 Z", BRASS, shift=(2, 2), rim=False, line=FINE)
    # bowstring, then the right arm, then the bow limbs over the hand line
    detail("M 183,116 L 183,288", "#e9e2cf", 1.1)
    part("M 150,198 C 164,196 178,194 190,193 L 191,207 C 178,209 164,212 152,214 Z", MOSS, shift=(3, 4))
    part("M 168,195 L 186,193 L 187,207 L 170,210 Z", TAN, shift=(2, 2), line=FINE * 1.6)
    stroke_part("M 184,112 C 204,128 212,160 199,194", TAN, 4.6)
    stroke_part("M 199,208 C 212,242 204,274 184,292", TAN, 4.6)
    detail("M 184,112 C 180,110 178,114 180,118 M 184,292 C 180,294 178,290 180,286", INK, 2.4)
    part("M 194,190 L 204,190 L 204,212 L 194,212 Z", LEATHER, shift=(2, 2), rim=False)
    part("M 188,192 C 188,186 206,186 207,192 L 207,206 C 205,212 189,212 188,206 Z", TAN, shift=(4, 4))
    detail("M 189,198 L 206,198")
    # left arm with a bracer, holding the kite thread
    part("M 96,200 C 92,210 88,218 86,226 L 99,229 C 100,220 102,212 106,204 Z", MOSS, shift=(3, 3), rim=False)
    part("M 88,216 L 102,219 L 99,229 L 86,226 Z", TAN, shift=(2, 2), line=FINE * 1.6)
    kite_thread(90, 230)
    part("M 82,226 C 82,220 98,219 100,225 L 100,236 C 98,242 84,242 82,236 Z", TAN, shift=(4, 3), rim=False)
    # a leaf-edged capelet
    CAPELET = ("M 96,160 C 84,170 76,190 80,210 C 90,218 100,214 110,220 C 116,214 120,214 124,222 "
               "C 128,214 132,214 138,220 C 148,214 158,218 168,210 C 172,190 164,170 152,160 Z")
    part(CAPELET, MOSS, shift=(9, 7),
         extra=f'<path d="M 96,184 C 98,196 100,206 104,214 M 152,184 C 150,196 148,206 144,214" fill="none" '
               f'stroke="{MOSS["deep"]}" stroke-width="2.4" stroke-linecap="round"/>')
    part("M 114,160 C 120,164 128,164 134,160 L 132,172 C 128,174 120,174 116,172 Z", BRASS, shift=(2, 2), line=FINE)
    head(MOSS, TAIL, "calm", rim=TAN)
    kite()


# ---- Thief: lean, crouched, a long pale scarf, a face wrap and two daggers ---

def thief():
    kite_glow()
    # two scarf tails streaming left
    part("M 104,178 C 90,192 74,204 58,218 C 50,224 42,226 36,226 C 30,228 30,236 38,238 "
         "C 48,238 58,232 66,226 C 80,214 94,204 106,192 Z", RED, shift=(4, 4))
    part("M 104,164 C 86,168 66,170 46,180 C 36,186 28,186 20,184 C 12,184 12,194 20,196 "
         "C 32,198 44,194 54,190 C 72,184 88,182 104,180 Z", RED, shift=(4, 4),
         extra=f'<path d="M 34,190 C 48,188 62,182 76,178" fill="none" stroke="{RED["deep"]}" stroke-width="1.6"/>')
    # legs in a wide stance, wrapped, with soft pointed shoes
    LEG = "M 104,250 L 118,250 L 113,296 L 99,296 Z"
    part(LEG, PLUM, shift=(4, 2), rim=False,
         extra=f'<path d="M 100,266 L 118,270 M 100,280 L 117,284" stroke="{PLUM["light"]}" stroke-width="1.6"/>')
    part(mirror(LEG), PLUM, shift=(4, 2))
    detail(mirror("M 100,266 L 118,270 M 100,280 L 117,284"), PLUM["light"], 1.6)
    SHOE = "M 113,290 L 113,306 L 86,306 C 92,302 96,300 99,296 L 99,290 Z"
    part(SHOE, LEATHER, shift=(3, 3), rim=False)
    part(mirror(SHOE), LEATHER, shift=(3, 3))
    # coat with split flaps, a fitted body, a strap and a belt with pouches
    part("M 100,230 L 148,230 L 158,258 L 138,252 L 124,264 L 110,252 L 90,258 Z", PLUM, shift=(6, 5))
    part("M 104,168 C 116,164 132,164 144,168 L 148,236 L 100,236 Z", PLUM, shift=(8, 6),
         extra=f'<path d="M 110,176 C 112,198 112,218 110,232" fill="none" stroke="{PLUM["light"]}" stroke-width="1.6"/>')
    part("M 104,170 L 112,168 L 148,224 L 140,230 Z", LEATHER, shift=(2, 2), rim=False, line=FINE * 1.6)
    part("M 98,228 C 114,231 134,231 150,228 L 151,238 C 134,241 114,241 97,238 Z", LEATHER, shift=(3, 3), rim=False)
    for x in (102, 136):
        part(f"M {x},236 L {x + 12},236 L {x + 12},248 C {x + 8},251 {x + 4},251 {x},248 Z", TAN,
             shift=(3, 3), rim=False, line=FINE * 1.6)
    kite_thread(122, 234)
    raw(f'<circle cx="122" cy="234" r="2.4" fill="#f3d48a" stroke="{INK}" stroke-width="{FINE}"/>')
    # right hand low, dagger in a reverse grip
    part("M 144,176 C 154,190 162,204 168,214 L 158,222 C 150,210 144,198 140,188 Z", PLUM, shift=(3, 4))
    part("M 163,230 L 173,230 L 176,262 L 168,272 L 164,262 Z", STEEL, shift=(0, 0),
         spec=f'<path d="M 163,230 L 168,230 L 168,272 L 164,262 Z" fill="{STEEL["light"]}"/>'
              '<path d="M 165.5,236 L 166.5,260" stroke="#eef3f8" stroke-width="1.4" stroke-linecap="round"/>')
    part("M 156,226 C 162,224 176,224 182,226 L 182,231 C 176,233 162,233 156,231 Z", BRASS, shift=(2, 2), line=FINE * 1.6)
    part("M 158,212 C 158,206 174,206 175,212 L 175,224 C 173,230 160,230 158,224 Z", LEATHER, shift=(4, 4))
    part("M 164,204 L 170,204 L 170,208 L 164,208 Z", LEATHER, shift=(1, 1), rim=False, line=FINE)
    # left hand forward, dagger raised
    part("M 102,176 C 94,188 88,198 82,206 L 92,214 C 98,204 104,194 108,184 Z", PLUM, shift=(3, 3), rim=False)
    part("M 73,200 L 86,204 L 57,166 Z", STEEL, shift=(0, 0),
         spec=f'<path d="M 73,200 L 79.5,202 L 57,166 Z" fill="{STEEL["light"]}"/>'
              '<path d="M 74,197 L 61,173" stroke="#eef3f8" stroke-width="1.3" stroke-linecap="round"/>')
    part("M 72,198 L 88,206 L 86,210 L 70,202 Z", BRASS, shift=(2, 2), line=FINE * 1.6)
    part("M 76,204 C 78,198 92,200 92,206 L 90,216 C 86,222 74,220 74,214 Z", LEATHER, shift=(4, 3), rim=False)

    def wrap():
        part("M 97,124 C 110,130 138,130 151,124 C 150,140 140,151 124,155 C 108,151 98,140 97,124 Z",
             PLUM, shift=(4, 5),
             extra=f'<path d="M 102,134 C 114,140 134,140 146,134 M 108,144 C 118,148 130,148 140,144" '
                   f'fill="none" stroke="{PLUM["deep"]}" stroke-width="1.6"/>')
    part("M 94,158 C 110,166 138,166 154,158 L 156,172 C 138,180 110,180 92,172 Z", RED, shift=(4, 4))
    head(PLUM, TAIL_SHORT, "slit", rim=None, face_wrap=wrap)
    kite()


# ---- Mage: a long belled robe, wide sleeves and a tall staff with a crystal ---

def mage():
    kite_glow()
    F.defs.append('<radialGradient id="cglow"><stop offset="0" stop-color="#bff1ff" stop-opacity=".6"/>'
                  '<stop offset=".5" stop-color="#8fdcf2" stop-opacity=".18"/>'
                  '<stop offset="1" stop-color="#8fdcf2" stop-opacity="0"/></radialGradient>')
    raw('<circle cx="196" cy="80" r="30" fill="url(#cglow)"/>')
    # staff (behind the hand)
    stroke_part("M 196,96 L 196,304", TAN, 5)
    part("M 182,92 C 172,76 180,54 196,52 C 212,54 220,76 210,92 L 204,88 C 210,74 205,62 196,61 "
         "C 187,62 182,74 188,88 Z", BRASS, shift=(3, 3), line=FINE * 1.6)
    part("M 196,64 L 205,80 L 196,98 L 187,80 Z", CRYSTAL, shift=(4, 4), rim=False,
         spec='<path d="M 196,64 L 187,80 L 196,80 Z" fill="#f4feff"/>')
    part("M 189,98 L 203,98 L 203,104 L 189,104 Z", BRASS, shift=(2, 2), line=FINE * 1.6)
    # shoe tips under the robe
    for d in ("M 116,296 L 116,308 L 96,308 C 100,302 104,300 106,296 Z",
              mirror("M 116,296 L 116,308 L 96,308 C 100,302 104,300 106,296 Z")):
        part(d, LEATHER, shift=(3, 3), rim=False)
    # robe with a gold front edge and hem
    ROBE = ("M 98,166 C 112,160 136,160 150,166 C 160,200 170,250 180,298 "
            "C 160,304 88,304 68,298 C 78,250 88,200 98,166 Z")
    part(ROBE, INDIGO, shift=(12, 6),
         extra=f'<path d="M 108,200 C 104,240 98,270 94,296 M 140,200 C 146,240 152,270 156,296" fill="none" '
               f'stroke="{INDIGO["deep"]}" stroke-width="2.6" stroke-linecap="round"/>'
               f'<path d="M 94,206 C 88,240 82,270 78,294" fill="none" stroke="{INDIGO["light"]}" '
               'stroke-width="1.8" stroke-linecap="round"/>')
    detail("M 124,170 L 124,300", INK, 5.2)
    detail("M 124,170 L 124,300", BRASS["base"], 2.4)
    detail("M 70,292 C 96,300 152,300 178,292", INK, 5.2)
    detail("M 70,292 C 96,300 152,300 178,292", BRASS["base"], 2.4)
    part("M 124,234 L 130,244 L 124,256 L 118,244 Z", BRASS, shift=(2, 2), rim=False, line=FINE)
    part("M 100,224 C 116,228 132,228 148,224 L 149,233 C 132,236 116,236 99,233 Z", BRASS, shift=(3, 3), rim=False,
         line=FINE * 1.6)
    # left sleeve hangs, its hand holding the kite thread
    part("M 98,176 C 86,196 76,220 72,240 C 82,246 98,246 108,240 C 106,220 106,200 106,184 Z",
         INDIGO, shift=(5, 5), rim=False,
         extra=f'<path d="M 74,236 C 84,242 98,242 106,236" fill="none" stroke="{BRASS["base"]}" stroke-width="2.4"/>')
    kite_thread(90, 246)
    part("M 84,242 C 84,238 96,238 97,242 L 97,250 C 95,255 86,255 84,250 Z", INDIGO, shift=(3, 3), rim=False)
    # right sleeve reaching the staff
    part("M 148,176 C 164,180 178,190 186,198 C 188,210 184,218 176,224 C 166,214 154,206 144,202 Z",
         INDIGO, shift=(4, 5),
         extra=f'<path d="M 186,200 C 186,210 182,218 176,222" fill="none" stroke="{BRASS["base"]}" stroke-width="2.4"/>')
    part("M 188,192 C 188,186 205,186 206,192 L 206,206 C 204,212 190,212 188,206 Z", INDIGO, shift=(4, 4))
    detail("M 189,199 L 205,199")
    # mantle with a gold edge
    part("M 92,160 C 100,172 148,172 156,160 C 166,176 162,194 150,198 C 132,190 116,190 98,198 "
         "C 86,194 82,176 92,160 Z", INDIGO, shift=(8, 7),
         extra=f'<path d="M 98,196 C 116,188 132,188 150,196" fill="none" stroke="{BRASS["base"]}" stroke-width="2.6"/>')
    head(INDIGO, TAIL_LONG, "round", rim="brass")
    kite()


CLASSES = [("Warrior", warrior), ("Archer", archer), ("Thief", thief), ("Mage", mage)]


def build(fn):
    global F
    F = Fig()
    fn()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * SS}" height="{H * SS}" '
            f'viewBox="0 0 {W} {H}"><defs>{"".join(F.defs)}</defs>{"".join(F.body)}</svg>')


def render(svgs):
    """Render each SVG at 4x in Chromium; return the big RGBA images."""
    tmp = tempfile.mkdtemp()
    jobs = []
    for name, svg in svgs:
        sp = os.path.join(HERE, f"hero_{name.lower()}.svg")
        with open(sp, "w") as f:
            f.write(svg)
        jobs.append((sp, os.path.join(tmp, f"{name}.png")))
    js = f"""
const {{ chromium }} = require('playwright'); const fs = require('fs');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage({{ viewport: {{ width: {W * SS}, height: {H * SS} }} }});
  for (const [svg, out] of {json.dumps(jobs)}) {{
    await p.setContent('<html><body style="margin:0;background:transparent">' + fs.readFileSync(svg, 'utf8') + '</body></html>');
    await p.screenshot({{ path: out, omitBackground: true, clip: {{ x: 0, y: 0, width: {W * SS}, height: {H * SS} }} }});
  }}
  await b.close();
}})();
"""
    subprocess.run(["node", "-e", js], check=True)
    return [Image.open(out).convert("RGBA") for _, out in jobs]


def main():
    svgs = [(name, build(fn)) for name, fn in CLASSES]
    bigs = render(svgs)
    pad, gap, top = 30, 24, 50
    sheet = Image.new("RGBA", (pad * 2 + W * 4 + gap * 3, top + H + 16), (232, 238, 242, 255))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    except OSError:
        font = ImageFont.load_default()
    for i, ((name, _), hi) in enumerate(zip(svgs, bigs)):
        hi.resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(HERE, f"hero_{name.lower()}.png"))
        x = pad + i * (W + gap)
        sheet.alpha_composite(hi.resize((W, H), Image.LANCZOS), (x, top))
        tw = d.textlength(name, font=font)
        d.text((x + (W - tw) / 2, 16), name, fill=(60, 64, 80, 255), font=font)
    sheet.convert("RGB").save(os.path.join(HERE, "hero_classes.png"))
    print("wrote hero_classes.png")


if __name__ == "__main__":
    main()
