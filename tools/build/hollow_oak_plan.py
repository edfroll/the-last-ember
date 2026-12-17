"""T-038: the place of the Hollow Oak of the junk dealer (tools/build/hollow_oak_step.sh; a place of its own off r1_plots.txt: its cells
in server/build/r1/hollow_oak_place.json).

HQ T-038, 1 asked for a place in the Motley Forest (x -360..-120, z -170..40) off the places of r1_plots.txt and their seams (16), >= 40
from the glade of the Leshy (T-037) and the Sword in the Poplars, >= 50 from the bonfire pads, >= 30 from the trails of T-022 and their
slopes, dry, the slope under the tree <= 1:3, the work of the ground under the trunk and the threshold <= 3 (1:1 slopes in the seam 8),
the top <= the canopy round it + 4 and >= 90 % of the rays from the trails within 96 to the top of the trunk blocked. The world does not
allow it (report T-038): in that area the forest is only in its west third, the rules leave one pocket there on a hill, the canopy of
the Dol stands 5..8 over the ground. HQ answer (T-038, variant b): the oak at B (-320, -236), a hollow in the oak and birch forest 66
north of the area; the canopy rule is dropped, the ray test (>= 90 %) decides the height: the highest top <= 34 over the ground that
passes. All the other rules stand and are checked here (STOP when one fails).

  python3 tools/build/r1_hollow_oak.py search     (server stopped: scans its own big box, reads the saved world) -> the rules, the
        table height -> share of blocked rays, the trail cell, the way of the pendants (A* on the natural ground, jumps allowed), the
        pendants (the trees they hang from, their points), the view of the first one -> tools/build/hollow_oak_spot.json (committed): the
        step does not depend on vanilla trees outside its box."""
import hashlib, heapq, json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scanio import Scan, NONE

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/r1")
SPOT = os.path.join(ROOT, "tools/build/hollow_oak_spot.json")
AXIS = (-320, -236)                            # HQ answer T-038 (variant b)
AREA_HQ = (-360, -170, -120, 40)               # the area of the card (the report: why the oak stands off it)
R_IN = 3.61                                    # the shop: a round room 7 x 7 (cells within 3.61 of the axis)
R_OUT = 4.5; R_RAG = 5.1                       # the wall: every cell within 4.5, the cells within 5.1 by noise (1..2 thick)
HALF = 10                                      # the place: the trunk + the roots (3..6 out) -> a square 21 x 21 round the axis
SEAM = 8; WORK = 3; SLOPE = 1 / 3
PLOT_SEAM = 16
D_LESHY = 40; D_SWORD = 40; D_BONFIRE = 50; D_TRAIL = 30
TRAIL_HALF = 1.5; TRAIL_KEEP = TRAIL_HALF + 3
H_MIN, H_MAX = 24, 34
NEED = 0.90
SIGNS = (6, 10); GAP = 12.0; FIRST = (15, 25)  # HQ T-038, 4: 6..10 pendants, the farthest cell of the way within 12, the first 15..25 off the trail
# the way in (relative to the axis): the slot through the wall along the row dz = -3 heading west, two trodden cells before it between
# two roots (the rows dz = -2 and dz = -4), the corridor open at its west end
SLOT = [(-3, -3), (-4, -3)]; THRESH = [(-5, -3), (-6, -3)]; CORRIDOR_END = (-8, -3)
OPP = {"east": "west", "west": "east", "north": "south", "south": "north"}


def frame_key():
    return hashlib.sha1(open(os.path.join(OUT, "terrain.bin"), "rb").read() + open(os.path.join(OUT, "base.bin"), "rb").read()).hexdigest()


def spot():
    return json.load(open(SPOT))


def rect_of(cx, cz): return (cx - HALF, cz - HALF, cx + HALF, cz + HALF)


def rect_dist(r, X, Z):
    dx = np.maximum(np.maximum(r[0] - X, X - r[2]), 0); dz = np.maximum(np.maximum(r[1] - Z, Z - r[3]), 0); return np.hypot(dx, dz)


def box():
    """the scan box of the step: the place + seam + 10 and the way of the pendants (and their trees) + 10"""
    s = spot(); r = rect_of(*s["axis"]); m = SEAM + 10
    xs = [r[0] - m, r[2] + m] + [c[0] for c in s["way"]]; zs = [r[1] - m, r[3] + m] + [c[1] for c in s["way"]]
    return (min(xs) - 10, min(zs) - 10, max(xs) + 10, max(zs) + 10)


