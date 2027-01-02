#!/usr/bin/env python3
"""T-056: the skins of the seven people of the Black Post (resource pack, the profile textures last_ember:entity/post_<id> of their mannequins): the same black
cloak with one white stripe down it (the sign of the Watch), different faces, hair and what is under the cloak. Classic 64 x 64 layout, made like
tools/make_falconer_skin.py. Deterministic: tools/check_gen.sh runs it.
  python3 tools/make_post_skins.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import png
from make_falconer_skin import h, pick, RP
CLOAK = [(26, 26, 30), (22, 22, 26), (31, 31, 35), (19, 19, 23)]; CLOAK_D = [(14, 14, 17), (17, 17, 20)]; WHITE = [(222, 222, 218), (212, 212, 208), (232, 232, 228)]
FUR = [(70, 66, 62), (62, 58, 54), (80, 75, 70)]; BOOT = [(38, 30, 24), (32, 25, 20)]; TROUSER = [(52, 50, 50), (46, 44, 45), (58, 56, 55)]; STEEL = [(136, 138, 142), (122, 124, 128), (150, 152, 156)]
PALE, WARM, RUDDY, OLD = [(224, 190, 168), (216, 181, 158), (230, 197, 176)], [(196, 152, 122), (187, 143, 114), (204, 160, 130)], [(214, 160, 136), (206, 151, 127), (220, 168, 145)], [(202, 172, 152), (193, 163, 143), (210, 181, 161)]
grey = [(150, 150, 152), (138, 138, 141), (163, 163, 164)]; white = [(214, 214, 212), (201, 201, 200), (225, 225, 223)]; black = [(40, 34, 32), (34, 28, 27), (47, 40, 37)]; fair = [(196, 164, 104), (184, 152, 94), (206, 175, 116)]; red = [(142, 74, 42), (130, 66, 36), (153, 83, 49)]; brown = [(92, 66, 44), (83, 59, 38), (101, 74, 51)]
# id: skin, hair, eyes, beard (0 none, 1 stubble, 2 full, 3 long), hood up, long hair, what is worn under the cloak, the arms
WHO = {"asgerd": (OLD, grey, (92, 112, 128), 0, 0, 1, STEEL, STEEL), "knut": (RUDDY, brown, (74, 58, 42), 2, 0, 0, [(98, 78, 54), (88, 70, 48), (108, 87, 62)], None),
       "sigrid": (PALE, fair, (88, 118, 96), 0, 0, 2, [(168, 160, 146), (156, 148, 134), (180, 172, 158)], None), "ulf": (WARM, black, (60, 50, 44), 2, 1, 0, STEEL, STEEL),
       "berg": (RUDDY, red, (96, 124, 140), 3, 1, 0, FUR, None), "egil": (PALE, fair, (86, 118, 146), 0, 0, 0, [(92, 74, 58), (84, 67, 52), (100, 82, 65)], None), "bruno": (OLD, white, (128, 134, 138), 3, 0, 0, [(84, 80, 76), (76, 72, 68), (92, 88, 84)], None)}


def skin(who):
    flesh, hair, eye, beard, hood, long, under, sleeve = WHO[who]; s0 = sum(map(ord, who)); clear = (0, 0, 0, 0); img = [[clear] * 64 for _ in range(64)]
    def box(x1, y1, x2, y2, f):
        for y in range(y1, y2):
            for x in range(x1, x2): img[y][x] = f(x - x1, y - y1, x, y)
    pal = lambda q, s: (lambda u, v, x, y: pick(q, x, y, s + s0))
    cloak, hr, bare, tr, boot, un, fur = pal(CLOAK, 1), pal(hair, 2), pal(flesh, 3), pal(TROUSER, 4), pal(BOOT, 5), pal(under, 6), pal(FUR, 7)
    dark = tuple(int(c * 0.76) for c in flesh[0]) + (255,)
    # ---- the head
    for q in ((8, 0, 16, 8), (24, 8, 32, 16)): box(*q, hr)
    box(16, 0, 24, 8, bare); ear = lambda front: (lambda u, v, x, y: hr(u, v, x, y) if v < 4 or (u < 4) == (front == 0) and v < 7 or beard >= 2 and v >= 5 else bare(u, v, x, y)); box(0, 8, 8, 16, ear(0)); box(16, 8, 24, 16, ear(1))
    def face(u, v, x, y):
        if v == 0 or v == 1 and (u in (0, 7) or h(u, v, s0) < 0.4 and not hood): return hr(u, v, x, y)
        if v == 3 and u in (1, 2, 5, 6): return tuple(int(c * 0.8) for c in hair[0]) + (255,)
        if v == 4 and u in (1, 6): return (232, 230, 226, 255)
        if v == 4 and u in (2, 5): return eye + (255,)
        if v == 5 and (u in (3, 4) or who in ("asgerd", "bruno", "berg") and u in (1, 6)): return dark
        if beard >= 2 and (v >= 6 or v == 5 and u in (0, 7)): return dark if v == 6 and u in (3, 4) else hr(u, v, x, y)
        if v == 6 and u in (3, 4): return (164, 96, 88, 255) if beard == 0 else dark
        if who == "asgerd" and u == 6 and v in (2, 3, 5, 6): return (176, 120, 108, 255)                  # an old scar over the eye
        return bare(u, v, x, y)
    box(8, 8, 16, 16, face)
    # ---- the second layer: the hood, or the hair that falls on the shoulders
    if hood:
        box(40, 0, 48, 8, cloak)
        for q in ((32, 8, 40, 16), (48, 8, 56, 16), (56, 8, 64, 16)): box(*q, cloak)
        box(40, 8, 48, 16, lambda u, v, x, y: pick(CLOAK_D, x, y, 8) if v == 0 or u in (0, 7) and v < 7 else clear)
    elif long:
        for q in ((32, 8, 40, 16), (48, 8, 56, 16)): box(*q, lambda u, v, x, y: hr(u, v, x, y) if v < 7 or h(x, y, s0) < 0.6 else clear)
        box(56, 8, 64, 16, hr); box(40, 8, 48, 16, lambda u, v, x, y: hr(u, v, x, y) if v == 0 or u in (0, 7) and v < (8 if long == 2 else 5) else clear)
    # ---- the body: what is under the cloak shows between its edges; the white stripe down the left breast and down the back
    def front(u, v, x, y):
        if beard == 3 and v < 4 and 2 <= u <= 5: return hr(u, v, x, y)
        if u in (3, 4) and v > 0: return (92, 88, 82, 255) if v == 8 else un(u, v, x, y)
        return cloak(u, v, x, y)
    stripe = lambda f, us: (lambda u, v, x, y: pick(WHITE, x, y, 9) if u in us else f(u, v, x, y))
    box(20, 16, 28, 20, fur); box(28, 16, 36, 20, cloak); box(16, 20, 20, 32, cloak); box(20, 20, 28, 32, front); box(28, 20, 32, 32, cloak); box(32, 20, 40, 32, stripe(cloak, (3, 4)))
    # the cloak itself: the second layer of the body and of the legs, a fur collar on it
    box(20, 32, 28, 36, fur); box(20, 36, 28, 48, lambda u, v, x, y: clear if u in (3, 4) and v > 0 else fur(u, v, x, y) if v == 0 else pick(WHITE, x, y, 9) if u == 6 else cloak(u, v, x, y))
    for q in ((16, 36, 20, 48), (28, 36, 32, 48)): box(*q, lambda u, v, x, y: fur(u, v, x, y) if v == 0 else cloak(u, v, x, y))
    box(32, 36, 40, 48, lambda u, v, x, y: fur(u, v, x, y) if v == 0 else pick(WHITE, x, y, 9) if u in (3, 4) else cloak(u, v, x, y))
    # ---- the arms
    sl = pal(sleeve or CLOAK, 10)
    for ax, ay in ((40, 16), (32, 48)):
        box(ax + 4, ay, ax + 8, ay + 4, cloak); box(ax + 8, ay, ax + 12, ay + 4, boot if sleeve else bare)
        box(ax, ay + 4, ax + 16, ay + 16, lambda u, v, x, y: cloak(u, v, x, y) if v < 5 else (sl(u, v, x, y) if v < 9 else (boot if sleeve else bare)(u, v, x, y)))
    # ---- the legs; the skirts of the cloak over them behind and at the sides
    for lx, ly, ox, oy in ((0, 16, 0, 32), (16, 48, 0, 48)):
        box(lx + 4, ly, lx + 8, ly + 4, tr); box(lx + 8, ly, lx + 12, ly + 4, boot); box(lx, ly + 4, lx + 16, ly + 16, lambda u, v, x, y: boot(u, v, x, y) if v >= 7 else tr(u, v, x, y))
        box(ox, oy + 4, ox + 16, oy + 16, lambda u, v, x, y: clear if v > 6 or 5 <= u <= 6 else pick(WHITE, x, y, 9) if (u == 12) == (ox == 0 and oy == 32) and u in (12, 15) and v < 7 else cloak(u, v, x, y))
    return img


if __name__ == "__main__":
    os.makedirs(os.path.join(RP, "textures/entity"), exist_ok=True)
    for w in WHO: png.write(os.path.join(RP, "textures/entity/post_%s.png" % w), skin(w))
    print("%d skins of the Black Post written" % len(WHO))
