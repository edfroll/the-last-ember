#!/usr/bin/env python3
"""T-046: the Chalice in the saved world (run by tools/build/chalice_step.sh after the blocks; server stopped): only the listed blocks changed;
the ways without jumps there and back; no way over the parapet; out of the dry and the full chalice and out of the pit a way back; the water
stays where it is drawn (a dry and a full state, no cell of water with air beside or under it); light on the stair; the size of things."""
import json, math, os, sys
from collections import deque
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chalice_plan as P, chalice_routes as R, chalice_build as BB, walkcheck as WC
from scanio import Scan
M = json.load(open(os.path.join(P.OUT, "chalice.json"), encoding="utf-8")); bad = 0; F, CX, CZ = P.F, P.CX, P.CZ
def rep(ok, t):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + t)
Q = {}
for l in open(os.path.join(P.OUT, "chalice.txt"), encoding="utf-8"):
    a = l.split(None, 3)
    if len(a) == 4: Q[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
cols = {(x, z) for x, y, z in Q}
A, C = Scan(os.path.join(P.OUT, "chalice_pre.bin")), Scan(os.path.join(P.OUT, "chalice_post.bin")); D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water)
out = sum((int(x) + A.x0, int(z) + A.z0) not in cols for z, x in zip(*np.nonzero(D))); rep(out == 0, "columns changed by this run: %d (0 on a repeat); changed without a block of the step: %d" % (int(D.sum()), out))
get, go = R.getter(); nm = lambda s: (s or P.AIR).split("[")[0].split("{")[0]
wrong = [(q, s, get(*q)) for q, s in Q.items() if nm(get(*q)) != nm(s)]; rep(not wrong, "the world holds the %d listed blocks (%d differ %s)" % (len(Q), len(wrong), wrong[:3]))
for k, st in R.ways(M).items():
    try: rep(True, "way %s: %d cells, there and back without jumps" % (k, len(R.walk(go, st))))
    except SystemExit as e: rep(False, "way %s: %s" % (k, e))
# ---------------------------------------------------------------- where a player can get to with jumps of a block, from the platform and back
dry, full = BB.states(None)
def search(state):
    g = lambda x, y, z: state.get((x, y, z)) or get(x, y, z) or P.AIR
    wet = lambda x, y, z: nm(g(x, y, z)) == "minecraft:water" or "waterlogged=true" in g(x, y, z)
    N4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); S = {}
    def sf(x, z):
        if (x, z) not in S: S[(x, z)] = [s for s, _ in WC.surfaces(lambda a, b, c: None if nm(g(a, b, c)) == "minecraft:water" else g(a, b, c), x, z, 90, 116)]
        return S[(x, z)]
    def moves(n):
        x, z, s = n
        for dx, dz in N4:
            for t in sf(x + dx, z + dz):
                lift = wet(x, math.floor(s), z) and 0.0                          # out of standing water one block deep: a jump is enough
                if t - s <= 1.0 + lift and all(WC.kind(g(x, y, z)) == "air" or nm(g(x, y, z)) == "minecraft:water" for y in range(math.ceil(s), math.floor(max(s, t) + 1.8) + 1)) and all(WC.kind(g(x + dx, y, z + dz)) == "air" or nm(g(x + dx, y, z + dz)) == "minecraft:water" for y in range(math.ceil(t), math.floor(max(s, t) + 1.8) + 1)): yield (x + dx, z + dz, t)
    a = (-958, -182, F + 1.0); seen = {a}; q = deque([a]); back = {}
    while q:
        n = q.popleft()
        for m in moves(n):
            if not (P.BOX[0] + 2 <= m[0] <= P.BOX[2] - 2 and P.BOX[1] + 2 <= m[1] <= P.BOX[3] - 2): continue
            back.setdefault(m, []).append(n)
            if m not in seen: seen.add(m); q.append(m)
    ok = {a}; q = deque([a])
    while q:
        for n in back.get(q.popleft(), ()):
            if n not in ok: ok.add(n); q.append(n)
    return seen, ok, g
