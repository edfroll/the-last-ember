#!/usr/bin/env python3
"""T-049: the Sea Cave of the Ebb (Р2) on the frame of T-041 (ground.npz): every number of the place. Read by tide_build.py (the blocks),
tide_dp.py (the datapack), tide_check.py, ebb_routes.py. The sea is at y 62 (its top block), `feet` = the first free level.

  python3 tools/build/tide_plan.py [--check]   the stop conditions of HQ"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ebb_plan as E
from ebb_plan import AIR, OUT, ROOT, SEA, WATER, gh, wet
from castle_build import vnoise3
BOX = (-1252, -170, -1199, -131, 50, 100)                              # x1 z1 x2 z2 y1 y2: the snapshot (the same numbers in tide_step.sh)
HALL = (-1233, -159, -1210, -142); TOP = 69                             # the hall; no air over TOP
CHAN = (-1238, -151, -1234, -149); BED = 59; VAULT = 64                 # the channel from the sea: water 60..62, one block of air, the rock of the vault
SLITS = ((-1238, -166, -1235, -164), (-1238, -137, -1235, -135))        # under the two side ledges: blind niches full of water, as wide, high and dark as the mouth (HQ, before the merge)
BASIN = (-1233, -154, -1227, -147)
BRIDGE = (-1226, -1225); GATE_Z = (-151, -149)                          # the wall between the basin and the low floor, under planks; the wooden gate in it
LOW = (-1224, -154, -1215, -147); LF = 60                               # the low floor: feet 61
WALK = 62                                                               # the block of the walkways: feet 63
NORTH, SOUTH = (-157, -155), (-146, -144); EAST = (-1214, -1210)        # the walkways round the basin and the low floor
GAL = (-1211, -157, -1210, -143); GF = 66                               # the gallery at the eastern wall: feet 67
STAIR = (-1215, -144, -1212, -143)                                      # its one stair: four steps to the east, two wide
EXITS = [("n", (-1223, -1222), -154, -155), ("s", (-1217, -1216), -147, -146)]      # the two ways out of the low floor: x, z of the lower and of the upper step
NICHE = (-1209, -151); CHEST = (-1209, 67, -151); LOCK = (-1209, 68, -151); FRAME = (-1209, 69, -151)
TABLE = (-1212, 63, -152); NOTE = TABLE; FIRE = (-1221, 63, -158); LAMPS = [(-1226, 65, -155), (-1211, 68, -146)]
WIDOW = (-1213.5, 63, -150.5, -90); HAT = (-1209.4, 67, -153.5, 90)
MEN = [("fire", -1219.5, 63, -157.5, 140.0), ("post", -1230.5, 63, -144.5, 150.0)]      # the two hook men with her
BOATS = [(-1230.5, 62.6, -153.2, 90), (-1230.5, 62.6, -146.8, 90)]
HOOK = (-1237, -150)                                                    # the stone hook on the edge right over the channel: its middle, the relief to the sea
ZONE = (-1240, 58, -160, -1208, 70, -141); CLEAR = 4                    # hollows and lava within CLEAR of the hall are filled


def boxes(): return {"tide": BOX}
def inn(r, x, z): return r[0] <= x <= r[2] and r[1] <= z <= r[3]


def walkway(x, z):
    """a cell of the planks (feet 63)"""
    if BASIN[0] <= x <= EAST[1] and (NORTH[0] <= z <= NORTH[1] or SOUTH[0] <= z <= SOUTH[1]): return True
    return HALL[1] <= z <= HALL[3] and NORTH[0] <= z <= SOUTH[1] and (BRIDGE[0] <= x <= BRIDGE[1] or EAST[0] <= x <= EAST[1])


def ceiling(x, z):
    """the last air over a cell of the hall: a rough vault, lower at the walls; None = rock from the floor up"""
    if not inn(HALL, x, z): return None
    rim = min(x - HALL[0], HALL[2] - x, z - HALL[1], HALL[3] - z); s = STAIR
    if not (walkway(x, z) or inn(BASIN, x, z) or inn(LOW, x, z) or inn(GAL, x, z) or inn(s, x, z)):      # the strips behind the walkways: recesses in the rock
        deep = 1 if z < NORTH[0] else -1; near = z in (NORTH[0] - 1, SOUTH[1] + 1); v = vnoise3(x, 3, z, 4.0, 4950)
        if (x, z) in ((FIRE[0], FIRE[2]), (FIRE[0] - 1, FIRE[2]), (FIRE[0] + 1, FIRE[2]), (FIRE[0], FIRE[2] - 1)): return 67
        return (65 + (v > 0.55)) if v > (0.36 if near else 0.56) else None
    if inn(GAL, x, z) or inn(s, x, z) or x >= STAIR[0] - 1 and inn((STAIR[0] - 1, STAIR[1], GAL[2], STAIR[3]), x, z): return TOP
    n = vnoise3(x, 9, z, 6.0, 4951); return max(66, min(TOP, 66 + round(min(rim, 4) * 0.8 + (n - 0.5) * 2.2)))


def rays():
    """the stone hook from the sea: how many of its five levels are seen from an eye in a boat at x -1260 and x -1290, by the heights"""
    x0, z0 = HOOK; g = max(gh(x, z0 + k) for x in (x0, x0 + 1) for k in range(-2, 3)); out = {}
    for xe in (-1260, -1290):
        n = 0
        for y in range(g + 2, g + 7):
            a, b = (xe + 0.5, 63.8), (x0 + 0.05, y + 0.5); n += all(gh(x, z0) + 1 <= a[1] + (b[1] - a[1]) * (x + 0.5 - a[0]) / (b[0] - a[0]) for x in range(xe + 1, x0))
        out[xe] = n
    return g, out


def checks(show=True):
    bad = []; T = []; h = [gh(x, z) for x in range(HALL[0], HALL[2] + 1) for z in range(HALL[1], HALL[3] + 1)]
    r = min(gh(x, z) - (ceiling(x, z) or SEA) for x in range(HALL[0], HALL[2] + 1) for z in range(HALL[1], HALL[3] + 1)); T.append("the ground over the hall %d..%d, rock over its air at least %d (>= 5)" % (min(h), max(h), r))
    if r < 5: bad.append("rock over the hall")
    T.append("over the channel: the ground %s, the bottom of the sea before it %s" % ([gh(x, -150) for x in range(-1240, -1233)], [gh(x, -150) for x in range(-1246, -1238)]))
    if any(not wet(x, -150) for x in range(-1246, -1238)): bad.append("the sea before the channel")
    g, v = rays(); T.append("the stone hook on y %d: from x -1260 %d of 5 levels (>= 4), from x -1290 %d (5)" % (g, v[-1260], v[-1290]))
    if v[-1260] < 4 or v[-1290] < 5: bad.append("the hook")
    zb, zn = E.neighbours((HALL[0] - 5, HALL[1], HALL[2], HALL[3])); T.append("the nearest bonfire %s %d, the nearest zone %s %d (>= 40)" % (zb[1], zb[0], zn[1], zn[0]))
    if min(zb[0], zn[0]) < 40: bad.append("a neighbour")
    if show: print("\n".join("  " + t for t in T))
    if bad: raise SystemExit("STOP (HQ): " + ", ".join(bad))


if __name__ == "__main__": checks()
