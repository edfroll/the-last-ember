"""T-036: the plan of the places of the band of One-Hand (tools/build/bands_step.sh): the three camps (Л1..Л3), the five traces of
plunder (С1..С4) and the Mill of One-Hand. Everything is computed from the ground before the step (the first scan <site>_pre.bin of
each box, kept in bands_before_<site>.npz keyed by the frame's inputs), the same on every run.

Search (HQ T-036, 1): within 40 of the card's point the least work of the ground under the template's pad (cut/fill <= 3, slopes 1:1 in
the place + its seam (the margin of r1_plots.txt)), dry (no water in the box + seam), the slope under the template not steeper than 1:2
(except Л3), not nearer than 40 to the bonfire pads and to the places of other locations, not on the trails of T-022 and their slopes
(+-3). Л1: 15..25 from the nearest trail; С1/С3/С4: the template's edge 2..5 from the trail's edge; С4: the cell nearest the fork.
Stop conditions raise SystemExit("STOP ...")."""
import hashlib, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scanio import Scan, NONE

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/r1")
R_SEARCH = 40
TRAIL_HALF = 1.5            # a trail of T-022 is 3 wide round its centre line
TRAIL_KEEP = TRAIL_HALF + 3  # the trail and its slopes (+-3) are not touched
GAP = 40                    # to the bonfire pads and to the places of other locations
WORK = 3                    # cut / fill under the pad (the search)
HERE_WORK = 12              # the places HQ fixed on the card's point (camp_1, camp_3, trace_2 "площадка срезкой"): the cut reported
# site: (template, card x, card z, width (x when not turned), depth, margin, mode)
#   mode: "here" - on the card's point when it passes the rules, else the search; "search" - the search of HQ T-036, 1
#   the seam is 6 for all (HQ T-036, 1: "откосы 1:1 внутри места + шов 6"); the traces at a trail (С1, С3, С4) have no pad: they lie on
#   the ground as it is (the work is 0, the roughness under them <= WORK from its best level), so neither the trail nor its slopes move
SITES = {
    "camp_1": ("L2", -60, -310, 18, 16, 6, "here"),
    "camp_2": ("L1", -230, 200, 14, 12, 6, "search"),
    "camp_3": ("L3", 300, 60, 12, 10, 6, "here"),
    "trace_1": ("C1", 80, 290, 8, 6, 6, "search"),
    "trace_2": ("C2", -20, -400, 20, 16, 6, "here"),
    "trace_3": ("C3", -300, -130, 10, 8, 6, "search"),
    "trace_4": ("C4", 170, -170, 6, 6, 6, "search"),
    "trace_5": ("C1", 210, -220, 8, 6, 6, "search"),
}
TRAIL_OF = {"camp_2": "R>5", "trace_1": "R>2", "trace_3": "R>6", "trace_4": "R>4", "trace_5": "R>4"}
FORK = (222, -167)          # where the trails R>4 and 4>7 part (the first common cell of their centre lines), see fork()
MILL_C = (-260, -320); MILL_RECT = (-280, -338, -240, -302); MILL_M = 16


def frame_key():
    return hashlib.sha1(open(os.path.join(OUT, "terrain.bin"), "rb").read() + open(os.path.join(OUT, "base.bin"), "rb").read()).hexdigest()


def site_box(sid):
    if sid == "mill":
        x1, z1, x2, z2 = MILL_RECT; m = MILL_M + 10
        return (x1 - m, z1 - m, x2 + m, z2 + m)
    t, cx, cz, w, d, m, mode = SITES[sid]
    r = max(w, d) // 2 + m + 10 + R_SEARCH
    return (cx - r, cz - r, cx + r, cz + r)


