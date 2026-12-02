"""T-035: the plan of the two places of tools/build/landmarks_step.sh: the Sword in the Poplars (`poplar_sword` rect -250 -90 12 x 12)
and the Burnt Watchtower (`watchtower` circle 40 -680 r 40); each with its 16-block seam. Everything is computed from the ground before
the step (the first scans poplar_sword_pre.bin / watchtower_pre.bin, kept in landmarks_before.npz keyed by the frame's inputs), the same
on every run. Stop conditions of HQ T-035 raise SystemExit("STOP ...")."""
import hashlib, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scanio import Scan, NONE
from lib import h as hsh

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/r1")
MARGIN = 16
# ---- the Sword in the Poplars
PCX, PCZ = -250, -90
PLACE_P = (-256, -96, -244, -84)               # |x - cx| <= 6, |z - cz| <= 6 (r1.plot_dist of `poplar_sword rect -250 -90 12 12`)
GLADE = (-256, -96, -245, -85)                 # the glade 12 x 12
BOX_P = (PLACE_P[0] - MARGIN - 10, PLACE_P[1] - MARGIN - 10, PLACE_P[2] + MARGIN + 10, PLACE_P[3] + MARGIN + 10)   # -282 -122 -218 -58
GLADE_WORK = 4                                 # HQ T-035, 1: cut and fill at most 4
# ---- the Burnt Watchtower
WCX, WCZ, WR = 40, -680, 40
BOX_W = (WCX - WR - MARGIN - 10, WCZ - WR - MARGIN - 10, WCX + WR + MARGIN + 10, WCZ + WR + MARGIN + 10)     # -26 -746 106 -614
H_DEFAULT = 108                                # the top of the hill (HQ T-035, 2 + answer: the lowest of 108..116 that passes the view check)


def in_rect(r, X, Z): return (X >= r[0]) & (X <= r[2]) & (Z >= r[1]) & (Z <= r[3])


def rect_dist(r, X, Z):
    dx = np.maximum(np.maximum(r[0] - X, X - r[2]), 0); dz = np.maximum(np.maximum(r[1] - Z, Z - r[3]), 0); return np.hypot(dx, dz)


def frame_key():
    return hashlib.sha1(open(os.path.join(OUT, "terrain.bin"), "rb").read() + open(os.path.join(OUT, "base.bin"), "rb").read()).hexdigest()


def grids(name, box):
    """the box's ground now and before the step (first scan); X, Z"""
    x1, z1, x2, z2 = box; X, Z = np.meshgrid(np.arange(x1, x2 + 1), np.arange(z1, z2 + 1))
    pre_path = os.path.join(OUT, "%s_pre.bin" % name)
    if not os.path.exists(pre_path): raise SystemExit("no %s: tools/terrain.sh scan %d %d %d %d %s" % ((pre_path,) + box + (pre_path,)))
    pre = Scan(pre_path)
    def grid(a): return a[z1 - pre.z0:z2 - pre.z0 + 1, x1 - pre.x0:x2 - pre.x0 + 1].astype(np.int32)
    gr = dict(X=X, Z=Z, x1=x1, z1=z1, x2=x2, z2=z2, live=grid(pre.ground), top=grid(pre.top), lwater=grid(pre.water), flags=grid(pre.flags))
    cp = os.path.join(OUT, "landmarks_before_%s.npz" % name); key = frame_key()
    if os.path.exists(cp) and str(np.load(cp)["key"]) == key:
        d = np.load(cp); gr["before"] = d["before"].astype(np.int32); gr["bwat"] = d["water"].astype(np.int32); gr["btop"] = d["top"].astype(np.int32)
    else:
        gr["before"] = gr["live"].copy(); gr["bwat"] = gr["lwater"].copy(); gr["btop"] = gr["top"].copy()
        np.savez_compressed(cp, before=gr["before"], water=gr["bwat"], top=gr["btop"], key=key)
    return gr


def ix(gr, x, z): return z - gr["z1"], x - gr["x1"]


def B4(gr, x, z): return int(gr["before"][ix(gr, x, z)])


