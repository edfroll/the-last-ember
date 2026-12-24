#!/usr/bin/env python3
"""T-048: the Ice Grotto of the Witch (Р2): every number of the place on the frame of T-041 (ground.npz). Read by ice_build.py (the blocks),
ice_dp.py (datapack), ice_check.py, passes_routes.py. y of a floor = its block; feet = floor + 1; the ridge trail in half blocks.

  python3 tools/build/ice_plan.py        the stop conditions of HQ and docs/reports/T-048/ice_plan.png (the hall, its sections, the trail)"""
import hashlib, heapq, inspect, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalice_plan import Before, D, GH, X0, Z0, KEY, gh, ROOT, OUT, AIR, WATER
from tunnel_plan import kd, colour, view, sheet
from castle_build import vnoise3
BOX = (-828, -196, -770, -70, 92, 236)                        # x1 z1 x2 z2 y1 y2; the same x and z in ice_step.sh
HALL = (-822, -189, -805, -176); FL, TOP = 190, 197           # the hall 18 x 14, its floor and its highest air
CUTS = [(-809, -189, -805, -185), (-822, -179, -818, -176)]   # there the slope is nearer than 3 blocks
SLIT = (-799, -184, -183)                                     # the way in: x, its two rows; three high
GALLERY = (-804, -799)                                        # from the hall to the slope
OUTPOST = (-777, -92, -764, -69)
START_X = -778
CAULDRONS = [(-813, -187), (-817, -182), (-812, -178)]        # north, middle (the witch sleeps by it), south; under each a soul fire
SLEEP = (-816, -182)                                          # where she stands and stirs
CHEST = (-821, 191, -184)                                     # under the altar; the lock over it
CAGES = [(-819, -187), (-808, -178)]                          # the decoration: 3 x 3, the middle of each
STRAYS = [(-815, -185), (-815, -178), (-808, -182)]
MID = (-813.0, 191, -182.0)                                   # the middle of the hall
LAMP = [(-801, 202, -185), (-801, 202, -184), (-801, 203, -185)]      # the green light over the slit, high enough to be seen over the rail of the trail
SPOT = (-801, 201, -187, -800, 204, -182)                       # T-049: all the rock of this box glows with it (a point 177 blocks away reads as a star)
D4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
def side(k): return {0: (0, 1), 1: (0, -1), 2: (-1, 0), 3: (1, 0), -1: (1, 0)}[k]


def cell(x, z):
    """in the hall: an oval, the two corners by the slope left out, the other two rounded"""
    x1, z1, x2, z2 = HALL
    if not (x1 <= x <= x2 and z1 <= z <= z2) or any(a <= x <= c and b <= z <= d for a, b, c, d in CUTS): return False
    return (x - x1) + (z - z1) >= 3 and (x2 - x) + (z2 - z) >= 3
def edge(x, z):
    """how many cells from the wall"""
    r = 0
    while all(cell(x + i, z + j) for i in range(-r - 1, r + 2) for j in range(-r - 1, r + 2)): r += 1
    return r
def height(x, z): return min(TOP, FL + 4 + edge(x, z) * 2 - (vnoise3(x, 1, z, 3.0, 4861) > 0.62)) if cell(x, z) else 0
def hall(): return {(x, y, z) for x in range(HALL[0], HALL[2] + 1) for z in range(HALL[1], HALL[3] + 1) if cell(x, z) for y in range(FL + 1, height(x, z) + 1)}
def gallery(): return {(x, y, z) for x in range(GALLERY[0], GALLERY[1] + 1) for z in SLIT[1:] for y in range(FL + 1, FL + 4)}


