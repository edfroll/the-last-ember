"""T-037: the plan of the three lairs of the R1 contracts (tools/build/contracts_step.sh):
  wolf   the burrow under the roots of a big oak at the edge of the forest east of the mill of Heather (inside `heather` + its seam),
         the bait at the mill door, the ritual circle before the door of the miller's house
  leshy  the glade of the Leshy among the poplars, 70..180 east / north-east of the centre of the Grove (a new place off r1_plots.txt:
         its cells in server/build/r1/leshy_place.json)
  womb   the still pool of the Womb in the Crooked Fens (inside `fens`), its bank reached from the boardwalk without jumps
The places are found by a search over the world (python3 tools/build/r1_contracts.py search, server stopped: it scans its own big boxes);
the result is frozen in tools/build/contracts_spots.json (committed) so the step and the generators do not depend on vanilla trees
outside the boxes. Stop conditions of HQ T-037 raise SystemExit("STOP ...")."""
import hashlib, json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scanio import Scan, NONE

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/r1")
SPOTS = os.path.join(ROOT, "tools/build/contracts_spots.json")
W_FENS = 134                                   # T-026: the water of the Fens
GROVE = (-420, 60)                             # the centre of the Grove (HQ T-037, 3)
LESHY_SIZE = 20; LESHY_SEAM = 8; LESHY_WORK = 3
POOL_K = 8                                     # the pool 8 x 8 (HQ: 7x7 .. 10x10), depth W-4
TRAIL_HALF = 1.5; TRAIL_KEEP = TRAIL_HALF + 3
WOLF_PATH_BOX = (58, -446)                     # T-037b: the wolf's box reaches the street of Heather (x1, z2) for the path to the mill


def frame_key():
    return hashlib.sha1(open(os.path.join(OUT, "terrain.bin"), "rb").read() + open(os.path.join(OUT, "base.bin"), "rb").read()).hexdigest()


def spots():
    return json.load(open(SPOTS))


def boxes():
    """the scan boxes of the step (each: the place's work + 10): name -> (x1, z1, x2, z2)"""
    s = spots(); out = {}
    w = s["wolf"]; out["wolf"] = (min(w["box"][0], WOLF_PATH_BOX[0]), w["box"][1], w["box"][2], max(w["box"][3], WOLF_PATH_BOX[1]))
    r = s["leshy"]["rect"]; m = LESHY_SEAM + 10
    t = s["leshy"]["trail_cell"]                    # the nearest cell of a trail of T-022: the trail of clues starts by it
    out["leshy"] = (min(r[0] - m, t[0] - 10), min(r[1] - m, t[1] - 10), max(r[2] + m, t[0] + 10), max(r[3] + m, t[1] + 10))
    out["womb"] = tuple(s["womb"]["box"])
    return out


def grids(name, box):
    """the box's ground now and before the step (the first scan; kept in contracts_before_<name>.npz keyed by the frame); X, Z"""
    x1, z1, x2, z2 = box; X, Z = np.meshgrid(np.arange(x1, x2 + 1), np.arange(z1, z2 + 1))
    pre_path = os.path.join(OUT, "%s_pre.bin" % name)
    if not os.path.exists(pre_path): raise SystemExit("no %s: tools/terrain.sh scan %d %d %d %d %s" % ((pre_path,) + tuple(box) + (pre_path,)))
    pre = Scan(pre_path)
    def grid(a): return a[z1 - pre.z0:z2 - pre.z0 + 1, x1 - pre.x0:x2 - pre.x0 + 1].astype(np.int32)
    gr = dict(name=name, X=X, Z=Z, x1=x1, z1=z1, x2=x2, z2=z2, live=grid(pre.ground), top=grid(pre.top), lwater=grid(pre.water), flags=grid(pre.flags))
    cp = os.path.join(OUT, "contracts_before_%s.npz" % name); key = frame_key()
    if os.path.exists(cp) and str(np.load(cp)["key"]) == key and np.load(cp)["before"].shape == X.shape:
        d = np.load(cp); gr["before"] = d["before"].astype(np.int32); gr["bwat"] = d["water"].astype(np.int32); gr["btop"] = d["top"].astype(np.int32)
        gr["bflags"] = d["flags"].astype(np.int32)
    else:
        gr["before"] = gr["live"].copy(); gr["bwat"] = gr["lwater"].copy(); gr["btop"] = gr["top"].copy(); gr["bflags"] = gr["flags"].copy()
        np.savez_compressed(cp, before=gr["before"], water=gr["bwat"], top=gr["btop"], flags=gr["bflags"], key=key)
    return gr


def ix(gr, x, z): return z - gr["z1"], x - gr["x1"]


def rect_dist(r, X, Z):
    dx = np.maximum(np.maximum(r[0] - X, X - r[2]), 0); dz = np.maximum(np.maximum(r[1] - Z, Z - r[3]), 0); return np.hypot(dx, dz)


