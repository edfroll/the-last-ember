#!/usr/bin/env python3
"""T-042: the Pass and the Healing Vale (Р2) on the frame of T-041: the outpost and the two rockfall stretches on the road 12 -> 13, the sword
on the saddle; the meadows, the lake floor, the two brooks, the sanctuary (rotunda, font, colonnade, pier); the ragged edges of the forest at
the border of the Ring Mountain. Run by tools/build/valley_step.sh.

  python3 tools/build/r2_valley.py        -> server/build/r2/valley.txt (tools/blockwriter.sh apply), valley.json (the points: datapack, tests,
                                             bot, shots), tools/build/valley_swords.json, structure/valley/rotunda_alive|faded.nbt, zone lines,
                                             function/valley/gen/*, holy/gen/*, dialog/valley/*, swords/gen/* (landmarks_dp)
Inputs: server/build/r2/ground.npz and r2.json (the frame), the saved world. The blocks of the boxes as they were before the first run are kept
in server/build/r2/valley_<box>_before.npz: every decision is made from them, so a re-run writes the same blocks. Only blocks are written
(BlockWriter), no terrain grid: the relief changes only in the outpost, under the walls of the rockfalls and under the sanctuary."""
import hashlib, json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2, connect
from lib import B, Mix, h as hsh, stairs, slab, lantern, log
from worldblocks import World
ROOT = r2.ROOT; OUT = os.path.join(ROOT, "server/build/r2"); DP = os.path.join(ROOT, "datapack/data/last_ember")
AIR = "minecraft:air"; WATER = "minecraft:water[level=0]"
BOXES = {   # x1 z1 x2 z2 y1 y2 (the same numbers in valley_step.sh)
    "saddle": (-782, -112, -712, -62, 78, 175), "vale": (-1026, -186, -814, 26, 60, 135),
    "edge_s": (-884, -392, -690, -338, 58, 150), "edge_e": (-706, -596, -674, -380, 58, 150),
    "edge_n": (-862, -604, -690, -574, 58, 150), "edge_w": (-1204, -396, -1090, -350, 58, 150)}


class Before:
    """the blocks of a box before the first run of this step on this frame (kept in valley_<name>_before.npz; another ground.npz = a new scan)"""
    def __init__(self, name):
        self.b = b = BOXES[name]; f = os.path.join(OUT, "valley_%s_before.npz" % name)
        if not os.path.exists(f) or str(np.load(f)["key"]) != KEY:
            W = World(b[0], b[1], b[2], b[3], b[4], b[5]); pal = {}; A = np.zeros((b[5] - b[4] + 1, b[3] - b[1] + 1, b[2] - b[0] + 1), np.uint16)
            for y in range(A.shape[0]):
                for z in range(A.shape[1]):
                    for x in range(A.shape[2]): A[y, z, x] = pal.setdefault(W.get(x + b[0], y + b[4], z + b[1]) or AIR, len(pal))
            np.savez_compressed(f, a=A, p=np.array(list(pal)), key=np.array(KEY))
        d = np.load(f); self.a, self.p = d["a"], [str(s) for s in d["p"]]
    def get(self, x, y, z):
        b = self.b
        if not (b[0] <= x <= b[2] and b[1] <= z <= b[3] and b[4] <= y <= b[5]): return None
        return self.p[self.a[y - b[4], z - b[1], x - b[0]]]


D = np.load(os.path.join(OUT, "ground.npz")); GH, GW, GK = D["H"].astype(int), D["W"].astype(int), D["kind"].astype(int); X0, Z0 = int(D["x0"]), int(D["z0"])
KEY = hashlib.sha1(GH.tobytes() + GW.tobytes() + GK.tobytes()).hexdigest()
def gh(x, z): return int(GH[z - Z0, x - X0])
def gk(x, z): return int(GK[z - Z0, x - X0])
def wet(x, z): return GW[z - Z0, x - X0] > GH[z - Z0, x - X0]
R2M = json.load(open(os.path.join(OUT, "r2.json")))
PLOTS = {p["id"]: p for p in r2.read_plots()}


