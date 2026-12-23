#!/usr/bin/env python3
"""T-045: the Rotting Harbor in the saved world (run by tools/build/harbor_step.sh after the blocks; server stopped): only the listed blocks
changed; every way without jumps there and back; out of every water cell a way to the quay (steps and jumps of a block); a boat of width 3
from the main pier under the colossus to the sea, with the fallen one round it by the north and the south; the anchor room shut but for its
hole; the slit of the grotto; rock over the grotto; kelp; copper only in its zone."""
import glob, json, math, os, sys
from collections import Counter, deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harbor_plan as P, harbor_routes as R, walkcheck as WC
from scanio import Scan
M = json.load(open(os.path.join(P.OUT, "harbor.json"), encoding="utf-8")); bad = 0; X1, Z1, X2, Z2, Y1, Y2 = P.BOX
def rep(ok, t):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + t)
def load(f):
    q = {}
    for l in open(f, encoding="utf-8"):
        a = l.split(None, 3)
        if len(a) == 4: q[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
    return q
Q = load(os.path.join(P.OUT, "harbor.txt")); cols = {(x, z) for x, y, z in Q}
A, C = Scan(os.path.join(P.OUT, "harbor_pre.bin")), Scan(os.path.join(P.OUT, "harbor_post.bin")); D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water); import numpy as np
out = sum((int(x) + A.x0, int(z) + A.z0) not in cols for z, x in zip(*np.nonzero(D))); rep(out == 0, "columns changed by this run: %d (0 on a repeat); changed without a block of the step: %d" % (int(D.sum()), out))
get, go = R.getter(); nm = lambda s: (s or P.AIR).split("[")[0].split("{")[0]
wrong = [(q, s, get(*q)) for q, s in Q.items() if nm(get(*q)) != nm(s)]; rep(not wrong, "the world holds the %d listed blocks (%d differ %s)" % (len(Q), len(wrong), wrong[:3]))
for k, st in R.ways(M).items():
    try: rep(True, "way %s: %d cells, there and back without jumps" % (k, len(R.walk(go, st))))
    except SystemExit as e: rep(False, "way %s: %s" % (k, e))
# ---------------------------------------------------------------- out of the water: reverse search from the quay over cells of water and of land
G = {}
def g(x, y, z):
    q = (x, y, z)
    if q not in G: G[q] = get(x, y, z) or P.AIR
    return G[q]
WETS = ("water", "kelp", "kelp_plant", "seagrass", "tall_seagrass")
def water(x, y, z): return nm(g(x, y, z))[10:] in WETS
def exits(over=None):
    if over: G.update(over)
    dry = lambda x, y, z: WC.kind(g(x, y, z)) == "air" and not water(x, y, z)
    W, L = set(), {}
    for x in range(X1, X2 + 1):
        for z in range(Z1, Z2 + 1):
            for y in range(50, 63):
                if water(x, y, z): W.add((x, y, z))
            L[(x, z)] = [s for s, _ in WC.surfaces(lambda a, b, c: None if water(a, b, c) and b >= 63 else g(a, b, c), x, z, 56, 106) if not water(x, math.floor(s), z) or s % 1]
    back = {}                                                                   # node -> the nodes one step before it
    def edge(a, b): back.setdefault(b, []).append(a)
    N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for (x, y, z) in W:
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (x + d[0], y + d[1], z + d[2])
            if q in W: edge((x, y, z), q)
        if y >= 60 and dry(x, y + 1, z) and dry(x, y + 2, z):
            for dx, dz in N4:
                for s in L.get((x + dx, z + dz), ()):
                    if y <= s <= y + 1: edge((x, y, z), (x + dx, z + dz, s))
    for (x, z), S in L.items():
        for s in S:
            for dx, dz in N4:
                c = (x + dx, z + dz)
                if c not in L: continue
                for t in L[c]:
                    if t - s <= 1.0 and s - t <= 3 and (t <= s + 0.5 or dry(x, math.floor(s + 2), z)): edge((x, z, s), (*c, t))
                for y in range(int(s) - 1, 58, -1):                             # down into the water
                    if (c[0], y, c[1]) in W: edge((x, z, s), (c[0], y, c[1])); break
                    if not dry(c[0], y, c[1]): break
    goal = [(-1248, 160, 64.0)]; seen = set(goal); q = deque(goal)
    while q:
        for a in back.get(q.popleft(), ()):
            if a not in seen: seen.add(a); q.append(a)
    start = [w for w in W if w[0] >= -1345 and water(*w)]; return start, [w for w in start if w not in seen]
