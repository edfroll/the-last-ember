#!/usr/bin/env python3
"""T-056: the walk-bot routes of the Gates of the Wall over the blocks of the saved world (passes_nav: no jumps, both ways, ladders) -> server/build/walk/wl_*.json, each
with its _b back: wl_yard (the yard of the Post -> into the cage below), wl_low (the crest with the cage below: the southern door -> round the shaft -> the grille),
wl_high (the cage above -> the southern balcony -> the grille), wl_down (the OPEN gate: the grille -> the northern door -> the crest -> the descent, the last flight
whole -> bonfire 24), wl_t1..4 (the four other towers from the crest). wall_check.py uses ways()."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wall_plan as P
from post_routes import nav, path, save, WALK
BOX = (P.BOX[0], P.BOX[1], P.BOX[2], -834)


def states(kind):
    """{cell: block} laid over the saved world (the cage below, the gate shut): `up` the cage above, its grille open; `open` the gate open; `low` the lower grille open"""
    import wall_build as B
    x0, z0 = P.PIT[0], P.PIT[1]; C = B.cage(); st = {}
    if kind == "up":
        for (i, j, k), s in C.items(): st[(x0 + i, P.LOW + j, z0 + k)] = P.AIR; st[(x0 + i, P.HIGH + j, z0 + k)] = s
        a = P.GR_HIGH
    if kind == "low": a = P.GR_LOW
    if kind in ("up", "low"):
        for x in range(a[0], a[3] + 1):
            for y in range(a[1], a[4] + 1): st[(x, y, a[2])] = P.AIR
    if kind == "open": st = B.gate_states()[1]
    return st


def ways(M):
    """name -> (state of the place, stops)"""
    H = P.CREST + 1; g = (-560, H, P.GRILLE + 1 + 1)
    W = {"wl_yard": ("low", [(-560, 79, -840), (-560, 79, -856), (-560, 79, -863)]), "wl_low": ("shut", [(-560, H, -857), (-565, H, -863), g, (-555, H, -863), (-560, H, -857), (-560, H, -849)]),
         "wl_high": ("up", [(-560, H, -863), (-560, H, -858), (-560, H, -849), (-560, H, -858), (-565, H, -865), g]),
         "wl_down": ("open", [g, (-560, H, -878), (-570, H, -884), *[(P.LX[(i + 1) % 2], y, P.LZ - 1) for i, y in enumerate(P.FEET[1:])], (-560, 79, -899)])}
    for i, t in enumerate(M["towers"]):
        d, k = t["door"], t["deck"]; W["wl_t%d" % (i + 1)] = ("shut", [(int(d[0] // 1) - 12, H, -875), (int(d[0] // 1), H, -876), (int(k[0] // 1), k[1], int(k[2] // 1))])
    return W


def getter(get, kind):
    st = states(kind); return lambda x, y, z: st.get((x, y, z)) or get(x, y, z)


if __name__ == "__main__":
    from worldblocks import World
    os.makedirs(WALK, exist_ok=True); M = json.load(open(os.path.join(P.OUT, "wall.json"), encoding="utf-8")); get = World(*BOX).get
    for k, (kind, st) in ways(M).items(): save(nav(getter(get, kind), BOX, 70, 232), k, st)
