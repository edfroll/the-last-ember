"""T-054: pads, trails, the niche of the shortcut door and the markers of the frame of the White Silence (tools/build/r3.py). There are no
roads in the Silence: a trail is a corridor 3 wide, bare ground under the snow, at most 1/2 per cell. A half step is snow[layers=5] (half a
block of collision) on the block below; within 8 of a bonfire (snow melts there) and on the banks of an ice crossing it is a slab. An ice
crossing is packed_ice 3 wide on the ice level. Every cut, bank and slope goes into the height grid W.H, as in r2_trails.py."""
import heapq, math
import numpy as np
from scanio import NONE
from lib import Mix, h as hsh
from r1 import cells_of, simplify, R_STONE
import r3_relief as RL
from r3_relief import S_NORTH, S_CRAG, ICE, line_dist
K_RELIEF, K_TRAIL, K_TSLOPE, K_PAD, K_PSLOPE, K_NICHE, K_ICE = 1, 2, 3, 4, 5, 6, 7
# number in bonfires.txt, id, x, z, kind — card, party 3, section 7 and the task, 4.1 (23 r3_post and 29 r3_ribs: tasks of their places)
BONFIRES = [(24, "r3_descent", -560, -905, "main"), (25, "r3_scouts", -410, -966, "normal"), (26, "r3_rime", -255, -991, "normal"), (27, "r3_river", -80, -1010, "normal"),
            (28, "r3_path", 240, -950, "normal"), (30, "r3_circle", 580, -1290, "normal"), (31, "r3_glacier", -60, -1345, "normal"), (32, "r3_tower", -790, -1210, "normal")]
PADS = {24: (-571, -914, -548, -895)}                            # the pad of the main one 24x20, the others 14x14
def pad_box(n, x, z): return PADS.get(n, (x - 6, z - 5, x + 7, z + 8))
URN = (-551, -899)               # centre of the podium 7x7 of the Urn, the south-eastern corner of pad 24, facing north
DOOR = (-574, -889)              # shortcut door of Р3: the portal stands before the face of the Wall (z -890), faces north
NICHE = (-578, -906, -566, -891)
RIBS = (320, -1250)              # the end of the Path (bonfire 29, a later task)
TRAILS = [  # id, from, to, card length, way points, the list W attribute to follow, ids of the places it may enter
    ("24_25", 24, 25, 165, [], None), ("25_26", 25, 26, 160, [], None), ("26_27", 26, 27, 175, [], None), ("27_28", 27, 28, 330, [], None),
    ("28_ribs", 28, "ribs", 300, [], "gorge"), ("ribs_30", "ribs", 30, 265, [], "causeway"), ("27_31", 27, 31, 335, [], None), ("24_32", 24, 32, 390, [], None)]
MARKED = ("24_25", "25_26", "26_27", "27_28", "27_31", "24_32")      # the markers lead from 24 to 28, 31 and 32
def f_side(r): return max(0, r - 1) if r <= 4 else 3 + 4 * (r - 4)

# ------------------------------------------------------------------ pads and the niche
def write(W, x, z, y, style, kind, rock=None):
    zi, xi = z - W.z0, x - W.x0
    if not (0 <= zi < W.h and 0 <= xi < W.w) or not W.free[zi, xi]: return
    wl = W.wl(x, z)
    if not W.touch[zi, xi]: W.R[zi, xi] = R_STONE
    if rock is not None: W.R[zi, xi] = rock
    W.H[zi, xi] = y; W.S[zi, xi] = style; W.touch[zi, xi] = True; W.kind[zi, xi] = kind; W.Wset[zi, xi] = wl if wl != NONE and wl > y else NONE
