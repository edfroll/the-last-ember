#!/usr/bin/env python3
"""T-047: the seated gods of the sea: two on the southern shore of the isle (height 14, the head a piece of its own in two states), two giants
beside the gate of the temple (height 21, the same faces). One body of simple solids, sampled block by block (as harbor_colossus.py).
Local frame: f = out of the chest, u = up from the soles, s = to its left; drawn 14 high.

  python3 tools/build/isle_gods.py [dir]   an offline look at both"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from castle_build import PatchMix, vnoise3
import isle_plan as P
V = lambda *a: np.array(a, float)
SKIN = PatchMix({"prismarine_bricks": 76, "prismarine": 24}, 4710)
CLOTH = PatchMix({"dark_prismarine": 94, "prismarine": 6}, 4711)
SEAT = PatchMix({"prismarine": 82, "dark_prismarine": 18}, 4712)
GSKIN = PatchMix({"prismarine_bricks": 58, "prismarine": 42}, 4713); GCLOTH = PatchMix({"dark_prismarine": 94, "deepslate_tiles": 6}, 4714); GSEAT = PatchMix({"deepslate_bricks": 62, "deepslate_tiles": 26, "dark_prismarine": 12}, 4715)
DARK = "minecraft:polished_deepslate"; EYE = "minecraft:sea_lantern"
HEAD0 = 9.6                                            # from here up it is the head piece
FRONT = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}


def cap(p, a, b, ra, rb):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t[..., None] * ab), axis=-1) - (ra + (rb - ra) * t)
def ell(p, c, r): q = (p - c) / r; return (np.linalg.norm(q, axis=-1) - 1) * min(r)
def box(p, c, h, r=0.0): q = np.abs(p - c) - (h - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def body(p):
    d = np.full(p.shape[:-1], 99.0); m = np.zeros(p.shape[:-1], int); f, u, s = p[..., 0], p[..., 1], p[..., 2]
    def add(q, k): nonlocal d, m; m = np.where(q < d, k, m); d = np.minimum(d, q)
    add(box(p, V(-1.9, 2.0, 0), V(2.5, 2.05, 4.0)), 3)                                          # the seat, its low back
    add(box(p, V(-3.9, 4.2, 0), V(0.62, 4.2, 4.0)), 3)
    for k in (-1, 1):
        add(box(p, V(4.4, 0.4, 1.9 * k), V(1.5, 0.75, 1.1)), 1)                                   # feet, shins, thighs
        add(cap(p, V(3.6, 0.8, 1.9 * k), V(3.1, 4.6, 1.9 * k), 1.15, 1.25), 1); add(cap(p, V(2.9, 4.7, 1.9 * k), V(-1.2, 5.0, 1.9 * k), 1.35, 1.6), 2)
        add(cap(p, V(-1.2, 8.9, 2.6 * k), V(-0.5, 6.4, 3.5 * k), 1.35, 1.05), 1); add(cap(p, V(-0.5, 6.4, 3.5 * k), V(2.9, 6.2, 2.1 * k), 1.0, 0.85), 1)      # the arms, the hands on the knees
    add(box(p, V(2.3, 3.0, 0), V(1.2 + 0.0, 2.2, 1.9)), 2)                                        # the cloth between the shins
    add(ell(p, V(-1.4, 7.0, 0), V(2.0, 3.4, 3.0)), 2); add(cap(p, V(-1.3, 8.6, -2.3), V(-1.3, 8.6, 2.3), 1.55, 1.55), 1); add(cap(p, V(-1.1, 9, 0), V(-0.9, 10.4, 0), 1.4, 1.3), 1)
    return d, m


def head(p):
    """the same frame; (0, HEAD0) = the neck"""
    d = np.full(p.shape[:-1], 99.0); m = np.zeros(p.shape[:-1], int); q = p - V(-0.9, 0, 0); f, u, s = q[..., 0], q[..., 1], q[..., 2]
    def add(a, k): nonlocal d, m; m = np.where(a < d, k, m); d = np.minimum(d, a)
    add(ell(q, V(0, 11.7, 0), V(2.45, 2.35, 2.45)), 1)
    add(box(q, V(1.9, 9.9, 0), V(1.1, 1.3, 1.45)), 2)                                             # the beard
    add(box(q, V(2.35, 11.4, 0), V(0.75, 0.9, 0.5)), 1)                                           # the nose
    add(np.maximum(np.abs(np.hypot(f, s) - 2.35) - 0.62, np.abs(u - 13.1) - np.where((np.abs(f) < 0.6) | (np.abs(s) < 0.6), 0.95, 0.45)), 2)      # a low crown
    eye = (np.abs(np.abs(s) - 1.0) < 0.52) & (np.abs(u - 11.5) < 0.52) & (f > 1.0) & (f < 2.6); m = np.where(eye & (f > 0.9), 9, m); d = np.where(eye, -1, d)
    front = (np.abs(np.abs(s) - 1.0) < 0.52) & (np.abs(u - 11.5) < 0.52) & (f >= 2.05); d = np.where(front, 9.0, d)
    return d, m


def turn(face): fx, fz = FRONT[face]; return np.array([[fx, 0, fz], [0, 1, 0], [fz, 0, -fx]], float)      # world -> local (f, u, s = f x up)


def sample(fn, X, Y, Z, face, scale, r):
    """{(x, y, z): kind}; (X, Z) the middle cell, Y the first level, `scale` = (f, u, s)"""
    G = np.stack(np.meshgrid(np.arange(-r, r + 1), np.arange(0, int(14 * scale[1] + 1.5)), np.arange(-r, r + 1), indexing="ij"), -1); W = G + V(0, 0.5, 0)
    d, m = fn((W @ turn(face).T) / V(*scale)); return {(int(X + G[i][0]), int(Y + G[i][1]), int(Z + G[i][2])): int(m[i]) for i in zip(*np.nonzero(d <= 0))}


def paint(c, giant, sea=None):
    out = {}; pal = {1: GSKIN, 2: GCLOTH, 3: GSEAT} if giant else {1: SKIN, 2: CLOTH, 3: SEAT}
    for (x, y, z), k in c.items():
        s = EYE if k == 9 else pal[k].at(x, y, z)
        if k != 9 and (x, y + 1, z) not in c and vnoise3(x, y, z, 2.6, 4716) > (0.50 if k == 3 else 0.66) and (not giant): s = "minecraft:moss_block"
        if giant and k != 9 and (x, y + 1, z) not in c and vnoise3(x, y, z, 2.6, 4717) > (0.6 if k == 3 else 0.74): s = "minecraft:dead_%s_coral_block" % ("tube" if vnoise3(x, 1, z, 3, 4718) < 0.5 else "brain")
        out[(x, y, z)] = s
    return out


def cut(c, y0, up): return {q: k for q, k in c.items() if (q[1] >= y0) == up}


def god(side):
    """-> the body {cell: state}, the heads {"east": {...}, "west": {...}}; both heads fill the same box"""
    _, X, Z = next(g for g in P.GODS if g[0] == side); yh = P.GY + 10; sc = (1, 1, 1)
    b = cut(sample(body, X, P.GY, Z, "south", sc, 7), yh, False); H = {}
    for f in ("east", "west"): H[f] = cut(sample(head, X, P.GY, Z - 1, f, sc, 5), yh - 1, True)
    b = {q: k for q, k in b.items() if q not in H["east"] and q not in H["west"]}; al = set(H["east"]) | set(H["west"]); return paint(b, False), {f: {**{q: P.AIR for q in al}, **paint(h, False)} for f, h in H.items()}


def giant(side):
    _, X, Z = next(g for g in P.GIANTS if g[0] == side); sc = (0.86, 1.5, 0.98); c = sample(body, X, P.TFL + 1, Z, "north", sc, 6); h = sample(head, X, P.TFL + 1, Z, "north", (0.95, 1.5, 0.98), 6)
    c = {**c, **h}; return paint({q: k for q, k in c.items() if X - 4 <= q[0] <= X + 4 and Z - 4 <= q[2] <= Z + 4}, True)


if __name__ == "__main__":
    from harbor_colossus import views
    import harbor_plan; harbor_plan.colour = P.colour
    d = sys.argv[1] if len(sys.argv) > 1 else "/tmp"; b, H = god("w"); views({**b, **{q: s for q, s in H["east"].items() if s != P.AIR}}, os.path.join(d, "god.png"), 14); g = giant("w"); views(g, os.path.join(d, "giant.png"), 14)
    for n, c in (("god", {**b, **H["east"]}), ("giant", g)): A = np.array(list(c)); print(n, len(c), A.min(0), A.max(0))
