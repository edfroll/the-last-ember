"""T-044: the silverfish mine of the Ring mountains (the blocks), called by tools/build/eyrie_build.py: the way from bonfire 20, the portal, the
copper part with its four side workings, the warning, the infested part with the face behind its wall, the way up to the grate in the
southern wall of the chasm. The ore is exact (P.ORE, P.ORE_FACE), every block of it has a face open to a working."""
import heapq, math
import eyrie_plan as P
from eyrie_plan import AIR, MF, gh, gk
from lib import Mix, h as hsh, stairs, slab, lantern, log
STONE = Mix({"stone": 45, "andesite": 25, "tuff": 15, "cobblestone": 15}, salt=4421)
BAD = Mix({"infested_stone": 40, "infested_cobblestone": 15, "stone": 30, "cobblestone": 15}, salt=4422)
FLOOR = Mix({"stone": 40, "cobblestone": 25, "gravel": 20, "andesite": 15}, salt=4423)
NOTE = ["Старшой велел не бить. Я слышал, что там пусто, и подумал: жила.", "Один раз ударил. Один.", "Они не кусают камень. Они в нём живут.", "Железо тут есть. Я его видел, пока светила лампа."]
D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
SOFT = ("air", "water", "lava", "gravel", "sand", "_ore", "infested", "snow", "leaves", "grass", "fern", "bush")


def soft(s): return s is None or any(k in s for k in SOFT) and "grass_block" not in s


def approach(b, meta, M):
    """from the pad of bonfire 20 to the portal: A* over the ground at the foot of the slope (71..72), the way itself level with the pad (feet 73)"""
    a, g = (-931, -331), (-938, -354)
    tree = lambda x, z: any("_log" in (M.get(x + i, y, z + j) or "") for i in (-1, 0, 1) for j in (-1, 0, 1) for y in range(73, 77))
    q = [(0, a)]; D = {a: 0}; F = {}
    while q:
        d, c = heapq.heappop(q)
        if c == g: break
        if d > D[c]: continue
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dz)
            if not (-945 <= n[0] <= -930 and -354 <= n[1] <= -331): continue
            w = 1 + 4 * abs(gh(*n) - 72) + 40 * tree(*n) + (0.4 if c in F and (c[0] - F[c][0], c[1] - F[c][1]) != (dx, dz) else 0)
            if d + w < D.get(n, 1e9): D[n] = d + w; F[n] = c; heapq.heappush(q, (d + w, n))
    path = [g]
    while path[-1] != a: path.append(F[path[-1]])
    path = path[::-1] + [(-938, z) for z in range(-355, -361, -1)]; cells = {(x + i, z + j) for x, z in path for i in (-1, 0, 1) for j in (-1, 0, 1)}
    for x, z in cells:
        if gk(x, z) in (2, 4) or z < -360: continue
        for y in range(min(gh(x, z), 71), 73): b.set(x, y, z, "minecraft:dirt" if y < 72 else ("minecraft:gravel" if hsh(x, 1, z, 60) < 0.4 else "minecraft:coarse_dirt" if hsh(x, 1, z, 60) < 0.75 else "minecraft:cobblestone"))
        for y in range(73, max(77, gh(x, z) + 3)): b.set(x, y, z, AIR)
    meta["approach"] = [[x, z] for x, z in path]


