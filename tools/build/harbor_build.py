#!/usr/bin/env python3
"""T-045: the blocks of the Rotting Harbor (Р2): the streets, the quay, the warehouses with the anchor, the piers, the ships, the houses, the
chapel, the lighthouse, the grotto of the Fisher with its channel, the islets with the colossus, the sword on the cape. Run by
tools/build/harbor_step.sh.

  python3 tools/build/harbor_build.py     -> server/build/r2/harbor.txt (tools/blockwriter.sh apply), harbor.json (the points: datapack, tests,
                                             bot, shots), templates structure/harbor/*.nbt, then harbor_dp.run
Only blocks are written, every decision is made from harbor_before.npz and ground.npz: a repeat writes the same."""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import connect, harbor_colossus as COLO
import harbor_plan as P
from harbor_plan import AIR, WATER, SEA, gh, wet
from castle_build import PatchMix, vnoise3
from lib import B, Mix, h as hsh, stairs, slab, lantern
WALL = PatchMix({"spruce_planks": 58, "dark_oak_planks": 34, "mangrove_planks": 8}, 4520)
BASE = PatchMix({"mossy_cobblestone": 52, "cobblestone": 40, "mossy_stone_bricks": 8}, 4521)
QUAY = PatchMix({"cobblestone": 46, "mossy_stone_bricks": 26, "mossy_cobblestone": 14, "stone_bricks": 14}, 4522)
ROAD = PatchMix({"cobblestone": 50, "gravel": 20, "mossy_cobblestone": 20, "andesite": 10}, 4523)
DECK = PatchMix({"spruce_planks": 72, "dark_oak_planks": 28}, 4524)
HULL = PatchMix({"dark_oak_planks": 62, "spruce_planks": 30, "mangrove_planks": 8}, 4525)
TOWR = PatchMix({"stone_bricks": 58, "cracked_stone_bricks": 14, "calcite": 20, "mossy_stone_bricks": 8}, 4526)
VAULT = PatchMix({"mossy_cobblestone": 30, "cobbled_deepslate": 30, "deepslate_bricks": 25, "cracked_deepslate_bricks": 15}, 4527)
BLADE = PatchMix({"polished_andesite": 62, "andesite": 38}, 4528)
OPP = {"north": "south", "south": "north", "west": "east", "east": "west"}; DIR = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
LOG = "minecraft:stripped_spruce_log[axis=%s]"; PILE = "minecraft:stripped_dark_oak_log[axis=y]"; FENCE = "minecraft:spruce_fence"; CHAIN = "minecraft:iron_chain[axis=%s,waterlogged=%s]"
BARREL = "minecraft:barrel[facing=%s,open=false]"; LOOT = '{LootTable:"last_ember:chests/r2/common"}'
PLANTS = ("short_grass", "fern", "tall_grass", "seagrass", "tall_seagrass", "kelp", "kelp_plant", "bush", "dead_bush", "leaf_litter")
JOURNAL = ["«Чёрная Каракка», капитан Рейн, соль и железо, курс на северо-запад. Не вернулась. Жена приходит каждый день.",
           "Старики говорят: вода из озера в горе раньше уходила в море под горой. Русло сухое, но арка цела, у южной дороги.",
           "Подняли якорь со дна. Четверо, что тянули, отказались его отпускать."]
HOLD_NOTE = ["Из горы принесли камень. Чёрный, с кулак. Кто его нёс, тот шёл всё медленнее.", "Велели выбросить за борт. Кто нёс, тот и выбросил. Вместе с собой."]
NAMES = ["Торбьёрн", "Гейра", "Старый Эйнар", "Тови", "Бригта", "Юнга Кай"]; CREED = ["", "Море помнит имена.", "Мы — нет.", ""]


def book(title, author, pages):
    q = lambda t: json.dumps(t, ensure_ascii=False)
    return '{Book:{id:"minecraft:written_book",count:1,components:{"minecraft:written_book_content":{title:{raw:%s},author:%s,pages:[%s]}}}}' % (q(title), q(author), ",".join("{raw:%s}" % q(p) for p in pages))
def lectern(face, bk): return "minecraft:lectern[facing=%s,has_book=true,powered=false]" % face + bk
def sign(kind, tail, L, color="black"): return "minecraft:%s[%s,waterlogged=false]" % (kind, tail) + '{front_text:{color:"%s",messages:[%s]},is_waxed:1b}' % (color, ",".join(json.dumps(t, ensure_ascii=False) for t in L))


class W(B):
    """the model over the natural ground"""
    def __init__(self, S): super().__init__("harbor"); self.S = S; self.own = set()
    def p(self, x, y, z, s): self.v[(x, y, z)] = s if isinstance(s, str) else s.at(x, y, z)
    def now(self, x, y, z): return self.v.get((x, y, z)) or self.S.get(x, y, z) or AIR
    def solid(self, x, y, z): s = self.now(x, y, z).split("[")[0][10:]; return s not in ("air", "cave_air", "water", "kelp", "kelp_plant") and s not in PLANTS
    def box(self, x1, y1, z1, x2, y2, z2, s):
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                for z in range(z1, z2 + 1): self.p(x, y, z, s)
    def clear(self, x, z, f, n=3):
        """air over the feet up to over the old ground"""
        for y in range(f, max(gh(x, z) + 3, f + n)): self.p(x, y, z, AIR)
    def under(self, x, z, y, s):
        """solid from y down to the natural ground (or the sea floor)"""
        while y > P.BOX[4] and (y > gh(x, z) or not self.solid(x, y, z)): self.p(x, y, z, s); y -= 1
    def pile(self, x, z, y, s=PILE):
        while y > gh(x, z): self.p(x, y, z, s); y -= 1


# ------------------------------------------------------------------ the streets
def streets(b, meta):
    mid, lane, al = P.streets(); fl = P.floors(lane)
    for (x, z), f in lane.items():
        q = math.floor(f); half = f != q
        if half: b.p(x, q, z, slab("cobblestone_slab" if hsh(x, 1, z, 11) < 0.6 else "mossy_cobblestone_slab")); b.p(x, q - 1, z, P.ROCK)
        else: b.p(x, q - 1, z, ROAD)
        b.under(x, z, q - 2, P.ROCK); b.clear(x, z, q + (1 if half else 0), 4)
    done = set(lane)
    for n, a in al.items():
        for x, z, f, face in a["cells"]:
            for k in (0, 1):
                c = (x + a["side"][0] * k, z + a["side"][1] * k)
                if c in done: continue
                done.add(c); b.p(c[0], f - 1, c[1], stairs("cobblestone_stairs" if hsh(c[0], f, c[1], 12) < 0.55 else "mossy_cobblestone_stairs", face) if face else ROAD); b.under(c[0], c[1], f - 2, P.ROCK); b.clear(c[0], c[1], f, 4)
    # beside a lane: a kerb where the ground falls away, so that nothing hangs
    for (x, z) in list(done):
        f = lane.get((x, z)); 
        if f is None: continue
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = (x + dx, z + dz)
                if c in done: continue
                t = math.floor(f) - 1
                if gh(*c) < t: b.p(c[0], t, c[1], BASE); b.under(c[0], c[1], t - 1, P.ROCK); b.clear(c[0], c[1], t + 1, 3)
                elif gh(*c) >= math.floor(f) + 1: b.p(c[0], math.floor(f), c[1], BASE)
    meta["streets"] = {n: [[x, z, f] for x, z, f in c] for n, c in mid.items()}; meta["alleys"] = {n: [[x, z, f] for x, z, f, _ in a["cells"]] for n, a in al.items()}; meta["floors"] = fl
    b.own |= done; return lane, fl


def quay(b, meta):
    x1, z1, x2, z2 = P.QUAY
    for x in range(x1, x2 + 2):
        for z in range(z1, z2 + 1):
            if x == x2 + 1 and (P.MID[1] <= z <= P.MID[3]): continue
            b.p(x, P.Q, z, QUAY); b.under(x, z, P.Q - 1, BASE if x == x1 else P.ROCK); b.clear(x, z, 64, 4)
    for z in range(z1, z2 + 1):                                               # the wall that holds the hill behind it
        x = x2 + 2
        if not (P.MID[1] <= z <= P.MID[3]) and not (P.OFFICE[1] <= z <= P.OFFICE[3]) and z not in (149, 150, 151, 186, 187):
            for y in range(64, gh(x, z) + 1): b.p(x, y, z, BASE)
            b.clear(x, z, max(64, gh(x, z) + 1), 1)
    for z in range(z1 + 1, z2, 6):                                            # bollards
        if hsh(1, 2, z, 13) < 0.8 and z not in (151, 152, 165, 166, 184, 185): b.p(x1, 64, z, "minecraft:cobblestone_wall")
    for za in (151, 165, 184):                                                # slipways: out of the water without a ladder
        for z in (za, za + 1): b.p(x1 - 1, 62, z, QUAY); b.under(x1 - 1, z, 61, BASE); b.p(x1, 63, z, stairs("cobblestone_stairs", "east")); b.p(x1, 62, z, BASE)
    for x, y, z, s in ((-1247, 64, 172, BARREL % "up"), (-1246, 64, 172, BARREL % "north"), (-1246, 65, 172, BARREL % "up"), (-1250, 64, 157, "minecraft:cobweb"), (-1246, 64, 189, "minecraft:mangrove_roots[waterlogged=false]"), (-1251, 64, 179, "minecraft:cobblestone_wall")): b.p(x, y, z, s)
    meta["quay"] = [-1247.5, 64, 150.5]; meta["quay_s"] = [-1247.5, 64, 187.5]; meta["slip"] = [[x1 - 0.5, 63, z + 0.5] for z in (151, 165, 184)]


