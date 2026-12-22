#!/usr/bin/env python3
"""T-036: the checks of the step bands (tools/build/bands_step.sh, server STOPPED or the chunks saved), by the blocks of the saved world:
  build   the templates (camp<k>_live|gone, mill_bin_closed|open) exist, each camp shows its start state (camp 1 live: a lit campfire;
          2, 3 gone: an unlit one), the band's sign (a 5 x 5 face, polished blackstone palm on calcite) in every camp and trace,
          the containers: 1 chest (camp 1) + 2 barrels (camps 2, 3) + the barrel of trace 2's cellar, the C4 sign, the vault chest and its lock
  water   the mill's place + seam above y 60: flowing water only in the channel (the falls, the crack, the spring); outside the channel
          no water that was not there before the step; outside the place + seam no new water within 16 of the stream
  snow    no snow (layers, blocks, powder) and no spruce in the mill's place + seam
  trail   the band's footpath to camp 3 (T-036b): <= 250 cells, cut / fill <= 3, neighbouring cells <= half a block apart (and the
          junction with the T-022 trail), every cell's surface in the world as planned with 2 free blocks over it, no light in its place,
          the 3 stumps, the stake and the cloth in place
  python3 tools/build/bands_check.py [build water snow trail]"""
import json, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bands_plan as P
import worldblocks
from bands_plan import ix, NONE

ROOT = P.ROOT; OUT = P.OUT
what = sys.argv[1:] or ["build", "water", "snow", "trail"]
meta = json.load(open(os.path.join(OUT, "bands.json")))
bad = []
nm = lambda s: (s or "").split("[")[0].split("{")[0]
FREE = re.compile(r"air|carpet|short_grass|tall_grass|fern|dead_bush|leaf_litter|^minecraft:snow$|torch|flower|poppy|dandelion")
free = lambda s: s is not None and bool(FREE.search(nm(s)))


def world(box, y1, y2):
    return worldblocks.World(box[0], box[1], box[2], box[3], y1, y2)


if "build" in what:
    STR = os.path.join(ROOT, "datapack/data/last_ember/structure/bands")
    need = ["camp%d_%s.nbt" % (k, s) for k in (1, 2, 3) for s in ("live", "gone")] + ["mill_bin_closed.nbt", "mill_bin_open.nbt"]
    miss = [f for f in need if not os.path.exists(os.path.join(STR, f))]
    print("build: templates %d of %d%s" % (len(need) - len(miss), len(need), (" missing %s" % miss) if miss else ""))
    if miss: bad.append("templates")
    chests = barrels = 0
    for sid, s in sorted(meta["sites"].items()):
        r = s["rect"]; L = s["L"]
        W = world((r[0] - 8, r[1] - 8, r[2] + 8, r[3] + 8), L - 12, L + 24)
        palm = s.get("palm_cells") or s["palm"]
        ids = [nm(W.get(*c)) for c in palm]
        nb, nc = ids.count("minecraft:polished_blackstone"), ids.count("minecraft:calcite")
        ok_sign = nb >= 5 and nc >= 5 and len(palm) == 25
        for (key, c) in s["containers"]:
            b = nm(W.get(*c))
            if b == "minecraft:chest": chests += 1
            elif b == "minecraft:barrel": barrels += 1
            else: bad.append("%s %s %s" % (sid, key, b))
        fire = ""
        if s.get("k"):
            f = W.get(*s["fire"]) or ""
            want = "lit=true" if s["k"] == 1 else "lit=false"
            fire = " fire %s" % ("ok" if nm(f) == "minecraft:campfire" and want in f else "BAD " + f)
            if "BAD" in fire: bad.append("%s fire" % sid)
        pfail = []
        for p in s.get("points", []):                  # each member's point: the feet and the head free, the ground under the feet
            x, y, z = int(math.floor(p["x"])), p["y"], int(math.floor(p["z"]))
            if not (free(W.get(x, y, z)) and free(W.get(x, y + 1, z))) or free(W.get(x, y - 1, z)): pfail.append((p["kind"], x, y, z))
        if pfail: bad.append("%s points %s" % (sid, pfail))
        if s.get("points"): fire += " points %s" % ("ok" if not pfail else "BAD %s" % pfail)
        extra = ""
        if s["tpl"] == "C4":
            sg = W.get(*s["sign_at"]) or ""; sbe = str(W.be(*s["sign_at"]) or "")
            extra = " sign %s" % ("ok" if "sign" in sg and "Однорукого." in sbe else "BAD " + sg)
            if "BAD" in extra: bad.append("C4 sign")
        print("build: %-8s %s sign %s (%d palm, %d calcite)%s%s" % (sid, s["tpl"], "ok" if ok_sign else "BAD", nb, nc, fire, extra))
        if not ok_sign: bad.append("%s sign" % sid)
    print("build: containers: %d chest(s), %d barrel(s) (want 1 + 3)" % (chests, barrels))
    if (chests, barrels) != (1, 3): bad.append("containers")
    mp = meta["mill"]
    W = world((mp["chest"][0] - 2, mp["chest"][2] - 2, mp["chest"][0] + 2, mp["chest"][2] + 2), 100, 110)
    ch, lk = nm(W.get(*mp["chest"])) + " " + str(W.be(*mp["chest"]) or ""), nm(W.get(*mp["lock"]))
    print("build: the vault chest %s, the lock %s" % ("ok" if "vault/r1_mill" in ch else "BAD " + ch, lk))
    if "vault/r1_mill" not in ch or lk != "minecraft:brown_wool": bad.append("vault")

