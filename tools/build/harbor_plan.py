#!/usr/bin/env python3
"""T-045: the Rotting Harbor (Р2): every number of the place on the frame of T-041 (ground.npz; the sea y 62). Read by harbor_build.py (the
blocks), harbor_colossus.py, harbor_dp.py (datapack), harbor_check.py, harbor_routes.py. Feet = the first free level; a level of a street
may be a half (a slab).

  python3 tools/build/harbor_plan.py        the stop conditions of HQ and docs/reports/T-045/harbor_plan.png (top view, two sections)"""
import hashlib, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worldblocks import World
from castle_build import PatchMix
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "server/build/r2")
AIR = "minecraft:air"; WATER = "minecraft:water[level=0]"; SEA = 62
BOX = (-1352, 94, -1184, 228, 40, 140)             # x1 z1 x2 z2 y1 y2; the same numbers in harbor_step.sh
D = np.load(os.path.join(OUT, "ground.npz")); GH, GW, GK = D["H"].astype(int), D["W"].astype(int), D["kind"].astype(int); X0, Z0 = int(D["x0"]), int(D["z0"])
KEY = hashlib.sha1(GH.tobytes() + GW.tobytes() + GK.tobytes()).hexdigest()
def gh(x, z): return int(GH[z - Z0, x - X0])
def gk(x, z): return int(GK[z - Z0, x - X0])
def wet(x, z): return int(GW[z - Z0, x - X0]) > 0


class Before:
    """the blocks of the box before the first run of this step on this frame (kept in harbor_before.npz)"""
    def __init__(self):
        f = os.path.join(OUT, "harbor_before.npz"); b = BOX
        if not os.path.exists(f) or str(np.load(f)["key"]) != KEY:
            W = World(*b); pal = {}; A = np.zeros((b[5] - b[4] + 1, b[3] - b[1] + 1, b[2] - b[0] + 1), np.uint16)
            for y in range(A.shape[0]):
                for z in range(A.shape[1]):
                    for x in range(A.shape[2]): A[y, z, x] = pal.setdefault(W.get(x + b[0], y + b[4], z + b[1]) or AIR, len(pal))
            np.savez_compressed(f, a=A, p=np.array(list(pal)), key=np.array(KEY))
        d = np.load(f); self.a, self.p = d["a"], [str(s) for s in d["p"]]
    def inside(self, x, y, z): b = BOX; return b[0] <= x <= b[2] and b[1] <= z <= b[3] and b[4] <= y <= b[5]
    def get(self, x, y, z):
        if not self.inside(x, y, z): return None
        return self.p[self.a[y - BOX[4], z - BOX[1], x - BOX[0]]]


# ------------------------------------------------------------------ the waterside (feet 64 = planks and paving on 63)
Q = 63
QUAY = (-1251, 146, -1245, 190)
MID = (-1244, 153, -1227, 174)                     # the middle warehouse; its flooded floor x -1243..-1228, z 154..173, floor 53, water 54..62
LOW = (-1243, 54, 154, -1228, 62, 173)             # x1 y1 z1 x2 y2 z2: the water of the lower floor
HOLE = (-1237, 162, -1235, 164)
ANCHOR = (-1232, 163)                              # the plane of the anchor (along z), its middle
RINGS = [(-1241, 156), (-1230, 156), (-1241, 171), (-1230, 171)]
NORTH = (-1263, 153, -1252, 164); SOUTH = (-1263, 172, -1252, 183)
OFFICE = (-1243, 176, -1235, 182)
PIER1 = (-1279, 146, -1252, 149); PIER2 = (-1275, 167, -1252, 170); SUNK = [(-1273, 186, -1258, 189), (-1272, 194, -1257, 197)]
SHIP = (-1287, 168, -1280, 189); WRECK = (-1288, 191, -1274, 197)
BOATS = [(-1268.0, 144.4), (-1273.0, 144.4)]
# ------------------------------------------------------------------ the Fisher
CH_Z = (141, 142); CH = (-1256, -1249, -1239)     # the channel: its mouth, the end of the part under water, the last cell before the grotto
GROT = (-1238, 135, -1227, 144); GF = 63          # the grotto, its feet
LAMP = (-1230, 64, 142)
# ------------------------------------------------------------------ the hill
PLAZA = (-1223, 188, -1211, 200); PF = 84; HEARTH = (-1217, 84, 194)
CHAPEL = (-1210, 188, -1201, 197); CF = 83
TOWER = (-1296, 114, -1290, 120); TF = 77; DECK = 101                          # the lighthouse: the feet on its ground floor and on its top
SWORD = (-1303, 118)
STREETS = {   # name: middle cells of a lane 3 wide (corners), the feet at its two ends (None: free)
    "main": ([(-1201, 160), (-1214, 160), (-1214, 150), (-1244, 150)], 74, 64),
    "upper": ([(-1207, 162), (-1207, 185), (-1217, 185), (-1217, 187)], "main", PF),
    "cape": ([(-1214, 148), (-1214, 117), (-1289, 117)], "main", TF)}
