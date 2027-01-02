#!/usr/bin/env python3
"""T-054 checks of the frame of Р3 on the built world (server/build/r3/after.bin, tools/build/r3_apply.sh makes it):
  ground   the grid of the frame (ground.npz) is the truth: every column of trails, slopes, pads, the niche and the crossings has its height in the
           world (what stands on them is left out); the relief too
  keep     the places `keep` of r3_plots.txt and everything south of z -890 out of the niche, the new east and west ends: nothing changed
  water    no open water: every water of the scan lies under ice (winter check), none on trails and pads; the river and the lakes at 62
           the blocks: the water of the frame has no open cell beside it or under it (a cave); under the ice of P1..P7 4..6 to the bed on 4x4
  snow     the winter: no open or flowing water, powder snow, bare columns, plants under the open sky (Terrain wintercheck reads the blocks)
  trees    no tree but the spruces, none hangs in the air; no ore, no structures; no spruce on trails, pads, in the keep places
  markers  a walker at every marker of a trail (the eyes 1.62 over it) sees the banner of the next one and of the one before, block by block; nine
           points of the cloth, at least six free
  closed   over the ground with jumps of 1 (any fall) nobody comes from bonfire 24 through a gap of the axis z -870 (gates/gates.txt); that the axis is shut
           everywhere else is the business of tools/borders_check.py holes
  profiles seams of the relief: no cliff of ours higher than 4 out of the forms that have cliffs; the wall ridge goes on past x 751 and to the west
Usage: python3 tools/build/r3_check.py [after.bin] [ground keep water snow trees profiles markers closed]"""
import json, os, re, subprocess, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scanio import Scan, NONE
import r3, r3_relief as RL, r3_trails as TR, wall_plan as WP
OUT = r3.OUT; args = sys.argv[1:]; path = args[0] if args and args[0].endswith(".bin") else os.path.join(OUT, "after.bin")
what = [a for a in args if not a.endswith(".bin")] or ["ground", "keep", "water", "snow", "trees", "profiles", "markers", "closed"]
S = Scan(path); B = Scan(os.path.join(OUT, "base.bin")); D = np.load(os.path.join(OUT, "ground.npz")); M = json.load(open(os.path.join(OUT, "r3.json")))
H, Wt, K, T, SO = D["H"].astype(int), D["W"].astype(int), D["kind"], D["touch"], D["solid"]; X, Z = np.meshgrid(np.arange(S.x0, S.x0 + S.w), np.arange(S.z0, S.z0 + S.h)); ok = True
def eg(m, *a): return [(int(X[z, x]), int(Z[z, x])) + tuple(int(q[z, x]) for q in a) for z, x in list(zip(*np.nonzero(m)))[:8]]
def say(name, bad, txt, e=()):
    global ok
    ok &= not bad; print(f"{name}: {txt}{'  <-- FAIL' if bad else ''}", *([e] if len(e) else []))
built = np.zeros(X.shape, bool)                # what stands on the ground: bonfires, the urn, the door, the posts of the markers
for b in M["bonfires"]: built |= np.hypot(X - b[2], Z - b[4]) <= 5.5
ux, _, uz = M["urn"]; built |= (abs(X - ux) <= 4) & (abs(Z - uz) <= 5)
dx, _, dz = M["door"]; built |= (abs(X - dx) <= 4) & (abs(Z - dz) <= 4)
for m in M["markers"]: built[m['z'] - S.z0, m['x'] - S.x0] = True
def cheb(cells, n):
    """the columns not farther than n from the cells [x, z]"""
    m = np.zeros(X.shape, bool)
    for x, z in cells: m[max(z - n - S.z0, 0):max(z + n + 1 - S.z0, 0), max(x - n - S.x0, 0):max(x + n + 1 - S.x0, 0)] = True
    return m
mine = np.zeros(X.shape, bool); NAMES = []       # T-056: the places built on the frame, box by box, each with its own check of the blocks (post_check.py, wall_check.py); a new place adds its boxes here
for n, x1, z1, x2, z2 in WP.places(): mine |= (X >= x1) & (X <= x2) & (Z >= z1) & (Z <= z2); NAMES.append(n)
if os.path.exists(os.path.join(OUT, "post.json")): mine |= cheb([c[:2] for c in json.load(open(os.path.join(OUT, "post.json")))["road"]], 14); NAMES.append("the road to the Post with 14 on either side")
print("left to their own checks (T-056): %d columns: %s" % (int(mine.sum()), "; ".join(NAMES))); built |= mine
# T-057: the columns where the living White Silence put a block, one by one (silence.json cols), with their own check of every block (silence_check.py)
if os.path.exists(os.path.join(OUT, "silence.json")):
    own = np.zeros(X.shape, bool)
    for x, z in json.load(open(os.path.join(OUT, "silence.json")))["cols"]: own[z - S.z0, x - S.x0] = True
    print(f"left to silence_check.py (T-057): {int(own.sum())} columns"); mine |= own; built |= own