def slopes(W, box, y, kind, r=30):
    x1, z1, x2, z2 = box; k = 0
    for zz in range(z1 - r, z2 + r + 1):
        for xx in range(x1 - r, x2 + r + 1):
            d = int(round(math.hypot(max(x1 - xx, xx - x2, 0), max(z1 - zz, zz - z2, 0)))); zi, xi = zz - W.z0, xx - W.x0
            if d == 0 or not W.free[zi, xi] or W.kind[zi, xi] in (K_PAD, K_NICHE) or W.pillar[zi, xi]: continue
            cur = W.at(xx, zz); up = d // 2 if d <= 4 else 2 + (d - 4) if d <= 12 else 10 + 3 * (d - 12); wl = W.wl(xx, zz)      # 1:2 at the rim, then 1:1, then steep
            t = min(max(cur, y - up), y + up)
            if t != cur and not (W.river[zi, xi] or (wl != NONE and d > 5 and t < wl + 1)): write(W, xx, zz, t, S_CRAG if d > 12 else S_NORTH, kind); k += 1
    return k
def pads(W):
    out = []
    for n, bid, x, z, kind in BONFIRES:
        box = pad_box(n, x, z); s = W.sl(*box); y = int(round(np.median(W.H[s]))); wt = np.where(W.touch, W.Wset, W.Wn)[s]
        if (wt != NONE).sum() >= wt.size // 10: y = max(y, int(wt.max()) + 1)
        y = max(y, ICE + 2)
        if n == 24: y = min(max(y, 78), 80)
        if n == 30: y = RL.PLATEAU_Y
        for zz in range(box[1], box[3] + 1):
            for xx in range(box[0], box[2] + 1): write(W, xx, zz, y, S_NORTH, K_PAD)
        W.pads[n] = (x, z, y); out.append((n, bid, x, y + 1, z, kind)); print(f"pad {n} {bid}: y {y}, on the river cells {int(W.river[s].sum())}, box {box}")
    for n, bid, x, z, kind in BONFIRES: k = slopes(W, pad_box(n, x, z), W.pads[n][2], K_PSLOPE)
    return out
def niche(W):
    """a level floor between the door and pad 24, cut into the scree at the foot of the Wall; the masonry itself is not touched"""
    y = W.pads[24][2]; x1, z1, x2, z2 = NICHE
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1): write(W, x, z, y, S_NORTH, K_NICHE)
    for x in range(DOOR[0] - 4, DOOR[0] + 5): write(W, x, -890, y, S_NORTH, K_NICHE)
    slopes(W, (x1, z1, x2, z2), y, K_NICHE, 14); return y + 1

# ------------------------------------------------------------------ search
def smoothed(W):
    wt = np.where(W.touch, W.Wset, W.Wn); a = np.where(wt != NONE, np.maximum(wt, W.H), W.H).astype(float); k = np.ones(5) / 5
    for ax in (0, 1): a = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 2, "edge"), k, "valid"), ax, a)
    return a
def field(W, box, ends):
    s = W.sl(*box); H = W.sm[s]; wt = np.where(W.touch, W.Wset, W.Wn)[s]; gy, gx = np.gradient(H); c = 1.6 + 1.6 * np.clip(np.hypot(gx, gy) - 0.25, 0, 2)
    wet = wt != NONE; riv = W.river[s]; c += np.where(wet & riv, 6, 0) + np.where(wet & ~riv, 90, 0) + np.where(~wet & (H < ICE + 0.6), 30, 0)          # one crossing of the river, not the lakes of the seed
    c += np.where((W.rd[s] < 10) & ~riv, 1.2, 0); X, Z = W.X[s], W.Z[s]
    for p in W.plots:
        if p["under"] or p["id"] in ("ice_spikes",) or p["id"] in ends: continue
        d = p["dist"][s]; c += np.where(d <= p["m"], 1e6, 0)
    for x, z in RL.HOLES.values(): c += np.where(np.hypot(X - x, Z - z) < 13, 1e6, 0)
    c += np.where((np.abs(X - URN[0]) <= 4) & (np.abs(Z - URN[1]) <= 4), 1e6, 0) + np.where(Z > -893, 1e6, 0)
    for (x, z) in W.laid:
        if box[0] <= x <= box[2] and box[1] <= z <= box[3] and c[z - box[1], x - box[0]] < 1e5: c[z - box[1], x - box[0]] = 1.0
    return c
