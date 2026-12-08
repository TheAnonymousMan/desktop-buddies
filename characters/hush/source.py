"""Hush's sprites: a stern little owl librarian. Round gold glasses, ear
tufts, a sage cardigan over a cream chest. She flies, so she has wing-flap
frames instead of climbing ones.

Rebuild sprites.json after editing:
    python tools/bake_sprites.py hush
"""
from buddyart import *

ART = 2

HUSH_COLORS = {
    "k": "#2e2018",  # outline
    "b": "#8b6b4e",  # feathers
    "B": "#6e533b",  # feather shadow
    "L": "#a8876a",  # feather light
    "f": "#f1e4cf",  # face disc
    "F": "#dccab0",  # face shadow
    "y": "#f0a93b",  # beak / feet
    "c": "#6f8a5b",  # cardigan (sage)
    "C": "#566d45",  # cardigan shadow
    "w": "#efe3c8",  # chest
    "W": "#d8c8a8",  # chest shadow
    "v": "#a8876a",  # chest feather marks
    "o": "#e8d8b0",  # cardigan buttons
    "g": "#c9a24a",  # gold glasses
    "e": "#f2b33d",  # amber eyes
    "x": "#ffffff",  # eye shine / lens glint
    "t": "#ffffff",  # teacup
    "T": "#b0703a",  # tea
}
HUSH_RAMP = {"b": ("B", "L"), "f": ("F", None), "c": ("C", None), "w": ("W", None)}

W = 22          # normal-size width: room either side for her wings
BODY = [
    "..k.........k...",       # ear tufts
    "..kk.......kk...",
    "..kbk.....kbk...",
    "..kbbkkkkkbbk...",
    ".kbbbbbbbbbbbk..",
    ".kbffffbbffffbk.",       # face discs
    "kbffffffffffffbk",
    "kbffffffffffffbk",
    "kbbfffbyybfffbbk",       # beak
    "kbbbbbbyybbbbbbk",
    "kccowwwwwwwwocck",       # cardigan over her chest
    "kcccwwvwwvwwccck",
    "kccowwwwwwwwocck",
    ".kccwwvwwvwwcck.",
    ".kcccwwwwwwccck.",
    "..kkkkkkkkkkkk..",
]
FEET_A = ["....kyk..kyk....", "....kkk..kkk...."]
FEET_B = ["...kyk....kyk...", "...kkk....kkk..."]
FEET_TUCK = ["................", "................"]

# Wings, painted over the left edge (and mirrored onto the right): {row: piece}
WINGS = {
    "up":   {3: "kk...", 4: "kbk..", 5: "kbbk.", 6: ".kbbk", 7: "..kbk"},
    "down": {9: "..kbk", 10: ".kbbk", 11: "kbbk.", 12: "kbk..", 13: "kk..."},
    "out":  {8: "kkkkk", 9: "kbbbk", 10: ".kkkk"},
}

