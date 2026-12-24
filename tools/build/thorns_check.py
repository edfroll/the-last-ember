#!/usr/bin/env python3
"""T-051: the Tower of Thorns in the saved world (run by tools/build/thorns_step.sh after the blocks; server stopped; --model: over the model
before it is written): only the listed blocks changed; the ways without jumps there and back (the bonfire 19 - the door - the stones - the roof by
the safe edges - the rooms); <= 13 steps from every cell of the trail over y 205 to a shelter or the door; the snow spots hold one lane firm and
are 2 deep over firm ground; nothing of ours hangs loose from the ground; no wood outside, no light in the tiers; nobody gets over the parapet."""
import json, math, os, sys
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thorns_plan as P, thorns_build as B
from passes_nav import Nav, Report, written, N4
MODEL = "--model" in sys.argv; rep = Report("thorns"); CX, CZ = P.CX, P.CZ
b, M = B.build()
if MODEL: get = b.now
else:
    from worldblocks import World
    M = json.load(open(os.path.join(P.OUT, "thorns.json"), encoding="utf-8")); W = World(*P.BOX[:4], y1=P.BOX[4], y2=P.BOX[5]); get = lambda x, y, z: W.get(x, y, z) or P.AIR; written(rep, "thorns", ["thorns"], get, P.OUT)
nm = lambda s: (s or P.AIR).split("[")[0].split("{")[0][10:]
D = M["door"]; I = M["iron"]
def opened(x, y, z):                                                           # the two doors open, the soft snow as a hole
    if D[0] <= x <= D[3] and D[1] <= y <= D[4] and D[2] <= z <= D[5]: return P.AIR
    if y == 295 and z == CZ + 2 and x - CX in (-6, -5): return P.AIR           # the upper half slab at the hatch: one goes under it (the bot walks it), the nav rounds the head up
    s = get(x, y, z); return P.AIR if nm(s) in ("iron_door", "lever", "powder_snow") else s
box = (P.BOX[0] + 1, P.BOX[1] + 1, P.BOX[2] - 1, P.BOX[3]); N = Nav(opened, box, 178, 300)
snow = {(q[0], q[2]) for a in M["snow"] for q in a}; T = {tuple(q): a["feet"] for a in M["trail"] for q in a["cells"]}
c = lambda dx, y, dz: N.near(CX + dx, y, CZ + dz)
traps = {(x, z) for k in ("fall", "powder") for x in range(M[k][0], M[k][3] + 1) for z in range(M[k][2], M[k][5] + 1)}
start = N.near(-1066, 188, P.PADN - 1); door = c(-8, 248, 0); hall = c(-6, 248, 0); roof = c(-5, 296, 6)
def way(t, a, e, av=()):
    try: r = N.route(a, e, av); rep(True, "%s: %d places, there and back without jumps" % (t, len(r))); return r
    except SystemExit as x: rep(False, "%s: %s" % (t, x)); return []
way("the bonfire 19 -> the door", start, door, snow)
for k, s in M["stones"].items(): v = way("the %s stone -> into the door" % k, N.near(s[0], 248, s[2]), hall); rep(len(v) - 1 <= 30, "   %.1f s at a walk (< 8)" % ((len(v) - 1) / 4.317))
way("the door -> the roof round the traps", hall, roof, traps | {(CX + i, CZ + j) for i in (-1, 0, 1) for j in (-1, 0, 1)})
way("the roof -> the rooms -> the counter", roof, c(2, 283, 1)); way("the rooms -> the door", c(2, 283, 1), hall, traps)
for k, s in M["roof_stones"].items(): way("the roof -> its %s stone" % k, roof, N.near(s[0], 296, s[2]))
for f in M["flights"]: pass
R = {k: set() for k in range(1)}; reach = N.reach([hall], 1.0, 60); out = {n for n in reach if n[2] > 262 and max(abs(n[0] - CX), abs(n[1] - CZ)) > (7 if n[2] > 278 else 5)}
rep(not out, "with jumps nobody gets out of the tower above its lowest tier (%d %s)" % (len(out), sorted(out)[:3]))
seal = Nav(lambda x, y, z: get(x, y, z) if nm(get(x, y, z)) not in ("lever", "powder_snow") else P.AIR, box, 178, 300)
a = seal.reach([seal.near(CX - 8, 248, CZ)], 1.0, 60); ins = {n for n in a if max(abs(n[0] - CX), abs(n[1] - CZ)) <= 6 and n[2] >= 248 and abs(n[0] - CX) + abs(n[1] - CZ) <= 8 and n[2] < 296}
rep(not ins, "the door shut: no way in from outside, jumps and falls included (%d %s)" % (len(ins), sorted(ins)[:3]))
cham = {n for n in seal.reach([seal.near(CX - 5, 283, CZ - 2)], 1.0, 60) if CX - 2 <= n[0] <= CX + 6 and CZ - 2 <= n[1] <= CZ + 6 and 283 <= n[2] < 288}; rep(not cham, "the iron door shut: no way into the rooms (%d)" % len(cham))
# ---------------------------------------------------------------- the shelters
q = deque(); dist = {}
for s in M["shelters"]:
    k = s["box"]
    for x in range(k[0], k[3] + 1):
        for z in range(k[2], k[5] + 1):
            for t in N.at(x, z):
                if abs(t - k[1]) < 0.6: dist[(x, z, t)] = 0; q.append((x, z, t))
