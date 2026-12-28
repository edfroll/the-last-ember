#!/usr/bin/env python3
"""T-056: the Gates of the Wall (Р3): every number of the shaft with its cage, the tower over it, the crest, the northern descent, the frozen shapes and the
grooves of claws. Read by wall_build.py (the blocks), wall_dp.py (datapack), wall_check.py, wall_routes.py. y of a floor = its block; feet = floor + 1.

  python3 tools/build/wall_plan.py [--check]     the stop conditions of HQ and docs/reports/T-056/wall_plan.png (the section along x -560)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_plan as PP
from post_plan import AIR, OUT, ROOT
BOX = (-652, -912, 102, -850, 60, 235)                             # x1 z1 x2 z2 y1 y2 of the first scan (the balcony, z -849..-847, hangs over the yard of the Post)
AXIS = -870                                                        # the border north_wall
CREST = 215                                                        # the block under the snow of the crest; feet 216
SOUTH, NORTH = -850, -889                                          # the outer layers of the Wall
# ------------------------------------------------------------------ the shaft and the cage
SX, SZ = (-563, -557), (-866, -860)                                # 7 x 7 of air, south of the axis
PIT = (-562, -865, -558, -861)                                     # 5 x 5: the cage; round it a ring of floor at both stations
LOW, HIGH = 78, 215                                                # the floor of the cage at the stations: 137 up
CORR = (-562, -859, -558, -850, 79, 83)                            # the way in from the yard
GR_LOW = (-562, 79, -859, -558, 83, -859); GR_HIGH = (-561, 216, -860, -559, 218, -860)             # the grilles of the stations
SHAPES = ((118, "west", 0), (141, "north", 1), (165, "east", 2), (190, "south", 0))                 # the frozen ones in the shaft: y of the middle, the wall, the pose
# ------------------------------------------------------------------ the tower
TOWER = (-566, -875, -554, -855); TOP = 229                        # 13 x 21, 14 over the crest
GX, GY = (-563, -557), (216, 220); GRILLE = -871                   # the gate in the wall on the axis (z -871, -870): bars, behind them barrier
AT = (GX[0], GY[0], GRILLE)                                        # the corner of its templates: the one at= of gates.txt
DOOR = (-561, -559)                                                # x of both doors
TITLE = (-564, 216, -881, -556, 220, -876)                         # 4.4: the box of the first step beyond
VIEW = (-572, -548)                                                # the northern parapet lies low here: a fence instead of the wall of 3
BALCONY = (-563, -849, -557, -847)                                 # the southern one: from the crest itself the Post is not seen, its foot lies under the parapet
TOWERS = (-410, -260, -110, 40); TWZ = (-885, -877); DECK = 227    # the four others: 9 x 9, feet 228 on the deck
RAMP_X = (-650, 100); RAMP_Z = (-871, -869)
# ------------------------------------------------------------------ the descent
FEET = (216, 198, 181, 164, 147, 130, 113, 96, 79); LX = (-559, -555); LZ = -890                      # the ladders by turns at both x
PLAT = (-559, -892, -555, -890); RAIL = (-560, -893, -554, -890)   # 5 x 3 to stand on; the fence round it: 4 from the face
LATTICE = 9                                # HQ: the lattice of fences over a landing: 9 high along its outer edge; the side next to the ladder that comes down to it is latticed for the whole flight
CUT = (-561, -894, -553, -890); TORN_Y = 83                        # the scree goes down to the pad of bonfire 24; the torn flight ends 4 over it
# ------------------------------------------------------------------ the Wall
S_SHAPES = tuple(zip((-640, -480, -400, -320, -240, -160, -80, 0, 80), (108, 104, 112, 106, 115, 109, 104, 113, 107), (0, 1, 3, 2, 0, 3, 1, 2, 0)))          # x, middle y, pose (3 = an arm raised)
N_SHAPES = ((-571, 108, 1), (-546, 118, 2), (-541, 103, 0))
CLAWS = ((-640, 186, 34, 62), (-604, 150, 24, 55), (-516, 196, 38, 66), (-420, 170, 30, 58), (-300, 200, 40, 64), (-170, 160, 22, 52), (-30, 190, 36, 68))      # x and y of the head, length, degrees; three side by side
FADE = ((-600, 118), (-536, 150), (-470, 120), (-350, 140))        # the lower west corner of the four areas 20 x 30 of the fade (6)
SLED = (-590, -912, -579, -895)


def places():
    """what this task has built on the profiles of the Wall, box by box (x1 z1 x2 z2), for the exceptions of r1_check.py wall and r3_check.py; everything else of the Wall
    stands as it stood"""
    L = [("the tower of the Gates", *TOWER), ("the balcony over the Post", BALCONY[0] - 1, -853, BALCONY[2] + 1, BALCONY[3]), ("the low northern parapet", VIEW[0], NORTH, VIEW[1], -886), ("the descent", RAIL[0], RAIL[1], RAIL[2], RAIL[3]),
         ("the cut in the scree", CUT[0] - 1, CUT[1] - 1, CUT[2] + 1, CUT[3]), ("the rampart", RAMP_X[0], RAMP_Z[0], RAMP_X[1], RAMP_Z[1]), ("the sled and the tracks", *SLED), ("the Black Post", -620, -849, -500, -780)]
    return L + [("the tower of the crest x %d" % x, x - 4, TWZ[0], x + 4, TWZ[1]) for x in TOWERS]


def before(): return PP.Before("wall", BOX)


def checks(S, out=print):
    bad = []
    def rep(ok, t):
        out("  %s %s" % ("ok  " if ok else "STOP", t)); bad.extend([] if ok else [t])
    soft = np.array([s.split("[")[0][10:] in ("air", "cave_air", "water", "lava", "gravel", "sand", "snow") for s in S.p]); b = S.box; A = soft[S.a]
    sub = lambda x1, y1, z1, x2, y2, z2: int(A[y1 - b[4]:y2 - b[4] + 1, z1 - b[1]:z2 - b[1] + 1, x1 - b[0]:x2 - b[0] + 1].sum())
    n = sub(SX[0] - 2, 74, SZ[0] - 2, SX[1] + 2, 215, SZ[1] + 2); rep(n == 0, "the shaft with 2 round it lies whole in the Wall: %d cells of air, water or loose ground" % n)
    rep(SZ[0] > AXIS + 1 and SX[0] <= -560 <= SX[1], "the shaft is centred on x -560 and lies south of the axis")
    n = sub(TOWER[0], 217, TOWER[1], TOWER[2], 217, TOWER[3]) ; tot = (TOWER[2] - TOWER[0] + 1) * (TOWER[3] - TOWER[1] + 1); rep(n >= tot - 13, "the crest is free under the tower: %d of %d cells" % (n, tot))
    rep(TOWER[1] > -886 and TOWER[3] < -852, "the tower stands between the parapets"); rep(TWZ[1] < RAMP_Z[0] and TWZ[0] >= -886, "the four towers stand between the northern parapet and the rampart")
    d = [a - c for a, c in zip(FEET, FEET[1:])]; rep(d[0] == 18 and set(d[1:]) == {17} and FEET[-1] == 79, "the descent: 8 flights %s" % d)
    n = 0
    for x in range(RAIL[0], RAIL[2] + 1):
        for z in range(RAIL[1], RAIL[3] + 1):
            for y in range(84, 217): n += S.get(x, y, z) != AIR
    rep(n == 0 and NORTH - RAIL[1] <= 4 and RAIL[0] >= -564 and RAIL[2] <= -552, "the descent fits before the face: %d cells of something in it, it stands out by %d" % (n, NORTH - RAIL[1]))
    door, urn, niche = (-574, -889), (-551, -899), (-578, -906, -566, -891); near = lambda p, r: max(r[0] - p[0], p[0] - r[2], r[1] - p[1], p[1] - r[3], 0)
    rep(near(door, CUT) >= 6 and near(urn, RAIL) >= 6 and RAIL[0] - niche[2] >= 6, "6 from the door of the shortcut (%d), its niche (%d) and the Urn (%d)" % (near(door, CUT), RAIL[0] - niche[2], near(urn, RAIL)))
    rep(AT[2] in (AXIS, AXIS - 1), "one at= for the gate: %d %d %d" % AT)
    if bad: raise SystemExit("STOP (HQ): " + "; ".join(bad))


if __name__ == "__main__":
    import wall_build; b, m = wall_build.build(); checks(b.S)
    if "--check" not in sys.argv: wall_build.picture(b, m)
