#!/usr/bin/env python3
"""T-041: the frame of the Ring Mountains and the Misty Shore (Р2): the sea and the coast, the northern massif with the chasm and the
gorges, the Watch ridge, the Р2 part of the Rust Rift with the fjord, bonfire pads, trails, the niche of the shortcut door, signposts.

  python3 tools/build/r2.py [build]   -> server/build/r2/: terrain.bin (tools/terrain.sh apply), r2.txt (tools/blockwriter.sh apply), r2.json,
                                         ground.npz (the truth of the ground for the places of Р2, see below), docs/reports/T-041/r2_plan.png,
                                         rows of Р2 in bonfires/bonfires.txt, death/urns.txt, gates/gates.txt
  python3 tools/build/r2.py relief    -> only the relief (server/build/r2/relief.npz), no trails and files: for work on the forms
Input: server/build/r2/base.bin   scan of the world after the frame and the places of Р1 (r2_apply.sh makes it once; kept for re-runs)
       tools/build/r2_plots.txt   places of Р2 with the marks keep / rough / mixed
Written: columns with x <= -700 (the pad of bonfire 12 at x -700 and its slope up to x -688), z >= -660. Inside the footprint of the Ring
Mountain (x -1200..-641, z -360..199) only pads, trails with their slopes and the niche of the door.
ground.npz — the ground of the finished frame, everything the frame cut or banked included (T-040): H (the walking surface block: a slab
counts as its block, the deck of a boardwalk), W (water level or -32768), kind (0 natural, 1 relief, 2 trail, 3 slope of a trail, 4 pad,
5 slope of a pad, 6 niche, 7 boardwalk), x0, z0. The scan of the built world equals it (tools/build/r2_check.py ground)."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scanio import Scan, write_grid, NONE
from lib import Mix, h as hsh, slab
import r1
from r1 import smooth, astar, cells_of, simplify, Placer, S_GRASS, S_FOREST, S_COARSE, S_SNOW, S_BED, S_FLAT, S_ROCK, R_STONE, R_NORTH
import r2_relief as RL
ROOT = r1.ROOT; OUT = os.path.join(ROOT, "server/build/r2"); DOC = os.path.join(ROOT, "docs/reports/T-041")

# ------------------------------------------------------------------ places
def read_plots():
    out = []
    for line in open(os.path.join(ROOT, "tools/build/r2_plots.txt"), encoding="utf-8"):
        a = line.split("#", 1)[0].split()
        if not a: continue
        kv = dict(t.split("=", 1) for t in a if "=" in t); under = "under" in a; a = [t for t in a if "=" not in t and t != "under"]
        p = dict(id=a[0], mark=a[1], kind=a[2], m=int(kv.get("margin", 16)), under=under); v = list(map(int, a[3:]))
        if a[2] == "rect": p.update(cx=v[0], cz=v[1], w=v[2], d=v[3])
        elif a[2] == "circle": p.update(cx=v[0], cz=v[1], r=v[2])
        else: p.update(a=(v[0], v[1]), b=(v[2], v[3]), w=v[4], cx=(v[0] + v[2]) // 2, cz=(v[1] + v[3]) // 2)
        out.append(p)
    return out
def plot_dist(p, X, Z):
    if p["kind"] == "line":
        (ax, az), (bx, bz) = p["a"], p["b"]; dx, dz = bx - ax, bz - az; t = np.clip(((X - ax) * dx + (Z - az) * dz) / (dx * dx + dz * dz), 0, 1)
        return np.maximum(np.hypot(X - ax - t * dx, Z - az - t * dz) - p["w"] / 2, 0)
    return r1.plot_dist(p, X, Z)
class World:
    def __init__(self):
        s = self.base = Scan(os.path.join(OUT, "base.bin")); self.x0, self.z0, self.w, self.h = s.x0, s.z0, s.w, s.h
        self.X, self.Z = np.meshgrid(np.arange(s.x0, s.x0 + s.w), np.arange(s.z0, s.z0 + s.h)); sh = self.X.shape
        self.G = s.ground.astype(float); assert not ((s.flags & 16) > 0).any(), "base.bin: chunks missing"
        self.Wn = np.where((s.water != NONE) & (s.water > s.ground), s.water, NONE)
        self.H = self.G.copy(); self.S = np.zeros(sh, np.uint8); self.R = np.zeros(sh, np.uint8); self.A = np.zeros(sh, np.uint8)
        self.Wset = np.full(sh, NONE); self.touch = np.zeros(sh, bool); self.allow = np.zeros(sh, bool); self.kind = np.zeros(sh, np.uint8)
        x1, z1, x2, z2 = RL.FOOT; self.foot = (self.X >= x1) & (self.X <= x2) & (self.Z >= z1) & (self.Z <= z2)
        self.free = ~self.foot & (self.X <= -700) & (self.Z >= -660)             # where the relief may be written
        self.plots = read_plots(); self.pd = np.full(sh, 1e9); self.hard = np.zeros(sh, bool)
        for p in self.plots:
            if p["under"]: continue
            d = plot_dist(p, self.X, self.Z); p["dist"] = d
            if p["mark"] in ("keep", "mixed") and p["id"] != "valley": self.hard |= d <= 0; self.pd = np.minimum(self.pd, d - p["m"])
            elif p["mark"] == "rough": self.pd = np.minimum(self.pd, d - p["m"])
        self.pd = np.maximum(self.pd, 0)
    def sl(self, x1, z1, x2, z2): return (slice(max(0, z1 - self.z0), min(self.h, z2 - self.z0 + 1)), slice(max(0, x1 - self.x0), min(self.w, x2 - self.x0 + 1)))
    def at(self, x, z): return int(round(self.H[z - self.z0, x - self.x0]))
    def inplot(self, x, z): return self.pd[z - self.z0, x - self.x0] <= 0

def relief(W):
    RL.sea(W); RL.coast(W); RL.massif(W); RL.watch(W); RL.rift(W)
    W.H = np.where(W.touch, np.round(W.H), W.G)
    same = W.touch & (W.H == W.G) & (W.Wn == NONE)
    W.touch &= ~same
    water(W); W.kind[W.touch] = 1
def water(W):
    """water of the finished frame: rewritten columns below sea level hold the sea (not in the dry rift); untouched dry hollows below sea
    level that touch the sea are filled (the seam of T-003 under the mountain cut the shore without water); next to natural water that
    stands higher the ground is raised to its level (nothing pours out)"""
    low = W.touch & (W.H < RL.SEA) & ~W.dry & (W.H > 30)
    W.Wset[low] = RL.SEA
    W.Wset[W.touch & (W.H >= RL.SEA)] = NONE
    def around(a):
        a = a.copy(); a[a == NONE] = -1e9; mx = np.full(a.shape, -1e9)
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): mx = np.maximum(mx, np.roll(np.roll(a, dz, 0), dx, 1))
        return mx
    cur = lambda: np.where(W.touch, W.Wset, W.Wn).astype(float)
    n = 0
    while True:                                  # the sea runs into the hollows
        f = W.free & ~W.touch & (W.Wn == NONE) & (W.G < RL.SEA) & ~W.dry & (around(np.where(cur() == RL.SEA, RL.SEA, NONE).astype(float)) == RL.SEA)
        if not f.any(): break
        W.touch |= f; n += int(f.sum()); f1 = f & ((W.Z < -640) | (W.X > -712)); W.H[f1] = RL.SEA; W.S[f1] = S_GRASS          # at the edge of the area: filled with earth, the hollow goes on outside
        f &= ~f1; W.Wset[f] = RL.SEA; W.S[f] = RL.S_SEA
    mx = around(cur()); leak = W.touch & (mx > W.H + 0.5) & (W.Wset == NONE)
    W.H[leak] = mx[leak]; print(f"water: {int(low.sum())} columns of the sea, {n} hollows filled, {int(leak.sum())} columns raised to the water next to them, dry floor among them {int((leak & W.dry).sum())}")
    rest = ~W.touch & (W.Wn == NONE) & (mx > W.G + 0.5) & (mx < 1e8); near = around(np.where(W.touch & (W.Wset != NONE), W.Wset, NONE).astype(float)) > 0
    nat = rest & ~near; rest &= near; W.rest_leak = rest
    print(f"   untouched dry columns below water: {int(nat.sum())} natural (not ours), {int(rest.sum())} next to our water")
    if rest.any(): zz, xx = np.nonzero(rest); print("   ", [(int(x + W.x0), int(z + W.z0)) for z, x in list(zip(zz, xx))[:12]])
def render(W, path, box=None, sc=1):
    from PIL import Image
    x1, z1, x2, z2 = box or (W.x0, W.z0, W.x0 + W.w - 1, W.z0 + W.h - 1); s = W.sl(x1, z1, x2, z2); g = W.H[s]; wt = np.where(W.touch, W.Wset, W.Wn)[s]
    top = np.maximum(g, np.where(wt == NONE, -99, wt)); gy, gx = np.gradient(top); shade = np.clip(0.8 + (gx * -.7 + gy * -.7) / 5, .35, 1.3)
    pal = np.array([[72, 110, 60], [104, 132, 70], [150, 150, 92], [150, 128, 96], [130, 112, 100], [140, 140, 140], [236, 236, 240]], float)
    lv = np.clip((g - 60) / 25, 0, 5.99); i = lv.astype(int); f = (lv - i)[..., None]; rgb = pal[i] * (1 - f) + pal[np.minimum(i + 1, 6)] * f
    rgb[W.S[s] == S_SNOW] = [235, 235, 242]; rgb = rgb * shade[..., None]; wat = wt != NONE; dp = np.clip((62 - g) / 30, 0, 1)[..., None]
    rgb = np.where(wat[..., None], np.array([95, 150, 205]) * (1 - dp) + np.array([22, 40, 100]) * dp, rgb)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    if sc != 1: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    im.save(path)
if __name__ == "__main__":
    if sys.argv[1:2] == ["relief"]:
        W = World(); relief(W); np.savez_compressed(os.path.join(OUT, "relief.npz"), H=W.H.astype(np.int16), touch=W.touch, Wset=W.Wset); render(W, os.path.join(OUT, "relief.png"))
        for i, b in enumerate(((-1260, -672, -860, -340), (-1340, 60, -940, 260), (-960, -672, -680, -560), (-960, 560, -660, 751))): render(W, os.path.join(OUT, "relief_%d.png" % i), b, 3)
        sys.exit()
