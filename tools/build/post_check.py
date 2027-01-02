#!/usr/bin/env python3
"""T-056: the Black Post and its road in the saved world (run by tools/build/post_step.sh after the blocks; server stopped): only the listed blocks changed; the ways of
the bot without jumps; nothing hangs, loose ground lies on something; light on every place inside the walls, never too much for ice; the roof over the well; the posts
of the road in sight of each other; what HQ asked to count. wall_check.py takes hang(), loose() and ice() from here.

  python3 tools/build/post_check.py [--model]     --model: over the blocks of post_build.py laid on post_before.npz, without the world"""
import json, math, os, sys
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_plan as P, post_routes as R, post_build as B, walkcheck as WC
from passes_nav import Report, written, N4
from post_build import bare, power, flood
N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)); LOOSE = ("gravel", "sand", "red_sand", "anvil", "chipped_anvil", "damaged_anvil"); WET = ("air", "cave_air", "water", "barrier", "light")


def hang(get, cells, low):
    """blocks of the step that hold on nothing: pieces that do not come down to the ground by any side, and small things without their support"""
    seen, bad = set(), []
    for q in cells:
        if q in seen or bare(get(*q)) in WET: continue
        piece, st, ok = [], [q], False; seen.add(q)
        while st:
            c = st.pop(); piece.append(c)
            for d in N6:
                n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                if n in seen: continue
                s = get(*n)
                if s is None or bare(s) in WET: continue
                if n not in cells or n[1] <= low: ok = True
                if n in cells: seen.add(n); st.append(n)
        if not ok: bad.append((piece[0], bare(get(*piece[0])), len(piece)))
    for x, y, z in cells:
        s = get(x, y, z); n = bare(s); under = bare(get(x, y - 1, z)); over = bare(get(x, y + 1, z)); f = s.split("facing=")[1].split(",")[0].split("]")[0] if "facing=" in s else None
        if n == "snow" or n.endswith("carpet") or n in ("candle", "lantern", "soul_lantern") and "hanging=true" not in s or n == "anvil" or n.endswith("_bed") or n == "grindstone" and "face=floor" in s: ok = under not in WET and under != "snow"
        elif n in ("lantern", "soul_lantern"): ok = over not in WET
        elif n.endswith("wall_sign") or n.endswith("wall_banner") or n == "ladder" or n == "wall_torch": dx, dz = B.DIR[B.OPP[f]]; ok = bare(get(x + dx, y, z + dz)) not in WET + ("ladder",)
        elif n == "snow_block" or n == "pointed_dripstone": ok = True
        else: continue
        if not ok: bad.append(((x, y, z), n, 1))
    return bad
def loose(get, cells): return [(q, bare(get(*q))) for q in cells if bare(get(*q)) in LOOSE and (bare(get(q[0], q[1] - 1, q[2])) in WET + ("snow", "short_grass", "vine"))]
def ice(get, sources, L=None):
    """the most light a cell of `ice` can get: every cell of ice the light of the blocks reaches -> [(light, cell)]; 26.3 melts ice from 11 - its own dimming"""
    L = flood(get, sources, loose=True); return sorted(((v, c) for c, v in L.items() if bare(get(*c)) == "ice"), reverse=True)


