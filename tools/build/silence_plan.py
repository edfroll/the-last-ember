#!/usr/bin/env python3
"""T-057: the living White Silence (Р3): where everything of the place `silence` stands. The truth about the ground is ground.npz of the frame, the points of the
cards are in r3.json and r3_plots.txt; what is searched for here (patches of powder snow, the figures of the Field, the chain that leads nowhere, the camps, the
ways of the lights) goes to tools/build/silence_spots.json, which is committed: the builder and the datapack read only that file.
y in the file: `g` = the highest block of the ground (or the ice), feet = g + 1.

  python3 tools/build/silence_plan.py search    the search again -> silence_spots.json (wants server/build/r3/after.bin for the trees)
  python3 tools/build/silence_plan.py           the stop conditions of HQ on the committed file and docs/reports/T-057/silence_plan.png"""
import json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "server/build/r3")
SPOTS = os.path.join(ROOT, "tools/build/silence_spots.json"); PNG = os.path.join(ROOT, "docs/reports/T-057/silence_plan.png")
ICE = 62; ZMAX = -913                                                             # nothing of this place south of z -913 (T-056 works up to -912)
FIELD = (-600, -1150, -341, -1013)                                                # `field` of r3_plots.txt: x1 z1 x2 z2
HOLES = {"P1": (4, 3), "P2": (5, 4), "P3": (4, 4), "P4": (6, 4), "P5": (3, 3), "P6": (5, 3), "P7": (4, 4)}        # the thin ice, x by z (the card)
WALKERS = [(-480, -1060), (-400, -1110), (-520, -1130), (-350, -1050)]
SWORDS = {9: (-530, -920), 10: (-450, -1080), 11: (150, -1100)}
SWORD11 = (161, -1105)                                                            # the pommel; the blade lies to the east along x, 18 long
CAMPS = {1: (-436, -958), 2: (-560, -1160), 3: (-100, -1004), 4: (214, -958), 5: (52, -1303)}      # 5: the point of the card (100, -1300) is a lake, see the report
VOIDS = [(-560, -1050, 22), (-395, -1075, 20), (-490, -1125, 20)]                 # the three empty places of the Field


class Land:
    def __init__(self):
        D = np.load(os.path.join(OUT, "ground.npz")); self.x0, self.z0 = int(D["x0"]), int(D["z0"]); self.H, self.W, self.K = D["H"].astype(int), D["W"].astype(int), D["kind"]
        self.T = np.where(self.W > self.H, self.W, self.H); self.wet = self.W > self.H; self.M = json.load(open(os.path.join(OUT, "r3.json")))
        zi, xi = np.nonzero(np.isin(self.K, (2, 4, 7))); self.way = np.stack([xi + self.x0, zi + self.z0], 1)      # trails, pads, crossings
        f = os.path.join(OUT, "after.bin"); self.tree = np.zeros(self.H.shape, bool)
        if os.path.exists(f):
            from scanio import Scan
            s = Scan(f); self.tree = (s.flags & 1) > 0
        self.posts = [(m["x"], m["z"]) for m in self.M["markers"]]; self.fires = [(b[2], b[4]) for b in self.M["bonfires"]]
    def i(self, x, z): return z - self.z0, x - self.x0
    def t(self, x, z): return int(self.T[self.i(x, z)])
    def h(self, x, z): return int(self.H[self.i(x, z)])
    def isw(self, x, z): return bool(self.wet[self.i(x, z)])
    def k(self, x, z): return int(self.K[self.i(x, z)])
    def dway(self, x, z):
        d = np.abs(self.way - (x, z)); q = self.way[(d[:, 0] < 60) & (d[:, 1] < 60)]; return float(np.hypot(q[:, 0] - x, q[:, 1] - z).min()) if len(q) else 99.0
    def trunk(self, x, z, r=0): a, b = self.i(x, z); return bool(self.tree[a - r:a + r + 1, b - r:b + r + 1].any())


