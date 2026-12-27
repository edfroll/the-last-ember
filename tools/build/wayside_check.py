#!/usr/bin/env python3
"""T-052: the traps and the lairs on the roads of Р2 in the saved world (run by tools/build/wayside_step.sh after the blocks; server stopped)."""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wayside_plan as P, wayside_routes as R
from passes_nav import Report, written
from worldblocks import World
M = json.load(open(os.path.join(P.OUT, "wayside.json"), encoding="utf-8")); B = P.boxes(); WS = {n: World(*b) for n, b in B.items()}; rep = Report("wayside"); nm = P.nm; D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)); N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
def get(x, y, z):
    for n, b in B.items():
        if b[0] <= x <= b[2] and b[1] <= z <= b[3] and b[4] <= y <= b[5]: return WS[n].get(x, y, z) or P.AIR
    return P.AIR
bad = P.check(lambda t: t.startswith("FAIL") and print(t)); rep(not bad, "the points keep the rules of HQ T-052, 2-3 (wayside_plan --check)")
step = open(os.path.join(P.ROOT, "tools/build/wayside_step.sh")).read(); rep(all('%d %d %d %d %s' % (*b[:4], n) in step for n, b in B.items()), "the scans of the step are the boxes of the plan")
Q = written(rep, "wayside", list(B), get, P.OUT); empty = lambda s: nm(s) in ("air", "cave_air", "water", "lava"); PLANT = re.compile("(short|tall|dry)_grass|fern|bush|flower|vine|carpet|litter|leaves|dandelion|poppy|hanging_roots|coral|azalea"); plant = lambda s: bool(PLANT.search(nm(s)))
# ---------------------------------------------------------------- nothing hangs loose, inside the cavities and outside; gravel and sand lie on something
low = lambda s: "slab" in s and "type=bottom" in s; loose = []; grav = []; fluid = []
for n, b in B.items():
    ours = [q for q in Q if b[0] <= q[0] <= b[2] and b[1] <= q[2] <= b[3]]; seen = {(x, b[4], z) for x in range(b[0], b[2] + 1) for z in range(b[1], b[3] + 1) if not empty(get(x, b[4], z))}; st = list(seen)
    while st:
        c = st.pop(); a = get(*c)
        for d in D6:
            t = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            if t in seen or not (b[0] <= t[0] <= b[2] and b[1] <= t[2] <= b[3] and b[4] <= t[1] <= b[5]): continue
            s = get(*t)
            if empty(s) or plant(s) or d[1] == 1 and low(a): continue
            seen.add(t); st.append(t)
    loose += [(q, nm(get(*q))) for q in ours if not empty(get(*q)) and not plant(get(*q)) and q not in seen]
    for q in ours:
        s = get(*q); u = get(q[0], q[1] - 1, q[2])
        if plant(s) and not any(k in s for k in ("coral", "hanging_roots", "leaves")) and (empty(u) or plant(u) or low(u)): loose.append((q, nm(s)))
        if "hanging_roots" in s and empty(get(q[0], q[1] + 1, q[2])): loose.append((q, "hanging_roots"))
        if "wall_fan" in s: f = R.DIRS[s.split("facing=")[1].split(",")[0].split("]")[0]]; w = get(q[0] - f[0], q[1], q[2] - f[1]); (empty(w) or plant(w)) and loose.append((q, "coral"))
        for y in (0, 1):
            t = get(q[0], q[1] + y, q[2]); v = get(q[0], q[1] + y - 1, q[2])
            if nm(t) in ("gravel", "sand", "red_sand") and (empty(v) or plant(v) or low(v)): grav.append((q[0], q[1] + y, q[2]))