def grids(sid):
    box = site_box(sid)
    x1, z1, x2, z2 = box; X, Z = np.meshgrid(np.arange(x1, x2 + 1), np.arange(z1, z2 + 1))
    pre_path = os.path.join(OUT, "%s_pre.bin" % sid)
    if not os.path.exists(pre_path): raise SystemExit("no %s: tools/terrain.sh scan %d %d %d %d %s" % ((pre_path,) + box + (pre_path,)))
    pre = Scan(pre_path)
    def grid(a): return a[z1 - pre.z0:z2 - pre.z0 + 1, x1 - pre.x0:x2 - pre.x0 + 1].astype(np.int32)
    gr = dict(id=sid, X=X, Z=Z, x1=x1, z1=z1, x2=x2, z2=z2, live=grid(pre.ground), top=grid(pre.top), lwater=grid(pre.water), flags=grid(pre.flags))
    cp = os.path.join(OUT, "bands_before_%s.npz" % sid); key = frame_key()
    if os.path.exists(cp) and str(np.load(cp)["key"]) == key:
        d = np.load(cp); gr["before"] = d["before"].astype(np.int32); gr["bwat"] = d["water"].astype(np.int32); gr["btop"] = d["top"].astype(np.int32)
        gr["bflags"] = d["flags"].astype(np.int32)
    else:
        gr["before"] = gr["live"].copy(); gr["bwat"] = gr["lwater"].copy(); gr["btop"] = gr["top"].copy(); gr["bflags"] = gr["flags"].copy()
        np.savez_compressed(cp, before=gr["before"], water=gr["bwat"], top=gr["btop"], flags=gr["bflags"], key=key)
    return gr


def ix(gr, x, z): return z - gr["z1"], x - gr["x1"]


def rect_dist(r, X, Z):
    dx = np.maximum(np.maximum(r[0] - X, X - r[2]), 0); dz = np.maximum(np.maximum(r[1] - Z, Z - r[3]), 0); return np.hypot(dx, dz)


def trails():
    d = json.load(open(os.path.join(OUT, "r1.json")))
    out = {}
    for t in d["trails"]:
        n = "%s>%s" % (t["a"], t["b"])
        if t["cells"]: out[n] = np.array(t["cells"], np.int32)
    return out, d["bonfires"]


def plots():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import r1
    return r1.read_plots()


def other_places(own):
    """the places of other locations as rects (x1, z1, x2, z2) (the plots of r1_plots.txt except the band's own, and the Grotto, which
    stands off its plot: T-034)"""
    out = []
    for p in plots():
        if p["id"] in own or p["id"].startswith(("camp_", "trace_")) or p["id"] == "mill": continue
        if p["kind"] == "rect": out.append((p["id"], (p["cx"] - p["w"] / 2, p["cz"] - p["d"] / 2, p["cx"] + p["w"] / 2, p["cz"] + p["d"] / 2)))
        else: out.append((p["id"], ("c", p["cx"], p["cz"], p["r"])))
    gp = os.path.join(OUT, "grotto.json")
    if os.path.exists(gp):
        g = json.load(open(gp))
        if "grotto" in g: out.append(("grotto_cave", tuple(g["grotto"]) if len(g["grotto"]) == 4 else None))
    return [o for o in out if o[1] is not None]


def dist_rect_place(r, pl):
    """the distance between the rect r (x1 z1 x2 z2) and a place (rect or ('c', cx, cz, r))"""
    if pl[0] == "c":
        _, cx, cz, rr = pl
        dx = max(r[0] - cx, cx - r[2], 0); dz = max(r[1] - cz, cz - r[3], 0); return max(math.hypot(dx, dz) - rr, 0)
    dx = max(pl[0] - r[2], r[0] - pl[2], 0); dz = max(pl[1] - r[3], r[1] - pl[3], 0); return math.hypot(dx, dz)


def fork():
    """the first cell the trails R>4 and 4>7 share (going from the Refuge): where they part"""
    tr, _ = trails()
    a = [tuple(c) for c in tr["R>4"]]; b = set(tuple(c) for c in tr["4>7"])
    for c in a:
        if c in b: return c
    raise SystemExit("STOP no fork of R>4 and 4>7")


