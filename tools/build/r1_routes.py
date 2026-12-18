#!/usr/bin/env python3
"""T-022: walk-bot routes of the R1 trails (server/build/r1/r1.json from tools/build/r1.py) -> server/build/walk/r1_*.json
  r1_<a>_<b>.json       the trail itself (no jumps allowed: tools/walkbot.py without --jump)
  r1_<a>_<b>_stub.json  from the trail's end over the bonfire pad to the hearth (since the HQ review the trail itself runs through the
                        place up to the pad)
T-040: causeway -> bridge has no trail of the frame: the castle place (T-028) built the way (the descent, the causeway, the stair in the
rock, the bridgehead) - its route is castle_walk.sh k_down / k_up (tools/build/castle_routes.py), no r1_ stub is written for it.
Also prints the length table (from the Refuge walls, r 200, like the card's table) -> server/build/r1/lengths.txt"""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True)
m = json.load(open(os.path.join(ROOT, "server/build/r1/r1.json")))
B = {n: (x, y, z) for n, bid, x, y, z in m["bonfires"]}; NAME = {n: bid for n, bid, x, y, z in m["bonfires"]}
def name(k): return {"R": "refuge", "W": "pass", "S": "south_road"}.get(k, NAME.get(k, str(k)))
def L(pts): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
sys.path.insert(0, os.path.join(ROOT, "tools/build")); from scanio import Scan
_scan = os.path.join(ROOT, "server/build/r1/after.bin"); GS = Scan(_scan if os.path.exists(_scan) else os.path.join(ROOT, "server/build/r1/base.bin"))
def gy(x, z): return GS.g(int(math.floor(x)), int(math.floor(z))) + 1          # stubs: the natural ground of the place (scan of the built world)
# T-040: after.bin is not kept by the build, base.bin is the ground before the frame: a stub over a bonfire pad (flat, 14x14 at the
# hearth's level) takes the pad's level, not a scan (the old stubs expected 159 on the pad of bonfire 7 at 168 and "stuck" there)
def sy(x, z, b):
    bx, by, bz = B[b]
    return by if max(abs(math.floor(x) - bx), abs(math.floor(z) - bz)) <= 7 else gy(x, z)
# T-040: where a place built its own way in over the end of a trail of the frame, the route follows it: {(a, b): (the trail cell where
# the place's way leaves the trail, the way as [x, z, feet])}
def lodge_road():
    """T-027: the Lodge built its terrace over the end of the trail R -> 2 and a road of its own from the trail at (108, 425) round to x 115
    and down to the north rim of the pad of bonfire 2 (tools/build/r1_cemetery.py lodge_relief: the centre line); feet from the scan
    after the place (a slab reads as its block: at most half a block off)"""
    post = Scan(os.path.join(ROOT, "server/build/r1/cemetery_post.bin"))
    c = [(108, 425), (109, 426), (110, 427), (111, 427), (112, 427), (113, 427), (114, 428), (115, 429)] + [(115, z) for z in range(430, 443)]
    c = [q for i, q in enumerate(c) if i % 2 == 0 or i == len(c) - 1]
    return [[x + 0.5, z + 0.5, post.g(x, z) + 1] for x, z in c]
