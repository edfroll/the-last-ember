#!/usr/bin/env python3
"""T-049: the places of the band of the Ebb (Р2) on the frame of T-041 (ground.npz): three camps, five traces, the band's footpath from the
trail of the Harbor to camp 1. Read by ebb_build.py (the blocks), ebb_dp.py (the datapack), ebb_check.py, ebb_routes.py.
`L` = the block one stands on (the pad of a camp), a level of the footpath is in half blocks of the same.

  python3 tools/build/ebb_plan.py [--check]   the stop conditions of HQ; without --check docs/reports/T-049/ebb_plan.png too"""
import hashlib, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worldblocks import World
from castle_build import vnoise3
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "server/build/r2")
AIR = "minecraft:air"; WATER = "minecraft:water[level=0]"; SEA = 62; MARGIN = 10
# rect x1 z1 x2 z2, the open side, the level of the pad (None: the ground as it is), south: the margin to the south (trace 1: the chunks of
# the Harbor begin at z 80)
SITES = {
    "camp_1": dict(tpl="L2", rect=(-1200, -308, -1183, -293), facing="S", L=72), "camp_2": dict(tpl="L3", rect=(-1218, 45, -1207, 54), facing="S", L=65),
    "camp_3": dict(tpl="L1", rect=None, facing="N", L=72, size=(14, 12), near=(-1060, 170), road=(15, 25)),
    "trace_1": dict(tpl="C5", rect=(-1231, 58, -1224, 77), facing="E", part="bow", south=2), "trace_2": dict(tpl="C5", rect=(-1212, -388, -1205, -369), facing="E", part="stern"),
    "trace_3": dict(tpl="C3", rect=(-718, -168, -709, -161), facing="E"), "trace_4": dict(tpl="C4", rect=None, facing=None, size=(6, 6), near=(-840, -300), road=(4, 7)),
    "trace_5": dict(tpl="C1", rect=None, facing="N", size=(8, 6), near=(-980, 160), road=(4, 9))}
CAMPS = ("camp_1", "camp_2", "camp_3"); TRACES = ("trace_1", "trace_2", "trace_3", "trace_4", "trace_5")
START = (-1165, 2); PATH_X = (-1202, -1165); PATH_BOX = (-1207, -302, -1154, 8); PATH_MAX = 340; CUT = 3
DRIFT = ((0, 30, 60, 85, 110, 130, 150, 180, 215, 250, 292), (-1168, -1171, -1177, -1184, -1189, -1195, -1199, -1197, -1193, -1194, -1194))      # -z -> x
SPUR_BOX = (-1217, 50, -1182, 74)                                      # the last steps from the trail of the Harbor down to camp 2
D = np.load(os.path.join(OUT, "ground.npz")); GH, GW, GK = D["H"].astype(int), D["W"].astype(int), D["kind"].astype(int); X0, Z0 = int(D["x0"]), int(D["z0"])
KEY = hashlib.sha1(GH.tobytes() + GW.tobytes() + GK.tobytes()).hexdigest()
def gh(x, z): return int(GH[z - Z0, x - X0])
def wet(x, z): return int(GW[z - Z0, x - X0]) > 0


def trails():
    r = json.load(open(os.path.join(OUT, "r2.json"), encoding="utf-8")); return {t["id"]: [(math.floor(x), math.floor(z), y) for x, z, y in t["prof"]] for t in r["trails"]}


def road_dist(rect, T):
    """from the rectangle to the middle line of the nearest road, and that road's cell"""
    return min((max(rect[0] - x, x - rect[2], 0) ** 2 + max(rect[1] - z, z - rect[3], 0) ** 2, (x, z), i) for i, c in T.items() for x, z, _ in c)


