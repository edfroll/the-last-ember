#!/usr/bin/env python3
"""T-057: walk-bot routes of the living White Silence -> server/build/walk/z_*.json (tools/walkbot.py --jump), searched on the blocks of the saved
world (tools/build/worldblocks.py; after a save):
  z_camp1..5   from the nearest bonfire to the note of the camp and (_b) back; z_sword9..11 the same for the swords (their notes)
  z_field      over the Field from the south to the north, z_field_b back
A* over standing places: a step up of a block is a jump (cost 4), a fall of at most 3; powder snow, crowns, water, the thin ice and the campfires
are no ground. Usage: python3 tools/build/silence_routes.py [filter]"""
import heapq, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worldblocks
from walkcheck import PASS
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True)
M = json.load(open(os.path.join(ROOT, "server/build/r3/silence.json"))); R3 = json.load(open(os.path.join(ROOT, "server/build/r3/r3.json"))); FIRE = {b[0]: b[2:5] for b in R3["bonfires"]}
THIN = {(x, z) for h in M["holes"].values() for x in range(h["box"][0] - 1, h["box"][2] + 2) for z in range(h["box"][1] - 1, h["box"][3] + 2)}
KIND = {}
def top(s):
    """the height of the collision of a block: 0 none, 0.125..1, 1.5 a fence, None: not to be stood on or walked through"""
    if s in KIND: return KIND[s]
    n = (s or "air").replace("minecraft:", ""); b = n.split("[")[0]
    if n.startswith("snow[") or n == "snow": v = (int(n.split("layers=")[1][0]) - 1) / 8 if "layers=" in n else 0.0
    elif b in ("powder_snow", "water", "campfire", "soul_campfire", "sweet_berry_bush", "cobweb") or "leaves" in b: v = None
    elif b in ("air", "cave_air") or any(b.startswith(p) or p in b for p in PASS if p != "air"): v = 0.0
    elif b.endswith("_slab") and "type=bottom" in n: v = 0.5
    elif b.endswith("carpet"): v = 0.0625
    elif "fence" in b or b.endswith("_wall"): v = 1.5
    else: v = 1.0
    KIND[s] = v; return v
class Ground:
    def __init__(self, box): self.W = worldblocks.World(*box, 56, 140); self.box = box; self.c = {}
    def feet(self, x, z):
        """the standing levels of a column"""
        if (x, z) in self.c: return self.c[(x, z)]
        o = []; T = [top(self.W.get(x, y, z)) for y in range(56, 135)]
        for i in range(1, len(T) - 3):
            t = T[i]
            if t in (None, 1.5): continue
            if t == 0:
                if T[i - 1] != 1.0: continue
                s = 0.0
            elif t < 1: s = t
            else: continue
            if any(q is None or q > 0 for q in T[i + 1:i + (3 if s > 0.2 else 2)]): continue
            if (x, z) in THIN and 62 <= 56 + i <= 63: continue
            o.append(56 + i + s)
        self.c[(x, z)] = o; return o
    def free(self, x, z, a, b): return all(top(self.W.get(x, y, z)) == 0 for y in range(math.floor(a), math.ceil(b)))
def path(G, a, goal, far):
    """from a to a cell not farther than `far` from the goal (x, z, feet)"""
    x1, z1, x2, z2 = G.box; hh = lambda n: max(0, math.hypot(n[0] - goal[0], n[1] - goal[1]) - far); prev, cost, q = {a: None}, {a: 0}, [(hh(a), 0, a)]
    while q:
        _, c, n = heapq.heappop(q)
        if c > cost[n]: continue
        x, z, s = n
        if math.hypot(x - goal[0], z - goal[1]) <= far and abs(s - goal[2]) < 1.6:
            o = []
            while n: o.append(n); n = prev[n]
            return o[::-1]
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            if not (x1 < nx < x2 and z1 < nz < z2): continue
            for t in G.feet(nx, nz):
                up = t - s
                if up > 1.01 or up < -3 or not G.free(*((x, z) if up > 0 else (nx, nz)), max(s, t) + 0.01 if up else s + 0.5, max(s, t) + 1.8): continue
                m = (nx, nz, t); d = c + 1 + (4 if up > 0.6 else 0) + (1 if up < -1.01 else 0) + 0.3 * sum(not G.feet(nx + i, nz + j) for i in (-1, 1) for j in (-1, 1))
                if d < cost.get(m, 1e9): cost[m] = d; prev[m] = n; heapq.heappush(q, (d + hh(m), d, m))
    return None
def thin(p):
    """a point at every turn, at every step up and at every sixth cell"""
    o = [p[0]]; last = 0
    for i in range(1, len(p) - 1):
        a, b, c = p[i - 1:i + 2]
        if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]) or abs(c[2] - b[2]) > 0.6 or abs(b[2] - a[2]) > 0.6 or i - last >= 6: o.append(b); last = i
    return o + [p[-1]]
def save(n, p):
    q = [[c[0] + 0.5, c[1] + 0.5, c[2]] for c in thin(p)]; json.dump(dict(start=[q[0][0], q[0][2] + 0.1, q[0][1]], points=q[1:]), open(os.path.join(OUT, n + ".json"), "w")); print(f"{n}: {len(p)} cells, {sum(b[2] - a[2] > 0.6 for a, b in zip(p, p[1:]))} jumps up")
def at(G, x, z, y):
    b = min(((abs(f - y) + math.hypot(i, j), (x + i, z + j, f)) for i in range(-3, 4) for j in range(-3, 4) for f in G.feet(x + i, z + j)), default=None); return b and b[1]
def main():
    pick = sys.argv[1:]; bad = 0; jobs = []; goals = {f"camp{k}": c["note"]["stand"] for k, c in M["camps"].items()}; goals.update({f"sword{k}": s["note"]["stand"] for k, s in M["sword_points"].items()})
    for n, q in goals.items():
        b = min(FIRE.values(), key=lambda f: math.hypot(f[0] - q[0], f[2] - q[2])); d = math.hypot(q[0] - b[0], q[2] - b[2]); r = 5 / d; jobs.append((n, (round(b[0] + (q[0] - b[0]) * r), round(b[2] + (q[2] - b[2]) * r), b[1]), (q[0], q[2], q[1])))
    f = M["boxes"]["field"]; jobs.append(("field", (-470, f[3] - 2, None), (-470, f[1] + 3, None)))
    for n, a, g in jobs:
        if pick and not any(p in n for p in pick): continue
        m = 60; G = Ground((min(a[0], g[0]) - m, min(a[1], g[1]) - m, max(a[0], g[0]) + m, max(a[1], g[1]) + m)); a = a if a[2] is not None else (a[0], a[1], G.feet(a[0], a[1])[-1]); g = g if g[2] is not None else (g[0], g[1], G.feet(g[0], g[1])[-1])
        s = at(G, *a); e = at(G, *g); p = s and e and path(G, s, e, 1.2); r = p and path(G, p[-1], s, 1.2)
        if not p or not r: bad += 1; print(f"{n}: NO WAY {'there' if not p else 'back'} from {s} to {e}"); continue
        save("z_" + n, p); save(f"z_{n}_b", r)
    sys.exit(1 if bad else 0)
if __name__ == "__main__": main()
