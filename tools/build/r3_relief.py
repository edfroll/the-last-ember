"""T-054: the relief of the frame of the White Silence (Р3): the foot of the Wall, the ends of the northern ridge, the hill of Rime, the
massif of the Path of the Dead with its gorge, the massif of the Circle with the plateau and the causeway, the glacier, the pillar of the
Frost Tower, the Hermit's lake, the Fort's rocks, the Field, the frozen river, the hummocks at the edge of the world.
Used by tools/build/r3.py. Works on the height grid W.H (the truth of the ground after the step), W.S / W.R (styles of
tools/seedmap/Terrain.java), W.Fdeep (columns rewritten from this height), W.touch (columns to rewrite).
Who yields to whom (task, 3.2): pads and keep -> hill, massifs, plateau, glacier -> river -> Field -> hummocks. The forms are applied
in the opposite order, the later one wins."""
import math
import numpy as np
from scanio import NONE
from r1 import smooth, fbm1, S_GRASS, S_SNOW, S_BED, S_ROCK, R_STONE, R_NORTH
from r2_relief import edt, perlin, crests, rect_dist, polyline
S_ICE, S_NORTH, S_CRAG, S_CAP = 14, 15, 16, 17                  # Terrain.java, T-054: glacier top, earth under the snow, bare rock, snow_block
R_ICE, R_CRAG, R_ICY = 10, 11, 12                               # glacier ice, northern rock in patches, the same with ice in it
ICE = 62                                                        # the ice of the river, the lakes and the sea
F_NONE, F_FOOT, F_RIDGE, F_RIME, F_PATH, F_CIRCLE, F_GLACIER, F_TOWER, F_LAKE, F_FORT, F_FIELD, F_RIVER, F_EDGE, F_FLAT, F_SPIT = range(15)
FORMS = ("natural", "foot", "ridge", "rime", "path", "circle", "glacier", "tower", "lake", "fort", "field", "river", "edge", "flat", "spit")
RIVER = [(-900, -975), (-620, -960), (-400, -990), (-330, -972), (-300, -974), (-255, -964), (-185, -1000), (-162, -1034), (-20, -1030), (150, -1100), (232, -1122)]
RIVER_E = [(338, -1140), (385, -1150), (480, -1175), (500, -1180), (520, -1186)]
HOLES = {"P1": (-620, -960), "P2": (-400, -990), "P3": (-162, -1034), "P4": (-20, -1030), "P5": (150, -1100), "P6": (385, -1150), "P7": (480, -1175)}
GORGE = [(250, -960), (320, -1250)]; GORGE_Y = (75.0, 95.0)
CAUSEWAY = [(320, -1250, 95), (392, -1262, 106), (470, -1284, 128), (545, -1291, 148), (572, -1291, 150)]
PLATEAU = (570, -1340, 91, 81); PLATEAU_Y = 150                 # x0, z0, w, d
TOWER = (-840, -1260, 41, 41); TOWER_Y = 170
GLACIER = (-160, -1480, 201, 121); HILL = (-250, -1080, 80, 120)
LAKE = (-1050, -1050, 60, 45); FORT = (-960, -1380)
FIELD = (-600, -1150, 261, 139)

def P_(W, cell, seed, ax=1.0): return perlin(W.X / cell, W.Z / (cell * ax), seed)
def set_(W, m, T, form, s=None, r=None):
    m = m & W.free; W.H[m] = T[m] if isinstance(T, np.ndarray) else T; W.form[m] = form
    if s is not None: W.S[m] = s[m] if isinstance(s, np.ndarray) else s
    if r is not None: W.R[m] = r[m] if isinstance(r, np.ndarray) else r
    return m
def line_dist(W, pts, box):
    """distance to a polyline [(x, z, ...)] and the share of its length, inside box (elsewhere 1e6)"""
    s = W.sl(*box); X, Z = W.X[s].astype(float), W.Z[s].astype(float); best = np.full(X.shape, 1e6); at = np.zeros(X.shape)
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        dx, dz = b[0] - a[0], b[1] - a[1]; q = dx * dx + dz * dz
        if q < 1e-9: continue
        t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / q, 0, 1); d = np.hypot(X - a[0] - t * dx, Z - a[1] - t * dz); m = d < best
        best[m] = d[m]; at[m] = (L[i] + t[m] * (L[i + 1] - L[i])) / L[-1]
    D = np.full(W.H.shape, 1e6); A = np.zeros(W.H.shape); D[s] = best; A[s] = at
    return D, A
