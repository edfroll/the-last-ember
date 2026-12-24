#!/usr/bin/env python3
"""T-049: the blocks of the band of the Ebb (Р2): three camps in two states, five traces, the footpath. Run by tools/build/ebb_step.sh.

  python3 tools/build/ebb_build.py     -> server/build/r2/ebb.txt (tools/blockwriter.sh apply), ebb.json (the points: datapack, tests, bot,
                                          shots), templates structure/ebb/camp<k>_<live|gone>.nbt, then ebb_dp.run
Only blocks are written, every decision is made from <box>_before.npz and ground.npz: a repeat writes the same."""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import connect, ebb_hull as HL, ebb_plan as P
from bands_build import Frame, st, trapdoor, slab, stairs, campfire, chain, barrel, chest, camp_points
from bands_trail import D as DIRS4, side
from castle_build import PatchMix, vnoise3
from ebb_plan import AIR, WATER, SEA, gh, wet
from isle_build import SOFT, nm, sign
from lib import B, h as hsh
RUIN = PatchMix({"stone": 30, "cobblestone": 30, "andesite": 24, "mossy_cobblestone": 16}, 4901); ROCK = PatchMix({"stone": 60, "andesite": 40}, 4703)
CRAG = PatchMix({"stone": 52, "andesite": 34, "tuff": 8, "moss_block": 6}, 4702); EARTH = PatchMix({"dirt": 80, "coarse_dirt": 20}, 4902)
TROD = PatchMix({"coarse_dirt": 46, "rooted_dirt": 18, "podzol[snowy=false]": 18, "gravel": 18}, 4903); SHORE = PatchMix({"stone": 40, "andesite": 25, "gravel": 20, "mossy_cobblestone": 15}, 4905)
HULL = PatchMix({"dark_oak_planks": 70, "spruce_planks": 30}, 4906, 4.0); WOOL = ("light_gray_wool", "cyan_wool"); CAR = ("light_gray_carpet", "cyan_carpet"); STONE = ("stone", "andesite")
FENCE = "spruce_fence"; KELP = "dried_kelp_block"; WEB = "cobweb"; LOG = "minecraft:stripped_spruce_log[axis=%s]"
HOOK = ["..X", "..X", "X.X", "X.X", "XXX"]                              # the band's sign: a hook, its point up
CAGE = "iron_bars"; CONTAINERS = ("barrel", "chest"); D8 = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
TREE = lambda s: s.endswith(("_log", "_wood", "_leaves")); VOID = ("air", "cave_air", "water", "lava")


class W(B):
    """the model over the natural ground of one or several boxes"""
    def __init__(self, S, name="ebb"): super().__init__(name); self.S = S
    def p(self, x, y, z, s): self.v[(x, y, z)] = (s if ":" in s.split("[")[0].split("{")[0] else "minecraft:" + s) if isinstance(s, str) else s.at(x, y, z)
    def now(self, x, y, z): return self.v.get((x, y, z)) or self.S.get(x, y, z) or AIR
    def solid(self, x, y, z): return nm(self.now(x, y, z)) not in SOFT
    def under(self, x, z, y, s):
        while y > 33 and (y > gh(x, z) or not self.solid(x, y, z)): self.p(x, y, z, s); y -= 1


# ------------------------------------------------------------------ the ground
def fell(b, cols, r=1):
    """the trees whose trunks stand on `cols` (or within r) go whole with their crowns; crowns of standing trees stay"""
    S = b.S; near = {(x + i, z + j) for x, z in cols for i in range(-r, r + 1) for j in range(-r, r + 1)}; q = []; logs = set()
    for x, z in near:
        for y in range(gh(x, z) + 1, gh(x, z) + 4):
            s = S.get(x, y, z)
            if s and nm(s).endswith(("_log", "_wood")): q.append((x, y, z))
    logs = set(q)
    while q:
        x, y, z = q.pop()
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    n = (x + i, y + k, z + j)
                    if n not in logs and nm(S.get(*n)).endswith(("_log", "_wood")): logs.add(n); q.append(n)
    for c in logs:
        if c not in b.v: b.p(*c, AIR)
    done = set()
    for x, y, z in logs:
        for i in range(-4, 5):
            for j in range(-4, 5):
                for k in range(-3, 5):
                    n = (x + i, y + k, z + j)
                    if n in done: continue
                    done.add(n); s = nm(S.get(*n))
                    if s.endswith("_leaves") and n not in b.v and not any(nm(S.get(n[0] + a, n[1] + e, n[2] + c)).endswith("_log") and (n[0] + a, n[1] + e, n[2] + c) not in logs for a in range(-3, 4) for c in range(-3, 4) for e in range(-3, 2)): b.p(*n, AIR)
    return len(logs)


def grade(b, F, keep=(), top=None, cone=7, strip={}):
    """the ground of F {(x, z): the block one stands on}, slopes 1:1 back to nature; over it nothing grows; springs in the cut faces go.
    `top(x, z, y)`: what lies on top of a cell of F (None: as nature has it); `strip`: a way built before, the slopes respect it"""
    T = {}; F = {**F, **{q: y for q, y in strip.items() if q not in F}}
    for (x, z) in {(x + i, z + j) for x, z in F for i in range(-cone, cone + 1) for j in range(-cone, cone + 1)}:
        if (x, z) in F: T[(x, z)] = F[(x, z)]; continue
        if (x, z) in keep or b.S.where(x, 70, z) is None: continue
        g = gh(x, z); lo, hi = -99, 999
        for i in range(-cone, cone + 1):
            for j in range(-cone, cone + 1):
                t = F.get((x + i, z + j))
                if t is not None: d = max(abs(i), abs(j)); lo, hi = max(lo, t - d), min(hi, t + d)
        n = g if wet(x, z) else (max(min(g, hi), lo) if lo <= hi else hi)
        if n != g: T[(x, z)] = n
    for (x, z), n in T.items():
        g = gh(x, z); f = (x, z) in F
        if (x, z) in strip: continue
        if f or n != g:
            y = n + 1
            while y <= g or y <= n + 3 or nm(b.S.get(x, y, z)) not in ("air", "cave_air"):
                if nm(b.S.get(x, y, z)).endswith(("_log", "_leaves")) and y > g + 1 and not f: break
                if (x, y, z) not in b.v: b.p(x, y, z, AIR)
                y += 1
            s = b.S.get(x, g, z) if g > n else None; nt = nm(s) if s else ""
            for y in range(g + 1, n): b.p(x, y, z, EARTH)
            if n > g: b.p(x, g, z, EARTH)
            if n != g: b.p(x, n, z, (s if nt in ("grass_block", "podzol", "coarse_dirt", "stone", "andesite", "gravel", "moss_block") else "grass_block[snowy=false]"))
        t = top(x, z, n) if f and top else None
        if t: b.p(x, n, z, t)
        for y in range(n - 1, n - 4, -1):
            if nm(b.now(x, y, z)) in VOID: b.p(x, y, z, EARTH)
    for (x, z), n in T.items():                                            # no water runs out of a face that was cut
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for y in range(n + 1, gh(x + i, z + j) + 1):
                if (x + i, z + j) not in T and nm(b.now(x + i, y, z + j)) in ("water", "lava"): b.p(x + i, y, z + j, ROCK)
    return T


