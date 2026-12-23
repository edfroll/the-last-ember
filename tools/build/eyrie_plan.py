#!/usr/bin/env python3
"""T-044: the Eagle's Eyrie (Р2) and the silverfish mine: every number of the place on the frame of T-041. The pillar x -1025..-996,
z -493..-468 with its flat top on 140, the chasm 28 wide round it, the terrace on 140 (bonfire 21), the slope over bonfire 20.
Read by eyrie_build.py (blocks), eyrie_mine.py, eyrie_dp.py (datapack), eyrie_check.py, eyrie_routes.py. Feet = the first free level.

  python3 tools/build/eyrie_plan.py        the stop conditions of HQ and docs/reports/T-044/eyrie_plan.png (top view, two sections)"""
import hashlib, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worldblocks import World
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "server/build/r2")
AIR = "minecraft:air"
BOXES = {"eyrie": (-1056, -524, -964, -416, 60, 185), "eyrie_mine": (-1000, -444, -905, -326, 60, 185)}      # x1 z1 x2 z2 y1 y2; the same numbers in eyrie_step.sh
LIMIT = (-1070, -535, -905, -325)                  # the box of the task: nothing outside
D = np.load(os.path.join(OUT, "ground.npz")); GH, GW, GK = D["H"].astype(int), D["W"].astype(int), D["kind"].astype(int); X0, Z0 = int(D["x0"]), int(D["z0"])
KEY = hashlib.sha1(GH.tobytes() + GW.tobytes() + GK.tobytes()).hexdigest()
def gh(x, z): return int(GH[z - Z0, x - X0])
def gk(x, z): return int(GK[z - Z0, x - X0])


class Before:
    """the blocks of a box before the first run of this step on this frame (kept in <name>_before.npz)"""
    def __init__(self, name):
        self.b = b = BOXES[name]; f = os.path.join(OUT, name + "_before.npz")
        if not os.path.exists(f) or str(np.load(f)["key"]) != KEY:
            W = World(*b); pal = {}; A = np.zeros((b[5] - b[4] + 1, b[3] - b[1] + 1, b[2] - b[0] + 1), np.uint16)
            for y in range(A.shape[0]):
                for z in range(A.shape[1]):
                    for x in range(A.shape[2]): A[y, z, x] = pal.setdefault(W.get(x + b[0], y + b[4], z + b[1]) or AIR, len(pal))
            np.savez_compressed(f, a=A, p=np.array(list(pal)), key=np.array(KEY))
        d = np.load(f); self.a, self.p = d["a"], [str(s) for s in d["p"]]
    def inside(self, x, y, z): b = self.b; return b[0] <= x <= b[2] and b[1] <= z <= b[3] and b[4] <= y <= b[5]
    def get(self, x, y, z):
        if not self.inside(x, y, z): return None
        b = self.b; return self.p[self.a[y - b[4], z - b[1], x - b[0]]]


# ------------------------------------------------------------------ the fortress
PX1, PZ1, PX2, PZ2 = -1025, -493, -996, -468; TOP = 140; F = TOP + 1        # the pillar; the paving; the feet of the yard
BX = -1010; BZ1, BZ2 = -467, -440; BMID = -454                                 # the bridge: x, z (28 cells), its worn block
TW = (-1028, -490, -1020, -482); DECK = 164                                    # the tower 9 x 9; the feet on its top (its walls end at 165)
SP = (-1019, -475)                                                             # the axis of the spiral stair (inside 7 x 7, core 3 x 3)
GF = 99                                                                         # the feet in the grotto
GR = (-1012, -488, -997, -475)                                                 # the grotto 16 x 14
MOUTH = (-486, -478, 99, 105)                                                  # its mouth on the east side: z1 z2 y1 y2 (9 x 7)
BOWL = (-1001, 99, -482)                                                       # the cauldron
PERCH = [("n", -1006), ("n", -1014), ("e", -472)]                              # side, the middle of the perch
HUT = (-1025, -429, -1021, -425)
SEAT = (-1026, 141, -486); POLE = (-1026, 141, -484)
# ------------------------------------------------------------------ the old stair in the southern wall: lanes behind the face z -439
LA, LB = (-438, -437), (-435, -434); SF = 86                                  # the front lane (windows), the back lane; feet at the bottom
PAD = (-1017, -439, -1004, -426)
# ------------------------------------------------------------------ the mine: the middle line, feet
MF = 73; LEGS = [((-938, -361), (-938, -374)), ((-939, -374), (-962, -374)), ((-962, -375), (-962, -428)), ((-963, -428), (-994, -428)), ((-994, -429), (-994, -439))]
COPPER, INFEST = 50, 40; WARN_Z = -388; INF_Z = -393
WORK = [("n", -946, -376, 17), ("n", -954, -376, 15), ("w", -374, -964, 18), ("w", -383, -964, 17)]      # side workings: direction, line, first cell, length
FACE = (-958, -421, -943, -410); CRACK = (-416, -414)                         # the face 16 x 12, its infested wall x -960..-959, z
GRATE = (-995, -993, 86, 88, -439)
ORE = {"copper": 120, "iron": 20}; ORE_FACE = {"iron": 40, "gold": 30, "lapis": 24}


