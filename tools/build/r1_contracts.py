#!/usr/bin/env python3
"""T-037: the lairs of the three contracts of R1 on the board of the Refuge (tools/build/contracts_step.sh, server STOPPED, after the
band of One-Hand; place name in the world cache: contracts; three boxes, three snapshots: wolf, leshy, womb):
  wolf   the burrow under the roots of a big dark oak at the forest edge east of the mill of Heather, the furnace of the miller's house,
         the graded way from the mill to the burrow (half steps, no jumps)
  leshy  the glade among the poplars east / north-east of the Grove (stumps, two old braziers, a root with the woodcutter's axe)
  womb   the still pool in the Crooked Fens (8 x 8, depth W-4), its dry bank (W+1) from the boardwalk, the reeds
  python3 tools/build/r1_contracts.py         -> server/build/r1/contracts.txt (tools/blockwriter.sh apply), contracts_terrain_<box>.bin
                                                (tools/terrain.sh apply), contracts.json (points for the datapack, the tests, the bot),
                                                contracts_T.npz, leshy_place.json, the R1 lines of contracts/contracts.txt, datapack
                                                function/contract/r1/gen/*, dialog/contracts/*, loot_table/contract/cure_r1_wolf.json,
                                                plan docs/reports/T-037/contracts_plan.png
  python3 tools/build/r1_contracts.py search  the search of the three places (server stopped) -> tools/build/contracts_spots.json
Inputs: server/build/r1/<box>_pre.bin (the first run keeps the ground in contracts_before_<box>.npz), heather.json, fens.json,
r1.json (the trails), the saved world (the trees on the written ground, cached in contracts_wscan.json). Re-run on the built places:
0 columns changed."""
import json, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contracts_plan as P
from contracts_plan import ix, NONE
from lib import B as _B, Mix, h as _h
def hsh(x, y, z, s=0): return _h(int(x), int(y), int(z), int(s))


class B(_B):
    """lib.B with plain ints for the keys (numpy ints from the grids overflow in the hash of a Mix and make other keys than ints)"""
    def set(self, x, y, z, s): _B.set(self, int(x), int(y), int(z), s)
    def get(self, x, y, z): return _B.get(self, int(x), int(y), int(z))
from scanio import write_grid

ROOT = P.ROOT; OUT = P.OUT
TREE = re.compile(r"minecraft:(oak|birch|spruce|dark_oak|jungle|acacia|mangrove|cherry|pale_oak|azalea|flowering_azalea|poplar)_(log|leaves|wood)$"
                  r"|minecraft:(vine|cocoa|bee_nest|mangrove_roots|mangrove_propagule|moss_carpet|pale_hanging_moss)$")
S_GRASS, S_FOREST, S_COARSE, S_BED, R_STONE = 1, 2, 3, 12, 0
WALL_H = 3                                      # T-037b: the retaining wall of the ritual circle, blocks over its ground
ROOTS = Mix({"rooted_dirt": 45, "mangrove_roots": 25, "dirt": 15, "coarse_dirt": 15}, salt=3701)
ROOF = Mix({"rooted_dirt": 55, "mangrove_roots": 30, "moss_block": 15}, salt=3702)
SLAB = Mix({"spruce_slab[type=bottom,waterlogged=false]": 50, "cobblestone_slab[type=bottom,waterlogged=false]": 25,
            "mud_brick_slab[type=bottom,waterlogged=false]": 25}, salt=3703)
STUMPS = ("oak_log", "poplar_log", "dark_oak_log", "birch_log")
_WS = None


def world_scan(regex, box):
    """blocks matching regex in the box of the world before the step: scanned once, cached in contracts_wscan.json"""
    global _WS
    path = os.path.join(OUT, "contracts_wscan.json")
    if _WS is None:
        _WS = json.load(open(path)) if os.path.exists(path) else {}
        if _WS.get("key") != P.frame_key(): _WS = {"key": P.frame_key()}
    k = "%s|%s" % (regex.pattern, ",".join(map(str, box)))
    if k not in _WS:
        import fens_scan
        old = fens_scan.BAN; fens_scan.BAN = regex
        try: _WS[k] = [list(t) for t in fens_scan.scan(os.path.join(ROOT, "server/world"), box=tuple(box), inside=None)]
        finally: fens_scan.BAN = old
        json.dump(_WS, open(path, "w"))
    return [tuple(t) for t in _WS[k]]


def clear_above(b, gr, T, mask, Wt=None):
    """everything over the written ground goes (plants, snow) up to the scanned top where we set nothing"""
    for i, j in zip(*np.nonzero(mask)):
        x, z = j + gr["x1"], i + gr["z1"]; t = int(T[i, j]); top = max(int(gr["btop"][i, j]), int(gr["top"][i, j]))
        if Wt is not None and Wt[i, j] != NONE: t = int(Wt[i, j])
        for y in range(t + 1, top + 1):
            if b.get(x, y, z) is None: b.set(x, y, z, "minecraft:air")


def clear_trees(b, gr, T, cols, box):
    """the tree blocks (logs, leaves, roots, vines) standing in the columns `cols` (set of (x, z)) over the written ground go"""
    n = 0
    for (x, y, z, nm) in world_scan(TREE, box):
        if (x, z) not in cols: continue
        i, j = ix(gr, x, z)
        if not (0 <= i < T.shape[0] and 0 <= j < T.shape[1]): continue
        if y > int(T[i, j]) - 1 and b.get(x, y, z) is None: b.set(x, y, z, "minecraft:air"); n += 1
    return n


def grade(cells, T):
    """the feet of a way (list of [(i, j) lanes] in order) in half blocks: each step <= 1/2 (the lower cell is raised by slabs / ground);
    returns {(i, j): v} (feet * 2)"""
    v = [2 * (max(int(T[c]) for c in lane) + 1) for lane in cells]
    for _ in range(200):
        ch = False
        for k in range(len(v) - 1):
            if v[k + 1] - v[k] >= 2: v[k] += 1; ch = True
            elif v[k] - v[k + 1] >= 2: v[k + 1] += 1; ch = True
        if not ch: break
    return {c: v[k] for k, lane in enumerate(cells) for c in lane}


