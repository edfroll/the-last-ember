#!/usr/bin/env python3
"""T-047: the labyrinth of the Sunken Temple (Р2): a grid of 7 x 7 modules of 8 blocks, the middle 3 x 3 is the hall, (1, 3) the gold room.
Ways 4 wide and 5 high (y 39..43) run through the middles of the modules; four rooms with air lie over the ways.

  python3 tools/build/isle_maze.py [N [first]]     the search over N seeds; writes tools/build/isle_maze.json (committed, read by isle_plan.py)
  python3 tools/build/isle_maze.py check   the numbers of the committed plan (task T-047, section 5)
The numbers are counted over the cells of water (6 neighbours), as a diver swims."""
import json, math, os, random, sys
from collections import deque
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FILE = os.path.join(ROOT, "tools/build/isle_maze.json")
TX, TZ, M, N = -1439, 31, 8, 7                    # the first wall, the pitch, modules
HALL = {(i, j) for i in (2, 3, 4) for j in (2, 3, 4)}; GOLD = (1, 3); NODES = [(i, j) for j in range(N) for i in range(N) if (i, j) not in HALL and (i, j) != GOLD]
Y1, Y2 = 39, 43
GATE = (3, 0); SOUTH = (3, 5); NORTH = (3, 1)     # behind the gate, before the hall's only entrance, before its shut northern door
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
def way(i): return (TX + M * i + 3, TX + M * i + 6)            # x of the way through column i
def waz(j): return (TZ + M * j + 3, TZ + M * j + 6)


def rects(E):
    """the ways as rectangles x1 z1 x2 z2"""
    R = []
    for (i, j) in sorted({n for e in E for n in e}): x, z = way(i), waz(j); R.append((x[0], z[0], x[1], z[1]))
    for (a, b) in E: xa, xb, za, zb = way(a[0]), way(b[0]), waz(a[1]), waz(b[1]); R.append((min(xa[0], xb[0]), min(za[0], zb[0]), max(xa[1], xb[1]), max(za[1], zb[1])))
    return R


def hole(n, k):
    """the opening 2 x 2 to the room with air over module n: x1 z1 (its first cell); k picks one of the four quarters of the way"""
    x, z = way(n[0]), waz(n[1]); return (x[0] + 2 * (k & 1), z[0] + 2 * (k >> 1))


def cells(E, holes):
    """every cell of water: the ways, the gate room, the mouths of the hall, the openings under the rooms with air"""
    C = set(); gx = way(3)
    for x1, z1, x2, z2 in rects(E) + [(TX + 25, TZ + 2, TX + 31, TZ + 6), (gx[0], 71, gx[1], 74), (gx[0], 47, gx[1], 47)]:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                for y in range(Y1, Y2 + 1): C.add((x, y, z))
    for x in range(TX + 25, TX + 32):
        for z in (TZ, TZ + 1):
            for y in range(39, 47): C.add((x, y, z))
    for hx, hz in holes:
        for x in (hx, hx + 1):
            for z in (hz, hz + 1):
                for y in (44, 45): C.add((x, y, z))
    return C


def flood(C, start, block=()):
    d = {}; q = deque()
    for s in start:
        if s in C: d[s] = 0; q.append(s)
    while q:
        c = q.popleft()
        for dx, dy, dz in D6:
            n = (c[0] + dx, c[1] + dy, c[2] + dz)
            if n in C and n not in d and n not in block: d[n] = d[c] + 1; q.append(n)
    return d


