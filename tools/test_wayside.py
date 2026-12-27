#!/usr/bin/env python3
"""T-052 checks on the built world (world_cache.py redo wayside, tools/build/rebuild.sh --start-only): the two lairs and the three traps on the roads of Р2.
Clients Cam and Cam2 in the game (real keys and clicks through the dev agent), the difficulty normal. The points: server/build/r2/wayside.json; the
scores: tools/build/wayside_dp.py. The parts change one world: one process at a time. The live fights: tools/build/wayside_fight.py; the bot: wayside_walk.sh.
Usage: python3 tools/test_wayside.py [part ...]     the parts: GROUPS at the end of this file"""
import json, math, os, random, re, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools"))
import test_path_traps as pt
from test_path_traps import R, tc, tm, passed, pos, wait, count, sc, nbt, hp, tpp, look_at, load_at, unload_at
M = json.load(open(os.path.join(ROOT, "server/build/r2/wayside.json"), encoding="utf-8")); L = {k: M[k] for k in "fh"}; F, H = L["f"], L["h"]; ok = bad = 0
OWN = {"f": "@e[type=minecraft:creeper,tag=le.tr_fown,limit=1]", "h": "@e[type=minecraft:shulker,tag=le.tr_hown,limit=1]"}; W, S = OWN["f"], OWN["h"]
EMP = "@e[type=minecraft:shulker,tag=le.tr_hemp]"; BASE = {"f": (110, 35), "h": (100, 30)}; BOTH = ("Cam", "Cam2")
FAR = (-762.5, 72.1, -290.5); FARH = (-1116.5, 69.1, 211.5)          # on the ground, the lair still loaded
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def st(k, v): R(f"scoreboard players set #{k} le.tr {v}")
def g(k): return sc("#" + k)
def blk(q, b): return passed("execute if block %d %d %d %s" % (*[math.floor(v) for v in q[:3]], b))
def fn(k, f): return R(f"execute as {OWN[k]} at @s run function last_ember:treasury/gen/lair_{k}/{f}")
def troph(p): m = re.search(r"Found (\d+)", R(f'clear {p} minecraft:nautilus_shell[minecraft:custom_data~{{le_trophy:"r2"}}] 0')); return int(m.group(1)) if m else 0
def away(*who): [tpp(p, *FAR) for p in who or BOTH]
def awayh(*who): [tpp(p, *FARH) for p in who or BOTH]
def safe(*who): [(R(f"effect give {p} minecraft:resistance infinite 4 true"), R(f"effect give {p} minecraft:regeneration infinite 4 true")) for p in who or BOTH]
def bare(*who): [(R(f"effect clear {p} minecraft:resistance"), R(f"effect clear {p} minecraft:regeneration"), R(f"effect clear {p} minecraft:saturation")) for p in who or BOTH]
def full(*who):
    for p in who or BOTH: R(f"effect give {p} minecraft:instant_health 1 10 true")
    return all(wait(lambda: (hp(p) or 0) >= 19.5, 4, 0.1) for p in who or BOTH)
def low(who, t):
    m = {p: 99 for p in who}; t0 = time.time()
    while time.time() - t0 < t:
        for p in who: h = hp(p); m[p] = min(m[p], 99 if h is None else h)
    return m
def reset(*ks):
    for k in ks or "fh":
        m = L[k]; at = [(m["centre"][0], m["centre"][1]), (m["lock"][0], m["lock"][2]), (m["bed"][0], m["bed"][2]), (m["roots"][-1][0], m["roots"][-1][2])]
        [load_at(*q) for q in at]; R(f"function last_ember:treasury/gen/lair_{k}/reset"); time.sleep(0.2); [unload_at(*q) for q in at]
    R("kill @e[type=minecraft:item]"); R("kill @e[type=minecraft:experience_orb]")
def stage(race=1, prot=True):
    pt.stage(diff="normal", prot=prot, race=race); [tc.setc(race if p == "Cam" else 1, 4, 0, p) for p in BOTH]; [R(f"clear {p}") for p in BOTH]; st("lair_hold", 0); R("kill @e[tag=t.z]")
def begin(k, two=False, prot=True):
    """a fight just started, the players off in the middle of the cavity"""
    stage(prot=prot); awayh() if k == "h" else away(); reset(k); time.sleep(1.2); tpp("Cam", *spot(k, 0)); (tpp("Cam2", *spot(k, 1)) if two else None)
    if not wait(lambda: g(k + ".st") == 1, 12, 0.1): print("     did not wake:", g(k + ".st"), pos("Cam"), count(OWN[k]))
def end(k): (awayh if k == "h" else away)(); wait(lambda: g(k + ".st") != 1, 15); reset(k)
def spot(k, i): return ((-737.5, 60, -228.5), (-763.5, 60, -228.5))[i] if k == "f" else ((-1104.5, 61, 172.5), (-1101.5, 61, 172.5))[i]
def put(x, z, yaw=0): R(f"tp {W} {x} 60 {z} {yaw} 0")
def still(x, z):
    """the Wick at (x, z), walking stopped: no wind-up of its own for the moment"""
    fn("f", "walk"); R(f"data merge entity {W} {{NoAI:1b}}"); put(x, z); st("f.lone", -100000)
def gt(): return tc.num(R("time query gametime"), r"(\d+)")

# ---------------------------------------------------------------- the place
def script(name, *a): r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build", name), *a], capture_output=True, text=True); print("\n".join("     " + l for l in r.stdout.strip().splitlines()[-14:])); return r
def t_build():
    away(); reset(); R("save-all flush"); time.sleep(3); r = script("wayside_check.py"); chk("wayside_check.py on the saved world", r.returncode == 0, r.stdout[-400:] + r.stderr[-400:])
def t_plan(): r = script("wayside_plan.py"); chk("the points: distances, signs, pads, trails (wayside_plan.py)", r.returncode == 0, r.stdout[-400:] + r.stderr[-400:])
def cover(k): m = L[k]; return all(blk((x, m["s"], z), "minecraft:rooted_dirt") for x, z in m["hole"]) and all(blk(d, d[3].split("[")[0]) for d in m["pit_deco"])
def t_pit():
    stage()
    for k in "fh":
        m = L[k]; (awayh if k == "h" else away)(); reset(k); st("lair_hold", 1); c = m["centre"]; tpp("Cam", c[0] + .5, m["s"] + 1, c[1] + 5.5); time.sleep(3); chk(f"lair {k}: the cover and the litter over it", cover(k)); bare("Cam"); full("Cam"); time.sleep(1.3); R("damage Cam 13 minecraft:generic"); time.sleep(.3); h0 = hp("Cam")
        tpp("Cam", c[0] + .5, m["s"] + 1, c[1] + .5); t0 = time.time(); gone = wait(lambda: blk((c[0], m["s"], c[1]), "minecraft:air"), 3, .05); dt = time.time() - t0; fell = wait(lambda: (pos("Cam") or [0, 999])[1] < m["floor"] + 1.6, 5, .1); time.sleep(.5); h1 = hp("Cam")
        chk(f"lair {k}: the cover gone in {dt:.1f} s, Cam down; health {h0:.0f} -> {h1:.1f} (>= 2)", gone and fell and dt < 1.5 and h1 >= 2); chk("   no litter dropped", count("@e[type=minecraft:item,x=%d,y=%d,z=%d,distance=..6]" % (c[0], m["s"], c[1])) == 0); safe("Cam"); (awayh if k == "h" else away)("Cam"); time.sleep(1)
        st(f"ws_pit_{k}_t", 1209); load_at(*c); chk("   nobody below: the cover and the litter back", wait(lambda: cover(k), 6)); unload_at(*c)
    st("lair_hold", 0)