axis = (np.abs(np.abs(X) - 1500) < 1) | (np.abs(Z + 1500) < 1) | (Z == -870)
wall = (Z > -872) & (X >= -1504) & (X <= 751)
if "ground" in what:
    g = np.where(SO, 62, H); m = np.isin(K, (2, 3, 4, 5, 7)) & ~built; bad = m & (S.ground != g)
    say("ground", bad.any(), f"{int(m.sum())} columns of trails, slopes, pads, niche, crossings: {int(bad.sum())} differ from the grid", eg(bad, S.ground, g, K))
    m = T & (K <= 1) & ~built & ~axis; bad = m & (S.ground != g); say("ground", bad.any(), f"{int(m.sum())} columns of the relief: {int(bad.sum())} differ", eg(bad, S.ground, g))
if "keep" in what:
    was = np.where((B.water != NONE) & (B.water > B.ground), B.water, NONE); now = np.where((S.water != NONE) & (S.water > S.ground), S.water, NONE)
    ice = (Z <= -890) & (S.ground == was) & (was != NONE)                    # packed ice of the winter reads as ground, at the level of the old water
    ch = (S.ground != B.ground) & ~ice & ~((Z <= -890) & ((B.flags & 8) > 0))      # a pool of lava of the seed is stone now
    for p in r3.read_plots():
        if p["mark"] != "keep" or p["under"]: continue
        ins = r3.r1.plot_dist(p, X, Z) <= 0; bad = ins & ch & (K == 0) & ~T & ~built; used = ins & (K > 0) & ~np.isin(K, (1,)); riv = ins & T
        say("keep", bad.any() or used.any(), f"{p['id']}: {int(ins.sum())} columns, changed {int(bad.sum())}, trails and pads inside {int(used.sum())}, of the frame (the bed of the river, the foot of the Wall) {int(riv.sum())}", eg(bad, S.ground, B.ground))
    old = (X >= -1504) & (X <= 751); south = old & (Z > -890) & ~built & (K != TR.K_NICHE); bad = south & ((S.ground != B.ground) | (now != was)); fr = south & T
    say("keep", bad.any() or fr.any(), f"the old world south of z -890 ({int(south.sum())} columns): {int(bad.sum())} changed, {int(fr.sum())} in the grid of the frame", eg(bad | fr, S.ground, B.ground, K))
if "water" in what:
    wet = (S.water != NONE) & (S.water > S.ground); m = np.isin(K, (2, 4)) & wet; say("water", m.any(), f"{int(m.sum())} wet columns on trails and pads", eg(m, S.water, S.ground))
    m = wet & T & (Wt != NONE) & ~SO & (S.water != Wt) & ~axis & ~mine; say("water", m.any(), f"{int((wet & T).sum())} columns of water of the frame: {int(m.sum())} at another level", eg(m, S.water, Wt))
    lvl = np.where(wet, S.water, -999); run = np.zeros(X.shape, bool)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): q = np.roll(lvl, sh, ax); run |= ~wet & (q > S.ground) & (q > -999) & ~SO
    run[0] = run[-1] = False; run[:, 0] = run[:, -1] = False; m = run & T & (S.ground != 62) & ~axis & (np.abs(X) <= 1500) & (Z >= -1500); say("water", m.any(), f"{int(m.sum())} dry columns of the frame lower than still water next to them", eg(m, S.ground, H))
    for n, (x, y, z) in M["polynyas"].items(): q = (S.water if (S.water[S.ix(x, z)] > S.ground[S.ix(x, z)]) else S.ground); a = 62 - H[z - S.z0 - 2:z - S.z0 + 2, x - S.x0 - 2:x - S.x0 + 2]; say("water", q[S.ix(x, z)] != 62 or a.min() < 4 or a.max() > 6, f"{n} ({x}, {z}): {int(a.min())}..{int(a.max())} from the ice to the bed")
