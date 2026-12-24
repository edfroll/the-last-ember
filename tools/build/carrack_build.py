#!/usr/bin/env python3
"""T-049: the «Black Carrack» as blocks (the shape: carrack_plan.py) -> server/build/r2/carrack.txt, carrack.json, then the datapack
(carrack_dp.py). Run by tools/build/carrack_step.sh. The world is written with the door of the cabin shut: the datapack keeps it in step
with the state (function/treasury/gen/carrack/second).   python3 tools/build/carrack_build.py [--blocks]"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import connect
import ebb_plan as E, carrack_plan as P
from carrack_plan import AIR, WATER, SEA, T, X0, Z0, gh
from castle_build import PatchMix, vnoise3
from ebb_build import W, hsh, nm
PLANKS = PatchMix({"dark_oak_planks": 78, "spruce_planks": 22}, 4960, 4.0); DECK = PatchMix({"spruce_planks": 66, "dark_oak_planks": 34}, 4961, 3.0); HEAP = PatchMix({"spruce_planks": 60, "stripped_spruce_wood[axis=x]": 25, "dark_oak_planks": 15}, 4962, 2.5)
SAND = PatchMix({"sand": 60, "gravel": 40}, 4963, 4.0); WOOD = "dark_oak_wood[axis=%s]"; BONE = "bone_block[axis=%s]"
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); D6 = [(i, 0, j) for i, j in D4] + [(0, 1, 0), (0, -1, 0)]
PLANTS = ("kelp", "kelp_plant", "seagrass", "tall_seagrass", "sea_pickle")


def build():
    S = E.Before({"carrack": P.BOX}); b = W(S, "carrack"); M = dict(P.model()); p = b.p; meta = {}; wet = set()
    def bars(c, s): p(*c, s); wet.add(c)
    # ---------------------------------------------------------------- the plants over the ship go, then her body
    for x, z in {(c[0], c[2]) for c in M}:
        for y in range(P.FLOOR, SEA + 1):
            if nm(S.get(x, y, z)) in PLANTS: p(x, y, z, WATER)
    for c, (s, a, h, k) in M.items():
        if k == "hull":
            rib = s % 5 == 0 and h > 1; wale = abs(h - 7.6) < 0.5 or abs(h - 10.9) < 0.45
            p(*c, WOOD % "x" if wale else WOOD % "y" if rib else PLANKS)
        elif k == "deck": p(*c, DECK)
        elif k == "wall": p(*c, "dark_oak_planks" if (c[1] + c[2]) % 4 else "stripped_dark_oak_wood[axis=y]")
        elif k == "fill": p(*c, HEAP)
        elif k == "dry": p(*c, AIR)
        else: p(*c, WATER)
    what = lambda c: M[c][3] if c in M else None
    wa = lambda c: b.now(*c).startswith("minecraft:water") or nm(b.now(*c)) in PLANTS
    # ---------------------------------------------------------------- the rail of the open deck, torn; the edges of the breach; the stern windows
    for s in range(10, 32):
        for sd in (-1, 1):
            for h in (11.6, 12.4):
                c = T.cell(s, sd * (P.half(s, 11) - 0.4), h)
                if c not in M and (hsh(s // 3, sd, 7, 4964) > 0.34 if sd > 0 else hsh(s // 2, sd, 7, 4964) > 0.5) and not (P.HATCH[0] - 1 <= s <= P.HATCH[1] + 1 and h > 12): p(*c, WOOD % "x" if h > 12 else PLANKS)
    for c, (s, a, h, k) in M.items():
        if s == 0 and k == "hull" and 12.0 < h < 13.4 and abs(a) in (a_ for a_ in (abs(a),) if 1.2 < a_ < 3.8) : bars(c, "iron_bars")
    # ---------------------------------------------------------------- the masts: the great one leans over the bottom up to y 58, the fore one broken; the bowsprit; what fell
    top_ = None
    for i in range(0, 400):
        h = 1 + i * 0.1
        for s in (P.MAST[0], P.MAST[1]):
            for a in (-0.5, 0.5):
                c = T.cell(s, a, h)
                if c[1] > P.MAST[2]: break
                if what(c) == "dry" or what(c) in ("water", "open") and 1.6 < M[c][2] < P.D2 - 1.6 + 0.8 * (hsh(*c, 4971) < 0.4): continue      # in the hold only its foot and a splintered end under the deck: the captain turned to and fro at a whole one
                if h > 16 and s == P.MAST[1] and hsh(*c, 4965) < 0.5: continue                    # thinner to its end
                p(*c, WOOD % "y" if h > 11 else "stripped_dark_oak_wood[axis=y]")
                if c not in M: top_ = c if top_ is None or c[1] >= top_[1] else top_
    meta["mast"] = top_; mt = [q for q, v in b.v.items() if q not in M and nm(v) == "dark_oak_wood" and P.MAST[0] - 1 <= q[0] - X0 <= P.MAST[1] + 1 and q[1] > 47]; meta["mast_box"] = [min(q[i] for q in mt) for i in range(3)] + [max(q[i] for q in mt) for i in range(3)]
    for i in range(0, int(P.FORE[1] * 10)): p(*T.cell(P.FORE[0], 0, 1 + i * 0.1), WOOD % "y") if what(T.cell(P.FORE[0], 0, 1 + i * 0.1)) != "dry" and not (what(T.cell(P.FORE[0], 0, 1 + i * 0.1)) == "water" and 1.6 < 1 + i * 0.1 < P.D2 - 1.2) and 1 + i * 0.1 < P.FORE[1] else None
    for i in range(0, 70): c = T.cell(37 + i * 0.1, 0, 9.0 + i * 0.055); p(*c, WOOD % "x") if c not in M or M[c][3] in ("hull", "deck") else None
    def lie(x, z, dx, dz, n, w):
        for i in range(n * 4):
            c = (round(x + dx * i / 4), z + dz * i / 4); q = (c[0], gh(c[0], round(c[1])) + 1, round(c[1]))
            if q not in M: p(*q, w)
    lie(-1337, -274, 1, -0.22, 17, WOOD % "x"); lie(-1330, -281, 0.12, 1, 9, WOOD % "z"); lie(-1306, -262, 0.35, 1, 8, WOOD % "z")
    for x, z in [(x, z) for x in range(-1334, -1322) for z in range(-281, -271)]:                 # the sail on its yard, grey tatters
        q = (x, gh(x, z) + 1, z)
        if q not in b.v and hsh(x // 2, 1, z // 2, 4966) < 0.42 and vnoise3(x, 2, z, 4.0, 4967) > 0.45: p(*q, "light_gray_carpet" if False else ("light_gray_wool" if hsh(*q, 4968) < 0.7 else "cyan_wool"))
    # ---------------------------------------------------------------- the bottom: sand banked against the hull, under the bow, over what lies
    foot = {}
    for x, y, z in M: foot[(x, z)] = min(y, foot.get((x, z), 99))
    for x in range(X0 - 4, X0 + P.LEN + 5):
        for z in range(P.BOX[1] + 6, P.BOX[3] - 6):
            g = gh(x, z)
            if (x, z) in foot: t = foot[(x, z)] - 1
            else:
                d = min((max(abs(x - u), abs(z - v)) for u in range(x - 3, x + 4) for v in range(z - 3, z + 4) if (u, v) in foot and foot[(u, v)] <= g + 3), default=9); t = g + max(0, round(2.6 - d * 0.8 + (vnoise3(x, 4, z, 5.0, 4969) - 0.5) * 2.4)) if d < 5 else g
            t = min(t, g + 3)
            for y in range(g + 1, t + 1):
                if (x, y, z) not in M and wa((x, y, z)): p(x, y, z, SAND)
    # ---------------------------------------------------------------- the inside: silt and cargo slid to the low side of both tiers, cages, bones
    inn = [c for c, v in M.items() if v[3] == "water" and v[2] < P.D2]; floor = [c for c in inn if not wa((c[0], c[1] - 1, c[2]))]
    for c in floor:
        s, a, h, _ = M[c]; low = c[1] <= P.FLOOR + 2 if h < P.D1 else a < -4.1
        if h < P.D1 and c[1] <= P.FLOOR + 1 and vnoise3(*c, 4.0, 4970) > 0.35: p(*c, SAND)
        elif low and hsh(s // 2, int(h > 5), 1, 4971) < 0.55 and s > P.SCREEN + 1:
            n = 1 + (hsh(s // 2, int(h > 5), 2, 4972) < 0.35)
            for i in range(n):
                q = (c[0], c[1] + i, c[2])
                if what(q) == "water": p(*q, ("spruce_planks", "stripped_spruce_wood[axis=y]", "dark_oak_planks", "dried_kelp_block")[int(hsh(s // 2, i, c[2] // 2, 4973) * 4)])
    CG = []
    for s0 in (24, 29):                                                                             # two cages in the lower tier, against the upper side
        q0 = [c for c in inn if s0 <= M[c][0] <= s0 + 2 and M[c][2] < 4.4 and M[c][1] > 2.6]
        for c in q0:
            if M[c][0] in (s0, s0 + 2) and M[c][1] < 4.6 and hsh(*c, 4974) < 0.9 or M[c][1] < 3.5 and hsh(*c, 4975) < 0.8: bars(c, "iron_bars")
        CG.append(s0)
    for s, a, h, k in ((25, 4.0, 1.2, 0), (30, 3.6, 1.4, 1), (16, -2.5, 0.8, 0), (33, -2, 6.3, 1), (19, -4.0, 6.4, 0), (35, 1.0, 5.9, 1)):                 # bones
        c = T.cell(s, a, h)
        while what((c[0], c[1] - 1, c[2])) == "water" and wa((c[0], c[1] - 1, c[2])): c = (c[0], c[1] - 1, c[2])
        if what(c) == "water" and wa(c):
            if k: p(*c, BONE % "xz"[int(hsh(*c, 4976) * 2)])
            else: p(*c, "skeleton_skull[powered=false,rotation=%d]" % (hsh(*c, 4977) * 16))
            if not k: b.v[c] = WATER; meta.setdefault("skulls", []).append(list(c))                # a skull holds no water: a display (carrack_dp)
    # ---------------------------------------------------------------- the cabin: a lamp, the table, the chest, the rest thrown to the low side
    F = P.YF; cab = sorted(c for c in M if M[c][3] == "dry" and M[c][0] < P.BULK); fl = {(c[0], c[2]) for c in cab if c[1] == F}; zlo, zhi = min(z for _, z in fl), max(z for _, z in fl); xw = X0 + 1
    tb = [(xw + 1, F, Z0 - 1), (xw + 2, F, Z0 - 1)]; ch = (xw, F, Z0 - 3)
    for q in tb: p(*q, "spruce_slab[type=top,waterlogged=false]")
    p(tb[1][0] + 1, F, tb[1][2], "spruce_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]")
    p(*ch, 'chest[facing=east,type=single,waterlogged=false]{LootTable:"last_ember:vault/r2_carrack"}')
    top = max((c for c in cab if c[0] == X0 + 3), key=lambda c: (c[1], -abs(c[2] - Z0 + 2))); lamp = top; p(*lamp, "sea_lantern")
    for x, z in sorted(fl):
        if z <= zlo + 1 and (x, F, z) != ch and hsh(x, F, z, 4978) < 0.8 and x != X0 + 6: p(x, F, z, ("bookshelf", "spruce_planks", "stripped_dark_oak_wood[axis=x]", "dark_oak_planks")[int(hsh(x, 2, z, 4979) * 4)])
        elif (x, F, z) not in b.v or b.v[(x, F, z)] == AIR:
            if Z0 - 4 <= z <= Z0 - 2 and x >= xw + 1 and hsh(x, 3, z, 4980) < 0.75: p(x, F, z, "cyan_carpet" if hsh(x, 4, z, 4981) < 0.7 else "light_gray_carpet")
    dx, dy, dz = P.DOOR
    for y, hf in ((dy, "lower"), (dy + 1, "upper")): p(dx, y, dz, "iron_door[facing=west,half=%s,hinge=left,open=false,powered=false]" % hf)
    # ---------------------------------------------------------------- weed: on her and round her, not over the ways in and out
    ways = [c for c, v in M.items() if v[3] == "open"]; near = lambda x, y, z, r: any(abs(x - c[0]) <= r and abs(z - c[2]) <= r and y >= c[1] - 3 for c in ways)
    nk = ng = 0
    for x in range(P.BOX[0] + 2, P.BOX[2] - 1):
        for z in range(P.BOX[1] + 2, P.BOX[3] - 1):
            ys = [y for y in range(P.FLOOR - 1, SEA) if not wa((x, y, z))]
            if not ys: continue
            y = max(ys); s_ = nm(b.now(x, y, z)); r = hsh(x, 5, z, 4982); v = vnoise3(x, 6, z, 6.0, 4983); on = (x, z) in foot
            if any(k in s_ for k in ("bars", "carpet", "fence", "leaves")) or near(x, y, z, 2) or y > 53 or nm(b.now(x, y + 1, z)) in PLANTS: continue
            if v > 0.56 and r < (0.30 if on else 0.22):
                t = min(y + 2 + int(hsh(x, 7, z, 4984) * (5 if on else 9)), 55)
                if all(b.now(x, k, z).startswith("minecraft:water") for k in range(y + 1, t + 2)):
                    for k in range(y + 1, t): p(x, k, z, "kelp_plant")
                    p(x, t, z, "kelp[age=25]"); nk += 1
            elif r < 0.40 and v > 0.3 and nm(b.now(x, y + 1, z)) == "water": p(x, y + 1, z, "seagrass"); ng += 1
    for c in floor:
        if b.v[c] == WATER and hsh(*c, 4985) < 0.10 and nm(b.now(c[0], c[1] - 1, c[2])) in ("sand", "gravel", "spruce_planks", "dark_oak_planks"): p(*c, "seagrass"); ng += 1
    connect.connect(b)
    for c in wet:
        if nm(b.v[c]) == "iron_bars": b.v[c] = b.v[c][:-1] + ",waterlogged=true]" if b.v[c].endswith("]") else "minecraft:iron_bars[waterlogged=true]"
    out = [q for q in b.v if not S.inside(*q)]
    if out: raise SystemExit("out of the box: %d %s" % (len(out), out[:5]))
    # ---------------------------------------------------------------- the points of the crew and of the two from the crates
    solid = lambda c: not wa(c) and b.now(*c) != AIR; taken = []
    def spot(s, tier):
        c = [c for c in inn if M[c][0] == s and (M[c][2] < P.D1) == (tier == 1) and all(what((c[0], c[1] + i, c[2])) in ("water", "open") and wa((c[0], c[1] + i, c[2])) for i in range(2)) and solid((c[0], c[1] - 1, c[2])) and all(wa((c[0] + i, c[1] + 1, c[2] + j)) for i in (-1, 0, 1) for j in (-1, 0, 1))]
        if not c: raise SystemExit("no place for one of the crew at s %d" % s)
        q = min(c, key=lambda c: (abs(M[c][1] + 1.5), c)); taken.append(q); return [q[0] + 0.5, q[1], q[2] + 0.5]
    crew = [spot(s, t) for s, t in ((15, 2), (18, 2), (12, 1), (21, 1), (28, 2))]; more = [spot(s, t) for s, t in ((9, 1), (26, 1))]
    # ---------------------------------------------------------------- boxes for the datapack: the inside (tiers with their air), by slabs of the keel
    def cover(C, step):
        """C as boxes: slabs of `step` along the keel, layers of y, spans of z"""
        out = []
        for s in range(0, P.LEN, step):
            for y in range(30, 56, 2):
                z = [c[2] for c in C if s <= c[0] - X0 < s + step and y <= c[1] < y + 2]
                if z:
                    ys = [c[1] for c in C if s <= c[0] - X0 < s + step and y <= c[1] < y + 2]; xs = [c[0] for c in C if s <= c[0] - X0 < s + step and y <= c[1] < y + 2]; out.append([min(xs), min(ys), min(z), max(xs), max(ys), max(z)])
        k = 0                                                                                       # the same span one over the other: one box
        while k < len(out):
            a = out[k]; m = next((o for o in out if o is not a and o[0] == a[0] and o[3] == a[3] and abs(o[2] - a[2]) <= 1 and abs(o[5] - a[5]) <= 1 and (o[1] == a[4] + 1 or a[1] == o[4] + 1)), None)
            if m: out.remove(m); a[:] = [a[0], min(a[1], m[1]), min(a[2], m[2]), a[3], max(a[4], m[4]), max(a[5], m[5])]
            else: k += 1
        return out
    dry = P.cells("dry"); inside = [c for c in M if M[c][2] < P.D2 + 0.6 and M[c][3] in ("water", "dry", "open", "door")]; bx = lambda C: [min(c[i] for c in C) for i in range(3)] + [max(c[i] for c in C) for i in range(3)]
    hull = bx(M); lobby = [c for c in dry if P.LOBBY[0] <= M[c][0] <= P.LOBBY[1]]
    pock = {n: bx(P.pocket(n)) for n in P.POCKETS}; stand = lambda C: sorted({(c[0], min(k[1] for k in C if (k[0], k[2]) == (c[0], c[2])), c[2]) for c in C if (c[0], c[1] + 1, c[2]) in C})
    ledge = sorted(c for c in lobby if M[c][0] <= P.LEDGE[1] and c[1] == F and (c[0], F + 1, c[2]) in dry)
    zb = [hull[0] - 2, hull[1] - 2, hull[2] - 2, hull[3] + 2, hull[4] + 2, hull[5] + 2]; mb = meta["mast_box"]
    meta.update(hull=hull, inside=cover(inside, 8), cabin=bx(cab), lobby=bx(lobby), pockets=pock, captain=list(P.CAPTAIN), crew=crew, more=more, door=list(P.DOOR), chest=list(ch), note=[tb[0][0] + 1.0, F + 1, tb[0][2] + 0.5], lamp=list(lamp), mid=[X0 + 17.5, 0, 0],
                zone=zb, zone_mast=[mb[0] - 1, zb[4] + 1, mb[2] - 1, mb[3] + 1, mb[4] + 2, mb[5] + 1], ash=dict(breach=[list(c) for c in stand(P.pocket("breach"))], bow=[list(c) for c in stand(P.pocket("bow"))], ledge=[list(c) for c in ledge]), kelp=nk, grass=ng, cages=CG, open=[list(c) for c in ways])
    m = min((c for c in inn if 15 <= M[c][0] <= 18 and M[c][2] > P.D1 and all((c[0] + i, c[1] + j, c[2] + k) in M and wa((c[0] + i, c[1] + j, c[2] + k)) for i in (0, 1) for j in (0, 1, 2) for k in (0, 1))), key=lambda c: abs(M[c][1])); meta["mid"] = [m[0] + 1.0, m[1], m[2] + 1.0]
    f4 = [c for c in inn if all((q := (c[0] + i, c[1] + j, c[2] + k)) in M and wa(q) for i in (0, 1) for j in range(4) for k in (0, 1))]; meta["sink"] = {}      # beside each room with air: where the captain is wholly under the water (treasury/gen/carrack/sink)
    for n, q in P.POCKETS.items(): o = (P.X0 + (q[0] + q[1]) / 2 + 0.5, 44, P.Z0 - 2); c = min(f4, key=lambda c: (math.dist((c[0] + 1, c[1], c[2] + 1), o), c)); meta["sink"][n] = [c[0] + 1.0, c[1], c[2] + 1.0]
    return b, meta


def main():
    P.checks(); b, meta = build(); b.write_placements(os.path.join(P.OUT, "carrack.txt")); json.dump(meta, open(os.path.join(P.OUT, "carrack.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("carrack: %d blocks, kelp %d, seagrass %d, the mast ends %s, %d boxes of the inside, middle %s" % (len(b.v), meta["kelp"], meta["grass"], meta["mast"], len(meta["inside"]), meta["mid"]))
    if "--blocks" in sys.argv: return
    import carrack_dp; carrack_dp.run(meta)


if __name__ == "__main__": main()
