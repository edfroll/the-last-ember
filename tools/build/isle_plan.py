#!/usr/bin/env python3
"""T-047: the Isle of Mists and the Sunken Temple (Р2): every number of the place on the frame of T-041 (ground.npz; the sea y 62). Read by
isle_build.py (the island), isle_temple.py (the temple), isle_gods.py (the figures), isle_dp.py (datapack), isle_check.py, isle_routes.py.
`floor` = the block one stands on, `feet` = the first free level (floor + 1).

  python3 tools/build/isle_plan.py [--check]   the stop conditions of HQ and docs/reports/T-047/isle_plan.png (the island from above, the
                                               temple from above by its modules, the section chapel - well - passage - temple)"""
import hashlib, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worldblocks import World
from castle_build import PatchMix, vnoise3
import isle_maze as MZ
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "server/build/r2")
AIR = "minecraft:air"; WATER = "minecraft:water[level=0]"; SEA = 62
BOXES = {"isle": (-1476, -112, -1350, 15, 32, 128), "isle_temple": (-1444, 16, -1376, 94, 32, 66)}       # x1 z1 x2 z2 y1 y2; the same in isle_step.sh
D = np.load(os.path.join(OUT, "ground.npz")); GH, GW, GK = D["H"].astype(int), D["W"].astype(int), D["kind"].astype(int); X0, Z0 = int(D["x0"]), int(D["z0"])
KEY = hashlib.sha1(GH.tobytes() + GW.tobytes() + GK.tobytes()).hexdigest()
def gh(x, z): return int(GH[z - Z0, x - X0])
def wet(x, z): return int(GW[z - Z0, x - X0]) > 0


class Before:
    """the blocks of the two boxes before the first run of this step on this frame (kept in <box>_before.npz)"""
    def __init__(self):
        self.b = {}
        for n, b in BOXES.items():
            f = os.path.join(OUT, n + "_before.npz")
            if not os.path.exists(f) or str(np.load(f)["key"]) != KEY:
                W = World(*b); pal = {}; A = np.zeros((b[5] - b[4] + 1, b[3] - b[1] + 1, b[2] - b[0] + 1), np.uint16)
                for y in range(A.shape[0]):
                    for z in range(A.shape[1]):
                        for x in range(A.shape[2]): A[y, z, x] = pal.setdefault(W.get(x + b[0], y + b[4], z + b[1]) or AIR, len(pal))
                np.savez_compressed(f, a=A, p=np.array(list(pal)), key=np.array(KEY))
            d = np.load(f); self.b[n] = (b, d["a"], [str(s) for s in d["p"]])
    def where(self, x, y, z): return next((v for v in self.b.values() if v[0][0] <= x <= v[0][2] and v[0][1] <= z <= v[0][3] and v[0][4] <= y <= v[0][5]), None)
    def inside(self, x, y, z): return self.where(x, y, z) is not None
    def get(self, x, y, z):
        v = self.where(x, y, z); return None if v is None else v[2][v[1][y - v[0][4], z - v[0][1], x - v[0][0]]]


