#!/usr/bin/env python3
"""Paint the poses of gfx/src/player/LINK.png that the game really draws (block lists = docs/gfx/art_map.md section 8).

Link = the shadow thief (A1 restyle): near-black indigo hooded cloak, a void where the face is with two faint violet glints,
violet rim light from the upper left, selective hue-tinted outlines (OBJ row 7, 4bpp indices 1-15; hex digits a-f = 10-15; see LINK_PAL).
Side view is drawn facing RIGHT (left = H flip by the game).  Same pixels for every pose of a facing; only the legs change.
Run:  .venv/bin/python tools/art/cast_link.py [--preview out.png]
"""
from __future__ import annotations

import sys

from cast_common import Sheet, sel_outline, snap

# A1 restyle: a dark hooded thief that sits at the dark end of the value scale, lit only by a violet rim from the upper left.
#   1 outline, dark side (indigo-black)   2 deep shade + lit-side outline   3 cloak base   4 cloak light   5 violet rim (highlight)
#   6 faint eye glint (violet-white)   7 boots   8 sash   9 sash shade   a hood void (near-black: the only true black)
#   b violet mid  c violet bright  d face hollow  e pale violet  f near white  (b-f: hand of the side slash, spare)
LINK_PAL = [snap(h) for h in ("0C0818", "1C1438", "2E2458", "463A86", "7A5CC8", "C0A8F8", "140E28",
                              "4A3488", "2C2060", "0A0814", "5A48A0", "9C80E8", "06040C", "C8B8F8", "E8E0FF")]

# Fill pixels only; sel_outline() adds the outline (idx 2 on the lit upper/left edges, idx 1 elsewhere, open on the rim idx 5).
HEAD_DOWN = [
    "................",
    "......3333......",
    "....35544333....",
    "...3544433332...",
    "..354443333322..",
    "..5443aaaaa3322.",
    "..543aaaaaaa322.",
    "..43aa6aa6aa322.",
    "..43aaaaaaaa322.",
    "..443aaaaaa3222.",
    "...443333332222.",
    "....33333332....",
]
HEAD_UP = [
    "................",
    "......3333......",
    "....35544333....",
    "...3544433332...",
    "..354443333322..",
    "..544433333322..",
    "..544333333222..",
    "..443333333222..",
    "..443333332222..",
    "..443333332222..",
    "...43333322222..",
    "....33322222....",
]
HEAD_SIDE = [   # facing right: hood opening (void + one glint) at the front, hood point droops back
    "................",
    "......33333.....",
    "....355443333...",
    "...35444333333..",
    "..3544433333aa..",
    "..544433333aaaa.",
    ".2544333333aa6a.",
    ".2443333333aaaa.",
    "..443333333aaa..",
    "..4433333333322.",
    "...44333333222..",
    "....333332222...",
]


def pad16(rows):
    rows = [r.ljust(16, ".") for r in rows]
    return rows + ["." * 16] * (16 - len(rows))


def ol(rows):
    return sel_outline(pad16(rows), lit="2", dark="1", open_on="5")


LEGS_FRONT = {
    "stand": ["....77....77....", "....77....77...."],
    "stepL": ["....77....77....", "....77.........."],
    "stepR": ["....77....77....", "..........77...."],
    "mid":   ["....77....77....", "................"],
}


def cloak_front(walk: str, tail: bool):
    """Body facing down (tail=True: front fold) / up (tail=False). walk = stand | stepL | stepR | mid."""
    f = "2" if tail else "3"
    rows = [
        "................",
        "................",
        "................",
        "....43333332....",
        "...5443333322...",
        "..554433333222..",
        "..544333333222..",
        f"..54433{f}333222..",
        f"..44333{f}333222..",
        "..489888888892..",
        f"..44333{f}333222..",
        f"..43333{f}333222..",
        "...3332222222...",
    ]
    return ol(rows + LEGS_FRONT[walk])


def cloak_side(walk: str):
    """Body facing right: rim light on the back (upper left), sash at the waist."""
    rows = [
        "................",
        "................",
        "................",
        ".....433332.....",
        "....54433332....",
        "...5443333322...",
        "...5433333322...",
        "...4433332222...",
        "...4433332222...",
        "...4888888892...",
        "...4433333222...",
        "...4333333222...",
        "....33322222....",
    ]
    legs = {
        "stand": [".....77..77.....", ".....77..77....."],
        "stepL": ["....77....77....", "...77......77..."],
        "stepR": [".....77..77.....", "....77....77...."],
        "mid":   [".....77..77.....", "......7777......"],
    }[walk]
    return ol(rows + legs)


