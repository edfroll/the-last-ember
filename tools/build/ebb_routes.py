#!/usr/bin/env python3
"""T-049: walk-bot routes to the places of the band of the Ebb over the blocks of the saved world (A*, walkcheck rules) ->
server/build/walk/eb_*.json, each with its _b back: eb_trail (the trail of T-041 -> the band's footpath -> camp 1), eb_camp2, eb_camp3 without
jumps; eb_trace1..5 (the ground is nature's: jumps where it steps); tc_hall in the Sea Cave of the Ebb. ebb_check.py uses ways(),
tide_check.py tide_ways()."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ebb_plan as P, hollow_oak_plan as H, walkcheck as WC
from eyrie_routes import simplify
from worldblocks import World
OUT = os.path.join(P.ROOT, "server/build/walk")


def ways(M):
    """name: (the box of the search, the stops, are jumps allowed)"""
    S = M["sites"]; T = P.trails(); c = lambda p: (math.floor(p[0]), math.floor(p[2]), p[1]); near = lambda q, i: min(((x, z, y) for x, z, y in T[i]), key=lambda r: math.dist(r[:2], q))
    p = M["trail"]; sp = M["spur"]; note = lambda k: c(S["trace_%d" % k].get("note") or (S["trace_%d" % k]["board"][0], S["trace_%d" % k]["board"][1] - 1, S["trace_%d" % k]["board"][2] + 1)); fire = lambda k: (lambda f: (f[0], f[2], f[1]))(S["camp_%d" % k]["fire"])
    tb = S["camp_1"]["table"]; f3 = S["camp_3"]["fire"]; f2 = S["camp_2"]["fire"]
    return {"eb_trail": ((-1212, -312, -1150, 14), [near(p[0][:2], "harbor_climb"), tuple(p[0]), tuple(p[len(p) // 2]), tuple(p[-1]), (tb[0] + 1, tb[2] + 1, tb[1])], False),
            "eb_camp2": ((-1222, 40, -1178, 78), [near(sp[0][:2], "harbor_climb"), tuple(sp[0]), tuple(sp[-1]), (f2[0] + 1, f2[2] + 2, f2[1])], False), "eb_camp3": ((-1078, 150, -1040, 190), [near((f3[0], f3[2]), "16_harbor"), (f3[0] - 2, f3[2], f3[1])], False),
            "eb_trace1": ((-1236, 48, -1186, 79), [near((-1190, 64), "harbor_climb"), note(1)], True), "eb_trace2": ((-1216, -392, -1170, -286), [(p[-1][0], p[-1][1], p[-1][2]), note(2)], True),
            "eb_trace3": ((-730, -180, -695, -150), [near(note(3)[:2], "12_20"), note(3)], True), "eb_trace4": ((-852, -324, -822, -290), [near(note(4)[:2], "12_20"), note(4)], True), "eb_trace5": ((-1004, 146, -974, 172), [near(note(5)[:2], "16_harbor"), note(5)], True)}


def tide_ways(m):
    """the cave: the pier, down to the low floor by the northern steps, up by the southern ones, the stair, the gallery to the portrait, back over the planks"""
    L = m["low"]; g = m["gallery"]; c = m["chest"]; f = m["pier"]; T = m["table"]
    return {"tc_hall": ((-1236, -161, -1206, -140), [(math.floor(f[0]), math.floor(f[2]), 63), (L[0] + 1, L[2] + 2, 61), ((L[0] + L[3]) // 2, (L[2] + L[5]) // 2 + 2, 61), (L[3] - 1, L[5] + 2, 63), (math.floor(g[0]), math.floor(g[2]), 67), (c[0] - 1, c[2], 67), (T[0] - 1, T[2] - 1, 63), (T[0] - 1, T[2] - 3, 63), (L[0] - 2, L[2] + 4, 63)], False)}


def walk(b, stops, jumps):
    w = World(b[0], b[1], b[2], b[3], 58, 100); dry = H.no_water(type("W", (), {"get": staticmethod(w.get)})); q = []
    go = lambda x, y, z: "minecraft:oak_fence" if (w.get(x, y, z) or "").startswith("minecraft:water") else dry(x, y, z)      # water is no floor and no way
    def ft(p):
        c = [s for s, _ in WC.surfaces(go, p[0], p[1], int(p[2]) - 2, int(p[2]) + 2)]
        if not c: raise SystemExit("no place to stand at %s" % (p,))
        return min(c, key=lambda s: abs(s - p[2]))
    for a, e in zip(stops, stops[1:]):
        s = H.path(go, (a[0], a[1], ft(a)), (e[0], e[1], ft(e)), b, jumps); q += s if not q else s[1:]
    return q


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); M = json.load(open(os.path.join(P.OUT, "ebb.json"), encoding="utf-8"))
    W_ = ways(M); f = os.path.join(P.OUT, "tide.json")
    if os.path.exists(f): W_.update(tide_ways(json.load(open(f, encoding="utf-8"))))
    for n, (b, st, j) in W_.items():
        q = walk(b, st, j)
        for nm, p in ((n, q), (n + "_b", q[::-1])):
            s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=[list(c) for c in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
        print(n, len(q), "cells, steps of a block:", sum(abs(a[2] - c[2]) > 0.6 for a, c in zip(q, q[1:])))
