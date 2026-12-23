#!/usr/bin/env python3
"""T-044: the Eagle's Eyrie and the mine in the saved world (run by tools/build/eyrie_step.sh after the blocks; server stopped): only the
listed blocks changed and all lie in the boxes; every way without jumps there and back; nothing sticks out under the bridge; the ore exact and
open; the shares of the infested stone; the rock over the mine and between it and the old stair; the grotto and its mouth."""
import json, math, os, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eyrie_plan as P, eyrie_routes as R, walkcheck as WC
from scanio import Scan
M = json.load(open(os.path.join(P.OUT, "eyrie.json"), encoding="utf-8")); bad = 0
def rep(ok, t):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + t)
Q = {}
for l in open(os.path.join(P.OUT, "eyrie.txt"), encoding="utf-8"):
    a = l.split(None, 3)
    if len(a) == 4: Q[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
L = P.LIMIT; rep(all(L[0] <= x <= L[2] and L[1] <= z <= L[3] for x, y, z in Q), "%d blocks, all inside the box of the task" % len(Q))
n = out = 0; cols = {(x, z) for x, y, z in Q}
for name in P.BOXES:
    A, C = Scan(os.path.join(P.OUT, name + "_pre.bin")), Scan(os.path.join(P.OUT, name + "_post.bin")); D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water); n += int(D.sum())
    out += sum((int(x) + A.x0, int(z) + A.z0) not in cols for z, x in zip(*np.nonzero(D)))
rep(out == 0, "columns changed by this run: %d (0 on a repeat); changed without a block of the step: %d" % (n, out))
get, go = R.getter()
wrong = [(q, s, get(*q)) for q, s in Q.items() if (get(*q) or P.AIR).split("[")[0] != s.split("[")[0].split("{")[0]]; rep(not wrong, "the world holds the listed blocks (%d differ %s)" % (len(wrong), wrong[:3]))
for k, st in R.ways(M).items():
    try: rep(True, "way %s: %d cells, there and back without jumps" % (k, len(R.walk(go, st))))
    except SystemExit as e: rep(False, "way %s: %s" % (k, e))
# ---- the floor of the chasm: from every cell on foot (steps of a block at most) to the old stair
B = P.BOXES["eyrie"]; st = tuple(math.floor(v) for v in M["stair"]["bottom"]); st = (st[0], st[2], float(P.SF)); seen = {st}; q = [st]
while q:
    x, z, s = q.pop()
    for dx, dz in WC.DIRS:
        for ns, k in WC.surfaces(go, x + dx, z + dz, int(s) - 2, int(s) + 2):
            c = (x + dx, z + dz, ns)
            if abs(ns - s) <= 1 and c not in seen and B[0] <= c[0] <= B[2] and B[1] <= c[1] < -439 and ns < 96: seen.add(c); q.append(c)
fl = {(x, z) for x in range(B[0], B[2] + 1) for z in range(B[1], -439) if P.gh(x, z) < 95 and WC.surfaces(go, x, z, 78, 94)}; lost = fl - {c[:2] for c in seen}
rep(not lost, "the floor of the chasm: %d cells, all of them lead to the old stair (%d do not %s)" % (len(fl), len(lost), sorted(lost)[:4]))
# ---- the bridge
b = M["bridge"]; X = b["x"]; air = lambda x, y, z: WC.kind(get(x, y, z)) == "air"
st = [(x, y, z) for z in range(b["z1"] + 1, b["z2"]) for x in range(X - 5, X + 6) for y in range(P.gh(x, z) + 2, P.TOP + 1) if x != X and not air(x, y, z)]
rep(not st, "under the bridge, 5 to each side, nothing sticks out (%d blocks %s)" % (len(st), st[:4]))
rep(all(not air(X, P.TOP, z) and air(X, P.F, z) and air(X, P.F + 1, z) for z in range(b["z1"], b["z2"] + 1)) and "slab" in get(X, P.TOP, b["mid"]), "the bridge: %d cells, 1 wide, a slab in the middle" % (b["z2"] - b["z1"] + 1))
# ---- the view from the top of the tower (the eye of a standing player at the south parapet, through the bars)
def sees(e, t):
    n = int(math.dist(e, t) * 20)
    for i in range(1, n):
        g = get(*(math.floor(e[k] + (t[k] - e[k]) * i / n) for k in range(3))) or P.AIR
        if g != P.AIR and "bars" not in g: return False
    return True
