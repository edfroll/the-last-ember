"""T-038: the model of the Hollow Oak (python3 tools/build/r1_hollow_oak.py -> server/build/r1/hollow_oak.txt, hollow_oak_terrain.bin,
hollow_oak.json, hollow_oak_place.json, hollow_oak_deco.json, the plan docs/reports/T-038/hollow_oak_plan.png; the datapack through
hollow_oak_dp.py).

Cells are given relative to the axis (dx, dz); L = the floor (ground) of the shop, feet L+1.
  trunk   hollow, a ragged ring: the shop cells (d <= R_IN = 3.61: a round room 7 x 7), the wall d <= R_OUT (4.5) and by noise d <= R_RAG
          (5.1): 1..2 thick; bark dark oak wood and stripped dark oak in noise patches, pale oak wood here and there; moss on the north;
          shelf mushrooms in a spiral like steps; no leaves; the rim ragged at L+H
  shop    air L+1..L+4 (4 high), the counter on the diagonal x+z = 2 opposite the way in (barrels, upside-down stairs, slabs), the dealer
          behind it at (2, 2) on a stair seat; the stair along the west wall s1..s4 to the south, s5 to the east; 3 candles of 2..3
  nest    the floor L+5, air L+6..L+9, the ceiling L+10: a wool bed, a small chest, herbs under the ceiling, a window to the south-east
  way in  the slot (-3,-3), (-4,-3) (air L+1..L+2), two trodden cells of coarse dirt (-5,-3), (-6,-3) between two roots, the low vault of
          a root log at L+3 over (-5,-3); no door
  roots   5 buttresses 3..6 out (dark oak log, rooted dirt, mangrove roots), the two by the way in
  boughs  4 thick bare knotty boughs at the top (2 x 2 at the trunk), one broken; the south-east one with hanging moss and 2 pendants"""
import json, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hollow_oak_plan as P
from hollow_oak_plan import ix, R_IN, R_OUT, R_RAG, SLOT, THRESH, HALF, SEAM
from scanio import NONE, write_grid
from lib import B as _B, h as _h

ROOT = P.ROOT; OUT = P.OUT
def hsh(x, y, z, s=0): return _h(int(x), int(y), int(z), int(s))


class B(_B):
    def set(self, x, y, z, s): _B.set(self, int(x), int(y), int(z), s if s.startswith("minecraft:") else "minecraft:" + s)
    def get(self, x, y, z): return _B.get(self, int(x), int(y), int(z))


TREE = re.compile(r"minecraft:(oak|birch|spruce|dark_oak|jungle|acacia|mangrove|cherry|pale_oak|azalea|flowering_azalea|poplar)_(log|leaves|wood)$"
                  r"|minecraft:(vine|cocoa|bee_nest|mangrove_roots|mangrove_propagule|moss_carpet|pale_hanging_moss)$")
S_FOREST, R_STONE = 2, 0
STAIRS = [((-3, -1), 1, "south"), ((-3, 0), 2, "south"), ((-3, 1), 3, "south"), ((-3, 2), 4, "south"), ((-2, 2), 5, "east")]
OPENING = [(-3, 0), (-3, 1), (-3, 2)]           # the upper floor open over the steps (3 blocks over each step)
RAIL = [(-3, -1), (-2, 0), (-2, 1)]              # fences round the opening at L+6
COUNTER = [(-1, 3), (0, 2), (1, 1), (2, 0), (3, -1)]
SEAT = (2, 2); DEALER_YAW = 135.0                # she looks north-west, to the way in
BED = [(1, -2), (2, -2)]; NEST_CHEST = (-1, -3)
WINDOW = [(3, 3), (4, 3), (3, 4)]                # the hollow-window of the nest to the south-east, L+7..L+8
FLANKS = {-2: [(-5, 3), (-6, 3), (-7, 2), (-8, 1)], -4: [(-5, 3), (-6, 3), (-7, 2), (-8, 1)]}   # rows of the roots by the way in: (dx, height)
VAULT = (-5, -3)
ROOTS = [(15, 6), (75, 4), (135, 5), (290, 3)]   # the other buttresses: (angle from east, clockwise in x/z, length beyond the wall)
BOUGHS = [(45, -6, 5, False, True), (160, -3, 4, False, False), (250, -5, 3, True, False), (320, -2, 5, False, False)]
# (angle, height under the top, length beyond the rim, broken, the one with moss and pendants: south-east, angle measured to +z)


