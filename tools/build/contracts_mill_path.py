"""T-037b: the path from the street of Heather to the mill (the place of the contract «Вой у мельницы»; a part of the wolf's box of the
step contracts, r1_contracts.wolf_build). HQ T-037b, 1:
  - from the edge of the street of T-031 (heather.json `street`: centre cells, 3 wide; the A* starts next to its edge, every cell of
    the street in the box is a start) to the cell west of the bait at the mill door (the graded way of T-037 to the burrow and to the
    ritual circle starts there);
  - A* of tools/build/bands_trail.py: 2 wide, 4 neighbours, +-1/2 per cell, after a turn >= 3 cells straight, no folding; cut / fill
    <= 3 under both lanes and round the centre; banks 1:1 in at most 3 cells round the strip (cut / fill <= 3); no retaining walls;
  - off the houses, the mill, the miller's house, the gardens (their fences and clue 1 on garden 3), the pasture, the well, the
    scarecrows, the street, the way and the circle of T-037, and the open pit of the plain (T-031, x 85..91 z -468..-460: kept as it
    is) with PIT_GAP cells;
  - the surface: dirt_path / coarse dirt / gravel in patches (a half block: a spruce or cobblestone slab on coarse dirt, as the
    street), spruce planks for the last cells at the mill.
Levels here are those of bands_trail: v = 2 * the y of the top block (odd: a slab on the block v // 2)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ast
from contracts_plan import NONE
# the A* and its helpers of tools/build/bands_trail.py (only its functions: the module reads the band's plan when imported)
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bands_trail.py")).read()
_m = ast.Module(body=[n for n in ast.parse(_src).body if isinstance(n, (ast.FunctionDef, ast.Assign)) and
                      (getattr(n, "name", None) in ("side", "astar", "widen2", "steps", "noise") or
                       isinstance(n, ast.Assign) and n.targets[0].id in ("D", "RUN"))], type_ignores=[])
_ns = {"heapq": __import__("heapq"), "math": math}
exec(compile(_m, "bands_trail.py", "exec"), _ns)
astar, widen2, steps, side, noise, D = _ns["astar"], _ns["widen2"], _ns["steps"], _ns["side"], _ns["noise"], _ns["D"]

CUT = 3; BANK = 3; RUN = 3
PIT_GAP = 3                   # cells between the strip (and its banks) and the open pit of the plain
PIT_Y = 70                    # ground under this in the plain = the pit
KEEP = 1                      # cells round the houses, gardens, fences ... the strip and its banks keep off
WANDER = 0.25; TURN = 0.3


def plan(gr, he, goal_cell, goal_v, taken):
    """the strip: returns dict(path, surf, lane, steps, start); taken = cells (x, z) the strip may not take (the way, the circle)"""
    x1, z1, x2, z2 = gr["x1"], gr["z1"], gr["x2"], gr["z2"]
    X, Z = gr["X"], gr["Z"]; bf = gr["before"]
    def rect_bad(r, m): return (X >= r[0] - m) & (X <= r[2] + m) & (Z >= r[1] - m) & (Z <= r[3] + m)
    bad = (gr["bwat"] != NONE) & (gr["bwat"] >= bf)
    keep = np.zeros(X.shape, bool)                       # what the banks may not touch either
    for h in he["houses"]: keep |= rect_bad(h["r"], KEEP)
    for k in ("mill", "miller", "pasture"): keep |= rect_bad(he[k]["r"], KEEP)
    for g in he["gardens"].values(): keep |= rect_bad(g["r"], KEEP)
    wx, wy, wz = he["well"]; keep |= rect_bad((wx - 2, wz - 2, wx + 2, wz + 2), KEEP)
    for (sx, sy, sz) in he.get("scarecrows", []): keep |= rect_bad((sx, sz, sx, sz), KEEP)
    pit = bf < PIT_Y
    pd = pit.copy()
    for _ in range(PIT_GAP):
        p = np.pad(pd, 1); pd = pd | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
    keep |= pd
    street = {(int(c[0]), int(c[1])): int(c[2]) for c in he["street"]}
    st = np.zeros(X.shape, bool)
    for (a, c) in street:
        if x1 - 2 <= a <= x2 + 2 and z1 - 2 <= c <= z2 + 2: st |= (np.abs(X - a) <= 1) & (np.abs(Z - c) <= 1)
    keep |= st
    for (a, c) in taken:
        if x1 <= a <= x2 and z1 <= c <= z2: keep[c - z1, a - x1] = True
    bad |= keep
    inb = lambda x, z: x1 + 4 <= x <= x2 - 4 and z1 + 4 <= z <= z2 - 4
    Bf = lambda x, z: int(bf[z - z1, x - x1])
    gx, gz = goal_cell
    def isgoal_cell(x, z): return (x, z) == (gx, gz)
    def ok(x, z, v, k):
        for (a, c) in ((0, 0), side(k)):
            q = (x + a, z + c)
            if not inb(*q): return False
            if bad[q[1] - z1, q[0] - x1] and not isgoal_cell(*q): return False
        for (a, c) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, z + c)
            if not inb(*q) or st[q[1] - z1, q[0] - x1]: continue
            if keep[q[1] - z1, q[0] - x1]: continue
            if abs(v / 2 - Bf(*q)) > CUT - 0.5: return False
        return True
    cost = lambda x, z, v: 0.12 * abs(v / 2 - Bf(x, z)) + WANDER * noise(x, z, 3740, 6.0)
    goal = lambda x, z, v: (x, z) == (gx, gz) and v == goal_v
    h = lambda x, z, v: abs(x - gx) + abs(z - gz) + abs(v - goal_v) * 0.5
    starts = set()
    for (a, c), sv in street.items():
        for (dx, dz) in D:
            q = (a + 2 * dx, c + 2 * dz)
            if not inb(*q) or bad[q[1] - z1, q[0] - x1]: continue
            if (a + dx, c + dz) in street: continue                 # the edge cell of the street: q is just outside it
            for dv in (-1, 0, 1):
                v = sv + dv
                if abs(v / 2 - Bf(*q)) <= CUT - 0.5: starts.add((q[0], q[1], v))
    starts = sorted(starts)
    if not starts: raise SystemExit("STOP (HQ T-037b, 1): no start by the street of Heather in the wolf's box")
    path = astar(starts, goal, h, ok, cost, turn=TURN, run=RUN)
    if path is None: raise SystemExit("STOP (HQ T-037b, 1): no path from the street of Heather to the mill with cut/fill <= %d" % CUT)
    surf, lane = widen2(path)
    # the junction: the street's edge cell between the start and the street is a part of the strip at the street's level
    sx, sz, sv = path[0]
    jn = []
    for (dx, dz) in D:
        e = (sx - dx, sz - dz)
        if (e[0] - dx, e[1] - dz) in street and e not in street: jn.append(e)
    return dict(path=path, surf=surf, lane=lane, steps=steps(surf), start=list(path[0]), junction=jn, keep=keep, st=st, pit=pit)


def relief(gr, T, tp):
    """T over the strip and its banks (1:1 in <= BANK cells, cut / fill <= CUT; never on keep cells or cells T already changed)"""
    bf = gr["before"]; x1, z1 = gr["x1"], gr["z1"]
    src = np.full(T.shape, -999); srcu = np.full(T.shape, 9999); fm = np.zeros(T.shape, bool)
    for (x, z), v in tp["surf"].items():
        i, j = z - z1, x - x1; src[i, j] = v // 2; srcu[i, j] = v // 2; fm[i, j] = True
    up, low = srcu.copy(), src.copy()
    for _ in range(BANK):
        pu = np.pad(up, 1, constant_values=9999); pl = np.pad(low, 1, constant_values=-999); mu = up.copy(); ml = low.copy()
        for dz in (0, 1, 2):
            for dx in (0, 1, 2):
                if dz != 1 and dx != 1: continue
                mu = np.minimum(mu, pu[dz:dz + T.shape[0], dx:dx + T.shape[1]] + 1)
                ml = np.maximum(ml, pl[dz:dz + T.shape[0], dx:dx + T.shape[1]] - 1)
        up, low = mu, ml
    near = (up < 9000) | (low > -900)
    free = near & ~fm & ~tp["keep"] & (T == bf)
    T2 = np.where(free, bf + np.clip(np.clip(bf, low, up) - bf, -CUT, CUT), T)
    for (x, z), v in tp["surf"].items(): T2[z - z1, x - x1] = v // 2
    return T2, free & (T2 != bf)


def blocks(b, gr, T, tp, hsh, planks_from):
    """the surface of the strip; planks_from: the last cells (from the end of the path) laid with spruce planks"""
    surf = tp["surf"]; path = tp["path"]; cen = {(x, z) for (x, z, v) in path}
    n = len(path); plank = {(x, z) for (x, z, v) in path[max(0, n - planks_from):]}
    plank |= {q for q, k in tp["lane"].items() if k >= n - planks_from}
    for (x, z), v in surf.items():
        y = v // 2
        if v % 2:
            b.set(x, y, z, "minecraft:coarse_dirt")
            b.set(x, y + 1, z, "minecraft:spruce_slab[type=bottom,waterlogged=false]" if hsh(x, y, z, 3741) < 0.6 else "minecraft:cobblestone_slab[type=bottom,waterlogged=false]")
        elif (x, z) in plank:
            b.set(x, y, z, "minecraft:spruce_planks")
        else:
            k = noise(x, z, 3742, 3.0)
            b.set(x, y, z, "minecraft:dirt_path" if k < (0.62 if (x, z) in cen else 0.45) else "minecraft:coarse_dirt" if k < 0.86 else "minecraft:gravel")
