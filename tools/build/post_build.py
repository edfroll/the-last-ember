#!/usr/bin/env python3
"""T-056: the blocks of the Black Post of the Watch (Р3): the road over the plain before the Wall with its posts and three points of view, the fortress: walls with
a walk, turrets, the gate, the keep, the yard of the cage, the chapel, the infirmary, the smithy, the barracks, the drill ground, the shop, the well, the stable,
braziers and lanterns. Run by tools/build/post_step.sh.

  python3 tools/build/post_build.py     -> server/build/r3/post.txt (tools/blockwriter.sh apply), post.json (the points: datapack, tests, bot, shots), then post_dp.run
Only blocks are written, every decision is made from post_before.npz: a repeat writes the same."""
import json, math, os, sys
from collections import deque
from functools import lru_cache
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_plan as P
from post_plan import AIR, G
from chalice_build import W as _W, join
from castle_build import PatchMix, vnoise3
from harbor_build import sign
from lib import h as hsh, stairs, slab
F = G + 1                                                          # the feet on the platform
FORT = PatchMix({"deepslate_bricks": 35, "polished_blackstone_bricks": 20, "cobbled_deepslate": 20, "blackstone": 15, "cracked_deepslate_bricks": 10}, 5601, 2.6)
YARDM = PatchMix({"cobbled_deepslate": 46, "gravel": 26, "packed_mud": 16, "coarse_dirt": 12}, 5602, 3.0)
PAVE = PatchMix({"cobbled_deepslate": 40, "deepslate_tiles": 26, "deepslate_bricks": 20, "polished_deepslate": 14}, 5603, 2.4)
DRILLM = PatchMix({"packed_mud": 72, "coarse_dirt": 18, "gravel": 10}, 5604, 2.6)
R_FAR = PatchMix({"gravel": 48, "coarse_dirt": 40, "cobbled_deepslate": 12}, 5605, 2.4)
R_NEAR = PatchMix({"cobbled_deepslate": 44, "packed_mud": 28, "snow_block": 16, "gravel": 12}, 5605, 2.4)
ROCK = PatchMix({"stone": 50, "andesite": 26, "tuff": 24}, 5606); BANK = PatchMix({"coarse_dirt": 40, "gravel": 34, "cobbled_deepslate": 26}, 5607)
WOOD = PatchMix({"spruce_planks": 74, "dark_oak_planks": 26}, 5608, 2.2); STONEW = PatchMix({"cobbled_deepslate": 56, "deepslate_bricks": 28, "blackstone": 16}, 5609, 2.2)
TRIM = "minecraft:polished_blackstone_bricks"; TILE, TILES = "deepslate_tile_slab", "deepslate_tile_stairs"; BWALL = "minecraft:polished_blackstone_wall"; DWALL = "minecraft:deepslate_brick_wall"
FENCE = "minecraft:spruce_fence"; LAN = "minecraft:lantern[hanging=%s,waterlogged=false]"; SLAN = "minecraft:soul_lantern[hanging=%s,waterlogged=false]"; CHAIN = "minecraft:iron_chain[axis=%s,waterlogged=false]"
LOG = "minecraft:%s[axis=%s]"; BARS = "minecraft:iron_bars"; SNOW = "minecraft:snow[layers=%d]"; BARREL = "minecraft:barrel[facing=%s,open=false]"; HAY = "minecraft:hay_block[axis=%s]"
FIREB = "minecraft:%s[facing=north,lit=%s,signal_fire=%s,waterlogged=false]"; SHELF = "minecraft:spruce_shelf[facing=%s,powered=false,side_chain=unconnected,waterlogged=false]"
STRIPE = '{patterns:[{color:"white",pattern:"minecraft:stripe_middle"}]}'                                                  # the sign of the Watch: black, a white stripe
def banner(face): return "minecraft:black_wall_banner[facing=%s]" % face + STRIPE
def bed(kind, face, part): return "minecraft:%s[facing=%s,occupied=false,part=%s]" % (kind, face, part)
def trap(face, half="bottom", open_="true"): return "minecraft:spruce_trapdoor[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]" % (face, half, open_)
OPP = {"north": "south", "south": "north", "west": "east", "east": "west"}; DIR = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
SOFT = ("air", "snow", "short_grass", "tall_grass", "fern", "large_fern", "leaf_litter", "bush", "dead_bush", "poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "vine", "sweet_berry_bush")
NAMES = [("Рагна", 1), ("Стейн", 0), ("Дагни", 1), ("Торв", 0), ("Ингрид", 1), ("Хельг", 0), ("Арне", 0), ("Биргит", 1), ("Вигго", 0), ("Гудрун", 1), ("Лейф", 0), ("Мерта", 1), ("Нильс", 0), ("Ода", 1), ("Рольф", 0),
         ("Свейн", 0), ("Тора", 1), ("Уна", 1), ("Фроде", 0), ("Халла", 1), ("Эрленд", 0), ("Яльмар", 0), ("Кара", 1), ("Бьёрк", 0), ("Осмунд", 0)]
GONE = ("ушёл за Стену", "ушла за Стену")


class W(_W):
    def stand(self, x, y, z): self.box(x, y, z, x, y, z, AIR)
    def rows(self, x1, z1, x2, z2, y, s): self.box(x1, y, z1, x2, y, z2, s)


@lru_cache(None)
def bare(s): return (s or AIR).split("[")[0].split("{")[0][10:]


# ------------------------------------------------------------------ light: a flood over the blocks (block light only)
DARK = ("air", "water", "ice", "leaves", "snow")
@lru_cache(None)
def clear(s, loose):
    """does block light pass? loose: slabs, stairs and other part blocks let it through (for the most a cell of ice can get); strict: they do not (for the least a place gets)"""
    n = bare(s)
    if n in ("air", "cave_air", "barrier", "light", "ladder", "snow", "campfire", "soul_campfire", "bell", "grindstone", "anvil", "glass", "decorated_pot") or any(k in n for k in ("lantern", "candle", "chain", "bars", "fence", "sign", "banner", "bed", "carpet", "door", "glass_pane", "shelf", "grass", "fern", "flower", "pane")) and n != "bookshelf" or n.endswith("_wall"): return n != "tinted_glass"
    if loose and (n in ("ice", "water", "cauldron", "water_cauldron", "lectern", "barrel") or any(k in n for k in ("slab", "stairs", "leaves"))): return n != "barrel"
    return False
POWER = {"lantern": 15, "soul_lantern": 10, "campfire": 15, "soul_campfire": 10, "jack_o_lantern": 15}
def power(s):
    n = bare(s)
    if n == "candle": return 3 * int(s.split("candles=")[1][0]) if "lit=true" in s else 0
    if "campfire" in n and "lit=false" in s: return 0
    if n == "light": return int(s.split("level=")[1].split(",")[0].split("]")[0])
    return POWER.get(n, 0)
def flood(get, sources, loose=False, L=None):
    """{cell: light} from {cell: power}"""
    L = {} if L is None else L; q = deque()
    for c, v in sources.items():
        if v > L.get(c, 0): L[c] = v; q.append(c)
    while q:
        c = q.popleft(); v = L[c] - 1
        if v <= 0: continue
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            if v > L.get(n, 0) and clear(get(*n), loose): L[n] = v; q.append(n)
    return L


# ------------------------------------------------------------------ parts of the houses
def shed(b, x1, z1, x2, z2, low, y0, over=1, top=None):
    """a lean-to roof of slabs, half a block per cell, rising away from its side `low`; the walls below are filled up to it by fill_walls. -> height(x, z): the lowest free... the block under the roof"""
    dx, dz = DIR[low]; a = {"north": z1 - over, "south": z2 + over, "west": x1 - over, "east": x2 + over}[low]
    def y(x, z): t = abs((x if dx else z) - a); return y0 + t // 2, t % 2
    X1, X2, Z1, Z2 = x1 - (over if low == "west" else 0), x2 + (over if low == "east" else 0), z1 - (over if low == "north" else 0), z2 + (over if low == "south" else 0)
    for x in range(X1, X2 + 1):
        for z in range(Z1, Z2 + 1): v, k = y(x, z); b.p(x, v, z, slab(TILE, "top" if k else "bottom"))
    return y
def walls(b, x1, z1, x2, z2, y1, roof, base, mat, frame="spruce_log"):
    """walls of a house: stone sill of 2, boards between posts, up to the roof"""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            out = x in (x1, x2) or z in (z1, z2); corner = x in (x1, x2) and z in (z1, z2); t = roof(x, z)[0]
            for y in range(y1, t):
                if not out: b.p(x, y, z, AIR); continue
                post = corner or (z in (z1, z2) and (x - x1) % 5 == 0) or (x in (x1, x2) and (z - z1) % 5 == 0)
                b.p(x, y, z, LOG % (frame, "y") if post and y > y1 else base if y == y1 else mat)
            if out and roof(x, z)[1]: b.p(x, t, z, "minecraft:deepslate_tiles")          # no gap under the upper half slabs
def door(b, x, z, along, y=F, wide=2, tall=3, frame="stripped_spruce_log"):
    """an open doorway with a lintel; along: the axis of the wall"""
    for i in range(wide):
        X, Z = (x + i, z) if along == "x" else (x, z + i)
        for v in range(y, y + tall): b.p(X, v, Z, AIR)
        b.p(X, y + tall, Z, LOG % (frame, along))
def window(b, x, y, z, pane="minecraft:light_gray_stained_glass_pane"):
    for v in (y, y + 1): b.p(x, v, z, pane)
def brazier(b, meta, x, z, y=F, soul=False):
    b.p(x, y, z, "minecraft:polished_blackstone"); b.p(x, y + 1, z, FIREB % ("soul_campfire" if soul else "campfire", "true", "false"))
    for dx, dz in DIR.values(): b.p(x + dx, y, z + dz, BWALL); b.p(x + dx, y - 1, z + dz, "minecraft:polished_blackstone")
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)): b.p(x + dx, y - 1, z + dz, "minecraft:polished_deepslate")
    meta["braziers"].append([x, y + 1, z, int(soul)])
