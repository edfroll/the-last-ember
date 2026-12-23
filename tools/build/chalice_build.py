#!/usr/bin/env python3
"""T-046: the blocks of the Chalice of Two Waters (Р2, Altar II): the platform cut into the mountain, the pit with the chalice, the two
channels, the pedestals, the stair in the rock. Run by tools/build/chalice_step.sh.

  python3 tools/build/chalice_build.py    -> server/build/r2/chalice.txt (tools/blockwriter.sh apply), chalice.json (the points: datapack,
                                             tests, bot, shots), templates structure/chalice/bowl_dry|bowl_full.nbt, then chalice_dp.run
Only blocks are written, every decision is made from chalice_before.npz and ground.npz: a repeat writes the same."""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import connect as CN
import chalice_plan as P
from chalice_plan import AIR, WATER, CX, CZ, F, XL, XD, gh
from castle_build import PatchMix, vnoise3
from lib import B, h as hsh, stairs, slab
ROCK = PatchMix({"stone": 46, "andesite": 22, "tuff": 16, "calcite": 16}, 4611)
MOSSY = PatchMix({"stone": 34, "moss_block": 34, "andesite": 16, "tuff": 16}, 4611)
# the same salt: the patches stay in place, the dark side has more basalt (the card: calcite 30, diorite 20, stone 20, basalt 15, moss 15)
LIGHT = PatchMix({"calcite": 38, "polished_diorite": 24, "stone": 21, "moss_block": 17}, 4612, 2.6)
MIDDLE = PatchMix({"calcite": 30, "polished_diorite": 21, "stone": 20, "smooth_basalt": 14, "moss_block": 15}, 4612, 2.6)
DARK = PatchMix({"calcite": 14, "polished_diorite": 15, "stone": 20, "smooth_basalt": 40, "moss_block": 11}, 4612, 2.6)
WALLS = PatchMix({"stone": 40, "calcite": 24, "tuff": 20, "moss_block": 16}, 4613)
BED = PatchMix({"tuff": 40, "stone": 30, "moss_block": 18, "gravel": 12}, 4614)
CUP = PatchMix({"smooth_quartz": 60, "calcite": 40}, 4615, 2.2)
STEPS = ("andesite_stairs", "stone_stairs", "stone_brick_stairs"); PAVE = PatchMix({"stone_bricks": 40, "stone": 25, "andesite": 25, "mossy_stone_bricks": 10}, 4616)
LID = "minecraft:iron_trapdoor[facing=south,half=top,open=false,powered=false,waterlogged=true]"
PLUGS = {XL: "minecraft:prismarine_bricks", XD: "minecraft:polished_blackstone_bricks"}
RIB = {XL: "minecraft:prismarine", XD: "minecraft:polished_blackstone"}
PARAPET = "minecraft:polished_diorite_slab[type=bottom,waterlogged=false]"; LANTERN = "minecraft:lantern[hanging=%s,waterlogged=false]"
HALF = "minecraft:smooth_quartz_slab[type=bottom,waterlogged=%s]"


class W(B):
    def __init__(self, S, name="chalice"): super().__init__(name); self.S = S
    def p(self, x, y, z, s): self.v[(x, y, z)] = s if isinstance(s, str) else s.at(x, y, z)
    def now(self, x, y, z): return self.v.get((x, y, z)) or self.S.get(x, y, z) or AIR
    def box(self, x1, y1, z1, x2, y2, z2, s):
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                for z in range(z1, z2 + 1): self.p(x, y, z, s)


def join(b):
    """connection states of the walls, fences and bars against what really stands beside them (the natural rock too)"""
    dirs = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}; up = {}
    for (x, y, z), s in b.v.items():
        k = CN.kind(CN.base(s)) if "[" not in s else None
        if not k: continue
        L = []
        for d, (dx, dz) in dirs.items():
            n = CN.base(b.now(x + dx, y, z + dz)); c = n != "air" and (CN.kind(n) == k or (k != "fence" and CN.kind(n) in ("pane", "wall")) or CN.solid(n)); L.append((d, c))
        if k == "wall":
            a = CN.base(b.now(x, y + 1, z)); on = {d for d, c in L if c}; post = on not in ({"north", "south"}, {"east", "west"}) or a != "air"
            up[(x, y, z)] = "%s[%s,up=%s,waterlogged=false]" % (s, ",".join("%s=%s" % (d, "low" if c else "none") for d, c in L), str(post).lower())
        else: up[(x, y, z)] = "%s[%s,waterlogged=false]" % (s, ",".join("%s=%s" % (d, str(c).lower()) for d, c in L))
    b.v.update(up)