def trail():
    """from the road 12 - 13 along the ridge to the slit, two wide: [(x, z, half blocks of the top)], {(x, z): half blocks}, {(x, z): facing of a
    stair}. Steps of half a block and stairs of a whole one; a turn is level, on its inner side the next cell too, two stairs never meet back to back"""
    f = os.path.join(OUT, "ice_trail.json"); CUT = 5; b = BOX
    key = hashlib.sha1((KEY + inspect.getsource(trail)).encode()).hexdigest()
    if os.path.exists(f) and json.load(open(f))["key"] == key: d = json.load(open(f)); return finish([tuple(c) for c in d["path"]])
    goal = (SLIT[0] + 1, SLIT[1], 2 * FL); memo = {}
    def one(x, z):
        if (x, z) not in memo:
            memo[(x, z)] = None if not (b[0] + 2 < x < b[2] - 1 and b[1] + 2 < z < b[3] - 2) or OUTPOST[0] - 1 <= x <= OUTPOST[2] + 1 and OUTPOST[1] - 1 <= z <= OUTPOST[3] + 1 or kd(x, z) == 2 else gh(x, z)
        return memo[(x, z)]
    def ok(x, z, v, k):
        """both lanes within the cut and the fill"""
        for i, j in ((0, 0), side(k)):
            g = one(x + i, z + j)
            if g is None or abs(v / 2 - g) > CUT: return False
        return True
    starts = []
    for x in range(START_X - 14, START_X + 1):
        for z in range(-82, -76):
            if kd(x, z) == 2 and kd(x, z - 1) != 2 and kd(x + 1, z) == 2:
                y = gh(x, z); starts.append((x, z - 1, 2 * y))
    h = lambda x, z, v: max(abs(x - goal[0]) + abs(z - goal[1]), abs(v - goal[2]) * 0.5)
    pq = []; best = {}; prev = {}
    for x, z, v in starts:
        for vv in (v - 1, v, v + 1, v + 2): k = (x, z, vv, 3, 3, 0, 1); best[k] = 0; heapq.heappush(pq, (h(x, z, vv), 0, k))
    while pq:
        _, c, k = heapq.heappop(pq)
        if best[k] < c: continue
        x, z, v, d, r, dv, fl = k
        if (x, z, v) == goal and d == 3:
            p = [k]
            while p[-1] in prev: p.append(prev[p[-1]])
            p = [q[:3] for q in p[::-1]]; json.dump(dict(key=key, path=p), open(f, "w")); return finish(p)
        for n, (i, j) in enumerate(D4):
            if (i, j) == (-D4[d][0], -D4[d][1]) or n != d and (r < 3 or not fl): continue
            nr = 1 if n != d else min(3, r + 1); nx, nz = x + i, z + j
            for e in ((0,) if n != d and side(d) == (i, j) else (0, 1, 2) if n != d or r == 1 else (-1, 0, 1, 2, -2)):
                if abs(e) == 2 and (v % 2 or dv * e < 0 or abs(dv) == 1): continue      # a stair stands on whole blocks, not beside its opposite
                if abs(e) == 1 and abs(dv) == 2: continue
                if not ok(nx, nz, v + e, n) or n != d and not ok(x, z, v, n): continue
                q = (nx, nz, v + e, n, nr, e, int(not e))
                nc = c + 1 + 2.0 * (kd(nx, nz) == 3) + 0.18 * abs((v + e) / 2 - gh(nx, nz)) + 0.5 * vnoise3(nx, 5, nz, 8.0, 4862) + 0.5 * (n != d)
                if nc < best.get(q, 1e18): best[q] = nc; prev[q] = k; heapq.heappush(pq, (nc + h(*q[:3]), nc, q))
    raise SystemExit("STOP (HQ): no trail along the ridge with cut and fill <= 5")
def finish(p):
    cen = {(x, z): v for x, z, v in p}; s = dict(cen); st = {}
    for n, (x, z, v) in enumerate(p):
        ks = [D4.index((x - p[n - 1][0], z - p[n - 1][1]))] if n else [3]
        if n + 1 < len(p): ks.append(D4.index((p[n + 1][0] - x, p[n + 1][1] - z)))
        F = {0: "east", 1: "west", 2: "south", 3: "north"}
        up = F[ks[0]] if n and v - p[n - 1][2] == 2 else None
        if n + 1 < len(p) and v - p[n + 1][2] == 2: up = {"east": "west", "west": "east", "south": "north", "north": "south"}[F[ks[-1]]]
        if up: st[(x, z)] = up
        for k in ks:
            q = (x + side(k)[0], z + side(k)[1])
            if q not in cen:
                if q not in s:
                    s[q] = v
                    if up: st[q] = up
    return p, s, st


def ray(get, a, b):
    """nothing solid between two points (steps of 0.2)"""
    n = int(math.dist(a, b) * 5)
    for i in range(1, n):
        q = [a[k] + (b[k] - a[k]) * i / n for k in range(3)]; c = tuple(math.floor(v) for v in q)
        s = get(*c)
        if s is None: s = "minecraft:stone" if (X0 <= c[0] < X0 + GH.shape[1] and Z0 <= c[2] < Z0 + GH.shape[0] and c[1] <= gh(c[0], c[2])) else AIR
        if s.split("[")[0][10:] not in ("air", "cave_air", "short_grass", "water", "snow") and c != tuple(math.floor(v) for v in b): return False
    return True
def eyes():
    r = json.load(open(os.path.join(OUT, "r2.json"))); t = next(t for t in r["trails"] if t["id"] == "12_20"); f = next(b for b in r["bonfires"] if b[0] == 12)
    return [(f[2] + 0.5 + i, f[3] + 1.6, f[4] + 0.5 + j) for i, j in ((3, 0), (-3, 0), (0, 3), (0, -3), (-5, 5), (5, -5))], [(q[0], q[2] + 1.6, q[1]) for q in t["prof"][::8]]


