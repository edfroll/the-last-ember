#!/usr/bin/env python3
"""T-046: the plan of the Northern Gate of the Watch (Р2 -> Р3): numbers, the drawn plan docs/reports/T-046/watch_plan.png, the stop
conditions of HQ. The gorge x -888..-873 is flat (floor block 84) from z -660 to -579; the masonry of T-041 (z -622..-618 up to y 194) goes."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalice_plan import AIR, OUT, ROOT, Before as _Before, gh
BOX = (-900, -644, -866, -577, 78, 200)            # x1 z1 x2 z2 y1 y2; the same x and z in watch_step.sh
G1, G2 = -888, -873; F = 84                        # the gorge; the floor block (feet 85)
AXIS = -620; WZ = (-622, -618); WALL_Y = 104       # the wall 5 thick, solid up to here, merlons over it
HOUSE = (-885, -626, -877, -615); GX = (-883, -879); GY = (85, 92)                # the gatehouse; its opening 5 x 8
TOWERS = ((-890, -884), (-878, -872)); TZ = (-624, -618); TOP = 110               # two towers 7 x 7
AT = (-883, 85, -626); SIZE = (5, 8, 12); GRILLE = (-626, -615); HOLD = (-888, -640, -873, -621)
HEARTH = (-877, 85, -585); PAD = (HEARTH[0] - 6, HEARTH[2] - 5, HEARTH[0] + 7, HEARTH[2] + 8)      # bonfire 22; 14 x 14
BOOTH = (-877, -607, -873, -603)                   # outer walls 5 x 5, the door in the western one
NOTE = ["Пост сдан. Принимать некому.", "Решётку опустили с той стороны, мы не просили. Старший сказал: поднимут, когда внизу сойдутся воды. Мы посмеялись.", "Зима третий месяц. Я уже не смеюсь."]


def Before(): return _Before("watch", BOX)


def checks(S):
    """the stop conditions: the ground HQ counted on"""
    bad = []
    def rep(ok, t):
        print("  %s %s" % ("ok  " if ok else "STOP", t)); bad.extend([] if ok else [t])
    solid = lambda x, y, z: S.get(x, y, z) not in (AIR, None) and "barrier" not in S.get(x, y, z) and "snow[" not in S.get(x, y, z)
    n = [(x, z) for x in range(G1, G2 + 1) for z in range(BOX[1], BOX[3]) if not solid(x, F, z) or (not WZ[0] <= z <= WZ[1] and solid(x, F + 1, z) and "leaf" not in S.get(x, F + 1, z) and "grass" not in S.get(x, F + 1, z))]
    rep(len(n) == 0, "the floor of the gorge is flat at %d (%d cells not: %s)" % (F, len(n), n[:3]))
    w = [(x, y, z) for x in (G1 - 1, G2 + 1) for z in range(HOUSE[1], HOUSE[3] + 1) for y in range(F + 1, TOP + 1) if not solid(x, y, z)]
    rep(not w, "rock on both sides of the gate up to %d (%d cells not: %s)" % (TOP, len(w), w[:3]))
    p = [(x, z) for x in range(PAD[0], PAD[2] + 1) for z in range(PAD[1], min(PAD[3], BOX[3]) + 1) if not solid(x, F, z) or solid(x, F + 2, z)]
    rep(len(p) <= 14, "the pad of the bonfire lies on the floor (%d cells of rock at its rim)" % len(p))
    if bad: raise SystemExit("STOP (HQ): " + "; ".join(bad))


def picture(v, S):
    """three views: from the south at the gate, the ground from above, the section along the way through"""
    import numpy as np
    from PIL import Image, ImageDraw
    import chalice_plan as C
    C.COLOR = [("barrier", (215, 200, 240)), ("snow", (245, 248, 250)), ("white_wall", (240, 240, 240)), ("cracked", (58, 58, 64)), ("cobbled_deep", (86, 86, 92)), ("spruce", (110, 82, 48)), ("dark_oak", (66, 45, 24)), ("hay", (190, 160, 40)), ("coarse", (120, 85, 60))] + C.COLOR
    now = lambda x, y, z: v.get((x, y, z)) or S.get(x, y, z) or AIR; k = 9; sky = (225, 235, 245); b = BOX
    def view(w, h, f):
        I = np.zeros((h, w, 3), np.uint8)
        for j in range(h):
            for i in range(w): I[j, i] = f(i, j)
        return Image.fromarray(I).resize((w * k, h * k), 0)
    def front(i, j):
        x, y = b[0] + i, 122 - j
        for z in range(-606, -628, -1):
            s = now(x, y, z)
            if s != AIR and "barrier" not in s: c = np.array(C.colour(s), float); return tuple((c * (1 - 0.03 * min(12, -606 - z))).astype(int))
        return C.colour("barrier") if now(x, y, AXIS) != AIR else sky
    def top(i, j):
        x, z = b[0] + i, b[1] + j
        for y in range(116, 82, -1):
            s = now(x, y, z)
            if s != AIR and "barrier" not in s: c = np.array(C.colour(s), float); return tuple((c if y < 100 else c * 0.45 + 40).astype(int))
        return sky
    A = view(35, 40, front); T = view(35, 68, top); Q = view(68, 46, lambda i, j: sky if now(-881, 122 - j, b[1] + i) == AIR else C.colour(now(-881, 122 - j, b[1] + i)))
    W = Image.new("RGB", (A.width + 20 + T.width, max(T.height, A.height) + 30 + Q.height + 30), "white"); d = ImageDraw.Draw(W)
    W.paste(A, (0, 18)); d.text((4, 3), "from the south, x -900..-866, y 83..122 (violet: barrier for ever)", fill="black"); W.paste(T, (A.width + 20, 18)); d.text((A.width + 24, 3), "from above, z -644 (top) .. -577", fill="black")
    y = max(T.height, A.height) + 40; W.paste(Q, (0, y)); d.text((4, y - 14), "section x -881, z -644 (left) .. -577", fill="black")
    p = os.path.join(ROOT, "docs/reports/T-046/watch_plan.png"); os.makedirs(os.path.dirname(p), exist_ok=True); W.quantize(96).save(p, optimize=True)


if __name__ == "__main__":
    import watch_build; b, m = watch_build.build(); checks(b.S)
    if "--check" not in sys.argv: picture(b.v, b.S)