ENTRY = {("R", 2): ((108, 425), lodge_road)}
rows = []
for t in m["trails"]:
    a, b = t["a"], t["b"]; pr = t["prof"]
    if not pr: pts = []
    else:
        pts = [pr[0]] + [p for i, p in enumerate(pr[1:-1], 1) if i % 3 == 0] + [pr[-1]]
    if (a, b) in ENTRY and pts:                      # T-040: the trail up to the place's own way in, then that way
        cut, way = ENTRY[(a, b)]
        k = min(range(len(pts)), key=lambda i: math.hypot(pts[i][0] - cut[0] - 0.5, pts[i][1] - cut[1] - 0.5))
        pts = pts[:k] + way()
    nm = "r1_%s_%s" % (name(a), name(b))
    if pts:
        json.dump({"start": [pts[0][0], pts[0][2] + 0.2, pts[0][1]], "points": pts[1:]}, open(os.path.join(OUT, nm + ".json"), "w"))
    if b not in B:                                   # the South road: no bonfire at its end
        rows.append((name(a), name(b), t["card"], round(L(t["line"])), 0, round(L([p for p in t["line"] if math.hypot(*p) >= 200])), None)); continue
    bx, by, bz = B[b]; stub = t["stub_b"]
    if not pts:                                      # T-040: causeway -> bridge: the castle's own route (k_down / k_up)
        rows.append((name(a), name(b), t["card"], 0, 0, 0, None))
        if os.path.exists(os.path.join(OUT, nm + "_stub.json")): os.remove(os.path.join(OUT, nm + "_stub.json"))
        continue
    # over the pad up to 5.5 from the hearth (the hearth, the stela and the ring of the bonfire stand inside r 5)
    sp = [[x + 0.5, z + 0.5, sy(x, z, b)] for x, z in stub if math.hypot(x - bx, z - bz) >= 5.5]
    if not sp or math.hypot(sp[-1][0] - bx - 0.5, sp[-1][1] - bz - 0.5) > 6.5:
        ox, oz = (sp[-1][0], sp[-1][1]) if sp else (stub[0][0] + 0.5, stub[0][1] + 0.5); d = math.hypot(ox - bx - 0.5, oz - bz - 0.5) or 1
        sp.append([round(bx + 0.5 + (ox - bx - 0.5) * 5.5 / d, 2), round(bz + 0.5 + (oz - bz - 0.5) * 5.5 / d, 2), by])
    sp = [p for i, p in enumerate(sp) if i % 2 == 0 or i == len(sp) - 1]
    st = [pts[-1][0], pts[-1][2] + 0.2, pts[-1][1]] if pts else [stub[0][0] + 0.5, gy(*stub[0]) + 0.2, stub[0][1] + 0.5]
    sp = [p for p in sp if math.hypot(p[0] - st[0], p[1] - st[2]) >= 1.0] or sp[-1:]      # a point on the start itself: no direction to walk
    hd = lambda q: math.hypot(q[0] - bx - 0.5, q[1] - bz - 0.5)                            # T-040: no step back from the start (a place's own way
    sp = [q for q in sp if hd(q) < hd((st[0], st[2]))] or sp[-1:]                          # in ends elsewhere on the pad than the old trail)
    json.dump({"start": st, "points": [[x, z, y if y is not None else -999] for x, z, y in sp]}, open(os.path.join(OUT, nm + "_stub.json"), "w"))
    trail = [tuple(p) for p in t["line"]]       # the smoothed centre line (the cells of the profile are 4-connected: their length is Manhattan)
    outside = [p for p in trail if math.hypot(*p) >= 200] if a == "R" else trail
    sa = [(x + .5, z + .5) for x, z in t["stub_a"]]; sb = [(x + .5, z + .5) for x, z in stub]
    total = L(outside) + L(sa) + L(sb)
    rows.append((name(a), name(b), t["card"], round(L(trail)), round(L(sa) + L(sb)), round(total), (round(100 * (total / t["card"] - 1)) if t["card"] else None)))
with open(os.path.join(ROOT, "server/build/r1/lengths.txt"), "w") as f:
    f.write("%-12s %-12s %6s %7s %6s %8s %6s\n" % ("from", "to", "card", "trail", "stubs", "total*", "diff%"))
    for r in rows: f.write("%-12s %-12s %6s %7s %6s %8s %6s\n" % r)
    f.write("* total = trail outside the Refuge walls (r 200) + walks over the natural ground of the places at both ends\n")
print(open(os.path.join(ROOT, "server/build/r1/lengths.txt")).read())
