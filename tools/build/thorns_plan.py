#!/usr/bin/env python3
"""T-051: the Tower of Thorns (Р2): every number of the place on the frame of T-041 (ground.npz). Read by thorns_build.py (the blocks),
thorns_dp.py (datapack), thorns_check.py, thorns_routes.py. y of a floor = its block; feet = floor + 1.

  python3 tools/build/thorns_plan.py [--check]        the stop conditions of HQ and docs/reports/T-051/thorns_plan.png

The trail from the pad of the bonfire 19 is found by A* with a stamp of 2 x 2 cells (half blocks, flights of stairs of at most 10 with a landing);
the result is kept in server/build/r2/thorns_search.json by the hash of the ground and of the search."""
import hashlib, heapq, inspect, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalice_plan import Before, KEY, gh, ROOT, OUT, AIR
from tunnel_plan import kd, colour, view
from castle_build import vnoise3
BOX = (-1082, -210, -1004, -96, 176, 312)                     # x1 z1 x2 z2 y1 y2; the same x and z in thorns_step.sh
CX, CZ = -1026, -185                                          # the middle of the tower
TOP = 247                                                     # the floor of the plinth (feet 248)
FEET = dict(hall=248, slits=257, rot=265, snow=273, rooms=283, roof=296)
PADN = -96                                                    # the northern row of the pad of the bonfire 19 (feet 188), x -1074..-1064
LMAX, CUT, CUT0, FILL = 140, 4, 6, 4
GATE = (-1035, -189, -181)                                    # the western side of the plinth: x, z of its cells
def rel(x, z): return x - CX, z - CZ
def plinth(x, z): a, b = abs(x - CX), abs(z - CZ); return a <= 9 and b <= 9 and a + b <= 13
def ring(x, z): return not plinth(x, z) and any(plinth(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1))      # the roots of the plinth and the parapet over them
def base(x, z): a, b = abs(x - CX), abs(z - CZ); return a <= 7 and b <= 7 and a + b <= 10                              # the lowest tier, from outside
D4 = ((0, -1), (1, 0), (0, 1), (-1, 0))                       # north, east, south, west


def front(x, z, k):
    """the two cells a 2 x 2 stamp with its corner at (x, z) gains when it moves by one in the direction k"""
    dx, dz = D4[k]
    return [(x + 2, z), (x + 2, z + 1)] if dx > 0 else [(x - 1, z), (x - 1, z + 1)] if dx < 0 else [(x, z + 2), (x + 1, z + 2)] if dz > 0 else [(x, z - 1), (x + 1, z - 1)]


