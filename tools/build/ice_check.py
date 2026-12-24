#!/usr/bin/env python3
"""T-048: the Ice Grotto of the Witch in the saved world (run by tools/build/ice_step.sh after the blocks; server stopped; --model: over the
model before it is written): only the listed blocks changed; from the road along the ridge into the hall and back without jumps; the hall is shut
but for its slit; no more than a third of its floor slides; loose snow only aside of the trail; no deep edge without a rail; the green light is
seen from the bonfire 12 and from the road 12 - 20 by the rays through the blocks."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ice_plan as P
from ice_plan import FL, AIR, gh, kd
from passes_nav import Nav, Report, written, N4
MODEL = "--model" in sys.argv; rep = Report("ice")
if MODEL:
    import ice_build as B; b, M = B.build(); get = b.now; far = lambda x, y, z: b.now(x, y, z) if b.S.inside(x, y, z) else None
else:
    from worldblocks import World
    M = json.load(open(os.path.join(P.OUT, "ice.json"), encoding="utf-8")); W = World(*P.BOX[:4]); get = W.get; written(rep, "ice", ["ice"], get, P.OUT)
    F = World(-930, -340, -690, -60); far = lambda x, y, z: F.get(x, y, z) or AIR
nm = lambda s: (s or AIR).split("[")[0].split("{")[0][10:]
N = Nav(get, (P.BOX[0] + 1, P.BOX[1] + 1, P.BOX[2] - 1, P.BOX[3] - 1), 95, 226); t = M["trail"]; c = M["chest"]
road = next((x, z) for x, z in ((t[0][0] + i, t[0][1] + j) for j in range(0, 5) for i in (0, -1, 1)) if kd(x, z) == 2); a = N.near(road[0], gh(*road) + 1, road[1])
for what, e in [("the middle of the hall", (int(P.MID[0]), FL + 1, int(P.MID[2]))), ("the altar", (c[0] + 1, FL + 1, c[2]))] + [("the cauldron %d" % (i + 1), next((x + i2, FL + 1, z + j2) for i2, j2 in N4 if get(x + i2, y, z + j2) == AIR and (x + i2, z + j2) != P.SLEEP)) for i, (x, y, z) in enumerate(M["cauldrons"])]:
    try: r = N.route(a, N.near(*e)); rep(True, "the road -> %s: %d places, there and back without jumps" % (what, len(r)))
    except SystemExit as x: rep(False, "%s: %s" % (what, x))
s = P.trail()[1]; bad = [q for q, v in s.items() if not any(abs(h - (v / 2 + 1)) < 0.6 for h in N.at(*q))]; rep(not bad, "every cell of the trail (%d) can be stood on (%s)" % (len(s), bad[:4]))
free = lambda n: "air" in n or n in ("hanging_roots", "pale_hanging_moss", "candle", "snow", "light"); H = M["hall"]; q = [(int(P.MID[0]), FL + 2, int(P.MID[2]))]; seen = set(q); out = set()
while q:
    x, y, z = q.pop()
    for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)):
        n = (x + i, y + j, z + k)
        if n in seen or not free(nm(get(*n))): continue
        if n[0] > M["slit"][0]: out.add(n); continue
        seen.add(n); q.append(n)
rep(len(seen) < 1700 and all(P.SLIT[1] <= z <= P.SLIT[2] and FL < y < FL + 4 for x, y, z in out) and len(out) == 6, "the hall is shut but for the slit: %d blocks of air, open to the slope at %d cells" % (len(seen), len(out)))
F2 = [(x, z) for x in range(H[0], H[3] + 1) for z in range(H[2], H[5] + 1) if P.cell(x, z)]; ice = sum(nm(get(x, FL, z)) in ("packed_ice", "blue_ice", "ice") for x, z in F2); rep(ice * 3 <= len(F2), "%d of %d cells of the floor slide (<= a third)" % (ice, len(F2)))
rep(not [1 for x, y, z in seen if "ice" == nm(get(x, y - 1, z))], "no ice that melts"); near = [q for q in M["loose"] if any(abs(q[0] - x) <= 2 and abs(q[2] - z) <= 2 for x, z in s)]; rep(not near, "loose snow: %d cells, none within two of the trail (%s)" % (len(M["loose"]), near[:3]))
pw = [(x + i, z + j) for x, z in s for i in (-1, 0, 1) for j in (-1, 0, 1) if "powder_snow" in nm(get(x + i, gh(x + i, z + j), z + j))]; rep(not pw, "no other loose snow beside the trail (%s)" % pw[:3])
deep = []
for (x, z), v in s.items():
    y = v // 2 + 1 + (v % 2) * 0.5
    for i, j in N4:
        q = (x + i, z + j)
        if q in s or q[0] <= P.SLIT[0] or not N.free(q[0], q[1], y, y + 1.8): continue
        low = max([h for h in N.at(*q) if h <= y] or [0]); deep.append((y - low, q)) if y - low > 10 else None
rep(not deep, "no step off the trail into a fall of more than 10 (%s)" % deep[:3])
A, R = P.eyes(); L = [(q[0] + 1.02, q[1] + 0.5, q[2] + 0.5) for q in M["lamp"]]; f = lambda E: sum(any(P.ray(far, e, q) for q in L) for e in E); na, nr = f(A), f(R)
rep(na >= 4 and nr >= 5, "the light over the slit through the blocks: from %d of %d places at the bonfire 12, from %d of %d of the road 12 - 20" % (na, len(A), nr, len(R)))
rep.end()
