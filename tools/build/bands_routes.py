#!/usr/bin/env python3
"""T-036: walk-bot routes of the band's camps, its traces and the Mill of One-Hand -> server/build/walk/b_*.json (tools/walkbot.py),
searched on the blocks of the saved world (tools/build/worldblocks.py; run after a save, the server stopped or the chunks saved) with the
rules of tools/build/walkcheck.py (every step walked back too; with jumps: a step up of a full block allowed, counted):
  b_mill        from the nearest cell of a T-022 trail over the natural ground and the ravine's bank to the slot behind the wheel (jumps)
  b_cellar      the slot -> the passage -> the cellar -> the secret room (the bin pushed aside: the walk script opens it) -> the ladder ->
                up through the hatch (a ladder point of the walkbot) -> the mill's floor (no jumps); b_cellar_b back (down the ladder)
  b_camp<k>     from the nearest trail cell to the band's point by the camp's fire / table (jumps); b_camp<k>_b back; b_camp3 (T-036b)
                along the band's footpath, only its strip walkable, no jumps
  b_trace<n>    from the nearest trail cell to the trace (no jumps; a trace that needs a jump says so and gets them)
  python3 tools/build/bands_routes.py"""
import heapq, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worldblocks
from walkcheck import surfaces, clear_step, DIRS
import mill_build as MB
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True)
R1 = os.path.join(ROOT, "server/build/r1")
M = json.load(open(os.path.join(R1, "bands.json"))); RJ = json.load(open(os.path.join(R1, "r1.json")))
S = M["sites"]; MP = M["mill"]
OPP = {"east": "west", "west": "east", "north": "south", "south": "north"}
TRAIL = [tuple(c[:2]) for t in RJ["trails"] for c in t["cells"]]


def path(get, a, goal, box, jumps=False):
    """A* over standing places from a = (x, z, feet) to goal = (x, z, feet or None); jumps: a step of a full block allowed (cost 3)"""
    bx1, bz1, bx2, bz2 = box
    hh = lambda n: abs(n[0] - goal[0]) + abs(n[1] - goal[1])
    kinds = {a: "solid"}; prev = {a: None}; cost = {a: 0}; q = [(hh(a), 0, a)]; end = None; nj = {a: 0}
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
                    n = (nx, nz, ns); j = 0 if (fwd and back) else 1; nc = cc + 1 + 3 * j + 2 * tight(get, nx, ns, nz)
                    if n not in cost or nc < cost[n]:
                        cost[n] = nc; prev[n] = (x, z, s_); kinds[n] = k; nj[n] = nj[(x, z, s_)] + j; heapq.heappush(q, (nc + hh(n), nc, n))
    if end is None: return None, 0
    out = []; e = end
    while e: out.append([e[0] + 0.5, e[1] + 0.5, e[2]]); e = prev[e]
    return out[::-1], nj[end]


def tight(get, x, s, z):
    """the cell has a trunk, a wall or a bush beside it at the body's height (the bot is 0.6 wide and cuts corners): a small cost"""
    y = int(math.floor(s))
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for yy in (y, y + 1):
            b = get(x + dx, yy, z + dz) or "minecraft:air"
            n = b.split("[")[0]
            if n not in ("minecraft:air", "minecraft:short_grass", "minecraft:fern", "minecraft:tall_grass", "minecraft:snow") and not n.endswith("_carpet"): return 1
    return 0


def simplify(pts):
    if len(pts) < 3: return pts
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        if (round(b[0] - a[0], 3), round(b[1] - a[1], 3)) != (round(c[0] - b[0], 3), round(c[1] - b[1], 3)) or abs((b[2] - a[2]) - (c[2] - b[2])) > 0.01: out.append(b)
    out.append(pts[-1]); return out


def feet(get, x, z, lo, hi, near=None):
    s = surfaces(get, x, z, lo, hi)
    if not s: return None
    return (min(s, key=lambda q: abs(q[0] - near)) if near is not None else max(s))[0]


def nowater(Wb, over=None):
    over = over or {}
    snowy = {}
    def powder(x, z):      # T-036b: a column with powder snow is no way (the walker sinks in it; the route stood on it)
        if (x, z) not in snowy: snowy[(x, z)] = any((Wb.get(x, y, z) or "").startswith("minecraft:powder_snow") for y in range(Wb.y1, Wb.y2 + 1))
        return snowy[(x, z)]
    def go(x, y, z):
        if (x, y, z) in over: return over[(x, y, z)]
        if powder(x, z): return "minecraft:barrier"
        s = Wb.get(x, y, z)
        if s and (s.startswith("minecraft:water") or "leaves" in s.split("[")[0]): return "minecraft:barrier"
        return s
    return go


def ground(Wb):
    """for picking the standing level on a trail: leaves are air (the top of a crown is no trail)"""
    def go(x, y, z):
        s = Wb.get(x, y, z)
        if s and ("leaves" in s.split("[")[0] or s.startswith("minecraft:water")): return "minecraft:air" if "leaves" in s else "minecraft:barrier"
        return s
    return go


