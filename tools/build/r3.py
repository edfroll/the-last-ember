#!/usr/bin/env python3
"""T-054: the frame of the White Silence (Р3) north of the Wall: relief, the frozen river, bonfire pads, trails with markers, the niche of the
shortcut door, spruces, the mask of the snow (tools/seedmap/Terrain.java snow).

  python3 tools/build/r3.py [build]   -> server/build/r3/: terrain.bin (tools/terrain.sh apply), r3.txt (tools/blockwriter.sh apply), snow.bin
                                         (tools/terrain.sh snow), r3.json, ground.npz (the truth of the ground for the places of Р3, the format of
                                         r2.py), docs/reports/T-054/r3_plan.png, rows of Р3 in bonfires/bonfires.txt, death/*, gates/gates.txt
  python3 tools/build/r3.py plan      -> only the plan picture and the stop conditions of HQ (overlaps of places, a pad in the river, a trail
                                         steeper than 1/2 per cell, a cut or fill over 6)
  python3 tools/build/r3.py relief    -> only the relief, pictures into server/build/r3/ (work on the forms)
Input: server/build/r3/base.bin   scan of the world before the first run of the step (r3_apply.sh makes it once; kept for re-runs)
       server/build/r1/nat.bin    the ground of the seed under the map of T-022 (the foot of the Wall goes down to it)
       tools/build/r3_plots.txt   places of Р3
Written: z <= -890, and besides it only the recess of the shortcut door and the two ends of the northern ridge (x >= 752, x <= -1505).
ground.npz: H (the walking surface block; a slab counts as its block, layers of snow do not), W (ice level or -32768), kind (0 natural,
1 relief, 2 trail, 3 slope of a trail, 4 pad, 5 slope of a pad, 6 niche, 7 ice crossing), touch, x0, z0 + half (1 = the step is
snow[layers=5] on the block H: the feet stand half a block higher), form (r3_relief.FORMS), solid (packed_ice on the ice level)."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scanio import Scan, write_grid, NONE
from lib import h as hsh
import r1, r2
from r1 import Placer, R_STONE
import r3_relief as RL, r3_trails as TR
ROOT = r1.ROOT; OUT = os.path.join(ROOT, "server/build/r3"); DOC = os.path.join(ROOT, "docs/reports/T-054")
LINE = -890                                                     # the frame writes z <= LINE

# ------------------------------------------------------------------ places
def read_plots():
    out = []
    for line in open(os.path.join(ROOT, "tools/build/r3_plots.txt"), encoding="utf-8"):
        a = line.split("#", 1)[0].split()
        if not a: continue
        kv = dict(t.split("=", 1) for t in a if "=" in t); under = "under" in a; a = [t for t in a if "=" not in t and t != "under"]; v = list(map(int, a[3:]))
        p = dict(id=a[0], mark=a[1], kind=a[2], m=int(kv.get("margin", 6)), under=under, cx=v[0], cz=v[1])
        if a[2] == "rect": p.update(w=v[2], d=v[3])
        else: p.update(r=v[2])
        out.append(p)
    return out
class World:
    def __init__(self):
        s = self.base = Scan(os.path.join(OUT, "base.bin")); self.x0, self.z0, self.w, self.h = s.x0, s.z0, s.w, s.h
        self.X, self.Z = np.meshgrid(np.arange(s.x0, s.x0 + s.w), np.arange(s.z0, s.z0 + s.h)); sh = self.X.shape
        self.G = s.ground.astype(float); assert not ((s.flags & 16) > 0).any(), "base.bin: chunks missing"
        self.Wn = np.where((s.water != NONE) & (s.water > s.ground), s.water, NONE)
        n = Scan(os.path.join(ROOT, "server/build/r1/nat.bin")); self.N = self.G.copy(); a = self.sl(n.x0, n.z0, 751, -641)      # the seed under T-022
        self.N[a] = n.ground[:a[0].stop - a[0].start, :a[1].stop - a[1].start]
        self.H = self.G.copy(); self.S = np.zeros(sh, np.uint8); self.R = np.zeros(sh, np.uint8); self.A = np.zeros(sh, np.uint8); self.form = np.zeros(sh, np.uint8)
        self.Wset = np.full(sh, NONE); self.touch = np.zeros(sh, bool); self.kind = np.zeros(sh, np.uint8); self.Fdeep = np.full(sh, 999)
        self.free = (self.Z <= LINE) | (self.X >= 752) & (self.Z <= -681) | (self.X <= -1505) & (self.Z <= -681)
        self.pads = {}; self.plots = read_plots(); self.pad_xz = [(b[2], b[3]) for b in TR.BONFIRES]; self.pad_boxes = [TR.pad_box(b[0], b[2], b[3]) for b in TR.BONFIRES]
        for p in self.plots: p["dist"] = r1.plot_dist(p, self.X, self.Z)
        self.pid = {p["id"]: p for p in self.plots}
    def calm(self, x, z):
        """distance to what the river must not touch: places and points of r3_plots.txt, the hill, the Field"""
        zi, xi = min(max(int(z) - self.z0, 0), self.h - 1), min(max(int(x) - self.x0, 0), self.w - 1)
        return min(float(p["dist"][zi, xi]) for p in self.plots if p["id"] not in ("dead_path", "circle", "ice_spikes") and not p["under"])
    def sl(self, x1, z1, x2, z2): return (slice(max(0, z1 - self.z0), min(self.h, z2 - self.z0 + 1)), slice(max(0, x1 - self.x0), min(self.w, x2 - self.x0 + 1)))
    def at(self, x, z): return int(round(self.H[z - self.z0, x - self.x0]))
    def wl(self, x, z): zi, xi = z - self.z0, x - self.x0; return int(self.Wset[zi, xi] if self.touch[zi, xi] else self.Wn[zi, xi])

def render(W, path, box=None, sc=1, snow=True):
    from PIL import Image
    x1, z1, x2, z2 = box or (W.x0, W.z0, W.x0 + W.w - 1, W.z0 + W.h - 1); s = W.sl(x1, z1, x2, z2); g = W.H[s]; wt = np.where(W.touch, W.Wset, W.Wn)[s]; Z = W.Z[s]
    top = np.maximum(g, np.where(wt == NONE, -99, wt)); gy, gx = np.gradient(top); shade = np.clip(0.86 + (gx * -.7 + gy * -.7) / 6, .3, 1.25); sl = np.maximum(abs(gx), abs(gy))
    lv = np.clip((g - 60) / 140, 0, 1)[..., None]; rgb = np.array([196, 208, 214.]) * (1 - lv) + np.array([255, 252, 246.]) * lv
    rgb = np.where((sl > 1.3)[..., None], np.array([120, 118, 122.]), rgb); south = (Z > LINE) & (W.X[s] < 752) & (W.X[s] > -1505); rgb = np.where((south & (g < 190))[..., None], np.array([96, 116, 82.]), rgb)
    ice = (W.touch & (W.R == RL.R_ICE))[s]; rgb = np.where(ice[..., None], rgb * [.80, .92, 1.0], rgb); rgb = rgb * shade[..., None]
    rgb = np.where((wt != NONE)[..., None], np.array([120, 165, 214.]), rgb); im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    if sc != 1: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    im.save(path)

def place(W):
    """the camp of the band 2: the card point (380, -1330) is a lake of the seed; the nearest level dry ground within 40, clear of the forms"""
    cx, cz = 380, -1330; land = (np.where(W.touch, W.Wset, W.Wn) == NONE) & ~np.isin(W.form, (RL.F_PATH, RL.F_CIRCLE, RL.F_GLACIER)); best = None
    for dz in range(-40, 41, 2):
        for dx in range(-40, 41, 2):
            x, z = cx + dx, cz + dz; s = W.sl(x - 11, z - 11, x + 11, z + 11); m = np.hypot(W.X[s] - x, W.Z[s] - z) <= 11
            if math.hypot(dx, dz) > 40: continue
            dry = land[s][m].mean(); h = W.H[s][m]; score = (1 - dry) * 200 + (np.percentile(h, 90) - np.percentile(h, 10)) + 0.15 * math.hypot(dx, dz)
            if best is None or score < best[0]: best = (score, x, z, dry, float(np.median(h)), float(h.min()), float(h.max()))
    print("band_2: score %.1f at (%d, %d), dry %.2f, ground median %.0f (%.0f..%.0f)" % best); return best

# ------------------------------------------------------------------ spruces
def forests(W, P, bonf, marks):
    """our spruces under the snow: a dense wood from the foot of the Wall to z about -1050, thin along the river, single ones on the plains;
    ragged edges by noise, glades; nothing on trails, pads, places, ice, steep rock"""
    X, Z = W.X.astype(float), W.Z.astype(float); N = lambda c, s: RL.perlin(X / c, Z / c, s)
    wet = np.where(W.touch, W.Wset, W.Wn) != NONE; road = RL.edt(np.isin(W.kind, (TR.K_TRAIL, TR.K_PAD, TR.K_NICHE, TR.K_ICE)) | W.post, 12)
    south = -1046 + 26 * N(73, 5701) + 10 * N(21, 5702); wood = RL.smooth((Z - south) / 26) * RL.smooth((N(57, 5703) + 0.42) / 0.35) * (Z > -1090)
    bank = RL.smooth((34 - W.rd) / 22) * RL.smooth((N(31, 5704) + 0.1) / 0.4); taiga = RL.smooth((N(120, 5705) - 0.08) / 0.3) * RL.smooth((N(41, 5706) + 0.2) / 0.3)
    wood = wood * (1 - 0.65 * RL.smooth((36 - W.rd) / 14))                     # along the river the wood is thin
    dens = 0.027 * wood + 0.007 * bank + 0.009 * taiga * (Z < -1040) + 0.0007
    ok = (W.Z <= LINE - 8) & (np.abs(W.X) < 1590) & (W.Z > -1590) & ~wet & (road > 4) & (W.slope < 1.3) & (W.H < 170) & (W.R != RL.R_ICE) & (W.R != RL.R_ICY) & (W.rd > 3)
    dens = np.where(np.isin(W.form, (RL.F_PATH, RL.F_CIRCLE, RL.F_FORT)), dens * 0.25, dens)
    for p in W.plots:
        if p["under"] or p["id"] == "ice_spikes": continue
        lim = dict(rime=2, field=2, glacier=4, frost_tower=6, hermit=2, circle=2).get(p["id"], 2); ok &= p["dist"] > lim
    ok &= ~((X > 500) & (X < 900) & (Z > -1150) & (Z < -950)) | (hsh_grid(W, 5708) < 0.15)
    for p, q in [(a, b) for ch in W.chains.values() for a, b in zip(ch, ch[1:])]:           # from a marker the next one is seen: the wood leaves a gap along the look
        for (x, z), (u, _, v) in ((p[0], q[2]), (q[0], p[2])): ok &= RL.line_dist(W, [(x, z), (u, v)], (min(x, u) - 8, min(z, v) - 8, max(x, u) + 8, max(z, v) + 8))[0] > 4.5
    r = hsh_grid(W, 5707); cand = np.argwhere(ok & (r < dens)); order = np.argsort(r[cand[:, 0], cand[:, 1]] / dens[cand[:, 0], cand[:, 1]]); cell = {}; n = 0; LV = "spruce_leaves[persistent=true,distance=1,waterlogged=false]"
    for zi, xi in cand[order]:
        x, z = int(xi) + W.x0, int(zi) + W.z0; near = W.sp_natural[zi, xi]
        if near or any(abs(x - a) + abs(z - b) < 5 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in cell.get((x // 6 + i, z // 6 + j), ())): continue
        cell.setdefault((x // 6, z // 6), []).append((x, z)); hgt = 6 + int(hsh(x, 6, z, 5709) * 4.6 + 0.8 * wood[zi, xi]); spruce(W, P, x, W.at(x, z), z, hgt, LV); n += 1
    return n
def cut_edge(W, P, lg):
    """a spruce of the seed right at the edge of the new ground loses the part of its crown that hangs over it: such a trunk goes too (the winter takes
    the rest of the crown with it), else it stands bare"""
    t = W.touch.astype(int); near = sum(np.roll(np.roll(t, a, 0), b, 1) for a in range(-2, 3) for b in range(-2, 3)); bad = lg & ~W.touch & (near >= 7) & (W.Z <= LINE)
    for p in W.plots:
        if p["mark"] == "keep" and not p["under"]: bad &= p["dist"] > 0
    TR.fell(W, P, bad); return int(bad.sum())
def hsh_grid(W, salt):
    rng = np.random.default_rng(salt); return rng.random(W.H.shape)
def spruce(W, P, x, y, z, hgt, lv):
    """a slender northern spruce: every other layer is a tier (a full diamond at the trunk), between them only twigs at the trunk; bare foot; no leaf goes
    into the ground of a slope. About as many leaves as a spruce of the game: the leaves are what the frames cost (r3_perf.py)"""
    for k in range(1, hgt + 1): P.set(x, y + k, z, "spruce_log[axis=y]")
    foot = 2 + int(hsh(x, 1, z, 5711) * 2); low = foot + (hgt - foot) % 2
    for k in range(foot, hgt + 1):
        tier = (hgt - k) % 2 == 0; r = (1 if k == hgt else 3 if k == low and hgt > 10 else 2) if tier else 1
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if (dx or dz) and abs(dx) + abs(dz) <= r and (tier or hsh(x + dx, k, z + dz, 5712) < 0.5):
                    zi, xi = z + dz - W.z0, x + dx - W.x0
                    if 0 <= zi < W.h and 0 <= xi < W.w and y + k > W.H[zi, xi] + 1 and (x + dx, y + k, z + dz) not in P.v and not W.nocrown[zi, xi]: P.set(x + dx, y + k, z + dz, lv)
    P.set(x, y + hgt + 1, z, lv)
    if hgt > 9: P.set(x, y + hgt + 2, z, lv)

# ------------------------------------------------------------------ plan picture and stop conditions
def checks(W, tr, bonf):
    """the stop conditions of HQ: places over one another, a pad in the river, trails (TR.lay has written its own into W.stop)"""
    ps = [p for p in W.plots if not p["under"] and p["mark"] != "point" and p["id"] not in ("ice_spikes",)]
    for i, a in enumerate(ps):
        for b in ps[i + 1:]:
            if ((a["dist"] <= 0) & (b["dist"] <= 0)).any(): W.stop.append(f"places {a['id']} and {b['id']} overlap")
    for n, bid, x, y, z, k in bonf:
        s = W.sl(*TR.pad_box(n, x, z)); e = W.rd[s].min()
        if e < 6: W.stop.append(f"pad {n}: {e:.0f} from the bank of the river")
        for p in ps:
            if p["mark"] in ("keep", "foot", "flat") and (p["dist"][s] <= 0).any(): W.stop.append(f"pad {n} stands on {p['id']}")
    d = W.pid["trace_1"]["dist"][W.river].min()
    if d < 3: W.stop.append(f"trace_1: {d:.0f} from the river")
    for t in tr:
        for c in t["cells"]:
            for p in ps:
                if p["mark"] in ("keep", "foot", "flat") and p["dist"][c[1] - W.z0, c[0] - W.x0] <= 6 and not (p["id"] == "scouts_4"): W.stop.append(f"trail {t['id']} is {p['dist'][c[1] - W.z0, c[0] - W.x0]:.0f} from {p['id']}"); break
            else: continue
            break
    return W.stop
def plan(W, tr, bonf, marks, path):
    from PIL import Image, ImageDraw
    box = (-1600, -1600, 1599, -800); tmp = path + ".tmp.png"; render(W, tmp, box); im = Image.open(tmp).convert("RGB"); os.remove(tmp); d = ImageDraw.Draw(im); q = lambda x, z: (x - box[0], z - box[1])
    COL = dict(keep=(210, 30, 30), foot=(230, 120, 20), form=(170, 60, 200), flat=(20, 130, 60), point=(60, 60, 60))
    for p in W.plots:
        c = COL[p["mark"]] if not p["under"] else (150, 90, 90)
        if p["kind"] == "rect": d.rectangle([q(p["cx"] - p["w"] / 2, p["cz"] - p["d"] / 2), q(p["cx"] + p["w"] / 2, p["cz"] + p["d"] / 2)], outline=c, width=2); t = q(p["cx"] - p["w"] / 2 + 3, p["cz"] - p["d"] / 2 + 2)
        else: d.ellipse([q(p["cx"] - p["r"], p["cz"] - p["r"]), q(p["cx"] + p["r"], p["cz"] + p["r"])], outline=c, width=2); t = q(p["cx"] + p["r"] + 2, p["cz"] - 5)
        d.text(t, p["id"], fill=c)
    for a, b in (((-1500, -1500), (1500, -1500)), ((-1500, -1500), (-1500, -870)), ((1500, -1500), (1500, -870)), ((-1500, -870), (1500, -870))): d.line([q(*a), q(*b)], fill=(10, 10, 10), width=2)
    for t in tr: d.line([q(*c) for c in t["cells"]], fill=(200, 90, 0), width=3)
    for m in marks: x, z = q(m["x"], m["z"]); d.rectangle([x - 2, z - 2, x + 2, z + 2], fill=(220, 0, 0))
    for k, (x, z) in W.holes.items(): d.ellipse([q(x - 4, z - 4), q(x + 4, z + 4)], outline=(0, 0, 90), width=2); d.text(q(x + 5, z + 3), k, fill=(0, 0, 90))
    for n, bid, x, y, z, k in bonf: d.ellipse([q(x - 6, z - 6), q(x + 6, z + 6)], fill=(255, 110, 0), outline=(0, 0, 0)); d.text(q(x + 8, z - 14), str(n), fill=(160, 40, 0))
    x, z = TR.DOOR; d.rectangle([q(x - 4, z - 2), q(x + 4, z + 2)], fill=(60, 180, 60)); x, z = TR.URN; d.rectangle([q(x - 3, z - 3), q(x + 3, z + 3)], fill=(0, 170, 170))
    for x in range(-1600, 1600, 100):
        for z in range(-1600, -800, 100): d.point(q(x, z), fill=(0, 0, 0))
    d.text((8, 4), "T-054 R3 plan: keep red, foot orange, forms violet, level green, points grey; trails brown, markers red, bonfires orange dots, future polynyas P1..P7 blue, borders black, door green, urn cyan; 1 px = 1 block, dots every 100", fill=(0, 0, 0))
    im.save(path)

def heal(W):
    """the seam of the frame: where a natural pit (a cave mouth, a ravine of the seed) opens right under our edge deeper than 4, earth slides into it
    1:1 (T-054, 6: no cliff of ours at a seam); the places `keep` and the hummocks of the world's edge are left as they are"""
    top = lambda h, w: np.where(w != NONE, w, h); g0 = top(W.G, W.Wn); g = top(W.H, np.where(W.touch, W.Wset, W.Wn)); ok = ~W.touch & W.free
    for p in W.plots:
        if p["mark"] == "keep" and not p["under"]: ok &= p["dist"] > 0
    sh4 = lambda a: [np.roll(a, s, ax) for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1))]; was = np.max([g0 - q for q in sh4(g0)], 0); low = np.max([np.where(o, g - q, -99) for o, q in zip(sh4(ok), sh4(g))], 0)
    seed = W.touch & (low > 4) & (low > was + 1) & ~((W.form == RL.FORMS.index("edge")) & ((np.abs(W.X) > 1430) | (W.Z < -1430))); f = np.where(seed, g, -999.0)
    for _ in range(40): f = np.where(ok, np.maximum(f, np.max(sh4(f), 0) - 1), np.where(seed, g, -999.0))
    n = ok & (f > g0); W.H[n] = f[n]; W.touch |= n; W.Wset[n] = NONE; W.S[n] = RL.S_NORTH; W.R[n] = R_STONE; W.kind[n] = 1
    print(f"seam: {int(seed.sum())} columns of the edge stood over natural pits, {int(n.sum())} columns filled 1:1")