def piers(b, meta):
    for x1, z1, x2, z2 in (P.PIER1, P.PIER2):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1): b.p(x, 63, z, DECK); b.clear(x, z, 64, 3)
            for z in (z1, z2):
                b.p(x, 62, z, LOG % "x") if (x - x1) % 4 else b.pile(x, z, 62)
                if (x - x1) % 4 == 0 and x > x1 + 2: b.p(x, 64, z, PILE) if (x - x1) % 8 == 0 else b.p(x, 64, z, FENCE)
        for z in range(z1 + 1, z2):
            for x in range(x1, x2 + 1, 4): b.p(x, 62, z, LOG % "z")
    for x in (-1262, -1261, -1260): b.p(x, 62, 145, DECK)                      # a landing at the water beside the main pier, its two piles
    for x in (-1262, -1260): b.pile(x, 145, 61)
    b.p(-1261, 63, 146, stairs("spruce_stairs", "south"))
    for x in (-1266, -1265): b.p(x, 62, 171, DECK); b.pile(x, 171, 61)
    b.p(-1265, 63, 170, stairs("spruce_stairs", "north")); b.p(-1266, 63, 170, stairs("spruce_stairs", "north"))
    for k, (x1, z1, x2, z2) in enumerate(P.SUNK):                              # these two went under: the far end deeper, boards missing
        for x in range(x1, x2 + 1):
            y = 61 if x > x1 + 7 else 60
            for z in range(z1, z2 + 1):
                if hsh(x, k, z, 14) > 0.24 and y > gh(x, z): b.p(x, y, z, DECK)
            for z in (z1, z2):
                if (x - x1) % 4 == 0: b.pile(x, z, 62 + (hsh(x, 3, z, 15) < 0.6) + (hsh(x, 4, z, 15) < 0.3))
    for z in (186, 189): b.pile(-1255, z, 63); b.pile(-1254, z + 8 - 4 * (z == 189), 62)
    meta["pier_end"] = [P.PIER1[0] + 1.5, 64, 148.0]; meta["pier2_end"] = [P.PIER2[0] + 1.5, 64, 169.0]
    meta["boats"] = [[x, 62.6, z, 90.0] for x, z in P.BOATS]


