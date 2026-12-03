"""T-036: the block models of the band's places (card «Банды — лагеря и следы, набор 1»): the camps Л1..Л3 in their two states
(«стоянка» live / «брошен» gone), the traces С1..С4, the band's sign (a palm without fingers, 5 x 5 relief), the palette of the four
regions (only R1 is built). The models work in a frame of the site: u along the front edge (0..U-1), v from the front (0) to the
back (V-1); `Frame` maps them to the world (rotation, no mirror) and the ground (a pad level for the camps, the ground as it is for the
traces at the trails). Every model returns its blocks, its points (band places, the prisoner, the notes, the decor) in world terms."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Mix, h as hsh

# the palettes of the card (4. Палитра по регионам); only "r1" is built
PALETTES = {
    "r1": dict(wool=("brown_wool", "gray_wool"), carpet=("brown_carpet", "gray_carpet"), wood="spruce", wood2="dark_oak",
               stone=("cobblestone", "mossy_cobblestone"), accent="leaf_litter", banner="brown"),
    "r2": dict(wool=("light_gray_wool", "cyan_wool"), carpet=("light_gray_carpet", "cyan_carpet"), wood="spruce", wood2="spruce",
               stone=("stone", "andesite"), accent="dried_kelp_block", banner="cyan"),
    "r3": dict(wool=("white_wool", "light_gray_wool"), carpet=("white_carpet", "light_gray_carpet"), wood="spruce", wood2="spruce",
               stone=("cobblestone", "packed_ice"), accent="snow", banner="white"),
    "r4": dict(wool=("red_wool", "orange_wool"), carpet=("red_carpet", "orange_carpet"), wood="acacia", wood2="stripped_acacia",
               stone=("sandstone", "red_sandstone"), accent="dead_bush", banner="red"),
}
BURNT = Mix({"blackstone": 40, "cobbled_deepslate": 35, "cobblestone": 25}, salt=3601)
RUIN = Mix({"cobblestone": 55, "mossy_cobblestone": 35, "stone": 10}, salt=3602)
ROCK = Mix({"stone": 50, "andesite": 25, "tuff": 15, "cobblestone": 10}, salt=3603)
SOOT = Mix({"blackstone": 45, "coal_block": 20, "stone": 35}, salt=3604)
GROUND_CAMP = Mix({"coarse_dirt": 45, "podzol[snowy=false]": 20, "dirt": 20, "rooted_dirt": 15}, salt=3605)
# the sign: a palm without fingers (the note of trace 5: «Ладонь без пальцев — их знак»), rows from the top, X = polished_blackstone
PALM = [".....",
        "XXXX.",
        "XXXXX",
        ".XXX.",
        ".XXX."]
DIRS = ("north", "east", "south", "west")


def ns(s): return s if s.startswith("minecraft:") else "minecraft:" + s


class Frame:
    """a site's frame: rect (x1 z1 x2 z2), the open side `facing` (N E S W), base(x, z) -> the y of the ground block under a cell"""
    def __init__(self, rect, facing, base):
        self.r = rect; self.f = facing; self.base = base
        x1, z1, x2, z2 = rect
        self.U = (x2 - x1 + 1) if facing in "NS" else (z2 - z1 + 1)
        self.V = (z2 - z1 + 1) if facing in "NS" else (x2 - x1 + 1)
        self.v = {}

    def xz(self, u, v):
        x1, z1, x2, z2 = self.r
        if self.f == "N": return x1 + u, z1 + v
        if self.f == "S": return x2 - u, z2 - v
        if self.f == "W": return x1 + v, z2 - u
        return x2 - v, z1 + u                     # E

    def d(self, local):
        """local direction (front back left right) -> world facing"""
        front = {"N": "north", "S": "south", "W": "west", "E": "east"}[self.f]
        i = DIRS.index(front)
        return DIRS[(i + {"front": 0, "right": 1, "back": 2, "left": 3}[local]) % 4]

    def axis(self, local):
        """u -> the world axis of the front edge, v -> the depth axis"""
        return ("x" if self.f in "NS" else "z") if local == "u" else ("z" if self.f in "NS" else "x")

    def y(self, u, v, dy=0):
        x, z = self.xz(u, v); return self.base(x, z) + dy

    def put(self, u, v, dy, s, over=True):
        x, z = self.xz(u, v); p = (x, self.base(x, z) + dy, z)
        if over or p not in self.v: self.v[p] = ns(s)
        return p

    def at(self, u, v, dy=0):
        x, z = self.xz(u, v); return (x, self.base(x, z) + dy, z)

    def world_yaw(self, local):
        """yaw (degrees) looking towards a local direction"""
        return {"south": 0, "west": 90, "north": 180, "east": -90}[self.d(local)]