def post(b, x, z, y=F):
    """a lantern on a low post"""
    b.p(x, y, z, BWALL); b.p(x, y + 1, z, FENCE); b.p(x, y + 2, z, LAN % "false")
def table(b, x1, z1, x2, z2, y): b.box(x1, y, z1, x2, y, z2, slab("spruce_slab", "top"))
def pot(b, x, y, z, face="south"): b.p(x, y, z, "minecraft:decorated_pot[cracked=false,facing=%s,waterlogged=false]" % face)


# ------------------------------------------------------------------ the fortress
def platform(b, meta):
    for x in range(P.X1, P.X2 + 1):
        for z in range(P.Z1, P.Z2 + 1): b.p(x, G, z, YARDM)
    x1, z1, x2, z2 = P.PAD
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            e = min(x - x1, x2 - x, z - z1, z2 - z); b.p(x, G, z, PAVE if e >= 2 or hsh(x, 1, z, 5610) < 0.5 else YARDM)
    x1, z1, x2, z2 = P.DRILL
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1): b.p(x, G, z, DRILLM)
    # paved ways: gate - bonfire - keep, station, chapel; the yard of the station
    def way(ax, az, cx, cz, w=1):
        n = max(abs(cx - ax), abs(cz - az))
        for i in range(n + 1):
            x, z = round(ax + (cx - ax) * i / n), round(az + (cz - az) * i / n)
            for dx in range(-w, w + 1):
                for dz in range(-w, w + 1):
                    if hsh(x + dx, 7, z + dz, 5611) < (0.95 if not (dx or dz) else 0.72) and P.X1 + 4 <= x + dx <= P.X2 - 3: b.p(x + dx, G, z + dz, PAVE)
    way(-605, -781, -605, -796); way(-605, -796, -592, -804); way(-592, -817, -579, -832); way(-579, -832, -560, -832); way(-560, -835, -560, -819); way(-560, -819, -545, -819); way(-544, -832, -545, -819); way(-545, -811, -540, -797); way(-528, -835, -544, -819); way(-545, -812, -516, -812); way(-585, -806, -576, -806)
    x1, z1, x2, z2 = P.YARD
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1): b.p(x, G, z, "minecraft:polished_deepslate" if (x in (x1, x2) or z == z2) and (x + z) % 2 else PAVE)


def ramparts(b, meta):
    X1, X2, Z1, Z2, WY = P.X1, P.X2, P.Z1, P.Z2, P.WY; t = P.TH; gx1, gx2, gy1, gy2 = P.GATE
    def column(x, z, top=WY):
        for y in range(F, top + 1): b.p(x, y, z, TRIM if y in (WY - 2,) else FORT)
    cells = [(x, z) for x in range(X1, X2 + 1) for z in range(Z1, Z2 + 1) if x - X1 < t or X2 - x < t or Z2 - z < t]
    for x, z in cells:
        arch = gx1 <= x <= gx2 and Z2 - z < t
        for y in range(F, WY + 1):
            if arch and y <= gy2: b.p(x, y, z, AIR); continue
            b.p(x, y, z, TRIM if y == WY - 2 or arch and y == gy2 + 1 or Z2 - z < t and x in (gx1 - 1, gx2 + 1) and y <= gy2 + 1 else FORT)
        d = min(x - X1, X2 - x, Z2 - z)
        if d == 0:                                                             # the parapet and its merlons outside
            k = z if x in (X1, X2) else x; b.p(x, WY + 1, z, FORT)
            b.p(x, WY + 2, z, FORT if k % 3 else slab("cobbled_deepslate_slab"))
        elif d == t - 1: b.p(x, WY + 1, z, DWALL)                              # a low rail inside
    # buttresses of a stair block at the foot outside are left out: the platform ends there
    for z in range(Z2 - t + 1, Z2 + 1):                                        # the arch: its corners, a grille drawn up
        for x, f in ((gx1, "west"), (gx2, "east")): b.p(x, gy2, z, stairs("polished_blackstone_brick_stairs", f, "top"))
        for x in range(gx1, gx2 + 1): b.p(x, G, z, "minecraft:polished_deepslate" if x in (gx1, gx2) else PAVE)
    for x in range(gx1 + 1, gx2): b.p(x, gy2, Z2 - 2, BARS)
    for x in (gx1, gx2): b.p(x, gy2 + 3, Z2 + 1, banner("south"))
    for x in (gx1 - 1, gx2 + 1):                                               # the leaves stand open inwards
        for z in range(Z2 - t - 2, Z2 - t + 1):
            for y in range(gy1, gy2 + 1): b.p(x, y, z, "minecraft:spruce_planks" if y not in (gy1 + 1, gy2 - 1) else LOG % ("stripped_dark_oak_log", "z"))
    # the turrets in the corners: solid to the walk, a round of merlons, open to both walks
    for k, (x1, z1, x2, z2) in P.TURRETS.items():
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                rim = x in (x1, x2) or z in (z1, z2); edge = x in (x1, x2) and z in (z1, z2)
                for y in range(F, WY + 1): b.p(x, y, z, TRIM if edge and y % 4 == 0 or rim and y == WY - 2 else FORT)
                for y in range(WY + 1, P.TT + 1): b.p(x, y, z, AIR)
                if rim:
                    for y in range(WY + 1, P.TT): b.p(x, y, z, TRIM if y == P.TT - 1 or edge else FORT)
                    c = x - x1 + z - z1; b.p(x, P.TT, z, FORT if c % 2 == 0 else slab("cobbled_deepslate_slab"))
        cx, cz = (x1 + x2) // 2, (z1 + z2) // 2
        for y in (WY + 1, WY + 2):                                             # slits
            for x, z in ((x1 if k[1] == "w" else x2, cz), (cx, z2 if k[0] == "s" else z1)):
                if z != P.Z1: b.p(x, y, z, BARS)
        X = (X1 + 1, X1 + 2) if k[1] == "w" else (X2 - 2, X2 - 1); Z = z2 if k[0] == "n" else z1            # the openings to the walks
        for x in X:
            for y in range(WY + 1, WY + 4): b.p(x, y, Z, AIR if y < WY + 3 else TRIM)
        if k[0] == "s":
            for z in (Z2 - 2, Z2 - 1):
                for y in range(WY + 1, WY + 4): b.p(x2 if k == "sw" else x1, y, z, AIR if y < WY + 3 else TRIM)
        b.p(x1 + 1 if k[1] == "e" else x2 - 1, WY + 1, z1 + 1 if k[0] == "s" else z2 - 1, DWALL); b.p(x1 + 1 if k[1] == "e" else x2 - 1, WY + 2, z1 + 1 if k[0] == "s" else z2 - 1, LAN % "false")
    for k, st in (("s", P.STAIR_S), ("e", P.STAIR_E)):                         # the stairs up to the walk
        x1, x2 = st["x"]; z1, z2 = st["z"]
        for z in range(z1, z2 + 1):
            for i, x in enumerate(range(x1, x2 + 1)):
                for y in range(F, F + i): b.p(x, y, z, FORT)
                b.p(x, F + i, z, stairs("deepslate_brick_stairs", "east"))
            for x in range(st["land"][0], st["land"][1] + 1):
                for y in range(F, WY + 1): b.p(x, y, z, FORT)
        for x in range(st["land"][0], st["land"][1] + 1): b.p(x, WY + 1, Z2 - t + 1, AIR); b.p(x, WY + 1, z1, DWALL)
        if k == "s": b.p(st["land"][1], WY + 1, z2, DWALL)
        b.p(st["land"][0], WY + 2, z1, LAN % "false")                          # the head of the stair is lit


