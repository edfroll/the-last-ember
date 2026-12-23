#!/usr/bin/env python3
"""T-043: the blocks of the Poison Caves and the Black Lake (Р2) from the plan (black_water_plan.py). Run by tools/build/black_water_step.sh.
  python3 tools/build/black_water_build.py   -> server/build/r2/black_water.txt (tools/blockwriter.sh apply), black_water.json (the points: datapack,
      tests, bot, shots), tools/build/black_water_swords.json, and through black_water_dp.py the datapack, the lines of the zones, of the
      bonfires 14 and 15, of the voids, of the key, of the biomes; swords/gen/* (landmarks_dp)
The rock as it was before the first run is kept in server/build/r2/black_water_before.npz: only it decides which natural hollows, gravel and
water round the caves become rock. The relief of the mountain does not change: the only blocks at the surface are the two doors."""
import hashlib, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import black_water_plan as BP, connect
from castle_build import PatchMix
from black_water_plan import BOX, Y1, Y2, AIR, WATER, WL, noise, gh, Plan
from lib import B, Mix, h as hsh, stairs, slab
from worldblocks import World
ROOT, OUT = BP.ROOT, BP.OUT
A_ = "minecraft:air"; W_ = "minecraft:water[level=0]"
KEY = hashlib.sha1(b"".join(BP.D[k].astype(int).tobytes() for k in ("H", "W", "kind"))).hexdigest()
class Rock(PatchMix, Mix):
    """natural rock: patches 2..5 across, accepted by lib.B.set like a Mix; masonry and the blade stay a plain Mix"""


PAL = {
    "E": Rock({"stone": 50, "andesite": 20, "mossy_cobblestone": 12, "cobblestone": 10, "moss_block": 8}, salt=4301),
    "L1": Rock({"moss_block": 35, "stone": 25, "clay": 10, "rooted_dirt": 10, "tuff": 10, "calcite": 10}, salt=4302),
    "L2": Rock({"tuff": 30, "cobbled_deepslate": 20, "mud": 15, "moss_block": 10, "sculk": 10, "brown_mushroom_block": 10, "mushroom_stem": 5}, salt=4303),
    "L3": Rock({"deepslate": 35, "mud": 25, "tuff": 20, "sculk": 10, "bone_block": 10}, salt=4304),
    "P": Rock({"deepslate": 65, "dripstone_block": 35}, salt=4305),
    "K": Rock({"deepslate": 45, "cobbled_deepslate": 20, "smooth_basalt": 15, "tuff": 10, "blackstone": 10}, salt=4306),
    "BED": Rock({"mud": 45, "black_concrete": 30, "deepslate": 25}, salt=4307),
    "SHORE": Rock({"mud": 40, "deepslate": 35, "cobbled_deepslate": 15, "smooth_basalt": 10}, salt=4308),
    "ISLE": Rock({"smooth_basalt": 60, "blackstone": 40}, salt=4309),
    "S": Mix({"deepslate_bricks": 45, "cracked_deepslate_bricks": 20, "cobbled_deepslate": 25, "deepslate": 10}, salt=4310),
    "BLADE": Mix({"polished_andesite": 65, "andesite": 35}, salt=4311),
    "ARENA": Rock({"mud": 45, "moss_block": 25, "rooted_dirt": 30}, salt=4312),
}
PAL["T"] = PAL["L2"]
SLAB = {"E": "cobblestone_slab", "L1": "tuff_slab", "T": "tuff_slab", "L2": "tuff_slab", "L3": "cobbled_deepslate_slab", "K": "cobbled_deepslate_slab", "P": "cobbled_deepslate_slab"}
STAIR = {"E": "cobblestone_stairs", "T": "tuff_stairs", "L3": "cobbled_deepslate_stairs", "K": "blackstone_stairs", "S1": "deepslate_brick_stairs", "S2": "deepslate_brick_stairs", "S3": "deepslate_brick_stairs"}
FILLIN = ("air", "water", "lava", "gravel", "sand", "clay", "vine", "dripstone", "moss", "azalea", "spore", "glow_lichen", "roots", "grass", "sculk", "leaves", "log", "snow", "ice")


class Before:
    def __init__(self):
        f = os.path.join(OUT, "black_water_before.npz")
        if not os.path.exists(f) or str(np.load(f)["key"]) != KEY:
            W = World(BOX[0], BOX[1], BOX[2], BOX[3], Y1, Y2); pal = {}; A = np.zeros((Y2 - Y1 + 1, BOX[3] - BOX[1] + 1, BOX[2] - BOX[0] + 1), np.uint16)
            for y in range(A.shape[0]):
                for z in range(A.shape[1]):
                    for x in range(A.shape[2]): A[y, z, x] = pal.setdefault(W.get(x + BOX[0], y + Y1, z + BOX[1]) or A_, len(pal))
            np.savez_compressed(f, a=A, p=np.array(list(pal)), key=np.array(KEY))
        d = np.load(f); self.a, self.p = d["a"], [str(s) for s in d["p"]]
    def get(self, x, y, z):
        if not (BOX[0] <= x <= BOX[2] and BOX[1] <= z <= BOX[3] and Y1 <= y <= Y2): return None
        return self.p[self.a[y - Y1, z - BOX[1], x - BOX[0]]]