def t_fall():
    stage(); st("lair_hold", 1)
    for k in "fh":
        m = L[k]; c = m["centre"]; tpp("Cam", c[0] + .5, m["s"] + 1, c[1] + 5.5); reset(k); bare("Cam"); time.sleep(4); full("Cam"); time.sleep(1); h0 = hp("Cam"); tpp("Cam", c[0] + .5, m["s"] + 1, c[1] + .5); h = low(["Cam"], 5)["Cam"]; q = pos("Cam")
        chk(f"lair {k}: the fall of {m['s'] + 1 - m['floor']}: {h0:.0f} -> {h:.1f} (4 at most), on the floor", h0 - h <= 4.01 and q[1] < m["floor"] + 2.1, q); safe("Cam")
    st("lair_hold", 0); away(); reset()

# ---------------------------------------------------------------- the Wick
def in_sight():
    """a place on the floor 6..9 from the Wick with no pillar (3x3, a block to spare) on the line between them: it goes only to one it sees"""
    x, _, z = pos(W); b = F["floor_box"]; free = lambda X, Z: all(not (abs(x + (X - x) * t / 60 - a - .5) < 2.5 and abs(z + (Z - z) * t / 60 - c - .5) < 2.5) for a, c in F["pillars"] for t in range(8, 61))
    C = [(X + .5, 60, Z + .5) for X in range(b[0] + 2, b[3] - 1) for Z in range(b[2] + 2, b[5] - 1) if 6 <= math.hypot(X + .5 - x, Z + .5 - z) <= 9 and free(X + .5, Z + .5)]; return min(C, key=lambda c: abs(c[0] + 750) + abs(c[2] + 228))
def t_fuse():
    begin("f"); chk("it is awake: 110 + 35, its name shown", abs(hp(W) - 645) < 1 and "1b" in nbt(W, "CustomNameVisible")); chk("the walk: the speed x1.1, the size x1.4", "0.275" in R(f"attribute {W} minecraft:movement_speed base get") and "1.4" in R(f"attribute {W} minecraft:scale base get"))
    q = in_sight(); tpp("Cam", *q); a = pos(W); time.sleep(3); b = pos(W); chk("it walks to the player it sees by itself", math.dist(a, b) > 1 or g("f.winds") > 0, (q, a, b)); tpp("Cam", *spot("f", 1)); time.sleep(.3); wait(lambda: g("f.ph") == 0, 9, .05); still(-750.5, -228.5); tpp("Cam", -744.5, 60, -228.5); time.sleep(1); n = g("f.winds"); R(f"data merge entity {W} {{NoAI:0b}}"); st("f.ph", 0); w = wait(lambda: g("f.winds") > n, 12, .02); t0 = gt(); d = math.dist(pos(W)[::2], pos("Cam")[::2])
    chk(f"within 3.5 ({d:.1f}) it stops and hisses: NoAI, ignited", w and 2.4 < d < 4 and "1b" in nbt(W, "NoAI") and "1b" in nbt(W, "ignited")); n = g("f.blasts"); wait(lambda: g("f.blasts") > n, 4, .02); t1 = gt(); chk(f"the blast {t1 - t0} ticks later (30)", 26 <= t1 - t0 <= 33); chk("   a new creeper: one only, not ignited, NoAI (empty)", count("@e[type=minecraft:creeper,tag=le.tr_fown]") == 1 and "1b" not in nbt(W, "ignited") and "1b" in nbt(W, "NoAI") and g("f.ph") == 2)
    p, ig = pos("Cam"), 0; tpp("Cam", pos(W)[0] + 1.6, 60, pos(W)[2])
    while g("f.ph") == 2: ig += "1b" in nbt(W, "ignited")
    t2 = gt(); chk(f"Cam beside it all the while: empty {t2 - t1} ticks (80), never lit", 76 <= t2 - t1 <= 84 and ig == 0)
    tpp("Cam", *spot("f", 1)); time.sleep(.3); wait(lambda: g("f.ph") == 0, 9, .05); still(-750.5, -228.5); time.sleep(.2); fn("f", "wind"); wait(lambda: g("f.ph") == 2, 4, .05); time.sleep(.5); R("item replace entity Cam weapon.mainhand with minecraft:flint_and_steel"); n, q = g("f.winds"), pos(W); tpp("Cam", q[0] + 2, 60, q[2]); time.sleep(.6); look_at("Cam", q[0], 61.2, q[2]); time.sleep(.3); tc.act("Cam", "!use"); w = wait(lambda: g("f.winds") > n and g("f.ph") == 1, 2, .02); t0 = gt() - g("f.wt"); b = g("f.blasts"); wait(lambda: g("f.blasts") > b, 4, .02); t1 = gt()
    chk(f"a real flint on the empty one: our wind-up at once, the blast {t1 - t0} ticks later", w and 25 <= t1 - t0 <= 33); tpp("Cam", *spot("f", 1)); time.sleep(.5); still(-750.5, -228.5); time.sleep(.3); n = g("f.winds"); R(f"data merge entity {W} {{ignited:1b}}"); chk("lit while it walks, nobody near: our wind-up", wait(lambda: g("f.winds") == n + 1 and g("f.ph") == 1, 1.5, .05)); wait(lambda: g("f.ph") == 0, 9)
    st("f.lone", 0); tpp("Cam", *spot("f", 0)); tpp("Cam2", *spot("f", 1)); [R(f"execute as Cam at @s run summon minecraft:cat ~{i} ~ ~1 {{Tags:[\"t.z\"],PersistenceRequired:1b}}") for i in (0, 1)]; R("execute as @e[type=minecraft:cat,tag=t.z] run data modify entity @s Owner set from entity Cam UUID"); n = g("f.blasts"); chk("two tamed cats beside Cam: it keeps off, and still blasts", wait(lambda: g("f.blasts") >= n + 2, 45, .5), g("f.blasts") - n); R("tp @e[type=minecraft:cat,tag=t.z] ~ -300 ~"); end("f")
def blast_at(d, wick=(-750.5, -228.5), prep=None):
    """the lowest health of Cam, standing d east of the Wick, after its blast"""
    wait(lambda: g("f.ph") == 0, 9, .05); still(*wick); tpp("Cam", wick[0] + d, 60, wick[1], 90); full("Cam"); time.sleep(.4); fn("f", "wind"); (prep() if prep else None); b = g("f.blasts"); wait(lambda: g("f.blasts") > b, 4, .02); h = low(["Cam"], 1.2)["Cam"]; return h
def t_blast():
    begin("f"); bare("Cam"); st("f.half10", -99999)
    for d, dmg in ((1.5, 14), (2.9, 14), (4.5, 10), (6.5, 5), (7.6, 0)):
        x0 = -750.5 + d; h = blast_at(d); q = max((pos("Cam") for _ in range(6) if not time.sleep(.15)), key=lambda p: p[0]); chk(f"{d} away: {20 - h:.1f} ({dmg}); thrown {q[0] - x0:.1f}", abs(20 - h - dmg) < .6 and (q[0] - x0 > 2.5 if dmg and d < 7 else q[0] - x0 < .5), (h, q))
    r = script("wayside_check.py") if False else None; b = R("execute positioned -765 59 -243 run clone -765 59 -243 -736 66 -214 -765 59 -243 filtered minecraft:fire force"); chk("no fire, no hole in the floor under it", "No blocks" in b and all(not blk((x, 59, z), "minecraft:air") for x in range(-753, -748) for z in range(-231, -226)), b); chk("nothing on the ground (no gunpowder, no blocks)", count("@e[type=minecraft:item,x=-750,y=60,z=-228,distance=..24]") == 0); end("f")