def keep(b, meta):
    x1, z1, x2, z2 = P.KEEP; FL = P.FLOORS; ix1, ix2, iz1, iz2 = x1 + 2, x2 - 2, z1 + 2, z2 - 2; top = FL[-1]
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            wall = not (ix1 <= x <= ix2 and iz1 <= z <= iz2); b.p(x, G, z, PAVE)
            for y in range(F, top + 1):
                if wall:
                    u = min(x - x1, x2 - x) if z in (z1, z2) else min(z - z1, z2 - z); face = z == z2 or x in (x1, x2) and z > z1
                    course = y + 1 in FL or y in FL; panel = 3 <= u <= 6 and not course and y - max(f for f in FL if f <= y) in (2, 3, 4, 5)
                    b.p(x, y, z, AIR if face and panel and y > FL[1] else TRIM if course and face or face and u == 0 and y % 3 == 0 else FORT)
                elif y in FL: b.p(x, y, z, "minecraft:deepslate_tiles" if y == top else WOOD)
                else: b.p(x, y, z, AIR)
            edge = x in (x1, x2) or z in (z1, z2)
            if edge: b.p(x, top + 1, z, FORT); b.p(x, top + 2, z, FORT if (x - x1 + z - z1) % 3 != 1 else slab("cobbled_deepslate_slab"))
    for i, f in enumerate(FL[1:-1]):                                           # beams under the ceilings
        for x in range(ix1 + 3, ix2 - 1, 3):
            for z in range(iz1, iz2 + 1): b.p(x, f, z, LOG % ("stripped_spruce_log", "z"))
    # flights of two, by turns along the eastern and the western wall, all to the north, each over solid masonry: from the head of one the whole floor is open
    flights = [("north", [(x, z) for z in range(iz2 - 2, iz2 - (11 if i == 4 else 10), -1) for x in ((ix2 - 1, ix2) if i % 2 == 0 else (ix1, ix1 + 1))]) for i in range(5)]
    meta["keep_flights"] = []
    for i, (face, C) in enumerate(flights):
        y0 = FL[i] + 1; st = set(C)
        for k, (x, z) in enumerate(C):
            y = y0 + k // 2
            for v in range(y0, y): b.p(x, v, z, "minecraft:deepslate_bricks" if v < y - 1 else "minecraft:polished_deepslate")
            b.p(x, y, z, stairs("polished_deepslate_stairs", face))
            for v in range(y + 1, min(y + 5, FL[i + 1] + 4)): b.p(x, v, z, AIR)
        for x, z in C[4:]:                                                     # a rail round the hatch over it
            for dx, dz in DIR.values():
                q = (x + dx, z + dz)
                if q in st or not (ix1 <= q[0] <= ix2 and iz1 <= q[1] <= iz2) or q in [(a + DIR[face][0], c + DIR[face][1]) for a, c in C[-2:]]: continue
                b.p(q[0], FL[i + 1] + 1, q[1], FENCE if i < 4 else DWALL)
        for x, z in C[:4]:                                                     # the first two steps go in under the floor above
            b.p(x, FL[i + 1], z, WOOD if i < 4 else "minecraft:deepslate_tiles")
        a = C[0]; meta["keep_flights"].append([a[0], y0, a[1]])
    dx1 = -579                                                                 # the door
    for x in (dx1, dx1 + 1):
        for z in (z2 - 1, z2):
            for y in range(F, F + 3): b.p(x, y, z, AIR)
            b.p(x, F + 3, z, TRIM)
    for x in (dx1 - 1, dx1 + 2):
        for y in range(F, F + 4): b.p(x, y, z2, TRIM)
    for x in (dx1 - 1, dx1 + 2): b.p(x, F + 6, z2 + 1, banner("south"))
    for x in (dx1 - 3, dx1 + 4): b.p(x, F + 3, z2 + 1, stairs("polished_blackstone_brick_stairs", "north", "top")); b.p(x, F + 2, z2 + 1, LAN % "true")
    for i, f in enumerate(FL[:-1]):                                            # slits, one block wide, through both layers
        for y in (f + 3, f + 4):
            for x in (x1 + 4, x2 - 4):
                if i == 0: continue
                b.p(x, y, z2, AIR); b.p(x, y, z2 - 1, BARS)
            for z in (z1 + 5, z2 - 5): b.p(x1, y, z, AIR); b.p(x1 + 1, y, z, BARS); b.p(x2, y, z, AIR); b.p(x2 - 1, y, z, BARS)
        for z in (z1 + 5, z2 - 5):                                             # masonry of the flights closes its slits
            for y in (f + 3, f + 4): b.p(x2 - 1 if i % 2 == 0 else x1 + 1, y, z, FORT)
        for q in ((-581, -844), (-577, -839), (-575, -846)) if i else ((-582, -839), (-576, -839)):
            y = FL[i + 1] - 1; b.p(q[0], y, q[1], CHAIN % "y"); b.p(q[0], y - 1, q[1], LAN % "true")
    # ---- the hall of the council: the table, chairs, hides, a hearth, the shelves
    tx1, tz1, tx2, tz2 = P.TABLE; table(b, tx1, tz1, tx2, tz2, F)
    for x in range(tx1, tx2 + 1): b.p(x, F, tz2 + 1, stairs("spruce_stairs", "south")) if x != tx1 + 1 else None
    b.p(tx1 - 1, F, tz1, stairs("spruce_stairs", "west")); b.p(tx2 + 1, F, tz2, stairs("spruce_stairs", "east"))
    for x in range(-583, -576):
        for z in range(-840, -837):
            if hsh(x, 3, z, 5612) < 0.62 and (x, F, z) not in ((-576, F, -839),) and b.now(x, F, z) == AIR: b.p(x, F, z, "minecraft:%s_carpet" % ("brown" if hsh(x, 4, z, 5613) < 0.6 else "white"))
    hx, hz = ix1, -840                                                         # the hearth in the west wall
    b.p(hx - 1, F, hz, FIREB % ("campfire", "true", "false")); b.p(hx - 1, G, hz, "minecraft:polished_blackstone")
    for y in (F + 1, F + 2): b.p(hx - 1, y, hz, AIR)
    b.p(hx - 1, F + 3, hz, TRIM)
    for z in (hz - 1, hz + 1):
        for y in range(F, F + 3): b.p(hx - 1, y, z, TRIM)
    b.p(ix1, F, iz1, BARREL % "up"); b.p(ix1, F + 1, iz1, BARREL % "south"); b.p(ix1, F, iz1 + 1, BARREL % "east"); b.p(ix1, F, iz2, "minecraft:lectern[facing=east,has_book=false,powered=false]"); b.p(ix1, F + 1, iz1 + 3, SHELF % "east"); b.p(ix1, F + 1, iz1 + 4, SHELF % "east")
    for x in (-582, -577): b.p(x, F + 3, iz1, banner("south")) if x == -582 else None
    # ---- the four beds
    y = FL[1] + 1
    for x in (-580, -578, -576): b.p(x, y, iz2, bed("brown_bed", "south", "head")); b.p(x, y, iz2 - 1, bed("brown_bed", "south", "foot"))
    b.p(-579, y, iz1, bed("brown_bed", "north", "head")); b.p(-579, y, iz1 + 1, bed("brown_bed", "north", "foot"))
    b.p(-579, y, iz2, BARREL % "up"); b.p(-577, y, iz2, SHELF % "north"); b.p(-577, y + 1, iz2, SHELF % "north"); b.p(-580, y, iz1, BARREL % "up")
    for x in range(-580, -576):
        for z in range(-842, -839):
            if (x, z) != (-579, -841) and hsh(x, 5, z, 5614) < 0.7: b.p(x, y, z, "minecraft:%s_carpet" % ("brown" if hsh(x, 6, z, 5613) < 0.55 else "white"))
    # ---- the store
    y = FL[2] + 1
    for x, z, s in ((-577, -847, BARREL % "up"), (-576, -847, BARREL % "south"), (-577, -846, BARREL % "up"), (-582, -837, HAY % "y"), (-581, -837, HAY % "x"), (-580, -837, BARREL % "north"), (-579, -837, BARREL % "up"), (-576, -837, "minecraft:white_wool"), (-577, -837, "minecraft:brown_wool")): b.p(x, y, z, s)
    b.p(-577, y + 1, -847, BARREL % "west"); b.p(-581, y + 1, -837, HAY % "x"); b.p(-576, y + 1, -837, "minecraft:white_carpet"); pot(b, -578, y, -847); pot(b, -578, y, -836, "north")
    for x in (-580, -581): b.p(x, y, iz1, "minecraft:stripped_spruce_log[axis=x]")
    # ---- the guard room, the upper room
    y = FL[3] + 1; table(b, -580, -843, -579, -843, y); b.p(-581, y, -843, stairs("spruce_stairs", "west")); b.p(-578, y, -843, stairs("spruce_stairs", "east")); b.p(-577, y, iz1, SHELF % "south"); b.p(-577, y + 1, iz1, SHELF % "south"); b.p(-576, y, iz1, BARREL % "south"); b.p(-576, y, iz2, "minecraft:grindstone[face=floor,facing=north]")
    y = FL[4] + 1; b.p(-580, y, -846, BARREL % "up"); b.p(-581, y, -847, BARREL % "south"); b.p(-580, y, iz2 - 1, bed("brown_bed", "south", "foot")); b.p(-580, y, iz2, bed("brown_bed", "south", "head")); b.p(-578, y, iz2, "minecraft:lectern[facing=north,has_book=false,powered=false]")
    # ---- the roof: a lantern far from the ice, a bench, a rack for the glass
    y = top + 1; [(b.p(x, y, z, DWALL), b.p(x, y + 1, z, LAN % "false")) for x, z in ((-583, -838), (-576, -845))]; b.p(-577, y, -836, stairs("spruce_stairs", "south"))
    # the look-out: five cells of the southern parapet are gone, a rail hangs out before them on two beams: over it one looks straight down on the Post
    for x in range(-584, -579):
        for v in (y, y + 1): b.p(x, v, z2, AIR)
    for x in range(-585, -578): b.p(x, y, z2 + 1, FENCE)
    for x in (-585, -579): b.p(x, top, z2 + 1, LOG % ("stripped_spruce_log", "z"))
    meta["lookout"] = [-581.5, y, z2 + 0.95]; meta["keep_top"] = [-579.5, y, -837.5]


def yard(b, meta):
    """the lower station: the court before the opening in the masonry, the winch on the west, two lanterns"""
    x1, z1, x2, z2 = P.YARD
    for x in (x1, x2):
        for y in (F, F + 1): b.p(x, y, z2, BWALL)
        b.p(x, F + 2, z2, LAN % "false")
    for z in (-848, -846):
        b.p(-565, F, z, LOG % ("spruce_log", "y")); b.p(-565, F + 1, z, LOG % ("spruce_log", "y"))
    b.p(-565, F + 1, -847, LOG % ("stripped_spruce_log", "z")); b.p(-565, F, -847, CHAIN % "y")
    for y in range(F + 2, F + 7): b.p(-565, y, -847, CHAIN % "y")
    b.p(-565, F + 7, -848, LOG % ("spruce_log", "z")); b.p(-565, F + 7, -849, LOG % ("spruce_log", "z")); b.p(-565, F + 7, -847, LOG % ("spruce_log", "z"))
    b.p(-555, F, -848, BARREL % "up"); b.p(-555, F, -847, "minecraft:stripped_spruce_log[axis=x]")
    meta["winch_low"] = [-565, F + 1, -847]