_N = None
def neighbours(r):
    """the nearest hearth of a bonfire and the nearest zone of another place (the strips of the regions' borders and the traders are no places;
    tide, carrack, lair_f and lair_h came after the band and were found by its ground)"""
    global _N
    if _N is None:
        import glob
        H = []; Z = []
        for l in open(os.path.join(ROOT, "bonfires/bonfires.txt"), encoding="utf-8"):
            a = l.split()
            if len(a) > 6 and a[0].isdigit() and a[2] == "overworld": H.append((a[1], int(a[3]), int(a[5])))
        for f in ["zones/zones.txt"] + sorted(glob.glob(os.path.join(ROOT, "zones/*.gen.txt"))):
            for l in open(os.path.join(ROOT, f), encoding="utf-8"):
                a = l.split("#")[0].split()
                if len(a) < 7 or a[1] != "overworld" or a[0].startswith(("tide", "carrack", "lair_f", "lair_h", "bonfire", "border", "trader")): continue
                if a[2] == "box": Z.append((a[0], *(int(a[i]) for i in (3, 5, 6, 8))))
                else: c, d, q = int(a[3]), int(a[4]), int(a[5]); Z.append((a[0], c - q, d - q, c + q, d + q))
        _N = H, Z
    gap = lambda x1, z1, x2, z2: math.hypot(max(x1 - r[2], r[0] - x2, 0), max(z1 - r[3], r[1] - z2, 0))
    return min((gap(x, z, x, z), k) for k, x, z in _N[0]), min((gap(*q[1:]), q[0]) for q in _N[1])


