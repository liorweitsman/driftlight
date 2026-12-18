"""Draws Windlight's townspeople in the same chibi style as Pell: big heads, clean dark outlines,
soft cel shading. Each has a short idle loop (a breath and a blink). They face right; the game
flips them to face the player.

  mira    the shopkeeper: headscarf, rolled sleeves, apron with a pocket of vials
  corran  the class trainer: an old windkeeper, bald with a long white beard, cloak and staff
  tali    the guide: a young kite-runner with twin braids, a cap and a satchel
  bram    the ferry captain at Ferry Landing: an old sailor with a grey beard and a sea-blue coat
  vessa   Prism Hollow's glass-seller: a violet headscarf and a crystal-blue apron
  oren    Prism Hollow's guide: a young lamplighter with braids and a lilac cap
  fennel  Mossbell's guide: a forest ranger with green braids and a leaf cap
  hazel   Mossbell's shopkeeper: a honey-brown headscarf and a moss-green apron
  rowan   Mossbell's elder: white-haired, with a bark-brown cloak
  nalu    Coralcove's guide: a surfer with sun-bleached braids and a coral-red cap
  suri    Coralcove's shopkeeper: a turquoise headscarf and a palm-print apron
  ama     Coralcove's elder: silver hair and beard, a sea-green shawl of woven kelp
  kesh    Dunehaven's guide: a caravan scout with dark braids and a sand-gold cap
  leyla   Dunehaven's shopkeeper: a saffron headscarf and an indigo apron
  tamsin  Dunehaven's elder: white hair and beard, a night-blue cloak embroidered with stars
  pip     Hollowfrost's guide: a young courier with copper braids and a red knit cap
  marit   Hollowfrost's shopkeeper: a snow-white headscarf and a pine-green apron
  halden  Hollowfrost's elder: white hair and beard, a heavy fur-trimmed blue cloak
  ilse    the Maskwright of Windlight: a mask-maker in a plum headscarf, a carved mask pushed up on her head
          and another hanging from her apron (change your look there, like the mirror)
  Waystone Crossroads (the capital): brannoc (smith), mabry (tanner), quill (alchemist), dace (storage keeper),
  sorrel (job instructor), orla (innkeeper), sable (guildmaster), tobin (market hall), wren (lamplighter),
  hollis (town crier), roske (watch captain), pim (fruit seller), nell (weaver), calloway (bard),
  pemberly (retired adventurer), venn (archivist), tuck (kite runner), odo (bellkeeper): palettes from
  citizen() on the three body styles
  mirror  a tall standing mirror in a carved driftwood frame (change your look there)

Writes assets/sprites/npc_<name>/npc_<name>.png + .json (run make_spriteframes.py afterwards).
Run:  python3 tools/art/draw_npcs.py [names...]
"""
from __future__ import annotations

import sys

import numpy as np

from draw_characters import INK, OUTLINE, along, part
import draw_characters
from paint import Paint, bezier, mix, rgb, smooth_closed, write_sheet

draw_characters.RICH = True  # four-tone shading, like the creatures

FW, FH = 128, 160
SKIN, SKIN_SH, SKIN_HI, BLUSH = rgb("ffe3cc"), rgb("f2b896"), rgb("fff4ea"), rgb("ff8f7e", 0.5)
EYE_DK, EYE_HI = rgb("2a1c34"), rgb("ffffff")

