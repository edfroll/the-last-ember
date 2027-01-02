#!/usr/bin/env python3
"""T-046: the blocks of the Northern Gate of the Watch: the wall across the gorge with the gatehouse and two towers instead of the masonry of
T-041, the barrier over it, the square before it with a hitching rail and an empty booth, snow behind it. Run by tools/build/watch_step.sh.

  python3 tools/build/watch_build.py    -> server/build/r2/watch.txt (tools/blockwriter.sh apply), watch.json (the points: datapack, tests,
                                           bot, shots), templates structure/gates/watch_gates_closed|open.nbt, then watch_dp.run
Only blocks are written, every decision is made from watch_before.npz: a repeat writes the same."""
import bisect, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import watch_plan as P
from watch_plan import AIR, F
from chalice_build import W, join, LANTERN
from castle_build import PatchMix, vnoise3
from harbor_build import book
from lib import h as hsh, stairs, slab
BRICK = PatchMix({"deepslate_bricks": 35, "cobbled_deepslate": 25, "stone_bricks": 20, "polished_deepslate": 10, "cracked_deepslate_bricks": 10}, 4650, 2.4)
FOOT = PatchMix({"cobbled_deepslate": 52, "deepslate_bricks": 26, "cracked_deepslate_bricks": 14, "stone_bricks": 8}, 4650, 2.4)     # the lowest courses
PAVE = PatchMix({"cobbled_deepslate": 34, "stone_bricks": 24, "deepslate_tiles": 24, "cracked_stone_bricks": 18}, 4651, 2.2)
TRIM, KEY = "minecraft:polished_deepslate", "minecraft:chiseled_deepslate"; BARRIER = "minecraft:barrier[waterlogged=false]"
SWALL = "minecraft:deepslate_brick_wall"; MERLON = PatchMix({"deepslate_bricks": 60, "cobbled_deepslate": 40}, 4652)
SNOW = "minecraft:snow[layers=1]"; BARS = "minecraft:iron_bars[east=true,west=true,north=false,south=false,waterlogged=false]"
CAP = "deepslate_brick_stairs"


