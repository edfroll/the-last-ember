#!/usr/bin/env python3
"""T-038: walk-bot routes of the Hollow Oak -> server/build/walk/j_*.json (tools/walkbot.py), searched over the blocks of the saved
world (A* of tools/build/hollow_oak_plan.py: walkcheck rules, a jump = a full block up):
  j_way / j_way_b   the trail cell of R -> 6 nearest to the oak -> past every pendant of the way -> the outer trodden cell of the way in
                    (natural ground, jumps allowed: --jump) and its own way back
  j_in / j_out      the outer trodden cell -> the slot -> the cell before the counter -> the stair -> the nest, and back (no jumps)
  python3 tools/build/hollow_oak_routes.py"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hollow_oak_plan as P
import worldblocks

ROOT = P.ROOT; OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True)
M = json.load(open(os.path.join(P.OUT, "hollow_oak.json")))
cx, cz = M["axis"]; L = M["L"]


def simplify(pts):
    if len(pts) < 3: return pts
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        if (round(b[0] - a[0], 3), round(b[1] - a[1], 3)) != (round(c[0] - b[0], 3), round(c[1] - b[1], 3)) or abs((b[2] - a[2]) - (c[2] - b[2])) > 0.01: out.append(b)
    out.append(pts[-1]); return out


def jumps(seg):
    return sum(1 for a, b in zip(seg, seg[1:]) if b[2] - a[2] > 0.51)


bx = P.box()
Wd = worldblocks.World(bx[0], bx[1], bx[2], bx[3], L - 30, M["top"] + 6)
go = P.no_water(Wd)
tc = M["trail_cell"]; t1 = M["threshold"][1]
a = (tc[0], tc[1], P.feet(go, tc[0], tc[1], L - 30, L + 30))
goal = (t1[0], t1[2], float(t1[1]))
stops = [tuple(p["way"]) for p in M["pendants"] if not p.get("bough_of_oak") and not p.get("entry")]
routes = {}
seg = [list(a[:2]) + [a[2]]]; cur = a
for (x, z) in stops + [goal[:2]]:
    f = P.feet(go, x, z, L - 30, L + 30, near=cur[2]) if (x, z) != goal[:2] else goal[2]
    part = P.path(go, cur, (x, z, f), bx, jumps=True)
    seg += [[q[0], q[1], q[2]] for q in part[1:]]; cur = (x, z, f)
routes["j_way"] = seg
back = P.path(go, goal, a, bx, jumps=True)
routes["j_way_b"] = [[q[0], q[1], q[2]] for q in back]
f = (cx, cz, float(L + 1)); n = (M["nest"][0], M["nest"][2], float(M["nest"][1]))
box = tuple(M["rect"])
p1 = P.path(go, goal, f, box); p2 = P.path(go, f, n, box)
routes["j_in"] = [[q[0], q[1], q[2]] for q in p1] + [[q[0], q[1], q[2]] for q in p2[1:]]
p1 = P.path(go, n, f, box); p2 = P.path(go, f, goal, box)
routes["j_out"] = [[q[0], q[1], q[2]] for q in p1] + [[q[0], q[1], q[2]] for q in p2[1:]]
for f_ in os.listdir(OUT):
    if f_.startswith("j_") and f_.endswith(".json"): os.remove(os.path.join(OUT, f_))
for nm, p in routes.items():
    s = simplify(p); st = s[0]
    json.dump(dict(start=[st[0], st[2], st[1]], points=[list(q) for q in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
    print(nm, len(p), "cells, %d full-block steps up (jumps)" % jumps(p))
