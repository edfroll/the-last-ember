#!/usr/bin/env python3
"""T-046: walk-bot routes of the Watch gate over the blocks of the saved world (A*, walkcheck rules, no jumps, both ways) ->
server/build/walk/wt_*.json, each with its _b back: wt_in (the trail of T-041 at the southern edge of the box -> past the bonfire 22 -> the
booth, inside -> the hitching rail -> the grille), wt_out (OPEN gate: from the grille through the passage and 16 blocks on through the snow).
The bonfire, built by the datapack, is not in the saved world: its circle and the stela are kept out here. watch_check.py uses ways()."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import watch_plan as P, hollow_oak_plan as H, walkcheck as WC
from eyrie_routes import simplify
from worldblocks import World
OUT = os.path.join(P.ROOT, "server/build/walk")


def getter(open_=False):
    import watch_build as BB
    w = World(*P.BOX[:4]); st = BB.states()[1] if open_ else {}; hx, _, hz = P.HEARTH
    keep = lambda x, y, z: P.F < y < P.F + 4 and (math.hypot(x - hx, z - hz) <= 3.8 or abs(x - hx - 2) <= 1 and abs(z - hz) <= 1)
    get = lambda x, y, z: st.get((x, y, z)) or w.get(x, y, z)
    def door(x, y, z):
        s = get(x, y, z); return P.AIR if s and "_door[" in s and "open=true" in s else s      # (walkcheck takes a door for a full block)
    return get, H.no_water(type("W", (), {"get": staticmethod(door)}), keep)


def ways(M):
    f = P.F + 1; fl = lambda p: (math.floor(p[0]), math.floor(p[2]), p[1]); bo = M["booth"]
    return {"wt_in": [(-885, -577, f), (-883, -590, f), fl(bo["door"]), fl(bo["in"]), fl(bo["door"]), fl(M["rail"]), fl(M["gate"])], "wt_out": [fl(M["gate"]), (-881, P.GRILLE[0] - 1, f), (-881, -642, f)]}


def walk(go, stops):
    q = []; b = P.BOX
    for a, e in zip(stops, stops[1:]):
        s = H.path(go, (a[0], a[1], float(a[2])), (e[0], e[1], float(e[2])), b[:4]); q += s if not q else s[1:]
    return q


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); M = json.load(open(os.path.join(P.OUT, "watch.json"), encoding="utf-8"))
    for n, st in ways(M).items():
        q = walk(getter(n == "wt_out")[1], st)
        for nm, p in ((n, q), (n + "_b", q[::-1])):
            s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=[list(c) for c in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
        print(n, len(q), "cells")
