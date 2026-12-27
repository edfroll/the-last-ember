#!/usr/bin/env python3
"""T-049: the Sea Cave of the Ebb in the saved world (run by tools/build/tide_step.sh after the blocks; server stopped): only the listed
blocks changed; the rock round the hall whole and >= 5 over it; the levels, the two ways out of the low floor, the ways without jumps there
and back; out of any water of the cave to the planks; a boat 3 wide from the Harbor through the channel to the pier; the lights, the one
container under its lock; the hollow unseen from above, dark from the sea; the stone hook."""
import json, math, os, sys
from collections import Counter, deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ebb_routes as R, tide_plan as P, walkcheck as WC
from scanio import Scan
from worldblocks import World
M = json.load(open(os.path.join(P.OUT, "tide.json"), encoding="utf-8")); bad = 0
def rep(ok, t):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + t)
Q = {}
for l in open(os.path.join(P.OUT, "tide.txt"), encoding="utf-8"):
    a = l.split(None, 3)
    if len(a) == 4 and a[0] != "#": Q[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
if all(os.path.exists(os.path.join(P.OUT, "tide_%s.bin" % k)) for k in ("pre", "post")):
    A, C = (Scan(os.path.join(P.OUT, "tide_%s.bin" % k)) for k in ("pre", "post")); D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water); cols = {(x, z) for x, y, z in Q}
    out = sum((int(x) + A.x0, int(z) + A.z0) not in cols for z, x in zip(*np.nonzero(D))); rep(out == 0, "columns changed by this run: %d (0 on a repeat); changed without a block of the step: %d" % (int(D.sum()), out))
else: print("     no scans of before the step (a world from the archive): what changed outside is compared by tide_step.sh only")          # (T-053)
w = World(*P.BOX); B = P.BOX
def g(x, y, z): return (w.get(x, y, z) if B[0] <= x <= B[2] and B[1] <= z <= B[3] and B[4] <= y <= B[5] else None) or P.AIR
nm = lambda s: s.split("[")[0].split("{")[0][10:]; air = lambda s: nm(s) in ("air", "cave_air"); wat = lambda s: nm(s) in ("water", "kelp", "kelp_plant", "seagrass", "tall_seagrass")
L = M["low"]; low = lambda x, z: L[0] <= x <= L[3] and L[2] <= z <= L[5]; tide = {tuple(q) for q in M["gate"]} | {tuple(s[:3]) for s in M["steps"]} | {(x, y, z) for x in range(L[0], L[3] + 1) for y in (61, 62) for z in range(L[2], L[5] + 1)} | {tuple(M["lock"][:3])}
wrong = [(q, s, g(*q)) for q, s in Q.items() if nm(g(*q)) != nm(s) and not (q in tide and (wat(g(*q)) or air(g(*q)))) and not (air(s) and nm(g(*q)) == "light")]          # (T-053: a light in the air is an ash trail of somebody's death)
rep(not wrong, "the world holds the %d listed blocks (%d differ %s)" % (len(Q), len(wrong), wrong[:3]))
# ---------------------------------------------------------------- the hollow from inside: air and water reached from the pier, not past the mouth of the channel
D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)); s = (-1230, 64, -155); seen = {s}; q = deque([s])
while q:
    c = q.popleft()
    for d in D6:
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2]); t = g(*n)
        if n in seen or n[0] < P.CHAN[0]: continue
        if WC.kind(t) == "air" or wat(t) or any(k in t for k in ("slab", "stairs", "fence", "campfire", "chest", "lantern", "trapdoor", "chain", "carpet", "cobweb")): seen.add(n); q.append(n)
