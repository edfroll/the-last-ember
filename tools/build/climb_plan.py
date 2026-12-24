#!/usr/bin/env python3
"""T-048: the Dangerous Climb (Р2): every number of the place on the frame of T-041 (ground.npz). Read by climb_build.py (the blocks), climb_dp.py
(datapack), climb_check.py, passes_routes.py. y of a floor = its block; feet = floor + 1.

  python3 tools/build/climb_plan.py        the stop conditions of HQ and docs/reports/T-048/climb_plan.png (section along both sides, top view)

Both sides are found by the same search from the pad of the bonfire 19 down (dynamic programming over the place, the level and the number of the
ledge; the price = the cut, the fill, the free fall): the west 16 ledges 4 deep with flights of 6..8, the east 9 of them with flights of 6..9 and
then the wooden scaffold. The result is kept in climb_search.json (server/build/r2) by the hash of the ground and of the search."""
import hashlib, inspect, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalice_plan import Before, D, X0, Z0, KEY, gh, ROOT, OUT, AIR, WATER
from tunnel_plan import kd, colour, view, sheet
from castle_build import vnoise3
BOX = (-1152, -112, -1008, -16, 62, 226)                      # x1 z1 x2 z2 y1 y2; the same x and z in climb_step.sh
CX, CZ, PF = -1069, -91, 187                                  # the pad of the bonfire 19: its middle and its floor (feet 188), 11 x 11
PAD = (CX - 5, CZ - 5, CX + 5, CZ + 5)
NW, NE = 16, 9                                                # ledges in the west; rock ledges in the east (three flights of the scaffold after them)
FALLS = (6, 12)                                               # the crumbling ledges, from below
W_W, W_E = 7, 6                                               # the widths the search works with
START = (-1149, -26, 73)                                      # the end of harbor_climb (T-041): the floor of the trail
MOUTH = (-1015, -80)                                          # nine cells out on the floor of the valley


