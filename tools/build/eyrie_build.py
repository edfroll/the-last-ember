#!/usr/bin/env python3
"""T-044: the blocks of the Eagle's Eyrie (Р2): the bridge, the fortress on the pillar, its tower, cages and perches, the spiral stair, the
grotto of the spring, the hut and the old stair of the chasm; the mine is tools/build/eyrie_mine.py. Run by tools/build/eyrie_step.sh.

  python3 tools/build/eyrie_build.py      -> server/build/r2/eyrie.txt (tools/blockwriter.sh apply), eyrie.json (the points: datapack, tests, bot,
                                             shots), then eyrie_dp.run (function/eyrie/gen/*, dialogs, zones, the trader, the source of the key)
Only blocks are written, every decision is made from <box>_before.npz and ground.npz: a repeat writes the same."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import connect, eyrie_mine
from castle_build import PatchMix
import eyrie_plan as P
from eyrie_plan import AIR, BX, F, TOP, gh, gk
from lib import B, Mix, h as hsh, stairs, slab, lantern, log
FORT = Mix({"stone_bricks": 35, "cobblestone": 25, "mossy_stone_bricks": 15, "andesite": 15, "cracked_stone_bricks": 10}, salt=4401)
ROCK = Mix({"stone": 35, "andesite": 25, "tuff": 20, "calcite": 10}, salt=4402)
PAVE = Mix({"stone_bricks": 40, "cobblestone": 25, "andesite": 25, "cracked_stone_bricks": 10}, salt=4403)
BRIDGE = Mix({"stone_bricks": 75, "cracked_stone_bricks": 15, "mossy_stone_bricks": 10}, salt=4404)
OLD = Mix({"cobblestone": 40, "mossy_cobblestone": 25, "stone": 20, "andesite": 15}, salt=4405)
CAVE = PatchMix({"calcite": 45, "dripstone_block": 30, "stone": 15, "tuff": 10}, salt=4406)
PLANK = "minecraft:spruce_planks"; LOG = "minecraft:stripped_spruce_log[axis=%s]"
OPP = {"north": "south", "south": "north", "west": "east", "east": "west"}


def step(b, x, y, z, face, block="stone_brick_stairs", under=FORT):
    """a step with its feet at y + 1, solid below"""
    b.set(x, y, z, stairs(block, face)); b.set(x, y - 1, z, under)


def bridge(b, meta):
    for z in range(P.BZ1, P.BZ2 + 1):
        t = abs(z + 453.5) / 14; d = 1 + round(7 * t ** 2.2)
        for y in range(TOP - d + 1, TOP + 1): b.set(BX, y, z, BRIDGE)
        for y in range(F, F + 4): b.set(BX, y, z, AIR)
    b.set(BX, TOP, P.BMID, slab("stone_brick_slab"))
    meta["bridge"] = {"x": BX, "z1": P.BZ1, "z2": P.BZ2, "mid": P.BMID, "feet": F}


def yard(b, meta):
    x1, z1, x2, z2 = P.PX1, P.PZ1, P.PX2, P.PZ2
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            b.set(x, TOP, z, PAVE)
            for y in range(F, F + 9): b.set(x, y, z, AIR)
            edge = min(x - x1, x2 - x, z - z1, z2 - z)
            if edge == 0:
                broken = hsh(x // 3, 1, z // 3, 91) < 0.18
                for y in range(F, F + (5 if broken else 6)): b.set(x, y, z, FORT)
                if not broken and (x + z) % 2 == 0: b.set(x, F + 6, z, FORT)
    # the gate: a house 7 x 3 over a passage one block wide, in line with the wall (nothing stands out over the bridge)
    for x in range(BX - 3, BX + 4):
        for z in range(z2 - 2, z2 + 1):
            for y in range(F, F + 9): b.set(x, y, z, FORT)
            if (x + z) % 2 == 0 and (x in (BX - 3, BX + 3) or z in (z2 - 2, z2)): b.set(x, F + 9, z, FORT)
    for z in range(z2 - 2, z2 + 1):
        for y in range(F, F + 3): b.set(BX, y, z, AIR)
    b.set(BX, F + 3, z2 - 1, lantern(True))
    for x in (BX - 2, BX + 2): b.set(x, F + 4, z2, AIR); b.set(x, F + 5, z2, AIR)
    for x, z in ((-1000, -474), (-1013, -481), (-1006, -488)):              # lanterns of the yard on posts
        b.set(x, F, z, "minecraft:cobblestone_wall"); b.set(x, F + 1, z, "minecraft:spruce_fence"); b.set(x, F + 2, z, lantern())
    # the corbels under the edge of the wall (west, north, east; the south side over the bridge is bare)
    for z in range(z1, z2 - 2):
        for x, s in ((x1 - 1, "east"), (x2 + 1, "west")):
            if z % 3 == 0 and not (P.TW[1] - 1 <= z <= P.TW[3] + 1 and x < BX): b.set(x, TOP, z, stairs("stone_brick_stairs", s, "top")); b.set(x, F, z, "minecraft:stone_brick_wall")
    for x in range(x1, x2 + 1):
        if x % 3 == 0 and not any(s == "n" and abs(c - x) <= 2 for s, c in P.PERCH): b.set(x, TOP, z1 - 1, stairs("stone_brick_stairs", "south", "top")); b.set(x, F, z1 - 1, "minecraft:stone_brick_wall")


def tower(b, meta):
    x1, z1, x2, z2 = P.TW; f = F
    for d in range(1, x1 * -1 + P.PX1 + 1):                        # its western part hangs over the chasm on struts of the pillar
        x = P.PX1 - d
        for z in range(z1, z2 + 1):
            for y in range(TOP - 3 + d - 1, TOP + 1): b.set(x, y, z, FORT)
            if (z - z1) % 4 == 0:
                for y in range(TOP - 12 + 3 * d, TOP + 1): b.set(x, y, z, ROCK if y < TOP - 6 else FORT)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            b.set(x, TOP, z, PAVE); wall = x in (x1, x2) or z in (z1, z2)
            for y in range(f, P.DECK + 3): b.set(x, y, z, FORT if wall and y <= P.DECK - 1 else AIR)
            if wall: b.set(x, P.DECK, z, FORT); (x + z) % 2 or b.set(x, P.DECK + 1, z, FORT)
            else: b.set(x, P.DECK - 1, z, PLANK)
    # the stair along the walls: 4 flights of 5, the corners flat, 3 more to the deck
    ring = [("west", [(x, z2 - 1) for x in range(x2 - 2, x1 + 1, -1)], (x1 + 1, z2 - 1)), ("north", [(x1 + 1, z) for z in range(z2 - 2, z1 + 1, -1)], (x1 + 1, z1 + 1)),
            ("east", [(x, z1 + 1) for x in range(x1 + 2, x2 - 1)], (x2 - 1, z1 + 1)), ("south", [(x2 - 1, z) for z in range(z1 + 2, z2 - 1)], (x2 - 1, z2 - 1)), ("west", [(x, z2 - 1) for x in range(x2 - 2, x2 - 5, -1)], None)]
    y = f; way = []; st = []
    for face, cells, corner in ring:
        for x, z in cells:
            y += 1; way.append((x, z, y)); st.append((x, y - 1, z, stairs("spruce_stairs", face)))
            if y - 2 >= f: st.append((x, y - 2, z, stairs("spruce_stairs", OPP[face], "top")))
        if corner: way.append((*corner, y)); st.append((corner[0], y - 1, corner[1], PLANK))
    for x, z, y0 in way:
        for q in range(y0, y0 + 4): b.set(x, q, z, AIR)
    for q in st: b.set(*q)
    if y != P.DECK: raise SystemExit("the stair of the tower ends at %d" % y)
    for x in range(x1 + 2, x2 - 1):                                  # the sleeping floor inside the stair, level with its second corner
        for z in range(z1 + 2, z2 - 1): b.set(x, f + 9, z, PLANK)
    for x, z in [(x, z2 - 2) for x in range(x1 + 2, x2 - 1)] + [(x2 - 2, z) for z in range(z1 + 2, z2 - 2)] + [(x1 + 2, z) for z in range(z1 + 3, z2 - 2)]: b.set(x, f + 10, z, "minecraft:spruce_fence")
    for x, z in [(x, z2 - 2) for x in range(x2 - 4, x2 - 1)] + [(x2 - 2, z2 - 3), (x2 - 1, z2 - 4), (x2 - 2, z2 - 4)]: b.set(x, P.DECK, z, "minecraft:spruce_fence")      # the rail of the opening in the deck
    # the door to the yard; windows
    dz = z1 + 4
    for q in range(f, f + 3): b.set(x2, q, dz, AIR)
    b.set(x2, f + 3, dz, stairs("stone_brick_stairs", "south", "top"))
    for x, q, z in ((x1, f + 3, z1 + 4), (x1, f + 14, z1 + 4), (x1, f + 19, z1 + 3), (x1 + 4, f + 18, z2), (x1 + 4, f + 13, z2), (x2, f + 7, z1 + 3), (x2, f + 12, z1 + 5), (x1 + 3, f + 6, z1), (x1 + 5, f + 18, z1)):
        b.set(x, q, z, AIR); b.set(x, q + 1, z, AIR)
    # the hearth (north), the seat, the empty pole beside it, the shelves, his bed one floor up; the light
    hx, hz = x1 + 4, z1 + 1
    for x in (hx - 1, hx + 1): b.set(x, f, hz, "minecraft:cobblestone"); b.set(x, f + 1, hz, "minecraft:cobblestone_wall")
    b.set(hx, f, hz, "minecraft:campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]"); b.set(hx, TOP, hz, "minecraft:bricks")
    for x in (hx - 1, hx, hx + 1): b.set(x, f + 2, hz, stairs("cobblestone_stairs", "north", "top"))
    for q in range(f + 3, f + 6): b.set(hx, q, hz, "minecraft:cobblestone")
    sx, sy, sz = P.SEAT; b.set(sx, sy, sz, stairs("spruce_stairs", "west")); px, py, pz = P.POLE
    b.set(px, py, pz, "minecraft:spruce_fence"); b.set(px, py + 1, pz, "minecraft:spruce_fence")
    b.set(x2 - 1, f, z1 + 1, "minecraft:barrel[facing=up,open=false]"); b.set(x2 - 1, f, z1 + 2, "minecraft:hay_block[axis=y]"); b.set(x2 - 1, f + 1, z1 + 1, "minecraft:candle[candles=3,lit=true]")
    b.set(x2 - 2, f, z1 + 1, "minecraft:crafting_table"); b.set(x1 + 4, f + 8, z1 + 4, lantern(True)); b.set(x1 + 5, f + 8, z1 + 2, lantern(True))
    b.set(x1 + 3, f + 10, z1 + 2, "minecraft:gray_wool"); b.set(x1 + 4, f + 10, z1 + 2, "minecraft:white_wool"); b.set(x1 + 5, f + 10, z1 + 2, lantern())
    b.set(x1 + 4, f + 21, z1 + 4, lantern(True)); b.set(x1 + 1 + 2, f + 21, z1 + 3, "minecraft:iron_chain[axis=y]")
    b.set(x1 + 1, P.DECK, z1 + 1, lantern())
    for x in range(x1 + 1, x2, 2): b.set(x, P.DECK, z2, "minecraft:iron_bars")      # the gaps of the south parapet: over a solid block one doesn't see the bridge from up here
    meta["tower"] = {"box": [x1, F, z1, x2, P.DECK + 1, z2], "top": [x1 + 5.5, P.DECK, z1 + 4.5], "door": [x2 + 1.5, F, dz + 0.5], "way": way}
    meta["seat"] = {"x": sx + 0.5, "y": sy, "z": sz + 0.5, "yaw": -90.0}; meta["pole"] = [px + 0.5, py, pz + 0.5]; meta["customer"] = [sx + 2.6, F, sz + 0.5]; meta["block"] = [sx, sy, sz]


def cages(b, meta):
    """the stable of the birds along the eastern wall: three open cages, a roof on posts"""
    x1, x2 = -1001, -997
    for i, z in enumerate((-491, -487, -483)):
        for y in range(F, F + 3):
            for x in range(x1 + 1, x2 + 1): b.set(x, y, z, "minecraft:iron_bars"); b.set(x, y, z + 3, "minecraft:iron_bars")
            for q in range(z + 1, z + 3): b.set(x1 + 1, y, q, "minecraft:iron_bars")
        for y in (F, F + 1): b.set(x1 + 1, y, z + 1, AIR)                                    # the door of the cage stands open
        b.set(x2 - 1, F, z + 2, "minecraft:spruce_fence"); b.set(x2 - 1, F + 1, z + 2, "minecraft:%s_banner[rotation=4]" % ("white", "light_gray", "white")[i])
        b.set(x2, F, z + 1, "minecraft:hay_block[axis=x]"); b.set(x2 - 1, F, z + 1, "minecraft:white_carpet" if i % 2 else "minecraft:light_gray_carpet")
    for z in range(-492, -479):
        for x in range(x1, x2 + 1): b.set(x, F + 3, z, "minecraft:spruce_slab[type=%s,waterlogged=false]" % ("top" if x > x1 + 1 else "bottom"))
        if z % 4 == 0:
            for y in range(F, F + 3): b.set(x1, y, z, "minecraft:spruce_fence")
    b.set(x1, F + 2, -486, lantern(True))


def perches(b, meta):
    out = []
    for n, (side, c) in enumerate(P.PERCH):
        def at(u, w): return (c + w, P.PZ1 - u) if side == "n" else (P.PX2 + u, c + w)         # u = out of the wall, w = along it
        ax = "z" if side == "n" else "x"; back = "south" if side == "n" else "west"
        for y in range(F, F + 3): x, z = at(0, 0); b.set(x, y, z, AIR)
        for u in range(1, 5):
            for w in (-1, 0, 1):
                x, z = at(u, w); b.set(x, TOP, z, PLANK)
                for y in range(F, F + 4): b.set(x, y, z, AIR)
                if w: b.set(x, TOP - 1, z, LOG % ax)
                if (u == 4 or w) and u: b.set(x, F, z, "minecraft:spruce_fence")
        for w in (-1, 1):                                                                         # the beams run into the rock, a strut under each
            for u in range(-2, 1): x, z = at(u, w); b.set(x, TOP - 1, z, LOG % ax)
            for k in range(3): x, z = at(1 + k, w); b.set(x, TOP - 4 + k, z, LOG % "y"); b.set(x, TOP - 3 + k, z, LOG % "y" if k < 2 else LOG % ax)
        x, z = at(4, 0); b.set(x, F, z, "minecraft:spruce_fence"); b.set(x, F + 1, z, "minecraft:spruce_fence"); b.set(x, F + 2, z, "minecraft:%s_banner[rotation=%d]" % (("white", "light_gray", "white")[n], 8 if side == "n" else 12))
        x, z = at(4, 1); b.set(x, F + 1, z, "minecraft:spruce_fence")
        x, z = at(2, 0); q = at(-1, 0); out.append({"at": [x + 0.5, F, z + 0.5], "in": [q[0] + 0.5, F, q[1] + 0.5]})
    meta["perches"] = out


def spiral(b, meta):
    cx, cz = P.SP; way = []
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            w = max(abs(x - cx), abs(z - cz))
            for y in range(P.GF - 2, TOP + 1): b.set(x, y, z, ROCK if w == 4 or w <= 1 or y < P.GF else AIR)
            if w == 4:
                for y in range(F, F + 4): b.set(x, y, z, FORT)
            elif w <= 1: [b.set(x, y, z, FORT) for y in range(F, F + 4)]
            b.set(x, F + 4, z, "minecraft:spruce_slab[type=bottom,waterlogged=false]" if w == 4 else PLANK)
    S = [("west", [((cx - k + 1 - 0, cz + 2), (cx - k + 1, cz + 3)) for k in range(3)], [(cx - 3, cz + 2), (cx - 2, cz + 2), (cx - 3, cz + 3), (cx - 2, cz + 3)]),
         ("north", [((cx - 3, cz + 1 - k), (cx - 2, cz + 1 - k)) for k in range(3)], [(cx - 3, cz - 2), (cx - 2, cz - 2), (cx - 3, cz - 3), (cx - 2, cz - 3)]),
         ("east", [((cx - 1 + k, cz - 3), (cx - 1 + k, cz - 2)) for k in range(3)], [(cx + 2, cz - 2), (cx + 3, cz - 2), (cx + 2, cz - 3), (cx + 3, cz - 3)]),
         ("south", [((cx + 2, cz - 1 + k), (cx + 3, cz - 1 + k)) for k in range(3)], [(cx + 2, cz + 2), (cx + 3, cz + 2), (cx + 2, cz + 3), (cx + 3, cz + 3)])]
    f = F
    for x in (cx + 2, cx + 3):                                        # the landing at the door, two corners and the side between them
        for z in range(cz - 3, cz + 4): b.set(x, f - 1, z, PAVE)
    for k in range(14):
        face, cells, corner = S[k % 4]
        for c in cells:                                               # going down in the direction `face`: the step rises to the other side
            for x, z in c: b.set(x, f - 1, z, stairs("stone_brick_stairs", OPP[face])); b.set(x, f - 2, z, stairs("stone_brick_stairs", face, "top"))
            way.append((*c[0], f)); f -= 1
        for x, z in corner: b.set(x, f - 1, z, PAVE)
        if k % 4 == 1: b.set(cx - 4, f + 1, cz - 3, lantern())       # a light in a niche, once a turn
        way.append((*corner[1], f))
    if f != P.GF: raise SystemExit("the spiral ends at %d" % f)
    for y in range(F, F + 3): b.set(cx + 4, y, cz, AIR)
    b.set(cx + 2, F + 3, cz, lantern(True))
    # the way out at the bottom: from the north-western corner north, then east into the grotto
    zq = cz - 7
    for z in range(zq, cz - 3):
        for x in (cx - 3, cx - 2): tube(b, x, z, P.GF, 3, ROCK)
    for x in range(cx - 3, P.GR[0] + 1):
        for z in (zq, zq + 1): tube(b, x, z, P.GF, 3, ROCK)
    meta["spiral"] = {"door": [cx + 5.5, F, cz + 0.5], "way": way, "bottom": [cx - 1.5, P.GF, cz - 2.5]}


def tube(b, x, z, f, n, floor):
    b.set(x, f - 1, z, floor)
    for y in range(f, f + n): b.set(x, y, z, AIR)


def grotto(b, meta):
    x1, z1, x2, z2 = P.GR; cx, cz = (x1 + x2) / 2, (z1 + z2) / 2; m1, m2, y1, y2 = P.MOUTH; bx, by, bz = P.BOWL
    room = set()
    for x in range(x1, P.PX2 + 1):
        for z in range(z1, z2 + 1):
            e = max(0, 1 - (abs((x - cx) / 8.6) ** 2.6 + abs((z - cz) / 7.4) ** 2.6)); hh = round(10 * e ** 0.42 + 0.8 * hsh(x // 2, 5, z // 2, 95)) if e > 0 else 0
            if m1 <= z <= m2 and x >= bx - 1: hh = max(hh, y2 - y1 + 1 - (z in (m1, m2)) + (0 if x > x2 - 1 else 1))       # the open side
            elif x > x2: continue
            if hh < 3: continue
            hh = min(hh, 10); b.set(x, P.GF - 1, z, CAVE.at(x, P.GF - 1, z)); b.set(x, P.GF - 2, z, ROCK)
            for y in range(P.GF, P.GF + hh): b.set(x, y, z, AIR); room.add((x, y, z))
    for (x, y, z) in list(room):                                       # the shell: calcite and dripstone, lichen here and there
        for dx, dy, dz, fc in ((1, 0, 0, "east"), (-1, 0, 0, "west"), (0, 0, 1, "south"), (0, 0, -1, "north"), (0, 1, 0, "up")):
            q = (x + dx, y + dy, z + dz)
            if q in room or q[0] > P.PX2 or b.get(*q) == AIR: continue
            b.set(*q, "minecraft:dripstone_block" if fc == "up" and hsh(*q, 96) < 0.7 else CAVE.at(*q))
            if (x, y, z) in room and b.get(x, y, z) == AIR and hsh(*q, 97) < (0.13 if fc != "up" else 0.05) and x < x2:
                b.set(x, y, z, "minecraft:glow_lichen[%s,waterlogged=false]" % ",".join("%s=%s" % (k, "true" if k == fc else "false") for k in ("down", "east", "north", "south", "up", "west")))
    def hang(x, z, n):
        t = max((y for a, y, c in room if a == x and c == z), default=None)
        if t is None: return None
        b.set(x, t + 1, z, "minecraft:dripstone_block")
        for i in range(n): b.set(x, t - i, z, "minecraft:pointed_dripstone[thickness=%s,vertical_direction=down,waterlogged=false]" % ("tip" if i == n - 1 else "frustum" if i == n - 2 else "middle" if i else "base"))
        return t - n + 1
    tip = hang(bx, bz, 4)                                             # the long stalactite over the bowl: dry above, so vanilla never fills the bowl
    for x, z in ((bx - 5, bz + 3), (bx - 7, bz - 3), (bx + 1, bz + 4), (bx - 2, bz - 5), (bx - 8, bz + 2)): hang(x, z, 1 + int(3 * hsh(x, 1, z, 98)))
    for z in (m1 + 1, m1 + 3, m2 - 2, m2 - 1): hang(P.PX2, z, 1 + (z % 2))                       # the lip of the mouth: water drips from it
    b.set(bx, by, bz, "minecraft:cauldron"); b.set(bx, by - 1, bz, "minecraft:calcite")
    meta["grotto"] = {"box": [x1, P.GF, z1, P.PX2, P.GF + 9, z2], "bowl": [bx, by, bz], "tip": [bx + 0.5, tip, bz + 0.5], "mouth": [P.PX2 + 0.5, (y1 + y2) / 2 + 0.5, (m1 + m2 + 1) / 2], "mouth_box": [m1, m2, y1, y2],
                      "stand": [[bx - 1.6, P.GF, bz + 0.5], [bx + 0.5, P.GF, bz + 2.4]], "lip": [[P.PX2 + 0.5, y2 - 0.6, z + 0.5] for z in (m1 + 2, (m1 + m2) // 2, m2 - 2)], "room": len(room),
                      "anchor": [P.PX2 + 12, 104, bz], "phantoms": [[P.PX2 + 11.5, 108.5, bz + 0.5 + d] for d in (0, -5, 5, -9, 9, 2)]}
    meta["room"] = sorted(room)


def hut(b, meta):
    x1, z1, x2, z2 = P.HUT; f = F
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            b.set(x, TOP, z, PAVE)
            for y in range(f, f + 6): b.set(x, y, z, AIR)
            if x in (x1, x2) or z in (z1, z2):
                t = round(3.4 - 2.6 * hsh(x // 2, 2, z // 2, 99) + (1 if (x, z) in ((x1, z2), (x1, z1)) else 0))
                for y in range(f, f + max(1, t)): b.set(x, y, z, OLD)
    for y in range(f, f + 4): b.set(x2, y, z1 + 2, AIR)
    b.set(x1 + 1, f, z1 + 1, "minecraft:spruce_slab[type=bottom,waterlogged=false]"); b.set(x1 + 1, f, z1 + 2, "minecraft:spruce_slab[type=bottom,waterlogged=false]")          # empty bunks
    b.set(x1 + 1, f, z1 + 3, "minecraft:hay_block[axis=x]"); b.set(x1 + 2, f, z1 + 1, "minecraft:cobweb")
    sx, sz = x2 + 1, z1 - 1
    b.set(sx, f, sz, 'minecraft:spruce_sign[rotation=9,waterlogged=false]{front_text:{messages:["Ветер толкает","того, кто идёт.","Того, кто стоит,","он не замечает."]},is_waxed:1b}'); b.set(sx, TOP, sz, "minecraft:cobblestone")
    meta["hut"] = {"box": [x1, f, z1, x2, f + 4, z2], "in": [x1 + 2.5, f, z1 + 2.5], "sign": [sx, f, sz]}


def old_stair(b, meta, S):
    fl = P.flights(); LA, LB = P.LA, P.LB; ST = "cobblestone_stairs"; way = []; air = set(); keep = set()
    def cut(x, z, f, n=4):
        for y in range(f, f + n): air.add((x, y, z))
    for x1, x2, f, lanes in fl["land"]:
        for x in range(x1, x2 + 1):
            for z in (range(LA[0], LB[1] + 1) if lanes == "AB" else LA): b.set(x, f - 1, z, OLD); cut(x, z, f); keep.add((x, f - 1, z))
        way.append(((x1 + x2) / 2 + 0.5, f, LA[0] + 1.0))
    for x, lane, f, face in fl["steps"]:
        for z in lane: b.set(x, f - 1, z, stairs(ST if hsh(x, f, z, 88) < 0.6 else "mossy_cobblestone_stairs", face)); b.set(x, f - 2, z, OLD); cut(x, z, f); keep |= {(x, f - 1, z), (x, f - 2, z)}
        way.append((x + 0.5, f, lane[0] + 1.0))
    e = fl["east"]
    for x in range(e, e + 3):                                            # the lower door in the face of the wall
        b.set(x, P.SF - 1, -439, OLD); cut(x, -439, P.SF, 3); keep.add((x, P.SF - 1, -439))
    for x, y, z in air:
        if (x, y, z) not in keep: b.set(x, y, z, AIR)
    for x, y, z in list(air):                                            # the lining where the frame left something loose
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)):
            q = (x + dx, y + dy, z + dz)
            if q in air or q in keep or q[1] > TOP - 1 or q[2] <= -440: continue
            if b.get(*q) is None and hsh(*q, 89) < 0.35: b.set(*q, OLD)
    # windows to the chasm: 1 x 2 in the face beside the front lane, the sill one block over the feet
    win = 0
    for x, lane, f, face in fl["steps"]:
        if lane is LA and (x % 3 == 0) and f + 2 < TOP - 2 and (S.get(x, f + 1, -440) in (AIR, None)):
            for y in (f + 1, f + 2): b.set(x, y, -439, AIR)
            win += 1
    for x1, x2, f, lanes in fl["land"][1:]:
        x = (x1 + x2) // 2
        if S.get(x, f + 1, -440) == AIR and f + 2 < TOP - 1:
            for y in (f + 1, f + 2): b.set(x, y, -439, AIR)
            win += 1
    # the upper end: open to the sky over the last steps, a wall round the opening, out to the east
    end = fl["end"]; op = [x for x, lane, f, _ in fl["steps"] if f + 3 >= TOP and lane is LA and x > e]
    o1 = min(op)
    for x in range(o1, end + 1):
        for z in LA:
            for y in range(TOP, F + 4):
                if (x, y, z) not in keep: b.set(x, y, z, AIR)
    for x in range(o1 - 1, end + 1):
        for z in (LA[0] - 1, LA[1] + 1): b.set(x, TOP, z, OLD); b.set(x, F, z, "minecraft:mossy_cobblestone_wall"); b.set(x, F + 1, z, AIR)
    for z in LA: b.set(o1 - 1, TOP, z, OLD); b.set(o1 - 1, F, z, "minecraft:mossy_cobblestone_wall"); b.set(o1 - 1, F + 1, z, AIR)
    for x in range(end + 1, end + 3):
        for z in LA:
            b.set(x, TOP, z, OLD)
            for y in range(F, F + 3): b.set(x, y, z, AIR)
    # the strip on the floor of the chasm from the door to the grate of the mine, level
    for x in range(e - 2, P.GRATE[1] + 2):
        for z in range(-443, -439):
            for y in range(min(gh(x, z), P.SF - 2), P.SF): b.set(x, y, z, OLD if y == P.SF - 1 else ROCK)
            for y in range(P.SF, P.SF + 5): b.set(x, y, z, AIR)
    meta["stair"] = {"way": way, "bottom": [e + 1.5, P.SF, -440.5], "top": [end + 2.5, F, LA[0] + 1.0], "windows": win, "n": fl["n"]}
    print("old stair: %d steps, %d windows, opening x %d..%d" % (len(fl["steps"]), win, o1, end))


def build():
    b = B("eyrie"); meta = {}; S, M = P.Before("eyrie"), P.Before("eyrie_mine")
    yard(b, meta); tower(b, meta); cages(b, meta); perches(b, meta); spiral(b, meta); grotto(b, meta); bridge(b, meta); hut(b, meta); old_stair(b, meta, S)
    x1, z1, x2, z2 = P.PX1, P.PZ1, P.PX2, P.PZ2; g = P.GR
    meta["zones"] = [("eyrie", [x1, 78, z1, x2, 139, z2], "", "the pillar from the floor of the chasm"), ("eyrie_bridge", [BX, 131, P.BZ1, BX, F, P.BZ2], "", "the bridge"),
                     ("eyrie_walls", [P.TW[0], 128, z1 - 4, x2 + 4, P.DECK + 6, z2], "", "the fortress with its struts and perches"),
                     ("eyrie_yard", [x1, TOP, z1, x2, F + 8, z2], "no_spawn", "inside the fortress"), ("eyrie_tower", [P.TW[0], TOP, P.TW[1], P.TW[2], P.DECK + 3, P.TW[3]], "no_spawn", "inside the tower"),
                     ("eyrie_grotto", [P.SP[0] - 4, P.GF - 1, g[1], x2, P.GF + 10, P.SP[1] + 4], "no_spawn", "the grotto of the spring and the foot of its stair")]
    eyrie_mine.build(b, meta, M); connect.connect(b)
    for (x, y, z) in b.v:
        if not any(q.inside(x, y, z) for q in (S, M)): raise SystemExit("out of the boxes: %s" % ((x, y, z),))
    return b, meta


def main():
    P.checks(P.Before("eyrie_mine")); b, meta = build(); b.write_placements(os.path.join(P.OUT, "eyrie.txt")); json.dump(meta, open(os.path.join(P.OUT, "eyrie.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(b.v)
    import eyrie_dp; eyrie_dp.run(meta); print("eyrie: %d blocks" % len(b.v))


if __name__ == "__main__": main()
