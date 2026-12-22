#!/usr/bin/env python3
"""T-042: the skin of the Keeper of the font (resource pack, the profile texture last_ember:entity/keeper of his mannequin): an old man in a
faded grey-blue robe, a bandage over his eyes, white hair and a short beard, no hood. Classic 64 x 64 layout, made like
tools/make_advisor_skin.py. Deterministic: tools/check_gen.sh runs it.
  python3 tools/make_keeper_skin.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import png

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT, "resourcepack/assets/last_ember")

def h(x, y, s):
    n = (x * 374761393 + y * 668265263 + s * 2654435761) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0

CLOAK = [(122, 136, 148), (114, 128, 141), (130, 144, 155), (108, 121, 134)]
CLOAK_D = [(94, 107, 120), (88, 100, 113), (100, 113, 126)]
BAND = [(214, 208, 192), (204, 198, 182), (222, 216, 202)]
BEARD = [(206, 206, 202), (190, 190, 186), (222, 222, 218), (176, 176, 172)]
SKIN = [(196, 150, 120), (186, 140, 112), (204, 160, 128)]
SKIN_D = (150, 106, 84)
BOOT = [(186, 142, 114), (112, 90, 66)]
BELT = (150, 142, 120)
EYE = (40, 50, 64)
BROW = (170, 170, 166)

def pick(pal, x, y, s): return pal[int(h(x, y, s) * len(pal)) % len(pal)] + (255,)
def skin():
    img = [[(0, 0, 0, 0)] * 64 for _ in range(64)]
    def box(x1, y1, x2, y2, f):
        for y in range(y1, y2):
            for x in range(x1, x2): img[y][x] = f(x - x1, y - y1, x, y)
    cloak = lambda u, v, x, y: pick(CLOAK if h(x // 2, y, 5) > 0.22 else CLOAK_D, x, y, 1)
    # ---- head (base layer): the face, the beard over the lower half, the hood's shadow
    hair = lambda u, v, x, y: pick(BEARD, x, y, 2)
    band = lambda x, y: pick(BAND, x, y, 9)
    box(8, 0, 16, 8, hair); box(16, 0, 24, 8, hair)
    side = lambda u, v, x, y: band(x, y) if v in (3, 4) else (hair(u, v, x, y) if v < 6 else pick(SKIN, x, y, 4))
    box(0, 8, 8, 16, side); box(16, 8, 24, 16, side); box(24, 8, 32, 16, lambda u, v, x, y: band(x, y) if v in (3, 4) else hair(u, v, x, y))
    def face(u, v, x, y):
        if v == 0: return hair(u, v, x, y)
        if v in (3, 4): return band(x, y)
        if v == 5 and u in (3, 4): return SKIN_D + (255,)
        if v >= 6: return hair(u, v, x, y) if not (v == 6 and u in (3, 4)) else SKIN_D + (255,)
        return pick(SKIN, x, y, 4)
    box(8, 8, 16, 16, face)
    # the hat layer: the bandage stands out a little, its knot and two ends hang behind
    for ax in (32, 40, 48, 56): box(ax, 11, ax + 8, 13, lambda u, v, x, y: band(x, y))
    box(58, 13, 60, 16, lambda u, v, x, y: band(x, y))
    # ---- body: cloak, the beard over the chest, a belt
    def body(u, v, x, y):
        if v == 6: return BELT + (255,)
        if v < 2 and 2 <= u <= 5: return pick(BEARD, x, y, 2)
        return cloak(u, v, x, y)
    box(20, 16, 28, 20, cloak); box(28, 16, 36, 20, cloak)
    box(16, 20, 20, 32, cloak); box(20, 20, 28, 32, body); box(28, 20, 32, 32, cloak); box(32, 20, 40, 32, cloak)
    # ---- arms: sleeves of the cloak, hands
    def arm(u, v, x, y): return pick(SKIN, x, y, 4) if v >= 10 else cloak(u, v, x, y)
    for (ax, ay) in ((40, 16), (32, 48)):
        box(ax + 4, ay, ax + 8, ay + 4, cloak); box(ax + 8, ay, ax + 12, ay + 4, lambda u, v, x, y: pick(SKIN, x, y, 4))
        box(ax, ay + 4, ax + 16, ay + 16, arm)
    # ---- legs: the cloak down to the boots
    def leg(u, v, x, y): return pick(BOOT, x, y, 7) if v >= 10 else cloak(u, v, x, y)
    for (lx, ly) in ((0, 16), (16, 48)):
        box(lx + 4, ly, lx + 8, ly + 4, cloak); box(lx + 8, ly, lx + 12, ly + 4, lambda u, v, x, y: pick(BOOT, x, y, 7))
        box(lx, ly + 4, lx + 16, ly + 16, leg)
    # ---- the cloak's outer layer: over the back and the sides of the body (the jacket layer), open in front
    def jacket(u, v, x, y): return cloak(u, v, x, y)
    box(20, 32, 28, 36, jacket); box(28, 32, 36, 36, jacket)
    box(16, 36, 20, 48, jacket); box(28, 36, 32, 48, jacket); box(32, 36, 40, 48, jacket)
    box(20, 36, 28, 48, lambda u, v, x, y: jacket(u, v, x, y) if u in (0, 7) else (0, 0, 0, 0))
    return img

def main():
    os.makedirs(os.path.join(RP, "textures/entity"), exist_ok=True)
    png.write(os.path.join(RP, "textures/entity/keeper.png"), skin())
    print("keeper skin written")

if __name__ == "__main__":
    main()
