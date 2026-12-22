#!/usr/bin/env python3
"""T-041: walk-bot routes of the frame of Р2 (server/build/r2/r2.json from tools/build/r2.py) -> server/build/walk/r2_*.json
  r2_<trail>.json / r2_<trail>_b.json   every trail there and back, from the pad (5.5 from the hearth) to its end
  r2_from_r1.json                       from the Circle's end of the gorge of the West pass (Р1) through the open pass to bonfire 12
Prints the table route -> length (card) -> server/build/r2/lengths.txt"""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "server/build/walk"); os.makedirs(OUT, exist_ok=True)
m = json.load(open(os.path.join(ROOT, "server/build/r2/r2.json"))); B = {b[0]: b[2:5] for b in m["bonfires"]}
def L(p): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:]))
def pad(n, q):
    """a point on the pad of bonfire n, 5.8 from the hearth towards q"""
    x, y, z = B[n]; d = math.hypot(q[0] - x - .5, q[1] - z - .5) or 1; k = min(1, 5.8 / d); return [round(x + .5 + (q[0] - x - .5) * k, 2), round(z + .5 + (q[1] - z - .5) * k, 2), y]
def save(nm, pts):
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 0.9: out.append(p)
    json.dump({"start": [out[0][0], out[0][2] + 0.2, out[0][1]], "points": out[1:]}, open(os.path.join(OUT, nm + ".json"), "w"))
def thin(pr): return [pr[0]] + [p for i, p in enumerate(pr[1:-1], 1) if i % 3 == 0] + [pr[-1]]
rows = []
for t in m["trails"]:
    pr = thin(t["prof"])
    if t["a"] in map(str, B): pr = [pad(int(t["a"]), pr[0])] + pr
    if str(t["b"]) in map(str, B): pr = pr + [pad(int(t["b"]), pr[-1])]
    save("r2_" + t["id"], pr); save("r2_" + t["id"] + "_b", pr[::-1]); rows.append((t["id"], t["card"], t["len"], round(100 * (t["len"] / t["card"] - 1))))
p1 = os.path.join(OUT, "r1_pass_r1_weepers.json")           # tools/build/r1_routes.py: the gorge of the pass, west to east
if os.path.exists(p1):
    r = json.load(open(p1)); g = [[r["start"][0], r["start"][2], r["start"][1] - 0.2]] + r["points"]; p12 = next(t for t in m["trails"] if t["id"] == "pass_12")["prof"]
    save("r2_from_r1", g[::-1] + thin(p12) + [pad(12, p12[-1])]); save("r2_to_r1", ([pad(12, p12[-1])] + thin(p12)[::-1] + g))
with open(os.path.join(ROOT, "server/build/r2/lengths.txt"), "w") as f:
    f.write("%-14s %6s %6s %6s\n" % ("trail", "card", "length", "diff%"))
    for r in rows: f.write("%-14s %6s %6s %6s\n" % r)
print(open(os.path.join(ROOT, "server/build/r2/lengths.txt")).read())
