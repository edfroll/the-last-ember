#!/usr/bin/env python3
"""T-048: the blocks of the Secret Tunnel (Р2): the way with its channel, the collapse over the underground river, the niche and the way back, the
two portals, the dry bed. Run by tools/build/tunnel_step.sh.

  python3 tools/build/tunnel_build.py     -> server/build/r2/tunnel.txt (tools/blockwriter.sh apply), tunnel.json (the points: datapack, tests,
                                             bot, shots), then tunnel_dp.run
Only blocks are written, every decision is made from <box>_before.npz and ground.npz: a repeat writes the same."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tunnel_plan as P
from tunnel_plan import AIR, WATER, ax, feet, feet2, top, gh, kd
from castle_build import PatchMix, vnoise3
from chalice_build import W, join
from lib import h as hsh, stairs, slab
BRICK = PatchMix({"stone_bricks": 58, "mossy_stone_bricks": 42}, 4811)
WALL = PatchMix({"stone_bricks": 55, "mossy_stone_bricks": 37, "stone": 8}, 4811)
ROCK = PatchMix({"stone": 55, "andesite": 25, "tuff": 20}, 4812)
WET = PatchMix({"stone": 34, "tuff": 24, "mossy_cobblestone": 22, "andesite": 20}, 4813)
RUBBLE = PatchMix({"cobblestone": 45, "mossy_cobblestone": 40, "andesite": 15}, 4814, 2.2)
RIVERBED = PatchMix({"gravel": 45, "stone": 25, "clay": 30}, 4815)
DRY = PatchMix({"gravel": 42, "packed_mud": 24, "coarse_dirt": 18, "clay": 16}, 4816, 2.6)
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
WL = "minecraft:%s[type=bottom,waterlogged=true]"


class Both:
    """the first scans of the two boxes as one"""
    def __init__(self): self.b = [P.Before(k, bx) for k, bx in P.BOXES.items()]
    def inside(self, x, y, z): return any(b.inside(x, y, z) for b in self.b)
    def get(self, x, y, z): return next((b.get(x, y, z) for b in self.b if b.inside(x, y, z)), None)


def way(b, meta):
    H = P.tunnel_air(); G = P.deep_air(); hollow = H | set(G)
    for q in H: b.p(*q, AIR)
    for q, s in G.items(): b.p(*q, WATER if s == "water" else AIR)
    # the floor and the channel
    for z in range(P.ZN, P.ZS + 1):
        f = feet2(z); y = f // 2
        for x in range(ax(z) - 2, ax(z) + 3):
            ch = x == P.channel(z) or (x == P.channel(z) - 1 and z - 1 in P.SHIFT) or (x == P.channel(z) - 1 and z in P.SHIFT)      # at a shift both cells
            if (x, y - 1, z) in G and not ch: continue                         # the hole
            if f % 2: b.p(x, y, z, "minecraft:smooth_stone_slab[type=bottom,waterlogged=false]" if ch else slab("mossy_stone_brick_slab" if "mossy" in BRICK.at(x, y, z) else "stone_brick_slab"))
            b.p(x, y - 1, z, "minecraft:smooth_stone" if ch and not f % 2 else BRICK)
    # the lining
    for x, y, z in hollow:
        for i, j, k in N6:
            q = (x + i, y + j, z + k)
            if q in hollow or q in b.v: continue
            if q[2] < 25 or q == (P.SIDE[0], 73, 138) or q == (P.SIDE[0], 74, 138): continue
            b.p(*q, (WET if q[1] > P.BED else RIVERBED) if (x, y, z) in G else WALL)
    # the arch of the vault: steps turned over in its upper corners
    for z in range(P.ZN, P.ZS + 1):
        for x, f in ((ax(z) - 2, "west"), (ax(z) + 2, "east")):
            if (x, top(z), z) in H: b.p(x, top(z), z, stairs("mossy_stone_brick_stairs" if vnoise3(x, 7, z, 3.5, 4817) > 0.55 else "stone_brick_stairs", f, "top"))
    # the marks in the walls: a chiseled brick in a frame of calcite
    marks = []
    for i, (z, s) in enumerate(P.SIGNS): marks.append((z, s))
    for z, s in marks + [(124, "e"), (102, "e"), (60, "e"), (44, "w")]:
        x = ax(z) - 3 if s == "w" else ax(z) + 3; y = math.ceil(feet(z)) + 1
        if len({feet2(z + d) for d in (-1, 0, 1)} | {ax(z)}) and all((x, y, z + d) not in hollow for d in (-1, 0, 1)):
            for d in (-1, 0, 1):
                for e in (-1, 0, 1):
                    if (x, y + e, z + d) not in hollow: b.p(x, y + e, z + d, "minecraft:chiseled_stone_bricks" if not d and not e else "minecraft:calcite")
    meta["signs"] = [dict(n=i + 1, z=z, wall=s, at=[ax(z) - 2 + 0.06 if s == "w" else ax(z) + 3 - 0.06, math.ceil(feet(z)) + 1.05, z + 0.5], stand=[ax(z) - 1 if s == "w" else ax(z) + 1, feet(z), z], yaw=-90.0 if s == "w" else 90.0) for i, (z, s) in enumerate(P.SIGNS)]
    # under the hole: what fell down; the steps out of the water; drops from the roof of the river
    for x in range(P.RX[0], P.RX[1] + 1):
        for z in range(P.HOLE[1], P.HOLE[0] + 1):
            if hsh(x, 1, z, 4818) < 0.30: b.p(x, P.BED + 1, z, "minecraft:stone_brick_slab[type=bottom,waterlogged=true]" if hsh(x, 2, z, 4818) < 0.5 else "minecraft:mossy_stone_brick_slab[type=bottom,waterlogged=true]")
    x0 = P.RIVER[0]
    for z in range(P.RIVER[2], P.RIVER[3] + 1):
        b.p(x0 + 3, 73, z, WL % "cobblestone_slab"); b.p(x0 + 2, 73, z, "minecraft:mossy_cobblestone"); b.p(x0 + 1, 73, z, "minecraft:cobblestone"); b.p(x0 + 1, 74, z, WL % "mossy_cobblestone_slab"); b.p(x0, 73, z, "minecraft:stone"); b.p(x0, 74, z, "minecraft:mossy_cobblestone")
    for x, z in ((-911, 82), (-914, 84), (-912, 81), (-916, 83)): b.p(x, 78, z, "minecraft:dripstone_block"); b.p(x, 77, z, "minecraft:pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]")
    x1, x2, z1, z2 = P.BACK_E; f = 75
    for x in range(x1, x2 + 1):
        if x in P.BACK_STEPS:
            for z in range(z1, z2 + 1): b.p(x, f, z, stairs("mossy_cobblestone_stairs" if hsh(x, 3, z, 4819) < 0.5 else "cobblestone_stairs", "east")); b.p(x, f - 1, z, WET)
            f += 1
    x, y, z = P.BARREL; b.p(x, y, z, 'minecraft:barrel[facing=east,open=false]{LootTable:"last_ember:chests/r2/common"}'); meta["barrel"] = [x, y, z]
    b.p(x, y, z + 2, "minecraft:decorated_pot[cracked=false,facing=east,waterlogged=false]")
    return H, G, hollow


def cavities(b, hollow, meta):
    """air, water and lava of the first scan within 4 of the hollow, under the skin of the mountain: stone"""
    n = 0; seen = set()
    for x, y, z in hollow:
        if not 30 <= z <= 130: continue
        for i in range(-4, 5):
            for j in range(-4, 5):
                for k in range(-4, 5):
                    q = (x + i, y + j, z + k)
                    if q in seen or q in hollow: continue
                    seen.add(q); s = b.S.get(*q)
                    if q not in b.v and s and s.split("[")[0][10:] in ("air", "cave_air", "water", "lava") and q[1] < gh(q[0], q[2]) - 2: b.p(*q, ROCK); n += 1
    meta["cavities"] = n


def portal(b, meta):
    x1, x2, z1, z2 = P.ARCH; F = 73
    # the hollow in the scree west of it
    X1, Z1, X2, Z2 = P.YARD
    for x in range(X1 - 3, X2 + 1):
        for z in range(Z1, Z2 + 1):
            d = max(0, X1 - x); f = 72 + d + (d > 0 and hsh(x, 1, z, 4820) < 0.4); g = gh(x, z)
            if f >= g and d: continue
            for y in range(f + 1, max(g, 75) + 3):
                if b.now(x, y, z) != AIR: b.p(x, y, z, AIR)
            b.p(x, f, z, DRY if not d else RUBBLE)
            if f > g:
                for y in range(g, f): b.p(x, y, z, "minecraft:stone")
    for x in range(X1 - 3, X2 + 1):
        d = max(0, X1 - x)
        for y in range(73 + d, gh(x, Z1 - 1) + 1): b.p(x, y, Z1 - 1, RUBBLE if y < gh(x, Z1 - 1) else b.now(x, y, Z1 - 1))
    for x, z in ((X2 + 1, Z2), (X2 + 1, Z2 + 1), (X2, Z2 + 1)):                 # level with the pad of the bonfire: no step up out of the hollow
        for y in range(73, gh(x, z) + 3): b.p(x, y, z, AIR)
        b.p(x, 72, z, DRY)
    # the body of the arch: the roof over the last cells of the way, the two piers, the crown
    for z in range(134, z2 + 1):
        for x in range(x1, x2 + 1):
            for y in range(76, 79 if z >= z1 else 78):
                if b.now(x, y, z) == AIR and (x, y, z) not in P.tunnel_air(): b.p(x, y, z, BRICK)
    for z in (z1, z2):
        for x in range(x1, x2 + 1):
            for y in range(71, 79):
                pier = x in (x1, x2)
                if pier or y >= 77 or y == 72: b.p(x, y, z, BRICK)
                elif y > 72: b.p(x, y, z, AIR)
        b.p(x1 + 1, 76, z, stairs("stone_brick_stairs", "west", "top")); b.p(x2 - 1, 76, z, stairs("mossy_stone_brick_stairs", "east", "top"))
    for x in range(x1, x2 + 1): b.p(x, 78, z2, stairs("mossy_stone_brick_stairs" if hsh(x, 1, 1, 4821) < 0.5 else "stone_brick_stairs", "north")); b.p(x, 79, z1, slab("mossy_stone_brick_slab") if hsh(x, 2, 1, 4821) < 0.7 else AIR)
    b.p(-905, 77, z2, "minecraft:chiseled_stone_bricks")
    for x in (x1, x2): b.p(x, 76, z2, "minecraft:chiseled_stone_bricks")
    # fallen in: rubble in the opening, two dark gaps under the crown; the mouth of the channel stays open, one block high
    ch = P.channel(z1)
    for z in range(z1, z2 + 3):
        for x in range(x1 + 1 - (z > z2), x2 + (z > z2)):
            t = {z1: 4, z2: 3, z2 + 1: 2, z2 + 2: 1}[z] + (hsh(x, 3, z, 4822) < 0.45) - (hsh(x, 4, z, 4822) < 0.25)
            if z >= z2 + 2 and x <= -907: continue
            for y in range(73, 73 + t):
                if x == ch and y == 73 or (z <= z2 and y > 75 and x in (x1 + 1, x2 - 1)): continue
                if x == ch and z > z2: continue
                if z <= z2 and (z, y) == (z1, 76) and x in (-905, -906): continue
                b.p(x, y, z, "minecraft:gravel" if y == 72 + t and hsh(x, 5, z, 4822) < 0.4 and x != ch else RUBBLE)
        b.p(ch, 72, z, "minecraft:smooth_stone" if z <= z2 + 1 else "minecraft:cobblestone"); b.p(ch, 73, z, AIR)
    # the way in: 1 x 2 in the western wall, roots over it, vines beside it
    x, y, z = P.SIDE
    for yy in (73, 74): b.p(x, yy, z, AIR)
    b.p(x, 72, z, BRICK); b.p(x, 75, z, BRICK)
    for zz in (137, 139):
        for yy in (73, 74, 75): b.p(x, yy, zz, BRICK); b.p(x - 1, yy, zz, "minecraft:vine[east=true,north=false,south=false,up=false,west=false]")
    b.p(x - 1, 75, z, stairs("mossy_cobblestone_stairs", "east", "top")); b.p(x - 1, 74, z, "minecraft:hanging_roots[waterlogged=false]")
    b.p(x - 1, 76, z, "minecraft:moss_carpet")
    for q in ((x, 75, 140), (x, 74, 140)): b.p(*q, BRICK)
    b.p(-910, 73, 140, slab("mossy_cobblestone_slab")); b.p(-912, 73, 137, "minecraft:mossy_cobblestone"); b.p(-911, 73, 137, slab("cobblestone_slab"))
    meta["portal"] = {"outside": [-910, 73, 138], "side": [x, 73, z], "inside": [-906, 73, 138], "arch": [-905, 75, 141]}


def north(b, meta):
    e1, e2 = P.EXIT
    for x in (e1, e2): b.p(x, 84, 25, slab("stone_brick_slab")); b.p(x, 83, 25, BRICK); b.p(x, 83, 26, BRICK)
    for x, f in ((e1 - 1, "west"), (e2 + 1, "east")):
        for y in range(84, 89): b.p(x, y, 25, "minecraft:chiseled_stone_bricks" if y == 86 else BRICK)
        for y in range(84, 88): b.p(x, y, 26, BRICK)
    for x in (e1, e2):
        b.p(x, 88, 25, BRICK); b.p(x, 87, 26, BRICK); b.p(x, 87, 25, stairs("stone_brick_stairs", "west" if x == e1 else "east", "top"))
    for x in range(e1 - 2, e2 + 3):                                            # the cornice
        if b.now(x, 88, 24) == AIR: b.p(x, 88, 24, stairs("mossy_stone_brick_stairs" if hsh(x, 1, 24, 4823) < 0.5 else "stone_brick_stairs", "south", "top"))
        if b.now(x, 89, 24) == AIR: b.p(x, 89, 24, slab("mossy_cobblestone_slab"))
    for x in (e1 - 1, e2 + 1): b.p(x, 87, 24, "minecraft:vine[east=false,north=false,south=true,up=false,west=false]"); b.p(x, 86, 24, "minecraft:vine[east=false,north=false,south=true,up=false,west=false]")
    for x in (e1 - 1, e1, e2):                                                 # half a step off the low mound before the exit, on the way to the shortcut door
        if gh(x, 17) == 84 and gh(x, 16) == 83: b.p(x, 84, 16, slab("mossy_cobblestone_slab"))
    meta["exit"] = {"inside": [e1, 84, 28], "out": [e1, 85, 23]}


def dry_bed(b, meta):
    q = P.bed(); inn = lambda x, z: P.YARD[0] <= x <= P.YARD[2] + 1 and z <= P.YARD[3] or (P.ARCH[0] <= x <= P.ARCH[1] and z <= 142)
    for (x, z), d in q.items():
        if inn(x, z): continue
        g = gh(x, z)
        for y in range(g - d + 1, g + 3):
            if b.now(x, y, z) != AIR: b.p(x, y, z, AIR)
        b.p(x, g - d, z, DRY); b.p(x, g - d - 1, z, "minecraft:stone" if "air" in b.now(x, g - d - 1, z) else b.now(x, g - d - 1, z))
    n = 0
    for (x, z) in q:
        for i, j in N4:
            c = (x + i, z + j)
            if c in q or inn(*c) or c[0] > -913 and c[1] < 147 or kd(*c) or P.road(*c) or not b.S.inside(c[0], 73, c[1]): continue
            if hsh(c[0], 1, c[1], 4824) < 0.16 and b.now(c[0], gh(*c) + 1, c[1]).split("[")[0][10:] in ("air", "short_grass"): b.p(c[0], gh(*c) + 1, c[1], slab("mossy_cobblestone_slab") if n % 2 else "minecraft:mossy_cobblestone"); n += 1
    ex, ez = P.BED_LINE[-1]                                                    # it is lost under stones
    for x in range(ex - 4, ex + 5):
        for z in range(ez - 3, ez + 5):
            d = math.hypot((x - ex) / 1.4, z - ez - 0.5); g = gh(x, z); base = g - q.get((x, z), 0)
            if d < 2.6 and hsh(x, 6, z, 4824) < 0.95 - d * 0.22:
                for y in range(base + 1, g + 1 + (d < 1.7) + (d < 0.9)): b.p(x, y, z, RUBBLE)
    meta["bed"] = [list(c) for c in sorted(q)]


def build():
    S = Both(); b = W(S, "tunnel"); meta = {"way": [[P.channel(z), z, feet(z)] for z in range(P.ZS, P.ZN - 1, -1)]}
    H, G, hollow = way(b, meta); cavities(b, hollow, meta); portal(b, meta); north(b, meta); dry_bed(b, meta)
    join(b)
    meta["water"] = sorted(list(q) for q, s in b.v.items() if s == WATER or "waterlogged=true" in s)
    meta["spiders"] = [[x + 0.5, feet(z), z + 0.5] for x, z in P.SPIDERS]
    meta["zones"] = [("tunnel_1", [-911, 70, 70, -899, 85, 140], "", "the Secret Tunnel: the way"), ("tunnel_2", [-912, 76, 23, -900, 90, 69], "", "the Secret Tunnel: the way, the northern exit"), ("tunnel_river", [-925, 70, 78, -905, 82, 93], "", "the Secret Tunnel: the river, the niche")]
    meta["hole"] = [P.RX[0], P.BED + 1, P.HOLE[1], P.RX[1], P.F79 - 1, P.HOLE[0]]; meta["river"] = [P.RIVER[0], P.BED + 1, P.RIVER[2], P.RIVER[1], P.WAT, P.RIVER[3]]; meta["niche"] = [-921, 75, 83]; meta["back"] = [-909, 79, 91]
    meta["door"] = list(P.DOOR)
    for q in list(b.v):
        if not S.inside(*q): raise SystemExit("out of the box: %s" % (q,))
        if P.DOOR_KEEP[0] <= q[0] <= P.DOOR_KEEP[2] and P.DOOR_KEEP[1] <= q[2] <= P.DOOR_KEEP[3] or P.PAD[0] <= q[0] <= P.PAD[2] and P.PAD[1] <= q[2] <= P.PAD[3]: raise SystemExit("on the door or the pad: %s" % (q,))
    return b, meta


def main():
    P.checks(); b, meta = build(); b.write_placements(os.path.join(P.OUT, "tunnel.txt")); json.dump(meta, open(os.path.join(P.OUT, "tunnel.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(b); print("tunnel: %d blocks, %d cells of caves filled" % (len(b.v), meta["cavities"]))
    if "--blocks" in sys.argv: return
    import tunnel_dp; tunnel_dp.run(meta)


if __name__ == "__main__": main()
