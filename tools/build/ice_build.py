#!/usr/bin/env python3
"""T-048: the blocks of the Ice Grotto of the Witch (Р2): the hall and its gallery, the slit with the green light over it, the trail along the
ridge. Run by tools/build/ice_step.sh.

  python3 tools/build/ice_build.py       -> server/build/r2/ice.txt (tools/blockwriter.sh apply), ice.json (the points: datapack, tests, bot,
                                            shots), then ice_dp.run
Only blocks are written, every decision is made from ice_before.npz and ground.npz: a repeat writes the same."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ice_plan as P
from ice_plan import AIR, FL, gh, kd, cell, edge, height
from castle_build import PatchMix, vnoise3
from chalice_build import W, join
from climb_build import Strata, nm, clear, solid
from lib import h as hsh, stairs, slab
ROCK = Strata()
WALL = PatchMix({"packed_ice": 46, "snow_block": 30, "blue_ice": 14, "calcite": 10}, 4863, 2.6)
FLOOR = PatchMix({"snow_block": 74, "packed_ice": 26}, 4864, 2.4)
PASS = PatchMix({"packed_ice": 34, "stone": 26, "snow_block": 24, "andesite": 16}, 4865, 2.2)
FACE = PatchMix({"stone": 52, "andesite": 28, "calcite": 20}, 4866, 2.0)
PATH = PatchMix({"stone": 34, "andesite": 30, "cobblestone": 22, "gravel": 14}, 4867, 2.0)
BRICK = PatchMix({"cobblestone": 60, "stone_bricks": 40}, 4868, 2.0)
PACKED, BLUE, SNOWB = "minecraft:packed_ice", "minecraft:blue_ice", "minecraft:snow_block"
FIRE = "minecraft:soul_campfire[facing=%s,lit=true,signal_fire=false,waterlogged=false]"; POT = "minecraft:water_cauldron[level=3]"; LOG = "minecraft:spruce_log[axis=%s]"
SLIP = ("packed_ice", "blue_ice"); STAIR = ("cobblestone_stairs", "andesite_stairs", "stone_stairs"); HALF = ("cobblestone_slab", "andesite_slab", "stone_slab")
MOSS = "minecraft:pale_hanging_moss[tip=%s]"; ROOTS = "minecraft:hanging_roots[waterlogged=false]"


def grotto(b, meta):
    A = P.hall() | P.gallery(); G = P.gallery(); X, Z = P.SLIT[0], P.SLIT[1:]
    for x, y, z in sorted(A):                                                  # the shell, one block thick, then the hollow
        way = (x, y, z) in G
        for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)):
            q = (x + i, y + j, z + k)
            if q in A or q in b.v or q[0] > X: continue
            b.p(*q, FLOOR if j < 0 and not way else PASS if way else WALL)
    for q in A: b.p(*q, AIR)
    for x in range(P.GALLERY[0], X + 1):                                       # the mouth: rock round the last cells, a lintel, the light in its niche
        for z in range(Z[0] - 1, Z[1] + 2):
            for y in range(FL - 1, FL + 5):
                if (x, y, z) in A: continue
                if not solid(b, x, y, z) or x >= X - 1 and y == FL + 4: b.p(x, y, z, FACE)
    L, Y = P.LAMP[0][:2]                                                       # the niche: a head of rock with the light in it, open to the east, a brow over it
    N = (P.LAMP[0][2], P.LAMP[1][2])
    for z in range(N[0] - 1, N[1] + 2):
        for y in range(FL + 5, Y + 3):
            q = (L, y, z)
            if y > gh(L + 1, z): clear(b, L + 1, z, y, y)
            if q in P.LAMP: b.p(*q, "minecraft:verdant_froglight[axis=y]")
            elif y < Y + 2 - (z > N[1]) or z in N: b.p(*q, FACE) if not solid(b, *q) or nm(b.now(*q)) == "snow_block" else None
            for x in (L - 1, L - 2):
                if y < Y + 2 - (L - 1 - x) and not solid(b, x, y, z): b.p(x, y, z, FACE)
    b.p(L + 1, Y + 2, N[0], FACE); b.p(L + 1, Y + 2, N[1], "minecraft:stone_slab[type=bottom,waterlogged=false]")
    brow = {(L + 1, Y + 2, z) for z in N}; x1, y1, z1, x2, y2, z2 = P.SPOT        # T-049: the light is a spot; the brow and the air stay
    spot = [(x, y, z) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1) for z in range(z1, z2 + 1) if (x, y, z) not in brow and solid(b, x, y, z)]
    meta["lamp"] = [list(q) for q in P.LAMP + [q for q in spot if q not in P.LAMP]]; meta["lamp_out"] = ["minecraft:smooth_basalt" if tuple(q) in P.LAMP else b.now(*q) for q in meta["lamp"]]
    print("ice: the light over the slit:", len(meta["lamp"]), "blocks", sorted(set(meta["lamp_out"])))
    for q in spot: b.p(*q, "minecraft:verdant_froglight[axis=y]")
    # the altar at the western end: a table of blue ice, the chest under it, its middle block is the lock; crystals behind
    x, y, z = P.CHEST; b.p(x, y, z, 'minecraft:chest[facing=east,type=single,waterlogged=false]{LootTable:"last_ember:vault/r2_ice"}'); b.p(x, y + 1, z, BLUE)
    for o in (-1, 1): b.p(x, y, z + o, PACKED); b.p(x, y + 1, z + o, BLUE)
    for o, n in ((-1, 3), (0, 5), (1, 4)):
        for i in range(n):
            if b.now(x - 1, y + i, z + o) == AIR or (x - 1, y + i, z + o) in b.v: b.p(x - 1, y + i, z + o, PACKED if i < n - 1 else BLUE)
    for o in (-1, 1): b.p(x, y + 2, z + o, "minecraft:candle[candles=%d,lit=false,waterlogged=false]" % (2 + o))
    # the cauldrons: a cold blue flame in a hollow under each
    for n, (x, z) in enumerate(P.CAULDRONS):
        b.p(x, FL, z, FIRE % ("north", "east", "south")[n]); b.p(x, FL + 1, z, POT); b.p(x, FL - 1, z, "minecraft:stone")
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): b.p(x + i, FL, z + j, SNOWB)
    # two cages of ice: four posts, a lid, panes, bones inside
    for n, (x, z) in enumerate(P.CAGES):
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                c = abs(i) + abs(j); b.p(x + i, FL, z + j, PACKED)
                for y in range(FL + 1, FL + 4):
                    if c == 2: b.p(x + i, y, z + j, PACKED if hsh(x + i, y, z + j, 4869) < 0.7 else BLUE)
                    elif c == 1: b.p(x + i, y, z + j, "minecraft:light_blue_stained_glass_pane")
                b.p(x + i, FL + 4, z + j, PACKED if c else BLUE)
        b.p(x, FL + 1, z, "minecraft:bone_block[axis=%s]" % "xz"[n]); b.p(x, FL + 2, z, "minecraft:skeleton_skull[powered=false,rotation=%d]" % (4, 13)[n])
    # herbs: two beams under the ceiling, roots and moss in bunches
    for x in (-818, -811):
        zz = [z for z in range(P.HALL[1], P.HALL[3] + 1) if cell(x, z) and height(x, z) >= FL + 6]
        for z in range(min(zz) - 1, max(zz) + 2): b.p(x, FL + 6, z, LOG % "z")
        for z in zz:
            r = hsh(x, 1, z, 4870)
            if any((x, z) == q for q in P.CAULDRONS): continue
            if r < 0.34: b.p(x, FL + 5, z, ROOTS)
            elif r < 0.5: b.p(x, FL + 5, z, MOSS % "true")
            elif r < 0.62: b.p(x, FL + 5, z, MOSS % "false"); b.p(x, FL + 4, z, MOSS % "true")
    # icicles of packed ice at the wall, a heap of snow in the corners
    for x in range(P.HALL[0], P.HALL[2] + 1):
        for z in range(P.HALL[1], P.HALL[3] + 1):
            if not cell(x, z) or b.now(x, FL + 1, z) != AIR or edge(x, z) > 0: continue
            r = hsh(x, 2, z, 4871)
            if r < 0.14: b.p(x, height(x, z), z, PACKED)
            elif r < 0.40 and x < P.HALL[2] - 1: b.p(x, FL + 1, z, "minecraft:snow[layers=%d]" % (1 + int(r * 10) % 3))
    F = [(x, z) for x in range(P.HALL[0], P.HALL[2] + 1) for z in range(P.HALL[1], P.HALL[3] + 1) if cell(x, z)]; ice = sum(nm(b.now(x, FL, z)) in SLIP for x, z in F); meta["floor"] = [len(F), ice]
    if ice * 3 > len(F): raise SystemExit("STOP: %d of %d cells of the floor are slippery" % (ice, len(F)))
    meta.update(cauldrons=[[x, FL + 1, z] for x, z in P.CAULDRONS], sleep=[P.SLEEP[0] + 0.5, FL + 1, P.SLEEP[1] + 0.5, 90], chest=list(P.CHEST), lock=[P.CHEST[0], P.CHEST[1] + 1, P.CHEST[2]], cages=[[x, z] for x, z in P.CAGES], strays=[[x + 0.5, FL + 1, z + 0.5] for x, z in P.STRAYS], mid=list(P.MID), slit=[X, FL + 1, Z[0]],
                hall=[P.HALL[0], FL + 1, P.HALL[1], P.HALL[2], P.TOP, P.HALL[3]], gallery=[P.GALLERY[0], FL + 1, Z[0], X, FL + 3, Z[1]], bones=[[x, FL + 2, z] for x, z in P.CAGES])


def down(b, x, y, z):
    while y > 60 and not solid(b, x, y, z): y -= 1
    return y


def trail(b, meta):
    p, s, st = P.trail(); keep = P.hall() | P.gallery(); n = 0
    for (x, z), v in s.items():
        y = v // 2; g = gh(x, z); clear(b, x, z, y + 1, max(g, y) + 4)
        for yy in range(min(g, y) - 1, y): b.p(x, yy, z, ROCK) if not solid(b, x, yy, z) or nm(b.now(x, yy, z)) in ("snow_block", "powder_snow") else None
        k = int(vnoise3(x, 7, z, 3.0, 4872) * 2.99)
        if (x, z) in st: b.p(x, y, z, stairs(STAIR[k], st[(x, z)]))
        else: b.p(x, y, z, PATH)
        if v % 2: b.p(x, y + 1, z, slab(HALF[k]))
    ring = {}
    for x, z in s:                                                             # beside it: nothing overhangs, no loose snow within two cells
        for i in range(-2, 3):
            for j in range(-2, 3):
                q = (x + i, z + j)
                if q in s: continue
                ring[q] = min(ring.get(q, 9), max(abs(i), abs(j)))
                for y in range(gh(*q) - 2, gh(*q) + 2):
                    if nm(b.now(q[0], y, q[1])) == "powder_snow": b.p(q[0], y, q[1], SNOWB)
    rail = 0
    for q, d in sorted(ring.items()):
        if d > 1 or q[0] <= P.SLIT[0] and P.SLIT[1] - 2 <= q[1] <= P.SLIT[2] + 2 or kd(*q) == 2: continue
        near = [(s[(q[0] + i, q[1] + j)], (i, j)) for i in (-1, 0, 1) for j in (-1, 0, 1) if (q[0] + i, q[1] + j) in s]; y = min(v for v, _ in near) // 2; top = max(v for v, _ in near) // 2; g = gh(*q); worst = 0
        for v, (i, j) in near:                                                 # the slope outside: how deep within four cells
            for t in range(1, 5):
                c = (q[0] - i * (t - 1), q[1] - j * (t - 1))
                if c in s: break
                worst = max(worst, v // 2 - gh(*c))
        if worst > 10 and g <= top:
            for yy in range(min(g, top) + (g < top), top + 1): b.p(q[0], yy, q[1], ROCK if yy < top else PATH) if yy > g else None
            t = max(top, g); r = vnoise3(q[0], 9, q[1], 3.0, 4873); b.p(q[0], t + 1, q[1], "minecraft:cobblestone_wall" if r < 0.45 else "minecraft:stone_brick_wall" if r < 0.6 else "minecraft:spruce_fence"); rail += 1
        elif g < y - 1:                                                        # the shoulder of a fill
            for yy in range(g + 1, y): b.p(q[0], yy, q[1], ROCK)
    # loose snow: small patches on level snow, three cells and more from the trail
    loose = set()
    for (x, z) in list(s):
        for i in range(-7, 8):
            for j in range(-7, 8):
                q = (x + i, z + j); g = gh(*q)
                if q[1] > -120 or not b.S.inside(q[0], g, q[1]) or q in loose or nm(b.S.get(q[0], g, q[1])) != "snow_block" or vnoise3(q[0], 11, q[1], 4.0, 4874) < 0.64: continue
                if any((q[0] + a, q[1] + c) in s for a in range(-2, 3) for c in range(-2, 3)) or any((q[0] + a, y, q[1] + c) in keep for a in (-1, 0, 1) for c in (-1, 0, 1) for y in range(FL, FL + 9)): continue
                n4 = [gh(q[0] + a, q[1] + c) - g for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                if min(n4) >= -2 and sum(v >= 0 for v in n4) >= 2: loose.add(q)
    for x, z in loose:
        if (x, gh(x, z), z) not in b.v: b.p(x, gh(x, z), z, "minecraft:powder_snow")
    meta["trail"] = [[x, z, v / 2 + 1] for x, z, v in p]; meta["rails"] = rail; meta["loose"] = [[x, gh(x, z), z] for x, z in sorted(loose)]


def build():
    S = Strata.S = P.Before("ice", P.BOX); b = W(S, "ice"); meta = {}
    trail(b, meta); grotto(b, meta); join(b)
    a = P.HALL; meta["zones"] = [("ice_grotto", [a[0] - 1, FL - 1, a[1] - 1, P.SLIT[0] + 1, P.LAMP[0][1] + 3, a[3] + 1], "no_spawn", "the Ice Grotto of the Witch")]
    for q in list(b.v):
        if not S.inside(*q): raise SystemExit("out of the box: %s" % (q,))
        if kd(q[0], q[2]) in (2, 4, 5): raise SystemExit("on a road or a pad: %s %s" % (q, b.v[q]))
    return b, meta


def main():
    P.checks(); b, meta = build(); b.write_placements(os.path.join(P.OUT, "ice.txt")); json.dump(meta, open(os.path.join(P.OUT, "ice.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(b); print("ice: %d blocks; %d cells of rail, %d of loose snow; %d of %d cells of the floor are slippery" % (len(b.v), meta["rails"], len(meta["loose"]), meta["floor"][1], meta["floor"][0]))
    if "--blocks" in sys.argv: return
    import ice_dp; ice_dp.run(meta)


if __name__ == "__main__": main()
