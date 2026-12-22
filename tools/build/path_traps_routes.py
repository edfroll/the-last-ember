#!/usr/bin/env python3
"""T-039: walk-bot routes of the traps and lairs of the main path -> server/build/walk/p_*.json (tools/walkbot.py, no jumps), from
server/build/r1/path_traps.json and the blocks of the saved world (the server stopped, after `world_cache.py redo path_traps`):
  p_exit_a, p_exit_b   from the floor under the pit by the stair of the exit
                       out of the opening under the azalea -> the ground beyond, and back into the cavity
  p_tour_a, p_tour_b   in the cavity: under the pit -> the chest -> the bed of the owner -> the two notes -> under the pit
  p_scree_out          from the bottom of the washout up its stair to the ground and back
  p_round_<k>          the trail 12 cells before the trap -> 12 cells after it with the trap's cells closed (pit_a, pit_b: the cover;
                       tripwire: the string and the plate - the way round behind the posts; scree: the floor; spores: the gas box), and back
Every leg searched on the blocks (tools/build/walkcheck.py rules, every step walked back too, the edges avoided)."""
import heapq, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worldblocks, walkcheck
from walkcheck import surfaces, DIRS
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True)
M = json.load(open(os.path.join(ROOT, "server/build/r1/path_traps.json"))); PT = M["points"]
R1 = json.load(open(os.path.join(ROOT, "server/build/r1/r1.json")))
_kind = walkcheck.kind
SOFT = {"hanging_roots", "cobweb", "brown_mushroom", "red_mushroom", "moss_carpet", "light", "tripwire", "leaf_litter"}
def kind(s):
    if s is not None and s.replace("minecraft:", "").split("[")[0] in SOFT: return "air"
    return _kind(s)
walkcheck.kind = kind
OPP = {"east": "west", "west": "east", "north": "south", "south": "north"}
class Blocks:
    def __init__(self): self.w = {}
    def get(self, x, y, z):
        key = (x >> 6, z >> 6)
        if key not in self.w: self.w[key] = worldblocks.World(key[0] * 64, key[1] * 64, key[0] * 64 + 63, key[1] * 64 + 63, -64, 319, world=os.environ.get("LE_WORLD"))
        return self.w[key].get(x, y, z)
B = Blocks(); get = B.get

def c(x, z, f): return [x + 0.5, z + 0.5, float(f)]
def simplify(pts):
    """the turns and the steps, and on the straights every second cell (T-040: after a turn the bot is up to half a block off the line, the
    lane between the pit's edge and a trunk is one cell wide - with the next point 12 cells away it ran into the trunk)"""
    if len(pts) < 3: return pts
    out = [pts[0]]
    for a, b, cc in zip(pts, pts[1:], pts[2:]):
        if abs(b[0] - out[-1][0]) + abs(b[1] - out[-1][1]) >= 2 or (round(b[0] - a[0], 3), round(b[1] - a[1], 3)) != (round(cc[0] - b[0], 3), round(cc[1] - b[1], 3)) or abs((b[2] - a[2]) - (cc[2] - b[2])) > 0.01: out.append(b)
    out.append(pts[-1]); return out
def stand_at(x, z, near):
    best = None
    for s, k in surfaces(get, x, z, int(near) - 6, int(near) + 6):
        if best is None or abs(s - near) < abs(best - near): best = s
    if best is None: raise SystemExit("nowhere to stand at %d %d near %.1f" % (x, z, near))
    return (x, z, best)
def path(a, goal, closed=frozenset(), limit=200000):
    hh = lambda n: abs(n[0] - goal[0]) + abs(n[1] - goal[1])
    kinds = {a: "solid"}; prev = {a: None}; cost = {a: 0}; q = [(hh(a), 0, a)]; end = None; n_ = 0
    while q and n_ < limit:
        _, cc, (x, z, s_) = heapq.heappop(q); n_ += 1
        if cc > cost[(x, z, s_)]: continue
        if (x, z) == goal[:2] and abs(s_ - goal[2]) < 0.6: end = (x, z, s_); break
        for (dx, dz), face in DIRS.items():
            nx, nz = x + dx, z + dz
            if (nx, nz) in closed: continue
            for ns, k in surfaces(get, nx, nz, int(s_) - 3, int(s_) + 2):
                up = ns - s_
                fwd = up <= 0.5 + 1e-9 or (up <= 1.0 + 1e-9 and k == "stair:" + face)
                back = -up <= 0.5 + 1e-9 or (-up <= 1.0 + 1e-9 and kinds[(x, z, s_)] == "stair:" + OPP[face])
                if fwd and back:
                    n = (nx, nz, ns)
                    edge = sum(1 for (ex, ez) in DIRS if (nx + ex, nz + ez) in closed or
                               not any(abs(t - ns) <= 0.5 for (t, _) in surfaces(get, nx + ex, nz + ez, int(ns) - 2, int(ns) + 1)))
                    nc = cc + 1 + 0.6 * edge
                    if n not in cost or nc < cost[n]: cost[n] = nc; prev[n] = (x, z, s_); kinds[n] = k; heapq.heappush(q, (nc + hh(n), nc, n))
    if end is None: raise SystemExit("no way from %s to %s" % (a, goal))
    out = []
    while end: out.append(c(end[0], end[1], end[2])); end = prev[end]
    return out[::-1]