def pad(gr, rect, margin, lim=WORK, kmax=1.0, keep=None):
    """the pad on the rect (x1 z1 x2 z2) at the level of least work (max |g - L|, then the sum); the slopes round it inside the seam,
    1:1 or, on the places HQ fixed on the card's point ("на месте", the pad by a cut), as steep as k:1 (k <= kmax, the least that closes
    inside the seam; steeper than 1:1 is faced with stone by the build); returns (L, (max, sum), T, seam mask, ok-at-the-seam's-edge, k)"""
    X, Z = gr["X"], gr["Z"]; bf = gr["before"]
    inr = (X >= rect[0]) & (X <= rect[2]) & (Z >= rect[1]) & (Z <= rect[3])
    g = bf[inr]; best = None
    for L in range(int(g.min()), int(g.max()) + 1):
        dd = np.abs(g - L); c = (int(dd.max()), int(dd.sum()), L)
        if best is None or c < best: best = c
    L = best[2]
    d = rect_dist(rect, X, Z)
    seam = d <= margin
    if keep is not None: seam &= ~keep          # the trails and their slopes are not touched: the pad's slopes close before them
    out = ~seam
    nb_out = np.zeros(out.shape, bool)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            nb_out |= np.roll(np.roll(out, a, 0), b, 1)
    band = seam & nb_out & ~inr
    for k in (1.0, 1.5, 2.0, 3.0, 4.0, 6.0):
        if k > kmax: k = kmax; break
        T = np.where(inr, L, np.clip(bf, np.floor(L - k * d).astype(np.int32), np.ceil(L + k * d).astype(np.int32)))
        T = np.where(seam, T, bf).astype(np.int32)
        edge_ok = not band.any() or int(np.abs(T - bf)[band].max()) <= 1
        if edge_ok: break
    return L, best[:2], T, seam, edge_ok, k


def slope_under(gr, rect):
    """the gradient of the least-squares plane of the ground under the rect (blocks per block)"""
    X, Z = gr["X"], gr["Z"]; inr = (X >= rect[0]) & (X <= rect[2]) & (Z >= rect[1]) & (Z <= rect[3])
    A = np.c_[X[inr], Z[inr], np.ones(int(inr.sum()))]; c, *_ = np.linalg.lstsq(A, gr["before"][inr].astype(float), rcond=None)
    return math.hypot(c[0], c[1])


def wet(gr, rect, margin):
    X, Z = gr["X"], gr["Z"]; m = rect_dist(rect, X, Z) <= margin
    w = gr["bwat"]
    return int(((w != NONE) & (w >= gr["before"]) & m).sum())


def trail_dist(tr_cells, rect):
    """the distance from the rect to the nearest trail centre cell"""
    c = tr_cells
    dx = np.maximum(np.maximum(rect[0] - c[:, 0], c[:, 0] - rect[2]), 0); dz = np.maximum(np.maximum(rect[1] - c[:, 1], c[:, 1] - rect[3]), 0)
    return float(np.hypot(dx, dz).min())


def touch_trail(all_tr, T, gr):
    """cells the step changes that lie on a trail or its slopes"""
    ch = np.argwhere(T != gr["before"])
    if not len(ch): return 0
    pts = np.c_[ch[:, 1] + gr["x1"], ch[:, 0] + gr["z1"]]
    n = 0
    for p in pts:
        if (np.hypot(all_tr[:, 0] - p[0], all_tr[:, 1] - p[1]) <= TRAIL_KEEP).any(): n += 1
    return n


AT_TRAIL = ("C1", "C3", "C4")


