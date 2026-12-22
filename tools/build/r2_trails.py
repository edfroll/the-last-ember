"""T-041: pads, trails, the niche of the shortcut door and signposts of the frame of Р2 (tools/build/r2.py). Unlike the frame of Р1 every
embankment, cutting, pad and slope goes into the height grid W.H (the truth of the ground for the places of Р2, T-040); only the top
blocks of the trails and the boardwalks are placed as blocks."""
import heapq, json, math, os
import numpy as np
from scanio import NONE
from lib import Mix, h as hsh, slab
from r1 import cells_of, simplify, S_GRASS, S_FOREST, S_COARSE, S_FLAT, S_ROCK, S_BED, R_STONE, R_NORTH, ROOT
import r2_relief as RL
K_RELIEF, K_TRAIL, K_TSLOPE, K_PAD, K_PSLOPE, K_NICHE, K_DECK = 1, 2, 3, 4, 5, 6, 7
# number in bonfires.txt, id, x, z, kind — card, party 3, section 5; 21 stands on the rim of the chasm (the card point (-1010, -452) lies in
# the chasm that the task cuts 28 wide round the pillar 30x26)
BONFIRES = [(12, "r2_pass", -700, -120, "normal"), (13, "r2_sanctuary", -915, -40, "main"), (16, "r2_tunnel", -900, 150, "normal"),
            (20, "r2_mine", -925, -325, "normal"), (21, "r2_eyrie", -1010, -432, "normal")]
URN = (-927, -33)                 # centre of the podium 7x7 of the Urn, west of pad 13, facing the lake (north)
DOOR = (-918, 20)                 # shortcut door of Р2, faces north
PASS_START = (-718, -190); PASS_FEET = 73.0        # the end of the pass trail of Р1 (T-022)
TRAILS = [  # id, from, to, card length, way points, paved
    ("pass_12", "P", 12, 90, [], 0), ("12_13", 12, 13, 230, [(-757, -80), (-784, -80)], 1), ("13_poison", 13, "poison_door", 165, [], 0),
    ("13_lake", 13, "black_door", 160, [], 0), ("12_20", 12, 20, 300, [], 0), ("20_21", 20, 21, 210, "gorge_0", 0), ("21_gate", 21, "watch_gate", 230, "gorge_1", 0),
    ("12_16", 12, 16, 380, [], 0), ("16_harbor", 16, "harbor", 350, [], 0), ("harbor_climb", "harbor", "climb", 200, [], 0)]
NAMES = {12: "Перевал", 13: "Долина", 16: "Южное подножие", 20: "Северное подножие", 21: "Гребень", "P": "Дол", "poison_door": "Пещеры", "black_door": "Озеро",
         "watch_gate": "Дозор", "harbor": "Гавань", "climb": "Подъём"}
def f_side(r):
    """height gained r cells from the edge cell of a trail: a level berm, 1:1 up to 3, further rock 4:1 (the slopes of the mountain are
    steeper than 1:1: a 1:1 cutting would never come out)"""
    return max(0, r - 1) if r <= 4 else 3 + 4 * (r - 4)

# ------------------------------------------------------------------ pads and the niche
def pads(W):
    out = []
    for n, bid, x, z, kind in BONFIRES:
        s = W.sl(x - 6, z - 5, x + 7, z + 8); y = int(round(np.median(W.H[s]))); wt = np.where(W.touch, W.Wset, W.Wn)[s]
        if (wt != NONE).sum() >= wt.size // 10: y = max(y, int(wt.max()) + 1)
        if n == 21: y = RL.PILLAR_Y
        k = 0
        for zz in range(z - 29, z + 33):
            for xx in range(x - 30, x + 32):
                d = max(x - 6 - xx, xx - (x + 7), z - 5 - zz, zz - (z + 8), 0); zi, xi = zz - W.z0, xx - W.x0; cur = W.at(xx, zz)
                if n == 21 and d > 0: continue                       # the terrace of the gorge is level, the chasm starts behind it
                k_ = d if d <= 4 else 4 + 2 * (d - 4); t = y if d == 0 else min(max(cur, y - k_), y + k_)      # 1:1; on the slope of the mountain (steeper than 1:1) from 4 on 2:1, or it would never come out
                if t != cur or d == 0: write(W, xx, zz, t, S_FOREST if d == 0 else S_GRASS, K_PAD if d == 0 else K_PSLOPE); k += d > 0
        W.pads[n] = (x, z, y); out.append((n, bid, x, y + 1, z, kind)); print(f"pad {n} {bid}: y {y}, slope columns {k}")
    return out
