#!/usr/bin/env python3
"""T-050: walk-bot routes of the three trails of R2 over the blocks of the saved world (A*, walkcheck rules, no jumps, only steps that work both
ways) -> server/build/walk/hn_*.json, each with its _b back: hn_ghoul (the end of the road of T-041 -> its five clues -> the end of the northern
pier -> the quay -> the southern pier), hn_cent (bonfire 14 -> its four clues -> the lair), hn_maiden (the dry stairs, the grate open -> bonfire
15 -> her four clues -> the circle). The props are displays: nothing of them is in the way."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harbor_routes as HR, hollow_oak_plan as H, walkcheck as WC
from eyrie_routes import simplify
from hunt_plan import GHOUL, CENT, MAIDEN
OUT = HR.OUT; os.makedirs(OUT, exist_ok=True)


def save(n, q):
    for nm, p in ((n, q), (n + "_b", q[::-1])):
        s = simplify(p); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=[list(c) for c in s[1:]]), open(os.path.join(OUT, nm + ".json"), "w"))
    print(n, len(q), "cells")


def main():
    cl = lambda c: [(x, z, float(y)) for x, y, z in c["clues"]]; g = cl(GHOUL)
    _, go = HR.getter(); p, p2 = GHOUL["pier"], GHOUL["pier2"]
    save("hn_ghoul", HR.walk(go, [(-1199, 160, 74.0)] + g + [(p[0] + 1, p[1] + 1, 64.0), g[2], (p2[0] + 1, p2[1] + 1, 64.0)]))
    import black_water_routes as B                                                    # (its own four routes are written again as well)
    def way(stops):
        q = []
        for a, c in zip(stops, stops[1:]):
            f = [min((s for s, _ in WC.surfaces(B.get, k[0], k[1], int(k[2]) - 2, int(k[2]) + 2)), key=lambda s: abs(s - k[2])) for k in (a, c)]
            s = H.path(B.get, (a[0], a[1], f[0]), (c[0], c[1], f[1]), B.b); q += s if not q else s[1:]
        return q
    lair = CENT["lair"]; save("hn_cent", way([(-845, -186, 73.0)] + cl(CENT) + [(lair[0], lair[2], float(lair[1]))]))
    ci = MAIDEN["circle"]; t = B.t2; m = cl(MAIDEN); save("hn_maiden", way([(t[0], t[1], 84.0), tuple(B.M["door2"]["mouth"][k] for k in (0, 2, 1)), (-930, -190, 53.0), m[0], m[1], (-930, -190, 53.0), m[2], (math.floor(ci[0]), math.floor(ci[2]), 53.0), m[3]]))


if __name__ == "__main__": main()