fall = [(k, x, y + 1, z) for k in "fh" for x, y, z in M[k]["roots_air"] if [x, y + 1, z] not in M[k]["roots_air"] and nm(get(x, y + 1, z)) in ("gravel", "sand", "red_sand")]; rep(not fall, "what the stair of roots undermines does not fall (%s)" % fall)
rep(not loose, "nothing hangs loose, outside and in the cavities (%d %s)" % (len(loose), loose[:5])); rep(not grav, "gravel and sand lie on something (%d %s)" % (len(grav), sorted(set(grav))[:5]))
LIT = ("lantern", "torch", "shroomlight", "froglight", "glowstone", "lit=true", "candle", "magma", "end_rod", ":fire"); lit = [q for q, s in Q.items() if any(k in s for k in LIT)]; rep(not lit, "no light of ours (%d)" % len(lit))
box = sorted((nm(s), q) for q, s in Q.items() if nm(s) in ("barrel", "chest")); Q and rep(len([1 for n, _ in box if n == "chest"]) == 2 and len(box) == 3 + len(M["f"]["barrels"]), "containers: two chests, the barrel of the camp, %d empty barrels of the powder store" % len(M["f"]["barrels"]))
# ---------------------------------------------------------------- the lairs
for k in P.LAIRS:
    m = M[k]; f = m["floor"]; C = {tuple(c) for c in m["cells"]}; PC = {tuple(c) for c in m["pillar_cells"]}; H = {tuple(c) for c in m["hole"]}; W = 1 + m["rect"][2] - m["rect"][0]
    rep(f == m["s"] - 12 and f >= 30 and 28 <= W <= 32 and len(m["pillars"]) == (6 if W >= 30 else 5), "%s: the floor %d is 12 under the road, %d wide, %d pillars" % (k, f, W, len(m["pillars"])))
    rep(all(nm(get(x, f, z)) == "hay_block" for x, z in H) and all(nm(get(x, m["s"], z)) == "rooted_dirt" for x, z in H), "%s: nine cells of hay under the nine of the cover" % k)
    hole = [(x, y, z) for x, z in H for y in range(f + 1, m["s"]) if not empty(get(x, y, z))]; rep(not hole, "%s: the shaft of the pit is free %s" % (k, hole[:3]))
    far = [q for q in C - PC if min(math.hypot(max(abs(q[0] - a) - 1, 0), max(abs(q[1] - c) - 1, 0)) for a, c in m["pillars"]) > 8]; rep(not far, "%s: from every cell a pillar within 8 (%d farther)" % (k, len(far)))
    gap = [(x, y, z) for x, z in PC for y in range(f, m["top"] + 2) if empty(get(x, y, z)) or plant(get(x, y, z))]; rep(not gap, "%s: the pillars stand from the floor to the vault %s" % (k, gap[:3]))
    tall = {}; thin = []
    for x, z in C - PC:
        y = f + 1
        while (empty(get(x, y, z)) or plant(get(x, y, z)) or nm(get(x, y, z)) in ("barrel", "chest", nm(m["lock_block"]))) and y < m["s"] and not ((x, z) in H and y > m["top"]): y += 1
        tall[(x, z)] = y - f - 1
        if (x, z) not in H and any(empty(get(x, y + i, z)) for i in range(4)): thin.append((x, y, z))
    rep(set(tall.values()) <= {6, 7}, "%s: 6..7 of air (%s)" % (k, sorted(set(tall.values())))); rep(not thin, "%s: 4 of rock over the vault at least (%d thinner %s)" % (k, len(thin), thin[:3]))
    seen = set(C); st = [(x, f + 1, z) for x, z in C - PC]; air = set(st); leak = []; ex = {(c[0] + i * m["exit"]["p"][0], c[1] + i * m["exit"]["p"][1]) for c in m["exit"]["corridor"] + [[m["exit"]["out"][0], m["exit"]["out"][2]], [m["exit"]["start"][0], m["exit"]["start"][2]]] for i in (0, 1)}
    while st:
        c = st.pop()
        for d in D6:
            t = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            if t in air or not (empty(get(*t)) or plant(get(*t))): continue
            if (t[0], t[2]) not in C and (t[0], t[2]) not in ex: leak.append(t); continue
            air.add(t); st.append(t)
    e = m["exit"]["out"]; leak = [t for t in leak if max(abs(t[0] - e[0]), abs(t[2] - e[2])) > 2]; rep(not leak, "%s: the cavity opens only by its way out (%d %s)" % (k, len(leak), leak[:3]))
    r = m["rect"]; pool = {tuple(q) for q in m["pool"]}; w = [(x, y, z) for x in range(r[0] - 6, r[2] + 7) for z in range(r[1] - 6, r[3] + 7) for y in range(f - 6, m["top"] + 7) if nm(get(x, y, z)) in ("water", "lava") and (x, y, z) not in pool]; rep(not w and len(pool) == (9 if k == "h" else 0) and all(nm(get(*q)) == "water" for q in pool), "%s: no water within 6 but the puddle (%d)" % (k, len(pool)))
    d = R.DIRS[m["chest_face"]]; c = m["chest"]; fr = [(c[0] + d[0] * i + d[1] * j, c[1] + y, c[2] + d[1] * i + d[0] * j) for i in (1, 2) for j in (-1, 0, 1) for y in (0, 1)]; no = [q for q in fr if not empty(get(*q)) or empty(get(q[0], f, q[2]))]
    rep(not no and nm(get(*c)) == "chest" and nm(get(*m["lock"])) == nm(m["lock_block"]), "%s: the chest under its lock, the cell before it and its neighbours free %s" % (k, no[:3]))
    web = [q for q, s in Q.items() if nm(s) == "cobweb"]; rep(not web, "%s: no cobweb" % k)