if "water" in what or "snow" in what:
    m = P.mill_plan()
    gr = m["gr"]; seam = m["seam"]
    box = P.site_box("mill")
    W = world(box, 1, 160)

if "water" in what:
    chan = {(x, z) for (x, z) in m["water"]}
    falls = {(f[1][0], f[1][2]) for f in m["falls"]} | {(f[0][0], f[0][2]) for f in m["falls"]}
    crack = (m["crack"][0], m["crack"][2])
    allow = chan | falls | {crack} | ({(m["spring"][0], m["spring"][2])} if m.get("spring") else set())
    bwat = gr["bwat"]
    # outside the place: only within 16 of the stream (the vanilla springs of the hills round flow as they like; the scan of the world
    # before the step reads flowing water as air, so they would look new)
    cx_ = np.array([c[0] for c in allow]); cz_ = np.array([c[1] for c in allow])
    near_chan = lambda x, z: bool((np.maximum(np.abs(cx_ - x), np.abs(cz_ - z)) <= 16).any())
    flowing_out, new_in, new_out, nwat = [], [], [], 0
    for z in range(box[1], box[3] + 1):
        for x in range(box[0], box[2] + 1):
            i, j = ix(gr, x, z); inside = bool(seam[i, j])
            for y in range(1, 160):
                s = W.get(x, y, z)
                if s is None: continue
                n = nm(s)
                wet = n in ("minecraft:water", "minecraft:bubble_column") or "waterlogged=true" in s
                if not wet: continue
                nwat += 1
                flowing = n == "minecraft:water" and "level=0" not in s
                if y <= 60: continue                    # the caves and aquifers deep under the ravine (bottom > 100) are not the stream's
                if inside:
                    if flowing and (x, z) not in allow: flowing_out.append((x, y, z))
                    if (x, z) not in allow and bwat[i, j] == NONE: new_in.append((x, y, z))
                elif bwat[i, j] == NONE and near_chan(x, z): new_out.append((x, y, z))
    print("water: %d wet blocks in the box; flowing outside the channel %d%s; new water in the place outside the channel %d%s; new water outside the place %d%s"
          % (nwat, len(flowing_out), (" e.g. %s" % flowing_out[:5]) if flowing_out else "", len(new_in), (" e.g. %s" % new_in[:5]) if new_in else "",
             len(new_out), (" e.g. %s" % new_out[:5]) if new_out else ""))
    if flowing_out or new_in or new_out: bad.append("water")

