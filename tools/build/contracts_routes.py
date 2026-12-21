#!/usr/bin/env python3
"""T-037: walk-bot routes of the R1 contracts -> server/build/walk/k_*.json (tools/walkbot.py), searched on the blocks of the saved world
(tools/build/worldblocks.py; run after a save, the server stopped or the chunks saved) with the rules of tools/build/walkcheck.py and
the A* of tools/build/bands_routes.py (every step walked back too; with jumps: a step up of a full block allowed, counted):
  k_mill       the street of Heather -> the path of T-037b -> the mill's door (the bait) (no jumps)
  k_burrow     the mill's door (the bait) -> the graded way -> the burrow's floor (no jumps)
  k_circle     the bait -> the ritual circle by the miller's house -> the house's door (no jumps)
  k_bank       the boardwalk's cell of the fens nearest the pool -> the bank of the remains bait (no jumps)
  k_branch     the bank -> the last clue of the branch b (the fens' natural ground: jumps allowed)
  k_leshy      the T-022 trail by the Leshy's way -> along its clues -> the glade -> both braziers (jumps allowed: natural ground)
  each with a *_b route back (its own way).
  python3 tools/build/contracts_routes.py"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ast, heapq
import worldblocks
from walkcheck import surfaces, clear_step, DIRS
# the A* and its helpers of tools/build/bands_routes.py (only its functions: the module itself searches the band's routes when imported)
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bands_routes.py")).read()
_m = ast.Module(body=[n for n in ast.parse(_src).body if isinstance(n, ast.FunctionDef) and n.name in
                      ("path", "tight", "simplify", "feet", "nowater", "ground")], type_ignores=[])
OPP = {"east": "west", "west": "east", "north": "south", "south": "north"}
exec(compile(_m, "bands_routes.py", "exec"))
_simplify = simplify


def simplify(pts):
    """bands_routes.simplify, but a step up or down of more than half a block keeps its own two points (the walker jumps per point)"""
    cuts = sorted({0, len(pts) - 1} | {j for i in range(1, len(pts)) if abs(pts[i][2] - pts[i - 1][2]) > 0.5 for j in (i - 1, i)})
    out = [pts[0]]
    for a_, b_ in zip(cuts, cuts[1:]): out += _simplify(pts[a_:b_ + 1])[1:]
    return out


def room(get, x, z, s):
    """air over a standing place up to the head of a jump (feet + 3.05; leaves and logs of a crown count): a jump needs it at both ends"""
    for y in range(int(math.floor(s + 1.8)), int(math.floor(s + 3.05)) + 1):
        b = (get(x, y, z) or "minecraft:air").split("[")[0]
        if b not in ("minecraft:air", "minecraft:short_grass", "minecraft:fern", "minecraft:tall_grass", "minecraft:leaf_litter",
                     "minecraft:dead_bush") and "flower" not in b: return False
    return True


def check_jumps(get, seg):
    for p, q in zip(seg, seg[1:]):
        if abs(q[2] - p[2]) > 0.5:
            for c in (p, q):
                if not room(get, int(math.floor(c[0])), int(math.floor(c[1])), c[2]): return (int(math.floor(c[0])), int(math.floor(c[1])), c[2])
    return None
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True)
R1 = os.path.join(ROOT, "server/build/r1")
C = json.load(open(os.path.join(R1, "contracts.json"))); H = json.load(open(os.path.join(R1, "heather.json")))
RJ = json.load(open(os.path.join(R1, "r1.json")))
routes = {}; jumpy = {}


def chain(name, box, lo, hi, wps, jumps=False, over=None):
    """a route through the waypoints (x, z, feet or None) in order, and back through the same waypoints reversed"""
    W = worldblocks.World(box[0], box[1], box[2], box[3], lo, hi); go = nowater(W, over)
    def run(ws):
        pts = []; cur = ws[0]; nj_all = 0
        if cur[2] is None: cur = (cur[0], cur[1], feet(ground(W), cur[0], cur[1], lo, hi))
        for g in ws[1:]:
            seg, nj = path(go, cur, g, box, jumps=False)
            if seg is None and jumps:
                bad = set()
                for _ in range(30):                # a jump under a crown: that place is no way, search again
                    g2 = (lambda x, y, z, go=go, bad=frozenset(bad): "minecraft:barrier" if (x, z) in bad and y >= cur[2] - 6 else go(x, y, z))
                    seg, nj = path(g2, cur, g, box, jumps=True)
                    if seg is None: break
                    c = check_jumps(go, seg)
                    if c is None: break
                    bad.add(c[:2]); seg = None
            if seg is None: raise SystemExit("%s: no way %s -> %s" % (name, cur, g))
            nj_all += nj
            pts += seg if not pts else seg[1:]; cur = (int(seg[-1][0] - 0.5), int(seg[-1][1] - 0.5), seg[-1][2])
        return pts, nj_all
    pts, nj = run(wps)
    if nj and not jumps: raise SystemExit("%s: jumps on a no-jump route" % name)
    routes[name] = simplify(pts); jumpy[name] = jumps
    end = (int(pts[-1][0] - 0.5), int(pts[-1][1] - 0.5), pts[-1][2])
    st = (int(pts[0][0] - 0.5), int(pts[0][1] - 0.5), pts[0][2])
    back, nb = run([end] + list(wps[1:-1])[::-1] + [st])
    routes[name + "_b"] = simplify(back); jumpy[name + "_b"] = jumps
    print("%s: %d cells, %d jump steps; back %d cells, %d jump steps" % (name, len(pts), nj, len(back), nb))


# ---- the wolf: the street nearest the mill -> the bait -> the burrow
w = C["wolf"]; bx, by, bz = w["bait"]; ex, ez = w["entry"]; lx, ly, lz = w["lair"]
mp = w["mill_path"]; sx, sz, sv = mp["start"]
st = min(H["street"], key=lambda c: math.hypot(c[0] - sx, c[1] - sz))       # the street's centre cell the path of T-037b starts by
box = (min(st[0], bx, lx) - 30, min(st[1], bz, lz) - 30, max(st[0], bx, lx) + 30, max(st[1], bz, lz) + 30)
# T-037b: the path of the step from the street of Heather to the cell west of the bait, then the graded way of T-037 (no jumps)
chain("k_mill", box, 60, 130, [(st[0], st[1], st[2] / 2 + 1), (bx, bz, float(by) + 0.5)])
chain("k_burrow", box, 60, 130, [(bx, bz, float(by) + 0.5), (lx, lz, float(ly))])
cx, cy, cz = w["circle"]; dx, dz = w["door"]
box = (min(bx, int(cx), dx) - 10, min(bz, int(cz), dz) - 10, max(bx, int(cx), dx) + 10, max(bz, int(cz), dz) + 10)
chain("k_circle", box, 60, 130, [(bx, bz, float(by)), (int(math.floor(cx)), int(math.floor(cz)), None), (dx - 1, dz, None)])
# ---- the womb: the deck's cell -> the bait bank -> the branch b clue
m = C["womb"]; dk = m["deck_cell"]; mb = m["bait"]; b2 = m["branch_b"][-1]
box = (min(dk[0], mb[0], b2[0]) - 12, min(dk[1], mb[2], b2[2]) - 12, max(dk[0], mb[0], b2[0]) + 12, max(dk[1], mb[2], b2[2]) + 12)
chain("k_bank", box, m["W"] - 10, m["W"] + 20, [(dk[0], dk[1], None), (mb[0], mb[2], float(mb[1]))])
chain("k_branch", box, m["W"] - 10, m["W"] + 20, [(mb[0], mb[2], float(mb[1])), (b2[0], b2[2], float(b2[1]))], jumps=True)
# ---- the leshy: the trail -> its clues -> the glade -> both braziers (the brazier's cell is solid: the cell west of it)
l = C["leshy"]; ts = l["trail_start"]; t0 = min((c for t in RJ["trails"] for c in t["cells"]), key=lambda c: math.hypot(c[0] - ts[0], c[1] - ts[1]))
cl = l["clues"]; br = l["braziers"]; r = l["rect"]
wps = [(t0[0], t0[1], None)] + [(c[0], c[2], float(c[1])) for c in cl] + [(b[0] + 1, b[2], None) for b in br]
box = (min(t0[0], r[0]) - 12, min(t0[1], r[1]) - 12, max(t0[0], r[2]) + 12, max(t0[1], r[3]) + 12)
W = worldblocks.World(box[0], box[1], box[2], box[3], l["L"] - 30, l["L"] + 40)
wps = [p if p[2] is not None or p is wps[0] else (p[0], p[1], feet(nowater(W), p[0], p[1], l["L"] - 4, l["L"] + 6, near=l["L"] + 1)) for p in wps]
chain("k_leshy", box, l["L"] - 30, l["L"] + 40, wps, jumps=True)
for f_ in os.listdir(OUT):
    if f_.endswith(".json") and f_[:-5].removesuffix("_b") in ("k_mill", "k_burrow", "k_circle", "k_bank", "k_branch", "k_leshy"): os.remove(os.path.join(OUT, f_))
for n, p in routes.items():
    s = p[0]
    json.dump(dict(start=[s[0], s[2], s[1]], points=[list(q) for q in p[1:]], jumps=jumpy[n]), open(os.path.join(OUT, n + ".json"), "w"))
print("routes:", " ".join("%s%s" % (n, "(j)" if jumpy[n] else "") for n in routes))