m = M["h"]; f = m["floor"]; S = [tuple(q) for q in m["shells"]]; bad = []
for x, y, z in S:
    if empty(get(x, y - 1, z)) or any(t in get(x, y - 1, z) for t in ("slab", "stairs", "carpet", "sand")) or not all(nm(get(x, y + i, z)) in ("air", "cave_air") for i in (0, 1)) or any(nm(get(x + i, y - 1 + j, z + e)) == "water" for i in (-1, 0, 1) for e in (-1, 0, 1) for j in (0, 1)): bad.append((x, y, z))
near = min(math.dist(a, b) for i, a in enumerate(S) for b in S[:i]); pil = min(math.hypot(max(abs(x - a) - 1, 0), max(abs(z - c) - 1, 0)) for x, _, z in S for a, c in m["pillars"])
rep(not bad and len(S) == 5 and near >= 7 and pil >= 3, "h: five places of shells on whole blocks, 2 of air over them, %.1f apart, %.1f from the pillars %s" % (near, pil, bad)); T = set(m["no_teleport"]); C = {tuple(c) for c in m["cells"]}
hold = {nm(get(x + d[0], y + d[1], z + d[2])) for x, z in C for y in range(f + 1, m["top"] + 1) if empty(get(x, y, z)) or plant(get(x, y, z)) for d in D6 for s in [get(x + d[0], y + d[1], z + d[2])] if not empty(s) and not plant(s)}; miss = {"minecraft:" + n for n in hold} - T; rep(not miss, "h: every block of the floor, the walls and the vault (%d kinds) is closed to a shulker's jump %s" % (len(hold), sorted(miss)))
# ---------------------------------------------------------------- the traps
m = M["glint"]; x, y, z = m["niche"]; d = m["side"]; ok = all(empty(get(x + d * i, y, z)) for i in (-2, -1, 0, 1)) and not any(empty(get(*q)) for q in ((x + 2 * d, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1))); rep(ok and y - m["foot"] == 2, "glint: the niche 1 x 1 x 2 at eye level")
def ray(a, b):
    n = int(math.dist(a, b) * 8); return next((q for i in range(1, n) for q in [tuple(math.floor(a[j] + (b[j] - a[j]) * i / n) for j in range(3))] if not empty(get(*q)) and not plant(get(*q))), None)
c = m["cell"]; eye = (x - d + 0.5, m["foot"] + 2.62, z + 0.5); hit = [(q, ray((q[0] + 0.5, q[1] + 0.5, q[2] + 0.5), eye)) for q in m["cracks"]]; rep(len(hit) == 4 and not any(h for _, h in hit), "glint: from the four cracks an arrow has a free way to the one at the niche %s" % [h for h in hit if h[1]][:2])
m = M["wolf"]; s = m["s"]; rep(len(m["hole"]) == 9 and all(nm(get(x, s, z)) == "rooted_dirt" and nm(get(x, s - 4, z)) in ("podzol", "coarse_dirt") and all(nm(get(x, y, z)) in ("air", "sweet_berry_bush", "skeleton_skull") for y in (s - 3, s - 2, s - 1)) for x, z in m["hole"]), "wolf: 3 x 3 under the cover, 4 deep, %d bushes, the skull" % len(m["bushes"]))
rep(all(P.road(*q) and abs(P.gh(*q) - s) <= 1 for q in m["free"]) and sum(P.road(*q) for q in m["hole"]) == 6, "wolf: two lanes of the road and the verge, the third lane free")
m = M["camp"]; v = m["fire"]; lanes = [q for q in m["reach"]]; inr = [q for q in lanes if math.dist(q, (v[0], v[2])) <= m["r"]]; rep(len(inr) >= 6 and nm(get(*v)) == "campfire" and "lit=false" in get(*v) and nm(get(*m["plate"])) == "rooted_dirt" and empty(get(m["plate"][0], m["plate"][1] + 1, m["plate"][2])), "camp: the cold fire, the plate of bare ground, the smoke reaches %d cells of the road" % len(inr))
# ---------------------------------------------------------------- the ways without jumps
NV = {}
for n, (k, st, av) in R.ways(M).items():
    NV[k] = NV.get(k) or R.nav(k, WS["wayside_" + k])
    try: q = R.walk(NV[k], st, av); rep(True, "way %s: %d cells, there and back without jumps" % (n, len(q)))
    except SystemExit as e: rep(False, "way %s: %s" % (n, e)); continue
    if n == "ws_lane_camp1": hit = [c for c in q if math.dist(c[:2], (v[0], v[2])) <= m["r"]]; rep(not hit, "camp: the far lane is out of the smoke %s" % hit[:2])
rep.end()
