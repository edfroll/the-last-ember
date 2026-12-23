#!/usr/bin/env python3
"""T-044: the skin of the Falconer (resource pack, the profile texture last_ember:entity/falconer of his mannequin): an elderly man in a
brown coat, a faded hood over his head, grey beard, a thick leather bracer on the LEFT arm. Classic 64 x 64 layout, made like
tools/make_keeper_skin.py. Deterministic: tools/check_gen.sh runs it.
  python3 tools/make_falconer_skin.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import png
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RP = os.path.join(ROOT, "resourcepack/assets/last_ember")

def h(x, y, s):
    n = (x * 374761393 + y * 668265263 + s * 2654435761) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0

COAT = [(92, 76, 58), (84, 69, 52), (100, 83, 64), (78, 64, 48)]
HOOD = [(112, 120, 104), (104, 112, 97), (121, 128, 112), (97, 104, 90)]           # green once, washed out
HOOD_D = [(78, 84, 72), (72, 78, 67)]
FUR = [(150, 142, 128), (138, 130, 116), (162, 154, 140)]
BEARD = [(168, 166, 160), (150, 148, 143), (184, 182, 176)]
SKIN = [(188, 142, 112), (178, 133, 104), (196, 150, 120)]
SKIN_D = (142, 100, 78)
LEATHER = [(122, 72, 36), (112, 65, 32), (134, 80, 41)]
LEATHER_D = (70, 40, 20)
STEEL = (170, 172, 176)
TROUSER = [(66, 62, 58), (60, 56, 52), (72, 68, 63)]
BOOT = [(58, 42, 30), (52, 37, 26)]
EYE = (62, 74, 82)

def pick(pal, x, y, s): return pal[int(h(x, y, s) * len(pal)) % len(pal)] + (255,)
def skin():
    img = [[(0, 0, 0, 0)] * 64 for _ in range(64)]
    def box(x1, y1, x2, y2, f):
        for y in range(y1, y2):
            for x in range(x1, x2): img[y][x] = f(x - x1, y - y1, x, y)
    pal = lambda q, s: (lambda u, v, x, y: pick(q, x, y, s))
    coat, hood, beard, bare, trouser, boot, leather = pal(COAT, 1), pal(HOOD, 2), pal(BEARD, 3), pal(SKIN, 4), pal(TROUSER, 5), pal(BOOT, 6), pal(LEATHER, 7)
    clear = (0, 0, 0, 0)
    # ---- the head: grey hair, a lined face, a short beard
    for q in ((8, 0, 16, 8), (16, 0, 24, 8), (0, 8, 8, 16), (16, 8, 24, 16), (24, 8, 32, 16)): box(*q, beard)
    def face(u, v, x, y):
        if v < 2: return beard(u, v, x, y) if v == 0 else SKIN_D + (255,)
        if v == 3 and u in (1, 2, 5, 6): return pick(BEARD, x, y, 3)                 # the brows
        if v == 4 and u in (1, 6): return (214, 210, 202, 255)
        if v == 4 and u in (2, 5): return EYE + (255,)
        if v == 5 and u in (1, 6, 3): return SKIN_D + (255,)                         # under the eyes, the nose
        if v >= 6: return SKIN_D + (255,) if v == 6 and u in (3, 4) else beard(u, v, x, y)
        return bare(u, v, x, y)
    box(8, 8, 16, 16, face)
    # ---- the hood (hat layer): open in front, its edge in shadow
    box(40, 0, 48, 8, hood); box(48, 0, 56, 8, lambda u, v, x, y: clear); box(32, 8, 40, 16, hood); box(48, 8, 56, 16, hood); box(56, 8, 64, 16, hood)
    box(40, 8, 48, 16, lambda u, v, x, y: pick(HOOD_D, x, y, 8) if v == 0 or (u in (0, 7) and v < 7) else clear)
    # ---- the body: a coat with a fur collar, a belt with a pouch
    def body(u, v, x, y):
        if v < 2: return pick(FUR, x, y, 9)
        if v == 8: return (STEEL if u in (3, 4) else LEATHER_D) + (255,)
        if v in (9, 10) and u in (5, 6): return leather(u, v, x, y)
        if u in (3, 4) and v % 3 == 0: return LEATHER_D + (255,)
        return coat(u, v, x, y)
    side = lambda u, v, x, y: LEATHER_D + (255,) if v == 8 else hood(u, v, x, y) if v < 2 else coat(u, v, x, y)
    box(20, 16, 28, 20, hood); box(28, 16, 36, 20, coat); box(16, 20, 20, 32, side); box(20, 20, 28, 32, body); box(28, 20, 32, 32, side); box(32, 20, 40, 32, side)
    # ---- the arms: the right one a sleeve; the left one the falconer's bracer from the elbow over the hand
    def arm_r(u, v, x, y): return bare(u, v, x, y) if v >= 10 else coat(u, v, x, y)
    def arm_l(u, v, x, y): return leather(u, v, x, y) if v >= 5 else coat(u, v, x, y)
    for ax, ay, f, tip in ((40, 16, arm_r, bare), (32, 48, arm_l, leather)):
        box(ax + 4, ay, ax + 8, ay + 4, coat); box(ax + 8, ay, ax + 12, ay + 4, tip); box(ax, ay + 4, ax + 16, ay + 16, f)
    def bracer(u, v, x, y):
        if v in (4, 11): return LEATHER_D + (255,)
        if v in (6, 9): return STEEL + (255,) if u % 4 == 1 else LEATHER_D + (255,)   # two straps with buckles
        return leather(u, v, x, y) if v > 4 else clear
    box(48, 52, 64, 64, bracer)
    # ---- the legs, the boots
    for lx, ly in ((0, 16), (16, 48)):
        box(lx + 4, ly, lx + 8, ly + 4, trouser); box(lx + 8, ly, lx + 12, ly + 4, boot); box(lx, ly + 4, lx + 16, ly + 16, lambda u, v, x, y: boot(u, v, x, y) if v >= 7 else coat(u, v, x, y) if v < 3 else trouser(u, v, x, y))
    return img

if __name__ == "__main__":
    os.makedirs(os.path.join(RP, "textures/entity"), exist_ok=True); png.write(os.path.join(RP, "textures/entity/falconer.png"), skin()); print("falconer skin written")