def boxed(b, c): return b[0] <= c[0] <= b[3] and b[1] <= c[1] <= b[4] and b[2] <= c[2] <= b[5]
def shut(lost):                                                                 # sealed pockets of the natural rock do not count: only water the player can get into
    lost = set(lost); comp = []
    while lost:
        s = lost.pop(); q = [s]; c = [s]
        while q:
            x, y, z = q.pop()
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                n = (x + d[0], y + d[1], z + d[2])
                if n in lost: lost.discard(n); q.append(n); c.append(n)
        if any(not water(x, y + 1, z) and WC.kind(g(x, y + 1, z)) == "air" for x, y, z in c): comp.append(c)
    return comp
up = {}
for f in glob.glob(os.path.join(P.OUT, "harbor_colossus_*_down.txt")): up.update(load(f))
s, lost = exits(); c = shut(lost); rep(not c, "out of the water: %d cells, every one leads to the quay (%d pockets do not: %s)" % (len(s), len(c), [(len(k), min(k)) for k in c[:4]]))
# ---------------------------------------------------------------- the boat
def boat(tag, starts, goals, r=1, lim=lambda c: True):
    ok = {}
    for x in range(X1, X2 + 1):
        for z in range(Z1, Z2 + 1): ok[(x, z)] = water(x, 62, z) and all(WC.kind(g(x, y, z)) == "air" and not water(x, y, z) for y in (63, 64))
    free = lambda c: all(ok.get((c[0] + i, c[1] + j), False) for i in range(-r, r + 1) for j in range(-r, r + 1)); q = deque(starts); seen = {c: None for c in starts}; res = {k: None for k in goals}
    while q:
        c = q.popleft()
        for k, f in goals.items():
            if res[k] is None and f(c): res[k] = c
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + d[0], c[1] + d[1])
            if n not in seen and lim(n) and free(n): seen[n] = c; q.append(n)
    return seen, res
P1 = (-1268, 141); under = lambda z1, z2: (lambda c: c[0] == -1304 and z1 <= c[1] <= z2)
seen, r = boat("up", [P1], {"under the colossus": under(158, 168), "to the open sea": lambda c: c[0] <= X1 + 2, "to the landing": lambda c: abs(c[0] + 1261) <= 1 and c[1] >= 143}); rep(all(r.values()), "a boat 3 wide from the main pier: %s" % r)
s60 = [z for z in range(158, 169) if all(water(x, 62, z) for x in range(-1309, -1298))]; rep(len(s60) >= 11, "the water between the islets: %d wide" % len(s60))
G.update(up); seen, r = boat("down", [P1], {"north of the islets": under(94, 146), "south of the islets": under(180, 228), "to the open sea": lambda c: c[0] <= X1 + 2}); rep(all(r.values()), "the fallen colossus: a boat from the pier: %s" % r)
seen, r = boat("legs", [(-1296, 163)], {"x": lambda c: c[0] <= -1314}, lim=lambda c: 157 <= c[1] <= 169); rep(r["x"] is None, "the way between the legs is shut")
cl = {}
for side, zs in (("north", range(146, 93, -1)), ("south", range(180, 229))):
    w = []
    for x in range(-1348, -1298):
        n = 0
        for z in zs:
            if x < -1312: 
                if not water(x, 62, z) and n == 0: continue
            if water(x, 62, z) and not water(x, 63, z) and WC.kind(g(x, 63, z)) == "air": n += 1
            elif n: break
        w.append(n)
    cl[side] = min(w)