def lay(b, gr, T, feet, top_mix):
    """write a graded way: ground T = floor of the feet, a bottom slab where the feet are at a half"""
    for (i, j), v in feet.items():
        x, z = j + gr["x1"], i + gr["z1"]
        if v % 2:
            T[i, j] = (v - 3) // 2; b.set(x, T[i, j] + 1, z, SLAB)
        else:
            T[i, j] = v // 2 - 1
            b.set(x, T[i, j], z, top_mix)
        for y in range(v // 2 + 1, v // 2 + 4):
            if b.get(x, y, z) is None: b.set(x, y, z, "minecraft:air")


# ======================================================================== the wolf: the burrow, the way, the miller's furnace
def dark_oak(b, x, gy, z, height, salt, avoid=()):
    """a big dark oak 2 x 2 (x..x+1, z..z+1) from gy+1, a round crown"""
    for y in range(gy + 1, gy + height + 1):
        for dx in (0, 1):
            for dz in (0, 1): b.set(x + dx, y, z + dz, "minecraft:dark_oak_log[axis=y]")
    for (dx, dz, y_, ax) in ((-1, 0, gy + height - 3, "x"), (2, 1, gy + height - 2, "x"), (0, -1, gy + height - 4, "z"), (1, 2, gy + height - 3, "z")):
        b.set(x + dx, y_, z + dz, "minecraft:dark_oak_log[axis=%s]" % ax)
    lv = "minecraft:dark_oak_leaves[distance=7,persistent=true,waterlogged=false]"
    cy = gy + height; cx_, cz_ = x + 0.5, z + 0.5
    for y in range(cy - 4, cy + 3):
        r = {cy - 4: 3.0, cy - 3: 4.6, cy - 2: 5.2, cy - 1: 5.2, cy: 4.6, cy + 1: 3.6, cy + 2: 2.2}[y]
        for dx in range(-6, 8):
            for dz in range(-6, 8):
                px, pz = x + dx, z + dz
                d = math.hypot(px - cx_, pz - cz_)
                if d > r + 0.3 or (d > r - 0.8 and hsh(px, y, pz, salt) < 0.45): continue
                if (px, y, pz) in avoid or b.get(px, y, pz) is not None: continue
                b.set(px, y, pz, lv)
    return cy + 2


def wolf_build(sp, meta):
    box = P.boxes()["wolf"]; gr = P.grids("wolf", box)
    he = json.load(open(os.path.join(OUT, "heather.json")))
    b = B("wolf"); T = gr["before"].copy(); bf = gr["before"]
    bx1, bz1, bx2, bz2 = sp["burrow"]; cx, cz = bx1 + 1, bz1 + 1
    mound = [(x, z) for x in range(bx1 - 1, bx2 + 2) for z in range(bz1 - 1, bz2 + 2)]
    g0 = int(np.median([bf[ix(gr, x, z)] for x, z in mound]))
    F = g0 - 1                                             # the floor block of the burrow: its feet one under the ground round it
    entry = (bx1 - 1, cz); step = (bx1 - 2, cz)            # the way in from the west: a half step, then the burrow's floor
    for x in range(bx1, bx2 + 1):
        for z in range(bz1, bz2 + 1): T[ix(gr, x, z)] = F
    T[ix(gr, *entry)] = F
    # the mound: walls of roots round the burrow (F+1..F+2), the roof (F+3), a hump of roots over it (F+4), the trunk on its east part
    for (x, z) in mound:
        if bx1 <= x <= bx2 and bz1 <= z <= bz2: continue
        if (x, z) == entry: continue
        T[ix(gr, x, z)] = max(int(T[ix(gr, x, z)]), F + 1)
        for y in range(F + 1, F + 3): b.set(x, y, z, ROOTS)
    for (x, z) in mound:
        if (x, z) == entry: continue
        b.set(x, F + 3, z, ROOF)
        if abs(x - cx) <= 1 and abs(z - cz) <= 1 or hsh(x, 0, z, 3704) < 0.5: b.set(x, F + 4, z, "minecraft:mangrove_roots[waterlogged=false]")
    for x in range(bx1, bx2 + 1):
        for z in range(bz1, bz2 + 1):
            b.set(x, F, z, "minecraft:rooted_dirt" if hsh(x, F, z, 3705) < 0.5 else "minecraft:coarse_dirt")
            b.set(x, F + 1, z, "minecraft:air"); b.set(x, F + 2, z, "minecraft:air")
            if (x, z) != (bx1, cz) and hsh(x, 1, z, 3706) < 0.6: b.set(x, F + 1, z, "minecraft:brown_carpet")
            if (x - bx1) + (z - bz1) in (1, 3) and x != bx1: b.set(x, F + 2, z, "minecraft:hanging_roots[waterlogged=false]")
    b.set(entry[0], F, entry[1], "minecraft:coarse_dirt")
    for y in range(F + 1, F + 5): b.set(entry[0], y, entry[1], "minecraft:air")
    # the big oak: trunk 2 x 2 over the east half of the burrow, from the roof up; root knees down the mound's east side
    tx, tz = bx2, cz - 1
    top = dark_oak(b, tx, F + 3, tz, 11, 3707, avoid={(x, y, z) for x in range(entry[0] - 2, entry[0] + 1) for y in range(F, F + 5) for z in range(cz - 1, cz + 2)})
    for (dx, dz) in ((2, 0), (2, 1), (-1, -1), (0, 2), (1, -1), (2, -1), (-1, 2)):
        x_, z_ = tx + dx, tz + dz
        inm = bx1 - 1 <= x_ <= bx2 + 1 and bz1 - 1 <= z_ <= bz2 + 1
        knee = "minecraft:dark_oak_wood[axis=y]" if hsh(x_, 0, z_, 3708) < 0.5 else "minecraft:mangrove_roots[waterlogged=false]"
        for y in ((F + 4,) if inm else (F + 2, F + 3)): b.set(x_, y, z_, knee)
    # the way from the mill: round the south of the mill, then east to the burrow (2 wide, half steps; ground of the plain as it is)
    mill = he["mill"]; md = mill["door"]
    zway = mill["r"][1] - 2                                # 2 south of the mill's wall
    lanes = []
    for z in range(md[2], zway, -1): lanes.append([(z, sp["bait"][0]), (z, sp["bait"][0] - 1)])
    for x in range(sp["bait"][0], step[0] + 1): lanes.append([(zway, x), (zway - 1, x)])
    for z in range(zway, cz) if cz > zway else range(zway, cz - 1, -1): lanes.append([(z, step[0]), (z, step[0] - 1)])
    lanes = [[ix(gr, x, z) for (z, x) in lane] for lane in lanes]
    feet = grade(lanes + [[ix(gr, *step)], [ix(gr, *entry)], [ix(gr, cx - 1, cz)]], T)
    feet[ix(gr, *entry)] = 2 * (F + 1); feet[ix(gr, bx1, cz)] = 2 * (F + 1)
    # the step before the entry: half way between the way and the burrow
    feet[ix(gr, *step)] = 2 * (F + 1) + 1
    for k in range(len(lanes) - 1, -1, -1):              # back from the step: the way comes down in half steps
        v_next = feet[lanes[k + 1][0]] if k + 1 < len(lanes) else feet[ix(gr, *step)]
        for c in lanes[k]:
            if feet[c] - v_next >= 2: feet[c] = v_next + 1
    way_cells = set(c for lane in lanes for c in lane) | {ix(gr, *step)}
    lay(b, gr, T, {c: v for c, v in feet.items() if c in way_cells}, "minecraft:coarse_dirt")
    for c in (ix(gr, *entry),): T[c] = F
    # the ritual circle before the miller's door (T-037b, 3: a level disk, two players hold the wolf in it 12 s): the square of the
    # circle (r 3) one block over the door's feet (L+2), its column at the door a half step (L+1.5) down to the door (L+1); a ramp
    # 3 cells south down to the way from the mill (half a block a row); the slope west and north of it is held by a retaining wall
    # of cobblestone (<= WALL_H over the disk's ground), 1:1 cuts behind it in at most 3 cells
    mi = he["miller"]; ccx, ccz = sp["circle"]; dl = mi["L"] + 1; dxw = mi["door"][0] - 1
    disk = {}
    for x in range(ccx - 3, dxw + 1):
        for z in range(ccz - 3, ccz + 4): disk[ix(gr, x, z)] = 2 * (dl + 1) - (1 if x == dxw else 0)
        for k in (1, 2, 3):                               # the ramp: L+1.5, L+1, L+1 (the way south of the mill is at the door's level)
            disk[ix(gr, x, ccz + 3 + k)] = 2 * dl + (1 if k == 1 else 0)
    lay(b, gr, T, disk, "minecraft:coarse_dirt")
    for c, v in disk.items(): T[c] = (v - 3) // 2 if v % 2 else v // 2 - 1
    wall = {}
    dg = dl                                               # the disk's ground block (feet dl + 1)
    for (i, j) in sorted({(i + a, j + c) for (i, j) in disk for a in (-1, 0, 1) for c in (-1, 0, 1)} - set(disk)):
        x = j + gr["x1"]
        if not (0 <= i < T.shape[0] and 0 <= j < T.shape[1]) or x >= mi["r"][0] or T[i, j] != bf[i, j]: continue
        nb = min(int(T[i + a, j + c]) for a in (-1, 0, 1) for c in (-1, 0, 1) if (i + a, j + c) in disk)
        wt = min(int(bf[i, j]), nb + WALL_H)
        if wt - nb >= 2: wall[(i, j)] = (nb, wt)
        T[i, j] = wt
    for (i, j), (lo_, wt) in wall.items():
        x, z = j + gr["x1"], i + gr["z1"]
        for y in range(lo_ + 1, wt + 1): b.set(x, y, z, "minecraft:mossy_cobblestone" if hsh(x, y, z, 3709) < 0.4 else "minecraft:cobblestone")
    ring = set(wall) | set(disk)
    for d in range(1, 4):                                 # 1:1 cuts behind the wall (fills down where the ground is lower)
        for (i, j) in sorted({(i + a, j + c) for (i, j) in ring for a in (-1, 0, 1) for c in (-1, 0, 1)} - ring):
            if not (0 <= i < T.shape[0] and 0 <= j < T.shape[1]) or j + gr["x1"] >= mi["r"][0] or T[i, j] != bf[i, j]: continue
            if max(abs(i - ix(gr, ccx, ccz)[0]), abs(j - ix(gr, ccx, ccz)[1])) > 10: continue
            nb = [int(T[i + a, j + c]) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + a, j + c) in ring]
            if not nb: continue
            if bf[i, j] > max(nb) + 1: T[i, j] = max(max(nb) + 1, int(bf[i, j]) - 3)
            elif bf[i, j] < min(nb) - 1: T[i, j] = min(min(nb) - 1, int(bf[i, j]) + 3)
        ring |= {(int(i), int(j)) for (i, j) in zip(*np.nonzero(T != bf))}
    circle_cells = {(j + gr["x1"], i + gr["z1"]) for (i, j) in disk}
    # the miller's house: a furnace in the back corner; the floorboard before it (the father's hiding place); Ivar's place
    r = mi["r"]; L = mi["L"]
    furnace = (r[2] - 1, L + 1, r[1] + 1)                 # the back wall is east (the door faces west), the south corner
    b.set(*furnace, "minecraft:furnace[facing=west,lit=false]")
    b.set(furnace[0], L + 2, furnace[2], "minecraft:bricks"); b.set(furnace[0], L + 3, furnace[2], "minecraft:bricks")
    cache = (furnace[0] - 1, L + 1, furnace[2])
    b.set(cache[0], L, cache[2], "minecraft:stripped_spruce_wood[axis=x]")      # the loose board, darker than the floor
    ivar_home = (r[0] + 3 + 0.5, L + 1, (r[1] + r[3]) / 2 + 0.5 + 1)
    # the forest points the wolf comes from (out of sight; >= 16 from the bait, <= 30 from the lair), the spare one
    bait = sp["bait"]; circle = sp["circle"]
    import r1
    plot = [p for p in r1.read_plots() if p["id"] == "heather"][0]
    cand = []
    b0 = sp["box"]                                        # the box of T-037 (the path of T-037b widened the step's box)
    for x in range(cx + 6, b0[2] - 2):
        for z in range(b0[1] + 2, b0[3] - 2):
            if float(r1.plot_dist(plot, np.array(x), np.array(z))) - plot["m"] > -3: continue
            if gr["bwat"][ix(gr, x, z)] != NONE: continue
            dl = math.hypot(x - cx, z - cz); dbt = math.hypot(x - bait[0], z - bait[1])
            if not (10 <= dl <= 22) or dbt < 22: continue
            cand.append((x, z, math.degrees(math.atan2(z - cz, x - cx))))
    pick = []
    for want in (-60, 0, 60):
        c = min(cand, key=lambda q: (abs(q[2] - want), q[0], q[1]))
        pick.append((c[0], int(T[ix(gr, c[0], c[1])]) + 1, c[1]))
    alt = min(cand, key=lambda q: (abs(q[2] - 180), q[0], q[1])); alt = (alt[0], int(T[ix(gr, alt[0], alt[1])]) + 1, alt[1])
    yb = int(T[ix(gr, *bait)]) + 1; yc = disk[ix(gr, *circle)] / 2          # the feet in the circle (a half block on a slab)
    # T-037b, 1: the path from the street of Heather to the cell west of the bait (the way to the burrow and to the circle starts there)
    import contracts_mill_path as MP
    taken = {(int(j) + gr["x1"], int(i) + gr["z1"]) for (i, j) in zip(*np.nonzero(T != bf))} | set(mound) | circle_cells | \
            {(j + gr["x1"], i + gr["z1"]) for (i, j) in way_cells}
    goal = (bait[0] - 2, bait[1]); taken.discard(goal)
    tp = MP.plan(gr, he, goal, feet[ix(gr, *bait)] - 2, taken)
    T[:], pchg = MP.relief(gr, T, tp)
    MP.blocks(b, gr, T, tp, hsh, 4)
    path_cols = set(tp["surf"])
    for (x, z) in path_cols: pchg[ix(gr, x, z)] = True
    # what changed: the burrow's mound, the way, the path, the plants over them
    mask = (T != bf)
    for (x, z) in path_cols: mask[ix(gr, x, z)] = True
    for (x, z) in mound: mask[ix(gr, x, z)] = True
    cols = {(x, z) for (x, z) in mound} | {(j + gr["x1"], i + gr["z1"]) for (i, j) in way_cells} | circle_cells | path_cols
    ntr = clear_trees(b, gr, T, cols, box)
    clear_above(b, gr, T, mask)
    # clue points (feet): 1 the fence of the garden by the mill, 2 the way south of the mill, 3 before the miller's house, 4 the burrow
    gd = he["gardens"]["garden3"]["r"]
    def feet_at(x, z): return int(T[ix(gr, x, z)]) + 1
    c1 = (gd[0] - 1, gd[1] + 2)                            # the west fence of the garden north-east of the mill
    c2 = (bait[0] - 1, md[2] - 4); c3 = (mi["door"][0] - 2, mi["door"][1] + 3)
    clues = [[c1[0], feet_at(*c1), c1[1]], [c2[0], feet_at(*c2), c2[1]], [c3[0], feet_at(*c3), c3[1]], [cx, F + 1, cz]]
    meta["wolf"] = dict(burrow=sp["burrow"], F=F, entry=list(entry), step=list(step), lair=[cx, F + 1, cz], trunk=[tx, tz], crown_top=top,
                        bait=[bait[0], yb, bait[1]], circle=[circle[0], yc, circle[1]], froms=[list(p) for p in pick], alt=list(alt),
                        furnace=list(furnace), cache=list(cache), ivar_home=list(ivar_home), house=r, door=mi["door"], bar=mi["bar"], L=L,
                        clues=clues, trees_removed=ntr, way=[[j + gr["x1"], i + gr["z1"], feet[(i, j)]] for lane in lanes for (i, j) in lane[:1]],
                        lair_bait=sp["lair_bait"], lair_circle=sp["lair_circle"],
                        mill_path=dict(start=tp["start"], length=len(tp["path"]), steps=tp["steps"], junction=[list(q) for q in tp["junction"]],
                                       path=[list(p) for p in tp["path"]], surf=[[x, z, v] for (x, z), v in sorted(tp["surf"].items())],
                                       cut=int((T - bf)[pchg].min()) if pchg.any() else 0, fill=int((T - bf)[pchg].max()) if pchg.any() else 0))
    meta["wolf"]["deco"] = [dict(kind="bone", x=bx1 + 2.3, y=F + 1.07, z=bz1 + 0.6, yaw=30), dict(kind="bone", x=bx1 + 1.4, y=F + 1.07, z=bz2 + 0.5, yaw=-70),
                            dict(kind="bread", x=bx1 + 2.5, y=F + 1.1, z=bz2 + 0.3, yaw=110), dict(kind="skull_bone", x=bx2 + 0.6, y=F + 1.1, z=bz1 + 1.6, yaw=200)]
    meta["wolf"]["ring_home"] = [bx1 + 1.5, F + 2.35, cz + 0.5]
    return b, gr, T, None, (T != bf) | mask