def search():
    """state: the corner of the stamp, the level (half blocks), the direction, the stairs in a row (0..10), the level rows in a row (0..2)"""
    f = os.path.join(OUT, "thorns_search.json"); key = hashlib.sha1((KEY + inspect.getsource(search) + inspect.getsource(front) + str((PADN, GATE, TOP, CUT, CUT0, FILL))).encode()).hexdigest()
    if os.path.exists(f) and json.load(open(f))["key"] == key: return [tuple(r) for r in json.load(open(f))["rows"]]
    goal = lambda x, z, v: v == 2 * TOP and x == GATE[0] - 3 and GATE[1] + 2 <= z <= GATE[2] - 1
    q = []; best = {}; prev = {}
    for x in range(-1074, -1065): s = (x, PADN, 2 * 187, 0, 0, 2); best[s] = 0; heapq.heappush(q, (0, 0, s))
    n = 0
    while q:
        _, c, s = heapq.heappop(q)
        if c > best[s] + 1e-9: continue
        x, z, v, k, st, fl = s
        if goal(x, z, v) and fl >= 2: break
        for t in range(4):
            if (t - k) % 4 == 2 or (t != k and fl < 2): continue
            cells = front(x, z, t); X, Z = x + D4[t][0], z + D4[t][1]
            if not (BOX[0] + 3 < X < BOX[2] - 3 and BOX[1] + 3 < Z <= PADN): continue
            if any(plinth(*a) or ring(*a) for a in cells): continue
            early = Z > PADN - 12
            for dv in (0, 1, 2, -1):
                if dv == 2 and (v % 2 or st >= 10 or (st == 0 and fl < 2)): continue
                w = v + dv; g = [gh(*a) for a in cells]; e = [w / 2 - a for a in g]
                if min(e) < -(CUT0 if early else CUT) or max(e) > FILL: continue
                m = (X, Z, w, t, st + 1 if dv == 2 else 0, min(2, fl + 1) if dv == 0 else 0)
                u = c + 1 + 0.10 * sum(abs(a) + 0.35 * max(0, abs(a) - 1) ** 2 for a in e) + (0.8 if t != k else 0) + (0.12 if dv == 2 else 0.06 if dv else 0) + (0.5 if dv < 0 else 0)
                if u < best.get(m, 1e9) - 1e-9:
                    best[m] = u; prev[m] = s; h = abs(X - GATE[0] + 3) + max(0, Z - GATE[2] + 1); heapq.heappush(q, (u + max(h, abs(2 * TOP - w) / 2), u, m))
    else: raise SystemExit("STOP (HQ): no trail without jumps from the bonfire 19 to the plinth (cut %d, fill %d)" % (CUT, FILL))
    out = [s]
    while s in prev: s = prev[s]; out.append(s)
    out = out[::-1]; json.dump(dict(key=key, rows=out), open(f, "w")); return out


_T = None
def trail():
    """the rows of the trail: [dict(cells, v, stair, k)] in walking order; cell -> (level in half blocks, facing of the stair or None)"""
    global _T
    if _T: return _T
    R = search(); rows = []; cells = {}
    for a, b in zip(R, R[1:]):
        c = front(a[0], a[1], b[3]); st = b[2] - a[2] == 2
        for q in c:
            if q in cells: raise SystemExit("STOP: the trail crosses itself at %s" % (q,))
            cells[q] = (b[2], ("north", "east", "south", "west")[b[3]] if st else None)
        rows.append(dict(cells=c, v=b[2], stair=st, k=b[3]))
    _T = rows, cells, R; return _T


def flights(rows):
    out = []; n = 0
    for r in rows + [dict(stair=False)]:
        if r["stair"]: n += 1
        elif n: out.append(n); n = 0
    return out


def checks(out=print):
    bad = []
    def rep(ok, t): bad.append(t) if not ok else None; out(("  ok   " if ok else "  STOP ") + t)
    P = [(x, z) for x in range(CX - 10, CX + 11) for z in range(CZ - 10, CZ + 11) if plinth(x, z)]; Q = [(x, z) for x in range(CX - 11, CX + 12) for z in range(CZ - 11, CZ + 12) if ring(x, z)]
    d = [TOP - gh(*c) for c in P]; e = [TOP - gh(*c) for c in Q]
    rep(max(d) <= 18, "the plinth, %d cells, floor %d: cut %d, fill %d (<= 18); under the walls of roots round it fill %d" % (len(P), TOP, -min(d), max(d), max(e)))
    rows, cells, R = trail(); f = flights(rows); w = [(v / 2 - gh(*q), q) for q, (v, _) in cells.items()]
    rep(len(rows) <= LMAX, "the trail: %d rows, feet %.1f -> %.1f, flights of stairs %s (<= 12), %d turns" % (len(rows), R[0][2] / 2 + 1, R[-1][2] / 2 + 1, f, sum(a[3] != b[3] for a, b in zip(R, R[1:])))); rep(max(f + [0]) <= 12, "the longest flight %d" % max(f + [0]))
    rep(-min(w)[0] <= 6 and max(w)[0] <= 6, "the trail: cut %.1f at %s, fill %.1f at %s (<= 6)" % (-min(w)[0], min(w)[1], max(w)[0], max(w)[1]))
    import chalice_plan as C
    hi = [(x, z) for x in range(CX - 60, CX + 61) for z in range(CZ - 60, CZ + 61) if math.hypot(x - CX, z - CZ) <= 60 and gh(x, z) > 262]; rep(not hi, "rock over y 262 within 60 of the tower: %d columns" % len(hi))
    rep(all(kd(*q) == 0 for q in list(cells) + P + Q), "no trail, pad or place of the frame under it")
    if bad: raise SystemExit("STOP (HQ): " + "; ".join(bad))