def st(block, **kw):
    return ns(block) + ("[" + ",".join("%s=%s" % (k, v) for k, v in kw.items()) + "]" if kw else "")


def trapdoor(wood, facing, half="bottom", open_=False): return st(wood + "_trapdoor", facing=facing, half=half, open=str(open_).lower(), powered="false", waterlogged="false")
def slab(b, t="bottom"): return st(b + "_slab", type=t, waterlogged="false")
def stairs(b, facing, half="bottom"): return st(b + "_stairs", facing=facing, half=half, shape="straight", waterlogged="false")
def campfire(lit, facing="north"): return st("campfire", facing=facing, lit=str(lit).lower(), signal_fire="false", waterlogged="false")
def litter(n, facing="north"): return st("leaf_litter", facing=facing, segment_amount=str(n))
def chain(axis): return st("iron_chain", axis=axis, waterlogged="false")
def barrel(facing="up"): return st("barrel", facing=facing, open="false")
def chest(facing): return st("chest", type="single", facing=facing, waterlogged="false")
def lantern(hanging=False): return st("lantern", hanging=str(hanging).lower(), waterlogged="false")


def sign_stone(F, u0, v0, palm_dir, tall=True):
    """the band's sign on a standing stone: a 5 x 5 calcite face (smooth stone rim) with the palm in polished blackstone, facing
    `palm_dir` (a local direction: front or a side); the stone behind it 1 thick, its foot sunk 1. (u0, v0) = the face's left cell.
    Returns the cells of the palm (for the checks)"""
    ax = {"front": (1, 0, 0, 1), "left": (0, 1, 0, 1), "right": (0, -1, 0, 1)}[palm_dir]
    du, dv = ax[0], ax[1]
    # the face lies along (du, dv); the stone is behind it (away from palm_dir)
    back = {"front": (0, 1), "left": (1, 0), "right": (-1, 0)}[palm_dir]
    cells = []
    g0 = min(F.y(u0 + du * k, v0 + dv * k) for k in range(5))       # the foot: the lowest ground under the face
    for k in range(5):
        u, v = u0 + du * k, v0 + dv * k
        x, z = F.xz(u, v)
        for yy in range(F.base(x, z) + 1, g0 + 1): F.v[(x, yy, z)] = ns("cobblestone")    # the stone's foot on high ground
        for r in range(5):
            y = g0 + 5 - r
            s = "polished_blackstone" if PALM[r][k] == "X" else ("calcite" if r and k not in (0,) or True else "smooth_stone")
            F.v[(x, y, z)] = ns(s); cells.append((x, y, z))
            xb, zb = F.xz(u + back[0], v + back[1])
            F.v[(xb, y, zb)] = ns(ROCK.at(xb, y, zb))
        xb, zb = F.xz(u + back[0], v + back[1])
        for yy in range(F.base(xb, zb) + 1, g0 + 1): F.v[(xb, yy, zb)] = ns("cobblestone")
        F.v[(x, g0 + 6, z)] = ns("smooth_stone_slab[type=bottom,waterlogged=false]") if k in (1, 2, 3) else ns(slab("cobblestone"))
    return cells


def bedroll(F, u, v, along, carpet, dy=1):
    """a bedroll 2 long: carpets on the ground (hay under the head in Л1)"""
    a = (1, 0) if along == "u" else (0, 1)
    for k in range(2): F.put(u + a[0] * k, v + a[1] * k, dy, carpet)


def wagon(F, pal, u0, v0, along="u", broken=True):
    """a wagon 3 x 5 (body of planks on the ground + 1, side boards, wheels of trapdoors on the long sides; one wheel lying aside)"""
    w = pal["wood"]
    cells = []
    for i in range(5):
        for j in range(3):
            u, v = (u0 + i, v0 + j) if along == "u" else (u0 + j, v0 + i)
            F.put(u, v, 1, slab(w, "top"))
            if j in (0, 2) and i in (0, 4) or (j in (0, 2) and i == 2): F.put(u, v, 2, st(w + "_fence"))
            cells.append((u, v))
    # the wheels: trapdoors standing open on the long sides at the 2nd and 4th cells (one missing when broken)
    for i in (1, 3):
        for j, side in ((-1, "left" if along == "u" else "front"), (3, "right" if along == "u" else "back")):
            if broken and i == 3 and j == 3: continue
            u, v = (u0 + i, v0 + j) if along == "u" else (u0 + j, v0 + i)
            facing = F.d({"left": "right", "right": "left", "front": "back", "back": "front"}[side])
            F.put(u, v, 1, trapdoor(w, facing, open_=True))
    return cells