def work_cells(cx, cz):
    """the trunk (within R_RAG) and the way in (slot, threshold): their ground is the floor level L"""
    out = [(cx + dx, cz + dz) for dx in range(-6, 7) for dz in range(-6, 7) if math.hypot(dx, dz) <= R_RAG]
    return out + [(cx + a, cz + b) for a, b in SLOT + THRESH]


def level(g):
    best = None
    for L in range(int(g.min()), int(g.max()) + 1):
        dd = np.abs(g - L); c = (int(dd.max()), int(dd.sum()), L)
        if best is None or c < best: best = c
    return best


def slope_under(gr, rect):
    X, Z = gr["X"], gr["Z"]; inr = (X >= rect[0]) & (X <= rect[2]) & (Z >= rect[1]) & (Z <= rect[3])
    A = np.c_[X[inr], Z[inr], np.ones(int(inr.sum()))]; c, *_ = np.linalg.lstsq(A, gr["before"][inr].astype(float), rcond=None)
    return math.hypot(c[0], c[1])


def grids(bx):
    """the box's ground now and before the step (the first scan; kept in hollow_oak_before.npz keyed by the frame); X, Z"""
    x1, z1, x2, z2 = bx; X, Z = np.meshgrid(np.arange(x1, x2 + 1), np.arange(z1, z2 + 1))
    pre_path = os.path.join(OUT, "hollow_oak_pre.bin")
    if not os.path.exists(pre_path): raise SystemExit("no %s: tools/terrain.sh scan %d %d %d %d %s" % ((pre_path,) + tuple(bx) + (pre_path,)))
    pre = Scan(pre_path)
    def grid(a): return a[z1 - pre.z0:z2 - pre.z0 + 1, x1 - pre.x0:x2 - pre.x0 + 1].astype(np.int32)
    gr = dict(X=X, Z=Z, x1=x1, z1=z1, x2=x2, z2=z2, live=grid(pre.ground), top=grid(pre.top), lwater=grid(pre.water), flags=grid(pre.flags))
    cp = os.path.join(OUT, "hollow_oak_before.npz"); key = frame_key()
    if os.path.exists(cp) and str(np.load(cp)["key"]) == key and np.load(cp)["before"].shape == X.shape:
        d = np.load(cp); gr["before"] = d["before"].astype(np.int32); gr["bwat"] = d["water"].astype(np.int32); gr["btop"] = d["top"].astype(np.int32)
        gr["bflags"] = d["flags"].astype(np.int32)
    else:
        gr["before"] = gr["live"].copy(); gr["bwat"] = gr["lwater"].copy(); gr["btop"] = gr["top"].copy(); gr["bflags"] = gr["flags"].copy()
        np.savez_compressed(cp, before=gr["before"], water=gr["bwat"], top=gr["btop"], flags=gr["bflags"], key=key)
    return gr


def ix(gr, x, z): return z - gr["z1"], x - gr["x1"]


# ======================================================================== A* over standing places (the walker of T-035, with jumps)
def path(get, a, goal, bx, jumps=False):
    """A* over standing places from a = (x, z, feet) to goal = (x, z, feet or None); jumps: a step up of a full block (cost 3)"""
    from walkcheck import surfaces, DIRS
    bx1, bz1, bx2, bz2 = bx
    hh = lambda n: abs(n[0] - goal[0]) + abs(n[1] - goal[1])
    kinds = {a: "solid"}; prev = {a: None}; cost = {a: 0}; q = [(hh(a), 0, a)]; end = None
    while q:
        _, cc, (x, z, s_) = heapq.heappop(q)
        if cc > cost[(x, z, s_)]: continue
        if (x, z) == goal[:2] and (goal[2] is None or abs(s_ - goal[2]) < 0.6): end = (x, z, s_); break
        for (dx, dz), face in DIRS.items():
            nx, nz = x + dx, z + dz
            if not (bx1 <= nx <= bx2 and bz1 <= nz <= bz2): continue
            for ns, k in surfaces(get, nx, nz, int(s_) - 4, int(s_) + 2):
                up = ns - s_
                fwd = up <= 0.5 + 1e-9 or (up <= 1.0 + 1e-9 and k == "stair:" + face)
                back = -up <= 0.5 + 1e-9 or (-up <= 1.0 + 1e-9 and kinds[(x, z, s_)] == "stair:" + OPP[face])
                jump = jumps and not fwd and up <= 1.0 + 1e-9 or jumps and not back and -up <= 1.0 + 1e-9
                if (fwd and back) or jump:
                    if up < -3: continue
                    n = (nx, nz, ns); nc = cc + 1 + (3 if jump and not (fwd and back) else 0)
                    if n not in cost or nc < cost[n]: cost[n] = nc; prev[n] = (x, z, s_); kinds[n] = k; heapq.heappush(q, (nc + hh(n), nc, n))
    if end is None: raise SystemExit("no way from %s to %s" % (a, goal))
    out = []
    while end: out.append([end[0] + 0.5, end[1] + 0.5, end[2]]); end = prev[end]
    return out[::-1]


