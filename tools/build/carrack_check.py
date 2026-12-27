#!/usr/bin/env python3
"""T-049: the «Black Carrack» in the saved world (run by tools/build/carrack_step.sh after the blocks; server stopped): only the listed blocks
changed; the dry rooms keep the water out; from any place of the hold to air at most 32 blocks for a swimmer, in three dimensions; the
captain (1,3 x a drowned: 2 x 2 x 3) passes from the door of the cabin through both tiers; both ways in are open; the one light and the one
container are in the cabin; nothing over y 58.   --model: over the blocks of the build, before the world is written"""
import heapq, json, math, os, sys
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import carrack_plan as P, walkcheck as WC
MODEL = "--model" in sys.argv; bad = 0; B = P.BOX; SWIM = 32
def rep(ok, t):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + t)
if MODEL:
    import carrack_build as CB
    b, M = CB.build(); Q = dict(b.v); g = lambda x, y, z: b.now(x, y, z)
else:
    from scanio import Scan
    from worldblocks import World
    M = json.load(open(os.path.join(P.OUT, "carrack.json"), encoding="utf-8")); Q = {}
    for l in open(os.path.join(P.OUT, "carrack.txt"), encoding="utf-8"):
        a = l.split(None, 3)
        if len(a) == 4 and a[0] != "#": Q[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
    if all(os.path.exists(os.path.join(P.OUT, "carrack_%s.bin" % k)) for k in ("pre", "post")):
        A, C = (Scan(os.path.join(P.OUT, "carrack_%s.bin" % k)) for k in ("pre", "post")); D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water); cols = {(x, z) for x, y, z in Q}
        out = sum((int(x) + A.x0, int(z) + A.z0) not in cols for z, x in zip(*np.nonzero(D))); rep(out == 0, "columns changed by this run: %d (0 on a repeat); changed without a block of the step: %d" % (int(D.sum()), out))
    else: print("     no scans of before the step (a world from the archive): what changed outside is compared by carrack_step.sh only")          # (T-053)
    w = World(*B); g = lambda x, y, z: (w.get(x, y, z) if B[0] <= x <= B[2] and B[1] <= z <= B[3] and B[4] <= y <= B[5] else None) or P.AIR
nm = lambda s: s.split("[")[0].split("{")[0][10:]; WETS = ("water", "kelp", "kelp_plant", "seagrass", "tall_seagrass"); wat = lambda c: nm(g(*c)) in WETS; air = lambda c: nm(g(*c)) in ("air", "cave_air")
if not MODEL: wrong = [(q, s, g(*q)) for q, s in Q.items() if nm(g(*q)) != nm(s) and not (nm(s) in WETS and nm(g(*q)) in WETS)]; rep(not wrong, "the world holds the %d listed blocks (%d differ %s)" % (len(Q), len(wrong), wrong[:3]))
S = P.model(); D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)); add = lambda c, d: (c[0] + d[0], c[1] + d[1], c[2] + d[2])
# ---------------------------------------------------------------- the dry rooms
dry = {c for c in S if S[c][3] == "dry"}; leak = [c for c in dry if wat(c) or "waterlogged=true" in g(*c) or any((wat(n) or "waterlogged=true" in g(*n)) for d in D6 if d != (0, -1, 0) for n in [add(c, d)])]; hole = [c for c in dry if air(c) and any(air(n) and n not in dry for d in D6 for n in [add(c, d)])]
rep(not leak and not hole, "the dry rooms: %d cells, water beside or over them nowhere (%d), closed (%d) %s" % (len(dry), len(leak), len(hole), leak[:3]))
F = P.YF; dr = P.DOOR; rep(all(nm(g(dr[0], y, dr[2])) == "iron_door" for y in (F, F + 1)) and not any(wat((c[0], F, c[2])) for c in dry if S[c][0] <= P.LOBBY[1]), "the door of the cabin, its sill on y %d, the water of the pool to y %d" % (F, P.YW))
# ---------------------------------------------------------------- the swimmer: cells of water inside, 26 neighbours, no corner cut
inn = {c for c in S if S[c][3] in ("water", "open", "dry") and S[c][2] < P.D2 + 0.6 and S[c][0] > 0 and (wat(c) or air(c)) and not (S[c][3] == "dry" and S[c][0] < P.BULK)}
top = {c for c in inn if air(c) and wat(add(c, (0, -1, 0)))}; D26 = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)]
def far(src):
    V = {c: 0.0 for c in src}; h = [(0.0, c) for c in src]; heapq.heapify(h)
    while h:
        d, c = heapq.heappop(h)
        if d > V[c]: continue
        for e in D26:
            n = add(c, e)
            if n not in inn or any(add(c, p) not in inn for p in ((e[0], 0, 0), (0, e[1], 0), (0, 0, e[2]), (e[0], e[1], 0), (e[0], 0, e[2]), (0, e[1], e[2])) if p != (0, 0, 0)): continue
            t = d + math.sqrt(sum(abs(v) for v in e))
            if t < V.get(n, 1e9) - 1e-9: V[n] = t; heapq.heappush(h, (t, n))
    return V