def bark(x, y, z):
    """patches of 3 x 4 x 3: dark oak wood, stripped dark oak wood, pale oak wood here and there"""
    v = hsh(x // 3, y // 4, z // 3, 3801) * 0.7 + hsh(x, y, z, 3802) * 0.3
    if v < 0.55: return "dark_oak_wood[axis=y]"
    if v < 0.9: return "stripped_dark_oak_wood[axis=y]"
    return "pale_oak_wood[axis=y]"


def cells_r(rmax):
    return [(dx, dz) for dx in range(-int(rmax) - 1, int(rmax) + 2) for dz in range(-int(rmax) - 1, int(rmax) + 2) if math.hypot(dx, dz) <= rmax]


def wall_cells(cx, cz):
    out = set()
    for dx, dz in cells_r(R_RAG):
        d = math.hypot(dx, dz)
        if d <= R_IN: continue
        if d <= R_OUT or hsh(cx + dx, 0, cz + dz, 3803) < 0.5: out.add((dx, dz))
    out |= {SLOT[0], SLOT[1]}                    # the slot's walls stand over it (the last pendant's fence hangs on them)
    return out


def build(sp):
    cx, cz = sp["axis"]; L = sp["L"]; H = sp["H"]; top = L + H
    bx = P.box(); gr = P.grids(bx); bf = gr["before"]
    b = B("hollow_oak"); deco = set(); meta = dict(axis=[cx, cz], L=L, H=H, top=top)
    T = bf.copy()
    rect = P.rect_of(cx, cz)
    X, Z = gr["X"], gr["Z"]
    # ---- the ground: the work cells level on L, 1:1 slopes round them inside the place + seam
    work = np.zeros(T.shape, bool)
    for (x, z) in P.work_cells(cx, cz): work[ix(gr, x, z)] = True
    wc = np.array(P.work_cells(cx, cz), float)
    dist = np.hypot(X[..., None] - wc[:, 0], Z[..., None] - wc[:, 1]).min(axis=2)
    inplace = P.rect_dist((rect[0] - SEAM, rect[1] - SEAM, rect[2] + SEAM, rect[3] + SEAM), X, Z) <= 0
    T = np.where(work, L, np.clip(bf, np.floor(L - dist).astype(np.int32), np.ceil(L + dist).astype(np.int32)))
    T = np.where(inplace, T, bf).astype(np.int32)
    def g(x, z): return int(T[ix(gr, x, z)])
    # the vanilla trees whose trunks stand in the place (+2) and every leaf over the place go
    treebox = (rect[0] - SEAM, rect[1] - SEAM, rect[2] + SEAM, rect[3] + SEAM)
    trunks = set()
    blocks = _world_scan(TREE, treebox)
    for (x, y, z, nm) in blocks:
        if "_log" in nm and rect[0] - 2 <= x <= rect[2] + 2 and rect[1] - 2 <= z <= rect[3] + 2: trunks.add((x, z))
    near_trunk = lambda x, z: any(abs(x - a) <= 4 and abs(z - c) <= 4 for (a, c) in trunks)
    for (x, y, z, nm) in blocks:
        inr = rect[0] <= x <= rect[2] and rect[1] <= z <= rect[3]
        if (x, z) in trunks or (inr and y > g(x, z)) or ("leaves" in nm and near_trunk(x, z) and P.rect_dist(treebox, x, z) <= 0):
            if y > g(x, z): b.set(x, y, z, "air")
    # ---- the trunk
    W = wall_cells(cx, cz); meta["wall"] = sorted(list(c) for c in W)
    rim = {}
    for (dx, dz) in W:
        d = math.hypot(dx, dz); x, z = cx + dx, cz + dz
        notch = 3 if hsh(x, 1, z, 3804) < 0.18 else 0
        rim[(dx, dz)] = top - int(hsh(x, 2, z, 3805) * (3 if d > R_OUT else 2)) - notch
        for y in range(L - 2, rim[(dx, dz)] + 1):
            s = bark(x, y, z)
            if dz < 0 and abs(dx) <= 4 and math.hypot(dx, dz) > 4.0 and L + 1 <= y <= L + 9 and hsh(x, y, z, 3806) < 0.55: s = "moss_block"
            b.set(x, y, z, s)
        for y in range(rim[(dx, dz)] + 1, top + 4): b.set(x, y, z, "air")
    # the shop, the nest, the hollow above
    shop = [(dx, dz) for dx, dz in cells_r(R_IN)]
    meta["shop"] = shop
    for (dx, dz) in shop:
        x, z = cx + dx, cz + dz
        b.set(x, L, z, ["rooted_dirt", "coarse_dirt", "packed_mud", "rooted_dirt"][int(hsh(x, L, z, 3807) * 4)])
        for y in range(L + 1, L + 5): b.set(x, y, z, "air")
        b.set(x, L + 5, z, "stripped_dark_oak_wood[axis=y]" if hsh(x, 5, z, 3808) < 0.3 else "dark_oak_planks")
        for y in range(L + 6, L + 10): b.set(x, y, z, "air")
        b.set(x, L + 10, z, bark(x, L + 10, z))
        for y in range(L + 11, top + 4): b.set(x, y, z, "air")
    # the way in: the slot, the trodden cells, the roots on both sides, the low vault
    for (dx, dz) in SLOT:
        x, z = cx + dx, cz + dz
        b.set(x, L, z, "coarse_dirt"); b.set(x, L + 1, z, "air"); b.set(x, L + 2, z, "air")
        b.set(x, L + 3, z, "dark_oak_log[axis=x]")
    for (dx, dz) in THRESH:
        x, z = cx + dx, cz + dz
        b.set(x, L, z, "coarse_dirt")
        for y in range(L + 1, L + 5): b.set(x, y, z, "air")
    for row, cells in FLANKS.items():
        for (dx, hgt) in cells:
            x, z = cx + dx, cz + row; gy = g(x, z)
            for y in range(gy - 1, gy + hgt + 1):
                s = "rooted_dirt" if y <= gy else ("mangrove_roots" if y == gy + hgt and hgt <= 2 else "dark_oak_log[axis=x]")
                b.set(x, y, z, s)
            for y in range(gy + hgt + 1, gy + 6):
                if b.get(x, y, z) is None: b.set(x, y, z, "air")
            if row == -4 and hgt >= 2 and hsh(x, 0, z, 3809) < 0.7: b.set(x, gy + hgt + 1, z, "moss_carpet")
    vx, vz = cx + VAULT[0], cz + VAULT[1]
    b.set(vx, L + 3, vz, "dark_oak_log[axis=z]")
    b.set(vx, L + 4, vz, "mangrove_roots[waterlogged=false]")
    for (dx, dz) in ((-6, -3),): b.set(cx + dx, L + 3, cz + dz, "hanging_roots[waterlogged=false]")
    # the other buttresses
    for k, (ang, n) in enumerate(ROOTS):
        a = math.radians(ang); ux, uz = math.cos(a), math.sin(a)
        r0 = R_OUT - 0.5; r1_ = R_OUT + n; steps = int((r1_ - r0) / 0.5) + 1
        seen = set()
        for s_ in range(steps):
            r = r0 + s_ * 0.5; t = (r - r0) / (r1_ - r0)
            x = int(round(cx + 0.5 + ux * r - 0.5)); z = int(round(cz + 0.5 + uz * r - 0.5))
            if not (rect[0] <= x <= rect[2] and rect[1] <= z <= rect[3]) or (x, z) in seen: continue
            if (x - cx, z - cz) in W or math.hypot(x - cx, z - cz) <= R_IN: continue
            seen.add((x, z))
            hgt = max(1, int(round(3.4 * (1 - t))) + 1)
            wide = [(x, z)] + ([(x + (1 if abs(uz) > abs(ux) else 0), z + (1 if abs(ux) >= abs(uz) else 0))] if t < 0.45 else [])
            for (px, pz) in wide:
                if (px - cx, pz - cz) in W or math.hypot(px - cx, pz - cz) <= R_IN: continue
                gy = g(px, pz)
                axis = "x" if abs(ux) >= abs(uz) else "z"
                for y in range(gy - 1, gy + hgt + 1):
                    s = "rooted_dirt" if y <= gy else ("mangrove_roots[waterlogged=false]" if t > 0.75 else "dark_oak_log[axis=%s]" % axis)
                    if y == gy + hgt and hsh(px, y, pz, 3810 + k) < 0.3: s = "dark_oak_wood[axis=y]"
                    b.set(px, y, pz, s)
                if pz < cz and hsh(px, 1, pz, 3811) < 0.6: b.set(px, gy + hgt + 1, pz, "moss_carpet")
                for y in range(gy + hgt + 1 + (1 if pz < cz else 0), gy + 5):
                    if b.get(px, y, pz) is None: b.set(px, y, pz, "air")
    # moss carpet round the north foot
    for (dx, dz) in cells_r(R_RAG + 1.5):
        if dz >= -2 or math.hypot(dx, dz) <= R_RAG: continue
        x, z = cx + dx, cz + dz
        if b.get(x, g(x, z) + 1, z) is None and hsh(x, 3, z, 3812) < 0.45 and (dx, dz) not in THRESH and dz != -3:
            b.set(x, g(x, z) + 1, z, "moss_carpet")
    # shelf mushrooms like steps round the outside (a spiral)
    for k in range(9):
        a = math.radians(60 + k * 47); y = L + 3 + k * 2
        ux, uz = math.cos(a), math.sin(a)
        best = None
        for r in np.arange(R_OUT - 0.5, R_RAG + 2, 0.25):
            px, pz = int(math.floor(cx + 0.5 + ux * r)), int(math.floor(cz + 0.5 + uz * r))
            if (px - cx, pz - cz) not in W and math.hypot(px - cx, pz - cz) > R_IN:
                best = (px, pz); break
        if best is None or y >= top - 3: continue
        px, pz = best
        face = max((("east", px - cx), ("west", cx - px), ("south", pz - cz), ("north", cz - pz)), key=lambda q: q[1])[0]
        back = {"east": (-1, 0), "west": (1, 0), "south": (0, -1), "north": (0, 1)}[face]
        if (px + back[0] - cx, pz + back[1] - cz) not in W: continue
        if b.get(px, y, pz) in (None, "minecraft:air"): b.set(px, y, pz, "shelf_mushroom[age=1,facing=%s]" % face)
    # ---- the shop's furniture
    for (dx, dz), k in zip(COUNTER, range(5)):
        x, z = cx + dx, cz + dz
        if k % 2 == 0: b.set(x, L + 1, z, "barrel[facing=up,open=false]"); b.set(x, L + 2, z, "dark_oak_slab[type=bottom,waterlogged=false]" if k != 2 else "air")
        else: b.set(x, L + 1, z, "dark_oak_stairs[facing=%s,half=top,shape=straight,waterlogged=false]" % ("east" if k == 1 else "south"))
    candles = []
    def candle(x, y, z, n):
        b.set(x, y, z, "candle[candles=%d,lit=true,waterlogged=false]" % n); candles.append([x, y, z, n])
    candle(cx + 3, L + 2, cz - 1, 3)                         # on the end barrel of the counter (not between the dealer and a buyer)
    # the seat behind the counter
    sx, sz = cx + SEAT[0], cz + SEAT[1]
    b.set(sx, L + 1, sz, "dark_oak_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]")
    # shelves on the south-east wall behind her: slabs on the wall at L+3, the junk on them (displays)
    shelves = [(3, 1), (2, 3), (1, 3), (3, 2)]
    for (dx, dz) in shelves:
        x, z = cx + dx, cz + dz
        if (dx, dz) in shop: b.set(x, L + 3, z, "dark_oak_slab[type=bottom,waterlogged=false]")
    candle(cx + 3, L + 4, cz + 1, 2)                         # on the shelf (3, 1)
    # under the stair: barrels and planks; the stair; the opening, the rail
    fill = {(-3, 0): 1, (-3, 1): 2, (-3, 2): 3}
    for (dx, dz), n in fill.items():
        for y in range(L + 1, L + 1 + n): b.set(cx + dx, y, cz + dz, "barrel[facing=west,open=false]" if y == L + 1 else "dark_oak_planks")
    for (dx, dz), lv, face in STAIRS:
        b.set(cx + dx, L + lv, cz + dz, "dark_oak_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]" % face)
    for (dx, dz) in OPENING:
        for y in range(L + 5, L + 8):
            if (dx, dz) in shop: b.set(cx + dx, y, cz + dz, "air")
    for (dx, dz) in RAIL:
        b.set(cx + dx, L + 6, cz + dz, "dark_oak_fence")   # connections: tools/build/connect.py
    # a chest on the floor, bundles (brown wool + carpets) by the walls, a bell under the upper floor, a birdcage
    b.set(cx + 1, L + 1, cz - 3, "chest[facing=south,type=single,waterlogged=false]")      # decoration: empty
    for (dx, dz), s in (((2, -3), "brown_wool"), ((-2, 3), "brown_wool"), ((0, -3), "brown_carpet")):
        if (dx, dz) in shop: b.set(cx + dx, L + 1, cz + dz, "minecraft:" + s)
    b.set(cx, L + 4, cz - 2, "bell[attachment=ceiling,facing=south,powered=false]")
    b.set(cx - 2, L + 4, cz + 2, "iron_chain[axis=y,waterlogged=false]"); b.set(cx - 2, L + 3, cz + 2, "iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]")
    candle(cx - 2, L + 2, cz + 3, 2)                         # on the bundle by the west wall
    # ---- the nest
    bx_, bz_ = cx + BED[0][0], cz + BED[0][1]
    b.set(bx_, L + 6, bz_, "brown_bed[facing=east,occupied=false,part=foot]")
    b.set(cx + BED[1][0], L + 6, cz + BED[1][1], "brown_bed[facing=east,occupied=false,part=head]")
    for (dx, dz) in ((1, -1), (2, -1), (0, -2)):
        b.set(cx + dx, L + 6, cz + dz, ["white_carpet", "light_gray_carpet", "brown_carpet"][int(hsh(dx, 6, dz, 3813) * 3)])
    b.set(cx + NEST_CHEST[0], L + 6, cz + NEST_CHEST[1], "chest[facing=south,type=single,waterlogged=false]")
    for (dx, dz) in shop:
        if hsh(cx + dx, 9, cz + dz, 3814) < 0.35 and (dx, dz) not in OPENING:
            b.set(cx + dx, L + 9, cz + dz, "hanging_roots[waterlogged=false]" if hsh(cx + dx, 8, cz + dz, 3815) < 0.5 else "pale_hanging_moss[tip=true]")
    for (dx, dz) in WINDOW:
        for y in (L + 7, L + 8):
            if (dx, dz) in W: b.set(cx + dx, y, cz + dz, "air")
    # ---- the boughs
    boughs = []
    for (ang, dy, n, broken, moss) in BOUGHS:
        a = math.radians(ang); ux, uz = math.cos(a), math.sin(a)
        y0 = top + dy; pts = []
        axis = "x" if abs(ux) >= abs(uz) else "z"
        length = R_RAG + (n - (2 if broken else 0))
        r = R_IN
        while r <= length:
            x = int(math.floor(cx + 0.5 + ux * r)); z = int(math.floor(cz + 0.5 + uz * r)); y = y0 + int((r - R_IN) / 2.2)
            if not (rect[0] <= x <= rect[2] and rect[1] <= z <= rect[3]): break
            thick = r < R_RAG + 1.5
            for (ox, oy, oz) in ([(0, 0, 0), (0, 1, 0)] + ([(1 if axis == "z" else 0, 0, 1 if axis == "x" else 0)] if thick else [])):
                if b.get(x + ox, y + oy, z + oz) in (None, "minecraft:air"):
                    s = "dark_oak_log[axis=%s]" % axis if hsh(x + ox, y + oy, z + oz, 3816) > 0.15 else "dark_oak_wood[axis=y]"   # knots
                    b.set(x + ox, y + oy, z + oz, s)
            pts.append([x, y, z]); r += 0.5
        if broken and pts:                       # the broken end: a splintered stub
            x, y, z = pts[-1]; b.set(x, y + 1, z, "stripped_dark_oak_wood[axis=y]"); b.set(x, y + 2, z, "dark_oak_fence")
        bo = dict(angle=ang, pts=pts, broken=broken, moss=moss); boughs.append(bo)
        if moss and pts:
            hang = []
            for i, (x, y, z) in enumerate(pts[3:], 3):
                if hsh(x, y, z, 3817) < 0.55 and b.get(x, y - 1, z) in (None, "minecraft:air"):
                    ln = 1 + int(hsh(x, y, z, 3818) * 3)
                    for k in range(ln): b.set(x, y - 1 - k, z, "pale_hanging_moss[tip=%s]" % ("true" if k == ln - 1 else "false"))
            # the two pendants of the bough: a chain of 2 under the bough, the display under it
            uniq = []
            for p_ in pts:
                if (p_[0], p_[2]) not in [(q[0], q[2]) for q in uniq]: uniq.append(p_)
            for p_ in (uniq[len(uniq) // 2], uniq[-2]) if len(uniq) >= 3 else ():
                x, y, z = p_
                for k in (1, 2): b.set(x, y - k, z, "iron_chain[axis=y,waterlogged=false]")
                hang.append(dict(x=x + 0.5, y=y - 2.6, z=z + 0.5))
            bo["pendants"] = hang
    meta["boughs"] = boughs
    meta["candles"] = candles
    # ---- clear what stands over the new ground in the place + seam (plants, snow)
    for i, j in zip(*np.nonzero(inplace)):
        x, z = j + gr["x1"], i + gr["z1"]; t = int(T[i, j]); topw = max(int(gr["btop"][i, j]), int(gr["top"][i, j]))
        if t != int(bf[i, j]) or (rect[0] <= x <= rect[2] and rect[1] <= z <= rect[3]):
            for y in range(t + 1, max(topw, t) + 1):
                if b.get(x, y, z) is None: b.set(x, y, z, "air")
    # ---- the pendants of the way (decoration outside the place: hollow_oak_deco.json)
    pend = []
    for k, p_ in enumerate(sp["pendants"]):
        q = dict(p_)
        if "tree" in p_:
            tx, tz = p_["tree"]; ox, oz = p_["out"]; ex, yb, ez = p_["bough"]
            back = {(1, 0): "west", (-1, 0): "east", (0, 1): "north", (0, -1): "south"}[(ox, oz)]
            fwd = {"west": "east", "east": "west", "north": "south", "south": "north"}[back]
            for i_ in range(1, p_["run"] + 1):       # explicit sides: the trunk of a vanilla tree is not in the buffer
                st = {d_: "false" for d_ in ("east", "north", "south", "west")}; st[back] = "true"
                if i_ < p_["run"]: st[fwd] = "true"
                b.set(tx + ox * i_, yb, tz + oz * i_, "dark_oak_fence[%s,waterlogged=false]" % ",".join("%s=%s" % kv for kv in sorted(st.items())))
                deco.add((tx + ox * i_, tz + oz * i_))
            gy = P_ground(p_)
            for y in range(int(math.floor(p_["y"])) + 1, yb):
                b.set(ex, y, ez, "iron_chain[axis=y,waterlogged=false]")
            for y in range(gy + 1, int(math.floor(p_["y"])) + 1):
                b.set(ex, y, ez, "air")
            deco.add((ex, ez))
        elif "stake" in p_:
            sx_, sy_, sz_ = p_["stake"]; wx, ty, wz = p_["bar"]
            for y in range(sy_ + 1, ty + 1): b.set(sx_, y, sz_, "dark_oak_fence")
            b.set(wx, ty, wz, "dark_oak_fence")
            b.set(sx_, sy_, sz_, "coarse_dirt")
            for y in range(int(math.floor(p_["y"])) + 1, ty): b.set(wx, y, wz, "iron_chain[axis=y,waterlogged=false]")
            for y in range(P_ground(p_) + 1, int(math.floor(p_["y"])) + 1): b.set(wx, y, wz, "air")
            deco.update({(sx_, sz_), (wx, wz)})
        else:                                    # the last one: a fence out of the trunk over the low vault
            ex, yb, ez = p_["bough"]
            b.set(ex, yb, ez, "dark_oak_fence")
        pend.append(q)
    for bo in boughs:
        for hp in bo.get("pendants", []): pend.append(dict(hp, kind=P.KINDS[len(pend) % len(P.KINDS)], bough_of_oak=True))
    meta["pendants"] = pend
    deco -= {(x, z) for x in range(rect[0] - SEAM, rect[2] + SEAM + 1) for z in range(rect[1] - SEAM, rect[3] + SEAM + 1)}
    meta["deco"] = sorted(list(c) for c in deco)
    # ---- points
    meta["seat"] = [sx, L + 1, sz]
    meta["dealer"] = dict(x=sx + 0.5, y=L + 1.6, z=sz + 0.5, yaw=DEALER_YAW)
    meta["trader"] = [sx, L + 1, sz]
    meta["entry"] = [cx + SLOT[1][0], L + 1, cz + SLOT[1][1]]
    meta["threshold"] = [[cx + a, L + 1, cz + c] for a, c in THRESH]
    meta["corridor_end"] = [cx + P.CORRIDOR_END[0], cz + P.CORRIDOR_END[1]]
    meta["counter_front"] = [cx - 0, L + 1, cz + 0]          # the cell in front of the counter (0, 0)
    meta["stairs"] = [[cx + dx, L + lv, cz + dz, face] for (dx, dz), lv, face in STAIRS]
    meta["nest"] = [cx, L + 6, cz]
    meta["nest_chest"] = [cx + NEST_CHEST[0], L + 6, cz + NEST_CHEST[1]]
    meta["shop_chest"] = [cx + 1, L + 1, cz - 3]
    meta["barrels"] = [[cx + dx, L + 1, cz + dz] for (dx, dz), k in zip(COUNTER, range(5)) if k % 2 == 0] + [[cx - 3, L + 1, cz + 0]]
    meta["window"] = [[cx + dx, L + 7, cz + dz] for dx, dz in WINDOW]
    meta["oak"] = dict(axis=[cx, cz], L=L, top=top, top_point=[cx + 0.5, top + 0.5, cz + 0.5], ignore=list(rect))
    meta["rect"] = list(rect); meta["margin"] = SEAM
    meta["zone"] = [cx - HALF, L - 2, cz - HALF, cx + HALF, top + 2, cz + HALF]
    meta["way"] = sp["way"]; meta["trail_cell"] = sp["rules"]["trail_cell"]
    meta["frames"], meta["displays"] = junk(cx, cz, L, W, shop)
    return b, gr, T, inplace, meta


def P_ground(p_):
    return int(round(p_["y"] - 2.45))


def _world_scan(regex, box):
    """the blocks matching regex in the box of the world before the step: scanned once, cached in hollow_oak_wscan.json"""
    path = os.path.join(OUT, "hollow_oak_wscan.json")
    ws = json.load(open(path)) if os.path.exists(path) else {}
    if ws.get("key") != P.frame_key(): ws = {"key": P.frame_key()}
    k = "%s|%s" % (regex.pattern, ",".join(map(str, box)))
    if k not in ws:
        import fens_scan
        old = fens_scan.BAN; fens_scan.BAN = regex
        try: ws[k] = [list(t) for t in fens_scan.scan(os.path.join(ROOT, "server/world"), box=tuple(box), inside=None)]
        finally: fens_scan.BAN = old
        json.dump(ws, open(path, "w"))
    return [tuple(t) for t in ws[k]]


FACE = {(1, 0): 5, (-1, 0): 4, (0, 1): 3, (0, -1): 2}      # item frame Facing: the direction it faces (away from the block it hangs on)


def junk(cx, cz, L, W, shop):
    """the junk of the fallen: item frames on the inner face of the wall (L+2, L+3), displays on the shelves and the counter"""
    frames = []
    items = ["iron_helmet", "chainmail_helmet", "leather_helmet:dye", "tripwire_hook", "gold_nugget", "wooden_shovel", "bowl", "shield",
             "leather_helmet:dye2", "tripwire_hook", "gold_nugget", "bowl"]
    k = 0
    order = sorted(shop, key=lambda c: math.atan2(c[1], c[0]))
    banned = {(-3, -3), (-2, -3), (-3, -2), (-3, -1), (-3, 0), (-3, 1), (-3, 2), (-2, 2)}     # the way in and the stair
    for (dx, dz) in order:
        if (dx, dz) in banned or dx + dz >= 3: continue          # behind the counter: the shelves
        for (ox, oz), f in FACE.items():
            wx, wz = dx - ox, dz - oz
            if (wx, wz) not in W: continue
            if k >= len(items): break
            y = L + 2 + (k % 2)
            frames.append(dict(x=cx + dx, y=y, z=cz + dz, facing=f, item=items[k])); k += 1
            break
    shelf = [((3, 1), "iron_helmet", 0.55), ((2, 3), "bowl", 0.5), ((1, 3), "gold_nugget", 0.4), ((3, 2), "chainmail_helmet", 0.55)]
    disp = []
    for (dx, dz), it, sc in shelf:
        if (dx, dz) in shop: disp.append(dict(x=cx + dx + 0.5, y=L + 3.5 + sc / 2, z=cz + dz + 0.5, item=it, scale=sc))
    for (dx, dz), it, sc in (((1, 1), "tripwire_hook", 0.45), ((-1, 3), "wooden_shovel", 0.5)):
        disp.append(dict(x=cx + dx + 0.5, y=L + (2.03 if (dx, dz) == (1, 1) else 2.53), z=cz + dz + 0.5, item=it, scale=sc, flat=True))   # flat on the barrel / the slab
    return frames, disp


def write_terrain(gr, T, b, mask):
    import r1_contracts as RC
    Wt = np.full(T.shape, NONE, np.int32)
    now, nw = gr["live"], gr["lwater"]
    cols = {}
    for (x, y, z), s_ in b.v.items(): cols.setdefault((x, z), {})[y] = s_
    touch = np.zeros(T.shape, bool)
    for i, j in zip(*np.nonzero(mask)):
        x, z = j + gr["x1"], i + gr["z1"]
        eg, ew = RC.expected(T, Wt, cols, x, z, i, j)
        if now[i, j] != eg or nw[i, j] != ew: touch[i, j] = True
    Hh = np.where(touch, T, NONE).astype(np.int32)
    lo = T.copy()
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): lo = np.minimum(lo, np.roll(np.roll(lo, dz, 0), dx, 1))
    Fl = np.minimum(np.minimum(T, now), lo) - 4
    write_grid(os.path.join(OUT, "hollow_oak_terrain.bin"), gr["x1"], gr["z1"], Hh, Fl, np.full(T.shape, NONE, np.int32),
               np.full(T.shape, S_FOREST, np.uint8), np.full(T.shape, R_STONE, np.uint8), np.zeros(T.shape, np.uint8))
    return int(touch.sum())


def plan_png(meta, gr, T, b, path):
    from PIL import Image, ImageDraw
    x1, z1 = gr["x1"], gr["z1"]; Hh, Ww = T.shape; S = 6
    im = Image.new("RGB", (Ww * S, Hh * S), (30, 30, 30)); d = ImageDraw.Draw(im)
    lo, hi = int(T.min()), int(T.max())
    for i in range(Hh):
        for j in range(Ww):
            v = int(60 + 140 * (T[i, j] - lo) / max(1, hi - lo)); d.rectangle([j * S, i * S, j * S + S - 1, i * S + S - 1], fill=(v // 2, v, v // 2))
    def cell(x, z, col):
        j, i = x - x1, z - z1; d.rectangle([j * S, i * S, j * S + S - 1, i * S + S - 1], fill=col)
    cx, cz = meta["axis"]
    for (x, y, z), s in b.v.items():
        if "dark_oak_log" in s or "rooted_dirt" in s or "mangrove" in s: cell(x, z, (110, 80, 50))
    for dx, dz in meta["wall"]: cell(cx + dx, cz + dz, (70, 50, 30))
    for dx, dz in meta["shop"]: cell(cx + dx, cz + dz, (200, 180, 120))
    for c in meta["way"]: cell(c[0], c[1], (230, 230, 230))
    for p_ in meta["pendants"]: cell(int(math.floor(p_["x"])), int(math.floor(p_["z"])), (255, 200, 0))
    for c in meta["threshold"]: cell(c[0], c[2], (150, 110, 70))
    cell(meta["seat"][0], meta["seat"][2], (200, 40, 40))
    r = meta["rect"]; m = meta["margin"]
    d.rectangle([(r[0] - x1) * S, (r[1] - z1) * S, (r[2] - x1 + 1) * S, (r[3] - z1 + 1) * S], outline=(255, 80, 80))
    d.rectangle([(r[0] - m - x1) * S, (r[1] - m - z1) * S, (r[2] + m - x1 + 1) * S, (r[3] + m - z1 + 1) * S], outline=(255, 160, 160))
    t = meta["trail_cell"]; cell(t[0], t[1], (80, 160, 255))
    d.text((4, 4), "T-038 Hollow Oak: axis %s L %d top %d (H %d); way %d cells, %d pendants; N up" % (meta["axis"], meta["L"], meta["top"], meta["H"], len(meta["way"]), len(meta["pendants"])), fill=(255, 255, 255))
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)


def zone_lines(meta):
    from r1 import replace_lines
    z = meta["zone"]
    line = "hollow_oak overworld box %d %d %d %d %d %d" % (z[0], z[1], z[2], z[3], z[4], z[5])
    replace_lines(os.path.join(ROOT, "zones/zones.txt"), ["hollow_oak "], [line])
    return [line]


def trader_lines(meta):
    sx, sy, sz = meta["trader"]
    t = ['# generated by tools/build/r1_hollow_oak.py (T-038): the trade window of the junk dealer (an invisible villager in the',
         '# mannequin at the counter of the Hollow Oak, a bit bigger, so that a click on her opens the trade)',
         'trader r1_junk overworld %d %d %d %.0f type=villager prof=none vtype=swamp name="Старьёвщица Варвара" hello="Заходи, заходи. '
         'Всё, что лес забрал у мёртвых, рано или поздно приходит ко мне. Бери — им уже не нужно." invisible=1 namevis=0 scale=1.3' % (sx, sy, sz, DEALER_YAW),
         '  buy trophy:r1 1 + minecraft:string 8 -> minecraft:lantern 2 uses=3',
         '  buy trophy:r1 2 -> minecraft:lead 2 uses=2',
         '  buy trophy:r1 3 -> minecraft:name_tag 1 uses=2',
         '  buy trophy:r1 3 + minecraft:string 8 -> @book_feather_falling2 1 uses=1',
         '  buy trophy:r1 4 -> @book_looting1 1 uses=1',
         '  buy trophy:r1 2 + minecraft:string 16 -> @junk_grotto_note 1 uses=1',
         '  buy trophy:r1 4 + minecraft:amethyst_shard 12 -> @junk_memory_compass 1 uses=1']
    open(os.path.join(ROOT, "traders/r1_junk.gen.txt"), "w", encoding="utf-8").write("\n".join(t) + "\n")
    return t


def main():
    sp = P.spot()
    if sp["key"] != P.frame_key(): print("hollow oak: the frame changed since the search (tools/build/r1_hollow_oak.py search)")
    b, gr, T, mask, meta = build(sp)
    rect = meta["rect"]; m = meta["margin"]
    deco = {tuple(c) for c in meta["deco"]}
    bad = [k for k in b.v if not (rect[0] - m <= k[0] <= rect[2] + m and rect[1] - m <= k[2] <= rect[3] + m) and (k[0], k[2]) not in deco]
    if bad: raise SystemExit("blocks outside the place: %s" % bad[:5])
    from connect import connect
    connect(b)
    nc = write_terrain(gr, T, b, mask)
    n = b.write_placements(os.path.join(OUT, "hollow_oak.txt"))
    np.savez_compressed(os.path.join(OUT, "hollow_oak_T.npz"), T=T, x1=gr["x1"], z1=gr["z1"])
    json.dump(dict(rect=rect, margin=m, cells=[]), open(os.path.join(OUT, "hollow_oak_place.json"), "w"))
    json.dump(dict(deco=meta["deco"]), open(os.path.join(OUT, "hollow_oak_deco.json"), "w"))
    plan_png(meta, gr, T, b, os.path.join(ROOT, "docs/reports/T-038/hollow_oak_plan.png"))
    meta["zones"] = zone_lines(meta)
    meta["traders"] = trader_lines(meta)
    import hollow_oak_dp
    meta["gen"] = hollow_oak_dp.run(meta)
    meta.update(terrain_columns=nc, blocks=n)
    json.dump(meta, open(os.path.join(OUT, "hollow_oak.json"), "w"), ensure_ascii=False,
              default=lambda o: int(o) if isinstance(o, np.integer) else float(o) if isinstance(o, np.floating) else str(o))
    print("hollow oak: terrain %d columns, %d blocks; axis %s L %d top %d; %d pendants (%d decoration columns outside the place), %d frames, %d displays"
          % (nc, n, meta["axis"], meta["L"], meta["top"], len(meta["pendants"]), len(meta["deco"]), len(meta["frames"]), len(meta["displays"])))