# ------------------------------------------------------------------ main
def frame(W):
    P = Placer(); W.stop = []; W.half = np.zeros(W.H.shape, np.uint8); W.post = np.zeros(W.H.shape, bool); RL.relief(W); W.kind[W.touch] = 1
    dig(W); bonf = TR.pads(W); door_y = TR.niche(W); tr = TR.trails(W, P); marks = TR.markers(W, P, tr); heal(W); heal(W); checks(W, tr, bonf); return P, bonf, door_y, tr, marks
def report_stops(W):
    print("stop conditions: " + ("none" if not W.stop else "")); [print("   !! " + s) for s in W.stop]

def dig(W):
    """the foot of the massif of the Circle has filled the lower river to 2 under the ice: under P7 a pit of the depth the task asks for (4x4 of the
    polynya and 2 round it at 5, a rim at 4)"""
    x, z = RL.HOLES["P7"]; s = W.sl(x - 5, z - 5, x + 4, z + 4); r = np.maximum(np.maximum(x - 4 - W.X[s], W.X[s] - x - 3), np.maximum(z - 4 - W.Z[s], W.Z[s] - z - 3)); wet = np.where(W.touch, W.Wset, W.Wn)[s] == RL.ICE
    W.H[s] = np.where(wet & W.touch[s], np.minimum(W.H[s], np.where(r <= 0, RL.ICE - 5, RL.ICE - 4)), W.H[s])