if "snow" in what:
    sn = sp = 0
    for z in range(box[1], box[3] + 1):
        for x in range(box[0], box[2] + 1):
            i, j = ix(gr, x, z)
            if not seam[i, j]: continue
            for y in range(60, 160):
                n = nm(W.get(x, y, z))
                if n in ("minecraft:snow", "minecraft:snow_block", "minecraft:powder_snow"): sn += 1
                elif n in ("minecraft:spruce_log", "minecraft:spruce_leaves"): sp += 1
    print("snow: %d snow, %d spruce blocks in the mill's place + seam" % (sn, sp))
    if sn or sp: bad.append("snow")

if "trail" in what:
    tm = meta["trail"]; surf = {(x, z): v for (x, z, v) in tm["surf"]}
    xs = [c[0] for c in surf]; zs = [c[1] for c in surf]
    W = world((min(xs) - 6, min(zs) - 6, max(xs) + 6, max(zs) + 6), 60, 200)
    wrong = []
    for (x, z), v in surf.items():
        y = v // 2
        top = nm(W.get(x, y + 1, z)) if v % 2 else nm(W.get(x, y, z))
        ok_ = (top.endswith("_slab") and "type=bottom" in (W.get(x, y + 1, z) or "")) if v % 2 else not free(W.get(x, y, z)) and not nm(W.get(x, y, z)).endswith("_slab")
        hy = y + 2 if v % 2 else y + 1
        if not ok_ or not free(W.get(x, hy, z)) or not free(W.get(x, hy + 1, z)): wrong.append((x, y, z, top))
    # the junction: the trail's surface at the first cell's neighbour on the trail side
    tr = {tuple(c[:2]) for t in json.load(open(os.path.join(OUT, "r1.json")))["trails"] for c in t["cells"]}
    x0, z0, v0 = tm["path"][0]
    def surf_at(x, z):
        for y in range(v0 // 2 + 4, 60, -1):             # T-040: from 4 over the first cell, not from the sky: a branch (oak_log) 9 over the trail was taken for its surface
            s = W.get(x, y, z)
            if s is None or free(s) or "leaves" in nm(s): continue
            return 2 * y - 1 if nm(s).endswith("_slab") and "type=bottom" in s else 2 * y
    jn = [abs(surf_at(x0 + a, z0 + c) - v0) for (a, c) in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x0 + a, z0 + c) not in surf and
          any(math.hypot(x0 + a - p[0], z0 + c - p[1]) <= P.TRAIL_HALF for p in tr)]
    LIGHT = re.compile(r"torch|lantern|glowstone|shroomlight|froglight|sea_lantern|jack_o_lantern|candle|light$|campfire")
    place = json.load(open(os.path.join(OUT, "camp_3_place.json")))["cells"]
    r3 = meta["sites"]["camp_3"]["rect"]
    lights = [(x, y, z) for (x, z) in place if not (r3[0] - 6 <= x <= r3[2] + 6 and r3[1] - 6 <= z <= r3[3] + 6)
              for y in range(60, 200) if W.get(x, y, z) and LIGHT.search(nm(W.get(x, y, z)))]
    props = [("stump", c, "stripped_") for c in tm["stumps"]] + [(k, tm["traces"][k], {"stake": "fence", "cloth": "carpet"}[k]) for k in ("stake", "cloth") if k in tm["traces"]]
    pbad = [(k, c) for (k, c, want) in props if want not in nm(W.get(*c))]
    print("trail: %d cells (strip %d), cut %d / fill %d, steps %d (half blocks), junction %s, surface wrong %d%s, light %d, stumps %d, traces %s%s"
          % (tm["length"], len(surf), tm["cut"], tm["fill"], tm["steps"], jn, len(wrong), (" e.g. %s" % wrong[:4]) if wrong else "", len(lights),
             len(tm["stumps"]), sorted(tm["traces"]), (" missing %s" % pbad) if pbad else ""))
    if tm["length"] > 250 or tm["cut"] < -3 or tm["fill"] > 3 or tm["steps"] > 1 or not jn or max(jn) > 1 or wrong or lights or pbad or len(tm["stumps"]) < 2 or len(tm["traces"]) < 3:
        bad.append("trail")

print("OK" if not bad else "CHECK FAILED: %s" % "; ".join(bad))
sys.exit(1 if bad else 0)