box = [(min(c[i] for c in seen), max(c[i] for c in seen)) for i in range(3)]; H = P.HALL; rep(box[0] == (P.CHAN[0], H[2] + 1) and box[1] == (60, P.TOP) and box[2][0] >= H[1] and box[2][1] <= H[3], "the hollow is closed but for the channel: %d cells, x %s y %s z %s" % (len(seen), *box))
air_, chan_ = [c for c in seen if c[0] > P.CHAN[2]], [c for c in seen if c[0] <= P.CHAN[2]]
for n_, (x1, z1, x2, z2) in enumerate(P.SLITS):
    N = [(x, y, z) for x in range(x1, x2 + 1) for y in range(P.BED + 1, P.SEA + 1) for z in range(z1, z2 + 1)]; I = set(N)
    leak = sorted({(n, nm(g(*n))) for c in N for d in D6 for n in [(c[0] + d[0], c[1] + d[1], c[2] + d[2])] if n not in I and n[0] >= x1 and (WC.kind(g(*n)) == "air" or wat(g(*n)) or nm(g(*n)) == "lava")})
    dry = [c for c in N if not wat(g(*c))]; sea = [z for z in range(z1, z2 + 1) for y in range(P.BED + 1, P.SEA + 1) if not wat(g(x1 - 1, y, z))]
    gap = lambda A_: min(math.sqrt(sum(max(0, abs(c[i] - a[i]) - 1) ** 2 for i in range(3))) for c in N for a in A_); ax = lambda A_: min(max(abs(c[i] - a[i]) - 1 for i in range(3)) for c in N for a in A_)
    h_, c_ = (gap(air_), ax(air_)), (gap(chan_), ax(chan_))
    rep(not dry and not leak and not sea and h_[0] >= 5 and h_[1] >= 3 and c_[1] >= 3, "the blind niche %d under a side ledge: %d deep, 3 wide, 3 high, water only %s%s%s; rock to the hall %.1f (>= 5), to the channel %.1f (>= 3)" % (n_ + 1, x2 - x1 + 1, dry[:2], leak[:2], sea[:2], h_[0], c_[0]))
top = {}
for x, y, z in seen: top[(x, z)] = max(y, top.get((x, z), 0))
rk = min(sum(WC.kind(g(x, k, z)) != "air" and not wat(g(x, k, z)) for k in range(y + 1, B[5] + 1)) for (x, z), y in top.items() if x > P.CHAN[2]); rep(rk >= 5, "rock over the hall: %d (>= 5)" % rk)
lav = [(x, y, z) for x in range(H[0] - 1, H[2] + 6) for z in range(H[1] - 4, H[3] + 5) for y in range(55, 74) if nm(g(x, y, z)) == "lava"]; rep(not lav, "no lava within 4 of the hall %s" % lav[:3])
sky = [(x, z) for x in range(P.CHAN[0], P.CHAN[2] + 1) for z in range(P.CHAN[1], P.CHAN[3] + 1) if g(x, P.VAULT, z) == P.AIR or not air(g(x, 63, z)) or not all(wat(g(x, y, z)) for y in range(P.BED + 1, 63))]; rep(not sky, "the channel: %d long, 3 wide, one of air over the water, the vault on y %d" % (P.CHAN[2] - P.CHAN[0] + 1, P.VAULT))
# ---------------------------------------------------------------- the ways
for k, (b, stops, j) in R.tide_ways(M).items():
    try: rep(True, "way %s: %d cells, there and back without jumps" % (k, len(R.walk(b, stops, j))))
    except SystemExit as e: rep(False, "way %s: %s" % (k, e))
def out_of(cells, wet, f):
    """from every cell of water a neighbour to stand on, at most a step over its surface"""
    go = [c for c in cells if not any(any(f < t <= f + 0.6 for t, _ in WC.surfaces(lambda a, b, c_: None if wet(a, b, c_) else g(a, b, c_), c[0] + d[0], c[1] + d[1], 60, 64)) for d in ((1, 0), (-1, 0), (0, 1), (0, -1)))]; ok = {c for c in cells if c not in go}; q = deque(ok)
    while q:
        c = q.popleft()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + d[0], c[1] + d[1])
            if n in cells and n not in ok: ok.add(n); q.append(n)
    return [c for c in cells if c not in ok]
