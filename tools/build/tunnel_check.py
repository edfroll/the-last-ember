#!/usr/bin/env python3
"""T-048: the Secret Tunnel in the saved world (run by tools/build/tunnel_step.sh after the blocks; server stopped; --model: over the model before
it is written): only the listed blocks changed; from the bonfire 16 along the channel to the shortcut door and back without jumps; out of the
river by the niche to the southern side of the collapse; the water is sources only and stands shut in rock; the way in cannot be seen from the
pad of the bonfire 16 and is seen from two cells; no light, no gravel over air."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tunnel_plan as P
from tunnel_plan import AIR, gh, feet, channel
from passes_nav import Nav, Report, written, N4
MODEL = "--model" in sys.argv; rep = Report("tunnel")
if MODEL:
    import tunnel_build as B; b, M = B.build(); get = b.now
else:
    from worldblocks import World
    M = json.load(open(os.path.join(P.OUT, "tunnel.json"), encoding="utf-8")); W = World(-954, -4, -890, 192); get = W.get; written(rep, "tunnel", ["tunnel", "tunnel_bed"], get, P.OUT)
nm = lambda s: (s or AIR).split("[")[0].split("{")[0][10:]
N = Nav(get, (-950, -2, -892, 188) if not MODEL else (-925, 16, -895, 186), 64, 112); pt = M["portal"]
pad = next(N.near(x, 74, z) for z in range(P.PAD[1], P.PAD[3]) for x in (P.PAD[0],) if N.at(x, z)); out = N.near(*M["exit"]["out"]) if MODEL else N.near(P.DOOR[0], P.DOOR[1], P.DOOR[2] - 3); hole = {(x, z) for x in range(P.RX[0], P.RX[1] + 1) for z in range(P.HOLE[1], P.HOLE[0] + 1)}
try:
    r = N.route(pad, out, hole); c = [n for n in r if P.HOLE[1] <= n[1] <= P.HOLE[0]]
    rep(all(n[0] == channel(n[1]) for n in c) and len(c) >= 10, "from the pad of the bonfire 16 along the channel to the shortcut door: %d places, there and back without jumps" % len(r))
except SystemExit as x: rep(False, str(x))
rep(all(not [s for s in N.at(*q) if s == P.F79] for q in hole) and all([s for s in N.at(channel(z), z) if s == P.F79] for z in range(P.HOLE[1], P.HOLE[0] + 1)), "the floor is gone in %d cells, the channel holds" % len(hole))
# ---------------------------------------------------------------- the river: every cell of it swims west to the niche, then on foot south
w = {tuple(q) for q in M["water"]}; col = {(x, z) for x, y, z in w}; drop = {q for q in hole}; rep(drop <= col, "under every cell of the hole two blocks of water"); q = [min(drop)]; seen = set(q)
while q:
    x, z = q.pop()
    for i, j in N4:
        n = (x + i, z + j)
        if n in col and n not in seen: seen.add(n); q.append(n)
rep(seen == col, "the water is one piece (%d columns)" % len(col)); shore = [(x + i, z + j) for x, z in col for i, j in N4 if (x + i, z + j) not in col and any(abs(s - 75) < 0.6 for s in N.at(x + i, z + j))]
try: r = N.route(N.near(shore[0][0], 75, shore[0][1]), N.near(channel(94), feet(94), 94), hole); rep(len(shore) > 0, "from the water onto the niche (%d cells of shore) and up to the tunnel south of the hole: %d places without jumps" % (len(shore), len(r)))
except SystemExit as x: rep(False, str(x))
rep(all(get(*c) in ("minecraft:water[level=0]", "minecraft:water") or "waterlogged=true" in (get(*c) or "") for c in w), "%d blocks of water, sources only" % len(w))
leak = [(c, nm(get(c[0] + i, c[1] + k, c[2] + j))) for c in w for i, k, j in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)) if (c[0] + i, c[1] + k, c[2] + j) not in w and not N.get(c[0] + i, c[1] + k, c[2] + j) != AIR]
rep(not leak, "the water is shut in on all sides and below (%s)" % leak[:3])
rep("barrel" in nm(get(*M["barrel"])) and "chests/r2/common" in get(*M["barrel"]) if MODEL else "barrel" in nm(get(*M["barrel"])), "the barrel stands in the niche"); lit = []; fall = []
for x in range(-925, -895):
    for z in range(16, 141):
        for y in range(64, 110):
            s = nm(get(x, y, z))
            if s in ("air", "cave_air", "stone", "deepslate"): continue
            if any(k in s for k in ("lantern", "torch", "glow", "campfire", "candle", "lava")) and (x, y, z) not in () and 26 <= z <= 138: lit.append(((x, y, z), s))
            if s in ("gravel", "sand") and nm(get(x, y - 1, z)) in ("air", "water", "cave_air") and z > 24: fall.append((x, y, z))
rep(not lit, "no light in the tunnel (%s)" % lit[:3]); rep(not fall, "no gravel over air (%s)" % fall[:3])
# ---------------------------------------------------------------- the way in: seen or not
def ray(a, c):
    n = int(math.dist(a, c) * 10)
    for i in range(1, n):
        q = tuple(math.floor(a[k] + (c[k] - a[k]) * i / n) for k in range(3))
        if nm(get(*q)) not in ("air", "cave_air", "short_grass", "light", "hanging_roots", "vine", "moss_carpet"): return False
    return True
g = [(P.SIDE[0] + a, P.SIDE[1] + h, P.SIDE[2] + c) for a in (0.02, 0.5) for h in (0.3, 0.9, 1.5) for c in (0.15, 0.5, 0.85)]
eye = [(x + 0.5, y + 1.62, z + 0.5) for x in range(P.PAD[0], P.PAD[2] + 1) for z in range(P.PAD[1], P.PAD[3] + 1) for y in N.at(x, z)[:1]]; see = [e for e in eye if any(ray(e, t) for t in g)]
rep(not see, "the way in is hidden from all %d places of the pad of the bonfire 16 (%d see it %s)" % (len(eye), len(see), see[:3])); arch = [(P.ARCH[0] + i + 0.5, 74.5 + h, P.ARCH[3] + 1.05) for i in range(7) for h in (0, 1, 2)]
rep(sum(any(ray(e, t) for t in arch) for e in eye) > len(eye) / 3, "the arch is seen from there"); o = pt["outside"]; e = (o[0] + 0.5, o[1] + 1.62, o[2] + 0.5); rep(any(ray(e, t) for t in g), "two cells from the way in it is seen")
rep.end()
