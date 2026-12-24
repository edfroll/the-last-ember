#!/usr/bin/env python3
"""T-047: the Isle of Mists and the Sunken Temple in the saved world (run by tools/build/isle_step.sh after the blocks; server stopped): only
the listed blocks changed; the ways without jumps there and back; the well and the passage dry and closed; out of the water a way to the
bonfire; a boat 3 wide from the Harbor; the labyrinth counted over the blocks of the world; the rooms with air; the doors shut; gold only
where the zone keeps it."""
import json, math, os, sys
from collections import Counter, deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import isle_maze as MZ, isle_plan as P, isle_routes as R, walkcheck as WC
from scanio import Scan
from worldblocks import World
M = json.load(open(os.path.join(P.OUT, "isle.json"), encoding="utf-8")); bad = 0
def rep(ok, t):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + t)
Q = {}
for l in open(os.path.join(P.OUT, "isle.txt"), encoding="utf-8"):
    a = l.split(None, 3)
    if len(a) == 4: Q[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
cols = {(x, z) for x, y, z in Q}; tot = out = 0
for n in ("isle", "isle_temple"):
    A, C = (Scan(os.path.join(P.OUT, "%s_%s.bin" % (n, k))) for k in ("pre", "post")); D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water); tot += int(D.sum()); out += sum((int(x) + A.x0, int(z) + A.z0) not in cols for z, x in zip(*np.nonzero(D)))
rep(out == 0, "columns changed by this run: %d (0 on a repeat); changed without a block of the step: %d" % (tot, out))
WI, WT = World(*P.BOXES["isle"]), World(*P.BOXES["isle_temple"]); inn = lambda n, x, y, z: P.BOXES[n][0] <= x <= P.BOXES[n][2] and P.BOXES[n][1] <= z <= P.BOXES[n][3] and P.BOXES[n][4] <= y <= P.BOXES[n][5]
G = {}
def g(x, y, z):
    q = (x, y, z)
    if q not in G: G[q] = (WI.get(*q) if inn("isle", *q) else WT.get(*q) if inn("isle_temple", *q) else None) or P.AIR
    return G[q]
nm = lambda s: (s or P.AIR).split("[")[0].split("{")[0]; WETS = ("water", "kelp", "kelp_plant", "seagrass", "tall_seagrass", "bubble_column")
def water(x, y, z): return nm(g(x, y, z))[10:] in WETS
wrong = [(q, s, g(*q)) for q, s in Q.items() if nm(g(*q)) != nm(s)]; rep(not wrong, "the world holds the %d listed blocks (%d differ %s)" % (len(Q), len(wrong), wrong[:3]))
_, go = R.getter()
for k, st in R.ways(M).items():
    try: rep(True, "way %s: %d cells, there and back without jumps" % (k, len(R.walk(go, st))))
    except SystemExit as e: rep(False, "way %s: %s" % (k, e))
D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
# ---------------------------------------------------------------- the well and the passage: dry, closed
s = tuple(M["pass"]["pool"]); seen = {s}; q = deque([s]); wetn = set(); esc = None
while q:
    c = q.popleft()
    for d in D6:
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        if n in seen or n[1] > 101: continue
        t = g(*n)
        if water(*n) or "waterlogged=true" in t: wetn.add(n)
        elif WC.kind(t) == "air" or any(k in t for k in ("trapdoor", "stairs", "slab", "sign", "wall")): seen.add(n); q.append(n)