def write(W, x, z, y, style, kind, rock=None):
    zi, xi = z - W.z0, x - W.x0
    if not (0 <= zi < W.h and 0 <= xi < W.w): return
    wl = W.Wset[zi, xi] if W.touch[zi, xi] else W.Wn[zi, xi]
    if not W.touch[zi, xi]: W.R[zi, xi] = R_NORTH if W.free[zi, xi] else R_STONE
    if rock is not None: W.R[zi, xi] = rock
    W.H[zi, xi] = y; W.S[zi, xi] = style; W.touch[zi, xi] = True; W.kind[zi, xi] = kind; W.allow[zi, xi] = True
    W.Wset[zi, xi] = wl if wl != NONE and wl > y else NONE
def niche(W):
    """the door is set into the foot of the south wall of the ring (face at z 20, looks north): the recess is as small as the template
    needs — a level floor in front, a sheer face behind (the ledge of T-022)"""
    x0, z0 = DOOR; floor = int(round(np.median(W.H[W.sl(x0 - 4, z0 - 6, x0 + 4, z0 - 1)])))
    n = 0
    for x in range(x0 - 4, x0 + 5):
        for z in range(z0 - 5, z0 - 1):
            if W.at(x, z) != floor: write(W, x, z, floor, S_GRASS, K_NICHE); n += 1
    for x in range(x0 - 7, x0 + 8):
        for z in range(z0 - 1, z0 + 8):
            top = floor + 11 + int(2 * hsh(x // 2, 0, z // 2, 91)) - max(0, abs(x - x0) - 5) * 3
            if top > W.at(x, z): write(W, x, z, top, S_ROCK, K_NICHE); n += 1
    print(f"niche of the door: floor y {floor}, {n} columns"); return floor + 1

# ------------------------------------------------------------------ search
def smoothed(W):
    wt = np.where(W.touch, W.Wset, W.Wn); a = np.where(wt != NONE, np.maximum(wt, W.H), W.H).astype(float); k = np.ones(5) / 5
    for ax in (0, 1): a = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 2, "edge"), k, "valid"), ax, a)
    return a
def field(W, box, goal_ids):
    s = W.sl(*box); H = W.sm[s]; wt = np.where(W.touch, W.Wset, W.Wn)[s]; g = W.H[s]; gy, gx = np.gradient(H); c = 1.6 + 1.4 * np.clip(np.hypot(gx, gy) - 0.3, 0, 2)
    depth = np.where(wt != NONE, wt - g, 0); c += np.where(depth > 0, np.where(depth <= 2, 3, 7), 0); c += np.where(depth > 5, 6, 0)
    X, Z = W.X[s], W.Z[s]
    for p in W.plots:
        if p["under"] or p["id"] == "valley" or p["id"] in goal_ids: continue
        d = p["dist"][s]; c += np.where(d <= 0, 1e6 if p["mark"] != "mixed" else 0, np.where(d <= min(p["m"], 6), 5, 0))
    c += np.where((np.abs(X - URN[0]) <= 7) & (np.abs(Z - URN[1]) <= 7), 1e6, 0) + np.where((np.abs(X - DOOR[0]) <= 8) & (Z >= DOOR[1] - 5) & (Z <= DOOR[1] + 9), 1e6, 0)
    c += np.where((X > -704) & ((Z < -190) | (Z > -60)), 1e6, 0)
    for (x, z) in W.laid:
        if box[0] <= x <= box[2] and box[1] <= z <= box[3] and c[z - box[1], x - box[0]] < 1e5: c[z - box[1], x - box[0]] = 1.0
    return c