def camp_points(F, pts):
    """the band's points: [(kind, u, v, dy, look)] -> world dicts (x, y, z centre of the cell, yaw)"""
    out = []
    for (kind, u, v, dy, look) in pts:
        x, y, z = F.at(u, v, dy)
        out.append(dict(kind=kind, x=x + 0.5, y=y, z=z + 0.5, yaw=F.world_yaw(look)))
    return out


# ======================================================================== Л1. the camp by the wagon (14 x 12)
def L1(F, pal, state):
    w = pal["wood"]; wool = pal["wool"]; car = pal["carpet"]
    U, V = F.U, F.V
    live = state == "live"
    wagon(F, pal, 1, V - 5, "u")                                  # the wagon at the back-left
    F.put(7, V - 3, 1, trapdoor(w, F.d("front")))                 # the lying wheel
    # the awning: wool on fence poles from the wagon's front edge towards the fire (live: whole; gone: half torn, hanging)
    for i in range(5):
        for j in range(3):
            u, v = 1 + i, V - 8 + j
            if not live and (i >= 3 or (j == 0 and i >= 1)): continue
            F.put(u, v, 4 if j else 3, wool[(i + j) % 2])
    for (u, v) in ((1, V - 8), (5, V - 8)):
        top = 3 if live or u == 1 else 1
        for dy in range(1, top): F.put(u, v, dy, st(w + "_fence"))
    if not live: F.put(5, V - 8, 1, st(w + "_fence")); F.put(4, V - 8, 1, wool[1])      # the torn end on the ground
    # three bedrolls under the awning (gone: one)
    rolls = [(2, V - 7), (4, V - 7), (2, V - 6)] if live else [(2, V - 7)]
    for (u, v) in rolls:
        F.put(u, v, 0, st("hay_block", axis=F.axis("u"))); F.put(u, v, 1, car[0]); F.put(u + 1, v, 1, car[0])
    # the fire in a stone ring, the pot on its tripod
    fu, fv = U - 6, V // 2
    F.put(fu, fv, 0, "stone"); F.put(fu, fv, 1, campfire(live))
    for (a, b) in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, -2), (0, 2), (-2, 0), (2, 0)): F.put(fu + a, fv + b, 1, slab(pal["stone"][(a + b) % 2]))
    if live:
        for (a, b) in ((-1, 0), (1, 0)): F.put(fu + a, fv + b, 1, st(w + "_fence")); F.put(fu + a, fv + b, 2, st(w + "_fence"))
        F.put(fu, fv, 3, slab(w, "bottom")); F.put(fu - 1, fv, 3, slab(w, "bottom")); F.put(fu + 1, fv, 3, slab(w, "bottom"))
        F.put(fu, fv + 1, 1, "cauldron")
    else:
        for (a, b) in ((0, 1), (1, 1), (-1, 0)): F.put(fu + a, fv + b, 1, st("gray_carpet"))
        F.put(fu + 3, fv - 3, 1, "cauldron")
        for (a, b, dy) in ((2, 2, 0), (-3, 3, 0)): F.put(fu + a, fv + b, dy, "bone_block")
        for (a, b) in ((3, 0), (-2, -3), (1, 4)): F.put(fu + a, fv + b, 1, "dead_bush")
    # crates of loot (decor: planks blocks) by the wagon
    F.put(7, V - 1, 1, st("stripped_" + w + "_wood", axis="y")); F.put(8, V - 1, 1, st(w + "_planks"))
    if live: F.put(7, V - 1, 2, slab(w))
    # accent: poplar leaf litter on the ground
    for (u, v, n) in ((U - 2, 1, 3), (U - 3, V - 2, 2), (2, 1, 4), (9, 2, 1)): F.put(u, v, 1, litter(n, F.d("front")), over=False)
    pts = [("sentry", 6, V - 4, 1, "front"), ("fire", fu - 2, fv - 1, 1, "right"), ("fire", fu + 2, fv + 1, 1, "left"),
           ("sleep", 2, V - 7, 1, "left"), ("sleep", 4, V - 7, 1, "right")]
    lights = [F.at(fu, fv, 1)]
    return dict(points=camp_points(F, pts), barrel=F.at(8, V - 2, 1), barrel_facing="up", fire=F.at(fu, fv, 1), lights=lights if live else [],
                sign=(U - 6, 1, "front"))