# ================================================================= the Sword in the Poplars
def poplar_plan(gr):
    X, Z = gr["X"], gr["Z"]
    place = rect_dist(PLACE_P, X, Z) <= 0
    seam = rect_dist(PLACE_P, X, Z) <= MARGIN
    g = gr["before"][in_rect(GLADE, X, Z)]
    best = None
    for L in range(int(g.min()), int(g.max()) + 1):
        d = np.abs(g - L); c = (int(d.max()), int(d.sum()), L)
        if best is None or c < best: best = c
    if best[0] > GLADE_WORK: raise SystemExit("STOP the glade 12 x 12 needs %d of cut/fill (HQ: <= %d)" % (best[0], GLADE_WORK))
    L = best[2]
    # the glade on L; round it, slopes 1:1 (Chebyshev-free: euclidean distance to the glade) inside the place and its seam
    d = rect_dist(GLADE, X, Z)
    bf = gr["before"]
    T = np.where(in_rect(GLADE, X, Z), L, np.clip(bf, np.floor(L - d).astype(np.int32), np.ceil(L + d).astype(np.int32)))
    T = np.where(seam, T, bf)
    if (T != bf)[~seam].any(): raise SystemExit("STOP the glade slopes leave the seam")
    return dict(L=L, work=best[:2], T=T.astype(np.int32), place=place, seam=seam)


# ================================================================= the Burnt Watchtower
TOWER_C = (40, -684)          # the middle of the tower 7 x 7 (x 37..43, z -687..-681): 4 north of the place's centre (the south
                              # slope carries the serpentine down to the natural ground, ~64; the north meets the frame at ~76)
TOWER_HALF = 3
PAD_R = 8                     # the flat top round the tower's middle (HQ: >= 7)
SEAM_R = WR + MARGIN          # 56: everything inside the place and its seam


SPUR = 4.5                    # T-035b: the contours of the hill move by up to this (shoulders, spurs)
SPUR_HARM = ((2, 0.55, 0.7), (3, 0.45, 2.9), (5, 0.30, 4.4), (7, 0.18, 1.3))     # (k, weight, phase) over the angle

def spur_shift(ang_deg):
    """T-035b: the shift of the contours (blocks, -SPUR..+SPUR) by the angle round the tower (degrees)"""
    a = np.radians(ang_deg)
    v = sum(w * np.sin(k * a + ph) for (k, w, ph) in SPUR_HARM)
    m = sum(w for (_, w, _) in SPUR_HARM) * 0.78          # the sum of the harmonics rarely reaches the full weight
    return np.clip(v / m, -1, 1) * SPUR


