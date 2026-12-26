#!/usr/bin/env python3
"""T-052: walk-bot routes of the traps and the lairs on the roads of Р2 over the blocks of the saved world (passes_nav.Nav: no jumps, every step
works both ways) -> server/build/walk/ws_*.json, each with its _b back (wayside_check.py uses ways()):
  ws_lair_f, ws_lair_h   under the pit -> the two notes -> the cell before the chest -> the way out -> the ground beyond
  ws_edge_f, ws_edge_h   the road 14 cells before the pit -> 14 after it by the edge of the pit
  ws_edge_glint          past the niche; ws_edge_wolf by the free lane; ws_lane_camp<1..3> past the camp by each of the three lanes
  ws_wolf_out            from the bottom of the wolf pit out by the burrow; ws_barrel the road -> the bench with the barrel off the plate"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wayside_plan as P
from passes_nav import Nav
from worldblocks import World
OUT = os.path.join(P.ROOT, "server/build/walk"); SOFT = ("litter", "dry_grass", "berry_bush", "short_grass", "tall_grass", "fern", "coral", "flower", "dandelion", "poppy", "bush")
DIRS = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}


def nav(k, W=None):
    b = P.boxes()["wayside_" + k]; w = W or World(*b); get = lambda x, y, z: None if any(s in (w.get(x, y, z) or "") for s in SOFT) else w.get(x, y, z)
    return Nav(get, b[:4], b[4] + 1, b[5] - 30)
def around(cells, r=1): return {(c[0] + i, c[1] + j) for c in cells for i in range(-r, r + 1) for j in range(-r, r + 1)}


def ways(M):
    """name: (the point, the stops (x, z, feet), the cells never entered)"""
    T = P.trails(); out = {}
    def along(k, n, off=0):
        t = T[P.spots()[k]["trail"]]; i = P.spots()[k]["i"]; a, b = i - n, i + n; return [(*t["cells"][j], t["feet"][j]) for j in (a, b)]
    for k in P.LAIRS:
        m = M[k]; f = m["floor"] + 1; d = DIRS[m["chest_face"]]; e = m["exit"]["beyond"]; c = lambda q: (math.floor(q[0]), math.floor(q[2]), q[1])
        out["ws_lair_" + k] = (k, [(*m["centre"], f), c(m["notes"][0]), c(m["notes"][1]), (m["chest"][0] + d[0], m["chest"][2] + d[1], f), (m["exit"]["start"][0], m["exit"]["start"][2], f), (e[0], e[2], e[1] + 1)], set())
        out["ws_edge_" + k] = (k, along(k, 14), around(m["hole"], 1))
    out["ws_edge_glint"] = ("glint", along("glint", 8), set()); m = M["wolf"]; fr = m["free"]
    out["ws_edge_wolf"] = ("wolf", [along("wolf", 12)[0], (*fr[2], m["s"] + 1), (*fr[-3], m["s"] + 1), along("wolf", 12)[1]], {tuple(q) for q in m["hole"]})
    o = m["steps"][-2]; out["ws_wolf_out"] = ("wolf", [(m["mid"][0], m["mid"][1], m["bottom"] + 1), tuple(o[:3])], set()); m = M["camp"]; n = m["n"]; c = m["cell"]; a, b = along("camp", 11)
    pl = around([(m["plate"][0], m["plate"][2])], 0); out["ws_barrel"] = ("camp", [a, (*m["back"], m["s"] + 1)], around(pl))
    road = [(x, z) for x in range(c[0] - 14, c[0] + 15) for z in range(c[1] - 14, c[1] + 15) if P.road(x, z)]; near = [q for q in road if abs((q[0] - c[0]) * n[1] - (q[1] - c[1]) * n[0]) < 2.5]; off = lambda q: (q[0] - c[0]) * n[0] + (q[1] - c[1]) * n[1]; lo, hi = min(map(off, near)), max(map(off, near))
    for i in range(3):                                                    # 1 the far lane .. 3 the one by the camp
        t = lo + (hi - lo) * (0.17 + 0.33 * i); q = min(near, key=lambda q: (abs(off(q) - t), abs((q[0] - c[0]) * n[1] - (q[1] - c[1]) * n[0]))); out["ws_lane_camp%d" % (i + 1)] = ("camp", [a, (*q, P.gh(*q) + 1), b], pl)
    return out


def walk(N, stops, avoid):
    q = [N.near(s[0], s[2], s[1]) for s in stops]; out = []
    for a, b in zip(q, q[1:]): r = N.route(a, b, avoid, lambda n: 0.4 * sum((n[0] + i, n[1] + j) in avoid for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))); out += r if not out else r[1:]
    return out


def simplify(p):
    """the turns, the steps, every second cell of a straight"""
    out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        if abs(b[0] - out[-1][0]) + abs(b[1] - out[-1][1]) >= 2 or (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]) or abs((b[2] - a[2]) - (c[2] - b[2])) > 0.01: out.append(b)
    return [[q[0] + 0.5, q[1] + 0.5, float(q[2])] for q in out + [p[-1]]]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); M = json.load(open(os.path.join(P.OUT, "wayside.json"), encoding="utf-8")); NV = {}
    for n, (k, st, av) in ways(M).items():
        NV[k] = NV.get(k) or nav(k); q = walk(NV[k], st, av)
        for name, p in ((n, q), (n + "_b", q[::-1])): s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=s[1:]), open(os.path.join(OUT, name + ".json"), "w"))
        print(n, len(q), "cells")