# ------------------------------------------------------------------ the warehouses
def gable(b, x1, z1, x2, z2, y, along, stair, full, ov=1, hole=0.0, salt=0, pitch=1, ends=None, keep=None):
    """a gable roof over the box, its ridge along `along` ("x" or "z"); half pitch = slabs; holes by the noise; `ends` fills the gables"""
    a1, a2, w1, w2 = (x1, x2, z1, z2) if along == "x" else (z1, z2, x1, x2); lo, hi = w1 - ov, w2 + ov; n = (hi - lo + 1) // 2; top = {}
    at = lambda a, yy, w, s: b.p(a, yy, w, s) if along == "x" else b.p(w, yy, a, s)
    up, dn = ("south", "north") if along == "x" else ("east", "west")
    for w in range(lo, hi + 1):
        k = min(w - lo, hi - w); mid = (hi - lo) % 2 == 0 and k == n
        yy = y + (k if pitch == 1 else k // 2); top[w] = yy
        for a in range(a1 - ov, a2 + ov + 1):
            if hole and vnoise3(a, 3, w, 2.6, 4540 + salt) < hole and not (keep and keep(a, w)): continue
            if pitch == 1: s = full if mid else stairs(stair, up if w - lo < hi - w else dn)
            else: s = slab(stair, "top" if k % 2 else "bottom")
            at(a, yy, w, s)
            if mid and pitch == 1: at(a, yy + 1, w, slab(stair.replace("_stairs", "_slab")))
        if ends is not None and w1 <= w <= w2:
            for a in (a1, a2):
                for q in range(y, yy): at(a, q, w, ends)
    return max(top.values())


def window(b, x, y, z, meta, inner):
    """a window of dirty green glass 2 x 2 (z - 1 .. z, y .. y + 1) with the place of the light behind it, under a chain; the glow beside it"""
    ix = x + inner[0]
    for k in (0, 1):
        for j in (0, 1): b.p(x, y + j, z - k, "minecraft:green_stained_glass"); b.p(ix, y + j, z - k, AIR)
    b.p(ix, y + 1, z, CHAIN % ("y", "false")); b.p(ix, y + 2, z, LOG % "x"); meta.setdefault("lamps", []).append([ix, y, z])


def shell(b, x1, z1, x2, z2, y1, y2, wall=WALL, post=4):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            e = x in (x1, x2) or z in (z1, z2)
            for y in range(y1, y2 + 1):
                if e:
                    corner = (x in (x1, x2)) + (z in (z1, z2)) == 2 or (x in (x1, x2) and (z - z1) % post == 0) or (z in (z1, z2) and (x - x1) % post == 0)
                    b.p(x, y, z, LOG % "y" if corner else BASE if y == y1 else wall)
                else: b.p(x, y, z, AIR)


def small_warehouse(b, r, k, meta):
    """on piles before the quay: the upper floor at 64, a shallow flooded one under it (floor 60), steps between them"""
    x1, z1, x2, z2 = r; f = 64
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            e = x in (x1, x2) or z in (z1, z2); b.p(x, 63, z, DECK); b.p(x, 60, z, HULL)
            for y in (61, 62): b.p(x, y, z, WALL if e and hsh(x, y, z, 16) > 0.12 else WATER)
            if (x - x1) % 4 == 0 and (z - z1) % 4 == 0 or (x in (x1, x2) and z in (z1, z2)): b.pile(x, z, 59)
            if e and (x - x1) % 4 == 0 and z in (z1, z2): b.p(x, 61, z, PILE); b.p(x, 62, z, PILE)
    shell(b, x1, z1, x2, z2, f, 69); dz = (z1 + z2) // 2
    for z in (dz, dz + 1):
        for y in range(f, f + 3): b.p(x2, y, z, AIR)
    # the steps down along the south wall: 64 -> 61
    sz = z2 - 1
    for i, x in enumerate((x1 + 5, x1 + 4, x1 + 3)):
        for y in range(61 + 3 - i, 64): b.p(x, y, sz, AIR if y > 62 else WATER)
        b.p(x, 63 - i, sz, "minecraft:spruce_stairs[facing=east,half=bottom,shape=straight,waterlogged=%s]" % ("true" if 63 - i < 63 else "false"))
        if 62 - i > 60: b.p(x, 62 - i, sz, HULL)
        b.p(x, 63, sz, AIR) if i else None
    b.p(x1 + 2, 63, sz, AIR); b.p(x1 + 1, 63, sz, AIR)
    for q in range(x1 + 1, x1 + 5): b.p(q, 64, sz - 1, FENCE)
    ridge = gable(b, x1, z1, x2, z2, 70, "x", "deepslate_tile_stairs", "minecraft:deepslate_tiles", hole=0.24, salt=k, ends=WALL)
    for x in range(x1 + 4, x2, 4): b.box(x, 69, z1 + 1, x, 69, z2 - 1, LOG % "z")
    window(b, x1, 66, z1 + 3, meta, (1, 0)); window(b, x1, 66, z2 - 4, meta, (1, 0))
    for x, y, z, s in ((x2 - 1, 64, z1 + 1, BARREL % "up" + LOOT), (x2 - 2, 64, z1 + 1, BARREL % "north"), (x2 - 1, 65, z1 + 1, BARREL % "west"), (x1 + 1, 64, z1 + 1, "minecraft:cobweb"), (x1 + 6, 64, z1 + 1, BARREL % "up"), (x1 + 7, 64, z1 + 1, "minecraft:hay_block[axis=x]"),
                       (x1 + 2, 68, z2 - 1, "minecraft:cobweb"), (x1 + 1, 61, z1 + 1, "minecraft:barrel[facing=up,open=false]"), (x1 + 2, 61, z1 + 1, "minecraft:mangrove_roots[waterlogged=true]"), (x2 - 1, 61, z2 - 2, "minecraft:mangrove_roots[waterlogged=true]")): b.p(x, y, z, s)
    meta.setdefault("barrels", []).append([x2 - 1, 64, z1 + 1]); meta.setdefault("small", []).append({"in": [x1 + 7.5, 64, dz + 0.5], "door": [x2 + 1.5, 64, dz + 0.5], "low": [x1 + 1.5, 61, sz + 0.5], "box": [x1, 60, z1, x2, ridge, z2]})


def chain_cells(i):
    """ring i: up from the ring, along x to the anchor, along z to its arm"""
    (x, z), (ax, az) = P.RINGS[i], P.ANCHOR; y = 58; dz = 1 if az > z else -1; end = az - dz * 2; out = [(x, q, z, "y") for q in range(55, y)] + [(x, y, z, "y")]
    dx = 1 if ax > x else -1
    out += [(q, y, z, "x") for q in range(x + dx, ax, dx)] + [(ax, y, q, "z") for q in range(z, end, dz)]
    return out


def leash_cells(i):
    (x, z) = P.RINGS[i]; dx = 1 if x < P.ANCHOR[0] - 3 else -1; return [(x + dx, 54, z, "x")]


def anchor_model(y0):
    """7 high, in the plane x = ANCHOR: {(x, y, z): state}; y0 = its lowest level"""
    ax, az = P.ANCHOR; c = {}; T = "minecraft:brown_terracotta"
    m = lambda y, z, s: T if hsh(2, y - y0, z, 17) < 0.26 else s
    D, K = "minecraft:deepslate[axis=y]", "minecraft:polished_blackstone"
    for y in range(1, 6): c[(ax, y0 + y, az)] = m(y0 + y, az, D)
    for z in range(az - 2, az + 3): c[(ax, y0 + 5, z)] = m(y0 + 5, z, K)
    for z in range(az - 2, az + 3): c[(ax, y0, z)] = m(y0, z, D)
    for s in (-1, 1):
        c[(ax, y0 + 1, az + 3 * s)] = m(y0 + 1, az + 3 * s, D); c[(ax, y0 + 1, az + 2 * s)] = m(y0 + 1, az + 2 * s, K); c[(ax, y0 + 2, az + 3 * s)] = m(y0 + 2, az + 3 * s, D); c[(ax, y0 + 3, az + 3 * s)] = "minecraft:polished_blackstone_wall[east=none,north=none,south=none,up=true,waterlogged=true,west=none]"
    c[(ax, y0 + 6, az)] = "minecraft:polished_blackstone_wall[east=none,north=none,south=none,up=true,waterlogged=true,west=none]"
    return c


def middle_warehouse(b, meta):
    x1, z1, x2, z2 = P.MID; X1, Y1, Z1, X2, Y2, Z2 = P.LOW; f = 64; hx1, hz1, hx2, hz2 = P.HOLE
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            b.clear(x, z, 64, 4)
            for y in range(Y1 - 2, 63):
                inside = X1 <= x <= X2 and Z1 <= z <= Z2
                b.p(x, y, z, WATER if inside and y >= Y1 else P.MUD if inside else VAULT)
            b.p(x, 63, z, BASE if x in (x1, x2) or z in (z1, z2) else DECK)
    for x, z in ((X1 + 3, Z1 + 8), (X2 - 2, Z1 + 5), (X2 - 5, Z2 - 4)): b.p(x, Y1 - 1, z, "minecraft:sea_lantern")
    for x in (X1 + 5, X1 + 10):                                               # the beams of the ceiling and the posts under them
        for z in range(Z1, Z2 + 1):
            if not (hx1 <= x <= hx2 and hz1 - 1 <= z <= hz2 + 1): b.p(x, 62, z, LOG % "z")
    for x, z in ((X1, Z1), (X2, Z1), (X1, Z2), (X2, Z2)): b.box(x, Y1, z, x, 62, z, PILE)
    b.box(hx1, 62, hz1, hx2, 62, hz2, WATER); b.box(hx1, 63, hz1, hx2, 63, hz2, AIR)
    for z in range(hz1, hz2 + 1): b.p(hx1 - 1, 63, z, AIR); b.p(hx1 - 1, 62, z, "minecraft:spruce_stairs[facing=west,half=bottom,shape=straight,waterlogged=true]"); b.p(hx1 - 2, 63, z, stairs("spruce_stairs", "west"))      # the broken boards: the way out of the water
    for x, z in ((hx2 + 1, hz1), (hx2 + 1, hz2 + 1), (hx1 + 1, hz1 - 1)): b.p(x, 63, z, slab("spruce_slab", "top"))
    top = 71; shell(b, x1, z1, x2, z2, f, top, post=6)
    for x in range(x1, x2 + 1):
        for z in (z1, z2):
            for y in range(f, max(f, gh(x, z + (-1 if z == z1 else 1))) + 1): b.p(x, y, z, BASE)
    for z in range(z1, z2 + 1):
        for y in range(f, max(f, gh(x2 + 1, z)) + 1): b.p(x2, y, z, BASE)
    for z in (161, 162, 163):
        for y in range(f, f + 4): b.p(x1, y, z, AIR)
        b.p(x1, 63, z, DECK)
    ridge = gable(b, x1, z1, x2, z2, top + 1, "z", "deepslate_tile_slab", None, hole=0.22, salt=5, pitch=2, ends=WALL)
    for z in range(z1 + 5, z2, 6):                                             # the frames that carry the roof
        b.box(x1 + 1, top, z, x2 - 1, top, z, LOG % "x")
        for x in (x1 + 5, x2 - 5):
            b.box(x, f, z, x, top - 1, z, PILE)
    window(b, x1, 67, z1 + 3, meta, (1, 0)); window(b, x1, 67, z2 - 4, meta, (1, 0))
    for x, y, z, s in ((x2 - 1, 64, z1 + 1, BARREL % "up"), (x2 - 2, 64, z1 + 1, BARREL % "south"), (x2 - 1, 65, z1 + 1, BARREL % "up"), (x2 - 1, 64, z1 + 2, BARREL % "west"), (x2 - 1, 64, z2 - 1, "minecraft:hay_block[axis=x]"), (x2 - 1, 64, z2 - 2, "minecraft:hay_block[axis=z]"),
                       (x1 + 1, 64, z2 - 1, BARREL % "north"), (x1 + 2, 64, z2 - 1, "minecraft:cobweb"), (x1 + 1, 69, z1 + 1, "minecraft:cobweb"), (x2 - 1, 69, z2 - 1, "minecraft:cobweb")): b.p(x, y, z, s)
    ax, az = P.ANCHOR
    b.box(ax, 63, az, ax, 63, az, LOG % "z")
    for q, s in anchor_model(55).items(): b.p(*q, s)
    b.p(ax, 62, az, CHAIN % ("y", "true"))
    rings = []
    for i, (x, z) in enumerate(P.RINGS):
        b.p(x, 54, z, "minecraft:heavy_core[waterlogged=true]"); L = leash_cells(i); C = chain_cells(i)
        for q in C + L: b.p(*q[:3], CHAIN % (q[3], "true"))
        dx = L[0][0] - x; rings.append({"at": [x + 0.5, 54, z + 0.5], "man": [x + 0.5 + 2 * dx, 54, z + 0.5], "chain": [list(q[:3]) for q in C], "leash": [list(q[:3]) for q in L]})
    for x, z, n in ((X1 + 1, Z1 + 11, 3), (X2 - 1, Z1 + 9, 2), (X1 + 7, Z2 - 1, 3), (X2 - 3, Z1 + 1, 2)): b.box(x, Y1, z, x, Y1 + n - 1, z, "minecraft:mangrove_roots[waterlogged=true]")
    b.p(X1, Y1, Z1 + 5, "minecraft:barrel[facing=up,open=false]"); b.p(X2, Y1, Z2 - 6, "minecraft:barrel[facing=west,open=false]")
    meta["anchor"] = {"rings": rings, "relic": [ax - 0.62, 58.2, az + 0.5], "relic_low": [ax - 0.62, 57.2, az + 0.5], "at": [ax, 58, az], "low": [X1, Y1, Z1, X2, 62, Z2], "house": [x1, Y1 - 1, z1, x2, ridge, z2], "hole": [(hx1 + hx2 + 1) / 2, 63, (hz1 + hz2 + 1) / 2],
                      "up": [x1 + 2.5, 64, 162.5], "door": [x1 - 1.5, 64, 162.5], "model": [ax, az]}


def office(b, meta):
    x1, z1, x2, z2 = P.OFFICE; f = 64
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1): b.p(x, 63, z, DECK); b.under(x, z, 62, P.ROCK); b.clear(x, z, 64, 4)
    shell(b, x1, z1, x2, z2, f, 67)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x == x2 or z in (z1, z2):
                n = (x + 1, z) if x == x2 else (x, z + (-1 if z == z1 else 1))
                for y in range(f, min(gh(*n), 71) + 1): b.p(x, y, z, BASE)
    for y in (64, 65, 66): b.p(x1, y, 179, AIR)
    gable(b, x1, z1, x2, z2, 68, "x", "spruce_stairs", "minecraft:spruce_planks", hole=0.12, salt=7, ends=WALL)
    for x in range(x2 + 1, x2 + 3):                                            # the hill behind it does not bury the eaves
        for z in range(z1 - 1, z2 + 2):
            for y in range(68, 73):
                if (x, y, z) not in b.v and b.solid(x, y, z): b.p(x, y, z, BASE)
    b.p(x1, 66, z1 + 1, "minecraft:green_stained_glass_pane"); b.p(x1, 66, z2 - 1, "minecraft:green_stained_glass_pane")
    b.p(-1239, 64, 180, "minecraft:lectern[facing=north,has_book=true,powered=false]" + book("Журнал порта", "контора", JOURNAL))
    for x in (-1240, -1241): b.p(x, 64, 180, slab("spruce_slab", "top"))
    b.p(-1240, 65, 180, "minecraft:candle[candles=2,lit=false,waterlogged=false]"); b.p(-1240, 64, 181, stairs("spruce_stairs", "south"))
    for z in range(z1 + 1, z2): b.p(x2 - 1, 64, z, "minecraft:bookshelf" if z % 2 else "minecraft:chiseled_bookshelf[facing=west]"); b.p(x2 - 1, 65, z, slab("spruce_slab", "top") if z % 3 else "minecraft:bookshelf")
    b.p(-1238, 64, z1 + 1, "minecraft:chest[facing=south,type=single,waterlogged=false]" + '{LootTable:"last_ember:chests/r2/harbor_office"}'); b.p(-1240, 64, z1 + 1, BARREL % "south"); b.p(x1 + 1, 66, z2 - 1, "minecraft:cobweb")
    meta["office"] = {"in": [-1240.5, 64, 178.5], "lectern": [-1239, 64, 180], "chest": [-1238, 64, z1 + 1]}


