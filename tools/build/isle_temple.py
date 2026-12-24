#!/usr/bin/env python3
"""T-047: the blocks of the Sunken Temple (Р2): one mass of 57 x 57 on the floor of the sea with ways cut into it by isle_maze.json, the hall
under the dome, the throne, the gold room, four rooms with air over the ways, the facade with two giants. Called by isle_build.build."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import isle_gods as GODS, isle_maze as MZ, isle_plan as P
from isle_plan import AIR, WATER, SEA, gh
from castle_build import PatchMix, vnoise3
from lib import h as hsh
OUTER = PatchMix({"prismarine_bricks": 40, "dark_prismarine": 32, "prismarine": 22, "dead_tube_coral_block": 3, "dead_brain_coral_block": 3}, 4740)
MID = PatchMix({"prismarine_bricks": 56, "prismarine": 38, "dead_brain_coral_block": 6}, 4741); LOW = PatchMix({"dark_prismarine": 90, "dead_tube_coral_block": 10}, 4742); PAVE = PatchMix({"dark_prismarine": 58, "prismarine_bricks": 30, "prismarine": 12}, 4743)
BR, DK, PR, LAMP, GOLD = "minecraft:prismarine_bricks", "minecraft:dark_prismarine", "minecraft:prismarine", "minecraft:sea_lantern", "minecraft:gold_block"
def st(kind, face, half="bottom", wl=True): return "minecraft:%s[facing=%s,half=%s,shape=straight,waterlogged=%s]" % (kind, face, half, "true" if wl else "false")
X1, Z1 = P.T1; X2, Z2 = P.T2; F = P.TFL; CX, CZ = P.HC; Y1, Y2 = MZ.Y1, MZ.Y2
NOTE = ["Нас трое. Воздуха тут на двоих. Я самый старший, своё уже рассказал.", "Лодку поставьте, как была. Вёсла крест-накрест, чтобы он на берегу не подумал, что мы торопились."]
NDOOR2 = (P.WX[0], 39, 40, P.WX[1], 43, 40)                                        # the second leaf of the northern way: between the module before the hall and the gate room


def room(k):
    """inside of the room with air k: x1 z1 x2 z2"""
    n, _ = P.POCKETS[k]; x, z = MZ.way(n[0]), MZ.waz(n[1]); return (x[0] - 1, z[0] - 1, x[1] + 1, z[1] + 1)


def top(x, z):
    """the highest block of the mass"""
    d = min(x - X1, X2 - x, z - Z1, Z2 - z); t = min(51, 45 + d * 6 // 16); r = math.hypot(x - CX, z - CZ)
    if r <= 14: t = max(t, 51 + round(9.4 * math.sqrt(1 - (r / 14.2) ** 2) - 0.45))
    if P.HX1 - 1 <= x <= P.HX2 + 1 and P.HZ1 - 1 <= z <= P.HZ2 + 1: t = max(t, 52)
    for k in range(4):
        a = room(k)
        if a[0] - 1 <= x <= a[2] + 1 and a[1] - 1 <= z <= a[3] + 1: t = max(t, 50)
    if abs(x - CX) <= 5 and z <= Z1 + 8: t = max(t, 51 - max(0, abs(x - CX) - 3))
    return min(t, 60)


def vault(x, z):
    """the highest free cell of the hall"""
    r = math.hypot(x - CX, z - CZ); return 51 if r >= 11.6 else 51 + int(5.7 * math.sqrt(1 - (r / 11.8) ** 2))


def temple(b, meta, write):
    b_ = b.p; bx = P.BOXES["isle_temple"]; E = [tuple(map(tuple, e)) for e in P.MAZE["edges"]]; holes = [h for _, h in P.POCKETS]; C = MZ.cells(E, holes); gx = P.WX
    for x in range(gx[0], gx[1] + 1):                                              # the straight way north, opened by the end of the fight
        for z in (38, 39, 41, 46):
            for y in range(Y1, Y2 + 1): C.add((x, y, z))
    H = set()
    for x in range(P.HX1, P.HX2 + 1):
        for z in range(P.HZ1, P.HZ2 + 1):
            if not P.corner(x, z):
                for y in range(F + 1, vault(x, z) + 1): H.add((x, y, z))
    col = {(cx + i, cz + j) for cx, cz in P.COLUMNS for i in (0, 1) for j in (0, 1)}; H = {q for q in H if (q[0], q[2]) not in col}
    G = {(x, y, z) for x in range(P.GOLD[0], P.GOLD[2] + 1) for z in range(P.GOLD[1], P.GOLD[3] + 1) for y in range(39, 45)}; N = {(nx + i, y, nz + j) for nx, nz, _ in P.NICHES for i in (0, 1) for j in (-1, 0, 1) for y in (41, 42, 43)}
    R = {(x, y, z) for k in range(4) for a in (room(k),) for x in range(a[0], a[2] + 1) for z in range(a[1], a[3] + 1) for y in (46, 47, 48)}
    open_ = C | H | G | N; T = {(x, z): top(x, z) for x in range(X1, X2 + 1) for z in range(Z1, Z2 + 1)}
    # panels between the pilasters of the outer walls
    def panel(x, y, z):
        if not 40 <= y <= 43: return False
        if z in (Z1, Z2) and 2 <= (x - X1) % 8 <= 6 and not (z == Z1 and abs(x - CX) <= 6): return True
        return x in (X1, X2) and 2 <= (z - Z1) % 8 <= 6
    for (x, z), t in T.items():
        for y in range(F, t + 1):
            q = (x, y, z)
            if q in R: b_(*q, AIR)
            elif q in open_: b_(*q, WATER)
            elif panel(*q): b_(*q, WATER)
            elif y == F: b_(*q, PAVE)
            elif y == t: b_(*q, OUTER if t < 52 else BR)
            elif any((x + i, y, z + j) in open_ for i in (-1, 0, 1) for j in (-1, 0, 1)): b_(*q, LOW if y == F + 1 or y in (47, 48) else DK if y == 44 else MID)
            elif (x, y - 1, z) in open_: b_(*q, DK if (x + z) % 4 else BR)
            elif x in (X1, X2) or z in (Z1, Z2): b_(*q, BR if (x - X1) % 8 in (0, 1, 7) and z in (Z1, Z2) or (z - Z1) % 8 in (0, 1, 7) and x in (X1, X2) or y == 45 else LOW if y < 40 else OUTER)
            else: b_(*q, OUTER)
        for y in range(max(t, gh(x, z)) + 1 if t < gh(x, z) else t + 1, SEA + 1):       # clear water over the roof (what grew there stood on the floor)
            if b.S.get(x, y, z) != WATER: b_(x, y, z, WATER)
    # the dome: every step of it is a stair towards the middle; a rib over each axis
    for (x, z), t in T.items():
        r = math.hypot(x - CX, z - CZ)
        if r > 14.5 or t < 52: continue
        dx, dz = x - CX, z - CZ; f = ("west" if dx > 0 else "east") if abs(dx) >= abs(dz) else ("north" if dz > 0 else "south"); o = (1 if dx > 0 else -1, 0) if abs(dx) >= abs(dz) else (0, 1 if dz > 0 else -1)
        if T.get((x + o[0], z + o[1]), 0) < t: b_(x, t, z, st("prismarine_brick_stairs", f))
        elif dx == 0 or dz == 0: b_(x, t, z, DK)
    for (x, z), t in T.items():                                                   # the edges of the steps of the roof
        if t >= 52 or t == 45: continue
        for i, j, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
            if T.get((x + i, z + j), 99) < t and (x, t - 1, z) not in R and hsh(x, t, z, 40) < 0.8: b_(x, t, z, st("dark_prismarine_stairs", f)); break
    facade(b); hall(b, meta, col); gold(b, meta); rooms(b, meta); ways(b, meta, E, C, holes); growth(b, meta, T)
    for x in range(P.NDOOR[0], P.NDOOR[3] + 1):
        for y in range(39, 44):
            for d in (P.NDOOR, NDOOR2): b_(x, y, d[2], DK)
    for y in range(P.GDOOR[1], P.GDOOR[4] + 1):
        for z in range(P.GDOOR[2], P.GDOOR[5] + 1): b_(P.GDOOR[0], y, z, DK)
    meta["doors"] = {"n": list(P.NDOOR), "n2": list(NDOOR2), "g": list(P.GDOOR)}; meta["hall"] = [P.HX1, F + 1, P.HZ1, P.HX2, 56, P.HZ2]; meta["mid"] = [CX + 0.5, 45, CZ + 0.5]
    meta["gate"] = [CX, 41, Z1 - 1]; meta["temple"] = [X1, F, Z1, X2, 60, Z2]; meta["top"] = max(T.values())


def facade(b):
    """the gate: a frame of two steps, a lintel with a row of dark teeth; the giants; steps before it"""
    gx1, gx2, gy1, gy2 = P.GATE
    for x in (gx1 - 2, gx1 - 1, gx2 + 1, gx2 + 2):
        for y in range(F + 1, 49): b.p(x, y, Z1, BR if x in (gx1 - 1, gx2 + 1) else DK)
        b.p(x, F + 1, Z1 - 1, DK); 
    for x in range(gx1 - 2, gx2 + 3): b.p(x, 47, Z1, DK if (x - gx1) % 2 else BR); b.p(x, 48, Z1, BR)
    for x in range(gx1, gx2 + 1):
        b.p(x, gy2 + 0, Z1 + 1, st("prismarine_brick_stairs", "west" if x == gx1 else "east", "top")) if x in (gx1, gx2) else None
        for z in (Z1 - 2, Z1 - 1): b.p(x, F, z, DK if x in (gx1, gx2) else BR)
    for x in (gx1 - 1, gx2 + 1): b.p(x, 43, Z1, LAMP)
    b.p(CX, 49, Z1, LAMP)
    for side, X, Z in P.GIANTS:
        for q, s in GODS.giant(side).items(): b.p(*q, s)
        for x in range(X - 4, X + 5):
            for z in range(Z - 4, Z + 5):
                b.p(x, F, z, GODS.GSEAT)
                for y in range(F + 1, 62):
                    if (x, y, z) not in b.v and b.S.get(x, y, z) != WATER: b.p(x, y, z, WATER)


def hall(b, meta, col):
    """eight columns, the throne by the western wall, two recesses, the lights that can go out"""
    for (x, z) in col:
        for y in range(F + 1, vault(x, z) + 1): b.p(x, y, z, DK if y in (F + 1, F + 2, vault(x, z)) else LOW if (y - F) % 6 == 0 else MID)
    for x in range(P.HX1, P.HX2 + 1):                                              # a ring in the floor round the free middle
        for z in range(P.HZ1, P.HZ2 + 1):
            r = math.hypot(x - CX, z - CZ); b.p(x, F, z, DK if abs(r - 4.6) < 0.6 or abs(r - 10.6) < 0.6 else BR if r < 4 else PAVE)
    tx1, tz1, tx2, tz2 = P.THRONE; m = (tz1 + tz2) // 2
    for z in range(tz1, tz2 + 1):
        for x in range(tx1, tx2 + 1): b.p(x, 39, z, DK if x < tx2 else st("dark_prismarine_stairs", "west"))
        for y in range(40, 46 if abs(z - m) == 2 else 47 if abs(z - m) == 1 else 49): b.p(tx1, y, z, DK if abs(z - m) == 2 else BR)
    for z in (m - 1, m, m + 1): b.p(tx1 + 1, 40, z, BR if z != m else DK)            # the seat and its arms of gold
    for z in (m - 2, m + 2): b.p(tx1 + 1, 40, z, DK); b.p(tx1 + 1, 41, z, GOLD); b.p(tx1 + 2, 40, z, DK)
    b.p(tx1, 48, m, GOLD); b.p(tx1, 45, m - 1, GOLD); b.p(tx1, 45, m + 1, GOLD)
    L = []
    for cx, cz in P.COLUMNS:                                                      # a light on every column, towards the middle, half way up
        x = cx if cx + 0.5 > CX else cx + 1; z = cz if cz + 0.5 > CZ else cz + 1; L.append((x, 44, z))
    for x, z in ((-1423, 53), (-1423, 66), (-1399, 55), (-1399, 62), (-1405, 47), (-1417, 47), (-1405, 71), (-1417, 71)): L.append((x, 48, z))
    for q in L: b.p(*q, LAMP)
    meta["lights"] = [list(q) for q in L]; meta["niches"] = [[nx + 1.0, 41, nz + 0.5] for nx, nz, _ in P.NICHES]; meta["throne"] = {"shell": [tx1 + 1.5, 41.0, m + 0.5], "sleep": [tx1 + 1.6, 50.0, m + 0.5], "mid": [tx1 + 2, 41, m]}; meta["columns"] = [list(c) for c in P.COLUMNS]
    for nx, nz, _ in P.NICHES:
        for z in (nz - 2, nz + 2):
            for y in range(40, 45): b.p(nx, y, z, DK)


def gold(b, meta):
    x1, z1, x2, z2 = P.GOLD
    for x in range(x1 - 1, x2 + 1):
        for z in range(z1 - 1, z2 + 2):
            e = x == x1 - 1 or z in (z1 - 1, z2 + 1)
            for y in range(39, 45):
                if e: b.p(x, y, z, GOLD if (y in (40, 43) and (x + z) % 2 == 0) or (y in (41, 42) and (x + z) % 4 == 0) else DK if y in (39, 44) else BR)
            b.p(x, 45, z, DK if (x + z) % 3 else GOLD)
    m = (x1 + x2) // 2; mz = (z1 + z2) // 2; b.p(m, 45, mz, LAMP)
    for z in range(z1, z2 + 1): b.p(x1, 39, z, st("prismarine_brick_stairs", "west")) if z != mz else b.p(x1, 39, z, DK)
    b.p(x1, 40, mz, 'minecraft:chest[facing=east,type=single,waterlogged=true]{LootTable:"last_ember:chests/r2/temple_gold"}'); meta["chest"] = [x1, 40, mz]; meta["gold_in"] = [m, 40, mz]


def rooms(b, meta):
    out = []
    for k, (n, (hx, hz)) in enumerate(P.POCKETS):
        x1, z1, x2, z2 = room(k)
        for x in range(x1 - 1, x2 + 2):
            for z in range(z1 - 1, z2 + 2):
                e = x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1); hole = hx <= x <= hx + 1 and hz <= z <= hz + 1
                if not hole: b.p(x, 45, z, BR if (x + z) % 2 else DK)
                for y in (46, 47, 48):
                    if [x, y, z] not in meta["lights"]: b.p(x, y, z, (DK if y == 46 else BR if y == 48 else PR) if e else AIR)
                b.p(x, 49, z, DK)
        # the wall farthest from the hole takes the bench; the light over the middle
        west = hx + 1 - x1 > x2 - hx; bxx = x1 if west else x2; f = "west" if west else "east"; b.p((x1 + x2) // 2 + (0 if west else 1), 49, (z1 + z2) // 2 + (1 if hz <= z1 + 2 else 0), LAMP)
        zs = [z for z in range(z1, z2 + 1)][1:4] if hz > z1 + 2 else [z for z in range(z1, z2 + 1)][2:5]
        for z in zs: b.p(bxx, 46, z, st("prismarine_brick_stairs", f, wl=False))
        # a light in the ceiling of the way beside the opening
        for q in ((hx - 1, hz), (hx + 2, hz), (hx, hz - 1), (hx, hz + 2)):
            if (q[0], 43, q[1]) in b.v and b.v[(q[0], 43, q[1])] == WATER: b.p(q[0], 44, q[1], LAMP); lamp = [q[0], 44, q[1]]; break
        stand = next([x, 46, z] for x in (range(x1 + 1, x2) if west else range(x2 - 1, x1, -1)) for z in zs if not (hx - 1 <= x <= hx + 2 and hz - 1 <= z <= hz + 2) or x == (x1 + 1 if west else x2 - 1))
        out.append({"k": k + 1, "node": list(n), "hole": [hx, hz], "box": [x1, 46, z1, x2, 48, z2], "stand": stand, "lamp": lamp, "under": [hx + 1.0, 43, hz + 1.0], "bench": [bxx, 46, zs[1]]})
        far = z1 if hz > z1 + 2 else z2; face = "south" if far == z1 else "north"; meta.setdefault("ends", []).append([far, face])
        if k == 1:
            ox = x2 if west else x1; b.p((x1 + x2) // 2, 46, far, "minecraft:lectern[facing=%s,has_book=true,powered=false]" % face + bk()); out[-1]["note"] = [(x1 + x2) // 2, 46, far]
            for x, s in ((ox, "minecraft:decorated_pot[facing=north,cracked=false,waterlogged=false]"), (ox + (-1 if west else 1), "minecraft:brown_carpet"), (bxx, "minecraft:white_carpet")): b.p(x, 46, far, s)
        if k == 2:
            w = far + (-1 if far == z1 else 1); m = {"H": LAMP, "D": DK, "o": "minecraft:calcite", "d": BR}      # the two of the fresco, their eyes open
            for r, row in enumerate(("HooooH", "DoddoD", "DDddDD")):
                for i, c in enumerate(row): b.p(x1 + i, 48 - r, w, m[c])
            out[-1]["mural"] = [x1, 46, w]
        c = [[x, 46, z] for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) if b.v[(x, 46, z)] == AIR and b.v[(x, 45, z)] != WATER]; c.sort(key=lambda q: (-min(3, max(abs(q[0] - hx - 0.5), abs(q[2] - hz - 0.5))), (q[0] + q[2]) % 2, q)); out[-1]["ash"] = c[:12]
    meta["pockets"] = out


def bk():
    from isle_build import book
    return book("Записка", "трое", NOTE)


def ways(b, meta, E, C, holes):
    """lights far apart, barrels in two dead ends, the places of the guardians, which room is the nearest"""
    m = MZ.measure(P.MAZE); W = [q for q in m["cells"] if q[1] == 41 and q in m["air"]]; north = {(x, y, 47) for x in range(P.WX[0], P.WX[1] + 1) for y in range(39, 44)}; lit = [tuple(p["lamp"]) for p in meta["pockets"]] ; L = []
    near = lambda a, c: abs(a[0] - c[0]) + abs(a[2] - c[2])
    D = {}
    def add(q):
        d = MZ.flood(m["cells"], [(q[0], 43, q[2])], north)
        for c, v in d.items(): D[c] = min(v, D.get(c, 999))
    for q in lit: add(q)
    mids = [(MZ.way(n[0])[0] + 1, 44, MZ.waz(n[1])[0] + 1) for n in MZ.NODES]
    while True:                                                                  # the middle of the module farthest from any light
        c = max(mids, key=lambda q: (D.get((q[0], 43, q[2]), 0), q))
        if D.get((c[0], 43, c[2]), 0) < 15: break
        b.p(*c, LAMP); L.append(c); add(c)
    meta["waylights"] = [list(q) for q in L]
    leaf = sorted((q for q, _ in m["dead"] if q not in (MZ.NORTH,)), key=lambda q: -min(m["air"][c] for c in W if MZ.way(q[0])[0] <= c[0] <= MZ.way(q[0])[1] and MZ.waz(q[1])[0] <= c[2] <= MZ.waz(q[1])[1]))[:2]; meta["barrels"] = []
    for n in leaf: x, z = MZ.way(n[0])[1], MZ.waz(n[1])[1]; b.p(x, 39, z, 'minecraft:barrel[facing=up,open=false]{LootTable:"last_ember:chests/r2/common"}'); meta["barrels"].append([x, 39, z])
    gate = MZ.flood(m["cells"], [(x, 41, Z1) for x in range(P.GATE[0], P.GATE[1] + 1)], north); c = [q for q in mids if all(m["air"].get((q[0] + i, 41, q[2] + j), 0) >= 11 and gate.get((q[0] + i, 41, q[2] + j), 0) >= 13 for i in (0, 1) for j in (0, 1))]; G = []
    fl = {q: MZ.flood(m["cells"], [(q[0], 41, q[2])], north) for q in c}
    while len(G) < 8:
        q = max((q for q in c if q not in G), key=lambda q: (min([fl[g][(q[0], 41, q[2])] for g in G] or [-m["air"][(q[0], 41, q[2])]]), q)); G.append(q)
    meta["guards"] = [[q[0] + 1.0, 41, q[2] + 1.0] for q in sorted(G)]; meta["guard_gap"] = [min(m["air"][(q[0], 41, q[2])] for q in G), min(gate[(q[0], 41, q[2])] for q in G)]
    # which room takes the ash: every module by the shortest way through the water
    A = [MZ.flood(m["cells"], t, north) for t in m["tops"]]; meta["ash"] = []
    for n in MZ.NODES:
        x, z = MZ.way(n[0]), MZ.waz(n[1]); k = min(range(4), key=lambda k: A[k][(x[0] + 1, 41, z[0] + 1)]); meta["ash"].append([X1 + 8 * n[0], Z1 + 8 * n[1], X1 + 8 * n[0] + 8, Z1 + 8 * n[1] + 8, k + 1])
    meta["maze"] = {k: m[k] for k in ("path", "forks", "far", "legs", "nodes")}


def growth(b, meta, T):
    """dead corals and weed on the roof and round the walls; the way from the passage to the gate and the giants stay clear"""
    x1, z1, x2, z2 = X1 - 4, 20, X2 + 4, 93; n = 0
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            t = T.get((x, z)); r = math.hypot(x - CX, z - CZ)
            if t is None and (z < Z1 and -1426 <= x <= -1396): continue
            y = t if t is not None else gh(x, z)
            if t is not None and (z < Z1 + 8 and abs(x - CX) < 8): continue
            if (x, y + 1, z) in b.v and b.v[(x, y + 1, z)] != WATER or not (t is None or b.v[(x, y, z)].split("[")[0].endswith(("bricks", "prismarine", "block"))): continue
            v = vnoise3(x, 2, z, 6, 4745); h = hsh(x, 41, z, 41)
            if v > 0.60 and h < (0.30 if t is None else 0.16) and r > 9:
                e = min(60, y + 3 + int(8 * hsh(x, 42, z, 41)))
                for k in range(y + 1, e): b.p(x, k, z, "minecraft:kelp_plant")
                b.p(x, e, z, "minecraft:kelp[age=25]"); n += 1
            elif h > 0.90: b.p(x, y + 1, z, "minecraft:seagrass")
            elif h > 0.86: b.p(x, y + 1, z, "minecraft:dead_%s_coral%s[waterlogged=true]" % (("tube", "brain", "fire", "bubble")[int(h * 1e4) % 4], ("", "_fan")[int(h * 1e5) % 2]))
    meta["kelp"] = n