def search(dirn, x_in, n, z1, z2, starts, w, drops, shifts, depth, layers, zm, outcap, salt):
    """from the pad down. State: the column of the inner row (steps outward from x_in), the first row, the level. A step to the next ledge below:
    its inner column is s further out (the ladder stands there), its level is lower by a drop, it moves by -1..1 along the slope"""
    g = np.array([[gh(x_in + dirn * o, z) for z in range(z1, z2 + 1)] for o in range(n)], float); nz = z2 - z1 + 1; L0 = int(g.min()) - 2; NL = PF - L0 + 1; INF = 1e9; cost = {}
    for dp in sorted({depth(s) for s in shifts}):
        C = np.full((n, nz, NL), INF)
        for o in range(n - dp - 1):
            for z in range(zm, nz - w - zm + 1):
                a = g[o:o + dp, z - zm:z + w + zm]
                for li in range(max(0, int(a.max()) - 8 - L0), min(NL, int(a.min()) - L0 + 13)):
                    d = a - (li + L0); f = np.clip(-d, 0, None); u = np.clip(d, 0, None)
                    C[o, z, li] = 0.5 * u.sum() + 0.15 * u.max() ** 2 + 0.5 * f.sum() + max(0, f.max() - 3) ** 2 + (3 * max(0, li + L0 - g[o + dp, z:z + w].min() - 9) if outcap else 0) + 14 * vnoise3(o, 3, z, 5.0, salt)
        cost[dp] = C
    best = np.full((n, nz, NL), INF)
    for o, z in starts: best[o, z - z1, PF - L0] = 0
    lay = [best]; back = [None]
    for k in range(layers):
        nb = np.full((n, nz, NL), INF); p = np.zeros((n, nz, NL), np.int32)
        for i, s in enumerate(shifts):
            base = lay[-1] + (cost[depth(s)] if k else 0)
            for j, dr in enumerate(drops):
                for m in (-1, 0, 1):
                    A = np.full((n, nz, NL), INF); A[s:, max(0, m):nz - max(0, -m), :NL - dr] = base[:n - s, max(0, -m):nz - max(0, m), dr:]
                    q = A < nb; nb[q] = A[q]; p[q] = i * 100 + j * 10 + m + 1
        lay.append(nb); back.append(p)
    def path(k, o, z, li):
        out = [(o, z, li)]
        while k:
            v = int(back[k][o, z, li]); o -= shifts[v // 100]; li += drops[v // 10 % 10]; z -= v % 10 - 1; out.append((o, z, li)); k -= 1
        return [(x_in + dirn * a, z1 + b, L0 + c) for a, b, c in out[::-1]]
    return g, L0, lay, cost, path


def find():
    f = os.path.join(OUT, "climb_search.json"); key = hashlib.sha1((KEY + inspect.getsource(search) + inspect.getsource(find) + str((CX, CZ, PF, NW, NE, W_W, W_E))).encode()).hexdigest()
    if os.path.exists(f) and json.load(open(f))["key"] == key: d = json.load(open(f)); return d["west"], d["east"], d["shift"]
    # the west: 4 deep; the first ladder comes up inside the western edge of the pad, never at its northern row
    g, L0, lay, cost, path = search(-1, CX, 70, -106, -66, [(o, z) for o in (1, 2) for z in range(CZ - 3, CZ)], W_W, (6, 7, 8), (1, 2, 3, 4), lambda s: 4, NW, 0, True, 4831)
    T = (lay[NW] + cost[4])[:, :, 78 - L0:90 - L0]; o, z, li = np.unravel_index(T.argmin(), T.shape); west = path(NW, int(o), int(z), int(li) + 78 - L0)[1:]
    # the east: its depth follows the shift of the next flight; the last ledge must stand over the floor of the valley
    g, L0, lay, cost, path = search(1, CX + 2, 62, -95, -70, [(o, z) for o in (0, 1) for z in range(CZ, CZ + 4)], W_E, (6, 7, 8, 9), (1, 2, 3, 4, 5), lambda s: max(3, s + 1) + 1, NE, 1, False, 4832); b = (1e8,)
    for L in (107, 108):
        for o in range(30, 50):
            for z in range(1, lay[NE].shape[1] - 7):
                for s in (2, 3, 4, 5):
                    a = g[o:o + s + 1, z - 1:z + 7] - L; c = lay[NE][o, z, L - L0]
                    if c > 1e8 or a.max() > 8 or g[o + s:o + s + 5, z - 1:z + 7].max() > 84: continue
                    v = c + 0.5 * a.clip(0).sum() + 0.15 * max(0, a.max()) ** 2 + 9.0 * abs(z - 95 + 2 + 82)
                    if v < b[0]: b = (v, o, z, L - L0, s)
    if len(b) < 5: raise SystemExit("STOP (HQ): no descent to the valley with a cut <= 8 and flights <= 9")
    east = path(NE, *b[1:4])[1:]; json.dump(dict(key=key, west=west, east=east, shift=b[4]), open(f, "w")); return west, east, b[4]


def ladders(rows, first=None, apart=3, wide={}):
    """the row of every flight: inside both ledges it joins, by turns on the northern and the southern side, at least `apart` rows from the one before.
    rows = [(z1, z2)] of the ledges in walking order; returns the rows of the flights 0-1, 1-2, ..."""
    n = len(rows); opts = [range(max(rows[i][0], rows[i + 1][0]), min(rows[i][1], rows[i + 1][1]) + 1) for i in range(n - 1)]; best = {}
    for z in opts[0]: best[(0, z)] = (0 if first is None or z in first else 50, None)
    for i in range(1, n - 1):
        for z in opts[i]:
            c = (1e9, None)
            for y in opts[i - 1]:
                v = best[(i - 1, y)][0]; d = abs(z - y); need = wide.get(i, apart)
                if d < need: v += 1000
                e = [abs(z - q) for r in (rows[i], rows[i + 1]) for q in r]; v += 2 * sum(k == 0 for k in e) - 0.3 * d
                if i > 1:
                    x = best[(i - 1, y)][1]
                    if x is not None and (y - x) * (z - y) > 0: v += 200
                c = min(c, (v, y))
            best[(i, z)] = c
    z = min(opts[-1], key=lambda q: best[(n - 2, q)][0])
    if best[(n - 2, z)][0] > 199: raise SystemExit("STOP: the flights cannot change sides: %s" % best[(n - 2, z)][0])
    out = [z]
    for i in range(n - 2, 0, -1): z = best[(i, z)][1]; out.append(z)
    return out[::-1]


def cutof(x1, x2, z1, z2, L): return max(gh(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)) - L


_W = None
def layout():
    """everything of both sides, computed once"""
    global _W
    if _W: return _W
    w, e, sh = find()
    # ------------------------------------------------ west: x of the search is the inner row
    A = [dict(k=i, x1=x - 3, x2=x, z1=z, z2=z + W_W - 1, L=L) for i, (x, z, L) in enumerate(w[::-1], 1)]
    for k in FALLS:                                                            # a crumbling ledge: 8 wide, the one under it reaches as far
        a, u = A[k - 1], A[k - 2]; z1, z2 = min((r for r in ((a["z1"] - 1, a["z2"]), (a["z1"], a["z2"] + 1))), key=lambda r: cutof(a["x1"], a["x2"], *r, a["L"])); a["z1"], a["z2"] = z1, z2
        u["z1"], u["z2"] = min(u["z1"], z1 + 1), max(u["z2"], z2 - 1)
    for a in A:                                                                # the others: 6..8, whatever side costs less
        if a["k"] in FALLS or a["k"] + 1 in FALLS: continue
        r = vnoise3(a["k"], 1, 1, 1.0, 4833); c = lambda z1, z2: cutof(a["x1"], a["x2"], z1, z2, a["L"])
        if r > 0.62 and min(c(a["z1"] - 1, a["z2"]), c(a["z1"], a["z2"] + 1)) <= 6: s = c(a["z1"] - 1, a["z2"]) <= c(a["z1"], a["z2"] + 1); a["z1"] -= s; a["z2"] += not s
    rows = [(a["z1"], a["z2"]) for a in A] + [(PAD[1] + 3, PAD[3] - 1)]; zz = ladders(rows, wide={k - 1: 5 for k in FALLS})
    F = [dict(k=a["k"], x=a["x2"], z=z, y1=a["L"] + 1, y2=(A[i + 1]["L"] if i + 1 < len(A) else PF)) for i, (a, z) in enumerate(zip(A, zz))]
    for k in FALLS:                                                            # the middle that falls, the hollow under it
        a, u = A[k - 1], A[k - 2]; za, zd = sorted((F[k - 2]["z"], F[k - 1]["z"])); a["mid"] = (a["x1"], za + 1, a["x2"] - 1, zd - 1); a["under"] = (a["x1"], za + 1, a["x2"] - 1, zd - 1, u["L"] + 1, a["L"] - 1)
    # ------------------------------------------------ east: x1 = the inner row, the walk is d deep, then a row of rails; rails at both ends too
    E = []
    for i, (x, z, L) in enumerate(e, 1):
        s = (e[i][0] - x) if i < len(e) else sh; d = max(3, s + 1); E.append(dict(k=i, x1=x, x2=x + d - 1, z1=z, z2=z + W_E - 1, L=L, s=s))
    M = E[-1]; xs = M["x1"] + sh; g0 = max(gh(x, z) for x in range(xs, xs + 3) for z in range(M["z1"], M["z2"] + 1)); H = M["L"] - g0; d1, d2 = math.ceil(H / 3), math.ceil((H - math.ceil(H / 3)) / 2)
    zs = M["z1"] + 1; rows = [(PAD[1] + 4, PAD[3] - 1)] + [(a["z1"], a["z2"]) for a in E] + [(zs, zs + 2)] * 3
    zz = ladders(rows, apart=3, wide={len(E) + 1: 2, len(E) + 2: 2}); up = [PF] + [a["L"] for a in E]; G = []
    for i, a in enumerate(E): G.append(dict(k=i + 1, x=a["x1"], z=zz[i], y1=a["L"] + 1, y2=up[i]))
    P1, P2 = M["L"] - d1, M["L"] - d1 - d2; T = [dict(k=1, x1=xs, x2=xs + 2, z1=zs, z2=zs + 2, L=P1), dict(k=2, x1=xs, x2=xs + 2, z1=zs, z2=zs + 2, L=P2)]
    for j, (lo, hi) in enumerate(((P1, M["L"]), (P2, P1), (g0, P2))): G.append(dict(k=len(E) + 1 + j, x=xs, z=zz[len(E) + j], y1=lo + 1, y2=hi))
    _W = dict(W=A, FW=F, E=E, FE=G, T=T, floor=g0, xs=xs, zs=zs); return _W


# ------------------------------------------------------------------ the path along the foot of the slope: from the end of harbor_climb to the first ledge
def trail():
    import bands_trail as BT
    A = layout()["W"]; a = A[0]; f = os.path.join(OUT, "climb_trail.json"); CUT = 3
    feetp = {(x, z) for q in A[:3] for x in range(q["x1"] - 1, q["x2"] + 2) for z in range(q["z1"] - 1, q["z2"] + 2)}
    key = hashlib.sha1((KEY + inspect.getsource(trail) + str(A[:3])).encode()).hexdigest()
    if os.path.exists(f) and json.load(open(f))["key"] == key: p = [tuple(c) for c in json.load(open(f))["path"]]
    else:
        def ok(x, z, v, k):
            for i, j in ((0, 0), BT.side(k)):
                q = (x + i, z + j)
                if not (BOX[0] + 1 < q[0] < BOX[2] and BOX[1] + 2 < q[1] < BOX[3] - 1) or q in feetp: return False
            return all(abs(v / 2 - gh(x + i, z + j)) <= CUT for i in (-1, 0, 1) for j in (-1, 0, 1))
        goal = lambda x, z, v: x == a["x1"] - 2 and a["z1"] < z < a["z2"] and v == 2 * a["L"]
        cost = lambda x, z, v: 0.25 * abs(v / 2 - gh(x, z)) + 0.9 * vnoise3(x, 5, z, 7.0, 4834)
        h = lambda x, z, v: max(abs(x - a["x1"] + 2) + max(0, z - a["z2"], a["z1"] - z), abs(v - 2 * a["L"]))
        p = BT.astar([(START[0], START[1], 2 * START[2])], goal, h, ok, cost, turn=0.25)
        if p is None: raise SystemExit("STOP (HQ): no path without jumps from harbor_climb to the first ledge")
        json.dump(dict(key=key, path=p), open(f, "w"))
    s, _ = BT.widen2(p); x, z, v = p[-1]
    for i in (1,):
        for j in (0, 1): s.setdefault((x + i, z + j), v)
    s.setdefault((x, z + 1), v); return p, s


def outer(a, side):
    """the cells just outside a ledge: [(cell of the ledge, cell outside)]"""
    out = []
    for x in range(a["x1"], a["x2"] + 1):
        for z in range(a["z1"], a["z2"] + 1):
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + i, z + j)
                if not (a["x1"] <= q[0] <= a["x2"] and a["z1"] <= q[1] <= a["z2"]): out.append(((x, z), q))
    return out


