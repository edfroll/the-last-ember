#!/usr/bin/env python3
"""T-057: the blocks of the living White Silence (Р3): seven polynyas, the chain that leads to the fourth, the patches of powder snow, the Field of the Frozen (its
shapes and poles; the stands are the datapack's), five camps of the scouts, the swords 9..11. Run by tools/build/silence_step.sh.

  python3 tools/build/silence_build.py     -> server/build/r3/silence.txt (tools/blockwriter.sh apply), silence.json (the points and the columns: datapack,
                                              checks, tests, bot, shots), tools/build/silence_swords.json, then silence_dp.run
Only blocks are written, every decision is made from silence_<box>_before.npz (the first scan of each box) and silence_spots.json: a repeat writes the same."""
import hashlib, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import silence_plan as P
from castle_build import PatchMix
from lib import B, h as hsh
from worldblocks import World
AIR = "minecraft:air"; Y1, Y2 = 48, 127; ICE = P.ICE
SOFT = ("air", "cave_air", "water", "snow", "short_grass", "tall_grass", "fern", "large_fern", "bush", "dead_bush", "leaf_litter", "firefly_bush", "vine", "glow_lichen", "bubble_column", "seagrass", "tall_seagrass", "kelp", "kelp_plant")
nm = lambda s: (s or AIR).split("[")[0].split("{")[0].replace("minecraft:", "")
tree = lambda s: nm(s).endswith(("_log", "_wood", "_leaves"))
STRIPE = '{patterns:[{color:"white",pattern:"minecraft:stripe_middle"}]}'                                   # the sign of the Watch (T-056): black, a white stripe
STEEL = PatchMix({"polished_andesite": 60, "andesite": 40}, 5701); RIME = PatchMix({"packed_ice": 70, "blue_ice": 30}, 5702)
GRIP, GUARD = "minecraft:stripped_dark_oak_log[axis=%s]", "minecraft:polished_tuff"
CANVAS = PatchMix({"white_wool": 62, "light_gray_wool": 38}, 5703, 2.0); TROD = PatchMix({"coarse_dirt": 60, "dirt": 25, "gravel": 15}, 5704)
SNOW = "minecraft:snow[layers=%d]"


class Before:
    """the blocks of one box before the first run (server/build/r3/silence_<name>_before.npz; the archive of the world keeps it), as in post_plan.py (T-056)"""
    def __init__(self, name, b):
        f = os.path.join(P.OUT, f"silence_{name}_before.npz"); self.box = b = (*b, Y1, Y2); D = np.load(os.path.join(P.OUT, "ground.npz")); x0, z0 = int(D["x0"]), int(D["z0"])
        key = hashlib.sha1(D["H"][b[1] - z0:b[3] - z0 + 1, b[0] - x0:b[2] - x0 + 1].astype(int).tobytes() + repr(b).encode()).hexdigest()
        if not os.path.exists(f) or str(np.load(f)["key"]) != key:
            W = World(*b); pal = {AIR: 0}; A = np.zeros((Y2 - Y1 + 1, b[3] - b[1] + 1, b[2] - b[0] + 1), np.uint16)
            for (cx, sy, cz), (p, idx) in W.sec.items():
                m = np.array([pal.setdefault(s, len(pal)) for s in p], np.uint16); v = m[np.zeros(4096, np.uint16) if idx is None else idx].reshape(16, 16, 16)
                x, y, z = cx * 16, sy * 16, cz * 16; xa, xb, ya, yb, za, zb = max(x, b[0]), min(x + 15, b[2]), max(y, Y1), min(y + 15, Y2), max(z, b[1]), min(z + 15, b[3])
                if xa <= xb and ya <= yb and za <= zb: A[ya - Y1:yb - Y1 + 1, za - b[1]:zb - b[1] + 1, xa - b[0]:xb - b[0] + 1] = v[ya - y:yb - y + 1, za - z:zb - z + 1, xa - x:xb - x + 1]
            np.savez_compressed(f, a=A, p=np.array(list(pal)), key=np.array(key))
        d = np.load(f); self.a, self.p = d["a"], [str(s) for s in d["p"]]; hard = np.array([nm(s) not in SOFT and not tree(s) and "mushroom" not in s for s in self.p])[self.a]
        self.g = Y2 - np.argmax(hard[::-1], 0); self.g[~hard.any(0)] = -999                                 # the highest block of earth, rock or ice
    def has(self, x, z): b = self.box; return b[0] <= x <= b[2] and b[1] <= z <= b[3]


