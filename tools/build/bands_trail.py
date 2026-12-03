#!/usr/bin/env python3
"""T-036b: the band's footpath to camp 3 (Л-Р1-3, the rock shelter) - a part of the place camp_3 in the step bands (r1_bands.py).
Not a road (T-022): a footpath the band treads to its hiding place; whoever looks for the camp (the prisoner names it) finds it.
  - from a trail of T-022 (the search: every centre cell of a trail in the box is a start, the A* takes the cheapest), to the cell in
    front of the shelter's porch (south of it, the porch's level L);
  - A* in half blocks (spiders_plan.astar for a 2 wide trail, with many starts): 4 neighbours, +-1/2 per cell, after a turn >= RUN cells
    straight, the turn and the step after it level, no folding; cut / fill <= CUT under both lanes and round the centre (the corners);
  - the banks: 1:1 cones in at most BANK cells round the strip, cut / fill <= CUT; no steps of slabs and no retaining walls: a half
    block is a slab of cobblestone / mossy cobblestone on coarse or rooted dirt;
  - nothing on the trails of T-022 and their slopes (+-3) but the junction (the cells of the strip and its banks between the trail's
    edge and the edge of its slopes: the footpath has to come down to the trail's surface);
  - the box TRAIL_BOX has its own scan camp_3_trail_pre.bin and snapshot; the ground before the step is cached in
    bands_before_camp_3_trail.npz (by the frame's key), the camp's own terrain T is laid over it where the camp's seam is.
The surface, the trees, the stumps and the band's traces: r1_bands.trail_blocks."""
import heapq, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bands_plan as P
from bands_plan import ix, NONE
from scanio import Scan

OUT = P.OUT
NAME = "camp_3_trail"
TRAIL_BOX = (226, -34, 362, 100)          # x1 z1 x2 z2 (tools/build/bands_step.sh scans it)
CUT = 3                                  # HQ T-036b, 1: cut / fill <= 3 (both lanes)
BANK = 3                                 # banks <= 3 cells
RUN = 3                                  # >= 3 cells straight after a turn
LEN_MAX = 250                            # HQ T-036b, 1: no footpath shorter than 250 cells -> stop, a question to HQ
PLACE_GAP = 16                           # off the other places and their seams
SPRING_R = 48                            # the springs that could run onto the footpath
SEAM = 5                                 # the footpath's place: the strip + 5 (its banks <= 3, the trees cut on it, their leaves)
D = [(1, 0), (-1, 0), (0, 1), (0, -1)]
WANDER = 0.8                             # the weight of the noise in the cost (the footpath bends)
TURN = 0.15                              # the cost of a turn


def side(k):
    """the second lane: to the right of the direction (east: south, west: north, south: west, north: east)"""
    return {0: (0, 1), 1: (0, -1), 2: (-1, 0), 3: (1, 0), -1: (1, 0)}[k]