rep(min(cl.values()) >= 6, "clear water round it: %s (>= 6)" % cl)
s, lost = exits(); c = shut(lost); rep(not c, "out of the water with the fallen one: %d pockets do not lead out %s" % (len(c), [(len(k), min(k)) for k in c[:4]]))
for q in up: G.pop(q, None)
z_ = P.COLZONE; cu = [q for q, s in list(Q.items()) + list(up.items()) if "copper" in s and not boxed(z_, q)]; rep(not cu, "copper outside the zone of the colossus: %d" % len(cu))
raw = Counter(nm(s) for s in list(Q.values()) + list(up.values()) if "copper" in s); rep(all("oxidized" in k or "waxed" in k for k in raw), "the copper: %s" % {k[10:]: v for k, v in raw.items()})
d = [q for q, s in up.items() if "copper" in s and q[0] < -1326]; top = max(q[1] for q in d); rep(top >= 63, "the back of the fallen torso stands %d over the water" % (top - 62))
arm = [q for q, s in Q.items() if "copper" in s and q[1] < 62]; rep(62 - max(q[1] for q in arm) >= 3, "water over the lost arm: %d (>= 3)" % (62 - max(q[1] for q in arm)))
# ---------------------------------------------------------------- the anchor room, the grotto
a = M["anchor"]; lo = a["low"]; seen = set(); q = [tuple(int(v) for v in (lo[0] + 5, 58, lo[2] + 5))]
while q:
    c = q.pop()
    if c in seen or not water(*c): continue
    seen.add(c); q += [(c[0] + d[0], c[1] + d[1], c[2] + d[2]) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
rep(all(lo[0] - 1 <= x <= lo[3] + 1 and lo[2] - 1 <= z <= lo[5] + 1 for x, y, z in seen) and len(seen) > 2000, "the water of the anchor room is shut in: %d cells" % len(seen))
op = [(x, z) for x in range(lo[0], lo[3] + 1) for z in range(lo[2], lo[5] + 1) if WC.kind(g(x, 63, z)) == "air" and water(x, 62, z)]; rep(9 <= len(op) <= 12, "its only opening: %d cells" % len(op))
f = M["fisher"]; sx, sy, sz = f["slit"]; ln = [g(x, sy, sz) for x in range(sx + 1, f["lamp"][0])]; rep(all(s == P.AIR for s in ln) and "bars" in g(sx, sy, sz) and "lantern" in g(*f["lamp"]) and all(not (g(x, sy, sz) != P.AIR and not water(x, sy, sz)) for x in range(-1264, sx)), "the light of the lamp reaches the water through the slit")
gr = P.GROT; th = min(P.gh(x, z) - max((y for y in range(P.GF, 75) if g(x, y, z) == P.AIR and all(g(x, k, z) != P.solid if False else True for k in ())), default=0) if False else sum(1 for y in range(P.GF, P.gh(x, z) + 1) if g(x, y, z) not in (P.AIR,)) for x in range(gr[0], gr[2] + 1) for z in range(gr[1], gr[3] + 1) if g(x, P.GF, z) == P.AIR); rep(th >= 3, "rock over the vault: %d (>= 3)" % th)
xa, xb, xc = P.CH; th = min(sum(1 for y in range(62 if x <= xb else 65, 80) if g(x, y, z) != P.AIR) for x in range(xa, xc) for z in P.CH_Z); rep(th >= 2, "rock over the channel: %d (>= 2)" % th)
n = Counter(nm(s)[10:] for s in Q.values()); rep(M["kelp"] >= 40, "kelp: %d columns outside the zone of the colossus" % M["kelp"]); rep(sum(1 for h in M["houses"] if h["in"]) >= 6 and 10 <= len(M["houses"]) <= 12, "houses: %d, to be entered %d" % (len(M["houses"]), sum(1 for h in M["houses"] if h["in"])))
mud = [q for q, s in Q.items() if s == "minecraft:mud" and q[1] >= 62 and any("_slab[type=bottom" in (t := g(q[0] + i, q[1] + 1, q[2] + j) or "") or "_stairs[" in t for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)]
rep(not mud, "no mud (7/8 high) beside a half step: %d %s" % (len(mud), mud[:4]))      # T-043: walkcheck takes mud for a full block
loot = Counter(s.split('LootTable:"last_ember:')[1].split('"')[0] for s in Q.values() if "LootTable" in s); rep(loot == {"chests/r2/common": 4, "chests/r2/harbor_office": 1, "chests/r2/harbor_hold": 1}, "containers with loot: %s" % dict(loot))
light = [q for q, s in Q.items() if any(k in s for k in ("lantern", "torch", "lit=true")) and "sea_lantern" not in s and not boxed(f["box"], q)]; rep(not light, "no lights in the town (%s)" % light[:3])
print("harbor_check: " + ("OK" if not bad else "%d FAILED" % bad)); sys.exit(bad > 0)
