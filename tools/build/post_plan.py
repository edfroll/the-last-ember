#!/usr/bin/env python3
"""T-056: the Black Post of the Watch (Р3): every number of the road from the Watch gate and of the fortress at the foot of the Wall. Read by post_build.py (the
blocks), post_dp.py (datapack), post_check.py, post_routes.py; wall_plan.py takes the class Before from here. y of a floor = its block; feet = floor + 1.

  python3 tools/build/post_plan.py        the stop conditions of HQ and docs/reports/T-056/post_plan.png (the fortress from above, the road)"""
import hashlib, heapq, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worldblocks import World
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "server/build/r3")
AIR = "minecraft:air"
BOX = (-892, -849, -498, -645, 60, 135)            # x1 z1 x2 z2 y1 y2; the same x and z in post_step.sh


class Before:
    """the blocks of a box before the first run of its step (kept in server/build/r3/<name>_before.npz; the archive of the world keeps it). key: what of the frame
    of Р3 lies in the box: a new relief there makes a new first scan (a world from scratch starts with an empty server/build/r3)"""
    def __init__(self, name="post", box=BOX):
        f = os.path.join(OUT, name + "_before.npz"); b = self.box = box; D = np.load(os.path.join(OUT, "ground.npz")); x0, z0 = int(D["x0"]), int(D["z0"])
        key = hashlib.sha1(D["H"][b[1] - z0:b[3] - z0 + 1, b[0] - x0:b[2] - x0 + 1].astype(int).tobytes() + repr(b).encode()).hexdigest()
        if not os.path.exists(f) or str(np.load(f)["key"]) != key:
            W = World(*b); pal = {AIR: 0}; A = np.zeros((b[5] - b[4] + 1, b[3] - b[1] + 1, b[2] - b[0] + 1), np.uint16)
            for (cx, sy, cz), (p, idx) in W.sec.items():
                m = np.array([pal.setdefault(s, len(pal)) for s in p], np.uint16); v = (np.zeros(4096, np.uint16) if idx is None else idx); v = m[v].reshape(16, 16, 16)
                x, y, z = cx * 16, sy * 16, cz * 16; xa, xb, ya, yb, za, zb = max(x, b[0]), min(x + 15, b[2]), max(y, b[4]), min(y + 15, b[5]), max(z, b[1]), min(z + 15, b[3])
                if xa > xb or ya > yb or za > zb: continue
                A[ya - b[4]:yb - b[4] + 1, za - b[1]:zb - b[1] + 1, xa - b[0]:xb - b[0] + 1] = v[ya - y:yb - y + 1, za - z:zb - z + 1, xa - x:xb - x + 1]
            np.savez_compressed(f, a=A, p=np.array(list(pal)), key=np.array(key))
        d = np.load(f); self.a, self.p = d["a"], [str(s) for s in d["p"]]
    def inside(self, x, y, z): b = self.box; return b[0] <= x <= b[2] and b[1] <= z <= b[3] and b[4] <= y <= b[5]
    def get(self, x, y, z):
        if not self.inside(x, y, z): return None
        return self.p[self.a[y - self.box[4], z - self.box[1], x - self.box[0]]]
    def ground(self):
        """(z, x): y of the highest block of earth or rock (no trees, plants, snow layers); water: its surface or -999"""
        n = [s.split("[")[0][10:] for s in self.p]
        soft = np.array([a in ("air", "cave_air", "barrier", "bubble_column", "water", "lava", "snow", "bush", "poppy", "dandelion", "cornflower", "short_grass", "tall_grass", "fern", "large_fern", "leaf_litter", "wildflowers", "glow_lichen", "seagrass", "tall_seagrass", "kelp", "vine")
                         or any(k in a for k in ("leaves", "_log", "daisy", "flower", "mushroom", "pointed_drip", "fence", "banner", "wall", "tulip")) for a in n]); wet = np.array([a in ("water", "bubble_column", "seagrass", "tall_seagrass") for a in n])
        hard = ~soft[self.a]; h = self.a.shape[0]; g = self.box[4] + h - 1 - np.argmax(hard[::-1], 0); g[~hard.any(0)] = -999
        w = wet[self.a]; t = self.box[4] + h - 1 - np.argmax(w[::-1], 0); t[~w.any(0)] = -999; return g, np.where(t > g, t, -999)