def t_cover():
    begin("f", True); bare(); wait(lambda: g("f.ph") == 0, 9); still(-748.5, -224.2); tpp("Cam", -748.5, 60, -218.4); tpp("Cam2", -751.7, 60, -224.2); full(); time.sleep(.3); m = g("f.missed"); fn("f", "wind"); p0 = pos("Cam"); b = g("f.blasts"); wait(lambda: g("f.blasts") > b, 4, .02); h = low(BOTH, 1.5); p1 = pos("Cam")
    chk(f"Cam behind the pillar unhurt ({h['Cam']:.0f}) and not thrown; Cam2 beside it in the open: {20 - h['Cam2']:.1f}", h["Cam"] >= 19.5 and math.dist(p0, p1) < .4 and 9 <= 20 - h["Cam2"] <= 14.5 and g("f.missed") > m, (h, p0, p1)); end("f")
def t_shield():
    begin("f"); bare("Cam"); R("item replace entity Cam weapon.offhand with minecraft:shield"); st("f.half10", -99999)
    h = blast_at(2.5, prep=lambda: tc.act("Cam", "!use_on")); chk(f"a raised shield that faces it: {20 - h:.1f}", h >= 19.5)
    def back(): tpp("Cam", -748, 60, -228.5, -90); tc.act("Cam", "!use_on")
    tc.act("Cam", "!use_off"); h = blast_at(2.5, prep=back); tc.act("Cam", "!use_off"); chk(f"the shield turned away: {20 - h:.1f} (14)", abs(20 - h - 14) < .6); end("f")
def t_empty():
    begin("f"); st("f.half10", -99999); wait(lambda: g("f.ph") == 0, 9); still(-750.5, -228.5); time.sleep(.3)
    def blow(d): h0 = hp(W); R(f"damage {W} {d} minecraft:player_attack by Cam"); time.sleep(.6); return h0 - hp(W)
    a = blow(10); fn("f", "wind"); time.sleep(.3); b = blow(10); wait(lambda: g("f.ph") == 2, 4, .05); time.sleep(.2); c = blow(10); d = blow(10); wait(lambda: g("f.ph") == 0, 6, .05); time.sleep(.2); e = blow(10); chk(f"a blow of 10: walking {a:.1f}, in the wind-up {b:.1f}, empty {c:.1f} and {d:.1f} (15), walking again {e:.1f}", [round(v) for v in (a, b, c, d, e)] == [10, 10, 15, 15, 10]); end("f")
def t_charged():
    begin("f"); wait(lambda: g("f.ph") == 0, 9); still(-750.5, -228.5); R(f"damage {W} 80 minecraft:player_attack by Cam"); time.sleep(.5); chk("below half: charged", g("f.low") == 1 and "1b" in nbt(W, "powered"))
    for i in (1, 2):
        wait(lambda: g("f.ph") == 0, 9, .05); still(-750.5, -228.5); b = g("f.blasts"); fn("f", "wind"); wait(lambda: g("f.blasts") == b + 1, 4, .01); t0 = gt(); n1 = "1b" in nbt(W, "powered"); wait(lambda: g("f.blasts") == b + 2, 3, .01); t1 = gt(); time.sleep(.2); chk(f"round {i}: two blasts in a row, {t1 - t0} ticks apart (20), charged through both, then empty", 17 <= t1 - t0 <= 23 and n1 and "1b" in nbt(W, "powered") and g("f.ph") == 2 and count("@e[type=minecraft:creeper,tag=le.tr_fown]") == 1); time.sleep(3); chk("   not a third", g("f.blasts") == b + 2)
    end("f")
def t_hold():
    begin("f"); wait(lambda: g("f.ph") == 0, 9); still(-750.5, -228.5); st("f.lone", 0); n, t0 = g("f.winds"), gt(); wait(lambda: g("f.winds") > n, 15, .05); t1 = gt(); chk(f"nobody within 3.5: the wind-up after {t1 - t0} ticks (240)", 236 <= t1 - t0 <= 246); end("f")

# ---------------------------------------------------------------- the Hermit
def homes(sel): return sorted(int(v) for v in re.findall(r"tri: (\d)", "")) if False else [i for i in range(1, 6) if passed(f"execute if entity {sel[:-1]},scores={{le.tri={i}}}]")]
SH = "@e[type=minecraft:shulker,tag=le.tr_hs]"; SX = lambda i: H["shells"][i - 1]
def crack(i, n=3, real=False):
    q = SX(i); s = "@e[type=minecraft:shulker,tag=le.tr_hemp,scores={le.tri=%d},limit=1]" % i
    for _ in range(n): R(f"damage {s} 3 minecraft:player_attack by Cam"); time.sleep(.65)
def t_shells():
    stage(); awayh(); reset("h"); time.sleep(1.5); tpp("Cam", -1104.5, 61, 172.5); st("lair_hold", 1); R("gamemode spectator Cam"); time.sleep(2); chk("five shells: one is he, four empty, each on its place", count(SH) == 5 and count(EMP) == 4 and count(S) == 1 and homes(SH) == [1, 2, 3, 4, 5])
    data = [re.sub(r"UUID: \[I;[^\]]*\]|Pos: \[[^\]]*\]|(Air|Rotation|PortalCooldown): [^,}]*,?|Tags: \[[^\]]*\]", "", R("data get entity @e[type=minecraft:shulker,tag=le.trh%d,limit=1]" % i).split("data:", 1)[-1]) for i in range(1, 6)]; vis = lambda d: tuple(re.findall(r"(Color|Peek|AttachFace|NoAI|Silent|CustomNameVisible): ([^,}]*)", d)); chk("asleep they look the same: the colour, closed, silent, no name", len(set(tuple(sorted(vis(d))) for d in data)) == 1 and not any("CustomName" in d for d in data), [vis(d) for d in data])
    seen = set()
    for _ in range(14): R("function last_ember:treasury/gen/lair_h/summon"); seen.add(homes(S[:-9] + "]")[0]); time.sleep(.15)
    for _ in range(40):          # (T-053: from the shells 2 and 5 Cam's place is 16 blocks off, the edge of what a shulker sees: he would not shoot from there)
        if homes(S[:-9] + "]")[0] in (1, 3, 4): break
        R("function last_ember:treasury/gen/lair_h/summon"); time.sleep(.15)
    chk(f"he sleeps in any of them ({sorted(seen)} in 14)", len(seen) >= 3); R("gamemode survival Cam"); st("lair_hold", 0); wait(lambda: g("h.st") == 1, 5, .05); p2 = g("h.ph"); wait(lambda: g("h.ph") == 0, 3, .02); chk("awake: the hint, then open: 100 + 30, the name", p2 == 2 and abs(hp(S) - 630) < 1 and "Отшельник" in nbt(S, "CustomName")); chk("he shoots", wait(lambda: count("@e[type=minecraft:shulker_bullet]") > 0, 12, .2)); R("effect clear Cam"); R("effect give Cam minecraft:regeneration infinite 4 true")
    chk("a bullet lifts Cam", wait(lambda: passed("execute if entity @e[type=minecraft:player,name=Cam,predicate=last_ember:wayside/lifted]") or "levitation" in R("data get entity Cam active_effects"), 25, .05)); time.sleep(.4); e = R("data get entity Cam active_effects"); m = re.search(r'duration: (\d+)[^}]*levitation|levitation[^}]*duration: (\d+)', e); v = int(next(x for x in m.groups() if x)) if m else -1; chk(f"for 4 s at most (left {v} ticks)", 0 < v <= 80, e); safe("Cam"); end("h")
def dist_best():
    """by the positions of the players: the whole empty shell whose nearest player is the farthest"""
    P = [pos(p) for p in BOTH]; b = H["floor_box"]; P = [p for p in P if p and b[0] - 2 <= p[0] <= b[3] + 3 and b[2] - 2 <= p[2] <= b[5] + 3 and b[1] - 2 < p[1] < b[4] + 3]; D = {i: min(math.dist((SX(i)[0] + .5, SX(i)[1], SX(i)[2] + .5), p) for p in P) for i in homes(EMP)}; return D