def pad(gr, rect, margin, keep=None):
    """the glade on the rect at the level of least work (max |g - L|, then the sum); 1:1 slopes round it inside the seam"""
    X, Z = gr["X"], gr["Z"]; bf = gr["before"]
    inr = (X >= rect[0]) & (X <= rect[2]) & (Z >= rect[1]) & (Z <= rect[3])
    g = bf[inr]; best = None
    for L in range(int(g.min()), int(g.max()) + 1):
        dd = np.abs(g - L); c = (int(dd.max()), int(dd.sum()), L)
        if best is None or c < best: best = c
    L = best[2]; d = rect_dist(rect, X, Z); seam = d <= margin
    if keep is not None: seam &= ~keep
    T = np.where(inr, L, np.clip(bf, np.floor(L - d).astype(np.int32), np.ceil(L + d).astype(np.int32)))
    T = np.where(seam, T, bf).astype(np.int32)
    band = (d > margin - 1) & (d <= margin)
    edge_ok = not band.any() or int(np.abs(T - bf)[band].max()) <= 1
    return L, best[:2], T, seam, edge_ok


def slope_under(gr, rect):
    X, Z = gr["X"], gr["Z"]; inr = (X >= rect[0]) & (X <= rect[2]) & (Z >= rect[1]) & (Z <= rect[3])
    A = np.c_[X[inr], Z[inr], np.ones(int(inr.sum()))]; c, *_ = np.linalg.lstsq(A, gr["before"][inr].astype(float), rcond=None)
    return math.hypot(c[0], c[1])


# ======================================================================== the search (writes contracts_spots.json)
def scan_box(name, box):
    p = os.path.join(OUT, "contracts_search_%s.bin" % name)
    r = subprocess.run([os.path.join(ROOT, "tools/terrain.sh"), "scan"] + [str(v) for v in box] + [p], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stdout + r.stderr)
    s = Scan(p); x1, z1, x2, z2 = box
    X, Z = np.meshgrid(np.arange(x1, x2 + 1), np.arange(z1, z2 + 1))
    def grid(a): return a[z1 - s.z0:z2 - s.z0 + 1, x1 - s.x0:x2 - s.x0 + 1].astype(np.int32)
    return dict(X=X, Z=Z, x1=x1, z1=z1, x2=x2, z2=z2, before=grid(s.ground), bwat=grid(s.water), flags=grid(s.flags), top=grid(s.top))


def search_leshy():
    """HQ T-037, 3: a glade 20 x 20 among the poplars 70..180 from the centre of the Grove, east or north-east of it; off all places of
    r1_plots.txt and their seams (+ our seam 8), >= 40 from the bonfire pads, off the trails of T-022 and their slopes (+-3), dry, the
    slope of the ground under it <= 1:3, the work <= 3 (1:1 slopes in the seam 8). Of those: 35..60 from the nearest trail (hidden from
    it, the 5 clues fit in 120), least work."""
    import bands_plan as BP
    box = (GROVE[0] - 20, GROVE[1] - 200, GROVE[0] + 200, GROVE[1] + 30)
    gr = scan_box("leshy", box); X, Z = gr["X"], gr["Z"]
    tr, bon = BP.trails(); all_tr = np.concatenate(list(tr.values()))
    pads = [(b[2], b[4]) for b in bon]
    others = []
    for p in BP.plots():
        others.append((p["id"], (p["cx"] - p["w"] / 2, p["cz"] - p["d"] / 2, p["cx"] + p["w"] / 2, p["cz"] + p["d"] / 2) if p["kind"] == "rect" else ("c", p["cx"], p["cz"], p["r"]), p["m"]))
    KEEP = np.zeros(X.shape, bool)
    for (a, b) in all_tr:
        if gr["x1"] - 6 <= a <= gr["x2"] + 6 and gr["z1"] - 6 <= b <= gr["z2"] + 6: KEEP |= np.hypot(X - a, Z - b) <= TRAIL_KEEP
    M = LESHY_SEAM; h = LESHY_SIZE // 2; res = []; nall = 0
    for cz in range(gr["z1"] + M + 12, gr["z2"] - M - 12, 2):
        for cx in range(gr["x1"] + M + 12, gr["x2"] - M - 12, 2):
            d = math.hypot(cx - GROVE[0], cz - GROVE[1])
            if not 70 <= d <= 180: continue
            ang = math.degrees(math.atan2(-(cz - GROVE[1]), cx - GROVE[0]))      # 0 east, 90 north
            if not -22.5 <= ang <= 67.5: continue
            nall += 1
            rect = (cx - h, cz - h, cx + h - 1, cz + h - 1)
            od = min((BP.dist_rect_place(rect, p[1]) - p[2], p[0]) for p in others)
            if od[0] < M + 1: continue
            bd = min(BP.dist_rect_place(rect, (px - 7, pz - 7, px + 7, pz + 7)) for (px, pz) in pads)
            if bd < 40: continue
            td = BP.trail_dist(all_tr, rect) - TRAIL_HALF
            if td < TRAIL_KEEP - TRAIL_HALF + M: continue
            if BP.wet(gr, rect, M): continue
            sl = slope_under(gr, rect)
            if sl > 1 / 3: continue
            L, work, T, seam, ok = pad(gr, rect, M, keep=KEEP)
            if work[0] > LESHY_WORK or not ok: continue
            res.append(dict(rect=list(rect), L=L, work=list(work), slope=round(sl, 3), dist=round(d, 1), angle=round(ang, 1), place=[od[1], round(od[0], 1)],
                            bonfire=round(bd, 1), trail=round(td + TRAIL_HALF, 1)))
    ok = [r for r in res if 35 <= r["trail"] <= 60]
    if not ok: raise SystemExit("STOP no glade for the Leshy (%d places in the sector, %d pass the rules, none 35..60 from a trail)" % (nall, len(res)))
    ok.sort(key=lambda r: (r["work"][0], r["work"][1], r["rect"]))
    best = dict(ok[0]); best["candidates"] = len(res); best["sector"] = nall
    cx, cz = (best["rect"][0] + best["rect"][2]) / 2, (best["rect"][1] + best["rect"][3]) / 2
    k = int(np.argmin(np.hypot(all_tr[:, 0] - cx, all_tr[:, 1] - cz))); best["trail_cell"] = [int(all_tr[k, 0]), int(all_tr[k, 1])]
    return best