def l3_fit(gr, rect, facing, lim=WORK):
    """Л3, the rock shelter (12 x 10, the back 7 rows under the rock): the front 3 rows (the porch) take a pad (work <= 3), the ground
    over the deepest 3 rows stands >= L + 6 (the slope of 6 the card asks; the shelter is cut into it). facing: the open side (N E S W).
    Returns (L, work, min rise over the back, back mask) or None"""
    X, Z = gr["X"], gr["Z"]; bf = gr["before"]
    x1, z1, x2, z2 = rect
    inr = (X >= x1) & (X <= x2) & (Z >= z1) & (Z <= z2)
    depth = {"N": Z - z1, "S": z2 - Z, "W": X - x1, "E": x2 - X}[facing]      # 0 at the open side
    porch = inr & (depth <= 2); back = inr & (depth >= 3)
    g = bf[porch]; best = None
    for L in range(int(g.min()), int(g.max()) + 1):
        dd = np.abs(g - L); c = (int(dd.max()), int(dd.sum()), L)
        if best is None or c < best: best = c
    if best[0] > lim: return None
    L = best[2]
    deep = inr & (depth >= 7)
    rise = int(bf[deep].min()) - L          # the slope over the shelter's back (HQ: >= 6)
    if rise < 6: return None
    return L, best[:2], rise, back, porch