# ------------------------------------------------------------------ the fortress: G = the ground block of the platform (T-003), feet 79
G = 78; X1, X2, Z1, Z2 = -620, -500, -849, -780                    # its platform; the Wall stands at z -850
TH, WY = 4, 88                                                     # the wall of the fortress: 4 thick, its walk on the block 88 (10 over the ground)
GATE = (-607, -603, 79, 83)                                        # x1 x2 y1 y2 of the arch, z -783..-780
TURRETS = {"nw": (-620, -849, -614, -844), "ne": (-506, -849, -500, -844), "sw": (-620, -786, -614, -780), "se": (-506, -786, -500, -780)}; TT = 92      # their merlons: 14 over the ground
KEEP = (-586, -849, -571, -834); FLOORS = (78, 86, 94, 102, 110, 119)                                                                                  # floor blocks; the last = the roof (feet 120)
YARD = (-566, -849, -554, -836)                                    # the lower station of the cage
CHAPEL = (-548, -849, -540, -834)
INFIRM = (-534, -849, -523, -838)
FORGE = (-515, -843, -504, -832)                                   # HQ: -516..-505, -846..-835: a block east (against the wall), 3 south (off the turret)
BARRACK = (-514, -828, -504, -800)                                 # HQ: -515..-505: a block east, against the wall
DRILL = (-575, -815, -555, -797)
FIRE = (-592, 79, -812); PAD = (-598, -817, -585, -804)            # bonfire 23, 14 x 14
SHOP = (-548, -795, -530, -784)                                    # HQ: -796..-785: a block south, against the wall
WELL = (-545, -815)
STABLE = (-616, -843, -605, -833)                                  # HQ: -614..-603, -846..-836: two blocks west (against the wall), 3 south (off the turret)
STAIR_S = dict(x=(-600, -591), z=(-785, -784), face="east", land=(-590, -588))          # up to the walk on the southern wall, east of the gate
STAIR_E = dict(x=(-519, -510), z=(-785, -784), face="east", land=(-509, -507))          # and in the east, to the turret of the corner
TABLE = (-580, -842, -578, -841)                                   # the table with the map: x1 z1 x2 z2, the block 79

# ------------------------------------------------------------------ the road
START, END = (-876, -645), (-605, -779); START_Y, END_Y = 85, 79   # feet at both ends
LIP = -671                                                         # the gorge of the Watch (floor 84) ends at z -660 in a rise of 10: there the road goes straight on
LIP_CELLS, LIP_CUT = {(-877, -661), (-876, -661), (-875, -661)}, 5.5      # HQ, 28.12.2026 (T-056, section 9): only these three cells are deeper than CUT: fill 4 + cut 4 + 1/2 do not make the 10 of the lip
CUT, NMIN, NMAX, STEP = 4, 300, 420, 40
# the three view points: found on the plain beside the road, a share of its length and a side
VIEWS = {"cart": (0.27, 7), "ring": (0.52, -9), "mounds": (0.78, 8)}


def smooth(a, r=2):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    for ax in (0, 1): a = np.apply_along_axis(lambda c: np.convolve(np.pad(c, r, "edge"), k, "valid"), ax, a)
    return a