def chapel(b, meta):
    x1, z1, x2, z2 = P.CHAPEL; cx = (x1 + x2) // 2; e = 83                    # the walls up to e, a steep roof over them, the vault 8 high in the middle
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            out = x in (x1, x2) or z in (z1, z2); t = e + min(x - x1, x2 - x); b.p(x, G, z, "minecraft:polished_deepslate" if x == cx else PAVE)
            for y in range(F, t + 1): b.p(x, y, z, (TRIM if (x in (x1, x2) and (z - z1) % 5 == 0 or y == F and out) else FORT) if out else AIR)
    for i in range(6):                                                         # stairs from eaves outside to the ridge
        for z in range(z1, z2 + 2):
            y = e + i
            if i < 5: b.p(x1 - 1 + i, y, z, stairs(TILES, "east")); b.p(x2 + 1 - i, y, z, stairs(TILES, "west"))
            else: b.p(cx, y, z, slab(TILE)); b.p(cx, y - 1, z, "minecraft:deepslate_tiles")
    for z in range(z1 + 3, z2 - 1, 5):                                         # tie beams
        for x in range(x1 + 1, x2): b.p(x, e + 1, z, LOG % ("stripped_spruce_log", "x")) if min(x - x1, x2 - x) >= 2 else None
    for x in range(cx - 1, cx + 2):                                            # the door
        for y in range(F, F + 3): b.p(x, y, z2, AIR)
        b.p(x, F + 3, z2, TRIM)
    for x, f in ((cx - 1, "west"), (cx + 1, "east")): b.p(x, F + 2, z2, stairs("polished_blackstone_brick_stairs", f, "top"))
    b.p(cx, F + 5, z2, AIR); b.p(cx, F + 5, z2, BARS); b.p(cx, F + 6, z2, BARS)
    for x in range(cx - 1, cx + 2):                                            # the niche in the north wall
        for y in range(F + 1, F + 4): b.p(x, y, z1, AIR if y < F + 3 or x == cx else TRIM)
        b.p(x, F, z1, "minecraft:polished_blackstone"); b.p(x, F + 1, z1, "minecraft:candle[candles=%d,lit=true,waterlogged=false]" % (4 if x == cx else 2))
    b.box(cx - 1, F, z1 + 1, cx + 1, F, z1 + 1, slab("polished_blackstone_slab")) ; b.p(cx, F + 5, z1, "minecraft:chiseled_deepslate")
    # the plates: 13 on a wall, one row; a ledge with candles under them
    L = [["Тот,", "кто стоит", "у арки", ""]] + [["", n, GONE[f], ""] for n, f in NAMES]; meta["plates"] = []
    for k, t in enumerate(L):
        west = k % 2 == 0; z = z1 + 1 + k // 2; x = x1 + 1 if west else x2 - 1
        b.p(x, F, z, slab("polished_blackstone_slab", "top")); b.p(x, F + 1, z, "minecraft:candle[candles=%d,lit=true,waterlogged=false]" % (1 + int(hsh(x, 1, z, 5615) * 3)))
        b.p(x, F + 2, z, sign("spruce_wall_sign", "facing=" + ("east" if west else "west"), t, "white")); meta["plates"].append([x, F + 2, z, " ".join(s for s in t if s)])
    b.p(cx - 1, F, z1 + 1, slab("polished_blackstone_slab")); b.p(cx + 1, F, z1 + 1, slab("polished_blackstone_slab"))
    for z in range(z1 + 5, z2 - 2, 3):                                         # benches
        for x in (cx - 2, cx + 2): b.p(x, F, z, stairs("spruce_stairs", "south"))
        for x in (cx - 1, cx + 1): b.p(x, F, z, stairs("spruce_stairs", "south")) if z > z1 + 6 else None
    for z in (z1 + 4, z1 + 8, z1 + 12): b.p(cx, e, z, SLAN % "true"); b.p(cx, e + 1, z, CHAIN % "y"); b.p(cx, e + 2, z, CHAIN % "y"); b.p(cx, e + 3, z, CHAIN % "y")
    meta["fade_plates"] = [[cx - 3, F + 2, z2 - 1], [cx - 2, F + 2, z2 - 1], [cx + 2, F + 2, z2 - 1], [cx + 3, F + 2, z2 - 1], [cx + 3, F + 1, z2 - 1]]; meta["chapel"] = [cx + 0.5, F, z2 + 1.5]


def infirmary(b, meta):
    x1, z1, x2, z2 = P.INFIRM; r = shed(b, x1, z1, x2, z2, "south", 82); walls(b, x1, z1, x2, z2, F, r, STONEW, WOOD)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            b.p(x, G, z, WOOD if x1 < x < x2 and z1 < z < z2 else "minecraft:cobbled_deepslate")
            if z == z1:
                for y in range(F, r(x, z)[0]): b.p(x, y, z, STONEW)
    door(b, -529, z2, "x"); window(b, -532, F + 1, z2); window(b, -526, F + 1, z2); window(b, x2, F + 1, -844); b.p(x1, F + 1, -841, "minecraft:light_gray_stained_glass_pane")
    for z in range(-846, -843):                                                # the hearth in the west wall, its chimney
        for y in range(F, F + 4): b.p(x1 + 1, y, z, "minecraft:polished_blackstone_bricks" if z != -845 or y > F + 1 else AIR)
    b.p(x1 + 1, F, -845, FIREB % ("campfire", "true", "false")); b.p(x1 + 1, G, -845, "minecraft:polished_blackstone"); b.p(x1 + 2, G, -845, "minecraft:polished_deepslate"); b.p(x1 + 2, G, -844, "minecraft:polished_deepslate"); b.p(x1 + 2, G, -846, "minecraft:polished_deepslate")
    for y in range(F + 4, 90): b.p(x1 + 1, y, -845, "minecraft:polished_blackstone_bricks")
    b.p(x1 + 1, 90, -845, "minecraft:campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    for z in (-847, -843): b.p(x2 - 1, F, z, bed("straw_bed", "east", "head")); b.p(x2 - 2, F, z, bed("straw_bed", "east", "foot"))
    b.p(x2 - 1, F, -845, slab("spruce_slab", "top")); b.p(x2 - 1, F + 1, -845, "minecraft:candle[candles=2,lit=true,waterlogged=false]")
    for x in (-530, -529, -528): b.p(x, F + 2, z1 + 1, SHELF % "south")
    b.p(-530, F, z1 + 1, BARREL % "up"); b.p(-529, F, z1 + 1, "minecraft:water_cauldron[level=3]"); pot(b, -528, F, z1 + 1); pot(b, x1 + 1, F, -840, "east"); b.p(x2 - 1, F, -840, BARREL % "west"); b.p(x2 - 1, F + 1, -840, "minecraft:white_carpet")
    for x, z in ((-528, -844), (-528, -841)): b.p(x, r(x, z)[0] - 1, z, CHAIN % "y"); b.p(x, r(x, z)[0] - 2, z, LAN % "true")
    meta["infirm"] = [-527.5, F, z2 + 1.5]


def forge(b, meta):
    """open to the west and the south: posts, a lean-to roof against the wall of the fortress, the hearth under a hood of brick, the anvil"""
    x1, z1, x2, z2 = P.FORGE; r = shed(b, x1, z1, x2, z2, "west", 82)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            b.p(x, G, z, STONEW if (x + z) % 5 else "minecraft:gravel"); t = r(x, z)[0]
            for y in range(F, t): b.p(x, y, z, AIR)
            if x in (x1, x1 + 6) and z in (z1, z1 + 6, z2) or x == x2 and z == z2:
                for y in range(F, t): b.p(x, y, z, LOG % ("spruce_log", "y"))
            elif z == z1:
                for y in range(F, t): b.p(x, y, z, STONEW if y < F + 2 else WOOD)
    for z in range(z1, z2 + 1):                                                # a beam along the open side
        b.p(x1, r(x1, z)[0] - 1, z, LOG % ("stripped_spruce_log", "z"))
    for x in range(x1 + 1, x2):
        t = r(x, z2)[0]; b.p(x, t - 1, z2, LOG % ("stripped_spruce_log", "x")) if t - 1 > F + 2 else None
    hz = -838                                                                  # the hearth
    for z in range(hz - 1, hz + 2):
        for y in range(F, 92): b.p(x2, y, z, "minecraft:bricks" if hsh(x2, y, z, 5616) < 0.5 else "minecraft:polished_blackstone_bricks")
        b.p(x2 - 1, F, z, "minecraft:polished_blackstone_bricks"); b.p(x2 - 1, F + 3, z, stairs("polished_blackstone_brick_stairs", "east", "top"))
        b.p(x2 - 1, F + 4, z, "minecraft:bricks")
    b.p(x2 - 1, F + 1, hz, FIREB % ("campfire", "true", "false")); b.p(x2, F + 1, hz, AIR); b.p(x2, F + 2, hz, AIR); b.p(x2, F + 1, hz, "minecraft:magma_block") if False else b.p(x2, F + 1, hz, "minecraft:polished_blackstone_bricks")
    b.p(x2, 92, hz, "minecraft:campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    ax, az = -508, -839; b.p(ax, F, az, "minecraft:anvil[facing=north]"); meta["anvil"] = [ax, F, az]; b.p(ax, G, az, "minecraft:polished_blackstone")
    b.p(-508, F, -836, "minecraft:grindstone[face=floor,facing=west]"); b.p(-511, F, z1 + 1, "minecraft:smithing_table"); b.p(-510, F, z1 + 1, slab("spruce_slab", "top")); b.p(-512, F, z1 + 1, BARREL % "south"); b.p(-506, F, z1 + 1, "minecraft:water_cauldron[level=3]"); b.p(-505, F, z1 + 1, BARREL % "up")
    for x in (-512, -511, -510): b.p(x, F + 2, z1 + 1, SHELF % "south")
    for x, z in ((-512, -835), (-512, -840)): b.p(x, r(x, z)[0] - 1, z, LAN % "true")
    meta["forge"] = [x1 - 0.5, F, -837.5]


def barrack(b, meta):
    x1, z1, x2, z2 = P.BARRACK; cx = (x1 + x2) // 2; e = 82
    roof = lambda x, z: (e + min(x - x1, x2 - x), 0); walls(b, x1, z1, x2, z2, F, roof, STONEW, WOOD)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1): b.p(x, G, z, WOOD if x1 < x < x2 and z1 < z < z2 else "minecraft:cobbled_deepslate")
    for i in range(7):
        for z in range(z1 - (1 if True else 0), z2 + 2):
            y = e - 1 + i
            if i < 6:
                b.p(x1 - 1 + i, y, z, stairs(TILES, "east"))
                if x2 + 1 - i <= x2: b.p(x2 + 1 - i, y, z, stairs(TILES, "west"))
            else: b.p(cx, y - 1, z, "minecraft:deepslate_tiles"); b.p(cx, y, z, slab(TILE))
    dz = -815; door(b, x1, dz, "z")
    for z in (-826, -821, -808, -803): window(b, x1, F + 1, z)
    for x in (cx - 2, cx + 2): window(b, x, F + 1, z2); window(b, x, F + 1, z1)
    meta["beds"] = []
    for z in (-826, -823, -820, -817, -811, -808, -805, -802):
        b.p(x2 - 1, F, z, bed("straw_bed", "east", "head")); b.p(x2 - 2, F, z, bed("straw_bed", "east", "foot")); meta["beds"].append([x2 - 2, F, z])
    for z in (-825, -819, -809, -803): b.p(x2 - 1, F, z, BARREL % "up")
    for z in (-822, -806): b.p(x2 - 1, F, z, slab("spruce_slab", "top")); b.p(x2 - 1, F + 1, z, "minecraft:candle[candles=1,lit=true,waterlogged=false]")
    for z in range(-821, -818): b.p(cx - 1, F, z, slab("spruce_slab", "top"))   # a long table with benches
    for z in range(-821, -818): b.p(cx - 2, F, z, stairs("spruce_stairs", "west"))
    for y in range(F, F + 3): b.p(x1 + 1, y, -810, "minecraft:polished_blackstone_bricks"); b.p(x1 + 1, y, -808, "minecraft:polished_blackstone_bricks"); b.p(x1, y, -809, "minecraft:polished_blackstone_bricks")      # the hearth
    b.p(x1 + 1, F, -809, FIREB % ("campfire", "true", "false")); b.p(x1 + 1, G, -809, "minecraft:polished_blackstone"); b.p(x1 + 2, G, -809, "minecraft:polished_deepslate"); b.p(x1 + 1, F + 1, -809, AIR); b.p(x1 + 1, F + 2, -809, "minecraft:polished_blackstone_bricks")
    for z in (-826, -804): b.p(x1 + 1, F, z, BARREL % "east"); b.p(x1 + 1, F + 2, z + 1, SHELF % "east")
    for z in range(z1 + 5, z2, 9): b.p(cx, e + 3, z, CHAIN % "y"); b.p(cx, e + 2, z, CHAIN % "y"); b.p(cx, e + 1, z, LAN % "true")
    for z in range(-818, -812):
        for x in range(cx - 1, cx + 2):
            if hsh(x, 8, z, 5617) < 0.6 and b.now(x, F, z) == AIR and x <= x2 - 3: b.p(x, F, z, "minecraft:%s_carpet" % ("brown" if hsh(x, 9, z, 5613) < 0.6 else "white"))
    meta["barrack"] = [x1 - 0.5, F, dz + 1.0]


def drill(b, meta):
    """four dummies (their helmets are stands of the datapack), a rack for the arms"""
    meta["dummies"] = []
    for x, z in ((-571, -811), (-566, -811), (-561, -811), (-566, -801)):
        b.p(x, F, z, FENCE); b.p(x, F + 1, z, HAY % "y"); meta["dummies"].append([x, F + 1, z])
    for x in range(-571, -567): b.p(x, F, -800, FENCE)
    b.p(-571, F + 1, -800, FENCE); b.p(-568, F + 1, -800, FENCE); meta["rack"] = [-569.0, F, -799.5]
    x1, z1, x2, z2 = P.DRILL
    for x, z in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)): b.p(x, F, z, FENCE)
    for x in list(range(x1 + 1, x1 + 5)) + list(range(x2 - 4, x2)):
        for z in (z1, z2): b.p(x, F, z, FENCE)


