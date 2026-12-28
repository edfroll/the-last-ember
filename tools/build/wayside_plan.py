#!/usr/bin/env python3
"""T-052: the traps and the lairs on the roads of Р2 (the place `wayside`): five points off the boxes of every other place, on the frame of
T-041 (ground.npz, r2.json). Read by wayside_build.py (the blocks), wayside_check.py, wayside_routes.py. y of a floor = its block; feet = floor + 1.

  python3 tools/build/wayside_plan.py --search   the points where the ground needs the least work (the saved world before the step: its trees)
                                                 -> tools/build/wayside_spots.json (committed)
  python3 tools/build/wayside_plan.py [--check]  the stop conditions of HQ; without --check docs/reports/T-052/wayside_plan.png too

The points: `f` lair A (the Wick, 12_20), `h` lair B (the Hermit, 16_harbor), `glint` (21_gate), `wolf` and `camp` (12_16)."""
import glob, hashlib, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worldblocks import World
import path_traps_plan as PT
ROOT = PT.ROOT; OUT = os.path.join(ROOT, "server/build/r2"); SPOTS = os.path.join(ROOT, "tools/build/wayside_spots.json")
AIR = "minecraft:air"
D = np.load(os.path.join(OUT, "ground.npz")); GH, GW, GK = D["H"].astype(int), D["W"].astype(int), D["kind"].astype(int); X0, Z0 = int(D["x0"]), int(D["z0"])
KEY = hashlib.sha1(GH.tobytes() + GW.tobytes() + GK.tobytes()).hexdigest()
def points_key(pts):
    """T-054, 7: the ground the points were found on: H, W, kind inside their five boxes. The hash of the whole grid (KEY) stopped every build from
    scratch: the natural ground differs in a few dozen columns from one generation to the next, far from the points"""
    h = hashlib.sha1()
    for k in ORDER:
        x1, z1, x2, z2 = box_of(k, pts[k])
        for a in (GH, GW, GK): h.update(a[z1 - Z0:z2 - Z0 + 1, x1 - X0:x2 - X0 + 1].tobytes())
    return h.hexdigest()
def gh(x, z): return int(GH[z - Z0, x - X0])
def wet(x, z): return int(GW[z - Z0, x - X0]) > gh(x, z)
def road(x, z): return int(GK[z - Z0, x - X0]) == 2                       # a cell of a trail
nm = lambda s: (s or AIR).split("[")[0].split("{")[0][10:]
# the free stretches of HQ T-052, 2: the trail, its ends
SEGMENT = {"f": ("12_20", (-730, -207), (-768, -245)), "h": ("16_harbor", (-1112, 161), (-1150, 161)), "glint": ("21_gate", (-929, -473), (-919, -521)),
           "wolf": ("12_16", (-704, -40), (-707, -8)), "camp": ("12_16", (-787, 104), (-813, 126))}
ORDER = ("f", "h", "glint", "wolf", "camp"); LAIRS = ("f", "h")
FALL, ROOF, AIRH = 12, 4, (6, 7); SPREAD, D_PAD, D_SIGN, ROCK, MARGIN = 150, 60, 40, 10, 10
CAVE = (30, 32, 28)                                                       # the sides tried; from 30 on six pillars, below five
SHELLS = 5


def trails():
    r = json.load(open(os.path.join(OUT, "r2.json"), encoding="utf-8")); return {t["id"]: dict(cells=[tuple(c) for c in t["cells"]], feet=[p[2] for p in t["prof"]]) for t in r["trails"]}


def places():
    """the boxes of all the other places {name: (x1, z1, x2, z2)}: the scans their steps make (the frame of Р2 itself is no place)"""
    import re
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "tools/build/*_step.sh")) + [os.path.join(ROOT, "tools/build/r1_apply.sh")]):
        if os.path.basename(f) == "wayside_step.sh": continue
        for a in re.finditer(r'"?(-?\d+) (-?\d+) (-?\d+) (-?\d+) (?:"?\$?\w*/?)?(\w+?)(?:_pre\.bin|_\$1\.bin|")', open(f, encoding="utf-8").read()): out[a[5]] = tuple(int(a[i]) for i in range(1, 5))
    return out