# ------------------------------------------------------------------ the fog gate
FOG = dict(c=(-1420, -20), r=110, box=(-1456, 60, -1366, 110)); LAND = [(-1284, 146), (-1284, 151)]; PIER = (-1278, 64, 148)      # the Harbor's water and planks (T-045)
# ------------------------------------------------------------------ the shore
HEARTH = (-1366, 64, -40); PAD = (-1372, -46, -1360, -34); PF = 63                 # the bonfire 18; the pad's floor
DOCK = (-1368, -33, -1365, -18); BOATS = [(-1370.6, -21.5), (-1362.4, -24.5)]; WRECK = (-1361, -31)
PLUG = [(-1386, -23), (-1379, -26), (-1388, -20), (-1391, -19), (-1379, -27), (-1387, -22), (-1392, -19), (-1378, -27)]      # notches of the shore one cannot climb out of: filled
# ------------------------------------------------------------------ the top
CF = 101; CHAPEL = (-1412, -68, -1402, -56); YARD = (-1414, -55, -1402, -53)       # the floor of the chapel, of the yard and of the brink of the well
WELL = (-1414, -51, -1408, -45); HOLE = (-1412, -49, -1410, -47); WF = 40          # the shaft (inside), the opening in its middle, its floor
# ------------------------------------------------------------------ the passage
PX = (-1412, -1410); DRY = (-44, 5); POOL = (6, 8); SUMP = (9, 18); OUTLET = (19, 21); SY = (36, 38)
# ------------------------------------------------------------------ the gods on the shore: middle of the seat, the first level of the figure, height
GODS = [("w", -1426, 8), ("e", -1400, 2)]; GY, GTALL = 57, 14
# ------------------------------------------------------------------ the temple
T1, T2 = (-1439, 31), (-1383, 87); TFL = 38; GATE = (-1414, -1408, 39, 46); GIANTS = [("w", -1420, 26), ("e", -1402, 26)]; GIANT = 21
HX1, HZ1, HX2, HZ2 = -1422, 48, -1400, 70; HC = (-1411, 59)                        # the hall inside, its middle
WX = MZ.way(3)                                                                     # the way through the middle column of modules
THRONE = (-1422, 57, -1419, 61); GOLD = (-1430, 56, -1424, 63); GDOOR = (-1423, 39, 62, -1423, 42, 63); NDOOR = (WX[0], 39, 47, WX[1], 43, 47); SDOOR = (WX[0], 39, 71, WX[1], 43, 71)
# eight columns 2 x 2 in a ring of 7: the ones on the axes a step aside, so that the throne is seen from the middle
COLUMNS = [(HC[0] + dx, HC[1] + dz) for dx, dz in ((6, 1), (5, 5), (-2, 6), (-6, 5), (-7, -2), (-6, -6), (1, -7), (5, -6))]      # the first cell of each
NICHES = [(-1399, 50, "e"), (-1399, 66, "e")]                                      # two recesses in the eastern wall, 3 x 3, two deep: middle z
MAZE = MZ.load(); POCKETS = [(tuple(n), MZ.hole(tuple(n), k)) for n, k in MAZE["pockets"]]
ZTEMPLE = (-1441, 34, 20, -1380, 61, 90)

GROUND = PatchMix({"stone": 30, "andesite": 20, "gravel": 15, "coarse_dirt": 15, "podzol[snowy=false]": 10, "moss_block": 10}, 4701)
STEEP = PatchMix({"stone": 52, "andesite": 34, "tuff": 8, "moss_block": 6}, 4702)
ROCK = PatchMix({"stone": 60, "andesite": 40}, 4703)
CUT = 5.5


def pad_work(): return [PF - gh(x, z) for x in range(PAD[0], PAD[2] + 1) for z in range(PAD[1], PAD[3] + 1)]


def trail():
    """the way up from the pad to the yard: the middle cells (x, z, half blocks) and the surface of both lanes {(x, z): half blocks}"""
    import bands_trail as BT
    X1, Z1, X2, Z2 = -1412, -92, -1350, -10; keep = [(CHAPEL[0] - 2, CHAPEL[1] - 2, CHAPEL[2] + 2, CHAPEL[3]), (WELL[0] - 3, WELL[1] - 1, WELL[2] + 3, WELL[3] + 3)]
    inn = lambda r, x, z: r[0] <= x <= r[2] and r[1] <= z <= r[3]
    def ok(x, z, v, k):
        if x <= YARD[2] and not inn(YARD, x, z) or x < YARD[2]: return False
        for a, c in ((0, 0), BT.side(k)):
            q = (x + a, z + c)
            if not (X1 < q[0] < X2 and Z1 < q[1] < Z2) or wet(*q) or any(inn(r, *q) for r in keep) or inn(PAD, *q): return False
        return all(abs(v / 2 - gh(x + a, z + c)) <= CUT for a in (-1, 0, 1) for c in (-1, 0, 1) if not inn(YARD, x + a, z + c) and not inn(PAD, x + a, z + c))
    goals = {(YARD[2] + 1, -54)}; goal = lambda x, z, v: (x, z) in goals and v == 2 * CF
    starts = [(PAD[0] - 1, z, 2 * PF) for z in range(PAD[1] + 1, PAD[3])] + [(x, PAD[1] - 1, 2 * PF) for x in range(PAD[0] + 1, PAD[2])]
    starts = [s for s in starts if ok(*s, 1) and ok(*s, 3)]
    cost = lambda x, z, v: 0.10 * abs(v / 2 - gh(x, z)) + 0.8 * vnoise3(x, 5, z, 7.0, 4704)
    h = lambda x, z, v: max(abs(x + 1401) + abs(z + 54), abs(v - 2 * CF))
    f = os.path.join(OUT, "isle_trail.json"); key = hashlib.sha1((KEY + open(os.path.abspath(__file__)).read().split("def trail")[1].split("def ")[0] + str((PAD, CHAPEL, YARD, WELL, CUT, CF, PF))).encode()).hexdigest()
    if os.path.exists(f) and json.load(open(f))["key"] == key: p = [tuple(c) for c in json.load(open(f))["path"]]
    else:
        p = BT.astar(starts, goal, h, ok, cost, turn=0.25)
        if p is None: raise SystemExit("STOP (HQ): no trail without jumps from the pad to the top with cut and fill <= 6")
        json.dump(dict(key=key, path=p), open(f, "w"))
    surf, _ = BT.widen2(p); return p, {q: v for q, v in surf.items() if not inn(PAD, *q) and not inn(YARD, *q)}


