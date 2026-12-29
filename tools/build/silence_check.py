#!/usr/bin/env python3
"""T-057 checks of the place `silence` on the built world (tools/build/silence_step.sh runs it; the server stopped).
  boxes    the lines of silence_step.sh = silence_plan.boxes(); nothing south of z -913
  blocks   every block of the boxes is what the first scan had or what silence.txt says (outside of our blocks 0 changed). `live`: snow layers, ice, water and
           plants may differ (a world that has been played)
  ice      seven polynyas: thin ice of the size of the card, the ring of 2 level with it, 4..6 of water; nothing over them; sword 11 lies under one layer of ice
  powder   24..30 patches, their walls and floors solid, open sky over them, the distances of the task
  camps    a roof over the bed, the barrel with its loot, the fire out, no trail and no post of a marker inside
  field    120 shapes, 14 poles (3 broken), 8 silverfish 20 apart, no more than 8 stands a chunk
Usage: python3 tools/build/silence_check.py [live]"""
import json, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import silence_plan as P, silence_build as SB
from worldblocks import World
from silence_build import nm, Y1, Y2
ok = True; live = "live" in sys.argv; ICE = P.ICE
def say(name, bad, txt, e=()):
    global ok
    ok &= not bad; print(f"{name}: {txt}{'  <-- FAIL' if bad else ''}", *([e] if len(e) else []))
J = P.load(); M = json.load(open(os.path.join(P.OUT, "silence.json"))); boxes = P.boxes(J)
sh = open(os.path.join(P.ROOT, "tools/build/silence_step.sh")).read(); got = {n: tuple(map(int, q)) for *q, n in re.findall(r"(-?\d+) (-?\d+) (-?\d+) (-?\d+) silence_(\w+)", sh)}
names = set(re.findall(r"\$O/silence_(\w+)_pre\.bin", sh)); say("boxes", got != {k: tuple(v) for k, v in boxes.items()} or names != set(boxes) or max(b[3] for b in boxes.values()) > P.ZMAX, f"{len(boxes)} boxes, the step has {len(got)}, the snapshots {len(names)}")
want = {}
for l in open(os.path.join(P.OUT, "silence.txt")): x, y, z, s = l.rstrip("\n").split(" ", 3); want[(int(x), int(y), int(z))] = s
FIRES = [(f[2], f[4]) for f in json.load(open(os.path.join(P.OUT, "r3.json")))["bonfires"]]
now = {}; bad = []; n = far = 0; loose = ("snow", "ice", "water", "air", "short_grass", "powder_snow", "grass_block", "dirt", "frosted_ice", "campfire")
for k, b in boxes.items():
    s = SB.Before(k, b); w = now[k] = World(*b, Y1, Y2); a = np.zeros(s.a.shape, np.uint16); pal = {q: i for i, q in enumerate(s.p)}
    for (cx, sy, cz), (p, idx) in w.sec.items():
        m = np.array([pal.setdefault(q, len(pal)) for q in p], np.uint16); v = m[np.zeros(4096, np.uint16) if idx is None else idx].reshape(16, 16, 16); x, y, z = cx * 16, sy * 16, cz * 16
        xa, xb, ya, yb, za, zb = max(x, b[0]), min(x + 15, b[2]), max(y, Y1), min(y + 15, Y2), max(z, b[1]), min(z + 15, b[3])
        if xa <= xb and ya <= yb and za <= zb: a[ya - Y1:yb - Y1 + 1, za - b[1]:zb - b[1] + 1, xa - b[0]:xb - b[0] + 1] = v[ya - y:yb - y + 1, za - z:zb - z + 1, xa - x:xb - x + 1]
    inv = list(pal); dif = {(int(x) + b[0], int(y) + Y1, int(z) + b[1]): inv[a[y, z, x]] for y, z, x in np.argwhere(a != s.a)}; n += a.size
    for q, t in dif.items():
        if q in want or live and nm(t) in loose: continue
        o = s.p[s.a[q[1] - Y1, q[2] - b[1], q[0] - b[0]]]
        if live and nm(t).endswith("_leaves") and nm(o) == nm(t): far += "distance=7" in t; continue        # the game counts anew how far the leaves are from a log
        if live and (nm(t) == "light" or any(math.dist(q[::2], f) <= 9 for f in FIRES)): continue        # the light of the Ember; the datapack builds the bonfires
        bad.append((q, o, t))
