#!/usr/bin/env python3
"""T-038: placeholder skin of the junk dealer Varvara (resource pack, the mannequin's profile texture last_ember:entity/junk_dealer): an
old woman, grey hair under a dark headscarf, a shawl of coloured patches over a dark dress, keys and rings on a cord round her neck;
and the charcoal drawing (item model last_ember:junk/note: a 16 x 16 sprite of folded paper with charcoal marks). Classic 64 x 64 player
skin layout (wide arms). Deterministic (a hash, no randomness): tools/check_gen.sh runs it.
  python3 tools/make_junk_skin.py"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import png

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT, "resourcepack/assets/last_ember")

def h(x, y, s):
    n = (x * 374761393 + y * 668265263 + s * 2654435761) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0

SCARF = [(46, 40, 52), (40, 34, 46), (52, 46, 58)]
HAIR = [(176, 176, 170), (160, 160, 156), (190, 188, 182)]
SKIN = [(196, 160, 136), (188, 152, 128), (204, 168, 144)]
SKIN_D = (150, 116, 96)
DRESS = [(52, 42, 38), (46, 38, 34), (58, 48, 42)]
PATCH = [[(132, 52, 44), (120, 46, 40)], [(70, 96, 60), (62, 86, 54)], [(150, 120, 58), (138, 110, 52)], [(64, 78, 110), (58, 70, 100)],
         [(110, 70, 96), (100, 62, 86)], [(118, 96, 70), (108, 88, 64)]]
STITCH = (40, 30, 24)
GOLD = (220, 180, 60); IRON = (170, 170, 176); CORD = (90, 66, 40)
BOOT = [(44, 34, 28), (50, 38, 30)]
EYE = (54, 60, 70)

def pick(pal, x, y, s): return pal[int(h(x, y, s) * len(pal)) % len(pal)] + (255,)
def skin():
    img = [[(0, 0, 0, 0)] * 64 for _ in range(64)]
    def box(x1, y1, x2, y2, f):
        for y in range(y1, y2):
            for x in range(x1, x2): img[y][x] = f(x - x1, y - y1, x, y)
    scarf = lambda u, v, x, y: pick(SCARF, x, y, 2)
    hair = lambda u, v, x, y: pick(HAIR, x, y, 3)
    face_s = lambda u, v, x, y: pick(SKIN, x, y, 4)
    # ---- head: the scarf on top and the back, grey hair at the temples, the face
    box(8, 0, 16, 8, scarf); box(16, 0, 24, 8, face_s)
    box(0, 8, 8, 16, lambda u, v, x, y: scarf(u, v, x, y) if v < 3 or u < 3 else (hair(u, v, x, y) if v < 6 else face_s(u, v, x, y)))
    box(16, 8, 24, 16, lambda u, v, x, y: scarf(u, v, x, y) if v < 3 or u > 4 else (hair(u, v, x, y) if v < 6 else face_s(u, v, x, y)))
    box(24, 8, 32, 16, lambda u, v, x, y: scarf(u, v, x, y) if v < 6 else hair(u, v, x, y))
    def face(u, v, x, y):
        if v <= 1: return scarf(u, v, x, y)
        if v == 2: return hair(u, v, x, y) if u not in (3, 4) else scarf(u, v, x, y)
        if v == 3 and u in (2, 5): return EYE + (255,)
        if v == 3 and u in (1, 6): return (226, 222, 214, 255)
        if v == 4 and u in (3, 4): return SKIN_D + (255,)
        if v == 5 and u in (1, 6): return SKIN_D + (255,)                  # wrinkles
        if v == 6 and 2 <= u <= 5: return (128, 84, 76, 255)
        return pick(SKIN, x, y, 4)
    box(8, 8, 16, 16, face)
    # ---- the hat layer: the knot of the scarf at the back, its edge over the forehead
    for x1, y1 in ((40, 0), (48, 0), (32, 8), (48, 8), (40, 8)): box(x1, y1, x1 + 8, y1 + 8, lambda u, v, x, y: (0, 0, 0, 0))
    box(40, 8, 48, 16, lambda u, v, x, y: scarf(u, v, x, y) if v == 0 else (0, 0, 0, 0))
    box(56, 8, 64, 16, lambda u, v, x, y: scarf(u, v, x, y) if v < 7 or u in (3, 4) else (0, 0, 0, 0))
    box(40, 0, 48, 8, lambda u, v, x, y: scarf(u, v, x, y) if v > 0 else (0, 0, 0, 0))
    # ---- body: the patched shawl over the shoulders and the chest, the dark dress below; the cord with keys and rings
    def shawl(u, v, x, y):
        k = int(h(x // 3, y // 3, 21) * len(PATCH)) % len(PATCH)
        if x % 3 == 0 and h(x, y, 22) < 0.5 or y % 3 == 0 and h(x, y, 23) < 0.5: return STITCH + (255,)
        return pick(PATCH[k], x, y, 24)
    def body(u, v, x, y):
        if v < 7: c = shawl(u, v, x, y)
        else: c = pick(DRESS, x, y, 5)
        if v in (1, 2) and u in (1, 6) or v == 3 and u in (2, 5) or v == 4 and u in (3, 4): c = CORD + (255,)      # the cord
        if v == 5 and u == 3: c = IRON + (255,)                             # a key
        if v == 6 and u == 3: c = IRON + (255,)
        if v == 5 and u == 4: c = GOLD + (255,)                             # rings
        if v == 4 and u in (2, 5): c = GOLD + (255,)
        return c
    box(20, 16, 28, 20, shawl); box(28, 16, 36, 20, lambda u, v, x, y: pick(DRESS, x, y, 5))
    box(16, 20, 20, 32, lambda u, v, x, y: shawl(u, v, x, y) if v < 7 else pick(DRESS, x, y, 5))
    box(20, 20, 28, 32, body)
    box(28, 20, 32, 32, lambda u, v, x, y: shawl(u, v, x, y) if v < 7 else pick(DRESS, x, y, 5))
    box(32, 20, 40, 32, lambda u, v, x, y: shawl(u, v, x, y) if v < 8 else pick(DRESS, x, y, 5))
    # ---- arms: the shawl on the shoulders, dark sleeves, old hands with a ring
    def arm(u, v, x, y):
        if v >= 10: return (GOLD + (255,)) if (v == 10 and u == 5) else pick(SKIN, x, y, 4)
        return shawl(u, v, x, y) if v < 4 else pick(DRESS, x, y, 5)
    for (ax, ay) in ((40, 16), (32, 48)):
        box(ax + 4, ay, ax + 8, ay + 4, shawl); box(ax + 8, ay, ax + 12, ay + 4, lambda u, v, x, y: pick(SKIN, x, y, 4))
        box(ax, ay + 4, ax + 16, ay + 16, arm)
    # ---- legs: the long dark skirt, boots
    def leg(u, v, x, y): return pick(BOOT, x, y, 7) if v >= 10 else pick(DRESS, x, y, 6)
    for (lx, ly) in ((0, 16), (16, 48)):
        box(lx + 4, ly, lx + 8, ly + 4, lambda u, v, x, y: pick(DRESS, x, y, 6)); box(lx + 8, ly, lx + 12, ly + 4, lambda u, v, x, y: pick(BOOT, x, y, 7))
        box(lx, ly + 4, lx + 16, ly + 16, leg)
    return img

NOTE = [
    "................",
    "..pppppppppppp..",
    "..pPPPPPPPPPPp..",
    "..pPk.kkkk..Pp..",
    "..pPk..kk.k.Pp..",
    "..pP.kkkkkk.Pp..",
    "..pPkk....kkPp..",
    "..pP.o.o.o..Pp..",
    "..pPo.o.o.o.Pp..",
    "..pP.o.o.o..Pp..",
    "..pP..kkkk..Pp..",
    "..pP.k....k.Pp..",
    "..pPPPPPPPPPPp..",
    "..pppppppppppp..",
    "................",
    "................"]
NPAL = {"p": (176, 160, 128, 255), "P": (214, 202, 172, 255), "k": (40, 36, 34, 255), "o": (70, 64, 60, 255)}

def main():
    os.makedirs(os.path.join(RP, "textures/entity"), exist_ok=True)
    png.write(os.path.join(RP, "textures/entity/junk_dealer.png"), skin())
    for d in ("textures/item/junk", "models/item/junk", "items/junk"): os.makedirs(os.path.join(RP, d), exist_ok=True)
    png.write(os.path.join(RP, "textures/item/junk/note.png"), [[NPAL.get(c, (0, 0, 0, 0)) for c in row] for row in NOTE])
    json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": "last_ember:item/junk/note"}}, open(os.path.join(RP, "models/item/junk/note.json"), "w"))
    json.dump({"model": {"type": "minecraft:model", "model": "last_ember:item/junk/note"}}, open(os.path.join(RP, "items/junk/note.json"), "w"))
    print("junk dealer skin and the charcoal drawing written")

if __name__ == "__main__":
    main()
