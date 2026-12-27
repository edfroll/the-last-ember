#!/usr/bin/env python3
"""T-042: the Pass and the Healing Vale in the saved world (run by tools/build/valley_step.sh after the blocks; server stopped):
only the listed blocks changed and all of them lie in the boxes; walks without jumps there and back (the road, every niche, the top of the
whole tower, the note of the sword, bonfire 13 -> the font -> the pier); the lake is seen through the arch and the sword from the road (rays);
the palettes, the counts, the ragged edge."""
import json, math, os, re, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2_valley as V, walkcheck as WC
from scanio import Scan
from worldblocks import World
M = json.load(open(os.path.join(V.OUT, "valley.json"))); bad = 0
def rep(ok, t):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + t)


P = {}
for l in open(os.path.join(V.OUT, "valley.txt"), encoding="utf-8"):
    a = l.split(None, 3)
    if len(a) == 4: P[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
def box_of(x, z): return next((n for n, b in V.BOXES.items() if b[0] <= x <= b[2] and b[1] <= z <= b[3]), None)
rep(all(box_of(x, z) for x, y, z in P), "%d blocks, all inside the %d boxes" % (len(P), len(V.BOXES)))
n = 0; out = 0; cols = {(x, z) for x, y, z in P}
SC = all(os.path.exists(os.path.join(V.OUT, "valley_%s_pre.bin" % name)) for name in V.BOXES)          # (T-053: a world from the archive has no scans of before the step: then only the blocks are looked at)
for name, b in V.BOXES.items() if SC else ():
    A, C = Scan(os.path.join(V.OUT, "valley_%s_pre.bin" % name)), Scan(os.path.join(V.OUT, "valley_%s_post.bin" % name))
    D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water); n += int(D.sum())
    out += sum((int(x) + A.x0, int(z) + A.z0) not in cols for z, x in zip(*np.nonzero(D)))
if not SC: print("     no scans of before the step (a world from the archive): what changed outside is compared by valley_step.sh only")
else: rep(out == 0, "columns changed by this run: %d (0 on a repeat); changed without a block of the step: %d" % (n, out))
S = World(*[V.BOXES["saddle"][i] for i in (0, 1, 2, 3)], 70, 178); L = World(-960, -150, -870, -28, 60, 104)
gs = lambda x, y, z: S.get(x, y, z); gl = lambda x, y, z: L.get(x, y, z)

# ---- walks
def both(get, a, goals, box, y1, y2, what):
    f = WC.reach(get, a, box, y1, y2)
    for t, g in goals:
        c = [q for q in f if abs(q[0] - g[0]) <= g[3] and abs(q[1] - g[2]) <= g[3] and abs(q[2] - g[1]) <= 0.6]
        ok = bool(c) and a in WC.reach(get, min(c, key=lambda q: math.hypot(q[0] - g[0], q[1] - g[2])), box, y1, y2); rep(ok, "%s: %s, there and back without jumps" % (what, t))
st = (-714, -97, 84.5); st = min(((x, z, s) for x in range(-717, -712) for z in range(-101, -94) for s, k in WC.surfaces(gs, x, z, 80, 92) if V.gk(x, z) == 2), key=lambda q: abs(q[0] + 714) + abs(q[1] + 98))
o = M["outpost"]; fl = math.floor
goals = [("the western gate of the pass", (-780, 110.5, -80, 1)), ("the top of the whole tower", (fl(o["top"][0]), o["top"][1], fl(o["top"][2]), 0)), ("the ground floor, the barrel", (-770, 117, -74, 1)),
         ("the ruined tower", (-770, 117, -86, 1)), ("the upper floor of the ruin", (-770, 127, -84, 1)), ("the arch", (-770, 127, -80, 1)), ("the note of the sword", (*M["sword"]["note"]["stand"], 0))]