# ------------------------------------------------------------------ the houses
class Frame:
    """u along the front, w from the front to the back, both from 0; `lean` moves the rows sideways as they rise"""
    def __init__(self, r, side):
        x1, z1, x2, z2 = r; self.r, self.side = r, side; self.nu, self.nw = (z2 - z1 + 1, x2 - x1 + 1) if side in ("east", "west") else (x2 - x1 + 1, z2 - z1 + 1)
    def at(self, u, w):
        x1, z1, x2, z2 = self.r; return {"east": (x2 - w, z1 + u), "west": (x1 + w, z1 + u), "north": (x1 + u, z1 + w), "south": (x1 + u, z2 - w)}[self.side]
    def face(self, k):
        """k: out / in / left (u -) / right (u +)"""
        o = self.side; r = {"east": "south", "west": "south", "north": "east", "south": "east"}[o]; return {"out": o, "in": OPP[o], "right": r, "left": OPP[r]}[k]


def house(b, lane, n, r, side, st, state, f, meta, loot):
    F = Frame(r, side); nu, nw = F.nu, F.nw; top = f + 4 * st - 1; salt = int(n[1:]) * 7; du = [a for a in range(nu) if F.at(a, 0) == P.door(r, side)][0]
    lean = (lambda y: max(0, y - f - 1) // 2 if st == 1 else max(0, y - f - 1) // 3) if state == "lean" else (lambda y: 0)
    sg = 1 if st == 2 or salt % 2 else -1
    def put(u, y, w, s): x, z = F.at(u + lean(y) * sg, w); b.p(x, y, z, s)
    for u in range(-1, nu + 1):
        for w in range(-1, nw + 1):
            x, z = F.at(u, w)
            if 0 <= u < nu and 0 <= w < nw:
                b.p(x, f - 1, z, DECK if 0 < u < nu - 1 and 0 < w < nw - 1 else BASE); b.under(x, z, f - 2, BASE if u in (0, nu - 1) or w in (0, nw - 1) else P.ROCK); b.clear(x, z, f, 4 * st + 1)
    for y in range(f, top + 1):
        for u in range(nu):
            for w in range(nw):
                if not (u in (0, nu - 1) or w in (0, nw - 1)): continue
                corner = u in (0, nu - 1) and w in (0, nw - 1); s = LOG % "y" if corner else BASE if y == f else WALL
                if state == "roofless" and y > f + 1 and vnoise3(u * 1.0, y, w * 1.0, 2.4, 4550 + salt) < (0.16 if y < top else 0.5): continue
                put(u, y, w, s)
                if lean(y) != lean(y - 1):
                    x, z = F.at(u + lean(y - 1) * sg, w)
                    if b.v.get((x, y, z), AIR) == AIR: b.p(x, y, z, s)
        x, z = None, None
    # the ground beside: where the hill is higher than the floor the wall holds it (stone), nothing earthy shows inside
    for u in range(nu):
        for w in range(nw):
            if u in (0, nu - 1) or w in (0, nw - 1):
                o = ((-1, 0) if u == 0 else (1, 0)) if u in (0, nu - 1) else ((0, -1) if w == 0 else (0, 1)); g = gh(*F.at(u + o[0], w + o[1]))
                for y in range(f, min(g, top) + 1): x, z = F.at(u, w); b.p(x, y, z, BASE)
    for y in range(f, f + 3): x, z = F.at(du + lean(y) * sg, 0); b.p(x, y, z, AIR); x, z = F.at(du, 0); b.p(x, y, z, AIR)
    ox, oz = DIR[side]; x, z = F.at(du, 0)
    for k in range(1, 6):                                                      # the way from the door to the street
        c = (x + ox * k, z + oz * k)
        if c in lane: break
        b.p(c[0], f - 1, c[1], ROAD); b.under(c[0], c[1], f - 2, P.ROCK); b.clear(c[0], c[1], f, 3)
    # windows: holes, a shutter here and there
    for s_ in range(st):
        y = f + 1 + 4 * s_
        for u, w, k in [(1, 0, "out"), (nu - 2, 0, "out"), (0, nw // 2, "left"), (nu - 1, nw // 2, "right"), (nu // 2, nw - 1, "in")]:
            o = {"out": (0, -1), "in": (0, 1), "left": (-1, 0), "right": (1, 0)}[k]
            if u == du or gh(*F.at(u + o[0], w + o[1])) >= y: continue
            q = hsh(u, y, w, salt); put(u, y, w, "minecraft:cobweb" if q < 0.2 else AIR if q < 0.75 else "minecraft:spruce_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]" % F.face({"out": "in", "in": "out", "left": "right", "right": "left"}[k]))
    way = None
    if st == 2:                                                                # the upper floor and the flight along the right wall
        for u in range(1, nu - 1):
            for w in range(1, nw - 1): put(u, f + 3, w, DECK)
        fl_ = [(nu - 2, nw - 4, 0, "in"), (nu - 2, nw - 3, 1, "in"), (nu - 2, nw - 2, 1, None), (nu - 3, nw - 2, 2, "left"), (nu - 4, nw - 2, 3, "left")]      # along the right wall, a corner, along the back wall
        for u, w, i, face in fl_:
            x, z = F.at(u, w); b.p(x, f + i, z, stairs("spruce_stairs", F.face(face)) if face else DECK)
            for q in range(f, f + i): b.p(x, q, z, WALL)
            for q in range(f + i + 1, f + i + 4): b.p(x, q, z, AIR)
        way = [F.at(nu - 2, nw - 5), F.at(nu - 5, nw - 2)]
        for u, w in ((nu - 3, nw - 4), (nu - 3, nw - 3), (nu - 4, nw - 3)): x, z = F.at(u, w); b.p(x, f + 4, z, FENCE)
    if state != "roofless":
        x1, z1, x2, z2 = r; sh = lean(top + 1) * sg; d = DIR[F.face("right")]; along = "x" if nu >= nw and side in ("north", "south") or nw > nu and side in ("east", "west") else "z"
        gable(b, x1 + d[0] * sh, z1 + d[1] * sh, x2 + d[0] * sh, z2 + d[1] * sh, top + 1, along, "spruce_stairs", "minecraft:spruce_planks", hole=0.30 if state == "lean" else 0.17, salt=salt, ends=WALL)
        for w in range(1, nw - 1, 3):
            for u in range(1, nu - 1): put(u, top, w, LOG % ("z" if side in ("east", "west") else "x"))
    else:
        for w in (2, nw - 3):
            for u in range(0, nu - (2 if w == 2 else 0)): put(u, top + 1, w, LOG % ("z" if side in ("east", "west") else "x"))
        for k in range(4): put(1 + k % (nu - 3), f, 2 + (k * 2) % (nw - 3), slab("spruce_slab")) if (1 + k % (nu - 3)) != du else None
    # what is left inside
    def inn(u, w, y, s): x, z = F.at(u, w); b.p(x, y, z, s)
    inn(1, nw - 2, f, BARREL % "up" + (LOOT if loot else "")); inn(2, nw - 2, f, "minecraft:cobweb")
    if loot: meta.setdefault("barrels", []).append([*[v for v in (F.at(1, nw - 2)[0], f, F.at(1, nw - 2)[1])]])
    if du != 1: inn(1, 1, f, slab("spruce_slab", "top")); inn(1, 1, f + 1, "minecraft:candle[candles=1,lit=false,waterlogged=false]") if hsh(1, 1, 1, salt) < 0.5 else None
    if hsh(3, 1, 2, salt) < 0.6: inn(1, 2, f, stairs("spruce_stairs", F.face("left")))
    if st == 2: k = 1 + lean(f + 4) * sg; inn(k, 1, f + 4, "minecraft:brown_wool"); inn(k + 1, 1, f + 4, "minecraft:gray_wool"); inn(k, 2, f + 4, "minecraft:cobweb")
    ix, iz = F.at(du, 2); q = F.at(du, 0); meta.setdefault("houses", []).append({"id": n, "in": [ix + 0.5, f, iz + 0.5], "door": [q[0] + 0.5, f, q[1] + 0.5], "box": [r[0], f, r[1], r[2], top + 5, r[3]], "state": state, "up": [way[1][0] + 0.5, f + 4, way[1][1] + 0.5] if way else None})


def slid(b, n, r, meta):
    """the house that went down into the water: every row to the sea lies lower"""
    x1, z1, x2, z2 = r; free = lambda x, y, z: not (b.S.get(x, y, z) and b.solid(x, y, z))
    def put(x, y, z, s):
        y -= max(0, (z2 - z) // 2)
        if y > gh(x, z) and P.BOX[4] <= y: b.p(x, y, z, "minecraft:stripped_spruce_log[axis=y]" if s is None else s)
    f = 65
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            put(x, f - 1, z, DECK if hsh(x, 1, z, 18) > 0.2 else WATER if f - 1 - (z2 - z) // 2 <= SEA else AIR)
            for y in range(f, f + 6):
                e = x in (x1, x2) or z in (z1, z2); c = x in (x1, x2) and z in (z1, z2); hole = vnoise3(x, y, z, 2.2, 4556) < 0.30
                put(x, y, z, None if c else WALL if e and y < f + 4 and not hole else WATER if y - (z2 - z) // 2 <= SEA else AIR)
    for i in range(4):
        for z in range(z1 - 1, z2 + 2):
            if vnoise3(i, 1, z, 2.0, 4557) > 0.3:
                put(x1 - 1 + i, f + 4 + i, z, stairs("spruce_stairs", "east")); put(x2 + 1 - i, f + 4 + i, z, stairs("spruce_stairs", "west"))
    meta.setdefault("houses", []).append({"id": n, "state": "slid", "in": None, "box": [x1, 58, z1, x2, 74, z2]})


# ------------------------------------------------------------------ the chapel, the square of the bonfire
def chapel(b, meta):
    px1, pz1, px2, pz2 = P.PLAZA; f = P.PF
    for x in range(px1 - 2, px2 + 3):
        for z in range(pz1 - 2, pz2 + 3):
            d = max(px1 - x, x - px2, pz1 - z, z - pz2, 0); c = P.CHAPEL
            if (x, z) in b.own or c[0] <= x <= c[2] and c[1] <= z <= c[3]: continue
            if d == 0: b.p(x, f - 1, z, ROAD if hsh(x, 2, z, 19) < 0.8 else QUAY); b.under(x, z, f - 2, P.ROCK); b.clear(x, z, f, 5)
            else:
                g = gh(x, z)
                if g > f - 1 + d: b.p(x, f - 1 + d, z, "minecraft:grass_block[snowy=false]"); b.clear(x, z, f + d, 3)
                elif g < f - 1 - d: b.p(x, f - 1 - d, z, "minecraft:grass_block[snowy=false]"); b.under(x, z, f - 2 - d, P.ROCK); b.clear(x, z, f - d, 2)
    x1, z1, x2, z2 = P.CHAPEL; f = P.CF
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1): b.p(x, f - 1, z, DECK if x not in (x1, x2) and z not in (z1, z2) else BASE); b.under(x, z, f - 2, BASE if x in (x1, x2) or z in (z1, z2) else P.ROCK); b.clear(x, z, f, 9)
    shell(b, x1, z1, x2, z2, f, f + 4, post=3)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2): b.p(x, f + 1, z, BASE)
    mz = (z1 + z2) // 2
    ridge = gable(b, x1, z1, x2, z2, f + 5, "x", "spruce_stairs", "minecraft:spruce_planks", hole=0.15, salt=9, ends=WALL)
    for z in (mz, mz + 1):
        for y in range(f, f + 4): b.p(x1, y, z, AIR)
        b.p(x1, f, z, slab("spruce_slab"))                                       # the step down from the square
    for i, x in enumerate(range(x1 + 3, x2 - 3, 2)):                            # the benches face the board
        for z in range(z1 + 1, z2):
            if z not in (mz, mz + 1): b.p(x, f, z, stairs("spruce_stairs", "west"))
    for z in range(mz - 2, mz + 4): b.box(x2 - 1, f, z, x2 - 1, f, z, slab("spruce_slab", "top")); b.p(x2 - 1, f + 1, z, "minecraft:candle[candles=%d,lit=false,waterlogged=false]" % (1 + int(3 * hsh(x2, 5, z, 20))))
    for y in (f + 2, f + 3):
        for z in range(mz - 2, mz + 4): b.p(x2, y, z, "minecraft:dark_oak_planks")
    S = []
    for i, nme in enumerate(NAMES[:6]): z = mz - 2 + i; b.p(x2 - 1, f + 2, z, sign("spruce_wall_sign", "facing=west", ["", nme, "", ""])); S.append([x2 - 1, f + 2, z])
    b.p(x2 - 1, f + 3, mz, sign("spruce_wall_sign", "facing=west", CREED)); S.append([x2 - 1, f + 3, mz])
    # the model of a ship on two chains
    y = f + 5; xs = range(x1 + 3, x1 + 7); z = mz
    for x in xs: b.p(x, y, z, stairs("dark_oak_stairs", "west", "top") if x == xs[0] else stairs("dark_oak_stairs", "east", "top") if x == xs[-1] else slab("dark_oak_slab", "bottom"))
    b.p(x1 + 5, y + 1, z, FENCE); b.p(x1 + 5, y + 2, z, FENCE); b.p(x1 + 4, y + 1, z, "minecraft:white_wool"); b.p(x1 + 3, y + 1, z, CHAIN % ("y", "false")); b.p(x1 + 6, y + 1, z, CHAIN % ("y", "false")); b.p(x1 + 3, y + 2, z, CHAIN % ("y", "false")); b.p(x1 + 6, y + 2, z, CHAIN % ("y", "false"))
    b.box(x1 + 3, y + 3, z, x1 + 6, y + 3, z, LOG % "x")
    for z in (z1, z2):
        for x in (x1 + 4, x1 + 5): b.p(x, f + 2, z, "minecraft:green_stained_glass_pane" if x % 2 else AIR); b.p(x, f + 3, z, AIR)
    b.p(x2 - 1, f, z2 - 1, BARREL % "up"); b.p(x2 - 1, f + 3, z1 + 1, "minecraft:cobweb"); b.p(x1 + 1, f + 4, z2 - 1, "minecraft:cobweb")
    meta["chapel"] = {"in": [x1 + 2.5, f, mz + 1.0], "door": [x1 - 0.5, P.PF, mz + 0.5], "signs": S, "ship": [x1 + 5, y, mz]}
    meta["hearth"] = list(P.HEARTH)


# ------------------------------------------------------------------ the lighthouse
def lighthouse(b, meta):
    x1, z1, x2, z2 = P.TOWER; f, D = P.TF, P.DECK; cx, cz = (x1 + x2) // 2, (z1 + z2) // 2; way = []
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            e = x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1)
            if e:
                if gh(x, z) < f - 1: b.p(x, f - 1, z, TOWR); b.under(x, z, f - 2, BASE)
                b.clear(x, z, max(f, gh(x, z) + 1), 2) if (x, z) not in b.own else None
            else: b.p(x, f - 1, z, TOWR); b.under(x, z, f - 2, BASE); b.clear(x, z, f, 3)
    for y in range(f, D):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                e = x in (x1, x2) or z in (z1, z2); core = abs(x - cx) <= 1 and abs(z - cz) <= 1
                b.p(x, y, z, TOWR if e or (core and y >= f + 4) else AIR)
    # the stair: 5 x 5 inside, 3 steps a side and flat corners, twice round; it starts south of the door and goes round to the west
    ring = [("west", [(cx + 1 - i, cz + 2) for i in range(3)], (cx - 2, cz + 2)), ("north", [(cx - 2, cz + 1 - i) for i in range(3)], (cx - 2, cz - 2)),
            ("east", [(cx - 1 + i, cz - 2) for i in range(3)], (cx + 2, cz - 2)), ("south", [(cx + 2, cz - 1 + i) for i in range(3)], (cx + 2, cz + 2))]
    y = f; way.append((cx + 2, cz + 2, f)); cells = []
    for k in range(8):
        face, c, corner = ring[k % 4]
        for x, z in c: y += 1; cells.append((x, y - 1, z, stairs("stone_brick_stairs", face), face)); way.append((x, z, y))
        cells.append((corner[0], y - 1, corner[1], "minecraft:stone_bricks", None)); way.append((*corner, y))
    if y != D: raise SystemExit("the stair of the lighthouse ends at %d" % y)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1): b.p(x, D - 1, z, TOWR)
    for x, q, z, s, face in cells:
        b.p(x, q, z, s)
        if face and q - 1 > f: b.p(x, q - 1, z, stairs("stone_brick_stairs", OPP[face], "top"))
        elif face and q > f: b.p(x, q - 1, z, "minecraft:stone_bricks")
        for a in range(q + 1, q + 5):
            if a < D + 4: b.p(x, a, z, AIR)
    for z in (cz,):                                                             # the door to the path of the ridge
        for q in range(f, f + 3): b.p(x2, q, z, AIR)
    b.p(x2, f + 3, cz, stairs("stone_brick_stairs", "west", "top"))
    for q, x, z in ((f + 7, x1, cz), (f + 13, cx, z1), (f + 10, x2, cz), (f + 17, cx, z2), (f + 19, x1, cz), (f + 21, x2, cz)): b.p(x, q, z, AIR); b.p(x, q + 1, z, AIR)
    # the top: a gallery one block out, a parapet with bars, four posts, a cap; in the middle the bowl
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            e = x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1)
            if e:
                b.p(x, D - 1, z, "minecraft:calcite"); b.p(x, D, z, "minecraft:iron_bars"); c = x in (x1 - 1, x2 + 1) and z in (z1 - 1, z2 + 1)
                b.p(x, D - 2, z, stairs("stone_brick_stairs", "east" if x == x1 - 1 else "west" if x == x2 + 1 else "south" if z == z1 - 1 else "north", "top"))
                if c:
                    for q in range(D, D + 4): b.p(x, q, z, "minecraft:stone_brick_wall" if q else 0)
            else: b.clear(x, z, D, 5) if (x, D - 1, z) in b.v else None
    for k, (rad, y0) in enumerate(((4, D + 4), (3, D + 5), (1, D + 6))):
        for x in range(cx - rad, cx + rad + 1):
            for z in range(cz - rad, cz + rad + 1): b.p(x, y0, z, "minecraft:calcite" if hsh(x, y0, z, 21) < 0.75 else "minecraft:stone_bricks")
    b.p(cx, D + 7, cz, "minecraft:lightning_rod[facing=up,powered=false,waterlogged=false]")
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2): b.p(x, D, z, "minecraft:iron_bars"); b.p(x, D - 1, z, TOWR)
    b.p(cx, D, cz, "minecraft:campfire[facing=north,lit=false,signal_fire=false,waterlogged=false]")
    # the room of the keeper: under the core of the stair
    b.p(cx - 1, f, cz - 1, slab("spruce_slab")); b.p(cx, f, cz - 1, slab("spruce_slab")); b.p(cx - 1, f + 1, cz - 1, "minecraft:gray_carpet") ; b.p(cx, f + 1, cz - 1, AIR)
    b.p(cx - 1, f, cz + 1, slab("spruce_slab", "top")); b.p(cx - 1, f + 1, cz + 1, "minecraft:candle[candles=2,lit=false,waterlogged=false]")
    b.p(cx - 1, f, cz, BARREL % "east" + '{Items:[{Slot:13b,id:"minecraft:dried_kelp_block",count:3}]}')
    b.p(cx + 1, f, cz - 2, "minecraft:cobweb") if False else None
    b.p(cx + 2, f + 1, cz - 1, sign("spruce_wall_sign", "facing=west", ["Три тюка на ночь.", "Не гасить, что бы", "ни просили снизу.", ""])); b.p(cx + 1, f, cz - 2, "minecraft:cobblestone_wall")
    b.p(cx + 1, f, cz - 2, AIR)
    meta["light"] = {"at": [cx, D, cz], "deck": [cx + 0.5, D, cz + 2.5], "door": [x2 + 1.5, f, cz + 0.5], "room": [cx + 0.5, f, cz + 0.5], "barrel": [cx - 1, f, cz], "sign": [cx + 2, f + 1, cz - 1], "way": way, "zone": [x1 - 1, D - 2, z1 - 1, x2 + 1, D + 7, z2 + 1]}


