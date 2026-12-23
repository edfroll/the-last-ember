#!/usr/bin/env python3
"""T-043: the Poison Caves and the Black Lake in the saved world (run by tools/build/black_water_step.sh after the blocks; server stopped):
the blocks lie in the box, a repeat changes nothing, the relief of the mountain changes only at the two doors; walks without jumps there and
back (valley -> bonfire 14 -> every hall -> the sump -> the passage -> the lake -> the hidden bridge -> the stone; the shore -> the dry stairs ->
the valley); the hidden bridge and the deep water; the loot; nothing flows.   --plan: the same walks over the planned blocks, no world needed"""
import json, math, os, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import black_water_build as BB, black_water_plan as BP, walkcheck as WC
PLAN = "--plan" in sys.argv; OUT = BP.OUT; M = json.load(open(os.path.join(OUT, "black_water.json"))); bad = 0
def rep(ok, t):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + t)
P = {}
for l in open(os.path.join(OUT, "black_water.txt"), encoding="utf-8"):
    a = l.split(None, 3); P[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
b = BP.BOX; rep(all(b[0] <= x <= b[2] and b[1] <= z <= b[3] for x, y, z in P), "%d blocks, all inside the box of the place" % len(P))
if PLAN: S = BB.Before(); raw = lambda x, y, z: P.get((x, y, z)) or S.get(x, y, z)
else:
    from worldblocks import World
    from scanio import Scan
    W = World(*b, BP.Y1 - 2, 130); raw = lambda x, y, z: W.get(x, y, z)
    A, C = Scan(os.path.join(OUT, "black_water_pre.bin")), Scan(os.path.join(OUT, "black_water_post.bin")); D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water)
    ch = [(int(x) + A.x0, int(z) + A.z0) for z, x in zip(*np.nonzero(D))]; doors = lambda x, z: -855 <= x <= -843 and -160 <= z <= -140 or -941 <= x <= -929 and -186 <= z <= -168
    rep(all(doors(*c) for c in ch), "columns of the mountain changed by this run: %d, all of them at the two doors: %s" % (len(ch), sorted(c for c in ch if not doors(*c))[:5]))
    far = [c for c in ch if abs(int(C.ground[c[1] - A.z0, c[0] - A.x0]) - int(A.ground[c[1] - A.z0, c[0] - A.x0])) > 1]; rep(not far, "the ground at the doors changed by at most 1: %s" % far[:5])
    base = lambda s: (s or "minecraft:air").split("[")[0].split("{")[0]
    LIVE = ("cave_vines", "lever", "iron_bars", "black_con")
    df = [(p, s, W.get(*p)) for p, s in P.items() if base(W.get(*p)) != base(s) and not any(w in s for w in LIVE)]; rep(not df, "every block of the step stands in the world: %d differ %s" % (len(df), df[:4]))
    be = {p: n for p, n in W.bes.items() if "LootTable" in str(n)}; rep(len(be) == 6, "containers with loot: %d (2 chests, 4 barrels)" % len(be))
FREE = ("water", "cave_vines", "hanging_roots", "spore_blossom", "lever", "short_grass")
def get(x, y, z):
    s = raw(x, y, z)
    return "minecraft:air" if s is None or any(s.startswith("minecraft:" + w) for w in FREE) or M["grate"][0] <= x <= M["grate"][3] and z == M["grate"][2] and "iron_bars" in s else s
lo, hi = 38, 96
from functools import lru_cache
get = lru_cache(None)(get); _s = WC.surfaces; _c = lru_cache(None)(lambda x, z, y1, y2: _s(get, x, z, y1, y2)); WC.surfaces = lambda g, x, z, y1, y2: _c(x, z, y1, y2)     # the same columns are asked for every goal
def foot(x, z, y):
    s = [q for q, k in WC.surfaces(get, x, z, int(y) - 2, int(y) + 2)]; return min(s, key=lambda q: abs(q - y)) if s else None
def both(start, goals, what):
    a = (start[0], start[2], foot(start[0], start[2], start[1])); F = WC.reach(get, a, b, lo, hi)
    for t, g, r in goals:
        c = [q for q in F if max(abs(q[0] - g[0]), abs(q[1] - g[2])) <= r and abs(q[2] - g[1]) <= 0.6]
        ok = bool(c) and a in WC.reach(get, min(c, key=lambda q: math.hypot(q[0] - g[0], q[1] - g[2])), b, lo, hi); rep(ok, "%s: %s, there and back without jumps" % (what, t))
    return F
