#!/usr/bin/env python3
"""T-043: the plan of the Poison Caves and the Black Lake (Р2): where is air, where is water, how high the floors are, where the points stand.
No block is chosen here (black_water_build.py), nothing is written into the world.
  python3 tools/build/black_water_plan.py     -> the checks of the headquarters (stop on a failure) and docs/reports/T-043/black_water_plan.png
A column of a cave = {(x, z): [feet, ceil]}: feet in halves (x.5 = a bottom slab), ceil = the first solid block above. A flight of stairs: the
first step is level with the upper floor, the lower floor is one under the last step (no jumps both ways)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2
from lib import h as hsh
ROOT = r2.ROOT; OUT = os.path.join(ROOT, "server/build/r2")
BOX = (-972, -284, -800, -140); Y1, Y2 = 30, 110           # the box of the place; the levels its blocks can have
D = np.load(os.path.join(OUT, "ground.npz")); GH = D["H"].astype(int); X0, Z0 = int(D["x0"]), int(D["z0"])
def gh(x, z): return int(GH[z - Z0, x - X0])
WL = 52                                                      # the top block of every water (its surface is 52.9)
AIR, WATER = 1, 2
# the points (feet)
FIRE14, FIRE15 = (-845, 73, -190), (-930, 53, -195)
ISLE = (-920, -230); STONE = (-924, 59, -228); CANDLE = (-923, 60, -228); SWORD = (-900, -215)
PILES = [(-912, -201), (-912, -205), (-912, -209), (-916, -209), (-916, -213), (-916, -217), (-920, -217), (-920, -221)]
GRATE = (-921, 53, -190, -920, 55, -190)
POOL = (-842.5, -256.5, 10.4, 6.4); SUMP_ISLE = (-842, -257)
ARENA = (-861, -243, -846, -228)                             # 16 x 16 of diggable ground in the third hall (contract 5)


def noise(x, z, s, salt):
    fx, fz = x / s, z / s; ix, iz = math.floor(fx), math.floor(fz); u, v = fx - ix, fz - iz; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    q = lambda i, j: hsh(ix + i, salt, iz + j, 43)
    return (q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v
def low(x, z, r): return min(gh(x + i, z + j) for i in range(-r, r + 1) for j in range(-r, r + 1))
def rad(x, z, cx, cz, rx, rz, p): return (abs((x - cx) / rx) ** p + abs((z - cz) / rz) ** p) ** (1 / p)


class Level:
    """one storey: the columns, the stairs {(x, y, z): facing uphill}, the columns whose height is fixed (paths, pads)"""
    def __init__(self, base): self.base = base; self.c = {}; self.st = {}; self.fix = set()
    def blob(self, cx, cz, rx, rz, top, p=2.6, salt=1, flat=False):
        for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
            for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                r = rad(x, z, cx, cz, rx, rz, p) / (0.86 + 0.14 * noise(x, z, 4, salt))
                if r > 1: continue
                c = self.base + 3 + (top - self.base - 3) * math.sqrt(max(0.0, 1 - r ** 3)) - 1.6 * noise(x, z, 3, salt + 50)
                f = self.base + (0 if flat else round((noise(x, z, 7, salt + 90) - 0.5) * 2.6) / 2)
                o = self.c.get((x, z)); c = min(top, max(self.base + 4, round(c)))
                self.c[(x, z)] = [f, c] if o is None else [o[0], max(o[1], c)]
    def way(self, pts, w, high, feet=None):
        """a passage: straight pieces between the points, w wide, `high` over the floor"""
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            k = max(abs(ax - bx), abs(az - bz), 1)
            for i in range(2 * k + 1):
                px, pz = ax + (bx - ax) * i / (2 * k), az + (bz - az) * i / (2 * k)
                for x in range(math.ceil(px - w / 2), math.ceil(px + w / 2)):
                    for z in range(math.ceil(pz - w / 2), math.ceil(pz + w / 2)):
                        f = self.base if feet is None else feet; o = self.c.get((x, z)); t = math.floor(f) + high
                        self.c[(x, z)] = [f, max(t, o[1]) if o else t]; self.fix.add((x, z))
    def flat(self, x1, z1, x2, z2, feet, top=None):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                o = self.c.get((x, z)); self.c[(x, z)] = [feet, max(top or 0, o[1] if o else 0)]; self.fix.add((x, z))
    def flight(self, a, d, n, across, feet, high):
        """n steps from the cell a on in the direction d (down); across = the columns of its width at every step"""
        up = {(1, 0): "west", (-1, 0): "east", (0, 1): "north", (0, -1): "south"}[d]
        for i in range(n):
            for q in across:
                x, z = (a[0] + d[0] * i, q) if d[0] else (q, a[1] + d[1] * i); y = feet - 1 - i; o = self.c.get((x, z))
                self.c[(x, z)] = [y + 1, max(y + 1 + high, o[1] if o else 0)]; self.st[(x, y, z)] = up; self.fix.add((x, z))
    def relax(self):
        """no step over half a block between neighbours: the free columns follow the fixed ones"""
        todo = True
        while todo:
            todo = False
            for (x, z), v in self.c.items():
                if (x, z) in self.fix: continue
                nb = [self.c[q][0] for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if q in self.c and not any((q[0], yy, q[1]) in self.st for yy in range(math.floor(self.c[q][0]) - 1, math.floor(self.c[q][0]) + 1))]
                if not nb: continue
                lo, hi = max(nb) - 0.5, min(nb) + 0.5
                f = v[0] if lo <= v[0] <= hi else (lo + hi) / 2 if lo > hi else min(max(v[0], lo), hi)
                f = round(f * 2) / 2
                if f != v[0]: v[0] = f; todo = todo or lo <= hi


def caves():
    """the three storeys, the entrance, the flooded passage"""
    L1, L2, L3, E, P = Level(73), Level(62), Level(53), Level(85), Level(50)
    # the entrance: a crack 3 x 6 in the wall of the valley, 12 steps down
    E.flat(-850, -161, -848, -157, 85, 91); E.flight((-849, -162), (0, -1), 12, (-850, -849, -848), 85, 5); E.flat(-850, -177, -848, -174, 73, 79)
    # storey 1: three grottoes, the bonfire in the last one
    L1.blob(-859, -180, 7.4, 7.4, 80, salt=11); L1.blob(-858, -200, 8.4, 8.4, 82, salt=12); L1.blob(-844.5, -189, 10.4, 10.4, 82, salt=13, p=3)
    L1.way([(-849, -175), (-856, -177)], 3, 5); L1.way([(-859, -184), (-858, -196)], 4, 5); L1.way([(-853, -198), (-847, -195)], 4, 5)
    L1.flat(-850, -194, -839, -183, 73, 80)
    # the threshold: a funnel, 11 steps down, its sides lean in
    T = Level(62)
    for i in range(11):
        z = -200 - i
        for dx in range(-5, 6):
            k = max(0, abs(dx) - 1); wob = noise(dx + 40, z, 2.5, 21)
            if k > 1.2 + 3 * noise(z, dx > 0, 3, 22) + (2 - i * 0.3 if i < 7 else 0): continue
            T.c[(-839 + dx, z)] = [73 - i + (0 if k == 0 else math.floor(k * 1.2 + wob)), 80 - i + (2 if k == 0 else round(wob))]; T.fix.add((-839 + dx, z))
    T.flight((-839, -200), (0, -1), 11, (-840, -839, -838), 73, 7)
    L1.way([(-841, -195), (-839, -198)], 4, 6); L1.flat(-840, -199, -838, -197, 73, 80)
    # storey 2: the first hall, the nest (a dead end), the third and largest one
    L2.blob(-842, -218, 9.4, 7.4, 69, salt=31); L2.blob(-821, -223, 8.4, 8.4, 68, salt=32); L2.blob(-853, -235, 14.4, 10.4, 72, p=3.4, salt=33)
    L2.flat(-840, -212, -838, -211, 62, 69); L2.way([(-835, -219), (-827, -222)], 3, 4); L2.way([(-845, -222), (-849, -229)], 5, 5)
    L2.flat(*ARENA, 62); L2.way([(-843, -236), (-834, -237)], 3, 5); L2.flat(-835, -239, -833, -236, 62, 67)
    # storey 3: the sump, its pool and islet, the dry path along the southern wall
    L3.blob(-848, -255, 18.4, 10.4, 60, p=3.6, salt=41, flat=True); L3.flight((-834, -240), (0, -1), 9, (-835, -834, -833), 62, 5)
    L3.way([(-834, -249), (-862, -248)], 3, 5); L3.way([(-859, -249), (-860, -250)], 2, 5)
    pool = {(x, z) for (x, z) in L3.c if rad(x, z, *POOL, 4) <= 1 and (x, z) not in L3.fix}
    isle = {(x, z) for x in range(SUMP_ISLE[0] - 2, SUMP_ISLE[0] + 3) for z in range(SUMP_ISLE[1] - 1, SUMP_ISLE[1] + 3) if abs(x - SUMP_ISLE[0]) < 2 or z not in (SUMP_ISLE[1] - 1, SUMP_ISLE[1] + 2)}
    for c in pool - isle: L3.c[c][0] = 50 if all((c[0] + i, c[1] + j) in pool for i in (-1, 0, 1) for j in (-1, 0, 1)) else 51
    walk = [(x, SUMP_ISLE[1]) for x in range(min(x for x, z in pool), SUMP_ISLE[0] - 2)]
    gaps = [walk[len(walk) // 3], walk[2 * len(walk) // 3 + 0]]
    # the flooded passage: half steps down into the water, 14 long, 8 of them without air
    for i in range(6): L3.flat(-861 - i, -250, -861 - i, -249, 52.5 - 0.5 * i, 57 if i < 4 else 56)
    for x in range(-880, -866): P.flat(x, -250, x, -249, 50, 53 if -877 <= x <= -870 else 56)
    return dict(E=E, L1=L1, T=T, L2=L2, L3=L3, P=P), dict(pool=pool - isle, pool_all=pool, isle=isle, walk=walk, gaps=gaps)


def lake():
    """the cave of the lake: columns [feet of the bed / shore, ceil], what is shallow"""
    K = Level(41); cx, cz = ISLE; land, side = set(), set()
    ins = {}
    for x in range(-960, -879):
        for z in range(-270, -189):
            r = rad(x, z, cx, cz, 40, 40, 4) / (0.955 + 0.045 * noise(x, z, 5, 61))
            if r <= 1 or (-948 <= x <= -892 and -196 <= z <= -191): ins[(x, z)] = min(r, 1)
    for z in range(-197, -190):                              # the ends of the shore are ragged
        for x in list(range(-951, -948)) + list(range(-891, -888)):
            if noise(x, z, 3, 62) > 0.4: ins.setdefault((x, z), 1)
    pad = {(x, z) for x in range(FIRE15[0] - 5, FIRE15[0] + 7) for z in range(FIRE15[2] - 4, FIRE15[2] + 8)}
    for c in pad: ins.setdefault(c, 1)
    xmax = {}
    for x, z in ins: xmax[z] = max(xmax.get(z, -999), x)
    for x, z in ins:
        if z >= -196 or (x, z) in pad: land.add((x, z))
        elif -256 <= z <= -244 and x >= -887: land.add((x, z))
        elif -244 < z < -196 and x > xmax[z] - 3: side.add((x, z))
    ring = {}                                                # feet of the shallows: half a block down for every cell off the land
    for S, f0, n in ((land, 53, 3), (side, 52, 1)):
        for x, z in S:
            for i in range(-n, n + 1):
                for j in range(-n, n + 1):
                    q = (x + i, z + j)
                    if q in ins and q not in land: ring[q] = max(ring.get(q, 0), f0 - 0.5 * max(abs(i), abs(j)))
    ring = {q: f for q, f in ring.items() if f >= 51.5}
    # the island: 14 x 12, stairs along its southern side, the flat top on the west
    ix1, iz1 = cx - 7, cz - 6; isle = {}
    for x in range(ix1 - 2, ix1 + 16):
        for z in range(iz1 - 2, iz1 + 14):
            dx, dz = max(ix1 - x, x - ix1 - 13, 0), max(iz1 - z, z - iz1 - 11, 0); d = max(dx, dz)
            if d: isle[(x, z)] = 52.5 - 0.5 * d; continue
            r = rad(x, z, cx - 2.5, cz + 1, 8.6, 7.2, 3); e = min(x - ix1, ix1 + 13 - x, z - iz1)
            isle[(x, z)] = 59 if (x <= cx - 2 and z >= cz - 2 and x > ix1) else min(59, 53 + math.floor(max(0, min(5.4, e * 1.5 + 2 * noise(x, z, 3, 63) - 0.4))))
    top = {(x, z) for (x, z), f in isle.items() if f == 59}
    for c, f in isle.items(): isle[c] = f
    piles = {(px + i, pz + j) for px, pz in PILES for i in (-1, 0, 1) for j in (-1, 0, 1)}
    links = set()
    for (ax, az), (bx, bz) in zip(PILES, PILES[1:]):
        links.add(((ax + bx) // 2, (az + bz) // 2))
    firm = set(ring) | set(isle) | land; dist = {}
    q = [c for c in firm]; dist.update({c: 0 for c in q})
    while q:
        n = []
        for x, z in q:
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c = (x + i, z + j)
                if c in ins and c not in dist: dist[c] = dist[(x, z)] + 1; n.append(c)
        q = n
    for (x, z), r in ins.items():
        c = min(75, 59 + 16 * math.sqrt(max(0, 1 - r * r)) - 1.5 * noise(x, z, 4, 64)); c = max(56 if (x, z) not in pad else 60, min(round(c), low(x, z, 2) - 41))
        f = 53 if (x, z) in land else isle.get((x, z)) or ring.get((x, z)) or 41 + max(0, [0, 6, 4, 2, 1][min(dist[(x, z)], 4)] if dist[(x, z)] < 5 else 0) + round(1.4 * noise(x, z, 6, 65) - 0.7)
        K.c[(x, z)] = [f, c]
    K.flight((cx + 5, 0), (-1, 0), 0, (), 59, 9)
    for i in range(7):                                       # up to the west
        for z in (iz1 + 10, iz1 + 11): x = cx + 5 - i; K.c[(x, z)][0] = 53 + i; K.st[(x, 52 + i, z)] = "west"
    for z in (iz1 + 10, iz1 + 11): K.c[(cx + 6, z)][0] = 52
    for x in range(-886, -879):                              # the flooded passage comes up through the ledge
        for z in (-250, -249): K.c[(x, z)] = [min(53, 50.5 + 0.5 * (-881 - x)) if x <= -881 else 50, max(56, K.c.get((x, z), [0, 56])[1])]
    return K, dict(land=land, side=side, ring=ring, isle=isle, top=top, piles=piles, links=links, pad=pad, ins=ins)


def stair():
    """the dry way from black_door: three flights in the rock south of the lake"""
    S = Level(53)
    S.flat(-934, -186, -933, -185, 85, 88); S.flight((-932, 0), (1, 0), 11, (-186, -185), 85, 3); S.flat(-921, -186, -919, -182, 74, 77)
    S2 = Level(53); S2.flight((-922, 0), (-1, 0), 11, (-183, -182), 74, 3); S2.flat(-935, -183, -933, -179, 63, 66); S2.flight((-932, 0), (1, 0), 10, (-180, -179), 63, 3)
    S3 = Level(53); S3.flat(-922, -180, -920, -179, 53, 56); S3.flat(-921, -190, -920, -181, 53, 56)
    return dict(S1=S, S2=S2, S3=S3)


class Plan:
    def __init__(self):
        self.lv, self.cv = caves(); K, self.lk = lake(); self.lv["K"] = K; self.lv.update(stair())
        for n in ("L1", "L2"): self.lv[n].relax()             # (storey 3 is level but for its pool)
        nx, nz, ny = BOX[2] - BOX[0] + 1, BOX[3] - BOX[1] + 1, Y2 - Y1 + 1
        self.A = np.zeros((ny, nz, nx), np.uint8); self.lev = np.full((ny, nz, nx), "", dtype="U2"); self.st = {}; self.slab = {}
        for n, L in self.lv.items():
            for (x, z), (f, c) in L.c.items():
                for y in range(math.floor(f), c): self.put(x, y, z, AIR, n)
        for n, L in self.lv.items():
            self.st.update(L.st)
            for (x, z), (f, c) in L.c.items():
                if (x, math.floor(f) - 1, z) in L.st: continue
                if f != math.floor(f): self.slab[(x, math.floor(f), z)] = n
        for p in list(self.st) + list(self.slab): self.put(*p, 0, "")
        # water: the lake, the passage with its steps, the pool of the sump
        for (x, z), (f, c) in list(self.lv["K"].c.items()) + list(self.lv["P"].c.items()): self.wet(x, z, f)
        for c in self.cv["pool"]: self.wet(*c, self.lv["L3"].c[c][0])
        for i in range(6):
            for z in (-250, -249): self.wet(-861 - i, z, self.lv["L3"].c[(-861 - i, z)][0])
    def put(self, x, y, z, v, n=None):
        i = (y - Y1, z - BOX[1], x - BOX[0]); self.A[i] = v
        if n is not None: self.lev[i] = n
    def at(self, x, y, z):
        if not (BOX[0] <= x <= BOX[2] and BOX[1] <= z <= BOX[3] and Y1 <= y <= Y2): return 0
        return int(self.A[y - Y1, z - BOX[1], x - BOX[0]])
    def wet(self, x, z, f):
        for y in range(math.floor(f), WL + 1):
            if self.at(x, y, z) == AIR: self.put(x, y, z, WATER)
    def deep(self, x, z):
        """a column of the lake where the water takes its price"""
        L = self.lk; return (x, z) in L["ins"] and (x, z) not in L["land"] and (x, z) not in L["ring"] and (x, z) not in L["isle"] and (x, z) not in L["piles"] and (x, z) not in L["links"] and self.at(x, WL, z) == WATER and not (x >= -887 and -251 <= z <= -248)
    def checks(self):
        r = []; bad = lambda t, ok: r.append((ok, t))
        ys, zs, xs = np.nonzero(self.A); xs = xs + BOX[0]; zs = zs + BOX[1]; ys = ys + Y1
        bad("the cavities lie inside the box with 6 blocks to spare: x %d..%d z %d..%d y %d..%d" % (xs.min(), xs.max(), zs.min(), zs.max(), ys.min(), ys.max()),
            xs.min() >= BOX[0] + 6 and xs.max() <= BOX[2] - 6 and zs.min() >= BOX[1] + 6 and zs.max() <= BOX[3] - 6)
        for n, need, txt in (("L1", 14, "storey 1"), ("T", 14, "the threshold"), ("L2", 14, "storey 2"), ("L3", 14, "storey 3"), ("P", 14, "the passage"), ("K", 40, "the lake")):
            m = min((gh(x, z) - c + 1, x, z) for (x, z), (f, c) in self.lv[n].c.items()); bad("rock over %s: %d (>= %d) at %s" % (txt, m[0], need, m[1:]), m[0] >= need)
        for n in ("S1", "S2", "S3"):
            m = min((gh(x, z) - c + 1, x, z) for (x, z), (f, c) in self.lv[n].c.items()); bad("rock over the dry stairs %s: %d (>= 3) at %s" % (n, m[0], m[1:]), m[0] >= 3)
        cav = np.isin(self.lev, ["E", "L1", "T", "L2", "L3"]) & (self.A > 0); lk = (self.lev == "K") & (self.A > 0) | np.isin(self.lev, ["S1", "S2", "S3"]) & (self.A > 0)
        a = np.nonzero(cav.any(0)); b = np.nonzero(lk.any(0)); d = min(max(abs(int(i) - b[1]).min() if 0 else np.maximum(abs(b[1] - i), abs(b[0] - j)).min(), 0) for j, i in zip(*a)) - 1
        bad("rock between the caves and the lake: %d (>= 10)" % d, d >= 10)
        w = [x for x in range(-880, -866) if self.lv["P"].c[(x, -250)][1] == 53]; bad("the passage: 14 long, %d without air (<= 9)" % len(w), len(w) <= 9)
        # storeys do not touch each other but where they should: the slab of rock between storey 1 and 2, 2 and 3
        for a, b, need in (("L1", "L2", 2), ("L2", "L3", 2), ("S1", "S3", 3), ("S2", "S3", 3), ("S1", "K", 3), ("S2", "K", 3)):
            m = [self.lv[a].c[c][0] - 1 - self.lv[b].c[c][1] for c in self.lv[a].c if c in self.lv[b].c and c not in self.lv["T"].c]
            bad("rock between %s and %s: %s" % (a, b, min(m) if m else "not one over the other"), not m or min(m) >= need - 1)
        turns = sum((a[0] - b[0] != 0) != (b[0] - c[0] != 0) for a, b, c in zip(PILES, PILES[1:], PILES[2:])); bad("the hidden bridge: %d piles, %d turns (>= 4)" % (len(PILES), turns), len(PILES) == 8 and turns >= 4)
        bad("the pads: rock or shore under them, the vault over bonfire 15: %d (>= 6)" % (min(self.lv["K"].c[c][1] for c in self.lk["pad"]) - 53), min(self.lv["K"].c[c][1] for c in self.lk["pad"]) - 53 >= 6)
        a = self.lv["L2"].c; ok = all(a.get((x, z), [0])[0] == 62 for x in range(ARENA[0], ARENA[2] + 1) for z in range(ARENA[1], ARENA[3] + 1)); bad("16 x 16 of level floor in the third hall", ok)
        bad("columns of deep water %d, of the shallows %d" % (sum(self.deep(x, z) for x, z in self.lk["ins"]), len(self.lk["ring"])), True)
        return r


def picture(P, path):
    from PIL import Image, ImageDraw, ImageFont
    s = 6; W, H = BOX[2] - BOX[0] + 1, BOX[3] - BOX[1] + 1; im = Image.new("RGB", (W * s + 20, (H + 95) * s + 40), "#1b1d20"); d = ImageDraw.Draw(im)
    try: ft = ImageFont.truetype("DejaVuSans.ttf", 13)
    except OSError: ft = ImageFont.load_default()
    col = {"E": (150, 140, 120), "L1": (120, 170, 80), "T": (150, 150, 70), "L2": (150, 130, 60), "L3": (110, 110, 60), "P": (60, 120, 160), "K": (40, 60, 66), "S1": (170, 150, 140), "S2": (150, 130, 120), "S3": (130, 110, 100)}
    px = lambda x, z: (10 + (x - BOX[0]) * s, 24 + (z - BOX[1]) * s)
    for n in ("K", "P", "L3", "L2", "T", "L1", "E", "S3", "S2", "S1"):
        L = P.lv[n]
        for (x, z), (f, c) in L.c.items():
            k = 1 + (f - L.base) * (0.02 if n != "K" else 0.09); q = tuple(int(max(0, min(255, v * k))) for v in col[n])
            if n == "K" and P.deep(x, z): q = (14, 22, 30)
            if n == "L3" and (x, z) in P.cv["pool"]: q = (60, 120, 30)
            a = px(x, z); d.rectangle([a[0], a[1], a[0] + s - 1, a[1] + s - 1], fill=q)
            if any((x, y, z) in L.st for y in (math.floor(f) - 1,)): d.line([a[0], a[1], a[0] + s - 1, a[1] + s - 1], fill=(230, 220, 200))
    for x, z in P.lk["piles"] | P.lk["links"]: a = px(x, z); d.rectangle([a[0], a[1], a[0] + s - 2, a[1] + s - 2], fill=(110, 150, 170))
    def mark(x, z, t, c="#ffd27a"): a = px(x, z); d.ellipse([a[0] - 3, a[1] - 3, a[0] + 8, a[1] + 8], outline=c); d.text((a[0] + 10, a[1] - 6), t, fill=c, font=ft)
    mark(FIRE14[0], FIRE14[2], "14"); mark(FIRE15[0], FIRE15[2], "15"); mark(STONE[0], STONE[2], "камень"); mark(*SWORD, "меч 7"); mark(GRATE[0], GRATE[2], "решётка"); mark(*SUMP_ISLE, "сундук 2"); mark(-821, -223, "сундук 1"); mark(-849, -157, "вход"); mark(-934, -184, "дверь"); mark(-853, -235, "зал 3")
    d.text((10, 4), "T-043: вид сверху (1 клетка = 6 px, север вверху); ниже разрез по z (все полости, вид с востока, черта = склон над ними)", fill="#dddddd", font=ft)
    y0 = 24 + (H + 85) * s; sy = lambda y: y0 - (y - 34) * s
    for n in ("K", "S3", "S2", "S1", "P", "L3", "L2", "T", "L1", "E"):
        for (x, z), (f, c) in P.lv[n].c.items():
            a = 10 + (z - BOX[1]) * s; d.rectangle([a, sy(c) , a + s - 1, sy(f)], fill=col[n])
    for z in range(BOX[1], BOX[3] + 1):
        for rng, c in ((range(-868, -811, 4), "#9fe07a"), (range(-960, -879, 4), "#7fc4ff")):
            y = min(gh(x, z) for x in rng); a = 10 + (z - BOX[1]) * s
            if y < 118: d.rectangle([a, sy(y), a + s - 1, sy(y) + 2], fill=c)
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)


def main():
    P = Plan(); R = P.checks()
    for ok, t in R: print(("ok   " if ok else "STOP ") + t)
    picture(P, os.path.join(ROOT, "docs/reports/T-043/black_water_plan.png"))
    if not all(ok for ok, t in R): raise SystemExit("the plan does not hold: ask the headquarters")
    return P
if __name__ == "__main__": main()