# ======================================================================== Л2. the camp in the ruins (18 x 16)
def L2(F, pal, state, common=False):
    """common=True: the ruin itself (walls, stove, post, the leader's chest place) - written by the step for both states"""
    w = pal["wood"]; w2 = pal["wood2"]; wool = pal["wool"]; car = pal["carpet"]
    U, V = F.U, F.V
    live = state == "live"
    if common:
        # two walls and a corner of a farmhouse: the back wall (v V-2) u 1..10, the left wall (u 1) v 5..V-2; ragged tops 3..5
        for u in range(1, 11):
            hgt = 5 - (u >= 7) - (u >= 9) * 2 + (1 if u in (2, 3) else 0)
            for dy in range(1, hgt + 1): F.put(u, V - 2, dy, RUIN.at(*F.at(u, V - 2, dy)))
        for v in range(5, V - 1):
            hgt = 5 - (v <= 7) * 2 - (v <= 5)
            for dy in range(1, hgt + 1): F.put(1, v, dy, RUIN.at(*F.at(1, v, dy)))
        # a window gap in the back wall, the stove with its chimney in the corner (cobble, a brick flue)
        F.put(5, V - 2, 2, "air"); F.put(5, V - 2, 3, "air")
        for dy in range(1, 4): F.put(2, V - 3, dy, "cobblestone")
        F.put(2, V - 3, 1, st("furnace", facing=F.d("front"), lit="false"))
        for dy in range(4, 9): F.put(2, V - 3, dy, "bricks" if dy < 8 else "cobblestone_wall")
        # the rubble of the fallen walls (slabs, a few stones)
        for (u, v) in ((11, V - 2), (12, V - 3), (1, 4), (2, 3)): F.put(u, v, 1, slab(pal["stone"][(u + v) % 2]))
        F.put(13, V - 2, 1, "mossy_cobblestone")
        # the post with the chains (the prisoner stands by it): a log post 3 high, a short beam, chains down
        pu, pv = U - 4, 4
        for dy in range(1, 4): F.put(pu, pv, dy, st("stripped_" + w + "_log", axis="y"))
        F.put(pu, pv, 4, st("stripped_" + w + "_log", axis=F.axis("u"))); F.put(pu + 1, pv, 4, st("stripped_" + w + "_log", axis=F.axis("u")))
        F.put(pu + 1, pv, 3, chain("y"))
        F.put(pu, pv - 1, 1, slab(pal["stone"][0]))
        # the table of barrels by the leader's place (the scrap of the map lies on it in both states)
        F.put(7, V - 5, 1, barrel("up")); F.put(8, V - 5, 1, barrel("up"))
        return dict(post=F.at(pu, pv, 1), prisoner=F.at(pu - 1, pv, 1), prisoner_yaw=F.world_yaw("front"),
                    chest=F.at(9, V - 4, 1), chest_facing=F.d("front"), table=F.at(7, V - 5, 1), sign=(U - 7, 1, "front"))
    # the tarp between the walls (live: stretched on two poles; gone: half fallen)
    for i in range(2, 9):
        for j in range(V - 9, V - 2):
            if not live and (i >= 6 or j < V - 6): continue
            dy = 5 if j >= V - 5 else 4
            F.put(i, j, dy, wool[(i * 3 + j) % 2])
    poles = [(8, V - 9), (2, V - 9)]
    for (u, v) in poles:
        top = 4 if live else (2 if u == 8 else 4)
        for dy in range(1, top): F.put(u, v, dy, st(w + "_fence"))
    if not live:
        for (u, v) in ((6, V - 6), (7, V - 6), (7, V - 7)): F.put(u, v, 1, wool[0])
    # the table of barrels (two barrels, a slab top) by the leader's place, the weapon rack by the left wall
    F.put(2, 6, 1, st(w2 + "_fence")); F.put(2, 7, 1, st(w2 + "_fence")); F.put(2, 6, 2, slab(w2)); F.put(2, 7, 2, slab(w2))
    # four bedrolls (gone: one)
    rolls = [(3, V - 4), (3, V - 6), (5, V - 7), (3, V - 8)] if live else [(3, V - 4)]
    for (u, v) in rolls: F.put(u, v, 1, car[0]); F.put(u + 1, v, 1, car[0])
    # the fire
    fu, fv = 11, V - 9
    F.put(fu, fv, 0, "stone"); F.put(fu, fv, 1, campfire(live))
    for (a, b) in ((-1, -1), (1, -1), (-1, 1), (1, 1)): F.put(fu + a, fv + b, 1, slab(pal["stone"][(a * b) % 2]))
    if not live:
        for (a, b) in ((0, 1), (1, 0), (-1, 0)): F.put(fu + a, fv + b, 1, st("gray_carpet"))
        F.put(fu + 3, fv + 2, 1, "cauldron")
        for (u, v, dy) in ((13, 6, 0), (6, 3, 0), (10, V - 4, 0)): F.put(u, v, dy, "bone_block")
        for (u, v) in ((14, 9), (9, 2), (4, 10)): F.put(u, v, 1, "dead_bush")
        F.put(12, V - 4, 1, barrel("up"))                       # an empty barrel left
    for (u, v, n) in ((U - 2, 2, 3), (U - 3, V - 3, 2), (6, 1, 4), (14, V - 2, 1)): F.put(u, v, 1, litter(n, F.d("front")), over=False)
    # the sentry stands on the left wall's top (v 9, the wall 5 high), the leader at the table, three sleep
    pts = [("sentry", 1, 9, 6, "front"), ("table", 8, V - 6, 1, "back"),
           ("sleep", 3, V - 4, 1, "right"), ("sleep", 3, V - 6, 1, "right"), ("sleep", 5, V - 7, 1, "right")]
    return dict(points=camp_points(F, pts), fire=F.at(fu, fv, 1), lights=[F.at(fu, fv, 1)] if live else [])