# ======================================================================== the leshy: the glade
def leshy_build(sp, meta):
    import bands_plan as BP
    from r1_landmarks import poplar_tree
    rect = sp["rect"]; box = P.boxes()["leshy"]; gr = P.grids("leshy", box)
    X, Z = gr["X"], gr["Z"]; bf = gr["before"]
    tr, _ = BP.trails(); all_tr = np.concatenate(list(tr.values()))
    KEEP = np.zeros(X.shape, bool)
    for (a, b_) in all_tr:
        if gr["x1"] - 6 <= a <= gr["x2"] + 6 and gr["z1"] - 6 <= b_ <= gr["z2"] + 6: KEEP |= np.hypot(X - a, Z - b_) <= P.TRAIL_KEEP
    L, work, T, seam, ok = P.pad(gr, rect, P.LESHY_SEAM, keep=KEEP)
    if work[0] > P.LESHY_WORK or not ok: raise SystemExit("STOP the glade needs %s of work (HQ <= 3)" % (work,))
    b = B("leshy"); x1, z1, x2, z2 = rect; cxg, czg = (x1 + x2) / 2, (z1 + z2) / 2
    inr = (X >= x1) & (X <= x2) & (Z >= z1) & (Z <= z2)
    # the nearest trail cell (the start of the trail of clues) and the side of the glade facing it
    k = int(np.argmin(np.hypot(all_tr[:, 0] - cxg, all_tr[:, 1] - czg))); ts = (int(all_tr[k, 0]), int(all_tr[k, 1]))
    ang = math.atan2(ts[1] - czg, ts[0] - cxg)
    # the Leshy stands as a tree at the far side from the trail; the braziers on the two other edges, facing each other
    far = (cxg - math.cos(ang) * 7, czg - math.sin(ang) * 7)
    lair = (int(round(far[0])), L + 1, int(round(far[1])))
    perp = (-math.sin(ang), math.cos(ang))
    braz = []
    for s in (1, -1):
        bx_ = int(round(cxg + perp[0] * 8.5 * s)); bz_ = int(round(czg + perp[1] * 8.5 * s))
        bx_ = min(max(bx_, x1 + 1), x2 - 1); bz_ = min(max(bz_, z1 + 1), z2 - 1)
        braz.append((bx_, L + 2, bz_))
        b.set(bx_, L + 1, bz_, "minecraft:mossy_cobblestone")
        b.set(bx_, L + 2, bz_, "minecraft:campfire[facing=north,lit=false,signal_fire=false,waterlogged=false]")
        for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if hsh(bx_ + dx, 0, bz_ + dz, 3711) < 0.6: b.set(bx_ + dx, L + 1, bz_ + dz, "minecraft:cobblestone_slab[type=bottom,waterlogged=false]")
    # stumps of the felling (1..2 high, some cut flat with a slab), away from the lair, the braziers and the middle
    keep_free = {(lair[0] + dx, lair[2] + dz) for dx in range(-2, 3) for dz in range(-2, 3)} | {(p[0] + dx, p[2] + dz) for p in braz for dx in range(-2, 3) for dz in range(-2, 3)}
    stumps = []
    for (u, v_) in ((0.22, 0.3), (0.72, 0.2), (0.15, 0.78), (0.8, 0.7), (0.5, 0.88), (0.38, 0.12), (0.62, 0.55)):
        x = int(x1 + 1 + u * (x2 - x1 - 2)); z = int(z1 + 1 + v_ * (z2 - z1 - 2))
        if (x, z) in keep_free or math.hypot(x - cxg, z - czg) < 3: continue
        lg = STUMPS[int(hsh(x, 0, z, 3712) * len(STUMPS))]
        hh = 1 + (hsh(x, 1, z, 3713) < 0.35)
        for y in range(L + 1, L + 1 + hh): b.set(x, y, z, "minecraft:%s[axis=y]" % lg)
        if hsh(x, 2, z, 3714) < 0.5:
            b.set(x, L + 1 + hh, z, "minecraft:%s_slab[type=bottom,waterlogged=false]" % {"oak_log": "oak", "poplar_log": "poplar", "dark_oak_log": "dark_oak", "birch_log": "birch"}[lg])
        stumps.append([x, L + 1, z, lg, hh])
    # poplars round the glade (three colours), not on the trail side's opening, not on the trails' slopes
    trees = []; colours = ("yellow", "orange", "red")
    ring = [(int(x), int(z)) for x in range(x1 - 7, x2 + 8) for z in range(z1 - 7, z2 + 8)]
    ring.sort(key=lambda p: hsh(p[0], 5, p[1], 3715))
    opening = lambda x, z: math.cos(math.atan2(z - czg, x - cxg) - ang) > 0.93
    for (x, z) in ring:
        d = float(P.rect_dist(rect, np.array(x), np.array(z)))
        if not (1.5 <= d <= 5) or opening(x, z) or KEEP[ix(gr, x, z)]: continue
        if any(max(abs(x - t[0]), abs(z - t[2])) < 4 for t in trees): continue
        gy = int(T[ix(gr, x, z)])
        if abs(gy - L) > 4: continue
        col = colours[len(trees) % 3]
        top = poplar_tree(b, x, gy, z, col, 8 + int(hsh(x, 3, z, 3716) * 5), 3720 + len(trees))
        trees.append([x, gy, z, col, top])
    # the Leshy's own place: an empty spot among the poplars at the far edge (no stump, no poplar within 2)
    # the trail of clues: from the trail cell to the glade's near edge, 5 clues
    near = (cxg + math.cos(ang) * (abs(x2 - x1) / 2 + 1), czg + math.sin(ang) * (abs(z2 - z1) / 2 + 1))
    start = (ts[0] - math.cos(ang) * 5, ts[1] - math.sin(ang) * 5)
    clues = []
    treecols = {}
    for (x, y, z, nm_) in world_scan(TREE, box): treecols.setdefault((x, z), []).append((y, nm_.endswith("leaves")))
    def clear_col(x, z):                                  # room to stand: no trunk up to 3 over the feet, no leaves up to 2
        i_, j_ = ix(gr, x, z)
        if not (0 <= i_ < T.shape[0] and 0 <= j_ < T.shape[1]): return False
        g = int(T[i_, j_])
        return not any(g < y <= g + (2 if lv else 3) for (y, lv) in treecols.get((x, z), ())) and gr["bwat"][i_, j_] == NONE
    for k5 in range(5):
        t_ = k5 / 4.0
        x0 = int(round(start[0] + (near[0] - start[0]) * t_)); z0 = int(round(start[1] + (near[1] - start[1]) * t_))
        cand = sorted(((abs(dx) + abs(dz) - 0.5 * sum(clear_col(x0 + dx + a, z0 + dz + c_) for a, c_ in ((1, 0), (-1, 0), (0, 1), (0, -1))), x0 + dx, z0 + dz)
                       for dx in range(-4, 5) for dz in range(-4, 5) if clear_col(x0 + dx, z0 + dz)))
        if not cand: raise SystemExit("STOP no free ground for clue %d of the Leshy near (%d, %d)" % (k5 + 1, x0, z0))
        x, z = cand[0][1], cand[0][2]
        clues.append([x, int(T[ix(gr, x, z)]) + 1, z])
    # clue 2: a poplar with its bark torn off two heights up; clue 3: roots heaved out of the ground; clue 4: the axe in a root
    c2 = clues[1]; px, pz = c2[0] + 1, c2[2] + 1
    gy = int(T[ix(gr, px, pz)]); top = poplar_tree(b, px, gy, pz, "yellow", 9, 3730)
    for y in (gy + 3, gy + 4): b.set(px, y, pz, "minecraft:stripped_poplar_log[axis=y]")
    trees.append([px, gy, pz, "yellow", top])
    c3 = clues[2]
    for (dx, dz) in ((0, 1), (1, 1), (-1, 0), (1, -1), (0, -1)):
        x, z = c3[0] + dx, c3[2] + dz; g = int(T[ix(gr, x, z)])
        b.set(x, g, z, "minecraft:rooted_dirt")
        if hsh(x, 0, z, 3731) < 0.6: b.set(x, g + 1, z, "minecraft:mangrove_roots[waterlogged=false]")
    c4 = clues[3]; rx_, rz_ = c4[0] + 1, c4[2]
    g4 = int(T[ix(gr, rx_, rz_)])
    b.set(rx_, g4, rz_, "minecraft:rooted_dirt"); b.set(rx_, g4 + 1, rz_, "minecraft:poplar_wood[axis=x]")
    axe = dict(kind="axe", x=rx_ + 0.3, y=g4 + 1.75, z=rz_ + 0.5, yaw=90, roll=-40)
    # clear: vanilla trees on the glade and wherever the ground changed; plants over the changed ground and on the glade
    cols = {(j + gr["x1"], i + gr["z1"]) for i, j in zip(*np.nonzero((T != bf) | (P.rect_dist(rect, X, Z) <= 2)))}
    ntr = clear_trees(b, gr, T, cols, box)
    clear_above(b, gr, T, (T != bf) | inr)
    for x in range(x1, x2 + 1):                          # short grass, ferns, a little leaf litter on the glade
        for z in range(z1, z2 + 1):
            if b.get(x, L + 1, z) is not None: continue
            r_ = hsh(x, 0, z, 3732)
            if r_ < 0.3: b.set(x, L + 1, z, "minecraft:short_grass")
            elif r_ < 0.36: b.set(x, L + 1, z, "minecraft:fern")
            elif r_ < 0.44: b.set(x, L + 1, z, "minecraft:leaf_litter[facing=north,segment_amount=%d]" % (1 + int(hsh(x, 1, z, 3733) * 4)))
            else: b.set(x, L + 1, z, "minecraft:air")
    meta["leshy"] = dict(rect=rect, L=L, work=list(work), lair=list(lair), braziers=[list(p) for p in braz], stumps=stumps, poplars=len(trees), trail_start=list(ts),
                         clues=clues, trees_removed=ntr, search={k: sp[k] for k in ("dist", "angle", "trail", "slope", "place", "bonfire", "candidates", "sector")},
                         deco=[axe])
    return b, gr, T, None, (T != bf) | (P.rect_dist(rect, X, Z) <= P.LESHY_SEAM)


