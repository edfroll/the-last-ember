"""T-039: the places of the traps and lairs on the main path of R1 (tools/build/path_traps_step.sh; a place of its own off r1_plots.txt:
its boxes in server/build/r1/path_traps_place.json).

HQ T-039, 1: four traps (the tripwire `plate -> arrows`, the scree `collapse`, the spore stumps `gas`, the wayfarer's chest
`cursed_chest`) and two lairs (A, the Horned One: the trails north and east; B, the Bog Hunter: west and south) on the trails of T-022
(TRAILS of r1.py, not the South road R->S, not the pass gorge W->6; the approaches inside places are not the path). Not in the places of
r1_plots.txt or the *_place.json and their seams, not nearer than 60 to a bonfire pad, not nearer than 40 to the signs and traces of
T-034..T-038 (the chain of bones, the pendants, the notes, the camps), not on a bridge, in water, on a boardwalk. Six points >= 150 apart,
each on a trail of its own. A lair: a cavity of ~30 x 30 (26..32), air 6..8, floor >= y 30, rock >= 4 over it (but the pit and the way
out), >= 10 of rock to any other underground build and to the Deeps (y <= 20); the fall from the trail into it <= 10.

  python3 tools/build/r1_path_traps.py search   (server stopped: scans its own big box of the saved world) -> the candidates on every
        trail, the best set by the rules -> tools/build/path_traps_spots.json (committed: the step does not depend on the search, which
        measures the ground of the trails before the step) and the plan docs/reports/T-039/path_traps_plan.png.

The work of the ground (the choice): a lair - the cavity floor that follows the ground (the range of its levels), the length of the stair
out, the cells the stair cuts open; a trap - the columns of its box that differ from the trail profile and the ground beside it. Ties: the
middle of the free stretch of the trail."""
import json, math, os, struct, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scanio import Scan, NONE

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/r1")
SPOTS = os.path.join(ROOT, "tools/build/path_traps_spots.json")
SEARCH_BOX = (-760, -900, 740, 640)           # the frame of R1 (r1.py trails())
NORTH_EAST = {("R", 2), ("R", 3), ("R", 4), ("R", 7), ("R", 9), (3, 9), (9, 4), (4, 7), (7, 8)}
WEST_SOUTH = {("R", 5), ("R", 6), (6, 10), (10, 5)}
SPREAD = 150; D_PAD = 60; D_SIGN = 40; REFUGE_KEEP = 216    # the Refuge zone r 200 + its seam
FALL = 10; ROOF = 4; AIR = (6, 8); FLOOR_MIN = 30; DEEPS = 20; ROCK = 10
CAVE = (26, 28, 30, 32)
HALF_BOX = {"lair": 30, "trap": 14}           # a point's box (before + 10 for the scan)
TYPES = ("tripwire", "scree", "spores", "chest")
LAIRS = ("a", "b")
UNDERGROUND = {   # other underground builds (x1 y1 z1 x2 y2 z2), from the places' jsons; the Deeps: y <= 20
}


def trails():
    rj = json.load(open(os.path.join(OUT, "r1.json")))
    out = []
    for t in rj["trails"]:
        if (t["a"], t["b"]) == ("R", "S") or t["a"] == "W" or not t["cells"]: continue
        out.append(dict(key=(t["a"], t["b"]), name="%s-%s" % (t["a"], t["b"]), cells=[tuple(c) for c in t["cells"]],
                        feet=[p[2] for p in t["prof"]]))
    return out, rj


def read_plots():
    import r1
    return r1.read_plots()


