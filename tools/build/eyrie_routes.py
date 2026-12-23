#!/usr/bin/env python3
"""T-044: walk-bot routes of the Eagle's Eyrie and the mine over the blocks of the saved world (A*, walkcheck rules, no jumps, only steps
that work both ways) -> server/build/walk/e_*.json, each with its _b back: e_fort (bonfire 21 -> bridge -> yard -> tower top -> the three
perches -> the bowl), e_stair (floor of the chasm -> old stair -> bonfire 21, by the hut), e_mine (bonfire 20 -> mine -> floor -> stair door;
the grate open), e_face (the infested wall dug at its hole), e_work1..4 (the side workings). eyrie_check.py uses ways() too."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eyrie_plan as P, hollow_oak_plan as H, walkcheck as WC
from worldblocks import World
OUT = os.path.join(P.ROOT, "server/build/walk")


def getter():
    a, b = (World(*P.BOXES[k]) for k in ("eyrie", "eyrie_mine")); A, B = P.BOXES["eyrie"], P.BOXES["eyrie_mine"]; g = P.GRATE; c1, c2 = P.CRACK
    def raw(x, y, z): return (a if A[0] <= x <= A[2] and A[1] <= z <= A[3] else b).get(x, y, z)
    def get(x, y, z):
        if z == g[4] and g[0] <= x <= g[1] and g[2] <= y <= g[3]: return None                    # the grate open
        if -960 <= x <= -959 and z == c1 + 1 and P.MF <= y <= P.MF + 1: return None               # the wall of the face dug at its hole
        return raw(x, y, z)
    return raw, H.no_water(type("W", (), {"get": staticmethod(get)}))


def ways(M):
    fl = lambda p: (math.floor(p[0]), math.floor(p[2]), p[1]); hearth = (-1007, -433, 141.0); t = M["tower"]; br = M["bridge"]; m = M["mine"]; f20 = (-931, -331, 73.0)
    R = {"e_fort": [hearth, (-1007, -436, 141.0), (br["x"], -436, 141.0), (br["x"], br["z2"], 141), (br["x"], br["z1"], 141), fl(t["door"]), fl(t["top"])] + [fl(p["at"]) for p in M["perches"]] + [fl(M["spiral"]["door"]), fl(M["grotto"]["stand"][0])],
         "e_stair": [fl(M["stair"]["bottom"]), fl(M["stair"]["top"]), fl(M["hut"]["in"]), (-1016, -433, 141.0)],
         "e_mine": [f20, fl(m["portal"]), fl(m["warn"]), (P.GRATE[0] + 1, P.GRATE[4], 86.0), fl(M["stair"]["bottom"])],
         "e_face": [fl(m["warn"]), (-957, P.CRACK[0] + 1, 73.0), (math.floor(m["note"][0]) - 1, math.floor(m["note"][2]), 73.0)]}
    for i, (a, b) in enumerate(m["work"], 1): R["e_work%d" % i] = [fl(b), fl(a)]
    return R


def walk(go, stops):
    q = []; bx = (min(b[0] for b in P.BOXES.values()), min(b[1] for b in P.BOXES.values()), max(b[2] for b in P.BOXES.values()), max(b[3] for b in P.BOXES.values()))
    for a, b in zip(stops, stops[1:]):
        def ft(p):
            y = p[2] if p[2] is not None else P.gh(p[0], p[1]) + 1; c = [s for s, _ in WC.surfaces(go, p[0], p[1], int(y) - 3, int(y) + 3)]
            if not c: raise SystemExit("no place to stand at %s" % (p,))
            return min(c, key=lambda s: abs(s - y))
        s = H.path(go, (a[0], a[1], ft(a)), (b[0], b[1], ft(b)), bx); q += s if not q else s[1:]
    return q


def simplify(pts):
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        if (round(b[0] - a[0], 3), round(b[1] - a[1], 3)) != (round(c[0] - b[0], 3), round(c[1] - b[1], 3)) or abs((b[2] - a[2]) - (c[2] - b[2])) > 0.01: out.append(b)
    return out + [pts[-1]]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); M = json.load(open(os.path.join(P.OUT, "eyrie.json"), encoding="utf-8")); _, go = getter()
    for n, st in ways(M).items():
        q = walk(go, st)
        for nm, p in ((n, q), (n + "_b", q[::-1])):
            s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=[list(c) for c in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
        print(n, len(q), "cells")
