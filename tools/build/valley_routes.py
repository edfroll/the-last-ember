#!/usr/bin/env python3
"""T-042: walk-bot routes of the Pass and the Healing Vale over the blocks of the saved world (A*, walkcheck rules, no jumps, only steps
that work both ways) -> server/build/walk/y_*.json: y_niches / _b (the road 12 -> 13 from the foot of the climb past the saddle, into every
niche of the rockfalls), y_tower / _b (the road -> the top of the whole tower), y_ruin / _b, y_note / _b (the road -> the note of the sword),
y_pier / _b (bonfire 13 -> the font -> the pier). The trails themselves are the routes r2_* of tools/build/r2_routes.py."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hollow_oak_plan as P, worldblocks, walkcheck as WC, r2_valley as V
ROOT = P.ROOT; OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True); M = json.load(open(os.path.join(V.OUT, "valley.json"))); O = M["outpost"]
def simplify(pts):
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        if (round(b[0] - a[0], 3), round(b[1] - a[1], 3)) != (round(c[0] - b[0], 3), round(c[1] - b[1], 3)) or abs((b[2] - a[2]) - (c[2] - b[2])) > 0.01: out.append(b)
    return out + [pts[-1]]
def run(name, go, bx, stops):
    q = []
    for a, b in zip(stops, stops[1:]):
        f = [min((s for s, _ in WC.surfaces(go, p[0], p[1], int(p[2]) - 2, int(p[2]) + 2)), key=lambda s: abs(s - p[2])) for p in (a, b)]
        s = P.path(go, (a[0], a[1], f[0]), (b[0], b[1], f[1]), bx); q += s if not q else s[1:]
    for nm, p in ((name, q), (name + "_b", q[::-1])):
        s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=[list(c) for c in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
    print(name, len(q), "cells")
sb = V.BOXES["saddle"]; S = P.no_water(worldblocks.World(sb[0], sb[1], sb[2], sb[3], 70, 150)); bx = sb[:4]
C = next(t for t in V.R2M["trails"] if t["id"] == "12_13")["cells"]; feet = lambda c: V.road_feet(V.Before("saddle"), c[0], c[1])
road = [c for c in C if sb[0] + 3 < c[0] < sb[2] - 1]; at = lambda x: next(c for c in road if c[0] <= x); st = lambda c: (c[0], c[1], feet(c))
stops = [st(road[0])]
for r in M["rocks"]:
    for n in sorted(r["niches"], key=lambda n: -n[0] - n[3]): stops.append((n[0], n[2], n[1] + (0.5 if n[4] - n[1] == 3 else 0)))
run("y_niches", S, bx, stops + [st(road[-1])])
run("y_tower", S, bx, [st(at(-760)), (math.floor(O["top"][0]), math.floor(O["top"][2]), O["top"][1]), ])
run("y_ruin", S, bx, [st(at(-760)), (-770, -86, 117.0)])
run("y_note", S, bx, [st(at(-754)), (-759, -81, feet((-759, -81)))])
vb = (-945, -90, -895, -30); W = worldblocks.World(*vb, 62, 100); wet = lambda x, y, z: (W.get(x, y, z) or "").startswith("minecraft:water")
# T-054: the runnel of the pier runs in a lived world: its water is no floor (no_water makes it a full block), the cell over it is shut too
L = P.no_water(W, lambda x, y, z: wet(x, y - 1, z)); run("y_pier", L, vb, [(-915, -46, 81.0), (-915, -56, 81.0), (-913, -63, 81.0), (-915, -80, 77.0)])
