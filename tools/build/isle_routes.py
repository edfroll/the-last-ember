#!/usr/bin/env python3
"""T-047: walk-bot routes of the Isle of Mists over the blocks of the saved world (A*, walkcheck rules, no jumps, only steps that work both
ways) -> server/build/walk/is_*.json, each with its _b back: is_up (the end of the dock -> bonfire 18 -> the chapel), is_down (the chapel -> the
bottom of the well -> the pool). isle_check.py uses ways(); boat() is the way of a boat from the pier of the Harbor to the dock."""
import json, math, os, sys
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import isle_plan as P, hollow_oak_plan as H, walkcheck as WC
from eyrie_routes import simplify
from worldblocks import World
OUT = os.path.join(P.ROOT, "server/build/walk")


def getter():
    w = World(*P.BOXES["isle"]); return w.get, H.no_water(type("W", (), {"get": staticmethod(w.get)}))


def ways(M):
    c = lambda p: (math.floor(p[0]), math.floor(p[2]), p[1]); w = M["well"]
    return {"is_up": [c(M["dock_end"]), c(M["pad_in"]), (M["trail"][-1][0] - 2, -54, 102), c(M["chapel_in"])], "is_down": [c(M["chapel_in"]), c(w["top"]), c(w["bottom"]), c(M["pass"]["in"]), c(M["pass"]["pool"])]}


def walk(go, stops):
    q = []; b = P.BOXES["isle"]
    def ft(p):
        c = [s for s, _ in WC.surfaces(go, p[0], p[1], int(p[2]) - 2, int(p[2]) + 2)]
        if not c: raise SystemExit("no place to stand at %s" % (p,))
        return min(c, key=lambda s: abs(s - p[2]))
    for a, e in zip(stops, stops[1:]):
        s = H.path(go, (a[0], a[1], ft(a)), (e[0], e[1], ft(e)), (b[0], b[1], b[2], b[3])); q += s if not q else s[1:]
    return q


def boat(M):
    """cells of the middle of a boat (water 3 wide, two of air over it) from beside the main pier of the Harbor to the dock"""
    w = World(-1476, -112, -1262, 160, 62, 64); ok = {}
    def free(x, z):
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                q = (x + i, z + j)
                if q not in ok: ok[q] = (w.get(q[0], 62, q[1]) or "").startswith("minecraft:water") and all((w.get(q[0], y, q[1]) or P.AIR) == P.AIR for y in (63, 64))
                if not ok[q]: return False
        return True
    s = (-1284, 146); g = (P.DOCK[2] + 3, P.DOCK[3] - 1); pr = {s: None}; q = deque([s])
    while q:
        c = q.popleft()
        if c == g: break
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + d[0], c[1] + d[1])
            if n not in pr and -1474 < n[0] < -1264 and -110 < n[1] < 158 and free(*n): pr[n] = c; q.append(n)
    if g not in pr: return None
    p = [g]
    while pr[p[-1]]: p.append(pr[p[-1]])
    return p[::-1]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); M = json.load(open(os.path.join(P.OUT, "isle.json"), encoding="utf-8")); _, go = getter()
    for n, st in ways(M).items():
        q = walk(go, st)
        for nm, p in ((n, q), (n + "_b", q[::-1])):
            s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=[list(c) for c in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
        print(n, len(q), "cells")
