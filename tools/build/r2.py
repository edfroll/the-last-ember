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
import r2_relief as RL, r2_trails as TR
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
        self.pads = {}; self.plots = read_plots(); self.pd = np.full(sh, 1e9); self.hard = np.zeros(sh, bool)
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
    rgb[W.S[s] == S_SNOW] = [235, 235, 242]; rgb[W.S[s] == 99] = [255, 215, 60]; rgb = rgb * shade[..., None]; wat = wt != NONE; dp = np.clip((62 - g) / 30, 0, 1)[..., None]
    rgb = np.where(wat[..., None], np.array([95, 150, 205]) * (1 - dp) + np.array([22, 40, 100]) * dp, rgb)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    if sc != 1: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    im.save(path)

# ------------------------------------------------------------------ plants
def plants(W, P):
    """the sea bed that the frame moved gets its kelp and seagrass again; new land gets grass and sparse spruces"""
    X, Z = W.X.astype(float), W.Z.astype(float); wet = W.touch & (W.Wset == RL.SEA) & (W.X > -1500) & (W.kind != TR.K_DECK); d = np.where(wet, RL.SEA - W.H, 0).astype(int)
    kp = RL.perlin(X / 31, Z / 31, 4501) + 0.4 * RL.perlin(X / 11, Z / 11, 4502); sp = RL.perlin(X / 23, Z / 23, 4503) + 0.4 * RL.perlin(X / 9, Z / 9, 4504); n = [0, 0, 0, 0]
    pier = (W.X > -1322) & (W.X < -1236) & (W.Z > 128) & (W.Z < 200); rough = np.zeros(W.H.shape, bool)
    for p in W.plots:
        if p["mark"] == "rough" and p["id"] in ("temple", "carrack"): rough |= p["dist"] <= 0
    for zi, xi in zip(*np.nonzero(wet & (d >= 6) & (kp > 0.33) & ~pier & ~rough)):
        x, z = int(xi) + W.x0, int(zi) + W.z0
        if hsh(x, 1, z, 4511) > 0.14: continue
        y = int(W.H[zi, xi]); h = 2 + int(hsh(x, 2, z, 4512) * min(d[zi, xi] - 3, 14))
        for k in range(1, h): P.set(x, y + k, z, "kelp_plant")
        P.set(x, y + h, z, "kelp[age=%d]" % (20 + int(hsh(x, 3, z, 4513) * 5))); n[0] += 1
    for zi, xi in zip(*np.nonzero(wet & (d >= 2) & (sp > 0.25))):
        x, z = int(xi) + W.x0, int(zi) + W.z0; y = int(W.H[zi, xi])
        if hsh(x, 1, z, 4521) > 0.3 or (x, y + 1, z) in P.v: continue
        if d[zi, xi] >= 4 and hsh(x, 2, z, 4522) < 0.25: P.set(x, y + 1, z, "tall_seagrass[half=lower]"); P.set(x, y + 2, z, "tall_seagrass[half=upper]")
        else: P.set(x, y + 1, z, "seagrass")
        n[1] += 1
    gy, gx = np.gradient(W.H); slope = np.hypot(gx, gy); land = W.touch & (W.Wset == NONE) & (W.S == S_GRASS) & ~W.dry & (W.kind == 1)
    near = RL.edt(np.isin(W.kind, (2, 4, 6, 7)), 6); keep = (W.pd > 0) & (near > 4)
    LV = "spruce_leaves[persistent=true,distance=1,waterlogged=false]"; trees = []
    for zi, xi in zip(*np.nonzero(land & (W.X <= -700))):
        x, z = int(xi) + W.x0, int(zi) + W.z0; y = int(W.H[zi, xi]); r = hsh(x, 5, z, 4531)
        if r < 0.004 and slope[zi, xi] < 1.2 and keep[zi, xi] and y < 150 and x < -704 and all(abs(x - a) + abs(z - b) > 5 for a, b in trees):
            trees.append((x, z)); r1.tree_spruce(P, x, y, z, 6 + int(hsh(x, 6, z, 4532) * 6), LV)
        elif 0.02 < r < 0.09 and near[zi, xi] > 1 and (x, y + 1, z) not in P.v: P.set(x, y + 1, z, "short_grass" if r < 0.07 else "fern"); n[3] += 1
    n[2] = len(trees)
    for q in [q for q, b in P.v.items() if b.endswith(LV) and q[1] <= round(W.H[q[2] - W.z0, q[0] - W.x0])]: del P.v[q]      # the crown on a steep slope: not into the ground
    return n

