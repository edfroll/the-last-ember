#!/usr/bin/env python3
"""T-054: walk-bot routes of the frame of Р3 (server/build/r3/r3.json from tools/build/r3.py) -> server/build/walk/r3_*.json
  r3_<trail>.json / r3_<trail>_b.json   every trail there and back, from the pad (5.8 from the hearth) to its end
  r3_door.json / r3_door_b.json         from the pad of bonfire 24 to the door of the shortcut and back
Prints the table route -> length (card) -> server/build/r3/lengths.txt and checks the corridor by the grid of the frame: a trail is 3 wide and
no step between neighbouring cells of its line, and across it, is higher than 1/2 (snow[layers=5] is half a block of collision, which
tools/build/walkcheck.py takes for a full one: the check is here)"""
import json, math, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import r3_trails as TR
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True)
m = json.load(open(os.path.join(ROOT, "server/build/r3/r3.json"))); B = {b[0]: b[2:5] for b in m["bonfires"]}
D = np.load(os.path.join(ROOT, "server/build/r3/ground.npz")); X0, Z0 = int(D["x0"]), int(D["z0"]); FEET = np.where(D["solid"], 62, D["H"]) + 1.0
SL = {}
for l in open(os.path.join(ROOT, "server/build/r3/r3.txt")):
    a = l.split(None, 3)
    if "_slab" in a[3]: SL[(int(a[0]), int(a[2]))] = int(a[1]) + 0.5
    elif "snow[layers=5]" in a[3]: SL[(int(a[0]), int(a[2]))] = int(a[1]) + 0.5
def feet(x, z): return SL.get((x, z), float(FEET[z - Z0, x - X0]))
def pad(n, q):
    x, y, z = B[n]; d = math.hypot(q[0] - x - .5, q[1] - z - .5) or 1; k = min(1, 5.8 / d); return [round(x + .5 + (q[0] - x - .5) * k, 2), round(z + .5 + (q[1] - z - .5) * k, 2), y]
def save(nm, pts):
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 0.9: out.append(p)
    json.dump({"start": [out[0][0], out[0][2] + 0.2, out[0][1]], "points": out[1:]}, open(os.path.join(OUT, nm + ".json"), "w"))
def thin(pr): return [pr[0]] + [p for i, p in enumerate(pr[1:-1], 1) if i % 3 == 0] + [pr[-1]]
rows = []; bad = []
for t in m["trails"]:
    c = [tuple(p) for p in t["cells"]]; near = [p for p in c if all(max(abs(p[0] - b[0]), abs(p[1] - b[2])) > 7 for b in B.values())]
    for a, b in zip(c, c[1:]):
        if abs(feet(*a) - feet(*b)) > 0.5: bad.append((t["id"], a, b, feet(*a), feet(*b)))
    for x, z in near:                                   # the corridor: every cell of the 3 x 3 round the line
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if abs(feet(x + dx, z + dz) - feet(x, z)) > 0.5 * (abs(dx) + abs(dz)): bad.append((t["id"], "across", (x, z), (x + dx, z + dz), feet(x, z), feet(x + dx, z + dz)))
    for n, q in ((t["a"], c[0]), (t["b"], c[-1])):          # the end of a trail lies at its pad, on its level
        if n in B:
            x1, z1, x2, z2 = TR.pad_box(n, B[n][0], B[n][2]); far = max(x1 - q[0], q[0] - x2, z1 - q[1], q[1] - z2, 0)
            if far > 2 or abs(feet(*q) - B[n][1]) > 0.5: bad.append((t["id"], "the pad", n, q, far, feet(*q), B[n][1]))
    pr = thin(t["prof"])
    if t["a"] in B: pr = [pad(t["a"], pr[0])] + pr
    if t["b"] in B: pr = pr + [pad(t["b"], pr[-1])]
    save("r3_" + t["id"], pr); save("r3_" + t["id"] + "_b", pr[::-1]); rows.append((t["id"], t["card"], t["len"], round(100 * (t["len"] / t["card"] - 1))))
dx, dy, dz = m["door"]; bad += [("door", x, z, feet(x, z)) for x in range(dx - 2, dx + 10) for z in range(dz - 14, dz - 2) if abs(feet(x, z) - dy) > 0.5]; b = B[24]; d = [[dx + .5, dz - 2.5, dy], [dx + .5, dz - 9.5, dy]]; p = [pad(24, d[-1])] + d[::-1]; save("r3_door", p); save("r3_door_b", p[::-1])
with open(os.path.join(ROOT, "server/build/r3/lengths.txt"), "w") as f:
    f.write("%-14s %6s %6s %6s\n" % ("trail", "card", "length", "diff%"))
    for r in rows: f.write("%-14s %6s %6s %6s\n" % r)
print(open(os.path.join(ROOT, "server/build/r3/lengths.txt")).read()); print(f"steps higher than 1/2: {len(bad)}", bad[:6]); sys.exit(1 if bad else 0)
