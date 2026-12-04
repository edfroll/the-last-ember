"""T-036: the blocks of the Mill of One-Hand (card 5.2, HQ T-036, 4) on the plan of bands_plan.mill_plan(): the ravine's floor and the
stream (pools, spring, crack), the ruined water mill on the south bank, the wheel in the race with the dry gap behind it, the slot,
the passage down into the cellar (14 x 10), the secret room (8 x 8) behind the grain bin with its ladder up to the hatch under the bin
on the mill's floor. The bin of the cellar has two states: the templates structure/bands/mill_bin_closed|open.nbt (the step writes the
closed one). Returns the blocks (lib.B) and the points of the datapack."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bands_plan as P
from lib import B, Mix, h as hsh
from bands_build import st, trapdoor, slab, stairs, barrel, chest, lantern, campfire, chain

BED = Mix({"mossy_cobblestone": 40, "gravel": 35, "cobblestone": 25}, salt=3651)
STRIP = Mix({"gravel": 40, "coarse_dirt": 35, "mossy_cobblestone": 15, "cobblestone": 10}, salt=3652)
BANK_ROCK = Mix({"stone": 45, "andesite": 25, "cobblestone": 15, "mossy_cobblestone": 15}, salt=3653)
DEEP = Mix({"cobbled_deepslate": 75, "deepslate_bricks": 15, "cracked_deepslate_bricks": 10}, salt=3654)
FOUND = Mix({"cobblestone": 70, "mossy_cobblestone": 30}, salt=3655)
PLANK = Mix({"spruce_planks": 85, "stripped_spruce_wood[axis=y]": 15}, salt=3656)
F_C = P.CELLAR_FEET


def ladder(facing): return st("ladder", facing=facing, waterlogged="false")
def candle(n, color=""): return st((color + "_" if color else "") + "candle", candles=str(n), lit="true", waterlogged="false")


def ravine(b, m):
    """the floor (strips and the channel), the water, the spring, the crack"""
    T = m["T"]; gr = m["gr"]
    for (x, z), fv in m["floor"].items():
        w = m["water"].get((x, z))
        if w is not None:
            b.set(x, w - 1, z, BED.at(x, w - 1, z)); b.set(x, w, z, "minecraft:water[level=0]")
            for y in range(w + 1, w + 4): b.set(x, y, z, "minecraft:air")
        else:
            b.set(x, fv, z, STRIP.at(x, fv, z))
            for y in range(fv + 1, fv + 4): b.set(x, y, z, "minecraft:air")
    # the spring: a niche in the rock face at the head (x SPRING_X), the water source in it, mossy rock round it
    sx, sy, sz = m["spring"]
    b.set(sx, sy, sz, "minecraft:water[level=0]"); b.set(sx, sy - 1, sz, "minecraft:mossy_cobblestone")
    for y in (sy + 1, sy + 2): b.set(sx, y, sz, "minecraft:air")
    b.set(sx, sy + 3, sz, "minecraft:mossy_cobblestone")
    for dz in (-1, 1):
        for y in range(sy - 1, sy + 4): b.set(sx, y, sz + dz, BANK_ROCK.at(sx, y, sz + dz))
    for y in range(sy - 1, sy + 4): b.set(sx + 1, y, sz, "minecraft:mossy_cobblestone" if y != sy + 3 else "minecraft:moss_block")
    # the crack: the water goes down a slot in the floor of the last pool (falling water in a closed pocket, stone round it)
    cx, cw, cz = m["crack"]
    for y in range(cw - 4, cw): b.set(cx, y, cz, "minecraft:water[level=8]")
    b.set(cx, cw - 5, cz, "minecraft:stone")
    for (a, d) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for y in range(cw - 5, cw - 1): b.set(cx + a, y, cz + d, "minecraft:stone")
    # moss and ferns on the dry strips here and there, lily pads on the last pool
    for (x, z), fv in m["floor"].items():
        if (x, z) in m["water"]: continue
        r = hsh(x, fv, z, 3657)
        if r < 0.06: b.set(x, fv + 1, z, "minecraft:fern")
        elif r < 0.1: b.set(x, fv + 1, z, "minecraft:moss_carpet")
    for (x, z), w in m["water"].items():
        if w == P.POOLS[3][2] and hsh(x, w, z, 3658) < 0.12 and (x, z) != (cx, cz): b.set(x, w + 1, z, "minecraft:lily_pad")


def mill(b, m, pts):
    """the ruined mill: cobble foundation, spruce frame and planks, the roof half fallen in; inside the millstones, flour sacks, the grain
    bin over the hatch"""
    x1, z1, x2, z2 = P.MILL_RECT_B; Y = P.MILL_PAD
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = x in (x1, x2) or z in (z1, z2)
            b.set(x, Y, z, FOUND.at(x, Y, z) if edge else "minecraft:spruce_planks")
            for y in range(Y + 1, Y + 9):
                if not edge: b.set(x, y, z, "minecraft:air")
    # the north foundation over the gap: cobble from the strip up (the slot under the axle)
    for x in range(x1, x2 + 1):
        for y in range(P.POOLS[2][2] - 2, Y):
            b.set(x, y, z1, FOUND.at(x, y, z1))
    # walls: logs at the corners and every 3, planks between, the top ragged on the west (the fallen half)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if not (x in (x1, x2) or z in (z1, z2)): continue
            post = (x in (x1, x2) and z in (z1, z2)) or (z in (z1, z2) and (x - x1) % 3 == 0) or (x in (x1, x2) and (z - z1) % 3 == 0)
            top = Y + 5
            if x <= x1 + 3: top = Y + 3 + int(hsh(x, 0, z, 3660) * 2)          # the west part broken down
            for y in range(Y + 1, top + 1):
                b.set(x, y, z, "minecraft:stripped_spruce_log[axis=y]" if post else PLANK.at(x, y, z))
    # the door (east wall, towards the path) and windows
    for y in (Y + 1, Y + 2): b.set(x2, y, z1 + 3, "minecraft:air"); b.set(x2, y, z1 + 4, "minecraft:air")
    b.set(x2, Y + 1, z1 + 4, st("spruce_door", facing="east", half="lower", hinge="left", open="true", powered="false"))
    b.set(x2, Y + 2, z1 + 4, st("spruce_door", facing="east", half="upper", hinge="left", open="true", powered="false"))
    for (x, z) in ((x1 + 5, z2), (x1 + 2, z1), (x2, z2 - 1)): b.set(x, Y + 3, z, "minecraft:air")
    # the roof: a gable along x (ridge over z1+3.5); only the east half stands, with holes; beams of the west half stick out
    zc = (z1 + z2) / 2
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            dz = abs(z - zc); yy = Y + 6 + int(3.5 - dz)
            if x < x1 + 5:
                if z in (z1 - 1, z2 + 1) or x not in (x1 + 1, x1 + 4): continue
                b.set(x, yy, z, "minecraft:stripped_spruce_log[axis=z]"); continue         # bare rafters
            if hsh(x, yy, z, 3661) < 0.12 or (x == x1 + 5 and hsh(x, yy, z, 3662) < 0.6): continue   # holes, the torn edge (T-036b)
            fac = "south" if z < zc else "north"
            b.set(x, yy, z, stairs("spruce", fac) if dz > 0.6 else slab("spruce"))
    # T-036b: the broken purlins of the fallen west half stick out over the west wall (read from the ravine)
    for z in (z1 + 1, z2 - 1):
        dz = abs(z - zc); yy = Y + 6 + int(3.5 - dz)
        for x in range(x1 - 2 - (z == z2 - 1), x1 + 5): b.set(x, yy, z, "minecraft:stripped_spruce_log[axis=x]")
    # the gable ends (east wall up to the roof)
    for z in range(z1 + 1, z2):
        dz = abs(z - zc)
        for y in range(Y + 6, Y + 6 + int(3.5 - dz)): b.set(x2, y, z, PLANK.at(x2, y, z))
    # inside: the millstones (smooth stone slab on a stone), the sacks of flour, the grain bin over the hatch, rubble of the fallen roof;
    # T-036b: the millstones 2 x 2 (the lower stone, the runner a slab over it, the spindle through), the drive shaft from the wheel
    for (a, c) in ((2, 1), (3, 1), (2, 2), (3, 2)):
        b.set(x1 + a, Y + 1, z1 + c, "minecraft:smooth_stone"); b.set(x1 + a, Y + 2, z1 + c, slab("smooth_stone"))
    b.set(x1 + 3, Y + 3, z1 + 2, st("spruce_fence")); b.set(x1 + 3, Y + 4, z1 + 2, st("spruce_fence"))
    b.set(x1 + 4, Y + 1, z1 + 1, "minecraft:stripped_spruce_log[axis=z]")
    lx, lz = P.LADDER
    for (a, c) in ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0)): b.set(lx + a, Y + 1, lz + c, "minecraft:spruce_planks")
    b.set(lx, Y, lz, trapdoor("spruce", "south", "top", False))
    pts["hatch"] = [lx, Y, lz]
    # the sacks of flour by the south wall (T-036b: they stood in the east wall, in the door)
    for (x, z) in ((lx, lz + 3), (lx + 1, lz + 3), (lx - 2, lz + 3)): b.set(x, Y + 1, z, "minecraft:white_wool")
    b.set(lx + 1, Y + 2, lz + 3, st("white_carpet")); b.set(lx - 1, Y + 1, lz + 3, st("white_carpet")); b.set(lx - 3, Y + 1, lz + 2, st("white_carpet"))
    for (x, z) in ((x1 + 1, z2 - 1), (x1 + 2, z2 - 2), (x1 + 1, z2 - 2)): b.set(x, Y + 1, z, slab("spruce") if (x + z) % 2 else "minecraft:spruce_planks")
    b.set(x1 + 1, Y + 1, z1 + 1, "minecraft:cobweb")
    pts["mill_floor"] = [x2 - 2 + 0.5, Y + 1, z1 + 3 + 0.5]


def wheel(b, m, pts):
    for (x, y, z), k in P.wheel_cells().items():
        # T-036b: dark wood (against the spruce wall it was lost), a solid rim, paddles (open trapdoors) on the rim over the water
        if k == "hub": s = "minecraft:stripped_dark_oak_log[axis=z]"
        elif k == "spoke": s = st("dark_oak_fence")
        elif k == "rim": s = "minecraft:dark_oak_planks"
        else: s = trapdoor("dark_oak", "south", "bottom", True)
        b.set(x, y, z, s)
    # the axle through the gap into the wall (over the slot)
    b.set(P.WHEEL_X, P.MILL_PAD, P.WHEEL_Z + 1, "minecraft:stripped_spruce_log[axis=z]")
    b.set(P.WHEEL_X, P.MILL_PAD, P.WHEEL_Z + 2, "minecraft:stripped_spruce_log[axis=z]")
    # the gap behind the wheel stays clear (air 2 over the strip)
    s = P.POOLS[2][2]
    for x in range(P.WHEEL_X - P.WHEEL_R, P.WHEEL_X + P.WHEEL_R + 1):
        for y in (s + 1, s + 2): b.set(x, y, P.WHEEL_Z + 1, "minecraft:air")
    # the slot 1 x 2 in the foundation under the axle
    for y in (s + 1, s + 2): b.set(P.WHEEL_X, y, P.WHEEL_Z + 2, "minecraft:air")
    pts["slot"] = [P.WHEEL_X, s + 1, P.WHEEL_Z + 2]
    pts["wheel"] = [P.WHEEL_X, P.MILL_PAD, P.WHEEL_Z]


def room(b, r, feet, wall=DEEP, h=4):
    """a room: interior rect r (x1 z1 x2 z2), air feet..feet+h-1, floor feet-1, ceiling feet+h, walls round it"""
    x1, z1, x2, z2 = r
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            inner = x1 <= x <= x2 and z1 <= z <= z2
            for y in range(feet - 1, feet + h + 1):
                if inner and feet <= y < feet + h: b.set(x, y, z, "minecraft:air")
                else: b.set(x, y, z, wall.at(x, y, z))


def underground(b, m, pts):
    s = P.POOLS[2][2]
    sx, sz = P.WHEEL_X, P.WHEEL_Z + 3            # the landing inside the foundation (feet s + 1)
    room(b, P.CELLAR, F_C)
    room(b, P.SECRET, F_C)
    # the passage: the landing, then east down one step a cell to the cellar's feet, 3 high, walls of deepslate
    cells = [(sx, s + 1)]
    f = s
    x = sx + 1
    while f > F_C:
        cells.append((x, f)); f -= 1; x += 1
    while x < P.CELLAR[0]: cells.append((x, F_C)); x += 1
    for i, (x, f) in enumerate(cells):
        down = i + 1 < len(cells) and cells[i + 1][1] == f - 1
        for dz in (-1, 1):
            for y in range(f - 1, f + 4):
                if b.get(x, y, sz + dz) is None: b.set(x, y, sz + dz, DEEP.at(x, y, sz + dz))
        b.set(x, f - 1, sz, stairs("cobbled_deepslate", "west") if down else DEEP.at(x, f - 1, sz))
        for y in range(f, f + 3): b.set(x, y, sz, "minecraft:air")
        if b.get(x, f + 3, sz) is None: b.set(x, f + 3, sz, DEEP.at(x, f + 3, sz))
    pts["passage"] = [[x, f] for (x, f) in cells]
    pts["passage_z"] = sz
    # the cellar: the band's table, the lantern (the only light), barrels, bedrolls, the grain bin (closed) against the west wall
    cx1, cz1, cx2, cz2 = P.CELLAR
    tx, tz = cx1 + 7, cz1 + 4
    b.set(tx, F_C, tz, "minecraft:spruce_planks"); b.set(tx + 1, F_C, tz, "minecraft:spruce_planks")
    b.set(tx + 1, F_C + 1, tz, lantern())
    b.set(tx, F_C, tz - 1, stairs("spruce", "north"))                      # the chair (One-Hand sits on it facing south to the table)
    b.set(tx + 2, F_C, tz + 1, stairs("spruce", "west"))
    pts["seat"] = [tx + 0.5, F_C, tz - 1 + 0.5, 0.0]
    pts["guards"] = [[tx + 3.5, F_C, tz - 1.5, 90.0], [tx - 2.5, F_C, tz + 1.5, -90.0]]
    for (x, z) in ((cx2, cz1 + 1), (cx2, cz1 + 2), (cx2, cz2 - 1), (cx2 - 1, cz2)): b.set(x, F_C, z, barrel("up"))
    b.set(cx2, F_C + 1, cz1 + 1, barrel("up"))
    for (x, z) in ((cx1 + 3, cz2), (cx1 + 4, cz2), (cx1 + 6, cz2), (cx1 + 7, cz2)): b.set(x, F_C, z, st("brown_carpet"))
    b.set(cx1 + 2, F_C, cz2, st("hay_block", axis="x")); b.set(cx1 + 5, F_C, cz2, st("hay_block", axis="x"))
    b.set(cx2 - 2, F_C, cz1, st("dark_oak_fence")); b.set(cx2 - 2, F_C + 1, cz1, slab("dark_oak"))
    bin_ = bin_cells("closed")
    for c, s_ in bin_.items(): b.set(*c, s_)
    pts["bin"] = [P.BIN_GAP[0] + 2, F_C, P.BIN_GAP[1]]
    # the secret room: candles, the treasure chest (the vault r1_mill) with the sack over it (the lock), a shelf, the ladder up
    sx1, sz1, sx2, sz2 = P.SECRET
    ch = (sx1, F_C, (sz1 + sz2) // 2 + 1)
    b.set(*ch, 'minecraft:chest[facing=east,type=single,waterlogged=false]{LootTable:"last_ember:vault/r1_mill"}'); b.set(ch[0], F_C + 1, ch[2], "minecraft:brown_wool")
    pts["chest"] = list(ch); pts["lock"] = [ch[0], F_C + 1, ch[2]]
    for (x, z, n) in ((sx1, sz1 + 1, 3), (sx2, sz2, 2), (sx1 + 1, sz2, 4), (sx2, sz1 + 2, 1), (sx1, ch[2] + 2, 2)): b.set(x, F_C, z, candle(n))
    b.set(sx1, F_C, ch[2] - 2, "minecraft:spruce_planks"); b.set(sx1, F_C + 1, ch[2] - 2, candle(3, "white"))
    b.set(sx2 - 1, F_C + 3, sz2, "minecraft:cobweb")
    lx, lz = P.LADDER
    for y in range(F_C, P.MILL_PAD): b.set(lx, y, lz, ladder("south"))
    for y in range(F_C + 4, P.MILL_PAD):
        for (a, c) in ((1, 0), (-1, 0), (0, 1), (0, -1)): b.set(lx + a, y, lz + c, DEEP.at(lx + a, y, lz + c))
    pts["ladder"] = [lx, F_C, lz]
    pts["secret"] = list(P.SECRET); pts["cellar"] = list(P.CELLAR)
    pts["archers"] = [[cells[-3][0] + 0.5, cells[-3][1], sz + 0.5], [cells[-5][0] + 0.5, cells[-5][1], sz + 0.5]]


def bin_cells(state):
    """the grain bin against the cellar's west wall: a box of spruce 2 deep x 3 wide x 2 high with a lid of trapdoors; closed: in front
    of the opening (the opening walled), open: pushed 3 south, the opening (1 x 2) clear, the scrape marks of gravel on the floor"""
    gx, gz = P.BIN_GAP
    out = {}
    for z in range(gz - 2, gz + 4):
        for x in (gx + 1, gx + 2):
            for y in (F_C, F_C + 1, F_C + 2): out[(x, y, z)] = "minecraft:air"
        out[(gx + 1, F_C - 1, z)] = DEEP.at(gx + 1, F_C - 1, z); out[(gx + 2, F_C - 1, z)] = DEEP.at(gx + 2, F_C - 1, z)
    z0 = gz - 1 if state == "closed" else gz + 2
    for z in range(z0, z0 + 3):
        for x in (gx + 1, gx + 2):
            out[(x, F_C, z)] = "minecraft:spruce_planks"
            out[(x, F_C + 1, z)] = "minecraft:stripped_spruce_wood[axis=y]" if z in (z0, z0 + 2) else "minecraft:spruce_planks"
            out[(x, F_C + 2, z)] = trapdoor("spruce", "east", "bottom", False)
    for y in (F_C, F_C + 1): out[(gx, y, gz)] = DEEP.at(gx, y, gz) if state == "closed" else "minecraft:air"
    if state == "open":
        for z in (gz - 1, gz, gz + 1): out[(gx + 2, F_C - 1, z)] = "minecraft:gravel"
    return out


def surroundings(b, m, pts):
    """the fresh path of coarse dirt to the wheel"""
    T = m["T"]; gr = m["gr"]
    for (x, z) in m["path"]:
        y = m["floor"].get((x, z))
        if y is None: y = int(T[P.ix(gr, x, z)])
        b.set(x, y, z, "minecraft:coarse_dirt")
    pts["path"] = [list(c) for c in m["path"]]


def build(m):
    b = B("mill"); pts = {}
    ravine(b, m)
    mill(b, m, pts)
    wheel(b, m, pts)
    underground(b, m, pts)
    surroundings(b, m, pts)
    pts["falls"] = m["falls"]; pts["crack"] = m["crack"]; pts["spring"] = m["spring"]
    return b, pts