def wall(b, meta):
    S = b.S; mix = lambda y: FOOT if y <= F + 3 else BRICK
    # the masonry of T-041 goes: all of it, up to the top of the box
    for x in range(P.G1, P.G2 + 1):
        for z in range(P.WZ[0], P.WZ[1] + 1):
            for y in range(F + 1, P.BOX[5] + 1):
                if S.get(x, y, z) != AIR and "barrier" not in S.get(x, y, z): b.p(x, y, z, AIR)
    for x in range(P.G1, P.G2 + 1):
        for z in range(P.WZ[0], P.WZ[1] + 1):
            b.p(x, F, z, PAVE)
            for y in range(F + 1, P.WALL_Y + 1): b.p(x, y, z, mix(y))
        if x % 3 != 0:
            for z in P.WZ: b.p(x, P.WALL_Y + 1, z, MERLON)
    # ------------------------------------------------ the towers: solid, corner pilasters, a string course, a corbelled head with merlons
    z1, z2 = P.TZ
    for x1, x2 in P.TOWERS:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                for y in range(F + 1, P.TOP):
                    edge = x in (x1, x2) and z in (z1, z2); b.p(x, y, z, TRIM if edge and (y - F) % 4 == 0 or y == P.WALL_Y else mix(y))
                rim = x in (x1, x2) or z in (z1, z2)
                if rim and (x - x1 + z - z1) % 2 == 0: b.p(x, P.TOP, z, MERLON)
                elif rim: b.p(x, P.TOP, z, slab("deepslate_brick_slab"))
            if P.G1 <= x <= P.G2:                                              # the head stands one block out, over a row of corbels
                for z, f in ((z1 - 1, "south"), (z2 + 1, "north")):
                    b.p(x, P.TOP - 3, z, stairs(CAP, f, "top")); b.p(x, P.TOP - 2, z, BRICK); b.p(x, P.TOP - 1, z, MERLON if (x - x1) % 2 == 0 else slab("deepslate_brick_slab"))
        c = (x1 + x2) // 2
        for z, d in ((z1, -1), (z2, 1)):                                       # blind arrow slits over the banners
            for y in (99, 100, 101): b.p(c, y, z, AIR); b.p(c, y, z - d, "minecraft:polished_blackstone")
            b.p(c, 98, z, stairs(CAP, "north" if d > 0 else "south")); b.p(c, 102, z, stairs(CAP, "north" if d > 0 else "south", "top"))
            # a lantern under a bracket on either face: four of them
            b.p(c, 92, z + d, stairs(CAP, "north" if d > 0 else "south", "top")); b.p(c, 91, z + d, LANTERN % "true")
    for x1, x2 in P.TOWERS: b.p((x1 + x2) // 2, 96, z2 + 1, 'minecraft:black_wall_banner[facing=south]{patterns:[{color:"white",pattern:"minecraft:stripe_middle"}]}')      # T-056: the sign of the Watch, as on its road
    # ------------------------------------------------ the gatehouse with the passage
    x1, z1, x2, z2 = P.HOUSE; gx1, gx2 = P.GX; roof = 96
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            b.p(x, F, z, TRIM if gx1 <= x <= gx2 and (x in (gx1, gx2) or (z - z1) % 4 == 3) else PAVE)
            for y in range(F + 1, roof + 1):
                if gx1 <= x <= gx2 and y <= P.GY[1]: continue
                face = z in (z1, z2); jamb = x in (gx1 - 1, gx2 + 1)
                b.p(x, y, z, TRIM if face and jamb and y <= P.GY[1] and (y - F) % 3 != 0 else TRIM if face and y == P.GY[1] + 1 and gx1 - 1 <= x <= gx2 + 1 else TRIM if y == roof and face else mix(y))
        for z in (z1, z2):
            b.p(x, roof + 1, z, MERLON if (x - x1) % 2 == 0 else slab("deepslate_brick_slab"))
        for z in list(range(z1 + 1, P.WZ[0])) + list(range(P.WZ[1] + 1, z2)): b.p(x, roof + 1, z, slab("deepslate_tile_slab"))
    for z in (z1, z2):
        b.p((gx1 + gx2) // 2, P.GY[1] + 1, z, KEY); b.p((gx1 + gx2) // 2, P.GY[1] + 2, z, KEY)
        for x, f in ((x1, "east"), (x2, "west")): b.p(x, roof + 1, z, MERLON)
    # the grooves of the grilles are bars in the ceiling of the passage: the templates bring the bars themselves
    n = 0
    for x in range(P.G1, P.G2 + 1):                                            # the barrier in the plane of the axis, over the wall and the towers, for ever
        for y in range(P.WALL_Y + 1, P.BOX[5] + 1):
            s = b.v.get((x, y, P.AXIS), S.get(x, y, P.AXIS))
            if s == AIR or "barrier" in s or "_slab" in s or "_stairs" in s: b.p(x, y, P.AXIS, BARRIER); n += 1
    from worldblocks import World; import walkcheck as WC
    w = World(P.G1, P.AXIS, P.G2, P.AXIS); under = [(x, y) for x in range(P.G1, P.G2 + 1) for y in range(-64, P.F) for s in [w.get(x, y, P.AXIS) or AIR] if "barrier" in s or WC.kind(s) != "solid" or "_slab" in s or "_stairs" in s]
    for x, y in under: b.v[(x, y, P.AXIS)] = BARRIER      # the caves far under the gorge: borders.sh leaves the whole gap alone, down to the bedrock
    meta["barrier"] = n; meta["under"] = len(under)


def states():
    """both states of the gate: {cell: block}. Closed: both grilles down, the whole passage between them barrier (no pearl, no chorus into
    it, nobody shut in); open: both grilles up, one row of bars left under the lintel"""
    x1, x2 = P.GX; y1, y2 = P.GY; closed, open_ = {}, {}
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            for z in range(P.GRILLE[0], P.GRILLE[1] + 1):
                g = z in P.GRILLE; closed[(x, y, z)] = BARS if g else BARRIER; open_[(x, y, z)] = BARS if g and y == y2 else AIR
    return closed, open_


def square(b, meta):
    """the side of Р2: worn paving from the gate to the bonfire, a hitching rail, an empty booth, light"""
    S = b.S; x1, z1, x2, z2 = P.PAD
    for z in range(P.HOUSE[3] + 1, P.BOX[3] + 1):
        for x in range(P.G1 - 3, P.G2 + 4):
            if not P.BOX[0] < x < P.BOX[2] or S.get(x, F + 1, z) not in (AIR,) and "litter" not in S.get(x, F + 1, z): continue
            pad = x1 <= x <= x2 and z1 <= z <= z2; d = abs(x + 881) if z < -590 else 9
            t = 1.0 if pad else max(0.0, 1.15 - 0.16 * max(0, d - 2) - 0.018 * (z - P.HOUSE[3]))
            if pad or vnoise3(x, 3, z, 2.6, 4653) < t: b.p(x, F, z, PAVE if not pad else PatchPad(x, z))
            if "litter" in S.get(x, F + 1, z) and t > 0.5: b.p(x, F + 1, z, AIR)
    # the hitching rail on the west: posts, a beam, a trough, hay
    x = -887
    for z in range(-607, -599):
        b.p(x, F + 1, z, "minecraft:dark_oak_fence")
        if z in (-607, -604, -600): b.p(x, F, z, "minecraft:cobbled_deepslate")
    for z in (-607, -600): b.p(x, F + 2, z, "minecraft:dark_oak_fence")
    b.p(-888, F + 1, -605, "minecraft:water_cauldron[level=2]"); b.p(-888, F + 1, -602, "minecraft:hay_block[axis=y]"); b.p(-888, F + 1, -601, "minecraft:hay_block[axis=x]"); b.p(-888, F + 2, -602, slab("spruce_slab"))
    b.p(-886, F, -605, "minecraft:coarse_dirt"); b.p(-886, F, -603, "minecraft:gravel"); b.p(-886, F, -602, "minecraft:coarse_dirt"); meta["rail"] = [-885.5, F + 1, -603.5]
    # the booth: boards on a stone sill, its door open, nobody in it
    x1, z1, x2, z2 = P.BOOTH; top = F + 4; dz = (z1 + z2) // 2
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            out = x in (x1, x2) or z in (z1, z2); corner = x in (x1, x2) and z in (z1, z2); b.p(x, F, z, "minecraft:cobbled_deepslate" if out else "minecraft:spruce_planks")
            for y in range(F + 1, top + 1):
                if out: b.p(x, y, z, "minecraft:stripped_spruce_log[axis=y]" if corner else "minecraft:cobbled_deepslate" if y == F + 1 else "minecraft:spruce_planks")
                else: b.p(x, y, z, AIR)
    for x in range(x1 - 1, x2 + 1):                                            # the roof leans against the rock: low over the door, high at the back
        for z in range(z1 - 1, z2 + 2):
            y = top + 1 + (x - (x1 - 1)) // 2; half = (x - (x1 - 1)) % 2 == 0
            if S.get(x, y, z) == AIR or (x, y, z) in b.v: b.p(x, y, z, slab("dark_oak_slab", "bottom" if half else "top"))
            if z1 <= z <= z2 and x >= x1:
                for yy in range(top + 1, y): b.p(x, yy, z, "minecraft:spruce_planks" if z in (z1, z2) or x == x2 else AIR)
    for y, h_ in ((F + 1, "lower"), (F + 2, "upper")): b.p(x1, y, dz, "minecraft:spruce_door[facing=east,half=%s,hinge=right,open=true,powered=false]" % h_)
    b.p(x1, F + 3, dz - 1, "minecraft:spruce_planks"); b.p(x1, F + 2, dz + 1, "minecraft:iron_bars"); b.p((x1 + x2) // 2, F + 2, z2, "minecraft:iron_bars"); b.p((x1 + x2) // 2, F + 2, z1, "minecraft:iron_bars")
    b.p(x2 - 1, F + 1, dz, "minecraft:lectern[facing=west,has_book=true,powered=false]" + book("Сдача поста", "", P.NOTE))
    b.p(x2 - 1, F + 1, z1 + 1, "minecraft:barrel[facing=up,open=false]"); b.p(x2 - 1, F + 1, z2 - 1, stairs("spruce_stairs", "east")); b.p(x2 - 2, F + 4, dz, LANTERN % "true"); b.p(x2 - 2, F + 5, dz, "minecraft:spruce_planks")
    meta["booth"] = {"door": [x1 - 0.5, F + 1, dz + 0.5], "in": [x1 + 1.5, F + 1, dz + 0.5], "lectern": [x2 - 1, F + 1, dz]}
    # lights: posts of the wall's stone
    L = [(-887, -611), (-875, -611), (-888, -597), (-873, -598), (-886, -588), (-890, -580), (-871, -592)]
    for x, z in L:
        for y in (F + 1, F + 2): b.p(x, y, z, SWALL)
        b.p(x, F + 3, z, LANTERN % "false")
    b.p(-887, F + 3, -600, LANTERN % "false"); b.p(x1 - 1, F + 4, z2, LANTERN % "true")        # on the rail, under the eaves of the booth
    meta["posts"] = L


PADMIX = PatchMix({"cobbled_deepslate": 40, "stone_bricks": 22, "gravel": 22, "coarse_dirt": 16}, 4654, 2.6)
def PatchPad(x, z):
    """the pad of the bonfire: paving in the middle, breaking up at its rim"""
    x1, z1, x2, z2 = P.PAD; e = min(x - x1, x2 - x, z - z1, z2 - z); return (PAVE if e >= 2 or hsh(x, 1, z, 4655) < 0.45 else PADMIX).at(x, F, z)


DRIFT = PatchMix({"snow_block": 1}, 4656, 2.8)
def rank(x, z):
    """patches 2..5 across, every value 0..1 equally often"""
    c = PatchMix._cdf[(DRIFT.salt, DRIFT.cell)]; return bisect.bisect_left(c, DRIFT.raw(x, 5, z)) / len(c)
def north(b, meta):
    """the side of Р3: snow in patches, thin at the gate, whole at the edge of the box"""
    S = b.S; n = 0; z0 = P.HOUSE[1] - 1
    for z in range(P.BOX[1], z0 + 1):
        t = min(1.0, max(0.0, (z0 - z) / 16.0))
        for x in range(P.G1, P.G2 + 1):
            if S.get(x, F + 1, z) not in (AIR,) and "litter" not in S.get(x, F + 1, z): continue
            v = rank(x, z); near = abs(x + 881) <= 4 and z >= z0 - 3
            if z0 - z <= 5 and v > 0.25 + 0.15 * (z0 - z) and abs(x + 881) <= 4: b.p(x, F, z, PAVE)
            if near: continue
            if t >= 0.93 or v < t ** 1.2:
                n += 1; deep = v < 0.6 * t
                if deep: b.p(x, F, z, "minecraft:snow_block")
                b.p(x, F + 1, z, SNOW)
    left = [(x, y, z) for x in range(P.G1, P.G2 + 1) for z in range(P.BOX[1], z0 + 1) for y in range(F + 2, F + 60) if any(k in (S.get(x, y, z) or AIR) for k in ("leaves", "_log"))]
    for q in left: b.p(*q, AIR)                                                # crowns that hang without trunks since the gorge was cut (T-041)
    meta["snow"], meta["hanging"] = n, len(left)


def nbt(name, cells):
    p = os.path.join(P.OUT, "watch_%s.txt" % name)
    with open(p, "w") as f:
        for q in sorted(cells, key=lambda q: (q[1], q[0], q[2])): f.write("%d %d %d %s\n" % (*q, cells[q]))
    subprocess.run(["tools/blockwriter.sh", "nbt", p, *map(str, P.AT), "datapack/data/last_ember/structure/gates/watch_gates_%s.nbt" % name], check=True, cwd=P.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def build(write=False):
    S = P.Before(); b = W(S, "watch"); meta = {"at": list(P.AT), "hearth": list(P.HEARTH), "gate": [-880.5, F + 1, P.GRILLE[1] + 3.5], "north": [-880.5, F + 1, P.GRILLE[0] - 2.5]}
    wall(b, meta); square(b, meta); north(b, meta); closed, open_ = states()
    for q, s in closed.items(): b.p(*q, s)
    join(b)
    if write: nbt("closed", closed); nbt("open", open_)
    for q in b.v:
        if not S.inside(*q) and not (q[2] == P.AXIS and P.G1 <= q[0] <= P.G2 and q[1] < P.F): raise SystemExit("out of the box: %s" % (q,))
    return b, meta


def main():
    b, meta = build(True); P.checks(b.S); b.write_placements(os.path.join(P.OUT, "watch.txt")); json.dump(meta, open(os.path.join(P.OUT, "watch.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(b.v, b.S); print("watch: %d blocks, %d of barrier and %d under the gorge, snow on %d cells" % (len(b.v), meta["barrier"], meta["under"], meta["snow"]))
    if "--blocks" in sys.argv: return
    import watch_dp; watch_dp.run(meta)


if __name__ == "__main__": main()