# Faces: 20 x 8 double-detail patches over her eyes ('.' keeps the face disc)
_F = ".g.....g....g.....g."
FACES = {
    "open":  ["..ggggg......ggggg..", _F,
              "g.eeeee.gggg.eeeee.g",
              "g.exkke.g..g.exkke.g",
              "g.eekke.g..g.eekke.g",
              "g.eeeee.g..g.eeeee.g", _F,
              "..ggggg......ggggg.."],
    "blink": ["..ggggg......ggggg..", _F,
              "g.......gggg.......g",
              "g.......g..g.......g",
              "g.kkkkk.g..g.kkkkk.g",
              "g.......g..g.......g", _F,
              "..ggggg......ggggg.."],
    "stern": [".kgggggk...kgggggk..",       # brows down, lids half shut
              ".gkk...g....g...kkg.",
              "g.bbbbb.gggg.bbbbb.g",
              "g.ekkee.g..g.ekkee.g",
              "g.eeeee.g..g.eeeee.g",
              "g.......g..g.......g", _F,
              "..ggggg......ggggg.."],
    "left":  [".kgggggk...kgggggk..",       # stern, looking one way...
              ".gkk...g....g...kkg.",
              "g.bbbbb.gggg.bbbbb.g",
              "g.kkeee.g..g.kkeee.g",
              "g.eeeee.g..g.eeeee.g",
              "g.......g..g.......g", _F,
              "..ggggg......ggggg.."],
    "right": [".kgggggk...kgggggk..",       # ...then the other: a head shake
              ".gkk...g....g...kkg.",
              "g.bbbbb.gggg.bbbbb.g",
              "g.eeekk.g..g.eeekk.g",
              "g.eeeee.g..g.eeeee.g",
              "g.......g..g.......g", _F,
              "..ggggg......ggggg.."],
    "happy": ["..ggggg......ggggg..", _F,
              "g.......gggg.......g",
              "g..kkk..g..g..kkk..g",
              "g.k...k.g..g.k...k.g",
              "g.......g..g.......g", _F,
              "..ggggg......ggggg.."],
    "glint": ["..ggggg......ggggg..",       # the glasses catch the light
              ".gx....g....gx....g.",
              "g.xeeee.gggg.xeeee.g",
              "g.exkke.g..g.exkke.g",
              "g.eekke.g..g.eekke.g",
              "g.eeeee.g..g.eeeee.g", _F,
              "..ggggg......ggggg.."],
}
SHH_WING = [".kk.", "kbbk", "kbbk", "kbbk", "kbk.", "kbk.", "kbk.", ".k.."]   # held to her beak


def hush_lo(feet=FEET_A, wings=None, sit=False):
    body = BODY[:-1] + ([".kcccwwwwwwccck.", "..kkkkkkkkkkkk.."] if sit else [BODY[-1]])
    rows = (["", ""] if sit else []) + body + ([] if sit else feet)
    rows = [("..." + r).ljust(W, ".") for r in rows]
    if wings:
        dy = 2 if sit else 0
        for i, piece in WINGS[wings].items():
            r = rows[i + dy]
            left = "".join(p if p != "." else o for p, o in zip(piece, r))
            r = left + r[len(piece):]
            right = piece[::-1]
            r = r[:W - len(right)] + "".join(p if p != "." else o
                                             for p, o in zip(right, r[W - len(right):]))
            rows[i + dy] = r
    return rows


def hush(face="open", feet=FEET_A, wings=None, sit=False, shh=False, dx=0):
    dy = 2 if sit else 0
    rows = detail(hush_lo(feet, wings, sit), HUSH_RAMP, FACES[face], (12 + dx, 9 + 2 * dy))
    if shh:
        rows = stamp(rows, 20, 14 + 2 * dy, SHH_WING)
    return rows


def teacup(level):
    """Tea, 6 levels: drunk from the top."""
    cup = ["kkkkkk..", "kTTTTkkk", "kttttk.k", "kttttkkk", ".kkkk..."]
    if level >= 3:
        cup[1] = "kttttkkk"
    return cup if level < 5 else ["."]


PALETTE = HUSH_COLORS
item = teacup

SPRITES = {
    "stand": hush(),
    "stand_b": hush("glint"),
    "blink": hush("blink"),
    "walk1": hush(feet=FEET_A),
    "walk2": hush(feet=FEET_B),
    "happy": hush("happy"),
    "happy_b": hush("happy", wings="up"),
    "held": hush("open", feet=FEET_TUCK, wings="out"),
    "loaf": hush(sit=True),
    "loaf_blink": hush("blink", sit=True),
    "sleep": hush("blink", sit=True),
    "sleep_b": hush("blink", sit=True),
    # her own moves (behaviours.py)
    "fly1": hush(feet=FEET_TUCK, wings="up"),
    "fly2": hush(feet=FEET_TUCK, wings="down"),
    "stern": hush("stern"),
    "shh": hush("stern", shh=True),
    "tsk1": hush("left", dx=-1),          # shaking her head
    "tsk2": hush("right", dx=1),
    "peck": hush("stern", sit=True),      # bobs down onto the close button
}

EFFECTS = {
    "shh": up2(["kkk.k.k.k.k", "k...k.k.k.k", "kkk.kkk.kkk", "..k.k.k.k.k", "kkk.k.k.k.k"]),
}