b_ = {(x, z) for x in range(P.BASIN[0], P.BASIN[2] + 1) for z in range(P.BASIN[1], P.BASIN[3] + 1)}; l_ = {(x, z) for x in range(L[0], L[3] + 1) for z in range(L[2], L[5] + 1) if air(g(x, 62, z)) or wat(g(x, 62, z))}
rep(not out_of(b_, lambda *c: wat(g(*c)), 62.6), "out of the basin to the planks from all its %d cells" % len(b_)); rep(not out_of(l_, lambda x, y, z: low(x, z), 62.6), "out of the flooded low floor to the planks from all its %d cells" % len(l_))
# ---------------------------------------------------------------- a boat: the Harbor -> the channel -> the basin
s_ = World(-1476, -156, -1226, 160, 62, 64); ok = {}
def free(x, z):
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            q = (x + i, z + j)
            if q not in ok: ok[q] = (s_.get(q[0], 62, q[1]) or "").startswith("minecraft:water") and (s_.get(q[0], 63, q[1]) or P.AIR) .split("[")[0] in (P.AIR, "minecraft:cave_air", "minecraft:pale_hanging_moss")
            if not ok[q]: return False
    return True
a, e = (-1284, 146), (P.BASIN[0] + 2, -150); pr = {a: None}; q = deque([a])
while q:
    c = q.popleft()
    if c == e: break
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (c[0] + d[0], c[1] + d[1])
        if n not in pr and -1474 < n[0] < -1227 and -154 < n[1] < 158 and free(*n): pr[n] = c; q.append(n)
n = 0; c = e
while c in pr and pr[c]: n += 1; c = pr[c]
rep(e in pr, "a boat 3 wide from the main pier of the Harbor through the channel into the basin: %d cells" % n)
# ---------------------------------------------------------------- light, the chest, the hook
lit = [(q, nm(s)) for q, s in Q.items() if "lit=true" in s or any(k in s for k in ("lantern", "torch", "glowstone", "froglight"))]; rep(Counter(k for _, k in lit) == {"campfire": 1, "lantern": 2}, "lights: %s" % lit)
ch = [q for q, s in Q.items() if nm(s) in ("barrel", "chest")]; rep(ch == [tuple(M["chest"])] and g(*M["lock"][:3]).split("[")[0] in (M["lock"][3], P.AIR), "one container %s, its lock over it" % ch)
def lights():
    """the light of blocks in the cave (fire 15, lantern 15), over the blocks of the world"""
    V = {}; q = deque()
    for c, _ in lit: V[c] = 15; q.append(c)
    while q:
        c = q.popleft()
        for d in D6:
            n = (c[0] + d[0], c[1] + d[1], c[2] + d[2]); t = V[c] - 1
            if t > V.get(n, 0) and n[0] >= P.BOX[0] and (WC.kind(g(*n)) == "air" or wat(g(*n)) or any(k in g(*n) for k in ("slab", "stairs", "fence", "trapdoor", "chain", "chest", "carpet"))): V[n] = t; q.append(n)
    return V
V = lights(); far = {x: max(V.get((x, y, z), 0) for y in (62, 63) for z in range(-151, -148)) for x in range(-1248, -1232)}; rep(all(far[x] == 0 for x in range(-1248, -1240)), "the light of the hall on the sea before the slit: %s" % {x: far[x] for x in (-1246, -1242, -1240, -1238, -1236)})
rep(len(M["hook"]) == 9 and all(nm(g(*q)) == "polished_blackstone" and all(air(g(q[0] - i, q[1], q[2])) for i in range(1, 9)) for q in M["hook"]), "the stone hook: 9 blocks, open to the sea")
print("tide_check: " + ("OK" if not bad else "%d FAILED" % bad)); sys.exit(bad > 0)