def holes(W):
    """the future polynyas P1..P7: the point of the card moved with the bed of the river to its open ice (at most 12), where 4x4 of the water is 4..6 deep, 8 from the crossings of the trails"""
    ice = np.where(W.touch, W.Wset, W.Wn) == RL.ICE; inner = RL.edt(~ice, 8); cross = RL.edt(W.kind == TR.K_ICE, 14); out = {}; dp = RL.ICE - W.H; deep = ice & (dp >= 4) & (dp <= 6)
    for ax in (0, 1): deep = deep & np.roll(deep, 1, ax) & np.roll(deep, 2, ax) & np.roll(deep, -1, ax)      # x-2..x+1, z-2..z+1: 4x4 with 4..6 from the ice to the bed
    for n, (x, z) in RL.HOLES.items():
        d = np.hypot(W.X - x, W.Z - z); s = np.where(deep & (d <= 12) & (cross >= 11), np.minimum(inner, 5) - 0.15 * d, -99); zi, xi = np.unravel_index(np.argmax(s), s.shape); out[n] = (int(W.X[zi, xi]), int(W.Z[zi, xi]))
        if s[zi, xi] < 1: W.stop.append(f"{n}: no water 4..6 deep within 12 of ({x}, {z})")
    print("polynyas: " + ", ".join(f"{n} {q}" for n, q in out.items())); return out