_S = None
def sites():
    """the rectangles: those of the task as they are, the others where the ground needs the least work beside the road"""
    global _S
    if _S: return _S
    T = trails(); _S = {}
    for n, s in SITES.items():
        s = dict(s); r = s["rect"]
        if r is None:
            best = None; w, h = s["size"]; nx, nz = s["near"]
            for dx in range(-14, 15):
                for dz in range(-14, 15):
                    q = (nx + dx - w // 2, nz + dz - h // 2); q = (*q, q[0] + w - 1, q[1] + h - 1); d2, c, _ = road_dist(q, T); d = math.sqrt(d2)
                    if not s["road"][0] <= d <= s["road"][1] or any(wet(x, z) for x in range(q[0], q[2] + 1) for z in range(q[1], q[3] + 1)) or min(neighbours(q))[0] < 40: continue
                    g = [gh(x, z) for x in range(q[0], q[2] + 1) for z in range(q[1], q[3] + 1)]; L = s.get("L") or sorted(g)[len(g) // 2]
                    k = (sum(abs(v - L) for v in g) + 0.4 * math.hypot(dx, dz), q, c)
                    if best is None or k < best: best = k
            if best is None: raise SystemExit("STOP (HQ): no place for %s" % n)
            r = best[1]; c = best[2]; mx, mz = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            if s["facing"] is None or n == "trace_4": s["facing"] = ("E" if c[0] > mx else "W") if abs(c[0] - mx) > abs(c[1] - mz) else ("S" if c[1] > mz else "N")
        s["rect"] = r; m = MARGIN; g = [gh(x, z) for x in range(r[0] - m, r[2] + m + 1) for z in range(r[1] - m, r[3] + 1 + s.get("south", m))]
        s["box"] = (r[0] - m, r[1] - m, r[2] + m, r[3] + s.get("south", m), min(g) - 6, max(g) + 34); _S[n] = s
    return _S


def boxes():
    b = {"ebb_" + n: s["box"] for n, s in sites().items()}
    for n, r in (("ebb_path", PATH_BOX), ("ebb_spur", SPUR_BOX)):
        g = GH[r[1] - Z0:r[3] - Z0 + 1, r[0] - X0:r[2] - X0 + 1]; b[n] = (*r, int(g.min()) - 6, int(g.max()) + 34)
    return b


class Before:
    """the blocks of the boxes before the first run of this step on this frame (kept in <box>_before.npz); `bx`: the boxes of a place"""
    def __init__(self, bx=None):
        self.b = {}
        for n, b in (bx or boxes()).items():
            f = os.path.join(OUT, n + "_before.npz")
            if not os.path.exists(f) or str(np.load(f)["key"]) != KEY or tuple(np.load(f)["box"]) != tuple(b):
                W = World(*b); pal = {}; A = np.zeros((b[5] - b[4] + 1, b[3] - b[1] + 1, b[2] - b[0] + 1), np.uint16)
                for y in range(A.shape[0]):
                    for z in range(A.shape[1]):
                        for x in range(A.shape[2]): A[y, z, x] = pal.setdefault(W.get(x + b[0], y + b[4], z + b[1]) or AIR, len(pal))
                np.savez_compressed(f, a=A, p=np.array(list(pal)), key=np.array(KEY), box=np.array(b))
            d = np.load(f); self.b[n] = (b, d["a"], [str(s) for s in d["p"]])
    def where(self, x, y, z): return next((v for v in self.b.values() if v[0][0] <= x <= v[0][2] and v[0][1] <= z <= v[0][3] and v[0][4] <= y <= v[0][5]), None)
    def inside(self, x, y, z): return self.where(x, y, z) is not None
    def get(self, x, y, z):
        v = self.where(x, y, z); return None if v is None else v[2][v[1][y - v[0][4], z - v[0][1], x - v[0][0]]]


# ------------------------------------------------------------------ the footpath
def _way(name, starts, goal, gv, ok, cost, extra):
    import bands_trail as BT
    f = os.path.join(OUT, name + ".json"); key = hashlib.sha1((KEY + str(extra) + open(os.path.abspath(__file__), encoding="utf-8").read().split("def _way")[1].split("def checks")[0]).encode()).hexdigest()
    if os.path.exists(f) and json.load(open(f))["key"] == key: p = [tuple(c) for c in json.load(open(f))["path"]]
    else:
        gx, gz = sum(q[0] for q in goal) / len(goal), sum(q[1] for q in goal) / len(goal)
        h = lambda x, z, v: max(0.0, abs(x - gx) - 8) + abs(z - gz) * 0.98
        p = BT.astar(starts, lambda x, z, v: (x, z) in goal and v == gv, h, ok, cost, turn=0.15)
        if p is None: raise SystemExit("STOP (HQ): no way without jumps: " + name)
        json.dump(dict(key=key, path=p), open(f, "w"))
    surf, _ = BT.widen2(p); return p, surf


def path():
    """from the trail harbor_climb (its last cells are not touched) to the south side of camp 1: the middle cells (x, z, half blocks) and the
    surface of both lanes {(x, z): half blocks}"""
    import bands_trail as BT
    T = trails(); near = {}
    for c in T.values():
        for x, z, y in c:
            if PATH_BOX[0] - 4 <= x <= PATH_BOX[2] + 4 and PATH_BOX[1] - 4 <= z <= PATH_BOX[3] + 4: near[(x, z)] = y
    td = lambda x, z: min([math.hypot(x - a, z - b) for a, b in near] + [99])
    TD = {(x, z): td(x, z) for x in range(PATH_BOX[0], PATH_BOX[2] + 1) for z in range(-60, PATH_BOX[3] + 1)}
    r = sites()["camp_1"]["rect"]; inn = lambda x, z: r[0] <= x <= r[2] and r[1] <= z <= r[3]
    def ok(x, z, v, k):
        for a, c in ((0, 0), BT.side(k)):
            q = (x + a, z + c)
            if not (PATH_X[0] <= q[0] <= PATH_X[1] and PATH_BOX[1] < q[1] < PATH_BOX[3]) or wet(*q) or inn(*q) or TD.get(q, 99) < 2.2: return False
        return all(abs(v / 2 - gh(x + a, z + c)) <= CUT - 0.5 for a in (-1, 0, 1) for c in (-1, 0, 1))
    starts = []
    for (x, z), y in near.items():
        if math.dist((x, z), START) > 7: continue
        for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3), (-2, -2), (2, -2)):
            q = (x + dx, z + dz)
            if 2.2 <= TD.get(q, 99) <= 3.2:
                for dv in (-1, 0, 1):
                    v = int(round(2 * (y - 1))) + dv
                    if ok(*q, v, 3): starts.append((*q, v))
    # an animal's path: it bends round patches of ground, comes near the cliff over the cave and goes back from it
    cost = lambda x, z, v: 0.14 * abs(v / 2 - gh(x, z)) + 0.35 * vnoise3(x, 5, z, 9.0, 4904) + 0.14 * max(0.0, abs(x - np.interp(-z, *DRIFT)) - 1.5)
    goal = {(x, r[3] + 1) for x in range(r[0] + 5, r[2] - 3)}
    return _way("ebb_path_way", sorted(set(starts)), goal, 2 * sites()["camp_1"]["L"], ok, cost, (PATH_X, PATH_BOX, r, DRIFT))