def noise(x, z, s, salt):
    """smooth value noise 0..1, cell s"""
    fx, fz = x / s, z / s; ix, iz = math.floor(fx), math.floor(fz); u, v = fx - ix, fz - iz; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    q = lambda i, j: hsh(ix + i, salt, iz + j, 42)
    return (q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v


# ======================================================================== palettes
WALL = Mix({"stone_bricks": 45, "mossy_stone_bricks": 25, "andesite": 20, "cracked_stone_bricks": 10}, salt=4201)
ROCK = Mix({"stone": 45, "andesite": 35, "cobblestone": 12, "gravel": 8}, salt=4202)
FACE = Mix({"stone": 48, "andesite": 40, "cobblestone": 12}, salt=4203)
SCREE = Mix({"cobblestone": 35, "gravel": 35, "stone": 20, "andesite": 10}, salt=4204)
BLADE = Mix({"polished_andesite": 60, "andesite": 40}, salt=4205)
WHITE = Mix({"calcite": 44, "polished_diorite": 27, "smooth_quartz": 17, "mossy_stone_bricks": 12}, salt=4206)
SHAFT = Mix({"calcite": 60, "polished_diorite": 30, "smooth_quartz": 10}, salt=4207)
BASE = Mix({"calcite": 30, "polished_diorite": 22, "smooth_quartz": 8, "mossy_stone_bricks": 25, "moss_block": 15}, salt=4208)
LAKE = Mix({"sand": 40, "gravel": 25, "clay": 20, "calcite": 15}, salt=4209)
PAVE = Mix({"polished_diorite": 40, "calcite": 30, "mossy_stone_bricks": 20, "smooth_quartz": 10}, salt=4210)
BRICKS_SLAB = "minecraft:stone_brick_slab[type=%s,waterlogged=false]"


def road_feet(S, x, z):
    """the feet level of a column of the road as the frame built it"""
    h = gh(x, z); s = S.get(x, h, z) or ""; return h + (0.5 if "type=bottom" in s else 1.0)


def floor_at(b, x, z, f, full=WALL, sl=BRICKS_SLAB % "bottom"):
    """a floor cell with its feet at f (halves), solid under it, free above"""
    y = math.floor(f)
    if f == y: b.set(x, y - 1, z, full); b.set(x, y - 2, z, full)
    else: b.set(x, y, z, sl); b.set(x, y - 1, z, full)
    return y if f == y else y + 1        # the first free block


# ======================================================================== the outpost
OX1, OZ1, OX2, OZ2 = -777, -92, -764, -69           # the plot of r2_plots.txt: rect -770 -80 14 24
TX1, TX2 = -773, -767; NZ, SZ = (-89, -83), (-77, -71)     # the towers 7 x 7 on both sides of the road
FL = 117                                                     # feet on the ground floors = the road at x -769 (their doors)
DECK = 127; TOP = 138                                      # feet on the arch; feet on the platform of the whole (southern) tower (HQ, the correction of T-042)


def outpost(b, S, meta):
    F = {x: road_feet(S, x, -81) for x in range(OX1, OX2 + 1)}
    # the corridor 5 wide between the towers: the road stays as it is, its missing side cells are paved at its level, everything over it is open
    for x in range(OX1, OX2 + 1):
        for z in range(-82, -77):
            if gk(x, z) == 2: y = math.ceil(road_feet(S, x, z))
            else:
                near = min((q for q in range(-83, -77) if gk(x, q) == 2), key=lambda q: abs(q - z)); y = floor_at(b, x, z, road_feet(S, x, near))
            for yy in range(y, max(gh(x, z), 125) + 3): b.set(x, yy, z, AIR)
    # the southern slope steps back next to the platform, so that no wall of rock stands over it
    for x in range(OX1, OX2 + 1):
        dx = max(TX1 - x, x - TX2, 0)
        for z in range(-77, OZ2 + 1):
            top = TOP - 1 + 2 * dx + (0 if z <= SZ[1] else 5 * (z - SZ[1]))
            if gh(x, z) > top:
                for yy in range(top + 1, gh(x, z) + 3): b.set(x, yy, z, AIR)
                b.set(x, top, z, FACE)
    # the rock on both sides of the corridor out of the towers: a retaining wall of the outpost's stone, 3 high
    for x in range(OX1, OX2 + 1):
        if TX1 <= x <= TX2: continue
        for z in (-83, -77):
            y0 = math.floor(F[x]) - 1
            for y in range(y0 + 5, min(gh(x, z), 132)):
                if any(w in (S.get(x, y, z) or "") for w in ("dirt", "grass_block")) and b.get(x, y, z) is None: b.set(x, y, z, FACE)
            for y in range(y0, y0 + 5):
                if y <= gh(x, z): b.set(x, y, z, WALL if y < y0 + 4 or hsh(x, y, z, 7) < 0.5 else FACE)
    def door(z):
        for y in (FL, FL + 1): b.set(-769, y, z, AIR)
        b.set(-769, FL + 2, z, stairs("stone_brick_stairs", "east", "top"))
    def shell(z1, z2, top):              # the rock inside the outline goes, walls up to top(x, z) (the first free level)
        for x in range(TX1, TX2 + 1):
            for z in range(z1, z2 + 1):
                for y in range(min(gh(x, z) - 1, FL - 2, 112), FL): b.set(x, y, z, WALL)
                for y in range(FL, max(gh(x, z), TOP + 3) + 3): b.set(x, y, z, AIR)
                if x in (TX1, TX2) or z in (z1, z2):
                    for y in range(FL, top(x, z)): b.set(x, y, z, WALL)
    # ---- the whole tower, south of the road: its platform stands over the slope (rock around it: 121..139)
    shell(*SZ, lambda x, z: TOP + 1 + (x + z + 1) % 2)      # a parapet with merlons; a gap at the platform cell (-772, -76): the view of the vale
    door(SZ[0])
    # nearly two turns of stairs round the 5 x 5 inside, 21 up, corners flat; a floor in the middle of the turn at the level of the arch
    side = [[(-768, -75, "south"), (-768, -74, "south"), (-768, -73, "south"), (-768, -72, None)], [(-769, -72, "west"), (-770, -72, "west"), (-771, -72, "west"), (-772, -72, None)],
            [(-772, -73, "north"), (-772, -74, "north"), (-772, -75, "north"), (-772, -76, None)], [(-771, -76, "east"), (-770, -76, "east"), (-769, -76, "east"), (-768, -76, None)]]
    f = FL; opp = {"north": "south", "south": "north", "west": "east", "east": "west"}
    for x, z, d in (side[0] + side[1] + side[2] + side[3] + side[0] + side[1] + side[2])[:-1]:
        if d: f += 1
        b.set(x, f - 1, z, stairs("stone_brick_stairs", d) if d else WALL)
        if f - 2 >= FL: b.set(x, f - 2, z, stairs("stone_brick_stairs", opp[d], "top") if d else WALL)
    if f != TOP: raise SystemExit("the stair of the outpost ends at %s, the platform is at %s" % (f, TOP))
    for x in range(-771, -768):
        for z in range(-75, -72): b.set(x, DECK - 1, z, WALL)
    for x in range(-772, -767):
        for z in range(-76, -71):
            if not (x == -772 and z >= -75): b.set(x, TOP - 1, z, WALL)               # the opening over the last flight
    for z in range(-75, -71): b.set(-771, TOP, z, "minecraft:stone_brick_wall")
    for x, y, z in ((-773, 131, -74), (-767, 124, -74), (-767, 135, -74), (-770, 132, -77)):       # slits, none of them at the feet of the stair
        b.set(x, y, z, AIR); b.set(x, y + 1, z, AIR)
    # ---- the ruin, north of the road: 135 at the road down to 131, the far side is buried: the scree runs on into the slope
    back = {x: gh(x, NZ[0] - 1) - 2 for x in range(TX1, TX2 + 1)}
    def scree(x, z): return DECK - 1 + max(0, round((back[x] - DECK + 1) * (-85 - z) / 4 + 1.2 * (noise(x, z, 2.5, 12) - 0.5)))      # its upper block
    shell(*NZ, lambda x, z: 1 + min(135, max(131, round(135.4 + (z + 83) * 0.6 - 2.2 * noise(x + z * 0.6, z - x * 0.4, 2.2, 11)))))
    door(NZ[1])
    for x in range(TX1, TX2 + 1):
        for z in range(NZ[0], NZ[1] + 1):
            wall = x in (TX1, TX2) or z in NZ
            if z == NZ[1] or z >= -85 and wall: continue
            t = scree(x, z)
            for y in range(DECK - 1, t + 1):
                if not wall or b.get(x, y, z) == AIR: b.set(x, y, z, SCREE if y > t - 2 else ROCK)
    for x in range(-772, -767):
        for z in range(-88, -83): b.set(x, DECK - 1, z, WALL)
    # the arch 5 x 7: its deck joins the stair of the whole tower (feet 127) and what is left of the upper floor of the ruin
    for x in range(-772, -767):
        for z in range(-82, -77):
            b.set(x, DECK - 1, z, WALL); b.set(x, DECK - 2, z, WALL)
        b.set(x, DECK - 3, -82, stairs("stone_brick_stairs", "north", "top")); b.set(x, DECK - 3, -78, stairs("stone_brick_stairs", "south", "top"))
    for z in range(-82, -77):
        for x in (-772, -768):
            if (z + x) % 2 == 0 or z in (-82, -78): b.set(x, DECK, z, WALL)
            elif hsh(x, 3, z) < 0.6: b.set(x, DECK, z, BRICKS_SLAB % "bottom")
    for y in (DECK, DECK + 1): b.set(-771, y, -77, AIR); b.set(-770, y, -83, AIR); b.set(-769, y, -83, AIR)
    b.set(-769, DECK + 2, -83, AIR)
    # ---- the ground floors: beds, empty stands, the barrel; rubble in the ruin
    b.set(-768, FL, -88, "minecraft:cobblestone"); b.set(-768, FL + 1, -88, slab("cobblestone_slab")); b.set(-769, FL, -88, "minecraft:mossy_cobblestone"); b.set(-768, FL, -87, "minecraft:cobblestone")
    for x, y, z in ((-771, FL, -84), (-771, FL, -85), (-772, FL, -84), (-772, FL, -85)): b.set(x, y, z, "minecraft:hay_block[axis=x]" if x == -772 else "minecraft:brown_carpet")
    for x, z in ((-770, -73), (-770, -74), (-771, -73), (-771, -74)): b.set(x, FL, z, "minecraft:gray_carpet" if x == -770 else "minecraft:white_carpet")
    b.set(-769, FL, -73, "minecraft:barrel[facing=up,open=false]{LootTable:\"last_ember:chests/r2/common\"}")
    b.set(-769, FL, -74, "minecraft:cobweb"); b.set(-772, FL + 1, -88, "minecraft:cobweb"); b.set(-769, 129, -85, "minecraft:cobweb") if b.get(-769, 129, -85) == AIR else None
    meta["outpost"] = {"box": [OX1, 110, OZ1, OX2, 144, OZ2], "points": [[-769.5, TOP, -73.5], [-770.5, DECK, -83.5], [-769.5, DECK, -79.5]],
                       "stands": [[-770.5, FL, -75.4, 20], [-768.5, FL, -85.5, 120]], "barrel": [-769, FL, -73], "top": [-769.5, TOP, -73.5], "door": [-768.5, FL, -77.5],
                       "ruin": [-770, FL, -86], "east": [-761.5, 116.0, -80.5], "feet": {str(k): v for k, v in F.items()}}


# ======================================================================== the rockfalls
STRETCH = [{"k": 1, "end": [-729, -93], "x": (-733, -718), "z": (-101, -88), "u": (-0.7071, -0.7071)}, {"k": 2, "end": [-752, -84], "x": (-753, -742), "z": (-87, -79), "u": (0.0, -1.0)}]      # end = the upper end on the middle line of the road
DIR4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); DIAG = ((1, 1), (1, -1), (-1, 1), (-1, -1))