def search(S):
    """the line of the road: 8 neighbours over the smoothed ground, a price for slopes, water and bends; -> cells"""
    g, w = S.ground(); x0, z0 = S.box[0], S.box[1]; H = smooth(g.astype(float)); wet = w > -999; near = smooth(wet.astype(float), 3) > 0
    # the masonry and the ridge of the Wall north of the plain, the fortress: closed; its gate is entered from the south
    X, Z = np.meshgrid(np.arange(x0, S.box[2] + 1), np.arange(z0, S.box[3] + 1)); shut = (Z < -800) | ((X >= X1 - 6) & (Z <= Z2 + 4)) | (X < -889) | near
    lane = (abs(X - END[0]) <= 1) & (Z >= END[1]) & (Z <= END[1] + 14); shut &= ~lane; shut |= (X >= X1 - 6) & (Z <= END[1] + 12) & ~lane
    shut |= (Z >= LIP) & (X != START[0])                                      # straight through the gorge and over its lip
    gy, gx = np.gradient(H); c = 1.0 + 1.4 * np.clip(np.hypot(gx, gy) - 0.2, 0, 3); logs = np.array(["_log" in s for s in S.p])[S.a].any(0); c += 3.0 * (smooth(logs.astype(float), 1) > 0)
    # a slow wave across the plain, so that the road does not run as a ruler
    c += 1.3 + 0.8 * np.sin(X / 17.0 + 0.6 * np.sin(Z / 13.0)) * np.cos(Z / 15.0 + 0.9) + 0.5 * np.sin(X / 9.0 + Z / 11.0)
    st, go = (START[1] - z0, START[0] - x0), (END[1] - z0, END[0] - x0); best = {(st, None): 0.0}; prev = {}; pq = [(0.0, st, None)]
    NB = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
    while pq:
        f, q, d = heapq.heappop(pq)
        if q == go: break
        if f - 1.0 * math.dist(q, go) > best[(q, d)] + 1e-6: continue
        for n in NB:
            a, b = q[0] + n[0], q[1] + n[1]
            if not (0 <= a < H.shape[0] and 0 <= b < H.shape[1]) or shut[a, b]: continue
            L = math.hypot(*n); dh = abs(H[a, b] - H[q]); k = L * c[a, b] + 1.5 * dh + 60 * max(0, dh / L - 0.4) ** 2 + (0 if d in (None, n) else 0.6 if sum(u * v for u, v in zip(d, n)) > 0 else 9)
            v = best[(q, d)] + k
            if v < best.get(((a, b), n), 1e18) - 1e-9: best[((a, b), n)] = v; prev[((a, b), n)] = (q, d); heapq.heappush(pq, (v + math.dist((a, b), go), (a, b), n))
    else: raise SystemExit("STOP: no line of the road")
    p = [(q, d)]
    while p[-1] in prev: p.append(prev[p[-1]])
    return bend([(q[1] + x0, q[0] + z0) for q, _ in p[::-1]])


