#!/usr/bin/env python3
"""T-056: the Gates of the Wall in the saved world (run by tools/build/wall_step.sh after the blocks; server stopped): only the listed blocks changed; the ways without jumps
in every state of the cage and the gate; the plane of the border shut over the tower and under the gap; nobody steps into the empty shaft; nothing hangs; the light on the
frozen shapes 9..10 and never over 10 on ice; the shapes, the grooves, the flights as HQ counted them; the descent keeps away from its neighbours.

  python3 tools/build/wall_check.py [--model]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wall_plan as P, wall_routes as R, wall_build as B, walkcheck as WC
from post_check import hang, loose, ice
from post_build import bare, power
from post_routes import nav, path
from passes_nav import Report, written


def main():
    rep = Report("wall"); M = json.load(open(os.path.join(P.OUT, "wall.json"), encoding="utf-8")); bx = P.BOX
    if "--model" in sys.argv: b, M = B.build(); get = lambda x, y, z: b.now(x, y, z) if (x, y, z) in b.v or b.S.inside(x, y, z) else P.AIR if y > 78 else "minecraft:stone"; Q = b.v
    else:
        from worldblocks import World
        get = World(*R.BOX).get; Q = written(rep, "wall", ["wall"], get, P.OUT)
    for k, (kind, st) in R.ways(M).items():
        try: rep(True, "way %s (%s): %d places, there and back without jumps" % (k, kind, len(path(nav(R.getter(get, kind), R.BOX, 70, 232), st))))
        except SystemExit as e: rep(False, "way %s (%s): %s" % (k, kind, e))
    full = lambda s: bare(s) == "barrier" or WC.kind(s or P.AIR) == "solid" and "_slab" not in s and "_stairs" not in s and "bars" not in s; x1, z1, x2, z2 = P.TOWER; gx, gy = P.GX, P.GY
    h = [(x, y) for x in range(x1 - 3, x2 + 4) for y in range(-64, 320) if not full(get(x, y, P.AXIS)) and not (x < x1 or x > x2)]; rep(not h, "the plane z %d of the tower is shut from -64 to 319, the gate shut (%d holes %s)" % (P.AXIS, len(h), h[:4]))
    op = B.gate_states()[1]; h = {(x, y) for x in range(x1, x2 + 1) for y in range(-64, 320) if not full(op.get((x, y, P.AXIS)) or get(x, y, P.AXIS))}; rep(h == {(x, y) for x in range(gx[0], gx[1] + 1) for y in range(gy[0], gy[1] + 1)}, "with the gate open its only hole is the passage: %d cells" % len(h))
    # nobody gets into the shaft at a station without the cage: a reach with jumps and falls from both sides
    px1, pz1, px2, pz2 = P.PIT; pit = lambda n: px1 <= n[0] <= px2 and pz1 <= n[1] <= pz2
    N = nav(R.getter(get, "shut"), R.BOX, 70, 235); s = N.reach([N.near(-560, 216, -857)], 1.3, 200, stop=lambda n: abs(n[0] + 560) > 60); rep(not any(pit(n) for n in s) and len(s) > 100, "the cage below: from the upper station no step into the shaft (%d places)" % len(s))
    s2 = nav(R.getter(get, "up"), R.BOX, 70, 235); s2 = {n for n in s2.reach([s2.near(-560, 79, -845)], 1.3, 200, stop=lambda n: abs(n[0] + 560) > 30)}; rep(not any(pit(n) for n in s2), "the cage above: from the yard no step under it (%d places)" % len(s2))
    rep(not any(n[1] <= P.AXIS and abs(n[0] + 560) < 40 for n in s), "with the gate shut nobody gets over the axis from the south (%d places)" % len(s))
    b_ = hang(get, set(Q), 60); rep(not b_, "nothing hangs (%d %s)" % (len(b_), b_[:6])); b_ = loose(get, set(Q)); rep(not b_, "gravel lies on something (%d %s)" % (len(b_), b_[:6]))
    src = {q: power(s) for q, s in Q.items() if power(s)}; I = ice(get, src); rep(not I or I[0][0] <= 10, "no ice with light over 10 (the most %s)" % (I[:1],)); I = {c: v for v, c in I}
    sh = [m for m in M["shapes"] if m[3] == "shaft"]; got = [max([I.get((m[0] + (0 if side in "ns" else 0), m[1] + v, m[2]), 0) for v in (-2, -1, 0, 1)]) for m, side in zip(sh, "wnes")]; rep(all(9 <= v <= 10 for v in got), "the light on the ice of the four shapes of the shaft: %s (9..10)" % got)
    n = {"shaft": 0, "south": 0, "north": 0}; cut = []
    for m, f in zip(M["shapes"], M["figs"]):                                   # by the blocks: a whole man of concrete in its cells
        k = sum(bare(get(*q)) in ("black_concrete", "gray_concrete") for q in f); n[m[3]] += k == len(f); cut += [(m, k, len(f))] * (k != len(f))
    rep(list(n.values()) == [4, 9, 3] and len(M["figs"]) == 16 and not cut, "frozen shapes whole in the blocks: %d in the shaft, %d in the south, %d in the north %s" % (*n.values(), cut or "")); rep(all(86 <= m[1] <= 125 for m in M["shapes"] if m[3] != "shaft"), "their middles between 86 and 125")
    c = M["claws"]; rep(len(c) == 7 and all(a[2] < P.CUT[0] - 12 or a[0] > P.CUT[2] + 12 for a in c) and all(a[2] < -574 - 12 or a[0] > -574 + 12 or a[1] > 95 for a in c), "grooves of claws: %d places, 12 from the descent and the door" % len(c))
    low = [q for q, s in Q.items() if bare(s) == "ice" and q[2] >= -852 and -626 <= q[0] <= -494 and q[1] <= 100]; rep(not low, "no ice in the outer layer of the Wall over the Post up to y 100 (%d)" % len(low))
    t = [bare(get(P.LX[1], y, P.LZ)) for y in range(79, 96)]; rep(all(k == "ladder" for k in t), "the last flight is whole in a new world")
    # the lattices of the landings are no ladder: without the rungs nobody gets off a landing upwards, and from the foot nobody passes the torn flight
    rx1, rz1, rx2, rz2 = P.RAIL; near = lambda n: rx1 - 1 <= n[0] <= rx2 + 1 and rz1 - 1 <= n[1] <= rz2; bare_ = lambda x, y, z: P.AIR if bare(get(x, y, z) or P.AIR) == "ladder" and z == P.LZ else get(x, y, z); N = nav(bare_, R.BOX, 70, 235); top = []
    for a, c in zip(P.FEET, P.FEET[1:8]): top.append(max(n[2] - c for n in N.reach([N.near(P.PLAT[0] + 2, c, P.LZ - 1)], 1.3, 200, stop=lambda n: not near(n)) if near(n)))
    rep(max(top) <= 1.6, "the lattices are no way up: the highest place over each landing without its ladder: %s" % top)
    ts = B.torn_states()[1]; N = nav(lambda x, y, z: ts.get((x, y, z)) or get(x, y, z), R.BOX, 70, 235); s = [n[2] for n in N.reach([N.near(P.LX[1], 79, P.LZ - 3)], 1.3, 200, stop=lambda n: abs(n[0] + 557) > 12 or n[1] < P.LZ - 14) if near(n)]; rep(max(s) < P.TORN_Y - 1, "the last flight torn: from the foot the highest place under the descent is %.1f" % max(s))
    rep.end()


if __name__ == "__main__": main()