def roof(x, z):
    """rock over the passage: the first solid cell over its ceiling cell up to the ground"""
    return gh(x, z) - (SY[1] if SUMP[0] <= z <= SUMP[1] else 43)


def checks(show=True):
    bad = []; T = []; w = pad_work(); T.append("the pad of the bonfire 18: cut %d, fill %d (<= 10)" % (-min(w), max(w)))
    if -min(w) > 10 or max(w) > 10: bad.append("the pad")
    for n, r in (("the chapel", CHAPEL), ("the yard", YARD)):
        d = [CF - gh(x, z) for x in range(r[0], r[2] + 1) for z in range(r[1], r[3] + 1)]; T.append("%s: cut %d, fill %d (<= 6)" % (n, -min(d), max(d)))
        if -min(d) > 6 or max(d) > 6: bad.append(n)
    p, s = trail(); d = [v / 2 - gh(*q) for q, v in s.items()]; T.append("the trail: %d cells, %d turns, cut %.1f, fill %.1f (<= 6)" % (len(p), sum((b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]) for a, b, c in zip(p, p[1:], p[2:])), -min(d), max(d)))
    if max(map(abs, d)) > 6: bad.append("the trail")
    r = {z: min(roof(x, z) for x in range(PX[0], PX[1] + 1)) for z in range(DRY[0], SUMP[1] + 1)}; T.append("rock over the passage: least %d at z %s; over z 0: %d" % (min(r.values()), [z for z in r if r[z] == min(r.values())], r[0]))
    if min(r.values()) < 3: bad.append("rock over the passage")
    m = MZ.measure(MAZE); b = MZ.good(m); T.append("the labyrinth: gate -> hall %d, forks %d, dead ends %s, farthest from air %d, pocket to pocket %s" % (m["path"], m["forks"], [L for _, L in m["dead"]], m["far"], m["legs"])); bad += b
    c = max(min(max(abs(x + 0.5 - (cx + 1)) - 1, 0) ** 2 + max(abs(z + 0.5 - (cz + 1)) - 1, 0) ** 2 for cx, cz in COLUMNS) ** 0.5 for x in range(HX1, HX2 + 1) for z in range(HZ1, HZ2 + 1) if not corner(x, z) and not (x <= THRONE[2] and THRONE[1] <= z <= THRONE[3])); T.append("from any place of the hall to a column: %.1f (<= 6)" % c)
    if c > 6: bad.append("columns")
    if show: print("\n".join("  " + t for t in T))
    if bad: raise SystemExit("STOP (HQ): " + ", ".join(bad))
    return m


def corner(x, z):
    """the four corners of the hall are filled (from the very corner it would be more than 6 to a column)"""
    return abs(x - HC[0]) + abs(z - HC[1]) >= 21


COLOR = [("dark_prismarine", (52, 92, 76)), ("prismarine_brick", (99, 171, 158)), ("prismarine", (99, 156, 151)), ("sea_lantern", (230, 250, 240)), ("gold", (246, 208, 61)), ("dead_", (133, 127, 123)), ("water", (62, 84, 100)), ("moss", (89, 109, 45)), ("podzol", (91, 63, 24)), ("coarse_dirt", (119, 85, 59)), ("gravel", (131, 127, 126)), ("andesite", (136, 136, 137)),
         ("stone_brick", (118, 118, 118)), ("deepslate", (70, 70, 76)), ("spruce_log", (58, 37, 16)), ("spruce", (114, 84, 48)), ("dark_oak", (66, 44, 24)), ("calcite", (223, 224, 220)), ("terracotta", (150, 90, 70)), ("sand", (214, 203, 160)), ("clay", (160, 166, 178)), ("grass", (110, 122, 90)), ("dirt", (134, 96, 67)), ("cobble", (120, 122, 118)), ("tuff", (108, 109, 102)), ("campfire", (240, 150, 40)), ("stone", (125, 125, 125)), ("leaves", (60, 90, 50))]