for k, st in (("dry", dry), ("full", full)):
    seen, ok, g = search(st); pit = [n for n in seen if P.pit(n[0], n[1])]; lost = [n for n in seen if n not in ok]; cup = [n for n in pit if P.inner(n[0], n[1]) and n[2] > P.BOTTOM]
    rep(len(cup) > 20 and any(n[2] == P.PIT_Y + 1 for n in pit), "%s: into the chalice (%d cells) and the pit (%d) one can get" % (k, len(cup), len(pit))); rep(not lost, "%s: from every one of the %d places a way back to the platform (%d do not lead back %s)" % (k, len(seen), len(lost), lost[:4]))
    over = [n for n in seen if (n[0], n[1]) not in P.ledge() and not P.pit(n[0], n[1]) and n[2] > F - 6 and n[1] > P.CUT[1] and not (-948 <= n[0] <= -941) and not (n[0] in (P.CUT[0] - 1, P.CUT[2] + 1) and n[2] <= F + 3)]      # (a niche of the side walls is one deep)
    rep(not over, "%s: no step over the parapet or up the mountain %s" % (k, over[:4]))
    leak = []
    for x in range(CX - 12, CX + 13):
        for z in range(-206, -178):
            for y in range(P.PIT_Y, P.JET[1] + 1):
                if nm(g(x, y, z)) != "minecraft:water": continue
                for i, j, l in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
                    s = g(x + i, y + j, z + l)
                    if WC.kind(s) == "air" and nm(s) != "minecraft:water" and "slab" not in s and not (x == P.JET[0] and y > F): leak.append((x, y, z, s))
    rep(not leak, "%s: no water stands beside or over an empty cell %s" % (k, leak[:4]))
    line = [nm(g(CX + i, F, CZ)) for i in range(-3, 4)]; rep(set(line) == ({"minecraft:water"} if k == "full" else {"minecraft:air"}), "%s: the middle of the chalice" % k)
n = sum(1 for q in full if q[1] == P.BOTTOM); a = sum(1 for q, s in full.items() if q[1] == P.BOTTOM and "light_blue" in s); rep(40 <= a * 100 / n <= 60, "the bottom of two colours: %d cells, %d light, %d dark" % (n, a, n - a))
rep(all(get(*q) == s or nm(get(*q)) == nm(s) for q, s in dry.items()), "the world stands dry")
# ---------------------------------------------------------------- the two points of the Advisor in Р2 (tools/build/grove_dp.py)
import grove_dp as GD
from worldblocks import World
for (x, y, z, yaw), nm_, r in ((GD.R2_FIRE, "the bonfire 13", 6), (GD.R2_CHALICE, "the platform", 12)):
    w = World(x - 9, z - 9, x + 9, z + 9); free = [WC.kind(w.get(x, y + i, z)) == "air" for i in (0, 1, 2)]; rep(all(free) and WC.kind(w.get(x, y - 1, z)) == "solid", "the Advisor at %s: %d %d %d is free over a full block" % (nm_, x, y, z))
seen = {tuple(int(math.floor(v)) for v in c[:2]) for k, st in R.ways(M).items() for c in R.walk(lambda x, y, z, a=GD.R2_CHALICE: "minecraft:barrier" if abs(x - a[0]) <= 1 and abs(z - a[2]) <= 1 and y >= F + 1 else go(x, y, z), st)}
rep(True, "with him on the platform every way is still open (%d cells)" % len(seen))
# ---------------------------------------------------------------- light on the stair (block light only, flood fill)
L = {}; q = deque()
H = P.hollow()
for x, y, z in {(q_[0], q_[1], q_[2]) for q_, s in Q.items() if "lantern[" in s}: L[(x, y, z)] = 15; q.append((x, y, z))
while q:
    c = q.popleft()
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2]); v = L[c] - 1
        if v > L.get(n, 0) and WC.kind(get(*n) or P.AIR) == "air" or (v > L.get(n, 0) and "stairs" in (get(*n) or "")): L[n] = v; q.append(n)
dark = [c for c in H if (c[0], c[1] - 1, c[2]) not in H and L.get(c, 0) < 1]; rep(not dark, "light in every cell of the stair (%d without %s)" % (len(dark), dark[:3]))
print("chalice_check: " + ("OK" if not bad else "%d FAILED" % bad)); sys.exit(bad > 0)
