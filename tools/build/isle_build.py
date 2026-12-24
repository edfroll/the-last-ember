#!/usr/bin/env python3
"""T-047: the blocks of the Isle of Mists (Р2): the shore with the bonfire's pad and the dock, the trail, the dead pines, the seated gods, the
chapel with its fresco, the well, the dry passage, the pool, the flooded way out; the temple itself is isle_temple.py. Run by
tools/build/isle_step.sh.

  python3 tools/build/isle_build.py     -> server/build/r2/isle.txt (tools/blockwriter.sh apply), isle.json (the points: datapack, tests, bot,
                                           shots), templates structure/isle/*.nbt, then isle_dp.run
Only blocks are written, every decision is made from <box>_before.npz and ground.npz: a repeat writes the same."""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import connect, isle_gods as GODS, isle_plan as P
from isle_plan import AIR, WATER, SEA, gh, wet
from castle_build import PatchMix, vnoise3
from lib import B, h as hsh, stairs, slab
WALL = PatchMix({"stone_bricks": 40, "cracked_stone_bricks": 24, "mossy_stone_bricks": 16, "andesite": 20}, 4720)
FLOOR = PatchMix({"stone_bricks": 34, "cracked_stone_bricks": 20, "mossy_stone_bricks": 14, "andesite": 18, "gravel": 14}, 4721)
SHAFT = PatchMix({"stone_bricks": 30, "stone": 30, "andesite": 18, "cracked_stone_bricks": 12, "mossy_stone_bricks": 10}, 4722)
PASS = PatchMix({"stone": 48, "andesite": 32, "prismarine": 12, "mossy_cobblestone": 8}, 4723)
RIB = "minecraft:prismarine_bricks"; LAMP = "minecraft:sea_lantern"; DECK = PatchMix({"spruce_planks": 74, "dark_oak_planks": 26}, 4724); PILE = "minecraft:stripped_dark_oak_log[axis=y]"
PATH = PatchMix({"coarse_dirt": 72, "gravel": 28}, 4725); CREED = ["", "Они не утонули.", "Они ушли домой.", ""]; COUNT = ["", "Считай до десяти.", "Огни покажут.", ""]
SOFT = ("air", "cave_air", "water", "lava", "kelp", "kelp_plant", "seagrass", "tall_seagrass", "short_grass", "tall_grass", "fern", "large_fern", "bush", "dead_bush", "leaf_litter", "firefly_bush", "snow", "vine", "glow_lichen", "bubble_column")
D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
nm = lambda s: (s or AIR).split("[")[0].split("{")[0][10:]
def sign(kind, tail, L): return "minecraft:%s[%s,waterlogged=false]" % (kind, tail) + '{front_text:{color:"black",messages:[%s]},is_waxed:1b}' % ",".join(json.dumps(t, ensure_ascii=False) for t in L)
def trap(kind, facing, wl=False): return "minecraft:%s[facing=%s,half=bottom,open=true,powered=false,waterlogged=%s]" % (kind, facing, "true" if wl else "false")
def book(title, author, pages):
    q = lambda t: json.dumps(t, ensure_ascii=False)
    return '{Book:{id:"minecraft:written_book",count:1,components:{"minecraft:written_book_content":{title:{raw:%s},author:%s,pages:[%s]}}}}' % (q(title), q(author), ",".join("{raw:%s}" % q(p) for p in pages))


class W(B):
    """the model over the natural ground"""
    def __init__(self, S): super().__init__("isle"); self.S = S
    def p(self, x, y, z, s): self.v[(x, y, z)] = s if isinstance(s, str) else s.at(x, y, z)
    def now(self, x, y, z): return self.v.get((x, y, z)) or self.S.get(x, y, z) or AIR
    def solid(self, x, y, z): return nm(self.now(x, y, z)) not in SOFT
    def box(self, x1, y1, z1, x2, y2, z2, s):
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                for z in range(z1, z2 + 1): self.p(x, y, z, s)
    def under(self, x, z, y, s):
        while y > 33 and (y > gh(x, z) or not self.solid(x, y, z)): self.p(x, y, z, s); y -= 1
    def pile(self, x, z, y, s=PILE):
        while y > gh(x, z) - 1: self.p(x, y, z, s); y -= 1


