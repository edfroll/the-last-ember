#!/usr/bin/env python3
"""T-050: placeholder skin of Liv (resource pack, the mannequin's profile texture last_ember:entity/liv): a pale young woman in a white wedding
dress, wet at the hem, long ash-blond hair, a blue ribbon round the waist and in the hair. Classic 64 x 64 player skin layout (wide arms).
Deterministic (a hash, no randomness): tools/check_gen.sh runs it.
  python3 tools/make_liv_skin.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import png

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT, "resourcepack/assets/last_ember")
DRESS = [(226, 226, 220), (218, 219, 214), (232, 231, 226), (210, 212, 208)]
FOLD = (190, 196, 196)
WET = [(158, 170, 168), (146, 160, 158), (170, 180, 176)]
HAIR = [(168, 146, 108), (156, 134, 98), (178, 156, 118)]
HAIR_D = [(136, 114, 82), (128, 108, 78)]
SKIN = [(226, 210, 202), (220, 204, 196), (232, 216, 208)]
RIB = [(70, 104, 150), (62, 94, 140)]

def h(x, y, s):
    n = (x * 374761393 + y * 668265263 + s * 2654435761) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0
def pick(pal, x, y, s): return pal[int(h(x, y, s) * len(pal)) % len(pal)] + (255,)

def skin():
    img = [[(0, 0, 0, 0)] * 64 for _ in range(64)]
    def box(x1, y1, x2, y2, f):
        for y in range(y1, y2):
            for x in range(x1, x2): img[y][x] = f(x - x1, y - y1, x, y)
    hair = lambda u, v, x, y: pick(HAIR_D if h(x, 0, 3) < 0.3 else HAIR, x, y, 2)       # strands
    flesh = lambda u, v, x, y: pick(SKIN, x, y, 4)
    dress = lambda u, v, x, y: FOLD + (255,) if h(x, 1, 7) < 0.22 else pick(DRESS, x, y, 1)
    # ---- the head
    box(8, 0, 16, 8, lambda u, v, x, y: pick(HAIR_D, x, y, 5) if u in (3, 4) else hair(u, v, x, y)); box(16, 0, 24, 8, flesh)
    box(0, 8, 8, 16, lambda u, v, x, y: hair(u, v, x, y) if v < 3 or u < 5 else flesh(u, v, x, y))
    box(16, 8, 24, 16, lambda u, v, x, y: hair(u, v, x, y) if v < 3 or u > 2 else flesh(u, v, x, y))
    box(24, 8, 32, 16, hair)
    def face(u, v, x, y):
        if v <= 1 or (v == 2 and u not in (3, 4)) or (u in (0, 7) and v < 6): return hair(u, v, x, y)
        if v == 4 and u in (2, 5): return (84, 110, 128, 255)
        if v == 4 and u in (1, 6): return (242, 242, 240, 255)
        if v == 3 and u in (1, 2, 5, 6): return (176, 156, 138, 255)
        if v == 6 and u in (3, 4): return (184, 128, 126, 255)
        return flesh(u, v, x, y)
    box(8, 8, 16, 16, face)
    # ---- the hat layer: the hair over the shoulders, the ribbon round the head
    none = lambda u, v, x, y: (0, 0, 0, 0)
    band = lambda f: lambda u, v, x, y: pick(RIB, x, y, 6) if v == 1 else f(u, v, x, y)
    box(32, 8, 40, 16, band(lambda u, v, x, y: hair(u, v, x, y) if u < 5 and v > 1 else (0, 0, 0, 0)))
    box(40, 8, 48, 16, band(none))
    box(48, 8, 56, 16, band(lambda u, v, x, y: hair(u, v, x, y) if u > 2 and v > 1 else (0, 0, 0, 0)))
    box(56, 8, 64, 16, band(lambda u, v, x, y: hair(u, v, x, y) if v > 1 else (0, 0, 0, 0)))
    # ---- the body: the neck, the bodice, the ribbon at the waist; the hair down the back (jacket layer)
    def front(u, v, x, y):
        if v == 0 and 2 <= u <= 5 or v == 1 and u in (3, 4): return flesh(u, v, x, y)
        if v == 8: return pick(RIB, x, y, 6)
        if v in (9, 10) and u == 5: return pick(RIB, x, y, 6)
        return dress(u, v, x, y)
    side = lambda u, v, x, y: pick(RIB, x, y, 6) if v == 8 else dress(u, v, x, y)
    box(20, 16, 28, 20, dress); box(28, 16, 36, 20, dress)
    box(16, 20, 20, 32, side); box(20, 20, 28, 32, front); box(28, 20, 32, 32, side); box(32, 20, 40, 32, side)
    box(32, 36, 40, 48, lambda u, v, x, y: hair(u, v, x, y) if v < 8 - (x * 5 % 3) and 1 <= u <= 6 else (0, 0, 0, 0))
    # ---- the arms: long sleeves; the legs: the skirt, wet at the hem, bare feet; the skirt wider (the trousers layer)
    arm = lambda u, v, x, y: flesh(u, v, x, y) if v >= 10 else (pick(RIB, x, y, 6) if v == 9 else dress(u, v, x, y))
    for ax, ay in ((40, 16), (32, 48)):
        box(ax + 4, ay, ax + 8, ay + 4, dress); box(ax + 8, ay, ax + 12, ay + 4, flesh); box(ax, ay + 4, ax + 16, ay + 16, arm)
    def leg(u, v, x, y):
        if v >= 11: return flesh(u, v, x, y)
        return pick(WET, x, y, 8) if v >= 7 + (x * 7 % 3) else dress(u, v, x, y)
    for lx, ly in ((0, 16), (16, 48)):
        box(lx + 4, ly, lx + 8, ly + 4, dress); box(lx + 8, ly, lx + 12, ly + 4, flesh); box(lx, ly + 4, lx + 16, ly + 16, leg)
    for lx, ly in ((0, 32), (0, 48)): box(lx, ly + 4, lx + 16, ly + 14, leg)
    return img

if __name__ == "__main__":
    os.makedirs(os.path.join(RP, "textures/entity"), exist_ok=True)
    png.write(os.path.join(RP, "textures/entity/liv.png"), skin()); print("liv skin written")