def search(W, a, b, ends=(), grow=80):
    box = (max(min(a[0], b[0]) - grow, -1480), max(min(a[1], b[1]) - grow, -1480), min(max(a[0], b[0]) + grow, 1480), min(max(a[1], b[1]) + grow, -893))
    x1, z1, x2, z2 = box; c = field(W, box, ends).tolist(); H = W.sm[W.sl(*box)].tolist(); w, h = x2 - x1 + 1, z2 - z1 + 1
    st, go = (a[1] - z1, a[0] - x1), (b[1] - z1, b[0] - x1); best = {st: 0.0}; prev = {}; pq = [(0.0, st)]
    NB = ((0, 1, 1, 1.), (0, -1, 1, 1.), (1, 0, 1, 1.), (-1, 0, 1, 1.), (1, 1, 2, 1.414), (1, -1, 2, 1.414), (-1, 1, 2, 1.414), (-1, -1, 2, 1.414))
    while pq:
        f, q = heapq.heappop(pq)
        if q == go: break
        i, j = q; g0 = best[q]
        if f - 1.6 * math.hypot(i - go[0], j - go[1]) > g0 + 1e-6: continue
        h0 = H[i][j]
        for di, dj, n, L in NB:
            ni, nj = i + di, j + dj
            if not (0 <= ni < h and 0 <= nj < w) or c[ni][nj] > 1e5 and (ni, nj) != go: continue
            dh = abs(H[ni][nj] - h0); over = max(0.0, dh / n - 0.42); g = g0 + L * min(c[ni][nj], 1e4) + 1.2 * dh + 90 * n * over * over + 12 * over
            if g < best.get((ni, nj), 1e18): best[(ni, nj)] = g; prev[(ni, nj)] = q; heapq.heappush(pq, (g + 1.6 * math.hypot(ni - go[0], nj - go[1]), (ni, nj)))
    p = [go]
    while p[-1] != st: p.append(prev[p[-1]])
    return [(j + x1, i + z1) for i, j in reversed(p)]