ALLEYS = {   # stairs 2 wide: from, to (the same direction), the feet at the ends
    "south": ((-1244, 186), (-1220, 186), 64, None),
    "north": ((-1224, 148), (-1224, 119), "main", "cape")}
# the houses: rect, the side of the door, storeys, state
HOUSES = [("h1", (-1222, 137, -1216, 145), "east", 1, "whole"), ("h2", (-1222, 124, -1216, 131), "east", 2, "lean"), ("h3", (-1211, 139, -1204, 146), "west", 1, "roofless"),
          ("h4", (-1210, 151, -1204, 157), "south", 2, "whole"), ("h5", (-1236, 119, -1229, 125), "north", 1, "lean"), ("h6", (-1250, 119, -1243, 125), "north", 1, "whole"),
          ("h7", (-1264, 109, -1257, 115), "south", 1, "roofless"), ("h8", (-1215, 163, -1209, 170), "east", 1, "whole"), ("h9", (-1215, 173, -1209, 180), "east", 2, "roofless"),
          ("h10", (-1205, 168, -1198, 175), "west", 1, "lean"), ("h11", (-1224, 153, -1217, 160), "north", 2, "whole"), ("h12", (-1258, 198, -1251, 204), "north", 1, "slid")]
# ------------------------------------------------------------------ the colossus
ISLES = [(-1309, 147, -1299, 157), (-1309, 169, -1299, 179)]; COL = (-1304, 163); COLZONE = (-1350, 45, 144, -1290, 132, 182)

# natural stone in patches (HQ review T-028, T-044)
ROCK = PatchMix({"stone": 40, "andesite": 25, "tuff": 25, "calcite": 10}, 4501)
CAVE = PatchMix({"stone": 40, "tuff": 25, "calcite": 20, "mossy_cobblestone": 15}, 4502)
MUD = PatchMix({"mud": 45, "gravel": 25, "clay": 20, "sand": 10}, 4503)


def line(pts):
    out = [pts[0]]
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        dx, dz = int(np.sign(x2 - x1)), int(np.sign(z2 - z1)); x, z = x1, z1
        while (x, z) != (x2, z2): x, z = x + dx, z + dz; out.append((x, z))
    return out


def profile(cells, ground, a, b, flat, up=1):
    """the feet of every cell in halves: |step| <= `up` halves, none next to a corner, the least earth work (squared)"""
    g = [2 * (v + 1) for v in ground]; lo, hi = int(min(g)) - 14, int(max(g)) + 14; L = np.arange(lo, hi + 1); INF = 1e12
    cost = np.full(len(L), INF); cost[:] = (L - g[0]) ** 2.0
    if a is not None: cost[:] = INF; cost[int(2 * a) - lo] = 0
    back = []
    for i in range(1, len(cells)):
        best = np.full(len(L), INF); fr = np.zeros(len(L), int); m = 0 if flat[i] else up
        for d in ([0] if m == 0 else [0, -m, m] if up > 1 else [0, -1, 1]):
            s = np.full(len(L), INF)
            if d == 0: s = cost.copy()
            elif d > 0: s[d:] = cost[:-d]
            else: s[:d] = cost[-d:]
            s = s + (0.8 if d else 0); w = s < best; best = np.where(w, s, best); fr = np.where(w, d, fr)
        cost = best + (L - g[i]) ** 2.0; back.append(fr)
    k = int(np.argmin(cost)) if b is None else int(2 * b) - lo
    if cost[k] >= INF: raise SystemExit("STOP (HQ): no way without jumps %s -> %s" % (cells[0], cells[-1]))
    h = [k]
    for fr in back[::-1]: k = k - int(fr[k]); h.append(k)
    return [(lo + v) / 2 for v in h[::-1]]


