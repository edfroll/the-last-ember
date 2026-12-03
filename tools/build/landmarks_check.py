#!/usr/bin/env python3
"""T-035: checks of the Sword in the Poplars and the Burnt Watchtower on the blocks of the saved world (server stopped or after a save):
  water      no water block (still or flowing, waterlogged blocks too) in the watchtower's place + seam (r <= 56), above y 0 (HQ T-036, 0.2:
             the stream of a natural cave at y -45 under the seam's edge is not ours)
  walk       BFS without jumps (tools/build/walkcheck.py): from the foot of the serpentine up to the door, up the stair to the platform
             and to the view step; and back down (each way separately)
  tower      the platform's feet = floor + 12, 12 steps, the lantern, the spyglass post, the parapet whole on the north
  sword      the sword 14 (9 of blade seen), the red poplar's trunk in the guard row, its crown top over the glade, 5 more poplars
  trail      the crown top and the pommel seen from a cell of the trail Refuge -> Circle of the Weepers (rays over the world's blocks,
             tools/build/cemetery_view.py); the distance from the trail to the glade
  python3 tools/build/landmarks_check.py [water walk tower sword trail]"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import landmarks_plan as P
import worldblocks
from walkcheck import surfaces, reach
ROOT = P.ROOT; OUT = P.OUT
what = sys.argv[1:] or ["water", "walk", "tower", "sword", "trail"]
M = json.load(open(os.path.join(OUT, "landmarks.json")))
ok = True


def nm(s): return (s or "minecraft:air").split("[")[0]


if "water" in what or "walk" in what or "tower" in what:
    tw = M["tower"]; Hf = tw["floor_feet"]
    WW = worldblocks.World(P.WCX - P.SEAM_R - 1, P.WCZ - P.SEAM_R - 1, P.WCX + P.SEAM_R + 1, P.WCZ + P.SEAM_R + 1, -64, Hf + 24)
if "water" in what:
    n = 0; wl = 0; ex = []
    for x in range(P.WCX - P.SEAM_R, P.WCX + P.SEAM_R + 1):
        for z in range(P.WCZ - P.SEAM_R, P.WCZ + P.SEAM_R + 1):
            if math.hypot(x - P.WCX, z - P.WCZ) > P.SEAM_R: continue
            for y in range(1, Hf + 24):
                s = WW.get(x, y, z)
                if s is None: continue
                if nm(s) in ("minecraft:water", "minecraft:bubble_column"): n += 1; ex.append((x, y, z))
                elif "waterlogged=true" in s: wl += 1; ex.append((x, y, z))
    print("water: %d water blocks, %d waterlogged in the watchtower's place + seam above y 0%s" % (n, wl, (" e.g. %s" % ex[:6]) if ex else ""))
    ok &= n == 0 and wl == 0
if "walk" in what:
    path = M["watch"]["path"]; bot = path[-1]; cx, cz = tw["c"]
    box = (P.WCX - P.SEAM_R, P.WCZ - P.SEAM_R, P.WCX + P.SEAM_R, P.WCZ + P.SEAM_R)
    sb = surfaces(WW.get, bot[0], bot[1], 40, Hf + 2)
    fb = min(sb, key=lambda q: abs(q[0] - bot[2] / 2.0))[0]
    up = reach(WW.get, (bot[0], bot[1], fb), box, 40, Hf + 24)
    vx, vz = tw["view"]; pf = tw["platform_feet"]
    goals = {"door": (cx, cz + 2, Hf), "platform": (cx, cz, pf), "view step": (vx, vz, pf + 0.5)}
    res_up = {k: any((g[0], g[1]) == (x, z) and abs(f - g[2]) < 0.01 for (x, z, f) in up) for k, g in goals.items()}
    down = reach(WW.get, (vx, vz, pf + 0.5), box, 40, Hf + 24)
    res_down = any((x, z) == (bot[0], bot[1]) and abs(f - fb) < 0.01 for (x, z, f) in down)
    # walkcheck.reach also lets a walker drop up to 3: down must be on the way up as well (the same cells reached both ways)
    print("walk: from the serpentine's foot (%d %d feet %.1f): %s; from the view step back to the foot: %s; cells reached up %d"
          % (bot[0], bot[1], fb, ", ".join("%s %s" % (k, "yes" if v else "NO") for k, v in res_up.items()), "yes" if res_down else "NO", len(up)))
    ok &= all(res_up.values()) and res_down
if "tower" in what:
    cx, cz = tw["c"]; T = tw["platform_block"]
    steps = tw["steps"]; nst = sum(1 for s in steps if "stairs" in (WW.get(s[0], s[2] - 1, s[1]) or ""))
    lan = nm(WW.get(*tw["lantern"])) == "minecraft:lantern"; fen = nm(WW.get(*tw["spyglass"])) == "minecraft:dark_oak_fence"
    north = [nm(WW.get(x, T + 1, cz - 3)) for x in range(cx - 2, cx + 3)]
    nwall = sum(1 for s in north if s == "minecraft:stone_brick_wall")
    print("tower: floor feet %d, platform feet %d (+%d), %d stair steps, lantern %s, spyglass post %s, north parapet %s"
          % (tw["floor_feet"], tw["platform_feet"], tw["platform_feet"] - tw["floor_feet"], nst, lan, fen, north))
    ok &= tw["platform_feet"] - tw["floor_feet"] == 12 and nst == 12 and lan and fen and nwall == 4
if "sword" in what or "trail" in what:
    pp = M["poplar"]; L = pp["L"]; xc, zb = pp["sword"]; tx, tz = pp["trunk"]
    WP = worldblocks.World(P.BOX_P[0], P.BOX_P[1], P.BOX_P[2], P.BOX_P[3], L - 4, L + 24)
if "sword" in what:
    col = [y for y in range(L + 1, L + 20) if any(nm(WP.get(x, y, z)) not in ("minecraft:air", "minecraft:short_grass", "minecraft:fern")
           and "poplar" not in nm(WP.get(x, y, z)) for x in range(xc - 2, xc + 3) for z in (zb, zb + 1))]
    seen = max(col) - L if col else 0
    blade = [y for y in range(L + 1, pp["guard_y"]) if nm(WP.get(xc, y, zb)) in ("minecraft:andesite", "minecraft:stone", "minecraft:brown_terracotta")
             or nm(WP.get(xc, y, zb + 1)) in ("minecraft:andesite", "minecraft:stone", "minecraft:brown_terracotta")]
    trunk_guard = nm(WP.get(tx, pp["guard_y"], tz)) == "minecraft:poplar_log"
    guard_w = sum(1 for x in range(xc - 2, xc + 3) if x != tx and "stone_brick" in nm(WP.get(x, pp["guard_y"], tz)))
    trunk = [y for y in range(L + 1, L + 20) if nm(WP.get(tx, y, tz)) == "minecraft:poplar_log"]
    leaves = [y for x in range(tx - 3, tx + 4) for z in range(tz - 3, tz + 4) for y in range(L, L + 24) if nm(WP.get(x, y, z)) == "minecraft:red_poplar_leaves"]
    others = sum(1 for t in pp["trees"] if nm(WP.get(t[0], t[1] + 1, t[2])) == "minecraft:poplar_log")
    print("sword: seen over the glade %d (blade %d), guard %d + the trunk in it %s; trunk %d..%d, crown top +%d over the glade (L %d); poplars round %d"
          % (seen, len(blade), guard_w, trunk_guard, min(trunk) - L, max(trunk) - L, max(leaves) - L, L, others))
    ok &= seen == 14 and 8 <= len(blade) <= 9 and trunk_guard and guard_w == 4 and 18 <= max(leaves) - L <= 20 and 4 <= others <= 6
if "trail" in what:
    import numpy as np
    import cemetery_view as CV
    r1j = json.load(open(os.path.join(OUT, "r1.json")))
    tr = [t for t in r1j["trails"] if t["a"] == "R" and t["b"] == 6][0]["cells"]
    near = [c for c in tr if math.hypot(c[0] - xc, c[1] - zb) <= 70]
    xs = [c[0] for c in near] + [xc]; zs = [c[1] for c in near] + [zb]
    box = (min(xs) - 2, min(zs) - 2, max(xs) + 2, max(zs) + 2)
    WT = worldblocks.World(box[0], box[1], box[2], box[3], 60, L + 30)
    def first_hit(eye, pt):
        """the first block a ray from the eye to pt hits (blocks one cannot see through: cemetery_view.CLEAR), or None"""
        e = np.array(eye, float); q = np.array(pt, float); d = q - e; n = int(np.linalg.norm(d) / 0.1)
        for k in range(3, n + 3):
            r = e + d * k / n; b = (int(np.floor(r[0])), int(np.floor(r[1])), int(np.floor(r[2])))
            s_ = WT.get(*b)
            if s_ and not CV.CLEAR.match(s_.split("[")[0]): return b, s_
        return None, None
    ctop = max(y for y in range(L, L + 24) if nm(WP.get(tx, y, tz)) == "minecraft:red_poplar_leaves")
    crown_pts = [(tx + 0.5 + dx, y + 0.5, tz + 0.5) for y in (ctop - 2, ctop - 1, ctop) for dx in (-1, 0, 1)]
    pom = (xc, pp["sword_top"], zb + 1)
    both = []; crown_n = pom_n = 0
    for (x, z) in near:
        s = surfaces(WT.get, x, z, 60, L + 20)
        if not s: continue
        f = max(s)[0]; eye = (x + 0.5, f + 1.62, z + 0.5)
        c = any(nm(first_hit(eye, p)[1]) == "minecraft:red_poplar_leaves" and abs(first_hit(eye, p)[0][0] - tx) <= 2 and abs(first_hit(eye, p)[0][2] - tz) <= 2
                and first_hit(eye, p)[0][1] >= ctop - 3 for p in crown_pts)
        h, _ = first_hit(eye, (pom[0] + 0.5, pom[1] + 0.5, pom[2] + 0.5)); p_ = h == pom
        crown_n += c; pom_n += p_
        if c and p_: both.append((x, z, f))
    dmin = min(math.hypot(max(P.GLADE[0] - c[0], 0, c[0] - P.GLADE[2]), max(P.GLADE[1] - c[1], 0, c[1] - P.GLADE[3])) for c in tr)
    best = min(both, key=lambda c: math.hypot(c[0] - xc, c[1] - zb)) if both else None
    print("trail: %d trail cells within 70 of the sword: the top of the crown seen from %d, the pommel from %d, both from %d (nearest %s); trail -> glade %.1f blocks"
          % (len(near), crown_n, pom_n, len(both), best, dmin))
    if best: json.dump(dict(cell=[best[0], best[1]], feet=best[2], n=len(both)), open(os.path.join(OUT, "landmarks_trail_view.json"), "w"))
    ok &= len(both) > 0
print("OK" if ok else "CHECK"); sys.exit(0 if ok else 1)