# ======================================================================== Л3. the rock shelter (12 x 10)
def L3_common(F, pal, rise_ok=True):
    """the shelter cut into the slope: the back 7 rows (v 3..9) are a cave under the rock: air L+1..L+3, the rock (stone) round it and
    over it (ceiling L+4..L+5, filled from the slope where it is lower), the soot over the entrance, the smoke slot over the fire"""
    U, V = F.U, F.V
    for u in range(0, U):
        for v in range(2, V):
            inner = 1 <= u <= U - 2 and 3 <= v <= V - 2
            x, z = F.xz(u, v); g = F.base(x, z)
            if inner:
                for dy in (1, 2, 3): F.put(u, v, dy, "air")
                for dy in (4, 5): F.put(u, v, dy, ROCK.at(x, g + dy, z))
                F.put(u, v, 0, GROUND_CAMP.at(x, g, z))
            else:                                               # the walls and the brow: rock from the floor to the ceiling
                for dy in range(1, 6): F.put(u, v, dy, ROCK.at(x, g + dy, z))
    # the brow over the porch (the overhang reaches out one row), soot over the entrance
    for u in range(1, U - 1):
        F.put(u, 2, 4, SOOT.at(*F.at(u, 2, 4))); F.put(u, 2, 5, SOOT.at(*F.at(u, 2, 5)))
        F.put(u, 1, 5, ROCK.at(*F.at(u, 1, 5)))
        if hsh(*F.at(u, 1, 4), 3610) < 0.5: F.put(u, 1, 4, stairs("cobblestone", F.d("back"), "top"))
    # the entrance: the front wall (v 2) open u 3..U-4, 3 high, with hides (banners) on the lintel
    for u in range(3, U - 3):
        for dy in (1, 2, 3): F.put(u, 2, dy, "air")
    fu, fv = U // 2, V - 2
    # the smoke slot over the fire: a 1 x 1 shaft through the rock up to the slope
    x, z = F.xz(fu, fv)
    for dy in range(4, 40):
        p = (x, F.base(x, z) + dy, z)
        F.v[p] = "minecraft:air"
        if F.base(x, z) + dy > G_TOP(x, z): break
    return dict(fire_cell=(fu, fv))


G_TOP = lambda x, z: 0            # set by r1_bands (the ground over the shelter, for the smoke slot)