# ------------------------------------------------------------------ the platform and the walls round it
def wall_depth():
    """how deep the face of the back wall lies at (x, y): 0..3 cells behind z -202; no level stretch longer than 8, the strip of the jet flat"""
    x1, x2 = P.CUT[0], P.CUT[2]; d = {}
    for y in range(F + 1, 172):
        for x in range(x1, x2 + 1):
            v = vnoise3(x, y, 1, 3.6, 4620) * 0.7 + vnoise3(x, y, 9, 7.5, 4621) * 0.3; k = 0 if v < 0.50 else 1 if v < 0.60 else 2 if v < 0.70 else 3
            if XL - 2 <= x <= XL + 2 and y <= P.JET[1] + 1: k = 0
            if y <= F + 4 and XD - 2 <= x <= XD + 2: k = 0                      # the frame of the slit
            if y == F + 1: k = min(k, 1)
            d[(x, y)] = k
        run = 1
        for x in range(x1 + 1, x2 + 1):
            run = run + 1 if d[(x, y)] == d[(x - 1, y)] else 1
            if run > 7 and not (XL - 2 <= x <= XL + 2 and y <= P.JET[1] + 1) and not (y <= F + 4 and XD - 2 <= x <= XD + 2): d[(x, y)] = (d[(x, y)] + 1) % 2; run = 1
    return d


def platform(b, meta):
    x1, z1, x2, z2 = P.CUT; faces = set(); S = b.S
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            g = gh(x, z)
            for y in range(F + 1, max(g, F) + 3):
                if S.get(x, y, z) != AIR: b.p(x, y, z, AIR)
            if g >= F:
                t = x + 5 * (vnoise3(x, 1, z, 4, 4622) - 0.5) - 0.35 * (z - CZ); b.p(x, F, z, LIGHT if t < CX - 0.5 else DARK if t > CX + 5 else MIDDLE)
    d = wall_depth()
    for (x, y), k in d.items():
        top = gh(x, -202 - k)
        for i in range(k):
            if y <= gh(x, -202 - i) + 1 and S.get(x, y, -202 - i) != AIR: b.p(x, y, -202 - i, AIR)
        faces.add((x, y, -202 - k))
        for i in range(k): faces |= {(x + 1, y, -202 - i), (x - 1, y, -202 - i), (x, y + 1, -202 - i), (x, y - 1, -202 - i)}
    for z in range(z1, z2 + 1):                                                 # the side walls: shallow niches; none beside the stair (one block of rock there)
        for x, o in ((x1 - 1, -1), (x2 + 1, 1)):
            for y in range(F + 1, gh(x, z) + 1):
                k = 1 if vnoise3(x, y, z, 3.4, 4623) > 0.62 and (o < 0 or y > F + 8) and y > F + 1 and gh(x + o, z) >= y + 1 else 0
                if k:
                    b.p(x, y, z, AIR); faces |= {(x + o, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)}
                else: faces.add((x, y, z))
    for q in faces:                                                            # what is seen of the mountain: rock in patches, moss where water can seep
        s = b.now(*q)
        if s == AIR or (x1 <= q[0] <= x2 and q[2] >= z1): continue
        if s.split("[")[0][10:] in ("grass_block", "dirt", "short_grass", "oxeye_daisy") and q[1] >= gh(q[0], q[2]) - 1: continue
        b.p(*q, MOSSY if vnoise3(q[0], q[1], q[2], 5, 4624) > 0.60 else ROCK)
    meta["wall"] = [int(min(gh(x, -202) for x in range(x1, x2 + 1)) - F), int(max(gh(x, -202) for x in range(x1, x2 + 1)) - F)]


def edge_wall(b, meta):
    E = P.edge(P.ledge())
    for x, z in E: b.p(x, F + 1, z, "minecraft:diorite_wall")
    return set(E)


# ------------------------------------------------------------------ the pit, the chalice
def ring():
    """the cells along the wall of the pit from its southern end westward, neighbours by a side"""
    R = [(x, z) for x in range(CX - 8, CX + 9) for z in range(CZ - 8, CZ + 9) if P.pit(x, z) and any(not P.pit(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1))]
    q = [(CX, CZ + 7)]; R = set(R)
    while True:
        x, z = q[-1]; c = [(x + i, z + j) for i, j in ((-1, 0), (0, -1)) if (x + i, z + j) in R and (x + i, z + j) not in q]
        if not c: return q
        q.append(c[0])
