#!/usr/bin/env python3
"""T-048: the blocks of the Dangerous Climb (Р2): the path along the foot, the ledges of the western slope with their ladders, the two crumbling
ones, the pad of the bonfire 19, the railed ledges and the scaffold on the eastern side. Run by tools/build/climb_step.sh.

  python3 tools/build/climb_build.py     -> server/build/r2/climb.txt (tools/blockwriter.sh apply), climb.json (the points: datapack, tests,
                                            bot, shots), then climb_dp.run
Only blocks are written, every decision is made from climb_before.npz and ground.npz: a repeat writes the same."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import climb_plan as P
from climb_plan import AIR, PF, gh, kd
from castle_build import PatchMix, vnoise3
from chalice_build import W, join
from lib import h as hsh, stairs, slab
class Strata:
    """the rock of the mountain as it lies: bands of stone, andesite, tuff and calcite by height (T-041). What is filled or laid bare takes the
    block of its band from the nearest natural rock of the same level"""
    S = None
    def at(self, x, y, z):
        for d in range(0, 24):
            for q in (x + d, x - d):
                n = self.S.get(q, y, z)
                if n and n.split("[")[0][10:] in ("stone", "andesite", "tuff", "calcite"): return n
        return "minecraft:stone"
ROCK = Strata()
SHELF = PatchMix({"stone": 34, "andesite": 26, "cobblestone": 24, "coarse_dirt": 16}, 4842, 2.4)
EDGE = PatchMix({"stone": 60, "andesite": 40}, 4843)
OLD = PatchMix({"stone_bricks": 50, "mossy_stone_bricks": 25, "cobblestone": 25}, 4844)
PATH = PatchMix({"gravel": 40, "coarse_dirt": 34, "cobblestone": 26}, 4845)
CRACKED = "minecraft:cracked_stone_bricks"; PLANK = "minecraft:spruce_planks"; LOG = "minecraft:spruce_log[axis=%s]"; FENCE = "minecraft:spruce_fence"; CHAIN = "minecraft:iron_chain[axis=%s,waterlogged=false]"
LAD = "minecraft:ladder[facing=%s,waterlogged=false]"; SNOW = ("snow", "snow_block", "powder_snow"); N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
nm = lambda s: (s or AIR).split("[")[0].split("{")[0][10:]
def cells(a): return [(x, z) for x in range(a["x1"], a["x2"] + 1) for z in range(a["z1"], a["z2"] + 1)]


def clear(b, x, z, y1, y2):
    for y in range(y1, y2 + 1):
        if b.now(x, y, z) != AIR: b.p(x, y, z, AIR)
def solid(b, x, y, z): return nm(b.now(x, y, z)) not in ("air", "ladder", "spruce_fence", "iron_chain", "short_grass") and "slab" not in b.now(x, y, z)


def west(b, meta):
    Q = P.layout(); A, F = Q["W"], Q["FW"]; pad = dict(k=17, x1=P.PAD[0], x2=P.PAD[2], z1=P.PAD[1], z2=P.PAD[3], L=PF); top = A + [pad]
    foot = [set(cells(a)) for a in A]; sky = {}
    for a, f in zip(A, F):                                                     # the open air over every ledge, the flights
        for x, z in cells(a): clear(b, x, z, a["L"] + 1, max(gh(x, z), a["L"] + 3) + 2)
        clear(b, f["x"], f["z"], f["y1"], f["y2"] + 3)
    for i, a in enumerate(A):
        L = a["L"]; low = foot[i - 1] if i else set(); m = a.get("mid"); mid = lambda x, z: m and m[0] <= x <= m[2] and m[1] <= z <= m[3]
        for x, z in cells(a):
            g = gh(x, z); b.p(x, L, z, CRACKED if mid(x, z) else EDGE if m and x == a["x2"] else SHELF)
            if (x, z) not in low:
                for y in range(min(g, L) + (g < L), L): b.p(x, y, z, ROCK)
                if g < L and nm(b.S.get(x, g, z)) in ("grass_block", "moss_block"): b.p(x, g, z, ROCK)
        if m:                                                                  # the hollow under the middle: down to the ledge below, open to it
            x1, z1, x2, z2, y1, y2 = a["under"]
            for x in range(x1, x2 + 1):
                for z in range(z1, z2 + 1):
                    clear(b, x, z, y1, y2)
                    if (x, z) not in low: b.p(x, y1 - 1, z, SHELF)
        # the wall behind: rock in patches where the cut laid it bare; corbels under what hangs over the ledge below
        for z in range(a["z1"] - 1, a["z2"] + 2):
            for x in range(a["x1"], a["x2"] + 2):
                if (x, z) in foot[i]: continue
                for y in range(L + 1, gh(x, z)):
                    if nm(b.now(x, y, z)) == "dirt" and (x, y, z) not in b.v: b.p(x, y, z, ROCK)
    zl = {a["k"]: [f["z"] for f in F if f["k"] in (a["k"] - 1, a["k"])] for a in A}
    for a, u, f in zip(A, top[1:], F):                                         # the ladder, the rock behind it, the hatch
        x, z = f["x"], f["z"]
        for y in range(f["y1"], f["y2"] + 1):
            if not solid(b, x + 1, y, z): b.p(x + 1, y, z, SHELF if y == f["y2"] else ROCK)
            b.p(x, y, z, LAD % "west")
        clear(b, x, z, f["y2"] + 1, f["y2"] + 3)
        # corbels, what is left of the old scaffold, chains and hooks: two cells and more from every ladder
        y = u["L"] - 1; far = [q for q in range(max(a["z1"], u["z1"]), min(a["z2"], u["z2"]) + 1) if all(abs(q - r) >= 2 for r in zl[a["k"]] + [z])]
        hole = u.get("under"); free = [q for q in far if not (hole and hole[1] - 1 <= q <= hole[3] + 1)]
        for q in free:
            if (a["x2"], q) in set(cells(u)) and solid(b, a["x2"] + 1, y, q) and u["k"] < 17: b.p(a["x2"], y, q, stairs("cobblestone_stairs" if q % 2 else "mossy_cobblestone_stairs", "east", "top"))
        ends = [q for q in (a["z1"], a["z2"]) if q in free]
        for n, q in enumerate(ends):
            xx = a["x2"] - 1 - (n + a["k"]) % 2
            if u["k"] == 17 or (xx, q) not in set(cells(u)) or a.get("mid"): continue
            if (a["k"] + n) % 3 == 0:
                for yy in range(a["L"] + 1, u["L"]): b.p(xx, yy, q, LOG % "y")
            elif (a["k"] + n) % 3 == 1:
                for yy in range(max(a["L"] + 3, u["L"] - 4), u["L"]): b.p(xx, yy, q, CHAIN % "y")
        for q in free:
            if hsh(a["k"], 1, q, 4846) < 0.35 and b.now(a["x2"], a["L"] + 3, q) == AIR and solid(b, a["x2"] + 1, a["L"] + 3, q): b.p(a["x2"], a["L"] + 3, q, "minecraft:tripwire_hook[attached=false,facing=west,powered=false]")
    # planks and beams that stick out of the slope beside the ledges
    for a in A:
        if a["k"] % 3: continue
        for z, o in ((a["z1"] - 1, -1), (a["z2"] + 1, 1)):
            x = a["x2"]; y = a["L"] + 2
            if gh(x, z) >= y + 1 and gh(x - 1, z) < y: b.p(x - 1, y, z, LOG % "x"); b.p(x - 2, y, z, LOG % "x"); b.p(x - 2, y - 1, z, CHAIN % "y"); b.p(x - 2, y - 2, z, CHAIN % "y"); break
    meta["west"] = [dict(k=a["k"], box=[a["x1"], a["L"], a["z1"], a["x2"], a["L"], a["z2"]], feet=a["L"] + 1, **({"mid": list(a["mid"]), "drop": a["L"] - A[a["k"] - 2]["L"]} if a.get("mid") else {})) for a in A]
    meta["fw"] = [dict(x=f["x"], z=f["z"], y1=f["y1"], y2=f["y2"], step=[f["x"] + 1, f["z"]]) for f in F]


def pad(b, meta):
    x1, z1, x2, z2 = P.PAD; Q = P.layout(); hatch = (Q["FW"][-1]["x"], Q["FW"][-1]["z"]); f0 = Q["FE"][0]; xe, ze = f0["x"], f0["z"]
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x, z) == hatch: continue
            g = gh(x, z); clear(b, x, z, PF + 1, max(g, PF + 3) + 2); r = math.hypot(x - P.CX, z - P.CZ); b.p(x, PF, z, PATH if hsh(x, 1, z, 4847) < 0.55 else SHELF)
            if (x, z) not in {c for a in Q["W"][-1:] for c in cells(a)}:
                for y in range(min(g, PF) + (g < PF), PF): b.p(x, y, z, ROCK)
    for x in range(x1 - 3, x2 + 4):                                            # no snow round the pad: rock and thin grass
        for z in range(z1 - 3, z2 + 4):
            g = gh(x, z)
            for y in range(g - 2, g + 3):
                if nm(b.now(x, y, z)) in SNOW: b.p(x, y, z, ROCK if y <= g else AIR)
    for x in range(x1, x2 + 1):
        for z in (z1 - 1, z2 + 1):
            for y in range(PF + 1, gh(x, z)):
                if nm(b.now(x, y, z)) in ("dirt",) + SNOW: b.p(x, y, z, ROCK)
    # the way down begins on a tongue of the pad to the east; rails along the whole eastern edge
    tongue = [(x, z) for x in range(x2 + 1, xe + 2) for z in range(ze - 2, ze + 3)]; E1 = {c for c in ext(Q["E"][0])}
    for x, z in tongue:
        g = gh(x, z); clear(b, x, z, PF + 1, PF + 4); b.p(x, PF, z, PLANK if x >= xe - 1 else SHELF)
        if x <= xe - 1:
            for y in range(g + 1, PF): b.p(x, y, z, ROCK)
    for x, z in tongue:
        if z in (ze - 2, ze + 2) or x == xe + 1: b.p(x, PF + 1, z, FENCE)
    for z in range(z1, z2 + 1):
        if not ze - 2 < z < ze + 2: b.p(x2, PF + 1, z, FENCE)
    b.p(x2, PF + 2, ze - 2, "minecraft:lantern[hanging=false,waterlogged=false]"); b.p(x2, PF + 2, ze + 2, "minecraft:lantern[hanging=false,waterlogged=false]")
    # the edge to look out from: two seats and a stone to lean on
    for z in (-93, -94): b.p(x1 + 1, PF + 1, z, stairs("spruce_stairs", "east"))
    # the niche behind the pad, in the rock of its southern side
    nx, nz = P.CX - 3, z2 + 1
    for x in range(nx - 1, nx + 2):
        for z in range(nz, nz + 4):
            for y in range(PF, PF + 5):
                if (x, z) in ((nx, nz), (nx, nz + 1)) and y in (PF + 1, PF + 2): b.p(x, y, z, AIR)
                elif y >= PF + 4 and (z == nz or x != nx) and hsh(x, y, z, 4848) < 0.5: continue
                elif not solid(b, x, y, z) or y > gh(x, z) - 1: b.p(x, y, z, ROCK)
    b.p(nx, PF + 1, nz + 1, 'minecraft:barrel[facing=north,open=false]{LootTable:"last_ember:chests/r2/common"}'); b.p(nx, PF + 2, nz + 1, AIR); b.p(nx - 1, PF + 1, nz - 1, "minecraft:cobblestone_wall"); meta["barrel"] = [nx, PF + 1, nz + 1]
    meta["hearth"] = [P.CX, PF + 1, P.CZ]; meta["view"] = [x1 + 0.5, PF + 1, P.CZ + 0.5]; meta["pad"] = [x1, PF, z1, x2, PF, z2]


def ext(a): return [(x, z) for x in range(a["x1"], a["x2"] + 2) for z in range(a["z1"] - 1, a["z2"] + 2)]


def east(b, meta):
    Q = P.layout(); E, G, T = Q["E"], Q["FE"], Q["T"]; foot = [set(ext(a)) for a in E]
    for a in E:
        for x, z in ext(a):
            rail = x > a["x2"] or z in (a["z1"] - 1, a["z2"] + 1); g = gh(x, z)
            if rail and g >= a["L"] + 3: continue
            clear(b, x, z, a["L"] + 1, max(g, a["L"] + 4) + 2)
    for i, a in enumerate(E):
        L = a["L"]; low = foot[i + 1] if i + 1 < len(E) else set(); last = i == len(E) - 1
        for x, z in ext(a):
            rail = x > a["x2"] or z in (a["z1"] - 1, a["z2"] + 1); g = gh(x, z)
            if rail and g >= L + 3: continue
            wood = L - g > 5 or (x, z) in low and x >= a["x2"]
            b.p(x, L, z, PLANK if wood else SHELF)
            if rail: b.p(x, L + 1, z, FENCE)
            if (x, z) not in low and not wood:
                for y in range(g + 1, L): b.p(x, y, z, ROCK)
                if g < L and nm(b.S.get(x, g, z)) in ("grass_block", "moss_block"): b.p(x, g, z, ROCK)
        for z in range(a["z1"], a["z2"] + 1):                                  # the wall behind is never low enough to climb
            for y in range(L + 1, L + 4):
                if not solid(b, a["x1"] - 1, y, z): b.p(a["x1"] - 1, y, z, ROCK)
            for y in range(L + 1, gh(a["x1"] - 1, z)):
                if nm(b.now(a["x1"] - 1, y, z)) == "dirt" and (a["x1"] - 1, y, z) not in b.v: b.p(a["x1"] - 1, y, z, ROCK)
        for z in (a["z1"] - 1, a["z2"] + 1):                                   # posts of the rail: a log with a chain to the next
            if nm(b.now(a["x2"] + 1, L + 1, z)) == "spruce_fence": b.p(a["x2"] + 1, L + 1, z, LOG % "y"); b.p(a["x2"] + 1, L + 2, z, LOG % "y"); b.p(a["x2"] + 1, L, z, LOG % "y"); b.p(a["x2"] + 1, L - 1, z, LOG % "y")
        for z in range(a["z1"], a["z2"] + 1):
            if b.now(a["x2"] + 1, L + 2, z) == AIR: b.p(a["x2"] + 1, L + 2, z, CHAIN % "z")
    # the scaffold: platforms 3 x 3 with a rail round them, posts at the corners, the ladders on two posts of its western side
    xs, zs, g0 = Q["xs"], Q["zs"], Q["floor"]; M = E[-1]
    for t in T:
        for x in range(xs - 1, xs + 4):
            for z in range(zs - 1, zs + 4):
                if gh(x, z) >= t["L"] + 2: continue
                ring = not (xs <= x <= xs + 2 and zs <= z <= zs + 2); b.p(x, t["L"], z, slab("spruce_slab", "top") if ring else PLANK)
                if ring: b.p(x, t["L"] + 1, z, FENCE)
    for x, z in ((xs + 3, zs - 1), (xs + 3, zs + 3), (xs - 1, zs - 1), (xs - 1, zs + 3)):
        for y in range(gh(x, z) + 1, M["L"] + (0 if (x, z) in foot[-1] else -4)): b.p(x, y, z, LOG % "y")
    for z in sorted({f["z"] for f in G[-3:]}):
        for y in range(gh(xs - 1, z) + 1, M["L"]): b.p(xs - 1, y, z, LOG % "y")
    for z in (M["z1"] - 1, M["z2"] + 1):                                       # the last ledge stands out of the rock on posts of its own
        for x in (M["x2"], M["x2"] - 2):
            for y in range(gh(x, z) + 1, M["L"]):
                if b.now(x, y, z) in (AIR, FENCE): b.p(x, y, z, LOG % "y")
    # the flights, their cages: from the fourth block up a ladder is shut in, one cannot step off it over the rail
    lows = E + T + [dict(L=g0)]; ups = [PF] + [a["L"] for a in E + T]
    for f, a, u in zip(G, lows, ups):
        x, z = f["x"], f["z"]
        for y in range(f["y1"], f["y2"] + 1):
            if not solid(b, x - 1, y, z): b.p(x - 1, y, z, PLANK if y == f["y2"] else ROCK)
            b.p(x, y, z, LAD % "east")
        clear(b, x, z, f["y2"] + 1, f["y2"] + 3)
        for y in range(a["L"] + 4, u):
            for i, j in ((1, 0), (0, 1), (0, -1)):
                if b.now(x + i, y, z + j) == AIR: b.p(x + i, y, z + j, FENCE)
        for i, j in ((1, 0), (0, 1), (0, -1)):                                 # something to stand on all round the hatch
            if b.now(x + i, u, z + j) == AIR: b.p(x + i, u, z + j, PLANK)
    meta["east"] = [dict(k=a["k"], box=[a["x1"], a["L"], a["z1"], a["x2"], a["L"], a["z2"]], feet=a["L"] + 1) for a in E]; meta["scaffold"] = [dict(k=t["k"], box=[t["x1"], t["L"], t["z1"], t["x2"], t["L"], t["z2"]], feet=t["L"] + 1) for t in T]
    meta["fe"] = [dict(x=f["x"], z=f["z"], y1=f["y1"], y2=f["y2"], step=[f["x"] - 1, f["z"]]) for f in G]; meta["bottom"] = [xs + 1, g0 + 1, G[-1]["z"]]
    # out over the floor of the valley: worn ground, a half step where it falls by one
    (x0, z0), (x1, z1) = (xs + 1, zs + 1), P.MOUTH; way = []; n = 40
    for i in range(n + 1): t = i / n; way.append((round(x0 + (x1 - x0) * t), round(z0 + (z1 - z0) * t)))
    way = list(dict.fromkeys(way)); wide = list(dict.fromkeys(way + [(x, z + 1) for x, z in way]))
    for x, z in wide:
        g = gh(x, z)
        if kd(x, z) not in (0, 1): continue
        low = any(gh(x + i, z + j) == g + 1 for i, j in N4 if (x + i, z + j) in wide)
        if x > xs + 3 or low: b.p(x, g, z, "minecraft:gravel" if low else PATH if hsh(x, 2, z, 4849) < 0.7 else b.now(x, g, z)); clear(b, x, z, g + 1, g + 2)
        if low: b.p(x, g + 1, z, slab("cobblestone_slab" if hsh(x, 3, z, 4849) < 0.5 else "mossy_cobblestone_slab"))
    meta["mouth"] = [P.MOUTH[0], gh(*P.MOUTH) + 1, P.MOUTH[1]]


def foot_path(b, meta):
    p, s = P.trail(); ledge = {c for a in P.layout()["W"][:2] for c in cells(a)}
    for (x, z), v in s.items():
        if (x, z) in ledge: continue
        y = v // 2; g = gh(x, z); clear(b, x, z, y + 1, max(g, y) + 3); b.p(x, y, z, PATH if v % 2 == 0 else ROCK)
        if v % 2: b.p(x, y + 1, z, slab("cobblestone_slab" if hsh(x, 1, z, 4850) < 0.6 else "mossy_cobblestone_slab"))
        for yy in range(g + 1, y): b.p(x, yy, z, "minecraft:dirt")
    for x, z in s:                                                             # its banks: a cut deeper than one is stepped back by a block, a fill gets a shoulder
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                q = (x + i, z + j)
                if q in s or q in ledge or kd(*q) not in (0, 1): continue
                y = s[(x, z)] // 2; g = gh(*q)
                if g > y + 1 and b.S.inside(q[0], g, q[1]) and nm(b.now(q[0], g, q[1])) != "air": clear(b, *q, y + 2, g + 2); b.p(q[0], y + 1, q[1], "minecraft:grass_block[snowy=false]" if hsh(*q, 1, 4850) < 0.6 else "minecraft:coarse_dirt")
                elif g < y - 1:
                    for yy in range(g + 1, y): b.p(q[0], yy, q[1], "minecraft:dirt" if yy < y - 1 else "minecraft:coarse_dirt")
    meta["trail"] = [[x, z, v / 2 + 1] for x, z, v in p]


def rails(b, meta):
    """the western side: where a step over the edge would be a free fall of more than 10, or a run over it more than 15, a rail"""
    A = P.layout()["W"]; ins = lambda x, z: P.BOX[0] <= x <= P.BOX[2] and P.BOX[1] <= z <= P.BOX[3]; n = 0; worst = [0, 0]; H = {(f["x"], f["z"], f["y2"]) for f in P.layout()["FW"]}
    def down(x, y, z):
        while y > 60 and not solid(b, x, y, z): y -= 1
        return y
    for a in A + [dict(x1=P.PAD[0], x2=P.PAD[2], z1=P.PAD[1], z2=P.PAD[3], L=PF)]:
        L = a["L"]
        for (x, z), (qx, qz) in P.outer(a, 0):
            if solid(b, qx, L + 1, qz) or nm(b.now(x, L + 1, z)) not in ("air",) or not ins(qx, qz): continue
            d = L - down(qx, L, qz); run = 0; i, j = qx - x, qz - z
            for t in range(1, 40):                                             # 5.6 blocks a second out, 32 a second squared down
                u = 0.28 * t + 0.5; X, Z = x + round(i * u), z + round(j * u); y = L + 1 - 0.04 * t * t
                if not ins(X, Z) or solid(b, X, math.floor(y), Z): run = L + 1 - y; break
            if (x, z, L) in H: continue
            if d > 10 or run > 15:
                n += 1; b.p(x, L + 1, z, "minecraft:cobblestone_wall" if hsh(x, 1, z, 4851) < 0.5 else FENCE)
            else: worst = [max(worst[0], d), max(worst[1], run)]
    meta["fall"] = [int(worst[0]), round(worst[1], 1), n]


def build():
    S = Strata.S = P.Before("climb", P.BOX); b = W(S, "climb"); meta = {}
    foot_path(b, meta); west(b, meta); pad(b, meta); east(b, meta); west_again(b, meta); rails(b, meta); join(b)
    z = []; Q = P.layout(); up = [a["L"] for a in Q["W"]] + [PF]
    for i in range(0, len(Q["W"]), 2):
        a = Q["W"][i:i + 2]; z.append(("climb_w%d" % (i // 2 + 1), [min(q["x1"] for q in a) - 2, a[0]["L"] - 1, min(q["z1"] for q in a) - 2, max(q["x2"] for q in a) + 2, up[min(i + 2, len(up) - 1)] + 3, max(q["z2"] for q in a) + 2]))
    z.append(("climb_top", [P.PAD[0] - 1, PF - 1, P.PAD[1] - 1, Q["FE"][0]["x"] + 3, PF + 5, P.PAD[3] + 4])); ue = [PF] + [a["L"] for a in Q["E"]]
    for i in range(0, len(Q["E"]), 2):
        a = Q["E"][i:i + 2]; z.append(("climb_e%d" % (i // 2 + 1), [min(q["x1"] for q in a) - 2, a[-1]["L"] - 1, min(q["z1"] for q in a) - 3, max(q["x2"] for q in a) + 3, ue[i] + 2, max(q["z2"] for q in a) + 3]))
    z.append(("climb_scaffold", [Q["xs"] - 3, Q["floor"], Q["zs"] - 3, Q["xs"] + 5, Q["E"][-1]["L"] + 3, Q["zs"] + 5])); meta["zones"] = [(k, q, "", "the Dangerous Climb") for k, q in z]
    for q in list(b.v):
        if not S.inside(*q): raise SystemExit("out of the box: %s" % (q,))
        if kd(q[0], q[2]) in (2, 3, 4, 5) and q[0] > -1148: raise SystemExit("on a road or a pad: %s" % (q,))
    return b, meta


def west_again(b, meta):
    """the pad was laid over the last ledge: its last ladder and hatch once more"""
    f = P.layout()["FW"][-1]
    for y in range(f["y1"], f["y2"] + 1):
        if not solid(b, f["x"] + 1, y, f["z"]): b.p(f["x"] + 1, y, f["z"], ROCK)
        b.p(f["x"], y, f["z"], LAD % "west")
    clear(b, f["x"], f["z"], PF + 1, PF + 3)


def main():
    P.checks(); b, meta = build(); b.write_placements(os.path.join(P.OUT, "climb.txt")); json.dump(meta, open(os.path.join(P.OUT, "climb.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(b); print("climb: %d blocks; over a western edge without a rail one falls at most %d (a run over it %.1f), %d cells of rail" % (len(b.v), *meta["fall"]))
    if "--blocks" in sys.argv: return
    import climb_dp; climb_dp.run(meta)


if __name__ == "__main__": main()