def nearest_trail(x, z):
    return min(TRAIL, key=lambda c: math.hypot(c[0] - x, c[1] - z))


def from_trail(name, goal_xz, goal_y, jumps, pad=14, lo=None, hi=None):
    """a route from a trail cell to a goal cell (the nearest cell of each trail in turn, nearest first, until one has a way; a wider box
    the second time) and back (its own way)"""
    lo = lo if lo is not None else int(goal_y) - 40; hi = hi if hi is not None else int(goal_y) + 40
    starts = sorted([min(t["cells"], key=lambda c: math.hypot(c[0] - goal_xz[0], c[1] - goal_xz[1])) for t in RJ["trails"] if t["cells"]],
                    key=lambda c: math.hypot(c[0] - goal_xz[0], c[1] - goal_xz[1]))[:4]
    for t0 in starts:
        for pd in (pad, pad + 20):
            box = (min(t0[0], goal_xz[0]) - pd, min(t0[1], goal_xz[1]) - pd, max(t0[0], goal_xz[0]) + pd, max(t0[1], goal_xz[1]) + pd)
            W = worldblocks.World(box[0], box[1], box[2], box[3], lo, hi); go = nowater(W)
            f0 = feet(ground(W), t0[0], t0[1], lo, hi)
            if f0 is None: continue
            a = (t0[0], t0[1], f0); jj = jumps
            seg, nj = path(go, a, (goal_xz[0], goal_xz[1], goal_y), box, jumps=False)
            if seg is None and not jj: print("%s: no way without jumps from %s - with jumps" % (name, a)); jj = True
            if seg is None: seg, nj = path(go, a, (goal_xz[0], goal_xz[1], goal_y), box, jumps=True)
            if seg is None: print("%s: no way from the trail cell %s (box +%d)" % (name, a, pd)); continue
            routes[name] = simplify(seg); jumpy[name] = jj
            back, nb = path(go, (int(seg[-1][0] - 0.5), int(seg[-1][1] - 0.5), seg[-1][2]), a, box, jumps=jj)
            routes[name + "_b"] = simplify(back); jumpy[name + "_b"] = jj
            print("%s: %d cells, %d jump steps (back %d), from the trail cell %s" % (name, len(seg), nj, nb, a))
            return
    raise SystemExit("%s: no way from the trails to %s" % (name, goal_xz))


routes = {}; jumpy = {}
# ---- the camps: to the band's point by the fire / the table (the second point of the camp)
for k in (1, 2):
    s = S["camp_%d" % k]; p = s["points"][1]
    from_trail("b_camp%d" % k, (math.floor(p["x"]), math.floor(p["z"])), float(p["y"]), True, lo=s["L"] - 40, hi=s["L"] + 80)


def along_footpath():
    """T-036b: b_camp3 from the T-022 trail along the band's footpath (only its strip, the trail's surface at the junction and the
    camp's rect + seam are walkable) to the band's point by the fire, no jumps; b_camp3_b back"""
    tm = M["trail"]; s = S["camp_3"]; p = s["points"][1]; r = s["rect"]
    pth = tm["path"]; strip = {(x, z) for (x, z, v) in tm["surf"]}
    xs = [c[0] for c in strip]; zs = [c[1] for c in strip]
    box = (min(xs) - 8, min(zs) - 8, max(xs) + 8, max(zs) + 8)
    trc = [c for c in TRAIL if box[0] <= c[0] <= box[2] and box[1] <= c[1] <= box[3]]
    near_tr = lambda x, z: any(abs(x - a) <= 1 and abs(z - b) <= 1 for (a, b) in trc)
    W = worldblocks.World(box[0], box[1], box[2], box[3], s["L"] - 20, 200)
    base = nowater(W)
    ok = lambda x, z: (x, z) in strip or near_tr(x, z) or (r[0] - 6 <= x <= r[2] + 6 and r[1] - 6 <= z <= r[3] + 6)
    def go(x, y, z): return base(x, y, z) if ok(x, z) else "minecraft:barrier"
    t0 = min(trc, key=lambda c: math.hypot(c[0] - pth[0][0], c[1] - pth[0][1]))
    a = (t0[0], t0[1], feet(ground(W), t0[0], t0[1], 60, 200))
    wps = [(x, z, v / 2 + 1) for (x, z, v) in pth[::10]] + [(pth[-1][0], pth[-1][1], pth[-1][2] / 2 + 1), (math.floor(p["x"]), math.floor(p["z"]), float(p["y"]))]
    pts = []; cur = a
    for g in wps:
        seg, nj = path(go, cur, g, box)
        if seg is None or nj: raise SystemExit("b_camp3: no way along the footpath %s -> %s" % (cur, g))
        pts += seg if not pts else seg[1:]; cur = (int(seg[-1][0] - 0.5), int(seg[-1][1] - 0.5), seg[-1][2])
    routes["b_camp3"] = simplify(pts); jumpy["b_camp3"] = False
    back = []; cur = (int(pts[-1][0] - 0.5), int(pts[-1][1] - 0.5), pts[-1][2])
    for g in [(int(q[0] - 0.5), int(q[1] - 0.5), q[2]) for q in pts[::-1][10::10]] + [a]:
        seg, nj = path(go, cur, g, box)
        if seg is None or nj: raise SystemExit("b_camp3_b: no way back along the footpath %s -> %s" % (cur, g))
        back += seg if not back else seg[1:]; cur = (int(seg[-1][0] - 0.5), int(seg[-1][1] - 0.5), seg[-1][2])
    routes["b_camp3_b"] = simplify(back); jumpy["b_camp3_b"] = False
    print("b_camp3: %d cells along the footpath (%d cells of it), no jumps, from the trail cell %s; back %d" % (len(pts), len(pth), a, len(back)))