def blur(a, r):
    k = np.exp(-0.5 * (np.arange(-2 * r, 2 * r + 1) / r) ** 2); k /= k.sum()
    for ax in (0, 1):
        p = [(0, 0), (0, 0)]; p[ax] = (2 * r, 2 * r); b = np.pad(a, p, "edge"); c = np.zeros_like(a)
        for i, w in enumerate(k): c += w * (b[i:i + a.shape[0]] if ax == 0 else b[:, i:i + a.shape[1]])
        a = c
    return a

# ------------------------------------------------------------------ 1. the foot of the Wall
def foot(W):
    """from 78 at z >= -910 (the ridges: from their own foot) down to 66..70 at z -945..-975, then into the ground of the seed at z -1000,
    where the map of T-022 ended with a step of 12..15"""
    X, Z = W.X.astype(float), W.Z; nat = W.N.astype(float); c = nat
    for fn in (np.maximum, np.minimum):                          # cave mouths and wells of the seed up to 9 across (T-022 had buried them) stay buried
        for ax in (0, 1):
            for r in (1, 1, 2): c = fn(fn(c, np.roll(c, r, ax)), np.roll(c, -r, ax))
    nat = np.where(c - nat > 4, c, nat); low = blur(nat, 3)
    wall = smooth((X + 690) / 40) * smooth((190 - X) / 40)                      # 1 in front of the Wall, 0 in front of the ridges
    start = -912 * wall + -938 * (1 - wall) + 5 * perlin(X / 61, Z * 0 + 0.5, 5401)
    end = start - (44 + 12 * perlin(X / 83, Z * 0 + 0.5, 5402)) * wall - (54 - 4 * wall) * (1 - wall); end = np.maximum(end, -994)
    inner = np.where(low > 70, 70 + np.maximum(low - 78, 0) * (1 - wall), np.maximum(low, 66)) + 1.4 * P_(W, 23, 5403)
    k = smooth((-974 - Z) / 25.0); L = inner * (1 - k) + nat * k
    t = smooth((start - Z) / np.maximum(start - end, 1)) * smooth((751 - X) / 40.0); T = W.G + (L - W.G) * t
    m = (Z >= -1000) & (Z <= -905) & (X >= -1504) & (X <= 751)
    set_(W, m & (np.abs(T - W.G) > 0.5), T, F_FOOT, r=R_STONE)