class Excl:
    """the rules of HQ T-039, 1 for one column (the points, their boxes)"""
    def __init__(self, rj):
        import r1
        self.r1 = r1
        self.plots = read_plots()
        self.places = []
        for f in sorted(os.listdir(OUT)):
            if f.endswith("_place.json") and f != "path_traps_place.json":
                self.places.append((f[:-11], json.load(open(os.path.join(OUT, f)))))
        self.pads = [(b[2], b[4]) for b in rj["bonfires"]]
        s = []
        og = json.load(open(os.path.join(OUT, "ogre.json"))); s += [(a[0], a[2], "ogre chain") for a in og["signs"]]
        ho = json.load(open(os.path.join(OUT, "hollow_oak.json"))); s += [(p["x"], p["z"], "pendant") for p in ho["pendants"]]
        la = json.load(open(os.path.join(OUT, "landmarks.json"))); s += [(v["note"]["x"], v["note"]["z"], "note T-035") for v in la["swords"].values()]
        bd = json.load(open(os.path.join(OUT, "bands.json")))
        s += [(v[0], v[2], "note T-036") for v in bd["gen"]["notes"].values()]
        for k, v in bd["sites"].items():
            x1, z1, x2, z2 = v["rect"]
            for x in range(x1, x2 + 1):
                for z in range(z1, z2 + 1):
                    if x in (x1, x2) or z in (z1, z2): s.append((x, z, k))
        for k in ("stake", "cloth", "arrow"): s.append((bd["trail"]["traces"][k][0], bd["trail"]["traces"][k][2], "band trail"))
        self.signs = np.array([(a, b) for a, b, _ in s], float); self.sign_names = [n for _, _, n in s]
        self.clues = []
        for l in open(os.path.join(ROOT, "contracts/contracts.txt"), encoding="utf-8"):
            if l.startswith("clue "):
                a = l.split(); self.clues.append((int(a[3]), int(a[5])))
        self.clues = np.array(self.clues, float)

    def masks(self, gr):
        """the columns in a place (+ seam) and in a place + seam + 6, over the ground of the search (fast lookups)"""
        X, Z = np.meshgrid(np.arange(gr.x0, gr.x0 + gr.s.w), np.arange(gr.z0, gr.z0 + gr.s.h))
        self.mx0, self.mz0 = gr.x0, gr.z0; self.M = {}
        for extra in (0, 6):
            m = np.zeros(X.shape, bool)
            for p in self.plots:
                if os.path.exists(os.path.join(OUT, p["id"] + "_place.json")): continue
                m |= self.r1.plot_dist(p, X, Z) - p["m"] - extra <= 0
            for pid, pj in self.places:
                x1, z1, x2, z2 = pj["rect"]; mm = pj["margin"] + extra
                m |= (X >= x1 - mm) & (X <= x2 + mm) & (Z >= z1 - mm) & (Z <= z2 + mm)
                for (cx, cz) in pj.get("cells", []):
                    m[max(0, cz - mm - gr.z0):cz + mm + 1 - gr.z0, max(0, cx - mm - gr.x0):cx + mm + 1 - gr.x0] = True
            self.M[extra] = m

    def place_of(self, x, z, extra=0):
        if hasattr(self, "M") and extra in self.M:
            u, v = x - self.mx0, z - self.mz0
            if 0 <= u < self.M[extra].shape[1] and 0 <= v < self.M[extra].shape[0]: return "place" if self.M[extra][v, u] else None
        X, Z = np.array([x]), np.array([z])
        for p in self.plots:
            mp = os.path.join(OUT, p["id"] + "_place.json")
            if os.path.exists(mp): continue
            if self.r1.plot_dist(p, X, Z)[0] - p["m"] - extra <= 0: return p["id"]
        for pid, pj in self.places:
            x1, z1, x2, z2 = pj["rect"]; m = pj["margin"] + extra
            if x1 - m <= x <= x2 + m and z1 - m <= z <= z2 + m: return pid
            for (cx, cz) in pj.get("cells", []):
                if abs(cx - x) <= m and abs(cz - z) <= m: return pid
        return None

    def pad(self, x, z): return min(math.hypot(max(abs(x - px - .5) - 7, 0), max(abs(z - pz - .5) - 7, 0)) for px, pz in self.pads)
    def sign(self, x, z):
        d = np.hypot(self.signs[:, 0] - x, self.signs[:, 1] - z); i = int(d.argmin()); return float(d[i]), self.sign_names[i]
    def clue(self, x, z): return float(np.hypot(self.clues[:, 0] - x, self.clues[:, 1] - z).min())


class Ground:
    """ground / top / water of the saved world in the search box (a scan of the search), or the per-point scans of the step"""
    def __init__(self, scan):
        self.s = scan; self.x0, self.z0 = scan.x0, scan.z0; self.G = scan.ground; self.T = scan.top; self.W = scan.water
    def ok(self, x, z): return 0 <= x - self.x0 < self.s.w and 0 <= z - self.z0 < self.s.h
    def g(self, x, z): return int(self.G[z - self.z0, x - self.x0])
    def top(self, x, z): return int(self.T[z - self.z0, x - self.x0])
    def wet(self, x, z):
        w = int(self.W[z - self.z0, x - self.x0]); return w != NONE and w > self.g(x, z)