def spur():
    """the last steps from the trail of the Harbor to the porch of camp 2 (the slope has steps of a block)"""
    import bands_trail as BT
    T = {(x, z): y for x, z, y in trails()["harbor_climb"] if SPUR_BOX[1] - 4 <= z <= SPUR_BOX[3] + 4}; r = sites()["camp_2"]["rect"]; L = sites()["camp_2"]["L"]
    td = lambda x, z: min(math.hypot(x - a, z - b) for a, b in T); inn = lambda x, z: r[0] <= x <= r[2] and r[1] <= z <= r[3]
    def ok(x, z, v, k):
        for a, c in ((0, 0), BT.side(k)):
            q = (x + a, z + c)
            if not (SPUR_BOX[0] + 3 < q[0] < SPUR_BOX[2] - 2 and SPUR_BOX[1] + 3 < q[1] < SPUR_BOX[3] - 3) or wet(*q) or inn(*q) or td(*q) < 2.2: return False
        return all(abs(v / 2 - gh(x + a, z + c)) <= CUT - 0.5 for a in (-1, 0, 1) for c in (-1, 0, 1) if not inn(x + a, z + c))
    starts = [(x + dx, z + dz, int(round(2 * (y - 1))) + dv) for (x, z), y in T.items() for dx, dz in ((-3, 0), (0, 3), (0, -3)) for dv in (-1, 0, 1) if 2.2 <= td(x + dx, z + dz) <= 3.2]
    starts = sorted({s for s in starts if ok(*s, 1)}); goal = {(x, r[3] + 1) for x in range(r[0] + 3, r[2] - 2)}
    cost = lambda x, z, v: 0.14 * abs(v / 2 - gh(x, z)) + 0.8 * vnoise3(x, 5, z, 6.0, 4905)
    return _way("ebb_spur_way", starts, goal, 2 * L, ok, cost, (SPUR_BOX, r, L))