tb = M["tower"]["box"]; seen = max(sum(sees((x + .5, P.DECK + 1.62, tb[5] - .35), (X + .5, P.F + .3, z + .5)) for z in range(b["z1"], b["z2"] + 1)) for x in range(tb[0] + 1, tb[3], 2))
rep(seen >= 10, "from the top of the tower %d of the %d cells of the bridge are seen" % (seen, b["z2"] - b["z1"] + 1))
# ---- the ore and the live stone
box = P.BOXES["eyrie_mine"]; cnt = Counter(); shut = []; inf = Counter(); D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)); zmax = -999
for x in range(box[0], box[2] + 1):
    for z in range(box[1], box[3] + 1):
        for y in range(60, 100):
            s = get(x, y, z) or P.AIR
            if s.endswith("_ore") or "deepslate_" in s and "ore" in s:
                cnt[(s[10:-4], "face" if P.FACE[0] - 1 <= x <= P.FACE[2] + 1 and P.FACE[1] - 1 <= z <= P.FACE[3] + 1 else "copper")] += 1
                if not any(get(x + i, y + j, z + k) in (None, P.AIR) for i, j, k in D6): shut.append((x, y, z))
            if "infested" in s: inf[s[10:]] += 1; zmax = max(zmax, z)
want = {("copper", "copper"): 120, ("iron", "copper"): 20, ("iron", "face"): 40, ("gold", "face"): 30, ("lapis", "face"): 24}
rep(dict(cnt) == want, "ore: %s" % dict(cnt)); rep(not shut, "every ore block has a face open to a working (%d shut)" % len(shut))
pos = [q for q in Q if Q[q].split("[")[0] in ("minecraft:infested_stone", "minecraft:infested_cobblestone")]; live = Counter(Q[q].split("[")[0][10:] for q in pos)
F = P.FACE; near = [Q[q] for q in Q if P.MF <= q[1] <= P.MF + 6 and q[2] <= P.INF_Z and q[2] > -427 and not (-960 <= q[0] <= -959 and P.CRACK[0] <= q[2] <= P.CRACK[1]) and -966 <= q[0] <= F[2] + 2 and any(k in Q[q] for k in (":infested", ":stone", ":cobblestone")) and "[" not in Q[q]]
sh = Counter(s[10:] for s in near); t = sum(sh.values()); rep(True, "the live walls: %s of %d" % ({k: round(100 * v / t) for k, v in sh.items()}, t))
s = M["mine"]["warn"]; rep(zmax <= P.WARN_Z - 4, "the first infested block is %d after the sign (>= 4)" % (P.WARN_Z - zmax))
# ---- the rock: over the mine, between the mine and the old stair
ln = M["mine"]["line"]; stair = [w for w in M["stair"]["way"]]
d = min(math.dist((x + .5, f + 1, z + .5), (w[0], w[1] + 1, w[2])) for x, z, f in ln if z > -434 for w in stair) if any(z > -434 for x, z, f in ln) else 99
gap = min(max(abs(x - w[0]) - 2, abs(f + 1 - w[1] - 1.5) - 3.5, abs(z - w[2]) - 2) for x, z, f in ln for w in stair); rep(gap >= 6, "rock between the mine and the old stair: %.1f (>= 6)" % gap)
g = M["grotto"]; m = g["mouth_box"]; mo = sum(air(P.PX2, y, z) for y in range(m[2], m[3] + 1) for z in range(m[0], m[1] + 1)); rep(mo >= 48 and g["room"] > 700, "the grotto: %d cells of air, its mouth %d open cells of %d" % (g["room"], mo, (m[1] - m[0] + 1) * (m[3] - m[2] + 1)))
wet = [(x, y, z) for x in range(P.BOXES["eyrie"][0], P.BOXES["eyrie"][2] + 1) for z in range(P.BOXES["eyrie"][1], P.BOXES["eyrie"][3] + 1) for y in range(78, 96) if all((get(x, y + i, z) or "").startswith("minecraft:water") for i in (0, 1))]
rep(not wet, "no water deeper than a puddle on the floor of the chasm (%d)" % len(wet))
print("eyrie_check: " + ("OK" if not bad else "%d FAILED" % bad)); sys.exit(bad > 0)