def snow_mask(W, bonf, urn, door_y):
    """codes of tools/seedmap/Terrain.java snow(): 1 winter, +2 no layer here, +4 packed_ice, +8 drifts, +16 water of the frame; 0 = built by the datapack (bonfires,
    the Urn, the door)"""
    X, Z = W.X.astype(float), W.Z.astype(float); C = np.where(W.Z <= LINE, 1, 0).astype(np.uint8); wt = np.where(W.touch, W.Wset, W.Wn)
    on = np.isin(W.kind, (TR.K_TRAIL, TR.K_PAD, TR.K_NICHE)); C[(W.half > 0) | W.post | W.slab] |= 2
    for b in bonf: C[np.hypot(X - b[2], Z - b[4]) <= 3.8] |= 2                          # the hearth melts it
    hole = np.zeros(W.H.shape, bool)
    for x, z in W.holes.values(): hole |= np.hypot(X - x, Z - z) < 6
    pk = 0.62 * RL.perlin(X / 19, Z / 19, 5801) + 0.38 * RL.perlin(X / 7, Z / 7, 5802); W.pack = (wt == RL.ICE) & (W.Z <= LINE) & (((pk > 0.16) & ~hole) | (W.kind == TR.K_ICE)); C[W.pack] |= 4
    C[(C & 1 > 0) & ~(RL.edt(on, 5) < 5) & (W.slope < 0.8) & (W.kind <= 1)] |= 8
    for b in bonf: C[np.hypot(X - b[2], Z - b[4]) <= (5.5 if b[5] == "main" else 4.5)] = 0
    C[(abs(W.X - urn[0]) <= 4) & (abs(W.Z - urn[2]) <= 5)] = 0; C[(abs(W.X - TR.DOOR[0]) <= 4) & (W.Z >= -890)] = 0
    C[W.touch & (W.Z > LINE)] = 0
    C[W.touch & (W.Wset != NONE) & (C > 0)] |= 16; return C