# ---------------------------------------------------------------- the trail locally
def axis_at(cells, i, k=5):
    """the trail runs along an axis near cell i: cells i-k..i+k within 1 of the line through cell i along it, cells i-2..i+2 exactly on
    it: (dx, dz) unit along it, else None"""
    if i - k < 0 or i + k >= len(cells): return None
    seg = cells[i - k:i + k + 1]; c = cells[i]
    dx = seg[-1][0] - seg[0][0]; dz = seg[-1][1] - seg[0][1]
    if abs(dx) >= 2 * abs(dz) and dx: ax = (1 if dx > 0 else -1, 0); off = [q[1] - c[1] for q in seg]
    elif abs(dz) >= 2 * abs(dx) and dz: ax = (0, 1 if dz > 0 else -1); off = [q[0] - c[0] for q in seg]
    else: return None
    if max(abs(o) for o in off) > 1 or any(off[k + j] for j in (-2, -1, 0, 1, 2)): return None
    return ax


def flat_at(feet, i, k=2):
    v = feet[i - k:i + k + 1]
    return len(set(v)) == 1 and float(v[0]).is_integer()


# ---------------------------------------------------------------- the lair
def envelope(f):
    """the lower envelope with slope 1/2 (L1 sweeps): the floor steps by half blocks at most"""
    f = f.copy()
    for j in range(1, f.shape[1]): f[:, j] = np.minimum(f[:, j], f[:, j - 1] + .5)
    for j in range(f.shape[1] - 2, -1, -1): f[:, j] = np.minimum(f[:, j], f[:, j + 1] + .5)
    for j in range(1, f.shape[0]): f[j, :] = np.minimum(f[j, :], f[j - 1, :] + .5)
    for j in range(f.shape[0] - 2, -1, -1): f[j, :] = np.minimum(f[j, :], f[j + 1, :] + .5)
    return f


def floor_env(gr, rect, s, hole):
    """the floor of a cavity over rect: under the pit s - FALL (the fall); everywhere <= ground - ROOF - 6 (rock 4 over air 6), where
    the ground allows air 7 (the Horned One x 1.3 is 2.9 tall) - lower, falling from the pit by half a block a cell"""
    x1, z1, x2, z2 = rect
    G = gr.G[z1 - gr.z0:z2 - gr.z0 + 1, x1 - gr.x0:x2 - gr.x0 + 1].astype(float)
    hard = envelope(np.floor(np.minimum(G - ROOF - AIR[0], s - FALL) * 2) / 2)
    want = envelope(np.floor(np.minimum(G - ROOF - 7, s - FALL) * 2) / 2)
    Z, X = np.mgrid[z1:z2 + 1, x1:x2 + 1]
    d = np.min([np.abs(X - hx) + np.abs(Z - hz) for hx, hz in hole], axis=0)
    cone = s - FALL - 0.5 * d
    return np.minimum(hard, np.maximum(want, cone)), G