def pit(b, meta):
    R = range(-8, 9)
    for dx in R:
        for dz in R:
            x, z = CX + dx, CZ + dz
            if P.pit(x, z):
                b.p(x, P.PIT_Y, z, BED); b.box(x, P.PIT_Y + 1, z, x, F, z, AIR)
                for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not P.pit(x + i, z + j): b.box(x + i, P.PIT_Y + 1, z + j, x + i, F - 1, z + j, WALLS); b.p(x + i, F, z + j, "minecraft:polished_diorite")
    way = ring()[:9]; meta["pit_way"] = []
    for i, (x, z) in enumerate(way):                                           # half a step a cell: no jumps, corners do not matter
        s = F + 0.5 - i * 0.5; y = math.floor(s)
        if s % 1: b.p(x, y, z, "minecraft:polished_tuff_slab[type=bottom,waterlogged=false]"); b.box(x, P.PIT_Y + 1, z, x, y - 1, z, "minecraft:polished_tuff")
        else: b.box(x, P.PIT_Y + 1, z, x, y - 1, z, "minecraft:polished_tuff")
        meta["pit_way"].append([x, s, z])
    gate = {(way[0][0] + i, way[0][1] + 1) for i in (0, 1)}
    keep = {(c + i, z) for c in (XL, XD) for i in (-1, 0, 1) for z in range(-201, -193)}
    for dx in R:
        for dz in R:
            x, z = CX + dx, CZ + dz
            if P.rim(x, z) and (x, z) not in gate and (x, z) not in keep: b.p(x, F + 1, z, PARAPET)


def chalice(b, meta):
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            x, z = CX + dx, CZ + dz
            if P.inner(x, z): b.p(x, P.BOTTOM, z, "minecraft:polished_deepslate"); b.p(x, F, z, AIR)
            elif P.bowl(x, z): b.p(x, P.BOTTOM, z, CUP); b.p(x, F, z, CUP)
    for x, z in P.LEGS: b.box(x, 104, z, x + 1, 106, z + 1, "minecraft:polished_tuff")
    for x in (XL, XD):
        o = RIB[x]
        for z in P.SOURCES + P.PLUG + P.SPOUT:
            for i in (-1, 0, 1):
                if P.bowl(x + i, z) and i: continue
                if P.inner(x + i, z): continue
                b.p(x + i, F - 1, z, o)
                if i: b.p(x + i, F, z, o)
            b.p(x, F, z, WATER if z == -201 else LID if z in P.LIDS else PLUGS[x] if z in P.PLUG else AIR)
        b.p(x, F - 1, -201, o); b.p(x, F, -202, ROCK)


def states(b):
    """both states of the chalice and the channels: {cell: block}"""
    dry, full = {}, {}
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            x, z = CX + dx, CZ + dz
            if not P.inner(x, z): continue
            st = (x, z) == P.STEP; dry[(x, P.BOTTOM, z)] = "minecraft:polished_deepslate"; dry[(x, F, z)] = HALF % "false" if st else AIR
            # the two halves meet along a line that winds a little through the middle; concrete, not the stained glass of the task: under water the client shows of the glass next to nothing, both halves looked the same
            full[(x, P.BOTTOM, z)] = "minecraft:light_blue_concrete" if dx < (1 if dz in (-3, -2, 1) else 0) else "minecraft:black_concrete"; full[(x, F, z)] = HALF % "true" if st else WATER
    for x in (XL, XD):
        for z in P.PLUG: dry[(x, F, z)] = PLUGS[x]; full[(x, F, z)] = WATER
        for z in P.SPOUT: dry[(x, F, z)] = AIR; full[(x, F, z)] = WATER
    return dry, full


