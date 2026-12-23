#!/usr/bin/env python3
"""T-046: the Watch gate in the saved world (run by tools/build/watch_step.sh after the blocks; server stopped): only the listed blocks
changed; the ways without jumps; the plane of the border (z -620) shut from the floor to y 319 over the whole gorge, shut and open but for
the passage; no masonry of T-041 left; the towers full where borders.sh looks; light on the square; snow whole at the edge."""
import json, os, sys
from collections import deque
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import watch_plan as P, watch_routes as R, watch_build as BB, walkcheck as WC
from scanio import Scan
M = json.load(open(os.path.join(P.OUT, "watch.json"), encoding="utf-8")); bad = 0; F = P.F
def rep(ok, t):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + t)
Q = {}
for l in open(os.path.join(P.OUT, "watch.txt"), encoding="utf-8"):
    a = l.split(None, 3)
    if len(a) == 4: Q[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
cols = {(x, z) for x, y, z in Q}
A, C = Scan(os.path.join(P.OUT, "watch_pre.bin")), Scan(os.path.join(P.OUT, "watch_post.bin")); D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water)
out = sum((int(x) + A.x0, int(z) + A.z0) not in cols for z, x in zip(*np.nonzero(D))); rep(out == 0, "columns changed by this run: %d (0 on a repeat); changed without a block of the step: %d" % (int(D.sum()), out))
get, go = R.getter(); nm = lambda s: (s or P.AIR).split("[")[0].split("{")[0]; closed, open_ = BB.states()
wrong = [(q, s, get(*q)) for q, s in Q.items() if nm(get(*q)) != nm(s)]; rep(not wrong, "the world holds the %d listed blocks (%d differ %s)" % (len(Q), len(wrong), wrong[:3]))
for k, st in R.ways(M).items():
    try: rep(True, "way %s: %d cells, there and back without jumps" % (k, len(R.walk(R.getter(k == "wt_out")[1], st))))
    except SystemExit as e: rep(False, "way %s: %s" % (k, e))
full = lambda s: nm(s) == "minecraft:barrier" or WC.kind(s or P.AIR) == "solid" and "_slab" not in s and "_stairs" not in s and "bars" not in s
hole = [(x, y) for x in range(P.G1 - 3, P.G2 + 4) for y in range(F + 1, 320) if not full(get(x, y, P.AXIS))]; rep(not hole, "the plane z %d is shut from %d to 319 (%d holes %s)" % (P.AXIS, F + 1, len(hole), hole[:4]))
hole = [(x, y) for x in range(P.G1, P.G2 + 1) for y in range(-64, F + 1) if not full(get(x, y, P.AXIS))]; rep(not hole, "and under the gorge down to -64 (%d holes %s)" % (len(hole), hole[:4]))
hole = {(x, y) for x in range(P.G1 - 3, P.G2 + 4) for y in range(F + 1, 320) if not full(open_.get((x, y, P.AXIS)) or get(x, y, P.AXIS))}
rep(hole == {(x, y) for x in range(P.GX[0], P.GX[1] + 1) for y in range(P.GY[0], P.GY[1] + 1)}, "with the gate open its only hole is the passage: %d cells" % len(hole))
wt = [q for q in ((x, y, P.AXIS) for x in (-890, -889, -872) for y in range(F + 1, P.TOP)) if not full(get(*q)) or nm(get(*q)) == "minecraft:barrier"]; rep(not wt, "the towers in the plane of the border beside the gap: full blocks (%d not)" % len(wt))
old = [(x, y, z) for x in range(P.G1, P.G2 + 1) for z in range(*P.WZ) for y in range(P.TOP + 2, 200) if nm(get(x, y, z)) not in ("minecraft:air", "minecraft:barrier")]; rep(not old, "nothing of the old masonry over the gate (%d)" % len(old))
# ---------------------------------------------------------------- light on the square (block light only), without the bonfire
L = {}; q = deque()
for (x, y, z), s in Q.items():
    if "lantern[" in s: L[(x, y, z)] = 15; q.append((x, y, z))
while q:
    c = q.popleft()
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2]); v = L[c] - 1; k = WC.kind(get(*n) or P.AIR)
        if v > L.get(n, 0) and (k in ("air", "tall") or "bars" in (get(*n) or "")): L[n] = v; q.append(n)
sq = [(x, z) for x in range(P.G1 - 3, P.G2 + 4) for z in range(-614, -578) if WC.kind(get(x, F + 1, z) or P.AIR) == "air" and WC.kind(get(x, F, z) or P.AIR) == "solid"]; a, b_, c_, d_ = P.PAD; far = [c for c in sq if not (a <= c[0] <= c_ and b_ <= c[1] <= d_)]; lo = min((L.get((x, F + 1, z), 0), x, z) for x, z in far); rep(lo[0] >= 2, "light on the %d cells of the square (the pad has its bonfire): at least %d (at %d %d)" % (len(far), *lo))
sn = [x for x in range(P.G1, P.G2 + 1) if nm(get(x, F + 1, P.BOX[1])) == "minecraft:snow"]; rep(len(sn) >= 14, "snow at the edge of the box: %d of 16" % len(sn))
print("watch_check: " + ("OK" if not bad else "%d FAILED" % bad)); sys.exit(bad > 0)