def near(p, pts): return min((math.hypot(p[0] - q[0], p[1] - q[1]) for q in pts), default=999.0)
def hole(L, n):
    """the thin ice of n round its point of r3.json: moved by a block or two where the ring of 2 round it would climb the bank"""
    x0, _, z0 = L.M["polynyas"][n]; a, b = HOLES[n]
    for d in sorted(((i, j) for i in range(-2, 3) for j in range(-2, 3)), key=lambda d: (abs(d[0]) + abs(d[1]), d)):
        x, z = x0 - a // 2 + d[0], z0 - b // 2 + d[1]; q = [(x + i, z + j) for i in range(-2, a + 2) for j in range(-2, b + 2)]
        if all(L.t(*p) == ICE for p in q) and all(4 <= ICE - L.h(x + i, z + j) <= 6 for i in range(a) for j in range(b)): return x, z, x + a - 1, z + b - 1
    sys.exit(f"STOP: no ice of the right depth for {n}")
def dbox(p, b): return math.hypot(max(b[0] - p[0], 0, p[0] - b[2]), max(b[1] - p[1], 0, p[1] - b[3]))
def in_field(x, z, m=0): return FIELD[0] + m <= x <= FIELD[2] - m and FIELD[1] + m <= z <= FIELD[3] - m


# ------------------------------------------------------------------ looks
EYE, CLOTH = 1.62, 4.6
def free(L, a, ay, b, by, wall=()):
    """nothing of the ground, no trunk between the eye a and the point b (x z of cells, y of the points)"""
    n = max(2, int(math.dist(a, b) / 0.25))
    for i in range(1, n):
        t = i / n; x, z, y = a[0] + .5 + (b[0] - a[0]) * t, a[1] + .5 + (b[1] - a[1]) * t, ay + (by - ay) * t; c = (math.floor(x), math.floor(z))
        if math.hypot(x - b[0] - .5, z - b[1] - .5) < 0.9: break
        if y < L.t(*c) + 1.13 or (L.trunk(*c) and c != tuple(a)) or (c in wall and y < wall[c]): return False
    return True
def sees(L, a, b, wall=()): return free(L, a, L.t(*a) + 1 + EYE, b, L.t(*b) + CLOTH, wall)


# ------------------------------------------------------------------ the search
def chain(L):
    """three false posts from bonfire 27 to P4: near the points of r3.json, off the trodden snow, 6 from the true posts, 20..25 apart, each seen from the one
    before; the first from the pad at the bonfire"""
    F = L.M["false_chain"]; bx, bz = [(b[2], b[4]) for b in L.M["bonfires"] if b[0] == 27][0]; H4 = hole(L, "P4")
    def cand(n, r):
        x0, z0 = F[n]; o = [(x0 + a, z0 + b) for a in range(-r, r + 1) for b in range(-r, r + 1)]
        o = [p for p in o if L.k(*p) not in (2, 4, 7) and L.dway(*p) >= 2.5 and near(p, L.posts) >= 6 and not L.trunk(*p, 1)]; return sorted(o, key=lambda p: math.hypot(p[0] - x0, p[1] - z0))
    c3 = [p for p in cand(2, 4) if 1 <= dbox(p, H4) <= 4]; stand = [(bx + a, bz + b) for a, b in ((3, 0), (3, 3), (3, -3), (-3, 0), (0, 3), (0, -3))]; best = None
    for a in cand(0, 9):
        if not any(sees(L, s, a) for s in stand): continue
        for b in cand(1, 7):
            if not 20 <= math.dist(a, b) <= 25 or not sees(L, a, b): continue
            for c in c3:
                if not 20 <= math.dist(b, c) <= 25.5 or not sees(L, b, c): continue
                w = sum(math.dist(p, q) for p, q in zip((a, b, c), F)); best = min(best or (1e9,), (w, a, b, c)); break
    if not best: sys.exit("STOP: no place for the chain that leads to P4")
    return [list(p) + [L.t(*p)] for p in best[1:]]


CU, CV = 4, (-6, 5)                 # the camp in its own frame: u across, v from the yard (-) into the tent (+)
def turn(f, u, v):                  # f: where the entrance looks (0 south, 1 west, 2 north, 3 east): v runs away from it
    return [(-u, -v), (v, -u), (u, v), (-v, u)][f]