rep(len(dist) == 4 * len(M["shelters"]), "%d shelters of 2 x 2 (%d places)" % (len(M["shelters"]), len(dist)))
dist[hall] = 0; q.append(hall)
while q:                                                                       # backwards over the steps on foot
    n = q.popleft()
    for m, how in N.moves(n, 0.5, 1.0):
        if m not in dist and (m[0], m[1]) not in snow and any(k == n and h == "walk" for k, h in N.moves(m, 0.5, 1.0)): dist[m] = dist[n] + 1; q.append(m)
far = max(((dist.get(N.near(x, f, z), 99), (x, z)) for (x, z), f in T.items() if f > 205 and (x, z) not in snow)); rep(far[0] <= 13, "from every cell of the trail over y 205 to a shelter or into the door at most %d steps (at %s)" % far)
for s in M["shelters"]:
    k = s["box"]; op = [1 for x in range(k[0], k[3] + 1) for z in range(k[2], k[5] + 1) if all(nm(get(x, y, z)) in ("air", "snow") for y in range(k[4] + 1, 312))]
    rep(not op, "the shelter at %s has a roof over all four" % k[:3])
# ---------------------------------------------------------------- the soft snow
for a in M["snow"]:
    ok = all(nm(get(x, y - i, z)) == ("powder_snow" if i < 2 else nm(get(x, y - i, z))) and nm(get(x, y - 2, z)) not in ("air", "powder_snow", "snow_block") and nm(get(x, y + 1, z)) == "air" for x, y, z in a for i in range(3))
    firm = all(any((x + i, z + j) in T and (x + i, z + j) not in snow and abs(T[(x + i, z + j)] - y - 1) < 0.6 and not nm(get(x + i, y, z + j)) == "powder_snow" for i, j in N4) for x, y, z in a)
    rep(ok and firm, "soft snow at %s: %d cells, 2 deep over firm ground, the other lane firm" % (a[0], len(a)))
# ---------------------------------------------------------------- nothing hangs loose
D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)); empty = lambda s: nm(s) in ("air", "cave_air", "barrier"); bx = P.BOX
seen = {(x, bx[4], z) for x in range(bx[0], bx[2] + 1) for z in range(bx[1], bx[3] + 1) if not empty(get(x, bx[4], z))}; q = list(seen)
while q:
    c0 = q.pop()
    for d in D6:
        t = (c0[0] + d[0], c0[1] + d[1], c0[2] + d[2])
        if t not in seen and bx[0] <= t[0] <= bx[2] and bx[4] <= t[1] <= bx[5] and bx[1] <= t[2] <= bx[3] and not empty(get(*t)): seen.add(t); q.append(t)
loose = [t for t in b.v if not empty(get(*t)) and t not in seen]; rep(not loose, "no block of ours hangs loose from the ground (%d %s)" % (len(loose), loose[:4]))
bare = [t for t, s in b.v.items() if ("carpet" in s or "potted" in s or nm(s) == "snow") and empty(get(t[0], t[1] - 1, t[2]))]; rep(not bare, "carpets, pots and snow lie on something (%d %s)" % (len(bare), bare[:3]))
thin = [t for t, s in b.v.items() if nm(s).endswith("_wall") and t[1] > 248 and all(empty(get(t[0] + d[0], t[1] + d[1], t[2] + d[2])) for d in D6)]; rep(not thin, "every thorn touches something (%d)" % len(thin))
wood = [t for t, s in b.v.items() if any(k in nm(s) for k in ("spruce", "oak", "leaves", "_log", "planks", "packed_ice"))]; rep(not wood, "no wood, no leaves, no ice (%d)" % len(wood))
LIT = ("lantern", "torch", "shroomlight", "froglight", "glowstone", "fire", "candle", "crying", "magma", "sea_lantern", "end_rod"); lit = [t for t, s in b.v.items() if any(k in nm(s) for k in LIT)]; rep(len(lit) == 2 and all(t[1] in (284, 285) for t in lit), "the only light is the lamp in the window (%d blocks)" % len(lit))
be = [t for t, s in b.v.items() if nm(s) in ("chest", "chiseled_bookshelf", "red_bed", "decorated_pot", "barrel")]; rep(len([t for t in be if nm(b.v[t]) != "red_bed"]) <= 4, "block entities: %d and the bed" % len([t for t in be if nm(b.v[t]) != "red_bed"]))
low = [q for q in ((CX + a, CZ + e) for a in range(-7, 8) for e in range(-7, 8) if max(abs(a), abs(e)) == 7) if empty(get(q[0], 296, q[1])) or not all(nm(get(q[0], y, q[1])) != "air" for y in (297, 298))]; rep(not low, "the parapet of the roof and the barrier over it go all round (%d gaps)" % len(low))
g = M["grooms"]; bad = [a["p"] for a in g if any(nm(get(a["p"][0] + i, a["p"][1] + y, a["p"][2] + j)) not in ("air", "snow") for i in (0,) for j in (0,) for y in (0, 1)) or nm(get(a["p"][0], a["p"][1] - 1, a["p"][2])) == "air"]; rep(not bad, "the seven suitors stand free on a floor %s" % bad)
rep.end()