def grid(camp):
    """the box's ground before the step (cached by the frame's key), the camp's terrain laid over it"""
    x1, z1, x2, z2 = TRAIL_BOX
    X, Z = np.meshgrid(np.arange(x1, x2 + 1), np.arange(z1, z2 + 1))
    pre_path = os.path.join(OUT, NAME + "_pre.bin")
    if not os.path.exists(pre_path): raise SystemExit("no %s: tools/terrain.sh scan %d %d %d %d %s" % ((pre_path,) + TRAIL_BOX + (pre_path,)))
    pre = Scan(pre_path)
    def g_(a): return a[z1 - pre.z0:z2 - pre.z0 + 1, x1 - pre.x0:x2 - pre.x0 + 1].astype(np.int32)
    gr = dict(id=NAME, X=X, Z=Z, x1=x1, z1=z1, x2=x2, z2=z2, live=g_(pre.ground), top=g_(pre.top), lwater=g_(pre.water), flags=g_(pre.flags))
    cp = os.path.join(OUT, "bands_before_%s.npz" % NAME); key = P.frame_key()
    if os.path.exists(cp) and str(np.load(cp)["key"]) == key:
        d = np.load(cp); gr["before"] = d["before"].astype(np.int32); gr["bwat"] = d["water"].astype(np.int32); gr["btop"] = d["top"].astype(np.int32)
    else:
        gr["before"] = gr["live"].copy(); gr["bwat"] = gr["lwater"].copy(); gr["btop"] = gr["top"].copy()
        np.savez_compressed(cp, before=gr["before"], water=gr["bwat"], top=gr["btop"], flags=gr["flags"], key=key)
    # the camp's terrain where its seam lies in this box (the camp is written first; the footpath joins its porch)
    cg = camp["gr"]; base = gr["before"].copy(); cseam = np.zeros(X.shape, bool)
    for i, j in zip(*np.nonzero(camp["seam"] | (P.rect_dist(camp["rect"], cg["X"], cg["Z"]) <= 0))):
        x, z = j + cg["x1"], i + cg["z1"]
        if x1 <= x <= x2 and z1 <= z <= z2: base[z - z1, x - x1] = camp["T"][i, j]; cseam[z - z1, x - x1] = True
    gr["base"] = base; gr["cseam"] = cseam
    return gr


def surfaces(cells):
    """the surface (half blocks) of the trails of T-022 at their centre cells, from the blocks of the world before the step (cached)"""
    path = os.path.join(OUT, "bands_trail_surf.json")
    key = P.frame_key()
    if os.path.exists(path):
        d = json.load(open(path))
        if d.get("key") == key: return {tuple(map(int, k.split(","))): v for k, v in d["s"].items()}
    import worldblocks
    xs = [c[0] for c in cells]; zs = [c[1] for c in cells]
    W = worldblocks.World(min(xs), min(zs), max(xs), max(zs), 40, 240)
    out = {}
    for (x, z) in cells:
        for y in range(240, 40, -1):
            s = W.get(x, y, z)
            if s is None: continue
            n = s.split("[")[0]
            if n.endswith(("air", "short_grass", "tall_grass", "fern", "dead_bush", "leaf_litter", "_flower", "dandelion", "poppy")) and not n.endswith("stairs"): continue
            if "leaves" in n or n.endswith("_log") or n == "minecraft:snow": continue
            out[(x, z)] = 2 * y - 1 if (n.endswith("_slab") and "type=bottom" in s) else 2 * y
            break
    json.dump(dict(key=key, s={"%d,%d" % k: v for k, v in out.items()}), open(path, "w"))
    return out


def blocked(gr, camp):
    """cells the strip may not take: water, the other places + PLACE_GAP, the camp's rect, the trails' surfaces; and the trails' slopes
    (+-3: the junction only)"""
    X, Z = gr["X"], gr["Z"]
    bad = (gr["bwat"] != NONE) & (gr["bwat"] >= gr["before"])
    for pid, pl in P.other_places({"camp_3"}):
        if pl[0] == "c": d = np.hypot(X - pl[1], Z - pl[2]) - pl[3]
        else: d = P.rect_dist(pl, X, Z)
        bad |= d <= PLACE_GAP
    for sid in ("camp_1", "camp_2", "trace_1", "trace_2", "trace_3", "trace_4", "trace_5"):
        pp = os.path.join(OUT, "%s_place.json" % sid)
        if os.path.exists(pp):
            r = json.load(open(pp)); bad |= P.rect_dist(r["rect"], X, Z) <= r["margin"] + 4
    bad |= P.rect_dist(camp["rect"], X, Z) <= 0
    tr, _ = P.trails()
    td = np.full(X.shape, 99.0)
    for cells in tr.values():
        for (a, b) in cells:
            if gr["x1"] - 6 <= a <= gr["x2"] + 6 and gr["z1"] - 6 <= b <= gr["z2"] + 6: td = np.minimum(td, np.hypot(X - a, Z - b))
    return bad, td