own = lambda n: P.HOLE[0] <= n[0] <= P.HOLE[2] and P.HOLE[1] <= n[2] <= P.HOLE[3] and n[1] == P.WF or P.PX[0] <= n[0] <= P.PX[1] and P.POOL[0] <= n[2] <= P.POOL[1] and n[1] == P.WF
box = [(min(c[i] for c in seen), max(c[i] for c in seen)) for i in range(3)]; rep(all(map(own, wetn)) and box[0][0] >= P.WELL[0] - 1 and box[2][1] <= P.POOL[1], "the well and the passage: %d cells of air, water only in the two pools (%d others), %s" % (len(seen), sum(not own(n) for n in wetn), box))
s = tuple(M["pass"]["sump"]); C = {(x, y, z) for x in range(s[0], s[3] + 1) for y in range(s[1], s[4] + 1) for z in range(s[2], s[5] + 1)}; rep(all(water(*c) for c in C) and all(not water(c[0] + d[0], c[1] + d[1], c[2] + d[2]) for c in C for d in D6 if (n := (c[0] + d[0], c[1] + d[1], c[2] + d[2])) not in C and s[2] <= n[2] <= s[5]), "the flooded way: %d cells, closed all round" % (s[5] - s[2] + 1))
hole = [(x, z) for x in range(P.HOLE[0], P.HOLE[2] + 1) for z in range(P.HOLE[1], P.HOLE[3] + 1)]; rep(all(all(water(x, y, z) for y in range(P.WF - 2, P.WF + 1)) and all(g(x, y, z) == P.AIR or "trapdoor" in g(x, y, z) for y in range(P.WF + 1, 104)) for x, z in hole), "the opening of the well: free over 3 of water")
rk = min(sum(1 for y in range(44 if z < P.POOL[0] else 39, P.gh(x, z) + 1) if WC.kind(g(x, y, z)) != "air" and not water(x, y, z)) for x in range(P.PX[0], P.PX[1] + 1) for z in range(P.DRY[0] + 8, P.SUMP[1] + 1)); rep(rk >= 3, "rock over the passage: %d (>= 3)" % rk)
# ---------------------------------------------------------------- out of the sea
X1, Z1, X2, Z2 = P.BOXES["isle"][:4]; L = {}; W = set(); dry = lambda x, y, z: WC.kind(g(x, y, z)) == "air" and not water(x, y, z)
for x in range(X1, X2 + 1):
    for z in range(Z1, Z2 + 1):
        if water(x, 62, z) and dry(x, 63, z): W.add((x, z))
        L[(x, z)] = [s for s, _ in WC.surfaces(lambda a, b, c: None if water(a, b, c) and b >= 63 else g(a, b, c), x, z, 60, 113) if not water(x, math.floor(s), z) or s % 1]
goal = (P.HEARTH[0], P.HEARTH[2] + 4, 64.0); back = {}; N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
for (x, z) in W:
    for d in N4:
        n = (x + d[0], z + d[1])
        if n in W: back.setdefault(n, []).append((x, z))
        for s in L.get(n, ()):
            if 62 <= s <= 63 and dry(x, 64, z): back.setdefault((*n, s), []).append((x, z))
for (x, z), S in L.items():
    for s in S:
        for d in N4:
            n = (x + d[0], z + d[1])
            for t in L.get(n, ()):
                if t - s <= 1.0 and s - t <= 12 and (t <= s + 0.5 or dry(x, math.floor(s + 2), z)): back.setdefault((*n, t), []).append((x, z, s))
            if n in W and s < 75: back.setdefault(n, []).append((x, z, s))
seen = {goal}; q = deque([goal])
while q:
    for a in back.get(q.popleft(), ()):
        if a not in seen: seen.add(a); q.append(a)
lost = [w for w in W if w not in seen]; rep(goal[2] in L[goal[:2]] and not lost, "out of the sea: %d cells of its surface, every one leads to the bonfire (%d do not: %s)" % (len(W), len(lost), lost[:12]))
b = R.boat(M); rep(b is not None, "a boat 3 wide from the pier of the Harbor to the dock: %s cells" % (b and len(b)))
# ---------------------------------------------------------------- the temple
m = MZ.measure(P.MAZE); no = [c for c in m["cells"] if not water(*c)]; no = [c for c in no if "barrel" not in g(*c) and c[2] != 47 and not (c[2] in (31, 32) and c[1] > 44)]; rep(not no, "the ways: %d cells of water, %d are not %s" % (len(m["cells"]), len(no), no[:3]))
T = M["temple"]; st = [(P.GATE[0] + 3, 41, P.T1[1])]; seen = set(st); q = deque(st)
while q:
    c = q.popleft()
    for d in D6:
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        if n not in seen and T[0] <= n[0] <= T[3] and P.T1[1] + 1 <= n[2] <= T[5] and water(*n): seen.add(n); q.append(n)
hall = [c for c in seen if P.HX1 <= c[0] <= P.HX2 and P.HZ1 <= c[2] <= P.HZ2]; gold = [c for c in seen if P.GOLD[0] <= c[0] <= P.GOLD[2] and P.GOLD[1] <= c[2] <= P.GOLD[3] and 39 <= c[1] <= 44]
over = [c for c in seen if c[1] > 57 or c not in m["cells"] and c not in set(hall) and not (c[0] in (-1399, -1398) or P.WX[0] <= c[0] <= P.WX[1] and c[2] in (38, 39, 41, 46))]; rep(len(hall) > 5000 and not gold and not over, "the inside of the temple: %d cells of water, the hall %d, the gold room shut (%d), nothing leads out (%d %s)" % (len(seen), len(hall), len(gold), len(over), over[:3]))
D = MZ.flood(seen, [(x, y, P.T1[1] + 1) for x in range(P.GATE[0], P.GATE[1] + 1) for y in range(39, 47)]); e = min(D[c] for c in seen if P.WX[0] <= c[0] <= P.WX[1] and c[2] == P.HZ2 + 1) + 1; rep(60 <= e <= 90, "the gate -> the hall over the blocks of the world: %d (60..90)" % e)
nd = P.T1[1]; ln = P.NDOOR[2] - nd; rep(ln <= 24, "the northern door -> the gate: %d (<= 24)" % ln)
A = MZ.flood(seen, [c for t in m["tops"] for c in t]); far = max(((v, c) for c, v in A.items() if c in m["cells"])); rep(far[0] <= 44, "from any cell of the ways to the air: %d (<= 44) %s" % far)
s0 = P.SUMP; f1 = (P.OUTLET[1] - P.SUMP[0]) + 4 + (P.T1[1] - P.OUTLET[1]) + (P.POCKETS[0][1][1] - P.T1[1]) + 5; rep(f1 <= 40, "the pool -> the first room: about %d (<= 40)" % f1)
for p in M["pockets"]:
    b = p["box"]; h = p["hole"]; ok = all(WC.kind(g(x, y, z)) == "air" and not water(x, y, z) or "stairs" in g(x, y, z) or y == 46 or (p["k"] == 3 and z in (b[2], b[5])) for x in range(b[0], b[3] + 1) for y in range(46, 49) for z in range(b[2], b[5] + 1)); w = all(water(h[0] + i, y, h[1] + j) for i in (0, 1) for j in (0, 1) for y in (44, 45)); sh = all(not (water(x, y, z) or WC.kind(g(x, y, z)) == "air") for x in range(b[0] - 1, b[3] + 2) for z in range(b[2] - 1, b[5] + 2) for y in (45, 46, 47, 48, 49) if (y in (45, 49) or x in (b[0] - 1, b[3] + 1) or z in (b[2] - 1, b[5] + 1)) and not (y == 45 and h[0] <= x <= h[0] + 1 and h[1] <= z <= h[1] + 1)); rep(ok and w and sh and g(*p["stand"]) == P.AIR, "the room with air %d: air %s, the opening %s, closed %s, lantern %s" % (p["k"], ok, w, sh, p["lamp"]))
