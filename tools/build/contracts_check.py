#!/usr/bin/env python3
"""T-037: the checks of the step contracts (tools/build/contracts_step.sh, server STOPPED or the chunks saved), by the blocks of the
saved world:
  build   the wolf: the oak 2 x 2 over the burrow, the burrow's floor and room (2 free blocks), the miller's house still barred (the bar,
          the dark oak door), the furnace and the father's hiding place (a stripped spruce board); the Leshy: both braziers an unlit
          campfire on stone, the stumps, the root with the axe; the womb: the bank's top dry with 2 free blocks
  water   the pool: every cell water from W-3 to W (sources), every water block at W walled by water or a full block (the water stays);
          no flowing water within 6 of the pool
  snow    no snow (layers, blocks, powder) in the glade of the Leshy + its seam and in the pool's box
  walk    BFS without jumps (walkcheck rules) both ways: the wolf's bait by the mill door <-> the burrow, the bait <-> the ritual circle
          before the miller's door; the womb: the deck cell before the first gap <-> the bait spot on the bank, the deck <-> the remains
  clues   every clue point (and the bait, the circle, the remains) has a place to stand within a block of its height (2 free blocks)
  rules   the rules of the search (HQ T-037, 2-4) as they came out (contracts_spots.json): distances, work, slope
  python3 tools/build/contracts_check.py [build water snow walk rules]"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contracts_plan as P
import worldblocks
from walkcheck import surfaces, reach

OUT = P.OUT
what = sys.argv[1:] or ["build", "water", "snow", "walk", "clues", "rules"]
meta = json.load(open(os.path.join(OUT, "contracts.json")))
sp = json.load(open(os.path.join(P.ROOT, "tools/build/contracts_spots.json")))
bad = []
nm = lambda s: (s or "minecraft:air").split("[")[0].split("{")[0]
w_, l_, m_ = meta["wolf"], meta["leshy"], meta["womb"]
W = m_["W"]
wb = w_["house"]
WW = worldblocks.World(86, -512, 146, -455, 60, 100)
LB = l_["rect"]
LW = worldblocks.World(LB[0] - 40, LB[1] - 10, LB[2] + 10, LB[3] + 10, 70, 120)
px1, pz1, px2, pz2 = m_["pool"]
MW = worldblocks.World(px1 - 30, pz1 - 30, px2 + 30, pz2 + 30, W - 12, W + 20)


def free(G, x, y, z): return all(nm(G.get(x, yy, z)) in ("minecraft:air", "minecraft:cave_air", "minecraft:short_grass", "minecraft:tall_grass", "minecraft:fern", "minecraft:brown_carpet", "minecraft:leaf_litter")
                                 for yy in (y, y + 1))


if "build" in what:
    tx, tz = w_["trunk"]; F = w_["F"]
    ys = range(F + 5, w_["crown_top"] - 4)
    logs = sum(nm(WW.get(tx + dx, y, tz + dz)) == "minecraft:dark_oak_log" for dx in (0, 1) for dz in (0, 1) for y in ys)
    lx, ly, lz = w_["lair"]
    room = free(WW, lx, ly, lz) and nm(WW.get(lx, ly - 1, lz)) not in ("minecraft:air",)
    bx, by, bz = w_["bar"]
    bar = [nm(WW.get(bx, by + k, bz)) for k in (0, 1)]
    door = nm(WW.get(w_["door"][0], w_["L"] + 1, w_["door"][1]))
    fur = nm(WW.get(*w_["furnace"])); cache = nm(WW.get(w_["cache"][0], w_["cache"][1] - 1, w_["cache"][2]))
    ok_w = logs == 4 * len(ys) and room and bar == ["minecraft:spruce_planks"] * 2 and door == "minecraft:dark_oak_door" and fur == "minecraft:furnace" and cache == "minecraft:stripped_spruce_wood"
    print("build: wolf: oak %d log blocks, burrow room %s, bar %s, door %s, furnace %s, cache %s -> %s" % (logs, room, bar, door, fur, cache, "ok" if ok_w else "BAD"))
    if not ok_w: bad.append("wolf build")
    brz = []
    for (x, y, z) in l_["braziers"]:
        f = LW.get(x, y, z) or ""; s = nm(LW.get(x, y - 1, z))
        brz.append(nm(f) == "minecraft:campfire" and "lit=false" in f and s in ("minecraft:mossy_cobblestone", "minecraft:cobblestone", "minecraft:stone", "minecraft:stone_bricks", "minecraft:mossy_stone_bricks"))
    stumps = l_["stumps"]; st_ok = sum(1 for s in stumps if "log" in nm(LW.get(s[0], s[1], s[2])) or "slab" in nm(LW.get(s[0], s[1], s[2])))
    print("build: leshy: braziers %s, stumps %d of %d in place" % (brz, st_ok, len(stumps)))
    if not all(brz) or st_ok < len(stumps): bad.append("leshy build")
    nb = 0
    for (x, z) in m_["bank"]:
        top = nm(MW.get(x, W + 1, z))
        if top in ("minecraft:air", "minecraft:water") or not free(MW, x, W + 2, z): nb += 1
    print("build: womb: bank %d cells, %d not dry / no room" % (len(m_["bank"]), nb))
    if nb: bad.append("womb bank")

if "water" in what:
    holes = []; nwat = 0
    for x in range(px1, px2 + 1):
        for z in range(pz1, pz2 + 1):
            for y in range(W - 3, W + 1):
                s = MW.get(x, y, z) or ""
                if nm(s) == "minecraft:seagrass" or nm(s) == "minecraft:tall_seagrass": nwat += 1; continue    # waterlogged by itself
                if nm(s) != "minecraft:water" or "level=0" not in s: holes.append((x, y, z)); continue
                nwat += 1
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = MW.get(x + dx, W, z + dz)
                if nm(n) == "minecraft:water": continue
                if nm(n) in ("minecraft:air", "minecraft:cave_air") or "slab" in nm(n) or "stairs" in nm(n) or "sugar_cane" in nm(n): holes.append(("wall", x + dx, z + dz, nm(n)))
    flow = [(x, y, z) for x in range(px1 - 6, px2 + 7) for z in range(pz1 - 6, pz2 + 7) for y in range(W - 6, W + 3)
            if nm(MW.get(x, y, z)) == "minecraft:water" and "level=0" not in (MW.get(x, y, z) or "level=0")]
    print("water: pool %d water blocks (sources), %d holes %s, flowing water within 6: %d %s" % (nwat, len(holes), holes[:4], len(flow), flow[:4]))
    if holes or flow: bad.append("water")

if "snow" in what:
    sn = 0
    for G, (x1, z1, x2, z2), y1, y2 in ((LW, (LB[0] - 8, LB[1] - 8, LB[2] + 8, LB[3] + 8), l_["L"] - 6, l_["L"] + 30), (MW, (px1 - 6, pz1 - 6, px2 + 6, pz2 + 6), W - 6, W + 12)):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                for y in range(y1, y2):
                    if nm(G.get(x, y, z)) in ("minecraft:snow", "minecraft:snow_block", "minecraft:powder_snow"): sn += 1
    print("snow: %d blocks in the glade + seam and round the pool" % sn)
    if sn: bad.append("snow")


def stand(G, x, z, y):
    s = surfaces(G.get, x, z, int(y) - 4, int(y) + 2)
    if not s: return None
    return (x, z, min(s, key=lambda q: abs(q[0] - y))[0])


def both(G, a, b, box, y1, y2, label):
    sa, sb = stand(G, *a), stand(G, *b)
    if sa is None or sb is None: print("walk: %s: no standing place at %s" % (label, a if sa is None else b)); bad.append(label); return
    r1 = reach(G.get, sa, box, y1, y2); r2 = reach(G.get, sb, box, y1, y2)
    ok1 = any(q[:2] == sb[:2] and abs(q[2] - sb[2]) < 1 for q in r1); ok2 = any(q[:2] == sa[:2] and abs(q[2] - sa[2]) < 1 for q in r2)
    print("walk: %s: there %s, back %s (%d / %d cells)" % (label, ok1, ok2, len(r1), len(r2)))
    if not (ok1 and ok2): bad.append(label)


if "walk" in what:
    bx, by, bz = w_["bait"]; cx, cy, cz = w_["circle"]; lx, ly, lz = w_["lair"]
    both(WW, (bx, bz, by), (lx, lz, ly), (86, -512, 146, -455), 64, 98, "wolf bait <-> burrow")
    both(WW, (bx, bz, by), (cx, cz, cy), (86, -512, 146, -455), 64, 98, "wolf bait <-> circle")
    dx_, dz_ = m_["deck_cell"]; sx, sy, sz = m_["bait"]; rx, ry, rz = m_["branch_b"][1]
    mbox = (px1 - 30, pz1 - 30, px2 + 30, pz2 + 30)
    both(MW, (dx_, dz_, W + 2), (sx, sz, sy), mbox, W - 10, W + 18, "womb deck <-> bait bank")
    both(MW, (dx_, dz_, W + 2), (rx, rz, ry), mbox, W - 10, W + 18, "womb deck <-> remains")

if "clues" in what:
    pts = [("wolf", WW, p) for p in w_["clues"] + [w_["bait"], w_["circle"]]] + [("leshy", LW, p) for p in l_["clues"]] + \
          [("womb", MW, p) for p in m_["clues_main"] + m_["branch_a"] + m_["branch_b"] + [m_["bait"]]]
    nope = []
    for (k, G, (x, y, z)) in pts:
        s_ = stand(G, x, z, y)
        if s_ is None or abs(s_[2] - y) > 1.01: nope.append((k, x, y, z, s_ and s_[2]))
    print("clues: %d points, %d without a place to stand %s" % (len(pts), len(nope), nope[:5]))
    if nope: bad.append("clues")

if "rules" in what:
    w, l, m = sp["wolf"], sp["leshy"], sp["womb"]
    print("rules: wolf: bait %.1f and circle %.1f from the burrow (<= 32), circle %.1f from the bait (<= 20)"
          % (w_["lair_bait"], w_["lair_circle"], math.hypot(w_["bait"][0] - w_["circle"][0], w_["bait"][2] - w_["circle"][2])))
    if w_["lair_bait"] > 32 or w_["lair_circle"] > 32 or math.hypot(w_["bait"][0] - w_["circle"][0], w_["bait"][2] - w_["circle"][2]) > 20: bad.append("wolf rules")
    print("rules: leshy: %.1f from the Grove at %.1f deg, work %s (<= 3), slope %.3f (<= 1:3), %.1f from bonfire pads (>= 40), %.1f from a trail (35..60), place %s"
          % (l["dist"], l["angle"], l["work"], l["slope"], l["bonfire"], l["trail"], l["place"]))
    if not (70 <= l["dist"] <= 180 and l["work"][0] <= 3 and l["slope"] <= 1 / 3 and l["bonfire"] >= 40): bad.append("leshy rules")
    print("rules: womb: pool %s, %d trees, deck %d from the pool, main channel %.1f away, %d candidates" % (m["pool"], m["trees"], m["deck_dist"], m["main_dist"], m["candidates"]))

print("OK" if not bad else "CHECK: %s" % bad)
sys.exit(1 if bad else 0)
