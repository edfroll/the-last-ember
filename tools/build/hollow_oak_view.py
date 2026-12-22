#!/usr/bin/env python3
"""T-038: is the Hollow Oak hidden from the trails of T-022? Blocks of the saved world (the see-through list of cemetery_view.py: air,
plants, glass, fences, walls, slabs, stairs, chains... do not block; full blocks and leaves do), read fast with numpy.
Rays from the eye (feet + 1.62, the feet of the trail's profile in r1.json) on every cell of a trail of T-022 within 96 (horizontal) of
the oak's axis to the top of its trunk (HQ T-038, 1: >= 90 % of them must end in leaves or ground before it). The blocks of the place
itself (the oak, its roots, the seam) do not count: a ray that reaches them has reached the oak.
Also the first pendant (HQ T-038, 4): seen from at least one trail cell (a clear ray from the eye to it).
  python3 tools/build/hollow_oak_view.py          (server stopped or after save-all) -> numbers, OK / CHECK
  python3 tools/build/hollow_oak_view.py --played  the norm of a world players were in (HQ T-040: leaves decay, >= 80 %; right after the build >= 90 %)"""
import json, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fens_scan as FS
from cemetery_view import CLEAR
ROOT = FS.ROOT
OUT = os.path.join(ROOT, "server/build/r1")
RADIUS = 96; NEED = 0.80 if "--played" in sys.argv else 0.90; EYE = 1.62