def picture(b):
    from PIL import Image, ImageDraw
    now = b.now; sky = (225, 235, 245); c = lambda s: sky if s.split("[")[0] in (AIR, "minecraft:barrier") else colour(s)
    def topv(i, j):
        x, z = BOX[0] + i, BOX[1] + j
        for y in range(BOX[5], 150, -1):
            s = now(x, y, z)
            if s.split("[")[0] not in (AIR, "minecraft:barrier"): return np.clip(np.array(colour(s), float) * (0.35 + 0.65 * (y - 150) / 150), 0, 255).astype(int)
        return sky
    rows, cells, _ = trail(); H = 64; prof = Image.new("RGB", (len(rows) * 7 + 20, H * 6 + 20), "white"); g = ImageDraw.Draw(prof)
    for i, r in enumerate(rows):
        a = [gh(*q) for q in r["cells"]]; Y = lambda v: 6 * (252 - v)
        g.rectangle((i * 7, Y(max(a)), i * 7 + 6, H * 6 + 18), fill=(190, 190, 190)); g.rectangle((i * 7, Y(min(a)), i * 7 + 6, H * 6 + 18), fill=(150, 150, 150)); g.line((i * 7, Y(r["v"] / 2), i * 7 + 6, Y(r["v"] / 2)), fill=(200, 30, 30) if r["stair"] else (30, 60, 200), width=2)
    sec = lambda f: view(37, 90, 5, lambda i, j: c(now(*f(i, 311 - j))))
    A, B = sec(lambda i, y: (CX - 18 + i, y, CZ)), sec(lambda i, y: (CX, y, CZ - 18 + i)); S = Image.new("RGB", (A.width * 2 + 10, A.height), "white"); S.paste(A, (0, 0)); S.paste(B, (A.width + 10, 0))
    L = []
    for k, y in (("hall", 249), ("slits", 258), ("rot", 266), ("snow", 274), ("rooms", 284), ("roof", 296)): L.append((k, view(23, 23, 9, lambda i, j, y=y: next((np.clip(np.array(colour(now(CX - 11 + i, y - t, CZ - 11 + j)), float) * (1 - 0.18 * t), 0, 255).astype(int) for t in range(5) if now(CX - 11 + i, y - t, CZ - 11 + j) != AIR), sky))))
    F = Image.new("RGB", (sum(i.width + 8 for _, i in L), L[0][1].height), "white"); x = 0
    for _, i in L: F.paste(i, (x, 0)); x += i.width + 8
    parts = [("top view, x %d..%d, z %d..%d (north up)" % (BOX[0], BOX[2], BOX[1], BOX[3]), view(BOX[2] - BOX[0] + 1, BOX[3] - BOX[1] + 1, 6, topv)), ("the profile of the trail: grey the ground under its two lanes, red stairs, blue level and half steps", prof), ("sections of the tower west - east and north - south, y 311..222", S), ("the tiers from above: " + ", ".join(k for k, _ in L), F)]
    W = Image.new("RGB", (max(i.width for _, i in parts) + 8, sum(i.height + 20 for _, i in parts)), "white"); d = ImageDraw.Draw(W); y = 0
    for t, i in parts: d.text((4, y + 4), t, fill="black"); W.paste(i, (4, y + 18)); y += i.height + 20
    p = os.path.join(ROOT, "docs/reports/T-051/thorns_plan.png"); W.quantize(96).save(p, optimize=True)


if __name__ == "__main__":
    checks()
    if "--check" not in sys.argv:
        import thorns_build; b, m = thorns_build.build(); picture(b)