def feet(get, x, z, lo, hi, near=None):
    from walkcheck import surfaces
    s = surfaces(get, x, z, lo, hi)
    if not s: return None
    return (min(s, key=lambda q: abs(q[0] - near)) if near is not None else max(s))[0]


def no_water(W, extra=None):
    def go(x, y, z):
        if extra is not None and extra(x, y, z): return "minecraft:barrier"
        s = W.get(x, y, z)
        if s and (s.startswith("minecraft:water") or "leaves" in s.split("[")[0]): return "minecraft:barrier"
        return s
    return go


# ======================================================================== the search (writes hollow_oak_spot.json)
def scan_box(bx, path_):
    r = subprocess.run([os.path.join(ROOT, "tools/terrain.sh"), "scan"] + [str(v) for v in bx] + [path_], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stdout + r.stderr)
    s = Scan(path_); x1, z1, x2, z2 = bx
    X, Z = np.meshgrid(np.arange(x1, x2 + 1), np.arange(z1, z2 + 1))
    def grid(a): return a[z1 - s.z0:z2 - s.z0 + 1, x1 - s.x0:x2 - s.x0 + 1].astype(np.int32)
    return dict(X=X, Z=Z, x1=x1, z1=z1, x2=x2, z2=z2, before=grid(s.ground), bwat=grid(s.water), flags=grid(s.flags), top=grid(s.top))


def trails_all():
    import bands_plan as BP
    tr, bon = BP.trails(); return np.concatenate(list(tr.values())), bon


def rules(gr, cx, cz):
    """the rules of HQ T-038, 1 (but the area and the canopy: HQ answer) at the axis: a dict of numbers; STOP when one fails"""
    import bands_plan as BP, r1
    all_tr, bon = trails_all()
    rect = rect_of(cx, cz); out = {}
    others = []
    for p in r1.read_plots():
        pl = (p["cx"] - p["w"] / 2, p["cz"] - p["d"] / 2, p["cx"] + p["w"] / 2, p["cz"] + p["d"] / 2) if p["kind"] == "rect" else ("c", p["cx"], p["cz"], p["r"])
        others.append((round(BP.dist_rect_place(rect, pl), 1), p["id"], max(PLOT_SEAM, p["m"])))
    others.sort()
    leshy = tuple(json.load(open(os.path.join(ROOT, "tools/build/contracts_spots.json")))["leshy"]["rect"])
    out["places"] = [[o[1], o[0]] for o in others[:4]]
    out["leshy"] = round(BP.dist_rect_place(rect, leshy), 1)
    out["sword"] = [o[0] for o in others if o[1] == "poplar_sword"][0]
    out["bonfire"] = round(min(BP.dist_rect_place(rect, (b[2] - 7, b[4] - 7, b[2] + 7, b[4] + 7)) for b in bon), 1)
    out["trail"] = round(BP.trail_dist(all_tr, rect), 1)
    out["wet"] = bool(BP.wet(gr, rect, SEAM))
    out["slope"] = round(slope_under(gr, rect), 3)
    g = np.array([gr["before"][ix(gr, x, z)] for x, z in work_cells(cx, cz)])
    w = level(g); out["work"] = [w[0], w[1]]; out["L"] = int(w[2])
    bad = [o for o in others if o[0] - o[2] < SEAM + 1]
    if bad: raise SystemExit("STOP the oak's place + seam is in the place %s + its seam" % bad[0][1])
    if out["leshy"] < D_LESHY or out["sword"] < D_SWORD: raise SystemExit("STOP the oak is %s from the Leshy, %s from the Sword (HQ >= 40)" % (out["leshy"], out["sword"]))
    if out["bonfire"] < D_BONFIRE: raise SystemExit("STOP the oak is %s from a bonfire pad (HQ >= 50)" % out["bonfire"])
    if out["trail"] - TRAIL_KEEP < D_TRAIL: raise SystemExit("STOP the oak is %s from a trail (HQ >= 30 from it and its slopes)" % out["trail"])
    if out["wet"]: raise SystemExit("STOP water in the place of the oak")
    if out["slope"] > SLOPE: raise SystemExit("STOP the slope under the oak %s (HQ <= 1:3)" % out["slope"])
    if w[0] > WORK: raise SystemExit("STOP the work under the trunk and the threshold %d (HQ <= 3)" % w[0])
    k = int(np.argmin(np.hypot(all_tr[:, 0] - cx, all_tr[:, 1] - cz))); out["trail_cell"] = [int(all_tr[k, 0]), int(all_tr[k, 1])]
    to = (all_tr[k, 0] - cx, all_tr[k, 1] - cz)
    out["entry_vs_trail_deg"] = round(math.degrees(math.acos(-(to[0] + to[1]) / math.hypot(*to) / math.sqrt(2))), 1)
    if out["entry_vs_trail_deg"] < 90: raise SystemExit("STOP the north-west way in faces the nearest trail")
    return out


