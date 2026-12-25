#!/usr/bin/env python3
"""T-051: walk-bot routes of the Tower of Thorns over the blocks of the saved world (A*, walkcheck rules, no jumps) -> server/build/walk/th_*.json,
each with its _b back: th_trail (bonfire 19 -> the door), th_north / th_south (each stone -> the door, into the tower), th_tower (the door -> the
roof along the safe edges of the tiers), th_rooms (the roof -> the chambers -> the door)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hollow_oak_plan as H, thorns_plan as PL, walkcheck as WC
from eyrie_routes import simplify
from worldblocks import World
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "server/build/walk")


def ways(M):
    cx, cz = M["c"]; s = lambda k: (M["stones"][k][0], M["stones"][k][2], 248); up = (cx + 1, cz + 1, 296); door = (cx - 9, cz, 248); hall = (cx - 5, cz, 248); T = (cx - 11, cz - 11, cx + 11, cz + 11); r = M["rooms"]
    return {"th_trail": ((-1080, -200, -1020, -85), [(-1069, -93, 188), door]), "th_north": (T, [s("north"), hall]), "th_south": (T, [s("south"), hall]), "th_tower": (T, [door, hall, (cx - 3, cz - 3, 257), (cx - 3, cz + 1, 265), (cx - 4, cz - 2, 273), up]),
            "th_rooms": (T, [up, (M["iron"][0], M["iron"][2], 283), (r["chest"][0] + 2, r["chest"][2], 283), (r["counter"][0] + 3, r["counter"][2] - 1, 283), (M["iron"][0], M["iron"][2], 283), hall, door])}


def walk(b, stops, M):
    w = World(b[0], b[1], b[2], b[3], 180, 305); cx, cz = M["c"]; d = M["door"]; iron = M["iron"]; deep = {(q[0], q[1] + k, q[2]) for p in M["snow"] for q in p for k in (0, 1)}
    def get(x, y, z):
        if d[0] == x and d[1] <= y <= d[4] and d[2] <= z <= d[5]: return "minecraft:air"                      # the lever was pulled
        if (x, z) == (iron[0], iron[2]) and iron[1] <= y <= iron[1] + 1: return "minecraft:air"                # after the victory
        if (abs(x - cx) <= 1 and abs(z - cz) <= 1 and y in (257, 265, 273)) or (x, y, z) in deep: return "minecraft:oak_fence"        # the plate, the rotten floor, the deep snow: the bot goes round
        return w.get(x, y, z)
    def ft(p):
        c = [s for s, _ in WC.surfaces(get, p[0], p[1], int(p[2]) - 2, int(p[2]) + 2)]
        if not c: raise SystemExit("no place to stand at %s" % (p,))
        return min(c, key=lambda s: abs(s - p[2]))
    q = []
    for a, e in zip(stops, stops[1:]):
        s = H.path(get, (a[0], a[1], ft(a)), (e[0], e[1], ft(e)), b, False); q += s if not q else s[1:]
    return q


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); M = json.load(open(os.path.join(ROOT, "server/build/r2/thorns.json"), encoding="utf-8"))
    for n, (b, st) in ways(M).items():
        q = walk(b, st, M)
        for nm, p in ((n, q), (n + "_b", q[::-1])):
            s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=[list(c) for c in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
        print(n, len(q), "cells, steps of a block:", sum(abs(a[2] - c[2]) > 0.6 for a, c in zip(q, q[1:])))