tb = P.BOXES["isle_temple"]; ys = max(q_[1] for q_, s in Q.items() if P.T1[0] <= q_[0] <= P.T2[0] and P.T1[1] <= q_[2] <= P.T2[1] and nm(s)[10:] not in WETS and not s.startswith("minecraft:dead") and "waterlogged=true" not in s.replace("stairs", "") or "stairs" in s and P.T1[1] <= q_[2] and q_[2] > 20); rep(ys <= 60, "the highest block of the temple: y %d (<= 60)" % ys)
z = P.ZTEMPLE; au = [q_ for q_, s in Q.items() if "gold_block" in s]; rep(all(z[0] <= x <= z[3] and z[1] <= y <= z[4] and z[2] <= k <= z[5] for x, y, k in au) and all(-1432 <= x <= -1418 for x, y, k in au), "gold: %d blocks, at the throne and in the gold room" % len(au))
def free(p, w, h): return all(water(x, y, z) for x in range(math.floor(p[0] - w), math.floor(p[0] + w) + 1) for y in range(math.floor(p[1]), math.floor(p[1] + h) + 1) for z in range(math.floor(p[2] - w), math.floor(p[2] + w) + 1))
c5 = lambda p: [v + 0.5 if i != 1 and v % 1 == 0 else v for i, v in enumerate(p)]; stuck = [p for p, w, h in [(M["throne"]["sleep"], 1.0, 1.99), (M["mid"], 1.0, 1.99)] + [(p, 0.45, 0.85) for p in M["guards"] + M["niches"]] if not free(c5(p), w, h)]; rep(not stuck, "the keeper and the guardians: nobody stands in a block %s" % stuck)
rep(all("sea_lantern" in g(*q_) for q_ in M["lights"]), "the lanterns of the hall: %d, all there" % len(M["lights"]))
live = [q_ for q_, s in Q.items() if "coral" in s and "dead_" not in s]; rep(not live, "only dead corals")
loot = Counter(s.split('LootTable:"last_ember:')[1].split('"')[0] for s in Q.values() if "LootTable" in s); rep(loot == {"chests/r2/common": 2, "chests/r2/temple_gold": 1}, "containers with loot: %s" % dict(loot))
rep(M["guard_gap"][0] >= 10 and M["guard_gap"][1] >= 12, "8 guardians: at least %d from the air, %d from the gate" % tuple(M["guard_gap"])); light = [q_ for q_, s in Q.items() if any(k in s for k in ("lantern", "torch", "lit=true")) and q_[1] > 73]; rep(all(q_[1] < 60 for q_ in light), "no lights on the isle (%s)" % light[:3])
rep(25 <= len(M["pines"]) <= 35, "dead pines: %d" % len(M["pines"]))
print("isle_check: " + ("OK" if not bad else "%d FAILED" % bad)); sys.exit(bad > 0)
