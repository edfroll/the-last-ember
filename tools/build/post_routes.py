#!/usr/bin/env python3
"""T-056: the walk-bot routes of the Black Post over the blocks of the saved world (passes_nav: no jumps, every step works both ways) -> server/build/walk/po_*.json,
each with its _b back: po_road (the edge of the box of the Watch gate -> the gate of the Post -> bonfire 23), po_yard (every house and the ground between them),
po_keep (the keep, every floor, up to its roof), po_wall (up to the walk of the fortress, along all three sides, down in the east). post_check.py uses ways()."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_plan as P
from passes_nav import Nav, N4
WALK = os.path.join(P.ROOT, "server/build/walk"); F = P.G + 1


def nav(get, box=None, y1=60, y2=135):
    """the places to stand: banners and open doors let through; the bonfire with its circle and the stela, built by the datapack, is not in the list of the step: kept out"""
    hx, _, hz = P.FIRE; b = box or P.BOX
    def g(x, y, z):
        s = get(x, y, z)
        if s and ("banner" in s or "_door[" in s and "open=true" in s or "trapdoor" in s and "open=true" in s): return P.AIR
        return s
    N = Nav(g, b[:4], y1, y2); N.shut = {(x, z) for x in range(hx - 4, hx + 5) for z in range(hz - 4, hz + 5) if math.hypot(x - hx, z - hz) <= 3.9}; return N


def ways(M):
    fl = lambda p, y=None: (math.floor(p[0]), y or p[1], math.floor(p[2])); r = M["road"]; m = lambda k: fl(M[k]); sh = M["shop"]; gate = (-605, F, -778); start = (-605, F, -789)
    pad = (P.PAD[0] + 1, F, P.PAD[3] - 1); L = P.FLOORS
    return {"po_road": [(r[0][0], r[0][2], r[0][1]), *[(x, y, z) for x, z, y in (r[len(r) // 3], r[2 * len(r) // 3])], gate, start, pad],
            "po_yard": [start, pad, (-575, F, -806), (-558, F, -806), fl(sh["door"]), fl(sh["front"]), fl(sh["door"]), (-548, F, -812), m("barrack"), (-509, F, -814), m("barrack"), m("forge"), (-510, F, -836), m("forge"), m("infirm"), (-528, F, -843), m("infirm"), m("chapel"),
                        (-544, F, -844), m("chapel"), (-560, F, -838), (-609, F, -831), start],
            "po_keep": [start, (-579, F, -831), (-581, F, -839), *[(-577, y + 1, -839 if i % 2 else -843) for i, y in enumerate(L[1:-1])], fl(M["keep_top"])],
            "po_wall": [start, (-601, F, -785), (-589, P.WY + 1, -782), (-617, P.WY + 1, -783), (-618, P.WY + 1, -815), (-618, P.WY + 1, -846), (-618, P.WY + 1, -815), (-589, P.WY + 1, -781), (-540, P.WY + 1, -782), (-502, P.WY + 1, -783), (-502, P.WY + 1, -815), (-502, P.WY + 1, -846), (-502, P.WY + 1, -815), (-508, P.WY + 1, -782), (-520, F, -785)]}


def path(N, stops):
    """the places from stop to stop; not close to walls and edges where there is a choice"""
    q = []; cost = lambda n: 0.4 * sum(not any(abs(t - n[2]) < 1.01 for t in N.at(n[0] + i, n[1] + j)) for i, j in N4)
    for a, b in zip(stops, stops[1:]): r = N.route(N.near(*a), N.near(*b), getattr(N, "shut", ()), cost=cost); q += r if not q else r[1:]
    return q


def save(N, name, stops):
    from passes_routes import points
    for nm, st in ((name, stops), (name + "_b", stops[::-1])):
        q = path(N, st); s = points(N, q); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=s[1:]), open(os.path.join(WALK, nm + ".json"), "w"))
    print(name, len(q), "places")


if __name__ == "__main__":
    from worldblocks import World
    os.makedirs(WALK, exist_ok=True); M = json.load(open(os.path.join(P.OUT, "post.json"), encoding="utf-8")); N = nav(World(*P.BOX[:4], 55, 140).get)
    for k, st in ways(M).items(): save(N, k, st)