def shop(b, meta):
    x1, z1, x2, z2 = P.SHOP; r = shed(b, x1, z1, x2, z2, "north", 82); walls(b, x1, z1, x2, z2, F, r, STONEW, WOOD); mid = -540
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1): b.p(x, G, z, WOOD if x1 < x < x2 and z1 < z < z2 else "minecraft:cobbled_deepslate")
    for z in range(z1 + 1, z2):                                                # between the shop and the store
        for y in range(F, r(mid, z)[0]): b.p(mid, y, z, WOOD if (z - z1) % 5 else LOG % ("spruce_log", "y"))
    door(b, mid, -788, "z"); door(b, -545, z1, "x"); door(b, -535, z1, "x"); window(b, -547, F + 1, z1) if False else None; window(b, -542, F + 1, z1); window(b, x1, F + 1, -790); window(b, x2, F + 1, -790); b.p(-538, F + 1, z1, BARS)
    for x in range(x1 + 1, mid - 1): b.p(x, F, -789, slab("spruce_slab", "top") if x % 3 else "minecraft:spruce_planks")          # the counter
    b.p(-546, F + 1, -789, "minecraft:candle[candles=3,lit=true,waterlogged=false]"); b.p(-542, F + 1, -789, "minecraft:candle[candles=1,lit=true,waterlogged=false]")
    for x in range(-547, -541): b.p(x, F + 1, z2 - 1, SHELF % "north"); b.p(x, F + 2, z2 - 1, SHELF % "north") if x % 2 else None
    for x, s in ((-547, BARREL % "up"), (-546, BARREL % "north"), (-543, BARREL % "up"), (-542, HAY % "x")): b.p(x, F, z2 - 1, s)
    meta["shop"] = {"keeper": [-543.5, F, -786.5], "front": [-543.5, F, -790.5], "door": [-544.0, F, z1 - 1.5]}
    for x, z, s in ((-531, -785, BARREL % "up"), (-532, -785, BARREL % "north"), (-533, -785, BARREL % "up"), (-531, -786, BARREL % "west"), (-531, -793, HAY % "y"), (-532, -793, HAY % "x"), (-531, -792, HAY % "z"), (-538, -785, "minecraft:white_wool"), (-537, -785, "minecraft:brown_wool"), (-538, -793, BARREL % "up"), (-539, -793, BARREL % "south")): b.p(x, F, z, s)
    b.p(-532, F + 1, -785, BARREL % "north"); b.p(-531, F + 1, -793, HAY % "y"); b.p(-538, F + 1, -785, "minecraft:white_wool"); b.p(-537, F + 1, -785, "minecraft:white_carpet")
    # the chimney with the smoke that is seen from the keep
    cz = -790
    for y in range(F, 90): b.p(-539, y, cz, "minecraft:polished_blackstone_bricks") if y != F + 1 else b.p(-539, y, cz, "minecraft:polished_blackstone_bricks")
    b.p(-539, 90, cz, HAY % "y"); b.p(-539, 91, cz, "minecraft:campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]"); meta["smoke"] = [-539, 91, cz]
    for dx, dz in DIR.values(): b.p(-539 + dx, 90, cz + dz, "minecraft:polished_blackstone_brick_wall")
    for x, z in ((-544, -792), (-544, -787), (-535, -789)): b.p(x, r(x, z)[0] - 1, z, LAN % "true")


def well(b, meta):
    x, z = P.WELL
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if dx or dz: b.p(x + dx, F, z + dz, LOG % ("stripped_spruce_log", "x" if dz else "z") if not (dx and dz) else LOG % ("spruce_log", "y")); [b.p(x + dx, y, z + dz, "minecraft:cobbled_deepslate") for y in range(G - 3, G + 1)]
            if dx and dz: [b.p(x + dx, y, z + dz, LOG % ("spruce_log", "y")) for y in (F + 1, F + 2)]
    for y in range(G - 2, G + 1): b.p(x, y, z, "minecraft:water[level=0]")
    b.p(x, G - 3, z, "minecraft:cobbled_deepslate"); b.p(x, F, z, AIR)
    for dz in range(-2, 3):                                                    # a gable roof along z
        for i, dx in enumerate((-2, -1)): b.p(x + dx, F + 3 + i, z + dz, stairs("spruce_stairs", "east")); b.p(x - dx, F + 3 + i, z + dz, stairs("spruce_stairs", "west"))
        b.p(x, F + 5, z + dz, slab("spruce_slab")); b.p(x, F + 4, z + dz, "minecraft:spruce_planks" if abs(dz) == 1 else AIR)
        b.p(x, F + 4, z + dz, "minecraft:spruce_planks")
    for dz in (-1, 1):
        for dx in (-1, 0, 1): b.p(x + dx, F + 3, z + dz, "minecraft:spruce_planks")
    b.p(x, F + 3, z, LOG % ("stripped_spruce_log", "z")); b.p(x, F + 2, z, CHAIN % "y"); meta["bucket"] = [x + 0.5, F + 1.35, z + 0.5]; meta["well"] = [x, G, z]


