#!/usr/bin/env python3
"""T-043: walk-bot routes of the Poison Caves and the Black Lake over the blocks of the saved world (A*, walkcheck rules, no jumps, only steps
that work both ways) -> server/build/walk/p_*.json, each there and back (_b): p_halls (the trail of the caves -> bonfire 14 -> the first hall ->
the nest -> the third hall -> the stairs -> the dry path of the sump -> the passage), p_bridge (bonfire 15 -> the hidden bridge -> the stone),
p_dry (bonfire 15 -> the open grate -> the dry stairs -> the trail of the lake), p_shore (the camp, the note of the sword, the false bridge).
The way 13 -> the doors are the routes r2_13_poison and r2_13_lake (tools/build/r2_routes.py). The flooded passage: test_black_water.py swim."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hollow_oak_plan as P, worldblocks, walkcheck as WC, black_water_plan as BP
from functools import lru_cache
ROOT = P.ROOT; OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True); M = json.load(open(os.path.join(BP.OUT, "black_water.json"))); b = BP.BOX
W = worldblocks.World(*b, BP.Y1 - 2, 130); g = M["grate"]; deep = {tuple(c) for c in M["deep_cells"]}; pl = M["pool"]
FREE = ("water", "cave_vines", "hanging_roots", "spore_blossom", "lever", "short_grass")
@lru_cache(None)
def get(x, y, z):
    s = W.get(x, y, z)
    if s and s.startswith("minecraft:water") and ((x, z) in deep or pl[0] - 1 <= x <= pl[3] + 1 and pl[2] - 1 <= z <= pl[5] + 1 or -881 <= x <= -866 and z <= -249): return "minecraft:barrier"
    if s and ("campfire" in s or "cobweb" in s): return "minecraft:barrier"
    return "minecraft:air" if s is None or any(s.startswith("minecraft:" + w) for w in FREE) or g[0] <= x <= g[3] and z == g[2] and "iron_bars" in s else s
_s = WC.surfaces; _c = lru_cache(None)(lambda x, z, y1, y2: _s(get, x, z, y1, y2)); WC.surfaces = lambda q, x, z, y1, y2: [] if y1 < 60 and pl[0] - 1 <= x <= pl[3] + 1 and pl[2] - 1 <= z <= pl[5] + 1 else _c(x, z, y1, y2)       # not along the very edge of the pool
def simplify(p):
    out = [p[0]]
    for a, c, d in zip(p, p[1:], p[2:]):
        if (round(c[0] - a[0], 3), round(c[1] - a[1], 3)) != (round(d[0] - c[0], 3), round(d[1] - c[1], 3)) or abs((c[2] - a[2]) - (d[2] - c[2])) > 0.01: out.append(c)
    return out + [p[-1]]
def run(name, stops):
    q = []
    for a, c in zip(stops, stops[1:]):
        f = [min((s for s, _ in WC.surfaces(get, p[0], p[2], int(p[1]) - 2, int(p[1]) + 2)), key=lambda s: abs(s - p[1])) for p in (a, c)]
        s = P.path(get, (a[0], a[2], f[0]), (c[0], c[2], f[1]), b); q += s if not q else s[1:]
    for nm, p in ((name, q), (name + "_b", q[::-1])):
        s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=[list(c) for c in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
    print(name, len(q), "cells")
c1, e, n = M["chest1"], M["passage"]["east"], M["walk"]["from"]; t1, t2 = M["door1"]["trail"], M["door2"]["trail"]; fl = lambda p: (math.floor(p[0]), p[1], math.floor(p[2]))
run("p_halls", [(t1[0], 84, t1[1]), (-845, 73, -186), (-842, 62, -218), (c1[0], c1[1], c1[2] + 1), (-853, 62, -236), (-853, 62, -232), (-850, 53, -248), (n[0] - 1, 53, n[1]), fl(e)])
run("p_bridge", [(-930, 53, -190), tuple(M["shore_start"]), fl(M["isle_top"])])
run("p_dry", [(-930, 53, -190), (-921, 53, -186), tuple(M["door2"]["mouth"]), (t2[0], 84, t2[1])])
run("p_shore", [tuple(M["camp"]["note"]["stand"]), (-930, 53, -190), tuple(M["sword"]["note"]["stand"]), fl(M["passage"]["west"])])