def checks(out=print):
    bad = []
    def rep(ok, t): bad.append(t) if not ok else None; out(("  ok   " if ok else "  STOP ") + t)
    Q = layout(); A, F, E, G = Q["W"], Q["FW"], Q["E"], Q["FE"]
    d = [gh(x, z) - PF for x in range(PAD[0], PAD[2] + 1) for z in range(PAD[1], PAD[3] + 1)]; rep(max(d) <= 8, "the pad of the bonfire 19, feet %d: cut %d, fill %d" % (PF + 1, max(d), -min(d)))
    c = {a["k"]: cutof(a["x1"], a["x2"], a["z1"], a["z2"], a["L"]) for a in A}; rep(15 <= len(A) <= 18 and max(c.values()) <= 8, "west: %d ledges, the deepest cut %d (<= 8): %s" % (len(A), max(c.values()), list(c.values())))
    r = [f["y2"] - f["y1"] + 1 for f in F]; rep(all(6 <= q <= 8 for q in r), "the flights: %s (6..8), rows %s" % (r, [f["z"] for f in F])); rep(all(abs(p["z"] - q["z"]) >= 3 for p, q in zip(F, F[1:])), "two flights in a row are never over each other")
    out("       widths %s, levels %s" % ([a["z2"] - a["z1"] + 1 for a in A], [a["L"] for a in A]))
    for k in FALLS:
        a, u = A[k - 1], A[k - 2]; m = a["mid"]; rep(m[3] - m[1] + 1 >= 3 and u["z1"] <= m[1] and m[3] <= u["z2"] and a["L"] - u["L"] <= 8, "crumbling ledge %d: the middle %d x %d falls %d onto the ledge below; the hatch, the edge and the next flight go round it" % (k, m[2] - m[0] + 1, m[3] - m[1] + 1, a["L"] - u["L"]))
    c = {a["k"]: cutof(a["x1"], a["x2"], a["z1"], a["z2"], a["L"]) for a in E}; rep(max(c.values()) <= 8, "east: %d ledges and %d scaffolds, the deepest cut %d (<= 8): %s" % (len(E), len(Q["T"]), max(c.values()), list(c.values())))
    r = [f["y2"] - f["y1"] + 1 for f in G]; rep(max(r) <= 9, "the flights: %s (<= 9), rows %s" % (r, [f["z"] for f in G])); out("       from feet %d to %d; the scaffold at x %d..%d z %d..%d" % (PF + 1, Q["floor"] + 1, Q["xs"], Q["xs"] + 2, Q["zs"], Q["zs"] + 2))
    p, s = trail(); w = [v / 2 - gh(*q) for q, v in s.items()]; rep(max(map(abs, w)) <= 4, "the path to the first ledge: %d cells, cut %.1f, fill %.1f" % (len(p), -min(w), max(w)))
    if bad: raise SystemExit("STOP (HQ): " + "; ".join(bad))


