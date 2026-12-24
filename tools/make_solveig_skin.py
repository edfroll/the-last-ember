#!/usr/bin/env python3
"""T-051: placeholder skin of Solveig of the Tower of Thorns (resource pack, the mannequin's profile texture last_ember:entity/solveig): a black dress with a
high collar, long black gloves, a grey plait over the shoulder, a young pale face; the sprites of her things (item models last_ember:thorns/crown and
thorns/bracers, the crown on the head: the equipment asset last_ember:thorns_crown) and the mitten that sticks out of the snow of the trail
(last_ember:thorns/mitten). Classic 64 x 64 player skin layout (wide arms). Deterministic (a hash): tools/check_gen.sh runs it.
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
EYE = (92, 104, 120)
LIP = (178, 122, 124)
THORN = [(58, 54, 64), (74, 69, 82), (44, 40, 49), (92, 86, 102)]
TIP = (150, 142, 160)
NO = (0, 0, 0, 0)


def pick(pal, x, y, s): return pal[int(h(x, y, s) * len(pal)) % len(pal)] + (255,)


def skin():
    img = [[NO] * 64 for _ in range(64)]
    def box(x1, y1, x2, y2, f):
        for y in range(y1, y2):
            for x in range(x1, x2): img[y][x] = f(x - x1, y - y1, x, y)
    dress = lambda u, v, x, y: pick(FOLD if h(x, 0, 7) < 0.25 else BLACK, x, y, 1)
    hair = lambda u, v, x, y: pick(HAIR, x, y // 2, 2)
    face_ = lambda u, v, x, y: pick(SKIN, x, y, 4)
    # ---- the head: grey hair parted in the middle, drawn back
    box(8, 0, 16, 8, hair); box(16, 0, 24, 8, face_)
    box(0, 8, 8, 16, lambda u, v, x, y: hair(u, v, x, y) if v < 6 and (u < 6 or v < 3) else pick(BLACK, x, y, 3) if v == 7 else face_(u, v, x, y))
    box(16, 8, 24, 16, lambda u, v, x, y: hair(u, v, x, y) if v < 6 and (u > 1 or v < 3) else pick(BLACK, x, y, 3) if v == 7 else face_(u, v, x, y))
    box(24, 8, 32, 16, lambda u, v, x, y: hair(u, v, x, y) if v < 7 else pick(BLACK, x, y, 3))
    def face(u, v, x, y):
        if v == 0 or (v == 1 and u not in (3, 4)) or (v == 2 and u in (0, 7)): return hair(u, v, x, y)
        if v == 4 and u in (2, 5): return EYE + (255,)
        if v == 4 and u in (1, 6): return (238, 238, 240, 255)
        if v == 3 and u in (1, 2, 5, 6): return (150, 146, 150, 255)
        if v == 5 and u in (3, 4): return SHADE + (255,)
        if v == 6 and u in (3, 4): return LIP + (255,)
        if v == 7: return pick(BLACK, x, y, 3)                      # the high collar
        return face_(u, v, x, y)
    box(8, 8, 16, 16, face)
    # ---- the hat layer: the rim of the hair
    box(40, 8, 48, 16, lambda u, v, x, y: hair(u, v, x, y) if v == 0 or (v < 3 and u in (0, 7)) else NO)
    # ---- the body: the dress, the plait over the right shoulder down to the waist
    def body(u, v, x, y):
        if u in (1, 2) and v < 9: return pick(HAIR, x + v % 2, y, 5) if (u + v) % 3 else (126, 126, 132, 255)
        if u == 1 and v == 9: return (60, 20, 26, 255)               # its ribbon
        if v == 0: return pick(BLACK, x, y, 3)
        if v == 7: return FOLD[0] + (255,)
        return dress(u, v, x, y)
    box(20, 16, 28, 20, dress); box(28, 16, 36, 20, dress); box(16, 20, 20, 32, dress); box(20, 20, 28, 32, body); box(28, 20, 32, 32, dress); box(32, 20, 40, 32, dress)
    # ---- the arms: sleeves, the gloves over the elbow
    for ax, ay in ((40, 16), (32, 48)):
        box(ax + 4, ay, ax + 8, ay + 4, dress); box(ax + 8, ay, ax + 12, ay + 4, lambda u, v, x, y: pick(GLOVE, x, y, 6))
        box(ax, ay + 4, ax + 16, ay + 16, lambda u, v, x, y: FOLD[1] + (255,) if v == 4 else pick(GLOVE, x, y, 6) if v > 4 else dress(u, v, x, y))
    # ---- the legs: the skirt down to the floor
    for lx, ly in ((0, 16), (16, 48)):
        box(lx + 4, ly, lx + 8, ly + 4, dress); box(lx + 8, ly, lx + 12, ly + 4, lambda u, v, x, y: pick(GLOVE, x, y, 6)); box(lx, ly + 4, lx + 16, ly + 16, dress)
    # ---- the second layer of the legs and the body: the skirt a little wider
    for lx, ly in ((0, 32), (0, 48)): box(lx, ly + 4, lx + 16, ly + 16, lambda u, v, x, y: pick(FOLD if h(x, 1, 8) < 0.3 else BLACK, x, y, 9))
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