two = {c for c in top if any(p[0] <= c[0] <= p[3] and p[2] <= c[2] <= p[5] for p in M["pockets"].values())}; V, V2 = far(top), far(two); no = [c for c in inn if wat(c) and c not in V]; core = [c for c in inn if wat(c) and c in V]
m1, m2 = max(core, key=lambda c: V[c]), max(core, key=lambda c: V2.get(c, 999)); rep(len(two) >= 6 and V[m1] <= SWIM and V2.get(m2, 999) <= SWIM, "a swimmer to the nearest air: at most %.1f blocks (from %s), to the two rooms under the upper side alone %.1f (from %s) (<= %d); cells no diver reaches: %d" % (V[m1], m1, V2.get(m2, 999), m2, SWIM, len(no)))
for n, p in M["pockets"].items():
    c = [q for q in dry if p[0] <= q[0] <= p[3]]; col = {}
    for q in c: col.setdefault((q[0], q[2]), []).append(q[1])
    k = sum(len(v) >= 2 for v in col.values()); rep(k >= 6, "the air %s: %d columns two high, three players (>= 6)" % (n, k))
# ---------------------------------------------------------------- the ways in
def reach(src, ok):
    seen = set(src); q = deque(src)
    while q:
        c = q.popleft()
        for d in D6:
            n = add(c, d)
            if n not in seen and ok(n): seen.add(n); q.append(n)
    return seen
free = lambda c: wat(c) or air(c)
for name, s1, s2 in (("the breach", P.BREACH[0], P.BREACH[1]), ("the hatch of the deck", P.HATCH[0], P.HATCH[1])):
    o = [c for c in S if S[c][3] == "open" and s1 <= S[c][0] <= s2 and (S[c][1] > 3 if s1 == P.BREACH[0] else S[c][2] > P.D1 + 1)]; blk = [c for c in o if not wat(c)]
    up = [c for c in o if all(wat((c[0], y, c[2])) for y in range(c[1], P.SEA + 1))]; rep(not blk and len(o) >= 9 and len(up) >= 3, "%s: %d cells, all open, straight up to the surface from y %d: %d blocks" % (name, len(o), min(c[1] for c in o), P.SEA - min(c[1] for c in o)))