NPCS = {
    "mira": {
        "skin": (rgb("f6d2b0"), rgb("dca07a"), rgb("fff0e0")),
        "hair": (rgb("5a3a2a"), rgb("38221a"), rgb("8a5e44")),
        "iris": (rgb("4a6a2a"), rgb("9ad05a")),
        "top": (rgb("f0e4cc"), rgb("c8b494"), rgb("fff8ea")),
        "lower": (rgb("b8564a"), rgb("7d3330"), rgb("e48272")),
        "apron": (rgb("fbf3e1"), rgb("d8c9a8")),
        "scarf": (rgb("2f8f95"), rgb("1f5f6b"), rgb("5cc4bd")),
        "style": "scarf",
    },
    "corran": {
        "skin": (rgb("f0c8a4"), rgb("c99470"), rgb("fbe4cc")),
        "hair": (rgb("eef0f4"), rgb("b8bcc8"), rgb("ffffff")),
        "iris": (rgb("3a4a7a"), rgb("8aa8e0")),
        "top": (rgb("4f5a8a"), rgb("2f365a"), rgb("7a86b8")),
        "lower": (rgb("3a3f6e"), rgb("252a4c"), rgb("5a628e")),
        "cloak": (rgb("c4592c"), rgb("8a3220"), rgb("f39a5a")),
        "style": "elder",
    },
    "tali": {
        "skin": (rgb("e8b48c"), rgb("c08460"), rgb("f8d4b4")),
        "hair": (rgb("2a2a3a"), rgb("15151f"), rgb("55557a")),
        "iris": (rgb("6a3a1a"), rgb("e0a050")),
        "top": (rgb("f4cf62"), rgb("b98a2c"), rgb("fff0b0")),
        "lower": (rgb("39406e"), rgb("252a4c"), rgb("5a628e")),
        "cap": (rgb("5cc48a"), rgb("1f7a4a"), rgb("a8f0c0")),
        "style": "braids",
    },
    "bram": {
        "skin": (rgb("e0a880"), rgb("b87a58"), rgb("f4c8a4")),
        "hair": (rgb("c8ccd4"), rgb("8a909c"), rgb("eef0f4")),
        "iris": (rgb("2a4a6a"), rgb("6aa8d8")),
        "top": (rgb("f0e8d8"), rgb("c4b8a0"), rgb("ffffff")),
        "lower": (rgb("4a3a2a"), rgb("2e2418"), rgb("6a5440")),
        "cloak": (rgb("2f6a95"), rgb("1f4468"), rgb("5c9ccd")),
        "style": "elder",
    },
    "vessa": {
        "skin": (rgb("f8dcc4"), rgb("e0ac8c"), rgb("fff2e4")),
        "hair": (rgb("2a2440"), rgb("16122a"), rgb("4e4670")),
        "iris": (rgb("5a3a8a"), rgb("c09aff")),
        "top": (rgb("ece4f8"), rgb("bfb2dc"), rgb("ffffff")),
        "lower": (rgb("4a5a9a"), rgb("2e3a6a"), rgb("7a8ac8")),
        "apron": (rgb("bff0ff"), rgb("7ab8d8")),
        "scarf": (rgb("8a5ac8"), rgb("5a3a90"), rgb("c09af0")),
        "style": "scarf",
    },
    "oren": {
        "skin": (rgb("c8946c"), rgb("9a6a48"), rgb("e4b48c")),
        "hair": (rgb("e8e0f8"), rgb("b0a4d0"), rgb("ffffff")),
        "iris": (rgb("2a6a6a"), rgb("6ae0d0")),
        "top": (rgb("6ad8c8"), rgb("3a9aa8"), rgb("c8fff0")),
        "lower": (rgb("3a3460"), rgb("221e40"), rgb("5a5288")),
        "cap": (rgb("a88ad8"), rgb("6a4ea0"), rgb("e0d0ff")),
        "style": "braids",
    },
    "fennel": {
        "skin": (rgb("f0c8a0"), rgb("c8946c"), rgb("fbe4cc")),
        "hair": (rgb("5a8a3a"), rgb("34561e"), rgb("8ac060")),
        "iris": (rgb("6a4a1a"), rgb("d8a040")),
        "top": (rgb("8a6a48"), rgb("5a4028"), rgb("b89470")),
        "lower": (rgb("3a4a2a"), rgb("222e18"), rgb("5a6a40")),
        "cap": (rgb("5aa840"), rgb("2f7a34"), rgb("b8e870")),
        "style": "braids",
    },
    "hazel": {
        "skin": (rgb("a87050"), rgb("7a4a30"), rgb("c89070")),
        "hair": (rgb("2a1e18"), rgb("140e0a"), rgb("4a3a2e")),
        "iris": (rgb("3a5a2a"), rgb("90c860")),
        "top": (rgb("f4e8cc"), rgb("cbb894"), rgb("fffaea")),
        "lower": (rgb("7a4a30"), rgb("4e2e1c"), rgb("a8704a")),
        "apron": (rgb("8ac060"), rgb("5a8a3a")),
        "scarf": (rgb("d8a040"), rgb("a87020"), rgb("f8d080")),
        "style": "scarf",
    },
    "nalu": {
        "skin": (rgb("b07850"), rgb("845234"), rgb("d09874")),
        "hair": (rgb("f0d080"), rgb("c0a050"), rgb("fff0b0")),
        "iris": (rgb("1a5a6a"), rgb("6ad0e0")),
        "top": (rgb("4ac8d8"), rgb("1a8098"), rgb("a8f0f8")),
        "lower": (rgb("f0e4c8"), rgb("c8b894"), rgb("fffaea")),
        "cap": (rgb("f06a5a"), rgb("b0403a"), rgb("ffb0a0")),
        "style": "braids",
    },
    "suri": {
        "skin": (rgb("d8a07a"), rgb("a8704e"), rgb("f0c4a0")),
        "hair": (rgb("1e1410"), rgb("0e0a08"), rgb("3a2a22")),
        "iris": (rgb("5a3a1a"), rgb("d8a050")),
        "top": (rgb("fff4e8"), rgb("e0ccb4"), rgb("ffffff")),
        "lower": (rgb("f08a7a"), rgb("b0504a"), rgb("ffc0b0")),
        "apron": (rgb("5ad06a"), rgb("2a9050")),
        "scarf": (rgb("3ac0c8"), rgb("1a8090"), rgb("a8f0f0")),
        "style": "scarf",
    },
    "ama": {
        "skin": (rgb("8a5a3e"), rgb("62402a"), rgb("aa7a5a")),
        "hair": (rgb("e8e8f0"), rgb("b0b0c0"), rgb("ffffff")),
        "iris": (rgb("2a4a5a"), rgb("6ab0c8")),
        "top": (rgb("f0d890"), rgb("c0a860"), rgb("fff0c0")),
        "lower": (rgb("3a6a6a"), rgb("224848"), rgb("5a8a8a")),
        "cloak": (rgb("3a9a80"), rgb("1e6a58"), rgb("7ad0b0")),
        "style": "elder",
    },
    "kesh": {
        "skin": (rgb("9a6a48"), rgb("70482e"), rgb("ba8a66")),
        "hair": (rgb("2a1a14"), rgb("140c08"), rgb("4a342a")),
        "iris": (rgb("4a3a1a"), rgb("c8a050")),
        "top": (rgb("e8d0a0"), rgb("b8a070"), rgb("fff0c8")),
        "lower": (rgb("8a4a3a"), rgb("5a2e22"), rgb("b06a58")),
        "cap": (rgb("e8b840"), rgb("9a6a18"), rgb("fff0a0")),
        "style": "braids",
    },
    "leyla": {
        "skin": (rgb("c89070"), rgb("9a6448"), rgb("e8b090")),
        "hair": (rgb("1e1410"), rgb("0e0a08"), rgb("3a2a22")),
        "iris": (rgb("2a5a3a"), rgb("6ac08a")),
        "top": (rgb("fff4e0"), rgb("e0ccb0"), rgb("ffffff")),
        "lower": (rgb("3a4a8a"), rgb("222e5a"), rgb("6070b0")),
        "apron": (rgb("4a5ab0"), rgb("2a3478")),
        "scarf": (rgb("f0a830"), rgb("b07018"), rgb("ffd880")),
        "style": "scarf",
    },
    "tamsin": {
        "skin": (rgb("b0805c"), rgb("84583c"), rgb("d0a07c")),
        "hair": (rgb("f4f4ec"), rgb("c0c0b4"), rgb("ffffff")),
        "iris": (rgb("3a3a6a"), rgb("8a8ae0")),
        "top": (rgb("f0e0c0"), rgb("c8b490"), rgb("fff8e8")),
        "lower": (rgb("3a2a4a"), rgb("221830"), rgb("5a4a70")),
        "cloak": (rgb("2a3a7a"), rgb("1a2450"), rgb("5a6ab0")),
        "style": "elder",
    },
    "pip": {
        "skin": (rgb("f0c8a8"), rgb("c89878"), rgb("fde0c8")),
        "hair": (rgb("c8603a"), rgb("8a3a22"), rgb("f0946a")),
        "iris": (rgb("2a5a3a"), rgb("7ad0a0")),
        "top": (rgb("3a6aa8"), rgb("22447a"), rgb("6a9ad8")),
        "lower": (rgb("5a4a3a"), rgb("3a2e22"), rgb("7a6a58")),
        "cap": (rgb("d84a4a"), rgb("902a2a"), rgb("ff9a8a")),
        "style": "braids",
    },
    "marit": {
        "skin": (rgb("e8b898"), rgb("c08868"), rgb("f8d4bc")),
        "hair": (rgb("8a5a3a"), rgb("5a3822"), rgb("b07a58")),
        "iris": (rgb("2a4a6a"), rgb("7ab0e0")),
        "top": (rgb("d84a4a"), rgb("902a2a"), rgb("ff9a8a")),
        "lower": (rgb("3a4a5a"), rgb("222e3a"), rgb("5a6a7a")),
        "apron": (rgb("3f7a5a"), rgb("24503a")),
        "scarf": (rgb("f4f8ff"), rgb("b8c8e0"), rgb("ffffff")),
        "style": "scarf",
    },
    "halden": {
        "skin": (rgb("f0c8b0"), rgb("c89880"), rgb("fde4d0")),
        "hair": (rgb("f8f8ff"), rgb("c8c8d8"), rgb("ffffff")),
        "iris": (rgb("3a4a6a"), rgb("8ab0e0")),
        "top": (rgb("e8e0d0"), rgb("c0b8a8"), rgb("fff8f0")),
        "lower": (rgb("4a3a2a"), rgb("2e2418"), rgb("6a5440")),
        "cloak": (rgb("2a4a7a"), rgb("1a2e50"), rgb("5a7ab0")),
        "style": "elder",
    },
    "ilse": {
        "skin": (rgb("f2cfae"), rgb("d29c78"), rgb("fff0e0")),
        "hair": (rgb("2c2a3a"), rgb("181624"), rgb("524e6a")),
        "iris": (rgb("7a3a8a"), rgb("d08ae8")),
        "top": (rgb("e8dcc8"), rgb("bfae92"), rgb("fff6e6")),
        "lower": (rgb("5a3a6a"), rgb("3a2448"), rgb("8a62a0")),
        "apron": (rgb("8a6a4a"), rgb("5e4430")),
        "scarf": (rgb("7a3a7e"), rgb("4e2252"), rgb("b06ab4")),
        "style": "scarf",
        "masks": True,
    },
    "rowan": {
        "skin": (rgb("e8c0a0"), rgb("c09070"), rgb("f8dcc4")),
        "hair": (rgb("f4f4ec"), rgb("c0c0b4"), rgb("ffffff")),
        "iris": (rgb("3a5a3a"), rgb("8ac08a")),
        "top": (rgb("6a8a4a"), rgb("44602e"), rgb("94b470")),
        "lower": (rgb("4a3a2a"), rgb("2e2418"), rgb("6a5440")),
        "cloak": (rgb("7a5a38"), rgb("4e3820"), rgb("a8845c")),
        "style": "elder",
    },
}