def measure(P):
    """the numbers of the table"""
    E = [tuple(map(tuple, e)) for e in P["edges"]]; holes = [hole(tuple(n), k) for n, k in P["pockets"]]; C = cells(E, holes); gx = way(3)
    top = [[(x + a, 45, z + b) for a in (0, 1) for b in (0, 1)] for x, z in holes]
    gate = [(x, y, TZ) for x in range(TX + 25, TX + 32) for y in range(39, 47)]; hall = [(x, y, 71) for x in range(gx[0], gx[1] + 1) for y in range(Y1, Y2 + 1)]; north = {(x, y, z) for x in range(gx[0], gx[1] + 1) for y in range(Y1, Y2 + 1) for z in (47,)}
    dg = flood(C, gate, north); goal = min((dg[c], c) for c in hall if c in dg)
    # the shortest way back from the hall: the modules it runs through
    p = [goal[1]]
    while dg[p[-1]]: p.append(next(n for d in D6 if dg.get(n := (p[-1][0] + d[0], p[-1][1] + d[1], p[-1][2] + d[2]), 1e9) == dg[p[-1]] - 1))
    G = {n: set() for n in NODES}
    for a, b in E: G[a].add(b); G[b].add(a)
    path = short(G, GATE, SOUTH); deg = {n: len(v) for n, v in G.items()}
    air = flood(C, [c for t in top for c in t], north); far = max(air.values()); lost = [c for c in C if c not in air and c not in north]
    dead = []
    for n in NODES:
        if deg[n] == 1 and n != GATE:
            L, a, b = 1, n, next(iter(G[n]))
            while deg[b] == 2 and b != GATE: L += 1; a, b = b, next(q for q in G[b] if q != a)
            dead.append((n, 8 * L))
    legs = [flood(C, t, north) for t in top]; hop = lambda i, j: min(legs[i][c] for c in top[j])
    turns = sum((a[0] - b[0], a[1] - b[1]) != (b[0] - c[0], b[1] - c[1]) for a, b, c in zip(path, path[1:], path[2:]))
    return dict(path=goal[0], forks=sum(deg[n] >= 3 for n in path), nodes=path, turns=turns, dead=dead, far=far, lost=len(lost), legs={"1-2": hop(0, 1), "2-3": hop(1, 2), "3-4": hop(2, 3), "4-1": hop(3, 0)}, deg=deg, cells=C, tops=top, air=air)


def short(G, a, b):
    pr = {a: None}; q = deque([a])
    while q:
        n = q.popleft()
        if n == b: break
        for m in sorted(G[n]):
            if m not in pr: pr[m] = n; q.append(m)
    p = [b]
    while p[-1] != a: p.append(pr[p[-1]])
    return p[::-1]


def swim(P, m=None):
    """the way of a swimmer between the rooms with air, pulled straight round the corners (0,45 off the walls), in blocks. Measured by the
    client (T-047, test breath): 3,9 blocks per second at a run, about 2 s for the start and the climb into a room: 32 blocks = 11 s of the 15"""
    E = [tuple(map(tuple, e)) for e in P["edges"]]; holes = [hole(tuple(n), k) for n, k in P["pockets"]]; G = {(x, z) for x, y, z in cells(E, holes) if y == 41 and not (z == 47 and way(3)[0] <= x <= way(3)[1])}; o = {}
    free = lambda u, v: all((math.floor(u[0] + 1 + (v[0] - u[0]) * i / 30 + a), math.floor(u[1] + 1 + (v[1] - u[1]) * i / 30 + b)) in G for i in range(31) for a in (-0.45, 0.45) for b in (-0.45, 0.45))
    for i, a in enumerate(holes):
        pr = {a: None}; q = deque([a])
        while q:
            c = q.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n = (c[0] + dx, c[1] + dz)
                if n in G and (n[0] + 1, n[1]) in G and (n[0], n[1] + 1) in G and (n[0] + 1, n[1] + 1) in G and n not in pr and ((c[0] + dx, c[1]) in G and (c[0], c[1] + dz) in G): pr[n] = c; q.append(n)
        for j, b in enumerate(holes):
            if j <= i or b not in pr: continue
            p = [b]
            while pr[p[-1]]: p.append(pr[p[-1]])
            L = 0; k = 0
            while k < len(p) - 1: e = max(x for x in range(k + 1, len(p)) if x == k + 1 or free(p[k], p[x])); L += math.dist(p[k], p[e]); k = e
            o["%d-%d" % (i + 1, j + 1)] = round(L, 1)
    return o