def checks(out=print):
    bad = []
    def rep(ok, t): bad.append(t) if not ok else None; out(("  ok   " if ok else "  STOP ") + t)
    H = hall(); G = gallery(); A = H | G; top = {}; F = [q for q in H if q[1] == FL + 1]
    over = min((gh(x, z) - y, (x, z)) for x, y, z in A if x < GALLERY[1] - 2); rep(over[0] >= 3, "rock over the air: least %d at %s (>= 3 but for the last 3 cells of the gallery)" % over)
    lat = (99, None)
    for x, y, z in A:
        if x >= GALLERY[1] - 2: continue
        for i, j in D4:
            n = 1
            while n < 12 and (x + i * n, y, z + j * n) not in A and gh(x + i * n, z + j * n) >= y: n += 1
            if (x + i * n, y, z + j * n) in A: continue
            if n - 1 < lat[0]: lat = (n - 1, (x, y, z))
    rep(lat[0] >= 3, "rock beside the air: least %d at %s (>= 3)" % lat)
    rep(4 <= GALLERY[1] - GALLERY[0] + 1 <= 6, "the hall: %d cells of floor, air to y %d; the gallery %d long, rock over its last cells %s" % (len(F), max(y for _, y, _ in H), GALLERY[1] - GALLERY[0] + 1, [min(gh(x, z) for z in SLIT[1:]) - FL - 3 for x in range(-802, -798)]))
    p, s, st = trail(); w = [v / 2 - gh(*q) for q, v in s.items()]; n = len(p); m = [[sum(c) / len(c) for c in list(zip(*p[max(0, i - 4):i + 5]))[:2]] for i in range(n)]; d = sum(math.dist(a, b) for a, b in zip(m, m[1:]))      # as the trails of T-041: the line smoothed over its corners
    rep(max(map(abs, w)) <= 5, "the ridge trail: cut %.1f, fill %.1f (<= 5)" % (-min(w), max(w))); rep(125 <= d <= 160, "its length %d (125..160; %d cells by the sides), from (%d, %d) y %.1f to y %.1f; %d cells of stairs" % (d, n, p[0][0], p[0][1], p[0][2] / 2 + 1, p[-1][2] / 2 + 1, len(st)))
    rep(p[0][0] <= START_X, "it begins at x %d (not east of %d)" % (p[0][0], START_X)); out("       through %s" % [(x, z, v / 2 + 1) for x, z, v in p[::18]])
    a, r = eyes(); none = lambda x, y, z: None; t = [(q[0] + 1.02, q[1] + 0.5, q[2] + 0.5) for q in LAMP]
    sa = sum(any(ray(none, e, q) for q in t) for e in a); sr = sum(any(ray(none, e, q) for q in t) for e in r); rep(sa >= 4 and sr >= 5, "the light over the slit by the rays of the frame: from %d of %d places at the bonfire 12, from %d of %d places of the road 12 - 20" % (sa, len(a), sr, len(r)))
    if bad: raise SystemExit("STOP (HQ): " + "; ".join(bad))


def picture(b):
    now = b.now; sky = (225, 235, 245); c = lambda s: sky if s == AIR else colour(s)
    plan = lambda y: view(30, 24, 9, lambda i, j: c(now(-826 + i, y, -193 + j)))
    s1 = view(34, 26, 9, lambda i, j: c(now(-826 + i, 212 - j, -183))); s2 = view(24, 26, 9, lambda i, j: c(now(-815, 212 - j, -193 + i)))
    def topv(i, j):
        x, z = -828 + i, -196 + j
        for y in range(235, 92, -1):
            s = now(x, y, z)
            if s != AIR: return np.clip(np.array(colour(s), float) * (0.45 + 0.55 * (y - 95) / 125), 0, 255).astype(int)
        return sky
    from PIL import Image
    def row(*r):
        W = Image.new("RGB", (sum(i.width + 10 for i in r), max(i.height for i in r)), "white"); x = 0
        for i in r: W.paste(i, (x, 0)); x += i.width + 10
        return W
    sheet("ice_plan.png", [("the hall, the floor y 190 | y 191 | y 193 (x -826..-797, z -193..-170, north up)", row(plan(190), plan(191), plan(193))), ("section z -183 (x -826..-793) | section x -815 (z -193..-170), y 212..187", row(s1, s2)), ("the ridge from above, x -828..-770, z -196..-70", view(59, 127, 6, topv))])


if __name__ == "__main__":
    checks()
    if "--check" not in sys.argv:
        import ice_build; b, m = ice_build.build(); picture(b)
