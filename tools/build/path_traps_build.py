"""T-039: the blocks of the traps and lairs on the main path of R1 (python3 tools/build/r1_path_traps.py, from
tools/build/path_traps_step.sh; server STOPPED). Inputs: the six points (tools/build/path_traps_spots.json, the search), the scans of
the parts server/build/r1/path_traps_<k>_pre.bin (the first run keeps them in path_traps_before.npz: a re-run on the built place
decides from the ground before the step and writes the same blocks), the blocks under the ground of the lairs before the step
(path_traps_under_<k>.npz). Outputs: server/build/r1/path_traps.txt (blocks), path_traps.json (the points for the datapack, routes,
shots, tests), path_traps_<k>_place.json (one per part: rect + margin; r1_check.py places path_traps_<k>), the plan
docs/reports/T-039/path_traps_build.png, the lines pt_* of traps/traps.txt, lair_* of zones/zones.txt, the datapack (path_traps_dp.py).

Coordinates along a point: a along the trail (ax), b across it (perp); s = the block under the feet of the trail at the point.

A lair (HQ T-039, 2): the cavity over the plan's rect: the floor of the plan (P.floor_env: under the pit s - 10, half blocks, no jumps),
the vault 6..8 (lower by the walls, never under 6, rock >= 4 under the ground), walls nibbled; 4..6 pillars of rock; the pit: the cover
(3 x 3, the whole width of the trail) on a shaft of 3 through the roof; the root stair the death of the owner builds (the datapack:
along the trail in the row b = -side, 10 steps, the last 3 in the hole, 3 under the trail edge in a slot); the way out (the plan's
stair from a wall, 2 lanes, the doorway 1 x 2 under rooted dirt, an azalea and hanging roots); the chest under its lock; the bed of the
owner by the far wall; the decor (bone piles, cobwebs in the corners, hanging roots; lair b: mud, puddles, mushrooms, 3 pools).
Every pocket, water and loose block of the cavity box + 6 and round the way out (3) becomes stone (the blocks before the step).

A trap (HQ T-039, 3): the tripwire (posts with hooks at b = +-3 / +-2, the string over the trail, 4 hidden bows in bushes at b = +-4),
the scree (the floor 3 x 2 over a washout 4 deep, a stair out to the low side under the ground), the spore stumps (3 hollow stumps of
stripped logs, the vents in them), the wayfarer's chest (by a marker stone with 3 unlit candles, 3 off the trail)."""
import hashlib, json, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import path_traps_plan as P
from lib import B as _B, Mix, h as _h

ROOT = P.ROOT; OUT = P.OUT
MARGIN = 4                       # the seam of every part (r1_check.py places: outside rect + margin nothing changes)
SCAN_PAD = 10
TRAP_A, TRAP_B = 7, 10           # a trap part: along -7..7, across -10..10
def hsh(x, y, z, s=0): return _h(int(x), int(y), int(z), int(s))


class B(_B):
    def set(self, x, y, z, s): _B.set(self, int(x), int(y), int(z), s if s.startswith("minecraft:") else "minecraft:" + s)
    def get(self, x, y, z): return _B.get(self, int(x), int(y), int(z))


WALL = {"a": Mix({"stone": 40, "tuff": 25, "rooted_dirt": 15, "cobbled_deepslate": 10, "andesite": 10}, salt=3901),
        "b": Mix({"mud": 30, "packed_mud": 20, "rooted_dirt": 20, "tuff": 15, "stone": 15}, salt=3902)}
FLOOR = {"a": Mix({"stone": 30, "tuff": 25, "rooted_dirt": 25, "coarse_dirt": 20}, salt=3903),
         "b": Mix({"mud": 45, "packed_mud": 20, "rooted_dirt": 20, "coarse_dirt": 15}, salt=3904)}
SLAB = {"a": Mix({"tuff_slab[type=bottom,waterlogged=false]": 50, "cobbled_deepslate_slab[type=bottom,waterlogged=false]": 30,
                  "stone_slab[type=bottom,waterlogged=false]": 20}, salt=3905),
        "b": Mix({"mud_brick_slab[type=bottom,waterlogged=false]": 60, "tuff_slab[type=bottom,waterlogged=false]": 40}, salt=3906)}
PILLAR = {"a": Mix({"stone": 40, "tuff": 35, "cobbled_deepslate": 15, "andesite": 10}, salt=3907),
          "b": Mix({"tuff": 35, "stone": 25, "packed_mud": 25, "mud_bricks": 15}, salt=3908)}
STEP = Mix({"cobblestone_stairs": 45, "mossy_cobblestone_stairs": 35, "stone_stairs": 20}, salt=3909)
OWNER = {"a": dict(name="Рогач", mob="ravager"), "b": dict(name="Болотный Ловчий", mob="bogged")}
LOCK = {"a": "minecraft:bone_block[axis=y]", "b": "minecraft:packed_mud"}
COVER = "minecraft:rooted_dirt"
FACE = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}


# ---------------------------------------------------------------- the parts and the ground before the step
def spots():
    return P.spots()


def frame_key():
    """the trails of r1.json (the profiles the search measured): a change -> the warning of the step"""
    rj = json.load(open(os.path.join(OUT, "r1.json")))
    t = json.dumps([[x["a"], x["b"], x["cells"], x["prof"]] for x in rj["trails"]], sort_keys=True)
    return hashlib.sha1(t.encode()).hexdigest()[:12]


def AB(p, a, b):
    c = p["cell"]; ax = p["ax"]; pp = (-ax[1], ax[0])
    return (c[0] + a * ax[0] + b * pp[0], c[1] + a * ax[1] + b * pp[1])


def part_rect(k, p):
    if k in P.LAIRS:
        i = p["info"]; x1, z1, x2, z2 = i["rect"]; e = 7
        xs = [x1 - e, x2 + e] + [c[0] for c in i["exit"]["cells"]] + [c[0] for c in i["hole"]]
        zs = [z1 - e, z2 + e] + [c[1] for c in i["exit"]["cells"]] + [c[1] for c in i["hole"]]
        return (min(xs) - 2, min(zs) - 2, max(xs) + 2, max(zs) + 2)
    cs = [AB(p, a, b) for a in (-TRAP_A, TRAP_A) for b in (-TRAP_B, TRAP_B)]
    return (min(c[0] for c in cs), min(c[1] for c in cs), max(c[0] for c in cs), max(c[1] for c in cs))


ORDER = ("a", "b", "tripwire", "scree", "spores", "chest")


def boxes():
    sp = spots(); out = {}
    for k in ORDER:
        r = part_rect(k, sp["points"][k]); m = MARGIN + SCAN_PAD
        out[k] = (r[0] - m, r[1] - m, r[2] + m, r[3] + m)
    return out


class G:
    """the ground before the step of one part (scan arrays), as P.Ground"""
    def __init__(self, x0, z0, ground, top, water):
        self.x0, self.z0 = x0, z0; self.G, self.T, self.W = ground, top, water
        self.s = type("S", (), dict(w=ground.shape[1], h=ground.shape[0]))
    ok = P.Ground.ok; g = P.Ground.g; top = P.Ground.top; wet = P.Ground.wet