fl = lambda p: (math.floor(p[0]), p[1], math.floor(p[2])); c1, c2 = M["chest1"], M["walk"]["from"]
t1 = (M["door1"]["trail"][0], 84, M["door1"]["trail"][1]); t2 = (M["door2"]["trail"][0], 84, M["door2"]["trail"][1])
G = [("the crack", M["door1"]["mouth"], 0), ("bonfire 14", (-845, 73, -186), 0), ("the first hall", (-842, 62, -218), 1), ("chest 1 in the nest", c1, 1), ("the third hall", (-853, 62, -236), 1), ("the sump, the dry path", (-850, 53, -248), 1),
     ("the planks of the sump", (c2[0], 53, c2[1]), 0), ("the eastern ledge of the lake", fl(M["passage"]["west"]), 1), ("bonfire 15", (-930, 53, -190), 0), ("the hidden bridge begins", M["shore_start"], 0), ("the foot of the island", M["isle_foot"], 1),
     ("the stone", fl(M["isle_top"]), 0), ("the camp", M["camp"]["note"]["stand"], 0), ("the note of the sword", M["sword"]["note"]["stand"], 0), ("the lever", (-922, 53, -192), 0), ("the landing behind the grate", (-921, 53, -186), 0), ("the door of the dry stairs", M["door2"]["mouth"], 1), ("the trail of the lake", t2, 0)]
G += [("the bed %d" % (i + 1), q[:3], 1) for i, q in enumerate(M["beds"])] + [("the barrel %d" % (i + 1), q, 1) for i, q in enumerate(M["common"])] + [("the elite %d" % (i + 1), fl(e["p"]), 0) for i, e in enumerate(M["elites"])]
F = both(t1, G, "from the trail of the caves")
low = [(x, y, z) for (x, y, z), s in P.items() if s == "minecraft:mud" and (raw(x, y, z) or "") == s and any("_slab[type=bottom" in (q := raw(x + i, y + 1, z + j) or "") or "_stairs[" in q for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)]
rep(not low, "no mud (7/8 high) beside a half step: %d %s" % (len(low), low[:4]))
# the hidden bridge: every cell can be stood on breast-deep, the cells beside it are deep
br = {tuple(c) for c in M["bridge"]}; deep = {tuple(c) for c in M["deep_cells"]}
rep(all((x, z, 51.5) in F for x, z in br), "all %d cells of the hidden bridge walked at 51.5" % len(br))
nb = {(x + i, z + j) for x, z in br for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - br; k = nb & deep; rep(len(nb - deep) <= 9, "beside the bridge: %d deep cells, %d at the shore and the island" % (len(k), len(nb - deep)))
rep(not br & deep, "no cell of the bridge is deep"); rep(all(raw(x, 51, z) and "water" in raw(x, 51, z).split("[")[0] and "water" in raw(x, 52, z).split("[")[0] for x, z in deep if not (raw(x, 51, z) or "").startswith("minecraft:pointed") and abs(x + 900) > 1), "every deep column is water at y 51 and 52")
# water: every cell is a source and closed at its sides
wet = [p for p, s in P.items() if s.startswith("minecraft:water")]; op = []
for x, y, z in wet:
    for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        s = raw(x + i, y + j, z + k)
        if s is None or s == "minecraft:air": op.append((x, y, z))
rep(not op, "water with an open side: %d %s" % (len(op), op[:4]))
a = M["arena"]; rep(all((x, z, 62) in F and all(get(x, y, z) == "minecraft:air" for y in (62, 63, 64)) for x in range(a[0], a[3] + 1) for z in range(a[2], a[5] + 1)), "the third hall: 16 x 16 free and level"); dg = set(json.load(open(os.path.join(BP.ROOT, "datapack/data/last_ember/tags/block/diggable.json")))["values"])
rep(all(raw(x, 61, z).split("[")[0] in dg for x in range(a[0], a[3] + 1) for z in range(a[2], a[5] + 1)), "its ground is diggable")
def lit(p): return sum(1 for q, s in P.items() if abs(q[0] - p[0]) <= 12 and abs(q[2] - p[2]) <= 12 and "berries=true" in s and q[1] > 72)
print("storey 1: %d blocks with berries; storeys 2-3: %s" % (sum("berries=true" in s for s in P.values()), Counter(w for s in P.values() for w in ("cobweb", "bone_block", "brown_mushroom_block", "sculk", "candle", "lantern", "chest", "barrel") if w in s)))
print("CHECK: %s" % ("all ok" if not bad else "%d FAILED" % bad)); sys.exit(bad > 0)