class W(B):
    def __init__(self, boxes): super().__init__("silence"); self.S = {k: Before(k, b) for k, b in boxes.items()}; self.cols = set()
    def at(self, x, z):
        for s in self.S.values():
            if s.has(x, z): return s
        raise SystemExit(f"out of the boxes: {x} {z}")
    def g(self, x, z): s = self.at(x, z); return int(s.g[z - s.box[1], x - s.box[0]])
    def old(self, x, y, z):
        s = self.at(x, z)
        return s.p[s.a[y - Y1, z - s.box[1], x - s.box[0]]] if Y1 <= y <= Y2 else AIR
    def now(self, x, y, z): return self.v.get((x, y, z)) or self.old(x, y, z)
    def p(self, x, y, z, s): self.v[(x, y, z)] = s.at(x, y, z) if not isinstance(s, str) else (s if ":" in s.split("[")[0].split("{")[0] else "minecraft:" + s); self.cols.add((x, z))
    def solid(self, x, y, z): return nm(self.now(x, y, z)) not in SOFT


# ------------------------------------------------------------------ the ground
def fell(b, cols):
    """the trees whose trunks stand on the columns go whole; the leaves that a standing trunk holds stay. -> trunks felled"""
    s = b.at(*next(iter(cols))); logs = set(); q = [(x, y, z) for x, z in cols for y in range(b.g(x, z) + 1, b.g(x, z) + 25) if nm(b.old(x, y, z)).endswith(("_log", "_wood"))]; n = len({(x, z) for x, _, z in q})
    while q:
        c = q.pop()
        if c in logs: continue
        logs.add(c); q += [(c[0] + i, c[1] + k, c[2] + j) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (0, 1) if s.has(c[0] + i, c[2] + j) and nm(b.old(c[0] + i, c[1] + k, c[2] + j)).endswith(("_log", "_wood"))]
    for c in logs: b.p(*c, AIR)
    done = set()
    for x, y, z in logs:
        for i in range(-4, 5):
            for j in range(-4, 5):
                for k in range(-2, 4):
                    c = (x + i, y + k, z + j)
                    if c in done or not s.has(c[0], c[2]): continue
                    done.add(c); o = b.old(*c)
                    if nm(o) == "snow" and nm(b.old(c[0], c[1] - 1, c[2])).endswith("_leaves"): continue
                    if not nm(o).endswith("_leaves"): continue
                    if any((c[0] + a, c[1] + d, c[2] + e) not in logs and s.has(c[0] + a, c[2] + e) and nm(b.old(c[0] + a, c[1] + d, c[2] + e)).endswith("_log") for a in range(-3, 4) for d in range(-3, 4) for e in range(-3, 4) if abs(a) + abs(d) + abs(e) <= 5): continue
                    b.p(*c, AIR)
                    if nm(b.old(c[0], c[1] + 1, c[2])) == "snow": b.p(c[0], c[1] + 1, c[2], AIR)
    for x, z in {(c[0], c[2]) for c in done}:                     # the snow that lay on the crown lies on the ground now
        g = b.g(x, z)
        if nm(b.now(x, g + 1, z)) == "air" and all(nm(b.now(x, y, z)) == "air" for y in range(g + 1, g + 22)) and (x, g + 1, z) not in b.v and nm(b.old(x, g, z)) not in ("ice", "packed_ice"): b.p(x, g + 1, z, SNOW % 1)
    return n