def tri(hex_value: str) -> tuple:
    """A colour with its shade and highlight."""
    base = rgb(hex_value)
    return base, mix(base, rgb("000000"), 0.32), mix(base, rgb("ffffff"), 0.35)


def citizen(skin: str, hair: str, iris: str, top: str, lower: str, style: str, extra: str) -> dict:
    """A townsperson's palette in a few hex colours; `extra` is the cap (braids), scarf (scarf) or cloak
    (elder) colour."""
    out = {"skin": tri(skin), "hair": tri(hair), "iris": (mix(rgb(iris), rgb("000000"), 0.45), rgb(iris)),
           "top": tri(top), "lower": tri(lower), "style": style}
    out[{"braids": "cap", "scarf": "scarf", "elder": "cloak"}[style]] = tri(extra)
    if style == "scarf":
        out["apron"] = tri(top)[0:2]
    return out


NPCS.update({
    "brannoc": citizen("d8a07a", "3a2a24", "d87a3a", "6a5a50", "3a3036", "braids", "8a5a3a"),
    "mabry": citizen("f2cfae", "a8582a", "6ab04a", "c89a68", "4a3a2a", "scarf", "6a8a4a"),
    "quill": citizen("f8e0c8", "e8e8f4", "4ad8a0", "3a8a6a", "2a3a4a", "elder", "2a6a5a"),
    "dace": citizen("c8946c", "2a2a3a", "6a8ad8", "4a5a7a", "2a2e3a", "braids", "2a3a6a"),
    "sorrel": citizen("f0c8a4", "c84a3a", "e0a030", "2f5aa0", "2a2a4a", "braids", "f0c040"),
    "orla": citizen("f4d2b0", "8a4a2a", "4a8a4a", "f4e6cc", "8a2a3a", "scarf", "8a2a3a"),
    "sable": citizen("a87050", "1a1a24", "c0a0ff", "2a2a3a", "1a1a24", "elder", "5a2a6a"),
    "tobin": citizen("f2cfae", "d8a040", "3a8ac8", "3a8a6a", "4a3a2a", "braids", "c84a4a"),
    "wren": citizen("f8dcc4", "5a3a2a", "e8b040", "e0a030", "3a3a5a", "braids", "3a3a5a"),
    "hollis": citizen("e8b894", "6a6a70", "c04858", "b03a3a", "3a2a2a", "braids", "f0c040"),
    "roske": citizen("c8946c", "1a1a1a", "8aa8e0", "5a6a8a", "2a2e3a", "braids", "8a909c"),
    "pim": citizen("f4d2b0", "e86a3a", "4aa05a", "f0e0c0", "5a8a3a", "scarf", "e8503a"),
    "nell": citizen("8a5a3a", "1a1416", "d070a0", "f4f0e0", "5a4a8a", "scarf", "4ab0c8"),
    "calloway": citizen("f2cfae", "c89a3a", "6a5ac8", "8a3a8a", "2a2a3a", "braids", "3a8a6a"),
    "pemberly": citizen("e0a880", "eef0f4", "6aa8d8", "6a5a48", "3a3028", "elder", "6a4a2a"),
    "venn": citizen("f8e0c8", "4a3a5a", "a88ad8", "c8c0d8", "3a3460", "elder", "3a3a6a"),
    "tuck": citizen("f0c8a0", "e8c060", "3a95a8", "f4cf62", "3a5a8a", "braids", "e85a4a"),
    "odo": citizen("d8a07a", "b8bcc8", "8a6a34", "8a6a4a", "3a2e24", "elder", "8a5a2a"),
})