def build(b, meta, M):
    line, feet, up = P.mine_feet(); air = set(); floor = {}; part = {}
    ai = lambda i: "copper" if i < P.COPPER else ("bad" if line[i][1] <= P.INF_Z and i < len(line) and sum(1 for q in line[:i] if q[1] <= P.INF_Z) < P.INFEST else "plain")
    for i, ((x, z), f) in enumerate(zip(line, feet)):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = (x + dx, z + dz)
                if c[1] > -361 or c[1] < -439: continue
                if i in up and (dx, dz)[0] == 0 or c not in floor: floor[c] = f if c not in floor or i in up else floor[c]
                part.setdefault(c, ai(i))
    for i, ((x, z), f) in enumerate(zip(line, feet)):                    # leg 4 rises to the west: a column has the level of its own x
        if z == -428 and x < -963:
            for dz in (-1, 0, 1): floor[(x, z + dz)] = f
    step_x = {line[i][0] for i in up}
    work = []
    for d, c, s, n in P.WORK:
        cells = []
        for k in range(n):
            for w in (-1, 0, 1): cells.append((c + w, s - k) if d == "n" else (s - k, c + w))
        work.append(cells)
        for q in cells: floor[q] = MF; part[q] = "copper"
    x1, z1, x2, z2 = P.FACE
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1): floor[(x, z)] = MF; part[(x, z)] = "face"
    hgt = {}
    for c, f in floor.items():
        n = 3
        if part[c] == "face":
            e = min(c[0] - x1, x2 - c[0], c[1] - z1, z2 - c[1]); n = min(5, 3 + e) - (hsh(c[0] // 3, 1, c[1] // 3, 61) < 0.3 and e > 1)
        if f > MF: n = 4 if c[0] in step_x or c[0] + 1 in step_x else 3
        hgt[c] = n
        for y in range(f, f + n): air.add((*c, y))
    # ---- the shell: solid rock round every free cell; the walls and the roof of the bad part (two deep) and of the face are half alive
    shell = {}
    for x, z, y in air:
        for dx, dy, dz in D6:
            q = (x + dx, z + dz, y + dy)
            if q in air: continue
            shell.setdefault(q, (part[(x, z)], dy))
    for (x, z, y), (p, dy) in shell.items():
        if z > -361 or z < -439: continue
        if dy == -1: b.set(x, y, z, FLOOR); continue
        if p in ("bad", "face"): b.set(x, y, z, BAD)
        elif p == "copper" and dy == 0 and hsh(x // 2, y, z // 2, 62) < 0.10: b.set(x, y, z, "minecraft:green_terracotta")
        elif soft(M.get(x, y, z)) or hsh(x, y, z, 63) < 0.5: b.set(x, y, z, STONE)
    for (x, z, y), (p, dy) in list(shell.items()):                       # behind the shell: no hole, no loose block, 6 up; the second layer of the live stone
        for dx, d2, dz in D6:
            q = (x + dx, z + dz, y + d2)
            if q in air or q in shell or z > -361 or q[1] > -361 or q[1] < -439: continue
            if p in ("bad", "face") and d2 == 0: b.set(q[0], q[2], q[1], BAD)
            elif soft(M.get(q[0], q[2], q[1])) and gh(q[0], q[1]) - q[2] > 1: b.set(q[0], q[2], q[1], STONE)
    for x, z, y in air: b.set(x, y, z, AIR)
    # ---- the wall of the face: two deep, all of it alive but one hole at the height of the eyes
    a1, a2 = P.CRACK
    for x in (-960, -959):
        for z in range(a1, a2 + 1):
            b.set(x, MF - 1, z, FLOOR)
            for y in range(MF, MF + 3): b.set(x, y, z, "minecraft:infested_cobblestone" if hsh(x, y, z, 64) < 0.3 else "minecraft:infested_stone")
        b.set(x, MF + 1, a1 + 1, AIR)
    # ---- the steps up to the chasm
    for i in up:
        x, z = line[i]; f = feet[i]
        for dz in (-1, 0, 1): b.set(x, f - 1, z + dz, stairs("cobblestone_stairs" if hsh(x, 1, z + dz, 65) < 0.6 else "stone_stairs", "west")); b.set(x, f - 2, z + dz, "minecraft:cobblestone")
    ore = {}
    # ---- the timber: frames flush with the walls every 6 cells (the copper part, the workings, the way out), lanterns seldom
    def frame(x, z, along, f, light=False, wood="spruce_log"):
        for s in (-2, 2):
            for y in range(f, f + 3): c = (x + s, y, z) if along == "z" else (x, y, z + s); (c[0], c[2], c[1]) in ore or (c[0], c[2]) in floor or b.set(*c, log(wood, "y"))
        for s in range(-2, 3): c = (x + s, f + 3, z) if along == "z" else (x, f + 3, z + s); (c[0], c[2], c[1]) in ore or b.set(*c, log(wood, "x" if along == "z" else "z"))
        for s in (-1, 1): c = (x + s, f + 2, z) if along == "z" else (x, f + 2, z + s); b.set(*c, stairs("spruce_stairs", ("west" if s < 0 else "east") if along == "z" else ("north" if s < 0 else "south"), "top"))
        if light: b.set(x, f + 2, z, lantern(True))
    for i, (x, z) in enumerate(line):
        if i in (3, 9, 18, 22, 28, 35, 44, 50): frame(x, z, "z" if x == -938 or x == -962 else "x", MF, i in (9, 28, 44))
    for d, c, s, n in P.WORK:
        for k in (4, 10): frame(*((c, s - k) if d == "n" else (s - k, c)), "z" if d == "n" else "x", MF, k == 10)
    for i in (110, 127): x, z = line[i]; frame(x, z, "x" if z == -428 else "z", feet[i])
    # ---- the warning: the last frame before the live stone; the sign, the skull, two broken picks (entities)
    frame(-962, P.WARN_Z, "z", MF); zz = P.WARN_Z
    b.set(-963, MF + 1, zz + 1, 'minecraft:spruce_wall_sign[facing=east,waterlogged=false]{front_text:{messages:["","НЕ БЕЙ","",""],color:"white"},is_waxed:1b}')
    b.set(-963, MF + 2, zz + 1, "minecraft:skeleton_wall_skull[facing=east,powered=false]")
    b.set(-964, MF + 1, zz + 1, "minecraft:cobblestone"); b.set(-964, MF + 2, zz + 1, "minecraft:cobblestone")
    # ---- rails from the canopy through the copper part, moss under the seeps
    rail = [(-938, z) for z in range(-355, -374, -1)] + [(x, -374) for x in range(-938, -962, -1)] + [(-962, z) for z in range(-374, -387, -1)]
    for i, (x, z) in enumerate(rail):
        if i % 11 == 7 and 20 < i: continue                               # a few are gone
        sh = "south_west" if (x, z) == (-938, -374) else "north_east" if (x, z) == (-962, -374) else ("east_west" if z == -374 else "north_south")
        b.set(x, MF, z, "minecraft:rail[shape=%s,waterlogged=false]" % sh)
    for (x, z), f in floor.items():
        if part[(x, z)] == "copper" and b.get(x, MF, z) == AIR and hsh(x, 6, z, 67) < 0.08: b.set(x, MF, z, "minecraft:moss_carpet")
    # ---- the portal, the canopy over the two carts
    for dx in (-2, 2):
        for y in range(MF, MF + 4): b.set(-938 + dx, y, -361, "minecraft:stripped_spruce_log[axis=y]")
    for dx in range(-2, 3): b.set(-938 + dx, MF + 3, -361, "minecraft:stripped_spruce_log[axis=x]"); b.set(-938 + dx, MF + 4, -361, "minecraft:spruce_planks")
    for dx in (-2, 2):
        for z in (-360, -357, -354): 
            for y in range(MF - 1, MF + 3): b.set(-938 + dx, y, z, "minecraft:spruce_fence" if y >= MF else "minecraft:cobblestone")
    for dx in range(-2, 3):
        for z in range(-360, -353): b.set(-938 + dx, MF + 3, z, "minecraft:spruce_slab[type=bottom,waterlogged=false]")
    approach(b, meta, M)
    # ---- the note of the miner on a lectern in the face
    nx, nz = x2 - 2, z1 + 3
    b.set(nx, MF, nz, 'minecraft:lectern[facing=west,has_book=true,powered=false]{Book:{id:"minecraft:written_book",count:1,components:{"minecraft:written_book_content":{title:{raw:"Записка"},author:"шахтёр",pages:[{raw:"%s"}]}}}}' % "\\n\\n".join(NOTE))
    # ---- the ore: veins (the smoothest noise first) on the faces open to the workings, exact
    def faces(cells):
        s = set(cells); out = set()
        for x, z in cells:
            for y in range(floor[(x, z)], floor[(x, z)] + hgt[(x, z)]):
                for dx, dy, dz in D6:
                    q = (x + dx, z + dz, y + dy)
                    if dy != -1 and q not in air and (q[0], q[1]) not in floor or (dy == 1 and q not in air): out.add(q)
        return out
    def vein(q, k):
        s = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                for l in range(-1, 2): s += hsh((q[0] + i) // 2, k, (q[1] + j) // 2, 66 + (q[2] + l) // 2)
        return s
    def put(cells, need, k):
        c = [q for q in cells if q not in ore and not any(k in (b.get(q[0], q[2], q[1]) or "") for k in ("_log", "_wood", "sign")) and any(b.get(q[0] + i, q[2] + j, q[1] + k_) == AIR for i, j, k_ in D6) and not (-961 <= q[0] <= -957 and a1 - 1 <= q[1] <= a2 + 1)]; c.sort(key=lambda q: (vein(q, k), q))
        got = c[:need[1]]
        if len(got) < need[1]: raise SystemExit("no room for %s" % (need,))
        for q in got: ore[q] = need[0]; b.set(q[0], q[2], q[1], "minecraft:%s_ore" % need[0])
    for i, cells in enumerate(work):
        far = [c for c in cells if (abs(c[1] - P.WORK[i][2]) if P.WORK[i][0] == "n" else abs(c[0] - P.WORK[i][2])) >= 2]
        fc = faces(far); put(fc, ("copper", 30), 10 + i); put(fc, ("iron", 5), 20 + i)
    fc = faces([(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]); put(fc, ("iron", 40), 31); put(fc, ("gold", 30), 32); put(fc, ("lapis", 24), 33)
    # ---- the grate
    gx1, gx2, gy1, gy2, gz = P.GRATE
    for x in range(gx1, gx2 + 1):
        for y in range(gy1, gy2 + 1): b.set(x, y, gz, "minecraft:iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]")
    meta["grate"] = [gx1, gy1, gz, gx2, gy2, gz]
    meta["mine"] = {"line": [[x, z, f] for (x, z), f in zip(line, feet)], "box": [-986, 68, -432, -935, 82, -361], "bad": [-966, 70, -432, -940, 80, P.INF_Z], "picks": [[-961.4, MF + 0.05, zz - 0.6, 35], [-962.6, MF + 0.05, zz + 2.4, 160]],
                    "carts": [[-937.5, MF, -356.5], [-937.5, MF, -358.5]], "note": [nx + 0.5, MF, nz + 0.5], "work": [[[c + 0.5, MF, s - n + 1.5] if d == "n" else [s - n + 1.5, MF, c + 0.5], [c + 0.5, MF, s + 0.5] if d == "n" else [s + 0.5, MF, c + 0.5]] for d, c, s, n in P.WORK],
                    "face": [x1, MF, z1, x2, MF + 4, z2], "wall": [-960, MF, a1, -959, MF + 2, a2], "portal": [-937.5, MF, -360.5], "warn": [-961.5, MF, zz + 3.5]}
    meta["ore"] = sorted([q[0], q[2], q[1], k] for q, k in ore.items())