# ------------------------------------------------------------------ the channel, the grotto of the Fisher
def fisher(b, meta):
    xa, xb, xc = P.CH; za, zb = P.CH_Z; GF = P.GF; gx1, gz1, gx2, gz2 = P.GROT
    for x in range(xa - 1, gx1 + 3):                                            # the bank over the channel, raised to 67, 1:1 down to its sides
        for z in range(za - 6, zb + 6):
            d = max(xa - x, za - 1 - z, z - zb - 1, x - xc, 0); t = 67 - d
            if gh(x, z) >= t or t < 63 or (x, z) in b.own or (x < xa) or P.QUAY[0] - 1 <= x and z >= P.QUAY[1]: continue
            for y in range(gh(x, z) + 1, t): b.p(x, y, z, P.ROCK)
            b.p(x, t, z, "minecraft:grass_block[snowy=false]" if vnoise3(x, 1, z, 3, 4560) > 0.35 else "minecraft:coarse_dirt"); b.clear(x, z, t + 1, 1)
    for x in range(xa, xc + 1):
        for z in range(za - 1, zb + 2):
            for y in range(58, 67):
                if z in (za, zb):
                    air = y in (60, 61) if x <= xb else 60 <= y <= 64
                    s = (WATER if y <= SEA else AIR) if air else P.MUD if y == 59 else P.CAVE
                else: s = P.CAVE
                b.p(x, y, z, s)
    for z in (za, zb):                                                          # steps out of the water
        b.p(xc, 60, z, P.CAVE); b.p(xc, 61, z, P.CAVE); b.p(xc, 62, z, "minecraft:mossy_cobblestone_stairs[facing=east,half=bottom,shape=straight,waterlogged=true]"); b.p(xc - 1, 60, z, P.CAVE); b.p(xc - 1, 61, z, "minecraft:mossy_cobblestone_stairs[facing=east,half=bottom,shape=straight,waterlogged=true]"); b.p(xc - 2, 60, z, P.CAVE)
        b.p(xc, 65, z, AIR)
    # the slit: z 142, y 64, from the air of the channel to the shore; a grate outside
    x = xb; z = P.LAMP[2]; n = 0
    while x >= xa - 1 and (x >= xa or b.solid(x, 64, z)): b.p(x, 64, z, AIR); x -= 1
    b.p(xa, 64, z, "minecraft:iron_bars[east=false,north=true,south=true,waterlogged=false,west=false]")
    room = set(); mz = (gz1 + gz2) / 2; mx = (gx1 + gx2) / 2
    for x in range(gx1, gx2 + 1):
        for z in range(gz1, gz2 + 1):
            e = (abs(x - mx) / 6.4) ** 4 + (abs(z - mz) / 5.4) ** 4
            if e > 1: 
                if not (x == gx1 and z in (za, zb)): continue
            near = min(gh(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)); hh = max(3, min(6, near - 3 - GF + 1, 3 + int(4.4 * (1 - e) + 0.8 * vnoise3(x, 2, z, 2.5, 4561))))
            for y in range(GF, GF + hh): room.add((x, y, z))
    for q in room: b.p(*q, AIR)
    for x, y, z in room:
        for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)):
            q = (x + d[0], y + d[1], z + d[2])
            if q not in room and b.v.get(q) in (None, "") : b.p(*q, P.CAVE)
        if y == GF: b.p(x, GF - 1, z, P.CAVE if vnoise3(x, 5, z, 2.6, 4562) > 0.35 else P.MUD)
    lx, ly, lz = P.LAMP; b.p(lx, ly - 1, lz, BARREL % "up"); b.p(lx, ly, lz, lantern())
    sx, sz = lx + 1, lz - 4; meta["fisher"] = {}
    # his things: the seat, the nets on posts, barrels, the bed, a second lamp deep inside
    b.p(sx, GF, sz, stairs("spruce_stairs", "east")); net = (lx - 1, 137)
    for x in (net[0] - 1, net[0] + 1): b.p(x, GF, net[1] - 1, FENCE); b.p(x, GF + 1, net[1] - 1, FENCE)
    for y in (GF, GF + 1): b.p(net[0], y, net[1] - 1, "minecraft:cobweb")
    for x, y, z, s in ((gx2 - 1, GF, gz1 + 3, BARREL % "up"), (gx2 - 1, GF, gz1 + 4, BARREL % "west"), (gx2 - 1, GF + 1, gz1 + 3, BARREL % "up"), (gx2 - 1, GF, gz2 - 3, "minecraft:brown_wool"), (gx2 - 1, GF, gz2 - 4, "minecraft:gray_wool"), (gx1 + 2, GF, gz1 + 2, BARREL % "south"), (gx2 - 1, GF, gz1 + 5, lantern()),
                       (gx1 + 3, GF, gz2 - 1, "minecraft:barrel[facing=up,open=false]"), (gx1 + 5, GF, gz1 + 1, "minecraft:cauldron")):
        if (x, y, z) in room: b.p(x, y, z, s)
    # the mark at the mouth: two old piles with a rag of a net
    for z in (za - 1, zb + 1): 
        x = xa - 2; b.pile(x, z, 64, "minecraft:stripped_mangrove_log[axis=y]")
    b.p(xa - 2, 63, za, "minecraft:cobweb"); b.p(xa - 2, 64, za, FENCE)
    b.own |= {(x, z) for x in range(xa - 2, gx2 + 2) for z in range(gz1 - 1, gz2 + 2)}
    meta["fisher"] = {"seat": {"x": sx + 0.5, "y": GF, "z": sz + 0.5, "yaw": 90.0}, "block": [sx, GF, sz], "net": [net[0] + 0.5, GF, net[1] - 0.5], "customer": [sx - 1.6, GF, sz + 0.5], "box": [gx1, GF - 1, gz1, gx2, GF + 6, gz2], "mouth": [xa - 1.5, 60.5, zb + 0.0], "air": [xb + 3.5, 62, zb + 0.0], "step": [gx1 + 1.5, GF, zb + 0.0],
                      "slit": [xa, 64, lz], "lamp": [lx, ly, lz], "boat_view": [-1264.0, 62.6, 142.5], "room": len(room)}