def bend(L):
    """the line of the search drawn as a walked road: the mean over 15 cells and a slow swing of 3 to both sides, straight at both ends"""
    n = len(L); q = np.array(L, float); keep = np.array([1 if z >= LIP - 3 else 0 for _, z in L]); a = max(np.nonzero(keep)[0]) + 1; b = n - 17; out = [tuple(c) for c in L[:a]]
    f = lambda k: min(1.0, (k - a) / 24.0, (b - k) / 24.0)
    m = np.array([q[max(0, k - int(1 + 14 * max(0, f(k)))):k + int(1 + 14 * max(0, f(k))) + 1].mean(0) for k in range(n)]); d = np.gradient(m, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    for k in range(a, b): s = 3.2 * max(0, f(k)) * math.sin((k - a) / 11.0) + 1.5 * max(0, f(k)) * math.sin((k - a) / 5.3); out.append((m[k][0] - d[k][1] * s, m[k][1] + d[k][0] * s))
    out += [tuple(c) for c in L[b:]]; C = []
    for u, v in zip(out, out[1:]):
        k = max(1, int(2 * max(abs(v[0] - u[0]), abs(v[1] - u[1]))))
        for i in range(k):
            c = (int(math.floor(u[0] + (v[0] - u[0]) * i / k + 0.5)), int(math.floor(u[1] + (v[1] - u[1]) * i / k + 0.5)))
            if not C or C[-1] != c: C.append(c)
    C.append(L[-1]); i = 0                                                     # no corner where a diagonal step does
    while i + 2 < len(C):
        if max(abs(C[i][0] - C[i + 2][0]), abs(C[i][1] - C[i + 2][1])) <= 1: C.pop(i + 1)
        else: i += 1
    return C


def lay(S, line):
    """feet in half blocks of the whole width: at most 1/2 per cell along and across, cut and fill <= CUT; -> {(x, z): half feet}, the middle cells"""
    g, _ = S.ground(); x0, z0 = S.box[0], S.box[1]; gnd = lambda x, z: int(g[z - z0, x - x0])
    C = []                                                                     # 4-connected middle cells
    for a, b in zip(line, line[1:]):
        C.append(a)
        if a[0] != b[0] and a[1] != b[1]: C.append((b[0], a[1]) if len(C) % 2 else (a[0], b[1]))
    C.append(line[-1]); n = len(C); s = np.array([2 * (gnd(*c) + 1) for c in C]); i = np.arange(n); D = np.abs(i[:, None] - i[None, :])
    lo, hi = [], []                                                            # what cut and fill allow over the whole width
    for k, (x, z) in enumerate(C):
        u, v = C[max(k - 1, 0)], C[min(k + 1, n - 1)]; A = (0,) if u[0] != v[0] and u[1] == v[1] else (-1, 0, 1); B_ = (0,) if u[1] != v[1] and u[0] == v[0] else (-1, 0, 1)
        q = [2 * (gnd(x + a, z + b) + 1) for a in A for b in B_ if END[1] <= z + b <= S.box[3]]; lo.append(max(q) - 2 * CUT); hi.append(min(q) + 2 * CUT)
    lo, hi = np.array(lo), np.array(hi)
    for k, v in ((0, 2 * START_Y), (n - 1, 2 * END_Y)): lo[k] = hi[k] = v
    LO, HI = np.max(lo[None, :] - D, 1), np.min(hi[None, :] + D, 1); LO = np.minimum(LO, HI)       # where both cannot hold (the lip of the gorge) the fill wins
    D2 = (D + 1) // 2; t = np.floor((np.max(s[None, :] - D2, 1) + np.min(s[None, :] + D2, 1)) / 2).astype(int); t = np.clip(t, LO, HI)
    surf, best = {}, {}
    for c, v in zip(C, t):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = (c[0] + dx, c[1] + dz); d = dx * dx + dz * dz
                if q[1] > S.box[3] or q[1] < END[1]: continue
                if q not in best or d < best[q] or d == best[q] and v < surf[q]: best[q] = d; surf[q] = int(v)
    for _ in range(400):
        ch = False
        for (x, z), v in list(surf.items()):
            nb = [surf[q] for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if q in surf]
            if v > min(nb) + 1: surf[(x, z)] = min(nb) + 1; ch = True
        if not ch: break
    else: raise SystemExit("STOP: the width of the road does not settle")
    return surf, C


_R = {}
def road(S):
    """the whole road (one search for a set of blocks): dict line cells surf cut fill"""
    if id(S) in _R: return _R[id(S)]
    # (the search takes 6 s: its line is kept beside the blocks it was made of)
    f = os.path.join(OUT, "post_line.json"); k = hashlib.sha1(open(os.path.abspath(__file__), "rb").read() + S.a.tobytes() + "|".join(S.p).encode()).hexdigest(); D = json.load(open(f)) if os.path.exists(f) else {}
    if D.get("key") != k: D = dict(key=k, line=search(S)); json.dump(D, open(f, "w"))
    g, w = S.ground(); x0, z0 = S.box[0], S.box[1]; line = [tuple(c) for c in D["line"]]; surf, cells = lay(S, line); dv = {q: (v / 2 - 1) - g[q[1] - z0, q[0] - x0] for q, v in surf.items()}
    _R[id(S)] = dict(line=line, cells=cells, surf=surf, cut=-min(dv.values()), fill=max(dv.values()), ground=g, water=w, wet=sum(w[q[1] - z0, q[0] - x0] > -999 for q in surf)); return _R[id(S)]


def checks(S, out=print):
    bad = []
    def rep(ok, t):
        out("  %s %s" % ("ok  " if ok else "STOP", t)); bad.extend([] if ok else [t])
    g, w = S.ground(); x0, z0 = S.box[0], S.box[1]; p = g[Z1 - z0:Z2 - z0 + 1, X1 - x0:X2 - x0 + 1]; a = S.a[G + 1 - S.box[4]:, Z1 - z0:Z2 - z0 + 1, X1 - x0:X2 - x0 + 1]
    rep((p == G).all() and (np.array([s != AIR for s in S.p])[a]).sum() == 0, "the platform of the Post: %d columns, ground %d..%d (%d), nothing stands on it" % (p.size, p.min(), p.max(), G))
    r = road(S); n = len(r["line"]); m = len(r["cells"]); rep(NMIN <= n <= NMAX and m <= NMAX * 1.5, "the road: %d cells (%d counted by their sides), %d..%d" % (n, m, NMIN, NMAX))
    dv = {q: (v / 2 - 1) - g[q[1] - z0, q[0] - x0] for q, v in r["surf"].items()}; over = {q: d for q, d in dv.items() if d > CUT or -d > (LIP_CUT if q in LIP_CELLS else CUT)}
    rep(not over, "its cut and fill <= %d (%d cells over it); in the three cells of the lip %s the cut is %s <= %.1f; the greatest fill %.1f" % (CUT, len(over), sorted(LIP_CELLS), [float(-dv.get(q, 0)) for q in sorted(LIP_CELLS)], LIP_CUT, r["fill"])); rep(r["wet"] == 0, "cells of the road over water: %d" % r["wet"])
    if bad: raise SystemExit("STOP (HQ): " + "; ".join(bad))


if __name__ == "__main__":
    import post_build; b, m = post_build.build(); checks(b.S)
    if "--check" not in sys.argv: post_build.picture(b, m)