def astar(starts, goal, h, ok, cost_cell, turn=0.4, run=RUN):
    """spiders_plan.astar with many starts: (x, z, v half blocks, direction, straight run)"""
    pq = []; best = {}; prev = {}
    for (sx, sz, sv) in starts:
        k = (sx, sz, sv, -1, run); best[k] = 0.0; heapq.heappush(pq, (h(sx, sz, sv), 0.0, sx, sz, sv, -1, run))
    while pq:
        f, c, x, z, v, d, r = heapq.heappop(pq)
        if best.get((x, z, v, d, r), 1e18) < c: continue
        if goal(x, z, v) and r >= run:
            path = [(x, z, v)]; k = (x, z, v, d, r); dirs = [d]
            while k in prev: k = prev[k]; path.append(k[:3]); dirs.append(k[3])
            path = path[::-1]
            if len({(a, b) for (a, b, _) in path}) != len(path): return None
            return path
        for k, (dx, dz) in enumerate(D):
            if d != -1 and (dx, dz) == (-D[d][0], -D[d][1]): continue
            if d != -1 and k != d and r < run: continue
            turning = d != -1 and k != d
            nr = min(run, r + 1) if (d == -1 or k == d) else 1
            nx, nz = x + dx, z + dz
            kk = (x, z, v, d, r); fold = False
            for i_ in range(24):
                kk = prev.get(kk)
                if kk is None: break
                if max(abs(kk[0] - nx), abs(kk[1] - nz)) <= 3 and (i_ + 2) - (abs(kk[0] - nx) + abs(kk[1] - nz)) >= 2: fold = True; break
            if fold: continue
            for dv in ((0,) if turning or r == 1 else (-1, 0, 1)):
                nv = v + dv
                if not ok(nx, nz, nv, k): continue
                nc = c + 1 + cost_cell(nx, nz, nv) + (turn if turning else 0)
                key = (nx, nz, nv, k, nr)
                if nc < best.get(key, 1e18):
                    best[key] = nc; prev[key] = (x, z, v, d, r); heapq.heappush(pq, (nc + h(nx, nz, nv), nc, nx, nz, nv, k, nr))
    return None


def widen2(path):
    """spiders_plan.widen2: the centre cell and its right-hand neighbour take the centre's level (the corners' outer cell too)"""
    cen = {(x, z): v for (x, z, v) in path}
    surf = dict(cen); lane = {}
    for n, (x, z, v) in enumerate(path):
        ks = []
        if n > 0: ks.append(D.index((x - path[n - 1][0], z - path[n - 1][1])))
        if n + 1 < len(path): ks.append(D.index((path[n + 1][0] - x, path[n + 1][1] - z)))
        for k in ks:
            q = (x + side(k)[0], z + side(k)[1])
            if q not in cen and q not in surf: surf[q] = v; lane[q] = n
    return surf, lane


def steps(surf):
    return max([abs(v - surf[p]) for (x, z), v in surf.items() for p in ((x + 1, z), (x, z + 1)) if p in surf] + [0])