def colour(s): return next((c for k, c in COLOR if k in s), (180, 180, 180))


def picture(b):
    """`b`: the finished model (its .now)"""
    from PIL import Image, ImageDraw
    k = 5; clear = ("air", "cave_air", "short_grass", "fern", "leaf_litter", "dead_bush", "light"); wt = ("water", "kelp", "kelp_plant", "seagrass", "tall_seagrass")
    n = lambda s: s.split("[")[0].split("{")[0][10:]
    def top(bx, y2, y1=36, deep=False):
        I = np.zeros((bx[3] - bx[1] + 1, bx[2] - bx[0] + 1, 3), np.uint8)
        for z in range(bx[1], bx[3] + 1):
            for x in range(bx[0], bx[2] + 1):
                y = y2
                while y > y1 and (n(b.now(x, y, z)) in clear or n(b.now(x, y, z)) in wt): y -= 1
                c = np.array(colour(b.now(x, y, z)), float); c *= min(1.3, max(0.6, 0.8 + (y - (45 if deep else 70)) * (0.03 if deep else 0.01)))
                if y < SEA and not deep: c = c * 0.35 + np.array([62, 84, 100]) * 0.65 * (1 + (y - 62) * 0.012)
                I[z - bx[1], x - bx[0]] = np.clip(c, 0, 255)
        return Image.fromarray(I).resize((I.shape[1] * k, I.shape[0] * k), 0)
    def plan(bx, y):
        I = np.zeros((bx[3] - bx[1] + 1, bx[2] - bx[0] + 1, 3), np.uint8)
        for z in range(bx[1], bx[3] + 1):
            for x in range(bx[0], bx[2] + 1): s = b.now(x, y, z); I[z - bx[1], x - bx[0]] = (235, 245, 250) if n(s) in clear else colour(s)
        return Image.fromarray(I).resize((I.shape[1] * k, I.shape[0] * k), 0)
    def sect(x, z1, z2, y1, y2):
        I = np.zeros((y2 - y1 + 1, z2 - z1 + 1, 3), np.uint8)
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1): s = b.now(x, y, z) if b.S.inside(x, y, z) else AIR; I[y2 - y, z - z1] = (235, 245, 250) if n(s) in clear else colour(s)
        return Image.fromarray(I).resize((I.shape[1] * k, I.shape[0] * k), 0)
    A = top(BOXES["isle"][:4], 126); B1 = top(BOXES["isle_temple"][:4], 62, deep=True); B2 = plan((T1[0], T1[1], T2[0], T2[1]), 41); B3 = plan((T1[0], T1[1], T2[0], T2[1]), 47); C = sect(-1411, -72, 90, 34, 112)
    w = max(A.width + 20 + max(B1.width, B2.width + 10 + B3.width), C.width) + 10; hh = max(A.height, B1.height + 24 + B2.height) + 24; im = Image.new("RGB", (w, hh + C.height + 24), "white"); d = ImageDraw.Draw(im)
    def put(I, x, y, t): im.paste(I, (x, y + 16)); d.text((x + 2, y + 2), t, fill="black")
    put(A, 0, 0, "the island from above, x %d..%d z %d..%d" % BOXES["isle"][:4][0::2] if False else "the island from above: x -1476..-1350, z -112..15"); x = A.width + 20; put(B1, x, 0, "the temple from above: x -1444..-1376, z 16..94"); y = B1.height + 24; put(B2, x, y, "its ways, y 41"); put(B3, x + B2.width + 10, y, "the rooms with air, y 47"); put(C, 0, hh, "section x -1411: chapel, well, passage, temple; z -72..90, y 34..112")
    dd = ImageDraw.Draw(im)
    for i, (nd, _) in enumerate(POCKETS): dd.text((x + (MZ.M * nd[0] + 4) * k - 3, y + 16 + (MZ.M * nd[1] + 3) * k), str(i + 1), fill=(200, 30, 30))
    p = os.path.join(ROOT, "docs/reports/T-047/isle_plan.png"); os.makedirs(os.path.dirname(p), exist_ok=True); im.quantize(96).save(p, optimize=True)


if __name__ == "__main__":
    checks()
    if "--check" not in sys.argv: import isle_build; picture(isle_build.build()[0])