def watch_hill(gr, H):
    """the hill: the flat top (r <= PAD_R round the tower) on H, then down to the ground at the seam's edge along each direction
    (linear, with noise in the middle of the slope); E(theta) = the ground (or water top) just outside the seam"""
    X, Z = gr["X"], gr["Z"]; cx, cz = TOWER_C
    bf, bw = gr["before"], gr["bwat"]
    dP = np.hypot(X - WCX, Z - WCZ)
    inside = dP <= SEAM_R
    # the edge height per degree from the tower's middle
    ang = (np.degrees(np.arctan2(Z - cz, X - cx)) + 360) % 360
    E = np.zeros(360); Rb = np.zeros(360)
    ox, oz = cx - WCX, cz - WCZ
    for a in range(360):
        ux, uz = math.cos(math.radians(a)), math.sin(math.radians(a))
        # |o + t u| = SEAM_R  ->  t^2 + 2 t (o.u) + |o|^2 - R^2 = 0
        b = ox * ux + oz * uz; c = ox * ox + oz * oz - (SEAM_R) ** 2
        t = -b + math.sqrt(b * b - c); Rb[a] = t
        vals = []
        for dt in (1.5, 2.5, 3.5):
            x = int(round(cx + (t + dt) * ux)); z = int(round(cz + (t + dt) * uz))
            i, j = ix(gr, x, z)
            if 0 <= i < bf.shape[0] and 0 <= j < bf.shape[1]:
                vals.append(max(int(bf[i, j]), int(bw[i, j]) if bw[i, j] != NONE else -999))
        E[a] = max(vals)
    Es = np.array([np.mean([E[(a + k) % 360] for k in range(-6, 7)]) for a in range(360)])
    r = np.hypot(X - cx, Z - cz)
    ai = np.round(ang).astype(int) % 360
    Ra = Rb[ai]; Ea = Es[ai]
    t = np.clip((r - PAD_R) / np.maximum(Ra - PAD_R, 1), 0, 1)
    # T-035b: the silhouette is not a cone from any side: the contours move in and out by up to SPUR blocks (shoulders and spurs: a
    # negative shift reads the cell as nearer the top), low harmonics of the angle; nothing at the pad's edge and at the seam's edge
    # (the foot and the top stay, so the mean slope over a ray stays)
    sh = spur_shift(ang)
    t = np.clip((r + sh * np.sqrt(np.sin(np.pi * t)) - PAD_R) / np.maximum(Ra - PAD_R, 1), 0, 1)
    # profile: a little convex near the top, concave at the foot (like a hill), noise in the middle
    prof = 1 - (0.85 * t + 0.15 * (3 * t * t - 2 * t * t * t))
    n1 = np.sin(X * 0.23 + 1.1) * np.cos(Z * 0.19 - 0.4) + 0.6 * np.sin((X - Z) * 0.11 + 2.0) + 0.4 * np.cos((X + 2 * Z) * 0.07)
    amp = 2.2 * np.sin(np.pi * t)
    Tf = Ea + (H - Ea) * prof + amp * n1 / 2.0
    Tf = np.where(r <= PAD_R, H, Tf)
    # the last 16 blocks before the seam's edge blend into the ground just outside (along the ray from the place's middle), so that the
    # foot of the hill meets the land without a step
    out_h = np.where(bw != NONE, np.maximum(bf, bw), bf)
    sedge = SEAM_R - dP
    ux_, uz_ = (X - WCX) / np.maximum(dP, 1e-6), (Z - WCZ) / np.maximum(dP, 1e-6)
    O = np.zeros(X.shape)
    for dt in (1.5, 2.5):
        ox_ = np.clip(np.round(WCX + (SEAM_R + dt) * ux_).astype(int) - gr["x1"], 0, X.shape[1] - 1)
        oz_ = np.clip(np.round(WCZ + (SEAM_R + dt) * uz_).astype(int) - gr["z1"], 0, X.shape[0] - 1)
        O = np.maximum(O, out_h[oz_, ox_])
    BL = 16.0
    k = np.clip(sedge / BL, 0, 1)
    Tf = np.where(sedge < BL, O + (Tf - O) * (k * k * (3 - 2 * k)), Tf)
    T = np.where(inside, np.round(Tf), bf).astype(np.int32)
    # the edge holds what is outside: a cell next to an outside cell is never lower than that cell's ground or water top (no water
    # runs in, no step down into the seam)
    for dz, dx in DIRS4:
        nb_in = np.roll(np.roll(inside, dz, 0), dx, 1); nb_h = np.roll(np.roll(out_h, dz, 0), dx, 1)
        edge = inside & ~nb_in
        T = np.where(edge, np.maximum(T, nb_h), T)
    return dict(T=T, inside=inside, r=r, E=Es, Rb=Rb)


DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def serpentine(gr, hill, H, x_lo=None, x_hi=None, end_r=SEAM_R - 0.8):
    """the serpentine down the south slope, from the pad's south edge (in front of the tower door) to the seam's edge.
    A leg is a monotone lattice path going south and sideways (d = -1 west, +1 east), one half block down per cell; at every step the
    move (south or sideways) that keeps the path nearest the hill's surface (a south step goes down the hill, a side step does not).
    The band is 2 wide: the centre cell and its twin at (x - d, z + 1) on the same height (every pair of 4-neighbours in the band
    differs by half a block). A leg turns at the side limit of the zig band: its last move south, a flat landing 3 x 3 under the last
    cell (top row z + 1, columns x - 1 .. x + 1), the next leg leaves the landing's bottom row half a block lower.
    Returns (cells {(x, z): feet in half blocks}, centre line [(x, z, f2)], landings [(x1, z1, f2)])."""
    cx, cz = TOWER_C
    T = hill["T"]
    def hf2(x, z):
        i, j = ix(gr, x, z); return 2 * (int(T[i, j]) + 1)
    x_lo = cx - 9 if x_lo is None else x_lo
    x_hi = cx + 9 if x_hi is None else x_hi
    cells = {}; centre = []; lands = []
    f2 = 2 * (H + 1)
    # the start: 2 x 2 flat on the pad's edge in front of the door (x cx-1..cx), then the first leg goes west
    zs = cz + PAD_R
    for x in (cx - 1, cx):
        for z in (zs - 1, zs): cells[(x, z)] = f2
    centre += [(cx - 1, zs - 1, f2), (cx - 1, zs, f2)]
    x, z, d = cx - 1, zs, -1
    def put(x, z, f):
        if (x, z) in cells and cells[(x, z)] != f: raise SystemExit("STOP the serpentine runs into itself at %d %d" % (x, z))
        cells[(x, z)] = f
    bf, bw = gr["before"], gr["bwat"]
    def outside(x, z):
        """the lowest ground (or water top) of the cells just outside the seam next to (x, z) (else on the ray from the place's middle)"""
        r = math.hypot(x - WCX, z - WCZ) or 1; v = []
        for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (0, 2), (2, 0), (-2, 0), (0, -2)):
            xx, zz = x + dx, z + dz
            if math.hypot(xx - WCX, zz - WCZ) <= SEAM_R: continue
            i, j = ix(gr, xx, zz); v.append(max(int(bf[i, j]), int(bw[i, j]) if bw[i, j] != NONE else -999))
        if not v:
            for dt in (1.5, 2.5):
                xx = int(round(WCX + (x - WCX) * (SEAM_R + dt) / r)); zz = int(round(WCZ + (z - WCZ) * (SEAM_R + dt) / r))
                i, j = ix(gr, xx, zz); v.append(max(int(bf[i, j]), int(bw[i, j]) if bw[i, j] != NONE else -999))
        return min(v)
    def tail(x, z, f2, d):
        """the foot: while the path is above the land outside, it runs on along the seam's edge (inside it, r 54..55.5), half a block
        down per cell, the band's twin on the inner side; it ends one cell from the edge at the land's height"""
        seen = {(x, z)}
        while f2 / 2.0 - 1.5 > outside(x, z) + 0.01:          # the land outside at most half a block lower than the path's foot
            best = None
            for (dx, dz) in ((d, 0), (0, -1), (0, 1), (-d, 0)):
                q = (x + dx, z + dz)
                if q in seen or q in cells: continue
                r = math.hypot(q[0] - WCX, q[1] - WCZ)
                if r > SEAM_R: continue
                sc = abs(r - (SEAM_R - 1.0)) + (0 if dx == d else 0.3)
                if best is None or sc < best[0]: best = (sc, q)
            if best is None: raise SystemExit("STOP the serpentine's foot finds no way along the edge at %d %d" % (x, z))
            x, z = best[1]; seen.add((x, z)); f2 -= 1
            r = math.hypot(x - WCX, z - WCZ); ux, uz = (WCX - x) / r, (WCZ - z) / r
            tw = (x + (1 if ux > 0.5 else -1 if ux < -0.5 else 0), z + (1 if uz > 0.5 else -1 if uz < -0.5 else 0))
            put(x, z, f2)
            if tw not in cells: cells[tw] = f2
            centre.append((x, z, f2))
            if len(centre) > 400: raise SystemExit("STOP the serpentine's foot does not reach the land")
        return cells, centre, lands, d
    while True:
        # one leg
        last = None; n = 0
        while True:
            side = (x + d, z); south = (x, z + 1)
            can_side = x_lo <= x + d <= x_hi and last != "turn"
            gs = abs(hf2(*south) - (f2 - 1)); gw = abs(hf2(*side) - (f2 - 1))
            mv = "side" if (can_side and gw < gs) else "south"
            # a leg ends with a south move at the band's edge
            if not (x_lo <= x + d <= x_hi) and last == "south" and n >= 4: break
            x, z = (side if mv == "side" else south); f2 -= 1; n += 1; last = mv
            put(x, z, f2); put(x - d, z + 1, f2); centre.append((x, z, f2))
            if math.hypot(x - WCX, z - WCZ) >= end_r: return tail(x, z, f2, d)
        # the landing under the last cell
        for a in (-1, 0, 1):
            for b in (1, 2, 3): cells[(x + a, z + b)] = f2
        lands.append((x - 1, z + 1, f2))
        # the next leg leaves the landing's bottom row at its far side (d flips)
        d = -d
        x, z = x + d, z + 3
        centre.append((x, z, f2))