def t_swap():
    begin("h", True); wait(lambda: g("h.ph") == 0, 4, .05); fb = H["floor_box"]; good, left, R_ = 0, 0, random.Random(52); FR = [(x, z) for x in range(fb[0] + 2, fb[3] - 1) for z in range(fb[2] + 6, fb[5] - 1) if not any(abs(x - a) <= 2 and abs(z - c) <= 2 for a, c in H["pillars"]) and not any(abs(x - q[0]) <= 1 and abs(z - q[2]) <= 1 for q in H["shells"])]
    for n in range(20):
        if n == 8: crack(homes(EMP)[0])
        if n == 14: crack(homes(EMP)[0])
        [R(f"effect clear {p} minecraft:levitation") for p in BOTH]; [tpp(p, x + .5, 61, z + .5) for p, (x, z) in zip(BOTH, R_.sample(FR, 2))]; wait(lambda: g("h.ph") == 0, 4, .05); h0, a, mv = hp(S), homes(S[:-9] + "]")[0], g("h.moves"); st("h.mv", 1); wait(lambda: g("h.ph") == 1, 2, .02); time.sleep(.45); D = dist_best(); full = set(homes(EMP)); wait(lambda: g("h.moves") > mv, 3, .02); b = homes(S[:-9] + "]")[0]; best = max(D.values()); hit = b in full and D.get(b, 0) >= best - 1.2 and b != a; good += hit; left += passed("execute if entity @e[type=minecraft:shulker,tag=le.tr_hemp,scores={le.tri=%d}]" % a) and abs(hp(S) - h0) < 21
        if not hit: print("     move", n, a, "->", b, {k: round(v, 1) for k, v in D.items()})
    chk(f"20 moves: {good} into a whole empty shell, the farthest from the players; an empty one stays behind, his health with him ({left})", good == 20 and left == 20); chk("two broken on the way: three shells left, nothing new", count(SH) == 3 and count(S) == 1, count(SH))
    wait(lambda: g("h.ph") == 0, 4); mv = g("h.moves"); t0 = gt(); wait(lambda: g("h.moves") > mv, 16, .05); t1 = gt(); chk(f"by itself every {t1 - t0} ticks (240 open + 20 closing)", 245 <= t1 - t0 <= 275); wait(lambda: g("h.ph") == 0, 4, .05); time.sleep(.5); mv = g("h.moves"); arm = lambda: tc.num(R(f"attribute {S} minecraft:armor get"), r"(-?[\d.]+)$"); wait(lambda: arm() == 0, 10, .05); st("h.mv", 240); R(f"damage {S} 26 minecraft:player_attack by Cam"); chk("26 lost while he is open: he shuts at once", wait(lambda: g("h.ph") == 1, 1, .02)); a0 = arm(); chk(f"shut he has the armour of a closed shulker ({a0})", a0 >= 20); wait(lambda: g("h.ph") == 0, 4, .05); time.sleep(1); a1 = arm(); print("     open: the armour", a1, "Peek", nbt(S, "Peek")); end("h")
def aim(p, i): q = SX(i); return q[0] + .5, q[1] + .6, q[2] + .5
def t_smash():
    begin("h"); wait(lambda: g("h.ph") == 0, 4, .05); e = homes(EMP); i = max(e, key=lambda j: math.dist(SX(j), (-1104, 61, 172))); q = SX(i); R("item replace entity Cam weapon.mainhand with minecraft:iron_sword"); n = g("h.cracks"); st("h.mv", 4000); sel = "@e[type=minecraft:shulker,scores={le.tri=%d},tag=le.tr_hs]" % i; side = 2 if q[0] < -1104 else -2
    def stand(): R("effect clear Cam minecraft:levitation"); tpp("Cam", q[0] + .5 + side, 61, q[2] + .5); time.sleep(.25); look_at("Cam", *aim("Cam", i)); time.sleep(.15)
    c = 0
    for _ in range(8):
        if count(sel) == 0: break
        stand(); st("h.mv", 4000); tc.act("Cam", "!hit"); time.sleep(.5); c += 1
        if c == 2: chk("after two real blows it stands", count(sel) == 1, (g("h.cracks") - n))
    chk(f"three real blows of a sword break it ({g('h.cracks') - n} blows counted)", count(sel) == 0 and g("h.cracks") - n == 3, c); e = homes(EMP); i = e[0]; q = SX(i); n = g("h.cracks")
    for _ in range(4): R("execute positioned %s %s %s run summon minecraft:arrow ~ ~1.6 ~ {Motion:[0d,-1.5d,0d],damage:4d,Tags:[\"t.z\"]}" % aim("Cam", i)); time.sleep(.3); R("execute as @e[type=minecraft:arrow,tag=t.z] run data modify entity @s Owner set from entity Cam UUID")
    chk("four arrows do nothing to an empty shell", g("h.cracks") == n and count(EMP) == len(e)); R("kill @e[tag=t.z]"); chk("no shell on the ground", count("@e[type=minecraft:item,x=-1104,y=61,z=172,distance=..30]") == 0); end("h"); time.sleep(1); tpp("Cam", -1104.5, 90, 172.5); R("gamemode spectator Cam"); time.sleep(2); chk("asleep again: all five", count(SH) == 5 and count(EMP) == 4); R("gamemode survival Cam"); awayh()
def t_naked():
    begin("h"); wait(lambda: g("h.ph") == 0, 4, .05)
    for i in homes(EMP): crack(i)
    chk("no empty shell left: bare", count(EMP) == 0 and wait(lambda: g("h.naked") == 1, 5)); wait(lambda: g("h.ph") == 0, 4); R("gamemode spectator Cam2"); tpp("Cam2", -1104.5, 64, 172.5); time.sleep(1); h0 = hp(S); R(f"damage {S} 10 minecraft:player_attack by Cam"); time.sleep(.7); d1 = h0 - hp(S); R(f"damage {S} 10 minecraft:player_attack by Cam"); time.sleep(.7); d2 = h0 - hp(S) - d1; chk(f"a blow of 10 costs him {d1:.1f}, {d2:.1f} (15)", abs(d1 - 15) < .6 and abs(d2 - 15) < .6)
    tpp("Cam", -1117.5, 61, 186.5); op = 0
    for _ in range(40): op += "100b" in nbt(S, "Peek"); time.sleep(.1)
    chk(f"he stays open whether he sees anybody or not ({op} of 40)", op >= 38); mv = g("h.moves"); R(f"damage {S} 30 minecraft:player_attack by Cam"); time.sleep(2); chk("he does not shut or move any more", g("h.moves") == mv and g("h.ph") == 0); R("gamemode survival Cam2"); end("h")