# ---------------------------------------------------------------- the captain: 2 x 2 x 3
fit = lambda c: all((q := (c[0] + i, c[1] + j, c[2] + k)) in inn and free(q) for i in (0, 1) for j in (0, 1, 2) for k in (0, 1)); st = [c for c in inn if fit(c) and c[1] == F and S[c][0] == P.LEDGE[0]]; R = reach(st, fit) if st else set()
body = {(c[0] + i, c[1] + j, c[2] + k) for c in R for i in (0, 1) for j in (0, 1, 2) for k in (0, 1)}; t = {1: [c for c in inn if S[c][2] < P.D1 - 0.5], 2: [c for c in inn if S[c][2] > P.D1 + 0.5]}
sh = {k: len([c for c in v if c in body]) / len(v) for k, v in t.items()}; xs = {k: (min(S[c][0] for c in v if c in body), max(S[c][0] for c in v if c in body)) if sh[k] else None for k, v in t.items()}
rep(bool(st) and xs[1] is not None and xs[2] is not None and xs[2][1] >= 33 and xs[1][0] <= 8 and xs[1][1] >= 28, "the captain, 2 x 2 x 3, from the door: the upper tier %.0f %% (s %s), the lower %.0f %% (s %s)" % (sh[2] * 100, xs[2], sh[1] * 100, xs[1]))
c = M["captain"]; q = [(x, y, z) for x in (math.floor(c[0] - 0.4), math.floor(c[0] + 0.4)) for y in range(F, F + 3) for z in (math.floor(c[2] - 0.4), math.floor(c[2] + 0.4))]; rep(all(air(v) for v in q) and WC.kind(g(math.floor(c[0]), F - 1, math.floor(c[2]))) == "solid", "his place at the door: free, dry, on boards")
for k in ("crew", "more"): rep(all(wat((math.floor(p[0]), p[1] + i, math.floor(p[2]))) for p in M[k] for i in (0, 1)), "the places of %d (%s) in the water" % (len(M[k]), k))
# ---------------------------------------------------------------- light, the chest, the height
lit = [q for q, s in Q.items() if any(k in s for k in ("lantern", "torch", "lit=true", "froglight", "glowstone", "shroomlight", "sea_pickle", "magma"))]; ch = [q for q, s in Q.items() if nm(s) in ("chest", "barrel")]; cab = M["cabin"]; into = lambda q: all(cab[i] <= q[i] <= cab[i + 3] for i in range(3))
rep(lit == [tuple(M["lamp"])] and into(lit[0]) and ch == [tuple(M["chest"])] and into(ch[0]), "one light and one chest, both in the cabin: %s %s" % (lit, ch))
hi = max(q[1] for q, s in Q.items() if nm(s) not in WETS and nm(s) != "air"); rep(hi == P.MAST[2] and max(q[1] for q, s in Q.items() if "kelp" in s) <= 56, "nothing over y %d, %d under the surface" % (hi, P.SEA - hi))
if not MODEL:
    import ebb_plan as E
    E_ = json.load(open(os.path.join(P.OUT, "ebb.json"), encoding="utf-8")); r = E_["sites"]["camp_1"]["rect"]; W1 = World(-1212, -320, -1180, -280, 60, 100); m = M["mast"]; hit = 0; n = 0
    def see(a, e):
        d = math.dist(a, e); k = int(d * 3)
        for i in range(2, k):
            q = [a[j] + (e[j] - a[j]) * i / k for j in range(3)]; f = tuple(math.floor(v) for v in q)
            if -1212 <= f[0] <= -1180 and -320 <= f[2] <= -280:
                if f[1] >= 60 and nm(W1.get(*f) or P.AIR) not in ("air", "cave_air", "water", "short_grass", "tall_grass", "fern"): return False
            elif E.gh(f[0], f[2]) >= f[1]: return False
        return True
    for x in range(r[0] - 6, -1189):
        for z in range(r[1], r[3] + 1):
            s = [t for t, _ in WC.surfaces(lambda a, b_, c_: W1.get(a, b_, c_), x, z, 66, 80)]
            if s: n += 1; hit += see((x + 0.5, s[0] + 1.62, z + 0.5), (m[0] + 0.5, 63.4, m[2] + 0.5))
    rep(hit >= 10, "the glint over the mast from the western edge of camp 1: seen from %d of %d places" % (hit, n))
print("carrack_check: " + ("OK" if not bad else "%d FAILED" % bad)); sys.exit(bad > 0)