def search_womb():
    """HQ T-037, 4: a still pool 8 x 8 (depth W-4) inside the Fens: off the main channel (>= 6), the pools of the heads and their rings,
    the Grotto's channel (>= 8), the dark gap (>= 10), the hut zone + 8; its bank (W+1) reached from the boardwalk before its first gap
    (no jumps from bonfire 5): 3..6 from such a deck cell. Of those: the fewest trees in it, the most dry ground."""
    f = json.load(open(os.path.join(OUT, "fens.json"))); g = json.load(open(os.path.join(OUT, "grotto.json")))
    W = W_FENS; box = (-420, 260, -300, 360)
    gr = scan_box("womb", box)
    def at(a, x, z): return int(a[z - gr["z1"], x - gr["x1"]])
    deck = {tuple(c) for (a, b) in f["deck"] for c in (a, b)}
    first_gap = min(q["k"] for q in f["gaps"])
    reach = [tuple(c) for k, (a, b) in enumerate(f["deck"]) if k < first_gap - 1 for c in (a, b)]
    main = np.array(f["main"]); chan = np.array([c[:2] for c in g["chan"]])
    hx, hz = f["hut_centre"]; dk = f["dark"]; K = POOL_K; res = []
    for cz in range(gr["z1"] + 10, gr["z2"] - 10):
        for cx in range(gr["x1"] + 10, gr["x2"] - 10):
            x1, z1 = cx - K // 2, cz - K // 2; x2, z2 = x1 + K - 1, z1 + K - 1
            if any((x, z) in deck for x in range(x1 - 2, x2 + 3) for z in range(z1 - 2, z2 + 3)): continue
            md = float(np.max(np.abs(main - [cx, cz]), axis=1).min()) - K / 2
            if md < 6: continue
            if any(math.hypot(p["x"] - cx, p["z"] - cz) < p["r"] + 3 + K / 2 + 4 for p in f["pools"]): continue
            if math.hypot(cx - hx, cz - hz) < 24 + 8 + K / 2 + 2: continue
            if math.hypot(cx - dk["x"], cz - dk["z"]) < 10 + K / 2: continue
            if float(np.max(np.abs(chan - [cx, cz]), axis=1).min()) - K / 2 < 8: continue
            cells = [(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]
            gs = [at(gr["before"], x, z) for x, z in cells]
            if max(gs) > W + 3 or min(gs) < W - 4: continue
            ring = [(x, z) for x in range(x1 - 3, x2 + 4) for z in range(z1 - 3, z2 + 4) if not (x1 <= x <= x2 and z1 <= z <= z2)]
            if min(at(gr["before"], x, z) if at(gr["bwat"], x, z) == NONE else W for x, z in ring) < W - 4: continue   # the rim of the bowl
            dd = min(max(max(x1 - a, a - x2, 0), max(z1 - b, b - z2, 0)) for a, b in reach)
            if not 3 <= dd <= 6: continue
            trees = sum(1 for x, z in cells if at(gr["flags"], x, z) & 1)
            wetc = sum(1 for x, z in cells if at(gr["bwat"], x, z) != NONE)
            res.append((trees, wetc, dd, cx, cz, round(md, 1)))
    if not res: raise SystemExit("STOP no still pool for the Womb in the Fens: dig a side channel (HQ T-037, 4) - not done, ask HQ")
    res.sort()
    trees, wetc, dd, cx, cz, md = res[0]
    x1, z1 = cx - K // 2, cz - K // 2
    return dict(pool=[x1, z1, x1 + K - 1, z1 + K - 1], W=W, trees=trees, water_cells=wetc, deck_dist=dd, main_dist=md, candidates=len(res),
                box=[x1 - 30, z1 - 30, x1 + K + 29, z1 + K + 29])


def search_wolf():
    """HQ T-037, 2: the burrow 3 x 3 under a big oak at the edge of the forest east of the mill (inside heather + seam); the bait at the
    mill door, the ritual circle before the door of the miller's house; stop: the bait and the circle <= 32 from the lair, the circle
    <= 20 from the bait. Of the cells: the lair nearest to both (max of the two distances), flat ground under the mound (<= 1)."""
    import r1
    he = json.load(open(os.path.join(OUT, "heather.json")))
    mill = he["mill"]; mi = he["miller"]
    box = (mill["r"][0] - 14, mi["r"][1] - 16, 146, mill["r"][3] + 18)
    gr = scan_box("wolf", box)
    def at(a, x, z): return int(a[z - gr["z1"], x - gr["x1"]])
    plot = [p for p in r1.read_plots() if p["id"] == "heather"][0]
    def inplace(x, z): return float(r1.plot_dist(plot, np.array(x), np.array(z))) - plot["m"] <= -4
    md = mill["door"]; bait = (md[0] - 2, md[2])                       # the door faces west: the bait on the ground before it
    dd = mi["door"]; circle = (dd[0] - 4, dd[1])                         # the miller's door faces west: the circle 4 before it (r 3)
    if math.hypot(bait[0] - circle[0], bait[1] - circle[1]) > 20: raise SystemExit("STOP the circle is %.1f from the bait (HQ: <= 20)" % math.hypot(bait[0] - circle[0], bait[1] - circle[1]))
    busy = []
    for k in ("mill", "miller"): busy.append(he[k]["r"])
    for gd in he["gardens"].values(): busy.append(gd["r"])
    busy.append(he["pasture"]["r"])
    res = []
    for cz in range(gr["z1"] + 4, gr["z2"] - 4):
        for cx in range(mill["r"][2] + 8, gr["x2"] - 4):
            mound = [(x, z) for x in range(cx - 2, cx + 3) for z in range(cz - 2, cz + 3)]
            if not all(inplace(x, z) for x, z in mound): continue
            if any(r[0] - 4 <= x <= r[2] + 4 and r[1] - 4 <= z <= r[3] + 4 for r in busy for x, z in mound): continue
            gs = [at(gr["before"], x, z) for x, z in mound]
            if max(gs) - min(gs) > 1: continue
            if any(at(gr["bwat"], x, z) != NONE for x, z in mound): continue
            east = sum(1 for x in range(cx + 1, cx + 9) for z in range(cz - 4, cz + 5) if at(gr["flags"], x, z) & 3)
            if east < 12: continue                                       # the edge of the forest: leaves and trunks east of it
            west = sum(1 for x in range(cx - 8, cx - 2) for z in range(cz - 2, cz + 3) if at(gr["flags"], x, z) & 1)
            if west: continue                                            # the way in from the west is open
            db = math.hypot(cx - bait[0], cz - bait[1]); dc = math.hypot(cx - circle[0], cz - circle[1])
            if db > 30 or dc > 30: continue
            res.append((round(max(db, dc), 1), -east, cx, cz, round(db, 1), round(dc, 1)))
    if not res: raise SystemExit("STOP no place for the burrow: the bait and the circle within 32 of a lair at the forest edge east of the mill")
    res.sort(); m_, e_, cx, cz, db, dc = res[0]
    return dict(burrow=[cx - 1, cz - 1, cx + 1, cz + 1], bait=list(bait), circle=list(circle), lair_bait=db, lair_circle=dc, candidates=len(res),
                box=[min(bait[0], circle[0]) - 10, min(cz, circle[1]) - 22, max(cx + 14, 146), max(cz, bait[1]) + 22])


def search():
    out = dict(wolf=search_wolf(), leshy=search_leshy(), womb=search_womb(), key=frame_key())
    json.dump(out, open(SPOTS, "w"), indent=1)
    print("contracts search: wolf %s; leshy %s; womb %s" % ({k: out["wolf"][k] for k in ("burrow", "lair_bait", "lair_circle")},
          {k: out["leshy"][k] for k in ("rect", "L", "work", "dist", "angle", "trail")}, {k: out["womb"][k] for k in ("pool", "trees", "deck_dist")}))