def streets():
    """{name: [(x, z, feet)] middle cells}, {(x, z): feet} of every cell of the lanes; the alleys {name: [(x, z, feet, facing or None)]}"""
    mid = {}; lane = {}
    for n, (pts, a, b) in STREETS.items():
        c = line(pts); cor = [c.index(p) for p in pts[1:-1]]; flat = [any(k - 1 < i <= k + 1 for k in cor) for i in range(len(c))]
        # the first cells of a branch lie on its parent's level
        if a == "main": a = lane.get(c[0]) or lane[min(lane, key=lambda q: abs(q[0] - c[0][0]) + abs(q[1] - c[0][1]))]
        ground = [np.mean([gh(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]) for x, z in c]
        h = profile(c, ground, a, b, flat); mid[n] = [(x, z, f) for (x, z), f in zip(c, h)]
        for i, (x, z) in enumerate(c):
            q = c[i + 1] if i + 1 < len(c) else c[i - 1]; along_x = q[1] == z
            cells = [(x, z + k) for k in (-1, 0, 1)] if along_x else [(x + k, z) for k in (-1, 0, 1)]
            if i in cor: cells = [(x + k, z + j) for k in (-1, 0, 1) for j in (-1, 0, 1)]
            for q in cells: lane.setdefault(q, h[i])
    al = {}
    for n, (p, q, a, b) in ALLEYS.items():
        c = line([p, q]); dx, dz = int(np.sign(q[0] - p[0])), int(np.sign(q[1] - p[1])); side = (0, 1) if dx else (1, 0)
        nx = lambda c0: lane[min(lane, key=lambda k: abs(k[0] - c0[0]) + abs(k[1] - c0[1]))]
        fa = nx(p) if a == "main" else a; fb = nx(q) if b in ("cape", None) else b
        if fa != int(fa): fa = int(fa + 0.5)
        if fb != int(fb): fb = int(fb)
        ground = [np.mean([gh(x + side[0] * k, z + side[1] * k) for k in (0, 1)]) for x, z in c]
        h = profile(c, ground, fa, fb, [False] * len(c), 2); face = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}; opp = {"east": "west", "west": "east", "north": "south", "south": "north"}
        f = face[(dx, dz)]; out = []
        for i, (x, z) in enumerate(c):
            k = None
            if i and h[i] > h[i - 1]: k = f
            elif i + 1 < len(c) and h[i] > h[i + 1]: k = opp[f]
            out.append((x, z, int(h[i]), k))
        al[n] = dict(cells=out, side=side)
    return mid, lane, al


def work():
    """the earth work of the lanes, the houses (their floors) and the squares; the stop conditions"""
    mid, lane, al = streets(); bad = []; T = []
    for n, c in mid.items():
        d = [f - 1 - gh(x, z) for x, z, f in c]; T.append((n, len(c), min(d), max(d)))
        if min(d) < -6.5 or max(d) > 6.5: bad.append("street " + n)
    for n, a in al.items():
        d = [f - 1 - gh(x, z) for x, z, f, _ in a["cells"]]; T.append(("alley " + n, len(d), min(d), max(d)))
        if min(d) < -6 or max(d) > 6: bad.append("alley " + n)
    fl = floors(lane)
    for n, r, side, st, state in HOUSES:
        d = [fl[n] - 1 - gh(x, z) for x in range(r[0], r[2] + 1) for z in range(r[1], r[3] + 1)]; T.append((n, fl[n], min(d), max(d)))
        if state != "slid" and (min(d) < -6 or max(d) > 6): bad.append("house " + n)
    for n, r, f in (("plaza", PLAZA, PF), ("chapel", CHAPEL, CF)):
        d = [f - 1 - gh(x, z) for x in range(r[0], r[2] + 1) for z in range(r[1], r[3] + 1)]; T.append((n, f, min(d), max(d)))
        if min(d) < -6 or max(d) > 6: bad.append(n)
    for n, r in (("middle warehouse", MID), ("office", OFFICE)):
        d = [Q - gh(x, z) for x in range(r[0], r[2] + 1) for z in range(r[1], r[3] + 1)]; T.append((n, 64, min(d), max(d)))
        if min(d) < -8 or max(d) > 6: bad.append(n)
    return T, bad


def floors(lane):
    """the feet on the floor of every house = the street at its door (a half rounds to the ground)"""
    out = {}
    for n, r, side, st, state in HOUSES:
        if state == "slid": out[n] = 63; continue
        dx, dz = door(r, side); o = {"east": (1, 0), "west": (-1, 0), "north": (0, -1), "south": (0, 1)}[side]
        q = next(((dx + o[0] * k, dz + o[1] * k) for k in range(1, 6) if (dx + o[0] * k, dz + o[1] * k) in lane), None)
        if q is None: raise SystemExit("house %s: no street at its door %s" % (n, (dx, dz)))
        f = lane[q]; out[n] = int(f) if f == int(f) else int(f + 0.5)
    return out


def door(r, side):
    cx, cz = (r[0] + r[2]) // 2, (r[1] + r[3]) // 2
    return {"east": (r[2], cz), "west": (r[0], cz), "north": (cx, r[1]), "south": (cx, r[3])}[side]


def checks():
    T, bad = work()
    for t in T: print("  %-18s %4s  work %+.1f .. %+.1f" % t)
    r = GROT; roof = min(gh(x, z) for x in range(r[0], r[2] + 1) for z in range(r[1], r[3] + 1)); print("  the grotto: the lowest ground over it %d, the vault 3 there: %d of rock" % (roof, roof - 65))
    if roof - 65 < 3: bad.append("rock over the grotto")
    if bad: raise SystemExit("STOP (HQ): " + ", ".join(bad))