def t_split():
    begin("h", True); wait(lambda: g("h.ph") == 0, 4, .05); hits, okh = 0, 0
    for n in range(20):
        wait(lambda: g("h.ph") == 0, 4, .05); st("h.mv", 4000); st("h.l0", 0); i = homes(S[:-9] + "]")[0]; q = SX(i); R(f"data merge entity {S} {{Peek:100b}}"); h0 = hp(S); R("execute positioned %s %s %s run summon minecraft:shulker_bullet ~ ~2.6 ~ {Motion:[0d,-0.6d,0d],Tags:[\"t.b\"]}" % (q[0] + .5, q[1] + .6, q[2] + .5)); time.sleep(.6); hits += hp(S) < h0 - .1; p = pos(S); okh += math.dist(p, (q[0] + .5, q[1], q[2] + .5)) < .3 and count(SH) == 5 and count("@e[type=minecraft:shulker,tag=!le.tr_hs,x=-1120,y=58,z=157,dx=32,dy=12,dz=32]") == 0
    chk(f"20 bullets into the open one: {hits} hits, he stays in his shell, no other shulker ({okh})", hits >= 15 and okh == 20); [tpp(p, *spot("h", i)) for i, p in enumerate(BOTH)]; st("h.mv", 200); t0 = time.time(); w = 0; b0 = g("h.back")
    while time.time() - t0 < 60:
        c, e = count(SH), count(EMP); w += c != 5 or count("@e[type=minecraft:shulker,x=-1120,y=58,z=157,dx=32,dy=12,dz=32]") != 5; [R(f"effect clear {p} minecraft:levitation") for p in BOTH]; time.sleep(1)
    chk(f"60 s of his fire: always he and four whole shells (wrong {w}, jumps put back {g('h.back') - b0}, strays {g('h.stray')})", w == 0); R("summon minecraft:shulker -1104.5 61 168.5 {Tags:[\"t.z\"]}"); time.sleep(1); chk("a shulker without our tags is taken away", count("@e[type=minecraft:shulker,tag=t.z]") == 0); R(f"tp {S} -1104.5 61 168.5"); time.sleep(.7); q = SX(homes(S[:-9] + "]")[0]); chk("he put off his shell: back", math.dist(pos(S), (q[0] + .5, q[1], q[2] + .5)) < .3, pos(S)); end("h")

# ---------------------------------------------------------------- both
def t_owner():
    for k in "fh":
        stage(); (awayh if k == "h" else away)(); reset(k); time.sleep(1.5); o = OWN[k]; b, per = BASE[k]; load_at(L[k]["bed"][0], L[k]["bed"][2]); time.sleep(1); chk(f"lair {k}: asleep (NoAI, no name to see)", count(o) == 1 and "1b" in nbt(o, "NoAI") and "1b" not in nbt(o, "CustomNameVisible")); tpp("Cam", *spot(k, 0)); wait(lambda: g(k + ".st") == 1, 8, .1); chk(f"   Cam: {b} + {per}", abs(hp(o) - b - per - 500) < 1, hp(o)); (awayh if k == "h" else away)(); chk("   everybody out: asleep in 10 s", wait(lambda: g(k + ".st") == 0, 14)); st("lair_hold", 1); tpp("Cam", *spot(k, 0)); tpp("Cam2", *spot(k, 1)); time.sleep(2); chk("   held (#lair_hold): it sleeps on", g(k + ".st") == 0); st("lair_hold", 0); wait(lambda: g(k + ".st") == 1, 8, .1); chk(f"   two: {b} + 2 x {per}", abs(hp(o) - b - 2 * per - 500) < 1, hp(o))
        end(k); time.sleep(1); R("gamemode creative Cam"); tpp("Cam", *spot(k, 0)); time.sleep(2); a = g(k + ".st"); R("gamemode survival Cam"); (awayh if k == "h" else away)("Cam"); time.sleep(1); chk("   a player in creative wakes nobody", a == 0); reset(k); time.sleep(1); R(f"damage {o} 1 minecraft:player_attack by Cam"); time.sleep(.4); chk("   a blow wakes it", g(k + ".st") == 1); unload_at(L[k]["bed"][0], L[k]["bed"][2]); end(k)
def slay(k, by="Cam"): R(f"damage {OWN[k]} 1 minecraft:player_attack by Cam2"); time.sleep(.6); (st("h.ph", 0), R(f"attribute {S} minecraft:armor modifier remove minecraft:covered")) if k == "h" else None; R(f"damage {OWN[k]} 400 minecraft:player_attack by {by}"); return wait(lambda: g(k + ".st") == 2, 6, .1)
def try_open(k):
    c = L[k]["chest"]; d = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[L[k]["chest_face"]]; R("scoreboard objectives add t.open minecraft.custom:minecraft.open_chest"); n = tc.score("Cam", "t.open") or 0; tpp("Cam", c[0] + .5 + d[0] * 1.4, c[1], c[2] + .5 + d[1] * 1.4); time.sleep(1.5); look_at("Cam", c[0] + .5 + d[0] * .4, c[1] + .5, c[2] + .5 + d[1] * .4); time.sleep(.3); tc.act("Cam", "!use"); time.sleep(1); return (tc.score("Cam", "t.open") or 0) > n
def t_lock():
    for k in "fh":
        begin(k, True); st("lair_hold", 1); chk(f"lair {k}: alive: the chest does not open (a real click)", try_open(k) is False); st("lair_hold", 0); chk("   killed", slay(k)); chk("   the lock gone, the chest opens (a real click)", blk(L[k]["lock"], "minecraft:air") and try_open(k)); t = R("data get block %d %d %d" % tuple(L[k]["chest"])); chk("   with things in it", "Items: [{" in t, t[:200]); end(k)
def t_reward():
    for k in "fh":
        m = L[k]; begin(k, True); R("kill @e[type=minecraft:experience_orb]"); [R(f"clear {p}") for p in BOTH]; R(f"damage {OWN[k]} 1 minecraft:player_attack by Cam2"); time.sleep(.6); c2 = k == "h"
        if c2: R("kick Cam2"); time.sleep(1)
        st("h.ph", 0); R(f"attribute {S} minecraft:armor modifier remove minecraft:covered") if c2 else None; tpp("Cam", *spot(k, 0)); R("gamemode spectator Cam"); w = wait(lambda: hp(OWN[k]) is not None, 1); R(f"damage {OWN[k]} 400 minecraft:player_attack by Cam"); d = wait(lambda: g(k + ".st") == 2, 6, .05); v = R("execute as @e[type=minecraft:experience_orb] run data get entity @s Value"); R("gamemode survival Cam"); time.sleep(1)
        chk(f"lair {k}: dead; one orb of 15", d and "15" in v, v); chk("   2 trophies of the Ring Mountains to Cam", troph("Cam") == 2, troph("Cam")); chk("   no gunpowder, no shells, no records on the ground or in the bag", count("@e[type=minecraft:item]") == 0 and "No items" in R("clear Cam minecraft:gunpowder 0") and "No items" in R("clear Cam minecraft:shulker_shell 0"))
        if c2: tm.relaunch("Cam2"); tm.join("Cam2"); time.sleep(6)
        chk("   and 2 to Cam2" + (", who was out of the game" if c2 else ""), wait(lambda: troph("Cam2") == 2, 12, .5), troph("Cam2")); st(f"ws_pit_{k}_t", 5000); time.sleep(2); r = m["roots"]; chk("   the pit open for good, the root stair", g(f"ws_pit_{k}_st") == 4 and blk((m["centre"][0], m["s"], m["centre"][1]), "minecraft:air") and all(blk(q, "minecraft:mangrove_stairs") for q in r)); chk("   nobody left of it", count(f"@e[tag=le.tr_{k}stuff]") == 0); reset(k); chk("   the reset puts the ground back", cover(k) and not any(blk(q, "minecraft:mangrove_stairs") for q in r))
    awayh()
def t_exit():
    r = subprocess.run(["bash", os.path.join(ROOT, "tools/build/wayside_walk.sh"), "ws_lair"], capture_output=True, text=True); print("\n".join("     " + l for l in r.stdout.strip().splitlines()[-8:])); chk("the bot: the way in from outside to the fallen, the chest, the notes, and out again; no jumps", r.returncode == 0, r.stdout[-300:])
def t_leash():
    begin("f"); R(f"tp {W} -748.5 72 -200.5"); time.sleep(.6); q = pos(W); b = F["floor_box"]; chk("the Wick put out of its lair: back", b[0] <= q[0] <= b[3] + 1 and b[2] <= q[2] <= b[5] + 1 and q[1] < 67, q); R(f"damage {W} 30 minecraft:player_attack by Cam"); away(); chk("   everybody out 10 s: asleep, whole", wait(lambda: g("f.st") == 0, 14)); time.sleep(1); load_at(-739, -217); time.sleep(1); chk("   on its bed", math.dist(pos(W), F["bed"]) < 1.2, pos(W)); unload_at(-739, -217); reset("f")