def exit_search(gr, ex, cave, f, G, hole_c, trail_set, s):
    """a stair out from a wall of the cavity: flat 0..4, then up 1 a cell, 2 lanes, the last 2 cells 1 lane (the doorway 1 x 2 under a
    bush), out where the ground is the level of the top stair; the mouth 8..16 from the middle of the pit, >= 3 off the trail line"""
    x1, z1, x2, z2 = cave; best = None
    starts = []
    for x in range(x1 + 2, x2 - 2):
        starts += [((x, z1), (0, -1), (1, 0)), ((x, z2), (0, 1), (1, 0))]
    for z in range(z1 + 2, z2 - 2):
        starts += [((x1, z), (-1, 0), (0, 1)), ((x2, z), (1, 0), (0, 1))]
    def near_trail(x, z): return any((x + a, z + b) in trail_set for a in range(-3, 4) for b in range(-3, 4))
    for (w0, d, p) in starts:
        fl = f[w0[1] - z1, w0[0] - x1]
        if not float(fl).is_integer(): continue
        fl = int(fl)
        for k0 in range(0, 5):
            cells = []; ok = True; y = fl          # y = the block under the feet
            q = w0
            for j in range(1, 30):
                q = (q[0] + d[0], q[1] + d[1])
                if not gr.ok(*q) or not gr.ok(q[0] + p[0], q[1] + p[1]) or ex.place_of(*q, 0): ok = False; break
                if j > k0: y += 1
                lanes = [q, (q[0] + p[0], q[1] + p[1])]
                if near_trail(*q) or gr.wet(*q): ok = False; break
                gq = gr.g(*q)
                if gq <= y:            # out: the ground here is the level of the stair (or lower by 1)
                    if gq < y - 1 or len(cells) < 4: ok = False; break
                    nxt = (q[0] + d[0], q[1] + d[1])
                    if not gr.ok(*nxt) or gr.wet(*nxt) or not (y - 1 <= gr.g(*nxt) <= y): ok = False; break
                    dist = math.hypot(q[0] - hole_c[0], q[1] - hole_c[1])
                    if not 8 <= dist <= 16: ok = False; break
                    cells.append((q[0], q[1], y, "out"))
                    break
                # under the ground a roof over the head (>= 1 block: ground >= feet + 2); the last 2 cells may be a trench (the mouth)
                if any(y + 1 <= gr.g(*l) < y + 3 and gr.g(*l) - y > 2 for l in lanes): ok = False; break
                if any(gr.g(*l) < y for l in lanes): ok = False; break
                cells.append((q[0], q[1], y, "stair" if j > k0 else "flat"))
            else: ok = False
            if not ok or not cells or cells[-1][3] != "out": continue
            n = len(cells); cost = n + 2 * k0
            if best is None or cost < best[0]: best = (cost, dict(start=list(w0), d=list(d), p=list(p), flat=k0, cells=[list(c) for c in cells], len=n))
    return best


