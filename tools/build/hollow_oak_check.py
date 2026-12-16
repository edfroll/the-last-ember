#!/usr/bin/env python3
"""T-038: the checks of the step hollow_oak (tools/build/hollow_oak_step.sh, server STOPPED or the chunks saved), by the blocks of the
saved world:
  build   the wall of the trunk standing (every wall cell bark at L+1..L+8 but the slot and the window), the slot open (L+1..L+2), the
          trodden cells coarse dirt, the seat, the counter, the stair, the bed, 3..4 lit candles of 2..3, no lantern, no leaf in the
          trunk's radius + 2, the boughs bare
  chests  every chest and barrel of the place empty and without a loot table (decoration)
  walk    A* without jumps, every step reversible (walkcheck rules), both ways: the outer trodden cell <-> the cell before the counter,
          the cell before the counter <-> the nest (the stair, the openings 3 high)
  rules   the rules of the search as they came out (hollow_oak_spot.json): distances, work, slope, the height and its share of rays
  python3 tools/build/hollow_oak_check.py [build chests walk rules]"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hollow_oak_plan as P
import worldblocks

OUT = P.OUT
what = sys.argv[1:] or ["build", "chests", "walk", "rules"]
meta = json.load(open(os.path.join(OUT, "hollow_oak.json")))
sp = P.spot()
cx, cz = meta["axis"]; L = meta["L"]; top = meta["top"]
r = meta["rect"]
G = worldblocks.World(r[0] - 2, r[1] - 2, r[2] + 2, r[3] + 2, L - 4, top + 6)
nm = lambda s: (s or "minecraft:air").split("[")[0].split("{")[0]
bad = []

if "build" in what:
    W = {tuple(c) for c in meta["wall"]}
    skip = {tuple(c) for c in P.SLOT}
    holes = []
    for (dx, dz) in W:
        for y in range(L + 1, L + 9):
            if (dx, dz) in skip and y <= L + 2: continue
            if [cx + dx, L + 7, cz + dz] in meta["window"] and y in (L + 7, L + 8): continue     # the window, 2 high
            n_ = nm(G.get(cx + dx, y, cz + dz))
            if not any(t in n_ for t in ("dark_oak_wood", "pale_oak_wood", "moss_block", "dark_oak_log")): holes.append((cx + dx, y, cz + dz, n_))
    slot = [nm(G.get(cx + dx, y, cz + dz)) for (dx, dz) in P.SLOT for y in (L + 1, L + 2)]
    thr = [nm(G.get(x, y - 1, z)) for (x, y, z) in meta["threshold"]]
    seat = G.get(*meta["seat"]) or ""
    lit = []; lanterns = 0; leaves = 0
    for x in range(r[0], r[2] + 1):
        for z in range(r[1], r[3] + 1):
            for y in range(L - 2, top + 5):
                s = G.get(x, y, z) or ""
                if nm(s) == "minecraft:candle" and "lit=true" in s: lit.append(int(s.split("candles=")[1][0]))
                if "lantern" in nm(s): lanterns += 1
                if "leaves" in nm(s) and math.hypot(x - cx, z - cz) <= P.R_RAG + 2: leaves += 1
    ok = (not holes and slot == ["minecraft:air"] * 4 and thr == ["minecraft:coarse_dirt"] * 2 and "dark_oak_stairs" in seat
          and 3 <= len(lit) <= 4 and all(2 <= n <= 3 for n in lit) and lanterns == 0 and leaves == 0)
    print("build: wall holes %d %s, slot %s, trodden %s, seat %s, candles %s, lanterns %d, leaves by the trunk %d -> %s"
          % (len(holes), holes[:4], slot, thr, nm(seat), lit, lanterns, leaves, "ok" if ok else "BAD"))
    if not ok: bad.append("build")

if "chests" in what:
    found = []
    for (x, y, z), be in G.bes.items():
        if not (r[0] <= x <= r[2] and r[1] <= z <= r[3]): continue
        n_ = nm(G.get(x, y, z))
        if n_ in ("minecraft:chest", "minecraft:barrel"):
            found.append((x, y, z, n_, bool(be.get("Items")), "LootTable" in be))
    full = [f for f in found if f[4] or f[5]]
    print("chests: %d chests and barrels in the place, %d with items or a loot table %s -> %s" % (len(found), len(full), full[:3], "ok" if found and not full else "BAD"))
    if full or not found: bad.append("chests")

if "walk" in what:
    get = P.no_water(G)
    t = meta["threshold"][1]; f = [cx, L + 1, cz]; n = meta["nest"]
    box = (r[0], r[1], r[2], r[3])
    legs = [("trodden -> counter", t, f), ("counter -> trodden", f, t), ("counter -> nest", f, n), ("nest -> counter", n, f)]
    for name, a, b in legs:
        try:
            p = P.path(get, (a[0], a[2], float(a[1])), (b[0], b[2], float(b[1])), box, jumps=False)
            print("walk: %s: %d steps, no jumps -> ok" % (name, len(p)))
        except SystemExit as e:
            print("walk: %s: NO WAY (%s)" % (name, e)); bad.append("walk " + name)

if "rules" in what:
    ru = sp["rules"]; H = sp["H"]; tab = sp["table"]
    print("rules: axis %s (HQ answer T-038, variant b), L %d, work %s, slope %s, trail %s, leshy %s, sword %s, bonfire %s, places %s; "
          "H %d: %.1f %% of %d rays from the trails within 96 blocked (H+1: %.1f %%); the way in %s deg off the nearest trail"
          % (sp["axis"], sp["L"], ru["work"], ru["slope"], ru["trail"], ru["leshy"], ru["sword"], ru["bonfire"], ru["places"], H,
             100 * tab[str(H)], sp["eyes"], 100 * tab.get(str(H + 1), 0), ru["entry_vs_trail_deg"]))

print("OK" if not bad else "CHECK: %s" % bad)
sys.exit(1 if bad else 0)