# ------------------------------------------------------------------ laying
EARTH = Mix({"dirt": 62, "coarse_dirt": 26, "gravel": 12}, 541)
def near_fire(W, x, z): return any(math.hypot(x - p[0], z - p[1]) <= 8.5 for p in W.pads.values())
def lay(W, P, cells, y0, y1, name, rmax=9):
    """feet heights in half blocks: along the line and across the width at most 1/2 per cell; the fit halves the biggest cut and fill; the
    cells on ice stand at the ice level"""
    n = len(cells); wet = [W.wl(*c) != NONE for c in cells]; gnd = [2 * (ICE + 1) if w else 2 * (W.at(*c) + 1) for c, w in zip(cells, wet)]
    s = np.array(gnd); i = np.arange(n); D = np.abs(i[:, None] - i[None, :]); t = np.floor((np.max(s[None, :] - D, 1) + np.min(s[None, :] + D, 1)) / 2).astype(int)
    fixed = {k: W.laid[c] for k, c in enumerate(cells) if c in W.laid}
    for k in range(n):
        if any((cells[k][0] + a, cells[k][1] + b) in W.icy or W.wl(cells[k][0] + a, cells[k][1] + b) != NONE for a in (-1, 0, 1) for b in (-1, 0, 1)): fixed.setdefault(k, 2 * (ICE + 1))
    if y0 is not None: fixed[0] = int(round(2 * y0))
    if y1 is not None: fixed[n - 1] = int(round(2 * y1))
    t = np.maximum(t, 2 * (ICE + 1)); lo = np.full(n, -10**6); hi = np.full(n, 10**6)
    for k, v in fixed.items(): lo = np.maximum(lo, v - np.abs(i - k)); hi = np.minimum(hi, v + np.abs(i - k))
    bad = int((lo > hi).sum()); t = np.clip(t, np.minimum(lo, hi), hi)
    if bad: W.stop.append(f"{name}: the heights at its ends and on the ice cannot be joined at 1/2 per cell ({bad} cells)")
    surf = {}; best = {}
    for c, v in zip(cells, t):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = (c[0] + dx, c[1] + dz); d = dx * dx + dz * dz
                if q not in best or d < best[q] or d == best[q] and v < surf[q]: best[q] = d; surf[q] = int(v)
    ice = {q for q in surf if W.wl(*q) != NONE and q not in W.laid}
    for q in surf:
        if q in W.laid: surf[q] = W.laid[q]
        elif q in ice: surf[q] = 2 * (ICE + 1)
    ch = True; it = 0; pinned = lambda q: q in W.laid or q in ice
    while ch and it < 400:
        ch = False; it += 1
        for (x, z), v in list(surf.items()):
            if pinned((x, z)): continue
            nb = [surf.get(q, W.laid.get(q)) for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if q in surf or q in W.laid]
            if not nb: continue
            if v > min(nb) + 1: surf[(x, z)] = min(nb) + 1; ch = True
            elif v < max(nb) - 1: surf[(x, z)] = max(nb) - 1; ch = True
    if it >= 400: W.stop.append(f"{name}: the width does not settle")
    fill, cut = {}, {}; dmax = [0, 0]; own = {}; steep = 0
    for (x, z), v in surf.items():
        for q in ((x + 1, z), (x, z + 1)):
            if q in surf and abs(surf[q] - v) > 1: steep += 1
        if (x, z) in W.laid: continue
        W.laid[(x, z)] = v; zi, xi = z - W.z0, x - W.x0
        if W.kind[zi, xi] == K_PAD: continue
        if (x, z) in ice: W.icy.add((x, z)); W.kind[zi, xi] = K_ICE; continue
        odd = v % 2; slab = odd and (near_fire(W, x, z) or any(W.wl(x + a, z + b) != NONE for a in range(-3, 4) for b in range(-3, 4)))
        y = v // 2 - 1 if not odd else (v - 1) // 2 if slab else (v - 1) // 2 - 1; g = W.at(x, z); own[(x, z)] = (y, slab, odd); dmax = [max(dmax[0], g - y), max(dmax[1], y - g)]
        if slab: P.set(x, y, z, "cobblestone_slab[type=bottom,waterlogged=false]" if hsh(x, 0, z, 5) < 0.6 else "spruce_slab[type=bottom,waterlogged=false]")
        elif odd: P.set(x, y + 1, z, "snow[layers=5]"); W.half[zi, xi] = 1
        if not slab: P.set(x, y, z, EARTH.at(x, y, z))
        for dx in range(-rmax, rmax + 1):
            for dz in range(-rmax, rmax + 1):
                r = max(abs(dx), abs(dz)); q = (x + dx, z + dz)
                if r == 0: continue
                a = y - f_side(r); b = y + f_side(r)
                if a > fill.get(q, -999): fill[q] = a
                if b < cut.get(q, 999): cut[q] = b
    for (x, z), (y, slab, odd) in own.items(): write(W, x, z, y, S_NORTH, K_TRAIL)
    if steep: W.stop.append(f"{name}: {steep} steps over 1/2")
    ns = 0
    for q in set(fill) | set(cut):
        zi, xi = q[1] - W.z0, q[0] - W.x0
        if not (0 <= zi < W.h and 0 <= xi < W.w) or q in W.laid or not W.free[zi, xi] or W.kind[zi, xi] in (K_PAD, K_NICHE) or W.wl(*q) != NONE: continue
        g = W.at(*q); t_ = max(min(g, cut.get(q, 999)), fill.get(q, -999)); t_ = max(t_, ICE + 1)
        if t_ == g: continue
        write(W, q[0], q[1], t_, S_CRAG if t_ < g - 4 else S_NORTH, K_TSLOPE); ns += 1
    if max(dmax) > 6: W.stop.append(f"{name}: cut {dmax[0]}, fill {dmax[1]} (more than 6)")
    W.sm = smoothed(W); return [[c[0] + 0.5, c[1] + 0.5, W.laid[c] / 2] for c in cells], dmax, len(ice), ns
