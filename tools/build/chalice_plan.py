#!/usr/bin/env python3
"""T-046: the Chalice of Two Waters (Р2, Altar II): every number of the place on the frame of T-041 (ground.npz). Read by chalice_build.py (the
blocks), chalice_dp.py (datapack), chalice_check.py, chalice_routes.py. y of a floor = its block; feet = floor + 1.

  python3 tools/build/chalice_plan.py        the stop conditions of HQ and docs/reports/T-046/chalice_plan.png (top view, section, the stair)"""
import hashlib, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worldblocks import World
from castle_build import PatchMix, vnoise3
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "server/build/r2")
AIR = "minecraft:air"; WATER = "minecraft:water[level=0]"
BOX = (-988, -206, -932, -164, 80, 180)            # x1 z1 x2 z2 y1 y2; the same x and z in chalice_step.sh. y up to 180: the mountain over the ledge is 167 high
D = np.load(os.path.join(OUT, "ground.npz")); GH = D["H"].astype(int); X0, Z0 = int(D["x0"]), int(D["z0"])
KEY = hashlib.sha1(D["H"].astype(int).tobytes() + D["W"].astype(int).tobytes() + D["kind"].astype(int).tobytes()).hexdigest()
def gh(x, z): return int(GH[z - Z0, x - X0])


class Before:
    """the blocks of a box before the first run of its step on this frame (kept in <name>_before.npz)"""
    def __init__(self, name="chalice", box=BOX):
        f = os.path.join(OUT, name + "_before.npz"); b = self.box = box
        if not os.path.exists(f) or str(np.load(f)["key"]) != KEY:
            W = World(*b[:4]); pal = {}; A = np.zeros((b[5] - b[4] + 1, b[3] - b[1] + 1, b[2] - b[0] + 1), np.uint16)
            for y in range(A.shape[0]):
                for z in range(A.shape[1]):
                    for x in range(A.shape[2]): A[y, z, x] = pal.setdefault(W.get(x + b[0], y + b[4], z + b[1]) or AIR, len(pal))
            np.savez_compressed(f, a=A, p=np.array(list(pal)), key=np.array(KEY))
        d = np.load(f); self.a, self.p = d["a"], [str(s) for s in d["p"]]
    def inside(self, x, y, z): b = self.box; return b[0] <= x <= b[2] and b[1] <= z <= b[3] and b[4] <= y <= b[5]
    def get(self, x, y, z):
        if not self.inside(x, y, z): return None
        return self.p[self.a[y - self.box[4], z - self.box[1], x - self.box[0]]]


# ------------------------------------------------------------------ the platform, the pit, the chalice
CX, CZ, F = -958, -191, 108                        # the centre; F = the floor of the platform (feet 109)
CUT = (-968, -201, -949, -181)                     # inside it everything over F goes; the wall behind stands at z -202
def rr(x, z): return math.hypot(x - CX, z - CZ)
PIT_R, PIT_Y = 7, 103                              # the pit: r 7, its floor
def pit(x, z):
    """r 7 at its four ends; the cells (6, 3) and (3, 6) stay floor: with them the pedestals would leave one block between two corners"""
    a, b = sorted((abs(x - CX), abs(z - CZ))); return math.hypot(a, b) <= 6.65 or (b == PIT_R and a <= 1)