def level(b, cells, g, surf=None, top=9):
    """the columns to the height g: filled with snow, cut to the rock; nothing over them"""
    for x, z in cells:
        o = b.g(x, z)
        for y in range(o + 1, g): b.p(x, y, z, "minecraft:dirt")
        b.p(x, g, z, surf if surf else ("minecraft:snow_block" if o < g else b.old(x, g, z)))
        for y in range(g + 1, max(o, g) + top):
            if nm(b.now(x, y, z)) != "air": b.p(x, y, z, AIR)


def finish(b):
    """grass under a block that shuts it is dirt, grass under snow is white, all else as the game would have it"""
    for x, y, z in [c for c in b.v if nm(b.v[c]) == "air"]:                                # the snow that lay on what is gone (a leaf over the cut of level())
        if (x, y + 1, z) not in b.v and nm(b.old(x, y + 1, z)) == "snow": b.p(x, y + 1, z, AIR)
    def shuts(s): return nm(s) not in SOFT and not any(k in nm(s) for k in ("fence", "banner", "carpet", "campfire", "chain", "trapdoor", "slab", "tripwire", "leaves"))
    for x, z in sorted(b.cols):
        for y in {q[1] + k for q in [(x, g, z) for g in range(b.g(x, z) - 3, b.g(x, z) + 4)] for k in (0,)}:
            s = b.now(x, y, z)
            if nm(s) != "grass_block": continue
            up = b.now(x, y + 1, z); w = "minecraft:dirt" if shuts(up) else "minecraft:grass_block[snowy=%s]" % ("true" if nm(up) in ("snow", "powder_snow", "snow_block") else "false")
            if w != s: b.p(x, y, z, w)
    import connect
    connect.connect(b)


# ------------------------------------------------------------------ the ice
def polynya(b, n, h, meta):
    x1, z1, x2, z2 = h; ring = [(x, z) for x in range(x1 - 2, x2 + 3) for z in range(z1 - 2, z2 + 3) if not (x1 <= x <= x2 and z1 <= z <= z2)]; cx, cz = (x1 + x2) / 2, (z1 + z2) / 2
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            b.p(x, ICE, z, "minecraft:ice")
            for y in range(b_floor(b, x, z) + 1, ICE): b.p(x, y, z, "minecraft:water[level=0]")
    for x, z in ring: b.p(x, ICE, z, "minecraft:packed_ice")
    for x in range(x1 - 2, x2 + 3):
        for z in range(z1 - 2, z2 + 3):
            for y in range(ICE + 1, ICE + 4):
                if nm(b.now(x, y, z)) != "air": b.p(x, y, z, AIR)
    rays = []
    if n != "P4":                                                 # the hint: rays of blue ice from the edge, the fourth has none
        k = 3 + int(hsh(x1, 0, z1, 57) * 3); a0 = hsh(x1, 1, z1, 57) * 360
        for i in range(k):
            a = math.radians(a0 + 360 / k * i + 20 * (hsh(x1, i, z1, 58) - 0.5)); r = [(int(math.floor(cx + .5 + t / 4 * math.cos(a))), int(math.floor(cz + .5 + t / 4 * math.sin(a)))) for t in range(40)]
            c = list(dict.fromkeys(q for q in r if q in set(ring)))
            for x, z in c: b.p(x, ICE, z, "minecraft:blue_ice")
            rays.append([list(q) for q in c])
    meta["holes"][n] = dict(box=[x1, z1, x2, z2], bed=min(b_floor(b, x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)), rays=rays)
def b_floor(b, x, z):
    y = ICE - 1
    while nm(b.old(x, y, z)) in ("water", "seagrass", "tall_seagrass", "kelp", "kelp_plant", "ice", "bubble_column"): y -= 1
    return y