def grounds():
    """{part: G} from the first scans of the step (kept in path_traps_before.npz by the key of the boxes)"""
    from scanio import Scan
    bx = boxes(); key = repr(sorted(bx.items()))
    cp = os.path.join(OUT, "path_traps_before.npz")
    if os.path.exists(cp):
        d = np.load(cp, allow_pickle=True)
        if str(d["key"]) == key:
            return {k: G(int(d[k + "_x0"]), int(d[k + "_z0"]), d[k + "_g"], d[k + "_t"], d[k + "_w"]) for k in ORDER}
    out = {}; save = {"key": key}
    for k in ORDER:
        s = Scan(os.path.join(OUT, "path_traps_%s_pre.bin" % k))
        assert (s.x0, s.z0, s.x0 + s.w - 1, s.z0 + s.h - 1) == bx[k], (k, s.x0, s.z0, s.w, s.h, bx[k])
        out[k] = G(s.x0, s.z0, s.ground.copy(), s.top.copy(), s.water.copy())
        save.update({k + "_x0": s.x0, k + "_z0": s.z0, k + "_g": s.ground, k + "_t": s.top, k + "_w": s.water})
    np.savez_compressed(cp, **save)
    return out


ROCK_OK = re.compile(r"minecraft:(stone|andesite|diorite|granite|tuff|deepslate|dirt|coarse_dirt|rooted_dirt|calcite|grass_block|cobblestone|"
                     r"mossy_cobblestone|cobbled_deepslate|mud|packed_mud|clay|podzol|mycelium|moss_block|dirt_path)$")


def under_blocks(k, gr, box, ylo, ytop):
    """the blocks of the fill box that are not plain rock (pockets, cave air, water, lava, gravel, sand...) before the step (the first
    run), kept in path_traps_under_<k>.npz by the key of the box: {(x, y, z): name}"""
    cp = os.path.join(OUT, "path_traps_under_%s.npz" % k); key = repr(box) + str(ylo) + str(ytop)
    if os.path.exists(cp):
        d = np.load(cp, allow_pickle=True)
        if str(d["key"]) == key: return {tuple(int(t) for t in q): str(n) for q, n in zip(d["pos"], d["name"])}
    import fens_scan
    old = fens_scan.BAN; fens_scan.BAN = re.compile(r"(?!%s).*" % ROCK_OK.pattern)
    try: found = fens_scan.scan(os.path.join(ROOT, "server/world"), box=box)
    finally: fens_scan.BAN = old
    found = [(x, y, z, n) for (x, y, z, n) in found if ylo <= y <= min(ytop, gr.g(x, z) - 1)]
    np.savez_compressed(cp, pos=np.array([[x, y, z] for (x, y, z, n) in found] or np.zeros((0, 3)), np.int32),
                        name=np.array([n for (x, y, z, n) in found], object), key=key)
    return {(x, y, z): n for (x, y, z, n) in found}


# ================================================================ the lairs
class Lair:
    def __init__(self, k, p, gr):
        self.k, self.p, self.gr = k, p, gr
        i = p["info"]; self.i = i
        self.rect = tuple(i["rect"]); self.s = i["s"]; self.side = i["side"]
        self.ax = tuple(i["ax"]); self.perp = tuple(i["perp"]); self.c = tuple(i["centre"])
        self.hole = [tuple(h) for h in i["hole"]]
        self.f, self.G = P.floor_env(gr, self.rect, self.s, self.hole)
        self.air = set(); self.top = {}; self.cells = set(); self.meta = {}
        self.ab = lambda a, b: (self.c[0] + a * self.ax[0] + b * self.perp[0], self.c[1] + a * self.ax[1] + b * self.perp[1])

    def fl(self, x, z):
        x1, z1, x2, z2 = self.rect
        return float(self.f[z - z1, x - x1])

    def inside(self, x, z):
        x1, z1, x2, z2 = self.rect
        return x1 <= x <= x2 and z1 <= z <= z2

    def edge(self, x, z):
        x1, z1, x2, z2 = self.rect
        return min(x - x1, x2 - x, z - z1, z2 - z)


def stair_row(L):
    """the cells of the root stair the owner's death builds: (x, z, y step, [air cells over it that are rock now]); the row b = -side,
    from a = +1 (y = s) down along -a until the floor"""
    b = -L.side; out = []
    for k in range(0, 20):
        a = 1 - k; y = L.s - k; x, z = L.ab(a, b)
        if not L.inside(x, z): break
        f = L.fl(x, z)
        if y - f < 1: break
        out.append((x, z, y))
    return out


