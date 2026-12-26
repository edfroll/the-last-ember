#!/usr/bin/env python3
"""T-048: the Dangerous Climb in the saved world (run by tools/build/climb_step.sh after the blocks; server stopped; --model: over the model
before it is written): only the listed blocks changed; the way without jumps from harbor_climb over both sides of the ridge to the valley and
back; round the middle of the two crumbling ledges; out of the hollow under each a way back; in the east no way over a rail; in the west a fall
over any edge ends where one can walk back from; the pad lies free of snow and open to the north."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import climb_plan as P
from passes_nav import Nav, Report, written, N4
MODEL = "--model" in sys.argv; rep = Report("climb")
if MODEL:
    import climb_build as B; b, M = B.build(); get = b.now
else:
    from worldblocks import World
    M = json.load(open(os.path.join(P.OUT, "climb.json"), encoding="utf-8")); W = World(*P.BOX[:4]); get = W.get; written(rep, "climb", ["climb"], get, P.OUT, fire=(*M["hearth"], "dol"))      # T-053: the bonfire 19 may stand already
N = Nav(get, (P.BOX[0] + 1, P.BOX[1] + 1, P.BOX[2] - 1, P.BOX[3] - 1), 66, 215); A = {a["k"]: a for a in M["west"]}; h = M["hearth"]
start = N.near(P.START[0], P.START[2] + 1, P.START[1]); top = N.near(h[0] - 3, h[1], h[2]); mouth = N.near(*M["mouth"])
mids = {(x, z) for a in A.values() if "mid" in a for x in range(a["mid"][0], a["mid"][2] + 1) for z in range(a["mid"][1], a["mid"][3] + 1)}
hearth = {(x, z) for x in range(h[0] - 2, h[0] + 3) for z in range(h[2] - 2, h[2] + 3)}      # the bonfire and its stones
for t, a, e in (("harbor_climb -> the pad (round both middles that fall)", start, top), ("the pad -> the floor of the valley", top, mouth)):
    try: r = N.route(a, e, mids | hearth); rep(True, "%s: %d places, there and back without jumps" % (t, len(r)))
    except SystemExit as x: rep(False, "%s: %s" % (t, x))
for k in P.FALLS:                                                              # fallen through the middle
    a, u = A[k], A[k - 1]; m = a["mid"]; f = M["fw"][k - 2]; back = []
    for x in range(m[0], m[2] + 1):
        for z in range(m[1], m[3] + 1):
            s = [t for t in N.at(x, z) if abs(t - u["feet"]) < 0.6]
            try: back.append(len(N.route((x, z, s[0]), N.near(f["x"], u["feet"], f["z"]))) if s else -1)
            except SystemExit: back.append(-1)
    rep(min(back) >= 0 and a["drop"] <= 8, "under the middle of ledge %d: %d down, from all %d places back to the ladder without jumps" % (k, a["drop"], len(back)))
# ---------------------------------------------------------------- the east: jumps of a block, no fence can be jumped
Q = P.layout(); inside = set()
for a in M["east"] + M["scaffold"]:
    x1, y, z1, x2, _, z2 = a["box"]; inside |= {(x, z, a["feet"]) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)}
seen = N.reach([N.near(M["fe"][0]["x"] - 1, P.PF + 1, M["fe"][0]["z"])], 1.0, 60, stop=lambda n: n[0] <= P.PAD[2] and n[2] >= P.PF or n[2] <= Q["floor"] + 1.5)
esc = [(n, p) for n, p in seen.items() if p and p[1] == "fall" and p[0][2] - n[2] > 3 and p[0][2] > Q["floor"] + 4]
rep(not esc, "east: on foot and with jumps no fall of more than 3 blocks beside the ladders (%d %s)" % (len(esc), esc[:3]))
high = [n for n in seen if n[2] > Q["floor"] + 2 and n[2] <= P.PF and not (n in inside or any(abs(n[0] - f["x"]) + abs(n[1] - f["z"]) <= 1 for f in M["fe"]))]
rep(not high, "east: nobody gets off the ledges and the platforms (%d %s)" % (len(high), high[:3]))
# ---------------------------------------------------------------- the west: whoever goes over an edge is not killed and gets back
seen = N.reach([start], 1.0, 10, stop=lambda n: n[0] > P.PAD[0] + 2); H = {n for n in seen if n[0] <= P.PAD[0] + 2}
rev = {}
for n in H:
    for m, how in N.moves(n, 1.0, 10): rev.setdefault(m, []).append(n)
ok = {start}; q = [start]
while q:
    for n in rev.get(q.pop(), ()):
        if n not in ok: ok.add(n); q.append(n)
lost = [n for n in H if n not in ok]; rep(not lost, "west: from all %d places one can get to on the slope a way back down to the path (%d stuck %s)" % (len(H), len(lost), lost[:4]))
deep = [(a["k"], c, q) for a in Q["W"] for c, q in P.outer(a, 0) if N.free(c[0], c[1], a["L"] + 1, a["L"] + 2.8) and N.free(q[0], q[1], a["L"] + 1, a["L"] + 2.8) and a["L"] + 1 - max([s for s in N.at(*q) if s <= a["L"] + 1] or [0]) > 10]
rep(not deep, "west: over an edge without a rail never a free fall of more than 10 (%d %s)" % (len(deep), deep[:3]))
x1, y, z1, x2, _, z2 = M["pad"]
rep(not [1 for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) for yy in (y, y + 1) if "snow" in (get(x, yy, z) or "")], "no snow on the pad"); rep(sum(N.free(x, z1, y + 1, y + 2.8) for x in range(x1, x2 + 1)) >= 9, "the northern edge of the pad is free")
rep.end()
