#!/usr/bin/env python3
"""T-049: the «Black Carrack» (Р2), lying on her side on the bottom of the sea: every number of the place, computed straight in the ship's own
tilted axes (ebb_hull.py): s along the keel from the stern (= x + 1350), a across (+ = the side turned up), h from the keel. Read by
carrack_build.py (the blocks), carrack_dp.py (the datapack), carrack_check.py. The sea is at y 62, its bottom at 37.

  tier 1 under the deck h 5, tier 2 between it and the deck h 10,5; a hatch in both decks amidships, a breach in the upper side; under the
  upper side two rooms with air: at the breach and in the bow. In the stern, on a floor of heaped boards: the cabin (s 1..6), its door
  (s 7), the lobby (s 8..12): a ledge, then a pool down to the hold; the water stands a block under the sill.

  python3 tools/build/carrack_plan.py [--check]   the stop conditions of HQ"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ebb_hull as HL, ebb_plan as E
from ebb_plan import AIR, OUT, ROOT, SEA, WATER, gh, wet
BOX = (-1360, -284, -1300, -236, 30, 66)                                # x1 z1 x2 z2 y1 y2: the snapshot (the same numbers in carrack_step.sh)
FLOOR = 37; LEN = 40; BEAM = 6.0; HEEL = 35.0; X0, Z0, Q0 = -1350, -256, 38
T = HL.Tilt("x", 1, X0, Z0, Q0, HEEL, 1)
D1, D2 = 5.0, 10.5                                                      # the decks
BULK = 7; LOBBY = (8, 12); LEDGE = (8, 9); SCREEN = 13                  # the wall with the door, the lobby, its ledge, the hanging wall behind the pool
YW = 44; YF = YW + 1                                                    # the last water of the pool; the sill of the door = the first air
DOOR = (X0 + BULK, YF, Z0 - 3)
POCKETS = {"breach": (20, 23, 47), "bow": (33, 36, 47)}                 # s from, to, the first air
BREACH = (25, 27, 5.4, 9.4); HATCH = (15, 18, 2.9, 3.4)                 # s from, to, h from, to; s from, to, half the width in the upper and in the lower deck
MAST = (21, 22, 58); FORE = (31, 15.5)                                  # s from, to, the last y; the broken one: s, its h
CAPTAIN = (X0 + 8.7, YF, Z0 - 2.5, 90)


def half(s, h):
    """half the breadth at (s, h); < 0: outside"""
    b = 5.0 + 1.0 * min(1, s / 8) if s < 8 else BEAM if s <= 26 else BEAM * math.sqrt(max(0.0, 1 - ((s - 26) / 14.2) ** 2)); r = max(0.0, (s - 32) * 0.55)
    if h < r - 0.5: return -1
    return b * min(1.0, 0.40 + 0.60 * math.sqrt(max(0.0, h - r) / 3.4)) - max(0.0, h - 10.0) * 0.14


def top(s): return 14.5 if s <= 9 else 12.6 if s >= 32 else 11.0
def inside(s, a, h): return -0.01 <= s <= LEN - 1 + 0.01 and -0.5 <= h <= top(s) and abs(a) <= half(s, h)


_M = None
def model():
    """{cell: (s, a, h, what)}: hull, deck, wall, fill (heaped boards under a flat floor), dry (air), water, and the openings"""
    global _M
    if _M: return _M
    body = HL.solid_of(T, inside, (X0, 30, BOX[1] + 2, X0 + LEN - 1, 60, BOX[3] - 2)); shell = HL.shell_of(body); M = {}
    for c, (s, a, h) in body.items():
        s = round(s); y = c[1]; k = "water"; t2 = D1 + 0.5 < h < D2 - 0.5
        if c in shell: k = "hull"
        elif abs(h - D1) <= 0.5 or abs(h - D2) <= 0.5: k = "deck"
        elif t2 and s <= BULK - 1: k = "dry" if y >= YF else "fill"
        elif t2 and s == BULK: k = "wall"
        elif t2 and s <= LOBBY[1]: k = "dry" if y >= YF else "fill" if s <= LEDGE[1] else "water"
        elif t2 and s == SCREEN and y >= YW: k = "wall"
        elif t2:
            for x1, x2, y0 in POCKETS.values():
                if x1 <= s <= x2 and y >= y0: k = "dry"
                elif s in (x1 - 1, x2 + 1) and y >= y0 - 1: k = "wall"
        if k == "hull" and BREACH[0] <= s <= BREACH[1] and BREACH[2] <= h <= BREACH[3] and a > 0: k = "open"
        if HATCH[0] <= s <= HATCH[1] and (abs(h - D1) <= 0.5 and abs(a) <= HATCH[3] or h > D2 - 0.5 and abs(a) <= HATCH[2]) and k != "hull": k = "open"
        if HATCH[0] <= s <= HATCH[1] and h > D2 - 0.5 and abs(a) <= HATCH[2]: k = "open"
        if s == 9 and h > D2 + 0.5 and abs(a) <= 1.6 and h < 13.6 and k == "hull": k = "open"                # the door of the cabin on the after deck, open to the sea
        M[c] = (s, a, h, k)
    d = DOOR
    for y in (YF, YF + 1): M[(d[0], y, d[2])] = (*T.local(d[0], y, d[2]), "door")
    _M = M; return M


def cells(*k): return {c for c, v in model().items() if v[3] in k}
def pocket(n): x1, x2, y0 = POCKETS[n]; return {c for c, v in model().items() if v[3] == "dry" and x1 <= v[0] <= x2}


def checks(show=True):
    M = model(); bad = []; T_ = []; xs, ys, zs = ([c[i] for c in M] for i in range(3)); F = [gh(x, z) for x in range(min(xs), max(xs) + 1) for z in range(min(zs), max(zs) + 1)]
    T_.append("the ship: x %d..%d y %d..%d z %d..%d, the bottom of the sea under her %d..%d, dug %d (<= 3)" % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), min(F), max(F), max(F) - min(ys) + 1))
    if max(F) - min(ys) + 1 > 3: bad.append("the bottom")
    if max(ys) > SEA - 4: bad.append("the top of the ship")
    for n in POCKETS:
        p = pocket(n); col = {}
        for x, y, z in p: col.setdefault((x, z), []).append(y)
        two = [q for q, v in col.items() if len(v) >= 2]; T_.append("the air %s: %d cells, %d columns two high (>= 6)" % (n, len(p), len(two)))
        if len(two) < 6: bad.append("the air " + n)
    o = [c for c in cells("open") if BREACH[0] <= M[c][0] <= BREACH[1]]; T_.append("the breach: %d cells, y %d..%d, %d under the surface (<= 16)" % (len(o), min(c[1] for c in o), max(c[1] for c in o), SEA - min(c[1] for c in o)))
    c = [q for q in cells("dry") if M[q][0] < BULK]; T_.append("the cabin: %d cells, floor %d" % (len(c), sum(q[1] == YF for q in c)))
    b = (min(xs), min(zs), max(xs), max(zs)); zb, zn = E.neighbours(b); T_.append("the nearest bonfire %s %d, the nearest zone %s %d (>= 40)" % (zb[1], zb[0], zn[1], zn[0]))
    if min(zb[0], zn[0]) < 40: bad.append("a neighbour")
    if show: print("\n".join("  " + t for t in T_))
    if bad: raise SystemExit("STOP (HQ): " + ", ".join(bad))


def section(s):
    M = model(); x = X0 + s; k = {"hull": "#", "deck": "=", "wall": "|", "fill": "%", "dry": ".", "water": "~", "open": "o", "door": "D"}; print("s", s)
    for y in range(54, 34, -1): print("%3d " % y + "".join(k[M[(x, y, z)][3]] if (x, y, z) in M else " " for z in range(Z0 - 16, Z0 + 8)))


if __name__ == "__main__":
    for s in map(int, [a for a in sys.argv[1:] if a.isdigit()]): section(s)
    checks()