def L3(F, pal, state):
    w = pal["wood"]; car = pal["carpet"]
    U, V = F.U, F.V
    live = state == "live"
    fu, fv = U // 2, V - 2
    F.put(fu, fv, 0, "stone"); F.put(fu, fv, 1, campfire(live))
    for (a, b) in ((-1, 0), (1, 0), (0, -1)): F.put(fu + a, fv + b, 1, slab(pal["stone"][a % 2]))
    # the hides on the lintel (live: three; gone: one torn)
    for u in range(3, U - 3):
        if live and u % 2 == 1 or (not live and u == 4):
            F.put(u, 1, 3, st(pal["banner"] + "_wall_banner", facing=F.d("front")))
    rolls = [(2, 4), (2, 6), (U - 4, 6)] if live else [(2, 4)]
    for (u, v) in rolls: F.put(u, v, 1, car[0]); F.put(u + 1, v, 1, car[1])
    # bones and hides, the crates
    F.put(U - 3, 4, 1, st("stripped_" + w + "_wood", axis="y")); F.put(U - 3, 3, 1, st(w + "_planks"))
    if live: F.put(U - 2 - 1, 4, 2, car[0])
    F.put(3, V - 2, 1, "bone_block" if not live else car[1])
    if not live:
        for (a, b) in ((1, 0), (-1, -1)): F.put(fu + a, fv + b - 1, 1, st("gray_carpet"))
        F.put(2, 3, 1, "cauldron"); F.put(U - 2, 0, 1, "dead_bush"); F.put(1, 1, 1, "dead_bush"); F.put(4, V - 2, 0, "bone_block")
    for (u, v, n) in ((1, 0, 3), (U - 2, 1, 2)): F.put(u, v, 1, litter(n, F.d("front")), over=False)
    pts = [("sentry", 3, 1, 1, "front"), ("fire", fu + 1, fv - 1, 1, "back"),
           ("sleep", 2, 4, 1, "right"), ("sleep", 2, 6, 1, "right"), ("sleep", U - 4, 6, 1, "left")]
    return dict(points=camp_points(F, pts), fire=F.at(fu, fv, 1), lights=[F.at(fu, fv, 1)] if live else [])


# ======================================================================== the traces
def C1(F, pal):
    """the plundered wagon (8 x 6) on its side at the trail: the body on its long side (planks standing), the wheels up, the torn bales,
    the dead horse (bone blocks and brown wool under a horse-cloth of carpet), the note on the ground by the wheel"""
    w = pal["wood"]
    U, V = F.U, F.V
    # the body lies on its side: a wall of planks (u 1..5, v 2) 2 high, the floor boards standing (trapdoors) at v 1, the axle stubs
    for u in range(1, 6):
        F.put(u, 2, 1, st(w + "_planks")); F.put(u, 2, 2, slab(w, "bottom") if u in (1, 5) else st(w + "_planks"))
        F.put(u, 3, 1, trapdoor(w, F.d("back"), open_=True))
    for u in (2, 4):
        F.put(u, 1, 1, trapdoor(w, F.d("front"), open_=True))          # a wheel standing up, against the body
    F.put(6, 3, 1, trapdoor(w, F.d("front")))                          # a wheel lying flat
    # the bales slit open: wool blocks, carpets spilled
    F.put(1, 4, 1, "white_wool"); F.put(2, 4, 1, st("white_carpet")); F.put(1, 5, 1, st("brown_carpet")); F.put(3, 5, 1, st("white_carpet"))
    # the dead horse: two bone blocks with a horse-cloth (brown wool / carpet) over them
    F.put(5, 5, 1, "bone_block"); F.put(6, 5, 1, "brown_wool"); F.put(7, 5, 1, st("bone_block", axis="y"))
    F.put(6, 5, 2, st("brown_carpet"))
    note = F.at(3, 0, 1)
    return dict(note=note, arrows=[F.at(2, 2, 1), F.at(4, 2, 2)], sign=None)