def chain(b, C, meta):
    meta["chain"] = []
    for i, (x, z, _) in enumerate(C):
        g = b.g(x, z); fell(b, [(x, z)]); q = [p for p in (C[i - 1] if i else [-80, -1010], C[i + 1] if i < 2 else [-22, -1036])]; a = [2 * math.atan2(-(p[0] - x), p[1] - z) for p in q]
        th = math.atan2(sum(map(math.sin, a)), sum(map(math.cos, a))) / 2; r = round(math.degrees(th) / 22.5) % 16      # the cloth across the way, as at the true ones (r3_trails.markers)
        for k in range(1, 6):
            if nm(b.now(x, g + k, z)) not in ("air", "snow"): b.p(x, g + k, z, AIR)
        if i < 2:
            for k in (1, 2, 3): b.p(x, g + k, z, "minecraft:spruce_fence")
            b.p(x, g + 4, z, f"minecraft:red_banner[rotation={r}]")
        meta["chain"].append([x, g, z, r])                                                                        # the third leans: displays (silence_dp.py)


# ------------------------------------------------------------------ the powder snow
def patch(b, p, meta):
    g = b.g(p["x"], p["z"]); C = {(p["x"] + a, p["z"] + c): k for a, c, k in p["cells"]}; fell(b, set(C))
    if any(b.g(*q) != g for q in C): raise SystemExit(f"STOP: a patch of powder snow is not level at {p['x']} {p['z']}: {[(q, b.g(*q)) for q in C if b.g(*q) != g][:4]}")
    N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for (x, z), inner in C.items():
        b.p(x, g, z, "minecraft:powder_snow"); b.p(x, g + 1, z, AIR)
        if inner: b.p(x, g - 1, z, "minecraft:powder_snow")
        y = g - 2 if inner else g - 1
        if not b.solid(x, y, z) or nm(b.now(x, y, z)) in ("gravel", "sand"): b.p(x, y, z, "minecraft:dirt")
        for i, j in N4:
            q = (x + i, z + j)
            for y in ((g, g - 1) if inner else (g,)):
                if q not in C and not b.solid(q[0], y, q[1]): b.p(q[0], y, q[1], "minecraft:dirt")
    for x, z in {(x + i, z + j) for x, z in C for i in (-1, 0, 1) for j in (-1, 0, 1)} - set(C):               # the snow round it a layer higher: a dent
        if nm(b.now(x, b.g(x, z) + 1, z)) in ("air", "snow") and b.g(x, z) == g and nm(b.now(x, g, z)) not in ("ice", "packed_ice"): b.p(x, g + 1, z, SNOW % 2)
    meta["powder"].append(dict(x=p["x"], z=p["z"], g=g, cells=[[x, z, int(k)] for (x, z), k in sorted(C.items())]))


# ------------------------------------------------------------------ the Field
def field(b, F, meta):
    out = meta["field"] = dict(shapes=[], poles=[], bugs=[])
    for x, _, z, bug in F["shapes"]:
        fell(b, [(x, z), (x, z + 1)]); g = b.g(x, z)
        for zz, s in ((z, "minecraft:packed_ice"), (z + 1, "minecraft:gray_concrete")):
            for y in range(b.g(x, zz) + 1, g + 1): b.p(x, y, zz, "minecraft:snow_block")
            for y in (g + 1, g + 2): b.p(x, y, zz, "minecraft:snow_block" if y > g + 1 and zz == z else s)          # the game keeps no layer of snow on packed ice
            b.p(x, g + 3, zz, SNOW % 2)
        if bug: b.p(x, g, z, "minecraft:infested_deepslate[axis=y]"); out["bugs"].append([x, g, z])
        out["shapes"].append([x, g, z])
    for x, _, z, r, broken in F["poles"]:
        fell(b, [(x, z)]); g = b.g(x, z); n = 1 + (x & 1) if broken else 3
        for k in range(1, n + 1): b.p(x, g + k, z, "minecraft:spruce_fence")
        if not broken: b.p(x, g + 4, z, f"minecraft:black_banner[rotation={r}]" + STRIPE)
        out["poles"].append([x, g, z, broken])
    k = {"circle": F["circle"], "stands": F["stands"], "walkers": F["walkers"]}
    for n, q in k.items(): out[n] = [[p[0], b.g(p[0], p[2]), *p[2:]] for p in q]
    fell(b, [(p[0], p[2]) for q in k.values() for p in q])