def site_plan(sid):
    """the place of a camp or a trace: rect, turn (or the facing of Л3), pad level, the terrain T, the facts for the report"""
    t, cx, cz, w, d, m, mode = SITES[sid]
    gr = grids(sid)
    X, Z = gr["X"], gr["Z"]; bf = gr["before"]
    tr, bon = trails(); all_tr = np.concatenate(list(tr.values()))
    pads = [(b[2], b[4]) for b in bon]
    others = other_places({sid})
    fk = fork() if t == "C4" else None
    own_tr = tr.get(TRAIL_OF.get(sid, ""), all_tr)
    KEEP = np.zeros(X.shape, bool)              # the trails of T-022 and their slopes (+-3)
    for (a, b_) in all_tr:
        if gr["x1"] - 6 <= a <= gr["x2"] + 6 and gr["z1"] - 6 <= b_ <= gr["z2"] + 6: KEEP |= np.hypot(X - a, Z - b_) <= TRAIL_KEEP
    def check(rect, facing=None, here=False):
        why = []; k = 1.0
        if rect[0] - m < gr["x1"] or rect[1] - m < gr["z1"] or rect[2] + m > gr["x2"] or rect[3] + m > gr["z2"]: return dict(why=["box"])
        dd = rect_dist(rect, X, Z)
        if t in AT_TRAIL:                    # on the ground as it is
            inr = dd <= 0; g = bf[inr]
            L = int(np.median(g)); work = (int(np.abs(g - L).max()), int(np.abs(g - L).sum()))
            if work[0] > WORK: why.append("rough %d" % work[0])
            T = bf.copy(); seam = dd <= m; rise = None; back = None
        elif t == "L3":
            f = l3_fit(gr, rect, facing, HERE_WORK if here else WORK)
            if f is None: return dict(why=["no slope"])
            L, work, rise, back, porch = f
            seam = dd <= m
            # the porch on L; outside the rect only fill slopes 1:1 (the hill over and beside the shelter stays), the back as it is
            T = np.where(porch, L, np.where(back, bf, np.maximum(bf, np.floor(L - dd).astype(np.int32))))
            T = np.where(seam, T, bf).astype(np.int32)
        else:
            L, work, T, seam, _, k = pad(gr, rect, m, kmax=(4.0 if here else 1.0), keep=KEEP); rise = None; back = None
            if work[0] > (HERE_WORK if here else WORK): why.append("work %d" % work[0])
        band = (dd > m - 1) & (dd <= m)
        if band.any() and int(np.abs(T - bf)[band].max()) > 1: why.append("slopes leave the seam")
        if wet(gr, rect, m): why.append("water")
        sl = slope_under(gr, rect)
        if t != "L3" and sl > 0.5 and not here: why.append("slope %.2f" % sl)
        bdist = min(dist_rect_place(rect, (px - 7, pz - 7, px + 7, pz + 7)) for (px, pz) in pads)
        if bdist < GAP and not here: why.append("bonfire %.0f" % bdist)
        od = min((dist_rect_place(rect, p[1]), p[0]) for p in others)
        if od[0] < GAP and not here: why.append("place %s %.0f" % (od[1], od[0]))
        tdo = trail_dist(own_tr, rect) - TRAIL_HALF
        if t == "L1" and not (15 <= tdo <= 25): why.append("trail %.1f" % tdo)
        if t in AT_TRAIL and not (2 <= tdo <= 5): why.append("trail %.1f" % tdo)
        if trail_dist(all_tr, rect) - TRAIL_HALF < (2 if t in AT_TRAIL else TRAIL_KEEP - TRAIL_HALF): why.append("on a trail")
        if (T != bf).any() and touch_trail(all_tr, T, gr): why.append("slopes on a trail")
        return dict(L=L, work=work, T=T, seam=seam, why=why, bonfire=round(bdist, 1), place=[od[1], round(od[0], 1)],
                    trail=round(trail_dist(all_tr, rect) - TRAIL_HALF, 1), rise=rise, back=back, slope=round(sl, 2), k=k)
    facings = ("N", "E", "S", "W") if t == "L3" else (None,)
    def rect_at(x, z, turn):
        ww, dd_ = (w, d) if turn == 0 else (d, w)
        x0, z0 = x - ww // 2, z - dd_ // 2
        return (x0, z0, x0 + ww - 1, z0 + dd_ - 1)
    def turns(fc):
        if t == "L3": return (0,) if fc in ("N", "S") else (1,)     # the 12 runs along the open side
        return (0, 1)
    res = None; tried_here = []
    if mode == "here":
        for fc in facings:
            for turn in turns(fc):
                rect = rect_at(cx, cz, turn); c = check(rect, fc, here=True); tried_here.append(c["why"])
                if not c["why"] and (res is None or tuple(c["work"]) < tuple(res[1]["work"])): res = (rect, c, turn, fc, 0.0)
    fails = {}
    if res is None:
        best = None
        for dz_ in range(-R_SEARCH, R_SEARCH + 1):
            for dx_ in range(-R_SEARCH, R_SEARCH + 1):
                if dx_ * dx_ + dz_ * dz_ > R_SEARCH * R_SEARCH: continue
                for fc in facings:
                    for turn in turns(fc):
                        rect = rect_at(cx + dx_, cz + dz_, turn)
                        if rect[0] - m < gr["x1"] or rect[1] - m < gr["z1"] or rect[2] + m > gr["x2"] or rect[3] + m > gr["z2"]: continue
                        i1, j1 = ix(gr, rect[0], rect[1]); i2, j2 = ix(gr, rect[2], rect[3])
                        g = bf[i1:i2 + 1, j1:j2 + 1]
                        if t != "L3" and int(g.max()) - int(g.min()) > 2 * WORK: continue
                        tdo = trail_dist(own_tr, rect) - TRAIL_HALF
                        if t == "L1" and not (15 <= tdo <= 25): continue
                        if t in AT_TRAIL and not (2 <= tdo <= 5): continue
                        c = check(rect, fc)
                        if c["why"]:
                            for y_ in c["why"]: fails[y_.split(" ")[0]] = fails.get(y_.split(" ")[0], 0) + 1
                            continue
                        rcx, rcz = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
                        dist = round(math.hypot(dx_, dz_), 1)
                        key = (round(math.hypot(rcx - fk[0], rcz - fk[1]), 1), c["work"][1], dist) if fk else \
                            (dist, c["work"][1]) if t == "L3" else (c["work"][1], c["work"][0], dist)     # Л3: the nearest shelter that fits
                        if best is None or key < best[0]: best = (key, rect, c, turn, fc, dist)
        if best is None:
            raise SystemExit("STOP %s: no place within %d of (%d, %d)%s; the search failed on %s" % (sid, R_SEARCH, cx, cz, (" (on its point: %s)" % tried_here) if tried_here else "", fails))
        res = best[1:]
    rect, c, turn, fc, dist = res
    ow = trail_dist(own_tr, rect) - TRAIL_HALF
    return dict(id=sid, tpl=t, rect=list(rect), turn=turn, facing=fc, L=c["L"], work=list(c["work"]), T=c["T"], seam=c["seam"], margin=m,
                gr=gr, card=[cx, cz], moved=round(math.hypot((rect[0] + rect[2]) / 2 - cx, (rect[1] + rect[3]) / 2 - cz), 1),
                here=bool(mode == "here" and not tried_here[-1:] == [None] and dist == 0.0), why_here=tried_here,
                trail_own=round(ow, 1), trail_any=c["trail"], trail_name=TRAIL_OF.get(sid, "-"), bonfire=c["bonfire"], place=c["place"],
                slope=c["slope"], rise=c["rise"], back=c["back"], k=c["k"], fork=list(fk) if fk else None,
                fork_dist=round(math.hypot((rect[0] + rect[2]) / 2 - fk[0], (rect[1] + rect[3]) / 2 - fk[1]), 1) if fk else None)