say("blocks", bool(bad), f"{n} blocks of the boxes: {len(bad)} changed that are not ours" + (f", {far} leaves without a log" if live else ""), bad[:6])
def get(x, y, z):
    for k, b in boxes.items():
        if b[0] <= x <= b[2] and b[1] <= z <= b[3]: return now[k].get(x, y, z)
props = lambda s: dict(q.split("=") for q in s.split("[")[1].split("]")[0].split(",")) if "[" in s.split("{")[0] else {}
def same(a, b):
    a = a or "minecraft:air"; pa, pb = props(a), props(b); return nm(a) == nm(b) and (live and nm(b).endswith("_fence") or all(pa.get(k, v) == v for k, v in pb.items()))
bad = [(q, s, get(*q)) for q, s in want.items() if not same(get(*q), s) and not (live and nm(s) in loose)]; say("blocks", bool(bad), f"{len(want)} of ours: {len(bad)} are not there", bad[:6])
for n, h in M["holes"].items():
    x1, z1, x2, z2 = h["box"]; thin = [(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]; ring = [(x, z) for x in range(x1 - 2, x2 + 3) for z in range(z1 - 2, z2 + 3) if (x, z) not in set(thin)]
    dep = [next(k for k in range(1, 12) if nm(get(x, ICE - k, z)) != "water") for x, z in thin]; blue = sum(nm(get(x, ICE, z)) == "blue_ice" for x, z in ring); lv = any(nm(get(x, ICE + 1, z)) != "air" for x, z in thin + ring)
    b = any(nm(get(x, ICE, z)) != "ice" for x, z in thin) or any(nm(get(x, ICE, z)) not in ("packed_ice", "blue_ice") for x, z in ring) or min(dep) < 4 or max(dep) > 6 or lv or (n == "P4") != (blue == 0) or (n != "P4" and not 3 <= len(h["rays"]) <= 5)
    say("ice", b, f"{n}: {x2 - x1 + 1}x{z2 - z1 + 1}, {min(dep)}..{max(dep)} deep, {len(h['rays'])} rays of blue ice in {blue} cells")
s = M["swords"]["11"]; x0, z0 = s["x"], s["z"]; row = [(x, z) for x in range(x0 + 5, x0 + 18) for z in range(z0 - 1, z0 + 2) if nm(get(x, ICE - 1, z)) in ("andesite", "polished_andesite")]
say("ice", any(nm(get(x, ICE, z)) != "ice" or nm(get(x, ICE + 1, z)) != "air" for x, z in row) or len(row) != 35, f"sword 11: {len(row)} blocks of the blade under one layer of clear ice, {P.dbox((x0, z0), J['holes']['P5']):.1f} from P5, {math.dist((x0, z0), P.SWORDS[11]):.1f} from its point")
L = P.Land(); bad = []; lo = {}
for p in M["powder"]:
    C = {(x, z): k for x, z, k in p["cells"]}; g = p["g"]
    for (x, z), k in C.items():
        if nm(get(x, g, z)) != "powder_snow" or (k and nm(get(x, g - 1, z)) != "powder_snow") or nm(get(x, g + 1, z)) != "air": bad.append(((x, g, z), "not as planned"))
        if nm(get(x, g - (2 if k else 1), z)) in SB.SOFT + ("powder_snow",): bad.append(((x, g, z), "no floor"))
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for y in (g, g - 1)[:1 + k]:
                if nm(get(x + i, y, z + j)) in SB.SOFT: bad.append(((x + i, y, z + j), "no wall"))
    d = dict(trail=min(L.dway(x, z) for x, z in C), fire=min(P.near(q, L.fires) for q in C), camp=min(P.near(q, [(c["o"][0], c["o"][2]) for c in M["camps"].values()]) for q in C), post=min(P.near(q, L.posts + [(c[0], c[2]) for c in M["chain"]]) for q in C),
             sword=min(P.near(q, [(s["x"], s["z"]) for s in M["swords"].values()]) for q in C), ice=min(P.dbox(q, h["box"]) for q in C for h in M["holes"].values()), size=-max(max(a) - min(a) + 1 for a in zip(*C)))
    for k, v in d.items(): lo[k] = min(lo.get(k, 999), v)
w = dict(trail=4, fire=14, camp=6, post=6, sword=6, ice=8, size=-9); say("powder", bool(bad) or any(lo[k] < v for k, v in w.items()) or not 24 <= len(M["powder"]) <= 30, f"{len(M['powder'])} patches; the nearest " + ", ".join(f"{k} {v:.0f}" for k, v in lo.items()), bad[:5])
for n, c in M["camps"].items():
    g = c["o"][1]; tx, tz = c["tent"]; roof = any(nm(get(tx, y, tz)).endswith("_wool") for y in range(g + 3, g + 6)); foot = [(c["o"][0] + a, c["o"][2] + b) for u in range(-P.CU, P.CU + 1) for v in range(P.CV[0], P.CV[1] + 1) for a, b in [P.turn(c["face"], u, v)]]
    b = not roof or get(c["fire"][0], g + 1, c["fire"][1]) is None or "lit=true" in get(c["fire"][0], g + 1, c["fire"][1]) and not live or nm(get(c["barrel"][0], g + 1, c["barrel"][1])) != "barrel" or any(L.k(*q) in (2, 4, 7) for q in foot) or min(P.near(q, L.posts) for q in foot) < 3
    be = {(e["x"], e["y"], e["z"]): e for k in now for e in now[k].bes.values()}.get((c["barrel"][0], g + 1, c["barrel"][1]), {}); say("camps", b or (not live and be.get("LootTable") != "last_ember:chests/r3/common"), f"camp {n}: roof {roof}, loot {be.get('LootTable')}, {min(L.dway(*q) for q in foot):.0f} to a way")
# The camp 5: its card point (100, -1300) is a lake and no level land within 40 of it is 30 off the water. HQ, 28.12.2026: the variant A, (53, -1304), 47 from the
# point, is allowed for this camp alone; 30 off the water (29.4 to the centre of the nearest cell of the lake) and off the trail and level ground stay the rule
o = M["camps"]["5"]["o"]; c5 = dict(point=math.dist((o[0], o[2]), (100, -1300)), water=min(math.hypot(a, b) for a in range(-40, 41) for b in range(-40, 41) if L.isw(o[0] + a, o[2] + b)), trail=L.dway(o[0], o[2]))
t = [L.t(o[0] + a, o[2] + b) for u in range(-P.CU, P.CU + 1) for v in range(P.CV[0], P.CV[1] + 1) for a, b in [P.turn(M["camps"]["5"]["face"], u, v)]]
say("camps", (o[0], o[2]) != (53, -1304) or not 40 < c5["point"] < 48 or c5["water"] < 29 or c5["trail"] < 30 or max(t) - min(t) > 4, "camp 5, the variant A of HQ: " + ", ".join(f"{k} {v:.1f}" for k, v in c5.items()) + f", the ground within {max(t) - min(t)}")
F = M["field"]; bug = [tuple(q) for q in F["bugs"]]; ch = {}
for q in F["circle"] + F["stands"] + F["walkers"]: ch[(q[0] >> 4, q[2] >> 4)] = ch.get((q[0] >> 4, q[2] >> 4), 0) + 1
dd = min(math.dist(a[::2], b[::2]) for i, a in enumerate(bug) for b in bug[:i]); b = len(F["shapes"]) != 120 or len(F["poles"]) != 14 or sum(p[3] for p in F["poles"]) != 3 or len(bug) != 8 or dd < 20 or sum(ch.values()) != 60 or max(ch.values()) > 8
b |= any(nm(get(x, g + 1, z)) != "packed_ice" or nm(get(x, g + 2, z)) != "snow_block" or nm(get(x, g + 2, z + 1)) != "gray_concrete" for x, g, z in F["shapes"]) or any(nm(get(x, g, z)) != "infested_deepslate" for x, g, z in bug)
say("field", b, f"{len(F['shapes'])} shapes, {len(F['poles'])} poles, {len(bug)} silverfish at least {dd:.0f} apart, {sum(ch.values())} stands, at most {max(ch.values())} a chunk")
print("silence_check:", "OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