def trails(W, P):
    W.laid = {}; W.icy = set(); W.sm = smoothed(W); out = []; where = {k: v[:2] for k, v in W.pads.items()}; where["ribs"] = RIBS
    onpad = lambda c, n: n in W.pads and (lambda b: b[0] - 1 <= c[0] <= b[2] + 1 and b[1] - 1 <= c[1] <= b[3] + 1)(pad_box(n, *W.pads[n][:2]))
    ENTER = {24: ("sword_foot",), 25: ("scouts_1",), 27: ("scouts_3",), 28: ("dead_path", "scouts_4"), 26: (), 30: ("circle",), 31: ("glacier",), 32: (), "ribs": ("dead_path",)}
    for name, a, b, card, way, line in TRAILS:
        A, B = where[a], where[b]
        if line:
            path = [tuple(q[:2]) for q in getattr(W, line)]; path = ([tuple(map(float, A))] if a in W.pads else []) + path + ([tuple(map(float, B))] if b in W.pads else [])
        else:
            pts = [A] + way + [B]; path = []
            for p0, p1 in zip(pts, pts[1:]): path += search(W, p0, p1, ())[1 if path else 0:]
        i0 = 0; i1 = len(path) - 1
        while i0 < i1 and onpad(path[i0], a): i0 += 1
        while i1 > i0 and onpad(path[i1], b): i1 -= 1
        core = path[max(i0 - 1, 0):i1 + 2] if line else path[i0:i1 + 1]; pts = core if line else (simplify(core, 4) if len(core) > 8 else core); cells = []; seen = {}
        for c in cells_of([tuple(map(float, p)) if line else (p[0] + 0.5 if isinstance(p[0], int) else p[0], p[1] + 0.5 if isinstance(p[1], int) else p[1]) for p in pts]):
            if c in seen: cells = cells[:seen[c] + 1]; seen = {q: i for i, q in enumerate(cells)}; continue
            seen[c] = len(cells); cells.append(c)
        while line and onpad(cells[0], a): cells.pop(0)                          # a given line: from the rim of the pad on
        while line and onpad(cells[-1], b): cells.pop()
        y0 = W.pads[a][2] + 1 if a in W.pads else None; y1 = W.pads[b][2] + 1 if b in W.pads else None
        prof, dm, ni, ns = lay(W, P, cells, y0, y1, name, 4 if line else 9)
        L = round(sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:]))); runs = sum(1 for i, c in enumerate(cells) if c in W.icy and (i == 0 or cells[i - 1] not in W.icy))
        out.append(dict(id=name, a=a, b=b, card=card, len=L, cells=cells, prof=prof, cut=dm[0], fill=dm[1], ice=ni, crossings=runs))
        print(f"trail {name}: {L} (card {card}), feet {prof[0][2]} -> {prof[-1][2]}, lowest {min(p[2] for p in prof)}, highest {max(p[2] for p in prof)}, cut {dm[0]} fill {dm[1]}, ice cells {ni} in {runs} crossings {[c for i, c in enumerate(cells) if c in W.icy and (i == 0 or cells[i - 1] not in W.icy)]}, slope columns {ns}")
    return out

# ------------------------------------------------------------------ markers
EYE, CLOTH = 1.62, 4.6           # the eyes over the feet; the lower half of the banner over the ground block of a post (the cloth hangs at +4.2..+5.9)
def skyline(W):
    """what stands in the way of a look: the ground with its snow, the ice; a spruce of the seed counts from the ground to its top"""
    wt = np.where(W.touch, W.Wset, W.Wn); a = np.maximum(W.H, np.where(wt == NONE, -99, wt)) + 1.4; return np.where((W.base.flags & 3 > 0) & ~W.touch & ~W.glade, np.maximum(a, W.base.top + 1.0), a)
