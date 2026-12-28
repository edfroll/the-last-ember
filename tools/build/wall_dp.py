#!/usr/bin/env python3
"""T-056: the datapack part of the Gates of the Wall"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); DP = os.path.join(ROOT, "datapack/data/last_ember")


def data(M):
    """our lines of the shared data files"""
    from r1 import replace_lines
    from chalice_dp import in_place
    import wall_plan as P
    g = os.path.join(ROOT, "gates/gates.txt"); x1, z1, x2, z2 = P.TOWER
    replace_lines(g, ["border north_wall"], ["border north_wall   z %d  -1500 1500  gap=%d..%d:wall_gates      # T-056: the passage through the tower of the Gates of the Wall; over the tower and under the gap the step of the place shuts the plane" % (P.AXIS, *P.GX)])
    in_place(g, lambda l: l.startswith("gate wall_gates"), ['gate wall_gates    r3    chapter=2 at=%d,%d,%d closed=last_ember:gates/wall_gates_closed open=last_ember:gates/wall_gates_open hold=%d,%d,%d,%d text="Далеко на севере открылись ворота."' % (*P.AT, x1 + 1, z1 + 1, x2 - 1, P.GRILLE)])
    in_place(os.path.join(ROOT, "zones/zones.txt"), lambda l: re.match(r"wall_lift\s", l), ["%-12s overworld box  %d 70 %d  %d 232 %d  no_blink,no_chorus   # T-056: the shaft of the cage and the tower over it" % ("wall_lift", x1, z1 - 2, x2, -849)], end=True)


def run(M): data(M)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); run(json.load(open(os.path.join(ROOT, "server/build/r3/wall.json"), encoding="utf-8")))
