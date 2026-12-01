#!/usr/bin/env python3
"""Paint gfx/src/sprite/GFX_BC.png: the lantern guard (14 blocks, contract = docs/gfx/art_map.md section 5).

Index meaning (calm, OBJ row 4; alert OBJ row 6 recolours the same indices amber, Hush_PalAlert):
  1 outline, dark side (hue-tinted dark steel / dark brown-amber when alert)   2 slate: brim, pauldrons, boots, shade side
  3 deep: visor slot, belt, legs AND the lit-side outline   4 steel: helmet dome, tunic   5 amber: lantern glass, badge, buckle
  6 pale highlight (upper-left glints, lantern glint)   7 never used (violet in the alert row)
Outlines are selective (cast_common.sel_outline): no flat black stroke.
Run:  .venv/bin/python tools/art/cast_guard.py [--preview out.png]
"""
from __future__ import annotations

import sys

from cast_common import Sheet, check, pad, render_preview, sel_outline
import cast_pal

# A1 restyle (16-bit chibi, light from the upper left): blocks hold FILL pixels only; sel_outline() adds the selective outline
# (idx 3 deep steel on the lit upper/left edges, idx 1 dark steel-blue on the lower/right edges, open where a highlight is the edge).
# Fill indices: 2 slate (helmet brim, pauldrons, shade side), 3 deep (visor slot, belt, legs), 4 steel (helmet dome, tunic),
# 5 amber (badge, buckle, lantern glass), 6 pale highlight (upper-left glints, lantern glint).
HEAD_DOWN = [
    "................",
    "......4444......",
    "....44664442....",
    "...4466444422...",
    "..446444444422..",
    "..444445544222..",
    "..444445544222..",
    ".26444444444222.",
    ".22222222222222.",
    "..333333333333..",
    "..333333333333..",
    "..244444444422..",
    "...2444444422...",
    "....22222222....",
    "................",
    "................",
]
HEAD_UP = [
    "................",
    "......4444......",
    "....44664442....",
    "...4466444422...",
    "..446444444422..",
    "..444444444222..",
    "..444444444222..",
    ".26444444444222.",
    ".22222222222222.",
    "..244444444422..",
    "..244444444222..",
    "..224444442222..",
    "...2222222222...",
    "....22222222....",
    "................",
    "................",
]
# profile, facing LEFT: brim juts forward (left), visor slot in front, neck guard at the back
HEAD_SIDE = [
    "................",
    ".......4444.....",
    ".....44664442...",
    "....4466444422..",
    "...446444444422.",
    "...544444444422.",
    "...444444444222.",
    ".26444444444222.",
    ".22222222222222.",
    "..33333332444 2.".replace(" ", "2"),
    "..3333333244422.",
    "...244442244422.",
    "....2444422222..",
    ".....2222222....",
    "................",
    "................",
]
HEAD_SLEEP = [
    "................",
    "................",
    "................",
    "......4444......",
    "....44664442....",
    "...4466444422...",
    "..446444455422..",
    "..444444455222..",
    ".26444444444222.",
    ".22222222222222.",
    "..333333333333..",
    "..244444444422..",
    "...2444444422...",
    "....22222222....",
    "................",
    "................",
]


def _body_front(buckle: bool, legs: str) -> list[str]:
    belt = ".42333553333324." if buckle else ".42333333333324."
    top = [
        "................",
        "................",
        "................",
        "....22222222....",
        "..226444444222..",
        ".22644444444222.",
        ".24644444444422.",
        ".24644444444422.",
        ".24644444444422.",
        belt,
        "..262222222222..",
        "..222222222222..",
    ]
    return top + {
        "A": ["...333...333....", "...333...333....", "..2222...2222...", "................"],
        "B": ["...333...333....", "...333...2222...", "..2222..........", "................"],
    }[legs]


BODY_DOWN_A = _body_front(True, "A")
BODY_DOWN_B = _body_front(True, "B")
BODY_UP_A = _body_front(False, "A")
BODY_UP_B = _body_front(False, "B")


def _body_side(legs: str) -> list[str]:
    top = [
        "................",
        "................",
        "................",
        ".....222222.....",
        "....26444422....",
        "...2644444422...",
        "...2644444442...",
        "...2464444442...",
        "...4464444442...",
        "...4335533332...",
        "....26222222....",
        "....22222222....",
    ]
    return top + {
        "A": [".....333.333....", ".....333.333....", "....2222.2222...", "................"],
        "B": ["....333...333...", "...333.....333..", "..2222.....2222.", "................"],
        "C": [".....333333.....", "....333..333....", "...2222...2222..", "................"],
    }[legs]


BODY_SIDE_A = _body_side("A")
BODY_SIDE_B = _body_side("B")
BODY_SIDE_C = _body_side("C")
BODY_SLEEP = [
    "................",
    "................",
    "................",
    "................",
    ".....222222.....",
    "...2264444422...",
    "..226444444422..",
    "..264444444442..",
    ".26444444444442.",
    ".24444444444422.",
    ".22333553333322.",
    ".22222222222222.",
    "..222222222222..",
    "..333......333..",
    ".2222......2222.",
    "................",
]
LANTERN_0 = [
    "........",
    "...33...",
    ".222222.",
    ".265552.",
    ".255552.",
    ".255552.",
    ".222222.",
    "........",
]
LANTERN_1 = [
    "........",
    "...33...",
    ".222222.",
    ".256552.",
    ".266552.",
    ".255552.",
    ".222222.",
    "........",
]
BLOCKS = {
    (0, 0): (HEAD_DOWN, 16, 16), (16, 0): (HEAD_UP, 16, 16), (32, 0): (HEAD_SIDE, 16, 16), (48, 0): (HEAD_SLEEP, 16, 16),
    (64, 0): (BODY_DOWN_A, 16, 16), (80, 0): (BODY_DOWN_B, 16, 16), (96, 0): (BODY_UP_A, 16, 16), (112, 0): (BODY_UP_B, 16, 16),
    (0, 16): (BODY_SIDE_A, 16, 16), (16, 16): (BODY_SIDE_B, 16, 16), (32, 16): (BODY_SIDE_C, 16, 16), (48, 16): (BODY_SLEEP, 16, 16),
    (64, 16): (LANTERN_0, 8, 8), (72, 16): (LANTERN_1, 8, 8),
}


def paint(sheet: Sheet):
    sheet.set_palette(cast_pal.GUARD)
    sheet.clear(0, 0, sheet.w, sheet.h)
    for (x, y), (rows, w, h) in BLOCKS.items():
        rows = check(pad(rows, w, h), w, h, f"{x},{y}")
        sheet.put(x, y, sel_outline(rows, lit="3", dark="1", open_on="6"))


if __name__ == "__main__":
    s = Sheet("sprite/GFX_BC.png")
    paint(s)
    s.save()
    if "--preview" in sys.argv:
        out = sys.argv[sys.argv.index("--preview") + 1]
        from PIL import Image
        a = render_preview(s, (0, 0, 128, 32), cast_pal.GUARD, 6)
        b = render_preview(s, (0, 0, 128, 32), cast_pal.ALERT[:6] + ["A878F0"], 6)
        m = Image.new("RGB", (a.width, a.height * 2 + 6), (0, 0, 0))
        m.paste(a, (0, 0)); m.paste(b, (0, a.height + 6)); m.save(out)
        print("preview", out)