def seal(W, C):
    """the caves of the seed beside and under the still water of the frame: in every column next to it, from the bed of that water to the ice, not over
    the own ground: the cells that stand open there become stone (Terrain.java snow)"""
    H = np.round(W.H).astype(int); wet = C & 16 > 0; bed = np.where(wet, H, 999); lo = bed.copy(); hi = np.where(wet, H, -999)      # itself: the block of the bed
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): q = np.roll(bed, sh, ax) + 1; lo = np.minimum(lo, np.where(q < 999, q, 999)); hi = np.maximum(hi, np.where(q < 999, np.minimum(RL.ICE, H), -999))
    return [(int(x) + W.x0, int(z) + W.z0, int(lo[z, x]), int(hi[z, x])) for z, x in np.argwhere((lo <= hi) & (C > 0))]
def void_boxes(W):
    """water deeper than 3 under the ice: a trail of ash cannot be reached there (death/voids.txt); cells of 8 merged into boxes"""
    wt = np.where(W.touch, W.Wset, W.Wn); deep = (wt == RL.ICE) & (W.H <= RL.ICE - 5) & (np.abs(W.X) <= 1500) & (W.Z >= -1500) & (W.Z <= LINE)
    q = 8; a = deep[:deep.shape[0] // q * q, :deep.shape[1] // q * q].reshape(deep.shape[0] // q, q, -1, q).mean((1, 3)) >= 0.25; out = []; a = a.copy()
    for i in range(a.shape[0]):
        for j in range(a.shape[1]):
            if not a[i, j]: continue
            k = j
            while k + 1 < a.shape[1] and a[i, k + 1]: k += 1
            m = i
            while m + 1 < a.shape[0] and a[m + 1, j:k + 1].all(): m += 1
            a[i:m + 1, j:k + 1] = False; out.append((j * q + W.x0, i * q + W.z0, k * q + q - 1 + W.x0, m * q + q - 1 + W.z0))
    return out
def build():
    W = World(); P, bonf, door_y, tr, marks = frame(W); report_stops(W)
    if W.stop: sys.exit("stop conditions of HQ: see above")
    W.slab = np.zeros(W.H.shape, bool)
    for (x, y, z), b in P.v.items():
        if "_slab" in b: W.slab[z - W.z0, x - W.x0] = True
    lg = (W.base.flags & 1) > 0; W.sp_natural = RL.edt(lg & ~W.touch, 4) < 3; W.nocrown = np.isin(W.kind, (TR.K_TRAIL, TR.K_PAD, TR.K_NICHE, TR.K_ICE)); n = forests(W, P, bonf, marks); print(f"spruces: {n}; blocks {len(P.v)}"); bad = TR.hidden(W, P)
    if bad: sys.exit("markers out of sight:\n  " + "\n  ".join(bad))
    print("spruces of the seed cut at the edge of the new ground:", cut_edge(W, P, lg))
    W.holes = holes(W); ux, uz = TR.URN; urn = (ux, W.pads[24][2] + 1, uz); C = snow_mask(W, bonf, urn, door_y); H = np.round(W.H).astype(np.int32); lo = H.copy()
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): lo = np.minimum(lo, np.roll(np.roll(H, dz, 0), dx, 1))
    F = np.minimum(np.minimum(np.minimum(H, W.G.astype(np.int32)), lo) - 4, W.Fdeep); F = np.maximum(F, -60)
    Gs = H.copy(); Ws = np.where(W.touch, W.Wset, W.Wn); Gs[W.pack] = RL.ICE; Ws[W.pack] = NONE; Gs[W.post] = H[W.post] + 4                # what a scan of the finished world reads
    todo = W.touch.copy(); now = os.path.join(OUT, "now.bin")
    if os.path.exists(now):                                     # the frame stands already: only the columns that differ are written
        stand = np.zeros(H.shape, bool)
        for b in bonf: stand |= np.hypot(W.X - b[2], W.Z - b[4]) <= 5.5
        stand |= (abs(W.X - ux) <= 4) & (abs(W.Z - uz) <= 5) | (abs(W.X - TR.DOOR[0]) <= 4) & (abs(W.Z - TR.DOOR[1]) <= 4)
        s = Scan(now); wn = np.where((s.water != NONE) & (s.water > s.ground), s.water, NONE); diff = W.touch & ((s.ground != Gs) | (wn != Ws)) & ~((np.abs(np.abs(W.X) - 1500) < 1) | (W.Z == -1500)); share = diff.sum() / max(1, W.touch.sum())
        if share < 0.03: diff &= ~stand; todo = diff
        print(f"columns of the frame that differ from the world: {int(diff.sum())} of {int(W.touch.sum())}" + (" - the frame stands, only these are written" if share < 0.03 else ""))
        json.dump([[int(x + W.x0), int(z + W.z0), int(Gs[z, x]), int(s.ground[z, x]), int(Ws[z, x]), int(wn[z, x]), int(W.form[z, x]), int(W.kind[z, x])] for z, x in list(zip(*np.nonzero(diff)))[:4000]] if share < 0.03 else [], open(os.path.join(OUT, "diff.json"), "w"))
    write_grid(os.path.join(OUT, "terrain.bin"), W.x0, W.z0, np.where(todo, H, NONE).astype(np.int32), F, W.Wset, W.S, W.R, W.A)
    with open(os.path.join(OUT, "snow.bin"), "wb") as f:
        k = LINE - W.z0 + 1; f.write(b"LETM" + np.array([W.x0, W.z0, W.w, k], "<i4").tobytes() + C[:k].tobytes())
    with open(os.path.join(OUT, "seal.txt"), "w") as f: f.write("".join("%d %d %d %d\n" % q for q in seal(W, C)))
    with open(os.path.join(OUT, "r3.txt"), "w") as f:
        for (x, y, z), s in sorted(P.v.items(), key=lambda kv: (kv[0][1], kv[0][0], kv[0][2])): f.write(f"{x} {y} {z} {s}\n")
    np.savez_compressed(os.path.join(OUT, "ground.npz"), H=np.where(W.kind == TR.K_ICE, RL.ICE, H).astype(np.int16), W=np.where(W.kind == TR.K_ICE, NONE, np.where(W.touch, W.Wset, W.Wn)).astype(np.int16), kind=W.kind, touch=W.touch, x0=W.x0, z0=W.z0,
                        half=W.half, form=W.form, solid=W.pack, code=C)
    vb = void_boxes(W); ribs = dict(x=TR.RIBS[0], y=W.at(*TR.RIBS) + 1, z=TR.RIBS[1])
    json.dump(dict(bonfires=bonf, door=[TR.DOOR[0], door_y, TR.DOOR[1]], urn=list(urn), trails=tr, markers=marks, looks={k: [[list(a[0]), a[1], list(a[2])] for a in ch] for k, ch in W.chains.items()}, ribs=ribs, polynyas={k: [x, RL.ICE, z] for k, (x, z) in W.holes.items()},
                   false_chain=false_chain(W), band_2=[W.pid["band_2"]["cx"], W.pid["band_2"]["y"], W.pid["band_2"]["cz"]], scouts_4=[W.pid["scouts_4"]["cx"], W.pid["scouts_4"]["y"], W.pid["scouts_4"]["cz"]],
                   gorge=[[round(a, 1), round(b, 1)] for a, b in W.gorge], causeway=[[round(v, 1) for v in p] for p in W.causeway], river=[[[round(a, 1), round(b, 1)] for a, b in l] for l in W.lines], columns=int(W.touch.sum()), spruces=n), open(os.path.join(OUT, "r3.json"), "w"))
    files(bonf, door_y, urn, vb); os.makedirs(DOC, exist_ok=True); plan(W, tr, bonf, marks, os.path.join(DOC, "r3_plan.png"))
    print(f"terrain: {int(todo.sum())} columns to write of {int(W.touch.sum())}; packed ice {int(W.pack.sum())}; void boxes {len(vb)}")