def picture(b):
    now = b.now; sky = (225, 235, 245); c = lambda s: sky if s == AIR else colour(s); Q = layout()
    def zof(x):
        q = [a for a in Q["W"] + Q["E"] if a["x1"] <= x <= a["x2"]]; return (q[0]["z1"] + q[0]["z2"]) // 2 if q else CZ
    sec = view(145, 130, 6, lambda i, j: c(now(-1152 + i, 200 - j, zof(-1152 + i))))
    def front(x1, x2):
        def f(i, j):
            z, y = -104 + i, 200 - j; r = range(x1, x2 + (1 if x2 > x1 else -1), 1 if x2 > x1 else -1)
            for n, x in enumerate(r):
                s = now(x, y, z)
                if s != AIR: return tuple(int(v * (1 - 0.55 * n / len(r)) + 235 * 0.55 * n / len(r)) for v in colour(s))
            return sky
        return view(40, 130, 6, f)
    def topv(i, j):
        x, z = -1152 + i, -112 + j
        for y in range(210, 66, -1):
            s = now(x, y, z)
            if s != AIR: return np.clip(np.array(colour(s), float) * (0.45 + 0.55 * (y - 70) / 130), 0, 255).astype(int)
        return sky
    from PIL import Image
    w, e = front(-1140, -1066), front(-1010, -1060); P2 = Image.new("RGB", (w.width + e.width + 20, w.height), "white"); P2.paste(w, (0, 0)); P2.paste(e, (w.width + 20, 0))
    sheet("climb_plan.png", [("section along both sides (z follows the ledges), x -1152..-1008, y 200..71", sec), ("seen from the west | from the east, z -104..-65, y 200..71", P2), ("top view, x -1152..-1008, z -112..-16", view(145, 97, 6, topv))])


if __name__ == "__main__":
    checks()
    if "--check" not in sys.argv:
        import climb_build; b, m = climb_build.build(); picture(b)