def via(points, closed=frozenset()):
    a = points[0]; out = [c(*a)]
    for g in points[1:]:
        seg = simplify(path(a, g, closed)); out += seg[1:]; a = (g[0], g[1], seg[-1][2])
    return out
def trail_ends(m, n=12):
    """the trail's profile n cells before and after the trap's cell"""
    a, b = m["trail"].split("-")
    a = a if a in "RWS" else int(a); b = b if b in "RWS" else int(b)
    t = [t for t in R1["trails"] if (t["a"], t["b"]) in ((a, b), (b, a))][0]
    pr = t["prof"]; cx, cz = m["cell"]
    i = min(range(len(pr)), key=lambda j: math.dist((pr[j][0] - 0.5, pr[j][1] - 0.5), (cx, cz)))
    p, q = pr[max(0, i - n)], pr[min(len(pr) - 1, i + n)]
    return stand_at(int(math.floor(p[0])), int(math.floor(p[1])), p[2]), stand_at(int(math.floor(q[0])), int(math.floor(q[1])), q[2])

routes = {}
for k in ("a", "b"):
    m = PT[k]; hs = m["hole"]
    hx = sorted(h[0] for h in hs)[len(hs) // 2]; hz = sorted(h[1] for h in hs)[len(hs) // 2]
    under = stand_at(hx, hz, m["s"] + 1 - m["fall"])
    ex = m["exit"]; be = ex["beyond"]
    beyond = stand_at(be[0], be[2], be[1])
    r = via([under, beyond]); routes["p_exit_" + k] = r + r[::-1][1:]
    ch = m["chest"]; fd = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[m["chest_face"]]
    fr = stand_at(ch[0] + fd[0], ch[2] + fd[1], ch[1])                    # the cell before the chest's face
    bed = stand_at(int(math.floor(m["bed"][0])), int(math.floor(m["bed"][2])), m["bed"][1])
    notes = [stand_at(int(math.floor(n[0])), int(math.floor(n[2])), n[1]) for n in m["notes"]]
    routes["p_tour_" + k] = via([under, fr, bed] + notes + [under])
    a, b = trail_ends(m)
    r = via([a, b], frozenset((h[0] + i, h[1] + j) for h in hs for i in (-1, 0, 1) for j in (-1, 0, 1)))       # a cell off the cover: the bot cuts corners
    routes["p_round_pit_" + k] = r + r[::-1][1:]
def AB(p, a, b):
    ax = p["ax"]; pp = (-ax[1], ax[0]); c = p["cell"]
    return (c[0] + a * ax[0] + b * pp[0], c[1] + a * ax[1] + b * pp[1])
def on(p, a, b): x, z = AB(p, a, b); return stand_at(x, z, p["feet"])
def lanes_closed(p, a_rng, b_rng): return frozenset(AB(p, a, b) for a in a_rng for b in b_rng)
# the tripwire: round behind the posts by the levelled way (b = 4..5 on the side `around`)
t = PT["tripwire"]; ar = 1 if t["around_cells"][0] == list(AB(t, -2, 4)) else -1
closed = frozenset([(w[0], w[2]) for w in t["wire"]] + [(h[0], h[2]) for h in t["hooks"]] + [tuple(p) for p in t["posts"]])
r = via([on(t, -6, 0), on(t, -2, 4 * ar), on(t, 2, 4 * ar), on(t, 6, 0)], closed); routes["p_round_tripwire"] = r + r[::-1][1:]
# the scree: by the edge lane -sd, the floor and a cell before and after it on its lanes closed (the bot cuts corners)
s_ = PT["scree"]; sd = s_["side"]
r = via([on(s_, -5, 0), on(s_, -3, -sd), on(s_, 3, -sd), on(s_, 5, 0)], lanes_closed(s_, range(-2, 3), (0, sd)))
routes["p_round_scree"] = r + r[::-1][1:]
bot = stand_at(s_["floor"][1][0], s_["floor"][1][1], s_["bottom"] + 1)
o = s_["out"][-1]; top = stand_at(o[0], o[1], o[2])
r = via([bot, top]); routes["p_scree_out"] = r + r[::-1][1:]
# the spore stumps: by the lane b = 1 (the gas box: the lanes -1..0, a -3..3; a cell more closed before and after)
g = PT["spores"]
r = via([on(g, -6, 0), on(g, -4, 1), on(g, 4, 1), on(g, 6, 0)], lanes_closed(g, range(-4, 5), (-1, 0)))
routes["p_round_spores"] = r + r[::-1][1:]

for f_ in os.listdir(OUT):
    if f_.startswith("p_") and f_.endswith(".json"): os.remove(os.path.join(OUT, f_))
for n, pts in routes.items():
    s0 = pts[0]
    json.dump(dict(start=[s0[0], s0[2], s0[1]], points=[[p[0], p[1], p[2]] for p in pts[1:]]), open(os.path.join(OUT, n + ".json"), "w"))
    print(n, len(pts), "points")