def height_table(G, eyes, cx, cz, L):
    import hollow_oak_view as V
    ig = rect_of(cx, cz)                          # the oak's own place: its blocks are the oak (rays reaching them have reached it)
    return {H: round(float(V.blocked(G, eyes, (cx + 0.5, L + H + 0.5, cz + 0.5), ignore=ig).mean()), 4) for H in range(16, H_MAX + 1)}


def way_of_pendants(cx, cz, L, start):
    """A* over standing places on the natural ground (the saved world before the step), jumps allowed: from the trail cell to the west
    end of the corridor of the way in; water and leaves are not ground, the trunk to be is a wall"""
    import worldblocks
    ce = (cx + CORRIDOR_END[0], cz + CORRIDOR_END[1])
    bx = (min(start[0], ce[0]) - 24, min(start[1], ce[1]) - 24, max(start[0], ce[0]) + 24, max(start[1], ce[1]) + 24)
    W = worldblocks.World(bx[0], bx[1], bx[2], bx[3], L - 30, L + 40)
    go = no_water(W, lambda x, y, z: y > L - 4 and math.hypot(x - cx, z - cz) <= R_RAG + 1)
    a = (start[0], start[1], feet(go, start[0], start[1], L - 30, L + 30))
    seg = path(go, a, (ce[0], ce[1], None), bx, jumps=True)
    return [[int(p[0] - 0.5), int(p[1] - 0.5), p[2]] for p in seg], W


KINDS = ["key", "bell", "ring", "spoon", "beads"]
TRUNKS = ("minecraft:oak_log", "minecraft:birch_log", "minecraft:dark_oak_log")
SOFT = ("minecraft:air", "minecraft:short_grass", "minecraft:fern", "minecraft:leaf_litter", "minecraft:tall_grass", "minecraft:bush",
        "minecraft:firefly_bush", "minecraft:large_fern", "minecraft:dandelion", "minecraft:poppy", "minecraft:wildflowers")