def t_peace():
    for k in "fh":
        begin(k); R("difficulty peaceful"); time.sleep(3); m = L[k]; chk(f"lair {k}: peaceful in the middle of the fight: nobody, no trophies, the lock gone, the pit still a pit", count(f"@e[tag=le.tr_{k}own]") == 0 and troph("Cam") == 0 and g(k + ".st") == 2 and blk(m["lock"], "minecraft:air") and g(f"ws_pit_{k}_st") != 4 and not blk(m["roots"][-1], "minecraft:mangrove_stairs")); R("difficulty normal"); (awayh if k == "h" else away)(); reset(k)
def t_restart():
    stage(); near = lambda: (tpp("Cam", M["glint"]["niche"][0] - 3.5, 116.2, M["glint"]["niche"][2] + .5, -90), time.sleep(4)); near(); arr = arrows()
    begin("f"); awayh("Cam2"); reset("h"); time.sleep(1); tpp("Cam2", *spot("h", 0)); wait(lambda: g("h.st") == 1, 8); wait(lambda: g("f.ph") == 1, 14, .05); print("     both fights on:", g("f.st"), g("h.st")); tm.restart(); stage(); away(); st("lair_hold", 1); time.sleep(3); R("gamemode spectator Cam"); tpp("Cam", -750.5, 62, -228.5); time.sleep(4); chk("the Wick asleep, one", wait(lambda: g("f.st") == 0 and count("@e[type=minecraft:creeper,tag=le.tr_fown]") == 1 and "1b" in nbt(W, "NoAI"), 15, .5)); tpp("Cam", -1104.5, 63, 172.5); time.sleep(4); chk("the Hermit asleep, five shells", wait(lambda: g("h.st") == 0 and count(SH) == 5 and count(EMP) == 4 and count("@e[type=minecraft:shulker,x=-1120,y=58,z=157,dx=32,dy=12,dz=32]") == 5, 15, .5)); R("gamemode survival Cam"); st("lair_hold", 0); near(); a2 = arrows(); chk(f"the arrows round the nugget are the same {len(arr)}, no doubles", len(arr) == 5 and sorted(arr) == sorted(a2) and count("@e[tag=le.wsd_glint]") == 6, (arr, a2)); awayh(); reset()

# ---------------------------------------------------------------- the traps, the hints
def tr(f, i): R('function last_ember:trap/%s {id:"%s"}' % (f, i))
def t_glint():
    n = M["glint"]; x, y, z = n["niche"]; stage(); tpp("Cam", x - 3.5, 116.2, z + .5, -90); time.sleep(3); [tr("reset", i) for i in ("ws_glint", "ws_arrows")]; time.sleep(1.5); bare("Cam"); full("Cam"); a = g("ws_arrows_st"); [(tpp("Cam", x - 6.5 + i % 5, 116.6, z + 1.5 - i % 3), time.sleep(.3)) for i in range(10)]; v = arrows(); chk(f"five old arrows, one skull: the heads in the stone, the shafts out by {[a[1] for a in v]}, askew by {[a[2] for a in v]}", len(v) == 5 and all(a[0] and a[1] > 1 / 3 and a[2] <= 15 for a in v) and count("@e[tag=le.wsd_glint]") == 6, v)
    [R("summon minecraft:item_display %s 117.5 %s {Tags:[\"le.wsdeco\",\"le.wsd_glint\"],item:{id:\"minecraft:arrow\",count:1}}" % (x - .2, z + i)) for i in range(3)]; time.sleep(2.5); chk("   those of the first version are replaced: no old ones, no doubles", count("@e[tag=le.wsd_glint]") == 6 and count("@e[tag=le.wsd_glint,tag=!le.wsv2]") == 0, count("@e[tag=le.wsd_glint]")); chk("walking by fires nothing", a == 0 and g("ws_arrows_st") == 0 and g("ws_glint_st") == 0)
    st("path_off", 1); tpp("Cam", x - 1.6, 116.2, z + .5); time.sleep(.6); look_at("Cam", x + .3, y + .3, z + .5); time.sleep(.3); tc.act("Cam", "!use"); time.sleep(1); chk("off (#path_off): a click does nothing", g("ws_glint_st") == 0 and g("ws_arrows_st") == 0); st("path_off", 0); full("Cam"); R("clear Cam"); look_at("Cam", x + .3, y + .3, z + .5); tc.act("Cam", "!use"); w = wait(lambda: g("ws_arrows_st") == 1, 2, .05); h = low(["Cam"], 3)["Cam"]; chk(f"a real click: dust, the volleys out of the wall opposite: 20 -> {h:.1f}, alive", w and g("ws_glint_st") != 0 and 0 < h < 19.6, (w, g("ws_glint_st"), h)); chk("   nothing in the hands", "No items" in R("clear Cam minecraft:gold_nugget 0") and count("@e[type=minecraft:item,x=%d,y=%d,z=%d,distance=..10]" % (x, y, z)) == 0); time.sleep(11); s = g("ws_glint_st"); look_at("Cam", x + .3, y + .3, z + .5); tc.act("Cam", "!use"); time.sleep(1); chk("   once for the world", g("ws_glint_st") == s and g("ws_arrows_st") == 0); safe("Cam"); away(); reset_traps()
def arrows():
    """the arrows round the niche: [(head in the stone, the shaft sticks out by so much, degrees off the normal of the wall)], from the entities themselves"""
    out = []; d = M["glint"]["side"]; face = M["glint"]["niche"][0] + (0 if d > 0 else 1)
    for i in range(9):
        r = R("execute as @e[type=minecraft:item_display,tag=le.wsd_glint,tag=!t.seen,nbt={item:{id:\"minecraft:arrow\"}},limit=1] run data get entity @s"); m = re.search(r"left_rotation: \[([^\]]+)\]", r); p = re.search(r" Pos: \[([^\]]+)\]|Pos: \[([^\]]+)\]", r); s = re.search(r"scale: \[([\d.]+)f", r)
        if not m: break
        R("tag @e[type=minecraft:item_display,tag=le.wsd_glint,tag=!t.seen,nbt={item:{id:\"minecraft:arrow\"}},limit=1] add t.seen"); q = [float(v.strip().rstrip("f")) for v in m.group(1).split(",")]; c = [float(v.strip().rstrip("d")) for v in (p.group(1) or p.group(2)).split(",")]; k = float(s.group(1))
        def at(a):          # the point (a, a, 0) of the sprite in the world: v + 2w(u x v) + 2u x (u x v)
            v = (a * k, a * k, 0); x = lambda e, f: (e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]); t = x(q[:3], v); w = x(q[:3], t); return [c[n] + v[n] + 2 * q[3] * t[n] + 2 * w[n] for n in range(3)]
        head, neck, tail = at(6 / 16), at(3.5 / 16), at(-5 / 16); u = [a - b for a, b in zip(head, tail)]; L_ = math.dist(head, tail); out.append((d * (neck[0] - face) > 0 and not blk(head, "#minecraft:air") and not blk(neck, "#minecraft:air") and blk(tail, "#minecraft:air"), round(L_ * (face - tail[0]) / u[0], 2), round(math.degrees(math.acos(d * u[0] / L_)), 1)))
    R("tag @e[tag=t.seen] remove t.seen"); return out