along_footpath()
# ---- the traces: to the cell of the trace nearest its note (or its centre), the ground of the trace
for n in range(1, 6):
    s = S["trace_%d" % n]; r = s["rect"]
    note = M["gen"]["notes"].get(str(n)) if n <= 4 else None
    c = (note[0], note[2]) if note else ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    W = worldblocks.World(r[0] - 1, r[1] - 1, r[2] + 1, r[3] + 1, s["L"] - 6, s["L"] + 12)
    cells = sorted(((x, z) for x in range(r[0], r[2] + 1) for z in range(r[1], r[3] + 1)), key=lambda q: math.hypot(q[0] + 0.5 - c[0], q[1] + 0.5 - c[1]))
    goal = None
    for (x, z) in cells:
        f = feet(nowater(W), x, z, s["L"] - 3, s["L"] + 4, near=s["L"] + 1)
        if f is not None and (x + 0.5, z + 0.5) != tuple(c): goal = (x, z, f); break
    from_trail("b_trace%d" % n, goal[:2], goal[2], False, lo=s["L"] - 40, hi=s["L"] + 80)
# ---- the mill: the trail -> the slot behind the wheel
sx, sy, sz = MP["slot"]
from_trail("b_mill", (sx, sz), float(sy), True, pad=20, lo=80, hi=170)
# ---- the cellar: the slot -> the cellar -> the secret room (the bin open) -> the ladder -> up -> the mill's floor; and back
over = dict(MB.bin_cells("open"))
box = (-262, -312, -228, -290)
Wm = worldblocks.World(box[0], box[1], box[2], box[3], 98, 122); go = nowater(Wm, over)
lx, ly, lz = MP["ladder"]; hx, hy, hz = MP["hatch"]
cx1, cz1, cx2, cz2 = MP["cellar"]; scx1, scz1, scx2, scz2 = MP["secret"]
F = int(MP["seat"][1])
cel = (cx1 + 4, (cz1 + cz2) // 2); sec = ((scx1 + scx2) // 2, (scz1 + scz2) // 2 + 2)
below = (lx, lz + 1)                                       # the cell in front of the ladder (the ladder on the north wall faces south)
legs = [((sx, sz, float(sy)), (cel[0], cel[1], None)), (None, (sec[0], sec[1], None)), (None, (below[0], below[1], float(F)))]
pts = []; cur = None
for (a, g) in legs:
    a = a or cur
    if a[2] is None: a = (a[0], a[1], feet(go, a[0], a[1], F - 2, F + 10))
    seg, nj = path(go, a, g, box)
    if seg is None: raise SystemExit("b_cellar: no way %s -> %s" % (a, g))
    pts += seg if not pts else seg[1:]; cur = (int(seg[-1][0] - 0.5), int(seg[-1][1] - 0.5), seg[-1][2])
up = simplify(pts)
top = hy + 0.35                                            # the feet in the hatch's cell: then turn and step out
exit_ = (hx + 0.5, hz + 1.5, float(hy + 1))               # the mill's floor south of the hatch
routes["b_cellar"] = up + [[lx + 0.5, lz + 0.5, top, 2, 180.0], [exit_[0], exit_[1], exit_[2]]]
# down: onto the hatch's cell past the open lid's panel (north side, 3/16): the feet at 0.62 of the cell from its north edge
down = [[exit_[0], exit_[1], exit_[2]], [hx + 0.5, hz + 0.62, float(F), 3], [below[0] + 0.5, below[1] + 0.5, float(F)]]
routes["b_cellar_b"] = down + [list(p) for p in up[::-1][1:]]
jumpy["b_cellar"] = jumpy["b_cellar_b"] = False
print("b_cellar: %d points up (slot -> cellar -> secret room -> ladder -> hatch -> the floor), %d back" % (len(routes["b_cellar"]), len(routes["b_cellar_b"])))
for f_ in os.listdir(OUT):
    if f_.startswith("b_") and f_.endswith(".json"): os.remove(os.path.join(OUT, f_))
for n, p in routes.items():
    s = p[0]
    json.dump(dict(start=[s[0], s[2], s[1]], points=[list(q) for q in p[1:]], jumps=jumpy[n]), open(os.path.join(OUT, n + ".json"), "w"))
print("routes:", " ".join("%s%s" % (n, "(j)" if jumpy[n] else "") for n in routes))