def ray(a, b, step=0.2):
    n = max(2, int(math.dist(a, b) / step)); t = np.arange(1, n)[:, None] / n; q = np.array(a)[None] + (np.array(b) - np.array(a))[None] * t; return q[np.hypot(q[:, 0] - b[0], q[:, 2] - b[2]) > 0.9]
def look(W, sky, a, b, wood=()):
    """a walker at the marker a = (cell of the trail, feet, post) sees the banner of b; wood: blocks (x, y, z) of our spruces"""
    q = ray((a[0][0] + 0.5, a[1] + EYE, a[0][1] + 0.5), (b[2][0] + 0.5, b[2][1] + CLOTH, b[2][2] + 0.5)); c = np.floor(q).astype(int)
    return bool((q[:, 1] > sky[c[:, 2] - W.z0, c[:, 0] - W.x0]).all()) and not any(tuple(p) in wood for p in c.tolist())
def fell(W, P, trunks):
    """the winter (Terrain.java snow) takes the crown of a trunk that is gone"""
    for zi, xi in np.argwhere(trunks):
        x, z, y = int(xi) + W.x0, int(zi) + W.z0, int(W.G[zi, xi])
        for k in range(1, 25):
            if (x, y + k, z) not in P.v: P.set(x, y + k, z, "air")