def camps(L):
    out = {}
    for n, (cx, cz) in CAMPS.items():
        best = None
        for R, f in [(R, f) for R in (4, 8, 12) for f in range(4)]:
            if best and R > 4 and f == 0: break                             # farther from the point only when nothing fits near it
            for ox in range(-R, R + 1):
                for oz in range(-R, R + 1):
                    o = (cx + ox, cz + oz); q = [(o[0] + a, o[1] + b) for u in range(-CU, CU + 1) for v in range(CV[0], CV[1] + 1) for a, b in [turn(f, u, v)]]
                    if any(z > ZMAX - 1 for _, z in q) or any(L.k(*p) in (2, 4, 7) or L.isw(*p) for p in q) or near(o, L.fires) < 13: continue
                    if min(near(p, L.posts) for p in q) < 3: continue
                    t = [L.t(*p) for p in q]; g = int(np.median(t)); work = sum(abs(a - g) for a in t); trees = sum(L.trunk(*p) for p in q)
                    if max(t) - g > 2 or g - min(t) > 2: continue
                    # the entrance out of the wind and to the nearest way; the farther from the point the worse
                    w = work + 12 * trees + 3 * math.hypot(ox, oz)
                    if best is None or w < best[0]: best = (w, f, o, g, work, trees)
        if not best: sys.exit(f"STOP: no place for camp {n} at {cx} {cz}")
        w, f, o, g, work, trees = best; out[n] = dict(o=[o[0], g, o[1]], face=f, work=work, trees=trees)
    return out


