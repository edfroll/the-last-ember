#!/usr/bin/env python3
"""T-035: walk-bot routes of the Sword in the Poplars and the Burnt Watchtower -> server/build/walk/l_*.json (tools/walkbot.py), searched
on the blocks of the saved world (tools/build/worldblocks.py; run after a save) with the rules of tools/build/walkcheck.py (every step
walked back too):
  l_poplar     from the cell of the trail Refuge -> Circle of the Weepers nearest the glade, over the natural ground (hill country: steps
               of a full block need a jump; tools/build/landmarks_walk.sh runs it with --jump, the count reported) to the note; l_poplar_b
               back
  l_watch      from the trail to the mouth of the Dragon Ridge (T-031: its cell nearest the hill) over the natural ground (--jump) to the
               foot of the serpentine; l_watch_b back
  l_watch_up   the serpentine, the doorway, the stair, the view step on the platform (no jumps); l_watch_down back"""
import heapq, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worldblocks
from walkcheck import surfaces, clear_step, DIRS
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True)
R1 = os.path.join(ROOT, "server/build/r1")
M = json.load(open(os.path.join(R1, "landmarks.json"))); H = json.load(open(os.path.join(R1, "heather.json"))); RJ = json.load(open(os.path.join(R1, "r1.json")))
OPP = {"east": "west", "west": "east", "north": "south", "south": "north"}

def path(get, a, goal, box, jumps=False):
    """A* over standing places from a = (x, z, feet) to goal = (x, z, feet or None); jumps: a step up of a full block allowed (cost 3)"""
    bx1, bz1, bx2, bz2 = box
    hh = lambda n: abs(n[0] - goal[0]) + abs(n[1] - goal[1])
    kinds = {a: "solid"}; prev = {a: None}; cost = {a: 0}; q = [(hh(a), 0, a)]; end = None
    while q:
        _, cc, (x, z, s_) = heapq.heappop(q)
        if cc > cost[(x, z, s_)]: continue
        if (x, z) == goal[:2] and (goal[2] is None or abs(s_ - goal[2]) < 0.6): end = (x, z, s_); break
        for (dx, dz), face in DIRS.items():
            nx, nz = x + dx, z + dz
            if not (bx1 <= nx <= bx2 and bz1 <= nz <= bz2): continue
            for ns, k in surfaces(get, nx, nz, int(s_) - 4, int(s_) + 2):
                up = ns - s_
                fwd = up <= 0.5 + 1e-9 or (up <= 1.0 + 1e-9 and k == "stair:" + face)
                back = -up <= 0.5 + 1e-9 or (-up <= 1.0 + 1e-9 and kinds[(x, z, s_)] == "stair:" + OPP[face])
                jump = jumps and not fwd and up <= 1.0 + 1e-9 or jumps and not back and -up <= 1.0 + 1e-9
                if (fwd and back) or jump:
                    if up < -3 or not clear_step(get, x, z, s_, nx, nz, ns): continue
                    n = (nx, nz, ns); nc = cc + 1 + (3 if jump and not (fwd and back) else 0)
                    if n not in cost or nc < cost[n]: cost[n] = nc; prev[n] = (x, z, s_); kinds[n] = k; heapq.heappush(q, (nc + hh(n), nc, n))
    if end is None: raise SystemExit("no way from %s to %s" % (a, goal))
    out = []
    while end: out.append([end[0] + 0.5, end[1] + 0.5, end[2]]); end = prev[end]
    return out[::-1]

def simplify(pts):
    if len(pts) < 3: return pts
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        if (round(b[0] - a[0], 3), round(b[1] - a[1], 3)) != (round(c[0] - b[0], 3), round(c[1] - b[1], 3)) or abs((b[2] - a[2]) - (c[2] - b[2])) > 0.01: out.append(b)
    out.append(pts[-1]); return out