if "snow" in what or "trees" in what or "water" in what:
    q = bytearray(open(os.path.join(OUT, "snow.bin"), "rb").read()); sx, sz, sw, sh = np.frombuffer(q, "<i4", 4, 4); m = np.frombuffer(q, np.uint8, offset=20).reshape(sh, sw)
    m[mine[sz - S.z0:sz - S.z0 + sh, sx - S.x0:sx - S.x0 + sw]] &= 16; f = os.path.join(OUT, "snow_check.bin"); open(f, "wb").write(q)      # T-056: the winter is not asked of the places on the frame (T-057: nor of the columns of the silence), the water under them is
    r = subprocess.run([os.path.join(r3.ROOT, "tools/terrain.sh"), "wintercheck", f], capture_output=True, text=True).stdout
    w = {a: (int(b), c) for a, b, c in re.findall(r"^W (\S+) (\d+) ?(.*)$", r, re.M)}
    if "columns" not in w: sys.exit("no answer of Terrain wintercheck:\n" + r[-600:])
    if os.path.exists(os.path.join(OUT, "silence.txt")):      # T-057: the winter counts these whatever the mask says: what the place put itself is taken off, one more or one less fails
        own = {(int(a), int(b), int(c)): v[10:].split("[")[0] for a, b, c, v in (l.split() for l in open(os.path.join(OUT, "silence.txt")))}
        for k, c in (("powder_snow", sum(v == "powder_snow" for v in own.values())), ("snow_on_nothing", sum(v == "snow" and own.get((q[0], q[1] - 1, q[2])) == "packed_ice" for q, v in own.items())), ("alien_trees", sum(v.startswith("stripped_dark_oak") for q, v in own.items() if q[0] in range(155, 170) and q[2] == -1105))):
            print(f"snow: {k}: {w[k][0]} in the world, {c} of them of the place silence"); w[k] = (abs(w[k][0] - c), w[k][1])
    if "water" in what: say("water", w["water_open"][0] > 0, f"cells of water of the frame open to a cave {w['water_open'][0]}", w["water_open"][1])
    if "snow" in what:
        print("snow: " + ", ".join(f"{k} {w[k][0]}" for k in ("columns", "covered", "ice_top")) + f", under the barrier of the axes {w.get('under_barrier', (0,))[0]}")
        for k in ("open_water", "flowing_under_sky", "flowing_above_62", "lava_under_sky", "lava_above_55", "powder_snow", "bare", "snow_on_nothing", "grass_not_snowy", "plants"): say("snow", w[k][0] > 0, f"{k} {w[k][0]}", w[k][1])
    if "trees" in what:
        print(f"trees: spruce logs {w['spruce_logs'][0]}, leaves {w['spruce_leaves'][0]}")
        for k in ("alien_trees", "floating_logs", "floating_leaves", "ore", "structure_starts"): say("trees", w[k][0] > 0, f"{k} {w[k][0]}", w[k][1])
        log = (S.flags & 1) > 0; m = log & np.isin(K, (2, 4, 6, 7)); say("trees", m.any(), f"trunks on trails, pads, the niche: {int(m.sum())}", eg(m))
if "profiles" in what:
    top = lambda s: np.where((s.water != NONE) & (s.water > s.ground), s.water, s.ground).astype(int); g = top(S); b1 = top(B); step = np.zeros(X.shape, int)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): step = np.maximum(step, np.where(np.roll(T, sh, ax), -99, g - np.roll(g, sh, ax)))      # down to the ground of the seed
    step[0] = step[-1] = 0; step[:, 0] = step[:, -1] = 0; edge = np.zeros(X.shape, bool)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): edge |= T & ~np.roll(T, sh, ax)
    b0 = np.zeros(X.shape, int)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): b0 = np.maximum(b0, b1 - np.roll(b1, sh, ax))
    m = edge & (step > 4) & (step > b0 + 1) & ~built; m[0:2] = m[-2:] = False; m[:, 0:2] = m[:, -2:] = False
    m &= (np.abs(X) <= 1500) & (Z >= -1500) & ~((D['form'] == 12) & ((np.abs(X) > 1430) | (Z < -1430)))      # the hummocks and rocks of the world's edge are cliffs on purpose
    say("profiles", m.sum() > 0, f"{int(edge.sum())} columns on the edge of the frame: {int(m.sum())} with a new cliff higher than 4", eg(m, g, b1, D['form'].astype(int)))
    for f in np.unique(D['form'][m]): q = m & (D['form'] == f); print(f"  form {f}: {int(q.sum())}", eg(q, g, b1, step))
    up = np.zeros(X.shape, int); u0 = up.copy()               # and the other way: a cut of ours into the ground of the seed; the Wall over the niche and the pad of 24 stands as it stood
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): f = T & ~np.roll(T, sh, ax); up = np.maximum(up, np.where(f, np.roll(g, sh, ax) - g, -99)); u0 = np.maximum(u0, np.roll(b1, sh, ax) - b1)
    m = (up > 4) & (up > u0 + 1) & ~built & (np.abs(X) < 1430) & (Z > -1430) & (Z < -891); say("profiles", m.sum() > 8, f"cuts into the ground of the seed higher than 4 that were not there: {int(m.sum())} columns", eg(m, g, up, u0, D['form'].astype(int)))
    crest = S.ground[(-880 - S.z0):(-860 - S.z0), :].max(0); e = crest[752 - S.x0:1500 - S.x0]; ww = crest[0:96]; print(f"profiles: the crest over the axis z -870: east {int(e.min())}..{int(e.max())}, seam x 751/752 {int(crest[751 - S.x0])}/{int(crest[752 - S.x0])}, west end {int(ww.min())}..{int(ww.max())}, seam x -1505/-1504 {int(crest[-1505 - S.x0])}/{int(crest[-1504 - S.x0])}")