def grid(box, y1, y2, world=None):
    """(bool array [y, z, x] of blocking blocks, x1, z1, y1) of the box of the saved overworld"""
    world = world or os.path.join(ROOT, "server/world")
    x1, z1, x2, z2 = box
    A = np.zeros((y2 - y1 + 1, z2 - z1 + 1, x2 - x1 + 1), bool)
    cache = {}
    for rx in range(x1 // 512, x2 // 512 + 1):
        for rz in range(z1 // 512, z2 // 512 + 1):
            path = os.path.join(world, "dimensions/minecraft/overworld/region", "r.%d.%d.mca" % (rx, rz))
            if not os.path.exists(path): continue
            for c in FS.sb.chunks(path):
                cx, cz = c.get("xPos"), c.get("zPos")
                if cx is None or cx * 16 + 15 < x1 or cx * 16 > x2 or cz * 16 + 15 < z1 or cz * 16 > z2: continue
                for s in c.get("sections", []):
                    sy = s.get("Y")
                    if sy is None or sy * 16 + 15 < y1 or sy * 16 > y2: continue
                    bs = s.get("block_states") or {}; pal = bs.get("palette", [])
                    if not pal: continue
                    names = [p if isinstance(p, str) else (p.get("id") or p.get("Name") or p.get("")) for p in pal]
                    blk = np.array([cache.setdefault(n, not CLEAR.match(n or "")) for n in names], bool)
                    if not blk.any(): continue
                    data = bs.get("data") or []
                    if len(pal) == 1 or not data: cube = np.full(4096, blk[0])
                    else:
                        bits = max(4, (len(pal) - 1).bit_length()); per = 64 // bits
                        v = np.array([d & ((1 << 64) - 1) for d in data], dtype=np.uint64)
                        sh = np.arange(per, dtype=np.uint64) * np.uint64(bits)
                        idx = ((v[:, None] >> sh[None, :]) & np.uint64((1 << bits) - 1)).reshape(-1)[:4096].astype(np.int64)
                        cube = blk[idx]
                    cube = cube.reshape(16, 16, 16)                       # y, z, x
                    ya, za, xa = sy * 16, cz * 16, cx * 16
                    ly0, ly1 = max(y1, ya), min(y2, ya + 15); lz0, lz1 = max(z1, za), min(z2, za + 15); lx0, lx1 = max(x1, xa), min(x2, xa + 15)
                    if ly0 > ly1 or lz0 > lz1 or lx0 > lx1: continue
                    A[ly0 - y1:ly1 - y1 + 1, lz0 - z1:lz1 - z1 + 1, lx0 - x1:lx1 - x1 + 1] = cube[ly0 - ya:ly1 - ya + 1, lz0 - za:lz1 - za + 1, lx0 - xa:lx1 - xa + 1]
    return A, x1, z1, y1


def trail_eyes():
    """[(x, y, z)] the eyes on every cell of every trail of T-022 (r1.json prof: cell centre and feet)"""
    d = json.load(open(os.path.join(OUT, "r1.json"))); out = []
    for t in d["trails"] + d.get("spurs", []):
        for p in t.get("prof", []): out.append((p[0], p[2] + EYE, p[1]))
    return np.array(out, float)


def blocked(G, eyes, target, ignore=None, step=0.2, skip_end=0.6):
    """bool per eye: the ray from it to target hits a blocking block (outside the ignore rect (x1, z1, x2, z2)) before the target"""
    A, x1, z1, y1 = G
    e = np.asarray(eyes, float); t = np.asarray(target, float)
    d = t[None, :] - e; L = np.linalg.norm(d, axis=1)
    n = int(np.ceil(L.max() / step)) + 1
    s = np.arange(n) * step                                              # distance along the ray
    out = np.zeros(len(e), bool)
    for a in range(0, len(e), 256):
        ee, dd, LL = e[a:a + 256], d[a:a + 256], L[a:a + 256]
        P = ee[:, None, :] + dd[:, None, :] * (s[None, :, None] / LL[:, None, None])
        ok = (s[None, :] >= 0.4) & (s[None, :] <= LL[:, None] - skip_end)
        xi = np.floor(P[..., 0]).astype(int); yi = np.floor(P[..., 1]).astype(int); zi = np.floor(P[..., 2]).astype(int)
        inb = ok & (yi >= y1) & (yi < y1 + A.shape[0]) & (zi >= z1) & (zi < z1 + A.shape[1]) & (xi >= x1) & (xi < x1 + A.shape[2])
        if ignore is not None:
            inb &= ~((xi >= ignore[0]) & (xi <= ignore[2]) & (zi >= ignore[1]) & (zi <= ignore[3]))
        hit = np.zeros(inb.shape, bool)
        hit[inb] = A[yi[inb] - y1, zi[inb] - z1, xi[inb] - x1]
        out[a:a + 256] = hit.any(axis=1)
    return out


def near(eyes, x, z, r=RADIUS):
    return eyes[np.hypot(eyes[:, 0] - x, eyes[:, 2] - z) <= r]


def main():
    meta = json.load(open(os.path.join(OUT, "hollow_oak.json")))
    o = meta["oak"]; cx, cz = o["axis"]; top = o["top_point"]
    eyes_all = trail_eyes(); eyes = near(eyes_all, cx, cz)
    p1 = meta["pendants"][0]
    box = (int(cx) - RADIUS - 4, int(cz) - RADIUS - 4, int(cx) + RADIUS + 4, int(cz) + RADIUS + 4)
    G = grid(box, 40, 230)
    bl = blocked(G, eyes, top, ignore=tuple(o["ignore"]))
    frac = float(bl.mean()) if len(bl) else 1.0
    print("hollow_oak_view: top of the trunk %s: %d trail cells within %d, %d rays blocked (%.1f %%, HQ >= %d %%)"
          % (top, len(eyes), RADIUS, int(bl.sum()), 100 * frac, int(100 * NEED)))
    pe = near(eyes_all, p1["x"], p1["z"], 40)
    pv = ~blocked(G, pe, (p1["x"], p1["y"], p1["z"]), skip_end=0.3) if len(pe) else np.zeros(0, bool)
    print("hollow_oak_view: the first pendant %.1f %.1f %.1f: seen from %d of %d trail cells within 40 (nearest trail %.1f)"
          % (p1["x"], p1["y"], p1["z"], int(pv.sum()), len(pe), p1.get("trail_dist", -1)))
    ok = frac >= NEED and pv.any()
    print("OK" if ok else "CHECK"); sys.exit(0 if ok else 1)


if __name__ == "__main__": main()