for r in M["rocks"]:
    for i, q in enumerate(r["niches"]):
        s = WC.surfaces(gs, q[0], q[2], q[1] - 1, q[1]); goals += [("rockfall %d, niche %d" % (r["k"], i + 1), (x, s[-1][0] if s else 0, z, 0)) for x in (q[0], q[3]) for z in (q[2], q[5])]
both(gs, st, goals, V.BOXES["saddle"][:4], 78, 142, "the pass")
both(gl, (-915, -45, 81.0), [("the font", (-915, 81, -56, 0)), ("the Keeper", (-911, 81, -58, 0)), ("his bed", (-919, 81, -58, 1)), ("the pier", (-915, 77, -80, 0)), ("the northern floor", (-917, 81, -64, 1))], (-960, -150, -870, -28), 70, 100, "the vale")

# ---- the rockfalls
c = [r["centre"] for r in M["rocks"]]; tr = next(t for t in V.R2M["trails"] if t["id"] == "12_13"); idx = lambda q: min(range(len(tr["cells"])), key=lambda i: math.hypot(tr["cells"][i][0] + 0.5 - q[0], tr["cells"][i][1] + 0.5 - q[1]))
def span(r): i = [k for k, q in enumerate(tr["cells"]) if any(q[0] == a[0] and q[1] == a[1] for a in r["cells"])]; return min(i), max(i)
SM = [np.mean([tr['cells'][min(max(i + k, 0), len(tr['cells']) - 1)] for k in (-2, -1, 0, 1, 2)], 0) for i in range(len(tr['cells']))]
def eu(i, j): return sum(math.dist(SM[k], SM[k + 1]) for k in range(i, j))
a, b_ = span(M["rocks"][0]), span(M["rocks"][1]); gate = next(i for i, q in enumerate(tr["cells"]) if q[0] <= V.OX2)
rep(eu(a[1], b_[0]) >= 19.9 and eu(b_[1], gate) >= 11.9, "between the stretches %.1f (>= 20), to the outpost %.1f (>= 12); lengths %.1f and %.1f" % (eu(a[1], b_[0]), eu(b_[1], gate), eu(*a), eu(*b_)))
rep(all(r["steps"] <= 5 and len(r["niches"]) == 2 and len(r["boulders"]) == 15 for r in M["rocks"]), "2 niches each, at most %s steps to one, 15 boulders" % [r["steps"] for r in M["rocks"]])

# ---- the sword, the outpost: rays over the saved blocks
W2 = World(-960, -150, -640, -40, 62, 178); T = re.compile(r"air|glass|_wall|fence|grass|fern|lantern|cobweb|vine|root|flower|bluet|daisy|allium|lily|carpet|snow\b|sign")
def clear(p, q):
    d = math.dist(p, q); m = int(d / 0.3)
    for i in range(3, m - 2):
        t = i / m; x, y, z = (fl(p[j] + (q[j] - p[j]) * t) for j in range(3))
        if not (-960 <= x <= -640 and -150 <= z <= -40 and 62 <= y <= 178): continue
        s = W2.get(x, y, z)
        if s and not T.search(s): return False
    return True
sw = M["sword"]; pts = [(sw["x"] - 0.05 + dx, y + 0.5, sw["z"] + 0.5) for y in range(sw["y"][0] + 4, sw["y"][1]) for dx in (-0.1, 1.15)]
saddle = idx((-770.5, 0, -80.5)); seen = []
for i in range(0, saddle, 4):
    x, z = tr["cells"][i]; e = (x + 0.5, V.gh(x, z) + 2.62, z + 0.5); k = sum(clear(e, p) for p in pts); seen.append((round(eu(i, saddle)), k))
