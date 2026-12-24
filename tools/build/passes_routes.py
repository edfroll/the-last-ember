#!/usr/bin/env python3
"""T-048: the walk-bot routes over the blocks of the saved world (passes_nav: no jumps, every step works both ways, ladders) ->
server/build/walk/<route>.json, each with its _b back: ps_tunnel (the bonfire 16 -> the way in -> along the channel -> the shortcut door),
ps_river (from the water's edge in the niche up to the tunnel south of the hole), ps_west (the end of harbor_climb -> the ledges -> the bonfire
19, round the middles that fall), ps_east (the bonfire 19 -> the ladders and the scaffold -> the floor of the valley), ps_ice (the road 12 - 13 ->
the ridge -> the hall -> the altar -> the cauldrons)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import climb_plan as C, ice_plan as I, tunnel_plan as T
from passes_nav import Nav, N4
from worldblocks import World
OUT = os.path.join(T.ROOT if hasattr(T, "ROOT") else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "server/build/walk"); M = {k: json.load(open(os.path.join(T.OUT, k + ".json"), encoding="utf-8")) for k in ("tunnel", "climb", "ice")}


def points(N, r):
    """the places of a route as the bot's points: a flight of a ladder is one point (2 up, 3 down), straight runs are one point"""
    L = [[r[0][0] + 0.5, r[0][1] + 0.5, r[0][2]]]
    for a, b, c in zip(r, r[1:], r[2:] + [None]):
        p = [b[0] + 0.5, b[1] + 0.5, b[2]]; d = b[2] - a[2]
        if abs(d) > 1.01 and (a[0], a[1]) != (b[0], b[1]):                      # ladder: between its foot and the upper floor beside its head
            if d > 0:                                                          # up: from the front of the ladder, aimed a little into its wall
                f = N.raw(a[0], math.floor(a[2]) + 1, a[1]).split("facing=")[1].split(",")[0].split("]")[0]; i, j = dict(east=(-1, 0), west=(1, 0), south=(0, -1), north=(0, 1))[f]; yaw = math.degrees(math.atan2(-i, j)); front = (a[0] - i, a[1] - j); L.pop() if len(L) > 1 else None
                if any(abs(t - a[2]) < 0.6 for t in N.at(*front)): L.append([front[0] + 0.5, front[1] + 0.5, a[2]])
                L += [[a[0] + 0.5 + 0.58 * i, a[1] + 0.5 + 0.58 * j, a[2]], [a[0] + 0.5, a[1] + 0.5, b[2], 2, yaw], p]
            else: L += [[b[0] + 0.5, b[1] + 0.5, b[2], 3]]
            continue
        if c and abs(c[2] - b[2]) < 1.01 and abs(d) < 1.01 and (b[0] - a[0], b[1] - a[1]) == (c[0] - b[0], c[1] - b[1]) and abs(d - (c[2] - b[2])) < 0.01: continue
        L.append(p)
    return L


def save(N, name, stops, avoid=()):
    for nm, st in ((name, stops), (name + "_b", stops[::-1])):                 # the way back is searched anew: a ladder is climbed on its own side only
        q = []
        for a, b in zip(st, st[1:]): r = N.route(N.near(*a), N.near(*b), avoid, cost=lambda n: 0.4 * sum(not any(abs(t - n[2]) < 1.01 for t in N.at(n[0] + i, n[1] + j)) for i, j in N4)); q += r if not q else r[1:]
        s = points(N, q); json.dump(dict(start=[s[0][0], s[0][2], s[0][1]], points=s[1:]), open(os.path.join(OUT, nm + ".json"), "w"))
    print(name, len(q), "places")


def main():
    os.makedirs(OUT, exist_ok=True); t, c, i = M["tunnel"], M["climb"], M["ice"]
    N = Nav(World(-954, -4, -890, 192).get, (-950, -2, -892, 188), 64, 112); hole = {(x, z) for x in range(T.RX[0], T.RX[1] + 1) for z in range(T.HOLE[1], T.HOLE[0] + 1)}; o = t["portal"]["outside"]; e = t["exit"]["out"]; D = t["door"]
    pad = next((x, 74, z) for z in range(T.PAD[1], T.PAD[3]) for x in (T.PAD[0],) if N.at(x, z)); save(N, "ps_tunnel", [pad, o, (T.channel(100), T.feet(100), 100), (T.channel(60), T.feet(60), 60), e, (D[0], D[1], D[2] - 3)], hole)
    s = next((x + a, z + b) for x, y, z in t["water"] for a, b in N4 if any(abs(v - 75) < 0.6 for v in N.at(x + a, z + b))); save(N, "ps_river", [(s[0], 75, s[1]), (T.channel(94), T.feet(94), 94)], hole)
    N = Nav(World(*C.BOX[:4]).get, (C.BOX[0] + 1, C.BOX[1] + 1, C.BOX[2] - 1, C.BOX[3] - 1), 66, 215); h = c["hearth"]; mid = {(x, z) for a in c["west"] if "mid" in a for x in range(a["mid"][0], a["mid"][2] + 1) for z in range(a["mid"][1], a["mid"][3] + 1)} | {(x, z) for x in range(h[0] - 2, h[0] + 3) for z in range(h[2] - 2, h[2] + 3)}
    top = (h[0] - 3, h[1], h[2]); save(N, "ps_west", [(C.START[0], C.START[2] + 1, C.START[1]), top], mid); save(N, "ps_east", [top, tuple(c["mouth"])], mid)
    b = I.BOX; N = Nav(World(*b[:4]).get, (b[0] + 1, b[1] + 1, b[2] - 1, b[3] - 1), 95, 226); r = i["trail"][0]; ch = i["chest"]; q = [(r[0], r[2], r[1]), (int(I.MID[0]), I.FL + 1, int(I.MID[2])), (ch[0] + 1, ch[1], ch[2])]
    for x, y, z in i["cauldrons"]: q.append(next((x + a, y, z + d) for a, d in N4 if N.at(x + a, z + d)))
    save(N, "ps_ice", q)


if __name__ == "__main__": main()