# ======================================================================== the Mill of One-Hand (HQ T-036, 4)
# The seed has neither a ravine nor a stream at the mill's place: a slope 112..132 to the south and a hollow 102..106 with steep sides
# at (-266..-254, -311..-303) (a pit). The ravine is made by the step: it runs east -> west along the slope (centre line KNOTS), its
# head 8 under the slope at x -234, down into the hollow, through the ridge west of it to the low ground at x ~-275. The stream: still
# water in four pools stepping down 3 (P1..P4), the spring in the rock at the head, the falls over the lips started by the datapack
# (bands/gen/mill_falls, like the lodge's stream T-027), the last pool (the hollow) drains into a crack in its floor; the ravine below
# it is dry. The mill stands on the south bank of P3 (pad MILL_PAD), its north wall over the race; the wheel stands in the race by the
# wall (disc in the plane z WHEEL_Z), the dry gap behind it (z WHEEL_Z + 1) leads to a slot 1x2 in the foundation under the axle, the
# passage under the mill floor goes east down 8 stairs into the cellar (14 x 10, feet CELLAR_FEET) under the east bank; the secret room
# (8 x 8) lies under the mill west of the cellar behind the grain bin, its ladder goes up under the bin on the mill's floor.
KNOTS = [(-233, -311), (-248, -310), (-258, -308), (-266, -306), (-276, -304), (-284, -303)]
POOLS = [(-241, -245, 117), (-246, -248, 114), (-249, -258, 111), (-259, -266, 108)]    # (x from, x to (west), water level)
DRY_FROM = -267                     # the dry floor: the lip of P4 at 108, then down to the natural ground at the west end
SPRING_X = -240
MILL_RECT_B = (-258, -305, -249, -298)    # the mill's footprint (x1 z1 x2 z2), its floor (the pad) MILL_PAD
MILL_PAD = 114
WHEEL_Z = -307                      # the wheel's disc (the first south strip row), the gap behind it -306, the mill's north wall -305
WHEEL_X = -255                      # the hub (and the axle, the slot under it)
WHEEL_R = 3
CELLAR = (-245, -305, -232, -296)   # 14 x 10
SECRET = (-254, -302, -247, -295)   # 8 x 8; the shared wall x -246
CELLAR_FEET = 104
BIN_GAP = (-246, -299)              # the 1x2 opening in the shared wall behind the bin
LADDER = (-251, -302)               # the ladder column (secret room's north wall z -303), the hatch over it at y MILL_PAD
CRACK = (-263, None)                # the crack in P4 (z: the centre line)
CUT_MAX = 12


def edt(mask, val, X, Z):
    """the Euclidean distance to the nearest cell of mask and that cell's value (brute force: the masks are small)"""
    pts = np.argwhere(mask); best = np.full(X.shape, 1e9); v = np.zeros(X.shape, np.int32)
    for (i, j) in pts:
        d = np.hypot(X - X[i, j], Z - Z[i, j]); m = d < best; best[m] = d[m]; v[m] = val[i, j]
    return best, v


def zc_of(x):
    for (xa, za), (xb, zb) in zip(KNOTS, KNOTS[1:]):
        if xb <= x <= xa: return int(round(za + (zb - za) * (xa - x) / (xa - xb)))
    return KNOTS[0][1] if x > KNOTS[0][0] else KNOTS[-1][1]


