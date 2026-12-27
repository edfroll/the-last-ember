#!/usr/bin/env python3
"""T-052: the blocks of the traps and the lairs on the roads of Р2. Run by tools/build/wayside_step.sh (server STOPPED).

  python3 tools/build/wayside_build.py [--blocks]    -> server/build/r2/wayside.txt (tools/blockwriter.sh apply), wayside.json (the points for
                                                        the datapack, the tests, the bot, the shots), then wayside_dp.run
Only blocks are written; every decision is made from wayside_<k>_before.npz and ground.npz, so a repeat writes the same.

A lair (HQ T-052, 3): the floor flat 12 under the road (s - 12), 6..7 of air, the vault at least 4 of rock; under the pit nine cells of hay;
pillars 3 x 3 from the floor to the vault so that no cell is farther than 8 from one; no light; the chest under its lock by a wall; the way
out with the hummock of T-040 (path_traps_build.lair_exit). `f` an old powder store (barrels, scorch), `h` a cave the sea once reached
(tuff, calcite, dripstone, dead corals, a puddle, the places of five shells).
The traps (6): the niche with the nugget and four cracks in the other wall; the wolf pit over two lanes and the verge, its burrow out; the
deserted camp with the cold fire."""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import connect, wayside_plan as P, path_traps_build as PB
from castle_build import PatchMix, vnoise3
from ebb_build import W as Model, fell, grade
from isle_build import SOFT as SOFT0, nm
from lib import h as hsh
from wayside_plan import AIR, gh, road, wet
FACE = PB.FACE; DIR = {v: k for k, v in FACE.items()}
WALL = {"f": PatchMix({"stone": 44, "tuff": 30, "cobblestone": 14, "blackstone": 12}, 5201, 3.4), "h": PatchMix({"tuff": 44, "calcite": 24, "dripstone_block": 22, "andesite": 10}, 5202, 3.6)}
FLOOR = {"f": PatchMix({"stone": 34, "tuff": 26, "packed_mud": 16, "blackstone": 14, "smooth_basalt": 10}, 5203, 3.0), "h": PatchMix({"tuff": 34, "sand": 30, "calcite": 18, "dripstone_block": 18}, 5204, 3.2)}
PILLAR = {"f": PatchMix({"stone": 46, "tuff": 34, "blackstone": 20}, 5205, 2.6), "h": PatchMix({"tuff": 46, "dripstone_block": 32, "calcite": 22}, 5206, 2.6)}
STEP = PatchMix({"cobblestone_stairs": 45, "mossy_cobblestone_stairs": 35, "stone_stairs": 20}, 5207, 2.0)
UNDER = {"f": PatchMix({"dirt": 60, "coarse_dirt": 40}, 5208), "h": PatchMix({"tuff": 100}, 5209)}                      # what loose blocks lie on
PATCH = {"f": "minecraft:gravel", "h": "minecraft:sand"}                  # the stain on the road round the pit
LOCK = {"f": "minecraft:cobbled_deepslate", "h": "minecraft:packed_mud"}; NAME = {"f": "Фитиль", "h": "Отшельник"}
COVER = "minecraft:rooted_dirt"; EARTH = PatchMix({"dirt": 65, "coarse_dirt": 35}, 5210); BANK = PatchMix({"stone": 55, "andesite": 25, "tuff": 20}, 5211)
CORAL = ("tube", "brain", "bubble", "fire", "horn"); SOFT = SOFT0 + ("dandelion", "poppy", "azure_bluet", "oxeye_daisy", "cornflower", "allium", "sweet_berry_bush", "short_dry_grass", "tall_dry_grass", "moss_carpet", "hanging_roots", "brown_mushroom", "red_mushroom", "lily_of_the_valley", "cobweb"); SOLID = lambda s: nm(s) not in SOFT


class W(Model):
    def set(self, x, y, z, s): self.p(int(x), int(y), int(z), s)
    def get(self, x, y, z): return self.v.get((int(x), int(y), int(z)))