def lair_eval(gr, ex, t, i, trail_set):
    cells, feet = t["cells"], t["feet"]
    ax = axis_at(cells, i, 7)
    if ax is None or not flat_at(feet, i, 1): return None
    c = cells[i]; s = int(feet[i]) - 1
    perp = (-ax[1], ax[0])
    hole = [(c[0] + a * ax[0] + b * perp[0], c[1] + a * ax[1] + b * perp[1]) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    if any(not gr.ok(*h) or gr.g(*h) != s or gr.wet(*h) for h in hole): return None
    if s - FALL - 1 < max(FLOOR_MIN, DEEPS + ROCK): return None
    rects = []
    for L in CAVE:
        # the pit 3..5 in from one wall across the trail (the cavity lies off the trail under one side); the stair of roots after the
        # death runs along the trail: >= 9 cells of the cavity on one side of the pit along it
        for side in (1, -1):
            for inset in (3, 5):
                for along in range(-L + 12, -9, 2):
                    a1, a2 = along, along + L - 1
                    if side == 1: b1, b2 = -1 - inset, -1 - inset + L - 1
                    else: b2, b1 = 1 + inset, 1 + inset - L + 1
                    xs = [c[0] + a * ax[0] + b * perp[0] for a in (a1, a2) for b in (b1, b2)]
                    zs = [c[1] + a * ax[1] + b * perp[1] for a in (a1, a2) for b in (b1, b2)]
                    rect = (min(xs), min(zs), max(xs), max(zs))
                    if not (gr.ok(rect[0] - 8, rect[1] - 8) and gr.ok(rect[2] + 8, rect[3] + 8)): continue
                    if any(ex.place_of(x, z, 6) for x in range(rect[0], rect[2] + 1, 3) for z in (rect[1], rect[3])): continue
                    if any(ex.place_of(x, z, 6) for z in range(rect[1], rect[3] + 1, 3) for x in (rect[0], rect[2])): continue
                    f, G = floor_env(gr, rect, s, hole)
                    if any(f[hz - rect[1], hx - rect[0]] != s - FALL for hx, hz in hole): continue
                    rng = float(f.max() - f.min())
                    if rng > 3: continue
                    if f.min() - 1 < max(FLOOR_MIN, DEEPS + ROCK): continue
                    sub = gr.W[rect[1] - gr.z0:rect[3] - gr.z0 + 1, rect[0] - gr.x0:rect[2] - gr.x0 + 1]
                    if ((sub != NONE) & (sub > G)).any(): continue
                    hgt = np.minimum(f + AIR[1], G - ROOF) - f
                    if (hgt < AIR[0]).any(): continue
                    tall = float((hgt >= 7).mean())
                    cost = 4 * rng + 10 * (1 - tall)
                    rects.append((cost, rect, L, side, inset, along, rng, tall, f, G))
    rects.sort(key=lambda r: r[0])
    best = None
    for (cost, rect, L, side, inset, along, rng, tall, f, G) in rects[:6]:
        exi = exit_search(gr, ex, rect, f, G, c, trail_set, s)
        if exi is None: continue
        cost += exi[0]
        if best is None or cost < best[0]:
            best = (cost, dict(rect=list(rect), L=L, side=side, inset=inset, along=along, s=s, floor_range=rng, tall=round(tall, 3),
                               exit=exi[1], hole=[list(h) for h in hole], ax=list(ax), perp=list(perp), centre=list(c)))
    return best


# ---------------------------------------------------------------- the traps
def side_ok(gr, c, perp, s, offs, tol=1):
    return all(gr.ok(c[0] + o * perp[0], c[1] + o * perp[1]) and not gr.wet(c[0] + o * perp[0], c[1] + o * perp[1])
               and abs(gr.g(c[0] + o * perp[0], c[1] + o * perp[1]) - s) <= tol for o in offs)


def trees_near(gr, c, r=8):
    x, z = c; T = gr.T[z - r - gr.z0:z + r + 1 - gr.z0, x - r - gr.x0:x + r + 1 - gr.x0]; G = gr.G[z - r - gr.z0:z + r + 1 - gr.z0, x - r - gr.x0:x + r + 1 - gr.x0]
    return float(((T - G) >= 4).mean())


def trap_eval(gr, ex, t, i, typ):
    cells, feet = t["cells"], t["feet"]
    ax = axis_at(cells, i, 5)
    if ax is None or not flat_at(feet, i, 1) or any(abs(feet[j] - feet[i]) > 1 for j in range(i - 3, i + 4)): return None
    c = cells[i]; s = int(feet[i]) - 1; perp = (-ax[1], ax[0])
    band = [(a, c[0] + a * ax[0] + b * perp[0], c[1] + a * ax[1] + b * perp[1]) for a in range(-3, 4) for b in (-1, 0, 1)]
    if any(not gr.ok(x, z) or gr.wet(x, z) or abs(gr.g(x, z) - s) > (0 if abs(a) <= 1 else 1) for a, x, z in band): return None
    tr = trees_near(gr, c)
    if typ == "tripwire":
        # posts at +-3, the hooks at +-2; the way round behind a post (4..5) on one side at least; bushes 3..6 out on both sides
        sides = [sd for sd in (1, -1) if side_ok(gr, c, (perp[0] * sd, perp[1] * sd), s, (2, 3, 4, 5), 1)]
        if not sides: return None
        if not all(side_ok(gr, c, (perp[0] * sd, perp[1] * sd), s, (2, 3), 2) for sd in (1, -1)): return None
        return (2 - 2 * tr, dict(around=sides[0]))
    if typ == "scree":
        # the trench of the stair out beside the trail on the lower side (the washout): the ground at +2 lower is cheaper
        best = None
        for sd in (1, -1):
            o = [gr.g(c[0] + k * perp[0] * sd + a * ax[0], c[1] + k * perp[1] * sd + a * ax[1]) for k in (2, 3, 4) for a in range(-1, 6)]
            if any(abs(v - s) > 6 for v in o): continue
            drop = s - float(np.mean([gr.g(c[0] + k * perp[0] * sd, c[1] + k * perp[1] * sd) for k in (3, 4, 5, 6)]))
            cost = max(0, 4 - drop)
            if best is None or cost < best[0]: best = (cost, dict(side=sd, drop=round(drop, 1)))
        return best
    if typ == "spores":
        if tr < 0.25: return None
        st = []
        for (a, b) in ((-3, 3), (2, 4), (0, -4), (4, -3), (-2, -4)):
            q = (c[0] + a * ax[0] + b * perp[0], c[1] + a * ax[1] + b * perp[1])
            ring = [(q[0] + u, q[1] + v) for u in (-1, 0, 1) for v in (-1, 0, 1)]
            if all(gr.ok(*r) and not gr.wet(*r) and abs(gr.g(*r) - s) <= 1 for r in ring): st.append([a, b])
        if len(st) < 3: return None
        return (3 * (1 - tr), dict(stumps=st[:3]))
    if typ == "chest":
        for sd in (1, -1):
            if side_ok(gr, c, (perp[0] * sd, perp[1] * sd), s, (2, 3, 4, 5), 1): return (1 - tr, dict(side=sd))
        return None


# ---------------------------------------------------------------- the search
def scan_world(box, out):
    r = subprocess.run(["tools/terrain.sh", "scan"] + [str(v) for v in box] + [out], cwd=ROOT, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stdout + r.stderr)
    return Scan(out)


def free_cells(ex, gr, t, all_cells_other):
    out = []
    for i, (x, z) in enumerate(t["cells"]):
        if math.hypot(x, z) < REFUGE_KEEP: continue
        if ex.place_of(x, z) or ex.pad(x, z) < D_PAD or ex.sign(x, z)[0] < D_SIGN: continue
        if any((x + a, z + b) in all_cells_other for a in range(-4, 5) for b in range(-4, 5)): continue      # a stretch shared with another trail
        if not gr.ok(x - 40, z - 40) or not gr.ok(x + 40, z + 40): continue
        if any(gr.wet(x + a, z + b) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)): continue
        out.append(i)
    return out


