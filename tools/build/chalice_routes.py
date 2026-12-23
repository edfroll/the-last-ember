#!/usr/bin/env python3
"""T-046: walk-bot routes of the Chalice over the blocks of the saved world (A*, walkcheck rules, no jumps, only steps that work both ways) ->
server/build/walk/ch_*.json, each with its _b back: ch_in (the end of the trail of T-041 -> the arch -> the stair -> the platform -> all four
pedestals -> the light channel), ch_pit (the platform -> down the half steps -> under the chalice and round it). chalice_check.py uses ways()."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chalice_plan as P, hollow_oak_plan as H, walkcheck as WC
from eyrie_routes import simplify
from worldblocks import World
OUT = os.path.join(P.ROOT, "server/build/walk")


def getter():
    w = World(*P.BOX[:4]); return w.get, H.no_water(type("W", (), {"get": staticmethod(w.get)}))


def ways(M):
    f = P.F + 1; p = {q["key"]: q for q in M["peds"]}; by = lambda k: (p[k]["x"] + (2 if p[k]["x"] < P.CX else -2), p[k]["z"], f); pw = M["pit_way"]
    return {"ch_in": [(P.TRAIL_END[0], P.TRAIL_END[1], None), (-942, -181, 85), (-947, -202, 103), (-947, -191, f), (-950, -184, f), by("anchor_drowned"), by("stone_black_water"), (P.CX, -200, f), by("drop_source"), (P.XL, -200, f), by("drop_source"), by("shell_sea_gods"), (-958, -182, f)],
            "ch_pit": [(-958, -182, f), (pw[0][0], pw[0][2], pw[0][1]), (P.CX, P.CZ, P.PIT_Y + 1), (P.CX - 6, P.CZ, P.PIT_Y + 1), (P.CX, P.CZ - 6, P.PIT_Y + 1), (P.CX + 6, P.CZ, P.PIT_Y + 1)]}


def walk(go, stops):
    q = []; b = P.BOX
    def ft(p):
        y = p[2] if p[2] is not None else None; lo, hi = (P.gh(p[0], p[1]) - 1, P.gh(p[0], p[1]) + 1) if y is None and p[1] > -181 else (P.PIT_Y, P.F + 1) if y is None else (int(y) - 2, int(y) + 1)
        c = [s for s, _ in WC.surfaces(go, p[0], p[1], lo, hi)]
        if not c: raise SystemExit("no place to stand at %s" % (p,))
        return max(c) if y is None else min(c, key=lambda s: abs(s - y))
    for a, e in zip(stops, stops[1:]):
        s = H.path(go, (a[0], a[1], ft(a)), (e[0], e[1], ft(e)), b[:4]); q += s if not q else s[1:]
    return q


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); M = json.load(open(os.path.join(P.OUT, "chalice.json"), encoding="utf-8")); _, go = getter()
    for n, st in ways(M).items():
        q = walk(go, st)
        for nm, p in ((n, q), (n + "_b", q[::-1])):
            s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=[list(c) for c in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
        print(n, len(q), "cells")
