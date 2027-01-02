#!/usr/bin/env python3
"""T-056: the blocks of the Gates of the Wall (Р3): the shaft with the cage and its two stations, the tower with the gate on the axis of the border, the barrier
over and under it, the rampart along the crest and four towers, the northern descent with its last flight whole and torn, the frozen shapes, the grooves of claws,
the sled at the foot. Run by tools/build/wall_step.sh.

  python3 tools/build/wall_build.py     -> server/build/r3/wall.txt, wall.json, templates structure/wall/*.nbt and structure/gates/wall_gates_*.nbt, then wall_dp.run
Only blocks are written, every decision is made from wall_before.npz: a repeat writes the same."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wall_plan as P
from wall_plan import AIR, CREST
from chalice_build import join
from castle_build import PatchMix, vnoise3
from harbor_build import sign
from lib import h as hsh, stairs, slab
from nbtout import template
from post_build import W, FORT, PAVE, WOOD, TRIM, BWALL, DWALL, FENCE, LAN, CHAIN, LOG, BARS, SNOW, TILE, banner, bare, trap
MASON = PatchMix({"deepslate_bricks": 35, "polished_deepslate": 20, "cobbled_deepslate": 20, "deepslate_tiles": 15, "cracked_deepslate_bricks": 10}, 5650, 2.4)
ICE = PatchMix({"packed_ice": 78, "blue_ice": 22}, 5651, 3.0); RAMP = PatchMix({"packed_ice": 62, "snow_block": 38}, 5652, 2.6)
TOWERM = PatchMix({"deepslate_bricks": 56, "cobbled_deepslate": 24, "cracked_deepslate_bricks": 12, "polished_deepslate": 8}, 5653, 2.4)
BARRIER = "minecraft:barrier[waterlogged=false]"; HID = "minecraft:light[level=%d,waterlogged=false]"; LADDER = "minecraft:ladder[facing=north,waterlogged=false]"
B3 = "minecraft:iron_bars[east=%s,north=%s,south=%s,west=%s,waterlogged=false]"
BARS_X, BARS_Z = B3 % ("true", "false", "false", "true"), B3 % ("false", "true", "true", "false")
DARK, GREY = "minecraft:black_concrete", "minecraft:gray_concrete"
# a shape: (across, up) from its left foot; the head is grey, one shoulder is lower; 3 = an arm raised
POSES = ({(0, 0): 0, (1, 0): 0, (0, 1): 0, (1, 1): 0, (0, 2): 0, (1, 2): 0, (0, 3): 1}, {(0, 0): 0, (1, 0): 0, (0, 1): 0, (1, 1): 0, (0, 2): 0, (1, 2): 1, (1, 3): 1}, {(0, 0): 0, (1, 0): 0, (0, 1): 0, (1, 1): 0, (0, 2): 1, (1, 2): 0, (1, 3): 1, (0, 3): 0},
         {(0, 0): 0, (1, 0): 0, (0, 1): 0, (1, 1): 0, (0, 2): 0, (1, 2): 0, (0, 3): 1, (2, 2): 0, (2, 3): 0, (2, 4): 0})


FIGS = []


# ------------------------------------------------------------------ the shaft
def shape(b, cell, y, pose, wide=0):
    """a frozen one behind one layer of ice: cell(u, v, depth) -> x, y, z; depth 0 = the face. The ice is laid over the shape alone, packed ice round it: ice over
    packed ice looks as dark as over concrete, so it is the outline of the ice that shows a man. wide: a clean field of packed ice round it, the Wall is mottled"""
    fig = POSES[pose]; FIGS.append([[*cell(u, y - 2 + v, 1)] for u, v in fig])      # the whole figure, cut or not: wall_check.py looks for all of it
    for u in range(-1 - wide, 4 + wide):
        for v in range(-1 - wide, 6 + wide):
            if y - 2 + v <= 100: continue                                      # not into the masonry
            if (u, v) in fig: b.p(*cell(u, y - 2 + v, 0), "minecraft:ice"); b.p(*cell(u, y - 2 + v, 1), GREY if fig[(u, v)] else DARK)
            else: b.p(*cell(u, y - 2 + v, 0), "minecraft:packed_ice")


def shaft(b, meta):
    (x1, x2), (z1, z2) = P.SX, P.SZ; px1, pz1, px2, pz2 = P.PIT; lo, hi = P.LOW, P.HIGH
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            wall = x < x1 or x > x2 or z < z1 or z > z2; pit = px1 <= x <= px2 and pz1 <= z <= pz2; corner = x in (x1, x2) and z in (z1, z2)
            for y in range(lo - 1, hi + 1):
                if wall: b.p(x, y, z, MASON if y <= 100 else TOWERM if y >= hi - 1 else "minecraft:blue_ice" if (y + int(3 * vnoise3(x, y, z, 6, 5654))) % 9 < 2 else ICE)
                elif y == lo - 1: b.p(x, y, z, MASON)
                elif y in (lo, hi) and not pit: b.p(x, y, z, TRIM if corner or (x + z) % 2 else "minecraft:polished_deepslate")
                elif corner: b.p(x, y, z, CHAIN % "y")
                else: b.p(x, y, z, AIR)
    meta["shapes"] = []; meta["hidden"] = []
    zc, xc = (z1 + z2) // 2, (x1 + x2) // 2
    for y, side, pose in P.SHAPES:
        cell = {"west": lambda u, v, d: (x1 - 1 - d, v, zc + u), "east": lambda u, v, d: (x2 + 1 + d, v, zc + u), "north": lambda u, v, d: (xc + u, v, z1 - 1 - d), "south": lambda u, v, d: (xc + u, v, z2 + 1 + d)}[side]
        shape(b, cell, y, pose)
        for v in (y - 2, y + 1): q = cell(0, v, -1); b.p(*q, HID % 11); meta["hidden"].append(list(q))
        meta["shapes"].append([*cell(0, y, 0), "shaft"])
    # the way in from the yard: a vault of masonry, a lantern under it
    a, c, d, e, y1, y2 = P.CORR
    for z in range(c, e + 1):
        for x in range(a - 1, d + 2):
            for y in range(y1 - 1, y2 + 2):
                inn = a <= x <= d and y1 <= y <= y2
                if inn: b.p(x, y, z, AIR if (x, z) != (0, 0) else AIR)
                elif y == y1 - 1: b.p(x, y, z, PAVE)
                else: b.p(x, y, z, TRIM if z == e or (z - c) % 3 == 0 else MASON)
        if z % 3 == 0 and z != c:
            for x, f in ((a, "west"), (d, "east")): b.p(x, y2, z, stairs("polished_blackstone_brick_stairs", f, "top"))
    b.p(-560, y2, -854, LAN % "true")
    for x in (a - 1, d + 1): b.p(x, y1 + 4, e + 0, TRIM)
    meta["grille_low"], meta["grille_high"] = list(P.GR_LOW), list(P.GR_HIGH)


def cage():
    """{(i, j, k): block} of the standing cage, 5 x 5 x 5: open to the south, a bench on both sides, the windlass in the north, a lantern"""
    C = {(i, j, k): AIR for i in range(5) for j in range(5) for k in range(5)}
    for i in range(5):
        for k in range(5): C[(i, 0, k)] = LOG % ("stripped_spruce_log", "x") if k in (0, 4) else "minecraft:spruce_planks"
    for i in (0, 4):
        for k in (0, 4):
            for j in (1, 2, 3): C[(i, j, k)] = LOG % ("stripped_spruce_log", "y")
    for k in (1, 2, 3): C[(0, 1, k)] = stairs("spruce_stairs", "west"); C[(4, 1, k)] = stairs("spruce_stairs", "east"); C[(0, 2, k)] = C[(4, 2, k)] = "minecraft:spruce_fence[east=false,north=true,south=true,west=false,waterlogged=false]"
    for i in (1, 3): C[(i, 1, 0)] = "minecraft:spruce_fence[east=true,north=false,south=false,west=true,waterlogged=false]"
    C[(2, 1, 0)] = LOG % ("stripped_dark_oak_log", "x"); C[(2, 2, 0)] = CHAIN % "y"; C[(2, 3, 0)] = CHAIN % "y"
    for i in range(5):
        for k in (0, 4): C[(i, 4, k)] = LOG % ("stripped_spruce_log", "x")
    for k in (1, 2, 3): C[(0, 4, k)] = C[(4, 4, k)] = C[(2, 4, k)] = LOG % ("stripped_spruce_log", "z")
    C[(2, 3, 2)] = LAN % "true"
    return C


# ------------------------------------------------------------------ the tower over the shaft
def tower(b, meta):
    x1, z1, x2, z2 = P.TOWER; top = P.TOP; (sx1, sx2), (sz1, sz2) = P.SX, P.SZ; px1, pz1, px2, pz2 = P.PIT; dx1, dx2 = P.DOOR; ring = lambda x, z: sx1 <= x <= sx2 and sz1 <= z <= sz2
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            rim = x in (x1, x2) or z in (z1, z2); axis = z in (P.GRILLE, P.AXIS); corner = x in (x1, x2) and z in (z1, z2)
            if not ring(x, z): b.p(x, CREST, z, TOWERM if rim else PAVE)
            for y in range(CREST + 1, top + 1):
                gate = axis and P.GX[0] <= x <= P.GX[1] and y <= P.GY[1]
                if rim: s = TRIM if corner and y % 3 == 0 or y in (222,) else TOWERM
                elif y == top: s = "minecraft:deepslate_tiles"
                elif axis and not gate: s = TRIM if y == P.GY[1] + 1 and P.GX[0] - 1 <= x <= P.GX[1] + 1 or y <= P.GY[1] and x in (P.GX[0] - 1, P.GX[1] + 1) else TOWERM
                else: s = AIR
                b.p(x, y, z, s)
            if rim and (x - x1 + z - z1) % 3 != 1: b.p(x, top + 1, z, TOWERM)
            elif rim: b.p(x, top + 1, z, slab("cobbled_deepslate_slab"))
    for z in (z1, z2):                                                         # the doors, north and south
        for x in range(dx1, dx2 + 1):
            for y in range(CREST + 1, CREST + 4): b.p(x, y, z, AIR)
            b.p(x, CREST, z, PAVE); b.p(x, CREST + 4, z, TRIM)
        for x in (dx1 - 1, dx2 + 1):
            for y in range(CREST + 1, CREST + 5): b.p(x, y, z, TRIM)
    for x in (x1, x2):                                                         # slits
        for z in (-873, -868, -863, -858):
            for y in (218, 219): b.p(x, y, z, BARS_Z)
    for x in (x1 + 2, x2 - 2):
        for z in (z1, z2):
            for y in (218, 219): b.p(x, y, z, BARS_X)
    # the ring round the pit is shut: bars 3 high, barrier over them up to the ceiling; the grille of the station in its southern side
    for x in range(sx1, sx2 + 1):
        for z in range(sz1, sz2 + 1):
            if px1 <= x <= px2 and pz1 <= z <= pz2: continue
            for y in range(CREST + 1, top):
                corner = x in (sx1, sx2) and z in (sz1, sz2)
                if y <= 218: b.p(x, y, z, BARS_X if z in (sz1, sz2) and not corner else BARS_Z if not corner else B3 % (str(x == sx1).lower(), str(z == sz2).lower(), str(z == sz1).lower(), str(x == sx2).lower()))
                elif y == 219: b.p(x, y, z, LOG % ("stripped_spruce_log", "x" if z in (sz1, sz2) else "z"))
                else: b.p(x, y, z, CHAIN % "y" if corner and y < 224 else BARRIER)
    # the great winch on two beams over the shaft
    for x in range(x1 + 1, x2): b.p(x, 224, -863, LOG % ("stripped_spruce_log", "x"))
    for x in (x1 + 1, x2 - 1):
        for z in (-864, -862): b.p(x, 224, z, LOG % ("spruce_log", "z"))
    for x in (px1 + 1, -560, px2 - 1):
        for y in range(220 if x == -560 else 222, 224): b.p(x, y, -863, CHAIN % "y")
    # the winch that calls the cage, lanterns, the plate at the northern door
    b.p(x1 + 1, 216, -858, LOG % ("spruce_log", "y")); b.p(x1 + 1, 216, -856, LOG % ("spruce_log", "y")); b.p(x1 + 1, 217, -857, LOG % ("stripped_spruce_log", "z")); b.p(x1 + 1, 217, -858, LOG % ("spruce_log", "y")); b.p(x1 + 1, 217, -856, LOG % ("spruce_log", "y")); b.p(x1 + 1, 216, -857, CHAIN % "y"); meta["winch_high"] = [x1 + 1, 217, -857]
    for x, z in ((x2 - 1, -857), (x1 + 1, -868), (x2 - 1, -868), (x2 - 1, -873)): b.p(x, 220, z, LAN % "true"); [b.p(x, y, z, CHAIN % "y") for y in range(221, top)]
    b.p(x2 - 1, 216, -859, "minecraft:barrel[facing=up,open=false]"); b.p(x2 - 1, 216, -858, "minecraft:barrel[facing=west,open=false]"); b.p(x1 + 1, 216, -873, "minecraft:barrel[facing=up,open=false]")
    b.p(dx2 + 2, 217, z1 + 1, sign("spruce_wall_sign", "facing=south", ["Отсюда уходили все.", "Отсюда не вернулся", "никто.", ""], "white")); meta["plate"] = [dx2 + 2, 217, z1 + 1]
    # ---- the border: over the tower up to the top of the world; the caves under the gap down to the bedrock
    n = 0
    for x in range(x1, x2 + 1):
        for y in range(top + 1, 320):
            if bare(b.now(x, y, P.AXIS)) in ("air", "barrier", "snow") or "slab" in b.now(x, y, P.AXIS): b.p(x, y, P.AXIS, BARRIER); n += 1
    from worldblocks import World; import walkcheck as WC
    w = World(P.GX[0], P.AXIS, P.GX[1], P.AXIS); under = [(x, y) for x in range(P.GX[0], P.GX[1] + 1) for y in range(-64, CREST) if (x, y, P.AXIS) not in b.v for s in [w.get(x, y, P.AXIS) or AIR] if "barrier" in s or WC.kind(s) != "solid" or "_slab" in s or "_stairs" in s]
    for x, y in under: b.p(x, y, P.AXIS, BARRIER)
    meta["barrier"], meta["under"] = n, len(under)


def gate_states():
    """closed: the grille, behind it barrier over the whole opening; open: one row of bars under the lintel"""
    (x1, x2), (y1, y2) = P.GX, P.GY; closed, open_ = {}, {}
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            closed[(x, y, P.GRILLE)] = BARS_X; closed[(x, y, P.AXIS)] = BARRIER; open_[(x, y, P.GRILLE)] = BARS_X if y == y2 else AIR; open_[(x, y, P.AXIS)] = AIR
    return closed, open_


# ------------------------------------------------------------------ the crest
def crest(b, meta):
    x1, x2 = P.RAMP_X; ends = lambda x: min(x - x1, x2 - x); t1, t2 = P.TOWER[0], P.TOWER[2]
    for x in range(x1, x2 + 1):                                                # the rampart of ice along the axis: ragged, 2..4 high
        if t1 <= x <= t2: continue
        for z in range(P.RAMP_Z[0], P.RAMP_Z[1] + 1):
            v = 0.65 * vnoise3(x, 1, z, 7.0, 5655) + 0.35 * vnoise3(x, 2, z, 2.4, 5656); h = 2 + (v > 0.44) + (v > 0.6) - (z != P.AXIS and v < 0.36)
            for y in range(CREST + 1, CREST + 1 + max(1, h)): b.p(x, y, z, RAMP)
            if h < 4 and hsh(x, 5, z, 5657) < 0.6 and z != P.AXIS: b.p(x, CREST + 1 + max(1, h), z, SNOW % (1 + int(hsh(x, 6, z, 5657) * 3)))
    # the northern parapet lies low before the gate: a fence stands there; the southern one opens on a balcony over the Post
    a, c = P.VIEW
    for x in range(a, c + 1):
        for z in (-889, -888, -887):
            for y in range(CREST + 1, CREST + 5):
                if b.now(x, y, z) != AIR: b.p(x, y, z, AIR)
            b.p(x, CREST, z, MASON)
        gap = P.LX[0] - 1 <= x <= P.LX[0] + 1
        if not gap: b.p(x, CREST + 1, -889, FENCE)
    for x in (a, c):
        for z in (-889, -888, -887): b.p(x, CREST + 1, z, TRIM); b.p(x, CREST + 2, z, TRIM); b.p(x, CREST + 3, z, slab("cobbled_deepslate_slab"))
    a, z1, c, z2 = P.BALCONY
    for x in range(a, c + 1):
        for z in range(-852, z2 + 1):
            edge = x in (a, c) or z == z2
            if z <= -850:
                for y in range(CREST + 1, CREST + 5):
                    if a < x < c and b.now(x, y, z) != AIR: b.p(x, y, z, AIR)
                if a < x < c: b.p(x, CREST, z, MASON)
            else:
                b.p(x, CREST, z, WOOD); b.p(x, CREST + 1, z, FENCE) if edge else None
                if x in (a + 1, c - 1, -560): b.p(x, CREST - 1, z, LOG % ("spruce_log", "z"))
                if x in (a + 1, c - 1, -560) and z == z1: b.p(x, CREST - 2, z, stairs("spruce_stairs", "north", "top"))
    meta["balcony"] = [-559.5, CREST + 1, -848.5]; meta["towers"] = []
    for cx in P.TOWERS: crest_tower(b, meta, cx)


def crest_tower(b, meta, cx):
    """9 x 9: a bare room below, a stair of 12 round a solid heart up to the deck"""
    z1, z2 = P.TWZ; x1, x2 = cx - 4, cx + 4; cz = (z1 + z2) // 2; top = P.DECK
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            rim = x in (x1, x2) or z in (z1, z2); heart = abs(x - cx) <= 2 and abs(z - cz) <= 2; b.p(x, CREST, z, TOWERM if rim else PAVE)
            for y in range(CREST + 1, top + 1): b.p(x, y, z, TOWERM if rim or heart and y >= 219 or y == top else AIR)
            if rim: b.p(x, top + 1, z, TOWERM); b.p(x, top + 2, z, TOWERM if (x - x1 + z - z1) % 2 == 0 else slab("cobbled_deepslate_slab"))
    # the ring inside: from the south-east corner north, west, south, by corners without a step
    path = [(cx + 3, cz + 2 - i, "north") for i in range(5)] + [(cx + 3, cz - 3, None)] + [(cx + 2 - i, cz - 3, "west") for i in range(5)] + [(cx - 3, cz - 3, None)] + [(cx - 3, cz - 2 + i, "south") for i in range(2)]
    y = CREST + 1
    for x, z, f in path:
        for v in range(CREST + 1, y): b.p(x, v, z, TOWERM)
        if f: b.p(x, y, z, stairs("deepslate_brick_stairs", f)); y += 1
        for v in range(y, y + 3): b.p(x, v, z, AIR) if v > y - 1 else None
        for v in range(y, y + (3 if f else 3)):
            if b.v[(x, v, z)] != AIR and v >= top - 1: b.p(x, v, z, AIR)
    x, z = cx - 3, cz                                                          # off the last step on to the deck
    for v in range(top + 1, top + 4): b.p(x, v, z, AIR) if (x, v, z) in b.v else None
    for q in ((cx - 2, cz - 2), (cx - 2, cz - 1), (cx - 2, cz - 3)): b.p(q[0], top + 1, q[1], DWALL)
    for x in range(cx - 1, cx + 2):                                            # the door to the rampart's side
        if abs(x - cx) <= 0:
            for v in range(CREST + 1, CREST + 4): b.p(x, v, z2, AIR)
            b.p(x, CREST + 4, z2, TRIM)
        else:
            for v in range(CREST + 1, CREST + 5): b.p(x, v, z2, TRIM)
    for x in (x1, x2):
        for v in (222, 223): b.p(x, v, cz, BARS_Z)
    meta["towers"].append({"door": [cx + 0.5, CREST + 1, z2 + 1.5], "deck": [cx + 0.5, top + 1, cz + 1.5]})


# ------------------------------------------------------------------ the descent
def descent(b, meta):
    x1, z1, x2, z2 = P.PLAT; rx1, rz1, rx2, rz2 = P.RAIL; LZ = P.LZ; meta["flights"] = []
    lx = P.LX[0]                                                               # the landing over the edge with the first hatch
    for x in range(lx - 2, lx + 3):
        for z in range(LZ - 2, LZ + 1):
            b.p(x, CREST, z, WOOD)
            if x in (lx - 2, lx + 2) or z == LZ - 2: b.p(x, CREST + 1, z, FENCE)
        if x in (lx - 1, lx + 1): b.p(x, CREST - 1, LZ, LOG % ("spruce_log", "z")); b.p(x, CREST - 1, LZ - 1, LOG % ("spruce_log", "z")); b.p(x, CREST - 2, LZ, stairs("spruce_stairs", "south", "top"))
    for i, (a, c) in enumerate(zip(P.FEET, P.FEET[1:])):
        x = P.LX[i % 2]; f = c - 1                                             # the ladder from the hatch down to the feet c
        for y in range(c, a):
            for q in (x - 1, x, x + 1): b.p(q, y, P.NORTH, WOOD if q == x or hsh(q, y, 1, 5660) < 0.8 else b.now(q, y, P.NORTH))
            b.p(x, y, LZ, LADDER)
        meta["flights"].append([x, a, c])
        if i == 7: break
        nx = P.LX[(i + 1) % 2]; near = rx1 if x < nx else rx2                   # the side of the ladder that comes down
        for X in range(rx1, rx2 + 1):
            for z in range(rz1, rz2 + 1):
                inn = x1 <= X <= x2 and z1 <= z <= z2
                if (X, z) == (nx, LZ): continue
                b.p(X, f, z, WOOD if inn else slab("spruce_slab", "top"))
                if not inn:
                    for y in range(f + 1, a - 1 if X == near else f + 1 + (P.LATTICE if z == rz1 else 1)):       # the near side: up to the underside of the landing above
                        if (X, y, z) not in b.v or X != near: b.p(X, y, z, FENCE)
                if inn and z >= LZ - 1 and X not in P.LX: b.p(X, f - 1, z, "minecraft:packed_ice")
    # the scree under it is cut down to the level of the pad of bonfire 24
    x1, z1, x2, z2 = P.CUT; g, _ = b.S.ground(); G = P.FEET[-1] - 1
    for x in range(x1 - 3, x2 + 4):
        for z in range(z1 - 1, z2 + 1):
            d = max(x1 - x, x - x2, z1 - z, 0); h = int(g[z - b.S.box[1], x - b.S.box[0]]); lim = G + d + (d > 0)
            if d and h <= lim: continue
            for y in range(lim + 1, max(h, lim) + 4):
                if b.S.get(x, y, z) != AIR and (x, y, z) not in b.v: b.p(x, y, z, AIR)
            for y in range(min(h, lim), lim + 1): b.p(x, y, z, "minecraft:coarse_dirt" if hsh(x, y, z, 5661) < 0.5 else "minecraft:gravel" if y == lim and d == 0 else "minecraft:cobbled_deepslate")
    whole, torn = torn_states()
    for q, s in whole.items(): b.p(*q, s)


def torn_states():
    """the last flight, whole and torn: the box x1-2..x1+2 under the seventh landing"""
    x = P.LX[1]; LZ = P.LZ; top = P.FEET[7] - 3; whole, torn = {}, {}
    for y in range(79, top + 1):
        for X in range(x - 2, x + 3):
            for z in range(LZ - 3, LZ + 1):
                whole[(X, y, z)] = LADDER if (X, z) == (x, LZ) else AIR; torn[(X, y, z)] = LADDER if (X, z) == (x, LZ) and y >= P.TORN_Y else CHAIN % "y" if (X, z) == (x - 1, LZ) else AIR
    torn[(x + 2, 79, LZ - 2)] = LOG % ("stripped_spruce_log", "x"); torn[(x + 1, 79, LZ - 3)] = slab("spruce_slab"); torn[(x - 2, 79, LZ - 2)] = "minecraft:spruce_planks"; torn[(x - 2, 79, LZ - 3)] = LOG % ("stripped_spruce_log", "z"); torn[(x + 2, 79, LZ - 1)] = slab("spruce_slab")
    return whole, torn


# ------------------------------------------------------------------ the face of the Wall
def groove(cells, x0, y0, length, deg, depth):
    """one furrow, 2 wide: {(x, y): depth} from its head down and east"""
    n = int(length * math.sin(math.radians(deg))); k = 1 / math.tan(math.radians(deg))
    for i in range(n):
        t = i / max(1, n - 1); d = depth if 0.12 < t < 0.86 else 1
        for w in (0, 1): c = (round(x0 + i * k) + w, y0 - i); cells[c] = max(cells.get(c, 0), d)


def claws(b, meta):
    meta["claws"] = []
    for x, y, l, deg in P.CLAWS:
        C = {}
        for j, (dx, dy, m) in enumerate(((0, 0, 0.9), (5, 3, 1.0), (10, -1, 0.8))): groove(C, x + dx, y + dy, max(20, l * m), deg + (j - 1) * 1.5, 1 + (j == 1 or hsh(x, j, y, 5662) < 0.6))
        for (X, Y), d in C.items():
            for i in range(d): b.p(X, Y, P.NORTH + i, AIR)
            b.p(X, Y, P.NORTH + d, "minecraft:blue_ice")
        meta["claws"].append([min(q[0] for q in C), min(q[1] for q in C), max(q[0] for q in C), max(q[1] for q in C)])


def fade_states(b, k):
    """an area 20 x 30 of the northern face with three furrows twice as deep (4), and as it was"""
    x, y = P.FADE[k]; on, off = {}, {}; C = {}
    for j, (dx, dy, l) in enumerate(((0, 28, 30), (4, 29, 31), (8, 27, 28))): groove(C, x + dx, y + dy, l, 68 + j, 4)
    C = {q: d for q, d in C.items() if x <= q[0] < x + 20 and y <= q[1] < y + 30}
    for X in range(x, x + 20):
        for Y in range(y, y + 30):
            for i in range(5):
                q = (X, Y, P.NORTH + i); s = b.now(*q); off[q] = s; d = C.get((X, Y)); on[q] = s if d is None or i > d else AIR if i < d else "minecraft:blue_ice"
    return on, off


def face(b, meta):
    for x, y, pose in P.S_SHAPES: shape(b, lambda u, v, d, x=x: (x + u, v, P.SOUTH - d), y, pose, 3); meta["shapes"].append([x, y, P.SOUTH + 1, "south"])
    for x, y, pose in P.N_SHAPES: shape(b, lambda u, v, d, x=x: (x + u, v, P.NORTH + d), y, pose, 3); meta["shapes"].append([x, y, P.NORTH - 1, "north"])
    claws(b, meta)


def foot(b, meta):
    """a broken sled and the tracks that go north and stop"""
    g, _ = b.S.ground(); gh = lambda x, z: int(g[z - b.S.box[1], x - b.S.box[0]]); cx, cz = -588, -901; y = max(gh(x, z) for x in range(cx - 1, cx + 3) for z in (cz - 1, cz, cz + 1) if z < -899) + 1
    def lay(x, y, z, s):
        for v in range(gh(x, z) + 1, y): b.p(x, v, z, "minecraft:snow_block")
        b.p(x, y, z, s)
    for x in range(cx - 1, cx + 3): lay(x, y, cz, slab("spruce_slab", "top")); lay(x, y, cz - 1, trap("south", "bottom", "true")) if x < cx + 2 else None
    b.p(cx + 2, y + 1, cz, trap("east", "bottom", "true")); b.p(cx, y + 1, cz, "minecraft:white_carpet"); b.p(cx + 1, y + 1, cz, "minecraft:white_carpet")
    lay(cx + 1, y, cz - 2, "minecraft:stripped_spruce_log[axis=x]"); lay(cx - 1, y, cz - 3, slab("spruce_slab")); lay(cx + 3, y, cz, CHAIN % "x")
    meta["sled"] = [cx, y, cz]; meta["tracks"] = []; zs = list(range(cz + 1, P.SLED[1] - 1, -1))
    for i, z in enumerate(zs):
        for x in range(cx + 3, cx + 8):
            if bare(b.now(x, gh(x, z) + 1, z)) in ("air", "snow") and (x > cx + 3 or z != cz): b.p(x, gh(x, z) + 1, z, SNOW % 3)
        x = cx + 5 + i % 2; b.p(x, gh(x, z) + 1, z, SNOW % 1); meta["tracks"].append([x, gh(x, z) + 1, z])


# ------------------------------------------------------------------ all of it
def nbt(name, cells, at, folder="wall"): template(os.path.join(P.ROOT, "datapack/data/last_ember/structure", folder, name + ".nbt"), cells, at)


def build(write=False):
    S = P.before(); b = W(S, "wall"); meta = {"at": list(P.AT), "pit": list(P.PIT), "low": P.LOW, "high": P.HIGH, "title": list(P.TITLE)}
    FIGS.clear(); shaft(b, meta); tower(b, meta); crest(b, meta); descent(b, meta); face(b, meta); foot(b, meta); meta["figs"] = list(FIGS)
    closed, open_ = gate_states(); C = cage(); x0, z0 = P.PIT[0], P.PIT[1]
    for q, s in closed.items(): b.p(*q, s)
    for (i, j, k), s in C.items(): b.p(x0 + i, P.LOW + j, z0 + k, s)           # the world is written with the cage below, the grilles down
    a = P.GR_LOW
    for x in range(a[0], a[3] + 1):
        for y in range(a[1], a[4] + 1): b.p(x, y, a[2], BARS_X)
    join(b); whole, torn = torn_states()
    if write:
        nbt("wall_gates_closed", closed, P.AT, "gates"); nbt("wall_gates_open", open_, P.AT, "gates"); E = {q: AIR for q in C}; o = (0, 0, 0)
        nbt("cage", C, o); nbt("cage_none", E, o); at = tuple(min(q[i] for q in whole) for i in range(3)); meta["torn_at"] = list(at); nbt("flight_whole", whole, at); nbt("flight_torn", torn, at); meta["fade_at"] = []
        for k in range(4):
            on, off = fade_states(b, k); at = (*P.FADE[k], P.NORTH); nbt("claws_%d_on" % (k + 1), on, at); nbt("claws_%d_off" % (k + 1), off, at); meta["fade_at"].append(list(at))
    bx = S.box
    for q in b.v:
        if not S.inside(*q) and not (q[2] == P.AXIS and P.TOWER[0] <= q[0] <= P.TOWER[2]) and not (q[2] <= P.BALCONY[3] and q[1] >= CREST - 2): raise SystemExit("out of the box: %s" % (q,))
    return b, meta


def picture(b, meta):
    """docs/reports/T-056/wall_plan.png: the section along x -560 from the yard to bonfire 24 (6 px a block) and the tower at the height of the head"""
    from PIL import Image, ImageDraw, ImageFont
    try: font, small = (ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s) for s in (15, 12))
    except OSError: font = small = ImageFont.load_default()
    def col(s):
        n = bare(s)
        for k, c in (("air", (214, 226, 238)), ("barrier", (238, 190, 190)), ("snow", (250, 250, 250)), ("blue_ice", (120, 160, 230)), ("packed_ice", (160, 190, 235)), ("ice", (185, 215, 250)), ("black_concrete", (15, 15, 20)), ("gray_concrete", (70, 74, 80)), ("lantern", (255, 200, 60)), ("light", (255, 240, 150)), ("ladder", (190, 120, 40)), ("chain", (90, 90, 110)), ("bars", (60, 60, 70)), ("spruce", (130, 96, 58)), ("dark_oak", (80, 56, 34)), ("blackstone", (52, 48, 58)), ("tiles", (66, 66, 76)), ("deepslate", (96, 96, 104)), ("dirt", (124, 94, 66)), ("gravel", (140, 134, 130)), ("grass", (106, 128, 78))):
            if k in n: return c
        return (120, 118, 116)
    k = 7; z1, z2, y1, y2 = -912, -830, 74, 234; w, h = (z2 - z1 + 1) * k, (y2 - y1 + 1) * k; I = Image.new("RGB", (w + 560, h + 60), (246, 244, 240)); d = ImageDraw.Draw(I); d.text((20, 8), "Врата Стены: разрез по x −560, слева север (костёр 24), справа двор Поста", fill=(20, 20, 20), font=font)
    import post_plan as PP
    for z in range(z1, z2 + 1):
        for y in range(y1, y2 + 1):
            s = b.now(-560, y, z) if b.S.inside(-560, y, z) else ("minecraft:deepslate_tiles" if y <= PP.G else AIR); a, c = 20 + (z - z1) * k, 36 + (y2 - y) * k; d.rectangle((a, c, a + k - 1, c + k - 1), fill=col(s))
    px = lambda z, y: (20 + (z - z1 + 0.5) * k, 36 + (y2 - y + 0.5) * k)
    for x, a, c in meta["flights"]: d.line([px(-890, a - 1), px(-890, c)], fill=(200, 110, 30), width=4)
    d.line([px(P.AXIS, 74), px(P.AXIS, 234)], fill=(210, 40, 40), width=1)
    def lab(t, z, y, dx=0): a, c = px(z, y); l = d.textlength(t, font=small); d.rectangle((a + dx - 3, c - 8, a + dx + l + 3, c + 9), fill=(255, 255, 255)); d.text((a + dx, c - 7), t, fill=(150, 20, 20), font=small)
    lab("ось границы z −870", P.AXIS, 200, 6); lab("шахта 7×7, y 78…215", -866, 160, 6); lab("клеть внизу", -864, 88); lab("вход из двора", -856, 92); lab("башня 13×21, до y 229", -874, 226, 4); lab("ворота", -873, 222, -50); lab("балкон к Посту", -846, 218); lab("спуск: 8 лестниц, 7 площадок", -909, 170); lab("костёр 24", -908, 84); lab("ограда вместо парапета", -911, 222); lab("двор Поста y 78", -846, 76)
    k2 = 18; x1, x2 = -576, -546; Z1, Z2 = -894, -846; X0, Y0 = w + 50, 60; d.text((X0, 34), "Башня и гребень на высоте головы (y 217)", fill=(20, 20, 20), font=small); k2 = 15
    for x in range(x1, x2 + 1):
        for z in range(Z1, Z2 + 1):
            s = b.now(x, 217, z); s = s if bare(s) != "air" else b.now(x, 216, z); s = s if bare(s) != "air" else b.now(x, 215, z); a, c = X0 + (x - x1) * k2, Y0 + (z - Z1) * k2; d.rectangle((a, c, a + k2 - 2, c + k2 - 2), fill=col(s))
    d.text((X0, Y0 + (Z2 - Z1 + 1) * k2 + 8), "север вверху; x %d…%d, z %d…%d" % (x1, x2, Z1, Z2), fill=(20, 20, 20), font=small)
    os.makedirs(os.path.join(P.ROOT, "docs/reports/T-056"), exist_ok=True); I.save(os.path.join(P.ROOT, "docs/reports/T-056/wall_plan.png"))


def main():
    b, meta = build(True); P.checks(b.S); b.write_placements(os.path.join(P.OUT, "wall.txt")); json.dump(meta, open(os.path.join(P.OUT, "wall.json"), "w", encoding="utf-8"), ensure_ascii=False); picture(b, meta)
    print("wall: %d blocks, %d of barrier over the tower and %d under the gap, %d shapes, %d grooves" % (len(b.v), meta["barrier"], meta["under"], len(meta["shapes"]), len(meta["claws"]) * 3))
    if "--blocks" in sys.argv: return
    import wall_dp; wall_dp.run(meta)


if __name__ == "__main__": main()