if "markers" in what:
    rays, who = [], []
    for tid, ch in M["looks"].items():
        for p, q in zip(ch, ch[1:]):
            for a, b in ((p, q), (q, p)):
                e = (a[0][0] + 0.5, a[1] + 1.62, a[0][1] + 0.5); bx, by, bz = b[2]; L = np.hypot(bx + 0.5 - e[0], bz + 0.5 - e[2]); ux, uz = -(bz + 0.5 - e[2]) / L, (bx + 0.5 - e[0]) / L; who.append((tid, tuple(a[0]), tuple(b[2])))
                rays += ["%.2f %.2f %.2f %.2f %.2f %.2f" % (*e, bx + 0.5 + ux * s, by + 4 + h, bz + 0.5 + uz * s) for s in (-0.3, 0, 0.3) for h in (0.5, 1.0, 1.6)]
    f = os.path.join(OUT, "rays.txt"); open(f, "w").write("\n".join(rays) + "\n"); r = [l.split(" ", 2)[2] for l in subprocess.run([os.path.join(r3.ROOT, "tools/terrain.sh"), "look", f], capture_output=True, text=True).stdout.splitlines() if l.startswith("L ")]
    if len(r) != len(rays): sys.exit("no answer of Terrain look")
    bad = [(w, [v for v in r[9 * i:9 * i + 9] if v != "-"][:2]) for i, w in enumerate(who) if r[9 * i:9 * i + 9].count("-") < 6]; say("markers", bool(bad), f"{len(M['markers'])} posts, {len(who)} looks from one to the next and back: {len(bad)} not free", bad[:8])
if "closed" in what:
    row = next(l.split("#")[0] for l in open(os.path.join(r3.ROOT, "gates/gates.txt")) if l.startswith("border north_wall")); gap = np.zeros(X.shape, bool)
    for a, b in re.findall(r"gap=(-?\d+)\.\.(-?\d+)(?!\d|:)", row): gap |= (X >= int(a)) & (X <= int(b))      # a gap with gates is shut until its chapter: test_gates.py, test_post.py
    g = np.where((S.water != NONE) & (S.water > S.ground), S.water, S.ground).astype(np.int32).ravel(); free = ((np.abs(X) < 1500) & (Z > -1500) & ((Z != -870) | gap)).ravel(); seen = np.zeros(g.size, bool)
    f = np.array([(-905 - S.z0) * S.w - 560 - S.x0]); seen[f] = True
    while f.size:
        new = []
        for d in (1, -1, S.w, -S.w, S.w + 1, S.w - 1, -S.w + 1, -S.w - 1): q = f + d; m = free[q] & ~seen[q] & (g[q] <= g[f] + 1); q = np.unique(q[m]); seen[q] = True; new.append(q)
        f = np.concatenate(new)
    r = seen.reshape(X.shape); south = r & (Z > -870); crest = r & (Z == -871) & (S.ground > 200); xs = X[crest]
    say("closed", south.any(), f"from bonfire 24 on foot: {int((r & (Z < -870)).sum())} columns north of the Wall reached, south of it {int(south.sum())}; the crest is reached at {len(xs)} columns" + (f" (x {int(xs.min())}..{int(xs.max())})" if len(xs) else ""), eg(south, S.ground))
print("OK" if ok else "CHECK"); sys.exit(0 if ok else 1)