# ------------------------------------------------------------------ plan picture
def plan(W, tr, bonf, path):
    from PIL import Image, ImageDraw
    tmp = path + ".tmp.png"; render(W, tmp, sc=1); im = Image.open(tmp).convert("RGB"); os.remove(tmp); d = ImageDraw.Draw(im); q = lambda x, z: (x - W.x0, z - W.z0)
    COL = dict(keep=(210, 30, 30), rough=(255, 150, 0), mixed=(200, 60, 200))
    for p in W.plots:
        c = COL[p["mark"]] if not p["under"] else (150, 90, 90)
        if p["kind"] == "rect":
            for m, wd in ((0, 2), (p["m"], 1)): d.rectangle([q(p["cx"] - p["w"] / 2 - m, p["cz"] - p["d"] / 2 - m), q(p["cx"] + p["w"] / 2 + m, p["cz"] + p["d"] / 2 + m)], outline=c, width=wd)
            t = q(p["cx"] - p["w"] / 2 + 3, p["cz"] - p["d"] / 2 + 2)
        elif p["kind"] == "circle":
            for m, wd in ((0, 2), (p["m"], 1)): d.ellipse([q(p["cx"] - p["r"] - m, p["cz"] - p["r"] - m), q(p["cx"] + p["r"] + m, p["cz"] + p["r"] + m)], outline=c, width=wd)
            t = q(p["cx"] - p["r"] + 3, p["cz"] - 6)
        else: d.line([q(*p["a"]), q(*p["b"])], fill=c, width=p["w"] // 6 + 1); t = q(*p["b"])
        d.text(t, p["id"], fill=(255, 255, 210))
    for a, b in (((-1500, W.z0), (-1500, 750)), ((-1599, -620), (-665, -620)), ((-1599, 650), (-600, 650)), ((-665, -620), (-665, 650))): d.line([q(*a), q(*b)], fill=(10, 10, 10), width=2)
    for t in tr: d.line([q(*c) for c in t["cells"]], fill=(250, 225, 110), width=3)
    for n, bid, x, y, z, k in bonf: d.ellipse([q(x - 6, z - 6), q(x + 6, z + 6)], fill=(255, 110, 0), outline=(0, 0, 0)); d.text(q(x + 8, z - 6), str(n), fill=(255, 255, 255))
    x, z = TR.DOOR; d.rectangle([q(x - 4, z - 2), q(x + 4, z + 2)], fill=(120, 220, 120)); x, z = TR.URN; d.rectangle([q(x - 3, z - 3), q(x + 3, z + 3)], fill=(90, 220, 220))
    for x in range(-1600, -600, 100):
        for z in range(-600, 750, 100): d.point(q(x, z), fill=(255, 255, 255))
    d.text((8, 4), "T-041 R2 plan: keep red, rough orange, mixed violet (thin = +margin), trails yellow, bonfires orange dots, borders black, door green, urn cyan; 1 px = 1 block, dots every 100", fill=(255, 255, 255))
    im.save(path)

# ------------------------------------------------------------------ main
MASON = Mix({"cobbled_deepslate": 55, "deepslate_bricks": 40, "cracked_deepslate_bricks": 5}, 4601)
def build():
    W = World(); relief(W); P = Placer(); bonf = TR.pads(W); door_y = TR.niche(W)
    ux, uz = TR.URN; uy = W.pads[13][2]
    for x in range(ux - 4, ux + 5):
        for z in range(uz - 5, uz + 5):
            if W.at(x, z) != uy: TR.write(W, x, z, uy, S_GRASS, TR.K_PAD)
    tr = TR.trails(W, P); signs = TR.signposts(W, P, tr)
    # the water next to what the trails cut
    Wc = np.where(W.touch, W.Wset, W.Wn).astype(float); Wc[Wc == NONE] = -1e9; mx = np.full(Wc.shape, -1e9)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): mx = np.maximum(mx, np.roll(np.roll(Wc, dz, 0), dx, 1))
    leak = np.isin(W.kind, (2, 3, 4, 5, 6)) & W.touch & (W.Wset == NONE) & (mx > W.H + 0.5); print("cut columns lower than the water next to them:", int(leak.sum()), [(int(x + W.x0), int(z + W.z0)) for z, x in list(zip(*np.nonzero(leak)))[:5]])
    gtop, gn = RL.gate_masonry(W, P, MASON); print(f"masonry of the Watch gorge: {gn} blocks, top y {gtop}")
    n = plants(W, P); print(f"plants: kelp {n[0]}, seagrass {n[1]}, spruces {n[2]}, grass {n[3]}; signposts {signs}; blocks {len(P.v)}")
    for (x, z), y in W.decks.items(): W.kind[z - W.z0, x - W.x0] = TR.K_DECK
    assert not (W.touch & (W.X > -668)).any() and not (W.touch & (W.Z < -660)).any()
    H = np.round(W.H).astype(np.int32); lo = H.copy()
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): lo = np.minimum(lo, np.roll(np.roll(H, dz, 0), dx, 1))
    F = np.minimum(np.minimum(H, W.G.astype(np.int32)), lo) - 4
    todo = W.touch.copy(); now = os.path.join(OUT, "now.bin")
    if os.path.exists(now):              # on a world that has the frame already only the columns that differ are written (bonfires, plants stay)
        top = H.copy()                   # what the scan reads as ground: the blocks of the frame that stand on it (posts, signs, the masonry)
        for (x, y, z), b in P.v.items():
            if y > top[z - W.z0, x - W.x0] and not any(k in b for k in ("leaves", "log", "grass", "fern", "kelp", "barrier")): top[z - W.z0, x - W.x0] = y
        stand = np.zeros(H.shape, bool)  # built by the datapack at the first start: bonfires, the urn, the door
        for b in bonf: stand |= np.hypot(W.X - b[2], W.Z - b[4]) <= 5.5
        stand |= (abs(W.X - ux) <= 4) & (abs(W.Z - uz) <= 5); stand |= (abs(W.X - TR.DOOR[0]) <= 4) & (abs(W.Z - TR.DOOR[1]) <= 4)
        s = Scan(now); wn = np.where((s.water != NONE) & (s.water > s.ground), s.water, NONE); diff = W.touch & ((s.ground != top) | (wn != W.Wset)); share = diff.sum() / max(1, W.touch.sum())
        if share < 0.03: diff &= ~stand; todo = diff
        print(f"columns of the frame that differ from the world: {int(diff.sum())} of {int(W.touch.sum())}" + (" - the frame stands, only these are written" if share < 0.03 else ""))
        json.dump([[int(x + W.x0), int(z + W.z0), int(H[z, x]), int(s.ground[z, x]), int(W.Wset[z, x]), int(wn[z, x])] for z, x in list(zip(*np.nonzero(diff)))[:4000]] if share < 0.03 else [], open(os.path.join(OUT, "diff.json"), "w"))
    write_grid(os.path.join(OUT, "terrain.bin"), W.x0, W.z0, np.where(todo, H, NONE).astype(np.int32), F, W.Wset, W.S, W.R, W.A)
    with open(os.path.join(OUT, "r2.txt"), "w") as f:
        for (x, y, z), s in sorted(P.v.items(), key=lambda kv: (kv[0][1], kv[0][0], kv[0][2])): f.write(f"{x} {y} {z} {s}\n")
    G2 = H.copy(); wat = np.where(W.touch, W.Wset, W.Wn)
    for (x, z), y in W.decks.items(): G2[z - W.z0, x - W.x0] = y
    np.savez_compressed(os.path.join(OUT, "ground.npz"), H=G2.astype(np.int16), W=wat.astype(np.int16), kind=W.kind, touch=W.touch, x0=W.x0, z0=W.z0)
    json.dump(dict(bonfires=bonf, door=[TR.DOOR[0], door_y, TR.DOOR[1]], urn=[ux, uy, uz], trails=tr, signs=signs, gate=dict(x=RL.GATE_X, z=RL.GATE_Z, floor=RL.GATE_FLOOR, top=gtop), columns=int(W.touch.sum())), open(os.path.join(OUT, "r2.json"), "w"))
    files(bonf, door_y, (ux, uy, uz)); os.makedirs(DOC, exist_ok=True); plan(W, tr, bonf, os.path.join(DOC, "r2_plan.png"))
    print(f"terrain: {int(todo.sum())} columns to write of {int(W.touch.sum())}")
