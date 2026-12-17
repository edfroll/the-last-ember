#!/usr/bin/env python3
"""T-039: checks of the built traps and lairs on the main path (after tools/build/path_traps_step.sh; the region files are read, the
server stopped). Per lair (HQ T-039):
  - the floor >= y 30 and >= 10 over the Deeps (y <= 20); >= 10 (xz) from the box of the cavity to every other place (the underground
    builds lie in them); the box + 6 is rock (the fill of HQ T-039): >= 6 solid under every column and to the sides at every level of
    the air (natural caves), the way out excepted;
  - the air of the cavity 6..8 over the floor (the mounds of bones excepted); the roof >= 4 solid to the first air (the pit and the way
    out excepted);
  - the fall from the trail into the cavity <= 10; no light sources; one chest with its lock over it;
  - no jumps both ways (tools/build/walkcheck.py rules): from the floor under the pit to the cell before the chest (its face), to the bed, to the way out (out of the
    opening onto the ground beyond).
Per trap: the scree: from the bottom of the washout up the stair to the ground and back; the tripwire: from the trail before the string to
the trail behind it by the way round (the string and the plate cells closed), both ways; the spore stumps: across the trail through the
gas box; the chest of the wayfarer: the chest and the candles. Exit 1 on a failure."""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worldblocks, walkcheck
from walkcheck import surfaces, DIRS
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
M = json.load(open(os.path.join(ROOT, "server/build/r1/path_traps.json")))
ok = True
def fail(msg):
    global ok; ok = False; print("FAIL", msg)

_kind = walkcheck.kind
SOFT = {"hanging_roots", "cobweb", "brown_mushroom", "red_mushroom", "moss_carpet", "light", "tripwire"}
def kind(s):
    if s is not None and s.replace("minecraft:", "").split("[")[0] in SOFT: return "air"
    return _kind(s)
walkcheck.kind = kind
AIRY = re.compile(r"minecraft:(air|cave_air|void_air|water|lava|short_grass|tall_grass|fern|.*_carpet|hanging_roots|vine|cobweb|light|"
                  r"brown_mushroom|red_mushroom|leaf_litter|dead_bush)$")
def airy(s): return s is None or bool(AIRY.match(s.split("[")[0]))
LIGHT = re.compile(r"torch|lantern|glowstone|shroomlight|froglight|lava|sea_lantern|lit=true|glow_lichen|magma")
def WB(*a): return worldblocks.World(*a, world=os.environ.get("LE_WORLD"))     # (LE_WORLD: a copy of the world)
OPP = {"east": "west", "west": "east", "north": "south", "south": "north"}


def reach(get, start, box, closed=(), both=True):
    seen = {start: "solid"}; q = [start]
    bx1, bz1, bx2, bz2 = box
    while q:
        x, z, s = q.pop()
        for (dx, dz), face in DIRS.items():
            nx, nz = x + dx, z + dz
            if not (bx1 <= nx <= bx2 and bz1 <= nz <= bz2) or (nx, nz) in closed: continue
            for ns, k in surfaces(get, nx, nz, int(s) - 3, int(s) + 2):
                up = ns - s
                fwd = up <= 0.5 + 1e-9 or (up <= 1.0 + 1e-9 and k == "stair:" + face)
                back = -up <= 0.5 + 1e-9 or (-up <= 1.0 + 1e-9 and seen[(x, z, s)] == "stair:" + OPP[face])
                if fwd and (back or not both) and (nx, nz, ns) not in seen: seen[(nx, nz, ns)] = k; q.append((nx, nz, ns))
    return seen


def stand(get, x, z, y1, y2):
    for s, k in surfaces(get, x, z, y1, y2): return (x, z, s)
    return None


