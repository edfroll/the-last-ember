#!/usr/bin/env python3
"""T-045: walk-bot routes of the Rotting Harbor over the blocks of the saved world (A*, walkcheck rules, no jumps, only steps that work both
ways) -> server/build/walk/hb_*.json, each with its _b back: hb_in (the end of the road of T-041 -> quay -> bonfire 17), hb_cape (bonfire 17
-> cape -> top of the lighthouse), hb_pier (quay -> the ends of the two whole piers), hb_h<n> (every house that can be entered, two floors
where there are two), hb_ware (the middle warehouse, the office, the two on piles), hb_alley (both stair alleys). harbor_check.py uses ways()."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harbor_plan as P, hollow_oak_plan as H, walkcheck as WC
from eyrie_routes import simplify
from worldblocks import World
OUT = os.path.join(P.ROOT, "server/build/walk")


def getter():
    w = World(*P.BOX); return w.get, H.no_water(type("W", (), {"get": staticmethod(w.get)}))


def ways(M):
    fl = lambda p: (math.floor(p[0]), math.floor(p[2]), p[1]); road = (-1199, 160, 74.0); hx, hy, hz = M["hearth"]; hearth = (hx, hz - 5, float(hy)); L = M["light"]; a = M["anchor"]
    R = {"hb_in": [road, (-1214, 155, None), fl(M["quay"]), fl(M["quay_s"]), fl(M["quay"]), (-1214, 155, None), (-1207, 170, None), hearth, fl(M["chapel"]["in"])],
         "hb_cape": [hearth, (-1207, 170, None), (-1214, 130, None), fl(L["door"]), fl(L["room"]), fl(L["deck"])],
         "hb_pier": [fl(M["quay"]), fl(M["pier_end"]), fl(M["quay"]), fl(M["pier2_end"])],
         "hb_ware": [fl(a["door"]), fl(a["up"]), fl(a["door"]), fl(M["small"][0]["door"]), fl(M["small"][0]["in"]), fl(M["small"][0]["door"]), fl(M["small"][1]["door"]), fl(M["small"][1]["in"]), fl(M["small"][1]["door"]), fl(M["office"]["in"])],
         "hb_alley": [fl(M["quay"]), (-1224, 140, None), (-1224, 122, None), (-1230, 117, None)], "hb_alley2": [(-1247, 186, 64.0), (-1236, 186, None), hearth]}
    for h in M["houses"]:
        if h["in"]: R["hb_" + h["id"]] = [fl(h["door"]), fl(h["in"])] + ([fl(h["up"])] if h["up"] else [])
    return R


def walk(go, stops):
    q = []; b = P.BOX; mid, lane, al = P.streets()
    def ft(p):
        y = p[2] if p[2] is not None else lane.get((p[0], p[1])) or next((c[2] for a in al.values() for c in a["cells"] if c[:2] == (p[0], p[1])), P.gh(p[0], p[1]) + 1); c = [s for s, _ in WC.surfaces(go, p[0], p[1], int(y) - 2, int(y) + 2)]
        if not c: raise SystemExit("no place to stand at %s" % (p,))
        return min(c, key=lambda s: abs(s - y))
    for a, e in zip(stops, stops[1:]):
        s = H.path(go, (a[0], a[1], ft(a)), (e[0], e[1], ft(e)), (b[0], b[1], b[2], b[3])); q += s if not q else s[1:]
    return q


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); M = json.load(open(os.path.join(P.OUT, "harbor.json"), encoding="utf-8")); _, go = getter()
    for n, st in ways(M).items():
        q = walk(go, st)
        for nm, p in ((n, q), (n + "_b", q[::-1])):
            s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=[list(c) for c in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
        print(n, len(q), "cells")