def block_sets():
    """(col,row) -> rows.  Heads: down/up/side; bodies by facing and walk phase."""
    B = {}
    for c in ((2, 0), (0, 10), (6, 0), (8, 0), (0, 40)):
        B[c] = ol(HEAD_DOWN)
    for c in ((4, 0), (2, 10), (4, 40)):
        B[c] = ol(HEAD_UP)
    for c in ((0, 0), (6, 20), (8, 20), (2, 40)):
        B[c] = ol(HEAD_SIDE)
    # down bodies
    B[(6, 2)] = cloak_front("stand", True)
    for c, ph in (((8, 2), "stepL"), ((10, 2), "mid"), ((10, 36), "stepL"), ((12, 36), "mid"),
                  ((10, 46), "stepL"), ((12, 46), "mid"), ((14, 46), "stepR"), ((0, 11), "stand"),
                  ((12, 4), "stand"), ((0, 6), "stand"), ((0, 54), "stand"), ((6, 22), "stand"), ((0, 24), "stand"),
                  ((8, 30), "stand")):
        B[c] = cloak_front(ph, True)
    # up bodies
    B[(2, 4)] = cloak_front("stand", False)
    ups = ["stepL", "mid", "stepR", "mid", "stepL", "mid", "stepR", "mid"]
    for c, ph in zip(((12, 2), (0, 4), (14, 36), (6, 38), (14, 38), (8, 38), (10, 38), (12, 38)), ups):
        B[c] = cloak_front(ph, False)
    for c, ph in (((6, 24), "stand"), ((8, 24), "mid"), ((10, 24), "stepL"), ((2, 11), "stand"), ((2, 6), "stand"),
                  ((4, 6), "stand"), ((2, 54), "stand"), ((8, 22), "stand"), ((10, 30), "stand")):
        B[c] = cloak_front(ph, False)
    # side bodies
    B[(0, 2)] = cloak_side("stand")
    for c, ph in (((2, 2), "stepL"), ((4, 2), "stepR"), ((14, 32), "mid"), ((8, 36), "stepL"), ((12, 34), "stepR"),
                  ((14, 34), "mid"), ((6, 36), "stepL"), ((4, 46), "stepL"), ((6, 46), "mid"), ((8, 46), "stepR"),
                  ((4, 4), "stand"), ((6, 4), "stand"), ((8, 4), "stand"), ((14, 52), "stand"), ((10, 4), "stand"),
                  ((12, 24), "stand"), ((12, 30), "stand")):
        B[c] = cloak_side(ph)
    return B


FIST = ["........", "..1111..", ".1eeee1.", ".1ebbe1.", ".1ebbe1.", ".1eeee1.", "..1111..", "........"]


def paint(s: Sheet):
    s.set_palette(LINK_PAL)
    s.put(12 * 8, 51 * 8, FIST)            # the 8x8 hand of the side sword slash (art_map section 8.2)
    for (c, r), rows in block_sets().items():
        assert all(len(x) == 16 for x in rows) and len(rows) == 16, (c, r, [len(x) for x in rows], len(rows))
        s.put(c * 8, r * 8, rows)


if __name__ == "__main__":
    s = Sheet("player/LINK.png")
    paint(s)
    s.save()
    print("link painted:", len(block_sets()), "blocks")
    if "--preview" in sys.argv:
        out = sys.argv[sys.argv.index("--preview") + 1]
        B = block_sets()
        from PIL import Image
        names = [(2, 0), (4, 0), (0, 0), (6, 2), (8, 2), (10, 2), (2, 4), (12, 2), (0, 2), (2, 2), (4, 2)]
        z = 6
        M = Image.new("RGB", (16 * z * len(names), 16 * z * 1), (52, 52, 62))
        for i, k in enumerate(names):
            tmp = Image.new("P", (16, 16)); tmp.putpalette(s.im.getpalette())
            for y in range(16):
                for x in range(16):
                    tmp.putpixel((x, y), s.px[k[0] * 8 + x, k[1] * 8 + y])
            tmp.save("/tmp/opencode/art/_t.png", transparency=0)
            rgba = Image.open("/tmp/opencode/art/_t.png").convert("RGBA").resize((16 * z, 16 * z), Image.NEAREST)
            M.paste(rgba, (i * 16 * z, 0), rgba)
        M.save(out); print(out)