# ------------------------------------------------------------------ the ships
def ship(b, meta):
    x1, z1, x2, z2 = P.SHIP; cx = (x1 + x2 + 1) / 2; n = z2 - z1
    def half(z, y):
        """half the width at z (bow to the north) and level"""
        t = (z - z1) / n; w = 4.0 * min(1, (t / 0.34) ** 0.6) * (1 if t < 0.8 else 1 - 0.9 * (t - 0.8)); return w * (0.55 + 0.45 * min(1, (y - 56.5) / 3.2))
    inner = {}
    for z in range(z1, z2 + 1):
        for y in range(56, 63):
            for x in range(x1, x2 + 1):
                d = abs(x + 0.5 - cx); w = half(z, y)
                if d > w: continue
                edge = d > w - 1 or y <= 57 or z in (z1, z2) or abs(x + 0.5 - cx) > half(z - 1, y) - 0.6 or abs(x + 0.5 - cx) > half(z + 1, y) - 0.6 if z < z2 else True
                if y == 62: b.p(x, y, z, DECK if hsh(x, 1, z, 22) > 0.05 or not edge else DECK)
                elif edge: b.p(x, y, z, HULL)
                else: b.p(x, y, z, WATER); inner[(x, y, z)] = 1
            if y == 56: b.pile(int(cx), z, 56, HULL)
        for x in range(x1, x2 + 1):                                            # the rail, broken here and there; the raised stern
            d = abs(x + 0.5 - cx); w = half(z, 62)
            if d <= w and (d > w - 1 or z in (z1, z2)) and vnoise3(x, 2, z, 2.2, 4570) > 0.33: b.p(x, 63, z, FENCE)
    ha, hb = int(cx) - 1, int(cx); hz = z1 + 9
    for x in (ha, hb):
        for z in (hz, hz + 1): b.p(x, 62, z, WATER)
    keep = [q for q in inner if q[1] == 58]; chest = (int(cx) - 1, 58, z2 - 4)
    b.p(*chest, "minecraft:chest[facing=north,type=single,waterlogged=true]" + '{LootTable:"last_ember:chests/r2/harbor_hold"}'); b.p(chest[0] + 1, 58, chest[2], "minecraft:barrel[facing=up,open=false]")
    for x, y, z in ((chest[0] - 1, 58, z1 + 7), (chest[0] + 2, 58, z1 + 12)):
        if (x, y, z) in inner: b.p(x, y, z, "minecraft:barrel[facing=up,open=false]")
    b.p(int(cx) + 1, 58, z2 - 6, "minecraft:sea_lantern") if (int(cx) + 1, 58, z2 - 6) in inner else None
    lz = hz - 2; b.p(hb + 1, 63, hz, lectern("west", book("Сырой листок", "", HOLD_NOTE)))
    for mz, top in ((z1 + 6, 76), (z1 + 14, 73)):                              # two masts, their yards, rags of sails, shrouds
        x = int(cx); b.box(x, 63, mz, x, top, mz, LOG % "y"); y = top - 3
        for dx in range(-4, 5): b.p(x + dx, y, mz, LOG % "x") if dx else None
        for dx in range(-3, 4):
            for q in range(1, 1 + int(4.2 * vnoise3(dx, 1, mz, 2.0, 4571))): b.p(x + dx, y - q, mz, "minecraft:light_gray_wool" if hsh(dx, q, mz, 23) < 0.5 else "minecraft:white_wool") if dx else None
        for dx in (-3, 3):
            for q in range(63, y): b.v.get((x + dx, q, mz)) or b.p(x + dx, q, mz, CHAIN % ("y", "false"))
    for i in range(4): b.p(int(cx), 63 + i // 2, z1 - 1 - i, LOG % "z")          # the bowsprit
    meta["ship"] = {"hatch": [ha + 1.0, 62, hz + 1.0], "deck": [hb + 0.5, 63, hz + 3.5], "chest": list(chest), "lectern": [hb + 1, 63, hz], "hold": [min(q[0] for q in inner), 58, min(q[2] for q in inner), max(q[0] for q in inner), 61, max(q[2] for q in inner)], "box": [x1, 56, z1, x2, 76, z2]}


def wreck(b, meta):
    """the half that is left of the other ship, on its side: the deck stands upright and looks to the north, the ribs show"""
    x1, z1, x2, z2 = P.WRECK; n = x2 - x1
    for x in range(x1, x2 + 1):
        t = (x - x1) / n; w = 4.6 * min(1, (0.25 + t / 0.5) ** 0.7); cy = 60.6
        for z in range(z1, z2 + 1):
            dz = z - z1; lim = w * math.sqrt(max(0, 1 - (dz / 6.6) ** 2))
            for y in range(54, 68):
                d = abs(y + 0.5 - cy)
                if d > lim or y <= gh(x, z) - 1: continue
                skin = d > lim - 1.05 or dz >= 5.4; rib = (x - x1) % 3 == 0
                gone = vnoise3(x, y, z, 2.6, 4572) < (0.30 if y > 62 else 0.12)
                if skin and (rib or not gone): b.p(x, y, z, "minecraft:stripped_dark_oak_log[axis=%s]" % ("y" if rib else "x") if rib else HULL)
                elif dz == 0 and not gone and y > gh(x, z): b.p(x, y, z, DECK)
    mx = x1 + 9
    for i in range(11):
        z = z1 - 1 - i; y = 61 + i
        if i % 1 == 0: b.p(mx, y, z, LOG % "z"); b.p(mx, y + 1, z, LOG % "y")
    for dx in (-2, -1, 1, 2): b.p(mx + dx, 69, z1 - 9, LOG % "x")
    b.p(mx + 2, 68, z1 - 9, "minecraft:light_gray_wool"); b.p(mx + 1, 68, z1 - 9, "minecraft:cobweb")
    meta["wreck"] = [mx + 0.5, 63, z1 - 4.0]


# ------------------------------------------------------------------ the sea floor: kelp for the cauldron
def kelp(b, meta):
    n = 0; x1, z1, x2, z2 = P.COLZONE[0], P.COLZONE[2], P.COLZONE[3], P.COLZONE[5]
    for x in range(-1322, -1246):
        for z in range(130, 200):
            if not wet(x, z) or (x1 - 1 <= x <= x2 + 1 and z1 - 1 <= z <= z2 + 1) or 141 - 1 <= z <= 146 and x > -1275 or (x, gh(x, z) + 1, z) in b.v: continue
            g = gh(x, z)
            if any((x + i, y, z + j) in b.v for i in (-1, 0, 1) for j in (-1, 0, 1) for y in range(g + 1, 64)): continue
            s = b.S.get(x, g + 1, z) or ""; k = s[10:].split("[")[0]
            if k in ("kelp", "kelp_plant"): n += 1; continue
            if vnoise3(x, 1, z, 7, 4575) > 0.62 and hsh(x, 9, z, 24) < 0.22 and 62 - g >= 3 and b.S.get(x, g, z).split("[")[0][10:] in ("sand", "gravel", "clay", "stone", "andesite", "tuff"):
                t = min(61, g + 2 + int(3 * hsh(x, 8, z, 24)))
                for y in range(g + 1, t): b.p(x, y, z, "minecraft:kelp_plant")
                b.p(x, t, z, "minecraft:kelp[age=25]"); n += 1
    meta["kelp"] = n
    if n < 40: raise SystemExit("kelp: %d columns" % n)


# ------------------------------------------------------------------ the islets, the colossus, its two states
def isles(b):
    for i, (x1, z1, x2, z2) in enumerate(P.ISLES):
        cx, cz = (x1 + x2) / 2, (z1 + z2) / 2
        for x in range(x1 - 3, x2 + 4):
            for z in range(z1, z2 + 1):
                a = max(abs(x - cx) / 5.6, abs(z - cz) / 5.6); r = (abs((x - cx) / 5.7) ** 3 + abs((z - cz) / 5.7) ** 3) ** (1 / 3); j = 0.16 * (vnoise3(x, 1, z, 3, 4580 + i) - 0.5)
                if r + j <= 1.0: t = 67 if abs(x - cx - 0.5) <= 4.9 and abs(z - (174 if i else 152)) <= 3 else 65 + round(2 * vnoise3(x, 2, z, 2.6, 4582))
                elif x1 - 3 <= x <= x2 + 3 and abs(z - cz) <= 5: t = 60 - int(2.5 * (abs(x - cx) - 5)) + round(2 * vnoise3(x, 4, z, 2.4, 4583))
                else: continue
                for y in range(gh(x, z) - 1, t + 1): b.p(x, y, z, P.ROCK if y < t or t < 62 or vnoise3(x, 6, z, 2.4, 4584) > 0.4 else "minecraft:moss_block")
                if t < 62:
                    for y in range(t + 1, 63): b.p(x, y, z, WATER)


def nbt(name, cells, o):
    p = os.path.join(P.OUT, "harbor_%s.txt" % name); d = os.path.join(P.ROOT, "datapack/data/last_ember/structure/harbor"); os.makedirs(d, exist_ok=True)
    with open(p, "w") as f:
        for q in sorted(cells, key=lambda q: (q[1], q[0], q[2])): f.write("%d %d %d %s\n" % (*q, cells[q]))
    subprocess.run(["tools/blockwriter.sh", "nbt", p, *map(str, o), os.path.join(d, name + ".nbt")], check=True, cwd=P.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def colossus(b, meta, write=True):
    up, dn = COLO.stand(), COLO.fallen(); z_ = P.COLZONE
    for n, c in (("standing", up), ("fallen", dn)):
        out = [q for q in c if not (z_[0] <= q[0] <= z_[3] and z_[1] <= q[1] <= z_[4] and z_[2] <= q[2] <= z_[5])]
        if out: raise SystemExit("the %s colossus leaves its zone: %s" % (n, out[:3]))
    base = lambda q: b.v.get(q) or b.S.get(*q) or AIR
    rock = lambda q: b.solid(*q) and "copper" not in base(q)
    up = {q: s for q, s in up.items() if q[1] >= COLO.SOLE or not rock(q)}; dn = {q: s for q, s in dn.items() if q[1] >= COLO.SOLE or not rock(q)}
    bare = {q: (WATER if q[1] <= SEA and not rock(q) else base(q)) for q in set(up) | set(dn)}
    A = {q: up.get(q, bare[q]) for q in bare}; Z = {q: dn.get(q, bare[q]) for q in bare}; diff = [q for q in bare if A[q] != Z[q]]
    for q, s in A.items(): b.p(*q, s)
    pieces = {}
    for q in diff: pieces.setdefault(("w" if q[0] < -1318 else "e") + ("l" if q[1] < 92 else "h"), []).append(q)
    T = []
    for k, L in sorted(pieces.items()):
        o = [min(q[i] for q in L) for i in range(3)]; size = [max(q[i] for q in L) - o[i] + 1 for i in range(3)]
        if max(size) > 48: raise SystemExit("template %s: %s" % (k, size))
        if write: nbt("colossus_%s_up" % k, {q: A[q] for q in L}, o); nbt("colossus_%s_down" % k, {q: Z[q] for q in L}, o)
        T.append({"id": k, "o": o, "size": size, "n": len(L)})
    probe = next(q for q in sorted(diff, key=lambda q: (abs(q[0] + 1304) + abs(q[2] - 163) + abs(q[1] - 112))) if A[q].split("[")[0].endswith("copper") and Z[q] == AIR)
    ys = [q[1] for q in dn if q[0] < -1326]; meta["colossus"] = {"templates": T, "probe": list(probe), "probe_up": A[probe], "back": max(ys), "n_up": len(up), "n_down": len(dn), "blocks": len(diff)}
    return A, Z


def sword(b, meta):
    """14 high, on the rock over the surf; streaks of salt, a rag of a rope on the grip"""
    cx, cz = P.SWORD; g = min(gh(cx, z) for z in range(cz - 1, cz + 2)); y0 = g + 1; salt = lambda y, z: hsh(3, y // 3, z, 78) < 0.30
    for y in range(g - 2, y0 + 9):
        for z in range(cz - 1, cz + 2): b.p(cx, y, z, "minecraft:calcite" if y >= y0 + 1 and salt(y, z) else BLADE)
    for z in range(cz - 3, cz + 4): b.p(cx, y0 + 9, z, "minecraft:polished_tuff")
    for z in (cz - 3, cz + 3): b.p(cx, y0 + 8, z, stairs("polished_tuff_stairs", "south" if z < cz else "north", "top"))
    for dx, d in ((-1, "east"), (1, "west")):
        for z in range(cz - 1, cz + 2): b.p(cx + dx, y0 + 9, z, stairs("polished_tuff_stairs", d, "top" if z != cz else "bottom"))
    for y in range(y0 + 10, y0 + 13): b.p(cx, y, cz, "minecraft:stripped_dark_oak_log[axis=y]")
    b.p(cx, y0 + 13, cz, "minecraft:polished_tuff")
    for q in range(3): b.p(cx + 1, y0 + 10 - q + 1, cz, CHAIN % ("y", "false")) if q == 0 else None
    b.p(cx, y0 + 10, cz + 1, "minecraft:brown_wool"); b.p(cx, y0 + 8, cz + 2, CHAIN % ("y", "false")); b.p(cx, y0 + 7, cz + 2, CHAIN % ("y", "false")); b.p(cx, y0 + 6, cz + 2, CHAIN % ("y", "false"))
    for i in range(9):
        a = i * 0.7; x, z = cx + round(2.1 * math.cos(a)), cz + round(2.6 * math.sin(a))
        if x != cx or abs(z - cz) > 1: b.p(x, gh(x, z), z, P.ROCK)
    nx, nz = cx + 3, cz + 3; up = lambda x, z: next(y for y in range(90, 60, -1) if (b.v.get((x, y, z)) or b.S.get(x, y, z)) not in (AIR, None)) + 1
    note = {"x": nx + 0.5, "y": up(nx, nz), "z": nz + 0.5, "yaw": 20, "stand": [nx, up(nx, nz + 1), nz + 1]}; ghosts = [[x + 0.5, up(x, cz - 3), cz - 2.5] for x in (cx + 3, cx + 5)]      # T-035: sword 8, read by landmarks_dp.py
    meta["sword"] = {"x": cx, "z": cz, "y": [y0, y0 + 13], "note": note, "echo": {"x": cx + 3, "y": up(cx + 3, cz + 2), "z": cz + 2}, "ghosts": ghosts}


def build(write=False):
    S = P.Before(); b = W(S); meta = {}
    isles(b); lane, fl = streets(b, meta); fisher(b, meta); quay(b, meta); piers(b, meta)
    middle_warehouse(b, meta); small_warehouse(b, P.NORTH, 1, meta); small_warehouse(b, P.SOUTH, 2, meta); office(b, meta)
    for n, r, side, st, state in P.HOUSES: slid(b, n, r, meta) if state == "slid" else house(b, lane, n, r, side, st, state, fl[n], meta, n in ("h2", "h8"))
    for (x, z), f in lane.items():                                              # no eave over a lane so low that a head meets it on the next half step
        for y in range(math.ceil(f), math.floor(f + 2.5) + 1):
            if "stairs[" in b.v.get((x, y, z), ""): b.p(x, y, z, AIR)
    chapel(b, meta); lighthouse(b, meta); ship(b, meta); wreck(b, meta); sword(b, meta); kelp(b, meta)
    connect.connect(b)
    for (x, y, z), t in list(b.v.items()):                                      # mud is 7/8 high: dry beside a half step
        if t == "minecraft:mud" and y >= 62 and any("_slab[type=bottom" in (q := b.v.get((x + i, y + 1, z + j)) or "") or "_stairs[" in q for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j): b.p(x, y, z, "minecraft:packed_mud")
    A, Z = colossus(b, meta, write); meta["col_bbox"] = list(P.COLZONE)
    if write:
        ax, az = P.ANCHOR; hi, lo = anchor_model(55), anchor_model(54); c = set(hi) | set(lo) | {(ax, 62, az), (ax, 61, az)}
        for nme, m, ch in (("anchor_up", hi, (62,)), ("anchor_down", lo, (61, 62))): nbt(nme, {q: m.get(q) or (CHAIN % ("y", "true") if q[1] in ch and q[2] == az else WATER) for q in c}, [ax, 54, az - 3])
    x1, y1, z1, x2, y2, z2 = P.COLZONE[0], P.COLZONE[1], P.COLZONE[2], P.COLZONE[3], P.COLZONE[4], P.COLZONE[5]; a = meta["anchor"]
    meta["zones"] = [("harbor_colossus", [x1, y1, z1, x2, y2, z2], "", "the colossus, standing and fallen, and the water round it"), ("harbor_anchor", a["house"], "", "the middle warehouse, both floors"),
                     ("harbor_anchor_low", [a["low"][0] - 1, a["low"][1] - 1, a["low"][2] - 1, a["low"][3] + 1, 62, a["low"][5] + 1], "no_spawn", "its flooded floor"), ("harbor_light", meta["light"]["zone"], "", "the top of the lighthouse")]
    for q in b.v:
        if not S.inside(*q): raise SystemExit("out of the box: %s" % (q,))
    return b, meta


def main():
    P.checks(); b, meta = build(True); b.write_placements(os.path.join(P.OUT, "harbor.txt")); json.dump(meta, open(os.path.join(P.OUT, "harbor.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(b.v, b.S); print("harbor: %d blocks, kelp %d, houses %d, templates %s" % (len(b.v), meta["kelp"], len(meta["houses"]), [(t["id"], t["n"], t["size"]) for t in meta["colossus"]["templates"]]))
    if "--blocks" in sys.argv: return
    import harbor_dp, landmarks_dp; harbor_dp.run(meta)
    json.dump({"swords": {"8": {k: meta["sword"][k] for k in ("note", "echo", "ghosts")}}}, open(os.path.join(P.ROOT, "tools/build/harbor_swords.json"), "w"), indent=1)
    landmarks_dp.run(json.load(open(os.path.join(P.ROOT, "server/build/r1/landmarks.json"))))


if __name__ == "__main__": main()