def eye(p: Paint, ex: float, ey: float, scale: float, iris: tuple, closed: bool) -> None:
    if closed:
        p.fill(p.tapered(bezier((ex - 4.5 * scale, ey + 1), (ex - 2, ey + 3.6), (ex + 2, ey + 3.6), (ex + 4.5 * scale, ey + 1), 10),
                         1.6, 1.0), EYE_DK)
        return
    white = p.ellipse(ex, ey + 0.5, 4.4 * scale, 6.0)
    p.fill(white, rgb("ffffff"))
    p.fill(p.ellipse(ex + 0.6 * scale, ey + 1.2, 3.4 * scale, 5.0) * white, p.linear((0, ey - 4), (0, ey + 6), iris[0], iris[1]))
    p.fill(p.ellipse(ex + 0.6 * scale, ey + 0.4, 1.8 * scale, 2.8) * white, EYE_DK)
    p.fill(p.ellipse(ex + 1.7 * scale, ey - 1.5, 1.3, 1.7), EYE_HI)
    p.ink(white, EYE_DK, 0.6)
    p.fill(p.tapered(bezier((ex - 5 * scale, ey - 3), (ex - 2, ey - 7), (ex + 3, ey - 7), (ex + 5.4 * scale, ey - 3.4), 12), 1.8, 2.6),
           EYE_DK)


