#!/usr/bin/env python3
"""T-051: the flight of the dragon of the Tower of Thorns: every way it can take as a ready list of points, one per tick (the datapack puts it on every
second one and lets its Motion carry it between them; no tp: see docs/reports/T-051-report.md). Read by thorns_dp.py.

  python3 tools/build/thorns_fly.py        the checks (speed, turns, height over the ground and the trail) and docs/reports/T-051/thorns_fly.png

A clip = {name, n (ticks), pts [n + 1 points], ev [(tick, event)], yaw0/yaw1}. Coordinates from the middle of the tower (x east, z south), y of the world.
Angles: 0 = east, 90 = south (the circles go 0 -> 90 -> 180 -> 270). The clips fit each other: the end of one is the start of the next with the same speed.
  R           the circle over the ridge: r 40, y 285..300, RT = 408 ticks (20.4 s); nodes 0..3 at 0, 90, 180, 270 degrees
  E<k>        from the node k to the start of a pass over the trail (k 0, 1: from the south; 2, 3: from the north), 60 ticks
  D<s|n><j>   the pass over the strip j (1 the lowest .. 3 at the tower), then up to the node 2; ev fire
  F<k>        from the node k of R to the node k of C (the fight begins); G<k>: back
  C           the circle of the fight: r 28, 10..14 over the roof, 160 ticks; nodes 0..3
  A<k> B<k>   from the node k of C two passes with fire over the roof, then the grip on the parapet; H<k>: the crossing pair of the second half
  X<s>        off the parapet of the side s (0 east, 1 south, 2 west, 3 north) over the roof to the node s + 2 of C"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thorns_plan as P

ROOF = 296                                                    # feet on the roof
RR, FR, GRIP, HOLD = 40, 28, 11, ROOF + 4                     # the two circles, the point of the grip from the middle, its y (the bottom of the head 3 over the floor)
OVER = ROOF + 7                                               # the passes over the roof
RT = 408                                                      # ticks of the circle over the ridge
HEAD = 6.5                                                    # the head is so far before the point of the dragon
HALF = 2.5                                                    # half the width of a strip of fire
WARN, TRAIL_WARN = 30, 90
SIDES = [(1, 0), (0, 1), (-1, 0), (0, -1)]


def spline(way, t0, v0, v1):
    """a cubic spline through way [(tick, x, y, z)] with the speeds v0, v1 at its ends -> a function of the tick"""
    T = np.array([w[0] for w in way], float) + t0; n = len(T); H = np.diff(T); out = []
    for c in range(3):
        Y = np.array([w[c + 1] for w in way], float); A = np.zeros((n, n)); B = np.zeros(n)
        A[0, 0] = 1; B[0] = v0[c]; A[-1, -1] = 1; B[-1] = v1[c]
        for i in range(1, n - 1):
            A[i, i - 1] = 1 / H[i - 1]; A[i, i] = 2 * (1 / H[i - 1] + 1 / H[i]); A[i, i + 1] = 1 / H[i]
            B[i] = 3 * ((Y[i] - Y[i - 1]) / H[i - 1] ** 2 + (Y[i + 1] - Y[i]) / H[i] ** 2)
        out.append((Y, np.linalg.solve(A, B)))
    def f(t):
        i = min(n - 2, max(0, int(np.searchsorted(T, t, side="right")) - 1)); u = (t - T[i]) / H[i]; h = H[i]; r = []
        for Y, D in out: r.append((2 * u ** 3 - 3 * u ** 2 + 1) * Y[i] + (u ** 3 - 2 * u ** 2 + u) * h * D[i] + (-2 * u ** 3 + 3 * u ** 2) * Y[i + 1] + (u ** 3 - u ** 2) * h * D[i + 1])
        return tuple(float(v) for v in r)
    return f


def ways(points, v0, v1, speed=None, n=None):
    """times by the length between the points: at `speed`, or n ticks in all; an even number of ticks"""
    d = [0.0]
    for a, b in zip(points, points[1:]): d.append(d[-1] + math.dist(a, b))
    n = n or 2 * round(d[-1] / speed / 2); f = spline([(n * s / d[-1], *p) for s, p in zip(d, points)], 0, v0, v1)
    return [f(t) for t in range(n + 1)]


def ridge(t): a = 2 * math.pi * t / RT; return (RR * math.cos(a), 292.5 + 7.5 * math.sin(a), RR * math.sin(a))
def ring(t): a = 2 * math.pi * t / 160; return (FR * math.cos(a), ROOF + 12 + 1.5 * math.sin(4 * a), FR * math.sin(a))
def vel(f, t): a, b = f(t - 0.5), f(t + 0.5); return tuple(b[i] - a[i] for i in range(3))
def turn(p, k):
    """a quarter turn k times, 0 -> 90 degrees: (x, z) -> (-z, x)"""
    x, y, z = p
    for _ in range(k % 4): x, z = -z, x
    return (x, y, z)


def strips():
    """the three strips of the trail over y 205: rows, the straight line of the flight over them (from the south end to the north one), its y"""
    m = json.load(open(os.path.join(P.OUT, "thorns.json"), encoding="utf-8")); rows = [r for r in m["trail"] if r["feet"] >= 205]; cut = [0, 25, 47, len(rows)]; out = []
    for a, b in zip(cut, cut[1:]):
        q = rows[a:b]; mid = np.array([[sum(c[0] for c in r["cells"]) / 2 + 0.5 - P.CX - 0.5, sum(c[1] for c in r["cells"]) / 2 + 0.5 - P.CZ - 0.5] for r in q])
        c = mid.mean(0); _, _, v = np.linalg.svd(mid - c); d = v[0] if v[0][1] < 0 else -v[0]; s = (mid - c) @ d
        out.append(dict(rows=q, c=c, d=d, lo=float(s.min()), hi=float(s.max()), y=math.ceil(max(r["feet"] for r in q)) + 9))
    return out


def clips():
    C = {}
    def add(name, pts, ev=(), y0=None, y1=None): C[name] = dict(name=name, n=len(pts) - 1, pts=pts, ev=list(ev), yaw0=y0, yaw1=y1)
    add("R", [ridge(t) for t in range(RT + 1)]); add("C", [ring(t) for t in range(161)])
    # ---- over the ridge
    S = strips(); gate = {"s": ((-38, 262, 90), (0.15, -0.35, -1.45)), "n": ((-28, 284, -36), (-0.35, -0.4, 1.45))}
    mid = {0: [(37, 288, 28), (22, 281, 64), (0, 275, 90), (-22, 269, 104), (-36, 265, 102)], 1: [(-22, 296, 45), (-46, 289, 62), (-57, 280, 88), (-50, 270, 106), (-41, 265, 102)],
           2: [(-43, 297, -20), (-49, 300, -42), (-42, 298, -58), (-31, 293, -55)], 3: [(16, 288, -46), (20, 290, -60), (4, 292, -70), (-14, 291, -66), (-25, 288, -52)]}
    for k in range(4):
        g, v = gate["s" if k < 2 else "n"]; add("E%d" % k, ways([ridge(RT // 4 * k)] + mid[k] + [g], vel(ridge, RT // 4 * k), v, n=(116, 96, 66, 78)[k]))
    for w in "sn":
        g, v = gate[w]
        for j, q in enumerate(S, 1):
            sg = 1 if w == "s" else -1; at = lambda s, y: (float(q["c"][0] + q["d"][0] * s), y, float(q["c"][1] + q["d"][1] * s)); a, b = (q["lo"], q["hi"]) if sg > 0 else (q["hi"], q["lo"])
            a2 = b - 16 if j == 3 and sg > 0 else b; a1 = a - 15 if j == 3 and sg < 0 else a      # at the tower the flight leaves the line (it may not touch the tower), the fire goes on
            line = ([] if sg > 0 else [[(-38, 262, -4), (-38, 244, 22)], [(-34, 264, -8), (-30, 251, 10)], [(-32, 272, -14), (-26, 262, 2)]][j - 1]) + [at(a1, q["y"]), at((a1 + a2) / 2, q["y"]), at(a2, q["y"])]
            end = ridge(RT // 2); back = [[(-36, 238, 24), (-52, 248, 10), (-71, 260, 20), (-74, 272, 44), (-59, 283, 52), (-45, 290, 30)], [(-34, 254, 10), (-52, 262, 2), (-68, 270, 18), (-65, 279, 42), (-50, 287, 42), (-42, 291, 20)],
                                      [(-31, 262, 4), (-50, 268, -4), (-67, 274, 9), (-68, 281, 32), (-54, 288, 40), (-43, 292, 20)]][j - 1] if sg > 0 else \
                [[(-44, 239, 76), (-58, 251, 86), (-71, 265, 74), (-67, 278, 50), (-50, 288, 24)], [(-37, 253, 60), (-50, 262, 72), (-64, 273, 60), (-60, 284, 36), (-46, 291, 16)], [(-27, 262, 38), (-42, 268, 54), (-61, 277, 46), (-59, 286, 23), (-45, 291, 11)]][j - 1]
            pts = ways([g] + line + back + [end], v, vel(ridge, RT // 2), speed=1.45)
            head = lambda p, t: ((p[0] - q["c"][0]) * q["d"][0] + (p[2] - q["c"][1]) * q["d"][1]) * sg + HEAD            # the head along the line
            la, lb = sorted((q["lo"] * sg, q["hi"] * sg)); t0 = next(t for t, p in enumerate(pts) if head(p, t) >= la); t1 = next((t for t, p in enumerate(pts) if t0 < t < t0 + 30 and head(p, t) >= lb), t0 + round((lb - la) / 1.45))
            add("D%s%d" % (w, j), pts, [(t0, "burn_a"), ((t0 + t1) // 2, "burn_b"), (t1, "burn_c")])
    for k in range(4):
        add("F%d" % k, ways([ridge(RT // 4 * k), turn((34, 300, 14), k), turn((8, 306, 33), k), ring(40 * (k + 1))], vel(ridge, RT // 4 * k), vel(ring, 40 * (k + 1)), n=52))      # to the next node
        add("G%d" % k, ways([ring(40 * k), turn((30, 303, 18), k), turn((6, 296, 39), k), ridge(RT // 4 * (k + 1))], vel(ring, 40 * k), vel(ridge, RT // 4 * (k + 1)), n=60))
    # ---- the fight: written from the node 0 (east, on its way south), turned by quarters
    v0 = vel(ring, 0); far = 26; up = OVER + 4
    grip = lambda s: turn((GRIP, HOLD, 0), s); inn = lambda s: turn((-0.12, -0.02, 0), s)
    def passes(first, second, side, n2=None):
        """points of the flight: first = the offset of the pass from south to north, second = (dir, offset); returns points and the ticks of the fires"""
        o = first; A = [ring(0), (24, 307, 22), (o + 9, 306, 46), (o, OVER + 1.5, 36), (o, OVER, 20), (o, OVER, 0), (o, OVER, -20)]
        d, o2 = second
        if d == "s": A += [(-9, up, -36), (-7, up + 1, -52), (5, up + 1, -56), (11, OVER + 2.5, -42), (o2, OVER, -18), (o2, OVER, 0), (o2, OVER, 20), (12, up, 40), (30, 307, 42), (41, 305, 20), (34, 302.5, 3), (20, 300.6, 0)]
        else: A += [(-8, up, -38), (-25, up + 1, -46), (-43, up, -32), (-46, OVER + 2, -10), (-36, OVER + 0.5, o2 - 1), (-20, OVER, o2), (0, OVER, o2), (20, OVER, o2), (38, up, 0), (45, 307, -16), (34, 306, -34), (14, 304, -40), (2, 302, -30), (0, 300.5, -20)]
        return A + [grip(side)]
    def fight(name, first, second, side, speed, cross=False):
        A = passes(first, second, side)
        if cross:      # from the middle to the middle again across in 60 ticks: warned as the first strip burns out of the way
            A = [ring(0), (24, 307, 22), (9, 306, 46), (0, OVER + 1.5, 36), (0, OVER, 20), (0, OVER, 0)] + [(-1, OVER + 1, -13), (-9, OVER + 3, -23.5), (-20, OVER + 3, -22), (-25, OVER + 2, -11), (-18, OVER, -1.5), (0, OVER, 0)] + [(20, OVER, 0)] + passes(0, ("e", 0), side)[-7:]
            A = [p for i, p in enumerate(A)]
        for k in range(4):
            q = [turn(p, k) for p in A]; d = [0.0]
            for a, b in zip(q, q[1:]): d.append(d[-1] + math.dist(a, b))
            sp = [speed] * (len(q) - 1)
            if cross: sp[5:11] = [sum(math.dist(a, b) for a, b in zip(q[5:12], q[6:12])) / 60.0] * 6
            sp[-1] = 0.40; sp[-2] = 0.75; sp[-3] = 1.1; T = [0.0]
            for a, b, s in zip(q, q[1:], sp): T.append(T[-1] + math.dist(a, b) / s)
            f0 = 2 * round(T[-1] / 2) / T[-1]; f = spline([(t * f0, *p) for t, p in zip(T, q)], 0, turn(v0, k), inn(side + k)); pts = [f(t) for t in range(2 * round(T[-1] / 2) + 1)]
            ev = []
            for w, (ax, off) in enumerate((("n", first), second)):      # the head over the middle: the fire; 1.5 s before it: the roar and the smoke
                dr = turn({"n": (0, 0, -1), "s": (0, 0, 1), "e": (1, 0, 0)}[ax], k); lim = 0 if w == 0 else ev[-1][0] + 12
                t = next(t for t, p in enumerate(pts) if t >= lim and -HEAD <= p[0] * dr[0] + p[2] * dr[2] <= -HEAD + 3 and (p[0] * dr[2]) ** 2 + (p[2] * dr[0]) ** 2 < 60 and p[1] < OVER + 4)
                axis = "z" if dr[2] else "x"; o = turn({"n": (off, 0, 0), "s": (off, 0, 0), "e": (0, 0, off)}[ax], k); o = o[0] if axis == "z" else o[2]
                ev += [(t - WARN, "warn_%s%d" % (axis, {-4: 0, 0: 1, 4: 2}[round(o)])), (t, "fire_%s%d" % (axis, {-4: 0, 0: 1, 4: 2}[round(o)]))]
            add("%s%d" % (name, k), pts, sorted(ev), y1=yaw_of(turn((-1, 0, 0), side + k))); C["%s%d" % (name, k)]["side"] = (side + k) % 4
    fight("A", -4, ("s", 4), 0, 1.25); fight("B", 0, ("e", 4), 3, 1.25); fight("H", 0, ("e", 0), 3, 1.25, True)
    for s in range(4):
        n = 40 * (s + 2); add("X%d" % s, ways([grip(s), turn((7.5, 303.5, 0.3), s), turn((-10, 308, 3), s), turn((-24, 308.5, 7), s), ring(n)], turn((-0.05, 0.12, 0), s), vel(ring, n), n=52), y0=yaw_of(turn((-1, 0, 0), s)))
    return C


def yaw_of(d): return math.degrees(math.atan2(-d[0], d[2])) + 180      # the muzzle of a dragon looks against its yaw


def yaws(c):
    """the yaw of every tick, without jumps over 180: along the way; at the ends with a given yaw it turns to it over the last / first 24 ticks"""
    p = c["pts"]; n = c["n"]; out = []
    for t in range(n + 1):
        a, b = p[max(0, t - 1)], p[min(n, t + 1)]; d = (b[0] - a[0], 0, b[2] - a[2])
        out.append(yaw_of(d) if math.hypot(d[0], d[2]) > 0.06 or not out else out[-1])
    out = list(np.degrees(np.unwrap(np.radians(out))))
    for key, w in (("yaw1", lambda t: max(0.0, 1 - (n - t) / 24)), ("yaw0", lambda t: max(0.0, 1 - t / 16))):
        if c[key] is not None:
            for t in range(n + 1): df = (c[key] - out[t] + 180) % 360 - 180; out[t] += df * w(t)
    return out


def main():
    C = clips(); bad = []; S = strips()
    for q in S: print("strip: feet %.1f..%.1f, dragon y %d" % (q["rows"][0]["feet"], q["rows"][-1]["feet"], q["y"]))
    for name, c in C.items():
        p = c["pts"]; v = [math.dist(a, b) for a, b in zip(p, p[1:])]; y = yaws(c); dy = [abs(b - a) for a, b in zip(y, y[1:])]
        gap = min(q[1] - 2 - P.gh(round(q[0]) + P.CX, round(q[2]) + P.CZ) for q in p if P.BOX[0] - 40 < q[0] + P.CX < P.BOX[2] + 60) if True else 0
        tower = min([max(abs(q[0]), abs(q[2])) for q in p if q[1] < HOLD - 0.3 and q[1] > 240] or [99])
        print("%-4s %4d ticks, speed %.2f..%.2f, turn max %4.1f/tick, y %.0f..%.0f, over the ground %.0f, tower %.1f  %s" % (name, c["n"], min(v), max(v), max(dy), min(q[1] for q in p), max(q[1] for q in p), gap, tower, c["ev"]))
        if max(v) > 2.05: bad.append("%s: too fast %.2f" % (name, max(v)))
        if tower < (GRIP - 0.05 if name[0] in 'ABHX' else 14.5): bad.append("%s: through the tower %.1f" % (name, tower))
        if gap < 4: bad.append("%s: %.0f over the ground" % (name, gap))
        if max(dy) > 15: bad.append("%s: turns %.0f a tick" % (name, max(dy)))
    from PIL import Image, ImageDraw
    k = 5; w = 210; im = Image.new("RGB", (3 * w * k, w * k), (22, 24, 30)); d = ImageDraw.Draw(im); at = lambda q, i: (i * w * k + (q[0] + 105) * k, (q[2] + 85) * k)
    for i, keys in enumerate((["R"] + [c for c in C if c[0] in "ED"], ["C", "A0", "B0", "H0", "X0"], ["R", "C"] + [c for c in C if c[0] in "FGX"])):
        d.rectangle([*at((-7, 0, -7), i), *at((7, 0, 7), i)], outline=(200, 200, 200))
        for r in json.load(open(os.path.join(P.OUT, "thorns.json")))["trail"]:
            for x, z in r["cells"]: d.rectangle([*at((x - P.CX - .5, 0, z - P.CZ - .5), i), *at((x - P.CX + .5, 0, z - P.CZ + .5), i)], fill=(110, 90, 60))
        for j, name in enumerate(keys):
            col = ((230, 90, 80), (90, 200, 120), (90, 150, 240), (230, 200, 80), (200, 110, 230), (110, 220, 220), (240, 150, 60))[j % 7]; d.line([at(q, i) for q in C[name]["pts"]], fill=col, width=2); d.text(at(C[name]["pts"][C[name]["n"] // 2], i), name, fill=col)
            for t, e in C[name]["ev"]: x, y = at(C[name]["pts"][t], i); d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(255, 255, 255))
    im.save(os.path.join(P.ROOT, "docs/reports/T-051/thorns_fly.png")); print("\n".join("BAD " + b for b in bad) or "fly OK"); return bad


if __name__ == "__main__": sys.exit(1 if main() else 0)
