#!/usr/bin/env python3
"""T-049: the Sea Cave of the Ebb as blocks (numbers: tide_plan.py) -> server/build/r2/tide.txt, tide.json, then the datapack (tide_dp.py).
Run by tools/build/tide_step.sh. The world is written with the low floor dry and the lock on the chest: the datapack keeps both in step with
the state (function/treasury/gen/tide/water).   python3 tools/build/tide_build.py [--blocks]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import connect
import ebb_plan as E, tide_plan as P
from tide_plan import AIR, WATER, gh, inn
from castle_build import PatchMix, vnoise3
from ebb_build import CRAG, HOOK, ROCK, STONE, W, WEB, hsh, nm, slab, solid_over, st
WALL = PatchMix({"stone": 56, "andesite": 32, "tuff": 12}, 4952, 5.0); BED = PatchMix({"gravel": 46, "stone": 30, "andesite": 24}, 4953); KEEPS = PatchMix({"cobblestone": 46, "mossy_cobblestone": 34, "stone": 20}, 4954)
PLANK = PatchMix({"spruce_planks": 82, "stripped_spruce_wood[axis=x]": 18}, 4955, 3.0); LOG = "stripped_spruce_log[axis=%s]"; BEAM = "spruce_log[axis=%s]"
AIRY = ("air", "cave_air", "water", "lava", "gravel", "sand")


def crates(b, cells):
    """boxes of the band: planks with lids, nothing inside (no containers but the one chest)"""
    for x, y, z, k in cells:
        b.p(x, y, z, ("spruce_planks", "stripped_spruce_wood[axis=y]", "dark_oak_planks")[k % 3])
        if k >= 3: b.p(x, y + 1, z, "spruce_trapdoor[facing=%s,half=bottom,open=false,powered=false,waterlogged=false]" % ("north", "east")[k % 2])


def build():
    S = E.Before(P.boxes()); b = W(S, "tide"); H = P.HALL; meta = {}
    p = b.p; floor = {}
    # ---------------------------------------------------------------- the rock round the hall made whole
    x1, z1, x2, z2 = P.CHAN[0], H[1] - P.CLEAR, H[2] + 1 + P.CLEAR, H[3] + P.CLEAR
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(P.BED - P.CLEAR - 1, min(P.TOP + P.CLEAR, gh(x, z) - 2) + 1):
                if nm(S.get(x, y, z)) in AIRY and gh(x, z) > 70: p(x, y, z, WALL)
    # ---------------------------------------------------------------- the hall: its hollow, then what stands in it
    for x in range(H[0], H[2] + 1):
        for z in range(H[1], H[3] + 1):
            c = P.ceiling(x, z)
            if c is None:
                for y in range(P.BED, P.TOP + 1): p(x, y, z, WALL)
                continue
            basin, low, walk, gal = inn(P.BASIN, x, z), inn(P.LOW, x, z), P.walkway(x, z), inn(P.GAL, x, z); f = P.LF if low else P.WALK
            for y in range(P.BED - 1, f + 1): p(x, y, z, WALL)
            if basin:
                p(x, P.BED, z, BED)
                for y in range(P.BED + 1, P.SEA + 1): p(x, y, z, WATER)
            elif low: p(x, P.LF, z, BED)
            elif walk: p(x, P.WALK, z, PLANK)
            else: p(x, P.WALK, z, KEEPS)
            for y in range((P.SEA if basin else f) + 1, c + 1): p(x, y, z, AIR)
            for y in range(c + 1, P.TOP + 2): p(x, y, z, WALL)
            if gal: p(x, P.GF, z, PLANK)
    # the wall between the basin and the low floor, the wooden gate under the planks, its posts and chains
    for x in P.BRIDGE:
        for z in range(P.BASIN[1], P.BASIN[3] + 1):
            for y in range(P.BED, P.WALK): p(x, y, z, KEEPS)
    G = [[P.BRIDGE[i], 61, z] for i in (0, 1) for z in range(P.GATE_Z[0], P.GATE_Z[1] + 1)]
    for q in G: p(*q, "dark_oak_planks")
    for z in (P.GATE_Z[0] - 1, P.GATE_Z[1] + 1):
        for y in (61, 62): p(P.BRIDGE[1], y, z, BEAM % "y")
        for y in (63, 64, 65): p(P.BRIDGE[0], y, z, "stripped_spruce_log[axis=y]")
    for z in range(P.GATE_Z[0] - 1, P.GATE_Z[1] + 2): p(P.BRIDGE[0], 66, z, LOG % "z")
    for z in (P.GATE_Z[0], P.GATE_Z[1]): p(P.BRIDGE[0], 65, z, "iron_chain[axis=y,waterlogged=false]")
    # ---------------------------------------------------------------- the two ways out of the low floor, the stair of the gallery
    steps = []
    for d, xs, a, c in P.EXITS:
        for x in range(xs[0], xs[1] + 1):
            f = "north" if d == "n" else "south"; steps += [[x, 61, a, f, 1], [x, 62, c, f, 0]]
            for q in steps[-2:]: p(*q[:3], "spruce_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]" % f)
            p(x, 61, c, KEEPS)
    s = P.STAIR
    for k, x in enumerate(range(s[0], s[2] + 1)):
        for z in range(s[1], s[3] + 1):
            p(x, P.WALK, z, PLANK)
            for y in range(63, 63 + k): p(x, y, z, "spruce_planks" if z == s[1] else WALL)
            p(x, 63 + k, z, "spruce_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]")
            for y in range(64 + k, P.TOP + 1): p(x, y, z, AIR)
    # ---------------------------------------------------------------- the gallery: a thin rail, open before the portrait, posts under it, the niche
    for z in range(P.GAL[1], P.GAL[3] + 1):
        if z < s[1] and z not in (-152, -151, -150): p(P.GAL[0], 67, z, "spruce_fence" if z == P.LAMPS[1][2] else "spruce_trapdoor[facing=east,half=bottom,open=true,powered=false,waterlogged=false]")      # thin: two may pass; the lamp stands on a post
    for z in (P.GAL[1], -153, -148):
        for y in (63, 64, 65): p(P.GAL[0], y, z, "stripped_spruce_log[axis=y]")
    nx = P.NICHE[0]
    for y in (67, 68, 69): p(nx, y, P.NICHE[1], AIR); p(nx + 1, y, P.NICHE[1], "dark_oak_planks")
    p(nx, 66, P.NICHE[1], "dark_oak_planks"); p(nx, 70, P.NICHE[1], "stripped_spruce_log[axis=z]")
    for z in (P.NICHE[1] - 1, P.NICHE[1] + 1):
        for y in (67, 68, 69): p(nx, y, z, "stripped_spruce_log[axis=y]")
    p(*P.CHEST, 'chest[facing=west,type=single,waterlogged=false]{LootTable:"last_ember:vault/r2_tide"}'); p(*P.LOCK, "stripped_dark_oak_wood[axis=y]")
    # ---------------------------------------------------------------- the table, the fire on its stones, the lamps
    x, y, z = P.TABLE; p(x, y, z, "spruce_slab[type=top,waterlogged=false]"); p(x, y, z + 1, "spruce_slab[type=top,waterlogged=false]"); p(x, y, z - 1, "spruce_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]")
    fx, fy, fz = P.FIRE
    for i in (-1, 0, 1): p(fx + i, 62, fz, "cobblestone"); p(fx + i, 62, fz + 1, "cobblestone")
    p(fx, fy, fz, "campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]")
    for q in ((fx - 1, fy, fz), (fx + 1, fy, fz)): p(*q, slab("cobblestone"))
    (ax, ay, az), (cx, cy, cz) = P.LAMPS
    for y in (63, 64): p(ax, y, az, "spruce_fence")
    p(ax, ay, az, "lantern[hanging=false,waterlogged=false]"); p(cx, cy, cz, "lantern[hanging=false,waterlogged=false]")
    # ---------------------------------------------------------------- what the band keeps here: boxes on the low floor and in the recesses, nets, kelp
    crates(b, [(-1224, 61, -148, 0), (-1224, 62, -148, 4), (-1224, 61, -147, 1), (-1223, 61, -147, 5), (-1215, 61, -154, 1), (-1216, 61, -154, 3), (-1215, 61, -153, 0), (-1215, 62, -154, 2), (-1220, 61, -151, 4), (-1219, 61, -147, 3)])
    free = [(x, z) for x in range(H[0], H[2] + 1) for z in (H[1], H[1] + 1, H[3] - 1, H[3]) if P.ceiling(x, z) and not P.walkway(x, z) and not inn(s, x, z) and abs(x - fx) > 2]
    for x, z in free:
        r = hsh(x, 3, z, 4956)
        if r < 0.30: p(x, 63, z, ("dried_kelp_block", "hay_block[axis=x]", "spruce_planks")[int(r * 10)])
        elif r < 0.42: p(x, 64 if P.ceiling(x, z) > 64 else 63, z, WEB)
    for x, z in ((-1210, -157), (-1210, -156), (-1210, -147)): p(x, 63, z, ("spruce_planks", "dried_kelp_block", "stripped_spruce_wood[axis=x]")[(x + z) % 3])
    for z in (-153, -152): p(-1210, 63, z, "cyan_carpet" if z % 2 else "light_gray_carpet")
    # mooring posts at the basin, both sides
    for x in (-1233, -1228):
        for z in (P.NORTH[1], P.SOUTH[0]): p(x, 63, z, "stripped_spruce_log[axis=y]")
    # ---------------------------------------------------------------- the channel and its mouth: a lip of rock over it, pale moss before it
    c = P.CHAN
    for x in range(c[0] - 1, c[2] + 1):
        for z in range(c[1], c[3] + 1):
            if x >= c[0]:
                p(x, P.BED, z, BED)
                for y in range(P.BED + 1, P.SEA + 1): p(x, y, z, WATER)
                p(x, 63, z, AIR); p(x, P.VAULT, z, WALL)
    for x1, z1, x2, z2 in P.SLITS:                                   # the same dark mouth under the side ledges: nothing in it, no air, no light
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                p(x, P.BED, z, BED)
                for y in range(P.BED + 1, P.SEA + 1): p(x, y, z, WATER)
    # three ledges of the cliff's own rock right over the sea, pale moss under each: the middle one hides the mouth, the others hide blind niches
    for zc, w, hi in ((-150, 6, 3.2), (-163, 4, 2.6), (-138, 3, 3.0)):
        for x in (c[0] - 1, c[0] - 2):
            k = c[0] - x
            for z in range(zc - w + k, zc + w + 2 - k):
                if (z, x) == (zc - w + k, c[0] - 2): continue
                top = 64 + max(0, int((hi - 1.4 * k) * (0.5 + 1.1 * vnoise3(x, 1, z, 3.0, 4957)) - abs(z - zc) * 0.22)); low = gh(x, z)
                for y in range(P.VAULT, top + 1):
                    if y > low: p(x, y, z, WALL)
                if low >= 63: continue
                if k == 1 and not c[1] <= z <= c[3] and hsh(x, 2, z, 4958) < 0.45: p(x, 63, z, WALL)
                elif c[1] - 1 <= z <= c[3] + 1 or hsh(x, 5, z, 4959) < 0.7: p(x, 63, z, "pale_hanging_moss[tip=true]")
    # ---------------------------------------------------------------- the stone hook on the edge, its relief to the sea; the hook goes through the slab
    hx, hz = P.HOOK; g = P.rays()[0]; hook = []
    for k in range(5):
        z = hz - 2 + k
        for x in (hx, hx + 1, hx + 2):
            for y in range(gh(x, z) + 1, g + 2): p(x, y, z, CRAG)
        for y in range(g + 1, g + 8):
            if y == g + 7 and k in (0, 4): continue
            p(hx + 1, y, z, CRAG if y in (g + 1, g + 7) or k in (0, 4) and y < g + 3 else "calcite")
    for r in range(5):
        for k in range(3):
            if HOOK[r][k] == "X":
                for x in (hx, hx + 1, hx + 2): p(x, g + 6 - r, hz - 1 + k, "polished_blackstone")
                hook.append([hx, g + 6 - r, hz - 1 + k])
    for x in (hx, hx + 1, hx + 2):
        for z in range(hz - 2, hz + 3):
            for y in range(gh(x, z) + 1, gh(x, z) + 4):
                if (x, y, z) not in b.v and nm(S.get(x, y, z)) not in ("air", "cave_air"): p(x, y, z, AIR)
    for z in range(hz - 2, hz + 3):                                  # what the slab stands on: the ground under it made whole to the edge
        if nm(S.get(hx, gh(hx, z), z)) == "grass_block": p(hx, gh(hx, z), z, "dirt")
    for q, v in list(b.v.items()):
        if nm(v) == "grass_block" and solid_over(b.now(q[0], q[1] + 1, q[2])): b.v[q] = "minecraft:dirt"
    for x in (hx, hx + 1, hx + 2):
        for z in range(hz - 2, hz + 3):
            y = gh(x, z)
            if nm(b.now(x, y, z)) == "grass_block" and solid_over(b.now(x, y + 1, z)): p(x, y, z, "dirt")
    connect.connect(b)
    out = [q for q in b.v if not S.inside(*q)]
    if out: raise SystemExit("out of the box: %d %s" % (len(out), out[:5]))
    low = [P.LOW[0], 61, P.LOW[1], P.LOW[2], 62, P.LOW[3]]
    wake = [[P.BRIDGE[0], 60, H[1], H[2], P.TOP, H[3]], [H[0], 62, H[1], P.BRIDGE[0] - 1, P.TOP, P.NORTH[1]], [H[0], 62, P.SOUTH[0], P.BRIDGE[0] - 1, P.TOP, H[3]]]
    meta = dict(hall=[H[0], 58, H[1], H[2], P.TOP, H[3]], lair=[P.CHAN[0] - 1, 58, H[1], H[2] + 1, P.TOP, H[3]], wake=wake, low=low, gate=G, steps=steps, chest=P.CHEST, lock=[*P.LOCK, "minecraft:stripped_dark_oak_wood"], frame=P.FRAME, note=[x + 0.0 for x in P.NOTE], table=P.TABLE, fire=P.FIRE, lamps=P.LAMPS,
                widow=P.WIDOW, hat=P.HAT, men=[dict(kind=k, x=x, y=y, z=z, yaw=yaw) for k, x, y, z, yaw in P.MEN], boats=P.BOATS, hook=hook, zone=P.ZONE, chan=P.CHAN, basin=P.BASIN, mid=[-1219.5, 63, -144.5], gallery=[-1209.5, 67, -148.5], pier=[-1230.5, 63, -155.5])
    return b, meta


def main():
    P.checks(); b, meta = build(); b.write_placements(os.path.join(P.OUT, "tide.txt")); json.dump(meta, open(os.path.join(P.OUT, "tide.json"), "w", encoding="utf-8"), ensure_ascii=False); print("tide: %d blocks" % len(b.v))
    if "--blocks" in sys.argv: return
    import tide_dp; tide_dp.run(meta)


if __name__ == "__main__": main()