# ------------------------------------------------------------------ 2. the ends of the northern ridge
def ridges(W):
    """x 752..1599 and -1600..-1505: the profile of the piece of T-022 goes on (crest 200..250), the bigger of it and the seed's ground,
    never over 280 past the seam; the difference at the seam fades out over 60 blocks"""
    X, Z = W.X, W.Z; zs = np.arange(-1000, -680)
    def prof(col, xs, seed):
        rows = slice(-1000 - W.z0, -680 - W.z0); base = col[rows].copy(); f = np.percentile(base, 20); shape = np.clip(blur(base[None, :], 4)[0] - f, 0, None); shape = shape / shape.max()
        crest = 224 + 24 * fbm1(len(xs), (97, 37, 13), seed); shift = 9 * fbm1(len(xs), (120, 41), seed + 3); out = np.zeros((len(zs), len(xs)))
        for j in range(len(xs)): out[:, j] = 78 + (crest[j] - 78) * np.interp(zs + shift[j], zs, shape, 0, 0)
        return out
    for name, xs, seam in (("east", np.arange(752, 1600), 751), ("west", np.arange(-1505, -1601, -1), -1504)):
        col = W.G[:, seam - W.x0]; T = prof(W.G[:, (640 if name == "east" else -1450) - W.x0], xs, 5411 if name == "east" else 5421)
        for j, x in enumerate(xs):
            xi = x - W.x0; g = W.G[:, xi]; t = np.full(W.h, -1e9); t[-1000 - W.z0:-680 - W.z0] = T[:, j]
            ridged = t + 17 * (crests(np.full(W.h, float(x)), W.Z[:, 0].astype(float), 52.0, 5431, 4) - 0.42) * np.clip((t - 90) / 60, 0, 1)
            F = np.minimum(np.maximum(g, np.where(t > 80, ridged, t)), np.maximum(g, 272))
            T[:, j] = F[-1000 - W.z0:-680 - W.z0]
        first = T[:, 0]; off = col[-1000 - W.z0:-680 - W.z0] - first
        for j, x in enumerate(xs):
            xi = x - W.x0; rows = slice(-1000 - W.z0, -680 - W.z0); k = 1 - smooth(j / 60.0); o = off if j < 2 else blur(off[None, :], max(1, min(12, j // 3)))[0]
            ends = smooth((zs + 1000) / 24.0) * smooth((-681 - zs) / 24.0); F = T[:, j] + o * k; F = np.minimum(F, np.maximum(280 + 14 * max(0, 1 - j / 14), W.G[rows, xi])); g0 = W.H[rows, xi]; F = g0 + (F - g0) * ends      # the foot at 78 runs out into the seed's ground at both ends
            m = (np.abs(F - W.G[rows, xi]) > 0.5) & (F >= ICE + 1); H = W.H[rows, xi]; H[m] = F[m]; W.H[rows, xi] = H; W.form[rows, xi] = np.where(m, F_RIDGE, W.form[rows, xi]); W.R[rows, xi] = np.where(m, R_NORTH, W.R[rows, xi])

# ------------------------------------------------------------------ 3. the edge of the world
def edge(W):
    """a strip 60 wide before the axes x +-1500 and z -1500: broken rows of hummocks (ice over water, rock on land) 8..20 high, higher in
    places; the row at the axis has no gap. The glacier has none: its northern edge is the edge of the world"""
    X, Z = W.X.astype(float), W.Z.astype(float); de, dw, dn = 1500 - X, X + 1500, Z + 1500
    d = np.minimum(np.minimum(de, dw), dn); corner = np.minimum(np.maximum(np.minimum(de, dw), 0), np.maximum(dn, 0)); d = d - 10 * np.clip(1 - corner / 60, 0, 1) * (corner < 60) * (corner > 0) * (d > 0) * (np.maximum(np.minimum(de, dw), dn) < 60)
    side = smooth((-945 - Z) / 40.0)                                               # the ridge takes over near the Wall
    gl = smooth((np.maximum(-196 - X, X - 76)) / 40.0); gl = np.where((de < 80) | (dw < 80), 1.0, gl)
    base = np.maximum(W.H, np.where(W.Wn != NONE, W.Wn, -1e9)); base = np.maximum(blur(base, 3), ICE)
    big = smooth((P_(W, 97, 5443) - 0.05) / 0.5); wob = 13 * P_(W, 63, 5441) + 5 * P_(W, 21, 5442) + 2 * P_(W, 8, 5445)
    row = np.abs(d - 13 - wob) / (9.5 + 3 * P_(W, 35, 5444)); h = np.maximum((14 + 9 * P_(W, 23, 5450) + 9 * big), 9.5) * np.clip(1 - row, 0, 1) ** 0.75       # the row without a gap
    env = smooth((66 - d) / 34.0) * smooth((d + 46) / 24.0); cr = crests(X, Z, 44.0, 5452, 4, 0.6)
    h = np.maximum(h, env * (34 * np.clip(cr - 0.40, 0, 1) * (0.8 + 0.8 * big) + 0.0)); h = h + np.where(h > 2, 2.0 * P_(W, 5, 5470), 0)
    h *= side * gl; m = (h > 1) & (d < 66) & (Z < -930)
    wet = (W.Wn != NONE) & (W.H < W.Wn)
    set_(W, m, base + h, F_EDGE, r=np.where(blur(wet.astype(float), 3) > 0.35, R_ICE, R_CRAG).astype(np.uint8))
    # pressure ridges far out on the ice of the sea, low and rare
    deep = wet & (edt(~wet, 24) > 10) & (d >= 60); q = 1 - np.abs(perlin(X / 47 + 0.6 * P_(W, 60, 5481), Z / 29, 5482)) * 9; q = np.clip(q, 0, 1) * smooth((P_(W, 71, 5483) - 0.05) / 0.3)
    hh = 5.5 * q * (0.8 + 0.5 * P_(W, 7, 5484)); m = deep & (hh > 1) & (np.hypot(X + 1050, Z + 1050) > 120)
    set_(W, m, W.Wn + hh, F_EDGE, r=R_ICE)

# ------------------------------------------------------------------ 4. the Field, the river
def field(W):
    x0, z0, w, d = FIELD; X, Z = W.X, W.Z; s = np.maximum(blur(np.maximum(W.N0, 60), 22), 65.0)
    inside = np.minimum(np.minimum(X - x0, x0 + w - 1 - X), np.minimum(Z - z0, z0 + d - 1 - Z)) + 0.0
    k = smooth((inside + 5 * P_(W, 27, 5501) - 2) / 22.0) * (inside > 0)
    T = s + np.clip((W.H - s) * 0.25, -2, 2) + 1.0 * P_(W, 19, 5502); T = W.H + (T - W.H) * k; W.field_s = s; W.field_in = inside
    set_(W, (k > 0) & (np.abs(T - W.H) > 0.5), T, F_FIELD, r=R_STONE)
def river_line(W, pts, seed, calm_all=False):
    p = polyline([(x, z, 0) for x, z in pts], 2.0); n = len(p); nz = 6 * fbm1(n, (34, 13), seed); out = []
    for i, (x, z, _) in enumerate(p):
        a, b = p[max(0, i - 3)], p[min(n - 1, i + 3)]; L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        near = min([max(abs(x - bx - 0.5) - 7, abs(z - bz - 1.5) - 7, 0) for bx, bz in W.pad_xz] + [W.calm(x, z)]); k = float(smooth((near - 4) / 26.0)) * min(1, i / 8, (n - 1 - i) / 8)
        out.append((x - (b[1] - a[1]) / L * nz[i] * k, z + (b[0] - a[0]) / L * nz[i] * k))
    return out
def river(W):
    """ice on y 62, 4..6 of water under it, 8..14 wide, banks 1:2"""
    X, Z = W.X, W.Z; W.river = np.zeros(W.H.shape, bool); W.rd = np.full(W.H.shape, 1e6)
    for i, (pts, box) in enumerate(((RIVER, (-960, -1180, 260, -900)), (RIVER_E, (300, -1240, 560, -1090)))):
        ln = river_line(W, pts, 5511 + i); D, A = line_dist(W, ln, box); half = 5.4 + 1.3 * P_(W, 37, 5521) + 0.5 * P_(W, 9, 5522); half = np.clip(half, 4.2, 6.9)
        if i == 0: half = half * smooth(A * 26 + 0.35)                       # the source: a narrow head
        lim = np.minimum(W.pid["trace_1"]["dist"] - 3.6, 99)                 # the banks keep off the trace of the band and the pads
        for x1, z1, x2, z2 in W.pad_boxes: lim = np.minimum(lim, rect_dist(W, x1, z1, x2 - x1 + 1, z2 - z1 + 1) - 7)
        near_ = D + lim; half = np.where(D < 30, np.minimum(half, np.maximum(near_, 4.0)), half)          # along the bank: distance axis -> place minus the gap
        half = np.maximum(half, 3.0); e = D - half; W.lines = getattr(W, "lines", []) + [ln]; W.rd = np.minimum(W.rd, e)
        dep = 1 + np.clip(-e * 1.6, 0, 4.2) + 0.8 * P_(W, 11, 5523); bed = ICE - np.clip(np.round(dep), 1, 6)
        bank = ICE + 1 + np.maximum(e, 0) / 2.0 + 1.6 * np.maximum(e - 18, 0) + 0.5 * P_(W, 9, 5524); T = np.where(e <= 0, np.minimum(bed, np.where(W.Wn != NONE, W.G, 1e9)), np.minimum(W.H, W.H + (np.minimum(W.H, bank) - W.H) * (1 - smooth((e - 20) / 34.0))))      # further out the valley runs out in the face of the ridge: no cut at its edge
        T = np.where((e > 0) & (e < 3.5) & (W.Wn == NONE), np.maximum(T, ICE + 1), T)
        m = (e <= 0) | ((e < 60) & (np.abs(T - W.H) > 0.5)); set_(W, m, T, F_RIVER, r=R_STONE); W.river |= (e <= 0) & W.free

SPITS = [((-46, -1214), (-54, -1254)), ((-788, -1122), (-784, -1174))]
def spits(W):
    """necks of land over two straits of the seed's lakes: the trails to the glacier and to the Tower cross the ice once, on the river"""
    for a, b in SPITS:
        D, A = line_dist(W, [a, b], (min(a[0], b[0]) - 60, min(a[1], b[1]) - 40, max(a[0], b[0]) + 60, max(a[1], b[1]) + 40)); e = D - 9 - 5 * P_(W, 17, 5611) - 2 * P_(W, 7, 5612)
        T = ICE + 2 + 0.8 * P_(W, 13, 5613) - np.clip(e, 0, None) * 0.7; m = (D < 40) & (T > W.H + 0.5) & (T >= ICE - 5) & (W.Wn != NONE) & ~W.river; set_(W, m, T, F_SPIT, r=R_STONE)

# ------------------------------------------------------------------ 5. the massifs
def rime(W):
    """the hill of the town: at the rim the ground round it, 120 in the middle, terraces of 6 with rounded risers; higher ground stays"""
    cx, cz, R, top = HILL; X, Z = W.X, W.Z; r = np.hypot(X - cx, Z - cz); g = np.clip(blur(W.H, 9), 62, 79)
    q = np.clip(1 - (r + 4 * P_(W, 31, 5531) * np.clip((R - r) / 20, 0, 1)) / R, 0, 1); lin = np.clip(q / 0.86, 0, 1); rise = (lin * 0.35 + 0.65 * smooth(lin)) * (top - g)
    st = 6.0 + 1.6 * P_(W, 58, 5532); b = (g + rise + 5.0 * P_(W, 46, 5533) + 1.6 * P_(W, 13, 5534)) / st; f = b - np.floor(b)            # benches of uneven height that run into one another
    ter = st * (np.floor(b) + smooth((f - 0.30) / 0.52)) - 5.0 * P_(W, 46, 5533) - 1.6 * P_(W, 13, 5534) * 0.6; k = smooth(q / 0.16) * (0.25 + 0.75 * smooth((P_(W, 27, 5535) + 0.55) / 0.5))
    T = (g + rise) * (1 - k) + ter * k; T = np.minimum(T, top); k1 = smooth((20 - r) / 9.0); T = T * (1 - k1) + top * k1; k0 = smooth(q / 0.10); T = W.H * (1 - k0) + T * k0
    set_(W, (r < R) & (T > W.H + 0.5), T, F_RIME, r=R_CRAG)
def gorge_axis():
    (x0, z0), (x1, z1) = GORGE; out = []
    for i in range(0, 101):
        t = i / 100; w = 7 * math.sin(2 * math.pi * 1.5 * t + 0.6) * min(1, t * 5, (1 - t) * 5); L = math.hypot(x1 - x0, z1 - z0); out.append((x0 + (x1 - x0) * t - (z1 - z0) / L * w, z0 + (z1 - z0) * t + (x1 - x0) / L * w))
    return out
def path(W):
    """the gorge of the Path of the Dead: floor 12..20 wide, y 75 -> 95, walls nearly sheer up to 140, outer slopes about 1.3 : 1"""
    ax = gorge_axis(); W.gorge = ax; D, A = line_dist(W, ax, (130, -1360, 450, -880)); X, Z = W.X, W.Z
    fy = GORGE_Y[0] + (GORGE_Y[1] - GORGE_Y[0]) * np.clip(A * 1.06 - 0.03, 0, 1); hw = 7.6 + 1.3 * P_(W, 33, 5541) + 0.6 * P_(W, 9, 5542); hw = np.clip(hw, 6, 10)
    end = (Z < -1250) | ((A >= 0.999)); mouth = smooth(A / 0.20); W.gorge_fy = fy
    crest = fy + 14 + (140 - fy - 14) * mouth + 5 * P_(W, 27, 5543) * mouth; wallw = 2.0 + 0.16 * (crest - fy)              # nearly sheer: 6 up for 1
    e = D - hw; inner = fy + np.clip(e, 0, None) / np.maximum(wallw, 1) * (crest - fy) + 1.6 * P_(W, 6, 5544) * (e > 1); lip = 5 + 3 * P_(W, 21, 5545)
    out = crest - 1.3 * np.maximum(e - wallw - lip, 0) + 10 * (crests(X.astype(float), Z.astype(float), 38.0, 5546, 3) - 0.45) * np.clip((e - wallw) / 14, 0, 1)
    T = np.where(e <= 0, fy, np.minimum(inner, out))
    for cx, cz, y, r in ((214, -958, 71, 24), (240.5, -948.5, 72, 11)):                          # the camp of the scouts and the pad of bonfire 28 at the mouth
        T = np.minimum(T, y + 1.5 * np.maximum(np.hypot(X - cx, Z - cz) - r, 0)) if r > 20 else np.where(e > 0, np.minimum(T, y + 2.2 * np.maximum(np.maximum(np.abs(X - cx), np.abs(Z - cz)) - r, 0)), T)
    floor = (e <= 0) & (A > 0) & (A < 1)
    m = floor | ((D < 1e5) & (T > W.H + 0.5) & ~((A <= 0) & (Z > -958)))
    cw = np.hypot(X - 320, Z + 1250) <= 11; T = np.where(cw, 95, T); m |= cw                       # the end of the Path: level for bonfire 29
    river = getattr(W, "river"); T = np.where(river & (T < 74), W.H, T)                            # where the river goes under the rock: a blank wall
    set_(W, m & ~(river & (T < 74)), T, F_PATH, r=R_CRAG); W.floor = floor | cw
def circle(W):
    """the massif of the Circle: plateau y 150, peaks up to 200 round it, the causeway from the end of the gorge"""
    X, Z = W.X.astype(float), W.Z.astype(float); q = np.hypot((X - 630) / 136, (Z + 1290) / 116) + 0.10 * P_(W, 45, 5551) + 0.04 * P_(W, 15, 5552); t = np.clip(1 - q, 0, 1)
    cr = crests(X, Z, 62.0, 5553, 4); T = 60 + 150 * np.clip(t / 0.62, 0, 1) ** 0.9 * (0.50 + 0.62 * cr); T = np.minimum(T, 200 + 0.0 * T)
    dd = np.maximum(rect_dist(W, *PLATEAU) - np.clip(5 + 9 * P_(W, 24, 5554) + 3 * P_(W, 8, 5555), 0, 13), 0); W.plateau = dd <= 0
    T = np.clip(T, PLATEAU_Y - 1.4 * dd, PLATEAU_Y + 2.6 * dd)
    m = (T > W.H + 0.5) & (np.abs(X - 630) < 175) & (np.abs(Z + 1290) < 150); set_(W, m, T, F_CIRCLE, r=R_CRAG)
    cw = polyline(CAUSEWAY, 3.0); D, A = line_dist(W, cw, (290, -1400, 620, -1160)); ys = np.interp(A, np.linspace(0, 1, len(cw)), [p[2] for p in cw]); W.causeway = cw
    hw = 7 + 1.2 * P_(W, 25, 5561); e = D - hw; side = ys - 1.35 * np.maximum(e, 0) + 5 * P_(W, 14, 5562) * np.clip(e / 6, 0, 1); lid = ys + 2.2 * np.maximum(e, 0)
    T = np.where(e <= 0, ys, np.clip(W.H, side, np.maximum(lid, side))); near = (D < 90) & ~W.floor & ~W.plateau
    near &= ~((W.form == F_PATH) & (T > W.H)) | (e <= 0)
    set_(W, near & (np.abs(T - W.H) > 0.5) & ((T > W.H) | (e < 26)), T, F_CIRCLE, r=R_CRAG); W.causeway_top = (e <= 0) & (D < 1e5)
def glacier(W):
    """ice from 100 at the tongue to 180 at the northern edge, sheer sides, cracks 1..3 deep"""
    x0, z0, w, d = GLACIER; X, Z = W.X.astype(float), W.Z.astype(float); half = np.interp(Z, [-1480, -1440, -1400, -1372, -1358], [100, 97, 86, 62, 34]) + 11 * P_(W, 37, 5571) + 4 * P_(W, 13, 5572)
    sx = np.abs(X + 60 - 7 * P_(W, 70, 5579)) - half; sz = np.maximum(Z + 1359 + 5 * P_(W, 29, 5570), -1482 - Z + 4 * P_(W, 17, 5569)); sd = np.where((sx > 0) & (sz > 0), np.hypot(np.maximum(sx, 0), np.maximum(sz, 0)), np.maximum(sx, sz))
    top = 100 + 80 * np.clip((-1360 - Z) / 120, 0, 1) ** 1.05 + 5 * P_(W, 43, 5573) + 1.5 * P_(W, 12, 5574);
    cr = np.abs(perlin(X / 58 + 0.35 * P_(W, 40, 5575), Z / 15, 5576)); open_ = smooth((P_(W, 38, 5580) + 0.10) / 0.3)                         # cracks across the flow, broken off here and there
    top = top - np.where(sd < -5, np.clip((0.07 * open_ - cr) * 60, 0, 3), 0); top = np.clip(top, 97, 181)
    T = np.where(sd <= 0, top, top - (3.4 + 1.8 * P_(W, 19, 5577)) * sd + 3 * P_(W, 6, 5578))
    r = np.hypot(X + 59.5, (Z + 1343.5) * 1.1) + 5 * P_(W, 17, 5590) + 2 * P_(W, 6, 5589); T = np.minimum(T, 64 + 0.62 * np.maximum(r - 12, 0) + 4.5 * np.maximum(r - 36 - 5 * P_(W, 23, 5588), 0))     # a round bay of the tongue at bonfire 31
    m = (T > W.H + 0.5) & (sd < 60)
    set_(W, m, T, F_GLACIER, r=R_ICE); W.glacier = m & (sd <= 0)
def tower(W):
    """the pillar of the Frost Tower: sheer from 80 to 170, the top level; a low scree round it"""
    x0, z0, w, d = TOWER; r = rect_dist(W, x0, z0, w, d); dx, dz = np.abs(W.X + 820) - 11, np.abs(W.Z + 1240) - 11
    sd = np.hypot(np.maximum(dx, 0), np.maximum(dz, 0)) - 9.5 + 1.5 * P_(W, 11, 5581) + 0.8 * P_(W, 5, 5582); body = (sd <= 0) & (r <= 0)          # corners broken, the faces reach the 40x40
    T = np.where(body, TOWER_Y, 81 - 1.25 * np.maximum(sd, 0) + 1.5 * P_(W, 7, 5583)); m = body | ((T > W.H + 0.5) & (sd < 24)); set_(W, m, T, F_TOWER, r=R_ICY); W.pillar = body
def fort(W):
    """a low rock massif up to 110 with a dead-end gorge 8 wide from the south"""
    cx, cz = FORT; X, Z = W.X.astype(float), W.Z.astype(float); q = np.hypot((X - cx) / 62, (Z - cz) / 50) + 0.13 * P_(W, 27, 5591) + 0.05 * P_(W, 9, 5592); t = np.clip(1 - q, 0, 1)
    T = 66 + 46 * np.clip(t / 0.5, 0, 1) ** 0.75 * (0.72 + 0.42 * crests(X, Z, 34.0, 5593, 3)); T = np.minimum(T, 110); g0 = 69
    ax = cx + 4 * np.sin((Z - cz) / 13.0); in_g = (np.abs(X - ax) <= 4) & (Z > cz - 6) & (Z < cz + 70); e = np.maximum(np.abs(X - ax) - 4, np.maximum(cz - 5 - Z, 0)); e = np.where(Z < cz + 70, e, 99)
    T = np.where(in_g, g0, np.minimum(T, g0 + 5 * e)); m = ((T > W.H + 0.5) | (in_g & (W.H > g0) & (q < 1.1))) & (q < 1.15); set_(W, m, T, F_FORT, r=R_CRAG)
def lake(W):
    """the Hermit's lake 120x90: ice on 62, 4 of water, solid rock under the bed down to y 20"""
    cx, cz, a, b = LAKE; q = np.hypot((W.X - cx) / a, (W.Z - cz) / b) + 0.05 * P_(W, 23, 5601) + 0.025 * P_(W, 8, 5602); e = (q - 0.97) * b
    dep = np.clip(1 + (-e) / 2.2, 1, 5); T = np.where(e <= 0, ICE - np.round(dep), np.clip(W.H, ICE + 1, ICE + 1 + np.maximum(e, 0) / 2.0 + 0.6 * P_(W, 9, 5603)))
    m = (e <= 0) | ((e < 26) & (np.abs(T - W.H) > 0.5) & ~((e > 7) & (W.Wn != NONE))); set_(W, m, T, F_LAKE, r=R_STONE); W.Fdeep[(e <= 0) & W.free] = 20; W.lake = (e <= 0)

# ------------------------------------------------------------------ 6. keep, level places, water, surface
def keep(W):
    for p in W.plots:
        if p["mark"] == "keep" and not p["under"]:
            k = smooth(p["dist"] / 10.0); big = p["id"] == "ice_spikes"
            ex = np.isin(W.form, (F_RIVER, F_CIRCLE, F_FOOT)) if big else np.zeros(W.H.shape, bool)         # the channel is allowed there
            m = (p["dist"] < (0.5 if big else 10)) & ~ex & (W.form != F_NONE); W.H[m] = W.G[m] + (W.H[m] - W.G[m]) * k[m]; W.form[m & (p["dist"] <= 0)] = F_NONE
        if p["mark"] == "flat":
            s = p["dist"] <= 0; wl = W.Wn[s]; y = float(np.round(np.median(W.H[s]))); y = max(y, ICE + 2); p["y"] = int(y); k = 1 - smooth(p["dist"] / 12.0); m = p["dist"] < 12
            T = W.H + (y - W.H) * k; set_(W, m & (np.abs(T - W.H) > 0.01), T, F_FLAT, r=R_STONE)
def water(W):
    """touched columns below the ice level hold water up to 62 where they belong to the river, a lake or join natural water; dry hollows
    next to water are filled with earth to its level (nothing pours out)"""
    def around(a, fn=np.maximum):
        mx = a.copy()
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): mx = fn(mx, np.roll(np.roll(a, dz, 0), dx, 1))
        return mx
    wet = W.touch & (W.H < ICE); W.Wset[wet] = ICE; W.Wset[W.touch & (W.H >= ICE)] = NONE
    n = 0
    for _ in range(60):
        cur = np.where(W.touch, W.Wset, W.Wn).astype(float); cur[cur == NONE] = -1e9; mx = around(cur)
        near = around(np.where(W.touch, 1.0, 0.0)) > 0
        leak = W.free & near & (np.where(W.touch, W.Wset, W.Wn) == NONE) & (mx > W.H + 0.5)
        if not leak.any(): break
        W.H[leak] = mx[leak] + 0; W.touch |= leak; W.form[leak & (W.form == F_NONE)] = F_FLAT; W.Wset[leak] = NONE; n += int(leak.sum())
    print(f"water: {int(wet.sum())} columns under the ice of 62, {n} dry columns next to water raised to it")
def surface(W):
    gy, gx = np.gradient(W.H); sl = np.maximum(np.abs(gx), np.abs(gy)); sl = np.maximum(sl, np.hypot(gx, gy)); t = W.touch
    s = np.where(sl > 1.05, S_CRAG, np.where((W.H > 120), S_CAP, S_NORTH)); s = np.where((W.form == F_RIDGE), np.where(W.H >= 200, S_SNOW, np.where((sl < 1) & (W.H < 140), S_GRASS, S_ROCK)), s)
    s = np.where((W.R == R_ICE), S_ICE, s); s = np.where(W.Wset != NONE, S_BED, s); W.S[t] = s[t].astype(np.uint8); W.slope = sl
def relief(W):
    foot(W); W.N0 = np.where(W.form == F_FOOT, W.H, W.G); ridges(W); edge(W); W.G1 = W.H.copy(); field(W); river(W); spits(W); lake(W); fort(W); rime(W); path(W); circle(W); glacier(W); tower(W); keep(W)
    W.touch = W.free & ((np.abs(W.H - W.G) > 0.5) | (W.form == F_LAKE) | (W.form == F_RIVER) & W.river | (W.form == F_FLAT) & (np.abs(W.H - W.G) > 0.5)); W.H = np.where(W.touch, np.round(W.H), W.G)
    water(W); surface(W)
    for f in range(1, len(FORMS)):
        m = W.touch & (W.form == f)
        if m.any(): print(f"   {FORMS[f]:<8} {int(m.sum()):>7} columns, y {int(W.H[m].min())}..{int(W.H[m].max())}, up {int((W.H - W.G)[m].max())}, down {int((W.G - W.H)[m].max())}")