def line():
    c = []
    for (x1, z1), (x2, z2) in LEGS:
        dx, dz = np.sign(x2 - x1), np.sign(z2 - z1); x, z = x1, z1
        while True:
            c.append((x, z))
            if (x, z) == (x2, z2): break
            x, z = int(x + dx), int(z + dz)
    return c


def mine_feet():
    """the feet of every cell of the middle line: level to the end of the infested part, then 13 steps up to the floor of the chasm (86)"""
    c = line(); f = []; up = []; y = MF
    for i, (x, z) in enumerate(c):
        if z == -428 and -988 <= x <= -967 and y < 86 and (x + 967) % 8 not in (1, 2): y += 1; up.append(i)       # flights of 6 with a flat of 2
        f.append(y)
    if y != 86: raise SystemExit("the mine comes out at %d, not 86" % y)
    return c, f, up


def flights():
    """search: three equal flights to and fro behind the wall and a long one (with two landings) out to the terrace; 55 up. The upper end nearest
    to x -990, no cut of the pad or a trail, 6 blocks of rock to the way of the mine"""
    best = None; need = F - SF; M = [q for q in line() if q[1] <= -427]
    for e in range(-1016, -996):                        # the western cell of the eastern landing
        for n in range(8, 16):
            r = need - 3 * n
            if not 12 <= r <= 21: continue
            w = e - n - 3                               # the western landing w..w+2
            end = w + 3 + r + 6 - 1                     # the last step of the upper flight (two landings of 3)
            if w < -1028: continue
            if min(max(abs(q[0] - x) - 1, abs(q[1] + 436) - 3) for q in M for x in range(w, e + 3)) < 7: continue        # 6 whole blocks between (3 wide, below 100)
            if end - 6 <= PAD[2] + 1: continue           # the open end stays clear of the pad
            c = (abs(end + 991), abs(n - 12))
            if best is None or c < best[0]: best = (c, e, n, r, w, end)
    if best is None: raise SystemExit("STOP (HQ): the old stair does not fit")
    _, e, n, r, w, end = best; out = []; land = []; f = SF
    land.append((e, e + 2, SF, "AB"))
    for lane, d in ((LB, -1), (LA, 1), (LB, -1)):
        for i in range(n):
            f += 1; out.append(((e - 1 - i) if d < 0 else (w + 3 + i), lane, f, "west" if d < 0 else "east"))
        land.append((w, w + 2, f, "AB") if d < 0 else (e, e + 2, f, "AB"))
    x = w + 3; k = [r - 2 * (r // 3), r // 3, r // 3]
    for j, m in enumerate(k):
        for i in range(m): f += 1; out.append((x, LA, f, "east")); x += 1
        if j < 2: land.append((x, x + 2, f, "A")); x += 3
    return dict(steps=out, land=land, east=e, west=w, n=n, end=x - 1)


def checks(S=None):
    c, f, up = mine_feet(); fl = flights(); bad = []
    print("mine: %d cells, feet %d..%d; old stair: flights of %d, x %d..%d, comes out at x %d" % (len(c), f[0], f[-1], fl["n"], fl["west"], fl["east"] + 2, fl["end"]))
    if S:
        solid = lambda x, y, z: (S.get(x, y, z) or AIR).split("[")[0][10:] not in ("air", "cave_air", "water", "short_grass", "grass", "fern", "snow", "bush", "spruce_leaves", "vine", "tall_grass")
        w = 99; t = 99
        for i, ((x, z), y) in enumerate(zip(c, f)):
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    n = 0
                    while n < 40 and solid(x + dx, y + 3 + n, z + dz): n += 1
                    if i >= 14 and z > -438: w = min(w, n)
                    if gk(x + dx, z + dz) in (2, 3): t = min(t, gh(x + dx, z + dz) - (y + 3) + 1)
        print("rock over the drift from its 15th cell: at least %d (>= 6); under the trails %d (>= 8)" % (w, t))
        if w < 6 or t < 8: bad.append("rock over the drift")
    if bad: raise SystemExit("STOP (HQ): " + ", ".join(bad))
    return c, f, up, fl


def picture(v):
    """top view (highest block of the place over the ground of the frame) and two sections; v = the blocks of the step {(x, y, z): state}"""
    from PIL import Image, ImageDraw
    col = lambda s: (225, 235, 245) if s is None else next((c for k, c in (("iron_bars", (120, 120, 130)), ("lantern", (255, 220, 90)), ("gold", (240, 200, 60)), ("copper", (200, 120, 80)), ("iron_ore", (220, 180, 150)), ("lapis", (50, 80, 200)),
        ("infested", (150, 110, 150)), ("spruce", (140, 100, 60)), ("banner", (250, 250, 250)), ("cauldron", (60, 60, 200)), ("dripstone", (170, 130, 110)), ("calcite", (225, 225, 220)), ("rail", (90, 70, 60)), ("brick", (110, 112, 118)), ("cobble", (130, 132, 134)), ("stair", (95, 95, 100))) if k in s), (150, 152, 154))
    A, M = Before("eyrie"), Before("eyrie_mine")
    def at(x, y, z): s = v.get((x, y, z)); s = s if s is not None else (A.get(x, y, z) if A.inside(x, y, z) else M.get(x, y, z)); return None if s is None or s.split("[")[0] in (AIR, "minecraft:cave_air") else s
    x1, z1, x2, z2 = -1056, -524, -905, -326; k = 4; T = Image.new("RGB", ((x2 - x1 + 1) * k, (z2 - z1 + 1) * k)); P = T.load(); top = {}
    for (x, y, z), s in v.items():
        if s != AIR and y >= gh(x, z) - 1 and y > top.get((x, z), (-99,))[0]: top[(x, z)] = (y, s)
    low = {(x, z) for (x, y, z), s in v.items() if s == AIR and y < gh(x, z) - 2}
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            h = gh(x, z); g = max(0, min(255, int((h - 60) * 1.35))); c = (g, g, g) if gk(x, z) < 2 else (200, 170, 110)
            if (x, z) in low: c = (c[0] // 2 + 60, c[1] // 2, c[2] // 2 + 60)
            if (x, z) in top: c = col(top[(x, z)][1])
            for i in range(k):
                for j in range(k): P[(x - x1) * k + i, (z - z1) * k + j] = c
    def sect(cells, y1, y2):
        I = Image.new("RGB", (len(cells) * k, (y2 - y1 + 1) * k)); Q = I.load()
        for a, (x, z) in enumerate(cells):
            for y in range(y1, y2 + 1):
                c = col(at(x, y, z))
                for i in range(k):
                    for j in range(k): Q[a * k + i, (y2 - y) * k + j] = c
        return I
    S1 = sect([(BX, z) for z in range(-524, -415)], 76, 172); S2 = sect([(z[0], z[1]) for z in line()], 62, 150); S3 = sect([(x, LA[1]) for x in range(-1032, -984)], 76, 148); S4 = sect([(x, BOWL[2]) for x in range(-1034, -964)], 76, 172)
    W = max(T.width + 20 + max(S1.width, S2.width), S3.width + S4.width + 40); H = max(T.height, S1.height + S2.height + S3.height + 90) + 30; I = Image.new("RGB", (T.width + 20 + max(S1.width, S2.width, S3.width + S4.width + 20), max(T.height + 20, S1.height + S2.height + max(S3.height, S4.height) + 80)), "white"); d = ImageDraw.Draw(I)
    I.paste(T, (0, 20)); d.text((4, 4), "top view x %d..%d z %d..%d (purple: under the ground)" % (x1, x2, z1, z2), fill="black"); X = T.width + 20; y = 20
    d.text((X, y - 16), "section along the bridge x %d (north left), y 76..172" % BX, fill="black"); I.paste(S1, (X, y)); y += S1.height + 20
    d.text((X, y - 16), "section along the mine from the portal to the chasm, y 62..150", fill="black"); I.paste(S2, (X, y)); y += S2.height + 20
    d.text((X, y - 16), "the old stair (front lane) | the pillar at the bowl z %d" % BOWL[2], fill="black"); I.paste(S3, (X, y)); I.paste(S4, (X + S3.width + 20, y))
    p = os.path.join(ROOT, "docs/reports/T-044/eyrie_plan.png"); os.makedirs(os.path.dirname(p), exist_ok=True); I.quantize(64).save(p, optimize=True)


if __name__ == "__main__":
    checks(Before("eyrie_mine")); f = flights(); print(f["land"]); import eyrie_build; b, m = eyrie_build.build(); picture(b.v)