def plan(camp):
    gr = grid(camp)
    base = gr["base"]; x1, z1, x2, z2 = TRAIL_BOX
    bad, td = blocked(gr, camp)
    inb = lambda x, z: x1 + 4 <= x <= x2 - 4 and z1 + 4 <= z <= z2 - 4
    B = lambda x, z: int(base[z - z1, x - x1])
    tr, _ = P.trails()
    centre = [(int(a), int(b)) for cells in tr.values() for (a, b) in cells if inb(a, b)]
    sf = surfaces(sorted(set(centre)))
    def ok(x, z, v, k):
        for (a, c) in ((0, 0), side(k)):
            q = (x + a, z + c)
            if not inb(*q): return False
            i, j = q[1] - z1, q[0] - x1
            if bad[i, j] or td[i, j] <= P.TRAIL_HALF: return False
        for (a, c) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):      # the lanes of a turn's corner lie round the centre
            q = (x + a, z + c)
            if not inb(*q): return False
            if td[q[1] - z1, q[0] - x1] <= P.TRAIL_HALF: continue
            if abs(v / 2 - B(*q)) > CUT - 0.5: return False
        return True
    # the junction is dear: the strip crosses the trail's slopes straight away
    # a footpath wanders: a smooth noise field in the cost (patches of ~7 blocks) and cheap turns bend it round them
    cost = lambda x, z, v: 0.12 * abs(v / 2 - B(x, z)) + (3.0 if td[z - z1, x - x1] <= P.TRAIL_KEEP else 0.0) + WANDER * noise(x, z, 3690, 7.0)
    L = camp["L"]; r = camp["rect"]
    goals = {(x, r[3] + 1) for x in range(r[0] + 2, r[2] - 1)}
    gv = 2 * L
    goal = lambda x, z, v: (x, z) in goals and v == gv
    gx, gz = (r[0] + r[2]) / 2, r[3] + 1
    h = lambda x, z, v: abs(x - gx) + abs(z - gz) + abs(v - gv) * 0.5
    # the strip starts at the trail's edge: a cell next to the trail's surface (3 wide round the centre line), within half a block
    # of the surface of its nearest centre cell
    starts = set()
    for (x, z) in centre:
        if (x, z) not in sf: continue
        for (dx, dz) in D:
            q = (x + 2 * dx, z + 2 * dz)
            if not inb(*q) or not (P.TRAIL_HALF < td[q[1] - z1, q[0] - x1] <= P.TRAIL_HALF + 1) or bad[q[1] - z1, q[0] - x1]: continue
            for dv in (-1, 0, 1):
                v = sf[(x, z)] + dv
                if abs(v / 2 - B(*q)) <= CUT - 0.5: starts.add((q[0], q[1], v))
    starts = sorted(starts)
    path = astar(starts, goal, h, ok, cost, turn=TURN)
    if path is None: raise SystemExit("STOP (HQ T-036b, 1): no footpath to camp 3 with cut/fill <= %d" % CUT)
    jn = path[0]
    if len(path) > LEN_MAX: raise SystemExit("STOP (HQ T-036b, 1): the footpath to camp 3 is %d cells (> %d): a question to HQ with the plan" % (len(path), LEN_MAX))
    surf, lane = widen2(path)
    surf = {q: v for q, v in surf.items() if td[q[1] - z1, q[0] - x1] > P.TRAIL_HALF}
    return gr, dict(path=path, surf=surf, lane=lane, junction=jn, td=td, bad=bad, steps=steps(surf))


def relief(gr, tp, camp):
    """T: the strip at its levels, banks 1:1 in at most BANK cells round it (cut / fill <= CUT), the trails' surfaces, the camp's rect
    and other places untouched"""
    base = gr["base"]; x1, z1 = gr["x1"], gr["z1"]
    T = base.copy()
    src = np.full(T.shape, -999); srcu = np.full(T.shape, 9999); fm = np.zeros(T.shape, bool)
    for (x, z), v in tp["surf"].items():
        i, j = z - z1, x - x1; src[i, j] = v // 2; srcu[i, j] = v // 2; fm[i, j] = True
    up, low = srcu.copy(), src.copy()
    for _ in range(BANK):
        pu = np.pad(up, 1, constant_values=9999); pl = np.pad(low, 1, constant_values=-999); mu = up.copy(); ml = low.copy()
        for dz in (0, 1, 2):
            for dx in (0, 1, 2):
                if dz != 1 and dx != 1: continue
                mu = np.minimum(mu, pu[dz:dz + T.shape[0], dx:dx + T.shape[1]] + 1)
                ml = np.maximum(ml, pl[dz:dz + T.shape[0], dx:dx + T.shape[1]] - 1)
        up, low = mu, ml
    near = (up < 9000) | (low > -900)
    free = near & ~fm & ~tp["bad"] & (tp["td"] > P.TRAIL_HALF) & ~(P.rect_dist(camp["rect"], gr["X"], gr["Z"]) <= 0)
    T = np.where(free, base + np.clip(np.clip(base, low, up) - base, -CUT, CUT), T)
    for (x, z), v in tp["surf"].items(): T[z - z1, x - x1] = v // 2
    return T