# ======================================================================== the womb: the pool, the bank, the reeds
def womb_build(sp, meta):
    f = json.load(open(os.path.join(OUT, "fens.json")))
    box = P.boxes()["womb"]; gr = P.grids("womb", box); W = sp["W"]
    b = B("womb"); bf = gr["before"]; T = bf.copy(); Wt = np.full(T.shape, NONE, np.int32)
    x1, z1, x2, z2 = sp["pool"]; cx, cz = (x1 + x2) / 2, (z1 + z2) / 2
    pool = [(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]
    for (x, z) in pool:
        c = ix(gr, x, z); T[c] = W - 4; Wt[c] = W
    # the ring: dry ground under W round the pool is raised to W (the water stays in)
    ring = [(x, z) for x in range(x1 - 1, x2 + 2) for z in range(z1 - 1, z2 + 2) if (x, z) not in pool]
    for (x, z) in ring:
        c = ix(gr, x, z)
        if gr["bwat"][c] == NONE and T[c] < W: T[c] = W
    # the bank: from the nearest deck cell before the first gap to the pool's edge, 3 wide, on W+1
    first_gap = min(q["k"] for q in f["gaps"])
    reach = [(k, tuple(c)) for k, (a, b_) in enumerate(f["deck"]) if k < first_gap - 1 for c in (a, b_)]
    deck = {tuple(c) for (a, b_) in f["deck"] for c in (a, b_)}
    def dpool(x, z): return max(max(x1 - x, x - x2, 0), max(z1 - z, z - z2, 0))
    kd, dc = min(reach, key=lambda q: (dpool(*q[1]), q[0]))
    px = min(max(dc[0], x1), x2); pz = min(max(dc[1], z1), z2)         # the pool's edge cell nearest to it
    bank = set()
    steps = max(abs(dc[0] - px), abs(dc[1] - pz))
    for t in range(steps + 1):
        x = int(round(dc[0] + (px - dc[0]) * t / max(steps, 1))); z = int(round(dc[1] + (pz - dc[1]) * t / max(steps, 1)))
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = (x + dx, z + dz)
                if q not in deck and q not in pool: bank.add(q)
    # the bait spot: the bank cell next to the pool's edge cell
    sx = px + (1 if dc[0] > x2 else -1 if dc[0] < x1 else 0); sz = pz + (1 if dc[1] > z2 else -1 if dc[1] < z1 else 0)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            q = (sx + dx, sz + dz)
            if q not in pool and q not in deck: bank.add(q)
    for (x, z) in bank:
        c = ix(gr, x, z); T[c] = W + 1; Wt[c] = NONE
    # the main trail: on the boardwalk from the outer pier west; the fork by the deck nearest the bank
    dk = f["deck"]
    def deck_feet(k): return [dk[k][0][0], W + 2, dk[k][0][1]]
    fork_k = max(2, kd - 2)
    c1 = deck_feet(max(1, fork_k - 14)); c2k = max(1, fork_k - 7)
    side = (dk[c2k][1][0] - dk[c2k][0][0], dk[c2k][1][1] - dk[c2k][0][1])
    oar = (dk[c2k][1][0] + side[0] * 2, dk[c2k][1][1] + side[1] * 2)
    c2 = deck_feet(c2k); c3 = deck_feet(fork_k)
    # branch a: half way to the bank, then the bait spot by the pool
    a1 = [(dc[0] + sx) // 2, W + 2, (dc[1] + sz) // 2]; a2 = [sx, W + 2, sz]
    # branch b: into the reeds, away from the pool (> 60 degrees off the way deck -> pool), on dry ground off the boardwalk; the remains (b2)
    # 10 from the deck, the first clue (b1) half way
    treecols = {}
    for (x, y, z, nm_) in world_scan(TREE, box): treecols.setdefault((x, z), []).append(y)
    def dry(x, z):                                        # dry ground off the boardwalk, no tree standing on it (up to 4 over the feet)
        c = ix(gr, x, z)
        return (0 <= c[0] < T.shape[0] and 0 <= c[1] < T.shape[1] and gr["bwat"][c] == NONE and W - 3 <= bf[c] <= W + 3 and (x, z) not in deck
                and not any(bf[c] < y <= bf[c] + 5 for y in treecols.get((x, z), ())))
    ux, uz = px - dc[0], pz - dc[1]; nu = math.hypot(ux, uz) or 1; ux, uz = ux / nu, uz / nu
    def find(dist, near=None):
        best = None
        for x in range(dc[0] - dist - 2, dc[0] + dist + 3):
            for z in range(dc[1] - dist - 2, dc[1] + dist + 3):
                if not all(dry(x + a, z + c) for a in (-1, 0, 1) for c in (-1, 0, 1)) or (x, z) in bank: continue
                d = math.hypot(x - dc[0], z - dc[1])
                if abs(d - dist) > 2 or dpool(x, z) < 4: continue
                if ((x - dc[0]) * ux + (z - dc[1]) * uz) / d > 0.5: continue
                k_ = (abs(d - dist) + (math.hypot(x - near[0], z - near[1]) if near else 0), x, z)
                if best is None or k_ < best: best = k_
        if best is None: raise SystemExit("STOP no dry ground for the reeds of branch b at %d from the deck" % dist)
        return best[1], best[2]
    b2 = find(10); b1 = find(5, ((dc[0] + b2[0]) / 2, (dc[1] + b2[1]) / 2))
    b1 = [b1[0], int(bf[ix(gr, *b1)]) + 1, b1[1]]; b2 = [b2[0], int(bf[ix(gr, *b2)]) + 1, b2[1]]
    # the reeds: sugar cane on the ring by the water (not on the bank), tall grass and ferns round the remains (b2)
    reeds = 0
    for (x, z) in ring:
        c = ix(gr, x, z)
        if (x, z) in bank or T[c] < W or T[c] > W + 1 or hsh(x, 0, z, 3741) > 0.55: continue
        b.set(x, int(T[c]), z, "minecraft:mud" if hsh(x, 1, z, 3742) < 0.5 else "minecraft:grass_block[snowy=false]")
        hh = 2 + (hsh(x, 2, z, 3743) < 0.5)
        for y in range(int(T[c]) + 1, int(T[c]) + 1 + hh): b.set(x, y, z, "minecraft:sugar_cane[age=0]")
        reeds += 1
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            x, z = b2[0] + dx, b2[2] + dz; c = ix(gr, x, z)
            if max(abs(dx), abs(dz)) <= 1 or not dry(x, z) or hsh(x, 3, z, 3744) < 0.3: continue      # (next to it: a click must reach it)
            y = int(bf[c]) + 1
            b.set(x, y, z, "minecraft:tall_grass[half=lower]"); b.set(x, y + 1, z, "minecraft:tall_grass[half=upper]")
    for (x, z) in pool:                                   # lily pads at the far side, a little seagrass on the bed
        if hsh(x, 4, z, 3745) < 0.12 and dpool(sx, sz) >= 0 and math.hypot(x - sx, z - sz) > 5: b.set(x, W + 1, z, "minecraft:lily_pad")
        elif hsh(x, 5, z, 3746) < 0.25: b.set(x, W - 3, z, "minecraft:seagrass")
    # trees standing in the pool, its ring and the bank go
    cols = set(pool) | set(ring) | bank | {(x, z) for x in range(x1 - 2, x2 + 3) for z in range(z1 - 2, z2 + 3)}
    ntr = clear_trees(b, gr, T, cols, box)
    chg = (T != bf) | (Wt != NONE)
    clear_above(b, gr, T, chg, Wt)
    for (x, z) in bank:                                   # the bank's top: mud and grass
        c = ix(gr, x, z); b.set(x, W + 1, z, "minecraft:grass_block[snowy=false]" if hsh(x, 6, z, 3747) < 0.6 else "minecraft:coarse_dirt")
    meta["womb"] = dict(pool=sp["pool"], W=W, lair=[int(cx), W - 3, int(cz)], from_=[int(cx), W - 1, int(cz)], bait=[sx, W + 2, sz], bank=sorted([list(q) for q in bank]),
                        deck_k=kd, deck_cell=list(dc), clues_main=[c1, c2, c3], branch_a=[a1, a2], branch_b=[b1, b2], reeds=reeds, trees_removed=ntr,
                        search={k: sp[k] for k in ("trees", "water_cells", "deck_dist", "main_dist", "candidates")},
                        deco=[dict(kind="oar", x=oar[0] + 0.5, y=W + 1.05, z=oar[1] + 0.5, yaw=35)])
    meta["womb"]["remains_home"] = [b2[0] + 0.5, b2[1] + 0.1, b2[2] + 0.5]
    return b, gr, T, Wt, chg


# ======================================================================== terrain write, contract lines, main
def expected(T, Wt, cols, x, z, i, j):
    import r1_fens as RF
    return RF.expected_scan(T, Wt, cols, x, z, i, j)


def write_terrain(gr, T, Wt, b, mask, name, style):
    if Wt is None: Wt = np.full(T.shape, NONE, np.int32)
    now, nw = gr["live"], gr["lwater"]
    cols = {}
    for (x, y, z), s_ in b.v.items(): cols.setdefault((x, z), {})[y] = s_
    touch = np.zeros(T.shape, bool)
    for i, j in zip(*np.nonzero(mask)):
        x, z = j + gr["x1"], i + gr["z1"]
        eg, ew = expected(T, Wt, cols, x, z, i, j)
        if now[i, j] != eg or nw[i, j] != ew: touch[i, j] = True
    Hh = np.where(touch, T, NONE).astype(np.int32)
    lo = T.copy()
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): lo = np.minimum(lo, np.roll(np.roll(lo, dz, 0), dx, 1))
    Fl = np.minimum(np.minimum(T, now), lo) - 4
    Ww = np.where(touch, Wt, NONE).astype(np.int32)
    write_grid(os.path.join(OUT, "contracts_terrain_%s.bin" % name), gr["x1"], gr["z1"], Hh, Fl, Ww, style.astype(np.uint8),
               np.full(T.shape, R_STONE, np.uint8), np.zeros(T.shape, np.uint8))
    return int(touch.sum())


def contract_lines(meta):
    w = meta["wolf"]; l = meta["leshy"]; m = meta["womb"]
    def p(v): return ",".join(str(int(round(c))) for c in v)
    def fp(v): return ",".join("%.2f" % c for c in v)                  # the exact place of an item at its home
    def clue(cid, n, pt, text, p_, br=None):
        return 'clue %s %d %d %d %d "%s"%s p=%s' % (cid, n, pt[0], pt[1], pt[2], text, (" branch=%s" % br) if br else "", p_)
    L = ["# T-037 (generated by tools/build/r1_contracts.py from the world: do not edit; the texts are HQ T-037, 6)",
         'item r1_ring minecraft:gold_nugget "Кольцо Марты" "В полночь у дома, где он вырос, он может вспомнить." home=%s of=r1_wolf' % fp(w["ring_home"]),
         'item r1_remains minecraft:rotten_flesh "Останки из камышей" "Утроба выйдет на этот запах." home=%s of=r1_womb' % fp(m["remains_home"]),
         'contract r1_wolf region=r1 board=r0 slot=1 monster=heath_wolf lair=%s spawn=bait when=night bait=%s,3 from=%s alt=%s warn=15 duo=1 coop=bait,ritual_hold give_m=r1_ring '
         'title="Вой у мельницы" giver="Марта, вдова мельника" text="Мы жили в Вереске, у самой мельницы. Весной мой Ивар ушёл в лес за хворостом и не вернулся. А через месяц по ночам начал выть волк. Он кружит вокруг нашего дома — и ни разу не тронул дверь. Я ушла в Приют, а он всё воет. Приходит только ночью. Прошу вас: прежде чем убить, посмотрите ему в глаза."'
         % (p(w["lair"]), p(w["bait"]), ";".join(p(q) for q in w["froms"]), p(w["alt"])),
         clue("r1_wolf", 1, w["clues"][0], "Клочья рыжей шерсти на заборе огорода.", "fur"),
         clue("r1_wolf", 2, w["clues"][1], "Следы лап — и рядом босые, человеческие.", "track"),
         clue("r1_wolf", 3, w["clues"][2], "Вокруг дома мельника — ни одного следа лап. Дверь заложена изнутри.", "track"),
         clue("r1_wolf", 4, w["clues"][3], "Нора под корнями. Пахнет волком — и хлебом. На шнурке висит кольцо.", "fur"),
         'ritual r1_wolf %d %d %d r=3 item=r1_ring time=midnight secs=40 hold=12 human="Ивар, сын мельника" on_cure=last_ember:contract/r1/gen/wolf_cured' % tuple(w["circle"]),
         'contract r1_leshy region=r1 board=r0 slot=2 monster=grove_leshy lair=%s spawn=lair duo=1 coop=back,twin '
         'title="Дерево, что ходит" giver="Советчик" text="К востоку от моей рощи, среди тополей, стоит дерево, которого я не сажал. Птицы на него не садятся. Двое дровосеков из Вереска ушли туда за дровами и не вернулись. Я стар для таких дел. Подскажу одно: огня он не любит — как и всё, что слишком долго стояло на месте."' % p(l["lair"]),
         clue("r1_leshy", 1, l["clues"][0], "Щепа и кровь на траве. Кого-то волокли к тополям.", "blood"),
         clue("r1_leshy", 2, l["clues"][1], "Кора содрана на высоте двух ростов.", "bark"),
         clue("r1_leshy", 3, l["clues"][2], "Корни вспороли землю и ушли обратно.", "track"),
         clue("r1_leshy", 4, l["clues"][3], "Топор дровосека, вросший в корень.", "bark"),
         clue("r1_leshy", 5, l["clues"][4], "Одно дерево здесь дышит.", "bark"),
         'twin r1_leshy braziers a=%s b=%s kind=brazier facing=%s effect=weak dur=20 hint="Две старые жаровни. Дровосеки разжигали их вдвоём." text="Огонь с двух сторон — кора трескается!"'
         % (p(l["braziers"][0]), p(l["braziers"][1]), "north"),
         'contract r1_womb region=r1 board=r0 slot=3 monster=bog_womb lair=%s spawn=bait need=b bait=%s,3 bait_item=r1_remains from=%s rise=1 warn=10 duo=1 coop=split,bait give_b=r1_remains '
         'branch_a="к воде" branch_b="в камыши" fork_text="Здесь следы расходятся: слизь уходит к воде, кровь — в камыши." '
         'title="Тварь из протоки" giver="Ольгерд, перевозчик" text="Я возил людей через Топи на лодке, пока у Хижины что-то не утащило под воду лодку вместе с напарником. Вода там стоит чёрная, а по ночам булькает. Ведьмы молчат — им, видно, не мешает. Из воды его не достать: там оно дома."'
         % (p(m["lair"]), p(m["bait"]), p(m["from_"])),
         clue("r1_womb", 1, m["clues_main"][0], "Слизь на мостках. Тянется к западу.", "slime"),
         clue("r1_womb", 2, m["clues_main"][1], "Обломок весла в иле.", "track"),
         clue("r1_womb", 3, m["clues_main"][2], "Здесь следы расходятся: слизь уходит к воде, кровь — в камыши.", "slime"),
         clue("r1_womb", 1, m["branch_a"][0], "Пузыри со дна — большие, медленные.", "slime", "a"),
         clue("r1_womb", 2, m["branch_a"][1], "Оно там, внизу. Само не выйдет.", "slime", "a"),
         clue("r1_womb", 1, m["branch_b"][0], "Кровь на камышах. Что-то бросили и уползли.", "blood", "b"),
         clue("r1_womb", 2, m["branch_b"][1], "Останки. Оно вернётся за ними, если поднести их к воде.", "bone", "b")]
    from r1 import replace_lines
    replace_lines(os.path.join(ROOT, "contracts/contracts.txt"), ["# T-037", "item r1_", "contract r1_", "clue r1_", "ritual r1_", "twin r1_"], L)
    return L


def plan_png(meta, parts, path):
    from PIL import Image, ImageDraw
    ims = []
    for name, (gr, T, b) in parts.items():
        S = 5; h, w = T.shape
        im = Image.new("RGB", (w * S, h * S + 14)); d = ImageDraw.Draw(im)
        lo, hi = int(np.percentile(T, 2)), int(np.percentile(T, 98)) + 1
        tops = {}
        for (x, y, z), s in b.v.items():
            if s != "minecraft:air" and y >= tops.get((x, z), (-999, ""))[0]: tops[(x, z)] = (y, s)
        for i in range(h):
            for j in range(w):
                c = int(40 + 200 * (min(max(int(T[i, j]), lo), hi) - lo) / max(hi - lo, 1)); col = (c, c, c)
                if T[i, j] != gr["before"][i, j]: col = (c, c, min(255, c + 70))
                if gr["bwat"][i, j] != NONE: col = (40, 80, 200)
                t = tops.get((j + gr["x1"], i + gr["z1"]))
                if t:
                    s = t[1]
                    col = (40, 140, 40) if "leaves" in s else (110, 70, 30) if ("log" in s or "wood" in s or "roots" in s) else (255, 140, 0) if "campfire" in s else (90, 120, 255) if "water" in s else (200, 180, 120)
                d.rectangle([j * S, i * S + 14, j * S + S - 1, i * S + S + 13], fill=col)
        d.text((3, 1), "T-037 %s: x %d..%d z %d..%d, north up, 1 block = %d px; blue tint: changed ground" % (name, gr["x1"], gr["x2"], gr["z1"], gr["z2"], S), fill=(255, 255, 255))
        for key in ("clues", "clues_main", "branch_a", "branch_b"):
            for p in meta[name].get(key, []):
                d.ellipse([(p[0] - gr["x1"]) * S - 3, (p[2] - gr["z1"]) * S + 11, (p[0] - gr["x1"]) * S + S + 2, (p[2] - gr["z1"]) * S + S + 16], outline=(255, 0, 255))
        lp = meta[name]["lair"]; d.rectangle([(lp[0] - gr["x1"]) * S - 2, (lp[2] - gr["z1"]) * S + 12, (lp[0] - gr["x1"]) * S + S + 1, (lp[2] - gr["z1"]) * S + S + 15], outline=(255, 0, 0), width=2)
        ims.append(im)
    W_ = sum(i.size[0] for i in ims) + 10 * len(ims); H_ = max(i.size[1] for i in ims)
    out = Image.new("RGB", (W_, H_), (20, 20, 20)); x = 0
    for im in ims: out.paste(im, (x, 0)); x += im.size[0] + 10
    os.makedirs(os.path.dirname(path), exist_ok=True); out.save(path)


def zone_lines(meta):
    """no zone of our own: the glade stays survival (the braziers are lit with flint and steel; adventure would forbid it). Removes the
    line of an earlier draft."""
    from r1 import replace_lines
    replace_lines(os.path.join(ROOT, "zones/zones.txt"), ["leshy_glade "], [])
    return []


def main(plan_only=False):
    sp = P.spots(); meta = {}
    bw, gw, Tw_, Ww, mw = wolf_build(sp["wolf"], meta)
    bl, gl, Tl, Wl, ml = leshy_build(sp["leshy"], meta)
    bm, gm, Tm, Wm, mm = womb_build(sp["womb"], meta)
    plan_png(meta, {"wolf": (gw, Tw_, bw), "leshy": (gl, Tl, bl), "womb": (gm, Tm, bm)}, os.path.join(ROOT, "docs/reports/T-037/contracts_plan.png"))
    if plan_only:
        print(json.dumps({k: {q: v[q] for q in ("lair",)} for k, v in meta.items()})); return
    # the blocks stay in their places + seams
    import r1
    plots = {p["id"]: p for p in r1.read_plots()}
    def inplot(pid, x, z): p = plots[pid]; return float(r1.plot_dist(p, np.array(x), np.array(z))) - p["m"] <= 0
    r_ = sp["leshy"]["rect"]
    for (b, ok) in ((bw, lambda x, z: inplot("heather", x, z)), (bm, lambda x, z: inplot("fens", x, z)),
                    (bl, lambda x, z: float(P.rect_dist(r_, np.array(x), np.array(z))) <= P.LESHY_SEAM or (x, z) in leshy_extra(meta))):
        bad = [k for k in b.v if not ok(k[0], k[2])]
        if bad: raise SystemExit("blocks outside the places: %s" % bad[:5])
    ncw = write_terrain(gw, Tw_, Ww, bw, mw, "wolf", np.full(Tw_.shape, S_COARSE))
    ncl = write_terrain(gl, Tl, Wl, bl, ml, "leshy", np.full(Tl.shape, S_FOREST))
    st = np.full(Tm.shape, S_FOREST); st[Wm != NONE] = S_BED
    ncm = write_terrain(gm, Tm, Wm, bm, mm, "womb", st)
    b = B("contracts")
    for x in (bw, bl, bm): b.v.update(x.v)
    n = b.write_placements(os.path.join(OUT, "contracts.txt"))
    np.savez_compressed(os.path.join(OUT, "contracts_T.npz"), Tw=Tw_, xw=gw["x1"], zw=gw["z1"], Tl=Tl, xl=gl["x1"], zl=gl["z1"], Tm=Tm, xm=gm["x1"], zm=gm["z1"])
    json.dump(dict(rect=sp["leshy"]["rect"], margin=P.LESHY_SEAM, cells=sorted([list(c) for c in leshy_extra(meta)])), open(os.path.join(OUT, "leshy_place.json"), "w"))
    meta["lines"] = contract_lines(meta)
    meta["zones"] = zone_lines(meta)
    import contracts_dp
    meta["gen"] = contracts_dp.run(meta)
    meta.update(terrain_columns=[ncw, ncl, ncm], blocks=n)
    json.dump(meta, open(os.path.join(OUT, "contracts.json"), "w"), ensure_ascii=False, default=lambda o: int(o) if isinstance(o, np.integer) else float(o) if isinstance(o, np.floating) else str(o))
    print("contracts: terrain %d + %d + %d columns, %d blocks; wolf lair %s (bait %.1f, circle %.1f); leshy glade %s L %d work %s; womb pool %s"
          % (ncw, ncl, ncm, n, meta["wolf"]["lair"], meta["wolf"]["lair_bait"], meta["wolf"]["lair_circle"], meta["leshy"]["rect"], meta["leshy"]["L"],
             meta["leshy"]["work"], meta["womb"]["pool"]))


def leshy_extra(meta):
    """the cells of the leshy place outside its rect + seam: the poplar of clue 2 and the roots of clues 3, 4 (on the way from the trail)"""
    l = meta["leshy"]; out = set()
    for c in l["clues"][1:4]:
        for dx in (-1, 0, 1, 2):
            for dz in (-1, 0, 1, 2): out.add((c[0] + dx, c[2] + dz))
    # the crown of the clue-2 poplar (radius 2)
    c = l["clues"][1]
    for dx in range(-2, 4):
        for dz in range(-2, 4): out.add((c[0] + dx, c[2] + dz))
    return out


if __name__ == "__main__" and sys.argv[1:2] == ["search"]:
    P.search()
elif __name__ == "__main__" and sys.argv[1:2] == ["plan"]:
    main(plan_only=True)
elif __name__ == "__main__":
    main()
