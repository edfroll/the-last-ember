#!/usr/bin/env python3
"""T-048: where a player can get to, for the checks of the tunnel, the climb and the grotto (tunnel_check.py, climb_check.py, ice_check.py) and
the bot's routes (passes_routes.py): standing places over the blocks of the world (walkcheck.surfaces), steps of half a block, jumps of a block,
falls, ladders.

  N = Nav(get, (x1, z1, x2, z2), y1, y2); N.moves(n, jump, fall) -> (cell, how); N.reach(starts, jump, fall); N.route(a, b, avoid) - without jumps,
  both ways, by the ladders"""
import heapq, math, os, sys
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walkcheck as WC
FREE = ("vine", "roots", "hook", "glow_lichen", "ladder", "moss_carpet", "cobweb", "light")
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); BACK = {"west": (1, 0), "east": (-1, 0), "north": (0, 1), "south": (0, -1)}


class Nav:
    def __init__(self, get, box, y1, y2, water=False):
        self.raw = get; self.box, self.y1, self.y2 = box, y1, y2; self.S = {}; self.wet = water
    def get(self, x, y, z):
        s = self.raw(x, y, z) or "minecraft:air"; n = s.split("[")[0]
        return "minecraft:air" if any(k in n for k in FREE) or n == "minecraft:water" else s
    def name(self, x, y, z): return (self.raw(x, y, z) or "minecraft:air").split("[")[0][10:]
    def at(self, x, z):
        """the heights of the feet in this column"""
        if (x, z) not in self.S:
            b = self.box; self.S[(x, z)] = [s for s, _ in WC.surfaces(self.get, x, z, self.y1, self.y2)] if b[0] <= x <= b[2] and b[1] <= z <= b[3] else []
        return self.S[(x, z)]
    def free(self, x, z, a, b): return all(WC.kind(self.get(x, y, z)) == "air" for y in range(math.ceil(a - 1e-9), math.floor(b - 1e-9) + 1))
    def stair(self, x, y, z):
        s = self.get(x, y, z); return s.split("facing=")[1].split(",")[0].split("]")[0] if "_stairs" in s and "half=bottom" in s else None
    def ladder(self, x, y, z): return self.name(x, y, z) == "ladder"
    def moves(self, n, jump=1.0, fall=3.0):
        x, z, s = n; L = []
        for dx, dz in N4:
            X, Z = x + dx, z + dz; up = [t for t in self.at(X, Z) if t <= s + 1e-6 + max(1.0, jump)]
            for t in up:
                d = t - s
                if d > 0.5 + 1e-6:                                              # a stair entered from its low side is a walk
                    st = self.stair(X, math.ceil(t) - 1, Z); walk = d <= 1 and st == WC.DIRS[(dx, dz)]
                    if not walk and d > jump + 1e-6: continue
                    if self.free(x, z, s, s + d + 1.8) and self.free(X, Z, t, t + 1.8): L.append(((X, Z, t), "walk" if walk else "jump"))
                elif d >= -fall - 1e-6:
                    if self.free(X, Z, t, max(s, t) + 1.8): L.append(((X, Z, t), "walk" if d >= -1.0 - 1e-6 else "ladder" if self.ladder(X, math.floor(s) - 1, Z) else "fall"))
        for y in (math.floor(s), math.floor(s) - 1):                             # ladders: the column under or over this place
            if self.ladder(x, y, z):
                a = y
                while self.ladder(x, a - 1, z): a -= 1
                e = y
                while self.ladder(x, e + 1, z): e += 1
                for t in self.at(x, z):
                    if abs(t - a) < 1.01 and t != s: L.append(((x, z, t), "ladder"))
                f = next((v for k, v in BACK.items() if "facing=" + k in self.raw(x, a, z)), None)
                if f:
                    for X, Z in [(x + i, z + j) for i, j in N4]:                     # off its head to any side (the step of 0.6 helps)
                        for t in self.at(X, Z):
                            if abs(t - (e + 1)) < 0.51 and self.free(x, z, e + 1, e + 2.8): L.append(((X, Z, t), "ladder"))
                break
        for dx, dz in N4:                                                       # over the edge of a hatch: onto the ladder and down
            X, Z = x + dx, z + dz; y = math.floor(s) - 1
            if self.ladder(X, y, Z) and self.free(X, Z, s, s + 1.8) and not self.ladder(X, y + 1, Z):
                a = y
                while self.ladder(X, a - 1, Z): a -= 1
                for t in self.at(X, Z):
                    if abs(t - a) < 1.01: L.append(((X, Z, t), "ladder"))
        return L
    def near(self, x, y, z):
        c = self.at(x, z)
        if not c: raise SystemExit("no place to stand at %d %s %d" % (x, y, z))
        return (x, z, min(c, key=lambda s: abs(s - y)))
    def reach(self, starts, jump=1.0, fall=3.0, stop=None):
        seen = {s: None for s in starts}; q = deque(starts)
        while q:
            n = q.popleft()
            if stop and stop(n): continue
            for m, how in self.moves(n, jump, fall):
                if m not in seen: seen[m] = (n, how); q.append(m)
        return seen
    def route(self, a, b, avoid=(), cost=None):
        """without jumps, every step works both ways: a step of half a block or a stair, a ladder"""
        def ok(n, m, how): return how in ("walk", "ladder") and (how == "ladder" or abs(m[2] - n[2]) <= 0.5 + 1e-6 or any(k == n and h == "walk" for k, h in self.moves(m, 0.5, 1.0)))
        d = {a: 0}; p = {}; q = [(0, a)]; av = set(avoid)
        while q:
            c, n = heapq.heappop(q)
            if n == b:
                out = [n]
                while n in p: n = p[n]; out.append(n)
                return out[::-1]
            if c > d[n]: continue
            for m, how in self.moves(n, 0.5, 1.0):
                if (m[0], m[1]) in av or not ok(n, m, how): continue
                e = c + (3 if how == "ladder" else 1) + (cost(m) if cost else 0)
                if e < d.get(m, 1e9): d[m] = e; p[m] = n; heapq.heappush(q, (e, m))
        raise SystemExit("no way without jumps from %s to %s" % (a, b))