# ---------------------------------------------------------------- the blocks
def noise(x, z, s, sc=3.0):
    """smooth value noise 0..1 (patches of about sc blocks)"""
    from lib import h as hsh
    fx, fz = x / sc, z / sc; i, k = math.floor(fx), math.floor(fz); tx, tz = fx - i, fz - k
    tx = tx * tx * (3 - 2 * tx); tz = tz * tz * (3 - 2 * tz)
    a, b, c, d = hsh(i, 0, k, s), hsh(i + 1, 0, k, s), hsh(i, 0, k + 1, s), hsh(i + 1, 0, k + 1, s)
    return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz


def build(camp, world_scan, tree_re):
    """the footpath's blocks over the terrain T: the trodden patches (coarse dirt, podzol, rooted dirt, gravel; more in the middle,
    fewer at the edges, the rest of the cells grass as it is), the half blocks (a cobblestone / mossy cobblestone slab on coarse or
    rooted dirt), nothing over the strip (plants, the trees standing on it with their crowns), 3 stumps at its edge, the band's traces
    in its last 30 cells (a stake, a torn cloth; the arrow is an item_display of the datapack). Returns (B, T, gr, meta)."""
    from lib import B, h as hsh, slab
    gr, tp = plan(camp); T = relief(gr, tp, camp)
    x1, z1 = gr["x1"], gr["z1"]
    b = B(NAME); surf = tp["surf"]; path = tp["path"]; cen = {(x, z) for (x, z, v) in path}
    X, Z = gr["X"], gr["Z"]
    strip = np.zeros(T.shape, bool)
    for (x, z) in surf: strip[z - z1, x - x1] = True
    near = strip.copy()                              # the footpath's place: the strip + SEAM
    for _ in range(SEAM):
        p = np.pad(near, 1); near = near | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
    near &= ~(tp["td"] <= P.TRAIL_HALF)
    near &= ~(P.rect_dist(camp["rect"], X, Z) <= 0)
    inside = lambda x, z: x1 <= x <= gr["x2"] and z1 <= z <= gr["z2"] and bool(near[z - z1, x - x1])
    trod = 0
    for (x, z), v in surf.items():
        y = v // 2
        if v % 2:
            b.set(x, y, z, "minecraft:rooted_dirt" if hsh(x, y, z, 3683) < 0.35 else "minecraft:coarse_dirt")
            b.set(x, y + 1, z, slab("mossy_cobblestone_slab" if hsh(x, y, z, 3684) < 0.35 else "cobblestone_slab"))
        elif noise(x, z, 3681) < (0.70 if (x, z) in cen else 0.40):
            k = noise(x, z, 3682, 4.0)
            b.set(x, y, z, "minecraft:coarse_dirt" if k < 0.42 else "minecraft:podzol[snowy=false]" if k < 0.64 else "minecraft:rooted_dirt" if k < 0.84 else "minecraft:gravel")
            trod += 1
    # the trees: the trunks on the strip (and the rest of a 2 x 2 trunk) go with their crowns (leaves within 3 of a cut trunk that no
    # standing trunk holds), inside the footpath's place
    logs = [(x, y, z) for (x, y, z, n) in world_scan(tree_re, TRAIL_BOX, inside) if n.endswith(("_log", "_wood"))]
    lcols = {}
    for (x, y, z) in logs: lcols.setdefault((x, z), []).append(y)
    cut = {q for q in lcols if strip[q[1] - z1, q[0] - x1]}
    for _ in range(2): cut |= {q for q in lcols if any((q[0] + a, q[1] + c) in cut for a in (-1, 0, 1) for c in (-1, 0, 1))}
    stand = [q for q in lcols if q not in cut]
    ncut = 0
    for q in cut:
        g = int(T[q[1] - z1, q[0] - x1])
        for y in lcols[q]:
            if y > g and b.get(q[0], y, q[1]) is None: b.set(q[0], y, q[1], "minecraft:air"); ncut += 1
    nleaf = 0
    if cut:
        ca = np.array(sorted(cut)); sa = np.array(stand) if stand else np.zeros((0, 2))
        for (x, y, z, n) in world_scan(tree_re, TRAIL_BOX, inside):
            if not n.endswith("_leaves"): continue
            if np.max(np.abs(ca - (x, z)), axis=1).min() > 3: continue
            if len(sa) and np.max(np.abs(sa - (x, z)), axis=1).min() <= 3: continue
            if y > int(T[z - z1, x - x1]) and b.get(x, y, z) is None: b.set(x, y, z, "minecraft:air"); nleaf += 1
    # the springs of the hills round (water hidden in the slope: the scan sees no water in its column) within SPRING_R of the strip and
    # over it: their water would run down over the footpath once the server runs (the bot stuck in it) - they go (T-028, T-030 did so)
    import re as _re
    springs = []
    sa_ = np.array(sorted(surf))
    for (x, y, z, n) in world_scan(_re.compile(r"minecraft:water$"), TRAIL_BOX, None):
        i, j = z - z1, x - x1
        if not (0 <= i < T.shape[0] and 0 <= j < T.shape[1]): continue
        if gr["bwat"][i, j] != NONE or y < int(gr["before"][i, j]) - 4: continue
        k = np.max(np.abs(sa_ - (x, z)), axis=1); m = int(k.argmin())
        if k[m] > SPRING_R or y <= surf[tuple(sa_[m])] // 2: continue
        b.set(x, y, z, "minecraft:dirt" if y >= int(gr["before"][i, j]) - 3 else "minecraft:stone"); springs.append([x, y, z])
    # over the strip: nothing (plants, logs, leaves) up to the scanned top
    for (x, z), v in surf.items():
        i, j = z - z1, x - x1; y0 = v // 2 + (2 if v % 2 else 1)
        top = max(int(gr["top"][i, j]), int(gr["btop"][i, j]), int(gr["before"][i, j]) + 1)
        for y in range(y0, min(max(top, y0 + 2), y0 + 30) + 1):       # tall plants: their upper half too
            if b.get(x, y, z) is None: b.set(x, y, z, "minecraft:air")
    # a cell beside the strip (on the left of the way: the second lane lies on the right), its ground untouched by the strip
    def beside(n):
        x, z, v = path[n]; k = D.index((path[n + 1][0] - x, path[n + 1][1] - z))
        sx, sz = side(k)
        for d in (1, 2):
            q = (x - sx * d, z - sz * d)
            if q in surf or not inside(*q) or tp["bad"][q[1] - z1, q[0] - x1]: continue
            return q
        return None
    def stand_on(q, s_):
        g = int(T[q[1] - z1, q[0] - x1])
        if b.get(q[0], g + 1, q[1]) not in (None, "minecraft:air"): return None
        b.set(q[0], g + 1, q[1], s_)
        for y in (g + 2, g + 3):
            if b.get(q[0], y, q[1]) is None: b.set(q[0], y, q[1], "minecraft:air")      # the upper half of a tall plant
        return [q[0], g + 1, q[1]]
    n = len(path); stumps = []
    for f, wood in ((0.3, "dark_oak"), (0.55, "oak"), (0.78, "dark_oak")):
        for dn in range(0, 12):
            q = beside(min(n - 2, int(n * f) + dn))
            if q and (s_ := stand_on(q, "minecraft:stripped_%s_log[axis=y]" % wood)): stumps.append(s_); break
    traces = {}
    for name, back, s_ in (("stake", 28, "minecraft:dark_oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]"),
                           ("cloth", 17, "minecraft:brown_carpet")):
        for dn in range(0, 8):
            q = beside(n - back + dn)
            if q and (r_ := stand_on(q, s_)): traces[name] = r_; break
    # the arrow lies on the strip (an even cell: the full block's top), pointing along the way to the camp
    for dn in range(0, 8):
        x, z, v = path[n - 9 + dn]
        if v % 2 == 0:
            k = D.index((path[n - 8 + dn][0] - x, path[n - 8 + dn][1] - z))
            traces["arrow"] = [x + 0.5, v // 2 + 1, z + 0.5, {0: -90.0, 1: 90.0, 2: 0.0, 3: 180.0}[k]]; break
    pm = near | (T != gr["base"])
    for (x, y, z) in springs: pm[z - z1, x - x1] = True
    cells = [[int(j + x1), int(i + z1)] for i, j in zip(*np.nonzero(pm))]
    meta = dict(length=len(path), start=list(path[0]), end=list(path[-1]), junction=list(tp["junction"]), steps=tp["steps"],
                cut=int((T - gr["base"]).min()), fill=int((T - gr["base"]).max()), trodden=trod, cells_strip=len(surf),
                trees_cut=len(cut), logs=ncut, springs=springs, leaves=nleaf, stumps=stumps, traces=traces,
                path=[list(p) for p in path], surf=[[x, z, v] for (x, z), v in sorted(surf.items())])
    return b, T, gr, near | (T != gr["base"]), cells, meta


def plan_png(gr, T, meta, camp, path):
    """the plan of the footpath: the ground of the box (grey by height), changed ground tinted, the strip brown, the trails of T-022
    yellow, the camp's rect red, the stumps and the band's traces marked"""
    from PIL import Image, ImageDraw
    S_ = 4; h, w = T.shape; x1, z1 = gr["x1"], gr["z1"]
    im = Image.new("RGB", (w * S_, h * S_ + 16), (20, 20, 20)); d = ImageDraw.Draw(im)
    lo, hi = int(T.min()), int(T.max()) + 1
    tr, _ = P.trails(); trc = {(int(a), int(b)) for cells in tr.values() for (a, b) in cells}
    surf = {(x, z) for (x, z, v) in meta["surf"]}
    wat = (gr["bwat"] != NONE) & (gr["bwat"] >= gr["before"])
    for i in range(h):
        for j in range(w):
            c = int(40 + 200 * (int(T[i, j]) - lo) / max(hi - lo, 1)); col = (c, c, c)
            x, z = j + x1, i + z1
            if wat[i, j]: col = (40, 80, 200)
            if T[i, j] != gr["base"][i, j]: col = (c, c, min(255, c + 70))
            if (x, z) in surf: col = (150, 100, 50)
            if (x, z) in trc: col = (240, 200, 0)
            d.rectangle([j * S_, i * S_ + 16, j * S_ + S_ - 1, i * S_ + S_ + 15], fill=col)
    r = camp["rect"]
    d.rectangle([(r[0] - x1) * S_, (r[1] - z1) * S_ + 16, (r[2] - x1 + 1) * S_, (r[3] - z1 + 1) * S_ + 16], outline=(255, 40, 40))
    for (x, y, z) in meta["stumps"]: d.ellipse([(x - x1) * S_ - 3, (z - z1) * S_ + 13, (x - x1) * S_ + S_ + 2, (z - z1) * S_ + S_ + 18], outline=(0, 255, 0))
    for k, p in meta["traces"].items():
        x, z = int(math.floor(p[0])), int(math.floor(p[2]))
        d.ellipse([(x - x1) * S_ - 3, (z - z1) * S_ + 13, (x - x1) * S_ + S_ + 2, (z - z1) * S_ + S_ + 18], outline=(255, 0, 255))
    d.text((4, 2), "T-036b footpath to camp 3: %d cells, x %d..%d z %d..%d; brown strip, yellow T-022 trails, blue tint changed ground, green stumps, magenta traces; north up, 1 block = %d px"
           % (meta["length"], x1, gr["x2"], z1, gr["z2"], S_), fill=(255, 255, 255))
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)