def feet(get, x, z, lo, hi, near=None):
    """the standing level in a column (the highest, or the one nearest to `near`: the ground, not a lantern or a sign over it)"""
    s = surfaces(get, x, z, lo, hi)
    if not s: return None
    return (min(s, key=lambda q: abs(q[0] - near)) if near is not None else max(s))[0]

def nowater(Wb):
    def go(x, y, z):
        s = Wb.get(x, y, z)
        if s and (s.startswith("minecraft:water") or "leaves" in s.split("[")[0]): return "minecraft:barrier"
        return s
    return go

routes = {}
# ---- the Sword in the Poplars: the trail -> the note
pp = M["poplar"]; L = pp["L"]; st = M["swords"]["1"]["note"]["stand"]
tr = [t for t in RJ["trails"] if t["a"] == "R" and t["b"] == 6][0]["cells"]
t0 = min(tr, key=lambda c: math.hypot(c[0] - st[0], c[1] - st[2]))
box = (min(t0[0], st[0]) - 14, min(t0[1], st[2]) - 6, max(t0[0], st[0]) + 14, max(t0[1], st[2]) + 6)
Wp = worldblocks.World(box[0], box[1], box[2], box[3], 80, L + 30); go = nowater(Wp)
a = (t0[0], t0[1], feet(go, t0[0], t0[1], 80, L + 10))
seg = path(go, a, (st[0], st[2], float(st[1])), box, jumps=True)
routes["l_poplar"] = simplify(seg); routes["l_poplar_b"] = routes["l_poplar"][::-1]
# ---- the Watchtower: the trail to the mouth -> the foot of the serpentine (natural ground), then up
tw = M["tower"]; wpath = M["watch"]["path"]; foot = wpath[-1]
trail = [c for c in H["trail"]]
c0 = min(trail, key=lambda c: math.hypot(c[0] - foot[0], c[1] - foot[1]))
box = (min(c0[0], foot[0]) - 30, min(c0[1], foot[1]) - 12, max(c0[0], foot[0]) + 30, max(c0[1], foot[1]) + 12)
Ww = worldblocks.World(box[0], box[1], box[2], box[3], 40, 140); go = nowater(Ww)
a = (c0[0], c0[1], feet(go, c0[0], c0[1], 40, 140, near=c0[2] / 2.0))      # heather.json trail: [x, z, feet in half blocks]
ff = feet(go, foot[0], foot[1], 40, 140, near=foot[2] / 2.0)
seg = path(go, a, (foot[0], foot[1], ff), box, jumps=True)
routes["l_watch"] = simplify(seg)
seg = path(go, (foot[0], foot[1], ff), a, box, jumps=True)          # its own way back (up the ridge: the reversed way down has drops)
routes["l_watch_b"] = simplify(seg)
cx, cz = tw["c"]; R_ = 58
Wt = worldblocks.World(cx - R_, cz - R_ + 4, cx + R_, cz + R_ + 4, 60, tw["platform_feet"] + 6)
vx, vz = tw["view"]
seg = path(Wt.get, (foot[0], foot[1], ff), (vx, vz, tw["platform_feet"] + 0.5), (cx - R_, cz - R_ + 4, cx + R_, cz + R_ + 4))
routes["l_watch_up"] = simplify(seg)
seg = path(Wt.get, (vx, vz, tw["platform_feet"] + 0.5), (foot[0], foot[1], ff), (cx - R_, cz - R_ + 4, cx + R_, cz + R_ + 4))
routes["l_watch_down"] = simplify(seg)
for f_ in os.listdir(OUT):
    if f_.startswith("l_") and f_.endswith(".json"): os.remove(os.path.join(OUT, f_))
for n, p in routes.items():
    s = p[0]
    json.dump(dict(start=[s[0], s[2], s[1]], points=[list(q) for q in p[1:]]), open(os.path.join(OUT, n + ".json"), "w"))
    print(n, len(p), "points, %d cells" % len(p))