def reset_traps(): [(load_at(*M[k]["cell"]), None) for k in ("glint", "wolf", "camp")]; [tr("reset", i) for i in ("ws_glint", "ws_arrows", "ws_wolf", "ws_smoke", "ws_ember")]; time.sleep(.3); [unload_at(*M[k]["cell"]) for k in ("glint", "wolf", "camp")]
def t_wolf():
    m = M["wolf"]; x, z = m["mid"]; s = m["s"]; stage(); tpp("Cam", x + .5, s + 1, z + 6.5); time.sleep(3); tr("reset", "ws_wolf"); time.sleep(.5); chk("the cover and the litter", all(blk((a, s, b), "minecraft:rooted_dirt") for a, b in m["hole"]) and all(blk(d, d[3].split("[")[0]) for d in m["deco"])); bare("Cam"); full("Cam")
    for a, b in m["free"]: tpp("Cam", a + .5, s + 1, b + .5); time.sleep(.3)
    chk("the third lane is free", g("ws_wolf_st") == 0); tpp("Cam", x + .5, s + 1, z + .5); f = wait(lambda: pos("Cam")[1] < s - 1.5, 4, .05); tc.act("Cam", "!fwd_on"); h = low(["Cam"], 2.5)["Cam"]; tc.act("Cam", "!fwd_off"); chk(f"in the middle: down 4, thorns when he moves: 20 -> {h:.1f}", f and 2 <= h < 20, (f, h)); safe("Cam"); away("Cam"); time.sleep(1); [load_at(*q) for q in m["hole"]]; st("ws_wolf_t", 1209); chk("the cover back", wait(lambda: blk((x, s, z), "minecraft:rooted_dirt"), 6)); [unload_at(*q) for q in m["hole"]]; reset_traps()
def t_camp():
    m = M["camp"]; stage(); x, y, z = m["plate"]; tpp("Cam", m["cell"][0] + .5, 73, m["cell"][1] + .5); time.sleep(3); reset_traps(); time.sleep(.5); bare("Cam"); full("Cam"); r = subprocess.run(["bash", os.path.join(ROOT, "tools/build/wayside_walk.sh"), "ws_lane_camp"], capture_output=True, text=True); print("\n".join("     " + l for l in r.stdout.strip().splitlines()[-8:])); chk("the bot along every lane of the road: the trap is silent", r.returncode == 0 and g("ws_smoke_st") == 0 and g("ws_ember_st") == 0); stage(); bare("Cam"); R("effect clear Cam"); full("Cam"); poison = lambda p: "poison" in R(f"data get entity {p} active_effects")
    near = max((c for c in m["reach"] if math.dist(c, m["fire"][::2]) <= m["r"] - .4), key=lambda c: math.dist(c, m["fire"][::2])); lanes = sorted({tuple(c) for c in m["reach"]}); tpp("Cam2", *[(-810.5, 73, 117.5)][0]); R("effect clear Cam2"); time.sleep(.5); tpp("Cam", x + .5, y + 1, z + .5); w = wait(lambda: g("ws_smoke_st") == 1, 2, .05); time.sleep(1.2); p1 = poison("Cam"); p2 = poison("Cam2"); chk("on the bare ground by the fire: the smoke, poison I to Cam; on the third lane nothing", w and p1 and not p2, (w, p1, p2)); q = near; tpp("Cam", q[0] + .5, 73, q[1] + .5); R("effect clear Cam minecraft:poison"); chk("   it reaches the near lanes", wait(lambda: poison("Cam"), 3, .1), q); h = low(["Cam"], 8)["Cam"]; chk(f"   it does not kill ({h:.1f})", h >= 1); c = m["barrel"]; safe("Cam"); time.sleep(3); st("ws_ember_cd", 0); st("ws_smoke_cd", 0); n = tc.score("Cam", "t.open"); reset_traps(); R("scoreboard objectives add t.bar minecraft.custom:minecraft.open_barrel"); n = tc.score("Cam", "t.bar") or 0; tpp("Cam", m["back"][0] + .5, 73, m["back"][1] + .5); time.sleep(1); look_at("Cam", c[0] + .5, c[1] + .5, c[2] + .5); time.sleep(.3); tc.act("Cam", "!use"); time.sleep(1); chk("the barrel opens from the side of the log (a real click), the trap silent", (tc.score("Cam", "t.bar") or 0) > n and g("ws_smoke_st") == 0); away(); reset_traps()
def t_hints():
    stage(); R("scoreboard players set @a le.pth 0")
    for k, v in (("f", "f.voices"), ("h", "h.voices")):
        m = L[k]; c = m["centre"]; reset(k); tpp("Cam", c[0] + .5, m["s"] + 1, c[1] + 6.5); tpp("Cam2", c[0] + .5, m["s"] + 6, c[1] + 20.5); R("effect give Cam2 minecraft:slow_falling 30 0 true"); time.sleep(3); chk(f"lair {k}: the things of the pit there", count(f"@e[tag=le.wsd_pit_{k}]") == 2 and count(f"@e[tag=le.wsd_cave_{k}]") >= 4 and all(count(f"@e[tag=le.wsn{i}]") == 3 for i in ((5, 6) if k == "f" else (7, 8)))); n, c2 = g(v), tc.score("Cam2", "le.pth"); time.sleep(20); d = g(v) - n; chk(f"   the voice within 8, {d} in 20 s (2..4); Cam2 at 20 hears nothing", 1 <= d <= 4 and tc.score("Cam2", "le.pth") == c2); st("path_off", 1); time.sleep(1); n = g(v); time.sleep(11); chk("   silent when off", g(v) == n); st("path_off", 0)
    for k, v, at in (("glint", "ws.creaks", (-927.5, 116.2, -483.5)), ("wolf", "ws.flies", (-702.5, 73, -15.5)), ("camp", "ws.crackles", (-806.5, 73, 121.5))): tpp("Cam", *at); R("scoreboard players set Cam le.pth 1"); time.sleep(3); n = g(v); time.sleep(10); d = g(v) - n; tag = {"glint": 6, "camp": 2}.get(k); chk(f"{k}: its sound {d} times in 10 s, its things there", d >= 1 and (tag is None or count(f"@e[tag=le.wsd_{k}]") == tag), (d, tag and count(f"@e[tag=le.wsd_{k}]")))
    for i, k, q in ((5, "f", F["notes"][0]), (6, "f", F["notes"][1]), (7, "h", H["notes"][0]), (8, "h", H["notes"][1])): st("lair_hold", 1); tpp("Cam", q[0], q[1], q[2] + 1.6); R("scoreboard players set Cam le.lwin 0"); time.sleep(2.2); look_at("Cam", q[0], q[1] + .15, q[2]); time.sleep(.3); tc.act("Cam", "!use"); time.sleep(.8); chk(f"note {i} opens (a real click)", tc.score("Cam", "le.lwin") == i, tc.score("Cam", "le.lwin")); tc.act("Cam", "!sneak_off")
    st("lair_hold", 0); away()
def t_halfling():
    stage(race=4); st("lair_hold", 1); T = [("ws_pit_f", F["centre"][0] + .5, 72, F["centre"][1] + .5), ("ws_pit_h", H["centre"][0] + .5, 73, H["centre"][1] + .5), ("ws_wolf", M["wolf"]["mid"][0] + .5, 73, M["wolf"]["mid"][1] + .5), ("ws_ember", M["camp"]["plate"][0] + .5, 73, M["camp"]["plate"][2] + .5)]; reset(); reset_traps()
    for i, x, y, z in T: tpp("Cam", x + (0 if i != "ws_ember" else 0), y, z); time.sleep(3); chk(f"a halfling on {i}: nothing", g(i + "_st") == 0 and abs(pos("Cam")[1] - y) < .3, (g(i + "_st"), pos("Cam")))
    x, y, z = M["glint"]["niche"]; tpp("Cam", x - 1.6, 116.2, z + .5); time.sleep(3); look_at("Cam", x + .3, y + .3, z + .5); time.sleep(.3); tc.act("Cam", "!use"); time.sleep(1); chk("   nor by the nugget", g("ws_arrows_st") == 0 and g("ws_glint_st") == 0); stage(); away(); st("lair_hold", 0)
