#!/usr/bin/env python3
"""T-041 checks of the frame of Р2 on a scan of the built world (server/build/r2/after.bin, tools/build/r2_apply.sh makes it):
  ground   the grid of the frame (ground.npz) is the truth: every column of trails, approaches, pads, niche and decks has its height in the world
           (bonfires, the urn, the door and the signposts stand on it and are left out); the relief too
  keep     the footprint of the Ring Mountain and every place `keep` of r2_plots.txt: nothing changed but the trails, pads and the niche
  water    no water on trails and pads, no water of the sea next to a lower dry column (it would run), the dry floor of the rift
  profiles the Ring Mountain against docs/design/heightmaps/ring_mountain_profiles.csv (±3 out of trails and pads)
Usage: python3 tools/build/r2_check.py [after.bin] [ground keep water profiles]"""
import csv, json, math, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scanio import Scan, NONE
import r2, r2_relief as RL
OUT = r2.OUT; args = sys.argv[1:]; path = args[0] if args and args[0].endswith(".bin") else os.path.join(OUT, "after.bin")
what = [a for a in args if not a.endswith(".bin")] or ["ground", "keep", "water", "profiles"]
S = Scan(path); B = Scan(os.path.join(OUT, "base.bin")); D = np.load(os.path.join(OUT, "ground.npz")); M = json.load(open(os.path.join(OUT, "r2.json")))
H, Wt, K, T = D["H"].astype(int), D["W"].astype(int), D["kind"], D["touch"]; X, Z = np.meshgrid(np.arange(S.x0, S.x0 + S.w), np.arange(S.z0, S.z0 + S.h)); ok = True
def eg(m, *a): return [(int(X[z, x]), int(Z[z, x])) + tuple(int(q[z, x]) for q in a) for z, x in list(zip(*np.nonzero(m)))[:8]]
built = np.zeros(X.shape, bool)                # what stands on the ground: bonfires r 4, the urn, the door, signposts, the masonry of the Watch gorge
for b in M["bonfires"]: built |= np.hypot(X - b[2], Z - b[4]) <= 5.5
ux, _, uz = M["urn"]; built |= (abs(X - ux) <= 4) & (abs(Z - uz) <= 5)
dx, _, dz = M["door"]; built |= (abs(X - dx) <= 4) & (abs(Z - dz) <= 4)
for line in open(os.path.join(OUT, "r2.txt")):
    a = line.split(None, 3)
    if any(k in a[3] for k in ("sign", "fence", "_wall", "deepslate", "log", "leaves")): x, y, z = map(int, a[:3]); built[z - S.z0, x - S.x0] |= y > H[z - S.z0, x - S.x0]
if "ground" in what:
    m = np.isin(K, (2, 3, 4, 5, 6, 7)) & ~built; d = S.ground - H; bad = m & (d != 0)
    print(f"ground: {int(m.sum())} columns of trails, slopes, pads, niche: {int(bad.sum())} differ from the grid", eg(bad, S.ground, H, K)); ok &= not bad.any()
    m = T & (K == 1) & ~built; bad = m & (d != 0); print(f"ground: {int(m.sum())} columns of the relief: {int(bad.sum())} differ", eg(bad, S.ground, H)); ok &= bad.sum() < 0.0005 * m.sum()
if "keep" in what:
    foot = (X >= RL.FOOT[0]) & (X <= RL.FOOT[2]) & (Z >= RL.FOOT[1]) & (Z <= RL.FOOT[3]) & (X <= -700)
    ch = (S.ground != B.ground) | ((S.water != B.water) & ~((S.water == NONE) & (B.water <= B.ground)))
    m = foot & (K == 0) & ~built; bad = m & ch
    print(f"keep: {int(m.sum())} columns of the footprint of the mountain out of trails and pads: {int(bad.sum())} changed", eg(bad, S.ground, B.ground, S.water, B.water)); ok &= not bad.any()
    for p in r2.read_plots():
        if p["mark"] != "keep" or p["under"]: continue
        ins = r2.plot_dist(p, X, Z) <= 0; bad = ins & ch & (K == 0) & ~built; used = ins & (K > 0)
        if bad.any() or used.any(): print(f"  {p['id']}: changed {int(bad.sum())}, columns of trails and pads inside {int(used.sum())}"); ok &= not bad.any()
    east = (X > -668) | (Z < -660); bad = east & ch; print(f"keep: east of x -668 and north of z -660: {int(bad.sum())} changed", eg(bad, S.ground, B.ground)); ok &= not bad.any()
if "water" in what:
    wet = (S.water != NONE) & (S.water > S.ground); m = np.isin(K, (2, 4)) & wet; print(f"water: {int(m.sum())} wet columns on trails and pads", eg(m, S.water, S.ground)); ok &= not m.any()
    lvl = np.where(wet, S.water, -999); run = np.zeros(X.shape, bool)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
        q = np.roll(lvl, sh, ax); run |= ~wet & (q > S.ground) & (q > -999)
    run[0] = run[-1] = False; run[:, 0] = run[:, -1] = False; near = run & T
    print(f"water: {int(near.sum())} columns of the frame lower than still water next to them (it would run)", eg(near, S.ground, H)); ok &= near.sum() == 0
    dry = (abs(Z - 650) < 22) & (X > RL.SILL[1]) & (X <= -700) & wet & (S.water < 40); print(f"water: {int(dry.sum())} wet columns on the dry floor of the rift"); ok &= not dry.any()
if "profiles" in what:
    rows = list(csv.reader(open(os.path.join(r2.ROOT, "docs/design/heightmaps/ring_mountain_profiles.csv")))); rs = [int(c.split("=")[1]) for c in rows[0][2:]]; worst = 0; n = 0; skip = 0; far = []
    for r in rows[1:]:
        a = math.radians(float(r[1]))
        for q, e in zip(rs, r[2:]):
            x, z = round(-920 + q * math.sin(a)), round(-80 - q * math.cos(a))
            if not (S.x0 <= x < S.x0 + S.w): continue
            if K[z - S.z0, x - S.x0] > 0 or built[z - S.z0, x - S.x0]: skip += 1; continue
            now, was = S.g(x, z), B.g(x, z); n += 1; worst = max(worst, abs(now - was))
            if abs(now - int(e)) > 3: far.append((x, z, now, int(e), was))
    print(f"profiles: {n} points of the Ring Mountain: max change by the frame {worst}; {len(far)} further than 3 from the drawing (now, drawing, before the frame) {far[:6]}; {skip} on trails and pads"); ok &= worst == 0
print("OK" if ok else "CHECK"); sys.exit(0 if ok else 1)