def C2_common(F, pal):
    """the burnt farmhouse (20 x 16): stone walls without a roof (burnt patches), the charred beams inside, the well with the dropped
    bucket, the burnt fence round the empty garden, the cellar under a trapdoor with the barrel of odds and ends"""
    w2 = pal["wood2"]
    U, V = F.U, F.V
    hu1, hu2, hv1, hv2 = 2, 10, V - 10, V - 2           # the house 9 x 9 at the back-left
    for u in range(hu1, hu2 + 1):
        for v in range(hv1, hv2 + 1):
            edge = u in (hu1, hu2) or v in (hv1, hv2)
            x, y, z = F.at(u, v, 0)
            F.put(u, v, 0, BURNT.at(x, y, z) if not edge else "cobblestone")
            if not edge: continue
            hgt = 4 - (1 if (u + v) % 3 == 0 else 0) - (2 if (u > 7 and v == hv1) else 0)
            for dy in range(1, hgt + 1):
                xx, yy, zz = F.at(u, v, dy)
                F.put(u, v, dy, BURNT.at(xx, yy, zz) if hsh(xx, yy, zz, 3620) < 0.45 + 0.1 * dy else RUIN.at(xx, yy, zz))
    # the door gap (front wall) and two window gaps
    for dy in (1, 2): F.put(6, hv1, dy, "air")
    F.put(hu1, hv1 + 4, 2, "air"); F.put(hu2, hv1 + 3, 2, "air")
    # the charred beams lying inside, coal and ash
    for u in range(hu1 + 1, hu1 + 5): F.put(u, hv1 + 3, 1, st("stripped_dark_oak_log", axis=F.axis("u")))
    F.put(hu1 + 2, hv1 + 5, 1, st("dark_oak_log", axis=F.axis("v"))); F.put(hu1 + 2, hv1 + 6, 1, st("dark_oak_log", axis=F.axis("v")))
    for (u, v) in ((hu1 + 5, hv1 + 5), (hu1 + 6, hv1 + 2), (hu1 + 1, hv1 + 7), (hu1 + 4, hv1 + 6)): F.put(u, v, 1, st("gray_carpet"))
    F.put(hu1 + 6, hv1 + 6, 1, "coal_block")
    # the cellar: a trapdoor in the floor (u hu1+6, v hv1+3), a ladder down 4, a room 3 x 3 (floor -4), the barrel in its corner
    cu, cv = hu1 + 6, hv1 + 3
    for a in range(-1, 2):
        for b in range(0, 3):
            for dy in (-5, -4, -3, -2, -1):
                x, y, z = F.at(cu + a, cv + b, dy)
                F.put(cu + a, cv + b, dy, "air" if dy in (-4, -3, -2) else "cobbled_deepslate")
    for a in range(-2, 3):
        for b in range(-1, 4):
            if -1 <= a <= 1 and 0 <= b <= 2: continue
            for dy in (-4, -3, -2): F.put(cu + a, cv + b, dy, "cobbled_deepslate")
    F.put(cu, cv, 0, trapdoor("spruce", F.d("back"), "top", open_=False))
    for dy in (-1,): F.put(cu, cv, dy, "air")
    for dy in (-4, -3, -2, -1): F.put(cu, cv + (0 if dy == -1 else 0), dy, st("ladder", facing=F.d("front"), waterlogged="false")) if False else None
    # the ladder on the cellar's front wall under the trapdoor (on the cell v cv, attached to v cv-1)
    for dy in (-4, -3, -2, -1): F.put(cu, cv, dy, st("ladder", facing=F.d("back"), waterlogged="false"))
    for dy in (-4, -3, -2, -1, 0):
        x, y, z = F.at(cu, cv - 1, dy)
        if dy < 0: F.put(cu, cv - 1, dy, "cobbled_deepslate")
    bar = F.at(cu + 1, cv + 2, -4)
    # the well (dry): a ring of cobble round a 1 x 1 shaft 4 deep, two fence posts and a slab roof, the bucket on the rim (decor)
    wu, wv = 14, 6
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if (a, b) == (0, 0):
                for dy in range(-4, 1): F.put(wu, wv, dy, "air")
                F.put(wu, wv, -5, "gravel" if False else "cobblestone")
                continue
            F.put(wu + a, wv + b, 1, "cobblestone" if (a == 0 or b == 0) else "mossy_cobblestone")
            for dy in range(-4, 1): F.put(wu + a, wv + b, dy, "cobblestone")
    for (a, b) in ((-1, -1), (1, 1)):
        F.put(wu + a, wv + b, 2, st(w2 + "_fence")); F.put(wu + a, wv + b, 3, st(w2 + "_fence"))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): F.put(wu + a, wv + b, 4, slab("cobblestone") if (a + b) % 2 else slab(w2))
    # the burnt fence round the empty garden (u 12..18, v V-8..V-2), broken; coarse rows inside
    for u in range(12, 19):
        for v in range(V - 8, V - 1):
            edge = u in (12, 18) or v in (V - 8, V - 2)
            if edge:
                if hsh(*F.at(u, v, 1), 3621) < 0.7: F.put(u, v, 1, st("dark_oak_fence"))
            else:
                F.put(u, v, 0, "coarse_dirt" if v % 2 else "rooted_dirt")
                if hsh(*F.at(u, v, 1), 3622) < 0.25: F.put(u, v, 1, "dead_bush")
    note = F.at(7, hv1 - 1, 1)
    return dict(note=note, barrel=bar, barrel_facing="up", bucket=F.at(wu + 1, wv, 2), sign=(14, 1, "front"))