def villager(name: str, phase: int) -> Paint:
    """One frame: phase 0-3 is a slow breath; phase 3 blinks."""
    c = NPCS[name]
    style = c["style"]
    p = Paint(FW, FH)
    bob = [0.0, 0.6, 1.0, 0.6][phase]
    hip = (62.0, 122.0)
    sy = 98.0 + bob * 0.5
    hx, hy = 64.0, 63.0 + bob
    skin, skin_sh, skin_hi = c["skin"]
    hair, hair_sh, hair_hi = c["hair"]
    top, top_sh, top_hi = c["top"]
    lower, lower_sh, lower_hi = c["lower"]

    # --- behind: cloak (Corran), braids (Tali)
    if style == "elder":
        cloak = p.poly(smooth_closed([(hx - 16, sy - 6), (hx + 14, sy - 6), (hx + 20, hip[1] + 20), (hx - 26, hip[1] + 22)], 8, 0.8))
        part(p, cloak, *c["cloak"], sd=(2.5, 2.5))
    if style == "braids":
        for dx, k in ((-20, 0), (-12, 1)):
            pts = bezier((hx + dx, hy + 4), (hx + dx - 6, hy + 18), (hx + dx - 4, hy + 30), (hx + dx - 8, hy + 40 + k * 2), 14)
            braid = p.tapered(pts, 8, 5)
            part(p, braid, hair, hair_sh, hair_hi, sd=(1.2, 1.2))
            for t in (0.35, 0.6, 0.85):
                q = pts[int(t * (len(pts) - 1))]
                p.fill(p.tapered([(q[0] - 3, q[1] - 1), (q[0] + 3, q[1] + 1)], 1.2, 1.2) * braid, hair_sh)
            tie = p.ellipse(pts[-1][0], pts[-1][1] - 2, 3.4, 2.4)
            part(p, tie, *c["cap"], ink=0.9, sd=(0.8, 0.8))

    # --- legs and shoes (short, under a long garment)
    for lx in (hip[0] - 6, hip[0] + 6):
        leg_m = p.tapered([(lx, hip[1]), (lx, 148)], 8.5, 8)
        part(p, leg_m, lower_sh, mix(lower_sh, rgb("000000"), 0.3), ink=1.0)
        shoe = p.poly(smooth_closed([(lx - 6, 146), (lx + 6, 145), (lx + 10, 150), (lx + 9, 154), (lx - 6, 154)], 6, 0.6))
        part(p, shoe, rgb("7a4a30"), rgb("54301f"), rgb("a8704a"), sd=(1, 1.4))

    # --- body: a tunic or robe flaring into a skirt
    if style == "elder":
        robe = p.poly(smooth_closed([(hip[0] - 12, sy - 4), (hip[0] + 13, sy - 4), (hip[0] + 18, hip[1] + 22),
                                     (hip[0] - 18, hip[1] + 22)], 8, 0.7))
        part(p, robe, top, top_sh, top_hi, sd=(3, 1.5))
        sash = p.poly([(hip[0] - 15, hip[1] - 4), (hip[0] + 16, hip[1] - 5), (hip[0] + 16.5, hip[1] + 1), (hip[0] - 15, hip[1] + 2)]) * robe
        part(p, sash, *c["cloak"], ink=0.9, sd=(0, 1.2))
        p.fill(p.tapered([(hip[0] + 4, sy), (hip[0] + 5, hip[1] + 20)], 1.6, 1.6) * robe, rgb("f4cf62"))
    else:
        tunic = p.poly(smooth_closed([(hip[0] - 11, sy - 4), (hip[0] + 12, sy - 4), (hip[0] + 15, hip[1] - 2),
                                      (hip[0] + 19, hip[1] + 14), (hip[0] - 18, hip[1] + 14), (hip[0] - 14, hip[1] - 2)], 8, 0.7))
        part(p, tunic, top, top_sh, top_hi, sd=(3, 1.5))
        skirt = p.poly([(hip[0] - 18, hip[1] + 2), (hip[0] + 19, hip[1] + 2), (hip[0] + 20, hip[1] + 15), (hip[0] - 19, hip[1] + 15)]) * tunic
        part(p, skirt, lower, lower_sh, lower_hi, ink=1.0, sd=(2, 1))
        if "apron" in c:
            apron = p.poly(smooth_closed([(hip[0] - 6, sy + 6), (hip[0] + 13, sy + 6), (hip[0] + 15, hip[1] + 15),
                                          (hip[0] - 8, hip[1] + 15)], 6, 0.5))
            part(p, apron, *c["apron"], ink=1.0, sd=(2, 1))
            pocket = p.poly([(hip[0] - 2, hip[1] - 2), (hip[0] + 10, hip[1] - 2), (hip[0] + 10, hip[1] + 7), (hip[0] - 2, hip[1] + 7)])
            part(p, pocket, *c["apron"], ink=0.9, sd=(1, 1))
            for vx, col in ((hip[0] + 1.5, rgb("ff6a6a")), (hip[0] + 6.5, rgb("6ab0ff"))):
                vial = p.poly(smooth_closed([(vx - 1.8, hip[1] - 7), (vx + 1.8, hip[1] - 7), (vx + 2.2, hip[1] - 1), (vx - 2.2, hip[1] - 1)], 4, 0.4))
                part(p, vial, col, mix(col, rgb("000000"), 0.35), rgb("ffffff"), ink=0.8, sd=(0.8, 0.8))
        if style == "braids":
            strap = p.tapered([(hip[0] - 10, sy - 4), (hip[0] + 14, hip[1] - 2)], 3.6, 3.6)
            part(p, strap, rgb("7a4a30"), rgb("54301f"), ink=0.9, sd=(0.6, 0.6))
            bag = p.poly(smooth_closed([(hip[0] + 8, hip[1] - 8), (hip[0] + 22, hip[1] - 8), (hip[0] + 22, hip[1] + 6),
                                        (hip[0] + 8, hip[1] + 6)], 5, 0.5))
            part(p, bag, rgb("a8704a"), rgb("6a4228"), rgb("d8a070"), sd=(1.6, 1.6))
            p.fill(p.tapered([(hip[0] + 8, hip[1] - 3), (hip[0] + 22, hip[1] - 3)], 1.4, 1.4), rgb("54301f"))

    # --- arms: hands clasped in front (or holding a staff)
    for ax, back in ((hip[0] - 9, True), (hip[0] + 9, False)):
        sleeve = p.tapered([(ax, sy + 2), (ax + (6 if not back else 4), sy + 20)], 8, 7)
        part(p, sleeve, top_sh if back else top, mix(top_sh, rgb("000000"), 0.2) if back else top_sh, ink=1.0, sd=(1.4, 1.4))
        hand = p.ellipse(ax + (6 if not back else 4), sy + 23, 4.2, 4.2)
        part(p, hand, skin, skin_sh, skin_hi, ink=1.0, sd=(1, 1))
    # --- head
    face = p.poly(smooth_closed([(hx - 18, hy - 10), (hx - 6, hy - 22), (hx + 14, hy - 20), (hx + 27, hy - 4), (hx + 26, hy + 12),
                                 (hx + 16, hy + 24), (hx + 6, hy + 27), (hx - 6, hy + 23), (hx - 16, hy + 12)], 10))
    if style == "scarf":
        bun = p.ellipse(hx - 20, hy - 18, 10, 9)
        part(p, bun, hair, hair_sh, hair_hi, sd=(1.6, 1.6))
    part(p, face, skin, skin_sh, skin_hi, sd=(-2.4, 2.2), hd=(2, -1.5))
    ear = p.ellipse(hx - 10, hy + 6, 4.4, 6.2, 10)
    part(p, ear, skin, skin_sh, ink=1.0, sd=(1.2, 1.2))

    if style == "scarf":
        hairm = p.poly(smooth_closed([(hx - 24, hy + 14), (hx - 28, hy - 6), (hx - 18, hy - 22), (hx + 2, hy - 26), (hx + 22, hy - 20),
                                      (hx + 29, hy - 4), (hx + 22, hy - 6), (hx + 12, hy - 2), (hx + 2, hy - 6), (hx - 10, hy + 2),
                                      (hx - 16, hy + 14)], 6, 0.5))
        part(p, hairm, hair, hair_sh, hair_hi, ink=1.1, sd=(1.4, 2.4), hd=(-1.4, -1.8))
        scarf_m = p.poly(smooth_closed([(hx - 26, hy - 8), (hx - 18, hy - 30), (hx + 6, hy - 38), (hx + 26, hy - 26),
                                        (hx + 30, hy - 12), (hx + 16, hy - 18), (hx - 4, hy - 20), (hx - 20, hy - 6)], 8, 0.6))
        part(p, scarf_m, *c["scarf"], sd=(1.6, 2.4))
        for k in range(3):
            p.fill(p.ellipse(hx - 8 + k * 11, hy - 27 + abs(k - 1) * 2, 2.0, 2.0) * scarf_m, rgb("f4cf62"))
        knot = p.tapered(bezier((hx - 24, hy - 12), (hx - 32, hy - 10), (hx - 36, hy - 2), (hx - 38, hy + 6), 8), 6, 3)
        part(p, knot, *c["scarf"], ink=1.0, sd=(1, 1))
    elif style == "elder":
        crown = p.poly(smooth_closed([(hx - 18, hy - 8), (hx - 10, hy - 22), (hx + 8, hy - 24), (hx + 24, hy - 12), (hx + 26, hy - 6),
                                      (hx - 16, hy - 6)], 8, 0.6)) * face
        p.fill(crown, skin_hi, 0.6)
        for side in ((hx - 18, hy - 4, hx - 26, hy + 10), (hx + 24, hy - 4, hx + 28, hy + 6)):
            tuft = p.tapered(bezier((side[0], side[1]), (side[0] - 4, side[1] + 4), (side[2], side[3] - 4), (side[2], side[3]), 8), 7, 2)
            part(p, tuft, hair, hair_sh, hair_hi, ink=1.0, sd=(1, 1))
        brows = [(hx + 3, hy - 2), (hx + 18, hy - 2)]
        for bx, by in brows:
            p.fill(p.tapered([(bx - 5, by), (bx + 5, by + 1)], 3.2, 2.4), hair)
            p.ink(p.tapered([(bx - 5, by), (bx + 5, by + 1)], 3.2, 2.4), INK, 0.6)
    elif style == "braids":
        hairm = p.poly(smooth_closed([(hx - 24, hy + 14), (hx - 28, hy - 6), (hx - 18, hy - 22), (hx + 2, hy - 26), (hx + 22, hy - 20),
                                      (hx + 30, hy - 2), (hx + 24, hy - 6), (hx + 20, hy + 2), (hx + 14, hy - 6), (hx + 6, hy),
                                      (hx, hy - 8), (hx - 8, hy + 2), (hx - 14, hy + 14)], 6, 0.5))
        part(p, hairm, hair, hair_sh, hair_hi, ink=1.1, sd=(1.4, 2.4), hd=(-1.4, -1.8))
        cap = p.poly(smooth_closed([(hx - 22, hy - 12), (hx - 14, hy - 30), (hx + 6, hy - 36), (hx + 24, hy - 26), (hx + 28, hy - 14),
                                    (hx - 20, hy - 10)], 8, 0.6))
        part(p, cap, *c["cap"], sd=(1.6, 2.4))
        brim = p.poly(smooth_closed([(hx + 12, hy - 16), (hx + 38, hy - 14), (hx + 40, hy - 9), (hx + 14, hy - 10)], 6, 0.5))
        part(p, brim, c["cap"][1], mix(c["cap"][1], rgb("000000"), 0.3), ink=1.0, sd=(0.8, 1.2))
        kite = p.poly([(hx - 2, hy - 30), (hx + 3, hy - 26), (hx - 2, hy - 18), (hx - 7, hy - 26)]) * cap
        part(p, kite, rgb("ffb238"), rgb("d97a1c"), ink=0.8, sd=(0.6, 0.6))

    if c.get("masks"):  # a carved white mask pushed up on the head, and one hanging from the apron
        for mx, my, w, h in ((hx - 4, hy - 34, 15, 11), (hip[0] + 12, hip[1] + 8, 10, 12)):
            mask = p.poly(smooth_closed([(mx - w, my - h * 0.2), (mx - w * 0.5, my - h), (mx + w * 0.6, my - h * 0.9),
                                         (mx + w, my - h * 0.1), (mx + w * 0.5, my + h * 0.9), (mx - w * 0.6, my + h * 0.8)], 6, 0.5))
            part(p, mask, rgb("f4f0e6"), rgb("c8c0b0"), rgb("ffffff"), ink=1.1, sd=(1.2, 1.6))
            for sx in (-0.45, 0.45):
                p.fill(p.tapered([(mx + w * sx - w * 0.22, my - h * 0.1), (mx + w * sx + w * 0.22, my - h * 0.25)], 2.6, 2.0) * mask,
                       rgb("2a1c34"))
            gem = p.poly([(mx, my + h * 0.05), (mx + w * 0.18, my + h * 0.35), (mx, my + h * 0.7), (mx - w * 0.18, my + h * 0.35)])
            p.fill(gem * mask, rgb("b0283a"))
        tool = p.tapered([(hip[0] - 14, hip[1] + 2), (hip[0] - 18, hip[1] + 22)], 2.6, 2.0)  # a carving knife in the apron
        part(p, tool, rgb("c8ccd8"), rgb("7a8090"), ink=0.9, sd=(0.6, 0.6))
    closed = phase == 3
    for ex, scale in ((hx + 3, 0.84), (hx + 18, 1.0)):
        eye(p, ex, hy + 7 + (2 if style == "elder" else 0), scale * (0.85 if style == "elder" else 1.0), c["iris"], closed)
    p.fill(p.ellipse(hx + 1, hy + 15, 3.4, 2.0), BLUSH)
    p.fill(p.ellipse(hx + 21, hy + 15, 3.0, 1.8), BLUSH)
    if style == "elder":
        beard = p.poly(smooth_closed([(hx - 4, hy + 12), (hx + 8, hy + 18), (hx + 26, hy + 10), (hx + 22, hy + 30),
                                      (hx + 12, hy + 46), (hx + 4, hy + 32), (hx - 6, hy + 24)], 8, 0.6))
        part(p, beard, hair, hair_sh, hair_hi, ink=1.1, sd=(1.4, 2.4))
        for k in range(3):
            p.fill(p.tapered(bezier((hx + 4 + k * 6, hy + 20), (hx + 5 + k * 6, hy + 28), (hx + 8 + k * 4, hy + 34),
                                    (hx + 10 + k * 2, hy + 40), 8), 1.2, 0.4) * beard, hair_sh)
        stache = p.tapered(bezier((hx + 4, hy + 18), (hx + 10, hy + 14), (hx + 18, hy + 14), (hx + 25, hy + 19), 10), 3, 3)
        part(p, stache, hair, hair_sh, ink=0.9, sd=(0.6, 1))
    else:
        p.fill(p.tapered(bezier((hx + 9, hy + 18), (hx + 11, hy + 20.5), (hx + 14, hy + 20.5), (hx + 16, hy + 17.6), 8), 1.1, 0.9),
               rgb("7a3a3a"))
    if style == "elder":
        sx = hip[0] + 24
        staff = p.tapered([(sx, sy - 34), (sx + 2, 152)], 4.2, 3.6)
        part(p, staff, rgb("a8704a"), rgb("6a4228"), rgb("d8a070"), ink=1.0, sd=(1, 0))
        gem = p.poly(smooth_closed([(sx - 1, sy - 44), (sx + 6, sy - 34), (sx - 1, sy - 24), (sx - 8, sy - 34)], 5, 0.4))
        p.glow(gem, rgb("9ff0ff", 0.8), 4)
        part(p, gem, rgb("7fe0f0"), rgb("2f8f95"), rgb("ffffff"), ink=1.0, sd=(1.4, 1.4))
        p.fill(p.ellipse(sx + 1, sy + 21, 4.6, 4.6), skin)
        p.ink(p.ellipse(sx + 1, sy + 21, 4.6, 4.6), INK, 1.0)
    p.outline(OUTLINE, 2.2)
    return p