def natural_springs(b, cells, r=14):
    """water and lava hidden in the hill higher than the way within r: rock (once the server runs they would flow over it)"""
    n = 0; low = min(y for _, y, _ in cells); by = {}
    for x, y, z in cells: by.setdefault((x // 8, z // 8), []).append((x, y, z))
    seen = set()
    for (i, j), c in by.items():
        y0 = min(q[1] for q in c)
        for x in range(i * 8 - r, i * 8 + 8 + r):
            for z in range(j * 8 - r, j * 8 + 8 + r):
                if b.S.where(x, 70, z) is None or wet(x, z): continue
                for y in range(y0 + 1, gh(x, z) + 1):
                    if (x, y, z) not in seen and (x, y, z) not in b.v and nm(b.S.get(x, y, z)) in ("water", "lava"): seen.add((x, y, z)); b.p(x, y, z, ROCK); n += 1
    return n


# ------------------------------------------------------------------ what every place has
def hook(F, u0, v0, look="front", top=True, base=None):
    """the sign on a standing stone: a calcite face 5 x 6, the hook 3 x 5 in relief before it, looking `look`; returns the cells of the hook"""
    du, dv = {"front": (1, 0), "left": (0, 1), "right": (0, -1)}[look]; fu, fv = {"front": (0, -1), "left": (-1, 0), "right": (1, 0)}[look]
    g = base if base is not None else min(F.y(u0 + du * k, v0 + dv * k) for k in range(5)); out = []
    for k in range(5):
        u, v = u0 + du * k, v0 + dv * k; x, z = F.xz(u, v)
        for y in range(min(F.base(x, z), g) + 1, g + 8):
            if y == g + 7 and k in (0, 4): continue
            F.v[(x, y, z)] = CRAG.at(x, y, z) if y in (g + 1, g + 7) or k in (0, 4) and y < g + 3 else "minecraft:calcite"
        xb, zb = F.xz(u - fu, v - fv)
        for y in range(min(F.base(xb, zb), g) + 1, g + 7 - (k in (0, 4)) - (hsh(xb, 1, zb, 4910) < 0.4)): F.v[(xb, y, zb)] = CRAG.at(xb, y, zb)
        if 1 <= k <= 3:
            xf, zf = F.xz(u + fu, v + fv)
            for r in range(5):
                if HOOK[r][k - 1] == "X": F.v[(xf, g + 6 - r, zf)] = "minecraft:polished_blackstone"; out.append((xf, g + 6 - r, zf))
            for y in range(F.base(xf, zf) + 1, g + 2): F.v[(xf, y, zf)] = CRAG.at(xf, y, zf)
    return out


def ring(F, u, v, live):
    F.put(u, v, 0, "stone"); F.put(u, v, 1, campfire(live, F.d("front")))
    for a, c in ((-1, -1), (1, -1), (-1, 1), (1, 1)): F.put(u + a, v + c, 1, slab(("cobblestone", "andesite")[(a * c) > 0]))


def rack(F, u, v, live, n=4):
    """a net to dry on stakes along u"""
    for k in range(0, n, n - 1):
        for y in (1, 2, 3): F.put(u + k, v, y, st(FENCE)) if live or k == 0 or y == 1 else None
    for k in range(1, n - 1):
        if live: F.put(u + k, v, 3, st(FENCE)); F.put(u + k, v, 2, WEB)
        elif k == 1: F.put(u + k, v, 1, WEB)


def crate(F, u, v, kind=0): F.put(u, v, 1, ("spruce_planks", LOG % "y", KELP, "composter[level=0]")[kind])
def roll(F, u, v, along="u", c=0):
    a = (1, 0) if along == "u" else (0, 1); F.put(u, v, 1, WOOL[1 - c]); F.put(u + a[0], v + a[1], 1, CAR[c]); F.put(u + 2 * a[0], v + 2 * a[1], 1, CAR[c])


# ======================================================================== Л2: the ruins (camp 1, 18 x 16; u 17 is the edge towards the sea)
def L2_common(F):
    U, V = F.U, F.V
    def wall(u, v, n):
        for y in range(1, n + 1): F.put(u, v, y, RUIN.at(*F.at(u, v, y)))
        if hsh(*F.at(u, v, 0), 4911) < 0.35 and not (u == 1 and 7 <= v <= 10): F.put(u, v, n + 1, slab(("cobblestone", "mossy_cobblestone")[u % 2]))
    for u in range(1, 13): wall(u, V - 2, max(1, round(5.4 - 0.32 * u + 1.6 * vnoise3(u, 1, 3, 3.0, 4912) - 0.8)))
    for v in range(4, V - 2): wall(1, v, 5 if 7 <= v <= 10 else max(1, round(1 + 0.42 * (v - 3) + 1.4 * vnoise3(3, 1, v, 3.0, 4913))))
    for u, v, n in ((12, V - 3, 2), (12, V - 4, 1), (2, 4, 2), (3, 4, 1)): wall(u, v, n)
    for y in (2, 3): F.put(6, V - 2, y, AIR)                              # a window
    for y in range(1, 8): F.put(2, V - 3, y, "furnace[facing=%s,lit=false]" % F.d("front") if y == 1 else "bricks" if y < 7 else "brick_wall")
    for u, v, s in ((13, V - 2, slab("cobblestone")), (14, V - 3, "mossy_cobblestone"), (10, V - 3, slab("mossy_cobblestone")), (4, 3, slab("andesite")), (15, V - 1, slab("cobblestone"))): F.put(u, v, 1, s)
    # the cage: empty, its door stands open
    for u in range(4, 8):
        for v in range(1, 5):
            c = u in (4, 7) and v in (1, 4); e = u in (4, 7) or v in (1, 4); F.put(u, v, 0, "spruce_planks"); F.put(u, v, 4, slab("spruce"))
            for y in (1, 2, 3): F.put(u, v, y, "stripped_spruce_log[axis=y]" if c else CAGE if e else AIR)
    for y in (1, 2): F.put(7, 2, y, AIR)
    F.put(5, 3, 3, chain("y")); F.put(5, 3, 1, "gray_carpet")
    # the leader's table at the edge towards the sea
    for v in (7, 8): F.put(U - 2, v, 1, "spruce_slab[type=top,waterlogged=false]")
    F.put(U - 3, 7, 1, stairs("spruce", F.d("right")))
    F.palm = hook(F, 9, 1, "front")
    return dict(chest=F.at(4, V - 3, 1), chest_facing=F.d("front"), table=F.at(U - 2, 8, 1), oars=[(*F.at(2, 11, 1), 90 if F.f in "NS" else 0)])


def L2(F, live):
    U, V = F.U, F.V
    for i in range(2, 9):
        for j in range(V - 9, V - 2):
            if live or (i < 6 and j > V - 7 and (i + j) % 5): F.put(i, j, 5 if j >= V - 5 else 4, WOOL[(i // 2 + j // 3) % 2])
    for u, n in ((8, 4), (2, 4)):
        for y in range(1, n if live or u == 2 else 2): F.put(u, V - 9, y, st(FENCE))
    if not live:
        for u, v, k in ((7, V - 6, 0), (8, V - 6, 1), (7, V - 7, 0)): F.put(u, v, 1, WOOL[k])
    for v in ((V - 5, V - 7, V - 9) if live else (V - 5,)): roll(F, 3, v, "u", v // 2 % 2)
    fu, fv = 11, 8; ring(F, fu, fv, live)
    if live:
        for a in (-1, 1): F.put(fu + a, fv, 1, st(FENCE)); F.put(fu + a, fv, 2, st(FENCE))
        for a in (-1, 0, 1): F.put(fu + a, fv, 3, slab("spruce"))
        F.put(fu + 3, fv + 2, 1, LOG % F.axis("v")); F.put(fu + 3, fv + 3, 1, LOG % F.axis("v"))
        for u, v, k in ((11, V - 4, 2), (12, V - 6, 0), (13, V - 5, 1), (13, V - 6, 2)): crate(F, u, v, k)
        F.put(13, V - 6, 2, slab("spruce"))
    else:
        for a, c in ((0, 1), (1, 0), (-1, 0)): F.put(fu + a, fv + c, 1, "gray_carpet")
        for u, v, k in ((12, V - 6, 3), (13, V - 4, 0)): crate(F, u, v, k)
        F.put(fu + 2, fv + 3, 1, "cauldron"); F.put(9, 6, 1, "dead_bush"); F.put(14, 12, 1, "dead_bush")
    rack(F, 13, 4, live)
    pts = [("sentry", 1, 8, 6, "front"), ("table", U - 4, 9, 1, "left"), ("sleep", 3, V - 5, 1, "right"), ("sleep", 3, V - 7, 1, "right"), ("fire", fu + 1, fv + 2, 1, "front")]
    return dict(points=camp_points(F, pts), fire=F.at(fu, fv, 1), lights=[F.at(fu, fv, 1)] if live else [])


# ======================================================================== Л3: under the rock (camp 2, 12 x 10)
def L3_common(F, b):
    """v 0..1 the porch, v 2 the brow, v 3..8 the hollow: 3 of air on L + 1..3; where the slope is lower the rock is built"""
    U, V = F.U, F.V; L = F.base(0, 0)
    for u in range(U):
        for v in range(2, V):
            x, z = F.xz(u, v); inner = 1 <= u <= U - 2 and v <= V - 2; mouth = v == 2 and 2 <= u <= U - 3
            roof = L + 5 + (0 if v == 2 else 1) - (u in (0, U - 1)); roof = max(roof, min(gh(x, z), L + 6)) if v > 3 else roof
            for y in range(L + 1, roof + 1):
                s = AIR if (inner and v > 2 or mouth) and y <= L + 3 else CRAG.at(x, y, z)
                if y > gh(x, z) or s == AIR or y <= L + 5: F.v[(x, y, z)] = s
    for u in range(1, U - 1):                                                    # the overhang over the porch, sooty from below
        x, z = F.xz(u, 1); F.v[(x, L + 5, z)] = CRAG.at(x, L + 5, z)
        if hsh(x, 2, z, 4914) < 0.6: F.v[(x, L + 4, z)] = stairs("cobblestone", F.d("back"), "top")
        x, z = F.xz(u, 2); F.v[(x, L + 4, z)] = "minecraft:blackstone" if 4 <= u <= 7 else CRAG.at(x, L + 4, z)
    for u, v in ((1, 3), (U - 2, V - 2), (1, V - 2)):                             # the corners of the hollow are not square
        for y in (1, 2, 3): F.put(u, v, y, CRAG.at(*F.at(u, v, y)))
    fu, fv = U // 2, V - 2; x, z = F.xz(fu, fv)                                   # the smoke's slot
    for y in range(L + 4, max(gh(x, z), L + 6) + 3): F.v[(x, y, z)] = AIR
    return dict(barrel=F.at(2, V - 2, 1), barrel_facing="up")


def L3(F, live):
    U, V = F.U, F.V; fu, fv = U // 2, V - 2
    F.put(fu, fv, 0, "stone"); F.put(fu, fv, 1, campfire(live, F.d("front")))
    for a, c in ((-1, 0), (1, 0), (0, -1)): F.put(fu + a, fv + c, 1, slab(("cobblestone", "andesite")[abs(a)]) if live else "gray_carpet")
    for u in (3, 5, 7):
        if live or u == 5: F.put(u, 1, 4, st("cyan_wall_banner", facing=F.d("front")))
    for u, v in (((2, 4), (2, 6), (U - 5, 5)) if live else ((2, 4),)): roll(F, u, v, "u", v // 2 % 2)
    F.put(U - 2, 3, 1, WEB); F.put(U - 2, 4, 2, WEB) if live else None
    if live: crate(F, U - 2, 4, 2); crate(F, U - 2, 6, 0); F.put(U - 2, 6, 2, KELP); crate(F, U - 3, V - 2, 1)
    else: crate(F, U - 2, 6, 3); F.put(2, 6, 1, "cauldron"); F.put(8, 4, 1, "bone_block[axis=x]"); F.put(3, 0, 1, "dead_bush")
    pts = [("sentry", 3, 1, 1, "front"), ("fire", fu + 2, fv - 1, 1, "back"), ("sleep", 2, 4, 1, "right"), ("sleep", 2, 6, 1, "right"), ("sleep", U - 5, 5, 1, "left")]
    return dict(points=camp_points(F, pts), fire=F.at(fu, fv, 1), lights=[F.at(fu, fv, 1)] if live else [])


# ======================================================================== Л1: the wagon (camp 3, 14 x 12)
def wagon(F, u0, v0, broken):
    for i in range(6):
        for j in range(3):
            F.put(u0 + i, v0 + j, 1, slab("spruce", "top"))
            if j in (0, 2) and i in (0, 2, 5): F.put(u0 + i, v0 + j, 2, st(FENCE))
            elif j in (0, 2) and not (broken and i > 2): F.put(u0 + i, v0 + j, 2, trapdoor("spruce", F.d("front" if j == 0 else "back"), open_=True))
    for i in (1, 4):
        F.put(u0 + i, v0 - 1, 1, trapdoor("dark_oak", F.d("front"), open_=True))
        if not (broken and i == 4): F.put(u0 + i, v0 + 3, 1, trapdoor("dark_oak", F.d("back"), open_=True))


def L1(F, live):
    U, V = F.U, F.V; wagon(F, 1, V - 4, True); F.put(8, V - 2, 1, trapdoor("dark_oak", F.d("front")))
    for i in range(6):                                                            # the awning from the wagon towards the fire
        for j in range(3):
            if live or i < 2: F.put(1 + i, V - 8 + j, 4 if j else 3, WOOL[(i // 2 + j) % 2])
    for u, n in ((1, 3), (6, 3 if live else 2)):
        for y in range(1, n): F.put(u, V - 8, y, st(FENCE))
    for u in (1, 6) if live else (1,):                                             # its back lies on stakes; in the left camp a piece of it still does
        for y in (1, 2, 3): F.put(u, V - 6, y, st(FENCE))
    if not live: F.put(5, V - 7, 1, WOOL[1]); F.put(4, V - 7, 1, CAR[1])
    for u in ((2, 4) if live else (2,)):
        F.put(u, V - 6, 1, WOOL[u // 2 % 2]); F.put(u, V - 7, 1, CAR[u // 2 % 2])
    fu, fv = U - 5, 6; ring(F, fu, fv, live)
    if live:
        F.put(fu + 2, fv, 1, LOG % F.axis("v")); F.put(fu + 2, fv + 1, 1, LOG % F.axis("v")); crate(F, U - 2, V - 2, 2); crate(F, U - 3, V - 2, 2); F.put(U - 2, V - 2, 2, KELP); crate(F, U - 2, V - 4, 0); F.put(0, V - 4, 2, WEB); F.put(0, V - 4, 1, st(FENCE))
    else:
        for a, c in ((0, 1), (1, 0)): F.put(fu + a, fv + c, 1, "gray_carpet")
        crate(F, U - 2, V - 4, 3); F.put(fu + 3, fv - 2, 1, "cauldron"); F.put(fu - 2, fv + 3, 1, "dead_bush"); F.put(4, 2, 1, "dead_bush")
    pts = [("sentry", 6, 3, 1, "front"), ("fire", fu - 1, fv + 2, 1, "front"), ("fire", fu, fv - 2, 1, "back"), ("sleep", 2, V - 6, 1, "front"), ("sleep", 4, V - 6, 1, "front")]
    return dict(points=camp_points(F, pts), fire=F.at(fu, fv, 1), lights=[F.at(fu, fv, 1)] if live else [], barrel=F.at(9, V - 3, 1), barrel_facing="up")


# ======================================================================== the traces
def C1(F):
    """a wagon on its side by the road: the floor stands up like a wall, two wheels in the air"""
    for u in range(1, 6): F.put(u, 3, 1, "spruce_planks"); F.put(u, 3, 2, "spruce_planks" if u in (2, 3, 4) else slab("spruce"))
    for u in (1, 5): F.put(u, 4, 1, trapdoor("spruce", F.d("right" if u == 1 else "left"), open_=True))
    for u in (2, 5): F.put(u, 2, 2 if u == 2 else 1, trapdoor("dark_oak", F.d("front"), open_=True))
    F.put(6, 1, 1, trapdoor("dark_oak", F.d("front"))); F.put(3, 4, 1, WOOL[0]); F.put(4, 4, 1, "composter[level=0]"); F.put(2, 4, 1, CAR[0])
    F.put(6, 4, 1, "bone_block[axis=%s]" % F.axis("u")); F.put(6, 5, 1, CAR[0]); F.put(1, 1, 1, KELP); F.put(0, 4, 1, st(FENCE)); F.put(0, 4, 2, WEB)
    return dict(note=F.at(4, 1, 1), sign=None)


def C3(F):
    """a camp of travellers left in the middle of the evening (8 wide along the road, 10 deep)"""
    fu, fv = 3, 4; F.put(fu, fv, 1, campfire(False, F.d("front"))); F.put(fu + 1, fv, 1, "gray_carpet"); F.put(fu, fv + 1, 1, "gray_carpet")
    for a, c in ((-1, -1), (1, -1), (-1, 1)): F.put(fu + a, fv + c, 1, slab("cobblestone"))
    F.put(1, 7, 1, WOOL[0]); F.put(2, 7, 1, CAR[0]); F.put(1, 6, 1, CAR[1]); F.put(6, 6, 1, CAR[1]); F.put(6, 7, 1, WOOL[1]); F.put(4, 8, 1, CAR[0])
    F.put(6, 4, 1, "white_wool"); F.put(6, 3, 1, "white_carpet"); F.put(5, 2, 1, "composter[level=0]"); F.put(1, 3, 1, LOG % F.axis("v")); F.put(1, 4, 1, LOG % F.axis("v")); F.put(5, 6, 1, "cauldron")
    return dict(note=F.at(2, 2, 1), boots=F.at(3, 2, 1), sign=None)


def C4(F):
    """the hanging tree: a bare dark oak 2 x 2, empty chains, the board on the trunk"""
    tu, tv = 2, 3; H = 10
    for a in (0, 1):
        for c in (0, 1):
            for y in range(0, H + 1 - (a + c) % 2 * 2): F.put(tu + a, tv + c, y, "dark_oak_log[axis=y]")
    for a, c in ((-1, 0), (2, 1), (0, 2), (1, -1), (2, 0)): F.put(tu + a, tv + c, 0, "rooted_dirt"); F.put(tu + a, tv + c, 1, "dark_oak_wood[axis=y]") if (a, c) != (2, 0) else None
    ax, az = F.axis("u"), F.axis("v"); B_ = {}
    for k in (1, 2): B_[(tu + 1 + k, tv, 6)] = ax
    B_[(tu + 4, tv, 7)] = ax
    for k in (1, 2, 3): B_[(tu - k, tv + 1, 7 + (k > 2))] = ax
    for k in (1, 2, 3): B_[(tu + 1, tv - k, 8 + (k > 2))] = az
    for k in (1, 2): B_[(tu, tv + 1 + k, 9)] = az
    for (u, v, y), a in B_.items(): F.put(u, v, y, "dark_oak_log[axis=%s]" % a)
    N = [(tu + 3, tv, 6), (tu - 2, tv + 1, 7), (tu + 1, tv - 2, 8)]
    for u, v, y in N:
        for k in range(1, 3 + (u + v) % 2): F.put(u, v, y - k, chain("y"))
    F.put(tu, tv - 1, 2, sign("dark_oak_wall_sign", "facing=" + F.d("front"), ["Он продал", "нам карту", "без моря.", ""]))
    return dict(board=F.at(tu, tv - 1, 2), sign=None)


def C5(b, s, part):
    """half a ship on her side on the rocks (20 along the shore, 8 across): the deck looks inland, the broken end is open"""
    x1, z1, x2, z2 = s["rect"]; bow = part == "bow"; g = min(gh(x, z) for x in range(x1 + 1, x2 - 1) for z in range(z1, z2 + 1))
    T = HL.Tilt("z", 1 if bow else -1, z1 - (0.5 if bow else -(z2 - z1) - 0.5), x1 + 1.3, g + 2.0, 62, -1); LEN = 20
    def half(st_, h):
        w = 3.7 * min(1.0, (h + 0.8) / 3.0) ** 0.55 if h > -0.8 else 0
        if bow and st_ > 10: w *= max(0.0, 1 - ((st_ - 10) / 9.6) ** 2) ** 0.6
        if not bow and st_ > 15: w *= 0.86 + 0.02 * (st_ - 15)
        return w
    deck = lambda st_: 5.4 + (0.10 * max(0, st_ - 12)) + (1.3 if not bow and st_ > 13 else 0)
    broken = lambda st_, a, h: st_ < 1.2 + 2.6 * vnoise3(int(a * 1.7) + 9, 1, int(h * 1.7) + 9, 2.2, 4915)
    ins = lambda st_, a, h: -0.8 < h <= deck(st_) and abs(a) <= half(st_, h) and st_ <= LEN - 1.0 + (0.12 * h if bow else 0)
    bd = (x1, g - 1, z1, x2, g + 13, z2); body = HL.solid_of(T, ins, bd); shell = HL.shell_of(body, lambda c, n: T.local(*n)[0] < 0)
    n = 0; ribs = []
    for c in sorted(body, key=lambda c: c[1]):
        st_, a, h = body[c]
        if broken(st_, a, h):
            if c in shell and int(st_ * 1.0) % 2 == 0 and st_ > 0.4 and h < deck(st_) - 1 and hsh(*c, 4916) < 0.35: b.p(*c, "stripped_dark_oak_log[axis=y]"); ribs.append(c)      # ribs stick out
            continue
        if c in shell:
            top = h > deck(st_) - 1.05; keel = h < 0.4 and abs(a) < 0.9
            if top and abs(a) < 2.2 and (vnoise3(*c, 2.4, 4917) > 0.52 or (4 < st_ < 8 and abs(a) < 1.4)): b.p(*c, AIR); continue      # the deck has holes, a hatch
            if not top and hsh(*c, 4918) < 0.035: b.p(*c, AIR); continue
            b.p(*c, "dark_oak_log[axis=z]" if keel else "stripped_spruce_log[axis=z]" if top and abs(a) > half(st_, h) - 1.1 else HULL if int(h * 1.0) % 3 else "minecraft:spruce_planks"); n += 1
        else: b.p(*c, AIR)
    for c in shell:                                                               # she lies on rocks
        x, y, z = c
        if nm(b.now(*c)) == "air" or any((x, k, z) in body for k in range(bd[1], y)): continue
        k = y - 1
        while k > gh(x, z): b.p(x, k, z, SHORE); k -= 1
    m = T.cell(12.0, 0.0, deck(12) + 0.5)                                          # the stump of a mast, the bowsprit
    for k in range(3): q = T.cell(11.0, 0.0, deck(11) + 0.4 + k); b.p(*q, "stripped_spruce_log[axis=%s]" % ("x" if k else "y")) if q[0] <= x2 and q not in shell else None
    F = Frame((x1, z1, x2, z2), "E", gh)
    def up(x, z):
        y = gh(x, z)
        while nm(b.now(x, y + 1, z)) != "air": y += 1
        return y + 1
    out = [(x, z) for z in range(z1, z2 + 1) for x in (x2, x2 - 1) if up(x, z) == gh(x, z) + 1]; pick = [q for i, q in enumerate(out) if hsh(q[0], 1, q[1], 4919) < 0.22][:6]
    for i, (x, z) in enumerate(pick): b.p(x, gh(x, z) + 1, z, ("composter[level=0]", "spruce_planks", KELP, "spruce_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]", "composter[level=0]", WOOL[0])[i])
    meta = dict(hull=n, part=part)
    # what is left of the lantern: on a stone 4 high at the edge of the place, where it was seen from the sea
    lz = z2 - 1 if not bow else z1 + 1; lx = x2; y0 = gh(lx, lz)
    for i, j in [(0, 0)] + D8:
        for y in range(gh(lx + i, lz + j) + 1, y0 + (5 if not (i or j) else 2 + int(2 * hsh(lx + i, 1, lz + j, 4920)))):
            if (lx + i, y, lz + j) not in body and x1 <= lx + i <= x2 + 1: b.p(lx + i, y, lz + j, CRAG)
    b.p(lx, y0 + 5, lz, "cobblestone_wall"); b.p(lx, y0 + 6, lz, "iron_bars"); b.p(lx, y0 + 7, lz, "iron_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]"); meta["lantern"] = [lx, y0 + 6, lz]
    # the drag mark: from the hull round its broken end to the water
    dz = z1 + 1 if bow else z2 - 1
    for x in range(x1 - 4, x2 + 1):
        for j in (0, 1):
            z = dz + (j if bow else -j)
            if P.boxes()["ebb_" + s["name"]][0] < x and not wet(x, z) and nm(b.now(x, gh(x, z) + 1, z)) == "air" and hsh(x, 3, z, 4921) < 0.8: b.p(x, gh(x, z), z, ("coarse_dirt", "gravel")[(x + j) % 3 == 0])
    # nothing hangs loose: a rib off the hull is a beam that runs into it; a plank held by nothing goes; what falls has something under it
    void = lambda c: nm(b.now(*c)) in VOID or nm(b.now(*c)) in SOFT; near = lambda c, m: [q for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if 0 < abs(i) + abs(j) + abs(k) <= m for q in [(c[0] + i, c[1] + j, c[2] + k)] if not void(q)]
    for c in ribs:
        if near(c, 1): continue
        e = 1 if bow else -1; w = [(c[0], c[1], c[2] + e * k) for k in range(4)]; k = next((k for k in range(1, 4) if set(near(w[k], 1)) - set(w[:k])), None)
        for q in w[:k + 1] if k else (): b.p(*q, "stripped_dark_oak_log[axis=z]")
        if not k: b.p(*c, AIR)
    for c in shell:
        if not void(c) and not near(c, 2): b.p(*c, AIR)
    for x, y, z in [c for c, v in b.v.items() if v == AIR]:
        if nm(b.now(x, y + 1, z)) in ("gravel", "sand"): b.p(x, y, z, "coarse_dirt")
    return meta, F, body


# ------------------------------------------------------------------ the footpath
def footpath(b, way, surf, meta, key, marks, F0=()):
    """the strip (an animal's path): trodden patches, half blocks between the levels; beside it a mark of the band every 30..40"""
    cen = {(x, z) for x, z, _ in way}; F = {q: v // 2 for q, v in surf.items()}
    fell(b, set(surf)); T = grade(b, F, keep=set(F0), cone=4)
    for (x, z), v in surf.items():
        y = v // 2
        if v % 2: b.p(x, y, z, "rooted_dirt" if hsh(x, y, z, 4922) < 0.35 else "coarse_dirt"); b.p(x, y + 1, z, slab("mossy_cobblestone" if hsh(x, y, z, 4923) < 0.35 else "cobblestone"))
        elif vnoise3(x, 7, z, 3.0, 4924) < (0.66 if (x, z) in cen else 0.42): b.p(x, y, z, TROD)
        for k in range(y + 1 + v % 2, y + 5):
            if nm(b.now(x, k, z)) != "air" and (x, k, z) not in b.v: b.p(x, k, z, AIR)
    meta[key] = [[x, z, v / 2 + 1] for x, z, v in way]; meta[key + "_surf"] = [[x, z, v / 2 + 1] for (x, z), v in surf.items()]; meta[key + "_marks"] = []; meta.setdefault("oars", [])
    if not marks: return T
    def beside(i, d=1):
        x, z, _ = way[i]; k = DIRS4.index((way[i + 1][0] - x, way[i + 1][1] - z)); sx, sz = side(k)
        for e in (d, d + 1, d + 2):
            q = (x - sx * e, z - sz * e)
            if q not in surf and nm(b.now(q[0], T.get(q, gh(*q)) + 1, q[1])) in SOFT and nm(b.now(q[0], T.get(q, gh(*q)), q[1])) not in SOFT: return q, T.get(q, gh(*q)), k
    i = 14; n = 0
    while i < len(way) - 12:
        kind = ("stake", "oar", "drag")[n % 3]; r = next((r for j in range(6) if (r := beside(i + j))), None)
        if r:
            (x, z), y, k = r
            if kind == "stake": b.p(x, y + 1, z, FENCE); b.p(x, y + 2, z, FENCE); b.p(x, y + 3, z, WEB)
            elif kind == "oar": meta["oars"].append([x + 0.5, y + 1.0, z + 0.5, 20.0 + 50 * hsh(x, 1, z, 4925), "stand"]); b.p(x, y, z, "coarse_dirt"); b.p(x, y + 1, z, AIR); b.p(x, y + 2, z, AIR)
            else:
                dx, dz = DIRS4[k]; sx, sz = side(k)
                for j in range(-7, 8):                                             # something was dragged across the path to the sea
                    for e in (0, 1):
                        q = (x + sx * j + dx * e, z + sz * j + dz * e)
                        if q in surf or wet(*q) or b.S.where(q[0], 70, q[1]) is None: continue
                        t = T.get(q, gh(*q))
                        if nm(b.now(q[0], t, q[1])) in ("grass_block", "dirt", "podzol", "coarse_dirt", "rooted_dirt") and hsh(q[0], 5, q[1], 4926) < 0.85:
                            b.p(q[0], t, q[1], "coarse_dirt" if hsh(q[0], 6, q[1], 4926) < 0.7 else "gravel")
                            if nm(b.now(q[0], t + 1, q[1])) in SOFT and nm(b.now(q[0], t + 1, q[1])) not in ("air",): b.p(q[0], t + 1, q[1], AIR); b.p(q[0], t + 2, q[1], AIR) if nm(b.now(q[0], t + 2, q[1])) in SOFT else None
            meta[key + "_marks"].append([kind, x, y + 1, z]); n += 1; i += 34
        else: i += 3
    return T


# ------------------------------------------------------------------ the assembly
def nbt(name, cells, o):
    p = os.path.join(P.OUT, "ebb_%s.txt" % name); d = os.path.join(P.ROOT, "datapack/data/last_ember/structure/ebb"); os.makedirs(d, exist_ok=True)
    with open(p, "w") as f:
        for q in sorted(cells, key=lambda q: (q[1], q[0], q[2])): f.write("%d %d %d %s\n" % (*q, cells[q]))
    return subprocess.Popen(["tools/blockwriter.sh", "nbt", p, *map(str, o), os.path.join(d, name + ".nbt")], cwd=P.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def camp(b, n, s, meta, tpl, strip):
    r = s["rect"]; L = s["L"]; k = int(n[-1]); rows = [(x, z) for x in range(r[0], r[2] + 1) for z in range(r[1], r[3] + 1)]
    F = {q: L for q in rows if s["tpl"] != "L3" or q[1] >= r[3] - 8}
    fell(b, rows, 1)
    if s["tpl"] == "L3":                                                           # the porch and what stands before the hill; the hill itself stays
        F = {q: L for q in rows if gh(*q) <= L + 4 and q[1] >= r[3] - 4}
        for x, z in rows:
            b.p(x, L, z, TROD if vnoise3(x, 3, z, 3.4, 4927) < 0.8 else "stone")
            for y in (L - 1, L - 2, L - 3):
                if not b.solid(x, y, z): b.p(x, y, z, ROCK)
    c = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2); R = (r[2] - r[0]) / 2
    top = lambda x, z, y: TROD.at(x, y, z) if vnoise3(x, 3, z, 3.4, 4927) < 1.15 - 0.62 * max(abs(x - c[0]) / R, abs(z - c[1]) / R) else None
    grade(b, F, top=top, strip={q: v // 2 for q, v in strip.items() if r[0] - 14 <= q[0] <= r[2] + 14 and r[1] - 14 <= q[1] <= r[3] + 14}); cm = Frame(r, s["facing"], lambda x, z: L); info = dict(k=k, tpl=s["tpl"], rect=list(r), L=L, facing=s["facing"]); st_ = {}
    if s["tpl"] == "L2": info.update(L2_common(cm))
    if s["tpl"] == "L3":
        for x, z in rows:                                                          # over the built brow the slope closes; nothing grows into the hollow
            for y in range(L + 1, L + 16):
                if y > gh(x, z) and nm(b.S.get(x, y, z)) != "air": b.p(x, y, z, AIR)
        info.update(L3_common(cm, b))
    for state in ("live", "gone"):
        f = Frame(r, s["facing"], lambda x, z: L); q = {"L1": L1, "L2": L2, "L3": L3}[s["tpl"]](f, state == "live"); st_[state] = f.v
        if state == "live": info.update({a: v for a, v in q.items()})
    if s["tpl"] == "L1": cm.palm = hook(cm, 4, 1, "front")
    if s["tpl"] == "L3": cm.palm = hook(Fz := Frame((r[2] + 2, r[3] - 5, r[2] + 6, r[3] - 3), "S", lambda x, z: max(gh(x, z), b_top(b, x, z))), 0, 1, "front", base=L + 2); cm.v.update(Fz.v)
    cont = [(a, tuple(info[a]), info.get(a + "_facing", "up")) for a in CONTAINERS if a in info]
    cells = (set(st_["live"]) | set(st_["gone"])) - {c for _, c, _ in cont} - {c for c, v in cm.v.items() if v != AIR}
    under = {c: cm.v.pop(c) for c in list(cm.v) if c in cells}
    for c_ in cells:
        if c_ not in under and c_[1] <= L: under[c_] = b.now(*c_)
    full = lambda state: {c: st_[state].get(c, under.get(c, AIR)) for c in cells}
    o = [min(c[i] for c in cells) for i in range(3)]; tpl["camp%d" % k] = (full("live"), full("gone"), o)
    for c_, v in {**cm.v, **full("live" if k == 1 else "gone")}.items(): b.p(*c_, v)
    for a, c_, f in cont: b.p(*c_, barrel() if a == "barrel" else chest(f))
    info.update(origin=o, palm=[list(c) for c in cm.palm], containers=[[a, list(c)] for a, c, _ in cont]); meta["sites"][n] = info


def b_top(b, x, z):
    y = gh(x, z) + 12
    while not b.solid(x, y, z): y -= 1
    return y


def trace(b, n, s, meta):
    r = s["rect"]; info = dict(tpl=s["tpl"], rect=list(r), facing=s["facing"], k=int(n[-1])); s["name"] = n
    if s["tpl"] == "C5":
        fell(b, [(x, z) for x in range(r[0], r[2] + 2) for z in range(r[1], r[3] + 1)], 1); m, F, body = C5(b, s, s["part"]); info.update(m)
        z0 = r[1] + 8 if s["part"] == "bow" else r[1] + 7                          # the sign and the note stand on the land side of the deck
        cm = Frame((r[2] + 2, z0, r[2] + 4, z0 + 4), "E", lambda x, z: gh(x, z)); cm.palm = hook(cm, 0, 1, "front"); [b.p(*c, v) for c, v in cm.v.items()]; info["palm"] = [list(c) for c in cm.palm]
        free = [(x, z) for z in range(r[1] + 3, r[3] - 2) for x in (r[2] + 1, r[2]) if nm(b.now(x, gh(x, z) + 1, z)) in SOFT and nm(b.now(x, gh(x, z) + 2, z)) in SOFT]; mid = z0 - 3
        free.sort(key=lambda q: abs(q[1] - mid)); q = free[0]; info["note"] = [q[0], gh(*q) + 1, q[1]]; b.p(q[0], gh(*q) + 1, q[1], AIR)
        if s["part"] == "stern": q = next(c for c in free[3:]); c = (q[0], gh(*q) + 1, q[1]); b.p(*c, barrel()); info["containers"] = [["barrel", list(c)]]
        info["oar"] = [*(lambda q: [q[0] + 0.5, gh(*q) + 1.0, q[1] + 0.5])(free[-1]), 35.0, "lie"]; meta["oars"].append(info["oar"])
    else:
        rows = [(x, z) for x in range(r[0], r[2] + 1) for z in range(r[1], r[3] + 1)]; fell(b, rows, 1)
        for x, z in rows:
            y = gh(x, z) + 1
            while nm(b.now(x, y, z)) != "air" and y < gh(x, z) + 30: b.p(x, y, z, AIR); y += 1
        F = Frame(r, s["facing"], gh); q = {"C1": C1, "C3": C3, "C4": C4}[s["tpl"]](F); info.update({k: list(v) for k, v in q.items() if v and k != "sign"})
        u0, v0 = {"C1": (1, F.V + 1), "C3": (1, F.V), "C4": (F.U + 1, 1)}[s["tpl"]]
        F.palm = hook(F, u0, v0, "front"); info["palm"] = [list(c) for c in F.palm]
        for x, z in rows:
            if vnoise3(x, 3, z, 3.4, 4927) < 0.55 and (x, gh(x, z), z) not in F.v: F.v[(x, gh(x, z), z)] = TROD.at(x, gh(x, z), z)
        for c, v in F.v.items():
            b.p(*c, v)
            if c[1] > gh(c[0], c[2]):
                y = c[1] + 1
                if nm(b.now(c[0], y, c[2])) in SOFT and nm(b.now(c[0], y, c[2])) != "air" and (c[0], y, c[2]) not in F.v: b.p(c[0], y, c[2], AIR)
    meta["sites"][n] = info


THIN = ("air", "short_grass", "tall_grass", "fern", "dead_bush", "carpet", "cobweb", "fence", "banner", "campfire", "chain", "bars", "sign", "lantern", "bush", "leaves", "snow", "cauldron", "barrier", "chest", "bed", "flower", "dandelion", "poppy", "torch", "roots", "button", "wall")
def solid_over(s): return not any(k in nm(s) for k in THIN) and not (nm(s).endswith("slab") and "type=top" in s) and "trapdoor" not in s


def build(write=False):
    S = P.Before(); b = W(S); meta = dict(sites={}, oars=[]); tpl = {}
    p, surf = P.path(); r1 = P.sites()["camp_1"]["rect"]; footpath(b, p, surf, meta, "trail", True, {(x, z) for x in range(r1[0], r1[2] + 1) for z in range(r1[1], r1[3] + 1)})
    p2, s2 = P.spur(); r2 = P.sites()["camp_2"]["rect"]; footpath(b, p2, s2, meta, "spur", False, {(x, z) for x in range(r2[0], r2[2] + 1) for z in range(r2[1], r2[3] + 1)})
    for n, s in P.sites().items(): camp(b, n, s, meta, tpl, {**surf, **s2}) if n in P.CAMPS else trace(b, n, s, meta)
    for (x, z), v in {**surf, **s2}.items():                                        # what a slope of a camp laid on the strip goes again
        for y in range(v // 2 + 1 + v % 2, v // 2 + 4):
            if nm(b.now(x, y, z)) != "air": b.p(x, y, z, AIR)
    meta["springs"] = natural_springs(b, [(x, v // 2, z) for (x, z), v in surf.items()])
    for i in meta["sites"].values():
        if "oars" in i: meta["oars"] += [[x + 0.5, y, z + 0.5, yaw, "stand"] for x, y, z, yaw in i.pop("oars")]
    connect.connect(b)
    for (live, gone, o) in tpl.values():                                             # the fences and bars of the templates joined as in the place
        for t in (live, gone):
            c = W(S); c.v = {**{q: s for q, s in b.v.items() if o[0] - 3 <= q[0] <= o[0] + 22 and o[2] - 3 <= q[2] <= o[2] + 22}, **t}; connect.connect(c)
            for q in t: t[q] = c.v[q]
    for q, v in list(b.v.items()):                                                   # grass under a block that shuts it turns to dirt by itself
        if nm(v) == "grass_block" and solid_over(b.now(q[0], q[1] + 1, q[2])): b.v[q] = "minecraft:dirt"
    meta["alt"] = [[list(q), nm(live.get(q, AIR)), nm(gone.get(q, AIR))] for live, gone, _ in tpl.values() for q in {**live, **gone} if live.get(q, AIR) != gone.get(q, AIR)]      # what the two states of the camps differ in
    bad = [k for k in b.v if not S.inside(*k)]
    if bad: raise SystemExit("out of the boxes: %d %s" % (len(bad), bad[:5]))
    if write:
        J = [nbt(n + "_" + k, c, t[2]) for n, t in tpl.items() for k, c in (("live", t[0]), ("gone", t[1]))]
        if any([j.wait() for j in J]): raise SystemExit("the templates of the camps were not written")
    return b, meta


def main():
    P.checks(); b, meta = build(True); b.write_placements(os.path.join(P.OUT, "ebb.txt")); json.dump(meta, open(os.path.join(P.OUT, "ebb.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(); print("ebb: %d blocks, marks %d, oars %d, springs %d" % (len(b.v), len(meta["trail_marks"]), len(meta["oars"]), meta["springs"]))
    if "--blocks" in sys.argv: return
    import ebb_dp; ebb_dp.run(meta)


if __name__ == "__main__": main()