def wslab(n, w=True, t="bottom"): return "minecraft:%s[type=%s,waterlogged=%s]" % (n, t, "true" if w else "false")
def dilate(M, r):
    for ax in range(3):
        o = M.copy()
        for i in range(1, r + 1):
            for s in (i, -i):
                q = np.roll(M, s, ax); k = [slice(None)] * 3; k[ax] = slice(0, s) if s > 0 else slice(s, None); q[tuple(k)] = False; o |= q
        M = o
    return M


class Build:
    def __init__(self):
        self.P = P = Plan(); self.R = P.checks()
        assert all(ok for ok, t in self.R), [t for ok, t in self.R if not ok]
        self.b = B("black_water"); self.S = Before(); self.meta = {}; self.used = set()
        self.ponds()
        self.shell(); self.surfaces()
        for f in (self.doors, self.storey1, self.storey2, self.sump, self.lake, self.isle, self.bridge, self.shore, self.sword, self.stairs): f()
        # the points of the passage
        self.meta["passage"] = {"east": [-859.5, 53, -249], "west": [-887.5, 53, -249], "box": [-880, 50, -250, -867, 52, -249]}
        self.steps()
        connect.connect(self.b)
    def steps(self):
        """mud is 7/8 high, so a half step beside it is 5/8: more than a walker climbs without a jump. The ground next to a slab or a stair is a full block"""
        v = self.b.v; a = BP.ARENA; n = 0
        for (x, y, z), s in list(v.items()):
            if s != "minecraft:mud": continue
            if any("_slab[type=bottom" in (q := v.get((x + i, y + 1, z + j), "")) or "_stairs[" in q for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j):
                v[(x, y, z)] = "minecraft:rooted_dirt" if a[0] - 2 <= x <= a[2] + 2 and a[1] - 2 <= z <= a[3] + 2 and 59 <= y <= 61 else "minecraft:deepslate" if y < 56 else "minecraft:tuff"; n += 1
        self.meta["steps"] = n
    # ---- helpers
    def lv(self, n): return self.P.lv[n]
    def feet(self, n, x, z): return self.lv(n).c[(x, z)][0]
    def ceil(self, n, x, z): return self.lv(n).c[(x, z)][1]
    def free(self, x, y, z): return self.b.get(x, y, z) in (A_, None) and self.P.at(x, y, z) == AIR
    def nook(self, n, x0, z0, gap=0, high=2, wall=True, inside=None, skip=()):
        """the nearest free column of a storey at its own level next to a wall, off the paths"""
        L = self.lv(n); best = None
        for (x, z), (f, c) in L.c.items():
            if (x, z) in L.fix or f != math.floor(f) or c - f < high or (inside and not inside(x, z)): continue
            if any(max(abs(x - u[0]), abs(z - u[1])) <= gap for u in self.used if u[2] == n): continue
            if self.P.at(x, int(f) - 1, z) != 0 or not self.free(x, int(f), z): continue
            nb = [(x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)]; w = sum(self.P.at(q[0], int(f), q[1]) == 0 for q in nb); fr = sum(q in L.c and abs(L.c[q][0] - f) <= 0.5 for q in nb)
            if wall and not (w >= 1 and fr >= 2) or not wall and w: continue
            d = math.hypot(x - x0, z - z0)
            if best is None or d < best[0]: best = (d, x, int(f), z)
        d, x, f, z = best; self.used.add((x, z, n)); return x, f, z
    def side(self, x, y, z, n):
        """the free side of a column (a chest or a barrel looks there)"""
        for d, (i, j) in {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}.items():
            if self.P.at(x + i, y, z + j) == AIR: return d
        return "south"
    def common(self, n, x0, z0):
        x, y, z = self.nook(n, x0, z0, 1); self.b.set(x, y, z, 'minecraft:barrel[facing=%s,open=false]{LootTable:"last_ember:chests/r2/common"}' % self.side(x, y, z, n)); self.meta.setdefault("common", []).append([x, y, z])
    def hang(self, n, x, z, length, tip, mid, keep=3):
        f, c = self.lv(n).c[(x, z)]; k = min(length, int(c - math.ceil(f) - keep))
        if k < 1 or any(not self.free(x, c - 1 - i, z) for i in range(k)): return False
        for i in range(k): self.b.set(x, c - 1 - i, z, tip if i == k - 1 else mid)
        return True
    def drip(self, x, z, c, n, up=False):
        """a pointed stalactite of n under the ceiling c (its first solid block)"""
        for i in range(n):
            k = n - 1 - i; t = "tip" if k == 0 else "frustum" if k == 1 else "base" if i == 0 else "middle"; y = c + i if up else c - 1 - i
            if self.P.at(x, y, z) == 0: return
            self.b.set(x, y, z, "minecraft:pointed_dripstone[thickness=%s,vertical_direction=%s,waterlogged=%s]" % (t, "up" if up else "down", "true" if self.P.at(x, y, z) == WATER else "false"))
    # ---- the rock and the hollows
    def ponds(self):
        """two small ponds in the grottoes of storey 1: 2 deep, a clay rim at the level of the floor"""
        P = self.P; L = P.lv["L1"]; self.pond = {}
        for cx, cz, r in ((-862, -202, 2.6), (-863, -180, 1.9)):
            for (x, z), v in L.c.items():
                d = math.hypot(x - cx, z - cz)
                if d > r + 1.5 or (x, z) in L.fix: continue
                if (x, 72, z) in P.slab: P.put(x, 72, z, 0, ""); del P.slab[(x, 72, z)]
                if (x, 73, z) in P.slab: del P.slab[(x, 73, z)]; P.put(x, 73, z, AIR, "L1")
                P.put(x, 72, z, 0, ""); v[0] = 73
                inner = d <= r and all(math.hypot(x + i - cx, z + j - cz) <= r + 1.5 and (x + i, z + j) in L.c or math.hypot(x + i - cx, z + j - cz) > r + 1.5 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if inner:
                    for y in (71, 72): P.put(x, y, z, WATER, "L1")
                    self.pond[(x, z)] = 71; v[0] = 71
                else: self.pond[(x, z)] = None
    def shell(self):
        """6 blocks round every hollow only rock of ours: natural air, water, lava, gravel in the snapshot become rock (never at the surface)"""
        P = self.P; M = dilate(P.A > 0, 6) & (P.A == 0); n = 0; isin = np.array([any(w in s for w in FILLIN) for s in self.S.p]); bad = M & isin[self.S.a]
        for j, k, i in zip(*np.nonzero(bad)):
            x, y, z = int(i) + BOX[0], int(j) + Y1, int(k) + BOX[1]
            if y >= gh(x, z): continue
            self.b.set(x, y, z, "minecraft:deepslate" if y < 60 else "minecraft:stone"); n += 1
        self.meta["filled"] = n
    def surfaces(self):
        P, b = self.P, self.b; lake = P.lk
        near = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)]
        ys, zs, xs = np.nonzero(P.A); cells = [(int(x) + BOX[0], int(y) + Y1, int(z) + BOX[1]) for x, y, z in zip(xs, ys, zs)]; skin = {}
        for x, y, z in cells:
            v = P.at(x, y, z); b.set(x, y, z, A_ if v == AIR else W_); n = str(P.lev[y - Y1, z - BOX[1], x - BOX[0]])
            for i, j, k in near:
                q = (x + i, y + j, z + k)
                if P.at(*q) == 0: skin.setdefault(q, {}).setdefault(n, 0); skin[q][n] += 1 + 3 * (abs(i) + abs(j) + abs(k) == 1)
        for (x, y, z), c in skin.items():
            if y > gh(x, z) or y == gh(x, z) and not self.S.get(x, y, z).startswith("minecraft:stone"): continue   # nothing on the grass of the mountain
            n = max(sorted(c), key=lambda k: c[k])
            if n.startswith("S"): p = PAL["S"]
            elif n == "K":
                p = PAL["ISLE"] if (x, z) in lake["isle"] and y > 45 else PAL["SHORE"] if P.at(x, y + 1, z) and y >= 50 and (x, z) in lake["ins"] else PAL["BED"] if P.at(x, y + 1, z) == WATER and y < 48 else PAL["K"]
            else: p = PAL[n]
            if y == gh(x, z) and n == "E": continue
            if n in ("L2", "T") and P.at(x, y + 1, z) == AIR and p.at(x, y, z) in ("minecraft:brown_mushroom_block", "minecraft:mushroom_stem"): b.set(x, y, z, "minecraft:mud"); continue
            b.set(x, y, z, p)
        for (x, y, z), n in P.slab.items():
            b.set(x, y, z, wslab(SLAB[n], y <= WL and n in ("K", "P", "L3")))
            if b.get(x, y - 1, z) in (None, A_, W_): b.set(x, y - 1, z, PAL["SHORE"] if n == "K" else PAL[n])
        for n, L in P.lv.items():
            for (x, y, z), d in L.st.items():
                s = STAIR[n]; r = hsh(x, y, z, 91)
                if n == "E" and r < 0.35: s = "mossy_cobblestone_stairs"
                if n.startswith("S") and r < 0.25: s = "cobbled_deepslate_stairs"
                b.set(x, y, z, stairs(s, d) if y > WL else stairs(s, d)[:-1] + ",waterlogged=true]")
                b.set(x, y - 1, z, PAL["S"] if n.startswith("S") else PAL["ISLE"] if n == "K" else PAL[n] if n != "T" else "minecraft:tuff")
        for (x, z), y in self.pond.items():
            if y: b.set(x, y - 1, z, "minecraft:clay")
            else: b.set(x, 72, z, "minecraft:clay" if hsh(x, 1, z, 92) < 0.6 else "minecraft:moss_block")
        a = BP.ARENA                                             # the ground of the third hall can be dug through by contract 5: 3 deep
        for (x, z), (f, c) in P.lv["L2"].c.items():
            if a[0] - 2 <= x <= a[2] + 2 and a[1] - 2 <= z <= a[3] + 2 and f == 62:
                for y in (59, 60, 61): b.set(x, y, z, PAL["ARENA"])
        self.meta["arena"] = [a[0], 62, a[1], a[2], 65, a[3]]
    # ---- the doors
    def doors(self):
        b = self.b
        def slope(xs, z1, z2, s):
            """no jump on the way to a door: a half step where the meadow rises by one"""
            for x in xs:
                for z in range(z1, z2, -1):
                    lo, hi = gh(x, z), gh(x, z - 1)
                    if hi == lo + 1: b.set(x, lo + 1, z, s)
        slope((-850, -849, -848), -143, -157, wslab("mossy_cobblestone_slab", False)); slope((-935, -934, -933), -171, -184, wslab("cobbled_deepslate_slab", False))
        for x in (-850, -849, -848):                             # the ground before the crack: gravel and moss, nothing in the way
            for z in range(-158, -154):
                if gh(x, z) == 84: b.set(x, 85, z, A_); b.set(x, 84, z, "minecraft:moss_block" if hsh(x, 2, z, 93) < 0.4 else "minecraft:coarse_dirt")
        b.set(-852, 84, -156, "minecraft:rooted_dirt"); b.set(-852, 85, -156, "minecraft:flowering_azalea")
        self.meta["door1"] = {"trail": [-849, -144], "mouth": [-849, 85, -157], "eye": [-845.5, 86, -143]}
        # the old portal of the dry stairs: bricks round the opening, no light
        for y in (85, 86, 87):
            for x in (-935, -932): b.set(x, y, -185, "minecraft:polished_deepslate" if y == 85 else PAL["S"])
        for x in range(-935, -931): b.set(x, 88, -185, "minecraft:deepslate_bricks")
        for x in (-934, -933):
            b.set(x, 84, -184, "minecraft:deepslate_bricks"); b.set(x, 85, -184, A_); b.set(x, 86, -184, A_)
        self.meta["door2"] = {"trail": [-936, -171], "mouth": [-934, 85, -184], "eye": [-934, 86, -172]}
    # ---- storey 1: light and flowers
    def storey1(self):
        b, L = self.b, self.lv("L1"); x, y, z = BP.FIRE14; self.meta["fire14"] = [x, y, z]
        pad = {(i, j) for i in range(x - 5, x + 7) for j in range(z - 4, z + 8)}; n = 0
        for (i, j), (f, c) in sorted(L.c.items()):
            r = hsh(i, 7, j, 94); y0 = math.ceil(f); over = i % 3 == 0 and j % 3 == 0
            if self.P.at(i, c, j) == 0 and (r < 0.055 or over and r < 0.5) and (i, j) not in {(x, z)}:
                k = 1 + int(hsh(i, 8, j, 94) * 5); b.set(i, c, j, "minecraft:moss_block"); lit = hsh(i, 9, j, 94) < 0.8
                n += self.hang("L1", i, j, k, "minecraft:cave_vines[age=25,berries=%s]" % str(lit).lower(), "minecraft:cave_vines_plant[berries=%s]" % str(k > 2 and hsh(i, 10, j, 94) < 0.5).lower(), 2)
            elif r > 0.985 and self.P.at(i, c, j) == 0 and self.free(i, c - 1, j): b.set(i, c, j, "minecraft:moss_block"); b.set(i, c - 1, j, "minecraft:spore_blossom[facing=down]" if 0 else "minecraft:spore_blossom")
            if (i, j) in L.fix or (i, j) in pad or (i, j) in self.pond or f != y0 or not self.free(i, y0, j): continue
            q = hsh(i, 11, j, 95)
            if q < 0.035: b.set(i, y0 - 1, j, "minecraft:moss_block"); b.set(i, y0, j, "minecraft:azalea" if q < 0.02 else "minecraft:flowering_azalea")
            elif q < 0.16 and "moss" in (b.get(i, y0 - 1, j) or ""): b.set(i, y0, j, "minecraft:moss_carpet")
            elif q < 0.24 and "moss" in (b.get(i, y0 - 1, j) or ""): b.set(i, y0, j, "minecraft:short_grass")
        self.meta["berries"] = n
        for i, j in ((-864, -204), (-861, -199), (-865, -181)):   # the big leaves at the water
            c = min((q for q, y in self.pond.items() if y is None), key=lambda q: math.hypot(q[0] - i, q[1] - j)); b.set(c[0], 72, c[1], "minecraft:clay")
            b.set(c[0], 73, c[1], "minecraft:big_dripleaf_stem[facing=east,waterlogged=false]"); b.set(c[0], 74, c[1], "minecraft:big_dripleaf[facing=east,tilt=none,waterlogged=false]")
        self.common("L1", -866, -195)
    # ---- storey 2: the rot
    def storey2(self):
        b, L, P = self.b, self.lv("L2"), self.P
        nest = lambda x, z: x >= -830
        cx, cy, cz = self.nook("L2", -815, -224, 1, inside=nest); d = self.side(cx, cy, cz, "L2")
        b.set(cx, cy, cz, 'minecraft:chest[facing=%s,type=single,waterlogged=false]{LootTable:"last_ember:chests/r2/nest"}' % d); self.meta["chest1"] = [cx, cy, cz]
        self.meta["spiders"] = [[-822.5, 62, -221.5], [-820.5, 62, -225.5], [-818.5, 62, -220.5], [-823.5, 62, -226.5]]
        # the beds: a patch of podzol against a wall, the bush itself is the datapack's
        beds = []
        for i, (x, z) in enumerate(((-850, -219), (-846, -224), (-836, -223), (-834, -216), (-866, -240), (-864, -227), (-842, -243), (-841, -229))):
            q = self.nook("L2", x, z, 2, inside=lambda x, z: x < -831); beds.append(list(q) + ["brown_mushroom" if i % 2 == 0 else "red_mushroom"])
            for i2, j2 in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
                c = (q[0] + i2, q[2] + j2)
                if c in L.c and L.c[c][0] == q[1]: b.set(c[0], q[1] - 1, c[1], "minecraft:podzol[snowy=false]" if hsh(c[0], 3, c[1], 96) < 0.8 or (i2, j2) == (0, 0) else "minecraft:mycelium[snowy=false]")
        self.meta["beds"] = beds
        self.common("L2", -835, -214); self.common("L2", -866, -243)
        self.meta["elites"] = [{"p": [-846.5, 62, -218.5], "yaw": 40, "mob": "skeleton"}, {"p": [-853.5, 62, -240.5], "yaw": 0, "mob": "zombie"}, {"p": [-838.5, 62, -235.5], "yaw": 90, "mob": "skeleton"}, {"p": [-857.5, 53, -254.5], "yaw": 0, "mob": "zombie"}]
        clear = {(math.floor(e["p"][0]) + i, math.floor(e["p"][2]) + j) for e in self.meta["elites"] for i in (-1, 0, 1) for j in (-1, 0, 1)}; self.clear = clear
        for x, z in clear:                                       # an elite is 1.3 times a mob: level and free ground under each
            for n in ("L2", "L3"):
                L3 = self.lv(n)
                if (x, z) in L3.c and (x, L3.base, z) in P.slab: del P.slab[(x, L3.base, z)]; b.set(x, L3.base, z, A_)
        a = BP.ARENA
        for (i, j), (f, c) in sorted(L.c.items()):
            r = hsh(i, 12, j, 97); y0 = math.ceil(f); nst = nest(i, j)
            if P.at(i, c, j) == 0:
                if r < 0.10: self.hang("L2", i, j, 1 + int(hsh(i, 13, j, 97) * 4), "minecraft:cave_vines[age=25,berries=false]", "minecraft:cave_vines_plant[berries=false]")
                elif r < 0.20 and self.free(i, c - 1, j): b.set(i, c - 1, j, "minecraft:hanging_roots[waterlogged=false]")
                elif r < 0.23: self.drip(i, j, c, 1 + int(hsh(i, 14, j, 97) * 2))
            if nst:                                               # the nest: webs from the walls inward, the middle row to the chest stays open
                e = sum(P.at(i + u, y0 + 1, j + v) == 0 for u in (-1, 0, 1) for v in (-1, 0, 1))
                for y in range(y0, c):
                    if abs(j + 223) <= 1 and y < y0 + 3 or (i, j) in L.fix or max(abs(i - cx), abs(j - cz)) <= 1 and y < cy + 2: continue
                    if self.free(i, y, j) and hsh(i, y, j, 98) < (0.30 if e else 0.05) * (1.4 if y > y0 + 2 else 1): b.set(i, y, j, "minecraft:cobweb")
                continue
            if (i, j) in L.fix or (i, j) in clear or f != y0 or a[0] - 1 <= i <= a[2] + 1 and a[1] - 1 <= j <= a[3] + 1 or not self.free(i, y0, j): continue
            if any(max(abs(i - u[0]), abs(j - u[1])) <= 1 for u in self.used): continue
            q = hsh(i, 15, j, 98)
            if q < 0.05: b.set(i, y0, j, "minecraft:bone_block[axis=%s]" % ("x" if q < 0.025 else "z"))
            elif q < 0.09: b.set(i, y0, j, "minecraft:dead_bush" if 0 else "minecraft:moss_carpet")
        # growths on the walls: shelves of mushroom flesh, 1 deep, over the heads
        for n, base in (("L2", 62), ("T", 66)):
            L_ = self.lv(n)
            for (i, j), (f, c) in sorted(L_.c.items()):
                if (i, j) in L_.fix and n == "L2" or nest(i, j) and n == "L2": continue
                for y in range(math.ceil(f) + 3, c - 1):
                    if P.at(i, y, j) == AIR and any(P.at(i + u, y, j + v) == 0 for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))) and noise(i * 2 + j * 2, y * 3, 5, 99) > 0.74 and self.free(i, y, j) and hsh(i, y // 2, j, 99) < 0.6:
                        b.set(i, y, j, "minecraft:brown_mushroom_block")
    # ---- storey 3
    def sump(self):
        b, P, L, cv = self.b, self.P, self.lv("L3"), self.P.cv; ix, iz = BP.SUMP_ISLE
        for x, z in cv["pool"]:
            f = L.c[(x, z)][0]; r = hsh(x, 16, z, 100); b.set(x, f - 1, z, "minecraft:bone_block[axis=%s]" % ("x" if r < 0.12 else "z" if r < 0.22 else "y") if r < 0.26 else "minecraft:mud" if r < 0.8 else "minecraft:deepslate")
        for x, z in cv["isle"]: b.set(x, 52, z, "minecraft:mud" if hsh(x, 17, z, 100) < 0.6 else "minecraft:deepslate"); [b.set(x, y, z, "minecraft:deepslate") for y in (49, 50, 51)]
        b.set(ix, 53, iz, 'minecraft:chest[facing=west,type=single,waterlogged=false]{LootTable:"last_ember:chests/r2/sump"}'); b.set(ix, 53, iz - 1, "minecraft:candle[candles=1,lit=true,waterlogged=false]")
        self.meta["chest2"] = [ix, 53, iz]
        for i, (x, z) in enumerate(cv["walk"]):                  # planks level with the water on piles; two of them are gone
            if (x, z) in cv["gaps"]: continue
            b.set(x, 52, z, "minecraft:mangrove_planks")
            if i % 2 == 0:
                for y in range(int(L.c[(x, z)][0]), 52): b.set(x, y, z, "minecraft:mangrove_roots[waterlogged=true]")
        w = cv["walk"][0]; self.meta["walk"] = {"cells": cv["walk"], "gaps": cv["gaps"], "from": [w[0] - 1, w[1]]}
        xs = [x for x, z in cv["pool_all"]]; zs = [z for x, z in cv["pool_all"]]; self.meta["pool"] = [min(xs), 49, min(zs), max(xs), 52, max(zs)]
        self.meta["pool_cell"] = min(cv["pool"], key=lambda c: math.hypot(c[0] + 837, c[1] + 254)); self.common("L3", -864, -256)
        for (i, j), (f, c) in sorted(L.c.items()):
            r = hsh(i, 18, j, 101); y0 = math.ceil(f)
            if P.at(i, c, j) == 0 and r < 0.12: self.drip(i, j, c, 1 + int(hsh(i, 19, j, 101) * 3))
            if (i, j) in L.fix or (i, j) in cv["pool_all"] or (i, j) in self.clear or not self.free(i, y0, j) or any(max(abs(i - u[0]), abs(j - u[1])) <= 1 for u in self.used) or f != y0 or (i, j) == tuple(self.meta["walk"]["from"]): continue
            if r > 0.95: b.set(i, y0, j, "minecraft:bone_block[axis=x]")
    # ---- the lake
    def lake(self):
        b, P, K, lk = self.b, self.P, self.lv("K"), self.P.lk; pc = {tuple(p): 1 for p in BP.PILES}; self.meta["stal"] = []
        for (x, z), (f, c) in sorted(K.c.items()):
            if P.at(x, c - 1, z) != AIR or P.at(x, c, z) != 0: continue
            d = min(max(abs(x - p[0]), abs(z - p[1])) for p in pc); r = hsh(x, 20, z, 102)
            if (x, z) in pc: continue
            if c - f < 8: r = r * 3 + 0.02
            if d == 1: continue
            if r < 0.035 and d > 1 and x % 2 == 0:                # the vault: short teeth everywhere, at most 4 long
                n = 2 + int(hsh(x, 21, z, 102) * 3); b.set(x, c - 1, z, "minecraft:dripstone_block"); self.drip(x, z, c - 1, n - 1)
            elif r < 0.10: b.set(x, c, z, "minecraft:dripstone_block")
        for x, z in pc:                                           # over every pile one twice as long: 8, thick at its root
            c = K.c[(x, z)][1]; n = 8
            for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                for k in range(4 if (i, j) == (0, 0) else 2): b.set(x + i, c - 1 - k, z + j, "minecraft:dripstone_block") if P.at(x + i, c - 1 - k, z + j) == AIR else None
            self.drip(x, z, c - 4, n - 4); self.meta["stal"].append([x, c - n, z, n])
        for (x, z), (f, c) in sorted(K.c.items()):                # a few teeth of stone on the bed
            if P.deep(x, z) and hsh(x, 22, z, 103) < 0.02 and f < 45: self.drip(x, z, int(f), 2 + int(hsh(x, 23, z, 103) * 3), True)
        self.meta["lake"] = [-960, 36, -270, -880, 52, -190]
        self.meta["deep_cells"] = sorted([x, z] for x, z in lk["ins"] if P.deep(x, z))
    def isle(self):
        b, K, lk = self.b, self.lv("K"), self.P.lk; sx, sy, sz = BP.STONE
        for (x, z), f in lk["isle"].items():
            f = K.c[(x, z)][0]
            for y in range(40, math.floor(f)): 
                if self.P.at(x, y, z) == 0 and (x, y, z) not in K.st: b.set(x, y, z, PAL["ISLE"])
        for x in (sx, sx + 1): b.set(x, sy, sz, "minecraft:polished_blackstone")
        b.set(BP.CANDLE[0], BP.CANDLE[1], BP.CANDLE[2], "minecraft:candle[candles=1,lit=true,waterlogged=false]"); self.meta["stone"] = [sx + 0.5, sy + 1, sz + 0.5]; self.meta["candle"] = list(BP.CANDLE)
        xs = [c[0] for c in lk["isle"]]; zs = [c[1] for c in lk["isle"]]; self.meta["isle"] = [min(xs), 50, min(zs), max(xs), 64, max(zs)]
        for (x, z), f in sorted(lk["isle"].items()):
            if f in (59, 52, 51.5) or z >= BP.ISLE[1] + 4 or hsh(x, 24, z, 104) > 0.16: continue
            self.drip(x, z, int(K.c[(x, z)][0]), 1 + int(hsh(x, 25, z, 104) * 3), True)
        self.meta["isle_top"] = [sx + 0.5, 59, sz + 1.5]; self.meta["isle_foot"] = [BP.ISLE[0] + 6, 52, BP.ISLE[1] + 4]
    def bridge(self):
        b, P, K, lk = self.b, self.P, self.lv("K"), self.P.lk; s = wslab("deepslate_brick_slab")
        for x, z in lk["piles"] | lk["links"]: b.set(x, 51, z, s); b.set(x, 52, z, W_)
        for x, z in BP.PILES:
            for y in range(int(K.c[(x, z)][0]), 51): b.set(x, y, z, "minecraft:deepslate_bricks" if hsh(x, y, z, 105) < 0.7 else "minecraft:cracked_deepslate_bricks")
        self.meta["piles"] = [list(p) for p in BP.PILES]; self.meta["bridge"] = sorted(map(list, lk["piles"] | lk["links"]))
        self.meta["shore_start"] = [BP.PILES[0][0], 53, -195]
    # ---- the southern shore: the camp, the bonfire, the grate, the false bridge
    def shore(self):
        b, P = self.b, self.P; self.meta["fire15"] = list(BP.FIRE15); g = BP.GRATE
        for x in (g[0], g[3]):
            for y in range(g[1], g[4] + 1): b.set(x, y, g[2], "minecraft:iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]")
        for y in range(52, 57):
            for x in (g[0] - 1, g[3] + 1): b.set(x, y, g[2], PAL["S"])
        for x in (g[0] - 1, g[0], g[3], g[3] + 1): b.set(x, 56, g[2], "minecraft:deepslate_bricks")
        b.set(g[0] - 1, 54, g[2] + 1, "minecraft:deepslate_bricks"); b.set(g[0] - 1, 54, g[2] - 1, "minecraft:lever[face=wall,facing=north,powered=false]")
        self.meta["grate"] = list(g); self.meta["lever"] = [g[0] - 1, 54, g[2] - 1]
        # the camp at the western end: a broken boat, two empty barrels, a lantern
        for x, y, z, s in ((-945, 53, -193, "minecraft:spruce_slab[type=bottom,waterlogged=false]"), (-944, 53, -193, "minecraft:spruce_slab[type=bottom,waterlogged=false]"), (-943, 53, -193, "minecraft:spruce_slab[type=bottom,waterlogged=false]"),
                           (-945, 53, -194, "minecraft:spruce_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]"), (-944, 53, -194, "minecraft:spruce_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]"),
                           (-943, 53, -192, "minecraft:spruce_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]"), (-946, 53, -193, "minecraft:spruce_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]"),
                           (-941, 53, -194, "minecraft:spruce_slab[type=bottom,waterlogged=false]"), (-946, 53, -191, "minecraft:barrel[facing=up,open=false]"), (-945, 53, -191, "minecraft:barrel[facing=east,open=false]"),
                           (-942, 53, -191, "minecraft:spruce_planks"), (-942, 54, -191, "minecraft:lantern[hanging=false,waterlogged=false]")): b.set(x, y, z, s)
        self.meta["camp"] = {"note": {"x": -940.5, "y": 53, "z": -191.5, "yaw": 200, "stand": [-940, 53, -193]}}
    def sword(self):
        b, K = self.b, self.lv("K"); cx, cz = BP.SWORD
        for y in range(int(K.c[(cx, cz)][0]) - 1, 56):
            for x in (cx - 1, cx, cx + 1): b.set(x, y, cz, "minecraft:brown_terracotta" if hsh(x, y // 2, 5, 106) < (0.35 if y > 50 else 0.15) else PAL["BLADE"])
        for x in range(cx - 3, cx + 4): b.set(x, 56, cz, "minecraft:polished_tuff")
        for z, d in ((cz - 1, "south"), (cz + 1, "north")):
            for x in (cx - 1, cx, cx + 1): b.set(x, 56, z, stairs("polished_tuff_stairs", d, "top"))
        b.set(cx, 57, cz, "minecraft:stripped_dark_oak_log[axis=y]"); b.set(cx, 58, cz, "minecraft:polished_tuff")
        # the false bridge: four posts and rotten beams from the shore, broken off over the deep, 4 blocks short of the sword
        posts = [(-900, z) for z in (-198, -202, -206, -210)]
        for i, (x, z) in enumerate(posts):
            for q in (x, x + 1):
                if i == 2 and q == x + 1: continue
                for y in range(int(K.c[(q, z)][0]) if K.c[(q, z)][0] == math.floor(K.c[(q, z)][0]) else math.floor(K.c[(q, z)][0]) + 1, 54 + (i in (0, 3) and q == x)): b.set(q, y, z, "minecraft:stripped_dark_oak_log[axis=y]" if y < 54 else "minecraft:dark_oak_fence")
        for z in (-197, -199, -200, -201, -203, -205, -207, -208): b.set(-900, 53, z, "minecraft:dark_oak_log[axis=z]")
        for z in (-197, -199, -201, -204, -205, -209): b.set(-899, 53, z, "minecraft:dark_oak_slab[type=bottom,waterlogged=false]")
        self.meta["sword"] = {"x": cx, "z": cz, "y": [53, 58]}; self.meta["false_bridge"] = [list(p) for p in posts]
        sw = {"note": {"x": -897.5, "y": 53, "z": -192.5, "yaw": 160, "stand": [-898, 53, -194]}, "echo": {"x": -899, "y": 53, "z": -194}, "ghosts": [[-901.5, 53, -196.4], [-898.0, 53, -196.6]]}
        json.dump({"swords": {"7": sw}}, open(os.path.join(ROOT, "tools/build/black_water_swords.json"), "w"), indent=1); self.meta["sword"]["note"] = sw["note"]
    def stairs(self):
        b = self.b
        for x, y, z in ((-920, 76, -184), (-934, 65, -181), (-921, 55, -185)):     # a lantern on every landing, from the vault
            b.set(x, y + 1, z, "minecraft:deepslate_bricks") if self.P.at(x, y + 1, z) == 0 else None; b.set(x, y, z, "minecraft:lantern[hanging=true,waterlogged=false]")
        for x, y, z in ((-919, 74, -186), (-933, 63, -183)): b.set(x, y, z, "minecraft:cobweb")


def main():
    q = Build(); b, m = q.b, q.meta
    m["box"] = list(BOX); m["storeys"] = {}
    for n, L in q.P.lv.items():
        c = L.c; m["storeys"][n] = [min(x for x, z in c), min(math.floor(f) for f, _ in c.values()), min(z for x, z in c), max(x for x, z in c), max(t for _, t in c.values()), max(z for x, z in c)]
    b.write_placements(os.path.join(OUT, "black_water.txt")); json.dump(m, open(os.path.join(OUT, "black_water.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for ok, t in q.R: print(("ok   " if ok else "STOP ") + t)
    BP.picture(q.P, os.path.join(ROOT, "docs/reports/T-043/black_water_plan.png"))
    if os.path.exists(os.path.join(ROOT, "tools/build/black_water_dp.py")):
        import black_water_dp, landmarks_dp
        black_water_dp.run(m); landmarks_dp.run(json.load(open(os.path.join(ROOT, "server/build/r1/landmarks.json"))))
    print("black_water: %d blocks, %d natural hollows filled, %d vines" % (len(b.v), m["filled"], m["berries"]))
if __name__ == "__main__": main()