def C3(F, pal):
    """the plundered camp of the travellers (10 x 8): the cooled fire, the pot upside down (decor), the bedrolls overturned, the slit
    sack, the band's sign on a stone"""
    U, V = F.U, F.V
    fu, fv = 5, 4
    F.put(fu, fv, 1, campfire(False)); F.put(fu + 1, fv, 1, st("gray_carpet")); F.put(fu, fv + 1, 1, st("gray_carpet"))
    for (a, b) in ((-1, -1), (1, 1), (-1, 1)): F.put(fu + a, fv + b, 1, slab("cobblestone"))
    # overturned bedrolls: carpets askew, a wool block on its side
    F.put(2, 3, 1, st("red_carpet")); F.put(2, 4, 1, st("red_carpet")); F.put(3, 6, 1, st("light_gray_carpet")); F.put(1, 6, 1, "light_gray_wool")
    # the slit sack (white wool) and its spilt grain (hay slab? no: carpets), the stick of a walking staff (fence)
    F.put(7, 6, 1, "white_wool"); F.put(8, 6, 1, st("white_carpet")); F.put(8, 5, 1, st("yellow_carpet"))
    F.put(7, 2, 1, st("spruce_fence"))
    note = F.at(4, 2, 1)
    return dict(note=note, pot=F.at(6, 2, 1), flowers=F.at(3, 2, 1), sign=(U - 6, V - 2, "front"))


def C4(F, pal, sign_nbt):
    """the hanging oak (6 x 6) at the fork: a dark oak 2 x 2 with thick boughs, empty nooses of chain on the boughs, the sign below"""
    U, V = F.U, F.V
    tu, tv = 2, 3
    H = 9
    for dy in range(1, H + 1):
        for (a, b) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            F.put(tu + a, tv + b, dy, st("dark_oak_log", axis="y"))
    # roots
    for (a, b) in ((-1, 0), (2, 1), (0, 2), (1, -1)): F.put(tu + a, tv + b, 0, "rooted_dirt"); F.put(tu + a, tv + b, 1, st("dark_oak_wood", axis="y"))
    # thick boughs: towards the front-right (over the trail) and the left
    bough = []
    for k in range(1, 5):
        F.put(tu + 1 + k, tv, 6 + (k > 2), st("dark_oak_log", axis=F.axis("u"))); bough.append((tu + 1 + k, tv, 6 + (k > 2)))
    for k in range(1, 4):
        F.put(tu - k, tv + 1, 7, st("dark_oak_log", axis=F.axis("u"))); bough.append((tu - k, tv + 1, 7))
    for k in range(1, 3): F.put(tu, tv - k, 8, st("dark_oak_log", axis=F.axis("v")))
    # a sparse crown of dark oak leaves round the top
    for a in range(-2, 4):
        for b in range(-2, 4):
            for dy in (H, H + 1, H + 2):
                if abs(a - 0.5) + abs(b - 0.5) > 3.5 - (dy - H): continue
                if hsh(*F.at(tu + a, tv + b, dy), 3630) < 0.35: continue
                F.put(tu + a, tv + b, dy, st("dark_oak_leaves", distance="1", persistent="true", waterlogged="false"), over=False)
    # the nooses: chains hanging 2..3 from the boughs (an empty loop: a chain and a short chain lower)
    nooses = [(tu + 3, tv, 6), (tu + 4, tv, 7), (tu - 2, tv + 1, 7)]
    for (u, v, top) in nooses:
        n = 2 if (u + v) % 2 else 3
        for k in range(1, n + 1): F.put(u, v, top - k, chain("y"))
    # the sign on a post in front of the tree (dark oak), facing the trail
    F.put(tu, 1, 1, st("dark_oak_fence"))
    F.put(tu, 1, 2, st("dark_oak_sign", rotation={"north": "8", "south": "0", "west": "4", "east": "12"}[F.d("front")], waterlogged="false") + sign_nbt)
    return dict(sign_at=F.at(tu, 1, 2), nooses=[F.at(u, v, top - 1) for (u, v, top) in nooses], sign=(U - 5, V - 1, "left"))