def t_zones():
    stage(); st("lair_hold", 1)
    for k in "fh":
        e = L[k]["exit"]["corridor"][4]; tpp("Cam", *spot(k, 0)); time.sleep(3)
        for q in (spot(k, 1), (e[0] + .5, e[2], e[1] + .5)): R("summon minecraft:zombie %s %s %s {Tags:[\"t.z\"],PersistenceRequired:1b}" % tuple(q))
        chk(f"lair {k}: no strangers in the cavity and the way out; the owner stays", wait(lambda: count("@e[tag=t.z]") == 0, 5) and count(OWN[k]) == 1); a = passed("execute if entity @a[name=Cam,gamemode=adventure]"); chk("   the place cannot be dug (adventure)", a); (awayh if k == "h" else away)("Cam"); chk("   off it survival again", wait(lambda: passed("execute if entity @a[name=Cam,gamemode=survival]"), 4))
    st("lair_hold", 0); reset()
PLACES = {"the sleeping Wick": ((-762.5, 72, -234.5), .08, 5), "the sleeping Hermit": ((-1111.5, 73, 164.5), .08, 5), "the wolf pit": ((-702.5, 73, -15.5), .08, 3), "the camp": ((-806.5, 73, 121.5), .08, 3), "the nugget": ((-927.5, 116.2, -483.5), .08, 3)}
def cost(ready=lambda: True, n=5):
    """ms a tick, the middle of n measures: the cycles this task added lines to (the treasuries, the owners, the traps, the zones, the second of Р2). LE_QUIET_PERF=1: the clients stand still"""
    v = []; [R(f"attribute {p} minecraft:knockback_resistance modifier add last_ember:test_perf 1 add_value") for p in BOTH]
    for _ in range(n + 3):
        if len(v) == n: break
        a = R("list"); q = tm.prof(10); b = R("list"); t = sum(x for f, x in q.items() if re.fullmatch(r"last_ember:(?:zones/loop|treasury/(?:loop|loop_r1|loop_r2|second)|treasury/gen/lair_[fh]/tick|region/r2_(?:second|quick)|trap/(?:gen/)?[a-z_]+)", f))
        if q and "2 of" in a and "2 of" in b and ready(): v.append(t)
        else: print("         not counted", t)
    [R(f"attribute {p} minecraft:knockback_resistance modifier remove last_ember:test_perf") for p in BOTH]; return (sorted(v)[len(v) // 2] if len(v) == n else 99.0), [round(x, 3) for x in v]
def far(base):
    """far away the addition is far below what two measures of the game differ by (0.03): the very lines the task added to the common cycles, N times a tick in a function of their own"""
    F = os.path.join(ROOT, "server/world/datapacks/last_ember/data/last_ember/function"); os.makedirs(F + "/bench", exist_ok=True); N = 40; tot = 0
    add = lambda f: [l[1:] for l in subprocess.run(["git", "diff", "-U0", base, "--", "datapack/data/last_ember/function/" + f + ".mcfunction"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines() if l[:1] == "+" and l[1:2] not in "+#" and re.search(r"ws_|lair_|wayside", l)]     # T-053 has written the common cycles anew: only the lines of this task
    S = {"tick": (add("trap/gen/tick"), 1), "sec": (add("treasury/second") + add("trap/gen/near") + add("trap/gen/slow"), 20)}
    for k, (ls, _) in S.items(): open(F + f"/bench/{k}.mcfunction", "w").write("\n".join([f"schedule function last_ember:bench/{k} 1t replace"] + ls * N) + "\n")
    try:
        st("lair_hold", 0); R("reload"); time.sleep(8); tpp("Cam", .5, 103, 12.5); tpp("Cam2", 8.5, 103, 12.5); [R(f"schedule function last_ember:bench/{k} 1t replace") for k in S]; time.sleep(20); Q = [q for q in (tm.prof(10) for _ in range(5)) if q]
        for k, (ls, per) in S.items(): v = sorted(q.get("last_ember:bench/" + k, 9) / N / per for q in Q); tot += v[len(v) // 2]; print(f"       {k}: {len(ls)} lines, {v[len(v) // 2] * 1000:.1f} us a tick")
    finally: [R(f"schedule clear last_ember:bench/{k}") for k in S]; subprocess.run(["rm", "-r", F + "/bench"]); R("reload"); time.sleep(6)
    chk(f"far away, in the Refuge: +{tot:.3f} ms a tick (<= 0.02)", 0 < tot <= .02 and len(Q) >= 3 and "2 of" in R("list"))
def t_perf():
    """the ADDITION of the task: the same places with the datapack of LE_BASE (main before T-052) and with ours; LE_PERF=<part of a name>: only that place, far: only the lines far away"""
    import shutil; base = os.environ.get("LE_BASE", "4a24455f"); at, tmp = os.path.join(ROOT, "server/world/datapacks/last_ember"), os.path.join(ROOT, "server/build/wayside_main"); A, B = {}, {}; only = os.environ.get("LE_PERF", ""); todo = {n: v for n, v in PLACES.items() if only in n}; stage(); st("lair_hold", 1); reset(); reset_traps()
    if only in "far": far(base)
    if only == "far": return
    def go(q):
        for i, p in enumerate(BOTH): tpp(p, q[0] + i, *q[1:])
        time.sleep(6)
    def all_(D, nm):
        for n, (q, lim, k) in todo.items(): go(q); st("lair_hold", 0); D[n], v = cost(n=k); print(f"       {nm}, {n}: {D[n]:.3f} {v}", flush=True); st("lair_hold", 1)
    all_(B, "ours"); st("lair_hold", 0); F_ = {}
    for k in "" if only else "fh":
        begin(k, True); time.sleep(3); F_[k], v = cost(lambda: g(k + ".st") == 1); print(f"       the fight {k}: {F_[k]:.3f} {v}", flush=True); end(k)
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); a = subprocess.run(["git", "archive", base, "datapack"], cwd=ROOT, capture_output=True, check=True).stdout; subprocess.run(["tar", "-x", "-C", tmp], input=a, check=True); subprocess.run(["rsync", "-a", "--delete", tmp + "/datapack/", at + "/"], check=True); R("reload"); time.sleep(8)
    try: all_(A, base)
    finally: subprocess.run(["rsync", "-a", "--delete", os.path.join(ROOT, "datapack") + "/", at + "/"], check=True); R("reload"); time.sleep(8)
    for n, (q, lim, k) in todo.items(): chk(f"{n}: {B[n] - A[n]:+.3f} ms a tick ({A[n]:.3f} -> {B[n]:.3f}; <= {lim})", B[n] - A[n] <= lim)
    for k, n in () if only else (("f", "the sleeping Wick"), ("h", "the sleeping Hermit")): chk(f"the fight {k}, two players: {F_[k] - A[n]:+.3f} ms a tick ({A[n]:.3f} -> {F_[k]:.3f}; <= 0.4)", F_[k] - A[n] <= .4)
    stage(); away()

GROUPS = {n[2:]: f for n, f in list(globals().items()) if n.startswith("t_")}
if __name__ == "__main__":
    t0 = time.time()
    for n in sys.argv[1:] or list(GROUPS):
        print(f"[{n}] {time.time() - t0:.0f} s", flush=True)
        try: GROUPS[n]()
        except Exception as e: import traceback; chk(n + " (exception)", False, traceback.format_exc()[-700:])
    st("lair_hold", 0); st("path_off", 0); print(f"T-052: {ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