def search(W, a, b, ids=(), grow=90):
    box = (max(min(a[0], b[0]) - grow, W.x0), max(min(a[1], b[1]) - grow, W.z0 + 14), min(max(a[0], b[0]) + grow, -700), min(max(a[1], b[1]) + grow, W.z0 + W.h - 1))
    x1, z1, x2, z2 = box; c = field(W, box, ids).tolist(); H = W.sm[W.sl(*box)].tolist(); w, h = x2 - x1 + 1, z2 - z1 + 1
    st, go = (a[1] - z1, a[0] - x1), (b[1] - z1, b[0] - x1); best = {st: 0.0}; prev = {}; pq = [(0.0, st)]
    NB = ((0, 1, 1, 1.), (0, -1, 1, 1.), (1, 0, 1, 1.), (-1, 0, 1, 1.), (1, 1, 2, 1.414), (1, -1, 2, 1.414), (-1, 1, 2, 1.414), (-1, -1, 2, 1.414))
    while pq:
        f, q = heapq.heappop(pq)
        if q == go: break
        i, j = q; g0 = best[q]
        if f - math.hypot(i - go[0], j - go[1]) > g0 + 1e-6: continue
        h0 = H[i][j]
        for di, dj, n, L in NB:
            ni, nj = i + di, j + dj
            if not (0 <= ni < h and 0 <= nj < w) or c[ni][nj] > 1e5 and (ni, nj) != go: continue
            dh = abs(H[ni][nj] - h0); over = max(0.0, dh / n - 0.46); g = g0 + L * min(c[ni][nj], 1e4) + 1.2 * dh + 90 * n * over * over + 12 * over
            if g < best.get((ni, nj), 1e18): best[(ni, nj)] = g; prev[(ni, nj)] = q; heapq.heappush(pq, (g + math.hypot(ni - go[0], nj - go[1]), (ni, nj)))
    p = [go]
    while p[-1] != st: p.append(prev[p[-1]])
    return [(j + x1, i + z1) for i, j in reversed(p)]

# ------------------------------------------------------------------ laying
TRAILM = Mix({"dirt_path": 55, "coarse_dirt": 20, "gravel": 15, "mossy_cobblestone": 10}, 222)
PAVEM = Mix({"cobblestone": 50, "gravel": 26, "mossy_cobblestone": 10, "stone_bricks": 14}, 223)
def lay(W, P, cells, y0, y1, paved, name, rmax=9):
    """feet heights in half blocks: along the line and across the width at most 1/2 per cell; the fit halves the biggest cut and fill"""
    n = len(cells); gnd = []
    for x, z in cells:
        wl = (W.Wset if W.touch[z - W.z0, x - W.x0] else W.Wn)[z - W.z0, x - W.x0]; g = W.at(x, z); gnd.append(2 * (max(g, wl) + 1))
    s = np.array(gnd); i = np.arange(n); D = np.abs(i[:, None] - i[None, :]); t = np.floor((np.max(s[None, :] - D, 1) + np.min(s[None, :] + D, 1)) / 2).astype(int)
    fixed = {k: W.laid[c] for k, c in enumerate(cells) if c in W.laid}
    if y0 is not None: fixed[0] = int(round(2 * y0))
    if y1 is not None: fixed[n - 1] = int(round(2 * y1))
    lo = np.full(n, -10**6); hi = np.full(n, 10**6)
    for k, v in fixed.items(): lo = np.maximum(lo, v - np.abs(i - k)); hi = np.minimum(hi, v + np.abs(i - k))
    bad = int((lo > hi).sum()); t = np.clip(t, np.minimum(lo, hi), hi)
    if bad: print(f"   !! {name}: anchors not reachable at 1/2 per cell on {bad} cells")
    surf = {}; best = {}
    for c, v in zip(cells, t):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = (c[0] + dx, c[1] + dz); d = dx * dx + dz * dz
                if q not in best or d < best[q] or d == best[q] and v < surf[q]: best[q] = d; surf[q] = int(v)
    for q in surf:
        if q in W.laid: surf[q] = W.laid[q]
    ch = True; it = 0
    while ch and it < 400:
        ch = False; it += 1
        for (x, z), v in list(surf.items()):
            if (x, z) in W.laid: continue
            nb = [surf.get(q, W.laid.get(q)) for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if q in surf or q in W.laid]
            if not nb: continue
            if v > min(nb) + 1: surf[(x, z)] = min(nb) + 1; ch = True
            elif v < max(nb) - 1: surf[(x, z)] = max(nb) - 1; ch = True
    if it >= 400: print(f"   !! {name}: the width does not settle")
    fill, cut = {}, {}; deck = []; dmax = [0, 0]; own = {}
    outp = next(p for p in W.plots if p["id"] == "outpost"); r1own = W.r1_cells
    for (x, z), v in surf.items():
        if (x, z) in W.laid or (x, z) in r1own: continue
        W.laid[(x, z)] = v; zi, xi = z - W.z0, x - W.x0
        if W.kind[zi, xi] == K_PAD: continue
        y = (v - 1) // 2; y = y if v % 2 else v // 2 - 1; g = W.at(x, z); wl = (W.Wset if W.touch[zi, xi] else W.Wn)[zi, xi]
        own[(x, z)] = (y, v)
        if wl != NONE and wl >= y - 1 and wl - g > 2:              # boardwalk: the bottom and the water stay
            P.set(x, y, z, "spruce_slab[type=bottom,waterlogged=false]" if v % 2 else "spruce_planks"); deck.append((x, z, y))
            if (x + z) % 4 == 0 and best[(x, z)] > 0:
                for yy in range(g + 1, y): P.set(x, yy, z, "spruce_log[axis=y]")
            for yy in range(y + 1, y + 6): P.set(x, yy, z, "air")
            continue
        dmax = [max(dmax[0], g - y), max(dmax[1], y - g)]
        top = (slab("stone_brick_slab") if paved and hsh(x, 0, z, 6) < 0.6 else slab("mossy_cobblestone_slab") if hsh(x, 0, z, 5) < 0.3 else slab("cobblestone_slab")) if v % 2 else (PAVEM if paved else TRAILM).at(x, y, z)
        P.set(x, y, z, top)
        for dx in range(-rmax, rmax + 1):
            for dz in range(-rmax, rmax + 1):
                r = max(abs(dx), abs(dz)); q = (x + dx, z + dz)
                if r == 0: continue
                a = y - f_side(r); b = y + f_side(r)
                if a > fill.get(q, -999): fill[q] = a
                if b < cut.get(q, 999): cut[q] = b
    for (x, z), (y, v) in own.items():
        if any((x, z) == (d[0], d[1]) for d in deck): continue
        wl = (W.Wset if W.touch[z - W.z0, x - W.x0] else W.Wn)[z - W.z0, x - W.x0]
        write(W, x, z, y, S_BED if wl != NONE else S_FLAT, K_TRAIL)
    for x, z, y in deck: W.decks[(x, z)] = y
    ns = 0
    for q in set(fill) | set(cut):
        zi, xi = q[1] - W.z0, q[0] - W.x0
        if not (0 <= zi < W.h and 0 <= xi < W.w) or q in W.laid or q in r1own or q[0] > -700 or W.kind[zi, xi] in (K_PAD, K_NICHE) or outp["dist"][zi, xi] <= 0: continue
        if any(p["dist"][zi, xi] <= 0 for p in W.hardp): continue
        g = W.at(*q); t_ = max(min(g, cut.get(q, 999)), fill.get(q, -999))
        if t_ == g: continue
        st = S_ROCK if t_ - fill.get(q, -999) > 3 and t_ < g - 4 else (S_BED if g < RL.SEA + 3 else S_GRASS)
        write(W, q[0], q[1], t_, st, K_TSLOPE); ns += 1
    W.sm = smoothed(W)
    return [[c[0] + 0.5, c[1] + 0.5, W.laid.get(c, int(v)) / 2] for c, v in zip(cells, t)], dmax, len(deck), ns
