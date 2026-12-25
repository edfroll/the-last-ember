#!/usr/bin/env python3
"""T-051: placeholder skin of Solveig of the Tower of Thorns (resource pack, the mannequin's profile texture last_ember:entity/solveig): a black dress with a
high collar, long black gloves, grey hair down to the shoulders and a plait at the side, a young pale face; the sprites of her things (item models last_ember:thorns/crown and
thorns/bracers, the crown on the head: the equipment asset last_ember:thorns_crown) and the mitten that sticks out of the snow of the trail
(last_ember:thorns/mitten). 64 x 64 player skin layout with slim arms (`model:"slim"` in the profile, tools/build/thorns_dp.py). Deterministic (a hash): tools/check_gen.sh runs it.
  python3 tools/make_solveig_skin.py"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import png
from make_toivo_skin import h, RP

BLACK = [(24, 22, 28), (29, 27, 33), (20, 18, 23), (33, 30, 38)]
FOLD = [(44, 40, 52), (38, 35, 45)]
GLOVE = [(14, 13, 17), (18, 16, 21), (11, 10, 13)]
HAIR = [(168, 168, 172), (154, 154, 160), (182, 182, 186), (142, 142, 148)]
SKIN = [(230, 216, 210), (224, 208, 202), (236, 223, 217)]
SHADE = (206, 186, 182)
EYE = (86, 112, 140)
PUPIL = (44, 54, 72)
BROW = (128, 122, 126)
BLUSH = (228, 196, 190)
LIP = (184, 104, 110)
THORN = [(58, 54, 64), (74, 69, 82), (44, 40, 49), (92, 86, 102)]
TIP = (150, 142, 160)
NO = (0, 0, 0, 0)


def pick(pal, x, y, s): return pal[int(h(x, y, s) * len(pal)) % len(pal)] + (255,)


def skin():
    """the slim layout (arms 3 wide). The loose hair is on the second layer: over the cheeks, down to the shoulders, along the back; the plait hangs at the
    edge of the chest, over the right shoulder. The fronts of the two legs are drawn as one cloth 8 wide: no slit in the middle"""
    img = [[NO] * 64 for _ in range(64)]
    def box(x1, y1, x2, y2, f):
        for y in range(y1, y2):
            for x in range(x1, x2): img[y][x] = f(x - x1, y - y1, x, y)
    dress = lambda u, v, x, y: pick(FOLD if h(x, 0, 7) < 0.25 else BLACK, x, y, 1)
    hair = lambda u, v, x, y: pick(HAIR, x, y // 2, 2)
    face_ = lambda u, v, x, y: pick(SKIN, x, y, 4)
    collar = lambda x, y: pick(BLACK, x, y, 3)
    # ---- the head: grey hair parted in the middle, the high collar under the chin
    box(8, 0, 16, 8, hair); box(16, 0, 24, 8, face_)
    for x1 in (0, 16): box(x1, 8, x1 + 8, 16, lambda u, v, x, y: collar(x, y) if v == 7 else hair(u, v, x, y))
    box(24, 8, 32, 16, lambda u, v, x, y: hair(u, v, x, y) if v < 7 else collar(x, y))
    def face(u, v, x, y):
        if v == 0 or (v == 1 and u not in (3, 4)): return hair(u, v, x, y)
        if v == 2 and u in (1, 2, 5, 6): return BROW + (255,)
        if v in (3, 4) and u in (2, 5): return (PUPIL if v == 3 else EYE) + (255,)      # open eyes, two high
        if v in (3, 4) and u in (1, 6): return (244, 244, 246, 255)
        if v == 5 and u in (1, 6): return BLUSH + (255,)
        if v == 5 and u in (3, 4): return SHADE + (255,)
        if v == 6 and u in (3, 4): return LIP + (255,)
        if v == 7: return collar(x, y)
        return face_(u, v, x, y)
    box(8, 8, 16, 16, face)
    # ---- the second layer of the head: the hair falls along the face, over the ears and down the neck
    box(40, 0, 48, 8, lambda u, v, x, y: hair(u, v, x, y) if h(x, y, 31) < 0.7 or v > 5 else NO)
    for x1 in (32, 48): box(x1, 8, x1 + 8, 16, hair)
    box(40, 8, 48, 16, lambda u, v, x, y: hair(u, v, x, y) if v == 0 or u in (0, 7) or (v == 1 and u in (1, 2, 5, 6)) else NO); box(56, 8, 64, 16, hair)
    # ---- the body: the dress, a narrow waist
    def body(u, v, x, y):
        if v == 0: return collar(x, y)
        if v == 7: return FOLD[0] + (255,)
        return dress(u, v, x, y)
    box(20, 16, 28, 20, dress); box(28, 16, 36, 20, dress); box(16, 20, 20, 32, dress); box(20, 20, 28, 32, body); box(28, 20, 32, 32, dress); box(32, 20, 40, 32, dress)
    # ---- its second layer: the ends of the hair on the shoulders, the plait at the right edge (two threads, a dark ribbon), the hair on the back
    def over(u, v, x, y):
        if u < 2 and v < 9: return (126, 126, 132, 255) if (u + v) % 3 == 2 else pick(HAIR, x + v % 2, y, 5)
        if u < 2 and v == 9: return (60, 20, 26, 255)
        if u == 0 and v == 10: return pick(HAIR, x, y, 5)
        if u == 7 and v < 4 or u == 6 and v < 3 or u == 2 and v < 2: return hair(u, v, x, y)
        return NO
    box(20, 36, 28, 48, over); box(20, 32, 28, 36, lambda u, v, x, y: hair(u, v, x, y) if u < 2 or u > 5 or v < 2 else NO)
    box(16, 36, 20, 48, lambda u, v, x, y: hair(u, v, x, y) if v < 3 else NO); box(28, 36, 32, 48, lambda u, v, x, y: hair(u, v, x, y) if v < 3 else NO)
    box(32, 36, 40, 48, lambda u, v, x, y: hair(u, v, x, y) if v < 5 + int(3 * h(x, 5, 32)) else NO)
    # ---- the arms, 3 wide: sleeves, the gloves over the elbow
    for ax, ay in ((40, 16), (32, 48)):
        box(ax + 4, ay, ax + 7, ay + 4, dress); box(ax + 7, ay, ax + 10, ay + 4, lambda u, v, x, y: pick(GLOVE, x, y, 6))
        box(ax, ay + 4, ax + 14, ay + 16, lambda u, v, x, y: FOLD[1] + (255,) if v == 4 else pick(GLOVE, x, y, 6) if v > 4 else dress(u, v, x, y))
    # ---- the legs: one skirt down to the floor; q = the column of the whole cloth (0..7 in front), so the folds run past the middle; both layers alike
    TONE = (0, 1, 2, 1, 1, 2, 1, 0)
    def cloth(q, v): c = FOLD[1] if v == 11 else FOLD[1] if TONE[q % 8] == 2 and v > 1 else BLACK[1] if TONE[q % 8] else BLACK[0]; k = 1 if h(q // 2, v // 3, 9) < 0.5 else 0; return tuple(a + 2 * k for a in c) + (255,)
    for lx, ly, right in ((0, 16, True), (0, 32, True), (16, 48, False), (0, 48, False)):
        box(lx + 4, ly, lx + 8, ly + 4, dress); box(lx + 8, ly, lx + 12, ly + 4, lambda u, v, x, y: pick(GLOVE, x, y, 6))
        box(lx + 4, ly + 4, lx + 8, ly + 16, lambda u, v, x, y: cloth(u if right else u + 4, v)); box(lx + 12, ly + 4, lx + 16, ly + 16, lambda u, v, x, y: cloth(u + 4 if right else u, v))
        box(lx, ly + 4, lx + 4, ly + 16, lambda u, v, x, y: cloth(u if right else 3, v)); box(lx + 8, ly + 4, lx + 12, ly + 16, lambda u, v, x, y: cloth(3 if right else u, v))
    return img


CROWN = ["................", "................", "..o....o.....o..", "..t...tt....tt..", ".tt.o.tt..o.t...", ".ttt..ttt.tttt..", "..tttttttttt.t..", ".t.tt.tttt.ttt..", "ttttttt.ttttttt.", "tt.ttttttt.tttt.", ".ttttt.tttttt.to", "o.t.tttttttt.t..", "....o..t...o....", "................", "................", "................"]
BRACERS = ["................", "...o............", "..tt.o..........", ".tttt.....o.....", "o.tttt...t......", ".ttttttott......", "..tttttt........", "o..ttttt...o....", "..o.ttttt.tt....", "......ttttttt.o.", ".....o.ttttttt..", "........tttttt..", ".......o.ttttto.", "..........tt....", "...........o....", "................"]
MITTEN = ["................", "......rrr.......", ".....rrrrr......", ".....rrrrr......", ".....rrrrr..rr..", ".....rrrrr.rrr..", ".....rrrrrrrr...", ".....rrrrrrr....", ".....rrrrrr.....", ".....rrrrr......", ".....wwwww......", ".....wwwww......", ".....rrrrr......", "......rrr.......", "................", "................"]


def sprite(rows, s):
    P = {"t": THORN, "r": [(120, 44, 40), (104, 38, 34), (132, 52, 46)], "w": [(206, 200, 190), (188, 182, 172)]}
    return [[NO if c == "." else TIP + (255,) if c == "o" else pick(P[c], x, y, s) for x, c in enumerate(r)] for y, r in enumerate(rows)]


def crown_layer():
    """the humanoid layer 64 x 32: a ring of thorns round the brow (head front, sides, back), the spikes over it"""
    px = [[NO] * 64 for _ in range(32)]
    for x in range(0, 32):
        for y in (10, 11): px[y][x] = pick(THORN, x, y, 11) if h(x, y, 12) > 0.08 else NO
        k = h(x // 2, 3, 13); top = 8 if x % 4 == 1 else 9 if x % 2 else 10
        for y in range(top, 10): px[y][x] = (TIP + (255,)) if y == top and x % 4 == 1 else pick(THORN, x, y, 14)
        if k < 0.3: px[12][x] = pick(THORN, x, 12, 15)
    return px


def write(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(json.dumps(o, indent=1) + "\n")


def main():
    T = os.path.join(RP, "textures"); os.makedirs(os.path.join(T, "item/thorns"), exist_ok=True)
    png.write(os.path.join(T, "entity/solveig.png"), skin())
    for name, rows, s in (("crown", CROWN, 21), ("bracers", BRACERS, 22), ("mitten", MITTEN, 23)):
        png.write(os.path.join(T, "item/thorns/%s.png" % name), sprite(rows, s))
        write(os.path.join(RP, "models/item/thorns/%s.json" % name), {"parent": "minecraft:item/generated", "textures": {"layer0": "last_ember:item/thorns/%s" % name}})
        write(os.path.join(RP, "items/thorns/%s.json" % name), {"model": {"type": "minecraft:model", "model": "last_ember:item/thorns/%s" % name}})
    png.write(os.path.join(T, "entity/equipment/humanoid/thorns_crown.png"), crown_layer())
    write(os.path.join(RP, "equipment/thorns_crown.json"), {"layers": {"humanoid": [{"texture": "last_ember:thorns_crown"}]}})
    print("solveig: skin, 3 sprites, the crown")


if __name__ == "__main__": main()