def rockfall(b, S, st, meta):
    k, (x1, x2), (z1, z2), u = st["k"], st["x"], st["z"], st["u"]
    road = {(x, z): road_feet(S, x, z) for x in range(x1 - 8, x2 + 9) for z in range(z1 - 14, z2 + 9) if gk(x, z) == 2}
    cells = [c for c in road if x1 <= c[0] <= x2 and z1 <= c[1] <= z2]
    tr = next(t for t in R2M["trails"] if t["id"] == "12_13")["cells"]; arc = [0.0]                 # 8 along the road: the arc length of its middle line
    sm = [np.mean([tr[min(max(i + k, 0), len(tr) - 1)] for k in (-2, -1, 0, 1, 2)], 0) for i in range(len(tr))]
    for i in range(1, len(sm)): arc.append(arc[-1] + math.dist(sm[i], sm[i - 1]))
    end = arc[tr.index(st["end"])]; cells = [c for c in road if end - 8 <= arc[min(range(len(tr)), key=lambda i: math.dist(sm[i], c))] <= end]
    x1, x2, z1, z2 = min(c[0] for c in cells), max(c[0] for c in cells), min(c[1] for c in cells), max(c[1] for c in cells)
    cx, cz = sum(c[0] for c in cells) / len(cells), sum(c[1] for c in cells) / len(cells)
    def up(x, z): return min(math.hypot(x - a, z - c) for a, c in road) if (x - cx) * u[0] + (z - cz) * u[1] > 0 else -1
    # ---- two niches 2 x 2 in the wall on the slope side: from every cell of the stretch at most 5 steps to one of them
    def rects():
        for x in range(x1 - 1, x2 + 1):
            for z in range(z1 - 4, z2):
                r = [(x, z), (x + 1, z), (x, z + 1), (x + 1, z + 1)]
                if any(c in road or up(*c) < 0 for c in r): continue
                ent = [(road[(a + dx, c + dz)], (a, c), (a + dx, c + dz)) for a, c in r for dx, dz in DIR4 if (a + dx, c + dz) in road]
                if len(ent) < 2: continue
                for f in sorted({e[0] + q for e in ent for q in (-0.5, 0, 0.5)}):       # the floor level with the road, half a block at most
                    if all(abs(e[0] - f) <= 0.5 for e in ent): yield r, f, ent
    def dist(goal):
        d = {}; q = [(e[2], 1) for e in goal[2]]
        while q:
            c, n = q.pop(0)
            if c in d: continue
            d[c] = n
            for dx, dz in DIR4 + DIAG:
                m = (c[0] + dx, c[1] + dz)
                if m in road and m not in d and abs(road[m] - road[c]) <= (1 if dx and dz else 0.5) and (c[0] + dx, c[1]) in road and (c[0], c[1] + dz) in road: q.append((m, n + 1))
        return d
    cand = [(r, dist(r)) for r in rects()]; best = None
    for i in range(len(cand)):
        for j in range(i):
            if min(math.hypot(a[0] - c[0], a[1] - c[1]) for a in cand[i][0][0] for c in cand[j][0][0]) < 2: continue
            w = max(min(cand[i][1].get(c, 99), cand[j][1].get(c, 99)) for c in cells)
            t = (w, sum(min(cand[i][1].get(c, 99), cand[j][1].get(c, 99)) for c in cells))
            if best is None or t < best[0]: best = (t, cand[i][0], cand[j][0])
    if best is None or best[0][0] > 5:
        print(best[1][:2], best[2][:2], [(c, min(cand[i][1].get(c, 99) for i in range(len(cand)))) for c in cells], [c[0][0][0] for c in cand])
        raise SystemExit("rockfall %d: no two niches within 5 steps: %s, %d candidates" % (k, best and best[0], len(cand)))
    nich = best[1:]; incell = {c: n for n in nich for c in n[0]}
    # ---- the wall (4 over the road) and the slope filled up behind it, so that the boulders come over its edge
    T = {}
    for x in range(x1 - 14, x2 + 15):
        for z in range(z1 - 16, z2 + 6):
            if gk(x, z) == 2 or (x, z) in road or not (BOXES["saddle"][0] < x < BOXES["saddle"][2]): continue
            a = up(x, z)
            if a < 0 or a > 10: continue
            (rx, rz) = min(road, key=lambda c: (c[0] - x) ** 2 + (c[1] - z) ** 2); side = max(x1 - rx, rx - x2, 0) if u[0] == 0 else max(x1 - rx, rx - x2, 0)
            t = math.floor(road[(rx, rz)]) + 3 + int(a * 0.45) - int(1.1 * side) - int(2.6 * noise(x, z, 3.5, 60 + k) * min(1, max(0, a - 1.5) + side / 2))
            if side > 6 or t <= gh(x, z): continue
            T[(x, z)] = t
    surf = lambda x, z: T.get((x, z), gh(x, z))
    for (x, z), t in T.items():
        a = up(x, z)
        for y in range(gh(x, z) + 1, t + 1): b.set(x, y, z, WALL if a <= 1.5 and y < t else ((SCREE if noise(x, z, 4, 70) < 0.55 else (S.get(x, gh(x, z), z) or "minecraft:stone")) if y == t and a > 1.5 else ROCK))
        if a <= 1.5:
            for y in range(gh(x, z) - 1, gh(x, z) + 1): b.set(x, y, z, WALL)
        b.set(x, t + 1, z, AIR)
        if a <= 1.5: b.set(x, t, z, WALL if hsh(x, t, z, 3) < 0.7 else "minecraft:mossy_cobblestone")
    for (x, z) in [(x, z) for x in range(x1 - 1, x2 + 2) for z in range(z1 - 6, z2 + 1)]:      # natural rock that stands next to the road is faced too
        if (x, z) in road or (x, z) in T or not 0 <= up(x, z) <= 1.5: continue
        (rx, rz) = min(road, key=lambda c: (c[0] - x) ** 2 + (c[1] - z) ** 2)
        for y in range(math.floor(road[(rx, rz)]) - 1, min(gh(x, z), math.floor(road[(rx, rz)]) + 4) + 1): b.set(x, y, z, WALL)
    boxes = []
    for r, f, ent in nich:
        half = f != int(f); f = math.floor(f); xs = [c[0] for c in r]; zs = [c[1] for c in r]
        for x in range(min(xs) - 1, max(xs) + 2):
            for z in range(min(zs) - 1, max(zs) + 2):
                if (x, z) in road or gk(x, z) == 2: continue
                for y in range(f - 2, f + 6): b.set(x, y, z, WALL) if y >= f + 4 or (x, z) in r or up(x, z) > 0.9 else None
                T[(x, z)] = max(T.get((x, z), 0), gh(x, z), f + 5)
                for y in range(f + 6, f + 7):
                    if y > surf(x, z): b.set(x, y, z, AIR)
        for x, z in r:
            for y in range(f, f + 4): b.set(x, y, z, BRICKS_SLAB % "bottom" if half and y == f else (AIR if y < f + 3 + half else WALL))
        for y in range(f, f + 3):                       # the step to a road half a block higher stays open
            for e in ent: b.set(e[2][0], y + 1, e[2][1], AIR) if y + 1 >= math.ceil(road[e[2]]) else None
        boxes.append([min(xs), f, min(zs), max(xs), f + 2 + half, max(zs)])
    # ---- the hints on the road: rubble at its edges, never across it
    edge = [c for c in cells if sum((c[0] + dx, c[1] + dz) in road for dx, dz in DIR4) < 4]; ents = {e[2] for n in nich for e in n[2]}; n = 0
    for x, z in sorted(cells):
        f = road[(x, z)]
        if f == int(f) and hsh(x, 1, z, 50 + k) < 0.45: b.set(x, int(f) - 1, z, "minecraft:gravel" if hsh(x, 2, z) < 0.6 else "minecraft:cobblestone")
    low = [c for c in edge if (c[0] - cx) * u[0] + (c[1] - cz) * u[1] < 0 and c not in ents and road[c] == int(road[c])]
    for x, z in sorted(low, key=lambda c: hsh(c[0], 8, c[1], k)):
        nb = [(x + dx, z + dz) for dx, dz in DIR4 if (x + dx, z + dz) in road]
        if n < 3 and all(hsh(q[0], 8, q[1], k) >= 0 and b.get(q[0], int(road[(x, z)]), q[1]) in (None, AIR) for q in nb): b.set(x, int(road[(x, z)]), z, slab("cobblestone_slab" if n % 2 else "andesite_slab")); n += 1
    for i in range(26):
        a = i * 2.4; d = 2.2 + (i % 7); x, z = round(cx - u[0] * d + math.cos(a) * 4), round(cz - u[1] * d + math.sin(a) * 4)
        if (x, z) in road or gk(x, z) == 2 or up(x, z) >= 0: continue
        b.set(x, gh(x, z), z, SCREE)
        if i % 4 == 0: b.set(x, gh(x, z) + 1, z, slab("cobblestone_slab") if i % 8 else "minecraft:cobblestone")
    # ---- 15 boulders: down the slope along -u, over the road and down on the other side
    bould = []; along = (-u[1], u[0]); L = [(c[0] + 0.5 - cx) * along[0] + (c[1] + 0.5 - cz) * along[1] for c in cells]; lo, hi = min(L), max(L)
    def top(x, z): c = (math.floor(x), math.floor(z)); return road[c] if c in road else surf(*c) + 1
    hw = max(abs((c[0] + 0.5 - cx) * u[0] + (c[1] + 0.5 - cz) * u[1]) for c in cells)
    for w in range(3):
        for i in range(5):
            j = (0.17, 0.5, 0.83)[(w + k) % 3] + 0.2 * (hsh(i, w, k, 9) - 0.5); a = lo + (hi - lo) * (i + j) / 5; size = 0.8 + 0.6 * hsh(i, w, k, 10); r = size / 2
            sx, sz = cx + along[0] * a, cz + along[1] * a; pts = []; y = vy = 0; edge = None
            for t in range(25):                    # 7 ticks down the slope, 4 off the edge of the wall, 10 across the road (low hops: every cell of it), away
                d = float(np.interp(t, [0, 7, 11, 21, 24], [12.5, hw + 0.9, hw - 0.3, -hw, -hw - 3.2])); x, z = sx + u[0] * d, sz + u[1] * d
                g = max(top(x + ox, z + oz) for ox in (-0.25, 0.25) for oz in (-0.25, 0.25)) + r; rd = min(road, key=lambda c: (c[0] + 0.5 - x) ** 2 + (c[1] + 0.5 - z) ** 2)
                if t <= 7: y = edge = g
                elif t <= 11: y = edge + (road[rd] + r - edge) * ((t - 7) / 4) ** 2
                elif t <= 21: y = road[rd] + r + 0.3 * abs(math.sin((t - 11) * math.pi / 5)); vy = 0
                else: vy -= 0.35; y = max(y + vy, g)
                pts.append([round(x, 3), round(y, 3), round(z, 3)])
            ax = (-u[1], u[0]) if False else (-along[0], -along[1]) if (u[0] * along[1] - u[1] * along[0]) > 0 else along
            bould.append({"id": w * 5 + i, "wave": w, "size": round(size, 2), "block": ["stone", "andesite"][(i + w) % 2], "axis": [round(ax[0], 4), round(ax[1], 4)], "pts": pts})
    f0 = [road[c] for c in cells]
    P = lambda d, a: (cx + u[0] * d + along[0] * a, cz + u[1] * d + along[1] * a)
    sl = []; ln = []
    for a in (lo, lo / 2 + hi / 2, hi, lo * .7 + hi * .3):
        x, z = P(6, a); sl.append([round(x, 2), top(x, z) + 0.3, round(z, 2)])
    for i in range(5):
        x, z = P(2.6, lo + (hi - lo) * i / 4); ln.append([round(x, 2), top(x, z) + 0.4, round(z, 2)])
    runs = []
    for x in range(x1, x2 + 1):
        q = [c for c in cells if c[0] == x]
        if q: runs.append([x, math.floor(min(road[c] for c in q)), min(c[1] for c in q), x, math.floor(max(road[c] for c in q)) + 1, max(c[1] for c in q)])
    mid = min(cells, key=lambda c: (c[0] - cx) ** 2 + (c[1] - cz) ** 2)
    meta["rocks"].append({"k": k, "box": [x1, int(min(f0)), min(c[1] for c in cells), x2, int(max(f0)) + 2, max(c[1] for c in cells)], "boxes": runs, "niches": boxes, "steps": best[0][0], "centre": [mid[0] + 0.5, road[mid], mid[1] + 0.5],
                          "cells": [[c[0], c[1], road[c]] for c in sorted(cells)], "slope": sl, "length": ln, "boulders": bould})
    print("rockfall %d: %d cells, feet %.1f..%.1f, niches %s, at most %d steps to one; wall and fill %d columns" % (k, len(cells), min(f0), max(f0), boxes, best[0][0], len(T)))