def pool_of(x):
    for k, (a, b_, w) in enumerate(POOLS):
        if b_ <= x <= a: return k
    return None


def mill_plan():
    """the ravine, the stream, the mill, the wheel, the cellar and the secret room on the ground before the step; stop conditions"""
    gr = grids("mill")
    X, Z = gr["X"], gr["Z"]; bf = gr["before"]
    place = rect_dist(MILL_RECT, X, Z) <= 0
    seam = rect_dist(MILL_RECT, X, Z) <= MILL_M
    # the floor: x from the head to the west end, |z - zc| <= 3; the channel |dz| <= 1 (P4 |dz| <= 2)
    floor = {}; water = {}; chan_bed = {}
    S_prev = None; x_end = None
    for x in range(POOLS[0][0], KNOTS[-1][0] - 8, -1):
        zc = zc_of(x); k = pool_of(x)
        if k is not None:
            W = POOLS[k][2]
            S = W if S_prev is None else max(W, S_prev - 1)
        else:
            if x == DRY_FROM: S = 108                       # the lip that holds P4
            elif x >= -271: S = 108 - (DRY_FROM - x + 1) // 2
            else: S = S_prev - 1                             # 1:1 down to the natural ground at the west end
            nat = int(bf[ix(gr, x, zc)])
            if x <= -272 and nat <= S: x_end = x               # out of the ridge: the floor stands on the low ground, fill 1:1 west
        S_prev = S
        for dz in range(-3, 4):
            z = zc + dz
            wide = 2 if k == 3 else 1
            if k is not None and abs(dz) <= wide:
                W = POOLS[k][2]; water[(x, z)] = W; chan_bed[(x, z)] = W - 1; floor[(x, z)] = W - 1
            else: floor[(x, z)] = S
        if x_end is not None: break
    # a strip cell beside the water of the pool upstream (the channel's centre line shifts by a block between pools) holds that level
    for (x, z), W in list(water.items()):
        for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, z + c)
            if q in floor and q not in water and floor[q] < W: floor[q] = W
    # the terrain: the floor; outside it 1:1 to the ground (cut and fill), only inside the place + seam
    T = bf.copy()
    fl = np.full(X.shape, NONE, np.int32)
    for (x, z), v in floor.items(): fl[ix(gr, x, z)] = v
    fm = fl != NONE
    dist, Fn = edt(fm, fl, X, Z)
    T = np.where(fm, fl, np.clip(bf, Fn - np.ceil(dist).astype(np.int32), Fn + np.ceil(dist).astype(np.int32)))
    # the mill's pad (+1 round it at the pad's level on the south, west and east), then 1:1 again from the pad
    mx1, mz1, mx2, mz2 = MILL_RECT_B
    padm = (X >= mx1 - 1) & (X <= mx2 + 1) & (Z >= mz1) & (Z <= mz2 + 1) & ~fm
    T = np.where(padm, MILL_PAD, T)
    dp, _ = edt(padm, np.zeros(X.shape, np.int32), X, Z)
    near = (dp > 0) & (dp <= 6) & ~fm
    T = np.where(near, np.clip(T, MILL_PAD - np.ceil(dp).astype(np.int32), MILL_PAD + np.ceil(dp).astype(np.int32)), T)
    # the fresh path of coarse dirt from the mill's east side down to the race's strip at the wheel: flat at the pad then the strip
    path = [(mx2 + 1, z) for z in range(mz2, mz1 - 1, -1)] + [(mx2 + 1, mz1 - 1)]
    for (x, z) in path:
        if (x, z) not in floor: T[ix(gr, x, z)] = MILL_PAD
    path += [(x, WHEEL_Z + 1) for x in range(mx2, WHEEL_X, -1)]
    # narrow holes of the slope (1..2 wide pits of the seed) inside the place are filled to their rim - 1
    for _ in range(6):
        nb = np.minimum.reduce([np.roll(T, 1, 0), np.roll(T, -1, 0), np.roll(T, 1, 1), np.roll(T, -1, 1)])
        T = np.where(place & ~fm & (T < nb - 2), nb - 1, T)
    T = np.where(seam, T, bf).astype(np.int32)
    # stop conditions (HQ T-036, 4): cut <= 12, everything inside the place + seam, the stream stays in the place
    cut = int((bf - T)[seam].max()); fill = int((T - bf)[seam].max())
    out_floor = [c for c in floor if not seam[ix(gr, *c)]]
    out_water = [c for c in water if not place[ix(gr, *c)]]
    band = seam & (rect_dist(MILL_RECT, X, Z) > MILL_M - 1)
    edge = int(np.abs(T - bf)[band].max()) if band.any() else 0
    # the cellar: earth over it >= 3 (the ground over every cell of the cellar, the secret room and their walls >= ceiling + 3)
    def rect_min(r, pad_=1):
        i1, j1 = ix(gr, r[0] - pad_, r[1] - pad_); i2, j2 = ix(gr, r[2] + pad_, r[3] + pad_); return int(T[i1:i2 + 1, j1:j2 + 1].min())
    ceil_ = CELLAR_FEET + 4
    earth = min(rect_min(CELLAR), rect_min(SECRET)) - ceil_
    why = []
    if cut > CUT_MAX: why.append("cut %d > %d" % (cut, CUT_MAX))
    if out_floor: why.append("the ravine leaves the place + seam: %s" % out_floor[:4])
    if out_water: why.append("the stream leaves the place: %s" % out_water[:4])
    if edge > 1: why.append("the slopes leave the seam (%d at its edge)" % edge)
    if earth < 3: why.append("earth over the cellar %d < 3" % earth)
    if x_end is None: why.append("the dry floor never meets the ground")
    # containment of every water cell: the 4 sides at its level are water, ground (T >= y) or the wheel's disc
    disc = wheel_cells()
    leaks = []
    for (x, z), W in water.items():
        for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, z + c)
            if q in water and water[q] == W: continue
            if q in water and water[q] < W and pool_of(q[0]) is not None and pool_of(q[0]) == pool_of(x) + 1: continue   # a fall
            if (q[0], W, q[1]) in disc: continue
            if int(T[ix(gr, *q)]) >= W: continue
            leaks.append((x, W, z, q))
    if leaks: why.append("water leaks %s" % leaks[:4])
    falls = []
    for (x, z), W in water.items():
        q = (x - 1, z)
        if q in water and water[q] < W: falls.append([[x, W, z], [x - 1, W, z]])
    zc_crack = zc_of(CRACK[0])
    depth = []
    for x in range(POOLS[0][0], POOLS[-1][1] - 1, -1):
        zc = zc_of(x); g_ = max(int(bf[ix(gr, x, zc + dz)]) for dz in (-6, 6)); depth.append(g_ - floor[(x, zc + 3)])
    return dict(gr=gr, T=T, floor=floor, water=water, bed=chan_bed, falls=falls, crack=[CRACK[0], water[(CRACK[0], zc_crack)], zc_crack],
                path=path, x_end=x_end, cut=cut, fill=fill, edge=edge, earth=earth, why=why, place=place, seam=seam, depth=[min(depth), max(depth)],
                spring=[SPRING_X, POOLS[0][2], zc_of(SPRING_X)])


def wheel_cells():
    """the wheel's disc: {(x, y, z): kind} kind hub | spoke | rim | paddle (the lowest row: holds the race's water)"""
    out = {}
    cy = MILL_PAD; r = WHEEL_R
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            y = cy + dy
            if y < POOLS[2][2]: continue
            d = math.hypot(dx, dy)
            if d > r + 0.35: continue
            if dx == 0 and dy == 0: k = "hub"
            elif d >= r - 0.6: k = "rim"
            elif dx == 0 or dy == 0: k = "spoke"
            else: continue
            if y == POOLS[2][2]: k = "paddle"
            out[(WHEEL_X + dx, y, WHEEL_Z)] = k
    return out
