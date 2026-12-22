"""T-041: the relief of the frame of Р2 — sea and coast, the Harbour, the Isle, the sea beds, the northern massif with the chasm of the
Eyrie and the two gorges, the Watch ridge with the gorge of the Gates, the Р2 part of the Rust Rift with the sill and the fjord.
Used by tools/build/r2.py. Everything works on the height grid W.H (the truth of the ground after the step), W.S / W.R (styles of
tools/seedmap/Terrain.java), W.Wset (water level) and W.touch (columns to rewrite)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from scanio import NONE
from r1 import (smooth, fbm1, vnoise2, S_GRASS, S_FOREST, S_COARSE, S_SNOW, S_BED, S_FLAT, S_RIVER, S_ROCK, R_STONE, R_WEST, R_RIFT_N, R_RIFT_S, R_NORTH)
S_SEA = 13                        # sea bed (Terrain.java)
SEA = 62                          # water level
FOOT = (-1200, -360, -641, 199)   # the footprint of the Ring Mountain (T-003): only pads and trails are written inside
PILLAR = (-1025, -493, 30, 26)    # x0, z0, w, d of the future pillar of the Eyrie (centre (-1010, -480)), flat top 140
CHASM = 28; PILLAR_Y = 140; CHASM_Y = (80, 90)
GATE_X = (-888, -873); GATE_FLOOR = 84; GATE_Z = (-622, -618)     # the gorge of the Watch Gates: 16 wide; the masonry on the axis, 5 thick
SILL = (-848, -838)               # rock sill of the rift: west of it the fjord (water), east of it the dry floor

# ------------------------------------------------------------------ helpers
def edt(mask, rmax=140):
    """distance (up to rmax) from every cell to the nearest True cell of mask (exact inside rmax)"""
    h, w = mask.shape; INF = 1e6
    d = np.where(mask, 0.0, INF)
    for i in range(1, h): d[i] = np.minimum(d[i], d[i - 1] + 1)
    for i in range(h - 2, -1, -1): d[i] = np.minimum(d[i], d[i + 1] + 1)
    d = np.minimum(d, rmax + 1.0) ** 2; out = d.copy()
    for k in range(1, rmax + 1):
        kk = k * k
        np.minimum(out[:, k:], d[:, :-k] + kk, out=out[:, k:]); np.minimum(out[:, :-k], d[:, k:] + kk, out=out[:, :-k])
    return np.minimum(np.sqrt(out), rmax)
def poly_mask(W, pts):
    im = Image.new("1", (W.w, W.h)); ImageDraw.Draw(im).polygon([(x - W.x0, z - W.z0) for x, z in pts], fill=1); return np.array(im)
def rect_dist(W, x0, z0, w, d):
    dx = np.maximum(np.maximum(x0 - W.X, W.X - (x0 + w - 1)), 0); dz = np.maximum(np.maximum(z0 - W.Z, W.Z - (z0 + d - 1)), 0)
    return np.hypot(dx, dz)
def fbm2(shape, cells, seed):
    out = np.zeros(shape); t = 0
    for i, c in enumerate(cells): a = 0.5 ** i; out += a * vnoise2(shape, c, seed + i); t += a
    return out / t * 2 - 1
def perlin(x, z, seed):
    """gradient noise -1..1 at any points (no grid pattern of the value noise)"""
    xi, zi = np.floor(x).astype(np.int64), np.floor(z).astype(np.int64); u, v = x - xi, z - zi
    rng = np.random.default_rng(seed); perm = rng.permutation(1024); ang = rng.uniform(0, 2 * np.pi, 1024); gx, gz = np.cos(ang), np.sin(ang)
    def g(i, j, a, b): q = perm[(perm[i & 1023] + j) & 1023]; return gx[q] * a + gz[q] * b
    f = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    a = g(xi, zi, u, v); b = g(xi + 1, zi, u - 1, v); c = g(xi, zi + 1, u, v - 1); d = g(xi + 1, zi + 1, u - 1, v - 1); fu, fv = f(u), f(v)
    return 1.5 * ((a + (b - a) * fu) + ((c + (d - c) * fu) - (a + (b - a) * fu)) * fv)
def crests(X, Z, cell, seed, octaves=4, warp=0.35):
    """ridged multifractal 0..1 with a warp: long broken ridges with spurs"""
    wx = X + cell * warp * perlin(X / cell * 1.3, Z / cell * 1.3, seed + 50); wz = Z + cell * warp * perlin(X / cell * 1.3, Z / cell * 1.3, seed + 51)
    out = 0; amp = 1.0; tot = 0; prev = 1.0
    for i in range(octaves):
        r = (1 - np.abs(np.clip(perlin(wx / cell, wz / cell, seed + i), -1, 1))) ** 2; out = out + amp * r * prev; tot += amp; prev = np.clip(r * 1.4, 0, 1); amp *= 0.5; cell = cell / 2.1
    return np.clip(out / tot, 0, 1)
def put(W, m, T, s, r, water=None):
    """write heights where m (never inside the footprint of the mountain, never east of x -700 or north of z -660)"""
    m = m & W.free
    W.H[m] = T[m] if isinstance(T, np.ndarray) else T
    W.S[m] = s[m] if isinstance(s, np.ndarray) else s; W.R[m] = r[m] if isinstance(r, np.ndarray) else r; W.touch[m] = True
    return m
def polyline(pts, step=1.0):
    """[(x, z, y)] -> samples every `step`, smoothed (Chaikin ×3), y linear along the length"""
    p = [tuple(map(float, q)) for q in pts]
    for _ in range(3):
        q = [p[0]]
        for a, b in zip(p, p[1:]): q += [tuple(.75 * i + .25 * j for i, j in zip(a, b)), tuple(.25 * i + .75 * j for i, j in zip(a, b))]
        p = q + [p[-1]]
    out = [p[0]]
    for a, b in zip(p, p[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / step))
        for i in range(1, n + 1): out.append(tuple(i_ + (j - i_) * i / n for i_, j in zip(a, b)))
    return out

# ------------------------------------------------------------------ 1. land, sea, coast
COAST = [(-672, -1212), (-600, -1206), (-520, -1192), (-440, -1200), (-380, -1210), (-300, -1222), (-250, -1226), (-172, -1239), (-128, -1239),
         (-80, -1226), (0, -1222), (44, -1222), (58, -1237), (84, -1234), (100, -1240), (240, -1240)]      # (z, x): shoreline before the noise
CLIFF = (-250, 48)                # z of the cliffs; between them the Tide cave (z -172..-128) higher
HARBOR_BAY = (-1284, 163)
def coast_line(W):
    zs = np.arange(W.z0, W.z0 + W.h); x = np.interp(zs, [c[0] for c in COAST], [c[1] for c in COAST])
    n = 9 * fbm1(len(zs), (46, 19, 8), 4101); calm = smooth(np.minimum(np.abs(zs + 150) - 20, 20) / 20)     # calm at the Tide cave
    return np.clip(x + n * calm, -1240, np.interp(zs, (-420, -388, 200, 240), (-1180, -1214, -1214, -1180)))
def land_mask(W):
    """True = land of the finished frame (the mainland; the Isle and the rocks apart)"""
    dry = (W.Wn == NONE) & (W.G >= 40); xc = coast_line(W); X, Z = W.X, W.Z
    m = X > xc[:, None]
    n = 5 * fbm2(W.G.shape, (23, 9), 4111)
    # the Harbour: the shore x -1240 pushed out by two arms round the bay open to the west
    bx, bz = HARBOR_BAY
    q = 5 * perlin(X / 19.0, Z / 19.0, 4112) + 2.5 * perlin(X / 7.0, Z / 7.0, 4113)
    def arm(ax, az, bx_, bz_, r0, r1):
        vx, vz = bx_ - ax, bz_ - az; t = np.clip(((X - ax) * vx + (Z - az) * vz) / (vx * vx + vz * vz), 0, 1)
        return np.hypot(X - ax - t * vx, Z - az - t * vz) + q < r0 + (r1 - r0) * t
    arm_n = (arm(-1222, 104, -1268, 122, 22, 13) | arm(-1268, 122, -1302, 118, 13, 13)) & (X < -1200)          # the cape with the lighthouse and the sword
    arm_s = (arm(-1210, 206, -1262, 210, 20, 11) | arm(-1262, 210, -1298, 201, 11, 7)) & (X < -1200)
    body = (X > -1256 + q) & (Z > 100 + n) & (Z < 212 + q) & (X < -1199)
    bay = ((X - bx) / 39) ** 2 + ((Z - bz) / 31) ** 2 < 1 + q * 0.04
    m = np.where(Z > 95, (arm_n | arm_s | body | (m & (Z < 104))) & ~bay, m)
    # south of the Harbour: the natural shore of the seed (footprint seam included); the island at (-1380, 450) goes, the land at the rift stays
    south = Z > 199
    m = np.where(south & (X >= -1200), dry & ~((X < -1130) & (Z > 236) & (Z < 420)), m); m = np.where((Z > 199) & (X < -1200) & (Z < 540), arm_s | (body & (Z < 216)), m)
    lob = 232 + 24 * perlin(X / 47.0, Z / 90.0, 4114) + 6 * perlin(X / 17.0, Z / 30.0, 4115); W.lob = (X >= -1206) & (X < -962) & (Z > 199) & (Z < lob) & ((W.G < 68) | (W.Wn != NONE)); m = np.where((X >= -1200) & (X < -962) & (Z > 199) & (Z < 250) & (W.G < SEA), False, m) | W.lob
    m = np.where(Z >= 540, dry, m)
    m = np.where(~W.free & (Z < 540), dry | (W.G >= SEA), m)
    return m
def sea(W):
    X, Z = W.X, W.Z; sh = W.G.shape; land = land_mask(W); W.land = land
    D = edt(land); I = edt(~land)              # distance offshore / inland
    W.D, W.I = D, I
    # --- the sea bed: 5..8 near the shore, 20..27 further out
    n1 = fbm2(sh, (61, 23, 9), 4121); n2 = fbm2(sh, (15, 6), 4125)
    dep = 3.4 + 2.6 * np.clip(D / 8, 0, 1) + 1.6 * smooth((D - 8) / 30) + 14.5 * smooth((D - 38) / 60) + 1.2 * n2 + 3.6 * n1 * smooth((D - 38) / 60)
    bed = SEA - np.maximum(dep, 2.6); bed = np.where(D > 98, np.clip(bed, 35, 45), bed)
    # deep cuts under the cliffs stay ≥ 3: dep(1) = 3.4+; the natural bed near the natural shores of the south
    ns = smooth((X + 1236) / 44) * smooth((Z - 190) / 24)
    k = (1 - ns * (1 - smooth((D - 6) / 24))) * smooth((566 - Z) / 34) * smooth((Z + 658) / 16)
    nat = np.minimum(W.G, SEA - 1)
    bed = nat + (bed - nat) * k
    # sea beds of the places
    for rx, rz, rw, rd, y, m in ((-1439, 31, 58, 58, 38, 3), (-1354, -270, 48, 20, 37, 3)):          # the temple, the Karrack
        r = np.maximum(rect_dist(W, rx, rz, rw, rd) - m, 0); t = smooth((r + 5 * perlin(X / 12.0, Z / 12.0, 4127) * np.clip(r / 6, 0, 1)) / 30); bed = np.where(r < 40, y + (bed - y) * t, bed)
    # the bay: 3..5 at the piers (near the shore), 8..10 at the mouth
    r_bay = np.hypot(np.maximum(np.abs(X + 1300) - 60, 0), np.maximum(np.abs(Z - 163) - 34, 0))
    bdep = 3 + 2 * smooth((D - 3) / 14) + 4.5 * smooth((-1288 - X) / 22) + 0.5 * n2
    t = smooth(r_bay / 16); bed = np.where(r_bay < 16, (SEA - bdep) * (1 - t) + bed * t, bed)
    seam = ~land & (Z >= -662) & (k > 0)
    # --- the Isle: the natural ground of the seed; from a rounded broken outline a slope 1:1..1:2 cuts it down to the water
    dx, dz = np.abs(X + 1423) - 20, np.abs(Z + 59) - 15; sdf = np.hypot(np.maximum(dx, 0), np.maximum(dz, 0)) + np.minimum(np.maximum(dx, dz), 0) - 41
    sdf = sdf + 9 * perlin(X / 34.0, Z / 34.0, 4131) + 4 * perlin(X / 13.0, Z / 13.0, 4132)
    din = -sdf; k_ = 0.86 + 0.3 * perlin(X / 27.0, Z / 27.0, 4133)
    crag = 7 * (crests(X.astype(float), Z.astype(float), 26.0, 4134, 3) - 0.45) * np.clip(din / 8, 0, 1)
    cone = SEA + 0.5 + din * np.where(din > 0, np.clip(k_, 0.5, 1.05), 1.0) + crag
    isle = np.minimum(W.G, cone); near_ = sdf < 45
    inside = near_ & (W.G <= cone) & (sdf <= 0)                  # the natural ground stays
    T = np.where(near_, np.maximum(bed, np.where(isle >= SEA, np.maximum(isle, SEA), np.minimum(isle, SEA - 1))), bed)
    is_isle = near_ & (T >= SEA); W.isle = is_isle
    m = seam & ~inside & (np.abs(T - W.G) > 0.5)
    st = np.where(T >= SEA, np.where(din < 5, S_BED, np.where(perlin(X / 9.0, Z / 9.0, 4135) > 0.1, S_GRASS, S_ROCK)), S_SEA)
    W.isle_nat = inside
    put(W, m, T, st.astype(np.uint8), np.where(is_isle, R_NORTH, R_STONE).astype(np.uint8))
    return D
def coast(W):
    """the strip of land between the shore and the foot of the mountain (footprint edge x -1200, y ~72), and the land of the Harbour"""
    X, Z = W.X, W.Z; sh = W.G.shape; I = W.I; land = W.land
    n = fbm2(sh, (29, 11), 4141); n2 = fbm2(sh, (7, 3), 4143)
    ze = np.clip(Z, FOOT[1], FOOT[3]); hedge = W.G[ze - W.z0, FOOT[0] - W.x0]                 # the footprint's own edge
    kern = np.ones(9) / 9; hedge = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 4, "edge"), kern, "valid"), 0, hedge[:, :1])
    hedge = np.repeat(hedge, W.w, axis=1)
    e = np.maximum(FOOT[0] - X, 0).astype(float)                                               # distance west of the footprint
    L = I + e                                                                                  # shore -> footprint along the section
    f = np.clip(I / np.maximum(L, 1), 0, 1)
    beach = SEA + 0.6 + (hedge - SEA - 0.6) * f ** 1.1 + 0.9 * n2 * np.clip(I / 6, 0, 1)
    top = 74.5 + 2.6 * n; tide = smooth((34 - np.abs(Z + 150)) / 14); top = top * (1 - tide) + (79.5 + 1.5 * n) * tide
    cliff = np.where(I < 1.5, top - 5 * vnoise2(sh, 3, 4147), top + (hedge - top) * smooth((I - 8) / np.maximum(L - 8, 4))) + 0.7 * n2
    c = smooth((Z - CLIFF[0] + 6) / 12) * smooth((CLIFF[1] + 3 - Z) / 6)
    T = beach * (1 - c) + cliff * c
    strip = land & (X < FOOT[0]) & (Z >= FOOT[1]) & (Z < 240); W.strip = np.maximum(T, SEA + 0.6)
    steep = (c > 0.5) & (I < 4)
    s = np.where(steep, S_ROCK, np.where(I < 9 + 5 * n, S_BED, np.where(n2 > 0.12, S_ROCK, S_GRASS)))
    put(W, strip, T, s.astype(np.uint8), R_NORTH)
    # north of the footprint up to the ridge: the same shore without the mountain edge: 63 -> 70 over 16
    low = SEA + 0.8 + 8 * smooth(I / 18) + 1.1 * n2 + 1.5 * n
    m = land & (Z < FOOT[1]) & (X < -1150)
    b = np.clip((X + 1185) / 30, 0, 1); g = np.maximum(W.G, SEA + 1)
    put(W, m, low * (1 - b) + np.where(W.Wn != NONE, W.H, g) * b, np.where(I < 12, S_BED, S_GRASS).astype(np.uint8), R_NORTH)
    harbor(W, n, n2, hedge)
def harbor(W, n, n2, hedge):
    X, Z = W.X, W.Z; I = W.I
    put(W, W.lob, np.maximum(SEA + 0.7 + 5 * smooth(I / 14) + 0.8 * n2, np.where(W.Wn == NONE, W.G, 0)), np.where(I < 7, S_BED, S_GRASS).astype(np.uint8), R_NORTH)       # the south shore under the mountain
    e = np.maximum(FOOT[0] - X, 0).astype(float)
    # the town: an amphitheatre — two shoulders (the cape and the south arm) up to 84..90, between them the way in from the mountain
    sh_ = smooth((np.abs(Z - 160) - 8) / 30); top_ = SEA + 13 + 14 * sh_ + 2.5 * n
    town = SEA + 1.4 + (top_ - SEA - 1.4) * smooth(I / 40) ** 0.85 + 0.8 * n2
    back = hedge + 0.35 + (0.45 + 0.4 * sh_) * e
    hill = np.minimum(town, back)
    r_ = crests(X.astype(float), Z.astype(float), 22.0, 4151, 3)
    rock = np.where(Z > 180, SEA + 1.5 + 7 * smooth(I / 8) + 6 * r_, SEA + 2.5 + 9 * smooth(I / 7) + 7 * r_)
    arm = smooth((-1246 - X + 5 * n) / 20); T = hill * (1 - arm) + rock * arm
    m = W.land & (X < FOOT[0]) & (Z >= 100) & (Z < 240)
    b = smooth((Z - 98) / 20) * np.where(X < -1246, 0, 1) + np.where(X < -1246, smooth((Z - 98) / 6), 0); T = W.strip * (1 - b) + T * b
    s = np.where(arm > 0.5, S_ROCK, np.where(I < 7, S_BED, np.where(n2 > 0.25, S_ROCK, S_GRASS)))
    put(W, m, np.maximum(T, SEA + 0.6), s.astype(np.uint8), R_NORTH)
    # south shore of the town (z 199..219, x < -1200) is part of the arm; east of it the seam ring of T-003 stays

# ------------------------------------------------------------------ 2. the northern massif, the chasm, the gorges
MASSIF = [(-1212, -414), (-1186, -400), (-1150, -386), (-1090, -374), (-1000, -370), (-920, -372), (-893, -388), (-880, -430), (-874, -500), (-862, -560), (-862, -604),
          (-1250, -604), (-1246, -500)]
# floor of the gorges (x, z, y): from the mine to the rim of the chasm (≈ 200 long) and from the rim down to the Watch Gates (≈ 230)
GORGE_UP = [(-925, -340, 72), (-926, -366, 74), (-934, -390, 81), (-962, -402, 91), (-994, -396, 102), (-1026, -396, 113), (-1052, -406, 123), (-1056, -426, 132), (-1034, -434, 139), (-1016, -432, 140)]
GORGE_DOWN = [(-1004, -432, 140), (-978, -430, 140), (-956, -430, 137), (-937, -440, 131), (-928, -464, 122), (-930, -492, 112), (-921, -520, 103), (-902, -544, 95), (-890, -566, 88), (-881, -586, GATE_FLOOR), (-880, -600, GATE_FLOOR)]
def massif(W):
    X, Z = W.X, W.Z; sh = W.G.shape
    P = poly_mask(W, MASSIF); E = edt(~P, 90)
    n = fbm2(sh, (37, 14), 4201)
    peak = crests(X.astype(float), Z.astype(float), 74.0, 4211)
    lo, hi = np.percentile(peak[P & (E > 25)], (8, 97)); q = np.clip((peak - lo) / (hi - lo), -0.25, 1.1)
    C = 140 + 86 * q + 2.5 * perlin(X / 7.0, Z / 7.0, 4214)
    e = E + 5 * n * np.clip(E / 10, 0, 1)
    p = np.clip(e / 50, 0, 1); p = p ** 0.95
    foot = np.where(W.land & (W.Wn == NONE), np.maximum(W.H, 64), 67.0 + 2 * n)
    inlet = W.land & (X < -1000) & (Z < FOOT[1]) & (Z > -604) & ~W.touch & ((W.Wn != NONE) | (W.G < 66)); put(W, inlet, foot, S_GRASS, R_NORTH)     # the inlet of the seed at the foot of the massif
    M = foot + np.maximum(C - foot, 0) * p
    M = np.minimum(M, 230)
    # the gorges
    for w0, pts in ((0, GORGE_UP), (1, GORGE_DOWN)):
        smp = polyline(pts); setattr(W, "gorge_%d" % w0, smp)
    L = np.full(sh, 999.0); FL = np.zeros(sh); HW = np.zeros(sh); WT = np.zeros(sh)
    for gi in (0, 1):
        smp = getattr(W, "gorge_%d" % gi); hwn = 5.2 + 1.3 * fbm1(len(smp), (31, 12), 4221 + gi); R = 60
        for i, (x, z, y) in enumerate(smp):
            xi, zi = int(x) - W.x0, int(z) - W.z0; s = (slice(zi - R, zi + R + 1), slice(xi - R, xi + R + 1)); s = (slice(max(0, s[0].start), s[0].stop), slice(max(0, s[1].start), s[1].stop))
            l = np.hypot(X[s] + 0.5 - x, Z[s] + 0.5 - z); b = l < L[s]
            wt = min(1.0, max(0.0, (-362 - z) / 22)) if gi == 0 else 1.0
            L[s] = np.where(b, l, L[s]); FL[s] = np.where(b, y, FL[s]); HW[s] = np.where(b, hwn[i], HW[s]); WT[s] = np.where(b, wt, WT[s])
    lat = np.maximum(L - HW, 0)
    lip = FL + (24 + 5 * n + 7 * (peak - 0.4)) - (1.5 + 0.5 * n) * np.maximum(lat - 9, 0)
    lip = foot + np.maximum(lip - foot, 0) * WT
    near = L < 60
    T = np.where(near, np.maximum(M, lip), M)
    T = np.minimum(T, foot + 2.2 * np.maximum(FOOT[1] - Z, 0) * (1 + 0.15 * n))          # down to the footprint of the mountain without a step
    T = np.where(near & (lat < 5), np.minimum(T, FL + 1 + lat * 14), T)       # sheer walls
    floor = near & (lat <= 0); T = np.where(floor, FL, T)
    # the rim of the chasm on the side of the gorge: a terrace at 138..142 where the bridge will start
    terrace = (X >= -1036) & (X <= -984) & (Z >= -441) & (Z <= -423)
    T = np.where(terrace, 140, T)
    # the chasm round the pillar
    rd = rect_dist(W, *PILLAR); edge = CHASM + 1.6 * fbm2(sh, (9, 4), 4231) * (np.abs(Z + 480) > 0); edge = np.where((np.abs(X + 1010) < 26) & (Z > -480), CHASM + 0.4, edge)
    chasm = (rd > 0) & (rd <= edge); cf = 85 + 4.2 * fbm2(sh, (17, 7), 4233)
    cf = np.where(rd <= 3, cf + (3 - rd) * 1.2, cf); T = np.where(chasm, np.clip(cf, CHASM_Y[0], CHASM_Y[1]), T)
    T = np.where(rd == 0, PILLAR_Y, T)
    m = (P | (near & (lip > foot + 0.5))) & (Z < FOOT[1]) & W.land
    # only what differs from the present ground; around the massif the natural ground stays
    m &= (np.abs(T - W.H) > 0.5) | W.touch
    gy, gx = np.gradient(np.where(m, T, W.H)); sl = np.hypot(gx, gy)
    snow = 190 + 6 * n
    s = np.where(T >= snow, S_SNOW, np.where((sl < 1.1) & (T < 118), np.where(n > 0.1, S_COARSE, S_GRASS), S_ROCK))
    s = np.where(floor | terrace, S_FLAT, s); s = np.where(chasm, S_BED, s); s = np.where(rd == 0, S_ROCK, s)
    put(W, m, T, s.astype(np.uint8), R_NORTH)
    W.gorge_L, W.gorge_hw = L, HW; W.massif = m

# ------------------------------------------------------------------ 3. the Watch ridge and the gorge of the Gates
def watch(W):
    X, Z = W.X, W.Z; sh = W.G.shape; n = W.w
    cr = np.clip(182 + 17 * fbm1(n, (90, 33, 13), 4301), 160, 200)
    z = -620 - W.z0; xe = -736 - W.x0; now = W.G[z, xe:xe + 8].mean(); k = smooth((np.arange(n) - (xe - 44)) / 44); cr = cr + (now - cr) * k      # meets the piece of T-022
    d = Z + 620.0; w = 36.0
    t = np.clip(np.abs(d) / w, 0, 1); p = np.where(d >= 0, (1 - t) ** 1.7, (1 - t) ** 1.28)
    base = np.where(W.touch, W.H, W.G)
    jag = vnoise2(sh, 3, 4311) * vnoise2(sh, 11, 4312)
    lo = np.minimum(base, 70)
    T = lo + np.maximum(cr[None, :] - lo, 0) * p + 14 * np.maximum(jag - 0.25, 0) * (p > 0.5)
    T = np.maximum(T, base)
    m = (np.abs(d) < w) & (X < -736) & (T > base + 0.5)
    # the gorge of the Gates: 16 wide, sheer walls > 30, floor GATE_FLOOR, ramps to the ground on both sides
    x1, x2 = GATE_X; gx = np.maximum(np.maximum(x1 - X, X - x2), 0).astype(float)
    nz = fbm2(sh, (17, 6), 4321)
    fl = np.where(Z >= -640, GATE_FLOOR, GATE_FLOOR + (np.minimum(base, GATE_FLOOR) - GATE_FLOOR) * np.clip((-640 - Z) / 20, 0, 1))
    zr = (Z >= -660) & (Z <= -588)
    wall = GATE_FLOOR + 36 + 4 * nz - 1.6 * np.maximum(gx - 9, 0)
    wall = base + np.maximum(wall - base, 0) * smooth((Z + 661) / 14) * smooth((-586 - Z) / 12)
    side = zr & (gx > 0) & (gx < 40); T = np.where(side, np.maximum(T, wall), T); m |= side & (T > base + 0.5)
    # the south square before the gorge (place of bonfire 22): level, joined with the gorge from the Eyrie
    sq = (X >= x1 - 3) & (X <= x2 + 3) & (Z > -596) & (Z <= -574)
    g = zr & (gx == 0); T = np.where(g, fl, T); T = np.where(sq, GATE_FLOOR, T); m |= g | sq
    G_ = np.where(m, T, base); gyy, gxx = np.gradient(G_); sl = np.hypot(gxx, gyy)
    s = np.where(T >= 172 + 5 * nz, S_SNOW, np.where((sl < 1.0) & (T < 110), S_GRASS, S_ROCK)); s = np.where(g | sq, S_FLAT, s)
    keep_g = (W.gorge_L <= W.gorge_hw) & (Z > -600) & ~sq                 # the floor of the gorge from the Eyrie stays open
    put(W, m & (Z >= -660) & ~keep_g, T, s.astype(np.uint8), np.where(X < -1240, R_WEST, R_WEST).astype(np.uint8))
def gate_masonry(W, P, mix):
    """the plug on the axis of the ridge: from wall to wall, as high as the gorge, 5 thick; barrier above it up to the build limit (the
    axis plane has no barrier inside the gap of the border: over the masonry one could climb across)"""
    x1, x2 = GATE_X; tops = []
    for z in range(GATE_Z[0], GATE_Z[1] + 1): tops += [W.at(x1 - 1, z), W.at(x2 + 1, z)]
    top = int(max(tops)); n = 0
    for x in range(x1, x2 + 1):
        for z in range(GATE_Z[0], GATE_Z[1] + 1):
            for y in range(W.at(x, z) - 1, top + 1): P.set(x, y, z, mix.at(x, y, z)); n += 1
        for y in range(top + 1, 320): P.set(x, y, -620, "barrier[waterlogged=false]")
    return top, n

# ------------------------------------------------------------------ 4. the Rust Rift: dry canyon, sill, fjord
def rift(W):
    X, Z = W.X, W.Z; sh = W.G.shape; xs = np.arange(W.x0, W.x0 + W.w); n = len(xs); base = np.where(W.touch, W.H, W.G)
    b = 20 + 4 * fbm1(n, (110, 40), 4401); hn = np.clip(b + 4 * fbm1(n, (22, 9, 4), 4402), 15, 25); hs = np.clip(b + 4 * fbm1(n, (26, 11, 5), 4403), 15, 25)
    fj = smooth((SILL[0] - xs) / 14); hn = hn + (30 + 2.5 * fbm1(n, (24, 9), 4404) - hn) * fj; hs = hs + (30 + 2.5 * fbm1(n, (28, 9), 4405) - hs) * fj
    cen = 5 * fbm1(n, (80, 25), 4406); CE = cen[None, :]
    fl = 1.5 + 1.5 * fbm1(n, (60, 20), 4407); fl = np.maximum(fl, 19 - np.maximum(xs - SILL[1], 0) * 0.45)      # the floor climbs to the sill: 19
    fl = np.where(xs <= SILL[0], 41 + 3 * fbm1(n, (40, 15), 4408), fl); FL = fl[None, :]
    d = Z - 650 - CE * 0.3; dz = np.abs(d); HW = np.where(d < 0, hn[None, :], hs[None, :])
    wallw = 5 + 9 * vnoise2(sh, 13, 4411); ex = 0.3 + 0.6 * vnoise2(sh, 17, 4412)
    t = (dz - (HW - wallw)) / wallw; prof = np.where(dz <= HW - wallw, 0, np.clip(t, 0, 1) ** ex)
    nst = 4 + np.floor(4 * vnoise2(sh, 31, 4413)); ledge = np.floor(prof * nst + vnoise2(sh, 6, 4414) * 0.8) / nst; prof = np.clip(0.45 * prof + 0.55 * ledge, 0, 1)
    west = X < -736; dry = west & (X > SILL[1]); fjord = west & (X < SILL[0]); sill = west & ~dry & ~fjord
    # the banks of the dry part and of the sill: never lower than 67 for 12 blocks, then 1:1 down to the ground (the sea stays outside)
    out = np.maximum(dz - HW, 0); bank = 67 + 1.2 * fbm2(sh, (9, 4), 4421) - np.maximum(out - 13 + 7 * perlin(X / 15.0, Z / 15.0, 4422), 0) * 0.8
    ground = base.copy(); bz = west & (X >= SILL[0] + 5 * perlin(X * 0.0, Z / 11.0, 4423)) & (dz >= HW - 1) & (out < 60) & (bank > base); ground = np.where(bz, bank, ground)
    # west end of the banks: the north one runs out into the fjord as a gentle shore (the way out for who fell into the water)
    ds = np.hypot(np.maximum(np.maximum(-856 - X, X + 836), 0) * 0.8, np.maximum(np.abs(Z - 609) - 7, 0) * 1.1) + 9 * perlin(X / 17.0, Z / 17.0, 4424) + 3 * perlin(X / 6.0, Z / 6.0, 4425); shore = 67.5 - np.maximum(ds - 5, 0) * 0.34
    sz = west & (X < -800) & (Z > 560) & (Z < 640) & (shore > base) & (shore > 48)
    ground = np.where(sz, shore, ground)
    rimT = np.maximum(ground, np.where(dry | sill, 66.0, -99))
    T = np.where(dz < HW, FL + (rimT - FL) * prof, ground)
    T = np.where(dry & (np.abs(Z - 650 - CE) < 3) & (prof < 0.05), T - 1, T)
    T = np.where(sill, np.maximum(np.where(dz < HW + 1, 68 + 1.5 * fbm2(sh, (7, 3), 4431), T), ground), T)
    T = np.where(fjord, np.where(dz < HW, np.minimum(T, ground), ground), T); T = np.where(sz, np.maximum(T, shore), T)
    # joined with the section of the Р1 part at x -736
    sec = W.G[:, -736 - W.x0][:, None]; k = smooth((X + 764) / 26); T = np.where(dry & (dz < 34), T * (1 - k) + sec * k, T)
    m = west & (np.abs(T - base) > 0.5) & ((dz < HW + 1) | bz | sz)
    st = np.where(dz < HW, np.where(dry, np.where(prof < 0.05, S_RIVER, 0), np.where(sill, S_ROCK, np.where(T < SEA, S_SEA, 0))), np.where(sz, S_BED, S_ROCK))
    st = np.where(fjord & (dz < HW) & (prof > 0.05), 0, st)
    rk = np.where(Z < 650, R_RIFT_N, R_RIFT_S)
    put(W, m, T, st.astype(np.uint8), rk.astype(np.uint8))
    W.rift = dict(cen=cen, fl=fl, prof=prof, hn=hn, hs=hs); W.dry = dry & (dz < HW + 14); W.fjord = fjord & (dz < HW)
    W.riftrock = west & (dz < HW + 1)