def trails(W, P):
    W.laid = {}; W.decks = {}; W.sm = smoothed(W); out = []; ends = {}
    W.hardp = [p for p in W.plots if p["mark"] == "keep" and not p["under"] and p["id"] not in ("valley", "sanctuary", "mine_door", "tunnel_door", "tunnel")]
    r1j = json.load(open(os.path.join(ROOT, "server/build/r1/r1.json"))); W.r1_cells = {(c[0] + dx, c[1] + dz) for t in r1j["trails"] if t["a"] == "W" for c in t["cells"] for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
    pid = {p["id"]: p for p in W.plots}
    onpad = lambda c, n: n in W.pads and max(abs(c[0] - W.pads[n][0] - 0.5), abs(c[1] - W.pads[n][1] - 1.5)) <= 6.5
    for name, a, b, card, way, paved in TRAILS:
        A = PASS_START if a == "P" else W.pads[a][:2] if a in W.pads else ends[a]; ids = {a, b}
        if b in W.pads: ids |= {13: {"sanctuary"}, 20: {"mine_door"}, 16: {"tunnel_door"}}.get(b, set())
        if a in W.pads: ids |= {13: {"sanctuary"}, 20: {"mine_door"}, 16: {"tunnel_door"}}.get(a, set())
        ids.add("eyrie")
        if b in W.pads: B = W.pads[b][:2]
        else: p = pid[b]; B = {"harbor": (-1199, 160), "climb": (-1150, -26), "watch_gate": (-880, -595), "poison_door": (-849, -145), "black_door": (-935, -172)}[b]
        if isinstance(way, str):
            path = [(q[0], q[1]) for q in getattr(W, way)]; path = [(float(A[0]), float(A[1]))] + path + [(float(B[0]), float(B[1]))]
            if name == "20_21": path = [q for q in path[:-1]] + [(-1006., -432.)]
            line = path
        else:
            pts = [A] + list(way) + [B]; path = []
            for p0, p1 in zip(pts, pts[1:]): path += search(W, p0, p1, ids)[1 if path else 0:]
            line = None
        i0 = 0; i1 = len(path) - 1
        while i0 < i1 and onpad(path[i0], a): i0 += 1
        while i1 > i0 and onpad(path[i1], b): i1 -= 1
        if b not in W.pads:                                           # ends at the edge of the place
            d = pid[b]["dist"]; k = next((i for i in range(i0, i1 + 1) if d[int(path[i][1]) - W.z0, int(path[i][0]) - W.x0] <= (0 if pid[b]["mark"] == "rough" else 1)), None)
            if k is not None: i1 = max(k - 1, i0)
        core = path[i0:i1 + 1]
        if line is None:                                              # way points are kept sharp, the rest smoothed
            cut = [0] + [core.index(w) for w in way if w in core] + [len(core) - 1]; pts = []
            for u, v in zip(cut, cut[1:]):
                seg = core[u:v + 1]; pts += (simplify(seg, 4) if len(seg) > 8 else seg)[1 if pts else 0:]
        else: pts = core
        cells = []; seen = {}
        for c in cells_of(pts):                                       # loops of the smoothing are cut out
            if c in seen: cells = cells[:seen[c] + 1]; seen = {q: i for i, q in enumerate(cells)}; continue
            seen[c] = len(cells); cells.append(c)
        y0 = PASS_FEET if a == "P" else W.pads[a][2] + 1 if a in W.pads else None; y1 = W.pads[b][2] + 1 if b in W.pads else None
        near = [(i, j) for i in range(0, len(cells), 2) for j in range(i + 14, len(cells), 2) if abs(cells[i][0] - cells[j][0]) + abs(cells[i][1] - cells[j][1]) <= 4 and not (cells[i] in W.laid)]
        prof, dm, nd, ns = lay(W, P, cells, y0, y1, paved, name, 3 if line else 9)          # in the gorges the sheer walls stay
        L = round(sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:])))
        if b not in W.pads and b not in ends: ends[b] = cells[-1]
        out.append(dict(id=name, a=a, b=b, card=card, len=L, cells=cells, prof=prof, cut=dm[0], fill=dm[1], deck=nd))
        print(f"trail {name}: {L} (card {card}), feet {prof[0][2]} -> {prof[-1][2]}, cut {dm[0]} fill {dm[1]}, boardwalk cells {nd}, slope columns {ns}" + (f"  !! legs close at {[cells[i] for i, _ in near[:3]]}" if near else ""))
    return out