def signs():
    """[(x, z, what)] nothing of ours nearer than 40: the camps, the traces, the notes and the marks of the band's way, the signs of the tunnel, the sword"""
    e = json.load(open(os.path.join(OUT, "ebb.json"), encoding="utf-8")); t = json.load(open(os.path.join(OUT, "tunnel.json"), encoding="utf-8")); v = json.load(open(os.path.join(OUT, "valley.json"), encoding="utf-8")); s = []
    for n, c in e["sites"].items():
        x1, z1, x2, z2 = c["rect"]; s += [(x, z, n) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) if x in (x1, x2) or z in (z1, z2)]
    s += [(m[1], m[3], "band trail") for m in e["trail_marks"] + e["spur_marks"]] + [(o[0], o[2], "oar") for o in e["oars"]]
    s += [(q["at"][0], q["at"][2], "tunnel sign") for q in t["signs"]] + [(v["sword"]["x"], v["sword"]["z"], "sword"), (v["sword"]["note"]["x"], v["sword"]["note"]["z"], "sword note")]
    return s


def pads(): return [(b[2], b[4]) for b in json.load(open(os.path.join(OUT, "r2.json"), encoding="utf-8"))["bonfires"]] + [(-1069, -91), (-883, -604)]
def pad_dist(x, z): return min(math.hypot(max(abs(x - a - .5) - 7, 0), max(abs(z - b - .5) - 7, 0)) for a, b in pads())
def rect_gap(r, q): return math.hypot(max(q[0] - r[2], r[0] - q[2], 0), max(q[1] - r[3], r[1] - q[3], 0))


class Ground:
    """what the searches of T-039 (path_traps_plan) ask of the ground, over ground.npz"""
    def ok(self, x, z): return 0 <= x - X0 < GH.shape[1] and 0 <= z - Z0 < GH.shape[0]
    def g(self, x, z): return gh(x, z)
    def wet(self, x, z): return wet(x, z)
class Free:
    def place_of(self, x, z, extra=0): return None


def segment(k):
    t, a, b = SEGMENT[k]; c = trails()[t]["cells"]; near = lambda p: min(range(len(c)), key=lambda i: math.dist(c[i], p)); i, j = sorted((near(a), near(b))); return t, range(i, j + 1)


# ------------------------------------------------------------------ the searches
class Trees:
    """the saved world before the step: where trunks stand (the work of a point counts them)"""
    def __init__(self, box): self.b = box; self.W = World(*box, 60, 200); self.c = {}
    def trunk(self, x, z):
        if (x, z) not in self.c: g = gh(x, z); self.c[(x, z)] = any(nm(self.W.get(x, y, z)).endswith(("_log", "_wood")) for y in (g + 1, g + 2, g + 3))
        return self.c[(x, z)]
    def count(self, x1, z1, x2, z2): return sum(self.trunk(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1))
    def get(self, x, y, z): return self.W.get(x, y, z)