def rim(x, z): return not pit(x, z) and any(pit(x + i, z + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
def bowl(x, z): return rr(x, z) <= 4.9
def inner(x, z): return rr(x, z) <= 3.9
BOTTOM = 107
LEGS = [(-959, -188), (-962, -193), (-955, -193)]  # 2x2 from here to +1 +1, y 104..106
STEP = (-958, -188)                                # the half step inside the chalice at its southern side
XL, XD = -961, -955                                # the light and the dark channel
SOURCES, LIDS, PLUG, SPOUT = (-201, -200, -199), (-200, -199), (-198, -197, -196), (-195, -194)
JET = (XL, 120, -202)                              # the source of the light water inside the crack
SLIT = (-956, 109, -204, -954, 111, -202)
PEDS = [("drop_source", -966, -195, "light", "Она капала тысячу лет. Ладони подставили только вы."), ("shell_sea_gods", -966, -187, "light", "Море ничего не отдаёт само."),
        ("stone_black_water", -950, -195, "dark", "Кто его нёс, шёл всё медленнее. Донёс."), ("anchor_drowned", -950, -187, "dark", "Четверо держали. Больше никто не держит.")]
# ------------------------------------------------------------------ the stair in the rock (T-046, 2): floor blocks
FLIGHT1 = dict(x=(-943, -942), z=(-183, -200), y=85, face="north")
TURN = (-947, -203, -942, -201, 102)
FLIGHT2 = dict(x=(-947, -946), z=(-200, -195), y=103, face="south")
TOP = (-947, -194, -946, -190, 108); DOOR = (-948, -192, -191); VAULT = 3
WINDOW = (-946, 110, -189)                         # the window of the upper landing: x, y of its lower cell (two high), the first cell of the slot south
TRAIL_END = (-936, -171)


def stair():
    """{(x, z): (y of the floor block, facing or None)} of the whole way in the rock"""
    c = {}
    for f in (FLIGHT1, FLIGHT2):
        d = 1 if f["z"][1] > f["z"][0] else -1
        for i, z in enumerate(range(f["z"][0], f["z"][1] + d, d)):
            for x in range(f["x"][0], f["x"][1] + 1): c[(x, z)] = (f["y"] + i, f["face"])
    for x1, z1, x2, z2, y in (TURN, TOP, (DOOR[0], DOOR[1], DOOR[0], DOOR[2], TOP[4])):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1): c[(x, z)] = (y, None)
    return c
def hollow():
    """every air cell of the stair (over its floor, VAULT high)"""
    return {(x, yy, z) for (x, z), (y, _) in stair().items() for yy in range(y + 1, y + 1 + VAULT)}
def window():
    """the cells of the slot of the window, to the open air"""
    x, y, z = WINDOW; out = []
    while gh(x, z) >= y: out.append((x, z)); z += 1
    return out
def ground(x, z):
    """the floor after the cut"""
    g = gh(x, z); return min(g, F) if CUT[0] <= x <= CUT[2] and CUT[1] <= z <= CUT[3] else g
def ledge():
    """the cells of the platform: level F, reached from the middle of its southern half"""
    q = [(-958, -182)]; seen = set(q)
    while q:
        x, z = q.pop()
        for c in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if c not in seen and ground(*c) == F and BOX[0] < c[0] < BOX[2] and c[1] < BOX[3]: seen.add(c); q.append(c)
    return seen
def edge(L):
    """the outermost cells of the platform over the valley"""
    return {(x, z) for x, z in L if any((x + i, z + j) not in L and ground(x + i, z + j) < F for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


LAKE = [(-961, 38, -271, -930, 77, -187), (-937, 72, -188, -930, 89, -184), (-937, 51, -186, -930, 77, -177)]      # the zones black_lake_* (T-043), their western part
def lake_cells():
    """the cavities of T-043 that can come near: air and water of the world inside its zones"""
    out = []
    for x1, y1, z1, x2, y2, z2 in LAKE:
        W = World(x1, max(z1, -216), x2, z2)
        out += [(x, y, z) for x in range(x1, x2 + 1) for z in range(max(z1, -216), z2 + 1) for y in range(y1, y2 + 1) if (W.get(x, y, z) or AIR).split("[")[0] in (AIR, "minecraft:cave_air", "minecraft:water")]
    return np.array(out)
def near(cells, Q):
    """the least Chebyshev distance - 1 = the blocks of rock between two sets of cells"""
    best = 99
    for c in cells: best = min(best, int(np.abs(Q - np.array(c)).max(1).min()) - 1)
    return best


def walk_width(block):
    """the way round the pit: (the least number of free cells between the pit and what stands behind, along the row or the column that
    looks from the centre; the least gap in blocks between a corner of the pit and a corner of an obstacle). A half slab of the rim counts
    as free: half a step. `block`: cells of parapet, pedestals, candles; the open water of the channels is asked on the lids (z -200, -199)"""
    L = ledge(); free = {c for c in L if not pit(*c) and c not in block}; best = (99, None); P_ = [(x, z) for x in range(CX - 7, CX + 8) for z in range(CZ - 7, CZ + 8) if pit(x, z)]
    for x, z in P_:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if pit(x + i, z + j) or (abs(x - CX) if i else abs(z - CZ)) < (abs(z - CZ) if i else abs(x - CX)): continue
            n = 1; c = (x + i, z + j); k = 0
            while (c[0] + i * k, c[1] + j * k) in free: k += 1
            best = min(best, (k, c))
    solid = [c for c in {(x + i, z + j) for x, z in free for i in (-1, 0, 1) for j in (-1, 0, 1)} - free if not pit(*c)]
    gap = min((math.hypot(max(abs(a - x) - 1, 0), max(abs(b - z) - 1, 0)), (a, b)) for a, b in solid for x, z in P_ if rim(x, z) or True)
    return best, gap


def checks(block=(), out=print):
    bad = []; H = hollow(); S = stair()
    def rep(ok, t): bad.append(t) if not ok else None; out(("  ok   " if ok else "  STOP ") + t)
    r = min(gh(x, -202) for x in range(CUT[0], CUT[2] + 1)) - F; rep(r >= 40, "the wall behind: %d..%d high (>= 40)" % (r, max(gh(x, -202) for x in range(CUT[0], CUT[2] + 1)) - F))
    # the rock over the vault and beside the stair: 3, next to the entrance and to the wall of the platform 1
    over = min(gh(x, z) - (y + VAULT) for (x, z), (y, _) in S.items() if z <= -185 and x <= -942 and x != DOOR[0]); e = min(gh(x, z) - (y + VAULT) for (x, z), (y, _) in S.items() if z > -185)
    rep(over >= 3, "rock over the vault: %d (>= 3)" % over); rep(e >= 1, "over the entrance: %d (>= 1)" % e)
    slot = {(x, WINDOW[1] + k, z) for x, z in window() for k in (0, 1)}
    def side(cells):
        m = 99
        for x, y, z in cells:
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if z >= -185 and j > 0: continue                                # the mouth itself
                k = 1
                while k < 5 and (x + i * k, y, z + j * k) not in H and ground(x + i * k, z + j * k) >= y and (x + i * k, y, z + j * k) not in slot: k += 1
                if (x + i * k, y, z + j * k) in H or (x + i * k, y, z + j * k) in slot: continue
                m = min(m, k - 1)
        return m
    wall = {c for c in H if c[0] <= -946 and c[1] > F - 3}; ent = {c for c in H if c[2] >= -184}
    m = side(H - wall - ent); rep(m >= 3, "rock beside the stair: %d (>= 3)" % m)
    w1 = min(1 if (x - 1, z) not in S else 9 for x, y, z in wall if x == -947); rep(w1 >= 1, "between the stair and the platform: %d (>= 1)" % w1); m = side(ent); rep(m >= 1, "beside the entrance: %d (>= 1)" % m)
    ln = [(x, y, z) for (x, z) in window() for y in (WINDOW[1], WINDOW[1] + 1)]; rep(1 <= len(window()) <= 6, "the window: a slot %d deep" % len(window()))
    Q = lake_cells(); rep(near(H, Q[(Q[:, 0] >= -937) & (Q[:, 1] > 50) & (Q[:, 2] > -192)]) >= 5, "rock to the stair of the Black Lake: %d (>= 5)" % near(H, Q[(Q[:, 0] >= -937) & (Q[:, 2] > -192)]))
    rep(near(H, Q[Q[:, 2] <= -192]) >= 8, "to the vault of its cave: %d (>= 8)" % near(H, Q[Q[:, 2] <= -192]))
    p = [(x, PIT_Y, z) for x in range(CX - 7, CX + 8) for z in range(CZ - 7, CZ + 8) if pit(x, z)] + [(x, F, z) for x in range(CUT[0], CUT[2] + 1) for z in range(CUT[1], CUT[3] + 1)]
    rep(near(p, Q) >= 5, "the pit and the cut to the caves of T-043: %d (>= 5)" % near(p, Q))
    if block:
        (n, at), (g, q) = walk_width(set(map(tuple, block))); rep(n >= 2 and g >= 1.4, "round the pit: %d cells at the narrowest %s (>= 2), %.2f between two corners at %s" % (n, at, g, q))
    if bad: raise SystemExit("STOP (HQ): " + "; ".join(bad))


COLOR = [("water", (90, 150, 220)), ("light_blue", (120, 190, 235)), ("black", (30, 26, 34)), ("tinted", (45, 35, 50)), ("prismarine", (100, 170, 155)), ("quartz", (236, 230, 222)), ("calcite", (223, 224, 220)), ("diorite", (188, 188, 190)), ("basalt", (72, 72, 78)), ("deepslate", (70, 70, 76)), ("moss", (95, 115, 50)),
         ("tuff", (108, 109, 102)), ("andesite", (136, 136, 137)), ("lantern", (250, 190, 90)), ("candle", (250, 220, 140)), ("iron", (200, 200, 205)), ("grass", (110, 140, 80)), ("dirt", (134, 96, 67)), ("stone", (125, 125, 125)), ("gravel", (130, 126, 124)), ("fence", (120, 90, 55))]
def colour(s): n = s.split("[")[0]; return next((c for k, c in COLOR if k in n), (180, 180, 180))


def picture(v, S):
    from PIL import Image, ImageDraw
    now = lambda x, y, z: v.get((x, y, z)) or S.get(x, y, z) or AIR; k = 9; sky = (225, 235, 245)
    def view(w, h, f):
        I = np.zeros((h, w, 3), np.uint8)
        for j in range(h):
            for i in range(w): I[j, i] = f(i, j)
        return Image.fromarray(I).resize((w * k, h * k), 0)
    def top(i, j):
        x, z = -974 + i, -206 + j
        for y in range(BOX[5], BOX[4] - 1, -1):
            s = now(x, y, z)
            if s != AIR: c = np.array(colour(s), float); return np.clip(c * (0.62 + 0.38 * min(1, y / F)) if y <= F + 2 else c * 0.35 + 60, 0, 255).astype(int) if y > F + 4 or y <= F else c.astype(int)
        return sky
    cell = lambda x, y, z: sky if now(x, y, z) == AIR else colour(now(x, y, z))
    T = view(44, 40, top); A = view(40, 62, lambda i, j: cell(-958, 160 - j, -206 + i)); C = view(40, 30, lambda i, j: cell(-961, 126 - j, -206 + i))
    # the stair unrolled: flight 1 (x -943), the turning landing (z -202), flight 2 (x -947)
    way = [(-943, z) for z in range(-178, -202, -1)] + [(x, -202) for x in range(-944, -948, -1)] + [(-947, z) for z in range(-201, -186)]
    U = view(len(way), 44, lambda i, j: cell(way[i][0], 124 - j, way[i][1]))
    W = Image.new("RGB", (max(T.width + A.width + 30, U.width + C.width + 30), max(T.height, A.height) + max(U.height, C.height) + 70), "white"); d = ImageDraw.Draw(W)
    W.paste(T, (0, 18)); d.text((4, 3), "top view x -974..-931 z -206..-167 (north up)", fill="black"); W.paste(A, (T.width + 20, 18)); d.text((T.width + 24, 3), "section x -958, z -206..-167, y 99..160", fill="black"); y = max(T.height, A.height) + 40
    W.paste(U, (0, y)); d.text((4, y - 14), "the stair unrolled: flight 1 (x -943) | landing (z -202) | flight 2 (x -947), y 81..124", fill="black"); W.paste(C, (U.width + 20, y)); d.text((U.width + 24, y - 14), "section x -961: the light channel, y 97..126", fill="black")
    p = os.path.join(ROOT, "docs/reports/T-046/chalice_plan.png"); os.makedirs(os.path.dirname(p), exist_ok=True); W.quantize(96).save(p, optimize=True)


if __name__ == "__main__":
    import chalice_build; b, m = chalice_build.build(); checks(m["blocked"])
    if "--check" not in sys.argv: picture(b.v, b.S)