def make(rng):
    """a random tree over the modules, then a few loops"""
    seen = {GATE}; E = []; st = [GATE]
    while st:
        n = st[-1] if rng.random() < 0.72 else rng.choice(st); c = [m for d in D4 if (m := (n[0] + d[0], n[1] + d[1])) in NODES and m not in seen]
        if not c: st.remove(n); continue
        m = rng.choice(c); seen.add(m); E.append((n, m)); st.append(m)
    rest = [(n, m) for n in NODES for d in ((1, 0), (0, 1)) if (m := (n[0] + d[0], n[1] + d[1])) in NODES and (n, m) not in E and (m, n) not in E]; rng.shuffle(rest)
    return E + rest[:rng.randint(4, 9)]


def good(m):
    bad = []
    if not 60 <= m["path"] <= 90: bad.append("path %d" % m["path"])
    if m["forks"] < 4: bad.append("forks %d" % m["forks"])
    if any(L > 16 for _, L in m["dead"]): bad.append("dead ends %s" % m["dead"])
    if m["far"] > 44 or m["lost"]: bad.append("to the air %d, lost %d" % (m["far"], m["lost"]))
    if max(m["legs"][k] for k in ("1-2", "2-3")) > 48: bad.append("legs %s" % m["legs"])
    return bad
SWIM = 32                                         # blocks: 15 s of air, 4 of them to spare
def near(s):
    """the legs a diver needs: 1-2, 2-3 and from the fourth room to its nearest neighbour"""
    return max(s.get("1-2", 99), s.get("2-3", 99), min(s.get("1-4", 99), s.get("2-4", 99), s.get("3-4", 99)))


def search(n, first=0):
    best = None
    for seed in range(first, first + n):
        rng = random.Random(seed); E = make(rng); G = {q: set() for q in NODES}
        for a, b in E: G[a].add(b); G[b].add(a)
        p = short(G, GATE, SOUTH)
        if not 9 <= len(p) - 1 <= 11 or any(i < 3 for i, _ in p): continue
        if sum(len(G[q]) >= 3 for q in p) < 4 or len(G[NORTH]) != 1: continue
        leaf = [q for q in NODES if len(G[q]) == 1 and q not in (GATE, NORTH)]
        if not 3 <= len(leaf) <= 6: continue
        for second in p[4:-3]:
            for fourth in ((0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (1, 2), (1, 5), (0, 5), (1, 1)):
                P = dict(seed=seed, edges=E, pockets=[(GATE, 1), (second, 0), (SOUTH, 1), (fourth, 2)]); s0 = swim(P)
                if near(s0) > SWIM: continue
                m = measure(P)
                if good(m): continue
                s = 3 * m["turns"] + m["forks"] + 0.5 * len(leaf) - 0.1 * max(m["legs"].values()) - 0.2 * m["far"] - 0.5 * max(0, near(s0) - 29)
                if best is None or s > best[0]: best = (s, P, m); print("seed %d score %.1f path %d turns %d forks %d far %d legs %s dead %s" % (seed, s, m["path"], m["turns"], m["forks"], m["far"], m["legs"], m["dead"]))
    return best


def load(): return json.load(open(FILE))


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]: P = load()
    else:
        b = search(*map(int, sys.argv[1:] or [20000]))
        if not b: raise SystemExit("STOP (HQ): no plan with the numbers of section 5")
        P = b[1]; json.dump(P, open(os.environ.get("LE_MAZE", FILE), "w"))
    m = measure(P); s = swim(P); print("swimming, blocks:", s); print({k: v for k, v in m.items() if k not in ("cells", "tops", "air", "deg")}); bad = good(m) + ["swimming %s" % s] * (near(s) > SWIM); print("isle_maze: " + ("OK" if not bad else "; ".join(bad)))
    E = {frozenset(map(tuple, e)) for e in P["edges"]}; pk = {tuple(n): str(k + 1) for k, (n, _) in enumerate(P["pockets"])}
    for j in range(N):
        print("  " + "".join((pk.get((i, j)) or ("#" if (i, j) in HALL else "g" if (i, j) == GOLD else "o")) + ("--" if frozenset(((i, j), (i + 1, j))) in E else "  ") for i in range(N)))
        print("  " + "".join(("|" if frozenset(((i, j), (i, j + 1))) in E else " ") + "  " for i in range(N)))