def lair(k, W, others):
    """[(work, spot)] of a lair: the pit on the road, the cavity under level ground, the way out"""
    tid, seg = segment(k); T = trails()[tid]; out = []; gr = Ground(); trail_set = {(x, z) for x in range(W.b[0], W.b[2] + 1) for z in range(W.b[1], W.b[3] + 1) if road(x, z)}
    for i in seg:
        c = T["cells"][i]; s = T["feet"][i] - 1
        if s != int(s): continue
        s = int(s); hole = [(c[0] + a, c[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        if any(gh(*h) != s or not road(*h) or "slab" in nm(W.get(h[0], s, h[1])) or nm(W.get(h[0], s + 1, h[1])) != "air" for h in hole): continue
        ring = [(c[0] + a, c[1] + b) for a in range(-3, 4) for b in range(-3, 4)]; rough = sum(abs(gh(*q) - s) for q in ring); best = None
        for L in CAVE:
            for ox in range(3, L - 3, 2):
                for oz in range(3, L - 3, 2):
                    if min(ox, L - 1 - ox, oz, L - 1 - oz) > 6 or max(ox, L - 1 - ox, oz, L - 1 - oz) < FALL + 4: continue
                    x1, z1 = c[0] - ox, c[1] - oz; r = (x1, z1, x1 + L - 1, z1 + L - 1); G = GH[r[1] - Z0:r[3] - Z0 + 1, r[0] - X0:r[2] - X0 + 1]
                    if G.min() < s - FALL + AIRH[0] + ROOF: continue
                    if any(rect_gap((r[0] - 6, r[1] - 6, r[2] + 6, r[3] + 6), q) < ROCK for q in others.values()): continue
                    Ww = GW[r[1] - Z0:r[3] - Z0 + 1, r[0] - X0:r[2] - X0 + 1]
                    if (Ww > G).any(): continue
                    w = 6 * float((G < s - FALL + AIRH[1] + ROOF).mean()) + abs(L - CAVE[0])
                    if best is None or w < best[0][0]: best = [(w, r, L)] + (best or [])[:5]
        if not best: continue
        for w, r, L in best[:3]:
            f = np.full((L, L), float(s - FALL)); G = GH[r[1] - Z0:r[3] - Z0 + 1, r[0] - X0:r[2] - X0 + 1].astype(float); e = PT.exit_search(gr, Free(), r, f, G, c, trail_set, s)
            if e is None: continue
            o = e[1]["cells"][-1]; tr = W.count(o[0] - 4, o[1] - 4, o[0] + 4, o[1] + 4) + W.count(c[0] - 4, c[1] - 4, c[0] + 4, c[1] + 4)
            out.append((w + rough + 0.5 * e[0] + 3 * tr, dict(trail=tid, i=i, cell=list(c), s=s, rect=list(r), exit=e[1], trees=tr))); break
    return out


def faces(cx, z, y, d):
    """from the road at (cx, z) towards d: the first column of the wall that closes the level y"""
    for n in range(2, 10):
        if gh(cx + d * n, z) >= y: return cx + d * n
    return None


def glint(W):
    tid, seg = segment("glint"); T = trails()[tid]; out = []
    for i in seg:
        cx, z = T["cells"][i]
        for d in (-1, 1):                                                 # the side of the niche
            wx = faces(cx, z, gh(cx, z) + 5, d)
            if wx is None: continue
            f = gh(wx - d, z); y = f + 2                                  # eye level over the ground at the foot of the wall
            if abs(f - gh(cx, z)) > 1 or any(gh(wx + d * n, z + j) < y + 2 for n in range(0, 4) for j in (-1, 0, 1)) or any(gh(wx - d, z + j) >= y for j in (-1, 0, 1)): continue
            cr = []
            for dz, dy in ((-3, 1), (-1, 2), (1, 1), (3, 2)):             # the four cracks of the other wall
                ox = faces(cx, z + dz, gh(cx, z) + 5, -d)
                if ox is None or gh(ox + d, z + dz) >= f + 1 + dy or any(gh(ox - d * n, z + dz) < f + 3 + dy for n in (0, 1, 2)): break
                cr.append([ox, f + 1 + dy, z + dz])
            if len(cr) < 4: continue
            rock = lambda q: nm(W.get(*q)) in ("stone", "andesite", "tuff", "granite", "diorite", "cobblestone", "mossy_cobblestone", "deepslate", "gravel", "dirt", "coarse_dirt", "grass_block")
            if not all(rock(q) for q in cr + [(wx, y, z), (wx + d, y, z)]): continue
            span = max(abs(q[0] - wx) for q in cr); rough = sum(abs(gh(x, z + j) - f) for x in range(min(wx, cx) + 1, max(wx, cx)) for j in range(-3, 4)) / 7
            out.append((span + rough + 2 * abs(wx - cx), dict(trail=tid, i=i, cell=[cx, z], s=gh(cx, z), side=d, niche=[wx, y, z], foot=f, cracks=cr)))
    return out


def wolf(W):
    """3 x 3 over two lanes of the road and its verge, the way out under the ground on the side of the verge"""
    tid, seg = segment("wolf"); T = trails()[tid]; out = []
    for i in seg:
        c = T["cells"][i]; s = T["feet"][i] - 1
        if s != int(s) or not PT.axis_at(T["cells"], i, 5): continue
        s = int(s); ax = PT.axis_at(T["cells"], i, 5); pp = (-ax[1], ax[0]); at = lambda a, b: (c[0] + a * ax[0] + b * pp[0], c[1] + a * ax[1] + b * pp[1])
        for sd in (1, -1):
            hole = [at(a, b * sd) for a in (-1, 0, 1) for b in (0, 1, 2)]; ring = [at(a, b * sd) for a in range(-3, 4) for b in range(-1, 4)]
            if any(gh(*h) != s for h in hole + [at(a, -sd) for a in range(-3, 4)]) or any("slab" in nm(W.get(h[0], s, h[1])) for h in hole): continue
            rough = sum(abs(gh(*q) - s) for q in ring); tr = W.count(*[f(q[n] for q in (at(-4, -3 * sd), at(4, 10 * sd))) for f, n in ((min, 0), (min, 1), (max, 0), (max, 1))])
            slope = sum(abs(gh(*at(a, b * sd)) - s) for a in (0, 1) for b in range(3, 9)); out.append((rough + slope + 3 * tr, dict(trail=tid, i=i, cell=list(c), s=s, ax=list(ax), side=sd, trees=tr)))
    return out


def camp(W):
    """the deserted camp 1..3 off the road: the fire, its plate; the cloud reaches two of the three lanes, the far one stays free"""
    tid, seg = segment("camp"); T = trails()[tid]; C = T["cells"]; out = []
    for i in seg:
        if i < 6 or i + 6 >= len(C): continue
        c = C[i]; vx, vz = C[i + 6][0] - C[i - 6][0], C[i + 6][1] - C[i - 6][1]; L = math.hypot(vx, vz); ux, uz = vx / L, vz / L
        band = [(c[0] + a, c[1] + b) for a in range(-12, 13) for b in range(-12, 13) if road(c[0] + a, c[1] + b)]
        for sd in (1, -1):
            nx, nz = -uz * sd, ux * sd; off = lambda q: (q[0] - c[0]) * nx + (q[1] - c[1]) * nz; along = lambda q: (q[0] - c[0]) * ux + (q[1] - c[1]) * uz
            near = [off(q) for q in band if abs(along(q)) < 2.5]; lo, hi = min(near), max(near); lane = (hi - lo) / 3
            for d in (3, 4):
                fire = (round(c[0] + nx * (hi + d)), round(c[1] + nz * (hi + d))); free = [q for q in band if off(q) < lo + lane - 0.01]; mid = [q for q in band if off(q) >= lo + lane - 0.01]
                dist = lambda q: math.dist(q, fire); r = min(dist(q) for q in free) - 0.75
                if r < 4: continue
                reach = min(off(q) for q in mid if dist(q) <= r) if any(dist(q) <= r for q in mid) else 99
                spot = [(fire[0] + a, fire[1] + b) for a in range(-3, 4) for b in range(-3, 4)]; g = sorted(gh(*q) for q in spot)[24]
                if any(road(*q) or wet(*q) for q in spot if math.dist(q, fire) <= 2.3): continue
                rough = sum(abs(gh(*q) - g) for q in spot); tr = W.count(fire[0] - 4, fire[1] - 4, fire[0] + 4, fire[1] + 4)
                out.append((rough + 3 * tr + 6 * max(0, reach - (lo + lane)), dict(trail=tid, i=i, cell=list(c), s=gh(*c), n=[round(nx, 4), round(nz, 4)], fire=[fire[0], g + 1, fire[1]], r=round(r - 0.05, 2), trees=tr)))
    return out


def clear(k, p, S, others, rest=()):
    """the distances of HQ T-052, 2 of one point"""
    x, z = p["cell"]; b = box_of(k, p)
    return pad_dist(x, z) >= D_PAD and min(math.hypot(a - x, c - z) for a, c, _ in S) >= D_SIGN and all(rect_gap(b, q) > 0 for q in others.values()) and all(math.dist(p["cell"], q["cell"]) >= SPREAD for q in rest)


def rect_of(k, p):
    if k in LAIRS:
        x1, z1, x2, z2 = p["rect"]; e = [tuple(c[:2]) for c in p["exit"]["cells"]]; o = e[-1]; q = [(x1 - 7, z1 - 7), (x2 + 7, z2 + 7), (o[0] - 9, o[1] - 9), (o[0] + 9, o[1] + 9), (p["cell"][0] - 4, p["cell"][1] - 4), (p["cell"][0] + 4, p["cell"][1] + 4)]
    elif k == "glint": n = p["niche"]; q = [(n[0] - 4, n[2] - 7), (n[0] + 4, n[2] + 7)] + [(c[0] + i, c[2]) for c in p["cracks"] for i in (-3, 3)]
    elif k == "wolf": x, z = p["cell"]; q = [(x - 13, z - 13), (x + 13, z + 13)]
    else: x, z = p["fire"][0], p["fire"][2]; q = [(x - 7, z - 7), (x + 7, z + 7), tuple(p["cell"])]
    return (min(a for a, _ in q), min(b for _, b in q), max(a for a, _ in q), max(b for _, b in q))
def box_of(k, p): r = rect_of(k, p); return (r[0] - MARGIN, r[1] - MARGIN, r[2] + MARGIN, r[3] + MARGIN)


def search():
    others = places(); S = signs(); cand = {}
    for k in ORDER:
        t, seg = segment(k); C = trails()[t]["cells"]; xs = [C[i][0] for i in seg]; zs = [C[i][1] for i in seg]; W = Trees((min(xs) - 45, min(zs) - 45, max(xs) + 45, max(zs) + 45))
        L = lair(k, W, others) if k in LAIRS else {"glint": glint, "wolf": wolf, "camp": camp}[k](W)
        ok = sorted([v for v in L if clear(k, v[1], S, others)], key=lambda v: v[0]); keep = []
        for v in ok:
            if all(v[1]["i"] != q[1]["i"] for q in keep): keep.append(v)
        cand[k] = keep[:12]; print("%-6s %s: %d of %d candidates by the rules; best %s" % (k, t, len(ok), len(L), [("%.1f" % v[0], v[1]["cell"]) for v in keep[:4]]), flush=True)
        if not keep: raise SystemExit("STOP (HQ T-052, 2): no point by the rules on the stretch of `%s`" % k)
    import itertools
    best = min((c for c in itertools.product(*(cand[k] for k in ORDER)) if all(math.dist(a[1]["cell"], b[1]["cell"]) >= SPREAD for a, b in itertools.combinations(c, 2))), key=lambda c: sum(v[0] for v in c), default=None)
    if best is None: raise SystemExit("STOP (HQ T-052, 2): no five points %d apart" % SPREAD)
    pts = {k: dict(work=round(v[0], 2), **v[1]) for k, v in zip(ORDER, best)}; json.dump(dict(key=points_key(pts), points=pts), open(SPOTS, "w"), ensure_ascii=False, indent=1); print("-> " + SPOTS)


_S = None
def spots():
    global _S
    if _S is None: _S = json.load(open(SPOTS, encoding="utf-8"))["points"]
    return _S


def boxes():
    """the box of every point: x1 z1 x2 z2 y1 y2 (the scan of the step, the snapshot of the cache)"""
    out = {}
    for k, p in spots().items():
        b = box_of(k, p); lo = p["s"] - (FALL + 12 if k in LAIRS else 12); out["wayside_" + k] = (*b, lo, p["s"] + 60)
    return out


class Before:
    """the blocks of the boxes before the first run of the step on this frame (kept in wayside_<k>_before.npz)"""
    def __init__(self):
        self.b = {}
        for n, b in boxes().items():
            f = os.path.join(OUT, n + "_before.npz")
            if not os.path.exists(f) or str(np.load(f)["key"]) != KEY or tuple(np.load(f)["box"]) != tuple(b):
                W = World(*b); pal = {}; A = np.zeros((b[5] - b[4] + 1, b[3] - b[1] + 1, b[2] - b[0] + 1), np.uint16)
                for y in range(A.shape[0]):
                    for z in range(A.shape[1]):
                        for x in range(A.shape[2]): A[y, z, x] = pal.setdefault(W.get(x + b[0], y + b[4], z + b[1]) or AIR, len(pal))
                np.savez_compressed(f, a=A, p=np.array(list(pal)), key=np.array(KEY), box=np.array(b))
            d = np.load(f); self.b[n] = (tuple(int(v) for v in d["box"]), d["a"], [str(s) for s in d["p"]])
    def where(self, x, y, z): return next((v for v in self.b.values() if v[0][0] <= x <= v[0][2] and v[0][1] <= z <= v[0][3] and v[0][4] <= y <= v[0][5]), None)
    def get(self, x, y, z):
        v = self.where(x, y, z); return None if v is None else v[2][v[1][y - v[0][4], z - v[0][1], x - v[0][0]]]


# ------------------------------------------------------------------ the inside of a lair
def inside(k, p):
    """where everything of a cavity stands: the pillars so that no cell is farther than 8 from one, the shells, the chest, the notes, the things"""
    x1, z1, x2, z2 = p["rect"]; L = x2 - x1 + 1; c = tuple(p["cell"]); rnd = random.Random("%s %s" % (k, p["rect"])); n = 6 if L >= 30 else 5; hyp = math.hypot
    from lib import h as hsh
    edge = lambda x, z: min(x - x1, x2 - x, z - z1, z2 - z)
    ex0 = tuple(p["exit"]["start"]); lane = {ex0, (ex0[0] + p["exit"]["p"][0], ex0[1] + p["exit"]["p"][1])}; hole = {(c[0] + a, c[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    # the stair of roots: under one edge row of the pit, down along the direction with the most room
    ways = [(d, w) for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) for w in (1, -1)]; row = lambda d, w: [(c[0] - d[0] * (1 - q) * 1 + (-d[1]) * w, c[1] - d[1] * (1 - q) * 1 + d[0] * w) for q in range(FALL)]
    fit = [(min(edge(*q) for q in row(d, w)[3:]), d, w) for d, w in ways if all(edge(*q) >= 1 for q in row(d, w)[3:]) and not any(abs(q[0] - e[0]) + abs(q[1] - e[1]) < 3 for q in row(d, w)[3:] for e in lane)]
    if not fit: raise SystemExit("STOP: no room for the stair of roots in lair " + k)
    _, d, w = max(fit); stair = row(d, w)
    cells = {(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)}
    for (x, z) in list(cells):
        e = edge(x, z); cor = min(x - x1, x2 - x) + min(z - z1, z2 - z)
        if (x, z) in hole or (x, z) in lane or (x, z) in stair: continue
        if cor <= 2 or e == 0 and hsh(x, 0, z, 5211) < 0.42: cells.discard((x, z))
    cells = {q for q in cells if sum((q[0] + a, q[1] + b) in cells for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 2}
    shut = {(q[0] + a, q[1] + b) for q in stair + list(hole) for a in (-1, 0, 1) for b in (-1, 0, 1)} | {(q[0] + a, q[1] + b) for q in lane for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)}
    P = np.array(sorted(cells)); foot = lambda q: [(q[0] + a, q[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    may = [q for q in sorted(cells) if edge(*q) >= 4 and not any(f in shut for f in foot(q))]
    def reach(ps): return float(np.max(np.min([np.hypot(np.maximum(np.abs(P[:, 0] - a) - 1, 0), np.maximum(np.abs(P[:, 1] - b) - 1, 0)) for a, b in ps], axis=0)))
    far = lambda q, ps, m: all(max(abs(q[0] - a), abs(q[1] - b)) >= m for a, b in ps); best = None
    for _ in range(60):
        ps = []
        for _t in range(400):
            q = rnd.choice(may)
            if far(q, ps, 7): ps.append(q)
            if len(ps) == n: break
        if len(ps) < n: continue
        v = reach(ps); step = 5
        for _t in range(260):
            j = rnd.randrange(n); q = (ps[j][0] + rnd.randint(-step, step), ps[j][1] + rnd.randint(-step, step)); o = ps[:j] + ps[j + 1:]
            if q in MAY(may) and far(q, o, 7):
                u = reach(o[:j] + [q] + o[j:])
                if u <= v: ps[j] = q; v = u
        if best is None or v < best[0]: best = (v, sorted(ps))
        if best[0] <= 7.6: break
    if best is None or best[0] > 8: raise SystemExit("STOP (HQ T-052, 3): a cell of lair %s is %.1f from the nearest pillar" % (k, best[0] if best else 99))
    pil = best[1]; pc = {f for q in pil for f in foot(q)}; free = cells - pc; busy = set(shut) | {(q[0] + a, q[1] + b) for q in pc for a in (-1, 0, 1) for b in (-1, 0, 1)}
    pd = lambda q: min(hyp(max(abs(q[0] - a) - 1, 0), max(abs(q[1] - b) - 1, 0)) for a, b in pil); hd = lambda q: math.dist(q, c)
    def take(q, r): busy.update((q[0] + a, q[1] + b) for a in range(-r, r + 1) for b in range(-r, r + 1))
    out = dict(cells=sorted(cells), pillars=pil, pillar_cells=sorted(pc), reach=round(best[0], 2), stair=stair, stair_dir=[-d[0], -d[1]], shells=[], pool=[])
    around = lambda q, r: all((q[0] + a, q[1] + b) in free for a in range(-r, r + 1) for b in range(-r, r + 1))
    if k == "h":                                                          # five shells: 7 apart, 3 from the pillars, off the pit and the way out
        ok = [q for q in sorted(free) if edge(*q) >= 3 and pd(q) >= 3 and q not in shut and hd(q) >= 5 and around(q, 1)]; found = None
        for _ in range(4000):
            sh = []
            for q in rnd.sample(ok, min(len(ok), 90)):
                if all(math.dist(q, o) >= 7 for o in sh): sh.append(q)
                if len(sh) == SHELLS: break
            if len(sh) == SHELLS:
                v = min(math.dist(a, b) for i, a in enumerate(sh) for b in sh[:i])
                if found is None or v > found[0]: found = (v, sh)
        if not found: raise SystemExit("STOP (HQ T-052, 5): no room for five shells 7 apart")
        out["shells"] = sorted(found[1]); [take(q, 1) for q in out["shells"]]; bed = max(out["shells"], key=hd)
    else:
        bed = max((q for q in sorted(free) if edge(*q) >= 3 and around(q, 1) and q not in busy), key=lambda q: (hd(q), q)); take(bed, 2)
    out["bed"] = bed; sides = ((1, 0, "east", x1), (-1, 0, "west", x2), (0, 1, "south", z1), (0, -1, "north", z2)); chest = None
    for q in sorted(free, key=lambda q: (-hd(q), q)):
        if q in busy or math.dist(q, bed) < 5: continue
        for dx, dz, face, w0 in sides:                                    # its back to the wall; the cell before it and that one's neighbours free
            back = (q[0] - dx, q[1] - dz); fr = [(q[0] + dx * a + dz * b, q[1] + dz * a + dx * b) for a in (1, 2) for b in (-1, 0, 1)]
            if back not in cells and all(f in free and f not in busy for f in fr): chest = (q, face, fr); break
        if chest: break
    out["chest"], out["chest_face"] = chest[0], chest[1]; take(chest[0], 1); busy.update(chest[2])
    if k == "h":                                                          # a puddle 3 x 3 far from the shells
        q = max((q for q in sorted(free) if edge(*q) >= 3 and around(q, 2) and not any((q[0] + a, q[1] + b) in busy for a in (-1, 0, 1) for b in (-1, 0, 1))), key=lambda q: (min(math.dist(q, o) for o in out["shells"]), q)); out["pool"] = [(q[0] + a, q[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]; take(q, 2)
    pts = []
    for q in sorted(free, key=lambda q: hsh(q[0], 5, q[1], 5217)):
        if edge(*q) >= 2 and q not in busy and around(q, 1) and all(math.dist(q, o) >= 6 for o in pts): pts.append(q); take(q, 1)
        if len(pts) == 6: break
    if len(pts) < 6: raise SystemExit("STOP: no room for the notes and the remains in lair " + k)
    out["notes"], out["remains"] = pts[:2], pts[2:]; wall = []
    for q in sorted(free, key=lambda q: hsh(q[0], 6, q[1], 5219)):       # the barrels of A, the corals of B: against a wall
        b = [n for n in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (q[0] + n[0], q[1] + n[1]) not in cells]
        if b and q not in busy and all(math.dist(q, o[0]) >= (2 if k == "f" else 3) for o in wall): wall.append((q, b[0]))
        if len(wall) == (8 if k == "f" else 12): break
    out["wall"] = wall; return out
_M = {}
def MAY(L):
    if id(L) not in _M: _M.clear(); _M[id(L)] = set(L)
    return _M[id(L)]


def check(say=print):
    """the stop conditions of HQ T-052, 2-3"""
    P = spots(); S = signs(); O = places(); B = {k: box_of(k, P[k]) for k in ORDER}; bad = 0
    def rep(ok, t):
        nonlocal bad; bad += not ok; say(("ok   " if ok else "FAIL ") + t)
    rep(json.load(open(SPOTS))["key"] == points_key(P), "the ground in the five boxes is the one the points were found on")
    rep(all(trails()[P[k]["trail"]]["cells"][P[k]["i"]] == tuple(P[k]["cell"]) for k in ORDER), "the five points lie on their cells of the trails")
    d = min((math.dist(P[a]["cell"], P[b]["cell"]), a, b) for a in ORDER for b in ORDER if a < b); rep(d[0] >= SPREAD, "the points are %.0f apart at least (%s, %s)" % d)
    for k in ORDER:
        x, z = P[k]["cell"]; t, seg = segment(k); s = min((math.hypot(a - x, c - z), n) for a, c, n in S); o = min((rect_gap(B[k], q), n) for n, q in O.items())
        rep(P[k]["i"] in seg and pad_dist(x, z) >= D_PAD and s[0] >= D_SIGN and o[0] > 0, "%-5s %s %s on its stretch of %s: a bonfire pad %.0f, a sign %.0f (%s), the box of another place %.0f (%s), work %.1f" % (k, (x, z), "y %d" % P[k]["s"], t, pad_dist(x, z), *s, *o, P[k]["work"]))
    rep(all(rect_gap(B[a], B[b]) > 0 for a in ORDER for b in ORDER if a < b), "five boxes, none in another")
    for k in LAIRS:
        p = P[k]; r = p["rect"]; G = GH[r[1] - Z0:r[3] - Z0 + 1, r[0] - X0:r[2] - X0 + 1]; o = min((rect_gap(r, q), n) for n, q in O.items())
        rep(p["s"] - FALL >= 30 and o[0] >= ROCK and int(G.min()) - (p["s"] - FALL + AIRH[0]) >= ROOF, "lair %s: %d x %d, the floor y %d, %d of rock over it at least, %.0f to the next place (%s)" % (k, r[2] - r[0] + 1, r[3] - r[1] + 1, p["s"] - FALL, int(G.min()) - (p["s"] - FALL + AIRH[0]), *o))
        I = inside(k, p); rep(I["reach"] <= 8, "lair %s: %d pillars, no cell farther than %.1f from one" % (k, len(I["pillars"]), I["reach"]))
        if I["shells"]: rep(min(math.dist(a, b) for i, a in enumerate(I["shells"]) for b in I["shells"][:i]) >= 7, "lair %s: %d shells 7 apart" % (k, len(I["shells"])))
    return bad


def png():
    from PIL import Image, ImageDraw
    P = spots(); T = trails(); tiles = []
    im = Image.new("RGB", (620, 620), (236, 232, 222)); d = ImageDraw.Draw(im); f = lambda x, z: ((x + 1200) * 1.05, (z + 560) * 0.82)
    for n, b in places().items():
        if b[2] < -680 and b[0] > -1600: d.rectangle([*f(b[0], b[1]), *f(b[2], b[3])], outline=(150, 140, 120), fill=(214, 206, 190))
    for t in T.values(): d.line([f(*c) for c in t["cells"]], fill=(110, 80, 50), width=2)
    for x, z in pads(): a, b = f(x, z); d.ellipse([a - 63, b - 50, a + 63, b + 50], outline=(230, 150, 40)); d.ellipse([a - 3, b - 3, a + 3, b + 3], fill=(230, 110, 20))
    for k in ORDER: b = box_of(k, P[k]); a = f(*P[k]["cell"]); d.rectangle([*f(b[0], b[1]), *f(b[2], b[3])], outline=(190, 20, 20)); d.ellipse([a[0] - 4, a[1] - 4, a[0] + 4, a[1] + 4], fill=(190, 20, 20)); d.text((a[0] + 8, a[1] - 6), k, fill=(120, 0, 0))
    tiles.append(im)
    for k in LAIRS:
        p = P[k]; I = inside(k, p); b = rect_of(k, p); s = 11; im = Image.new("RGB", ((b[2] - b[0] + 1) * s, (b[3] - b[1] + 1) * s), (70, 66, 62)); d = ImageDraw.Draw(im); q = lambda c, col, m=0: d.rectangle([(c[0] - b[0]) * s + m, (c[1] - b[1]) * s + m, (c[0] - b[0] + 1) * s - 2 - m, (c[1] - b[1] + 1) * s - 2 - m], fill=col)
        for x in range(b[0], b[2] + 1):
            for z in range(b[1], b[3] + 1):
                if road(x, z): q((x, z), (104, 88, 62))
        for c in I["cells"]: q(c, (168, 158, 138))
        for c in I["pillar_cells"]: q(c, (90, 90, 96))
        for c in I["pool"]: q(c, (70, 110, 200))
        for a in (-1, 0, 1):
            for e in (-1, 0, 1): q((p["cell"][0] + a, p["cell"][1] + e), (200, 170, 60))
        for c in I["stair"]: q(c, (120, 70, 40), 2)
        for c in p["exit"]["cells"]: q(c, (230, 200, 90))
        for c in I["shells"]: q(c, (150, 60, 160))
        q(I["bed"], (220, 40, 40), 2); q(I["chest"], (240, 120, 30))
        for c in I["notes"]: q(c, (255, 255, 255), 3)
        for c in I["remains"]: q(c, (230, 230, 200), 4)
        for c, _ in I["wall"]: q(c, (110, 76, 44), 1)
        tiles.append(im)
    H = max(t.height for t in tiles); out = Image.new("RGB", (sum(t.width + 8 for t in tiles), H), (30, 30, 30)); x = 0
    for t in tiles: out.paste(t, (x, 0)); x += t.width + 8
    os.makedirs(os.path.join(ROOT, "docs/reports/T-052"), exist_ok=True); out.save(os.path.join(ROOT, "docs/reports/T-052/wayside_plan.png"))


if __name__ == "__main__":
    if "--search" in sys.argv: search()
    b = check()
    if "--check" not in sys.argv: png()
    print("wayside_plan: " + ("OK" if not b else "%d FAILED" % b)); sys.exit(b > 0)