def mirror(phase: int) -> Paint:
    """A tall oval mirror on a carved stand; a gleam slides across the glass."""
    p = Paint(FW, FH)
    wood, wood_sh, wood_hi = rgb("b07a4a"), rgb("6e4428"), rgb("e0b080")
    brass, brass_sh = rgb("f4cf62"), rgb("b98a2c")
    cx, cy = 64.0, 74.0
    for x0, x1 in ((40, 30), (88, 98)):  # splayed feet
        leg = p.tapered([(x0, 118), (x1, 156)], 6.5, 5.0)
        part(p, leg, wood, wood_sh, wood_hi, ink=1.0, sd=(1.4, 0))
    post = p.tapered([(cx, 112), (cx, 154)], 7.0, 8.5)
    part(p, post, wood, wood_sh, wood_hi, ink=1.0, sd=(1.6, 0))
    frame = p.ellipse(cx, cy, 34, 46)
    part(p, frame, wood, wood_sh, wood_hi, sd=(2.4, 2.4), hd=(-1.8, -1.8))
    rim = np.clip(p.ellipse(cx, cy, 29.5, 41.5) - p.ellipse(cx, cy, 27, 39), 0, 1)
    p.fill(rim, brass)
    p.ink(rim, brass_sh, 0.6)
    glass = p.ellipse(cx, cy, 27, 39)
    p.fill(glass, p.linear((0, cy - 39), (0, cy + 39), rgb("d8f2ff"), rgb("7fb4d8")))
    p.shade_edge(glass, 3, 3, rgb("5a86b0"), 0.8)
    t = phase / 4.0
    for offset, width, alpha in ((0.0, 7.0, 0.75), (13.0, 3.0, 0.55)):
        gx = cx - 40 + t * 80 + offset
        gleam = p.tapered([(gx - 10, cy + 34), (gx + 14, cy - 34)], width, width) * glass
        p.fill(gleam, rgb("ffffff"), alpha)
    p.ink(glass, INK, 1.0)
    crest = p.poly(smooth_closed([(cx - 12, cy - 44), (cx, cy - 58), (cx + 12, cy - 44), (cx, cy - 40)], 6, 0.5))
    part(p, crest, brass, brass_sh, rgb("fff3c0"), ink=1.0, sd=(1.2, 1.2))
    gem = p.ellipse(cx, cy - 47, 3.6, 3.6)
    p.glow(gem, rgb("9ff0ff", 0.7), 3)
    part(p, gem, rgb("7fe0f0"), rgb("2f8f95"), rgb("ffffff"), ink=0.8, sd=(1, 1))
    p.outline(OUTLINE, 2.2)
    return p


if __name__ == "__main__":
    if "mirror" in sys.argv[1:] or len(sys.argv) == 1:
        write_sheet("npc_mirror", [mirror(k).result() for k in range(4)], 4,
                    {"idle": {"frames": [0, 1, 2, 3, 3, 3, 3, 3], "fps": 6, "loop": True}})
    names = [n for n in sys.argv[1:] if n in NPCS] or ([] if sys.argv[1:] == ["mirror"] else list(NPCS))
    for name in names:
        frames = [villager(name, k).result() for k in range(4)]
        write_sheet(f"npc_{name}", frames, 4, {"idle": {"frames": [0, 1, 2, 1, 0, 0, 1, 2, 1, 3], "fps": 4, "loop": True}})