def pendants(way, W, G, eyes_all, cx, cz, L):
    """the signs along the way: the first 15..25 off the trail and seen from a trail cell, then greedily the farthest cell of the way
    within 12 of the last; the last one over the way in. Each hangs from a bough (dark oak fence out of the trunk of a vanilla tree by
    the way, a chain under it, the display under the chain) or, with no tree within 4, from a stake of our own"""
    import hollow_oak_view as V
    all_tr, _ = trails_all()
    def tdist(c): return float(np.hypot(all_tr[:, 0] - c[0], all_tr[:, 1] - c[1]).min())
    logs = {}
    for (x, z) in {(c[0], c[1]) for c in way}:
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                if (x + dx, z + dz) in logs: continue
                ys = [y for y in range(L - 25, L + 25) if (W.get(x + dx, y, z + dz) or "").split("[")[0] in TRUNKS]
                if ys: logs[(x + dx, z + dz)] = ys
    def soft(x, y, z): return (W.get(x, y, z) or "minecraft:air").split("[")[0] in SOFT
    def ground(x, z):
        for y in range(L + 30, L - 30, -1):
            s = W.get(x, y, z)
            if s and not soft(x, y, z) and "leaves" not in s and "_log" not in s: return y
        return None
    rect = rect_of(cx, cz)
    def hang(c, used):
        """the best bough for the way cell c: a run of 1..3 dark oak fences out of a trunk within 6 toward c, the end within 3 of c,
        free under the end; (dist, tree, end, dir, ground under the end, run length) or None"""
        best = None
        for (tx, tz), ys in logs.items():
            d = math.hypot(tx - c[0], tz - c[1])
            if d > 6 or (tx, tz) in used: continue
            if rect[0] - SEAM <= tx <= rect[2] + SEAM and rect[1] - SEAM <= tz <= rect[3] + SEAM: continue     # trees of the place go
            for (ox, oz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for n in (1, 2, 3):
                    ex, ez = tx + ox * n, tz + oz * n
                    de = math.hypot(ex - c[0], ez - c[1])
                    if de > 3.5: continue
                    ge = ground(ex, ez)
                    if ge is None: continue
                    for yb in (ge + 4, ge + 5, ge + 3):
                        if not (min(ys) <= yb <= max(ys)): continue
                        if any(ground(tx + ox * i, tz + oz * i) is None or ground(tx + ox * i, tz + oz * i) >= yb - 1 for i in range(1, n + 1)): continue
                        run_ok = all(soft(tx + ox * i, yb, tz + oz * i) or "leaves" in (W.get(tx + ox * i, yb, tz + oz * i) or "") for i in range(1, n + 1))
                        under = all(soft(ex, y, ez) or "leaves" in (W.get(ex, y, ez) or "") for y in range(ge + 1, yb))
                        if not (run_ok and under): continue
                        cand = (round(de + 0.3 * n, 2), (tx, tz), (ex, yb, ez), (ox, oz), ge, n)
                        if best is None or cand < best: best = cand
                        break
        return best
    def point(c, h):
        if h: return (h[2][0] + 0.5, ground(h[2][0], h[2][2]) + 2.45, h[2][2] + 0.5)
        return (c[0] + 0.5, ground(c[0], c[1]) + 2.45, c[1] + 0.5)
    Lw = [0.0]
    for a, b in zip(way, way[1:]): Lw.append(Lw[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    used = set(); out = []
    def add(k, h, pt, extra):
        c = way[k]
        d = dict(k=k, way=[c[0], c[1]], x=pt[0], y=pt[1], z=pt[2], kind=KINDS[len(out) % len(KINDS)], **extra)
        if h:
            used.add(h[1]); d.update(tree=list(h[1]), bough=list(h[2]), out=list(h[3]), run=h[5])
        else:
            # our own stake beside the way (not on it), the crossbar over the way cell 4 over the higher ground, a chain under it (3 over
            # the ground: above the head), the display under the chain at ground + 2.45
            gy = ground(c[0], c[1]); ways = {(q[0], q[1]) for q in way}; best = None
            for (ox, oz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px_, pz_ = c[0] + ox, c[1] + oz
                gp = ground(px_, pz_)
                if gp is None or (px_, pz_) in ways or abs(gp - gy) > 1: continue
                if not all(soft(px_, y, pz_) or "leaves" in (W.get(px_, y, pz_) or "") for y in range(gp + 1, max([gp, gy] + [g for g in (ground(q[0], q[1]) for q in way[max(0, k - 1):k + 2]) if g is not None]) + 5)): continue
                k_ = (abs(gp - gy), (px_, pz_))
                if best is None or k_ < best: best = k_ + (gp,)
            if best is None: raise SystemExit("STOP no place for a stake by the way cell %s" % (c,))
            gn = [ground(q[0], q[1]) for q in way[max(0, k - 1):k + 2]]      # a step up under the chain needs head room for the jump
            top_ = max([best[2], gy] + [g for g in gn if g is not None]) + 4
            d.update(stake=[best[1][0], best[2], best[1][1]], bar=[c[0], top_, c[1]], y=top_ - 1.55)
        out.append(d)
    first = None
    for k, c in enumerate(way):
        td = tdist(c)
        if not FIRST[0] <= td <= FIRST[1]: continue
        h = hang(c, used); pt = point(c, h)
        pe = V.near(eyes_all, pt[0], pt[2], 40)
        seen = int((~V.blocked(G, pe, pt, skip_end=0.3)).sum()) if len(pe) else 0
        if seen: first = (k, h, pt, seen, td); break
    if first is None: raise SystemExit("STOP no cell of the way 15..25 off the trail from which a pendant is seen from the trail")
    add(first[0], first[1], first[2], dict(seen_from=first[3], trail_dist=round(first[4], 1)))
    end = (cx + THRESH[0][0], cz + THRESH[0][1])       # the last pendant hangs over the first trodden cell
    while math.hypot(out[-1]["x"] - end[0] - 0.5, out[-1]["z"] - end[1] - 0.5) > GAP:
        k = out[-1]["k"]
        px, pz = out[-1]["x"], out[-1]["z"]
        cand = None
        left = math.hypot(px - end[0] - 0.5, pz - end[1] - 0.5)
        for j in range(len(way) - 1, k, -1):           # the farthest cell of the way whose pendant is within 12 of the last one
            h = hang(way[j], used); pt = point(way[j], h)
            if math.hypot(pt[0] - px, pt[2] - pz) > GAP: continue
            # the last but one: no farther than half the way left (the last one over the way in is then within 12 too)
            if left <= 2 * GAP and math.hypot(pt[0] - end[0] - 0.5, pt[2] - end[1] - 0.5) < left / 2 - 1: continue
            cand = (j, h, pt); break
        if cand is None: raise SystemExit("STOP no pendant within 12 after the way cell %d" % k)
        add(cand[0], cand[1], cand[2], {})
    # the last: over the way in (a bough out of the trunk over the first trodden cell, the display above the head)
    tx, tz = cx + THRESH[0][0], cz + THRESH[0][1]
    out.append(dict(k=len(way) - 1, way=[tx, tz], x=tx + 1.0, y=L + 4.35, z=tz + 0.5, kind=KINDS[len(out) % len(KINDS)], entry=True,
                    bough=[tx, L + 5, tz], out=[-1, 0]))       # a fence out of the trunk over the low vault of the way in
    gaps = [math.hypot(a["x"] - b["x"], a["z"] - b["z"]) for a, b in zip(out, out[1:])]
    if not SIGNS[0] <= len(out) <= SIGNS[1]: raise SystemExit("STOP %d pendants on the way (%.0f long), HQ 6..10" % (len(out), Lw[-1]))
    return out, gaps, Lw[-1]


def search(scan_path=None):
    import hollow_oak_view as V
    cx, cz = AXIS
    bx = (cx - 140, cz - 140, cx + 140, cz + 140)
    gr = scan_box(bx, scan_path or os.path.join(OUT, "hollow_oak_search.bin"))
    r = rules(gr, cx, cz); L = r["L"]
    eyes_all = V.trail_eyes(); eyes = V.near(eyes_all, cx, cz)
    G = V.grid((cx - V.RADIUS - 8, cz - V.RADIUS - 8, cx + V.RADIUS + 8, cz + V.RADIUS + 8), L - 40, L + 80)
    tab = height_table(G, eyes, cx, cz, L)
    ok = [H for H, f in tab.items() if f >= NEED]
    if not ok: raise SystemExit("STOP no height of the trunk hides it from the trails (%s)" % tab)
    H = max(ok)
    if H < H_MIN: print("hollow oak: the highest hidden trunk is %d over the ground (HQ 24..34): lower, the view comes first" % H)
    way, W = way_of_pendants(cx, cz, L, r["trail_cell"])
    pend, gaps, wl = pendants(way, W, G, eyes_all, cx, cz, L)
    out = dict(axis=[cx, cz], L=L, H=H, top=L + H, table={str(k): v for k, v in tab.items()}, eyes=int(len(eyes)), rules=r,
               way=way, way_len=round(wl, 1), pendants=pend, gaps=[round(g, 1) for g in gaps], key=frame_key())
    json.dump(out, open(SPOT, "w"), indent=1)
    print("hollow oak search: axis %s L %d work %s slope %s trail %s leshy %s sword %s bonfire %s; H %d (%.1f %% of %d rays blocked); way %.0f, %d pendants, gaps %s; the first %.1f off the trail, seen from %d trail cells"
          % (out["axis"], L, r["work"], r["slope"], r["trail"], r["leshy"], r["sword"], r["bonfire"], H, 100 * tab[H], len(eyes), wl, len(pend),
             out["gaps"], pend[0]["trail_dist"], pend[0]["seen_from"]))
    return out