def main():
    rep = Report("post"); M = json.load(open(os.path.join(P.OUT, "post.json"), encoding="utf-8")); X1, Z1, X2, Z2 = M["platform"]; F = P.G + 1
    if "--model" in sys.argv: b, M = B.build(); get = b.now; Q = b.v
    else:
        from worldblocks import World
        get = World(P.BOX[0], P.BOX[1], P.BOX[2], P.BOX[3], 50, 140).get; Q = written(rep, "post", ["post"], get, P.OUT, (*P.FIRE, "std"))
    N = R.nav(get); W = R.ways(M)
    for k, st in W.items():
        try: rep(True, "way %s: %d places, there and back without jumps" % (k, len(R.path(N, st))))
        except SystemExit as e: rep(False, "way %s: %s" % (k, e))
    b_ = hang(get, set(Q), 59); rep(not b_, "nothing hangs (%d %s)" % (len(b_), b_[:6])); b_ = loose(get, set(Q)); rep(not b_, "gravel and anvils lie on something (%d %s)" % (len(b_), b_[:6]))
    fire = {(P.FIRE[0], P.FIRE[1], P.FIRE[2]): 15}; src = {q: power(s) for q, s in Q.items() if power(s)}; L = flood(get, {**src}); inside = [n for n in N.reach([N.near(-605, F, -789)], 1.0, 3.0) if X1 + 4 <= n[0] <= X2 - 4 and Z1 <= n[1] <= Z2 - 4 and (n[2] < P.WY or P.KEEP[0] <= n[0] <= P.KEEP[2] and P.KEEP[1] <= n[1] <= P.KEEP[3])]
    d = [n for n in inside if not L.get((n[0], math.ceil(n[2] - 1e-6), n[1])) and not L.get((n[0], math.ceil(n[2] - 1e-6) + 1, n[1]))]; rep(not d, "light on the %d places inside the walls and on the floors of the keep, without the bonfire (%d dark %s)" % (len(inside), len(d), d[:6]))
    b_ = [c for c in ice(get, {**src, **fire}) if c[0] > 10]; rep(not b_, "no ice with light over 10 (%d %s)" % (len(b_), b_[:4]))
    b_ = [q for q, s in Q.items() if bare(s) == "snow" and L.get(q, 0) > 9]; rep(not b_, "no layer of snow where the lanterns melt it (%d %s)" % (len(b_), b_[:4]))
    fi = [q for q, s in Q.items() if bare(s) == "ice" or bare(s) == "frosted_ice"]; rep(not fi, "no ice laid by the step (%d)" % len(fi))
    x, z = P.WELL; w = [q for q, s in Q.items() if bare(s) == "water"]; rep(w and all(any(bare(get(q[0], y, q[2])) not in WET for y in range(q[1] + 1, q[1] + 8)) for q in w), "the water of the well has a roof (%d cells)" % len(w))
    n = sum(bare(s) == "campfire" or bare(s) == "soul_campfire" for q, s in Q.items() if [*q] in [m[:3] for m in M["braziers"]]); rep(n == 7, "braziers: %d" % n)
    n = [sum(bare(s) == k for s in Q.values()) for k in ("spruce_wall_sign", "iron_block", "hay_block", "chest")]; hay = sum(bare(s) == "hay_block" and P.STABLE[0] <= q[0] <= P.STABLE[2] and P.STABLE[1] <= q[2] <= P.STABLE[3] for q, s in Q.items()); rep(len(M["plates"]) == 26 and n[1] == 0 and n[3] == 0 and hay == 6 and len(M["beds"]) == 8, "26 plates in the chapel (%d), 8 beds of straw (%d), 6 hay in the stable (%d), no iron, no chests" % (len(M["plates"]), len(M["beds"]), hay))
    p = M["posts"]; see = [any(B.ray(get, (a[0] + 0.5 + i, a[1] + 1.62, a[2] + 0.5 + j), (c[0] + 0.5, c[1] + 4.3, c[2] + 0.5)) for i, j in N4) for a, c in zip(p, p[1:])]; rep(7 <= len(p) <= 9 and all(see), "the %d posts of the road: from each the lantern of the next is seen (%d of %d)" % (len(p), sum(see), len(see)))
    # HQ, 28.12.2026: the cut of the lip lies in its three cells only, its sides are ledges
    S = P.Before(); r = P.road(S); g = r["ground"]; x0, z0 = S.box[0], S.box[1]; dv = {q: (v / 2 - 1) - g[q[1] - z0, q[0] - x0] for q, v in r["surf"].items()}; deep = {q for q, v in dv.items() if -v > P.CUT}; rep(deep == P.LIP_CELLS and min(dv.values()) >= -P.LIP_CUT and max(dv.values()) <= P.CUT, "cut and fill over %d only in the cells %s" % (P.CUT, sorted(deep)))
    side = {(x + i, z + j) for x, z in r["surf"] for i in range(-8, 9) for j in range(-8, 9) if -779 < z + j <= P.BOX[3]} - set(r["surf"]); cut = {}
    for x, z in side:
        h = y = int(g[z - z0, x - x0])
        while y > h - 30 and bare(get(x, y, z)) in ("air", "cave_air", "snow"): y -= 1
        cut[(x, z)] = h - y
    rep(max(cut.values()) <= P.CUT, "the banks beside the road (%d columns) are nowhere cut deeper than %d: %d" % (len(cut), P.CUT, max(cut.values())))
    lx, ly, lz = M["lookout"]; eyes = [(lx + i, ly + 1.62, lz) for i in (-2, -1, 0, 1, 2)]; look = lambda t: any(B.ray(get, q, t) for q in eyes)
    seen = sum(look((a + 0.5, h + 1.5, c + 0.5)) for a, c, h in M["road"][-120::6]); rep(seen >= 12, "from the look-out on the keep the last 120 cells of the road are seen, but for the foot of the wall of the fortress and some trees: %d points of 20" % seen)
    far = [look((t[0] + 0.5, t[1] + 1.5, t[2] + 0.5)) for t in (P.FIRE, M["smoke"])]; rep(all(far), "and the bonfire 23 and the smoke of the shop: %s" % far)
    rep.end()


if __name__ == "__main__": main()