def false_chain(W):
    """the points of the future chain of false markers: from the fork at bonfire 27 to the polynya P4 (the task of the Silence)"""
    x, y, z = W.pads[27][0], 0, W.pads[27][1]; px, pz = W.holes["P4"]; return [[round(x + 10 + (px - x - 14) * i / 2), round(z - 4 + (pz - z + 6) * i / 2)] for i in range(3)]
def files(bonf, door_y, urn, vb):
    R = lambda f, keys, new: r1.replace_lines(os.path.join(ROOT, f), keys, new)
    own = ["# Р3: "] + [f"{n} r3_" for n in range(24, 33)]    # always at the end: r2.py drops the rows of its places and the places append them again
    f = os.path.join(ROOT, "bonfires/bonfires.txt"); rest = [l for l in open(f, encoding="utf-8").read().split("\n") if not any(l.startswith(k) for k in own)]
    open(f, "w", encoding="utf-8").write("\n".join(rest))
    R("bonfires/bonfires.txt", own, ["# Р3: номера 23 r3_post (двор Чёрного Поста) и 29 r3_ribs (конец Тропы) заняты местами Р3 (строки добавят их задачи, T-054)."]
      + [f"{n:<2} {bid:<13} overworld  {x} {y} {z}  {k}  r3  variant=snow" for n, bid, x, y, z, k in bonf])
    R("death/urns.txt", ["3  r3 "], [f"3  r3  overworld  {urn[0]} {urn[1]} {urn[2]}  front=n"])
    R("death/voids.txt", ["# T-054:", "r3_ice_"], ["# T-054: вода Р3 глубже 3 подо льдом (море, озёра, река): след оттуда не достать"] + [f"r3_ice_{i + 1}  overworld  {a} 30 {b}  {c} 58 {d}" for i, (a, b, c, d) in enumerate(vb)])
    R("gates/gates.txt", ["shortcut r3 "], [f"shortcut r3 door={TR.DOOR[0]},{door_y},{TR.DOOR[1]} yaw=180 open=near:24 build=1      # T-054: северное подножие Стены западнее будущего спуска, лицом к костру 24"])

if __name__ == "__main__":
    if sys.argv[1:2] == ["relief"]:
        W = World(); RL.relief(W); render(W, os.path.join(OUT, "relief.png"), sc=0.5)
        for i, b in enumerate(((-700, -1180, 120, -880), (180, -1420, 780, -940), (-1160, -1500, -760, -940), (-220, -1520, 120, -1320), (700, -1000, 1599, -641), (-1599, -1600, -1100, -900))): render(W, os.path.join(OUT, "relief_%d.png" % i), b, 2)
        sys.exit()
    if sys.argv[1:2] == ["place"]:
        W = World(); W.plots = [p for p in W.plots if p["id"] != "band_2"]; RL.relief(W); place(W); sys.exit()
    if sys.argv[1:2] == ["plan"]:
        W = World(); P, bonf, door_y, tr, marks = frame(W); W.holes = holes(W); os.makedirs(DOC, exist_ok=True); plan(W, tr, bonf, marks, os.path.join(DOC, "r3_plan.png")); report_stops(W); sys.exit(1 if W.stop else 0)
    build()
