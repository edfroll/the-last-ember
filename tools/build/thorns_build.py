#!/usr/bin/env python3
"""T-051: the blocks of the Tower of Thorns (Р2): the trail over the ridge from the bonfire 19 with its snow spots and shelters, the plinth with
the walls of roots, the tower of six tiers. Run by tools/build/thorns_step.sh.

  python3 tools/build/thorns_build.py     -> server/build/r2/thorns.txt (tools/blockwriter.sh apply), thorns.json (the points: datapack, tests,
                                             bot, shots), then thorns_dp.run
Only blocks are written, every decision is made from thorns_before.npz and ground.npz: a repeat writes the same.
The tower is a solid body (outline) out of which the rooms and the ways are carved; r(dx, dz) = the middle of the tower + (dx, dz)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thorns_plan as P
from thorns_plan import AIR, CX, CZ, TOP, gh
from castle_build import PatchMix, vnoise3
from chalice_build import W, join
from lib import h as hsh, stairs, slab
WALL = PatchMix({"blackstone": 35, "polished_blackstone_bricks": 25, "deepslate_bricks": 20, "cracked_polished_blackstone_bricks": 10, "basalt[axis=y]": 10}, 5101, 2.4)
ROOTS = PatchMix({"blackstone": 58, "basalt[axis=y]": 42}, 5102, 2.6); ROCK = PatchMix({"stone": 70, "andesite": 30}, 5103, 3.0)
FLOOR = PatchMix({"polished_blackstone": 62, "blackstone": 38}, 5104, 2.0); TREAD = PatchMix({"stone": 40, "cobblestone": 35, "andesite": 25}, 5105, 2.2)
SNOW = "minecraft:snow_block"; LAYER = "minecraft:snow[layers=1]"; POWDER = "minecraft:powder_snow"; THORN = ("minecraft:polished_blackstone_wall", "minecraft:deepslate_tile_wall")
BRICKS = "minecraft:polished_blackstone_bricks"; CHIS = "minecraft:chiseled_polished_blackstone"; SIGN = "minecraft:gilded_blackstone"; PAR = "minecraft:polished_blackstone_brick_wall"
BARRIER = "minecraft:barrier[waterlogged=false]"; N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
nm = lambda s: (s or AIR).split("[")[0].split("{")[0][10:]
def r(dx, dz): return CX + dx, CZ + dz
def clear(b, x, z, y1, y2):
    for y in range(y1, y2 + 1):
        if b.now(x, y, z) != AIR: b.p(x, y, z, AIR)
def thorn(b, x, y1, z, n, k=0):
    for i in range(n): b.p(x, y1 + i, z, THORN[(k + (i > 0)) % 2])


# ------------------------------------------------------------------ the trail
# the two rows beside which a shelter stands, the cells of its bay (2 deep), the side it is open to
BAYS = [((-1060, -143), (-1059, -143), (-1060, -144), (-1059, -144), "south"), ((-1047, -153), (-1047, -152), (-1046, -153), (-1046, -152), "west"),
        ((-1045, -166), (-1044, -166), (-1045, -167), (-1044, -167), "south"), ((-1039, -178), (-1039, -177), (-1040, -178), (-1040, -177), "east")]
SPOTS = [((-1066, -117), (-1066, -118), (-1066, -119)), ((-1063, -129), (-1063, -130)), ((-1054, -152), (-1054, -153)), ((-1040, -167), (-1039, -167))]
def trail(b, meta):
    rows, cells, R = P.trail(); bays = {q: i for i, a in enumerate(BAYS) for q in a[:4]}; spot = {q: i for i, a in enumerate(SPOTS) for q in a}
    plin = lambda x, z: P.plinth(x, z) or P.ring(x, z)
    for q in spot:
        v, f = cells.get(q, (1, 1))
        if v % 2 or f: raise SystemExit("STOP: the snow spot %s is not on a level cell" % (q,))
    for (x, z), (v, f) in cells.items():
        y = v // 2; g = gh(x, z); clear(b, x, z, y + 1, max(g, y) + 3)
        for yy in range(min(g, y) - 1, y): b.p(x, yy, z, ROCK)
        if f: b.p(x, y, z, stairs(("stone_stairs", "cobblestone_stairs", "andesite_stairs")[int(hsh(x, 1, z, 5110) * 3)], f))
        elif v % 2: b.p(x, y, z, ROCK); b.p(x, y + 1, z, slab("cobblestone_slab" if hsh(x, 2, z, 5110) < 0.5 else "stone_slab"))
        elif (x, z) in spot: b.p(x, y, z, POWDER); b.p(x, y - 1, z, POWDER); b.p(x, y - 2, z, ROCK)
        else:
            s = SNOW if v / 2 > 199 and vnoise3(x, 3, z, 3.0, 5111) > 0.38 or any((x + i, z + j) in spot for i in (-1, 0, 1) for j in (-1, 0, 1)) else None; b.p(x, y, z, s or TREAD)
            if s: b.p(x, y + 1, z, LAYER)
    # the banks: a cut gets a wall of the rock, a deep one a step; a fill a shoulder that falls one in two. Nothing on the pad of the bonfire
    edge = {}
    for (x, z), (v, f) in cells.items():
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                q = (x + i, z + j)
                if q not in cells and q not in bays and not plin(*q) and q[1] < P.PADN: edge.setdefault(q, []).append(v // 2)
    for (x, z), L in edge.items():
        y = min(L); g = gh(x, z); o = [SNOW if v > 199 else ROCK for v in (y,)][0]
        if g > max(L) + 1: clear(b, x, z, max(L) + 2 + (hsh(x, 1, z, 5112) < 0.45), g + 1); b.p(x, max(L) + 1, z, ROCK)
        elif y - 8 <= g < y - 1:
            for yy in range(g, y): b.p(x, yy, z, ROCK)
            b.p(x, y - 1, z, o)
            for i, j in N4:
                q = (x + i, z + j); gg = gh(*q)
                if q in edge or q in cells or q in bays or plin(*q) or q[1] >= P.PADN: continue
                for yy in range(gg, y - 2):
                    if y - 9 <= gg: b.p(q[0], yy, q[1], ROCK if yy < y - 3 else o)
    # what tells of the soft snow: a mitten or a shaft that stands out of it
    signs = []
    for i, a in enumerate(SPOTS):
        x, z = a[-1] if i != 2 else a[0]; signs.append([x, cells[(x, z)][0] // 2 + 1, z, "shaft" if i % 2 else "mitten"])
    meta["snow"] = [[[x, cells[(x, z)][0] // 2, z] for x, z in a] for a in SPOTS]; meta["snow_signs"] = signs
    # the shelters: a bay for two under a slab of rock, closed on three sides
    B = []
    for a in BAYS:
        c4 = a[:4]; side = a[4]; d = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[side]; mouth = [(x + d[0], z + d[1]) for x, z in a[:2]]
        v = [cells[m][0] for m in mouth]; y = min(v) // 2
        x1, x2, z1, z2 = min(q[0] for q in c4), max(q[0] for q in c4), min(q[1] for q in c4), max(q[1] for q in c4)
        for x in range(x1 - 2, x2 + 3):
            for z in range(z1 - 2, z2 + 3):
                if (x, z) in cells or plin(x, z): continue
                ins = (x, z) in c4; far = max(x1 - x, x - x2, z1 - z, z - z2); g = gh(x, z); t = y + (6 if far <= 0 else 5 if far == 1 else 3) - (hsh(x, 5, z, 5113) < 0.4)
                if ins:
                    for yy in range(min(g, y) - 1, y + 1): b.p(x, yy, z, ROCK if yy < y else TREAD)
                    clear(b, x, z, y + 1, y + 3)
                    for yy in range(y + 4, t + 1): b.p(x, yy, z, ROCK if yy < t else SNOW)
                    if g > t: clear(b, x, z, t + 1, g + 1)
                elif far == 1 or far == 2 and g > y - 6:
                    if far == 2 and hsh(x, 6, z, 5113) < 0.35: continue
                    if (x, z) in edge and any((x + i, z + j) in cells for i, j in N4) and far == 2: continue
                    for yy in range(min(g, y - 1), t + 1):
                        if yy > g or nm(b.now(x, yy, z)) in ("snow_block", "powder_snow", "air", "snow"): b.p(x, yy, z, ROCK if yy < t else SNOW)
        for x, z in mouth:                                                     # the brow over the mouth
            top = max(cells[(x, z)][0] // 2, y)
            if hsh(x, 7, z, 5113) < 0.75: b.p(x, y + 5, z, ROCK); b.p(x, y + 6, z, SNOW)
            clear(b, x, z, top + 2, y + 4)
        B.append(dict(box=[x1, y + 1, z1, x2, y + 3, z2], mouth=[[m[0], cells[m][0] / 2 + 1, m[1]] for m in mouth], side=side))
    meta["shelters"] = B; meta["trail"] = [dict(cells=[list(q) for q in a["cells"]], feet=a["v"] / 2 + 1, stair=a["stair"]) for a in rows]


# ------------------------------------------------------------------ the plinth
GAP = [(P.GATE[0] - 1, z) for z in (-182, -181)]              # where the trail comes through the parapet
STONES = dict(north=[r(dx, dz) for dx in (-1, 0) for dz in (-9, -8)], south=[r(dx, dz) for dx in (-1, 0) for dz in (8, 9)])
ROOF_STONES = dict(north=[r(dx, dz) for dx in (-1, 0) for dz in (-6, -5)], south=[r(dx, dz) for dx in (-1, 0) for dz in (5, 6)])
def plinth(b, meta):
    Q = [(x, z) for x in range(CX - 16, CX + 17) for z in range(CZ - 16, CZ + 17)]; cells = P.trail()[1]; ringc = [q for q in Q if P.ring(*q)]; bay = {tuple(q) for a in BAYS for q in a[:4]}
    dist = lambda x, z: next((k for k in range(0, 8) if any(P.plinth(x + i, z + j) for i in range(-k, k + 1) for j in range(-k, k + 1) if abs(i) + abs(j) <= k + (k > 1))), 9)
    for x, z in Q:                                                             # the fill and the floor
        if not P.plinth(x, z): continue
        g = gh(x, z); clear(b, x, z, TOP + 1, max(g, TOP) + 3); b.p(x, TOP, z, FLOOR)
        for y in range(min(g - 2, TOP - 1), TOP): b.p(x, y, z, ROCK if y < TOP - 1 else "minecraft:blackstone")
    butt = {r(*d) for d in ((-10, -10), (10, -10), (10, 10), (-6, -13), (6, -13), (13, -6), (13, 6), (6, 13), (-6, 13), (-13, -6), (0, 13), (13, 0), (0, -13))}
    for x, z in Q:                                                             # the walls of roots: steeper near the top, frayed downwards, patches of the rock at the foot
        if P.plinth(x, z) or (x, z) in cells or (x, z) in bay: continue
        k = dist(x, z); g = gh(x, z)
        if k > 6: continue
        near = any((x + i, z + j) in cells for i in (-1, 0, 1) for j in (-1, 0, 1)); w = vnoise3(x, 1, z, 3.4, 5121)
        top = TOP if k == 1 else TOP - 1 - int((k - 1) * (2.2 + 4.2 * w)) - (3 if k > 3 else 0)
        if k == 1 or not near and top > g and (k <= 4 or w < 0.35):
            for y in range(min(g - 1, TOP - 1), top + 1):
                if y <= g and k > 1 and y < g - 1: continue
                foot = y - g <= 1 + int(5 * vnoise3(x, y, z, 2.6, 5122)); b.p(x, y, z, SNOW if y == top and k > 1 and w > 0.45 else ROCK if foot else ROOTS)
        if k == 1: clear(b, x, z, TOP + 1, max(g, TOP) + 3)
        elif k == 2 and g > TOP + 2: clear(b, x, z, TOP + 3, g + 1); b.p(x, TOP + 2, z, SNOW)
    for x, z in sorted(butt):                                                  # the buttresses: a thorn of basalt from the ground, bent to the wall
        if any((x + i, z + j) in cells for i in range(-2, 3) for j in range(-2, 3)): continue
        g = gh(x, z); t = TOP - 2 - int(4 * hsh(x, 1, z, 5123))
        if t - g < 3: continue
        for y in range(g - 1, t + 1): b.p(x, y, z, "minecraft:basalt[axis=y]" if y < t - 1 else ROOTS)
        thorn(b, x, t + 1, z, 2 + int(2 * hsh(x, 2, z, 5123)), 1); s = (-(x > CX) + (x < CX) if abs(x - CX) > 2 else 0, -(z > CZ) + (z < CZ) if abs(z - CZ) > 2 else 0)
        for n in range(1, 5):                                                  # its root into the wall
            q = (x + s[0] * n, z + (s[1] * n if not s[0] or abs(z - CZ) >= abs(x - CX) else 0))
            if P.plinth(*q) or P.ring(*q): break
            for y in range(gh(*q) - 1, t - n): b.p(q[0], y, q[1], ROOTS)
    for x, z in ringc:                                                         # the parapet
        if (x, z) in GAP: b.p(x, TOP, z, FLOOR); clear(b, x, z, TOP + 1, TOP + 3); continue
        b.p(x, TOP, z, BRICKS); b.p(x, TOP + 1, z, PAR)
        if hsh(x, 3, z, 5124) < 0.22 and (x + 1, z) not in GAP: thorn(b, x, TOP + 2, z, 1 + (hsh(x, 4, z, 5124) < 0.4))
    # the veins from the door to the two stones, the half rings of thorns
    import collections
    def vein(a, goal):
        q = collections.deque([a]); pv = {a: None}
        while q:
            c = q.popleft()
            if c in goal: break
            for i, j in N4:
                m = (c[0] + i, c[1] + j)
                if m in pv or not P.plinth(*m) or P.base(*m): continue
                pv[m] = c; q.append(m)
        out = []
        while c: out.append(c); c = pv[c]
        return out[::-1]
    V = {}
    for k, s0 in (("north", (-8, -1)), ("south", (-8, 0))):
        v = V[k] = vein(r(*s0), set(STONES[k])); [b.p(x, TOP, z, CHIS) for x, z in v if (x, z) not in STONES[k]]; [b.p(x, TOP, z, SIGN) for x, z in STONES[k]]
        zz = CZ + (-10 if k == "north" else 10)
        for i, dx in enumerate(range(-4, 4)): thorn(b, CX + dx, TOP + 1, zz, (2, 3, 4, 5, 5, 4, 3, 2)[i], i)
    meta["stones"] = {k: [min(q[0] for q in v), TOP + 1, min(q[1] for q in v), max(q[0] for q in v), TOP + 2, max(q[1] for q in v)] for k, v in STONES.items()}; meta["veins"] = {k: [list(q) for q in v] for k, v in V.items()}


# ------------------------------------------------------------------ the tower
def half(y): return 7 if y >= 279 else 6 if y >= 277 else 5
def body(dx, dz, y):
    """inside the outline of the tower at the level y"""
    a, c = abs(dx), abs(dz)
    if y <= 256: return a <= 7 and c <= 7 and a + c <= 10
    return max(a, c) <= half(y)
FLIGHTS = []                                                  # (dx's, dz's, top) of every stair and landing, in walking order: the bot and the checks read them
def tower(b, meta):
    now = {}
    def p(dx, y, dz, s): b.p(CX + dx, y, CZ + dz, s)
    def box(x1, y1, z1, x2, y2, z2, s):
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                for z in range(z1, z2 + 1): p(x, y, z, s)
    for y in range(TOP + 1, 296):
        for dx in range(-7, 8):
            for dz in range(-7, 8):
                if body(dx, dz, y): p(dx, y, dz, WALL)
    # the rooms
    for dx in range(-6, 7):
        for dz in range(-6, 7):
            if abs(dx) + abs(dz) <= 8 and not dz <= -5 and not (dx >= 5 and dz <= 2):
                for y in range(248, 256): p(dx, y, dz, AIR)
    box(-4, 257, -4, 4, 263, 4, AIR); box(-4, 265, -4, 4, 270, 4, AIR); box(-4, 273, -4, 4, 281, 4, AIR); box(-1, 270, -1, 1, 270, 1, WALL)
    box(-6, 283, -6, 6, 289, -4, AIR); box(-6, 283, -3, -4, 287, -2, AIR); box(-2, 283, -2, 6, 288, 6, AIR)
    for y, a in ((256, 4), (264, 4), (282, 6)):
        for dx in range(-a, a + 1):
            for dz in range(-a, a + 1): p(dx, y, dz, FLOOR)
    for dx in range(-4, 5):                                                    # the snow tier: firm at the edge, soft in the middle
        for dz in range(-4, 5):
            mid = max(abs(dx), abs(dz)) <= 1; p(dx, 271, dz, POWDER if mid else WALL); p(dx, 272, dz, POWDER if mid else SNOW)
            if not mid: p(dx, 273, dz, LAYER)
    # the ways: a stair with its top at T: the block T - 1, free from T to T + 2; `u` blocks of stone under it, None = down to the floor of the tier
    del FLIGHTS[:]
    def step(xs, zs, T, face, u, low):
        for x in xs:
            for z in zs:
                for y in range(T, T + 3): p(x, y, z, AIR)
                if b.now(CX + x, T + 3, CZ + z) == LAYER: p(x, T + 3, z, AIR)
        for x in xs:
            for z in zs:
                p(x, T - 1, z, stairs("polished_blackstone_brick_stairs" if hsh(x, T, z, 5131) < 0.6 else "blackstone_stairs", face) if face else FLOOR)
                for y in range(low if u is None else max(low, T - 1 - u), T - 1): p(x, y, z, WALL)
        FLIGHTS.append(dict(x=[CX + x for x in xs], z=[CZ + z for z in zs], feet=T, face=face))
    N, S = (-4, -3), (3, 4)
    for i, z in enumerate((2, 1, 0, -1)): step(S, (z,), 249 + i, "north", None, 248)
    step(S, (-4, -3, -2), 252, None, None, 248)
    for i, x in enumerate((2, 1, 0, -1, -2)): step((x,), N, 253 + i, "west", None, 248)
    for i, x in enumerate(range(3, -5, -1)): step((x,), S, 258 + i, "west", None, 257)
    for i, x in enumerate(range(3, -5, -1)): step((x,), N, 266 + i, "west", None, 265)
    for i, x in enumerate(range(3, -3, -1)): step((x,), S, 274 + i, "west", None, 273)
    step((-5, -4, -3), S, 279, None, None, 273)
    for i, z in enumerate((2, 1, 0, -1)): step((-5, -4), (z,), 280 + i, "north", 1, 273)
    for i, x in enumerate((-2, -3, -4)): step((x,), (-6, -5), 284 + i, "west", None, 283)
    step((-6, -5), (-6, -5), 286, None, None, 283)
    for i, z in enumerate(range(-4, 6)): step((-6, -5), (z,), 287 + i, "south", None if z >= 3 else 1 if z >= -2 else 0, 283)
    for dx in range(-7, 8):                                                    # the roof
        for dz in range(-7, 8):
            if not (dx in (-6, -5) and 2 <= dz <= 5): p(dx, 295, dz, FLOOR if max(abs(dx), abs(dz)) < 7 else BRICKS)
    # the rails round the wells of the stairs
    for y, x1, x2, z, xe, zz in ((257, -1, 1, -2, 2, N), (265, -3, -1, 2, 0, S), (273, -3, -1, -2, 0, N)):
        for x in range(x1, x2 + 1): p(x, y, z, PAR)
        for z_ in zz: p(xe, y, z_, PAR)
    # the door, the lever, the arch
    for dz in (-1, 0):
        for y in (248, 249, 250): p(-7, y, dz, "minecraft:polished_blackstone")
        p(-7, 251, dz, CHIS)
    for dz in (-2, 1):
        for y in range(248, 252): p(-7, y, dz, BRICKS)
        p(-8, 251, dz, "minecraft:blackstone"); thorn(b, CX - 8, 252, CZ + dz, 2)
    for dz in (-1, 0): p(-8, 252, dz, "minecraft:blackstone"); p(-8, 253, dz, THORN[0])
    p(-6, 249, 2, "minecraft:lever[face=wall,facing=east,powered=false]"); p(-7, 249, 2, BRICKS)
    # tier 1: the slits in the flank of the stair; tier 2: the floor that falls; tier 3: the broken window; the ends of the ways are marked by nothing
    for x in (-3, -2, -1, 0): p(x, 259, 3, AIR)
    for x in (-1, 0, 1):
        for z in (-1, 0, 1): p(x, 256, z, "minecraft:polished_blackstone" if (x, z) != (0, 0) else CHIS); p(x, 264, z, "minecraft:cracked_polished_blackstone_bricks")
    plates = [(x, z) for x in (-1, 0, 1) for z in (-1, 0, 1)]
    for x, z in plates: p(x, 256, z, "minecraft:polished_blackstone_bricks")
    for x, z in ((2, -2), (-2, 0), (2, 1), (-2, 1)): p(x, 264, z, "minecraft:cracked_polished_blackstone_bricks")
    for dz in (-1, 0, 1):
        for y in (274, 275, 276): p(-5, y, dz, THORN[0] if y == 274 else AIR)
    p(-5, 276, -1, "minecraft:iron_bars"); p(-5, 275, 1, "minecraft:iron_bars"); p(-5, 276, 1, "minecraft:iron_bars")
    # the rooms under the roof
    rooms(b, p, box, meta)
    # the parapet of the roof, the barrier over it
    for dx in range(-7, 8):
        for dz in range(-7, 8):
            if max(abs(dx), abs(dz)) != 7: continue
            t = dx if abs(dz) == 7 else dz; m = t % 3 == 1 or abs(dx) == abs(dz)
            p(dx, 296, dz, BRICKS if m else PAR); p(dx, 297, dz, PAR if m else BARRIER); p(dx, 298, dz, BARRIER)
    for k, v in ROOF_STONES.items():
        for x, z in v: b.p(x, 295, z, SIGN)
    meta["roof_stones"] = {k: [min(q[0] for q in v), 296, min(q[1] for q in v), max(q[0] for q in v), 297, max(q[1] for q in v)] for k, v in ROOF_STONES.items()}
    outside(b, p)
    f = lambda x, y, z: [CX + x, y, CZ + z]
    meta.update(c=[CX, CZ], door=f(-7, 248, -1) + f(-7, 250, 0), lever=f(-6, 249, 2), slits=[f(x, 259, 3) for x in (-3, -2, -1, 0)], plate=f(-1, 256, -1) + f(1, 257, 1), slit_area=f(-4, 256, -2) + f(4, 258, 1),
                fall=f(-1, 264, -1) + f(1, 264, 1), powder=f(-1, 271, -1) + f(1, 272, 1), grate=f(2, 284, -3), iron=f(1, 283, -3), flights=list(FLIGHTS),
                grooms=[dict(p=f(*q), k=k, tier=t) for q, k, t in (((-3, 248, 3), "zombie", 0), ((0, 248, 4), "skeleton", 0), ((3, 257, 0), "zombie", 1), ((-3, 257, 1), "skeleton", 1), ((3, 265, 1), "skeleton", 2), ((-3, 265, -1), "zombie", 2), ((2, 273, 2), "skeleton", 3))])


def rooms(b, p, box, meta):
    """tier 4: the chambers 9 x 9 in the south-eastern corner: the people's side at the door, the counter across, her side at the windows"""
    for dx in range(-2, 7):
        for dz in range(-2, 7): p(dx, 282, dz, "minecraft:polished_blackstone" if (dx + dz) % 2 else "minecraft:polished_deepslate")
    p(1, 283, -3, "minecraft:iron_door[facing=south,half=lower,hinge=left,open=false,powered=false]"); p(1, 284, -3, "minecraft:iron_door[facing=south,half=upper,hinge=left,open=false,powered=false]"); p(1, 285, -3, CHIS)
    p(2, 284, -3, "minecraft:iron_bars"); p(2, 283, -3, BRICKS); p(2, 285, -3, BRICKS); p(3, 284, -3, BRICKS); p(0, 284, -3, BRICKS)
    for dx in range(-1, 6): p(dx, 283, 0, "minecraft:red_carpet") if dx in (0, 1, 2, 3) else None
    for dx in (0, 1, 2, 3): p(dx, 283, -1, "minecraft:red_carpet")
    for dx in range(-2, 7): p(dx, 283, 2, CHIS if dx in (-2, 6) else slab("polished_blackstone_slab", "top") if dx % 2 else BRICKS)      # the counter
    p(6, 284, 2, "minecraft:potted_dead_bush"); p(-2, 284, 2, "minecraft:potted_dead_bush"); p(-2, 283, 1, "minecraft:potted_dead_bush"); p(6, 283, 4, "minecraft:bookshelf"); p(6, 284, 4, "minecraft:potted_dead_bush")
    # the windows: south and east; the lamp in the corner of the south-eastern one
    G = "minecraft:gray_stained_glass_pane"
    for y in (284, 285, 286):
        for dz in (-1, 0): p(7, y, dz, G)
        for d in (5, 6): p(7, y, d, G); p(d, y, 7, G)
        for dx in (0, 1): p(dx, y, 7, G)
    for d in (5, 6): p(7, 287, d, CHIS); p(d, 287, 7, CHIS)
    p(6, 283, 6, CHIS); p(6, 284, 6, "minecraft:shroomlight"); p(6, 285, 6, "minecraft:shroomlight"); p(6, 286, 6, "minecraft:polished_blackstone_wall")
    for dz in (-1, 0): p(6, 283, dz, slab("polished_blackstone_slab", "top"))
    # the bed, the mirror, the books
    p(-2, 283, 6, "minecraft:red_bed[facing=west,occupied=false,part=head]"); p(-1, 283, 6, "minecraft:red_bed[facing=west,occupied=false,part=foot]")
    for y in (284, 285): p(-3, y, 4, "minecraft:tinted_glass"); p(-3, y, 3, BRICKS); p(-3, y, 5, BRICKS)
    p(-3, 286, 4, CHIS); p(-3, 283, 4, CHIS)
    for y in (283, 284, 285): p(3, y, 6, "minecraft:bookshelf"); p(2, y, 6, "minecraft:bookshelf" if y < 285 else "minecraft:chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=false]")
    p(-2, 283, -2, 'minecraft:chest[facing=south,type=single,waterlogged=false]{LootTable:"last_ember:chests/r2/thorns"}'); p(5, 283, -2, "minecraft:potted_dead_bush")
    f = lambda x, y, z: [CX + x, y, CZ + z]
    meta["rooms"] = dict(box=f(-2, 283, -2) + f(6, 288, 6), chest=f(-2, 283, -2), counter=f(-1, 284, 2), wares=[f(1, 284, 2), f(3, 284, 2), f(5, 284, 2)], her=[CX + 2.5, 283, CZ + 4.0], sill=[CX + 6.5, 284, CZ + 0.0], lamp=f(6, 284, 6))