far = max((d for d, k in seen if k >= 3), default=0); rep(far >= 40, "the sword is seen %d blocks before the saddle; %s" % (far, seen))
lake = [(x + 0.5, 77.0, z + 0.5) for x in range(-945, -885, 6) for z in range(-130, -70, 6)]; ro = [(-915 + dx, y + 0.5, -59 + dz) for dx in (-6, 0, 6) for dz in (-6, 0, 6) for y in (84, 92, 96)]
best = max((sum(clear((x + 0.5, V.gh(x, -80) + 2.62, -79.5), p) for p in lake), x) for x in range(-764, -756)); rep(best[0] >= 1, "from the road before the arch: %d of %d points of the lake seen (x %d)" % (best[0], len(lake), best[1]))
t = tuple(o["top"]); e = [(-771.68, t[1] + 1.62, z) for z in (-75.7, -75.5, -75.3)]      # at the parapet
a1 = max(sum(clear(q, p) for p in lake) for q in e); a2 = max(sum(clear(q, p) for p in ro) for q in e); rep(a1 >= 10 and a2 >= 1, "from the top of the tower: %d points of the lake, %d of the rotunda" % (a1, a2))

# both towers stand over the slope: points of the walls above the arch, seen from the road before the saddle and from the vale
from_e = [(tr["cells"][i][0] + 0.5, V.gh(*tr["cells"][i]) + 2.62, tr["cells"][i][1] + 0.5) for i in range(0, saddle, 3)]; from_w = [(-905.5, 82.62, -40.5), (-880.5, V.gh(-881, -90) + 2.62, -89.5), (-914.5, 78.62, -79.5), (-840.5, V.gh(-841, -80) + 2.62, -79.5), (-815.5, V.gh(-816, -80) + 2.62, -79.5)]
for nm, z1, z2, hi in (("the whole tower", -77, -71, 139), ("the ruin", -89, -83, 134)):
    for side, xw, eyes in (("from the climb", V.TX2 + 1.05, from_e), ("from the vale", V.TX1 - 0.05, from_w)):
        q = [(xw, y + 0.5, z + 0.5) for y in range(129, hi) for z in range(z1, z2 + 1)]; q = [p for p in q if V.gh(fl(p[0]), fl(p[2])) < p[1]]; k = [sum(clear(x, p) for p in q) for x in eyes]
        rep(max(k) >= 6, "%s %s: at most %d of %d points of its walls over the slope seen, from %d of %d places" % (nm, side, max(k), len(q), sum(v >= 3 for v in k), len(k)))

# ---- palettes and counts
cnt = Counter(); 
for (x, y, z), s in P.items():
    if V.OX1 <= x <= V.OX2 and V.OZ1 <= z <= V.OZ2 and s != "minecraft:air": cnt[s.split("[")[0][10:]] += 1
w = {k: cnt[k] for k in ("stone_bricks", "mossy_stone_bricks", "andesite", "cracked_stone_bricks")}; t = sum(w.values()); rep(True, "outpost: %s" % {k: round(100 * v / t) for k, v in w.items()})
rep(12 <= len(M["trees"]) <= 18 and 6 <= len(M["rotunda"]["lamps"]) <= 8 and len(M["sheep"]["spots"]) == 10, "%d trees, %d lamps, %d places of sheep" % (len(M["trees"]), len(M["rotunda"]["lamps"]), len(M["sheep"]["spots"])))
E = [(x, z) for v in M["edges"].values() for x, z in v]; K = V.GK
near = min(int(min((abs(i) if abs(i) > abs(j) else abs(j)) for i in range(-9, 10) for j in range(-9, 10) if K[z + j - V.Z0, x + i - V.X0] in (2, 4)) if (np.isin(K[z - 9 - V.Z0:z + 10 - V.Z0, x - 9 - V.X0:x + 10 - V.X0], (2, 4))).any() else 99) for x, z in E)
rep(near >= 4 and max(y for (x, y, z), s in P.items() if (box_of(x, z) or "").startswith("edge")) < 131, "%d spruces of the edge, the nearest trail or pad %d away, all below 130" % (len(E), near))
print("valley_check: %d bad" % bad); sys.exit(bad > 0)