# ------------------------------------------------------------------ the two waters, the pedestals
def waters(b, meta):
    x, y, z = P.JET; b.p(x, y, z, WATER)
    for i, j, s in ((0, 1, AIR), (0, 2, AIR), (1, 2, AIR), (1, 3, AIR), (0, 3, AIR), (1, 4, AIR), (0, -1, ROCK), (-1, 0, ROCK), (1, 0, ROCK), (1, 1, ROCK), (-1, 1, ROCK)): b.p(x + i, y + j, z, s)
    for i, j in ((0, 0), (0, 1), (0, 2), (1, 2), (0, 3), (1, 3), (1, 4)): b.p(x + i, y + j, z - 1, "minecraft:mossy_cobblestone" if j < 2 else ROCK)
    x1, y1, z1, x2, y2, z2 = P.SLIT
    for xx in range(x1 - 1, x2 + 2):
        for yy in range(y1 - 1, y2 + 2):
            for zz in range(z1 - 1, z2 + 1):
                if x1 <= xx <= x2 and y1 <= yy <= y2 and zz >= z1: b.p(xx, yy, zz, AIR if zz > z1 else "minecraft:tinted_glass")
                elif zz < z2: b.p(xx, yy, zz, "minecraft:black_concrete")
                elif yy >= y1: b.p(xx, yy, zz, "minecraft:smooth_basalt" if hsh(xx, yy, zz, 4625) < 0.6 else "minecraft:polished_blackstone")
                else: b.p(xx, yy, zz, "minecraft:polished_blackstone")
    meta["jet"] = [P.JET[0], P.JET[1], P.JET[2] + 1]; meta["slit"] = list(P.SLIT)


def pedestals(b, meta):
    out = []; blocked = set()
    for key, x, z, side, text in P.PEDS:
        o = RIB[XL if side == "light" else XD]; w = -1 if x < CX else 1      # the candles stand at the two corners behind: the way round the pit stays two wide
        for i in (-1, 0, 1):
            for j in (-1, 0, 1): b.p(x + i, F, z + j, o if i or j else "minecraft:calcite")
        b.p(x, F + 1, z, "minecraft:chiseled_quartz_block"); b.box(x, F + 2, z, x, F + 3, z, AIR)
        for j, n in ((-1, 3), (1, 2)): b.p(x + w, F + 1, z + j, "minecraft:candle[candles=%d,lit=true,waterlogged=false]" % n)
        blocked |= {(x, z), (x + w, z - 1), (x + w, z + 1)}; dx, dz = CX - x, CZ - z; yaw = -90.0 if dx > 0 else 90.0
        out.append(dict(key=key, x=x, y=F + 1, z=z, side=side, text=text, yaw=yaw, label=[round(x + 0.5 + (0.52 if dx > 0 else -0.52), 2), F + 1.18, z + 0.5]))
    meta["peds"] = out; return blocked


# ------------------------------------------------------------------ the stair in the rock, the way to it
def stair(b, meta):
    S = P.stair(); H = P.hollow()
    for (x, z), (y, f) in S.items():
        b.p(x, y, z, stairs(STEPS[int(3 * hsh(x, y, z, 4626))], f) if f else PAVE)
        if f: b.p(x, y - 1, z, ROCK)
    for q in H: b.p(*q, AIR)
    for x, y, z in H:                                                          # the faces inside: rock in patches
        for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)):
            c = (x + i, y + j, z + k)
            if c in H or b.v.get(c) not in (None, AIR) or b.now(*c) == AIR or c[2] > -183 or c[0] <= P.DOOR[0]: continue
            b.p(*c, ROCK)
    # the arch at its mouth, before the face of the rock
    for y in range(85, 90):
        for x in (-944, -941): b.p(x, y, -182, "minecraft:stone_bricks" if hsh(x, y, 1, 4627) < 0.7 else "minecraft:mossy_stone_bricks")
    for x in (-943, -942): b.p(x, 89, -182, "minecraft:stone_bricks"); b.p(x, 84, -182, PAVE)
    b.p(-943, 88, -182, stairs("stone_brick_stairs", "west", "top")); b.p(-942, 88, -182, stairs("stone_brick_stairs", "east", "top"))
    for x in (-944, -941): b.p(x, 90, -182, slab("stone_brick_slab"))
    for x in range(-944, -940):                                                # the gap between the arch and the slope over it
        for y in range(85, 90):
            if b.now(x, y, -183) == AIR and (x, y, -183) not in H: b.p(x, y, -183, ROCK)
    for x, z in ((-945, -181), (-940, -181)): b.p(x, 85, z, "minecraft:stone_brick_wall"); b.p(x, 86, z, LANTERN % "false")
    for x, y, z in ((-947, 105, -203), (-942, 105, -203), (-947, 111, -190), (-942, 97, -191)): b.p(x, y, z, LANTERN % "true")      # the last one in a recess over the long flight
    x, y, z = P.WINDOW; W_ = P.window()
    for i, (xx, zz) in enumerate(W_):
        for k in (0, 1): b.p(xx, y + k, zz, "minecraft:iron_bars" if i == 0 else AIR)
        for q in ((xx - 1, y, zz), (xx + 1, y, zz), (xx - 1, y + 1, zz), (xx + 1, y + 1, zz), (xx, y + 2, zz), (xx, y - 1, zz)):
            if b.now(*q) != AIR and i < len(W_) - 1: b.p(*q, ROCK)
    meta["stair"] = [[x, y + 1, z, f] for (x, z), (y, f) in sorted(S.items())]; meta["window"] = [x + 0.5, y + 1, z - 0.5]; meta["mouth"] = [-942, 85, -180]
    # from the end of the trail of T-041: worn ground, a half step where the meadow rises to the rock
    way = []; (x0, z0), (x1, z1) = P.TRAIL_END, (-943, -181); n = 24
    for i in range(n + 1):
        t = i / n; px, pz = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; way += [(round(px) + i_, round(pz)) for i_ in (0, 1)]
    way = list(dict.fromkeys(way)); T = PatchMix({"dirt_path": 45, "coarse_dirt": 25, "gravel": 30}, 4617)
    trail = lambda x, z: any(k in b.S.get(x, gh(x, z), z) for k in ("dirt_path", "gravel", "cobblestone")) or int(P.D["kind"][z - P.Z0, x - P.X0]) != 0
    for x, z in way:
        g = gh(x, z); s = b.S.get(x, g + 1, z)
        if int(P.D["kind"][z - P.Z0, x - P.X0]) != 0: continue
        low = any(gh(x + i, z + j) == g + 1 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + i, z + j) in way)
        b.p(x, g, z, "minecraft:gravel" if low else T); b.p(x, g + 1, z, slab("mossy_cobblestone_slab" if hsh(x, 3, z, 4628) < 0.5 else "cobblestone_slab") if low else AIR)
        if b.S.get(x, g + 2, z) != AIR: b.p(x, g + 2, z, AIR)
    meta["path"] = [list(c) for c in way]