class Gr(P.Ground):
    """the ground for lair_exit: + the top of what grows on it"""
    def __init__(self, S): self.S = S
    def top(self, x, z):
        g = gh(x, z); y = g
        for k in range(g + 1, g + 30):
            if nm(self.S.get(x, k, z)) not in ("air", "cave_air"): y = k
        return y


class Lair:
    def __init__(self, k, p, S):
        self.k, self.p, self.s = k, p, p["s"]; self.i = dict(exit=p["exit"]); self.rect = tuple(p["rect"]); self.fy = self.s - P.FALL; self.gr = Gr(S); self.pt = P.inside(k, p); self.cells = {tuple(c) for c in self.pt["cells"]}
        c = p["cell"]; self.c = tuple(c); self.hole = [(c[0] + a, c[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]; self.meta = {}; self.top = {}; self.air = set()
    def fl(self, x, z): return float(self.fy)
    def edge(self, x, z): return min(x - self.rect[0], self.rect[2] - x, z - self.rect[1], self.rect[3] - z)


def bank(b, L):
    """where the roof of the way out stands over the ground: earth 1:1 from it on both sides (no slab of earth on nothing)"""
    e = L.meta["exit"]; d, p = e["d"], e["p"]; lanes = [(x + i * p[0], z + i * p[1], y) for x, z, y in e["corridor"] for i in (0, 1)]; own = {q[:2] for q in lanes}; out = (e["out"][0], e["out"][2]); tops = {}
    ahead = lambda x, z: (x - out[0]) * d[0] + (z - out[1]) * d[1] > 0
    for x, z, y in lanes:
        if gh(x, z) >= y + 4: continue
        for i in range(-4, 5):
            for j in range(-4, 5):
                q = (x + i, z + j); h = y + 4 - max(abs(i), abs(j)) + (max(abs(i), abs(j)) == 1)
                if q not in own and not ahead(*q) and gh(*q) < h: tops[q] = max(tops.get(q, -99), h)
    for (x, z), h in sorted(tops.items()):
        if wet(x, z): continue
        for y in range(gh(x, z) + 1, h + 1):
            if (x, y, z) not in b.v or nm(b.v[(x, y, z)]) == "air" and (x, y, z) not in L.air: b.p(x, y, z, "grass_block[snowy=false]" if y == h else "dirt")
        for y in range(h + 1, h + 3):
            if (x, y, z) not in b.v and nm(b.now(x, y, z)) != "air" and not nm(b.now(x, y, z)).endswith(("_log", "_leaves")): b.p(x, y, z, AIR)


def lair(b, k, p):
    L = Lair(k, p, b.S); s, fy, pt = L.s, L.fy, L.pt; PC = {tuple(c) for c in pt["pillar_cells"]}; hole = set(L.hole); shells = {tuple(c) for c in pt["shells"]}; R = L.rect
    for table, mine in ((PB.FLOOR, FLOOR), (PB.WALL, WALL)): table[k] = mine[k]
    PB.STEP = STEP
    # the road over the pit first: trunks near it, the stain round it
    fell(b, [(L.c[0] + i, L.c[1] + j) for i in range(-3, 4) for j in range(-3, 4)], 0)
    for x, z in sorted(L.cells):
        g = gh(x, z); e = L.edge(x, z); hi = s - 5 if e >= 2 and vnoise3(x, 1, z, 6.0, 5212) > 0.38 else s - 6; hi = min(hi, g - P.ROOF); assert hi >= fy + P.AIRH[0], (k, x, z, g)
        L.top[(x, z)] = hi; pil = (x, z) in PC; near = max(abs(x - L.c[0]), abs(z - L.c[1]))
        f = "minecraft:hay_block[axis=y]" if (x, z) in hole else FLOOR[k].at(x, fy, z)
        if near == 2: f = "minecraft:hay_block[axis=%s]" % ("x" if hsh(x, 1, z, 5213) < 0.5 else "z") if hsh(x, 0, z, 5213) < 0.45 else UNDER["f"].at(x, fy, z)
        if any(max(abs(x - a), abs(z - c)) <= 1 for a, c in shells): f = "minecraft:tuff" if (x, z) not in shells else "minecraft:dripstone_block"      # whole firm blocks under and round a shell
        b.p(x, fy, z, f); b.p(x, fy - 1, z, UNDER["h" if k == "h" else "f"].at(x, fy - 1, z) if (x, z) not in PC else PILLAR[k].at(x, fy - 1, z))
        for y in range(fy + 1, hi + 1):
            if pil: b.p(x, y, z, PILLAR[k])
            else: b.p(x, y, z, AIR); L.air.add((x, y, z))
    for x, z in L.hole:
        for y in range(L.top[(x, z)] + 1, s): b.p(x, y, z, AIR); L.air.add((x, y, z))
        b.p(x, s, z, COVER)
        if nm(b.now(x, s + 1, z)) != "air": b.p(x, s + 1, z, AIR)
    ex = PB.lair_exit(b, L); L.air |= ex; bank(b, L)
    # ---- the chest under its lock, the puddle, the walls
    cx, cz = pt["chest"]; b.p(cx, fy + 1, cz, "chest[facing=%s,type=single,waterlogged=false]{LootTable:\"last_ember:lair/r2_%s\"}" % (pt["chest_face"], k)); b.p(cx, fy + 2, cz, LOCK[k])
    for x, z in pt["pool"]: b.p(x, fy, z, "water[level=0]"); b.p(x, fy - 1, z, "tuff")
    for x, z in {(x + i, z + j) for x, z in pt["pool"] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - {tuple(q) for q in pt["pool"]}: b.p(x, fy, z, "tuff")
    PB.lair_shell(b, L); barrels = []; fans = []
    for i, (q, n) in enumerate(pt["wall"]):
        if k == "f":
            f = ("up", FACE[(-n[0], -n[1])], FACE[(-n[0], -n[1])])[int(hsh(q[0], 1, q[1], 5214) * 3)]; b.p(q[0], fy + 1, q[1], "barrel[facing=%s,open=false]" % f); barrels.append([q[0], fy + 1, q[1]])
        else:
            y = fy + 2 + int(hsh(q[0], 2, q[1], 5215) * 3)
            if SOLID(b.now(q[0] + n[0], y, q[1] + n[1])): b.p(q[0], y, q[1], "dead_%s_coral_wall_fan[facing=%s,waterlogged=false]" % (CORAL[int(hsh(q[0], 3, q[1], 5216) * 5)], FACE[(-n[0], -n[1])])); fans.append([q[0], y, q[1]])
    # ---- the pockets, the water and the loose blocks round the cavity (+6) and the way out (+3): rock
    around = {(x + i, y + j, z + e) for x, y, z in ex for i in range(-3, 4) for j in range(-3, 4) for e in range(-3, 4)}; n = 0; hi = max(L.top.values()) + 6
    box = {(x, y, z) for x in range(R[0] - 6, R[2] + 7) for z in range(R[1] - 6, R[3] + 7) for y in range(fy - 6, hi + 1)} | around
    for q in sorted(box):
        if q in b.v or q[1] > gh(q[0], q[2]) - 1: continue
        w = b.S.get(*q)
        if w and not PB.ROCK_OK.match(w.split("[")[0]): b.p(*q, "stone"); n += 1
    # ---- the stain on the road, the leaves on it (on firm ground only)
    deco = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, z = L.c[0] + i, L.c[1] + j; g = gh(x, z); far = max(abs(i), abs(j))
            if abs(g - s) > 1 or wet(x, z) or nm(b.now(x, g + 1, z)) not in SOFT: continue
            if (x, z) not in hole and hsh(x, 2, z, 5218) < (0.8 if far == 2 else 0.4) and "slab" not in nm(b.now(x, g, z)):
                b.p(x, g, z, PATCH[k])
                if not SOLID(b.now(x, g - 1, z)) or nm(b.now(x, g - 1, z)) in ("gravel", "sand"): b.p(x, g - 1, z, "dirt")
            if "slab" in nm(b.now(x, g, z)): continue
            if hsh(x, 3, z, 5219) < (0.5 if (x, z) in hole else 0.3):
                v = "minecraft:leaf_litter[facing=%s,segment_amount=%d]" % (("north", "east", "south", "west")[int(hsh(x, 4, z, 5220) * 4)], 1 + int(hsh(x, 5, z, 5221) * 4)); b.p(x, g + 1, z, v)
                if (x, z) in hole: deco.append([x, g + 1, z, v])
            elif nm(b.now(x, g + 1, z)) != "air" and (g + 1, x, z) not in b.v and far <= 2: b.p(x, g + 1, z, AIR)
    side = [(L.c[0] + i, L.c[1] + j) for i, j in ((2, -2), (-2, 2), (3, 1), (-3, 0), (2, 2), (-2, -2)) if abs(gh(L.c[0] + i, L.c[1] + j) - s) <= 1][:2]
    # ---- the stair of roots the death of the owner builds: 12 steps from the road to the floor; what it cuts, what stands there now
    st = [[x, s - q, z] for q, (x, z) in enumerate(pt["stair"])]; cuts = [[x, y + e, z] for x, y, z in st for e in (1, 2, 3) if y + e <= s and (x, y + e, z) not in L.air and not ((x, z) in hole and y + e == s)]
    for x, y, z in cuts:                                                    # what the stair undermines must not fall
        if [x, y + 1, z] not in cuts and nm(b.now(x, y + 1, z)) in ("gravel", "sand", "red_sand"): b.p(x, y + 1, z, "coarse_dirt")
    cuts += [[x, s + 1, z] for x, y, z in st if s - y == 3]; was = lambda q: (b.now(*q)).split("{")[0]
    e = L.meta["exit"]; I = [list(q) for q in L.cells]
    return dict(k=k, name=NAME[k], rect=list(R), s=s, floor=fy, top=max(L.top.values()), hole=[list(q) for q in L.hole], centre=list(L.c), reach=pt["reach"], cells=I, pillars=[list(q) for q in pt["pillars"]], pillar_cells=sorted(map(list, PC)),
                floor_box=[R[0], fy, R[1], R[2], max(L.top.values()), R[3]], bed=[pt["bed"][0] + 0.5, fy + 1, pt["bed"][1] + 0.5], shells=[[x, fy + 1, z] for x, z in pt["shells"]], pool=[[x, fy, z] for x, z in pt["pool"]],
                chest=[cx, fy + 1, cz], lock=[cx, fy + 2, cz], lock_block=LOCK[k], chest_face=pt["chest_face"], notes=[[x + 0.5, fy + 1, z + 0.5] for x, z in pt["notes"]], remains=[[x + 0.5, fy + 1, z + 0.5] for x, z in pt["remains"]],
                barrels=barrels, fans=fans, filled=n, pit_deco=deco, pit_things=[[x + 0.5, gh(x, z) + 1, z + 0.5] for x, z in side], roots=st, roots_face=FACE[tuple(pt["stair_dir"])], roots_air=cuts, roots_rock=[[*q, was(q)] for q in cuts], roots_prev=[[*q, was(q)] for q in st], exit=e)


def glint(b, p):
    """the niche 1 x 1 x 2 at eye level with the nugget, four cracks in the other wall, the skull at its foot"""
    x, y, z = p["niche"]; d = p["side"]; f = p["foot"]
    for i in range(3):
        for a in (-1, 0, 1):
            for e in (-1, 0, 1):
                q = (x + d * i, y + e, z + a)
                if (a, e) == (0, 0) and i < 2: b.p(*q, AIR)
                elif not SOLID(b.now(*q)) or i == 2 and (a, e) == (0, 0) or i < 2 and abs(a) + abs(e) == 1: b.p(*q, BANK)
    for i in (1, 2):                                                      # the way of the eye and of the hand to it
        if nm(b.now(x - d * i, y, z)) != "air": b.p(x - d * i, y, z, AIR)
    for cx, cy, cz in p["cracks"]:
        b.p(cx, cy, cz, AIR)
        for q in ((cx - d, cy, cz), (cx, cy + 1, cz), (cx, cy - 1, cz), (cx, cy, cz + 1), (cx, cy, cz - 1)): b.p(*q, PatchMix({"cobbled_deepslate": 60, "tuff": 40}, 5222).at(*q))
    s = (x - d, f + 1, z + 1)
    if nm(b.now(s[0], f, s[2])) in SOFT: raise SystemExit("glint: nothing under the skull")
    b.p(*s, "cobblestone_slab[type=bottom,waterlogged=false]"); xs = [c[0] + d for c in p["cracks"]] + [x - d]
    return dict(niche=[x, y, z], side=d, cracks=p["cracks"], foot=f, skull=[s[0] + 0.5, f + 1.5, s[2] + 0.5], box=[min(xs), f - 1, z - 3, max(xs), f + 5, z + 3], cell=p["cell"], s=p["s"])


def wolf(b, p):
    """the pit 3 x 3 x 4 over two lanes and the verge, berry bushes and a skull on its bottom, the burrow out on the side of the verge"""
    s = p["s"]; c = p["cell"]; ax = p["ax"]; pp = (-ax[1], ax[0]); sd = p["side"]; at = lambda a, t: (c[0] + a * ax[0] + t * sd * pp[0], c[1] + a * ax[1] + t * sd * pp[1]); up = FACE[(pp[0] * sd, pp[1] * sd)]
    fell(b, [at(a, t) for a in range(-3, 4) for t in range(-1, 11)], 1); hole = [at(a, t) for a in (-1, 0, 1) for t in (0, 1, 2)]; air = set(); deco = []; bush = []
    def dig(x, z, y1, y2):
        for y in range(y1, y2 + 1): b.p(x, y, z, AIR); air.add((x, y, z))
    for x, z in hole: b.p(x, s - 5, z, "dirt"); b.p(x, s - 4, z, PatchMix({"podzol[snowy=false]": 50, "coarse_dirt": 50}, 5223)); dig(x, z, s - 3, s - 1); b.p(x, s, z, COVER)
    for a, t in ((-1, 0), (1, 0), (-1, 2), (1, 1), (0, 1)): q = at(a, t); b.p(q[0], s - 3, q[1], "sweet_berry_bush[age=1]"); bush.append([q[0], s - 3, q[1]])
    sk = at(0, 0); b.p(sk[0], s - 3, sk[1], "skeleton_skull[powered=false,rotation=5]"); steps = []; lanes = (0, 1)      # the burrow: one flat cell under the ground, then up by steps to the grass
    for a in lanes: q = at(a, 3); b.p(q[0], s - 4, q[1], "coarse_dirt"); dig(*q, s - 3, s - 1); steps.append([*q, s - 3, "flat"])
    for j in range(1, 12):
        y = s - 4 + j; cs = [at(a, 3 + j) for a in lanes]; g = [gh(*q) for q in cs]
        for q, gq in zip(cs, g):
            b.p(q[0], y, q[1], STEP.at(q[0], y, q[1]) + "[facing=%s,half=bottom,shape=straight,waterlogged=false]" % up if j < 11 else "dirt"); dig(*q, y + 1, max(y + 3, min(gq + 1, y + 3)))
            for e in range(min(gq, y) , y): b.p(q[0], e, q[1], "dirt")
            if gq > y + 3 or j == 1:
                b.p(q[0], y + 4, q[1], "rooted_dirt")
                if gq < y + 4: b.p(q[0], y + 5, q[1], "moss_carpet")
            steps.append([*q, y + 1, "stair"])
        if max(g + [gh(*at(a, 4 + j)) for a in lanes]) <= y: break
    else: raise SystemExit("wolf: the burrow does not come out")
    out = [at(a, 3 + j + 1) for a in lanes]; steps += [[*q, gh(*q) + 1, "out"] for q in out]
    for q in out:
        for y in (gh(*q) + 1, gh(*q) + 2, gh(*q) + 3):
            if nm(b.now(q[0], y, q[1])) != "air": b.p(q[0], y, q[1], AIR)
    for x, y, z in sorted(air):
        for i, j2, e in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
            q = (x + i, y + j2, z + e)
            if q not in air and q not in b.v and q[1] < gh(q[0], q[2]): b.p(*q, EARTH)
    for a in range(-2, 3):                                                # the stain: litter and moss, on the pit thicker
        for t in range(-1, 4):
            x, z = at(a, t); g = gh(x, z); r = hsh(x, 1, z, 5224)
            if g != s or (x, z) == at(0, 3) or (x, z) == at(1, 3): continue
            on = (x, z) in hole; v = "minecraft:moss_carpet" if r < (0.42 if on else 0.2) else "minecraft:leaf_litter[facing=%s,segment_amount=%d]" % (("north", "east", "south", "west")[int(hsh(x, 2, z, 5225) * 4)], 2 + int(hsh(x, 3, z, 5226) * 3)) if r < (0.9 if on else 0.55) else None
            if v: b.p(x, s + 1, z, v)
            elif nm(b.now(x, s + 1, z)) != "air": b.p(x, s + 1, z, AIR)
            if on and v: deco.append([x, s + 1, z, v])
    stakes = [[*at(a, t)] for a, t in ((-2, 2), (2, 2), (-2, 3))]
    for x, z in stakes: b.p(x, gh(x, z) + 1, z, "spruce_fence")
    return dict(s=s, cell=c, ax=ax, side=sd, hole=[list(q) for q in hole], bushes=bush, skull=[sk[0], s - 3, sk[1]], steps=steps, deco=deco, stakes=[[x, gh(x, z) + 1, z] for x, z in stakes], free=[list(at(a, -1)) for a in range(-5, 6)], bottom=s - 4, mid=list(at(0, 1)))


def camp(b, p):
    """the deserted camp: the cold fire, two benches of logs, the pot, the rolled bed, the barrel on a bench; the plate is bare ground"""
    fx, y, fz = p["fire"]; g = y - 1; n = p["n"]; v = (0, 1 if n[1] > 0 else -1) if abs(n[1]) >= abs(n[0]) else (1 if n[0] > 0 else -1, 0); u = (v[1], v[0]); at = lambda a, c: (fx + a * u[0] + c * v[0], fz + a * u[1] + c * v[1])      # v away from the road
    cells = {(fx + i, fz + j): g for i in range(-3, 4) for j in range(-3, 4) if math.hypot(i, j) <= 3.5 and not road(fx + i, fz + j)}; keep = {(x, z) for x in range(fx - 12, fx + 13) for z in range(fz - 12, fz + 13) if road(x, z)}
    fell(b, list(cells), 1); mix = PatchMix({"coarse_dirt": 45, "podzol[snowy=false]": 30, "grass_block[snowy=false]": 25}, 5227); grade(b, cells, keep, lambda x, z, h: mix.at(x, h, z) if math.dist((x, z), (fx, fz)) < 2.6 else None)
    b.p(fx, y, fz, "campfire[facing=north,lit=false,signal_fire=false,waterlogged=false]"); b.p(fx, g, fz, "coarse_dirt"); plate = at(0, -1); b.p(plate[0], g, plate[1], COVER); ux = "x" if u[0] else "z"; vx = "z" if u[0] else "x"
    benches = [at(a, 2) for a in (-1, 0, 1)], [at(-2, a) for a in (-1, 0)]
    for q in benches[0]: b.p(q[0], y, q[1], "stripped_spruce_log[axis=%s]" % ux)
    for q in benches[1]: b.p(q[0], y, q[1], "stripped_spruce_log[axis=%s]" % vx)
    q = at(1, 2); barrel = [q[0], y + 1, q[1]]; b.p(*barrel, "barrel[facing=up,open=false]{LootTable:\"last_ember:chests/r2/common\"}"); pot = at(1, 0); b.p(pot[0], y, pot[1], "cauldron")
    roll = [at(2, 1), at(2, 0)]; b.p(roll[0][0], y, roll[0][1], "brown_wool"); b.p(roll[1][0], y, roll[1][1], "brown_carpet"); busy = {tuple(q) for q in benches[0] + benches[1] + roll} | {(fx, fz), plate, pot, at(0, 1), at(0, -2), at(1, -1), at(-1, -1), at(-1, 0)}; dry = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            q = (fx + i, fz + j)
            if q in cells and q not in busy and hsh(q[0], 1, q[1], 5228) < 0.5: s = "tall_dry_grass" if hsh(q[0], 2, q[1], 5229) < 0.4 else "short_dry_grass"; b.p(q[0], y, q[1], s); dry.append([q[0], y, q[1]])
    birds = [at(-1, 1), at(1, -2)]; band = [[x, z] for x, z in sorted(keep) if math.dist((x, z), (fx, fz)) <= p["r"] + 1.2]; feet = [gh(x, z) + 1 for x, z in band]
    return dict(s=g, cell=p["cell"], fire=[fx, y, fz], plate=[plate[0], g, plate[1]], barrel=barrel, benches=[[[q[0], y, q[1]] for q in l] for l in benches], pot=[pot[0], y, pot[1]], r=p["r"], n=n, birds=[[q[0] + 0.5, y, q[1] + 0.5] for q in birds], dry=dry, back=[*at(0, 3)], reach=band, y1=min(feet + [g]), y2=max(feet + [y]) + 1)


def build():
    S = P.Before(); b = W(S, "wayside"); sp = P.spots(); m = {k: lair(b, k, sp[k]) for k in P.LAIRS}; m["glint"] = glint(b, sp["glint"]); m["wolf"] = wolf(b, sp["wolf"]); m["camp"] = camp(b, sp["camp"])
    connect.connect(b)
    for q, v in list(b.v.items()):                                        # grass under a block that shuts it turns to dirt by itself
        if nm(v) == "grass_block" and SOLID(b.now(q[0], q[1] + 1, q[2])) and "fence" not in b.now(q[0], q[1] + 1, q[2]): b.v[q] = "minecraft:dirt"
    bad = [q for q in b.v if S.where(*q) is None]
    if bad: raise SystemExit("out of the boxes: %d %s" % (len(bad), bad[:5]))
    fb = m["h"]["floor_box"]; ex = m["h"]["exit"]; near = lambda q: fb[0] - 1 <= q[0] <= fb[3] + 1 and fb[2] - 1 <= q[2] <= fb[5] + 1 and fb[1] - 1 <= q[1] <= m["h"]["s"]      # every block a shulker could hold on to in lair h
    m["h"]["no_teleport"] = sorted({v.split("[")[0].split("{")[0] for q, v in b.v.items() if near(q) and SOLID(v) and not nm(v).endswith(("_fan", "_litter"))})
    m["trails"] = {k: sp[k]["trail"] for k in sp}; return b, m


def main():
    if P.check(lambda t: t.startswith("FAIL") and print(t)): raise SystemExit("STOP: wayside_plan --check")
    b, m = build(); b.write_placements(os.path.join(P.OUT, "wayside.txt")); json.dump(m, open(os.path.join(P.OUT, "wayside.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("wayside: %d blocks; pockets filled %d + %d" % (len(b.v), m["f"]["filled"], m["h"]["filled"]))
    if "--blocks" in sys.argv: return
    import wayside_dp; wayside_dp.run(m)


if __name__ == "__main__": main()
