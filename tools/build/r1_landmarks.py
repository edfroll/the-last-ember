#!/usr/bin/env python3
"""T-035: the Sword in the Poplars (`poplar_sword`, card 5.4) and the Burnt Watchtower (`watchtower`, card 5.5, HQ answer 5) on their
places + seams; the notes and the echo of voices of all four swords of R1 (datapack, tools/build/landmarks_dp.py).

  python3 tools/build/r1_landmarks.py        -> server/build/r1/landmarks.txt (tools/blockwriter.sh apply), landmarks_terrain_p.bin /
                                                landmarks_terrain_w.bin (tools/terrain.sh apply), landmarks.json (points for the datapack,
                                                the tests, the bot), landmarks_T.npz (the ground the step writes), the zone lines,
                                                datapack function/swords/gen/*, dialog/swords/*, plan docs/reports/T-035/landmarks_plan.png
  python3 tools/build/r1_landmarks.py plan   only the plan (needs the scans)
Inputs: server/build/r1/poplar_sword_pre.bin, watchtower_pre.bin (the boxes now; the first run keeps the ground in
landmarks_before_<name>.npz), cemetery.json, castle.json, heather.json (the notes of swords 2..4), the saved world (worldblocks: the
cells by the notes of swords 2..4 a player walks to). Re-run on the built places: 0 columns changed."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import landmarks_plan as P
from landmarks_plan import ix, NONE
from lib import B, Mix, h as hsh
from scanio import write_grid

ROOT = P.ROOT; OUT = P.OUT
H = int(os.environ.get("LE_WATCH_H", P.H_DEFAULT))

BLADE = Mix({"andesite": 55, "stone": 45}, salt=3501)
RUST = "minecraft:brown_terracotta"
GUARD_SLAB = "minecraft:stone_brick_slab[type=%s,waterlogged=false]"
WALL = Mix({"cobblestone": 40, "stone_bricks": 34, "mossy_cobblestone": 6, "cracked_stone_bricks": 10, "andesite": 10}, salt=3502)
BURNT = Mix({"blackstone": 55, "coal_block": 25, "polished_blackstone_bricks": 20}, salt=3503)
FLOOR = Mix({"cobblestone": 40, "stone_bricks": 30, "cracked_stone_bricks": 15, "blackstone": 10, "gravel": 5}, salt=3504)
HILL_TOP = Mix({"coarse_dirt": 50, "podzol[snowy=false]": 32, "grass_block[snowy=false]": 12, "rooted_dirt": 6}, salt=3505)
HILL_ROCK = Mix({"stone": 55, "andesite": 35, "cobblestone": 10}, salt=3506)
PATH_FULL = Mix({"coarse_dirt": 55, "cobblestone": 25, "stone": 20}, salt=3507)
PATH_SLAB = Mix({"cobblestone_slab[type=bottom,waterlogged=false]": 55, "stone_slab[type=bottom,waterlogged=false]": 45}, salt=3508)
S_GRASS, S_COARSE, R_STONE = 1, 3, 0


def stair(facing, half="bottom"): return "minecraft:stone_brick_stairs[facing=%s,half=%s,shape=straight,waterlogged=false]" % (facing, half)


# ======================================================================== the Sword in the Poplars
def poplar_tree(b, x, gy, z, color, height, salt, avoid=()):
    """a poplar: trunk `height` from gy+1, a column crown (radius 1..2) over the top 6..7 of it, persistent leaves; returns the crown top"""
    leaves = "minecraft:%s_poplar_leaves[distance=7,persistent=true,waterlogged=false]" % color
    for y in range(gy + 1, gy + height + 1): b.set(x, y, z, "minecraft:poplar_log[axis=y]")
    top = gy + height + 2
    prof = [1, 2, 2, 2, 2, 1, 1, 0, 0]
    for k, r in enumerate(prof):
        y = top - len(prof) + 1 + k
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if dx * dx + dz * dz > r * r + (1 if r == 2 else 0): continue
                if (dx, dz) == (0, 0) and y <= gy + height: continue
                if r == 2 and abs(dx) == 2 and abs(dz) >= 1 and hsh(x + dx, y, z + dz, salt) < 0.6: continue
                if hsh(x + dx, y, z + dz, salt + 1) < 0.08: continue      # side holes
                p = (x + dx, y, z + dz)
                if p in avoid or b.get(*p) not in (None, "minecraft:air"): continue
                b.set(*p, leaves)
    return top


def poplar_build(gr, pl, meta):
    b = B("poplar_sword")
    L = pl["L"]; T = pl["T"]
    x1, z1, x2, z2 = P.GLADE
    # the sword: blade plane along x (broad side to the trail in the north), centre column xc, leaning south (top +1 in z)
    xc, zb = -251, -91
    def lean(y): return 1 if y >= L + 8 else 0           # the blade steps south once in its upper part (a slight lean)
    cells = {}
    trunk_x = xc + 1                                       # the poplar grows against the blade, through the guard
    for y in range(L - 2, L + 10):                        # blade: buried 3, seen 9 (L+1..L+9), one block wide
        zz = zb + lean(y)
        s_ = BLADE.at(xc, y, zz)
        if L + 2 <= y <= L + 8 and hsh(xc, y, zz, 3512) < 0.22: s_ = RUST
        cells[(xc, y, zz)] = s_
        if L + 2 <= y <= L + 9:                           # the west edge: a thin flange (a wall joined to the blade), from the ground up
            cells[(xc - 1, y, zz)] = "minecraft:andesite_wall[east=low,north=none,south=none,up=%s,waterlogged=false,west=none]" % ("true" if y in (L + 2, L + 9) else "false")
    gy = L + 10; zg = zb + lean(gy)
    # guard (5): x xc-2 .. xc+2, the poplar's trunk in place of the block at xc+1; the end at xc+2 holds the trunk from the outside
    cells[(xc - 2, gy, zg)] = stair("east", "top")         # the west quillon curves (an upside-down stair)
    cells[(xc - 1, gy, zg)] = GUARD_SLAB % "double"
    cells[(xc, gy, zg)] = "minecraft:chiseled_stone_bricks"
    cells[(xc + 2, gy, zg)] = stair("west", "top")         # the east quillon, round the trunk
    cells[(xc - 2, gy + 1, zg)] = GUARD_SLAB % "bottom"
    cells[(xc + 2, gy + 1, zg)] = GUARD_SLAB % "bottom"
    for y in (gy + 1, gy + 3): cells[(xc, y, zg)] = "minecraft:dark_oak_log[axis=y]"
    cells[(xc, gy + 2, zg)] = "minecraft:iron_chain[axis=y,waterlogged=false]"      # the grip bound with a chain
    cells[(xc, gy + 4, zg)] = "minecraft:chiseled_stone_bricks"                      # the pommel (14 over the glade)
    for p, s in cells.items(): b.set(*p, s)
    sword_top = gy + 4
    # the red poplar: trunk from the ground at the guard's east end up through the guard to over the pommel, crown top L+19
    tz = zg
    for y in range(L + 1, L + 17): b.set(trunk_x, y, tz, "minecraft:poplar_log[axis=y]")
    b.set(trunk_x + 1, L + 12, tz, "minecraft:poplar_log[axis=x]")      # two short boughs
    b.set(trunk_x, L + 14, tz + 1, "minecraft:poplar_log[axis=z]")
    leaves = "minecraft:red_poplar_leaves[distance=7,persistent=true,waterlogged=false]"
    prof = {L + 11: 1, L + 12: 2, L + 13: 2, L + 14: 2, L + 15: 2, L + 16: 2, L + 17: 1, L + 18: 1, L + 19: 0}
    for y, r in prof.items():
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if dx * dx + dz * dz > r * r + (1 if r == 2 else 0): continue
                x, z = trunk_x + dx, tz + dz
                if x <= xc and y <= sword_top + 1: continue                  # the hilt and the pommel stay open to the trail
                if (x, z) == (trunk_x, tz) and y <= L + 16: continue
                if hsh(x, y, z, 3513) < 0.07: continue
                if b.get(x, y, z) not in (None,): continue
                b.set(x, y, z, leaves)
    crown_top = L + 19
    # roots: rooted dirt round the trunk in the ground, two root knees
    for (dx, dz) in ((0, 1), (1, 0), (1, 1), (0, -1), (1, -1), (2, 0)):
        b.set(trunk_x + dx, L, tz + dz, "minecraft:rooted_dirt")
    b.set(trunk_x + 1, L + 1, tz, "minecraft:poplar_wood[axis=x]")
    # the other poplars round the glade (yellow, orange), at least 3 from the sword
    spots = [(-255, -95, "yellow", 9), (-246, -96, "orange", 10), (-256, -86, "orange", 8), (-247, -85, "yellow", 11), (-258, -91, "yellow", 10)]
    trees = []
    for (x, z, col, hh) in spots:
        dmin = min(math.hypot(x - c[0], z - c[2]) for c in cells)
        if dmin < 3: raise SystemExit("STOP a poplar %d %d is %.1f from the sword" % (x, z, dmin))
        gy0 = int(T[ix(gr, x, z)])
        top = poplar_tree(b, x, gy0, z, col, hh, 3520 + len(trees))
        trees.append([x, gy0, z, col, top])
    # grass on the glade (short grass, a few ferns), not on the sword, the trunk, the note and the helmets
    keep_free = {(xc, zb - 1), (xc - 1, zb - 1), (xc + 1, zb - 1), (trunk_x, tz), (trunk_x - 1, tz + 1), (trunk_x + 1, tz + 1), (trunk_x - 1, tz - 1)}
    for x in range(x1 - 2, x2 + 3):
        for z in range(z1 - 2, z2 + 3):
            if (x, z) in keep_free: continue
            gy0 = int(T[ix(gr, x, z)])
            if b.get(x, gy0 + 1, z) is not None or b.get(x, gy0, z) is not None: continue
            r_ = hsh(x, 0, z, 3530)
            if r_ < 0.42: b.set(x, gy0 + 1, z, "minecraft:short_grass")
            elif r_ < 0.47: b.set(x, gy0 + 1, z, "minecraft:fern")
    # the note at the foot of the blade (north side, towards the trail) and the echo point in front of it
    note = dict(x=xc + 0.5 - 0.6, y=L + 1.0, z=zb - 0.35, yaw=12, stand=[xc - 1, L + 1, zb - 2])
    echo = dict(x=xc, y=L + 1, z=zb - 2)
    ghosts = [[xc - 3.5, L + 1, zb - 0.5], [xc + 0.5, L + 1, zb - 3.2], [xc + 4.5, L + 1, zb + 1.5]]
    # three helmets half sunk in the grass by the roots
    deco = [dict(site=1, kind="helmet_iron", x=trunk_x - 0.45, y=L + 1.12, z=tz + 1.6, yaw=40, pitch=18, roll=-25, scale=0.85),
            dict(site=1, kind="helmet_chain", x=trunk_x + 1.55, y=L + 1.1, z=tz - 0.6, yaw=-70, pitch=-12, roll=30, scale=0.85),
            dict(site=1, kind="helmet_leather", x=trunk_x + 0.7, y=L + 1.08, z=tz + 2.3, yaw=160, pitch=24, roll=10, scale=0.85)]
    meta["poplar"] = dict(L=L, work=pl["work"], sword=[xc, zb], sword_cells=len(cells), sword_top=sword_top, guard_y=gy, trunk=[trunk_x, tz],
                          crown_top=crown_top, trees=trees, glade=list(P.GLADE))
    return b, note, echo, ghosts, deco


# ======================================================================== the Burnt Watchtower
def tower_build(b, Hf, meta):
    """the burnt tower 7 x 7 (walls 1 thick), floor feet Hf (ground block Hf-1), walls to the platform: its stone floor at Hf+11 (feet
    Hf+12), the stair of surviving steps along the walls (one lap, landings in three corners), the parapet, the black beams, the
    entrance from the south"""
    cx, cz = P.TOWER_C; F = Hf - 1                   # F: the floor block level of the ground floor
    TOP = F + 12                                     # the platform's floor block (feet TOP + 1 = Hf + 12)
    xs, zs = range(cx - 3, cx + 4), range(cz - 3, cz + 4)
    # foundation and floor
    for x in xs:
        for z in zs:
            for y in range(F - 3, F + 1): b.set(x, y, z, FLOOR.at(x, y, z) if y == F else "minecraft:cobblestone")
    # walls F+1 .. TOP; burnt patches (blackstone, coal) in blobs, more to the top
    for x in xs:
        for z in zs:
            if x in (cx - 3, cx + 3) or z in (cz - 3, cz + 3):
                for y in range(F + 1, TOP + 1):
                    n = math.sin(x * 0.9 + y * 0.45) * math.cos(z * 0.8 - y * 0.3) + 0.3 * (hsh(x, y, z, 3540) - 0.5)
                    b.set(x, y, z, BURNT.at(x, y, z) if n > 0.55 - 0.03 * (y - F) else WALL.at(x, y, z))
    # the doorway in the south wall (2 high, a charred lintel)
    for y in (F + 1, F + 2): b.set(cx, y, cz + 3, "minecraft:air")
    b.set(cx, F + 3, cz + 3, "minecraft:stripped_dark_oak_log[axis=x]")
    # a few gaps (burnt-out windows) in the walls, not on the north
    for (x, y, z) in ((cx + 3, F + 7, cz), (cx - 3, F + 9, cz - 1), (cx + 1, F + 10, cz + 3)): b.set(x, y, z, "minecraft:air")
    # the stair: entry (cx, cz+2) on the floor, one lap counter-clockwise seen from above: east along the south side, north, west, south
    seq = [((cx + 1, cz + 2), "east"), ((cx + 2, cz + 2), "land"),
           ((cx + 2, cz + 1), "north"), ((cx + 2, cz), "north"), ((cx + 2, cz - 1), "north"), ((cx + 2, cz - 2), "land"),
           ((cx + 1, cz - 2), "west"), ((cx, cz - 2), "west"), ((cx - 1, cz - 2), "west"), ((cx - 2, cz - 2), "land"),
           ((cx - 2, cz - 1), "south"), ((cx - 2, cz), "south"), ((cx - 2, cz + 1), "south"), ((cx - 2, cz + 2), "south"),
           ((cx - 1, cz + 2), "east")]
    f = F + 1; steps = []; open_over = set()
    for (x, z), k in seq:
        if k != "land": f += 1
        # the step block at f-1 (its top = feet f), a full block under a landing; filled under it
        b.set(x, f - 1, z, stair(k) if k != "land" else WALL.at(x, f - 1, z))
        for y in range(F + 1, f - 1): b.set(x, y, z, "minecraft:stone_bricks" if hsh(x, y, z, 3541) < 0.6 else "minecraft:cobblestone")
        for y in range(f, f + 3): b.set(x, y, z, "minecraft:air")
        if f + 2 >= TOP: open_over.add((x, z))
        steps.append([x, z, f])
    if f != TOP + 1: raise SystemExit("STOP the stair ends at feet %d, the platform is at %d" % (f, TOP + 1))
    # the ground floor's middle 3 x 3 and the entry: air to the platform, debris and the fallen beams
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2):
            for y in range(F + 1, TOP): b.set(x, y, z, "minecraft:air")
    for y in range(F + 1, TOP): b.set(cx, y, cz + 2, "minecraft:air")
    b.set(cx - 1, F + 1, cz - 1, "minecraft:stripped_dark_oak_log[axis=x]"); b.set(cx, F + 1, cz - 1, "minecraft:stripped_dark_oak_log[axis=x]")
    b.set(cx + 1, F + 1, cz, "minecraft:dark_oak_log[axis=z]"); b.set(cx + 1, F + 1, cz + 1, "minecraft:dark_oak_log[axis=z]")
    b.set(cx - 1, F + 1, cz + 1, "minecraft:coal_block")
    b.set(cx - 1, F + 2, cz - 1, "minecraft:stone_brick_slab[type=bottom,waterlogged=false]")
    b.set(cx + 1, F + 1, cz - 1, "minecraft:cobblestone_slab[type=bottom,waterlogged=false]")
    # the platform: the stone floor over the interior except the stairwell
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 2, cz + 3):
            if (x, z) in open_over and (x, z) != (cx - 1, cz + 2): continue
            if (x, z) == (cx - 1, cz + 2): continue      # the last step itself
            b.set(x, TOP, z, FLOOR.at(x, TOP, z) if FLOOR.at(x, TOP, z) != "minecraft:gravel" else "minecraft:cobblestone")
    # the parapet on the wall tops (stone brick walls), broken in places but whole on the north side; corners with black beams
    for x in xs:
        for z in zs:
            if not (x in (cx - 3, cx + 3) or z in (cz - 3, cz + 3)): continue
            north = z == cz - 3
            corner = x in (cx - 3, cx + 3) and z in (cz - 3, cz + 3)
            if corner: continue
            if not north and hsh(x, TOP + 1, z, 3542) < 0.35: continue              # fallen
            b.set(x, TOP + 1, z, "minecraft:stone_brick_wall")
    # the black beams of the burnt wooden top: posts in the corners (4..6 high, one broken short), two leaning stubs
    for (x, z), hh in (((cx - 3, cz - 3), 5), ((cx + 3, cz - 3), 6), ((cx + 3, cz + 3), 3), ((cx - 3, cz + 3), 4)):
        for y in range(TOP + 1, TOP + 1 + hh): b.set(x, y, z, "minecraft:dark_oak_log[axis=y]" if y < TOP + hh else "minecraft:stripped_dark_oak_log[axis=y]")
    b.set(cx - 2, TOP + 5, cz - 3, "minecraft:dark_oak_log[axis=x]"); b.set(cx - 1, TOP + 5, cz - 3, "minecraft:dark_oak_log[axis=x]")
    b.set(cx + 3, TOP + 6, cz - 2, "minecraft:dark_oak_log[axis=z]")
    b.set(cx + 2, TOP + 3, cz + 3, "minecraft:dark_oak_log[axis=x]")
    # the view point: the middle of the north parapet; a stone step (bottom slab) by it lifts the eye over the parapet
    vx, vz = cx, cz - 2
    b.set(vx, TOP + 1, vz, "minecraft:stone_brick_slab[type=bottom,waterlogged=false]")
    # the spyglass post (dark oak fence on the parapet east of the view point), the note on the parapet west of it, one lantern
    b.set(cx + 1, TOP + 1, cz - 3, "minecraft:dark_oak_fence")
    b.set(cx + 2, TOP + 1, cz - 2, "minecraft:lantern[hanging=false,waterlogged=false]")
    eye = [vx + 0.5, TOP + 1.5 + 1.62, vz + 0.5]
    note = dict(x=cx - 1 + 0.5, y=TOP + 2.0, z=cz - 3 + 0.5, yaw=-8, stand=[cx - 1, TOP + 1, cz - 2])
    deco = [dict(site=5, kind="spyglass", x=cx + 1 + 0.5, y=TOP + 2.55, z=cz - 3 + 0.5, yaw=0, pitch=-8, roll=0, scale=0.8, display="fixed")]
    meta["tower"] = dict(c=[cx, cz], floor_feet=Hf, platform_feet=TOP + 1, platform_block=TOP, steps=steps, eye=eye, view=[vx, vz],
                         lantern=[cx + 2, TOP + 1, cz - 2], spyglass=[cx + 1, TOP + 1, cz - 3], door=[cx, F + 1, cz + 3])
    return note, deco


def under_water(gr, inside):
    cp = os.path.join(OUT, "landmarks_water.npz"); key = P.frame_key()
    if os.path.exists(cp):
        d = np.load(cp)
        if str(d["key"]) == key: return [tuple(int(t) for t in q) for q in d["pos"]]
    import worldblocks
    W = worldblocks.World(gr["x1"], gr["z1"], gr["x2"], gr["z2"], -64, 140)
    pos = []
    for i, j in zip(*np.nonzero(inside)):
        x, z = j + gr["x1"], i + gr["z1"]
        for y in range(-64, 140):
            s_ = W.get(x, y, z)
            if s_ and (s_.split("[")[0] in ("minecraft:water", "minecraft:bubble_column") or "waterlogged=true" in s_): pos.append((x, y, z))
    np.savez_compressed(cp, pos=np.array(pos or np.zeros((0, 3)), np.int32), key=key)
    return pos


ROCK_OUT = Mix({"stone": 34, "andesite": 26, "tuff": 20, "cobblestone": 12, "mossy_cobblestone": 8}, salt=3560)
OUT_COVER = 0.20             # T-035b: 15..25 % of the slopes are rock
OUT_SOUTH = 0.35             # the south slope (the serpentine): fewer
OUT_PATH = 2                 # no rock nearer than 2 to the serpentine (Chebyshev), no ledge nearer than 3
DEAD_AT = lambda cx, cz: [(cx - 22, cz - 14), (cx + 19, cz - 20), (cx + 24, cz + 6), (cx - 26, cz + 12), (cx + 6, cz - 30)]

def outcrops(gr, T, inside, pathT, meta):
    """T-035b: rock outcrops on the slopes between the pad and the seam. Patches 3..8 across (ellipses with ragged edges), centres in
    the order of a position hash, taken with weight 1 on the north, east and west slopes and OUT_SOUTH on the south one, until OUT_COVER
    of the slope is rock; ~45 % of the patches of 4+ are ledges: the terrain rises 1..3 in their middle (columns: no overhangs). T is
    changed in place. Returns ({(x, z)} rock cells, {(x, z)} raised cells)."""
    cx, cz = P.TOWER_C; X, Z = gr["X"], gr["Z"]
    rt = np.hypot(X - cx, Z - cz); dP = np.hypot(X - P.WCX, Z - P.WCZ)
    slope_m = inside & (rt > P.PAD_R + 1) & (dP <= P.SEAM_R - 2)
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5): slope_m[ix(gr, x, z)] = False
    near = np.zeros(T.shape, np.int32) + 99          # Chebyshev distance to the serpentine (capped)
    for (x, z) in pathT:
        i, j = ix(gr, x, z)
        for di in range(-3, 4):
            for dj in range(-3, 4):
                ii, jj = i + di, j + dj
                if 0 <= ii < T.shape[0] and 0 <= jj < T.shape[1]: near[ii, jj] = min(near[ii, jj], max(abs(di), abs(dj)))
    dead = DEAD_AT(cx, cz)
    def free(x, z): return all(max(abs(x - a), abs(z - c)) > 1 for (a, c) in dead)
    total = int(slope_m.sum()); rock = set(); raised = set(); patches = []
    T0 = T.copy()
    cells = sorted(((int(X[i, j]), int(Z[i, j])) for i, j in zip(*np.nonzero(slope_m))), key=lambda c: hsh(c[0], 7, c[1], 3562))
    for (x, z) in cells:
        if len(rock) >= OUT_COVER * total: break
        a = math.degrees(math.atan2(z - cz, x - cx)) % 360
        south = 45 < a < 135
        if hsh(x, 1, z, 3563) > (OUT_SOUTH if south else 1.0): continue
        if near[ix(gr, x, z)] < OUT_PATH + 3: continue
        d = 3 + int(hsh(x, 2, z, 3564) * 6)          # 3..8 across
        ra, rb = d / 2.0, max(1.5, d / 2.0 * (0.55 + 0.45 * hsh(x, 3, z, 3565)))
        th = hsh(x, 4, z, 3566) * math.pi
        if any(math.hypot(x - p[0], z - p[1]) < p[2] + ra + 2 for p in patches): continue
        mine = []
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                u = dx * math.cos(th) + dz * math.sin(th); v = -dx * math.sin(th) + dz * math.cos(th)
                nd = math.hypot(u / ra, v / rb) + (hsh(x + dx, 5, z + dz, 3567) - 0.5) * 0.35
                if nd > 1: continue
                q = (x + dx, z + dz); i, j = ix(gr, *q)
                if not (0 <= i < T.shape[0] and 0 <= j < T.shape[1]) or not slope_m[i, j] or near[i, j] < OUT_PATH or not free(*q): continue
                mine.append((q, nd))
        if len(mine) < 5: continue
        ledge = d >= 4 and hsh(x, 6, z, 3568) < 0.45
        hgt = 1 + int(hsh(x, 8, z, 3569) * 3)         # 1..3
        for (q, nd) in mine:
            rock.add(q)
            if ledge and nd < 0.8 and near[ix(gr, *q)] >= OUT_PATH + 1:
                k = max(1, int(round(hgt * min(1.0, (0.8 - nd) / 0.45))))
                T[ix(gr, *q)] = int(T0[ix(gr, *q)]) + k; raised.add(q)
        patches.append((x, z, ra, ledge, hgt if ledge else 0))
    # the share by side (N, E, S, W round the tower)
    side = {}
    for i, j in zip(*np.nonzero(slope_m)):
        x, z = int(X[i, j]), int(Z[i, j]); a = math.degrees(math.atan2(z - cz, x - cx)) % 360
        k = "ESWN"[int(((a + 45) % 360) // 90)]; t_ = side.setdefault(k, [0, 0]); t_[0] += 1; t_[1] += (x, z) in rock
    meta["outcrops"] = dict(patches=len(patches), ledges=sum(1 for p in patches if p[3]), rock_cells=len(rock), raised_cells=len(raised),
                            slope_cells=total, share=round(len(rock) / max(total, 1), 3),
                            by_side={k: round(v[1] / max(v[0], 1), 3) for k, v in sorted(side.items())},
                            ledge_h=[p[4] for p in patches if p[3]],
                            ledges_at=[[p[0], p[1], p[4], int(T[ix(gr, p[0], p[1])])] for p in patches if p[3]])
    return rock, raised


def watch_build(gr, Hf, meta):
    """the hill (terrain), its surface, the serpentine, the dead trees, the tower; returns (b, T, note, deco)"""
    hill = P.watch_hill(gr, Hf - 1)
    cells, centre, lands, _ = P.serpentine(gr, hill, Hf - 1)
    T = hill["T"].copy(); inside = hill["inside"]
    b = B("watchtower")
    # the serpentine: feet in half blocks; ground = the block under; a half = slab on top of it
    pathT = {}
    for (x, z), f2 in cells.items():
        g = (f2 - 1) // 2                 # the block under the feet (full: f2 even -> f2/2 - 1; half: slab at (f2-1)//2)
        if f2 % 2 == 0: pathT[(x, z)] = f2 // 2 - 1
        else: pathT[(x, z)] = (f2 - 1) // 2      # the slab's own y (the scan reads a slab as ground)
    for (x, z), t in pathT.items(): T[ix(gr, x, z)] = t if cells[(x, z)] % 2 == 0 else t - 1
    # the cells round the path: no deeper than 1 under its edge on the downhill side (a berm), the uphill side as the hill is
    for (x, z), t in pathT.items():
        for (dx, dz) in P.DIRS4 + ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            q = (x + dx, z + dz)
            if q in pathT: continue
            i, j = ix(gr, *q)
            if not inside[i, j]: continue
            T[i, j] = max(int(T[i, j]), t - 1)
    # the pad and the tower: T = Hf - 1 under the tower and round it
    cx, cz = P.TOWER_C
    for x in range(cx - 3, cx + 4):
        for z in range(cz - 3, cz + 4): T[ix(gr, x, z)] = Hf - 4      # the tower's foundation goes there (blocks)
    # T-035b: rock outcrops on the slopes (patches 3..8 across, some of them ledges standing 1..3 over the slope)
    rock, raised = outcrops(gr, T, inside, pathT, meta)
    # surface blocks: path (full or slab), steep -> rock, else the hill palette; all over the hill (inside), not under the tower
    slope = np.zeros(T.shape, np.int32)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): slope = np.maximum(slope, np.abs(T - np.roll(np.roll(T, dz, 0), dx, 1)))
    tower_cells = {(x, z) for x in range(cx - 3, cx + 4) for z in range(cz - 3, cz + 4)}
    for i, j in zip(*np.nonzero(inside)):
        x, z = j + gr["x1"], i + gr["z1"]
        if (x, z) in tower_cells: continue
        t = int(T[i, j])
        if (x, z) in pathT:
            if cells[(x, z)] % 2 == 0: b.set(x, t, z, PATH_FULL.at(x, t, z))
            else: b.set(x, t, z, PATH_FULL.at(x, t, z)); b.set(x, t + 1, z, PATH_SLAB.at(x, t + 1, z))
            continue
        if (x, z) in rock:
            # the outcrop: its top and its sides down to the lowest neighbour (+ 1 below): stone, andesite, tuff, cobble, moss
            lo = min(int(T[ix(gr, x + dx, z + dz)]) for (dx, dz) in P.DIRS4)
            for y in range(min(lo, t - 1), t + 1): b.set(x, y, z, ROCK_OUT.at(x, y, z))
            if hsh(x, t, z, 3561) < 0.12 and (x, z) not in raised: b.set(x, t, z, "minecraft:moss_block")
            continue
        if slope[i, j] >= 3: b.set(x, t, z, HILL_ROCK.at(x, t, z))
        else: b.set(x, t, z, HILL_TOP.at(x, t, z))
        if slope[i, j] >= 3: b.set(x, t - 1, z, HILL_ROCK.at(x, t - 1, z))
    # dead trees: bare dark oak trunks 4..7 on the slopes (not on the path, not on the pad)
    rng = DEAD_AT(cx, cz)
    dead = []
    for k, (x, z) in enumerate(rng):
        if any(abs(x - px) <= 2 and abs(z - pz) <= 2 for (px, pz) in pathT): continue
        t = int(T[ix(gr, x, z)]); hh = 4 + int(hsh(x, 0, z, 3550) * 4)
        for y in range(t + 1, t + 1 + hh): b.set(x, y, z, "minecraft:dark_oak_log[axis=y]")
        if hh >= 5: b.set(x + 1, t + hh - 1, z, "minecraft:dark_oak_log[axis=x]")
        if hh >= 6: b.set(x, t + hh - 2, z - 1, "minecraft:dark_oak_log[axis=z]")
        b.set(x, t, z, "minecraft:coarse_dirt"); dead.append([x, t, z, hh])
    # HQ T-035, 2: no water in the place + seam: the lake is gone with the terrain write; the water left under the old lake bed (caves,
    # aquifers, y 8..63) is filled with stone (read from the world before the step, kept in landmarks_water.npz by the frame's key)
    wpos = under_water(gr, inside)
    nfill = 0
    for (x, y, z) in wpos:
        i, j = ix(gr, x, z)
        if y < int(T[i, j]) and b.get(x, y, z) is None: b.set(x, y, z, "minecraft:stone"); nfill += 1
    meta.setdefault("watch_fill", nfill)
    note, deco = tower_build(b, Hf, meta)
    # the pad in front of the door: path blocks from the serpentine's top to the doorway
    for z in range(cz + 4, cz + P.PAD_R - 1):
        for x in (cx - 1, cx):
            if (x, z) not in pathT: b.set(x, Hf - 1, z, PATH_FULL.at(x, Hf - 1, z))
    # the slopes by direction (HQ answer: the report gives them): from the pad's edge (r PAD_R round the tower) to the seam's edge along
    # 8 rays, the drop over the run of the written ground; and the mean over 360 rays
    cxw, czw = P.TOWER_C
    def ray(a):
        ux, uz = math.cos(math.radians(a)), math.sin(math.radians(a)); t = P.PAD_R; last = None
        while True:
            x, z = int(round(cxw + t * ux)), int(round(czw + t * uz))
            if math.hypot(x - P.WCX, z - P.WCZ) > P.SEAM_R: break
            last = (t, int(T[ix(gr, x, z)])); t += 0.5
        return (Hf - 1 - last[1]) / max(last[0] - P.PAD_R, 1), last[0] - P.PAD_R, Hf - 1 - last[1]
    names = {270: "N", 315: "NE", 0: "E", 45: "SE", 90: "S", 135: "SW", 180: "W", 225: "NW"}
    slopes = {names[a]: "1:%.2f (drop %d over %.0f)" % (1 / ray(a)[0], ray(a)[2], ray(a)[1]) for a in names}
    allr = [ray(a)[0] for a in range(360)]
    slope_stats = dict(by_dir=slopes, mean="1:%.2f" % (1 / (sum(allr) / len(allr))), steepest="1:%.2f" % (1 / max(allr)), gentlest="1:%.2f" % (1 / min(allr)))
    meta["watch"] = dict(slopes=slope_stats, filled=meta.pop("watch_fill", 0), H=Hf, path=[list(c) for c in centre], landings=[list(l) for l in lands], path_cells=len(cells), dead=dead,
                         E_min=float(hill["E"].min()), E_max=float(hill["E"].max()))
    return b, T, note, deco, cells, pathT


# ======================================================================== the swords 2..4: notes and echo points from their places
def find_spot(name, start, sign, box, y1, y2, ghosts_n, prefer=None):
    """the cell a player walks to next to a sign (BFS without jumps over the blocks of the saved world from `start` = (x, z, feet
    near)): the reachable cell nearest the sign (not under it), the note on its ground pushed 0.3 towards the sign, the echo point the
    same cell; the silhouettes on reachable cells 2..4.5 from it, spread round it"""
    import worldblocks
    from walkcheck import surfaces, reach
    W0 = worldblocks.World(box[0], box[1], box[2], box[3], y1 - 2, y2 + 4)
    class W:                                   # water is not ground (one does not stand on it), it does not stop the head either
        @staticmethod
        def get(x, y, z):
            s = W0.get(x, y, z)
            return "minecraft:air" if s and s.split("[")[0] in ("minecraft:water", "minecraft:bubble_column") else s
    s0 = surfaces(W.get, start[0], start[1], y1, y2)
    if not s0: raise SystemExit("STOP %s: no standing place at the start %s" % (name, start))
    f0 = min(s0, key=lambda q: abs(q[0] - start[2]))[0]
    R = reach(W.get, (start[0], start[1], f0), box, y1, y2)
    sx, sy, sz = sign
    cand = [(math.hypot(x - sx, z - sz) + 0.3 * abs(f - sy), x, z, f) for (x, z, f) in R if (x, z) != (sx, sz)]
    if prefer: cand = [c for c in cand if prefer(c[1], c[2])] or cand
    d, x, z, f = min(cand)
    if d > 6: raise SystemExit("STOP %s: the nearest walkable cell is %.1f from the sign" % (name, d))
    vx, vz = sx - x, sz - z; nv = math.hypot(vx, vz) or 1
    note = dict(x=x + 0.5 + 0.3 * vx / nv, y=f, z=z + 0.5 + 0.3 * vz / nv, yaw=int(math.degrees(math.atan2(vz, vx))) % 360, stand=[x, f, z])
    echo = dict(x=x, y=f, z=z)
    ring = sorted([(x2, z2, f2) for (x2, z2, f2) in R if 2.0 <= math.hypot(x2 - x, z2 - z) <= 4.5 and abs(f2 - f) <= 1.5],
                  key=lambda c: (hsh(c[0], 0, c[1], 3560)))
    gh = []
    for c in ring:
        if all(math.hypot(c[0] - g[0] + 0.5, c[1] - g[2] + 0.5) >= 2.5 for g in gh): gh.append([c[0] + 0.5, c[2], c[1] + 0.5])
        if len(gh) == ghosts_n: break
    if len(gh) < ghosts_n: raise SystemExit("STOP %s: room for %d silhouettes only" % (name, len(gh)))
    return dict(note=note, echo=echo, ghosts=gh, reach=len(R), dist=round(d, 2), start=[start[0], f0, start[1]])


def other_swords():
    """the notes and echo points of swords 2..4 by their plaques/signs (T-027, T-028, T-031), from their places' points in
    server/build/r1/<place>.json and the blocks of the saved world"""
    cem = json.load(open(os.path.join(OUT, "cemetery.json"))); cas = json.load(open(os.path.join(OUT, "castle.json"))); hea = json.load(open(os.path.join(OUT, "heather.json")))
    out = {}
    # 2: the plate at the foot of the three swords (236..237, hill level + 1, 491; the sign on its north face); from the top of the hill
    #    stair (its last landing on the platform)
    top = [c for c in cem["hill"] if c[4] == "L"][0]; Lh = int(cem["hill_level"]) if not isinstance(cem["hill_level"], list) else int(cem["hill_level"][0])
    out[2] = find_spot("sword 2", (top[0], top[1], top[2] + 1), (236, Lh + 2, 491), (top[0] - 4, top[1] - 4, 252, 512), Lh - 3, Lh + 6, 3)
    # 3: the sign on the post at the islet's north-west corner, over the water; from the causeway (the walk of T-028)
    sg = cas["sword"]["sign"]
    out[3] = find_spot("sword 3", (412, -45, 117), tuple(sg), (404, -58, 424, -36), 110, 124, 1)
    # 4: the sign on the west cheek by the mouth's passage; from the end of the trail to the mouth
    sg = hea["head"]["sign"]; ne = hea["neck_end"]
    tr = hea["trail"][-1]
    out[4] = find_spot("sword 4", (tr[0], tr[1], tr[2] if len(tr) > 2 else sg[1]), tuple(sg), (sg[0] - 12, sg[2] - 10, sg[0] + 3, sg[2] + 8), sg[1] - 8, sg[1] + 6, 1)
    return out


def ghosts_round(ex, ey, ez, n, yaw0=0.0):
    if n == 1: return [[ex + 0.5 + 2.2 * math.cos(math.radians(yaw0)), ey, ez + 0.5 + 2.2 * math.sin(math.radians(yaw0))]]
    return [[ex + 0.5 + 2.6 * math.cos(math.radians(yaw0 + 120 * k)), ey, ez + 0.5 + 2.6 * math.sin(math.radians(yaw0 + 120 * k))] for k in range(n)]


# ======================================================================== terrain write, zones, main
def write_terrain(gr, T, b, mask, name):
    import r1_fens as RF
    Wt = np.full(T.shape, NONE, np.int32)
    now, nw = gr["live"], gr["lwater"]
    cols = {}
    for (x, y, z), s_ in b.v.items(): cols.setdefault((x, z), {})[y] = s_
    touch = np.zeros(T.shape, bool)
    for i, j in zip(*np.nonzero(mask)):
        x, z = j + gr["x1"], i + gr["z1"]
        eg, ew = RF.expected_scan(T, Wt, cols, x, z, i, j)
        if now[i, j] != eg or nw[i, j] != ew or gr["top"][i, j] > max(eg, max(cols.get((x, z), {0: -999}).keys())): touch[i, j] = True
    Hh = np.where(touch, T, NONE).astype(np.int32)
    lo = T.copy()
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): lo = np.minimum(lo, np.roll(np.roll(lo, dz, 0), dx, 1))
    Fl = np.minimum(np.minimum(T, now), lo) - 4
    Sf = np.full(T.shape, S_COARSE, np.uint8)
    write_grid(os.path.join(OUT, "landmarks_terrain_%s.bin" % name), gr["x1"], gr["z1"], Hh, Fl, np.full(T.shape, NONE, np.int32), Sf,
               np.full(T.shape, R_STONE, np.uint8), np.zeros(T.shape, np.uint8))
    return int(touch.sum())


def zone_lines(meta, Tp, grp):
    from r1 import replace_lines
    pp = meta["poplar"]; x1, z1, x2, z2 = P.GLADE
    lo = int(Tp[ix(grp, x1, z1)[0]:ix(grp, x2, z2)[0] + 1, ix(grp, x1, z1)[1]:ix(grp, x2, z2)[1] + 1].min()) - 2
    tw = meta["tower"]; Hf = tw["floor_feet"]
    lines = ["poplar_sword    overworld box  %d %d %d  %d %d %d   # T-035: the Sword in the Poplars (the glade + 2: sword, red poplar, helmets; adventure)"
             % (x1 - 2, lo, z1 - 2, x2 + 2, pp["crown_top"] + 2, z2 + 2),
             "watchtower      overworld cyl  %d %d 10  %d %d   # T-035: the Burnt Watchtower (r 10 round the tower: coal blocks in the burnt walls; adventure)"
             % (tw["c"][0], tw["c"][1], Hf - 4, Hf + 20)]
    replace_lines(os.path.join(ROOT, "zones/zones.txt"), ["poplar_sword ", "watchtower "], lines)
    return lines


def plan_png(meta, grw, Tw, cells, path):
    from PIL import Image, ImageDraw
    S = 5; h, w = Tw.shape
    im = Image.new("RGB", (w * S, h * S)); d = ImageDraw.Draw(im)
    lo, hi = 55, meta["H"] + 1
    for i in range(h):
        for j in range(w):
            v = int(Tw[i, j]); c = int(40 + 200 * (min(max(v, lo), hi) - lo) / (hi - lo))
            col = (c, c, c)
            if math.hypot(j + grw["x1"] - P.WCX, i + grw["z1"] - P.WCZ) > P.SEAM_R: col = (c // 2, c // 2, c // 2 + 40)
            if (j + grw["x1"], i + grw["z1"]) in cells: col = (230, 180, 60) if cells[(j + grw["x1"], i + grw["z1"])] % 2 == 0 else (240, 120, 40)
            d.rectangle([j * S, i * S, j * S + S - 1, i * S + S - 1], fill=col)
    cx, cz = P.TOWER_C
    d.rectangle([(cx - 3 - grw["x1"]) * S, (cz - 3 - grw["z1"]) * S, (cx + 4 - grw["x1"]) * S, (cz + 4 - grw["z1"]) * S], outline=(255, 60, 60), width=2)
    for r_ in (P.WR, P.SEAM_R):
        d.ellipse([(P.WCX - r_ - grw["x1"]) * S, (P.WCZ - r_ - grw["z1"]) * S, (P.WCX + r_ - grw["x1"]) * S, (P.WCZ + r_ - grw["z1"]) * S], outline=(200, 60, 60))
    d.text((6, 6), "T-035 Burnt Watchtower: hill (H %d), serpentine (yellow full / orange slab), tower (red); 1 px = %d blocks, north up" % (meta["H"], S), fill=(255, 255, 255))
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)


def main(plan_only=False):
    meta = {"H": H}
    grp = P.grids("poplar_sword", P.BOX_P); grw = P.grids("watchtower", P.BOX_W)
    pl = P.poplar_plan(grp)
    bp, note1, echo1, ghosts1, deco1 = poplar_build(grp, pl, meta)
    bw, Tw, note5, deco5, cells, pathT = watch_build(grw, H, meta)
    plan_png(meta, grw, Tw, cells, os.path.join(ROOT, "docs/reports/T-035/watch_plan.png"))
    if plan_only:
        w = meta["watch"]; print("plan: glade L %d work %s; H %d, serpentine %d cells, landings %s, E %.0f..%.0f" % (meta["poplar"]["L"], meta["poplar"]["work"], H, w["path_cells"], w["landings"], w["E_min"], w["E_max"])); return
    from connect import connect
    # the blocks stay in their places + seams
    for (b, inplace) in ((bp, lambda x, z: P.rect_dist(P.PLACE_P, np.array(x), np.array(z)) <= P.MARGIN),
                         (bw, lambda x, z: math.hypot(x - P.WCX, z - P.WCZ) <= P.SEAM_R)):
        bad = [k for k in b.v if not inplace(k[0], k[2])]
        if bad: raise SystemExit("blocks outside the places: %s" % bad[:5])
    # plants over the written ground are cleared (the hill is bare; the glade keeps only our grass): air from the new ground + 1 up to
    # the old top where the step does not set a block
    def clear_plants(b, gr, T, mask):
        for i, j in zip(*np.nonzero(mask)):
            x, z = j + gr["x1"], i + gr["z1"]; t = int(T[i, j]); top = int(gr["top"][i, j])
            for y in range(t + 1, top + 1):
                if b.get(x, y, z) is None: b.set(x, y, z, "minecraft:air")
    clear_plants(bp, grp, pl["T"], pl["seam"] & (pl["T"] != grp["before"]) | P.in_rect(P.GLADE, grp["X"], grp["Z"]))
    clear_plants(bw, grw, Tw, (np.hypot(grw["X"] - P.WCX, grw["Z"] - P.WCZ) <= P.SEAM_R))
    connect(bp); connect(bw)
    ncp = write_terrain(grp, pl["T"], bp, pl["seam"], "p")
    ncw = write_terrain(grw, Tw, bw, np.hypot(grw["X"] - P.WCX, grw["Z"] - P.WCZ) <= P.SEAM_R, "w")
    b = B("landmarks"); b.v.update(bp.v); b.v.update(bw.v)
    n = b.write_placements(os.path.join(OUT, "landmarks.txt"))
    np.savez_compressed(os.path.join(OUT, "landmarks_T.npz"), Tp=pl["T"], xp=grp["x1"], zp=grp["z1"], Tw=Tw, xw=grw["x1"], zw=grw["z1"])
    zl = zone_lines(meta, pl["T"], grp)
    sw = {1: dict(note=note1, echo=echo1, ghosts=ghosts1), 5: dict(note=note5)}
    sw.update(other_swords())
    meta["swords"] = {str(k): v for k, v in sw.items()}
    meta["deco"] = deco1 + deco5
    meta["path_feet"] = {"%d,%d" % k: v for k, v in cells.items()}
    import landmarks_dp
    meta["gen"] = landmarks_dp.run(meta)
    meta.update(terrain_columns=[ncp, ncw], blocks=n, zones=zl)
    json.dump(meta, open(os.path.join(OUT, "landmarks.json"), "w"), ensure_ascii=False, default=lambda o: int(o) if isinstance(o, np.integer) else float(o) if isinstance(o, np.floating) else str(o))
    print("landmarks: terrain %d + %d columns, %d blocks, glade L %d (work %s), H %d, serpentine %d cells, %d landings, notes %s"
          % (ncp, ncw, n, meta["poplar"]["L"], meta["poplar"]["work"], H, len(cells), len(meta["watch"]["landings"]), sorted(sw)))


if __name__ == "__main__" and sys.argv[1:2] == ["plan"]:
    main(plan_only=True)
elif __name__ == "__main__":
    main()