def lair_cave(b, L):
    """the cavity: floor, vault, walls, the shell"""
    k = L.k; x1, z1, x2, z2 = L.rect; s = L.s
    keep = set(L.hole) | {(L.i["exit"]["start"][0], L.i["exit"]["start"][1])}
    for (x, z, y) in stair_row(L): keep.add((x, z))
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            e = L.edge(x, z)
            if e == 0 and (x, z) not in keep:
                if min(x - x1, x2 - x) == 0 and min(z - z1, z2 - z) == 0: continue          # round corners
                if hsh(x, 0, z, 3911) < 0.4: continue                                       # the wall nibbled
            f = L.fl(x, z); g = L.gr.g(x, z)
            want = f + 8 - max(0, 2 - e) * 0.75 - (1 if hsh(x // 3, 1, z // 3, 3912) < 0.3 else 0) - 0.6 * hsh(x, 2, z, 3913)
            top = int(math.floor(min(want, g - P.ROOF)))
            top = max(top, int(math.ceil(f + 6)))
            assert top <= g - P.ROOF, (k, x, z, top, g)
            fb = int(math.floor(f))
            b.set(x, fb, z, FLOOR[k].at(x, fb, z))
            y0 = fb + 1
            if f - fb > 0.25: b.set(x, fb + 1, z, SLAB[k].at(x, fb + 1, z)); y0 = fb + 2
            for y in range(y0, top + 1): b.set(x, y, z, "air"); L.air.add((x, y, z))
            L.top[(x, z)] = top; L.cells.add((x, z))
    # the shaft of the pit: the roof cut under the cover
    for (x, z) in L.hole:
        for y in range(L.top[(x, z)] + 1, s): b.set(x, y, z, "air"); L.air.add((x, y, z))
        b.set(x, s, z, COVER)
    # the hint: a patch of moss carpet and leaf litter over the cover and round it (on the ground of the trail); bones on the verge
    deco = []
    for a in range(-2, 3):
        for bb in range(-2, 3):
            x, z = L.ab(a, bb)
            if L.gr.g(x, z) != s or s < L.gr.top(x, z) <= s + 2 or L.gr.wet(x, z): continue      # (a crown high over the trail is no matter)
            r = hsh(x, 1, z, 3933); edge = max(abs(a), abs(bb)) == 2
            if edge and r < 0.45: continue
            blk = "minecraft:moss_carpet" if r < 0.72 else "minecraft:leaf_litter[segment_amount=%d]" % (2 + int(hsh(x, 2, z, 3934) * 3))
            b.set(x, s + 1, z, blk)
            if (x, z) in L.hole: deco.append([x, s + 1, z, blk])
    L.meta["pit_deco"] = deco
    bones = []
    for (a, bb) in ((-1, 2), (1, -2), (2, 2)):
        x, z = L.ab(a, bb)
        if abs(L.gr.g(x, z) - s) <= 1: bones.append([x + 0.3 + 0.4 * hsh(x, 3, z, 3935), L.gr.g(x, z) + 1, z + 0.3 + 0.4 * hsh(x, 4, z, 3936)])
    L.meta["pit_bones"] = bones


def lair_shell(b, L, extra_air=()):
    k = L.k
    for (x, y, z) in list(L.air) + list(extra_air):
        for (a, e, c) in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (x + a, y + e, z + c)
            if q in L.air or b.get(*q) is not None: continue
            if q[1] >= L.gr.g(q[0], q[2]) - 1: continue      # the shell keeps the surface (the trail, the ground over the vault)
            b.set(*q, WALL[k].at(*q))


def flat3(L, x, z, r=1):
    f = L.fl(x, z)
    return f == int(f) and all((x + a, z + c) in L.cells and L.fl(x + a, z + c) == f for a in range(-r, r + 1) for c in range(-r, r + 1))


def lair_points(L):
    """the bed of the owner (far from the pit, flat 3 x 3 / 5 x 5), the chest (by a wall, flat), the pillars, the pools (b), the
    remains, the notes, the bone piles"""
    k = L.k; hx, hz = L.c
    st = {(x, z) for (x, z, y) in stair_row(L)}
    ex0 = tuple(L.i["exit"]["start"])
    dist = lambda q: math.hypot(q[0] - hx, q[1] - hz)
    busy = set()
    def mark(x, z, r):
        for a in range(-r, r + 1):
            for c in range(-r, r + 1): busy.add((x + a, z + c))
    for (x, z) in st | set(L.hole): mark(x, z, 1)
    mark(*ex0, 3)
    cells = sorted(L.cells)
    # the bed: the farthest flat 5 x 5 at >= 3 from the walls
    bed = max((q for q in cells if L.edge(*q) >= 3 and flat3(L, *q, 2) and q not in busy), key=lambda q: (dist(q), -q[0], -q[1]))
    mark(*bed, 3)
    # the chest: by a wall (edge 1), flat 3 x 3 round it inside, as far from the pit as can be but >= 6 from the bed
    def chest_ok(q):
        return L.edge(*q) == 1 and q not in busy and all((q[0] + a, q[1] + c) in L.cells for a in (-1, 0, 1) for c in (-1, 0, 1)) \
            and L.fl(*q) == int(L.fl(*q)) and math.hypot(q[0] - bed[0], q[1] - bed[1]) >= 6
    chest = max((q for q in cells if chest_ok(q)), key=lambda q: (dist(q), q[0], q[1]))
    mark(*chest, 2)
    # the face of the chest: to the inside (away from the nearest wall)
    x1, z1, x2, z2 = L.rect
    dmin = min(((chest[0] - x1, (1, 0)), (x2 - chest[0], (-1, 0)), (chest[1] - z1, (0, 1)), (z2 - chest[1], (0, -1))))
    face = FACE[dmin[1]]
    # pools (lair b): 3 flat 2 x 2 (+ ring) >= 9 apart, >= 4 from the walls
    pools = []
    if k == "b":
        for q in sorted(cells, key=lambda q: hsh(q[0], 7, q[1], 3914)):
            if len(pools) == 3: break
            sq = [(q[0] + a, q[1] + c) for a in (0, 1) for c in (0, 1)]
            if L.edge(*q) < 4 or L.edge(q[0] + 1, q[1] + 1) < 4 or not flat3(L, q[0], q[1], 1) or not flat3(L, q[0] + 1, q[1] + 1, 1): continue
            if any(c in busy for c in sq) or any(math.hypot(q[0] - o[0][0], q[1] - o[0][1]) < 9 for o in pools): continue
            if math.hypot(q[0] - bed[0], q[1] - bed[1]) < 5 or dist(q) < 6: continue
            pools.append(sq)
            for c in sq: mark(c[0], c[1], 1)
        assert len(pools) == 3, "lair b: pools %d" % len(pools)
    # pillars: 5 (4..6) at >= 5 from the walls, >= 7 from the pit, >= 7 apart, off the stair, bed, chest, exit
    pil = []
    for q in sorted(cells, key=lambda q: hsh(q[0], 3, q[1], 3915 + (k == "b"))):
        if len(pil) == 5: break
        if L.edge(*q) < 5 or dist(q) < 7 or q in busy: continue
        if any(math.hypot(q[0] - o[0], q[1] - o[1]) < 7 for o in pil): continue
        if math.hypot(q[0] - bed[0], q[1] - bed[1]) < 6: continue
        pil.append(q)
    assert 4 <= len(pil) <= 6, "pillars %d" % len(pil)
    for q in pil: mark(q[0], q[1], 2)
    # remains (3..5) and notes (2): flat cells >= 2 from the walls, spread
    spots_ = []
    for q in sorted(cells, key=lambda q: hsh(q[0], 5, q[1], 3917 + (k == "b"))):
        if len(spots_) == 6: break
        if L.edge(*q) < 2 or q in busy or not flat3(L, *q, 1): continue
        if any(math.hypot(q[0] - o[0], q[1] - o[1]) < 5 for o in spots_): continue
        spots_.append(q); mark(q[0], q[1], 1)
    assert len(spots_) >= 6
    remains, notes = spots_[:4], spots_[4:6]
    piles = []
    for q in sorted(cells, key=lambda q: hsh(q[0], 6, q[1], 3919 + (k == "b"))):
        if len(piles) == 4: break
        if L.edge(*q) not in (1, 2) or q in busy or q in st: continue
        if any(math.hypot(q[0] - o[0], q[1] - o[1]) < 6 for o in piles): continue
        piles.append(q); mark(q[0], q[1], 1)
    return dict(bed=bed, chest=chest, chest_face=face, pools=pools, pillars=pil, remains=remains, notes=notes, piles=piles)


def lair_decor(b, L, pt):
    k = L.k
    # pillars: a round column r 1.2 (the 3 x 3 cross + some corners) floor -> vault
    pil_cells = []
    for (px, pz) in pt["pillars"]:
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                if abs(a) + abs(c) == 2 and hsh(px + a, 4, pz + c, 3920) < 0.6: continue
                x, z = px + a, pz + c
                if (x, z) not in L.cells: continue
                fb = int(math.floor(L.fl(x, z)))
                for y in range(fb + 1, L.top[(x, z)] + 1):
                    b.set(x, y, z, PILLAR[k].at(x, y, z)); L.air.discard((x, y, z))
                pil_cells.append([x, z])
    L.meta["pillar_cells"] = pil_cells
    # the chest under its lock
    cx, cz = pt["chest"]; fy = int(L.fl(cx, cz)) + 1
    b.set(cx, fy, cz, "chest[facing=%s,type=single,waterlogged=false]{LootTable:\"last_ember:lair/r1_%s\"}" % (pt["chest_face"], k))
    b.set(cx, fy + 1, cz, LOCK[k])
    L.meta["chest"] = [cx, fy, cz]; L.meta["lock"] = [cx, fy + 1, cz]; L.meta["chest_face"] = pt["chest_face"]
    # bone piles under dirt (round the lock too: it looks like one more pile); the cell before the chest and its two sides stay free
    fd = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[pt["chest_face"]]
    front = {(cx + fd[0] + fd[1] * j, cz + fd[1] + fd[0] * j) for j in (-1, 0, 1)}
    for (x, z) in pt["piles"] + [pt["chest"]]:
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                q = (x + a, z + c)
                if q not in L.cells or (a, c) == (0, 0) and q == tuple(pt["chest"]): continue
                if abs(a) + abs(c) == 2 and hsh(q[0], 8, q[1], 3921) < 0.5: continue
                f = L.fl(*q)
                if f != int(f): continue
                y = int(f) + 1
                if b.get(q[0], y, q[1]) not in (None, "minecraft:air"): continue
                if q == tuple(pt["chest"]) or q in front: continue
                b.set(q[0], y, q[1], "bone_block[axis=%s]" % ("x" if hsh(q[0], 9, q[1], 3922) < 0.5 else "z") if hsh(q[0], 10, q[1], 3923) < 0.6
                      else ("coarse_dirt" if k == "a" else "mud"))
                if (a, c) == (0, 0) and hsh(q[0], 11, q[1], 3924) < 0.5:
                    b.set(q[0], y + 1, q[1], "rooted_dirt" if k == "a" else "packed_mud")
        L.meta.setdefault("piles", []).append([x, z])
    # cobwebs in the corners (the cells by two walls, high), hanging roots from the vault
    # T-040 (review T-039): lair a - no cobweb in the cells of the sleeping Horned One (ravager x1.3: 2.5 wide -> the bed +-2) nor on the
    # lines of his charge to the pillars (the bed -> each pillar, +-2): a web there would hold the dash and the stun would not come
    noweb = set()
    if k == "a":
        bx, bz = pt["bed"]
        for (px, pz) in [(bx, bz)] + list(pt["pillars"]):
            n = max(abs(px - bx), abs(pz - bz)) or 1
            for t in range(n + 1):
                cx, cz = round(bx + (px - bx) * t / n), round(bz + (pz - bz) * t / n)
                for a in range(-2, 3):
                    for c in range(-2, 3): noweb.add((cx + a, cz + c))
    for (x, z) in sorted(L.cells):
        e = L.edge(x, z); top = L.top[(x, z)]
        x1, z1, x2, z2 = L.rect
        corner = min(x - x1, x2 - x) <= 1 and min(z - z1, z2 - z) <= 1 and (x, z) not in noweb
        if corner:
            for y in range(top - 2, top + 1):
                if (x, y, z) in L.air and hsh(x, y, z, 3925) < 0.6: b.set(x, y, z, "cobweb")
        elif (x, z) not in L.hole and (x, top, z) in L.air and hsh(x, top, z, 3926) < (0.16 if k == "a" else 0.1):
            b.set(x, top, z, "hanging_roots[waterlogged=false]")
    if k == "b":
        # the pools (mud windows): water over mud, 1 deep; puddles (ankle water: waterlogged slabs in the floor), mushrooms
        pc = []
        for sq in pt["pools"]:
            for (x, z) in sq:
                fb = int(L.fl(x, z))
                b.set(x, fb, z, "water[level=0]"); b.set(x, fb - 1, z, "mud"); pc.append([x, fb, z])
                for (a, c) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + a, z + c)
                    if q not in sq: b.set(q[0], fb, q[1], "mud")
        L.meta["pool_cells"] = pc
        busy = {tuple(q) for sq in pt["pools"] for q in sq}
        for (x, z) in sorted(L.cells):
            if (x, z) in busy or (x, z) in L.hole or L.edge(x, z) < 1: continue
            f = L.fl(x, z); fb = int(math.floor(f)); y = fb + 1
            if f == fb and hsh(x // 2, 12, z // 2, 3927) < 0.22 and hsh(x, 13, z, 3928) < 0.7 and not near(pt, x, z):
                b.set(x, fb, z, "mud_brick_slab[type=bottom,waterlogged=true]")
            elif f == fb and b.get(x, y, z) in (None, "minecraft:air") and hsh(x, 14, z, 3929) < 0.06 and not near(pt, x, z):
                b.set(x, y, z, "brown_mushroom" if hsh(x, 15, z, 3930) < 0.6 else "red_mushroom")
    else:
        for (x, z) in sorted(L.cells):
            f = L.fl(x, z); fb = int(math.floor(f)); y = fb + 1
            if f == fb and (x, z) not in L.hole and b.get(x, y, z) in (None, "minecraft:air") and hsh(x, 16, z, 3931) < 0.05 and not near(pt, x, z):
                b.set(x, y, z, "brown_mushroom")


def near(pt, x, z, r=2):
    for q in [pt["bed"], pt["chest"]] + pt["remains"] + pt["notes"] + pt["pillars"]:
        if abs(q[0] - x) <= r and abs(q[1] - z) <= r: return True
    return False


def lair_exit(b, L):
    """the way out: 2 lanes of stairs from the wall cell outward, 3 of air over each step, the doorway 1 x 2 under rooted dirt with an
    azalea on it and hanging roots, the floor of the doorway and the cell out at the level of the ground (a slab where it is half lower)"""
    e = L.i["exit"]; d = tuple(e["d"]); p = tuple(e["p"]); gr = L.gr
    cells = [tuple(c) for c in e["cells"]]
    air = set(); lane = lambda x, z: [(x, z), (x + p[0], z + p[1])]
    sx, sz = e["start"]; fy = int(L.fl(sx, sz))
    # the wall cell of the start (both lanes): the floor of the cavity
    for (x, z) in lane(sx, sz):
        if (x, z) in L.cells: continue
        b.set(x, fy, z, FLOOR[L.k].at(x, fy, z))
        for y in range(fy + 1, fy + 4): b.set(x, y, z, "air"); air.add((x, y, z))
    out = cells[-1]
    corridor = []
    for (x, z, y, kind) in cells[:-1]:
        for (lx, lz) in lane(x, z):
            if kind == "stair": b.set(lx, y, lz, "%s[facing=%s,half=bottom,shape=straight,waterlogged=false]" % (STEP.at(lx, y, lz).replace("minecraft:", ""), FACE[d]))
            else: b.set(lx, y, lz, FLOOR[L.k].at(lx, y, lz))
            for yy in range(y + 1, y + 4): b.set(lx, yy, lz, "air"); air.add((lx, yy, lz))
            g = gr.g(lx, lz)
            if g < y + 4:                               # a thin roof: rooted dirt over the trench, up to the ground
                b.set(lx, y + 4, lz, "rooted_dirt")
                if g < y + 3: b.set(lx, y + 5, lz, "moss_carpet")
        corridor.append([x, z, y])
    # the doorway: the out cell, the lane p closed by rooted dirt, air y+1..y+2 under a roof of rooted dirt, an azalea on it
    ox, oz, oy, _ = out
    oy -= 1                                     # the floor of the doorway: the level of the last step (feet over it = feet on the step)
    b.set(ox, oy, oz, "rooted_dirt")
    for yy in (oy + 1, oy + 2): b.set(ox, yy, oz, "air"); air.add((ox, yy, oz))
    b.set(ox, oy + 2, oz, "hanging_roots[waterlogged=false]")
    b.set(ox, oy + 3, oz, "rooted_dirt")
    g = gr.g(ox, oz)
    for yy in range(oy + 4, max(g, oy + 3) + 1): b.set(ox, yy, oz, "rooted_dirt")
    b.set(ox, max(g, oy + 3) + 1, oz, "flowering_azalea" if hsh(ox, 1, oz, 3932) < 0.5 else "azalea")
    qx, qz = ox + p[0], oz + p[1]
    for yy in range(oy, oy + 4): b.set(qx, yy, qz, "rooted_dirt")
    b.set(qx, oy + 4, qz, "azalea_leaves[distance=1,persistent=true,waterlogged=false]")
    for yy in range(oy + 5, gr.g(qx, qz) + 1): b.set(qx, yy, qz, "air")
    nx, nz = ox + d[0], oz + d[1]
    gn = gr.g(nx, nz); ramp = []
    if gn > oy:
        # the ground beyond is higher: the cell beyond level with the doorway (a half step up under its lintel is a bump of the head),
        # then up by half blocks along d onto the natural ground, 3 of air over every cell
        b.set(nx, oy, nz, "rooted_dirt")
        for yy in range(oy + 1, max(gn, gr.top(nx, nz), oy + 3) + 1): b.set(nx, yy, nz, "air")
        h = oy + 1.0; x, z = nx, nz
        for _ in range(8):
            x, z = x + d[0], z + d[1]
            fn = gr.g(x, z) + 1
            if abs(fn - h) <= 0.5 or fn < h: break
            h += 0.5
            for yy in range(int(math.floor(h)) - 1, gr.g(x, z) + 1):
                if yy > gr.g(x, z) - 8 and yy < int(math.floor(h)) - 1: b.set(x, yy, z, "dirt")
            if h == int(h): b.set(x, int(h) - 1, z, "rooted_dirt")
            else: b.set(x, int(math.floor(h)), z, "mud_brick_slab[type=bottom,waterlogged=false]")
            for yy in range(int(math.floor(h)) + (0 if h == int(h) else 1), max(gr.g(x, z), gr.top(x, z), int(h) + 3) + 1):
                if yy <= max(gr.g(x, z), gr.top(x, z)) or yy <= int(h) + 2: b.set(x, yy, z, "air")
            ramp.append([x, z, h])
        beyond_y = oy
    else:
        for yy in range(max(gn, oy) + 1, oy + 4):
            if gr.top(nx, nz) >= yy: b.set(nx, yy, nz, "air")
        beyond_y = max(gn, oy)
    # T-040 (review T-039, exit b): where the roof of the doorway and its side column stand up out of flat ground (a lone pillar 1 x 2
    # with the azalea on top), a hummock round them: the cells round the two at Chebyshev 1 / 2 / 3 up to the roof (oy + 3) / oy + 2 /
    # oy + 1 (a 1:1 bank, only raised, never dug), the line out along d left free (the walk out stays level, no jump), 2 more azalea
    # leaves on its top by the doorway
    ctr = [(ox, oz), (qx, qz)]; front = {(nx + d[0] * t, nz + d[1] * t) for t in range(4)}
    tops = {}
    for cx_, cz_ in ctr:
        for a in range(-3, 4):
            for c in range(-3, 4):
                x, z = cx_ + a, cz_ + c
                if (x, z) in ctr or (x, z) in front: continue
                hh = oy + 3 - (max(abs(a), abs(c)) - 1)
                tops[(x, z)] = max(tops.get((x, z), -999), hh)
    leaf_spots = []
    for (x, z), hh in sorted(tops.items()):
        g0 = gr.g(x, z)
        if g0 >= hh or gr.wet(x, z): continue
        for yy in range(g0 + 1, hh + 1):
            if b.get(x, yy, z) is not None: continue
            top_ = yy == hh
            b.set(x, yy, z, ("moss_block" if hsh(x, yy, z, 3943) < 0.55 else "rooted_dirt") if top_ else "dirt")
        for yy in range(hh + 1, hh + 4):                   # the grass and flowers of the ground that is now inside the hummock's top
            if b.get(x, yy, z) is None and yy <= gr.top(x, z): b.set(x, yy, z, "air")
        if hh == oy + 3 and max(abs(x - ox), abs(z - oz)) == 1: leaf_spots.append((x, z))
    for (x, z) in sorted(leaf_spots, key=lambda q: hsh(q[0], 2, q[1], 3944))[:2]:
        if b.get(x, oy + 4, z) is None: b.set(x, oy + 4, z, "azalea_leaves[distance=1,persistent=true,waterlogged=false]")
    L.meta["exit"] = dict(corridor=corridor, out=[ox, oy, oz], beyond=[nx, beyond_y, nz], ramp=ramp, d=list(d), p=list(p), start=[sx, fy, sz])
    return air


def lair_fill(b, L, under, extra):
    """HQ T-039, 2: the cavity box + 6 and round the way out (3): only our blocks and plain rock"""
    x1, z1, x2, z2 = L.rect; n = 0
    lo = min(int(math.floor(v)) for v in L.f.flat) - 6
    hi = max(L.top.values()) + 6
    near_ = set()
    for (x, y, z) in extra:
        for a in range(-3, 4):
            for c in range(-3, 4):
                for e in range(-3, 4): near_.add((x + a, y + e, z + c))
    for (x, y, z), nm in sorted(under.items()):
        if b.get(x, y, z) is not None or y >= L.gr.g(x, z) - 1: continue
        inbox = x1 - 6 <= x <= x2 + 6 and z1 - 6 <= z <= z2 + 6 and lo <= y <= hi
        if not (inbox or (x, y, z) in near_): continue
        b.set(x, y, z, "stone"); n += 1
    L.meta["filled"] = n


def lair_meta(b, L, pt):
    k = L.k; s = L.s
    st = stair_row(L)
    cuts = []
    for (x, z, y) in st:
        for yy in range(y + 1, y + 4):
            if yy <= s and (x, yy, z) not in L.air and not ((x, z) in L.hole and yy == s): cuts.append([x, yy, z])
    rock = [[x, y, z, (b.get(x, y, z) or "minecraft:dirt").split("{")[0]] for (x, y, z) in cuts]
    bed = pt["bed"]; by = L.fl(*bed) + 1
    m = dict(k=k, name=OWNER[k]["name"], rect=list(L.rect), s=s, hole=[list(h) for h in L.hole], cover_y=s, ax=list(L.ax), perp=list(L.perp),
             centre=list(L.c), side=L.side, floor_min=float(L.f.min()), floor_max=float(L.f.max()),
             top_max=max(L.top.values()), top_min=min(L.top.values()), air_min=min(L.top[q] - L.fl(*q) for q in L.cells),
             bed=[bed[0] + 0.5, by, bed[1] + 0.5],
             roots=[[x, y, z] for (x, z, y) in st], roots_air=cuts, roots_rock=rock, roots_face=FACE[tuple(L.ax)],
             roots_prev=[[x, y, z, (b.get(x, y, z) or "minecraft:dirt").split("{")[0]] for (x, z, y) in st],     # the blocks the stair takes (reset)
             remains=[[q[0] + 0.5, L.fl(*q) + 1, q[1] + 0.5] for q in pt["remains"]],
             notes=[[q[0] + 0.5, L.fl(*q) + 1, q[1] + 0.5] for q in pt["notes"]],
             pillars=[list(q) for q in pt["pillars"]], pools=[[list(c) for c in sq] for sq in pt["pools"]],
             pool_sq=[[[c[0], int(L.fl(*c)), c[1]] for c in sorted(sq)] for sq in pt["pools"]],
             fall=float(s + 1 - (L.fl(*L.c) + 1)))
    m["floor_box"] = [L.rect[0], int(math.floor(L.f.min())), L.rect[1], L.rect[2], m["top_max"], L.rect[3]]
    m.update(L.meta)
    return m


def build_lair(b, k, p, gr):
    L = Lair(k, p, gr)
    lair_cave(b, L)
    pt = lair_points(L)
    ex_air = lair_exit(b, L)
    lair_decor(b, L, pt)
    lair_shell(b, L, ex_air)
    x1, z1, x2, z2 = L.rect
    lo = int(math.floor(L.f.min())) - 6; hi = max(L.top.values()) + 6
    ecs = [c for c in L.i["exit"]["cells"]]
    box = (min([x1 - 6] + [c[0] - 3 for c in ecs]), min([z1 - 6] + [c[1] - 3 for c in ecs]),
           max([x2 + 6] + [c[0] + 3 for c in ecs]), max([z2 + 6] + [c[1] + 3 for c in ecs]))
    under = under_blocks(k, gr, box, lo, hi)
    lair_fill(b, L, under, ex_air)
    return lair_meta(b, L, pt)


# ================================================================ the traps
def set_col(b, gr, x, z, y, block):
    """the ground of a column to y (block on top; dirt under it where the ground was lower), air over it up to the old top"""
    g = gr.g(x, z)
    for yy in range(g + 1, y): b.set(x, yy, z, "dirt")
    b.set(x, y, z, block)
    for yy in range(y + 1, max(gr.top(x, z), g) + 1): b.set(x, yy, z, "air")


def build_tripwire(b, p, gr):
    s = int(p["feet"]) - 1; ab = lambda a, bb: AB(p, a, bb); ax = tuple(p["ax"]); pp = (-ax[1], ax[0])
    around = p["info"]["around"]
    # the verges b = +-2..+-3 at a = -1..1 to the level s (hooks and posts on the same level as the string)
    for sd in (1, -1):
        for a in (-1, 0, 1):
            for bb in (2, 3):
                x, z = ab(a, bb * sd)
                if gr.g(x, z) != s: set_col(b, gr, x, z, s, "coarse_dirt")
        # the way round behind the post (the side `around`): b = 4..5 at a = -2..2 level within half a block of s
    for a in range(-2, 3):
        for bb in ((2, 3, 4, 5) if abs(a) == 2 else (4, 5)):      # (at a = +-2 the verge too: the way in and out of the bend)
            x, z = ab(a, bb * around)
            if abs(gr.g(x, z) - s) >= 1: set_col(b, gr, x, z, s, "coarse_dirt" if hsh(x, 1, z, 3940) < 0.5 else "grass_block[snowy=false]")
    # T-040: the crown of a tree beside the trail may hang into the way round (the control build: other trees grew, oak leaves at the head's
    # height over b = 2 shut it): only its leaves go, in the 2 blocks a player passes; where there are none nothing is written
    import worldblocks
    cs = [ab(a, bb * around) for a in range(-3, 4) for bb in range(2, 6)]
    W = worldblocks.World(min(c[0] for c in cs), min(c[1] for c in cs), max(c[0] for c in cs), max(c[1] for c in cs), s + 1, s + 2, world=os.path.join(ROOT, "server/world"))
    for (x, z) in cs:
        for y in (s + 1, s + 2):
            if "leaves" in (W.get(x, y, z) or "") and b.get(x, y, z) is None: b.set(x, y, z, "air")
    # the posts: 2 logs and a fence, the hooks on their trail side, the string over b = -1..1
    wire_axis_e = pp[0] != 0          # the string runs along x (east-west connections)
    hooks = []
    for sd in (1, -1):
        x, z = ab(0, 3 * sd)
        b.set(x, s + 1, z, "dark_oak_log[axis=y]"); b.set(x, s + 2, z, "dark_oak_log[axis=y]"); b.set(x, s + 3, z, "dark_oak_fence")
        hx, hz = ab(0, 2 * sd)
        face = FACE[(-pp[0] * sd, -pp[1] * sd)]       # the hook points away from its post (to the trail)
        b.set(hx, s + 1, hz, "tripwire_hook[attached=true,facing=%s,powered=false]" % face); hooks.append([hx, s + 1, hz, face])
    con = dict(east="false", west="false", north="false", south="false")
    if wire_axis_e: con.update(east="true", west="true")
    else: con.update(north="true", south="true")
    wire = []
    for bb in (-1, 0, 1):
        x, z = ab(0, bb)
        b.set(x, s + 1, z, "tripwire[attached=true,disarmed=false,%s,powered=false]" % ",".join("%s=%s" % kv for kv in sorted(con.items())))
        wire.append([x, s + 1, z])
    # 4 bows hidden in bushes: the points b = +-4, a = +-1 (air), leaves round them but the side to the trail
    bows = []; leaves = Mix({"azalea_leaves[distance=1,persistent=true,waterlogged=false]": 40,
                             "oak_leaves[distance=1,persistent=true,waterlogged=false]": 35,
                             "flowering_azalea_leaves[distance=1,persistent=true,waterlogged=false]": 25}, salt=3941)
    for sd in (1, -1):
        for a in (-1, 1):
            bd = 6 if sd == around else 4          # the bushes on the side of the way round stand behind it (b 6..8)
            x, z = ab(a, bd * sd); gy = gr.g(x, z)
            y = s + 1
            if gy >= y: set_col(b, gr, x, z, s, "coarse_dirt"); gy = s
            for yy in range(gy + 1, y): b.set(x, yy, z, "coarse_dirt")
            b.set(x, y, z, "air"); bows.append([x, y, z])
            for (da, db, dy) in ((0, 1, 0), (0, 1, 1), (0, 0, 1), (-1, 0, 0), (1, 0, 0), (-1, 0, 1), (1, 0, 1), (0, 2, 0), (0, 1, -1 if gy < s else 0)):
                qx, qz = ab(a + da, (bd + db) * sd); qy = y + dy
                if b.get(qx, qy, qz) is None and qy > gr.g(qx, qz): b.set(qx, qy, qz, leaves.at(qx, qy, qz))
    # the arrows stuck in the posts and the trees near (item_displays: the datapack)
    stuck = []
    for sd in (1, -1):
        x, z = ab(0, 3 * sd)
        stuck.append([x + 0.5 + 0.55 * pp[0] * -sd + 0.15 * ax[0], s + 1.7, z + 0.5 + 0.55 * pp[1] * -sd + 0.15 * ax[1], sd])
    lo = ab(-1, -1); hi = ab(1, 1)
    plate = [min(c[0] for c in wire), s, min(c[2] for c in wire), max(c[0] for c in wire), s + 1, max(c[2] for c in wire)]
    cs = [AB(p, a, bb) for a in (-3, 3) for bb in (-2, 2)]
    abox = [min(c[0] for c in cs), s, min(c[1] for c in cs), max(c[0] for c in cs), s + 3, max(c[1] for c in cs)]
    return dict(s=s, hooks=hooks, wire=wire, wire_con=con, bows=bows, stuck=stuck, plate=plate, around=around, arrow_box=abox,
                posts=[list(ab(0, 3)), list(ab(0, -3))],
                around_cells=[list(ab(a, 4 * around)) for a in (-2, 0, 2)] + [list(ab(a, 5 * around)) for a in (-1, 1)])


def build_scree(b, p, gr):
    """the floor 3 x 2 (a -1..1, b 0 and sd: the edge lane -sd of the trail stays) of coarse dirt over a washout: air s-3..s-1 under it, the bottom s-4 (gravel and coarse dirt);
    the stair out under the ground to the low side sd (2 lanes a 0..1): steps s-3, s-2, ... until the ground; gravel and coarse dirt
    in a ring on the trail round the floor and on the edge lane (on ground: no fall)"""
    s = int(p["feet"]) - 1; ab = lambda a, bb: AB(p, a, bb); ax = tuple(p["ax"]); pp = (-ax[1], ax[0]); sd = p["info"]["side"]
    floor = []; air = []
    lanes = (0, sd)                      # the edge lane -sd stays: the way round by the edge (HQ T-039, 4: a cautious player)
    for a in (-1, 0, 1):
        for bb in lanes:
            x, z = ab(a, bb)
            b.set(x, s, z, "coarse_dirt"); floor.append([x, z])
            for y in (s - 3, s - 2, s - 1): b.set(x, y, z, "air"); air.append((x, y, z))
            b.set(x, s - 4, z, "gravel" if hsh(x, 1, z, 3950) < 0.5 else "coarse_dirt")
            b.set(x, s - 5, z, "dirt")
    # the stair out: cells b = 2*sd, 3*sd, ...; step j at y = s - 4 + j; out when the ground there <= the step
    stair = []; j = 0
    while True:
        j += 1; bb = (1 + j) * sd; y = s - 4 + j
        cs = [ab(a, bb) for a in (0, 1)]
        g = max(gr.g(*c) for c in cs)
        if g <= y or j > 6:
            out = (cs, y, g); break
        dface = FACE[(pp[0] * sd, pp[1] * sd)]
        for (x, z) in cs:
            b.set(x, y, z, "%s[facing=%s,half=bottom,shape=straight,waterlogged=false]" % ("mud_brick_stairs" if hsh(x, y, z, 3951) < 0.5 else "cobblestone_stairs", dface))
            b.set(x, y - 1, z, "dirt")
            for yy in range(y + 1, y + 4):
                if yy < gr.g(x, z) - 0 or yy <= y + 2: b.set(x, yy, z, "air"); air.append((x, yy, z))
            if gr.g(x, z) < y + 4: b.set(x, y + 4, z, "rooted_dirt") if gr.g(x, z) >= y + 3 else None
        stair.append([[list(c) for c in cs], y])
    (cs, y, g) = out
    # out of the trench: from the feet on the last step (y) down by half blocks onto the natural ground (dirt under, a slab on a half)
    outs = []
    for (x0, z0) in cs:
        F = y; x, z = x0, z0; k = 0
        while True:
            gx = gr.g(x, z)
            if gx >= y and k == 0:                       # the ground here is the level of the step: the last step in the ground
                b.set(x, y, z, "mud_brick_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]" % FACE[(pp[0] * sd, pp[1] * sd)])
                for yy in range(y + 1, y + 3): b.set(x, yy, z, "air")
                outs.append([x, z, y + 1.0]); break
            # the cells out are stairs facing back to the trench (climbed from the low outer side), the first level with the last
            # step, each next 1 lower, until the natural ground is at most 1 lower than the last stair
            if k > 0 and gx + 1 >= F - 1:
                for yy in range(gx + 1, gx + 4):              # the leaves over the natural ground out (a crown low over it)
                    if yy <= gr.top(x, z) and b.get(x, yy, z) is None: b.set(x, yy, z, "air")
                outs.append([x, z, float(max(gx + 1, F - 1))]); break
            if k > 0: F -= 1
            for yy in range(F, F + 3):
                if yy <= max(gr.top(x, z), gx) or b.get(x, yy, z) is not None: b.set(x, yy, z, "air")
            for yy in range(gx + 1, F - 1): b.set(x, yy, z, "dirt")
            b.set(x, F - 1, z, "mud_brick_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]" % FACE[(-pp[0] * sd, -pp[1] * sd)])
            if k > 5: outs.append([x, z, float(F)]); break
            k += 1; x += pp[0] * sd; z += pp[1] * sd
    # the walls of the washout and the stair: dirt where the world is not plain earth (the shell of every air cell under the ground)
    airs = set(air)
    for (x, yy, z) in air:
        for (a, e, c) in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
            q = (x + a, yy + e, z + c)
            if q in airs or b.get(*q) is not None or q[1] >= gr.g(q[0], q[2]): continue
            b.set(*q, "dirt" if hsh(*q, 3952) < 0.6 else "coarse_dirt")
    # the hint: gravel and coarse dirt in a ring on the trail round the floor
    ring = []
    for a in (-2, 2):
        for bb in (-1, 0, 1):
            x, z = ab(a, bb)
            if hsh(x, 2, z, 3953) < 0.7: b.set(x, s, z, "gravel" if hsh(x, 3, z, 3954) < 0.5 else "coarse_dirt"); b.set(x, s - 1, z, "dirt"); ring.append([x, z])
    for a in (-1, 0, 1):
        for bb in (-sd,):
            x, z = ab(a, bb)
            if gr.g(x, z) == s and hsh(x, 4, z, 3955) < 0.6: b.set(x, s, z, "coarse_dirt"); ring.append([x, z])
    box = [min(c[0] for c in floor), s, min(c[1] for c in floor), max(c[0] for c in floor), s + 2, max(c[1] for c in floor)]
    return dict(s=s, side=sd, floor=floor, box=box, stair=stair, out=outs, ring=ring, bottom=s - 4)


def build_spores(b, p, gr):
    """3 hollow stumps (a ring of stripped logs 2 high round an empty middle, the vent), mushrooms and dead bushes round them"""
    s = int(p["feet"]) - 1; ab = lambda a, bb: AB(p, a, bb)
    logs = ["stripped_oak_log", "stripped_dark_oak_log", "stripped_spruce_log"]
    vents = []; stumps = []
    for n, (a, bb) in enumerate(p["info"]["stumps"]):
        cx, cz = ab(a, bb); gy = gr.g(cx, cz)
        lg = logs[n % 3]; h = 2 + (1 if hsh(cx, 1, cz, 3960) < 0.4 else 0)
        for da in (-1, 0, 1):
            for db in (-1, 0, 1):
                x, z = cx + da, cz + db
                set_col(b, gr, x, z, gy, "rooted_dirt" if (da, db) == (0, 0) else "coarse_dirt") if gr.g(x, z) != gy else None
                if (da, db) == (0, 0):
                    b.set(x, gy, z, "rooted_dirt")
                    for y in range(gy + 1, gy + h + 1): b.set(x, y, z, "air")
                    continue
                hh = h - (1 if hsh(x, 2, z, 3961) < 0.35 else 0)
                for y in range(gy + 1, gy + hh + 1): b.set(x, y, z, "%s[axis=y]" % lg)
                if hh < h and hsh(x, 3, z, 3962) < 0.6: b.set(x, gy + hh + 1, z, "brown_mushroom")
        vents.append([cx, gy + 1, cz]); stumps.append([cx, gy, cz, h])
    # mushrooms and dead bushes round the stumps (on the ground, not on the trail)
    deco = []
    for (cx, gy, cz, h) in stumps:
        for da in range(-3, 4):
            for db in range(-3, 4):
                x, z = cx + da, cz + db
                if max(abs(da), abs(db)) <= 1 or b.get(x, gr.g(x, z) + 1, z) is not None: continue
                if any(AB(p, a, bb) == (x, z) for a in range(-8, 9) for bb in (-1, 0, 1)): continue
                if gr.top(x, z) > gr.g(x, z) or gr.wet(x, z): continue
                r = hsh(x, 5, z, 3963)
                if r < 0.10: b.set(x, gr.g(x, z) + 1, z, "red_mushroom"); deco.append([x, z])
                elif r < 0.22: b.set(x, gr.g(x, z) + 1, z, "brown_mushroom"); deco.append([x, z])
                elif r < 0.27: b.set(x, gr.g(x, z) + 1, z, "dead_bush"); deco.append([x, z])
    # the gas box: the lanes b -1..0 of the trail (the lane b 1 stays: the way round by the edge, HQ T-039, 4)
    lo = AB(p, -3, -1); hi = AB(p, 3, 0)
    box = [min(lo[0], hi[0]), s, min(lo[1], hi[1]), max(lo[0], hi[0]), s + 2, max(lo[1], hi[1])]
    return dict(s=s, vents=vents, stumps=stumps, box=box, deco=deco, edge=[list(AB(p, a, 1)) for a in range(-4, 5)])


def build_chest(b, p, gr):
    """the wayfarer's chest 3 off the trail (b = 3*sd) by a marker stone (a = 1) with 3 unlit candles on it; T-040 (review T-039): the
    stone is a standing marker 3 high (mossy cobblestone, cobblestone, a mossy cobblestone wall post on top: 2 over the chest's top),
    the candles on the post"""
    s = int(p["feet"]) - 1; ab = lambda a, bb: AB(p, a, bb); ax = tuple(p["ax"]); pp = (-ax[1], ax[0]); sd = p["info"]["side"]
    cx, cz = ab(0, 3 * sd); mx, mz = ab(1, 3 * sd)
    for (x, z) in ((cx, cz), (mx, mz), ab(0, 2 * sd), ab(1, 2 * sd)):
        if gr.g(x, z) != s: set_col(b, gr, x, z, s, "coarse_dirt")
    face = FACE[(-pp[0] * sd, -pp[1] * sd)]
    b.set(cx, s + 1, cz, "chest[facing=%s,type=single,waterlogged=false]{LootTable:\"last_ember:chests/r1/common\"}" % face)
    b.set(mx, s + 1, mz, "mossy_cobblestone"); b.set(mx, s + 2, mz, "cobblestone")
    b.set(mx, s + 3, mz, "mossy_cobblestone_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]")
    b.set(mx, s + 4, mz, "candle[candles=3,lit=false,waterlogged=false]")
    box = [min(cx, mx) - 4, s, min(cz, mz) - 4, max(cx, mx) + 4, s + 3, max(cz, mz) + 4]
    return dict(s=s, chest=[cx, s + 1, cz], stone=[mx, s + 1, mz], candles=[mx, s + 4, mz], box=box, face=face)


# ================================================================ main
def main():
    sp = spots()
    if sp.get("frame_key") and sp["frame_key"] != frame_key(): print("path traps: the frame changed since the search (tools/build/r1_path_traps.py search)")
    grs = grounds()
    b = B("path_traps"); meta = dict(points={}, parts={})
    for k in ORDER:
        p = sp["points"][k]; gr = grs[k]
        if k in P.LAIRS: m = build_lair(b, k, p, gr)
        else: m = dict(tripwire=build_tripwire, scree=build_scree, spores=build_spores, chest=build_chest)[k](b, p, gr)
        m.update(trail=p["trail"], cell=p["cell"], feet=p["feet"], ax=p["ax"])
        meta["points"][k] = m
        r = part_rect(k, p); meta["parts"][k] = dict(rect=list(r), margin=MARGIN)
    # every block inside its part
    rects = [v["rect"] for v in meta["parts"].values()]
    bad = [q for q in b.v if not any(r[0] <= q[0] <= r[2] and r[1] <= q[2] <= r[3] for r in rects)]
    if bad: raise SystemExit("path traps: blocks outside the parts: %s" % bad[:5])
    lit = [(q, s) for q, s in b.v.items() if re.search(r"torch|lantern|glowstone|shroomlight|froglight|lava|sea_lantern|campfire\[.*lit=true|candle\[.*lit=true", s)]
    if lit: raise SystemExit("light in the traps: %s" % lit[:3])
    from connect import connect
    connect(b)
    n = b.write_placements(os.path.join(OUT, "path_traps.txt"))
    for k, v in meta["parts"].items():           # one place per part (r1_check.py places path_traps_<k>: no line in r1_plots.txt, T-037)
        json.dump(v, open(os.path.join(OUT, "path_traps_%s_place.json" % k), "w"))
    import path_traps_dp
    meta["gen"] = path_traps_dp.run(meta)
    meta["blocks"] = n
    json.dump(meta, open(os.path.join(OUT, "path_traps.json"), "w"), ensure_ascii=False,
              default=lambda o: int(o) if isinstance(o, np.integer) else float(o) if isinstance(o, np.floating) else str(o))
    plan_png(meta, b)
    a, bb = meta["points"]["a"], meta["points"]["b"]
    print("path traps: %d blocks; lair a floor %.1f..%.1f air >= %.1f fall %.1f filled %d; lair b floor %.1f..%.1f air >= %.1f fall %.1f filled %d"
          % (n, a["floor_min"], a["floor_max"], a["air_min"], a["fall"], a["filled"], bb["floor_min"], bb["floor_max"], bb["air_min"], bb["fall"], bb["filled"]))


def plan_png(meta, b):
    """the plan of every part (top view, 6 px a block): the cavity (floor shade), pillars, the pit, the chest, the bed, the way out;
    the traps' blocks"""
    from PIL import Image, ImageDraw
    tiles = []
    for k in ORDER:
        r = meta["parts"][k]["rect"]; S = 6
        w, h = (r[2] - r[0] + 1) * S, (r[3] - r[1] + 1) * S
        im = Image.new("RGB", (w, h + 16), (40, 40, 40)); d = ImageDraw.Draw(im)
        cols = {}
        for (x, y, z), s in b.v.items():
            if r[0] <= x <= r[2] and r[1] <= z <= r[3]: cols.setdefault((x, z), []).append((y, s))
        for (x, z), ys in cols.items():
            y, s = max(ys)
            c = (90, 90, 90)
            if "air" in s and len(ys) > 1: c = (160, 150, 130)
            if any(re.search("stairs", q) for _, q in ys): c = (230, 200, 90)
            if any("chest" in q for _, q in ys): c = (220, 40, 40)
            if any("water" in q for _, q in ys): c = (60, 90, 200)
            if any("tripwire" in q for _, q in ys): c = (250, 250, 250)
            if any("leaves" in q for _, q in ys): c = (60, 150, 60)
            if any(re.search("log", q) for _, q in ys): c = (120, 80, 40)
            d.rectangle([(x - r[0]) * S, (z - r[1]) * S + 16, (x - r[0]) * S + S - 1, (z - r[1]) * S + S - 1 + 16], fill=c)
        m = meta["points"][k]
        if k in P.LAIRS:
            for (x, z) in m["hole"]: d.rectangle([(x - r[0]) * S, (z - r[1]) * S + 16, (x - r[0]) * S + S - 1, (z - r[1]) * S + S - 1 + 16], outline=(255, 0, 255))
            bx, by_, bz = m["bed"]; d.ellipse([(bx - r[0]) * S - 8, (bz - r[1]) * S + 8, (bx - r[0]) * S + 8, (bz - r[1]) * S + 24], outline=(255, 60, 60))
        d.text((3, 2), "%s %s %s" % (k, m["trail"], m["cell"]), fill=(255, 255, 255))
        tiles.append(im)
    W = sum(t.width for t in tiles) + 8 * len(tiles); H = max(t.height for t in tiles)
    out = Image.new("RGB", (W, H), (20, 20, 20)); x = 0
    for t in tiles: out.paste(t, (x, 0)); x += t.width + 8
    os.makedirs(os.path.join(ROOT, "docs/reports/T-039"), exist_ok=True)
    out.save(os.path.join(ROOT, "docs/reports/T-039/path_traps_build.png"))