def files(bonf, door_y, urn):
    R = lambda f, keys, new: r1.replace_lines(os.path.join(ROOT, f), keys, new)
    R("bonfires/bonfires.txt", ["# Р2: "] + [f"{n} " for n in range(12, 23)], ["# Р2: номера 14 r2_poison, 15 r2_black_lake, 17 r2_harbor, 18 r2_isle, 19 r2_thorns, 22 r2_watch заняты местами Р2 (строки добавят их задачи, T-041)."]
      + [f"{n:<2} {bid:<13} overworld  {x} {y} {z}  {k}  r2" for n, bid, x, y, z, k in bonf])
    R("death/urns.txt", ["2  r2 "], [f"2  r2  overworld  {urn[0]} {urn[1]} {urn[2]}  front=n"])
    g = "gates/gates.txt"; a, b = RL.GATE_X
    R(g, ["border watch_ridge"], [f"border watch_ridge  z -620  -1500 -665  gap={a}..{b}:watch_gates"])
    R(g, ["gate watch_gates"], ['gate watch_gates   r3    chapter=2 at=-880,~,-620  text="Далеко на севере открылись ворота."'])
    R(g, ["shortcut r2 "], [f"shortcut r2 door={TR.DOOR[0]},{door_y},{TR.DOOR[1]} yaw=180 open=near:24 build=1      # T-041: подножие южной стены кольца, лицом в долину"])

if __name__ == "__main__":
    if sys.argv[1:2] == ["trails"]:
        W = World(); relief(W); P = Placer(); b = TR.pads(W); TR.niche(W); tr = TR.trails(W, P); print(TR.signposts(W, P, tr), "signposts")
        for t in tr:
            for c in t["cells"]: W.S[c[1] - W.z0, c[0] - W.x0] = 99
        render(W, os.path.join(OUT, "trails.png"), (-1260, -672, -660, 260), 2); sys.exit()
    if sys.argv[1:2] == ["relief"]:
        W = World(); relief(W); np.savez_compressed(os.path.join(OUT, "relief.npz"), H=W.H.astype(np.int16), touch=W.touch, Wset=W.Wset); render(W, os.path.join(OUT, "relief.png"))
        for i, b in enumerate(((-1260, -672, -860, -340), (-1340, 60, -940, 260), (-960, -672, -680, -560), (-960, 560, -660, 751))): render(W, os.path.join(OUT, "relief_%d.png" % i), b, 3)
        sys.exit()
    build()