def nbt(name, cells):
    o = [min(q[i] for q in cells) for i in range(3)]; p = os.path.join(P.OUT, "chalice_%s.txt" % name); d = os.path.join(P.ROOT, "datapack/data/last_ember/structure/chalice"); os.makedirs(d, exist_ok=True)
    with open(p, "w") as f:
        for q in sorted(cells, key=lambda q: (q[1], q[0], q[2])): f.write("%d %d %d %s\n" % (*q, cells[q]))
    subprocess.run(["tools/blockwriter.sh", "nbt", p, *map(str, o), os.path.join(d, name + ".nbt")], check=True, cwd=P.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return o


def build(write=False):
    S = P.Before(); b = W(S); meta = {"centre": [CX, F + 1, CZ], "floor": F}
    platform(b, meta); pit(b, meta); chalice(b, meta); waters(b, meta); walls = edge_wall(b, meta); peds = pedestals(b, meta); stair(b, meta)
    dry, full = states(b)
    for q, s in dry.items(): b.p(*q, s)
    join(b); meta["blocked"] = sorted(walls | peds); meta["origin"] = [min(q[i] for q in dry) for i in range(3)]
    meta["interior"] = [min(q[0] for q in dry if q[1] == P.BOTTOM), max(q[0] for q in dry if q[1] == P.BOTTOM), min(q[2] for q in dry if q[1] == P.BOTTOM), max(q[2] for q in dry if q[1] == P.BOTTOM)]
    if write: nbt("bowl_dry", dry); nbt("bowl_full", full)
    meta["water"] = sorted([list(q) for q, s in b.v.items() if s == WATER or "waterlogged=true" in s]); meta["full"] = sorted([list(q) for q, s in full.items() if s == WATER or "waterlogged=true" in s])
    meta["zones"] = [("chalice_stair_1", [-948, 84, -204, -941, 90, -181], "no_spawn", "the Chalice: the stair in the rock"), ("chalice_stair_2", [-948, 91, -204, -941, 113, -184], "no_spawn", "the Chalice: the stair in the rock")]
    for q in b.v:
        if not S.inside(*q): raise SystemExit("out of the box: %s" % (q,))
    return b, meta


def main():
    b, meta = build(True); P.checks(meta["blocked"]); b.write_placements(os.path.join(P.OUT, "chalice.txt")); json.dump(meta, open(os.path.join(P.OUT, "chalice.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(b.v, b.S); print("chalice: %d blocks, the wall %d..%d high" % (len(b.v), *meta["wall"]))
    if "--blocks" in sys.argv: return
    import chalice_dp; chalice_dp.run(meta)


if __name__ == "__main__": main()
