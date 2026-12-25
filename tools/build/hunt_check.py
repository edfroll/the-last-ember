#!/usr/bin/env python3
"""T-050: the points of tools/build/hunt_plan.py against the blocks of the saved world (tools/build/worldblocks.py; the chunks saved): solid
ground under every clue and stand, two free cells over it (three where the ghoul lands), the trails walked by steps both ways without a
jump, the water deep enough where a monster swims, the arena of the centipede flat and free, nothing nearer than it may be, the props on
the ground and not in the air.
  python3 tools/build/hunt_check.py            exit 1 and a list when a point is wrong"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hunt_plan as P
from worldblocks import World
from walkcheck import surfaces, reach, kind

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bad = []; done = 0
def ok(c, t):
    global done
    done += 1
    if not c: bad.append(t)

def grid(W): return lambda x, y, z: W.get(x, y, z) or "minecraft:air"
def wet(g, x, y, z): return "minecraft:water" in g(x, y, z)
def dry(g):                                                     # for the walk: water is no floor (a barrier it cannot stand on)
    return lambda x, y, z: "minecraft:oak_fence" if wet(g, x, y, z) else g(x, y, z)
def stand(g, x, y, z, room=2):
    """a feet cell: the surface within half a block of y, the cells over it free"""
    s = [q for q, _ in surfaces(g, x, z, y - 2, y + 1) if abs(q - y) <= 0.5]
    return bool(s) and all(kind(g(x, y + k, z)) == "air" or (k == 0 and "slab" in g(x, y, z)) for k in range(room)) and not any(wet(g, x, y + k, z) for k in range(room))

def walk(g, pts, box, lo, hi, name):
    """every point reached from the first and the first from the last (steps, no jumps)"""
    d = dry(g); at = []
    for p in pts:
        y = p[2] if len(p) > 2 else None
        s = [q for q, _ in surfaces(d, p[0], p[1], lo, hi)]
        if y is not None: s = [q for q in s if abs(q - y) <= 1]
        if not s: ok(False, "%s: nothing to stand on at %s" % (name, p)); return
        at.append((p[0], p[1], min(s, key=lambda q: abs(q - (y if y is not None else at[-1][2] if at else q)))))
    a = reach(d, at[0], box, lo, hi); b = reach(d, at[-1], box, lo, hi)
    for q in at: ok(q in a and q in b, "%s: %s is not on the way there and back (%s, %s)" % (name, q, q in a, q in b))

def props(g, pr, name):
    for n, lst in pr.items():
        for q in lst:
            x, y, z = q["at"]; cx, cz = math.floor(x), math.floor(z)
            s = [v for v, _ in surfaces(g, cx, cz, math.floor(y) - 2, math.floor(y) + 1)]
            ok(bool(s) and min(abs(v - y) for v in s) <= 0.13, "%s: the prop %s of the clue %s hangs (ground %s)" % (name, q["k"], n, s))
            ok(kind(g(cx, math.floor(y + 0.05), cz)) in ("air", "lowslab"), "%s: the prop %s of the clue %s is inside %s" % (name, q["k"], n, g(cx, math.floor(y), cz)))

def gaps(cl, lo, hi, name, way):
    for a, b in zip(cl, cl[1:]):
        d = way(a, b); ok(lo <= d <= hi, "%s: clues %.1f apart (%s..%s)" % (name, d, lo, hi))

# ---------------------------------------------------------------- the harbor
G = P.GHOUL; W = World(-1292, 134, -1216, 182, 50, 82); g = grid(W)
for c in G["clues"]: ok(stand(g, *c), "ghoul clue %s" % c)
walk(g, G["path"], (-1285, 138, -1220, 180), 60, 80, "the ghoul's trail")
L = lambda a, b: abs(a[0] - b[0]) + abs(a[2] - b[2]) if a[2] == b[2] or a[0] == b[0] else math.hypot(a[0] - b[0], a[2] - b[2]) + 0.4 * min(abs(a[0] - b[0]), abs(a[2] - b[2]))
gaps(G["clues"], 12, 25, "ghoul", L)
tot = sum(L(a, b) for a, b in zip(G["clues"], G["clues"][1:])); ok(60 <= tot <= 110, "the ghoul's trail is %.0f long" % tot)
for x, z in [G["lair"][::2]] + G["rise"]:
    ok(all(wet(g, x, y, z) for y in range(58, 63)), "no 5 of water at %d %d" % (x, z))
    ok(G["area"][0] <= x <= G["area"][2] and G["area"][1] <= z <= G["area"][3], "%d %d is out of its water" % (x, z))
for x, z in G["rise"] + G["stations"] + [G["lair"][::2]]:
    for b in G["boats"]: ok(math.hypot(x + .5 - b[0], z + .5 - b[1]) >= 6, "%d %d is near a boat" % (x, z))
for x, z in G["stations"]:
    ok(all(wet(g, x, y, z) for y in (60, 61, 62)) and g(x, 63, z) == "minecraft:air" and g(x, 64, z) == "minecraft:air", "the station %d %d: %s" % (x, z, [g(x, y, z) for y in range(60, 65)]))
for x1, z1, x2, z2 in [G["area"]] + G["lanes"]:                # nothing in its water where it swims (the lurking level)
    n = [(x, y, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) for y in (61, 62) if not wet(g, x, y, z)]
    ok(not n, "in its water: %s" % n[:6])
for name, fl in (("pier", 64), ("pier2", 64)):
    x1, z1, x2, z2 = G[name]; n = sum(stand(g, x, 64, z, 3) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1))
    ok(n >= 0.75 * (x2 - x1 + 1) * (z2 - z1 + 1), "%s: only %d free places to land" % (name, n))
props(g, P.GHOUL_PROPS, "ghoul")
# ---------------------------------------------------------------- the caves
C = P.CENT; W = World(-872, -250, -808, -180, 56, 84); g = grid(W)
for c in C["clues"]: ok(stand(g, *c), "centipede clue %s" % c)
walk(g, C["path"], (-868, -246, -812, -184), 58, 78, "the centipede's trail")
x1, y1, z1, x2, y2, z2 = C["arena"]; i = C["inset"]
n = [(x, z, g(x, 61, z), g(x, 62, z)) for x in range(x1 + i, x2 - i + 1) for z in range(z1 + i, z2 - i + 1) if kind(g(x, 61, z)) != "solid" or any(kind(g(x, y, z)) != "air" for y in (62, 63, 64))]
ok(not n, "the arena is not free: %d cells %s" % (len(n), n[:8]))
c = C["clues"][-1]; d = math.hypot(max(x1 - c[0], 0, c[0] - x2), max(z1 - c[2], 0, c[2] - z2)); ok(2.5 <= d <= 3.5, "the last clue is %.1f from the arena" % d)
ok(math.hypot(C["lair"][0] + .5 - C["elite"][0], C["lair"][2] + .5 - C["elite"][2]) >= 4, "the lair is on the elite")
props(g, P.CENT_PROPS, "centipede")
# ---------------------------------------------------------------- the lake
M = P.MAIDEN; W = World(-962, -240, -884, -184, 40, 60); g = grid(W)
for c in M["clues"]: ok(stand(g, *c), "maiden clue %s" % c)
walk(g, M["path"], (-958, -197, -889, -186), 51, 56, "the maiden's trail")
tot = sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(M["path"], M["path"][1:])); ok(32 <= tot <= 50, "the maiden's trail is %.0f long" % tot)
sh = max(z for z in range(-215, -190) if wet(g, -944, 52, z)) + 1
for x, y, z in M["frm"]:
    ok(all(wet(g, x, k, z) for k in range(49, 53)), "no 4 of water at %d %d" % (x, z)); ok(16 <= sh - z <= 24, "%d %d is %d from the shore" % (x, z, sh - z))
for x, y, z in M["frm"]:
    for kx, kz, r in M["keep"]: ok(math.hypot(x - kx, z - kz) >= r, "%d %d is near %s" % (x, z, (kx, kz)))
cx, cy, cz = M["circle"]
for x in range(cx - 2, cx + 3):
    for z in range(cz - 2, cz + 3): ok(stand(g, x, cy, z), "the circle: %d %d" % (x, z))
ok(6 <= math.hypot(cx - M["fire"][0], cz - M["fire"][2]) <= 9, "the circle and the bonfire")
for k in range(7):
    a = math.radians(90 + k * 360 / 7); x, z = cx + .5 + M["candles"] * math.cos(a), cz + .5 + M["candles"] * math.sin(a)
    ok(stand(g, math.floor(x), cy, math.floor(z)), "the candle %d at %.1f %.1f" % (k + 1, x, z))
ok(stand(g, math.floor(M["liv_shore"][0]), 53, math.floor(M["liv_shore"][2])), "Liv on the shore")
props(g, P.MAIDEN_PROPS, "maiden")
# ---------------------------------------------------------------- the echoes of the swords (landmarks_dp.py): who kneels at a clue must not start one
E = {}
for f in ("near", "near_r2"):
    for l in open(os.path.join(ROOT, "datapack/data/last_ember/function/swords/gen/%s.mcfunction" % f), encoding="utf-8"):
        e = re.search(r"in minecraft:overworld positioned (\S+) (\S+) (\S+) .*swords/gen/p(\d+)$", l.strip())
        if e: E[int(e.group(4))] = tuple(float(v) for v in e.groups()[:3])
for f in ("valley", "black_water", "harbor"):
    for i, q in json.load(open(os.path.join(ROOT, "tools/build/%s_swords.json" % f)))["swords"].items(): ok(int(i) in E and math.dist(E[int(i)], (q["echo"]["x"] + .5, q["echo"]["y"], q["echo"]["z"] + .5)) < 0.01, "the echo of the sword %s is not where its file says" % i)
ok(len(E) >= 7, "only %d echoes found" % len(E))
for nm, q in (("ghoul", G), ("centipede", C), ("maiden", M)):
    for c in q["clues"]:
        for i, e in E.items(): d = math.dist((c[0] + .5, c[1], c[2] + .5), e); ok(d > 6, "the clue %s of the %s is %.1f from the echo of the sword %d (it is heard within 6)" % (c, nm, d, i))
W = World(-930, -74, -896, -44, 72, 92); g = grid(W); x, y, z, _ = M["liv_vale"]
ok(stand(g, math.floor(x), y, math.floor(z)), "Liv in the vale: %s" % [g(math.floor(x), y + k, math.floor(z)) for k in (-1, 0, 1)])
ok(3 <= math.hypot(x - M["keeper"][0], z - M["keeper"][2]) <= 6, "Liv and the Keeper"); ok(math.hypot(x - M["font"][0], z - M["font"][2]) >= 3, "Liv and the font")
print("hunt_check: %d checks, %d wrong" % (done, len(bad)))
for b in bad: print("  WRONG", b)
sys.exit(1 if bad else 0)