def outside(b, p):
    """the thorns outside: the spiral up the shaft, the corbels, the four of the corners"""
    now = lambda dx, y, dz: b.now(CX + dx, y, CZ + dz)
    def spike(dx, dz, y, out, n):
        """its root touches the wall; the point bends upwards"""
        x, z = dx + out[0], dz + out[1]
        if now(dx, y, dz) == AIR or now(x, y, z) != AIR: return
        p(x, y, z, ROOTS if n else THORN[1])
        if n > 1:
            X, Z = x + out[0], z + out[1]
            if now(X, y, Z) != AIR: return
            p(X, y, Z, "minecraft:basalt[axis=%s]" % ("x" if out[0] else "z"))
            if n > 2 and now(X + out[0], y, Z + out[1]) == AIR and now(X + out[0], y + 1, Z + out[1]) == AIR: X, Z = X + out[0], Z + out[1]; p(X, y, Z, THORN[1])
            for i in range(1, n):
                if now(X, y + i, Z) == AIR: p(X, y + i, Z, THORN[i % 2])
    import math as M
    for strand in range(3):                                                    # three strands, a turn in 26 blocks: a root that winds up the wall, every third step a thorn out of it
        last = None; n = 0
        for i in range(0, 400):
            y = 251 + i * 0.12; a = 2 * M.pi * ((y - 248) / 26 + strand / 3); Y = int(y)
            if Y > 291: break
            h_ = half(Y) if Y > 256 else 7; c, s = M.cos(a), M.sin(a)
            if abs(c) >= abs(s): out = (1 if c > 0 else -1, 0); q = (out[0] * h_, round(h_ * s / abs(c)))
            else: out = (0, 1 if s > 0 else -1); q = (round(h_ * c / abs(s)), out[1] * h_)
            if Y <= 256:                                                       # the lowest tier is cut at its corners
                while not body(*q, Y) and max(abs(q[0]), abs(q[1])) > 0: q = (q[0] - out[0], q[1] - out[1])
            if last and abs(last[0] - q[0]) + abs(last[1] - q[1]) + abs(last[2] - Y) < 1: continue
            if q[0] <= -7 + (Y > 256) * 2 and -3 <= q[1] <= 2 and Y < 254: continue      # the door
            if out == (-1, 0) and 272 <= Y <= 278 and -2 <= q[1] <= 2: continue          # the broken window
            if Y >= 283 and (out[0] == 1 and q[1] >= -2 or out[1] == 1 and q[0] >= -1) and Y <= 288: continue      # the windows of the rooms
            last = (*q, Y); n += 1; spike(*q, Y, out, 1 if n % 3 or Y > 256 and Y < 259 else 2 + int(2.5 * hsh(q[0], Y, q[1], 5141)))
    for dx in range(-7, 8):                                                    # the shoulder over the lowest tier
        for dz in range(-7, 8):
            if body(dx, dz, 256) and max(abs(dx), abs(dz)) > 5 and now(dx, 257, dz) == AIR:
                v = hsh(dx, 257, dz, 5142); e = any(not body(dx + i, dz + j, 256) for i, j in N4)
                if e and v < 0.6: thorn(b, CX + dx, 257, CZ + dz, 1 + int(3 * hsh(dx, 1, dz, 5142)))
                elif v > 0.55: p(dx, 257, dz, SNOW)
    for y, a in ((276, 6), (278, 7)):                                          # the corbels: thorns hang under the edge
        for t in range(-a, a + 1):
            for q in ((t, -a), (t, a), (-a, t), (a, t)):
                if now(*q[:1], y, q[1]) != AIR or hsh(q[0], y, q[1], 5143) < 0.35 or q[0] == -6 and abs(q[1]) <= 2: continue
                n = 1 + int(3 * hsh(q[0], 2, q[1], 5143))
                for i in range(n):
                    if now(q[0], y - i, q[1]) == AIR: p(q[0], y - i, q[1], THORN[i % 2])
    for i in (-1, 1):                                                          # the four corners to y 305
        for j in (-1, 1):
            x, z = 8 * i, 8 * j
            for y in range(284, 306): p(x, y, z, THORN[(y + 1) % 2] if y >= 301 or y < 286 else "minecraft:basalt[axis=y]")
            for y in range(287, 298):
                for q in ((7 * i, z), (x, 7 * j)):
                    if y < 296 or hsh(q[0], y, q[1], 5144) < 0.6: p(q[0], y, q[1], ROOTS if y > 287 else THORN[1])