COLOR = [("water", (62, 90, 84)), ("oxidized", (90, 160, 135)), ("weathered", (110, 155, 115)), ("exposed", (165, 125, 105)), ("moss", (95, 115, 50)), ("deepslate", (70, 70, 76)), ("dark_oak", (66, 44, 24)), ("spruce", (114, 84, 48)), ("mangrove", (100, 60, 45)),
         ("calcite", (223, 224, 220)), ("sand", (214, 203, 160)), ("gravel", (130, 126, 124)), ("mud", (60, 57, 60)), ("clay", (160, 166, 178)), ("grass", (110, 122, 90)), ("dirt", (134, 96, 67)), ("cobweb", (230, 230, 230)), ("glass", (90, 170, 90)), ("lantern", (90, 220, 230)),
         ("stone_brick", (118, 118, 118)), ("cobble", (126, 126, 126)), ("andesite", (136, 136, 137)), ("tuff", (108, 109, 102)), ("stone", (125, 125, 125)), ("iron", (90, 95, 105)), ("terracotta", (77, 51, 35)), ("leaves", (60, 90, 50)), ("campfire", (240, 150, 40)), ("wool", (190, 185, 170))]
def colour(s): return next((c for k, c in COLOR if k in s), (180, 180, 180))


def grid(v, S):
    """the finished box as an rgb volume [y, z, x, 3] and a mask (alpha 1 solid, 2 water)"""
    lut = np.array([colour(s) for s in S.p], np.uint8); kind = np.array([0 if s.split("[")[0][10:] in ("air", "cave_air", "short_grass", "fern", "seagrass", "tall_seagrass", "kelp", "kelp_plant") and "sea" not in s and "kelp" not in s else 2 if "water" in s.split("[")[0] or "kelp" in s or "seagrass" in s else 1 for s in S.p], np.uint8)
    C, M = lut[S.a], kind[S.a]; b = BOX
    for (x, y, z), s in v.items():
        if b[4] <= y <= b[5]: C[y - b[4], z - b[1], x - b[0]] = colour(s); M[y - b[4], z - b[1], x - b[0]] = 0 if s == AIR else 2 if s.startswith("minecraft:water") or "kelp" in s else 1
    return C, M


def picture(v, S):
    from PIL import Image, ImageDraw
    C, M = grid(v, S); b = BOX; k = 5; ny = C.shape[0]; solid = M == 1; yy = np.arange(ny)[:, None, None]
    top = np.where(solid.any(0), ny - 1 - solid[::-1].argmax(0), 0); I = np.take_along_axis(C, top[None, :, :, None], 0)[0].astype(float); h = top + b[4]
    I *= np.clip(0.75 + (h - 62) * 0.012, 0.6, 1.3)[..., None]; w = h <= SEA; I[w] = I[w] * 0.45 + np.array([40, 75, 80]) * 0.55 * (1 + (h[w][:, None] - 62) * 0.03); T = Image.fromarray(np.clip(I, 0, 255).astype(np.uint8)).resize((C.shape[2] * k, C.shape[1] * k), 0)
    def sect(z, x1, x2, y1, y2):
        c = C[y1 - b[4]:y2 - b[4] + 1, z - b[1], x1 - b[0]:x2 - b[0] + 1].copy(); m = M[y1 - b[4]:y2 - b[4] + 1, z - b[1], x1 - b[0]:x2 - b[0] + 1]; c[m == 0] = (225, 235, 245); return Image.fromarray(c[::-1]).resize((c.shape[1] * k, c.shape[0] * k), 0)
    A = sect(163, b[0], b[2], 48, 130); G = sect(142, -1270, -1220, 54, 82); W_ = Image.new("RGB", (T.width, T.height + A.height + G.height + 70), "white"); d = ImageDraw.Draw(W_)
    W_.paste(T, (0, 18)); d.text((4, 3), "top view x %d..%d z %d..%d" % (b[0], b[2], b[1], b[3]), fill="black"); y = T.height + 38; W_.paste(A, (0, y)); d.text((4, y - 14), "section z 163 (sea left, road right), y 48..130", fill="black")
    y += A.height + 20; W_.paste(G, (0, y)); d.text((4, y - 14), "section z 142: the channel and the grotto, y 54..82", fill="black")
    p = os.path.join(ROOT, "docs/reports/T-045/harbor_plan.png"); os.makedirs(os.path.dirname(p), exist_ok=True); W_.quantize(96).save(p, optimize=True)


if __name__ == "__main__":
    checks()
    if "--check" not in sys.argv: import harbor_build; b, m = harbor_build.build(); picture(b.v, Before())