def markers(W, P, tr):
    """posts of 3 spruce_fence with a red banner on top. From the trail at a marker a walker sees the banner of the next one and of the one before
    (the ground, every spruce), at most 40 off; the farthest such place is taken, with steps back when a chain comes to a dead end. The cloth hangs
    across the way: across the mean of the lines to its neighbours. Where the spruces of the seed press the trail so close that no post is seen,
    those that stand on the looks are felled (W.glade: the columns they free)"""
    W.glade = np.zeros(W.H.shape, bool); thick = skyline(W); sky = thick; posts = []; W.chains = {}; keep = np.zeros(W.H.shape, bool); trunks = (W.base.flags & 1 > 0) & ~W.touch; cut = np.zeros(W.H.shape, bool)
    for p in W.plots: keep |= (p["mark"] == "keep") & (not p["under"]) & (p["dist"] <= 0)
    def spots(cs, j):
        c = cs[j]; a, b = cs[max(j - 3, 0)], cs[min(j + 3, len(cs) - 1)]; along = abs(b[0] - a[0]) >= abs(b[1] - a[1])
        for off in (3, -3, 4, -4, 5, -5):
            x, z = (c[0], c[1] + off) if along else (c[0] + off, c[1]); zi, xi = z - W.z0, x - W.x0; near = [o for o in posts if math.hypot(x - o[0], z - o[2]) < 9]
            if near:                                                                         # a post of another trail stands here already
                for o in near:
                    if math.hypot(c[0] - o[0], c[1] - o[2]) <= 6: yield o
                continue
            if any((x + a, z + b) in W.laid for a in (-1, 0, 1) for b in (-1, 0, 1)) or W.wl(x, z) != NONE or W.kind[zi, xi] == K_PAD or sky[zi, xi] > W.at(x, z) + 1.5: continue
            if abs(W.at(x, z) - W.at(*c)) > 2 or any(p["dist"][zi, xi] <= 1 for p in W.plots if p["mark"] in ("keep", "foot", "flat")): continue
            yield x, W.at(x, z), z
    for t in tr:
        if t["id"] not in MARKED: continue
        cs = t["cells"]; n = len(cs); dead = set(); far = 0; free = np.zeros(W.H.shape, bool); ch = None
        def go(j, m):                                                                        # the chain from the marker m at the cell j to the end of the trail
            nonlocal far
            far = max(far, j)
            if j >= n - 16: return [m]
            for k in range(min(j + 56, n - 6), j + 3, -1):
                for q in spots(cs, k):
                    if (k, q) in dead or q == m[2] or math.hypot(q[0] - m[2][0], q[2] - m[2][2]) > 40: continue
                    v = (cs[k], W.laid[cs[k]] / 2, q)
                    if not (look(W, sky, m, v) and look(W, sky, v, m)): continue
                    r = go(k, v)
                    if r: return [m] + r
                    dead.add((k, q))
        for _ in range(12):
            dead.clear(); far = 0; ch = next((r for j in range(5, min(25, n - 5)) for q in spots(cs, j) for r in [go(j, (cs[j], W.laid[cs[j]] / 2, q))] if r), None)
            if ch: break
            for x, z in cs[max(0, far - 6):far + 28]: free |= np.hypot(W.X - x, W.Z - z) <= 6
            W.glade |= free & ~keep; sky = skyline(W)
        W.glade &= ~free                                                                     # of the wood round the dead end only what stands on the looks goes
        for a, b in [(p, q) for u, v in zip(ch or [], (ch or [])[1:]) for p, q in ((u, v), (v, u))]:
            if look(W, thick, a, b): continue
            (x, z), (u, _, v) = a[0], b[2]; d = line_dist(W, [(x, z), (u, v)], (min(x, u) - 9, min(z, v) - 9, max(x, u) + 9, max(z, v) + 9))[0]; W.glade |= (d <= 1.5) & ~keep; cut |= trunks & (d <= 4.5) & ~keep
        sky = skyline(W)
        if ch is None: W.stop.append(f"trail {t['id']}: no marker is seen from the last one near {cs[far]}"); continue
        W.chains[t["id"]] = ch; posts += [m[2] for m in ch if m[2] not in posts]
    turn = {q: [] for q in posts}; out = []; worst = 1; fell(W, P, cut)
    for ch in W.chains.values():
        for a, b in zip(ch, ch[1:]): turn[b[2]].append((b[2][0] - a[0][0], b[2][2] - a[0][1])); turn[a[2]].append((a[2][0] - b[0][0], a[2][2] - b[0][1]))
    for tid, ch in W.chains.items():
        for _, _, q in ch:
            if q not in turn: continue
            an = [2 * math.atan2(-x, z) for x, z in turn.pop(q)]; th = math.atan2(sum(map(math.sin, an)), sum(map(math.cos, an))) / 2      # lines, not arrows: the mean of the doubled angles
            r = round(math.degrees(th) / 22.5) % 16; worst = min([worst] + [abs(math.cos(a / 2 - math.radians(22.5 * r))) for a in an])
            for k in (1, 2, 3): P.set(q[0], q[1] + k, q[2], "spruce_fence")
            P.set(q[0], q[1] + 4, q[2], f"red_banner[rotation={r}]"); W.post[q[2] - W.z0, q[0] - W.x0] = True; out.append(dict(trail=tid, x=q[0], y=q[1] + 1, z=q[2]))
    gaps = [math.dist(a[2][::2], b[2][::2]) for ch in W.chains.values() for a, b in zip(ch, ch[1:])]
    print(f"markers: {len(out)}, the longest gap {max(gaps, default=0):.0f}, the shortest {min(gaps, default=0):.0f}, spruces of the seed felled {int(cut.sum())}, a cloth is turned from a look by {math.degrees(math.acos(worst)):.0f} at most"); return out
def hidden(W, P):
    """the pairs of markers that do not see one another over the finished ground and through the finished wood: must be none"""
    sky = skyline(W); wood = {q for q, b in P.v.items() if b.startswith("spruce_l")}
    return [f"trail {tid}: from {a[0]} the banner at {b[2]} is not seen" for tid, ch in W.chains.items() for p, q in zip(ch, ch[1:]) for a, b in ((p, q), (q, p)) if not look(W, sky, a, b, wood)]