class Report:
    def __init__(self, name): self.name = name; self.bad = 0
    def __call__(self, ok, t): self.bad += not ok; print(("ok   " if ok else "FAIL ") + t); return ok
    def end(self): print("%s_check: %s" % (self.name, "OK" if not self.bad else "%d FAILED" % self.bad)); sys.exit(self.bad > 0)


def fire_blocks(x, y, z, variant, r=3):
    """T-053: {cell: [names]}: what the datapack builds of a bonfire at its hearth (bonfire/gen/build_<variant>_r<r>, then lit_ or unlit_): a world that has lived has it over the blocks of the step"""
    F, O = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "datapack/data/last_ember/function/bonfire/gen"), {}
    v = lambda t, o: o + int(t[1:] or 0)
    for f in ("build_%s_r%d" % (variant, r), "lit_r%d" % r, "unlit_r%d" % r):
        for l in open(os.path.join(F, f + ".mcfunction"), encoding="utf-8"):
            a = l.split()
            if a and a[0] == "setblock": O.setdefault((v(a[1], x), v(a[2], y), v(a[3], z)), []).append(a[4].split("[")[0].split("{")[0])
            elif a and a[0] == "fill": [O.setdefault((X, Y, Z), []).append(a[7].split("[")[0].split("{")[0]) for X in range(v(a[1], x), v(a[4], x) + 1) for Y in range(v(a[2], y), v(a[5], y) + 1) for Z in range(v(a[3], z), v(a[6], z) + 1)]
    return O
def written(rep, name, parts, get, out, fire=None):
    """the world against the list of the step: nothing changed outside its cells (the scans before and after), every listed block is there.
    fire = (x, y, z, variant): a bonfire on the place: the blocks the datapack has built of it are right too"""
    import numpy as np
    from scanio import Scan
    Q = {}
    if not os.path.exists(os.path.join(out, name + ".txt")):        # T-053: the archive of the world keeps no list
        print("  --   the listed blocks are not compared: no server/build/r2/%s.txt (tools/build/%s_build.py writes it, the world stays as it is)" % (name, name)); return Q
    for l in open(os.path.join(out, name + ".txt"), encoding="utf-8"):
        a = l.split(None, 3)
        if len(a) == 4: Q[(int(a[0]), int(a[1]), int(a[2]))] = a[3].strip()
    cols = {(x, z) for x, y, z in Q}; n = far = 0
    if not all(os.path.exists(os.path.join(out, p + e)) for p in parts for e in ("_pre.bin", "_post.bin")): print("  --   no scans before and after the step here: the columns outside are not compared"); parts = []
    for p in parts:
        A, C = Scan(os.path.join(out, p + "_pre.bin")), Scan(os.path.join(out, p + "_post.bin")); D = (A.ground != C.ground) | (A.top != C.top) | (A.water != C.water); n += int(D.sum())
        far += sum((int(x) + A.x0, int(z) + A.z0) not in cols for z, x in zip(*np.nonzero(D)))
    if parts: rep(far == 0, "columns changed by this run: %d (0 on a repeat); changed without a block of the step: %d" % (n, far))
    nm = lambda s: (s or "minecraft:air").split("[")[0].split("{")[0]; fb = fire_blocks(*fire) if fire else {}
    w = [(q, s, get(*q)) for q, s in Q.items() if nm(get(*q)) != nm(s) and nm(get(*q)) not in fb.get(q, ()) and (nm(s), nm(get(*q))) not in (("minecraft:air", "minecraft:vine"), ("minecraft:air", "minecraft:snow"))]      # (vines grow in the running world, in the cold it snows)
    rep(not w, "the world holds the %d listed blocks (%d differ %s)" % (len(Q), len(w), w[:3])); return Q