# ------------------------------------------------------------------ the stop conditions
def checks(show=True):
    bad = []; T = []; S = sites(); tr = trails()
    for n, s in S.items():
        r = s["rect"]; g = {(x, z): gh(x, z) for x in range(r[0], r[2] + 1) for z in range(r[1], r[3] + 1)}; w = [q for q in g if wet(*q)]; L = s.get("L")
        if L is not None and s["tpl"] != "L3": cut, fill = max(g.values()) - L, L - min(g.values())
        elif L is not None: cut, fill = max(v for (x, z), v in g.items() if r[0] < x < r[2] and z > r[1]) - L, L - min(g.values())      # the hollow under the rock; its walls and roof stay
        else: cut = fill = 0
        d2, c, i = road_dist(r, tr); hb, zn = neighbours(r)
        T.append("%s %s %s to %s, ground %d..%d, L %s: cut %d, fill %d; road %s %.0f; bonfire %s %.0f; zone %s %.0f; water %d" % (n, s["tpl"], r, s["facing"], min(g.values()), max(g.values()), L, cut, fill, i, math.sqrt(d2), hb[1], hb[0], zn[1], zn[0], len(w)))
        if cut > (8 if s["tpl"] == "L3" else CUT) or fill > CUT: bad.append(n + " earthwork")
        if w: bad.append(n + " water")
        if hb[0] < 40 or zn[0] < 40: bad.append(n + " too near")
        if s.get("road") and not s["road"][0] <= math.sqrt(d2) <= s["road"][1]: bad.append(n + " road")
    if S["trace_1"]["box"][3] > 79: bad.append("trace_1 south of z 79")
    for nm, (p, s), lim in (("the band's footpath", path(), PATH_MAX), ("the steps to camp 2", spur(), 60)):
        d = [v / 2 - gh(*q) for q, v in s.items()]; T.append("%s: %d cells from %s to %s, %d turns, x %d..%d, cut %.1f, fill %.1f (<= 3)" % (nm, len(p), p[0], p[-1], sum((b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]) for a, b, c in zip(p, p[1:], p[2:])), min(q[0] for q in s), max(q[0] for q in s), -min(d), max(d)))
        if len(p) > lim or max(map(abs, d)) > CUT: bad.append(nm)
    if show: print("\n".join("  " + t for t in T))
    if bad: raise SystemExit("STOP (HQ): " + ", ".join(bad))


def picture():
    """the ground round every place (grey by height, water blue), the places, the footpath, the roads"""
    from PIL import Image, ImageDraw
    k = 4; tr = {(x, z) for c in trails().values() for x, z, _ in c}; p1 = path()[1]; p2 = spur()[1]
    def tile(n, b, rect=None, kk=k):
        h, w = b[3] - b[1] + 1, b[2] - b[0] + 1; g = GH[b[1] - Z0:b[3] - Z0 + 1, b[0] - X0:b[2] - X0 + 1]; lo, hi = int(g.min()), int(g.max()) + 1; im = Image.new("RGB", (w * kk, h * kk + 14), (20, 20, 20)); d = ImageDraw.Draw(im)
        for z in range(b[1], b[3] + 1):
            for x in range(b[0], b[2] + 1):
                c = int(70 + 170 * (gh(x, z) - lo) / max(hi - lo, 1)); col = (40, 80, 190) if wet(x, z) else (c, c, c)
                if (x, z) in tr: col = (240, 200, 0)
                if (x, z) in p1 or (x, z) in p2: col = (150, 90, 40)
                i, j = (x - b[0]) * kk, (z - b[1]) * kk + 14; d.rectangle([i, j, i + kk - 1, j + kk - 1], fill=col)
        for s in sites().values():
            r = s["rect"]
            if b[0] <= r[0] and r[2] <= b[2] and b[1] <= r[1] and r[3] <= b[3]: d.rectangle([(r[0] - b[0]) * kk, (r[1] - b[1]) * kk + 14, (r[2] - b[0] + 1) * kk - 1, (r[3] - b[1] + 1) * kk + 13], outline=(255, 50, 50), width=2)
        d.text((2, 1), n, fill="white"); return im
    A = [tile("footpath", (-1245, -315, -1150, 10), kk=3)]; B = [tile("%s %s" % (n, s["tpl"]), s["box"]) for n, s in sites().items()]; W = A[0].width + 10; x = W; y = 0; hh = 0; pos = []
    for im in B:
        if x + im.width > W + 760: x, y, hh = W, y + hh + 8, 0
        pos.append((im, x, y)); x += im.width + 8; hh = max(hh, im.height)
    out = Image.new("RGB", (W + 760, max(A[0].height, y + hh)), "white"); out.paste(A[0], (0, 0)); [out.paste(im, (i, j)) for im, i, j in pos]
    f = os.path.join(ROOT, "docs/reports/T-049/ebb_plan.png"); os.makedirs(os.path.dirname(f), exist_ok=True); out.quantize(64).save(f, optimize=True)


if __name__ == "__main__":
    checks()
    if "--check" not in sys.argv: picture()