# ------------------------------------------------------------------ the camps
FACES = ("south", "west", "north", "east")
def camp(b, n, c, meta):
    (ox, g, oz), f = c["o"], c["face"]; t = lambda u, v: tuple(a + d for a, d in zip((ox, oz), P.turn(f, u, v))); foot = [t(u, v) for u in range(-P.CU, P.CU + 1) for v in range(P.CV[0], P.CV[1] + 1)]
    fell(b, foot); level(b, foot, g); back, front = FACES[(f + 2) % 4], FACES[f]; ax = "x" if f in (0, 2) else "z"
    for x, z in {(x + i, z + j) for x, z in foot for i in (-1, 0, 1) for j in (-1, 0, 1)} - set(foot):            # a step round the yard instead of a wall
        o = b.g(x, z)
        if abs(o - g) > 1 and nm(b.now(x, o, z)) not in ("ice", "packed_ice"): level(b, [(x, z)], g + (1 if o > g else -1)); b.p(x, g + (2 if o > g else 0), z, SNOW % 1)
    put = lambda u, y, v, s: b.p(t(u, v)[0], g + y, t(u, v)[1], s)
    for u in range(-P.CU, P.CU + 1):
        for v in range(P.CV[0], P.CV[1] + 1): put(u, 1, v, SNOW % (1 if hsh(u, n, v, 61) < 0.7 else 2))
    # the tent: 7 wide, 5 deep, 4 high; the entrance at v 1
    for v in range(1, 6):
        for u in range(-3, 4):
            top = 4 - abs(u); put(u, top, v, CANVAS); put(u, 0, v, TROD)
            for y in range(1, top): put(u, y, v, CANVAS if v == 5 else AIR)
    put(0, 1, 1, "spruce_fence"); put(0, 2, 1, "spruce_fence"); put(0, 3, 1, "spruce_fence"); put(0, 3, 4, "spruce_fence")
    put(-2, 1, 4, "light_gray_carpet"); put(-1, 1, 4, "white_wool"); put(-1, 1, 3, "light_gray_carpet"); put(-1, 1, 2, "light_gray_carpet"); put(-2, 1, 3, "light_gray_carpet")
    put(2, 1, 3, 'minecraft:barrel[facing=%s,open=false]{LootTable:"last_ember:chests/r3/common"}' % {"south": "west", "north": "east", "west": "north", "east": "south"}[front])
    put(1, 1, 4, "minecraft:stripped_spruce_log[axis=y]")
    # the yard
    put(0, 1, -2, "minecraft:campfire[facing=north,lit=false,signal_fire=false,waterlogged=false]"); put(2, 1, -2, f"minecraft:stripped_spruce_log[axis={'z' if ax == 'x' else 'x'}]")
    rot = {0: 0, 1: 4, 2: 8, 3: 12}[f]; put(4, 1, 0, "spruce_fence"); put(4, 2, 0, "spruce_fence"); put(4, 3, 0, f"minecraft:black_banner[rotation={rot}]" + STRIPE)
    # the sled: two planks on runners; in the fourth camp its nose looks at the Wall (south), in the others away from it
    sx = [(-3, -5), (-2, -5), (-3, -4), (-2, -4), (-3, -3), (-2, -3)]
    for u, v in sx: put(u, 1, v, "minecraft:spruce_slab[type=bottom]")
    nose = -6 if (f == 0) == (n == 4) else -2                                        # v of the runners' tips
    for u in (-3, -2): put(u, 1, nose, "minecraft:spruce_trapdoor[facing=%s,half=bottom,open=true]" % (front if nose == -6 else back))
    x, z = t(-3, -4 if nose == -6 else -4); b.p(x, g + 2, z, "minecraft:light_gray_carpet")
    nx, nz = t(1, 4); sx_, sz_ = t(0, 3); own = {}
    if n == 1: own = dict(poles=[*t(3, -5)])                                            # a bundle of spare posts (displays)
    if n == 2: x, z = t(1, -5); b.p(x, g, z, "minecraft:packed_ice"); [b.p(*q[:1], g + 1, q[1], SNOW % 3) for q in [(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j] if nm(b.now(q[0], g + 1, q[1])) in ("snow", "air")]; b.p(x, g + 1, z, AIR); own = dict(sentry=[x, g, z])
    if n == 4: pass
    meta["camps"][n] = dict(o=[ox, g, oz], face=f, note=dict(x=nx + .5, y=g + 2, z=nz + .5, yaw=[0, 90, 180, 270][f], stand=[sx_, g + 1, sz_]), fire=[*t(0, -2)], tent=[*t(1, 3)], yard=[*t(0, -4)], barrel=[*t(2, 3)], shot=[*t(1, -11)], **own)


def camp_extra(b, J, meta):
    """what lies outside of the square of a camp: the plank on the river (3), the cord up the slope (5)"""
    # 3: a plank over the ice of the river north of the camp, a pole and a rope to it
    c = meta["camps"][3]; x0 = c["o"][0] + 6; z = next(z for z in range(c["o"][2] - 8, -1044, -1) if b.g(x0, z) == ICE and nm(b.old(x0, ICE, z)) in ("ice", "packed_ice"))
    for k in range(-1, 5): b.p(x0, b.g(x0, z - k) + 1, z - k, "minecraft:spruce_slab[type=bottom]")
    g = b.g(x0 + 2, z + 3); b.p(x0 + 2, g + 1, z + 3, "spruce_fence"); b.p(x0 + 2, g + 2, z + 3, "spruce_fence"); c["plank"] = [x0, z]; c["pole"] = [x0 + 2, g, z + 3]; c["rope"] = [[x0 + 2.5, g + 2.6, z + 3.5], [x0 + .5, ICE + 1.55, z - 1.5]]
    # 5: the cord with hooks goes up the slope to the south-east and ends
    c = meta["camps"][5]; ox, g0, oz = c["o"]; best = None
    for a in range(0, 360, 5):
        q = [(round(ox + (7 + k) * math.cos(math.radians(a))), round(oz + (7 + k) * math.sin(math.radians(a)))) for k in range(17)]; hs = [b.g(*p) for p in q]
        if any(abs(u - v) > 3 for u, v in zip(hs, hs[1:])): continue
        w = hs[-1] - hs[0] - 0.4 * sum(max(0, u - v) for u, v in zip(hs, hs[1:]))
        if best is None or w > best[0]: best = (w, q, hs, a)
    if not best or best[2][-1] - best[2][0] < 3: raise SystemExit(f"STOP: no slope for the cord of camp 5: {best}")
    q, hs = best[1], best[2]; c["cord"] = [[q[i][0] + .5, (max(hs[max(i - 3, 0):i + 3]) + 1.9) if i else hs[0] + 1.3, q[i][1] + .5] for i in (0, 2, 6, 10, 14, 16)]; print("the cord of camp 5: azimuth", best[3], "up", best[2][-1] - best[2][0])


# ------------------------------------------------------------------ the swords
def sword_up(b, cx, cz, high, cloak, meta, n):
    """a sword driven into the ground: `high` blocks over it; its flat to the south and north"""
    fell(b, [(x, z) for x in range(cx - 4, cx + 5) for z in range(cz - 1, cz + 2)]); g = min(b.g(x, cz) for x in range(cx - 1, cx + 2)); y0 = g + 1; top = y0 + high - 1; gy = top - 5
    for x in range(cx - 1, cx + 2):
        for y in range(g - 2, gy): b.p(x, y, cz, RIME if hsh(x, y // 2, cz, 63) < 0.16 else STEEL)
    for x in range(cx - 4, cx + 5): b.p(x, gy, cz, GUARD)
    for x, d in ((cx - 4, "east"), (cx + 4, "west")): b.p(x, gy - 1, cz, f"minecraft:polished_tuff_stairs[facing={d},half=top,shape=straight]")
    for z, d in ((cz - 1, "south"), (cz + 1, "north")):
        for x in range(cx - 1, cx + 2): b.p(x, gy, z, f"minecraft:polished_tuff_stairs[facing={d},half={'bottom' if x == cx else 'top'},shape=straight]")
    for y in range(gy + 1, top - 1): b.p(cx, y, cz, GRIP % "y")
    b.p(cx, top - 1, cz, GUARD); b.p(cx, top, cz, "minecraft:polished_tuff_slab[type=bottom]")
    for x in range(cx - 4, cx + 5):
        if x != cx: b.p(x, gy + 1, cz, SNOW % (1 + (x & 1)))
    if cloak:                                                    # a frozen cloak on the grip: banners on its two sides and under the guard
        b.p(cx - 1, gy + 3, cz, "minecraft:gray_wall_banner[facing=west]"); b.p(cx + 1, gy + 3, cz, "minecraft:gray_wall_banner[facing=east]"); b.p(cx, gy + 3, cz + 1, "minecraft:gray_wall_banner[facing=south]")
        b.p(cx - 2, gy - 1, cz + 1, "minecraft:gray_wall_banner[facing=south]") if False else None
    r = 3 if cloak else 2                                        # the drift round it
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 4, cz + 5):
            d = math.hypot((x - cx) / 1.4, z - cz); k = r * (1 - d / 3.6) + 0.5 * (hsh(x, 0, z, 64) - .5); gg = b.g(x, z); lay = int(max(0, k) * 8)
            if d > 3.6 or lay < 1 or z > P.ZMAX or (x, gg + 1, z) in b.v and nm(b.v[(x, gg + 1, z)]) != "snow": continue
            for i in range(lay // 8): b.p(x, gg + 1 + i, z, "minecraft:snow_block") if nm(b.now(x, gg + 1 + i, z)) in ("air", "snow") else None
            q = (x, gg + 1 + lay // 8, z)
            if nm(b.now(*q)) in ("air", "snow"): b.p(*q, SNOW % max(1, lay % 8))
    meta["swords"][n] = dict(x=cx, z=cz, y=[y0, top], guard=gy)
def sword_flat(b, x0, z0, meta):
    """the eleventh lies under the ice of the river: the blade 13 at y 61 to the east, the guard, the grip comes out of the ice, 18 in all. The clear ice is
    only over the sword: 3/4 of its colour covers what lies under it, and in a wide window the blade was not to be seen; packed ice around draws the outline"""
    y = ICE - 1; box = (x0 + 4, z0 - 3, x0 + 18, z0 + 3); blade = [(x, z) for x in range(x0 + 5, x0 + 18) for z in range(z0 - 1, z0 + 2) if x < x0 + 16 or z == z0]; guard = [(x0 + 4, z) for z in range(z0 - 3, z0 + 4)]
    for x in range(box[0], box[2] + 1):
        for z in range(box[1], box[3] + 1):
            if b_floor(b, x, z) > y - 1: raise SystemExit(f"STOP: the river is too shallow for sword 11 at {x} {z}")
            b.p(x, ICE, z, "minecraft:ice" if (x, z) in blade + guard else "minecraft:packed_ice"); b.p(x, ICE + 1, z, AIR)
    for x in range(box[0] - 1, box[2] + 2):
        for z in (box[1] - 1, box[3] + 1): b.p(x, ICE, z, "minecraft:packed_ice")
    for z in range(box[1], box[3] + 1): b.p(box[2] + 1, ICE, z, "minecraft:packed_ice"); b.p(box[0] - 1, ICE, z, "minecraft:packed_ice")
    for x, z in blade: b.p(x, y, z, STEEL)
    for x, z in guard: b.p(x, y, z, GUARD)
    b.p(x0 + 3, y, z0, GRIP % "x"); b.p(x0 + 3, ICE, z0, GRIP % "x"); b.p(x0 + 2, ICE, z0, GRIP % "x"); b.p(x0 + 2, ICE + 1, z0, GRIP % "x"); b.p(x0 + 1, ICE + 1, z0, GRIP % "x"); b.p(x0, ICE + 1, z0, GUARD); b.p(x0, ICE + 2, z0, "minecraft:polished_tuff_slab[type=bottom]")
    b.p(x0 + 1, ICE + 2, z0, SNOW % 1); b.p(x0, ICE, z0, "minecraft:packed_ice"); b.p(x0 + 1, ICE, z0, "minecraft:packed_ice"); meta["swords"][11] = dict(x=x0, z=z0, y=[y, ICE + 2], glass=list(box), strips=[box[1] - 1, box[3] + 1])


def swords(b, meta):
    sx, sz = P.SWORDS[9]; sword_up(b, sx, sz, 14, True, meta, 9); sword_up(b, *P.SWORDS[10], 16, False, meta, 10); sword_flat(b, *P.SWORD11, meta); out = {}
    def top(x, z):                                               # the snow under a sheet of paper
        g = b.g(x, z) + 1
        while nm(b.now(x, g, z)) in ("snow_block", "packed_ice"): g += 1
        s = b.now(x, g, z); return g + (int(s.split("layers=")[1].split("]")[0]) / 8 if nm(s) == "snow" else 0)
    def one(n, note, yaw, stand, echo, ghosts):
        f = lambda x, z: math.floor(top(math.floor(x), math.floor(z))); out[str(n)] = {"note": {"x": note[0] + .5, "y": top(*note), "z": note[1] + .5, "yaw": yaw, "stand": [stand[0], f(*stand) + 1 if top(*stand) % 1 > .5 else f(*stand), stand[1]]},
            "echo": {"x": echo[0], "y": f(*echo), "z": echo[1]}, "ghosts": [[x, f(x, z), z] for x, z in ghosts]}
    one(9, (sx + 6, sz + 4), 20, (sx + 6, sz + 6), (sx + 3, sz + 5), [(sx - 2.5, sz + 6.5), (sx + 1.5, sz + 7.0)]); x, z = P.SWORDS[10]
    one(10, (x + 3, z + 3), -30, (x + 4, z + 4), (x, z + 4), [(x - 2.5, z + 3.5), (x + 2.5, z - 3.0), (x - 3.0, z - 2.5)]); x, z = P.SWORD11
    one(11, (x - 1, z + 3), 60, (x - 2, z + 4), (x, z + 2), [(x - 3.5, z + 0.5), (x + 9.5, z + 6.5)])
    json.dump({"swords": out}, open(os.path.join(P.ROOT, "tools/build/silence_swords.json"), "w"), indent=1); meta["sword_points"] = out


# ------------------------------------------------------------------ all of it
def build():
    J = P.load(); b = W(P.boxes(J)); meta = dict(holes={}, powder=[], camps={}, swords={}, lights=J["lights"], boxes=P.boxes(J))
    for n, h in J["holes"].items(): polynya(b, n, h, meta)
    chain(b, J["chain"], meta)
    for p in J["powder"]: patch(b, p, meta)
    field(b, J["field"], meta)
    for n, c in J["camps"].items(): camp(b, int(n), c, meta)
    camp_extra(b, J, meta); swords(b, meta); finish(b)
    b.v = {q: s for q, s in b.v.items()}; bad = [q for q in b.v if q[2] > P.ZMAX or not Y1 <= q[1] <= Y2]
    if bad: raise SystemExit(f"south of z {P.ZMAX} or out of the scan: {bad[:5]}")
    meta["cols"] = sorted({(q[0], q[2]) for q, s in b.v.items()}); return b, meta


def main():
    if P.stops(): raise SystemExit("STOP: silence_plan.py")
    b, meta = build(); b.write_placements(os.path.join(P.OUT, "silence.txt")); json.dump(meta, open(os.path.join(P.OUT, "silence.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P.picture(); print(f"silence: {len(b.v)} blocks in {len(meta['cols'])} columns, {len(meta['powder'])} patches, {len(meta['field']['shapes'])} shapes, {len(meta['camps'])} camps")
    if "--blocks" in sys.argv: return
    import silence_dp; silence_dp.run(json.loads(json.dumps(meta)))


if __name__ == "__main__": main()