def search():
    ts, rj = trails()
    ex = Excl(rj)
    tmp = os.path.join(OUT, "path_traps_search.bin")
    xs = [c[0] for t in ts for c in t["cells"]]; zs = [c[1] for t in ts for c in t["cells"]]
    box = (max(min(xs) - 60, SEARCH_BOX[0]), max(min(zs) - 60, SEARCH_BOX[1]), min(max(xs) + 60, SEARCH_BOX[2]), min(max(zs) + 60, SEARCH_BOX[3]))
    pre = os.environ.get("LE_PT_SCAN")      # a scan made already (tests of the search)
    gr = Ground(Scan(pre) if pre else scan_world(box, tmp))
    ex.masks(gr)
    cand = {}       # (trail name, kind) -> [(cost, i, info)]
    for t in ts:
        others = set()
        for u in ts:
            if u is not t: others |= set(u["cells"])
        trail_set = set(t["cells"])
        free = free_cells(ex, gr, t, others)
        fs = set(free)
        kinds = (["a"] if t["key"] in NORTH_EAST else []) + (["b"] if t["key"] in WEST_SOUTH else []) + list(TYPES)
        for kind in kinds:
            lst = []
            for i in free:
                if not all(j in fs for j in range(i - 4, i + 5)): continue
                if kind in LAIRS:
                    if i % 3: continue
                    r = lair_eval(gr, ex, t, i, trail_set)
                else: r = trap_eval(gr, ex, t, i, kind)
                if r is None: continue
                x, z = t["cells"][i]
                if ex.clue(x, z) < 24: continue
                lst.append((r[0], i, r[1]))
            lst.sort(key=lambda v: v[0])
            keep = []
            for v in lst:
                if all(abs(v[1] - k[1]) >= 25 for k in keep): keep.append(v)
                if len(keep) >= 6: break
            cand[(t["name"], kind)] = keep
            print("  %-5s %-8s free %3d  candidates %d  best %s" % (t["name"], kind, len(free), len(lst), ["%.1f@%d" % (k[0], k[1]) for k in keep[:3]]), flush=True)
    tcell = {t["name"]: t["cells"] for t in ts}
    # the best set: lair a, lair b, the four traps, six trails, >= SPREAD apart (the smallest total cost)
    names = [t["name"] for t in ts]
    best = None
    def pos(tn, i): return tcell[tn][i]
    opts = {k: [(tn, v) for tn in names for v in cand.get((tn, k), [])] for k in LAIRS + TYPES}
    order = ["a", "b", "scree", "tripwire", "spores", "chest"]
    def rec(k, chosen, cost):
        nonlocal best
        if best is not None and cost >= best[0]: return
        if k == len(order):
            best = (cost, list(chosen)); return
        kind = order[k]
        for tn, v in opts[kind]:
            if any(tn == c[1] for c in chosen): continue
            p = pos(tn, v[1])
            if any(math.hypot(p[0] - q[0], p[1] - q[1]) < SPREAD for q in (pos(c[1], c[2][1]) for c in chosen)): continue
            chosen.append((kind, tn, v)); rec(k + 1, chosen, cost + v[0]); chosen.pop()
    rec(0, [], 0.0)
    if best is None: raise SystemExit("STOP (HQ T-039, 1): no set of six points by the rules - the candidates above")
    out = dict(points={}, total_cost=round(best[0], 2), search_box=list(box))
    for kind, tn, (cost, i, info) in best[1]:
        t = [u for u in ts if u["name"] == tn][0]; x, z = t["cells"][i]
        sd, sn = ex.sign(x, z)
        out["points"][kind] = dict(trail=tn, i=i, cell=[x, z], feet=t["feet"][i], cost=round(cost, 2), info=info, ax=list(axis_at(t["cells"], i, 5)),
                                   pad=round(ex.pad(x, z), 1), sign=[round(sd, 1), sn], clue=round(ex.clue(x, z), 1))
    ks = list(out["points"]); dmin = min(math.hypot(out["points"][a]["cell"][0] - out["points"][b]["cell"][0], out["points"][a]["cell"][1] - out["points"][b]["cell"][1]) for a in ks for b in ks if a < b)
    out["min_spread"] = round(dmin, 1)
    import path_traps_build
    out["frame_key"] = path_traps_build.frame_key()      # the trails the search measured (the step warns when they changed)
    out["candidates"] = {"%s %s" % k: [[round(v[0], 2), v[1], list(tcell[k[0]][v[1]])] for v in vs] for k, vs in cand.items()}
    json.dump(out, open(SPOTS, "w"), ensure_ascii=False, indent=1)
    if os.path.exists(tmp): os.remove(tmp)
    for k, p in out["points"].items(): print("%-8s %-5s cell %s feet %s cost %s pad %s sign %s" % (k, p["trail"], p["cell"], p["feet"], p["cost"], p["pad"], p["sign"]))
    print("min spread %.1f, total cost %.2f -> %s" % (dmin, best[0], SPOTS))
    plan_png(out, ts, ex)