def lair(k, m):
    x1, y1, z1, x2, y2, z2 = m["floor_box"]
    ex = m["exit"]; hole = {tuple(h) for h in m["hole"]}
    xs = [c[0] for c in ex["corridor"]] + [ex["beyond"][0], x1, x2]; zs = [c[1] for c in ex["corridor"]] + [ex["beyond"][2], z1, z2]
    W = WB(min(xs) - 14, min(zs) - 14, max(xs) + 14, max(zs) + 14, max(-64, int(m["floor_min"]) - 14), m["s"] + 12)
    get = W.get
    p = ex["p"]; sx, sz = ex["start"][0], ex["start"][2]
    keep = hole | {(c[0] + p[0] * j, c[1] + p[1] * j) for c in ex["corridor"] + [[sx, sz]] for j in (0, 1)} \
        | {(ex["out"][0], ex["out"][2]), (ex["beyond"][0], ex["beyond"][2])}
    if m["floor_min"] < 30: fail("%s: the floor %.1f < 30" % (k, m["floor_min"]))
    # the columns of the cavity: the floor (the first solid from the box bottom up under the air) and the roof
    cols = {}
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            ys = [y for y in range(y1 - 1, y2 + 2) if airy(get(x, y, z))]
            ys = [y for y in ys if y >= y1]
            if not ys: continue
            lo = ys[0]; hi = lo
            while airy(get(x, hi + 1, z)) and hi < y2 + 1: hi += 1
            cols[(x, z)] = (lo, hi)
    piles = {(px + a, pz + b) for (px, pz) in m["piles"] for a in range(-2, 3) for b in range(-2, 3)}     # the mounds of bones under dirt
    worst_air = min((hi - lo + 1) for (x, z), (lo, hi) in cols.items() if (x, z) not in keep and (x, z) not in piles
                    and not (get(x, lo - 1, z) or "").startswith("minecraft:mud_brick_slab"))
    big = max((hi - lo + 1) for (x, z), (lo, hi) in cols.items() if (x, z) not in hole)
    # the roof: solid over the air to the first airy block (or the sky)
    worst_up = 99; wu = None
    for (x, z), (lo, hi) in cols.items():
        if (x, z) in keep: continue
        n = 0; y = hi + 1
        while not airy(get(x, y, z)) and n < 30: n += 1; y += 1
        if n < worst_up: worst_up = n; wu = (x, hi, z)
    # under the floor
    worst_dn = 99; wd = None
    for (x, z), (lo, hi) in cols.items():
        n = 0; y = lo - 1
        while not airy(get(x, y, z)) and n < 12: n += 1; y -= 1
        if n < worst_dn: worst_dn = n; wd = (x, lo, z)
    # to the sides
    worst_side = 99; ws = None
    for (x, z), (lo, hi) in cols.items():
        for (dx, dz) in DIRS:
            if (x + dx, z + dz) in cols: continue
            for y in range(lo, hi + 1):
                n = 0
                while n < 12:
                    q = (x + dx * (n + 1), z + dz * (n + 1))
                    if q in cols or q in keep or airy(get(q[0], y, q[1])): break
                    n += 1
                q = (x + dx * (n + 1), z + dz * (n + 1))
                if all(airy(get(q[0], yy, q[1])) for yy in range(y, y + 10)): continue      # the open hillside (the sky over it)
                if q in cols or q in keep or n >= 12 or any((q[0] + a, q[1] + b) in keep for a in (-1, 0, 1) for b in (-1, 0, 1)): continue
                if n < worst_side: worst_side = n; ws = (x, y, z, dx, dz)
    print("lair %s: %d columns; air %d..%d over the floor; rock over the roof >= %d %s, under the floor >= %d %s, to the sides >= %d %s"
          % (k, len(cols), worst_air, big, worst_up, wu, worst_dn, wd, worst_side, ws))
    if worst_air < 6 or big > 9: fail("%s: the air %d..%d (6..8, +1 over a half floor)" % (k, worst_air, big))
    if worst_up < 4: fail("%s: the roof %d < 4 at %s" % (k, worst_up, wu))
    if worst_dn < 6: fail("%s: under the floor %d < 6 at %s" % (k, worst_dn, wd))
    if worst_side < 6: fail("%s: to the side %d < 6 at %s" % (k, worst_side, ws))
    if m["floor_min"] - 10 <= 20: fail("%s: the floor %.1f: < 10 over the Deeps (y 20)" % (k, m["floor_min"]))
    # the other places (their rects + margins) >= 10 off the cavity
    import glob
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import r1
    rects = []
    for q in r1.World().plots:
        if q["kind"] == "rect": rects.append((q["id"], q["cx"] - q["w"] / 2, q["cz"] - q["d"] / 2, q["cx"] + q["w"] / 2, q["cz"] + q["d"] / 2))
        else: rects.append((q["id"], q["cx"] - q["r"], q["cz"] - q["r"], q["cx"] + q["r"], q["cz"] + q["r"]))
    for f in glob.glob(os.path.join(ROOT, "server/build/r1/*_place.json")):
        i_ = os.path.basename(f)[:-11]
        if i_.startswith("path_traps"): continue
        r_ = json.load(open(f))["rect"]; rects.append((i_,) + tuple(r_))
    dmin = min((max(r[1] - x2, x1 - r[3], r[2] - z2, z1 - r[4], 0), r[0]) for r in rects)
    print("lair %s: the nearest other place %s at %.0f" % (k, dmin[1], dmin[0]))
    if dmin[0] < 10: fail("%s: %s at %.0f < 10" % (k, dmin[1], dmin[0]))
    # the fall
    fl = max(cols[h][0] for h in hole if h in cols)
    fall = (m["s"] + 1) - fl
    print("lair %s: the cover y %d, the floor under the pit %d: the fall %d" % (k, m["s"], fl, fall))
    if fall > 10: fail("%s: the fall %d > 10" % (k, fall))
    # light, the chest, the lock
    lit = []; chests = 0
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            for y in range(y1 - 1, y2 + 2):
                s = get(x, y, z) or ""
                if LIGHT.search(s): lit.append((x, y, z, s))
                if s.startswith("minecraft:chest"): chests += 1
    cx, cy, cz = m["chest"]; lx, ly, lz = m["lock"]
    print("lair %s: light sources %d; chests %d, at the point %s, the lock %s" % (k, len(lit), chests, get(cx, cy, cz), get(lx, ly, lz)))
    if lit: fail("%s: light %s" % (k, lit[:3]))
    if chests != 1 or not (get(cx, cy, cz) or "").startswith("minecraft:chest") or airy(get(lx, ly, lz)): fail("%s: the chest / lock" % k)
    # walks (no jumps both ways)
    hx, hz = sorted(hole)[len(hole) // 2]
    start = stand(get, hx, hz, fl - 2, fl + 2)
    box = (min(xs) - 2, min(zs) - 2, max(xs) + 2, max(zs) + 2)
    r = reach(get, start, box)
    cells = {(a, b) for (a, b, s) in r}
    def near(x, z): return any((x + dx, z + dz) in cells for dx in (-1, 0, 1) for dz in (-1, 0, 1))
    fd = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[m["chest_face"]]
    goals = dict(chest=(cx + fd[0], cz + fd[1]) in cells, bed=near(int(math.floor(m["bed"][0])), int(math.floor(m["bed"][2]))),
                 out=(ex["beyond"][0], ex["beyond"][2]) in cells)
    goals.update({"note%d" % i: near(int(math.floor(n[0])), int(math.floor(n[2]))) for i, n in enumerate(m["notes"])})
    print("lair %s: walk from the floor under the pit %s (no jumps, both ways): %d cells; %s" % (k, start, len(cells), goals))
    for g, v in goals.items():
        if not v: fail("%s: no way without jumps to %s" % (k, g))


for k in ("a", "b"): lair(k, M["points"][k])

# ---- the scree: from the bottom of the washout out and back
c = M["points"]["scree"]
W = WB(c["cell"][0] - 12, c["cell"][1] - 12, c["cell"][0] + 12, c["cell"][1] + 12, c["s"] - 8, c["s"] + 8)
fx, fz = c["floor"][0]
st = stand(W.get, fx, fz, c["bottom"] - 1, c["s"] - 1)
r = reach(W.get, st, (c["cell"][0] - 10, c["cell"][1] - 10, c["cell"][0] + 10, c["cell"][1] + 10), closed=())
cells = {(a, b) for (a, b, s) in r}
up = all((o[0], o[1]) in cells for o in c["out"])
print("scree: the bottom %s -> the ground out of the trench %s (no jumps, both ways): %s (%d cells)" % (st, c["out"], up, len(cells)))
if not up: fail("scree: no way out of the washout")

# ---- the tripwire: round the string
t = M["points"]["tripwire"]; ax = t["ax"]; pp = (-ax[1], ax[0]); cx, cz = t["cell"]
W = WB(cx - 14, cz - 14, cx + 14, cz + 14, t["s"] - 8, t["s"] + 8)
closed = {(w[0], w[2]) for w in t["wire"]} | {(h[0], h[2]) for h in t["hooks"]}
a0 = (cx - 4 * ax[0], cz - 4 * ax[1]); a1 = (cx + 4 * ax[0], cz + 4 * ax[1])
st = stand(W.get, a0[0], a0[1], t["s"] - 2, t["s"] + 2)
r = reach(W.get, st, (cx - 12, cz - 12, cx + 12, cz + 12), closed=closed)
got = any((a, b) == a1 for (a, b, s) in r)
print("tripwire: %s -> %s round the posts (the string closed; no jumps, both ways): %s" % (st, a1, got))
if not got: fail("tripwire: no way round")
wire_ok = all((W.get(*w) or "").startswith("minecraft:tripwire[") for w in t["wire"]) and all((W.get(h[0], h[1], h[2]) or "").startswith("minecraft:tripwire_hook") for h in t["hooks"])
print("tripwire: the string and the hooks in the world: %s" % wire_ok)
if not wire_ok: fail("tripwire: string / hooks")

# ---- the spore stumps: across the gas box along the trail
g = M["points"]["spores"]; ax = g["ax"]; cx, cz = g["cell"]
W = WB(cx - 12, cz - 12, cx + 12, cz + 12, g["s"] - 8, g["s"] + 10)
a0 = (cx - 6 * ax[0], cz - 6 * ax[1]); a1 = (cx + 6 * ax[0], cz + 6 * ax[1])
st = stand(W.get, a0[0], a0[1], g["s"] - 3, g["s"] + 3)
r = reach(W.get, st, (cx - 10, cz - 10, cx + 10, cz + 10))
got = any((a, b) == a1 for (a, b, s) in r)
hollow = all(airy(W.get(v[0], v[1], v[2])) for v in g["vents"])
print("spores: along the trail through the gas %s: %s; the vents open: %s" % (st, got, hollow))
if not got or not hollow: fail("spores")

# ---- the way round each trap by the edge (HQ T-039, 4: a cautious player): from the trail 6 before to 6 after the trap's cell with its
# cells closed, within the trail +- `across` (the pits: the cover; the scree: its floor; the spores: the gas box; the tripwire: above)
def edge_round(name, p, closed, across):
    ax = p["ax"]; pp = (-ax[1], ax[0]); cx, cz = p["cell"]
    W = WB(cx - 12, cz - 12, cx + 12, cz + 12, int(p["s"]) - 8, int(p["s"]) + 8)
    a0 = (cx - 6 * ax[0], cz - 6 * ax[1]); a1 = (cx + 6 * ax[0], cz + 6 * ax[1])
    cs = [(cx + a * ax[0] + b * pp[0], cz + a * ax[1] + b * pp[1]) for a in (-6, 6) for b in (-across, across)]
    box = (min(c[0] for c in cs), min(c[1] for c in cs), max(c[0] for c in cs), max(c[1] for c in cs))
    st = stand(W.get, a0[0], a0[1], int(p["s"]) - 3, int(p["s"]) + 3)
    r = reach(W.get, st, box, closed=closed) if st else {}
    got = any((a, b) == a1 for (a, b, s) in r)
    print("%s: round by the edge (the trail +-%d, the trap closed; no jumps, both ways) %s -> %s: %s" % (name, across, st, a1, got))
    if not got: fail("%s: no way round by the edge" % name)
for k in ("a", "b"):
    m = M["points"][k]; edge_round("pit " + k, dict(m, s=m["s"]), {tuple(h) for h in m["hole"]}, 4)
edge_round("scree", c, {tuple(f) for f in c["floor"]}, 3)
x1, y1, z1, x2, y2, z2 = g["box"]
edge_round("spores", g, {(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)}, 3)

# ---- the chest of the wayfarer
h = M["points"]["chest"]
W = WB(h["chest"][0] - 2, h["chest"][2] - 2, h["chest"][0] + 2, h["chest"][2] + 2, h["s"] - 2, h["s"] + 4)
cs = W.get(*h["chest"]) or ""; cd = W.get(*h["candles"]) or ""
print("chest: %s; the candles %s" % (cs, cd))
if not cs.startswith("minecraft:chest") or "lit=false" not in cd: fail("chest / candles")
print("path traps check: %s" % ("OK" if ok else "FAIL"))
sys.exit(0 if ok else 1)