def signposts(W, P, tr):
    """at the forks: a post with hanging signs towards the branches (texts are stubs)"""
    first = {}; n = 0; posts = []
    for t in tr:
        for c in set(map(tuple, t["cells"])): first.setdefault(c, []).append(t["id"])
    for t in tr:
        cs = [tuple(c) for c in t["cells"]]
        cand = [i for i in range(1, len(cs)) if (len(first[cs[i - 1]]) >= 2) != (len(first[cs[i]]) >= 2)]
        if t["a"] in W.pads: cand.append(4)
        for i in cand:
            x, z = cs[min(i + 2, len(cs) - 1)]
            if any(math.hypot(x - p[0], z - p[1]) < 9 for p in posts): continue
            for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3)):
                px, pz = x + dx, z + dz; y = W.at(px, pz); ax = px + (1 if dx >= 0 else -1)
                if any(q in W.laid for q in ((px, pz), (ax, pz))) or W.kind[pz - W.z0, px - W.x0] == K_PAD or W.kind[pz - W.z0, ax - W.x0] == K_PAD or W.at(ax, pz) > y + 1 or px > -702: continue
                if (W.Wset if W.touch[pz - W.z0, px - W.x0] else W.Wn)[pz - W.z0, px - W.x0] != NONE: continue
                txt = NAMES.get(t["b"], "")
                P.set(px, y + 1, pz, "spruce_fence"); P.set(px, y + 2, pz, "spruce_fence"); P.set(px, y + 3, pz, "spruce_fence[east=true]" if dx >= 0 else "spruce_fence[west=true]")
                P.set(ax, y + 3, pz, "spruce_fence[west=true]" if dx >= 0 else "spruce_fence[east=true]")
                P.set(ax, y + 2, pz, 'spruce_hanging_sign[rotation=%d]{is_waxed:1b,front_text:{messages:["",{text:"%s"},"",""]},back_text:{messages:["",{text:"%s"},"",""]}}' % (4 if dx >= 0 else 12, txt, txt))
                posts.append((x, z)); n += 1; break
    return n
