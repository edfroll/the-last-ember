#!/usr/bin/env python3
"""T-049: the places of the band of the Ebb in the saved world (run by tools/build/ebb_step.sh after the blocks; server stopped): only the
listed blocks changed; the signs (a hook of 9 blocks on calcite) at every place; the ways; the containers; no light but the fires; no water
in a dry place; the leader's table in the sight of the sea."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ebb_build as EB, ebb_plan as P, ebb_routes as R
from scanio import Scan
from worldblocks import World
M = json.load(open(os.path.join(P.OUT, "ebb.json"), encoding="utf-8")); bad = 0
def rep(ok, t):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + t)
Q = {}
for l in open(os.path.join(P.OUT, "ebb.txt"), encoding="utf-8"):
    a = l.split(None, 3)
    if len(a) == 4 and a[0] != "#": Q[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
cols = {(x, z) for x, y, z in Q}; tot = out = 0
for n in P.boxes():
    A, C = (Scan(os.path.join(P.OUT, "%s_%s.bin" % (n, k))) for k in ("pre", "post")); D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water); tot += int(D.sum()); out += sum((int(x) + A.x0, int(z) + A.z0) not in cols for z, x in zip(*np.nonzero(D)))
rep(out == 0, "columns changed by this run: %d (0 on a repeat); changed without a block of the step: %d" % (tot, out))
WS = {n: World(*b) for n, b in P.boxes().items()}
def g(x, y, z):
    for n, b in P.boxes().items():
        if b[0] <= x <= b[2] and b[1] <= z <= b[3] and b[4] <= y <= b[5]: return WS[n].get(x, y, z) or P.AIR
    return P.AIR
nm = lambda s: s.split("[")[0].split("{")[0]
ALT = {tuple(q): {"minecraft:" + a, "minecraft:" + c} for q, a, c in M["alt"]}      # a camp stands in one of its two states
wrong = [(q, s, g(*q)) for q, s in Q.items() if nm(g(*q)) != nm(s) and nm(g(*q)) not in ALT.get(q, ())]; rep(not wrong, "the world holds the %d listed blocks (%d differ %s)" % (len(Q), len(wrong), wrong[:3]))
BACK = {"north": (0, 1), "south": (0, -1), "west": (1, 0), "east": (-1, 0)}; lone = []      # a wall banner holds to a block in both states of a camp
for fn in ["ebb.txt"] + ["ebb_camp%d_%s.txt" % (k, s) for k in (1, 2, 3) for s in ("live", "gone")]:
    for l in open(os.path.join(P.OUT, fn), encoding="utf-8"):
        a = l.split(None, 3)
        if len(a) == 4 and "wall_banner" in a[3]:
            x, y, z = map(int, a[:3]); d = BACK[a[3].split("facing=")[1].split("]")[0].split(",")[0]]; b = nm(g(x + d[0], y, z + d[1]))
            if any(w in b for w in ("air", "water", "slab", "banner")): lone.append((fn, x, y, z, b))
rep(not lone, "every wall banner has a wall behind it, in both states %s" % lone[:4])
for n, s in M["sites"].items():
    c = s["palm"]; rep(len(c) == 9 and all(nm(g(*q)) == "minecraft:polished_blackstone" for q in c), "%s: the sign, %d blocks" % (n, len(c)))
    r = s["rect"]; wet = [q for q in Q if r[0] <= q[0] <= r[2] and r[1] <= q[2] <= r[3] and nm(g(*q)) in ("minecraft:water", "minecraft:lava")]; rep(not wet, "%s: dry" % n)
L = [q for q, s in Q.items() if any(k in s for k in ("lantern", "torch", "lit=true"))]; rep(L == [tuple(M["sites"]["camp_1"]["fire"])], "lights: only the fire of the first camp %s" % L[:4])
B = {n: s.get("containers", []) for n, s in M["sites"].items() if s.get("containers")}; have = [q for q, s in Q.items() if nm(s) in ("minecraft:barrel", "minecraft:chest")]; rep(set(B) == {"camp_1", "camp_2", "camp_3", "trace_2"} and len(have) == 4, "containers: %s" % B)
for s in ("trail", "spur"):
    v = {(x, z): y for x, z, y in M[s + "_surf"]}; st = max(abs(v[q] - v[(q[0] + i, q[1] + j)]) for q in v for i, j in ((1, 0), (0, 1)) if (q[0] + i, q[1] + j) in v); rep(st <= 0.5, "%s: %d cells long, steps up to %.1f, marks %d" % (s, len(M[s]), st, len(M[s + "_marks"])))
for k, (b, stops, j) in R.ways(M).items():
    try: q = R.walk(b, stops, j); rep(True, "way %s: %d cells, there and back %s" % (k, len(q), "(steps of a block of the natural ground: %d)" % sum(abs(a[2] - c[2]) > 0.6 for a, c in zip(q, q[1:])) if j else "without jumps"))
    except SystemExit as e: rep(False, "way %s: %s" % (k, e))
def ray(a, e):
    d = math.dist(a, e); n = int(d * 5)
    for i in range(3, n):
        q = tuple(math.floor(a[j] + (e[j] - a[j]) * i / n) for j in range(3)); s = g(*q)
        if nm(s)[10:] not in ("air", "cave_air", "short_grass", "tall_grass", "fern", "water"): return q, s
    return None
t = M["sites"]["camp_1"]["table"]; e = (t[0] - 0.7, t[1] + 1.62, t[2] + 0.5); h = [ray(e, (x, 62.9, z)) for x in (-1330, -1318) for z in (-262, -256)]; rep(None in h, "from the table of camp 1 the water over the ship is seen inside the box: %s" % h[:2])
print("ebb_check: " + ("OK" if not bad else "%d FAILED" % bad)); sys.exit(bad > 0)