# ------------------------------------------------------------------ the ground
def ground(b, meta):
    """the new top of every column of the box: what is built on stands on its level, slopes 1:1 lead back to the natural ground"""
    bx = P.BOXES["isle"]; path, surf = P.trail(); F = {q: v // 2 for q, v in surf.items()}; inn = lambda r, x, z: r[0] <= x <= r[2] and r[1] <= z <= r[3]
    for r, y in ((P.PAD, P.PF), (P.YARD, P.CF), ((P.CHAPEL[0] - 1, P.CHAPEL[1] - 1, P.CHAPEL[2] + 1, P.CHAPEL[3]), P.CF), ((P.WELL[0] - 2, P.WELL[1] - 1, P.WELL[2] + 2, P.WELL[3] + 2), P.CF)):
        for x in range(r[0], r[2] + 1):
            for z in range(r[1], r[3] + 1): F[(x, z)] = y
    for x in range(P.DOCK[0], P.DOCK[2] + 1):
        for z in range(P.DOCK[1], P.DOCK[3] + 1):
            if gh(x, z) >= P.PF - 1: F[(x, z)] = P.PF
    T = {}
    for x in range(bx[0], bx[2] + 1):
        for z in range(bx[1], bx[3] + 1):
            g = gh(x, z)
            if (x, z) in F: T[(x, z)] = F[(x, z)]; continue
            lo, hi = -99, 999
            for i in range(-7, 8):
                for j in range(-7, 8):
                    t = F.get((x + i, z + j))
                    if t is not None: d = max(abs(i), abs(j)); lo, hi = max(lo, t - d), min(hi, t + d - (1 if d == 1 else 0))
            T[(x, z)] = g if lo == -99 else (max(min(g, hi), lo) if lo <= hi else hi)
            if T[(x, z)] > g and wet(x, z) and T[(x, z)] <= g + 1: T[(x, z)] = g
    b.T = T; land = [q for q in T if T[q] > SEA or gh(*q) > SEA]
    for (x, z) in land:
        g, n = gh(x, z), T[(x, z)]; nb = [T.get((x + i, z + j), gh(x + i, z + j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]; dn = n - min(nb); steep = max(max(nb) - n, dn) >= 2
        y = n + 1
        while y <= bx[5] and (y <= g or nm(b.S.get(x, y, z)) not in ("air", "cave_air") or y <= g + 2):      # the cut, the trees and plants of nature
            b.p(x, y, z, WATER if y <= SEA else AIR); y += 1
        for y in range(min(g, n) + (g < n), n + 1): b.p(x, y, z, P.ROCK)
        if n > SEA - 1: b.p(x, n, z, P.STEEP if steep else P.GROUND)
        for y in range(n - 1, max(n - max(dn, 2), SEA - 2) - 1, -1): b.p(x, y, z, P.STEEP if steep else P.ROCK)
    for (x, z), n in T.items():                                                  # leaves and trunks that hung over other columns; springs in the rock faces
        g = gh(x, z); s = b.S
        for y in range(max(g + 1, SEA + 1), bx[5] + 1):
            if (x, y, z) not in b.v and nm(s.get(x, y, z)) not in ("air", "cave_air"): b.p(x, y, z, AIR)
        for y in range(SEA + 1, min(g, n) + 1):
            if nm(b.now(x, y, z)) in ("water", "lava"): b.p(x, y, z, P.ROCK)
    for x, z in P.PLUG: b.under(x, z, SEA, P.ROCK)
    # the trail: its own top
    for (x, z), v in surf.items():
        y = v // 2; b.p(x, y, z, PATH if v % 2 == 0 else P.ROCK)
        if v % 2: b.p(x, y + 1, z, slab("cobblestone_slab" if hsh(x, 1, z, 31) < 0.7 else "mossy_cobblestone_slab"))
        b.under(x, z, y - 1, P.ROCK)
    r = P.PAD
    for x in range(r[0], r[2] + 1):
        for z in range(r[1], r[3] + 1): b.p(x, P.PF, z, P.GROUND if hsh(x, 3, z, 31) < 0.5 else PATH)
    meta["trail"] = [[x, z, v / 2 + 1] for x, z, v in path]; meta["surf"] = [[x, z, v / 2 + 1] for (x, z), v in surf.items()]


def dock(b, meta):
    x1, z1, x2, z2 = P.DOCK; miss = {(-1368, -18), (-1367, -18), (-1365, -18), (-1368, -19)}
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x, z) in miss: continue
            b.p(x, P.PF, z, DECK)
            for y in (64, 65, 66): b.p(x, y, z, AIR)
    for z in range(z1 + 2, z2 + 1, 4):
        for x in (x1, x2):
            if (x, z) not in miss: b.pile(x, z, 62)
        for x in range(x1 + 1, x2):
            if (x, z) not in miss: b.p(x, 62, z, "minecraft:stripped_dark_oak_log[axis=x]")
    for x, z in ((x1, -23), (x2, -27), (x1, -31), (x2, -19)): b.p(x, 64, z, PILE if hsh(x, 0, z, 32) < 0.5 else "minecraft:spruce_fence")
    b.pile(-1368, -17, 61); b.pile(-1365, -16, 62)                              # the end is broken: two piles stand alone
    b.p(x2 + 1, 62, -26, DECK); b.pile(x2 + 1, -26, 61); b.p(x2 + 1, 62, -25, DECK); b.p(x2 + 1, 63, -26, stairs("spruce_stairs", "west"))      # a landing at the water
    x, z = P.WRECK; y = 59                                                       # what is left of the third boat: a shelf of sand under three of water
    for i in range(-3, 4):
        for j in range(-3, 4):
            if abs(i) + abs(j) > 5: continue
            b.under(x + i, z + j, y, "minecraft:sand" if hsh(x + i, 1, z + j, 33) < 0.7 else "minecraft:gravel") if gh(x + i, z + j) < y else b.p(x + i, y, z + j, "minecraft:sand")
            b.p(x + i, y - 1, z + j, P.ROCK)
            for k in range(y + 1, 63): b.p(x + i, k, z + j, WATER)
    for i, s in ((-2, "minecraft:spruce_slab[type=bottom,waterlogged=true]"), (-1, "minecraft:spruce_slab[type=bottom,waterlogged=true]"), (1, "minecraft:spruce_trapdoor[facing=west,half=bottom,open=true,powered=false,waterlogged=true]")): b.p(x + i, y + 1, z + 3, s)
    b.p(x - 2, y + 1, z + 2, "minecraft:spruce_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=true]")
    meta["boats"] = [[x + 0.0, 62.6, z, 0.0] for x, z in P.BOATS]; meta["oars"] = [x + 0.5, y + 1.09, z + 0.5]; meta["pad"] = list(P.PAD); meta["hearth"] = list(P.HEARTH); meta["dock_end"] = [-1366.5, 64, -20.5]; meta["pad_in"] = [-1366, 64, -36]


def pines(b, meta):
    """dead pines in clumps: bare trunks, a few stubs of branches"""
    keep = {(x, z) for x, z, _ in meta["surf"]}; r = [(P.CHAPEL[0] - 3, P.CHAPEL[1] - 3, P.CHAPEL[2] + 3, P.CHAPEL[3] + 2), (P.WELL[0] - 4, P.WELL[1] - 4, P.WELL[2] + 4, P.WELL[3] + 4), (P.PAD[0] - 1, P.PAD[1] - 1, P.PAD[2] + 1, P.PAD[3] + 1), (P.DOCK[0] - 3, P.DOCK[1] - 2, P.DOCK[2] + 3, P.DOCK[3])]
    c = []
    for (x, z), t in b.T.items():
        if t < 65 or any(q[0] <= x <= q[2] and q[1] <= z <= q[3] for q in r) or any((x + i, z + j) in keep for i in range(-3, 4) for j in range(-3, 4)): continue
        if max(abs(b.T.get((x + i, z + j), 0) - t) for i in (-1, 0, 1) for j in (-1, 0, 1)) > 2 or z > -6: continue
        c.append((vnoise3(x, 1, z, 11, 4726) + 0.35 * hsh(x, 5, z, 34), x, z, t))
    out = []
    for _, x, z, t in sorted(c, reverse=True):
        if len(out) == 32: break
        if all(max(abs(x - a), abs(z - d)) >= 3 for a, d, _ in out) and sum(math.hypot(x - a, z - d) < 9 for a, d, _ in out) < 5: out.append((x, z, t))
    for x, z, t in out:
        n = 5 + int(7 * hsh(x, 6, z, 34)); b.p(x, t, z, "minecraft:coarse_dirt")
        for y in range(t + 1, t + 1 + n): b.p(x, y, z, "minecraft:spruce_log[axis=y]")
        for i, (dx, dz, ax) in enumerate(((1, 0, "x"), (-1, 0, "x"), (0, 1, "z"), (0, -1, "z"))):
            y = t + 3 + int((n - 3) * hsh(x + i, 7, z, 34))
            if hsh(x, 8 + i, z, 34) < 0.45 and y < t + n and not b.solid(x + dx, y, z + dz): b.p(x + dx, y, z + dz, "minecraft:spruce_log[axis=%s]" % ax)
    meta["pines"] = [[x, t + 1, z] for x, z, t in out]


# ------------------------------------------------------------------ the gods on the shore
def nbt(name, cells, o):
    p = os.path.join(P.OUT, "isle_%s.txt" % name); d = os.path.join(P.ROOT, "datapack/data/last_ember/structure/isle"); os.makedirs(d, exist_ok=True)
    with open(p, "w") as f:
        for q in sorted(cells, key=lambda q: (q[1], q[0], q[2])): f.write("%d %d %d %s\n" % (*q, cells[q]))
    subprocess.run(["tools/blockwriter.sh", "nbt", p, *map(str, o), os.path.join(d, name + ".nbt")], check=True, cwd=P.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def gods(b, meta, write):
    meta["gods"] = []
    for side, X, Z in P.GODS:
        body, H = GODS.god(side); z0, z1 = Z - 6, Z + 6
        for x in range(X - 7, X + 8):
            for z in range(z0 - 1, min(z1 + 1, 15) + 1):
                d = max(abs(x - X) - 5, abs(z - Z) - 5, 0)
                if d > 2: continue
                t = P.GY - 1 - 2 * d
                for y in range(t, 40, -1):
                    if y <= gh(x, z) and b.solid(x, y, z): break
                    b.p(x, y, z, GODS.SEAT if y > t - 2 else P.ROCK)
                for y in range(t + 1, max(gh(x, z), SEA) + 1): b.p(x, y, z, WATER if y <= SEA else AIR)
                for y in range(63, 73): b.p(x, y, z, AIR)
        for q, s in body.items(): b.p(*q, s)
        for q, s in H["east"].items(): b.p(*q, s)
        o = [min(q[i] for q in H["east"]) for i in range(3)]
        if write: nbt("head_%s_east" % side, H["east"], o); nbt("head_%s_west" % side, H["west"], o)
        pr = next(q for q in sorted(H["east"]) if H["east"][q] == LAMP and H["west"][q] != LAMP); meta["gods"].append({"id": side, "o": o, "probe": list(pr), "mid": [X + 0.5, 66, Z + 0.5], "n": len(H["east"])})


# ------------------------------------------------------------------ the chapel, its fresco
def chapel(b, meta):
    x1, z1, x2, z2 = P.CHAPEL; f = P.CF
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            e = x in (x1, x2) or z in (z1, z2); b.p(x, f, z, WALL if e else FLOOR); b.p(x, f - 1, z, P.ROCK); b.under(x, z, f - 2, P.ROCK)
            for y in range(f + 1, f + 12): b.p(x, y, z, AIR)
            if not e: continue
            if z == z1: n = 8 if x1 < x < x2 else 7
            elif z == z2 and -1408 <= x <= -1406: n = 0
            else: n = 2 + int(3.99 * vnoise3(x, 2, z, 3.4, 4727)); n = max(n, 5 if z <= z1 + 2 else 2)
            for k in range(1, n + 1): b.p(x, f + k, z, WALL)
            if n and z != z1 and hsh(x, 4, z, 35) < 0.3: b.p(x, f + n + 1, z, slab("stone_brick_slab"))
    for x in (x1, x2):                                                           # buttresses beside the wall that stood
        for k in range(1, 5): b.p(x, f + k, z1 + 1, WALL)
    c = {"o": "minecraft:calcite", "r": "minecraft:cobbled_deepslate", "w": "minecraft:polished_andesite", "l": "minecraft:cyan_terracotta", "d": RIB, "D": "minecraft:dark_prismarine", "h": "minecraft:prismarine"}
    F = ["oorrroo", "ooolooo", "hooloo" + "h", "DodddoD", "DDdldDD"]
    for r, row in enumerate(F):
        for i, k in enumerate(row): b.p(x1 + 2 + i, f + 7 - r, z1, c[k])
    for x in (x1 + 1, x2 - 1):
        for k in range(1, 9): b.p(x, f + k, z1, "minecraft:chiseled_stone_bricks" if k in (1, 8) else "minecraft:stone_bricks")
    for x in range(x1 + 2, x2 - 1): b.p(x, f + 8, z1, "minecraft:stone_bricks"); b.p(x, f + 2, z1, "minecraft:stone_bricks"); b.p(x, f + 9, z1, slab("stone_brick_slab"))
    m = (x1 + x2) // 2; b.p(m, f + 2, z1 + 1, sign("spruce_wall_sign", "facing=south", CREED))
    for x in range(m - 1, m + 2): b.p(x, f + 1, z1 + 1, "minecraft:smooth_stone_slab[type=bottom]") if x != m else b.p(x, f + 1, z1 + 1, "minecraft:chiseled_stone_bricks")
    for x, z, n in ((x1 + 3, z1 + 5, 3), (x2 - 3, z1 + 5, 1), (x1 + 3, z1 + 9, 1), (x2 - 3, z1 + 9, 2)):      # what is left of four posts
        for k in range(1, n + 1): b.p(x, f + k, z, "minecraft:stone_brick_wall")
    for x, z, s in ((x1 + 1, z2 - 1, WALL), (x1 + 2, z2 - 1, slab("cobblestone_slab")), (x2 - 1, z1 + 7, WALL), (x2 - 1, z1 + 8, slab("stone_brick_slab")), (x1 + 1, z1 + 6, slab("mossy_stone_brick_slab")), (x2 - 1, z2 - 2, "minecraft:moss_carpet"), (x1 + 1, z1 + 3, "minecraft:moss_carpet"), (x2 - 2, z1 + 6, "minecraft:moss_carpet")): b.p(x, f + 1, z, s)
    x1, z1, x2, z2 = P.YARD
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1): b.p(x, f, z, FLOOR if hsh(x, 5, z, 35) < 0.7 else P.GROUND)
    meta["chapel_in"] = [-1407, 102, -60]; meta["fresco"] = [P.CHAPEL[0] + 2, f + 3, P.CHAPEL[1], P.CHAPEL[0] + 8, f + 7, P.CHAPEL[1]]


# ------------------------------------------------------------------ the well, the passage, the pool
def well(b, meta):
    x1, z1, x2, z2 = P.WELL; f = P.CF; wf = P.WF
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            e = not (x1 <= x <= x2 and z1 <= z <= z2)
            for y in range(wf - 4, f + 1):
                if e: b.p(x, y, z, RIB if (y - wf) % 12 == 5 else SHAFT)
                else: b.p(x, y, z, SHAFT if y <= wf else AIR)
            if e: b.under(x, z, wf - 5, P.ROCK)
            for y in range(f + 1, f + 8): b.p(x, y, z, AIR)
            if e and not (z == z1 - 1 and x2 - 1 <= x <= x2):                     # the ruined annex round the shaft
                for k in range(1, 2 + int(2.6 * vnoise3(x, 3, z, 2.8, 4728))): b.p(x, f + k, z, WALL)
    hx1, hz1, hx2, hz2 = P.HOLE
    for x in range(hx1, hx2 + 1):
        for z in range(hz1, hz2 + 1):
            for y in range(wf - 2, wf + 1): b.p(x, y, z, WATER)
    pads = {"ne": (x2 - 1, z1), "nw": (x1, z1), "sw": (x1, z2 - 1), "se": (x2 - 1, z2 - 1)}; order = ["ne", "nw", "sw", "se"]; run = {"ne": ((-1, 0), "east"), "nw": ((0, 1), "north"), "sw": ((1, 0), "west"), "se": ((0, -1), "south")}      # from this corner down
    way = [[x2 - 0.0, f + 1, z1 - 2]]
    for k in range(21):
        c = order[k % 4]; L = f - 3 * k; px, pz = pads[c]
        for i in (0, 1):
            for j in (0, 1): b.p(px + i, L, pz + j, SHAFT); (b.p(px + i, L - 1, pz + j, "minecraft:cobblestone_slab[type=top]") if k < 20 else b.under(px + i, pz + j, L - 1, SHAFT))
        way.append([px, L + 1, pz]); (dx, dz), face = run[c]
        steps = [(L - i, (i + 1)) for i in range(3)] if k < 20 else [(wf + 1, 1)]
        for y, i in steps:
            for j in (0, 1):
                if dx: q = ((px if dx < 0 else px + 1) + dx * i, pz + j)
                else: q = (px + j, (pz if dz < 0 else pz + 1) + dz * i)
                b.p(q[0], y, q[1], stairs("stone_brick_stairs" if hsh(q[0], y, q[1], 36) < 0.6 else "mossy_stone_brick_stairs" if hsh(q[0], y, q[1], 37) < 0.4 else "cobblestone_stairs", face))
                if y - 1 > wf: b.p(q[0], y - 1, q[1], SHAFT)
            # the rail stands in the opening, at the edge of it
            if c == "ne": r = ((px + dx * i), hz1, "south")
            elif c == "nw": r = (hx1, pz + 1 + dz * i, "east")
            elif c == "sw": r = (px + 1 + dx * i, hz2, "north")
            else: r = (hx2, pz + dz * i, "west")
            if k < 20: b.p(r[0], y + 1, r[1], trap("iron_trapdoor", r[2]))
    for x in (x2 - 1, x2): b.p(x, f, z1 + 2, SHAFT); b.p(x, f + 1, z1 + 2, "minecraft:stone_brick_wall")      # nobody walks off the first landing to the south
    for q in ((x1 - 1, wf + 5, -48), (x2 + 1, wf + 8, -48), (-1411, wf + 6, z1 - 1)): b.p(*q, LAMP)
    meta["well"] = {"box": [x1, wf, z1, x2, f, z2], "hole": [hx1, hz1, hx2, hz2], "top": [x2, f + 1, z1 + 1], "bottom": [x1, wf + 1, z1 + 1], "floor": wf, "pads": way}


def passage(b, meta):
    px1, px2 = P.PX; f = P.WF; pz1, pz2 = P.POOL; s1, s2 = P.SUMP; o1, o2 = P.OUTLET; mx = px1 + 1; lamps = []
    for z in range(P.DRY[0], P.DRY[1] + 1):                                       # dry: the floor on 40, three of air
        rib = (z - P.DRY[0]) % 5 == 0
        for x in range(px1 - 1, px2 + 2):
            for y in range(f, f + 5):
                e = x in (px1 - 1, px2 + 1) or y in (f, f + 4); b.p(x, y, z, (RIB if rib else PASS) if e else AIR)
        if (z - P.DRY[0]) % 10 == 5: q = (mx, f + 4, z); b.p(*q, LAMP); lamps.append(q)
    for z in range(pz1, pz2 + 2):                                                 # the pool, the wall behind it with the sign
        for x in range(px1 - 1, px2 + 2):
            for y in range(35, f + 5):
                e = x in (px1 - 1, px2 + 1) or y in (35, f + 4) or z == pz2 + 1; b.p(x, y, z, RIB if e else AIR if y > f else WATER)
    for y in range(35, f): 
        for x in range(px1, px2 + 1): b.p(x, y, pz1 - 1, RIB)
    for x in range(px1, px2 + 1): b.p(x, f, pz1, "minecraft:prismarine_brick_slab[type=bottom,waterlogged=true]")
    b.p(mx, f + 2, pz2, sign("dark_oak_wall_sign", "facing=north", COUNT)); b.p(px1 - 1, f + 2, pz1 + 1, LAMP)
    for z in range(s1, o2 + 2):                                                   # under water: the flooded way, then up through the floor of the sea
        up = o1 <= z <= o2; end = z == o2 + 1; g = max(gh(x, z) for x in range(px1 - 1, px2 + 2)); top = g + 1 if up or end else 39
        for x in range(px1 - 1, px2 + 2):
            for y in range(35, top + 1):
                e = x in (px1 - 1, px2 + 1) or y == 35 or end or (y == 39 and not up)
                if up and not e and y == top: b.p(x, y, z, WATER)
                elif e: b.p(x, y, z, RIB if (z - s1) % 3 == 0 or up or end else PASS)
                else: b.p(x, y, z, WATER)
        if not up and not end:
            for x in range(px1 - 1, px2 + 2): b.under(x, z, 34, P.ROCK)
    for z in (s1 + 2, s1 + 6): b.p(mx, 39, z, LAMP); lamps.append((mx, 39, z))
    for x in (px1 - 1, px2 + 1):
        for z in (o1 - 1, o2 + 1):
            t = max(y for y in range(35, 60) if b.solid(x, y, z)); b.p(x, t + 1, z, LAMP); lamps.append((x, t + 1, z))
    for z in (25, 28):                                                            # posts with light up to the gate
        for x in (px1 - 1, px2 + 1): t = gh(x, z); b.p(x, t + 1, z, "minecraft:prismarine_wall[waterlogged=true]"); b.p(x, t + 2, z, LAMP); lamps.append((x, t + 2, z))
    meta["pass"] = {"in": [mx, f + 1, P.DRY[0]], "pool": [mx, f + 1, pz1 - 1], "shore": [mx + 0.5, f + 1, pz1 - 1.0], "dry": [px1, f + 1, P.DRY[0], px2, f + 3, P.DRY[1]], "sump": [px1, 36, s1, px2, 38, s2], "outlet": [mx, 38, o1 + 1], "sign": [mx, f + 2, pz2], "ash": [[x, f + 1, z] for z in (pz1 - 2, pz1 - 3, pz1 - 4) for x in (px1, px2, mx)]}; meta["lamps"] = [list(q) for q in lamps]


def voids(b):
    """nature's hollows within 4 of the well, the passage and the flooded way become rock, the water in them too"""
    mine = set(b.v); n = 0; bx = [(P.WELL[0], P.WF, P.WELL[1], P.WELL[2], P.CF, P.WELL[3]), (P.PX[0], 36, P.DRY[0], P.PX[1], 43, P.POOL[1]), (P.PX[0], 36, P.SUMP[0], P.PX[1], 38, P.OUTLET[1])]; seen = set()
    for r in bx:
        for x in range(r[0] - 5, r[3] + 6):
            for z in range(r[2] - 5, r[5] + 6):
                for y in range(max(33, r[1] - 5), min(r[4] + 5, gh(x, z)) + 1):
                    q = (x, y, z)
                    if q in mine or q in seen: continue
                    seen.add(q)
                    if not b.solid(*q): b.p(*q, P.ROCK); n += 1
    return n


def build(write=False):
    import isle_temple as TM
    S = P.Before(); b = W(S); meta = {}
    ground(b, meta); dock(b, meta); gods(b, meta, write); pines(b, meta); chapel(b, meta); well(b, meta); passage(b, meta); meta["voids"] = voids(b); TM.temple(b, meta, write)
    r = P.WELL; q = P.CHAPEL; g = P.GODS
    meta["zones"] = [("isle_well", [q[0] - 2, 34, q[1] - 2, q[2] + 2, 113, r[3] + 2], "", "the chapel with the fresco and the well"), ("isle_well_low", [P.PX[0] - 3, 34, r[3] + 2, P.PX[1] + 3, 47, P.OUTLET[1] - 1], "", "the passage to the temple, dry and flooded"),
                     ("isle_gods", [g[0][1] - 8, 44, g[1][2] - 7, g[1][1] + 8, 73, 15], "", "both gods of the shore"), ("isle_temple", list(P.ZTEMPLE), "no_spawn,no_blink,no_chorus", "the Sunken Temple")]
    connect.connect(b)
    for k in b.v:
        if not S.inside(*k): raise SystemExit("out of the box: %s" % (k,))
    return b, meta


def main():
    P.checks(); b, meta = build(True); b.write_placements(os.path.join(P.OUT, "isle.txt")); json.dump(meta, open(os.path.join(P.OUT, "isle.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(b); print("isle: %d blocks, pines %d, voids filled %d" % (len(b.v), len(meta["pines"]), meta["voids"]))
    if "--blocks" in sys.argv: return
    import isle_dp; isle_dp.run(meta)


if __name__ == "__main__": main()