def build():
    S = P.Before("thorns", P.BOX); b = W(S, "thorns"); meta = {}
    trail(b, meta); plinth(b, meta); tower(b, meta); join(b)
    c = [min(q[0] for q in b.v), min(q[1] for q in b.v), min(q[2] for q in b.v)]
    z = [("thorns_tower", "box", [CX - 12, 244, CZ - 12, CX + 12, 306, CZ + 12], "no_blink,no_chorus"), ("thorns_peak", "cyl", [CX, CZ, 20, 225, 247], "")]
    rows = meta["trail"]; n = 0
    for i in range(0, len(rows), 12):
        q = rows[i:i + 12]; xs = [a[0] for r_ in q for a in r_["cells"]]; zs = [a[1] for r_ in q for a in r_["cells"]]; ys = [r_["feet"] for r_ in q]; n += 1
        bx = [min(xs) - 1, int(min(ys)) - 4, min(zs) - 1, max(xs) + 1, int(max(ys)) + 3, max(zs) + 1]
        for s in meta["shelters"]:
            m = s["mouth"][0]
            if any([m[0], m[2]] in r_["cells"] for r_ in q): k = s["box"]; bx = [min(bx[0], k[0] - 2), min(bx[1], k[1] - 2), min(bx[2], k[2] - 2), max(bx[3], k[3] + 2), max(bx[4], k[4] + 4), max(bx[5], k[5] + 2)]
        z.append(("thorns_trail_%d" % n, "box", [bx[0], bx[1], bx[2], bx[3], bx[4], min(bx[5], P.PADN - 1)], ""))
    k = meta["rooms"]["box"]; z.append(("thorns_chambers", "box", list(k), "no_blink,no_chorus,no_spawn"))      # the locked room: no strangers
    meta["zones"] = z
    for q in list(b.v):
        if not S.inside(*q): raise SystemExit("out of the box: %s" % (q,))
        if q[2] >= P.PADN: raise SystemExit("on the pad of the bonfire 19: %s" % (q,))
    return b, meta


def main():
    P.checks(); b, meta = build(); b.write_placements(os.path.join(P.OUT, "thorns.txt")); json.dump(meta, open(os.path.join(P.OUT, "thorns.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(b); print("thorns: %d blocks" % len(b.v))
    if "--blocks" in sys.argv: return
    import thorns_dp; thorns_dp.run(meta)


if __name__ == "__main__": main()