def blob(rng, r):
    """an uneven spot of radius r: {(dx, dz): inner}"""
    a = [rng.uniform(0.72, 1.12) for _ in range(8)]; s = {}
    for x in range(-5, 6):
        for z in range(-5, 6):
            t = (math.atan2(z, x) / math.pi + 1) * 4; i = int(t) % 8; k = a[i] + (a[(i + 1) % 8] - a[i]) * (t - int(t))
            if math.hypot(x, z) <= r * k: s[(x, z)] = 1
    def ed(p): return any((p[0] + a, p[1] + b) not in s for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    s = {p for p in s if sum((p[0] + a, p[1] + b) in s for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 2}; return {p: not ed(p) for p in s}
def powder(L, C, cam, plots, blocks):
    """groups of 3..4 patches: low places of the wood (z -925..-1050) and of the foothills (z -1200..-1350), and 4 on the Field"""
    rng = random.Random(57); out = []; holes = [hole(L, n) for n in HOLES]; posts = L.posts + [tuple(p[:2]) for p in C]; cs = [(c["o"][0], c["o"][2]) for c in cam.values()]; sw = list(SWORDS.values()) + [(SWORD11[0] + k, SWORD11[1]) for k in (0, 9, 18)]
    def fits(x, z, r, sh, fld):
        g = L.t(x, z); d = r + 1.5
        if L.dway(x, z) < 4.5 + r * 1.12 or near((x, z), L.fires) < 14 + d or near((x, z), cs) < 6 + 6 + d or near((x, z), posts) < 6 + d or near((x, z), sw) < 6 + d + 3 or min(dbox((x, z), h) for h in holes) < 8 + d: return False
        if min([math.dist((x, z), (o["x"], o["z"])) for o in out] or [99]) < 16: return False
        if any(math.hypot(x - a, z - b) < d + 2.5 for a, b in blocks): return False
        if not fld and any(plots(p, x, z) < d + 1 for p in plots.all): return False
        for a, b in sh:
            q = (x + a, z + b)
            if L.t(*q) != g or L.isw(*q) or L.k(*q) not in (0, 1): return False
            for c in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
                if (c[0] - x, c[1] - z) not in sh and not g <= L.t(*c) <= g + 2 or L.isw(*c): return False
        return not any(L.trunk(x + a, z + b, 1) for a, b in sh)
    def low(x, z): a, b = L.i(x, z); q = L.T[a - 10:a + 11, b - 10:b + 11]; return float(q.mean()) - L.t(x, z)      # how deep the place lies in its surroundings
    def group(box, n, fld=False):
        c = []; got = 0
        for x in range(box[0] + 6, box[2] - 5, 2):
            for z in range(box[1] + 6, box[3] - 5, 2): c.append((low(x, z) + rng.random() * 0.8 + (1.5 if L.dway(x, z) < 26 else 0), x, z))        # beside the trails first: a trap nobody comes to is none
        for w, x, z in sorted(c, reverse=True):
            if got == n: break
            for _ in range(3):
                r = rng.choice((2.6, 3.2, 3.8, 4.2)); sh = blob(rng, r); xs = [p[0] for p in sh]; zs = [p[1] for p in sh]
                if not (5 <= max(xs) - min(xs) + 1 <= 9 and 5 <= max(zs) - min(zs) + 1 <= 9 and sum(sh.values()) >= 5): continue
                if fits(x, z, r, sh, fld): out.append(dict(x=x, z=z, g=L.t(x, z), cells=sorted([a, b, int(k)] for (a, b), k in sh.items()), low=round(w, 1))); got += 1; break
        return got
    print("powder:", [(b, group(b, n, f)) for b, n, f in GROUPS]); return out
GROUPS = [((-545, -1005, -430, -925), 4, False), ((-390, -1008, -300, -925), 3, False), ((-225, -1050, -130, -935), 4, False), ((-20, -1030, 90, -935), 4, False),
          ((90, -1040, 205, -935), 3, False), ((-130, -1350, -20, -1210), 4, False), ((-600, -1150, -341, -1013), 4, True)]


def scatter(L, n, dmin, others, rng, m, ok, chunk=None):
    out = []; cnt = {}
    for _ in range(200000):
        if len(out) == n: break
        x, z = rng.randint(FIELD[0] + m, FIELD[2] - m), rng.randint(FIELD[1] + m, FIELD[3] - m)
        if near((x, z), out) < dmin or any(math.hypot(x - a, z - b) < r for a, b, r in others) or any(math.hypot(x - a, z - b) < r for a, b, r in VOIDS): continue
        if L.dway(x, z) < 5 or L.isw(x, z) or L.trunk(x, z, 1) or L.k(x, z) not in (0, 1) or not ok(x, z): continue
        if chunk and cnt.get((x >> 4, z >> 4), 0) >= chunk: continue
        cnt[(x >> 4, z >> 4)] = cnt.get((x >> 4, z >> 4), 0) + 1; out.append((x, z))
    if len(out) < n: sys.exit(f"STOP: {len(out)} of {n} places on the Field")
    return out
def field(L):
    rng = random.Random(5757); flat = lambda x, z: all(abs(L.t(x + a, z + b) - L.t(x, z)) <= 1 for a in (-1, 0, 1) for b in (-1, 0, 1)); sx, sz = SWORDS[10]
    ring = [(round(sx + 6 * math.sin(math.radians(30 * k))), round(sz + 6 * math.cos(math.radians(30 * k)))) for k in range(12)]
    base = [(sx, sz, 14)]; st = scatter(L, 44, 7, base + [(x, z, 8) for x, z in WALKERS], rng, 6, flat, 6); poles = scatter(L, 14, 22, base + [(x, z, 5) for x, z in st] + [(x, z, 6) for x, z in WALKERS], rng, 8, flat)
    sil = scatter(L, 120, 5, base + [(x, z, 4) for x, z in st] + [(x, z, 5) for x, z in WALKERS + poles], rng, 5, flat, 5); bug = []
    for p in sorted(sil, key=lambda p: math.sin(p[0] * 12.9 + p[1] * 78.2)):
        if len(bug) < 8 and near(p, bug) >= 20: bug.append(p)
    g = lambda p: [p[0], L.t(*p), p[1]]
    return dict(circle=[g(p) + [round(math.degrees(math.atan2(-(sx - p[0]), sz - p[1])), 1)] for p in ring], stands=[g(p) + [round(180 + rng.uniform(-8, 8), 1)] for p in st],
                walkers=[g(p) for p in WALKERS], shapes=[g(p) + [int(p in bug)] for p in sil], poles=[g(p) + [rng.randrange(16), int(i < 3)] for i, p in enumerate(poles)])


def lights(L, blocks):
    """five closed ways of 24..40 points, no more than 9 apart: 3 of the night (over the Field twice, along the river), 5 after the fading"""
    riv = [p for p in L.M["river"][0]] if isinstance(L.M["river"][0][0][0], (int, float)) else []
    def clean(p):
        """the nearest place to p with no trunk, no figure, no steep ground round it"""
        for r in range(0, 9):
            for a in range(0, 360, 30 if r else 360):
                q = (round(p[0] + r * math.cos(math.radians(a))), round(p[1] + r * math.sin(math.radians(a))))
                if not L.trunk(*q, 2) and near(q, blocks) > 2.5 and q[1] < ZMAX - 4: return q
        return None
    def loop(cx, cz, rx, rz, n): return [(cx + rx * math.cos(2 * math.pi * k / n), cz + rz * math.sin(2 * math.pi * k / n)) for k in range(n)]
    south = [p for p in riv if -596 <= p[0] <= -430]; south = south[::max(1, len(south) // 16)][:17]
    ways = [loop(-520, -1085, 48, 34, 34), loop(-415, -1100, 46, 32, 34), [(x, z - 8) for x, z in south] + [(x, z + 7) for x, z in south[::-1]], loop(-460, -1040, 60, 16, 32), loop(-470, -1130, 70, 12, 34)]; out = []
    for w in ways:
        q = [clean(p) for p in w]; q = [p for i, p in enumerate(q) if p and p != q[i - 1]]
        if not 24 <= len(q) <= 40: sys.exit(f"STOP: a way of the lights has {len(q)} points")
        out.append([[x, z] for x, z in q])
    return out


def search():
    import r3
    L = Land(); C = chain(L); print("false chain:", C)
    pl = [p for p in r3.read_plots() if p["id"] not in ("field", "crypt") and not p["id"].startswith(("scouts", "sword"))]
    class PL:
        all = pl
        def __call__(self, p, x, z): return float(r3.r1.plot_dist(p, np.array([[x]]), np.array([[z]]))[0, 0])
    cam = camps(L); print("camps:", cam); F = field(L); blocks = [(q[0], q[2]) for k in ("circle", "stands", "shapes", "poles", "walkers") for q in F[k]]
    P = powder(L, C, cam, PL(), blocks); Y = lights(L, blocks); print("lights:", [len(y) for y in Y])
    J = dict(chain=C, camps=cam, field=F, powder=P, lights=Y, holes={n: list(hole(L, n)) for n in HOLES}, sword11=list(SWORD11))
    with open(SPOTS, "w") as f: f.write("{\n" + ",\n".join(json.dumps(k) + ": " + (json.dumps(v) if k not in ("powder", "field") else ("[\n " + ",\n ".join(json.dumps(q) for q in v) + "\n]" if isinstance(v, list) else "{\n " + ",\n ".join(json.dumps(a) + ": " + json.dumps(b) for a, b in v.items()) + "\n}")) for k, v in J.items()) + "\n}\n")
def load(): return json.load(open(SPOTS))


# ------------------------------------------------------------------ the boxes of the step: x1 z1 x2 z2 (every block of the place lies in one of them)
def boxes(J=None):
    J = J or load(); out = {"field": (FIELD[0] - 6, FIELD[1] - 6, FIELD[2] + 6, FIELD[3] + 6)}
    c = {int(k): v for k, v in J["camps"].items()}
    for n in (1, 2, 4, 5): x, _, z = c[n]["o"]; r = 26 if n == 5 else 12; out[f"camp{n}"] = (x - r, z - r, x + r, z + r)
    x, _, z = c[3]["o"]; h = J["holes"]["P4"]; out["chain"] = (x - 12, h[1] - 6, h[2] + 8, z + 12)
    for n in ("P1", "P2", "P3", "P6", "P7"): h = J["holes"][n]; out[n.lower()] = (h[0] - 6, h[1] - 6, h[2] + 6, h[3] + 6)
    h = J["holes"]["P5"]; out["p5"] = (h[0] - 6, SWORD11[1] - 8, SWORD11[0] + 24, h[3] + 6); out["sword9"] = (-540, -935, -520, ZMAX)
    for i, (b, n, f) in enumerate(GROUPS):
        q = [p for p in J["powder"] if b[0] <= p["x"] <= b[2] and b[1] <= p["z"] <= b[3]]
        if f or not q: continue
        out[f"snow{i + 1}"] = (min(p["x"] for p in q) - 7, min(p["z"] for p in q) - 7, max(p["x"] for p in q) + 7, max(p["z"] for p in q) + 7)
    return out


def stops():
    """the stop conditions of HQ and the distances of the task on the committed file; the list of what is broken"""
    L = Land(); J = load(); bad = []
    for n, (a, b) in HOLES.items():
        x1, z1, x2, z2 = J["holes"][n]; d = [ICE - L.h(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]; r = [(x, z) for x in range(x1 - 2, x2 + 3) for z in range(z1 - 2, z2 + 3) if not (x1 <= x <= x2 and z1 <= z <= z2)]
        hi = [p for p in r if L.t(*p) != ICE]; print(f"{n}: {a}x{b} at {x1}..{x2} {z1}..{z2}, {min(d)}..{max(d)} deep, the ring lies on the ice in {sum(L.isw(*p) for p in r)} of {len(r)} cells, not level {len(hi)}")
        if min(d) < 4 or max(d) > 6 or hi: bad.append(f"{n}: depth {min(d)}..{max(d)}, ring not level at {hi[:4]}")
    C = J["chain"]; f27 = [(b[2], b[4]) for b in L.M["bonfires"] if b[0] == 27][0]; wall = {(p[0], p[1]): p[2] + 5 for p in C}; first = {}
    st = [(f27[0] + a, f27[1] + b) for a in range(-5, 7) for b in range(-4, 7) if math.hypot(a, b) >= 2.5]
    for tid in ("27_28", "27_31"): p = [m for m in L.M["markers"] if m["trail"] == tid][0]; first[tid] = sum(sees(L, s, (p["x"], p["z"]), wall) for s in st)
    s1 = sum(sees(L, s, tuple(C[0][:2])) for s in st); print(f"from the pad of bonfire 27 ({len(st)} cells): the first true post 27_28 is seen from {first['27_28']}, 27_31 from {first['27_31']}, the first false one from {s1}")
    if first["27_28"] < len(st) * 0.5: bad.append("the true chain 27 -> 28 is not seen from bonfire 27")
    ch = L.M["looks"]["27_28"]; q = sum(not free(L, tuple(a[0]), a[1] + EYE, (b[2][0], b[2][2]), b[2][1] + CLOTH, wall) for u, v in zip(ch, ch[1:]) for a, b in ((u, v), (v, u))); print(f"the chain 27 -> 28: {len(ch)} posts, looks broken {q}; false posts {C}, gaps {[round(math.dist(a[:2], b[:2]), 1) for a, b in zip(C, C[1:])]}")
    if q: bad.append(f"{q} looks of the chain 27 -> 28 are broken")
    P = J["powder"]; n = sum(in_field(p["x"], p["z"]) for p in P); w = min(min(L.dway(p["x"] + a, p["z"] + b) for a, b, _ in p["cells"]) for p in P); print(f"powder snow: {len(P)} patches, {n} on the Field, {min(len(p['cells']) for p in P)}..{max(len(p['cells']) for p in P)} cells, {w:.1f} to the nearest trail")
    if not 24 <= len(P) <= 30 or n != 4 or w < 4: bad.append("the patches of powder snow")
    F = J["field"]; ch = {}
    for p in F["circle"] + F["stands"] + F["walkers"]: ch[(p[0] >> 4, p[2] >> 4)] = ch.get((p[0] >> 4, p[2] >> 4), 0) + 1
    print(f"the Field: {sum(ch.values())} stands, at most {max(ch.values())} in a chunk, {len(F['shapes'])} shapes ({sum(p[3] for p in F['shapes'])} with a silverfish), {len(F['poles'])} poles; lights {[len(p) for p in J['lights']]} points")
    if sum(ch.values()) != 60 or max(ch.values()) > 8 or len(F["shapes"]) != 120: bad.append("the figures of the Field")
    for n, c in J["camps"].items(): o = c["o"]; print(f"camp {n}: {o}, entrance {('south', 'west', 'north', 'east')[c['face']]}, {math.dist((o[0], o[2]), CAMPS[int(n)]):.1f} from its point, moved earth {c['work']}, trees {c['trees']}, {near((o[0], o[2]), L.fires):.0f} to a bonfire, {L.dway(o[0], o[2]):.0f} to a way")
    for k, b in boxes(J).items():
        if b[3] > ZMAX: bad.append(f"box {k} goes south of z {ZMAX}: {b}")
    print("boxes:", {k: v for k, v in boxes(J).items()}); return bad


def picture():
    from PIL import Image, ImageDraw
    L = Land(); L.tree[:] = False; J = load(); x1, z1, x2, z2 = -760, -1360, 500, -905; k = 2
    T = L.T[z1 - L.z0:z2 - L.z0 + 1, x1 - L.x0:x2 - L.x0 + 1].astype(float); wet = L.wet[z1 - L.z0:z2 - L.z0 + 1, x1 - L.x0:x2 - L.x0 + 1]; K = L.K[z1 - L.z0:z2 - L.z0 + 1, x1 - L.x0:x2 - L.x0 + 1]; tr = L.tree[z1 - L.z0:z2 - L.z0 + 1, x1 - L.x0:x2 - L.x0 + 1]
    g = np.clip(170 + (T - 62) * 1.0 + 9 * (np.roll(T, 1, 0) - np.roll(T, -1, 0)), 70, 245)[..., None] * np.array([1, 1, 1.02]); g = np.where(wet[..., None], np.array([150, 185, 215]), g); g = np.where((K == 2)[..., None] | (K == 7)[..., None], np.array([150, 105, 60]), g); g = np.where((K == 4)[..., None], np.array([200, 150, 90]), g); g = np.where(tr[..., None], np.array([60, 110, 70]), g)
    im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize(((x2 - x1 + 1) * k, (z2 - z1 + 1) * k), Image.NEAREST); d = ImageDraw.Draw(im); P = lambda x, z: ((x - x1 + .5) * k, (z - z1 + .5) * k)
    def dot(x, z, r, c, o=None): a, b = P(x, z); d.ellipse((a - r, b - r, a + r, b + r), fill=c, outline=o)
    for n, b in boxes(J).items(): d.rectangle(P(b[0], b[1]) + P(b[2], b[3]), outline=(120, 120, 120)); d.text((P(b[0], b[1])[0] + 3, P(b[0], b[1])[1] + 1), n, fill=(70, 70, 70))
    for x, z, r in VOIDS: a, b = P(x, z); d.ellipse((a - r * k, b - r * k, a + r * k, b + r * k), outline=(170, 170, 200))
    for i, w in enumerate(J["lights"]): d.line([P(*p) for p in w + w[:1]], fill=(0, 170, 190) if i < 3 else (150, 200, 205), width=1)
    for p in J["field"]["shapes"]: dot(p[0], p[2], 1.6, (90, 90, 100) if not p[3] else (190, 60, 190))
    for p in J["field"]["stands"] + J["field"]["circle"]: dot(p[0], p[2], 2.2, (20, 20, 20))
    for p in J["field"]["walkers"]: dot(p[0], p[2], 4, (220, 30, 30), (0, 0, 0))
    for p in J["field"]["poles"]: dot(p[0], p[2], 2, (240, 200, 0), (0, 0, 0))
    for p in J["powder"]:
        for a, b, i in p["cells"]: q = P(p["x"] + a, p["z"] + b); d.rectangle((q[0] - 1, q[1] - 1, q[0], q[1]), fill=(255, 0, 200) if i else (255, 130, 220))
        dot(p["x"], p["z"], 9, None, (255, 0, 200))
    for n, h in J["holes"].items(): d.rectangle(P(h[0], h[1]) + P(h[2], h[3]), fill=(10, 30, 90)); d.text((P(h[2], h[1])[0] + 5, P(h[2], h[1])[1] - 5), n, fill=(10, 30, 90))
    for m in L.M["markers"]: dot(m["x"], m["z"], 2, (220, 0, 0))
    d.line([P(*p[:2]) for p in J["chain"]], fill=(255, 120, 0)); [dot(p[0], p[1], 3, (255, 120, 0), (0, 0, 0)) for p in J["chain"]]
    for n, c in J["camps"].items(): o = c["o"]; dot(o[0], o[2], 5, (30, 140, 40), (0, 0, 0)); d.text((P(o[0], o[2])[0] + 7, P(o[0], o[2])[1] - 5), f"camp {n}", fill=(0, 90, 10))
    for n, (x, z) in SWORDS.items(): dot(x, z, 4, (130, 0, 0), (255, 255, 255)); d.text((P(x, z)[0] + 6, P(x, z)[1] - 5), f"sword {n}", fill=(130, 0, 0))
    d.line((P(SWORD11[0], SWORD11[1]), P(SWORD11[0] + 18, SWORD11[1])), fill=(130, 0, 0), width=2)
    for b in L.M["bonfires"]: dot(b[2], b[4], 4, (255, 90, 0), (0, 0, 0)); d.text((P(b[2], b[4])[0] + 6, P(b[2], b[4])[1] + 2), str(b[0]), fill=(160, 50, 0))
    d.text((6, 4), "T-057 plan, 1 px = 1/2 block: powder snow magenta, polynyas navy, false chain orange, figures black (shapes grey, silverfish violet), walkers red, poles yellow, camps green, ways of the lights cyan (pale: after the fading), swords dark red, true markers small red, bonfires orange", fill=(0, 0, 0))
    os.makedirs(os.path.dirname(PNG), exist_ok=True); im.save(PNG, optimize=True); print("->", os.path.relpath(PNG, ROOT), im.size)


if __name__ == "__main__":
    if "search" in sys.argv: search()
    b = stops(); picture()
    if b: sys.exit("STOP: " + "; ".join(b))