def stable(b, meta):
    x1, z1, x2, z2 = P.STABLE; r = shed(b, x1, z1, x2, z2, "east", 82)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            b.p(x, G, z, "minecraft:coarse_dirt" if hsh(x, 2, z, 5618) < 0.6 else "minecraft:packed_mud"); t = r(x, z)[0]
            for y in range(F, t): b.p(x, y, z, AIR)
            if x in (x1, x1 + 6, x2) and z in (z1, (z1 + z2) // 2, z2) and not (x == x1 + 6 and z != z2 and z != z1): [b.p(x, y, z, LOG % ("spruce_log", "y")) for y in range(F, t)]
            elif z == z1: [b.p(x, y, z, STONEW if y == F else WOOD) for y in range(F, t)]
        b.p(x, r(x, z2)[0] - 1, z2, LOG % ("stripped_spruce_log", "x")) if x not in (x1, x1 + 6, x2) else None
    for x, z, y, a in ((-615, -842, 0, "y"), (-614, -842, 0, "x"), (-615, -841, 0, "z"), (-615, -842, 1, "x"), (-613, -842, 0, "y"), (-614, -842, 1, "y")): b.p(x, F + y, z, HAY % a)
    for z in (-840, -837):                                                     # stalls
        for x in range(x1, x1 + 5): b.p(x, F, z, FENCE)
    b.p(x1, F, -835, "minecraft:water_cauldron[level=3]"); b.p(x1, F, -838, "minecraft:composter[level=0]") if False else b.p(x1, F, -839, "minecraft:water_cauldron[level=2]")
    for z in range(-842, -834): b.p(x2 + 3, F, z, FENCE) if z not in (-839, -838) else None                                      # the hitching rail
    b.p(-610, r(-610, -838)[0] - 1, -838, LAN % "true")


def lights(b, meta):
    """lanterns on posts where the light of the houses, the braziers and the bonfire does not reach: every place inside the walls has at least 1"""
    for x, z in ((-611, -790), (-599, -790)): brazier(b, meta, x, z)
    brazier(b, meta, -573, -799); brazier(b, meta, -557, -813); brazier(b, meta, -550, -812); brazier(b, meta, -553, -834); brazier(b, meta, -538, -831, soul=True)
    for x, z in ((-600, -846), (-588, -830), (-545, -824), (-527, -834), (-519, -826), (-552, -792), (-588, -796), (-519, -845), (-518, -815)): post(b, x, z)
    X1, X2, Z1, Z2 = P.X1, P.X2, P.Z1, P.Z2; get = b.now; src = {q: power(s) for q, s in b.v.items() if power(s) and q[2] <= Z2 + 1 and q[0] >= X1}; L = flood(get, src); meta["posts_in"] = []
    feet = [(x, y, z) for x in range(X1 + 4, X2 - 3) for z in range(Z1, Z2 - 3) for y in [F] if clear(get(x, y, z), False) and clear(get(x, y + 1, z), False) and not clear(get(x, y - 1, z), False)]
    dark = [c for c in feet if not L.get(c)]; n = 0; free = {(c[0], c[2]) for c in feet}; X = P.PAD, P.DRILL
    feet = [c for c in feet if all((c[0] + i, c[2] + j) in free for i in (-1, 0, 1) for j in (-1, 0, 1)) and not any(r[0] <= c[0] <= r[2] and r[1] <= c[2] <= r[3] for r in X) and bare(get(c[0], G, c[2])) not in ('spruce_planks',)]
    while dark:                                                                # the place that lights the most of what is left
        C = sorted(((sum(abs(c[0] - d[0]) + abs(c[2] - d[2]) <= 13 for d in dark), c) for c in feet if c[0] % 2 == 0 and c[2] % 2 == 0 or len(dark) < 60), key=lambda q: (-q[0], q[1]))[:60:5]
        D = set(dark); best = max(((len(D & flood(get, {(c[0], F + 2, c[2]): 15}).keys()), c) for _, c in C), key=lambda q: (q[0], q[1])); feet = [c for c in feet if abs(c[0] - best[1][0]) + abs(c[2] - best[1][2]) > 3]
        x, y, z = best[1]; post(b, x, z); n += 1; meta["posts_in"].append([x, z]); flood(get, {(x, F + 2, z): 15}, False, L); dark = [c for c in dark if not L.get(c) and c != (x, y, z)]
        if n > 40: raise SystemExit("STOP: the light of the yard does not settle: %d cells %s" % (len(dark), sorted(set((c[0] // 6 * 6, c[2] // 6 * 6) for c in dark))))
    meta["light_posts"] = n


def snow(b, meta):
    """layers in patches on the open ground of the fortress, its walks and roofs; never where the light of a flame would melt them (> 9)"""
    src = {q: power(s) for q, s in b.v.items() if power(s)}; x, y, z = P.FIRE; src[(x, y, z)] = 15; L = flood(b.now, src, loose=True); n = 0; mix = PatchMix({"snow": 1}, 5620, 3.4); c = PatchMix._cdf[(5620, 3.4)]
    import bisect
    a = P.PAD
    for x in range(P.X1, P.X2 + 1):
        for z in range(P.Z1, P.Z2 + 1):
            y = max((q for q in range(F, 126) if b.now(x, q, z) != AIR), default=G); s = b.now(x, y, z); k = bare(s)
            if y > G and (k in ("lantern", "campfire", "soul_campfire", "iron_chain", "iron_bars", "hay_block") or any(t in k for t in ("fence", "_wall", "lantern", "banner", "_bed", "carpet", "candle"))): continue
            top = "_slab" not in s or "type=top" in s or "type=double" in s; top = top and ("_stairs" not in s or "half=top" in s)
            if not top or L.get((x, y + 1, z), 0) > 9 or a[0] <= x <= a[2] and a[1] <= z <= a[3]: continue
            v = bisect.bisect_left(c, mix.raw(x, 5, z)) / len(c); share = 0.62 if y == G else 0.72 if y > 88 else 0.5
            if P.DRILL[0] <= x <= P.DRILL[2] and P.DRILL[1] <= z <= P.DRILL[3]: share = 0.25
            if v < share: b.p(x, y + 1, z, SNOW % (2 if v < 0.3 * share and y == G else 1)); n += 1
    meta["snow"] = n


# ------------------------------------------------------------------ the road over the plain
def road(b, meta):
    S = b.S; R = P.road(S); surf, g = R["surf"], R["ground"]; x0, z0 = S.box[0], S.box[1]; line = R["line"]; n = len(line); gh = lambda x, z: int(g[z - z0, x - x0])
    near = {}                                                                  # every cell near the road: (distance, share of the way)
    for q in surf:
        k = min(range(n), key=lambda i: (line[i][0] - q[0]) ** 2 + (line[i][1] - q[1]) ** 2); near[q] = (0, k / n)
    q_ = deque(near); 
    while q_:
        c = q_.popleft(); d, t = near[c]
        if d >= 40 + 30 * min(1, max(0, (t - 0.4) / 0.5)): continue
        for dx, dz in DIR.values():
            m = (c[0] + dx, c[1] + dz)
            if m not in near and S.box[0] <= m[0] <= S.box[2] and S.box[1] <= m[1] <= S.box[3]: near[m] = (d + 1, t); q_.append(m)
    # banks and cuts: one to one beside the road; steep at the lip of the gorge
    trees = set()
    for (x, z), (d, t) in sorted(near.items()):
        if d == 0:
            v = surf[(x, z)]; mix = R_NEAR if hsh(x, 1, z, 5621) < min(1, max(0, (t - 0.35) / 0.4)) else R_FAR; top = v // 2 - 1
            for y in range(top + 1, max(gh(x, z) + 3, top + 6)):
                if S.get(x, y, z) not in (AIR, None): b.p(x, y, z, AIR)
            if v % 2: b.p(x, top + 1, z, slab("cobbled_deepslate_slab"))
            b.p(x, top, z, mix if not v % 2 else BANK)
            y = top - 1
            while y > gh(x, z) - 1: b.p(x, y, z, BANK); y -= 1
            if gh(x, z) == top and y == top - 1 and "water" in bare(S.get(x, y, z)): b.p(x, y, z, BANK)
        elif d <= 6 and z > P.Z2:
            k = min(((abs(x - a) + abs(z - c), surf[(a, c)]) for a in range(x - 6, x + 7) for c in range(z - 6, z + 7) if (a, c) in surf), default=None)
            if not k: continue
            f = k[1] // 2 - 1; hi, lo = f + 2 * (d - 1) + (1 if d > 1 else 0), f - (d - 1) - 0
            h = gh(x, z)
            if any("_log" in (S.get(x, h + j, z) or "") for j in (1, 2, 3)): continue                  # a tree beside the strip stays with its ground
            if h > hi and z > max(c[1] for c in P.LIP_CELLS): continue            # in the gorge of the Watch the road lies on a bank: its walls stay as they stand
            hi = max(hi, h - P.CUT)                                            # the limit of HQ holds on the sides too
            if h > hi:                                                         # ledges of the slope's own rock and earth, nothing hangs, nothing trickles
                for y in range(hi + 1, h + 3):
                    if S.get(x, y, z) not in (AIR, None) and not any(k_ in S.get(x, y, z) for k_ in ("leaves", "_log")): b.p(x, y, z, AIR)
                for y in range(hi, hi - 3, -1):
                    if bare(S.get(x, y, z)) in ("gravel", "sand", "air", "snow", "water"): b.p(x, y, z, ROCK)
                if bare(S.get(x, hi, z)) == "dirt" or "dirt" in bare(S.get(x, hi, z)): b.p(x, hi, z, "minecraft:coarse_dirt")
            elif h < lo:
                for y in range(h, lo + 1): b.p(x, y, z, BANK)
                for y in range(lo + 1, lo + 3):
                    if S.get(x, y, z) not in (AIR, None) and bare(S.get(x, y, z)) in SOFT: b.p(x, y, z, AIR)
    # trees that stood in the strip: the whole trunk goes and the leaves that hang on nothing
    strip = set(surf); logs = [(x, y, z) for x, z in strip for y in range(gh(x, z) + 1, gh(x, z) + 24) if "_log" in (S.get(x, y, z) or "")]; seen = set(logs); q_ = deque(logs)
    while q_:
        x, y, z = q_.popleft()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    m = (x + dx, y + dy, z + dz)
                    if m not in seen and "_log" in (S.get(*m) or ""): seen.add(m); q_.append(m)
    if seen:
        gone = set()
        for x, y, z in seen:
            for dx in range(-3, 4):
                for dy in range(-2, 4):
                    for dz in range(-3, 4):
                        m = (x + dx, y + dy, z + dz)
                        if "leaves" in (S.get(*m) or "") and m not in gone and not any("_log" in (S.get(m[0] + i, m[1] + j, m[2] + k) or "") and (m[0] + i, m[1] + j, m[2] + k) not in seen for i in range(-2, 3) for j in range(-2, 3) for k in range(-2, 3)): gone.add(m)
        for m in seen | gone: b.p(*m, AIR)
    meta["trees"] = len({(x, z) for x, y, z in seen})
    # the posts of the Watch: every 40 cells, by turns left and right; from each the lantern of the next is seen
    meta["posts"] = []; prev = None; ks = list(range(18, n - 8, P.STEP))
    for i, k0 in enumerate(ks):
        best = None
        for dk in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6):
            for side in ((1, -1) if i % 2 else (-1, 1)):
                k = k0 + dk
                if not 2 <= k < n - 3: continue
                (ax, az), (cx, cz) = line[max(0, k - 3)], line[min(n - 1, k + 3)]; ux, uz = cx - ax, cz - az; l = math.hypot(ux, uz); x, z = round(line[k][0] - uz / l * 3 * side), round(line[k][1] + ux / l * 3 * side)
                if (x, z) in surf or near.get((x, z), (9,))[0] not in (1, 2): continue
                y = max(v for v in range(60, 110) if bare(b.now(x, v, z)) not in SOFT and not any(t_ in bare(b.now(x, v, z)) for t_ in ("leaves", "_log"))) + 1
                if any(bare(b.now(x, y + j, z)) not in SOFT for j in range(5)): continue
                if prev and not any(ray(b.now, (prev[0] + 0.5 + i, prev[1] + 1.62, prev[2] + 0.5 + j), (x + 0.5, y + 4.3, z + 0.5)) for i, j in DIR.values()): continue
                best = (x, y, z, side, (ux / l, uz / l)); break
            if best: break
        if not best: raise SystemExit("STOP: no place for the post %d of the road (cell %d) in sight of the one before" % (i, k0))
        x, y, z, side, (ux, uz) = best
        for j, s in enumerate((BWALL, BWALL, FENCE, FENCE, LAN % "false")): b.p(x, y + j, z, s)
        if i % 2 == 0:                                                         # the sign of the Watch, across the way: seen by those who come from the south
            face = min(DIR, key=lambda d: DIR[d][0] * ux + DIR[d][1] * uz); fx, fz = DIR[face]
            if bare(b.now(x + fx, y + 3, z + fz)) in SOFT and bare(b.now(x + fx, y + 2, z + fz)) in SOFT: b.p(x + fx, y + 3, z + fz, banner(face))
            else: raise SystemExit("STOP: no room for the banner of post %d" % i)
        meta["posts"].append([x, y, z]); prev = (x, y, z)
    meta["road"] = [[x, z, surf[(x, z)] / 2] for x, z in line]; views(b, meta, line, near, gh)
    # snow on the plain: 10 % at the ridge, 70 % before the Post, thinning out 28 to 40 cells from the road
    import bisect
    mix = PatchMix({"snow": 1}, 5622, 4.2); c = PatchMix._cdf[(5622, 4.2)]; cnt = tot = 0; src = {q: 15 for q, s in b.v.items() if bare(s) == "lantern" and q[2] > P.Z2}; L = flood(b.now, src, loose=True)
    for (x, z), (d, t) in near.items():
        if z <= P.Z2 or z < -779: continue
        y = gh(x, z) if (x, gh(x, z), z) not in b.v or d else None
        y = max((q for q in range(60, 112) if bare(b.now(x, q, z)) not in SOFT and not any(k in bare(b.now(x, q, z)) for k in ("leaves", "_log"))), default=None); 
        if y is None: continue
        s = b.now(x, y, z); a = b.now(x, y + 1, z); k = bare(s)
        if k in ("water", "ice", "lava") or any(t_ in k for t_ in ("slab", "stairs", "fence", "_wall", "lantern", "hay", "trapdoor", "banner", "log", "planks")) or L.get((x, y + 1, z), 0) > 9: continue
        share = 0.10 + 0.60 * min(1, max(0, (t - 0.05) / 0.85)); w_ = 28 + 28 * min(1, max(0, (t - 0.4) / 0.5)); share *= 1 if d <= w_ else max(0, (w_ + 12 - d) / 12.0); tot += d <= 20; v = bisect.bisect_left(c, mix.raw(x, 5, z)) / len(c)
        if v < share and (bare(a) in SOFT) and bare(b.now(x, y + 2, z)) in SOFT:
            if bare(b.now(x, y + 2, z)) in ("tall_grass", "large_fern"): b.p(x, y + 2, z, AIR)
            two = v < 0.25 * share and d > 2; b.p(x, y + 1, z, SNOW % (2 if two else 1)); cnt += d <= 20
            if k in ("grass_block", "podzol", "mycelium"): b.p(x, y, z, "minecraft:dirt" if two else "minecraft:%s[snowy=true]" % k)      # under two layers the game turns grass into dirt by itself
    meta["road_snow"] = [cnt, tot]


def ray(get, a, c):
    """is the straight line from a to c free of full blocks?"""
    n = int(math.dist(a, c) * 5)
    for i in range(1, n - 3):
        q = [a[j] + (c[j] - a[j]) * i / n for j in range(3)]; s = bare(get(*(math.floor(v) for v in q)))
        if s not in SOFT and s not in ("lantern", "spruce_fence", "polished_blackstone_wall") and "banner" not in s: return False
    return True


def views(b, meta, line, near, gh):
    """three points beside the road, nothing to take but hay: an overturned cart, a ring of stones without fire, a row of low mounds with stakes"""
    n = len(line); meta["views"] = {}
    def spot(share, side, w, l):
        """a level place w x l round a point beside the road"""
        k0 = int(share * n); best = None
        for dk in range(-14, 15):
            for off in range(abs(side), abs(side) + 7):
                k = min(max(3, k0 + dk), n - 4); (ax, az), (cx, cz) = line[k - 3], line[k + 3]; ux, uz = cx - ax, cz - az; u = math.hypot(ux, uz); s = 1 if side > 0 else -1
                x, z = round(line[k][0] - uz / u * off * s), round(line[k][1] + ux / u * off * s); alongx = abs(ux) >= abs(uz); hw, hl = (l // 2, w // 2) if alongx else (w // 2, l // 2)
                C = [(x + i, z + j) for i in range(-hw, hw + 1) for j in range(-hl, hl + 1)]
                if any(c not in near or near[c][0] < 2 or (c[0], gh(*c), c[1]) in b.v or bare(b.now(c[0], gh(*c) + 1, c[1])) not in SOFT or bare(b.now(c[0], gh(*c) + 3, c[1])) not in SOFT for c in C): continue
                H = [gh(*c) for c in C]; c = (max(H) - min(H)) * 10 + abs(dk) + 2 * (off - abs(side)) + sum(h_ != sorted(H)[len(H) // 2] for h_ in H) * 0.4
                if best is None or c < best[0]: best = (c, x, z, alongx, sorted(H)[len(H) // 2])
        if not best: raise SystemExit("STOP: no place for a point of view at %.2f of the road" % share)
        return best[1:]
    def lay(x, y, z, s):
        for v in range(gh(x, z) + 1, y): b.p(x, v, z, BANK)
        b.p(x, y, z, s)
    # the cart on its side, the hay fallen out
    x, z, ax, h = spot(*P.VIEWS["cart"], 5, 7); y = h + 1; meta["views"]["cart"] = [x, y, z]; E = lambda i, j: (x + (j if ax else i), z + (i if ax else j)); axis = "x" if ax else "z"
    for j in range(-1, 3):
        for v in (0, 1): X, Z = E(0, j); lay(X, y + v, Z, "minecraft:spruce_planks") if not (j == 2 and v) else None
    for j in (-1, 2): X, Z = E(1, j); lay(X, y, Z, slab("spruce_slab"))
    side = ("south", "north") if ax else ("east", "west")
    for j in (0, 1): X, Z = E(-1, j); lay(X, y + 1, Z, trap(side[1], "bottom", "true")) if j == 0 else lay(X, y, Z, trap(side[1], "bottom", "true"))
    X, Z = E(0, -2); lay(X, y, Z, "minecraft:stripped_spruce_log[axis=%s]" % axis); X, Z = E(0, -3); lay(X, y, Z, FENCE)
    hay = []
    for (i, j), a in (((1, 0), "x"), ((2, 1), "z"), ((2, -1), "y")): X, Z = E(i, j); lay(X, gh(X, Z) + 1, Z, HAY % a); hay.append([X, gh(X, Z) + 1, Z])
    meta["cart_hay"] = hay
    # the ring: a cold hearth, five seats, nobody
    x, z, ax, h = spot(*P.VIEWS["ring"], 9, 9); y = h + 1; meta["views"]["ring"] = [x, y, z]
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1): lay(x + dx, gh(x + dx, z + dz) + 1, z + dz, slab("cobbled_deepslate_slab" if hsh(x + dx, 1, z + dz, 5623) < 0.5 else "blackstone_slab")) if dx or dz else b.p(x, gh(x, z), z, "minecraft:coarse_dirt")
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.4; X, Z = x + round(3.4 * math.cos(a)), z + round(3.4 * math.sin(a)); lay(X, gh(X, Z) + 1, Z, "minecraft:stripped_spruce_log[axis=%s]" % ("x" if abs(math.sin(a)) > 0.7 else "z"))
    # eleven mounds and stakes; on the last stake a helmet
    x, z, ax, h = spot(*P.VIEWS["mounds"], 3, 31); meta["mounds"] = []
    for i in range(11):
        X, Z = (x - 15 + 3 * i, z) if ax else (x, z - 15 + 3 * i); dx, dz = (0, 1) if ax else (1, 0)
        for k in (0, 1): y = gh(X + dx * k, Z + dz * k) + 1; b.p(X + dx * k, y, Z + dz * k, "minecraft:cobbled_deepslate_slab[type=bottom,waterlogged=false]" if hsh(X, k, Z, 5624) < 0.35 else "minecraft:spruce_slab[type=bottom,waterlogged=false]" if False else "minecraft:mud_brick_slab[type=bottom,waterlogged=false]")
        y = gh(X - dx, Z - dz) + 1; b.p(X - dx, y, Z - dz, FENCE); meta["mounds"].append([X - dx, y, Z - dz])
    meta["views"]["mounds"] = [x, h + 1, z]


# ------------------------------------------------------------------ all of it
def people(meta):
    meta["people"] = {
        "asgerd": {"day": [-578.5, F, -843.5, 0], "after": [-556.5, F, -844.5, 45]}, "sigrid": {"day": [-526.5, F, -844.5, 90]}, "ulf": {"day": [-602.5, F, -781.5, 90]},
        "berg": {"day": [-580.5, P.FLOORS[-1] + 1, -835.5, 0]}, "egil": {"day": [-565.5, F, -809.5, 180], "night": [-507.5, F, -814.5, 90]}, "bruno": {"day": [-543.5, F, -845.5, 0]}, "knut": {"day": [-543.5, F, -786.5, 180]}}


def build(write=False):
    S = P.Before(); b = W(S, "post"); meta = {"braziers": [], "fire": list(P.FIRE), "platform": [P.X1, P.Z1, P.X2, P.Z2], "g": G}
    platform(b, meta); ramparts(b, meta); keep(b, meta); yard(b, meta); chapel(b, meta); infirmary(b, meta); forge(b, meta); barrack(b, meta); drill(b, meta); shop(b, meta); well(b, meta); stable(b, meta); lights(b, meta); people(meta)
    road(b, meta); join(b); snow(b, meta)
    for q in b.v:
        if not S.inside(*q): raise SystemExit("out of the box: %s" % (q,))
    return b, meta


def picture(b, meta):
    """docs/reports/T-056/post_plan.png: the fortress from above, 7 px a block, with the names of the houses; the road under it, 2 px"""
    from PIL import Image, ImageDraw, ImageFont
    try: font, small = (ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s) for s in (15, 12))
    except OSError: font = small = ImageFont.load_default()
    COL = {"snow": (238, 242, 246), "snow_block": (225, 232, 238), "lantern": (255, 214, 92), "campfire": (255, 140, 40), "soul_campfire": (70, 210, 220), "water": (60, 110, 200), "gravel": (150, 145, 142), "coarse_dirt": (120, 88, 62), "packed_mud": (142, 106, 80), "grass_block": (106, 128, 78), "hay_block": (206, 172, 40)}
    def col(s, y):
        n = bare(s)
        if n in COL: c = COL[n]
        elif "leaves" in n: c = (58, 84, 58)
        elif any(k in n for k in ("spruce", "dark_oak", "barrel")): c = (122, 92, 56)
        elif "deepslate_tile" in n: c = (62, 62, 72)
        elif any(k in n for k in ("blackstone",)): c = (52, 48, 56)
        elif "deepslate" in n: c = (92, 92, 98)
        elif any(k in n for k in ("stone", "andesite", "tuff", "granite", "diorite")): c = (128, 128, 126)
        else: c = (112, 122, 92)
        f = 0.86 + min(0.34, max(-0.1, (y - 78) * 0.011)); return tuple(min(255, int(v * f)) for v in c)
    top = {}
    for (x, y, z), s in b.v.items():
        if s != AIR and (x, z) not in top or s != AIR and y > top[(x, z)][0]: top[(x, z)] = (y, s)
    g, _ = b.S.ground(); x0, z0 = b.S.box[0], b.S.box[1]
    def at(x, z):
        y = int(g[z - z0, x - x0])
        for v in range(min(126, max(top.get((x, z), (0,))[0], y + 12)), y - 6, -1):
            if b.now(x, v, z) != AIR: return b.now(x, v, z), v
        return AIR, y
    k = 7; X1, X2, Z1, Z2 = P.X1 - 2, P.X2 + 2, P.Z1, P.Z2 + 8; w1, h1 = (X2 - X1 + 1) * k, (Z2 - Z1 + 1) * k; k2 = 2.6; bx = b.S.box; w2, h2 = int((bx[2] - bx[0] + 1) * k2), int((bx[3] - bx[1] + 1) * k2); I = Image.new("RGB", (max(w1, w2) + 40, h1 + h2 + 110), (246, 244, 240)); d = ImageDraw.Draw(I)
    d.text((20, 10), "Чёрный Пост сверху (север вверху, 1 клетка = %d px): x %d…%d, z %d…%d" % (k, X1, X2, Z1, Z2), fill=(20, 20, 20), font=font)
    for x in range(X1, X2 + 1):
        for z in range(Z1, Z2 + 1): s, y = at(x, z); a, c = 20 + (x - X1) * k, 36 + (z - Z1) * k; d.rectangle((a, c, a + k - 1, c + k - 1), fill=col(s, y))
    def lab(t, x, z, f=small):
        a, c = 20 + (x - X1) * k, 36 + (z - Z1) * k; w = d.textlength(t, font=f); d.rectangle((a - w / 2 - 3, c - 8, a + w / 2 + 3, c + 9), fill=(255, 255, 255)); d.text((a - w / 2, c - 7), t, fill=(150, 20, 20), font=f)
    mid = lambda r: ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    for t, r in (("Донжон", P.KEEP), ("Станция клети", P.YARD), ("Часовня", P.CHAPEL), ("Лазарет", P.INFIRM), ("Кузня", P.FORGE), ("Казарма", P.BARRACK), ("Плац", P.DRILL), ("Костёр 23", P.PAD), ("Интендантство", P.SHOP), ("Сеновал", P.STABLE)): lab(t, *mid(r))
    lab("Колодец", P.WELL[0], P.WELL[1] + 4); lab("Ворота", -605, -776); d.text((20 + 90 * k, 14), "Стена (z −850)", fill=(90, 90, 90), font=small)
    y0 = 36 + h1 + 14; d.text((20, y0), "Дорога Предстенья: %d клеток, столбы — жёлтые точки, точки вида — красные" % len(meta["road"]), fill=(20, 20, 20), font=font); y0 += 24
    M = Image.new("RGB", (bx[2] - bx[0] + 1, bx[3] - bx[1] + 1))
    for x in range(bx[0], bx[2] + 1):
        for z in range(bx[1], bx[3] + 1): M.putpixel((x - bx[0], z - bx[1]), col(*at(x, z)))
    I.paste(M.resize((w2, h2), Image.NEAREST), (20, y0)); f = lambda x, z: (20 + (x - bx[0] + 0.5) * k2, y0 + (z - bx[1] + 0.5) * k2)
    d.line([f(x, z) for x, z, _ in meta["road"]], fill=(230, 120, 40), width=2)
    for x, y, z in meta["posts"]: a, c = f(x, z); d.ellipse((a - 4, c - 4, a + 4, c + 4), fill=(255, 216, 60), outline=(60, 50, 10))
    for x, y, z in meta["views"].values(): a, c = f(x, z); d.ellipse((a - 5, c - 5, a + 5, c + 5), fill=(210, 40, 40))
    os.makedirs(os.path.join(P.ROOT, "docs/reports/T-056"), exist_ok=True); I.save(os.path.join(P.ROOT, "docs/reports/T-056/post_plan.png"))


def main():
    b, meta = build(True); P.checks(b.S); b.write_placements(os.path.join(P.OUT, "post.txt")); json.dump(meta, open(os.path.join(P.OUT, "post.json"), "w", encoding="utf-8"), ensure_ascii=False); picture(b, meta)
    print("post: %d blocks; the road %d cells, %d posts, snow on %d of %d cells beside it; the fortress: %d posts added for light, snow on %d cells" % (len(b.v), len(meta["road"]), len(meta["posts"]), *meta["road_snow"], meta["light_posts"], meta["snow"]))
    if "--blocks" in sys.argv: return
    import post_dp; post_dp.run(meta)


if __name__ == "__main__": main()