# ======================================================================== the sword on the saddle
def sword(b, S, meta):
    cx, cz = -760, -95; g = min(gh(x, z) for x in (cx, cx + 1) for z in range(cz - 1, cz + 2)); y0 = g + 1; top = y0 + 15
    drip = lambda y, z: hsh(3, y // 3, z, 77) < 0.22
    for y in range(g - 2, y0 + 10):                                   # the blade 3 wide (north - south), a block thick: its flat to the valley
        lean = 0
        for z in range(cz - 1, cz + 2): b.set(cx, y, z + lean, "minecraft:brown_terracotta" if y >= y0 + 5 and drip(y, z) else BLADE)
    for z in range(cz - 4, cz + 5): b.set(cx, y0 + 10, z, "minecraft:polished_tuff")
    for z in (cz - 4, cz + 4): b.set(cx, y0 + 9, z, stairs("polished_tuff_stairs", "south" if z < cz else "north", "top"))
    for dx, d in ((-1, "east"), (1, "west")):
        for z in range(cz - 1, cz + 2): b.set(cx + dx, y0 + 10, z, stairs("polished_tuff_stairs", d, "top" if z != cz else "bottom"))
    for y in range(y0 + 11, y0 + 14): b.set(cx, y, cz, "minecraft:stripped_dark_oak_log[axis=y]")
    b.set(cx, y0 + 14, cz, "minecraft:polished_tuff"); b.set(cx, top, cz, slab("polished_tuff_slab"))
    for i in range(10):                                               # the rock it broke when it went in
        a = i * 0.63; x, z = cx + round(2.1 * math.cos(a)), cz + round(2.6 * math.sin(a))
        if x != cx or abs(z - cz) > 1: b.set(x, gh(x, z), z, SCREE)
    note = (-759, -83); ny = gh(*note) + 1
    sw = {"note": {"x": note[0] + 0.5, "y": ny, "z": note[1] + 0.5, "yaw": 20, "stand": [-759, road_feet(S, -759, -81), -81]}, "echo": {"x": -760, "y": gh(-760, -83) + 1, "z": -83},
          "ghosts": [[-761.7, gh(-762, -87) + 1, -86.5], [-760.2, gh(-761, -88) + 1, -87.4], [-758.6, gh(-759, -87) + 1, -86.6]]}
    json.dump({"swords": {"6": sw}}, open(os.path.join(ROOT, "tools/build/valley_swords.json"), "w"), indent=1)
    meta["sword"] = {"x": cx, "z": cz, "y": [y0, top], "note": sw["note"]}


# ======================================================================== the vale
CX, CZ, CR = -920, -80, 104; RX, RZ = -915, -59; RF = 81          # the rotunda: its centre, feet on its floor (= the pad of bonfire 13)
OUT_PLOTS = ["poison_door", "black_door", "chalice", "thorns", "grotto_ice", "tunnel_door", "climb_in"]


def forbidden():
    """columns nobody touches here: trails, slopes, pads, the other places of the vale, the doors, the urn"""
    xs, zs = np.meshgrid(np.arange(-1026, -813), np.arange(-186, 27)); K = GK[-186 - Z0:27 - Z0, -1026 - X0:-813 - X0]; m = K > 0
    for i in OUT_PLOTS: m |= r2.plot_dist(PLOTS[i], xs, zs) <= max(PLOTS[i]["m"], 2)
    for (x, z, r) in ((-915, -40, 6), (R2M["urn"][0], R2M["urn"][2], 6), (R2M["door"][0], R2M["door"][2], 7)): m |= np.hypot(xs - x, zs - z) <= r
    return {(int(x), int(z)) for x, z in zip(xs[m], zs[m])}, {(int(x), int(z)) for x, z in zip(xs[K > 0], zs[K > 0])}


def vale(b, V, meta):
    ban, road = forbidden(); near = np.array(sorted(road)); FL_ = ["azure_bluet", "oxeye_daisy", "lily_of_the_valley", "allium"]
    def clear(x, z, d): return ((near - [x, z]) ** 2).sum(1).min() >= d * d
    # ---- the meadow: patches on the top block, flowers in patches
    mead = {}
    for z in range(-185, 26):
        for x in range(-1025, -814):
            if (x - CX) ** 2 + (z - CZ) ** 2 > CR ** 2 or (x, z) in ban or wet(x, z) or gh(x, z) > 100: continue
            y = gh(x, z); t = (V.get(x, y, z) or "").split("[")[0][10:]
            if t not in ("grass_block", "moss_block", "podzol", "coarse_dirt", "dirt") or (V.get(x, y + 1, z) or AIR) != AIR: continue
            mead[(x, z)] = y
    n1 = {c: noise(c[0], c[1], 9, 21) + 0.35 * noise(c[0], c[1], 3, 22) for c in mead}; srt = sorted(n1.values()); q = lambda p: srt[int(p * (len(srt) - 1))]
    lo, l2, hi = q(0.10), q(0.20), q(0.90); cnt = {}
    for (x, z), y in mead.items():
        v = n1[(x, z)]; t = "coarse_dirt" if v < lo else ("rooted_dirt" if v < l2 else ("moss_block" if v > hi else "grass_block[snowy=false]"))
        b.set(x, y, z, t); cnt[t.split("[")[0]] = cnt.get(t.split("[")[0], 0) + 1
        r = hsh(x, 9, z, 23); fl = noise(x, z, 13, 24); g = (abs(gh(x + 1, z) - y) + abs(gh(x, z + 1) - y)) < 4
        if not g or t in ("coarse_dirt", "rooted_dirt") and r > 0.1: b.set(x, y + 1, z, AIR); continue
        if fl > 0.66 and r < 0.30: b.set(x, y + 1, z, FL_[int(noise(x + 500, z, 17, 25) * 3.99)])
        elif r < 0.17: b.set(x, y + 1, z, "short_grass")
        else: b.set(x, y + 1, z, AIR)
    # ---- the lake: its floor, the shallows under the southern shore, water plants
    lake = [(x, z) for z in range(-145, -55) for x in range(-960, -870) if wet(x, z) and math.hypot(x + 915, z + 100) < 42]
    wl = int(GW[-100 - Z0, -915 - X0]); land = [c for c in mead if math.hypot(c[0] + 915, c[1] + 100) < 46]; LA = np.array(land); fl = {}
    for x, z in lake:
        d = math.sqrt(((LA - [x, z]) ** 2).sum(1).min()); y = gh(x, z)
        if z > -78 and d < 13: y = max(y, wl - 1 - int(max(0, d - 3) / 3))
        for yy in range(gh(x, z), y + 1): b.set(x, yy, z, LAKE)
        fl[(x, z)] = y; r = hsh(x, 4, z, 31); p = noise(x, z, 6, 32)
        for yy in range(gh(x, z) + 1, wl + 1): b.set(x, yy, z, WATER) if yy > y else None
        if y < wl and r < (0.35 if p > 0.55 else 0.05): b.set(x, y + 1, z, "seagrass")
        if d <= 6 and p > 0.6 and hsh(x, 5, z, 33) < 0.22: b.set(x, wl + 1, z, "lily_pad")
    # ---- 15 trees, each alone, none in the view from the saddle to the lake and the rotunda
    trees = []
    for x, z in sorted(mead, key=lambda c: hsh(c[0], 6, c[1], 41)):
        if len(trees) == 15: break
        y = mead[(x, z)]
        if y > 90 or not clear(x, z, 6) or (x > -884 and -150 < z < -30) or math.hypot(x + 915, z + 100) < 45 or math.hypot(x - RX, z - RZ) < 20: continue
        if any(math.hypot(x - a, z - c) < 19 for a, c, _ in trees) or max(abs(gh(x + i, z + j) - y) for i in (-2, 0, 2) for j in (-2, 0, 2)) > 2 or any((x + i, z + j) in ban for i in (-3, 0, 3) for j in (-3, 0, 3)): continue
        kind = "birch" if len(trees) % 2 == 0 else "azalea"; trees.append((x, z, kind)); b.set(x, y, z, "dirt" if kind == "birch" else "rooted_dirt")
        H = (6 if kind == "birch" else 4) + int(2 * hsh(x, 7, z, 42))
        for yy in range(y + 1, y + H + 1): b.set(x, yy, z, log("birch_log" if kind == "birch" else "oak_log"))
        for dy, r in ((-2, 2), (-1, 2), (0, 1), (1, 1)) if kind == "birch" else ((-2, 2), (-1, 3), (0, 2), (1, 1)):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if dx * dx + dz * dz > r * r + (0.5 if dy < 1 else 0) or (dx, dz) == (0, 0) and dy <= 0 or (r > 1 and dx * dx + dz * dz >= r * r and hsh(x + dx, y + dy, z + dz, 43) < 0.35): continue
                    lf = "birch_leaves" if kind == "birch" else ("flowering_azalea_leaves" if hsh(x + dx, dy, z + dz, 44) < 0.35 else "azalea_leaves")
                    b.set(x + dx, y + H + dy, z + dz, "minecraft:%s[distance=1,persistent=true,waterlogged=false]" % lf)
    # ---- two brooks from the foot of the inner wall: a trench of 5 cells down the slope, a source at its head, mud at its end
    brooks = []
    def brook_at(x0, z0, d):                    # (x0, z0) = the last column of the wall; a spring 3 over the meadow, 5 cells of a trench
        s = (d[1], d[0]); W0 = (x0, z0); c = [(x0 + d[0] * i, z0 + d[1] * i) for i in range(1, 7)]
        if any(q in ban or wet(*q) for q in c + [W0]) or not all(clear(q[0], q[1], 7) for q in c): return
        g = [gh(*q) for q in c]; y = g[0] + 3
        if g[0] > 95 or any(g[i + 1] > g[i] or g[i] - g[i + 1] > 1 for i in range(5)): return
        if any(gh(c[i][0] + e * s[0], c[i][1] + e * s[1]) < g[i] - 1 for i in range(5) for e in (-1, 1)): return
        if min(gh(x0, z0) - 1, gh(x0 - d[0], z0 - d[1]), gh(x0 + s[0], z0 + s[1]), gh(x0 - s[0], z0 - s[1])) < y: return
        return W0, y, c, g
    ring = [(x, z) for z in range(-185, 26) for x in range(-1025, -814) if 70 <= math.hypot(x - CX, z - CZ) <= 112]
    for x, z in sorted(ring, key=lambda c: hsh(c[0], 11, c[1], 62)):
        w = next(filter(None, (brook_at(x, z, d) for d in DIR4 if d[0] * (CX - x) + d[1] * (CZ - z) > 0)), None)
        if not w or any(math.hypot(x - o[0][0], z - o[0][1]) < 60 for o in brooks): continue
        brooks.append(w)
        if len(brooks) == 2: break
    if len(brooks) < 2: raise SystemExit("brooks: %d places found %s" % (len(brooks), brooks))
    meta["brooks"] = []
    for (wx, wz), sy, c, g in brooks:
        b.set(wx, sy, wz, WATER)
        for y in range(g[0], sy + 1): b.set(c[0][0], y, c[0][1], AIR)
        for dy in (sy - 1, sy + 1): b.set(wx, dy, wz, "minecraft:mossy_cobblestone")
        for i in range(5):
            x, z = c[i]
            for y in range(g[i], g[max(i - 1, 0)] + 2): b.set(x, y, z, AIR)
            b.set(x, g[i] - 1, z, "stone" if i < 2 else "gravel")
            for q in ((x + dx, z + dz) for dx, dz in DIR4):              # a low bank gets a stone
                if q not in c and q != (wx, wz) and gh(*q) < g[i]: b.set(q[0], g[i], q[1], "mossy_cobblestone" if hsh(q[0], 2, q[1]) < 0.5 else "moss_block")
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            x, z = c[5][0] + dx, c[5][1] + dz
            if (x, z) not in c[:5] and (x, z) not in ban: b.set(x, gh(x, z), z, "mud"); b.set(x, gh(x, z) + 1, z, AIR)
        if g[5] < g[4]: b.set(c[5][0], g[4], c[5][1], "mud")
        meta["brooks"].append({"source": [wx, sy, wz], "probe": [c[2][0], g[2], c[2][1]], "cells": [[c[i][0], g[i], c[i][1]] for i in range(5)]})
    # ---- the sheep: on the meadow by the eastern shore
    sc = min((c for c in mead if mead[c] <= 82 and clear(c[0], c[1], 9) and 45 < math.hypot(c[0] + 915, c[1] + 100) < 60), key=lambda c: math.hypot(c[0] + 866, c[1] + 112)); sp = []
    for c in sorted((c for c in mead if math.hypot(c[0] - sc[0], c[1] - sc[1]) < 9), key=lambda c: hsh(c[0], 3, c[1], 61)):
        if all(math.hypot(c[0] - a[0], c[1] - a[2]) > 2.5 for a in sp): sp.append([c[0] + 0.5, mead[c] + 1, c[1] + 0.5])
    meta["sheep"] = {"centre": [sc[0], mead[sc] + 1, sc[1]], "spots": sp[:10]}
    meta["lake"] = {"cx": -915, "cz": -100, "r": 40, "w": wl}; meta["trees"] = trees
    print("vale: %d columns of meadow %s; lake %d columns, water %d; %d trees; brooks at %s; sheep %s" % (len(mead), {k: round(100 * v / len(mead)) for k, v in cnt.items()}, len(lake), wl, len(trees), [q[0] for q in brooks], sc))
    return ban, road, fl, wl


# ======================================================================== the sanctuary
def sanctuary(b, meta, road, fl, wl):
    alive, faded = {}, {}
    def both(x, y, z, a, f): alive[(x, y, z)] = a; faded[(x, y, z)] = f
    floor = lambda x, z: min(gh(x, z), fl.get((x, z), 999))
    def base(x, z, top, m=BASE):
        if gk(x, z) > 1: raise SystemExit("the sanctuary meets a trail or a pad at %d %d" % (x, z))
        for y in range(floor(x, z), top + 1): b.set(x, y, z, m)
        for y in range(top + 1, top + 4): b.set(x, y, z, AIR)
    # ---- the floor on its foundation, the way from the pad of bonfire 13
    disc = [(x, z) for x in range(RX - 8, RX + 9) for z in range(RZ - 8, RZ + 9) if math.hypot(x - RX, z - RZ) <= 7.7]
    for x, z in disc: base(x, z, RF - 2); b.set(x, RF - 1, z, PAVE if math.hypot(x - RX, z - RZ) < 6.4 else WHITE)
    for z in range(RZ + 7, -45):
        for x in range(RX - 2, RX + 3):
            if (x, z) in disc or gk(x, z) > 1: continue
            if abs(x - RX) == 2: base(x, z, max(gh(x, z), RF - 2), Mix({"moss_block": 40, "rooted_dirt": 30, "mossy_stone_bricks": 30}, salt=5)); continue
            base(x, z, RF - 2); b.set(x, RF - 1, z, Mix({"polished_diorite": 30, "calcite": 25, "mossy_stone_bricks": 25, "moss_block": 20}, salt=6))
    # ---- ten columns; the three in the north are broken; the entablature and the dome over the southern two thirds
    gone = lambda x, y, z: (z - RZ) < -1.6 + 3.4 * (noise(x * 1.0, y * 1.3 + 40, 3.1, 51) - 0.5) + 0.35 * (y - 91)
    cols = [(18 + 36 * i, round(RX + 6.6 * math.sin(math.radians(18 + 36 * i))), round(RZ + 6.6 * math.cos(math.radians(18 + 36 * i)))) for i in range(10)]
    lamps = []
    for i, (a, x, z) in enumerate(cols):
        broken = z - RZ < -3; top = 90 if not broken else 82 + [5, 2, 7, 3][i % 4]
        for y in range(RF, top + 1): b.set(x, y, z, SHAFT)
        for dx, dz, d in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
            if (x + dx, z + dz) in disc and not (abs(x + dx - RX) < 2 and z + dz < RZ - 4): b.set(x + dx, RF, z + dz, stairs("polished_diorite_stairs" if (i + dx) % 2 else "diorite_stairs", d))
            if not broken: b.set(x + dx, 90, z + dz, stairs("smooth_quartz_stairs", d, "top"))
        # a lamp in the niche of the column: on its inner side, on a corbel
        ix, iz = (int(math.copysign(1, RX - x)), 0) if abs(x - RX) >= abs(z - RZ) else (0, int(math.copysign(1, RZ - z)))
        if not broken or i in (3, 6):
            if top >= 84: b.set(x + ix, 83, z + iz, stairs("polished_diorite_stairs", {(1, 0): "west", (-1, 0): "east", (0, 1): "north", (0, -1): "south"}[(ix, iz)], "top")); lamps.append((x + ix, 84, z + iz))
    for l in lamps: both(*l, lantern(), "minecraft:cobweb" if hsh(*l) < 0.4 else AIR)
    for x, z in [(x, z) for x in range(RX - 9, RX + 10) for z in range(RZ - 9, RZ + 10)]:
        d = math.hypot(x - RX, z - RZ)
        for y in range(91, 100):
            if y <= 92: shell = 5.6 <= d <= (7.9 if y == 92 else 7.6)
            else: r = 7.6 * math.sqrt(max(0, 1 - ((y - 92.3) / 6.9) ** 2)); shell = d <= r and (d > r - 1.35 or y >= 98)
            if not shell or y > 98 or gone(x, y, z): continue
            if y > 92 and d > r - 0.75 and d > 1.5:
                f = ("west" if x > RX else "east") if abs(x - RX) >= abs(z - RZ) else ("north" if z > RZ else "south")
                b.set(x, y, z, stairs("smooth_quartz_stairs", f) if hsh(x, y, z, 52) < 0.72 else WHITE)
            else: b.set(x, y, z, WHITE)
    for (x, y, z), s in list(b.v.items()):          # moss on the dome's ledges
        if 92 <= y <= 98 and math.hypot(x - RX, z - RZ) < 9 and "stairs" not in s and s != AIR and b.get(x, y + 1, z) is None and hsh(x, y, z, 53) < 0.3: b.set(x, y + 1, z, "moss_carpet")
    # what fell from the north side lies in the water
    for i, (x, z) in enumerate(((-921, -68), (-920, -68), (-910, -69), (-909, -68), (-907, -66), (-923, -65))):
        y = floor(x, z)
        for yy in range(y + 1, max(y + 2, wl + (i % 3))): b.set(x, yy, z, WHITE)
    # ---- the font: a raised bowl 5 x 5, water 3 x 3 on sea lanterns; its overflow runs north in a channel and drops into the lake
    for x in range(RX - 2, RX + 3):
        for z in range(RZ - 2, RZ + 3):
            e = max(abs(x - RX), abs(z - RZ)); b.set(x, RF - 1, z, "sea_lantern" if e < 2 else "polished_diorite"); b.set(x, RF - 2, z, "polished_diorite")
            if e < 2: b.set(x, RF, z, WATER)
            elif abs(x - RX) == 2 and abs(z - RZ) == 2: b.set(x, RF, z, slab("polished_diorite_slab"))
            else: b.set(x, RF, z, "polished_diorite")
    b.set(RX, RF, RZ - 2, AIR)
    for z in range(RZ - 6, RZ - 2): b.set(RX, RF - 1, z, AIR); b.set(RX, RF - 2, z, "polished_diorite")
    for y in range(wl + 1, RF - 1): b.set(RX, y, RZ - 6, AIR)
    for y in range(floor(RX, RZ - 6) + 1, wl + 1): b.set(RX, y, RZ - 6, WATER)
    meta["brooks"].append({"source": [RX, RF, RZ - 1], "probe": [RX, RF - 1, RZ - 5], "cells": [[RX, RF - 1, z] for z in range(RZ - 5, RZ - 2)]})
    # ---- the colonnade down to the pier: half steps, two rows of columns, some standing, some lying
    pr = {}
    for i, z in enumerate(range(RZ - 8, RZ - 22, -1)):
        f = max(RF - 0.5 * (i + 1), wl + 1)
        for x in range(RX - 1, RX + 2):
            if (x, z) in disc: continue
            pr[(x, z)] = f; y = math.floor(f)
            deep = floor(x, z)
            if f == y: b.set(x, y - 1, z, slab("smooth_stone_slab", "double") if f > wl + 1 else "minecraft:smooth_stone_slab[type=top,waterlogged=true]")
            else: b.set(x, y, z, slab("smooth_stone_slab")); b.set(x, y - 1, z, "calcite")
            if z > -76 or (z % 4 == 0 and x != RX):
                for yy in range(deep + 1, min(y - 1, wl + 4)):
                    if yy < y - (1 if f == y else 1): b.set(x, yy, z, BASE)
            for yy in range(math.ceil(f), math.ceil(f) + 4): b.set(x, yy, z, AIR)
    for x in (RX - 1, RX, RX + 1):
        z = RZ - 8
        if (x, z) not in pr and (x, z) not in disc: raise SystemExit("gap at %d %d" % (x, z))
    end = RZ - 21
    for x in range(RX - 4, RX + 5):                     # the head of the pier
        for z in range(end - 2, end + 2):
            if (x, z) in pr and z > end: continue
            b.set(x, wl, z, "minecraft:smooth_stone_slab[type=top,waterlogged=true]"); pr[(x, z)] = wl + 1
            if x in (RX - 4, RX + 4) and z in (end - 2, end + 1):
                for yy in range(floor(x, z) + 1, wl + 1): b.set(x, yy, z, "calcite")
                b.set(x, wl + 1, z, "diorite_wall")
    for i, z in enumerate((RZ - 9, RZ - 12, RZ - 15, RZ - 18)):
        for j, x in enumerate((RX - 4, RX + 4)):
            y = floor(x, z); up = [[86, 79, 84, 77], [84, 86, 76, 81]][j][i]
            for yy in range(y + 1, up + 1): b.set(x, yy, z, SHAFT if yy > wl else BASE)
            if up >= 84: b.set(x, up + 1, z, slab("smooth_quartz_slab"))
            if up <= 77:                                   # this one lies: its drums on the lake floor beside it
                s = -1 if j == 0 else 1
                for q in range(1, 6): b.set(x + s * q, floor(x + s * q, z) + 1, z, "quartz_pillar[axis=x]" if q % 3 == 0 else "calcite")
    # ---- the stone boat at the pier
    bx, bz = RX + 7, end - 1
    for z in range(bz - 2, bz + 3):
        for x in range(bx - 1, bx + 2):
            if abs(z - bz) == 2 and x != bx: continue
            for yy in range(floor(x, z) + 1, wl): b.set(x, yy, z, WATER)
            if x == bx: b.set(x, wl, z, "polished_andesite"); b.set(x, wl + 1, z, stairs("polished_andesite_stairs", "north" if z < bz else "south", "bottom") if abs(z - bz) == 2 else AIR)
            else: b.set(x, wl, z, "minecraft:polished_andesite_stairs[facing=%s,half=top,shape=straight,waterlogged=true]" % ("east" if x < bx else "west")); b.set(x, wl + 1, z, slab("polished_andesite_slab"))
    b.set(bx, wl + 1, bz, slab("polished_andesite_slab"))
    # ---- the bench of the Keeper (east, between two columns, facing the font), his bed under the whole part of the dome (west)
    kx = RX + 5
    for z in (RZ, RZ + 1, RZ + 2): b.set(kx, RF, z, stairs("smooth_quartz_stairs", "east"))
    bdx, bdz = RX - 5, RZ + 1
    for z in range(bdz, bdz + 3): b.set(bdx, RF, z, "hay_block[axis=z]" if z == bdz + 2 else "light_gray_wool"); b.set(bdx, RF + 1, z, "light_blue_carpet" if z < bdz + 2 else "white_carpet")
    b.set(RX - 4, RF, RZ + 4, "moss_carpet"); b.set(bdx + 1, RF, bdz + 3, "decorated_pot") if (bdx + 1, bdz + 3) in disc else None
    herbs = [(RX - 5, 90, RZ + 3), (RX - 4, 90, RZ + 4)]
    for x, y, z in herbs:
        if b.get(x, y + 1, z) not in (None, AIR) and b.get(x, y, z) in (None, AIR): b.set(x, y, z, "hanging_roots")
    # ---- what the fade changes besides the lamps: cobwebs under the dome, the grass by the columns
    for i, (a, x, z) in enumerate(cols):
        ox, oz = x + (1 if x > RX else -1), z + (1 if z > RZ else -1)
        if (ox, oz) in disc or wet(ox, oz) or gk(ox, oz) > 0 or (ox, oz) in pr: continue
        y = gh(ox, oz); b.set(ox, y, oz, "grass_block[snowy=false]"); both(ox, y + 1, oz, "minecraft:fern" if i % 2 else "minecraft:short_grass", "minecraft:short_dry_grass")
    for x, y, z in ((RX - 5, 89, RZ + 2), (RX + 4, 89, RZ + 4), (RX + 5, 88, RZ - 1), (RX - 3, 89, RZ + 5), (RX + 2, 90, RZ + 5)):
        if b.get(x, y, z) in (None, AIR): both(x, y, z, AIR, "minecraft:cobweb")
    for p, s in alive.items(): b.set(*p, s)
    pz = lamps[0]; lit = [l for l in lamps]
    meta["rotunda"] = {"origin": [min(p[i] for p in alive) for i in range(3)], "probe": list(pz), "alive": "minecraft:lantern", "faded": faded[pz].split("[")[0], "lamps": [list(l) for l in lit]}
    faded[pz] = "minecraft:cobweb"; meta["rotunda"]["faded"] = "minecraft:cobweb"
    os.makedirs(os.path.join(DP, "structure/valley"), exist_ok=True)
    for nm, c in (("alive", alive), ("faded", faded)):
        T = B(nm); T.v = dict(c); f = os.path.join(OUT, "rotunda_%s.txt" % nm); T.write_placements(f); o = meta["rotunda"]["origin"]
        r = subprocess.run([os.path.join(ROOT, "tools/blockwriter.sh"), "nbt", f, *map(str, o), os.path.join(DP, "structure/valley/rotunda_%s.nbt" % nm)], capture_output=True, text=True)
        if r.returncode or "nbt:" not in r.stdout: raise SystemExit(r.stdout + r.stderr)
    f = {"x": RX + 0.5, "y": RF, "z": RZ + 0.5}
    meta.update(font=f, sign={"x": RX + 0.5, "y": RF + 0.3, "z": RZ + 3.03, "yaw": 0, "scale": 0.42}, keeper={"x": kx + 0.5, "y": RF, "z": RZ + 1.5, "yaw": 90.0},
                sanctuary={"cx": RX, "cz": RZ, "r": 24, "y1": 60, "y2": 110}, stand=[[RX + 0.5, RF, RZ + 3.6], [RX - 2.6, RF, RZ + 0.5]], out=[RX + 0.5, RF, -47.5],
                deco=[["bowl", bdx + 1.5, RF, bdz + 0.5], ["stick", kx + 0.6, RF + 0.1, RZ - 0.4]], pond=[RX + 0.5, RF - 0.95, RZ - 3.5], pier=[RX + 0.5, wl + 1, end - 0.5])
    print("sanctuary: %d lamps, %d cells differ after the fade, pier to z %d" % (len(lamps), len(alive), end - 2))


# ======================================================================== the edges of the forest
EDGES = [("edge_s", "s", -385, (-876, -698), 40), ("edge_e", "e", -698, (-586, -385), 20), ("edge_n", "n", -585, (-846, -698), 12), ("edge_w", "s", -386, (-1196, -1100), 30)]


def spruce(b, x, y, z, H):
    for yy in range(y + 1, y + H + 1): b.set(x, yy, z, "minecraft:spruce_log[axis=y]")
    leaf = "minecraft:spruce_leaves[distance=1,persistent=true,waterlogged=false]"; r = 0; mx = 1
    b.set(x, y + H + 1, z, leaf); yy = y + H; R = 1; step = 0
    while yy > y + max(1, H // 4):
        rr = min(R, 2 if H < 9 else 3)
        for dx in range(-rr, rr + 1):
            for dz in range(-rr, rr + 1):
                if (dx or dz) and not (abs(dx) == rr and abs(dz) == rr and rr > 0) and b.get(x + dx, yy, z + dz) in (None, AIR): b.set(x + dx, yy, z + dz, leaf)
        step += 1; R = 1 + (step % 2) * (1 + step // 4) if step % 2 else max(0, step // 5); yy -= 1


def edges(b, meta):
    meta["edges"] = {}
    for box, d, line, (a1, a2), depth in EDGES:
        E = Before(box); bx = BOXES[box]; got = []; cand = []
        for a in range(a1, a2 + 1):
            for s in range(1, depth + 1):
                x, z = (a, line + s) if d == "s" else ((line + s, a) if d == "e" else (a, line - s)); cand.append((hsh(x, 1, z, 71), s, a, x, z))
        old = {(x, z) for x in range(bx[0], bx[2] + 1) for z in range(bx[1], bx[3] + 1) for dy in (2, 3) if "_log" in (E.get(x, gh(x, z) + dy, z) or "")}
        for _, s, a, x, z in sorted(cand):
            reach = depth * (0.28 + 0.72 * noise(a, 0, 15, 72)); p = 1 - s / reach
            if p <= 0 or hsh(x, 2, z, 73) > p ** 0.7 or noise(x, z, 7, 74) < 0.28 + 0.25 * s / depth: continue
            y = gh(x, z); gap = 3.0 + 4.0 * s / depth
            if y + 14 > 130 or wet(x, z) or not (bx[0] + 4 <= x <= bx[2] - 4 and bx[1] + 4 <= z <= bx[3] - 4): continue
            if (E.get(x, y, z) or "").split("[")[0][10:] not in ("grass_block", "dirt", "podzol", "coarse_dirt", "moss_block", "stone", "andesite", "gravel"): continue
            if (GK[z - 5 - Z0:z + 6 - Z0, x - 5 - X0:x + 6 - X0] >= 2).any() or any(r2.plot_dist(q, np.array([x]), np.array([z]))[0] <= max(q["m"], 4) for q in PLOTS.values() if not q["under"]): continue
            if any(abs(x - q[0]) < 12 and abs(z - q[1]) < 12 and math.hypot(x - q[0], z - q[1]) < gap for q in got) or any((x + i, z + j) in old for i in range(-2, 3) for j in range(-2, 3)): continue
            H = 6 + int(6 * hsh(x, 3, z, 75) * (1 - 0.35 * s / depth))
            if any((E.get(x + i, y + dy, z + j) or AIR).split("[")[0] not in (AIR, "minecraft:short_grass", "minecraft:fern", "minecraft:snow", "minecraft:spruce_leaves", "minecraft:tall_grass", "minecraft:large_fern") for i in (-1, 0, 1) for j in (-1, 0, 1) for dy in (2, 4)): continue
            got.append((x, z)); spruce(b, x, y, z, H)
        for x, z in got:
            for i in range(5):
                dx, dz = round(6 * hsh(x, i, z, 76) - 3), round(6 * hsh(x, i, z, 77) - 3); q = (x + dx, z + dz)
                if gk(*q) < 2 and not wet(*q) and "grass_block" in (E.get(q[0], gh(*q), q[1]) or "") and (E.get(q[0], gh(*q) + 1, q[1]) or AIR) == AIR and b.get(q[0], gh(*q) + 1, q[1]) is None: b.set(q[0], gh(*q) + 1, q[1], "fern" if i % 2 else "short_grass")
        meta["edges"][box] = got; print("%s: %d spruces inside the line" % (box, len(got)))


# ======================================================================== all of it
def build():
    b = B("valley"); meta = {"rocks": []}; S = Before("saddle"); V = Before("vale")
    outpost(b, S, meta); [rockfall(b, S, st, meta) for st in STRETCH]; sword(b, S, meta)
    ban, road, fl, wl = vale(b, V, meta); sanctuary(b, meta, road, fl, wl)
    edges(b, meta); connect.connect(b)
    sh = min(((x, z) for x in range(-905, -890) for z in range(-75, -55) if wet(x, z) and not wet(x, z + 1) and gk(x, z + 1) < 2), key=lambda c: abs(c[0] + 897))
    s1 = (sh[0], sh[1] + 1); meta["shore"] = {"stand": [s1[0] + 0.5, gh(*s1) + 1, s1[1] + 0.5], "water": [sh[0] + 0.5, wl + 0.85, sh[1] - 0.2]}
    bt = min((c for c in fl if fl[c] == wl - 1 and fl.get((c[0] + 2, c[1])) == wl - 1 and c[1] > -80 and c[0] > -905), key=lambda c: c[0]); meta["bathe"] = [bt[0] + 0.5, wl, bt[1] + 0.5]
    return b, meta


def main():
    b, meta = build(); b.write_placements(os.path.join(OUT, "valley.txt")); json.dump(meta, open(os.path.join(OUT, "valley.json"), "w", encoding="utf-8"), ensure_ascii=False)
    import valley_dp, landmarks_dp
    valley_dp.run(meta); landmarks_dp.run(json.load(open(os.path.join(ROOT, "server/build/r1/landmarks.json"))))
    print("valley: %d blocks" % len(b.v))


if __name__ == "__main__":
    main()