def spots(): return json.load(open(SPOTS))


def plan_png(out, ts, ex):
    """the plan: the trails (the main path bold), the places with their seams, the bonfire pads (60), the six points with their 150"""
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools/lab")); import png
    except Exception: return
    x1, z1, x2, z2 = -760, -900, 740, 640; sc = 2
    w, h = (x2 - x1) // sc, (z2 - z1) // sc
    img = [[(236, 232, 222)] * w for _ in range(h)]
    def put(x, z, col, r=0):
        u, v = (x - x1) // sc, (z - z1) // sc
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if 0 <= u + a < w and 0 <= v + b < h: img[v + b][u + a] = col
    for v in range(0, h, 2):
        for u in range(0, w, 2):
            x, z = x1 + u * sc, z1 + v * sc
            if ex.place_of(x, z): put(x, z, (200, 190, 175), 1)
    for t in ts:
        main = True
        for (x, z) in t["cells"]: put(x, z, (90, 70, 50), 1 if main else 0)
    for (px, pz) in ex.pads:
        for a in range(0, 360, 4): put(int(px + 67 * math.cos(math.radians(a))), int(pz + 67 * math.sin(math.radians(a))), (230, 150, 40))
        put(px, pz, (230, 120, 20), 3)
    for (x, z) in ex.signs: put(int(x), int(z), (120, 120, 200))
    COL = {"a": (170, 20, 20), "b": (20, 110, 40), "tripwire": (30, 60, 200), "scree": (140, 90, 30), "spores": (120, 30, 160), "chest": (20, 140, 160)}
    for k, p in out["points"].items():
        x, z = p["cell"]
        for a in range(0, 360, 2): put(int(x + SPREAD / 2 * math.cos(math.radians(a))), int(z + SPREAD / 2 * math.sin(math.radians(a))), COL[k])
        put(x, z, COL[k], 5)
    os.makedirs(os.path.join(ROOT, "docs/reports/T-039"), exist_ok=True)
    png.write(os.path.join(ROOT, "docs/reports/T-039/path_traps_plan.png"), [[c + (255,) for c in row] for row in img])
