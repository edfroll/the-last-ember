#!/usr/bin/env python3
"""T-045 checks on the built world (world_cache.py redo harbor, tools/build/rebuild.sh --start-only): the Rotting Harbor. Clients Cam and
Cam2 in the game (real keys, clicks and swimming through the dev agent), nobody in the Refuge. The points come from
server/build/r2/harbor.json, the scores are explained in function/harbor/setup. The parts change one world: one process at a time.
Usage: python3 tools/test_harbor.py [build anchor breath leash key light drowned fish fisher trade gift boats lamps fade sword biome channel zones restart perf profile]"""
import importlib.util, json, math, os, re, subprocess, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
te = load("test_eyrie"); tv, tc, R = te.tv, te.tc, te.R; wait, count, tpp, look, passed, heal, pos, have = tv.wait, tv.count, tv.tpp, tv.look, tv.passed, tv.heal, te.pos, te.have
M = json.load(open(os.path.join(ROOT, "server/build/r2/harbor.json"), encoding="utf-8"))
AN, F, L = M["anchor"], M["fisher"], M["light"]; RG = AN["rings"]; BOX = "x=-1352,y=45,z=94,dx=168,dy=100,dz=134"; FAR = (-1100.5, 90, 160.5); BOTH = ("Cam", "Cam2"); ok = bad = 0
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def sc(k, o="le.hb"): v = tc.score(k, o); return 0 if v is None else v
def st(k, v, o="le.hb"): R(f"scoreboard players set {k} {o} {v}")
def cs(): return [sc(f"#c{i}") for i in (1, 2, 3, 4)]
def ds(): return [sc(f"#d{i}") for i in (1, 2, 3, 4)]
def every(f, who=BOTH): T = [threading.Thread(target=f, args=(p,)) for p in who]; [t.start() for t in T]; [t.join() for t in T]
def stage(who=BOTH, race=1):
    tc.drop_ember()
    for p in who: tc.act(p, "!sneak_off"); tc.act(p, "!fwd_off"); tc.act(p, "!jump_off"); tc.act(p, "!attack_off"); tc.setc(race, 1, 0, p); R(f"clear {p}"); R(f"gamemode survival {p}"); heal(p)
    R("weather clear 100000"); R("gamerule advance_time false"); R("time set 6000"); R("difficulty easy"); R("tick rate 20"); R("effect give @a minecraft:saturation infinite 0 true")
def safe(*who): [R(f"effect give {p} minecraft:resistance infinite 4 true") for p in who]
def gills(*who): [R(f"effect give {p} minecraft:water_breathing infinite 0 true") for p in who]
def fresh(): R("function last_ember:harbor/reset"); R(f"kill @e[type=minecraft:drowned,{BOX}]"); time.sleep(1.6)
def away(p="Cam2"): tpp(p, *FAR)
def quay(p, d=0): q = M["quay_s"]; tpp(p, q[0] + d, q[1], q[2] - 6, 90)
def keyfree(): R('data modify storage last_ember:keys k.anchor_drowned.got set value 0b'); [R(f"clear {p} minecraft:ominous_trial_key") for p in BOTH]
def clicked(p, tag, tries=4):
    """a right click that did reach the server: the time of the last click of the box moved"""
    e = f"@e[type=minecraft:interaction,tag={tag},limit=1,sort=nearest]"; q = lambda: R(f"execute as {p} at @s run data get entity {e} interaction.timestamp"); a = q()
    for _ in range(tries):
        tc.act(p, "!use")
        if wait(lambda: q() != a, 1.5, 0.1): return True
        time.sleep(0.3)
    return False
def at_ring(p, i):
    r = RG[i - 1]["at"]; s = 1 if i < 3 else -1; tpp(p, r[0], 54, r[2] + 1.7 * s); time.sleep(0.7); look(p, r[0], 54.3, r[2])
def ring(p, i):
    at_ring(p, i); time.sleep(0.4); return clicked(p, f"le.hbr{i}")
def unchain(p, i): ring(p, i); return wait(lambda: sc(f"#c{i}") == 0, 6)
def man(i): return f"@e[type=minecraft:drowned,tag=le.hba{i},limit=1]"
def asleep(i): return passed(f"execute as {man(i)} if data entity @s {{NoAI:1b}}")
def four(): return [count(f"@e[type=minecraft:drowned,tag=le.hba{i}]") for i in (1, 2, 3, 4)]
def ready(): return wait(lambda: four() == [1] * 4 and all((tc.hp(man(i)) or 0) > 0 and passed(f"execute as {man(i)} if score @s le.hbg = #gm{i} le.hb") for i in (1, 2, 3, 4)), 14)      # no falling bodies, no old generation
def here(): tpp("Cam", -1241.5, 64, 162.5); return ready()
def relic(p): tpp(p, -1235.5, 56, 163.5); time.sleep(0.7); look(p, AN["relic"][0], 57.3, 163.5); time.sleep(0.4); return clicked(p, "le.hbrel")
def on_deck(p, k=0): tpp(p, L["deck"][0] + k, L["deck"][1], L["deck"][2]); time.sleep(0.5); look(p, L["at"][0] + 0.5 + k * 0.5, 101.6, 117.6); time.sleep(0.4)
def water_in(sel): return count(sel)

def t_build():
    print("[build]"); stage(); fresh(); tpp("Cam", *M["quay_s"]); tpp("Cam2", -1286, 66, 196.5); R("gamemode spectator Cam2"); time.sleep(10)
    e = {"the Fisher": "@e[type=minecraft:mannequin,tag=le.hbman]", "his trader": "@e[type=minecraft:villager,tag=le.tr_r2_harbor]", "the net": "@e[type=minecraft:interaction,tag=le.hbtalk]", "the relic": "@e[type=minecraft:item_display,tag=le.hbrelic]", "the box of the relic": "@e[type=minecraft:interaction,tag=le.hbrel]"}
    for k, q in e.items(): chk(f"once: {k}", count(q) == 1, count(q))
    chk("four rings", count("@e[type=minecraft:interaction,tag=le.hbring]") == 4); chk("four asleep at their rings", here() and all(asleep(i) for i in (1, 2, 3, 4)), four())
    chk("two boats", count("@e[type=minecraft:spruce_boat,tag=le.hbboat]") == 2)
    b = R("data get storage last_ember:bonfires by.b17"); chk("bonfire 17 is built", "built: 1b" in b, b[:200]); h = M["hearth"]; chk("its hearth stands", count(f"@e[type=minecraft:interaction,tag=le.hearth,x={h[0]},y={h[1]},z={h[2]},distance=..4]") >= 1)
    T = ("item_display", "block_display", "text_display", "armor_stand"); worst = (0, ())
    for cx in range(-85, -73):
        for cz in range(5, 15):
            n = sum(count(f"@e[type=minecraft:{t},x={cx * 16},y=40,z={cz * 16},dx=15,dy=100,dz=15]") for t in T); worst = max(worst, (n, (cx, cz)))
    chk("displays and stands: at most 30 in a chunk", worst[0] <= 30, worst); print("        the most:", worst)

def t_anchor():
    print("[anchor]"); stage(); fresh(); keyfree(); safe(*BOTH); gills(*BOTH); tpp("Cam", -1235.5, 55, 163.5); away(); ready(); time.sleep(1)
    chk("all chains hold, all asleep", cs() == [1] * 4 and ds() == [0] * 4, (cs(), ds()))
    yaw = lambda i: float(re.findall(r"(-?[\d.]+)f", R(f"data get entity {man(i)} Rotation"))[0]); tpp("Cam", -1236.5, 54, 160.5); time.sleep(0.8); a = yaw(1); tpp("Cam", -1236.5, 54, 153.8); time.sleep(0.8); chk("the head of the sleeper follows", abs(a - yaw(1)) > 20, (a, yaw(1)))
    relic("Cam"); time.sleep(0.3); chk("the relic with four chains: no", sc("#key") == 0 and sc("#n") == 4 and have("Cam", "minecraft:ominous_trial_key") == 0)
    ring("Cam", 1); time.sleep(1.2); w = sc("Cam", "le.hbw"); tpp("Cam", -1235.5, 55, 163.5); time.sleep(3.2); chk("swam off: broken off", 0 < w < 60 and sc("#c1") == 1 and ds() == [0] * 4 and tc.score("Cam", "le.hbr") is None, (w, cs(), ds()))
    t = time.time(); r = unchain("Cam", 1); chk("3 s of work: chain 1 is off", r, time.time() - t); chk("it wakes its own drowned, nobody else", ds() == [1, 0, 0, 0] and not asleep(1) and all(asleep(i) for i in (2, 3, 4)), ds())
    chk("the chain is gone in the world", all(not passed("execute if block %d %d %d minecraft:iron_chain" % tuple(q)) for q in RG[0]["chain"][:4] + RG[0]["leash"]))
    ring("Cam", 1); time.sleep(3.6); chk("the empty ring does nothing", cs() == [0, 1, 1, 1])
    relic("Cam"); chk("three chains: no", sc("#key") == 0 and sc("#n") == 3, sc("#n"))
    every(lambda p: at_ring(p, 2 if p == "Cam" else 3)); time.sleep(0.4); every(lambda p: clicked(p, "le.hbr2" if p == "Cam" else "le.hbr3"))
    chk("two take off two chains at the same time", wait(lambda: cs() == [0, 0, 0, 1], 6), cs()); chk("both of their drowned are awake, the fourth sleeps", ds() == [1, 1, 1, 0], ds())
    relic("Cam"); chk("one chain: no", sc("#key") == 0 and sc("#n") == 1 and sc("#low") == 0, sc("#n")); chk("the anchor hangs", passed("execute if block %d 54 %d minecraft:water" % (AN["model"][0], AN["model"][1] + 1)))
    unchain("Cam", 4); time.sleep(1.2); chk("the last chain: the anchor sits on the floor", sc("#low") == 1 and not passed("execute if block %d 54 %d minecraft:water" % (AN["model"][0], AN["model"][1] + 1)))
    chk("the relic shines", passed("execute as @e[type=minecraft:item_display,tag=le.hbrelic] if data entity @s {Glowing:1b}"))
    relic("Cam"); chk("the relic is taken", sc("#key") == 1 and have("Cam", 'minecraft:ominous_trial_key[custom_data~{le_key:"anchor_drowned"}]') == 1)
    chk("got: 1b", R("data get storage last_ember:keys k.anchor_drowned.got").strip().endswith("1b"))

SPR = 'if predicate {type:"minecraft:entity_properties",entity:"this",predicate:{"minecraft:flags":{is_sprinting:true}}}'
def swim(p, tx, ty, tz, near, t=9.0, stop=None):
    """swims with the real forward key (a double tap under the water: the sprint; one request, the window is 7 ticks), turned over RCON; the seconds, or None"""
    t0 = time.time(); look(p, tx, ty, tz); tc.act(p, "!fwd_on\n!fwd_off\n!fwd_on"); k = time.time()
    while time.time() - t0 < t:
        q = pos(p); d = math.dist((q[0], q[1] + 0.4, q[2]), (tx, ty, tz))
        if d <= near or (stop and stop(q)): tc.act(p, "!fwd_off"); return time.time() - t0
        R(f"execute as {p} at @s anchored eyes run rotate @s facing {tx} {ty} {tz}"); time.sleep(0.06)
        if time.time() - k > 0.8 and q[1] < 60.2 and not passed(f"execute as {p} {SPR}"): tc.act(p, "!fwd_off"); tc.act(p, "!fwd_on\n!fwd_off\n!fwd_on"); k = time.time()
    tc.act(p, "!fwd_off"); return None
def breathe(p, x, z):
    """at the surface until the lungs are full, then under it"""
    tpp(p, x, 61.8, z, 0, 60); tc.act(p, "!jump_on"); r = wait(lambda: air(p) >= 300, 14); tc.act(p, "!jump_off"); wait(lambda: pos(p)[1] < 60.3, 3, 0.05); return r
def air(p): return int(re.search(r"(-?\d+)s", R(f"data get entity {p} Air")).group(1))
def t_breath():
    print("[breath] a dive for one far chain without a potion"); stage(); fresh(); keyfree(); safe("Cam"); away(); h = AN["hole"]
    far = sorted((1, 2, 3, 4), key=lambda i: -math.dist(RG[i - 1]["at"], (h[0], 62, h[2]))); res = []
    for i in far[:2]:
        for k in range(3):
            st(f"#c{i}", 1); R("effect clear Cam minecraft:water_breathing"); breathe("Cam", h[0], h[2])
            r = RG[i - 1]["at"]; a = swim("Cam", r[0], r[1] + 0.3, r[2], 2.0); look("Cam", r[0], 54.3, r[2]); c = a and clicked("Cam", f"le.hbr{i}"); d = c and wait(lambda: sc(f"#c{i}") == 0, 5, 0.05); b = air("Cam")
            u = swim("Cam", h[0], 62.6, h[2], 0.2, 9, lambda q: q[1] > 61.2); m = air("Cam"); tc.act("Cam", "!jump_on"); time.sleep(0.6); tc.act("Cam", "!jump_off"); v = (i, a and round(a, 1), bool(d), round(b / 20, 1), u and round(u, 1), round(m / 20, 1)); print("        ring, down s, chain off, air left there, up s, air left at the top:", v, flush=True); res.append(v)
            if d and u: break
    chk("one far chain in a dive, 3 s of air to spare", all(any(v[0] == i and v[2] and v[4] and v[5] >= 3 for v in res) for i in far[:2]), res)

def t_leash():
    print("[leash]"); stage(); fresh(); keyfree(); safe(*BOTH); gills(*BOTH); tpp("Cam", -1235.5, 55, 163.5); away(); ready(); time.sleep(1)
    R(f"damage {man(1)} 1 minecraft:player_attack by Cam"); chk("a blow wakes the sleeper, him alone", wait(lambda: ds() == [1, 0, 0, 0], 2), ds()); unchain("Cam", 2); chk("the second one wakes by his chain", ds() == [1, 1, 0, 0] and cs() == [1, 0, 1, 1], (ds(), cs()))
    tpp("Cam", -1233.5, 64, 163.5); y = []; t0 = time.time()
    while time.time() - t0 < 8: y += [pos(man(i)) for i in (1, 2)]; time.sleep(0.2)
    chk("they do not leave the flooded floor", all(-1243.5 <= q[0] <= -1226.5 and 53.5 <= q[1] <= 62.2 and 153.5 <= q[2] <= 174.5 for q in y), [q for q in y if q[1] > 62.2][:3]); away("Cam"); tpp("Cam", -1241.5, 64, 162.5); time.sleep(9)
    chk("15 s without anybody: woken by a blow - asleep again; without a chain - on guard", wait(lambda: ds() == [0, 3, 0, 0], 4) and asleep(1), ds()); chk("both back at their rings, whole", all(math.dist(pos(man(i)), RG[i - 1]["man"]) < 1.2 for i in (1, 2)) and tc.hp(man(1)) == 20, [pos(man(i)) for i in (1, 2)])
    R("effect clear Cam minecraft:resistance"); R("effect give Cam minecraft:regeneration infinite 3 true"); tpp("Cam", RG[1]["at"][0] - 3, 54, 160.5); chk("somebody is back: the one without a chain comes at once", wait(lambda: ds() == [0, 1, 0, 0], 3), ds()); chk("and attacks", wait(lambda: tc.hp("Cam") < 20, 14, 0.05)); safe("Cam")
    R(f"damage {man(2)} 100 minecraft:player_attack by Cam"); chk("killed", wait(lambda: sc("#d2") == 2, 6), ds()); R(f"damage {man(3)} 100 minecraft:player_attack by Cam"); chk("killed in one blow while his chain holds", wait(lambda: sc("#d3") == 2, 6), ds()); time.sleep(7); chk("the dead do not come back", four() == [1, 0, 0, 1], four())
    unchain("Cam", 3); time.sleep(5); chk("his chain simply comes off", cs() == [1, 0, 0, 1] and ds()[1:3] == [2, 2] and four()[2] == 0, (cs(), ds()))
    tpp("Cam", -1241.5, 64, 162.5); away(); time.sleep(14); chk("the killed stay dead after the pause", ds() == [0, 2, 2, 0], ds())

def t_key():
    print("[key] peaceful, two at once"); stage(); fresh(); keyfree(); gills(*BOTH); R("difficulty peaceful"); tpp("Cam", -1235.5, 55, 163.5); time.sleep(3); chk("peaceful: none of the four", sum(four()) == 0, four())
    for a, b in ((1, 2), (3, 4)): every(lambda p: ring(p, a if p == "Cam" else b)); wait(lambda: sc(f"#c{a}") + sc(f"#c{b}") == 0, 5)
    chk("the chains work", cs() == [0] * 4, cs()); time.sleep(1); tpp("Cam", -1235.5, 55.5, 163.5); tpp("Cam2", -1229.8, 55.5, 163.5); time.sleep(0.8); [look(p, AN["relic"][0], 57.2, 163.5) for p in BOTH]; time.sleep(0.5); every(lambda p: tc.act(p, "!use")); time.sleep(1)
    n = [have(p, "minecraft:ominous_trial_key") for p in BOTH]; chk("both click: one key", sum(n) == 1 and sc("#key") == 1, n); every(lambda p: tc.act(p, "!use")); time.sleep(1.5); chk("no second one, the relic is gone", sum(have(p, "minecraft:ominous_trial_key") for p in BOTH) == 1 and count("@e[type=minecraft:item_display,tag=le.hbrelic]") == 0)
    R("difficulty easy"); time.sleep(6); chk("easy again: those without a chain on guard, one each", four() == [1] * 4 and all(v in (1, 3) for v in ds()), (four(), ds())); keyfree()

def kelp(p): return have(p, "minecraft:dried_kelp_block")
def bales(n=3): [R(f"item replace entity {p} weapon.mainhand with minecraft:dried_kelp_block {n}") for p in BOTH]
def t_light():
    print("[light]"); stage(); fresh(); here(); on_deck("Cam", -0.9); on_deck("Cam2", 0.9); time.sleep(3); bales(); clicked("Cam", "le.hbbowl"); time.sleep(0.5); chk("by day: no", sc("#lit") == 0 and kelp("Cam") == 3)
    R("time set 14000"); time.sleep(1.2); bales(2); clicked("Cam", "le.hbbowl"); time.sleep(0.5); chk("two bales: no", sc("#lit") == 0 and kelp("Cam") == 2); R("item replace entity Cam weapon.mainhand with minecraft:stick"); clicked("Cam", "le.hbbowl"); chk("a stick: no", sc("#lit") == 0)
    for i in range(3): R(f"summon minecraft:drowned {-1265.5 - 4 * i} 60 160.5")
    time.sleep(1.5); on_deck("Cam", -0.9); on_deck("Cam2", 0.9); bales(); time.sleep(0.4); k0 = [(kelp(p), R(f"data get entity {p} playerGameType")[-1:], [round(c, 1) for c in pos(p)], passed(f"execute if entity @a[name={p},tag=le.zadv]")) for p in BOTH]; every(lambda p: tc.act(p, "!use")); wait(lambda: sc("#lit") == 1, 3); time.sleep(0.8); chk("both click: it burns, three bales taken", sc("#lit") == 1 and kelp("Cam") + kelp("Cam2") == 3, (sc("#lit"), kelp("Cam"), kelp("Cam2"), "before:", k0))
    time.sleep(1.2); b = "%d %d %d" % tuple(L["at"]); chk("the fire in the bowl", passed(f"execute if block {b} minecraft:campfire[lit=true]") and count("@e[type=minecraft:block_display,tag=le.hbfire]") == 4)
    clicked("Cam", "le.hbbowl"); time.sleep(0.4); chk("a click on the burning bowl takes nothing", kelp("Cam") + kelp("Cam2") == 3); R("weather thunder"); quay("Cam"); quay("Cam2", 2); [R(f"clear {p}") for p in BOTH]; safe(*BOTH); time.sleep(3); chk("the old ones are gone into the deep", count(f"@e[type=minecraft:drowned,tag=!le.hba,{BOX}]") == 0)
    a = sc("#risen"); m = 0; R("tick rate 60"); t0 = time.time()
    while time.time() - t0 < 40: m = max(m, count(f"@e[type=minecraft:drowned,tag=!le.hba,{BOX}]")); time.sleep(0.5)
    R("tick rate 20"); chk("two minutes with the fire: no new drowned (seen %d, ours %d), the rain does not put it out" % (m, sc("#risen") - a), m <= 1 and sc("#risen") == a and sc("#lit") == 1); chk("the four at the anchor stay", four() == [1] * 4, four()); R("weather clear 100000")
    R("time set 22900"); time.sleep(1.5); chk("22900: it burns", sc("#lit") == 1); R("time set 23010"); time.sleep(2.5); on_deck("Cam"); time.sleep(2); chk("at the dawn it goes out by itself", sc("#lit") == 0 and passed(f"execute if block {b} minecraft:campfire[lit=false]") and count("@e[type=minecraft:block_display,tag=le.hbfire]") == 0)
    R("time set 38000"); time.sleep(1.5); bales(); clicked("Cam", "le.hbbowl"); time.sleep(0.5); chk("the next night anew", sc("#lit") == 1); R("time set 62000"); time.sleep(2.5); chk("a night that was slept away: out", sc("#lit") == 0); R("time set 6000"); [R(f"clear {p}") for p in BOTH]

def t_drowned():
    print("[drowned] night, both at the water"); stage(); fresh(); here(); safe(*BOTH); R("time set 16000"); quay("Cam"); quay("Cam2", 2); time.sleep(4)
    def spot(x, z): R(f'summon minecraft:marker {x} 61.2 {z} {{Tags:["le.hbspot"]}}'); st("#tst", 0); R("execute as @e[type=minecraft:marker,tag=le.hbspot,limit=1] at @s if function last_ember:harbor/gen/spot run scoreboard players set #tst le.hb 1"); v = sc("#tst") == 1; R("kill @e[type=minecraft:marker,tag=le.hbspot]"); return v
    q = M["quay_s"]; [tpp(p, q[0], q[1], 163.5, 90) for p in BOTH]; time.sleep(1); chk("a place before the eyes: no", not spot(-1266.5, 163.5)); [tpp(p, q[0], q[1], 163.5, -90) for p in BOTH]; time.sleep(0.8); chk("the same place behind the back: yes", spot(-1266.5, 163.5)); chk("nearer than 12: no", not spot(-1255.5, 163.5) and not spot(-1257.5, 167.5)); [tpp(p, -1262, 64, 148, 0) for p in BOTH]; time.sleep(0.8); chk("within 18 of the Fisher: no", not spot(-1245.5, 141.5))
    quay("Cam"); quay("Cam2", 2); [look(p, -1200, 66, 181.5) for p in BOTH]; a = sc("#risen"); mo = ma = 0; R("tick rate 60"); t0 = time.time()
    while time.time() - t0 < 50: mo = max(mo, count("@e[type=minecraft:drowned,tag=le.hbd]")); ma = max(ma, count(f"@e[type=minecraft:drowned,tag=!le.hba,{BOX}]")); time.sleep(0.4)
    R("tick rate 20"); chk("150 s of night: ours rise (%d), at most 8 at once (%d), at most 15 in all (%d)" % (sc("#risen") - a, mo, ma), sc("#risen") - a >= 8 and mo == 8 and ma <= 15)
    for i in range(20): R(f"summon minecraft:drowned {-1262.5 - 2 * (i % 10)} 60 {158.5 + 5 * (i // 10)}")
    time.sleep(2); n = count(f"@e[type=minecraft:drowned,tag=!le.hba,{BOX}]"); chk("20 more summoned: 15 stay", n <= 15 and sc("#capped") > 0, (n, sc("#capped"))); time.sleep(8); chk("and none of ours over it", count(f"@e[type=minecraft:drowned,tag=!le.hba,{BOX}]") <= 15)
    chk("the four are not counted and stay", four() == [1] * 4, four()); R("time set 1000"); tpp("Cam", *M["quay"]); tpp("Cam", -1218.5, 85, 196.5); tpp("Cam2", -1220.5, 85, 196.5); time.sleep(5); chk("by day ours further than 24 are gone", passed("execute as @a[name=Cam] at @s unless entity @e[type=minecraft:drowned,tag=le.hbd,distance=24.5..]"), count("@e[type=minecraft:drowned,tag=le.hbd]")); chk("the four stay", four() == [1] * 4); R("time set 6000"); R(f"kill @e[type=minecraft:drowned,tag=!le.hba,{BOX}]")

FISH = f"@e[type=#last_ember:harbor_fish,{BOX}]"
def t_fish():
    print("[fish]"); stage(); R(f"kill {FISH}"); [tpp(p, -1258.5 + i, 64, 168.5) for i, p in enumerate(BOTH)]; chk("filled up to 8", wait(lambda: count(FISH) >= 8, 45, 1), count(FISH)); time.sleep(4); own = lambda: count("@e[type=#last_ember:harbor_fish,tag=le.hbf]"); a = own(); chk("ours: no further (the rest comes by itself: the spawns of the biome, vanilla takes them away)", a <= 8, (a, count(FISH)))
    for k in range(3): [tpp(p, 200.5 + i, 200, 1500.5) for i, p in enumerate(BOTH)]; [R(f"gamemode spectator {p}") for p in BOTH]; time.sleep(14); [tpp(p, -1258.5 + i, 64, 168.5) for i, p in enumerate(BOTH)]; time.sleep(9)
    [R(f"gamemode survival {p}") for p in BOTH]; b = own(); chk("three times away and back: no more of ours", b <= max(a, 8), (a, b, count(FISH)))

def t_fisher():
    print("[fisher]"); stage(); fresh(); c = F["customer"]; tpp("Cam", c[0] - 1.2, 63, c[2] + 0.4); tpp("Cam2", c[0] - 1.2, 63, c[2] + 1.6); time.sleep(4); [st(p, 0, "le.hbwin") for p in BOTH]
    chk("he sits, one", count("@e[type=minecraft:mannequin,tag=le.hbman]") == 1 and passed("execute as @e[type=minecraft:mannequin,tag=le.hbman] on vehicle if entity @s[tag=le.hbseat]"))
    n = F["net"]; [look(p, n[0], 64.2, n[2]) for p in BOTH]; time.sleep(0.5); every(lambda p: tc.act(p, "!use")); chk("both click the net: a window each", wait(lambda: sc("Cam", "le.hbwin") == 1 and sc("Cam2", "le.hbwin") == 1, 3), (sc("Cam", "le.hbwin"), sc("Cam2", "le.hbwin")))
    for k in (2, 3, 4, 5, 6, 1): R(f"execute as Cam run trigger le.hbtrig set {k}"); chk(f"button {k}", wait(lambda: sc("Cam", "le.hbwin") == k, 2), sc("Cam", "le.hbwin"))
    chk("the other one keeps his own", sc("Cam2", "le.hbwin") == 1); [tc.act(p, "!sneak_off") for p in BOTH]; quay("Cam"); time.sleep(0.6); R("execute as Cam run trigger le.hbtrig set 3"); time.sleep(0.8); chk("far from him a button does nothing", sc("Cam", "le.hbwin") == 1)
    R("kill @e[type=minecraft:mannequin,tag=le.hbman]"); chk("killed by a command: back, once", wait(lambda: count("@e[type=minecraft:mannequin,tag=le.hbman]") == 1, 6)); a = f"@e[type=minecraft:mannequin,tag=le.hbman]"; time.sleep(3); chk("no double", count(a) == 1 and count("@e[type=minecraft:interaction,tag=le.hbtalk]") == 1)

TR = "@e[type=minecraft:villager,tag=le.tr_r2_harbor,limit=1]"
def uses(i): m = re.search(r"(\d+)$", R(f"data get entity {TR} Offers.Recipes[{i}].uses").strip()); return int(m.group(1)) if m else 0
def at_him(p, d=0): c = F["customer"]; tpp(p, c[0], c[1], c[2] + d); s = F["seat"]; look(p, s["x"], s["y"] + 1.1, s["z"]); time.sleep(0.5)
def buy(p, i, tries=3):
    u = uses(i)
    for _ in range(tries):
        at_him(p); tc.act(p, "!use"); time.sleep(1.0); tc.act(p, f"!trade_sel {i}"); time.sleep(0.6); tc.act(p, "!trade_take"); time.sleep(0.8); tc.act(p, "!sneak_off"); time.sleep(0.8)
        if uses(i) != u: return True
    return False
def pay(p, tr, item, n):
    R(f"clear {p}")
    if tr: R(f"loot give {p} loot last_ember:contract/trophy_r2"); k = have(p, "minecraft:nautilus_shell"); [R(f"loot give {p} loot last_ember:contract/trophy_r2") for _ in range(tr - k)] if k < tr else None
    if n: R(f"give {p} minecraft:{item} {n}")
def t_trade():
    print("[trade] (an elf: people have the hero of the village discount)"); stage(); tc.setc(2, 1, 0, "Cam"); fresh(); R('function last_ember:trader/reset {id:"r2_harbor"}'); R("tag Cam remove le.hi_r2_harbor"); st("Cam", 1, "le.hbgift"); tpp("Cam", *F["customer"]); away(); time.sleep(5); hc, hb = "honeycomb", "honey_bottle"
    D = [(0, hc, 3, 'minecraft:potion[potion_contents={potion:"minecraft:water_breathing"}]', 1, 6), (1, hc, 3, 'minecraft:potion[potion_contents={potion:"minecraft:long_water_breathing"}]', 1, 4), (0, hb, 1, "minecraft:cooked_salmon", 6, 4), (2, hc, 0, "minecraft:paper", 1, 1),
         (3, hc, 3, 'minecraft:fishing_rod[enchantments~[{enchantments:"minecraft:luck_of_the_sea",levels:2},{enchantments:"minecraft:lure",levels:1}]]', 1, 1), (4, hc, 6, 'minecraft:enchanted_book[stored_enchantments~[{enchantments:"minecraft:aqua_affinity",levels:1}]]', 1, 1)]
    chk("six deals", len(re.findall(r"sell:", R(f"data get entity {TR} Offers.Recipes"))) == 6)
    for i, (t, item, k, get, n, m) in enumerate(D):
        pay("Cam", t, item, k); u = uses(i); buy("Cam", i); got = have("Cam", get); left = have("Cam", "minecraft:nautilus_shell") + have("Cam", f"minecraft:{item}")
        chk(f"deal {i + 1}: {n} x {get.split('[')[0][10:]}, the price is gone", got == n and uses(i) == u + 1 and left == 0, (got, uses(i), left)); mu = int((re.findall(r"(\d+)$", R(f"data get entity {TR} Offers.Recipes[{i}].maxUses").strip()) or [4])[0]); chk(f"  {m} times", m == mu, mu)
        if i == 0: chk("the greeting, once", passed("execute if entity @a[name=Cam,tag=le.hi_r2_harbor]"))
    pay("Cam", 4, hc, 6); u = uses(5); buy("Cam", 5, 1); chk("the book is sold out", uses(5) == 1 and have("Cam", "minecraft:enchanted_book") == 0, (u, uses(5)))
    for k in range(5): pay("Cam", 0, hc, 3); buy("Cam", 0)
    pay("Cam", 0, hc, 3); buy("Cam", 0, 1); chk("the potions: six, then none", uses(0) == 6 and have("Cam", "minecraft:potion") == 0 and have("Cam", f"minecraft:{hc}") == 3, uses(0)); R('function last_ember:trader/reset {id:"r2_harbor"}'); R("clear Cam")

def t_gift():
    print("[gift]"); stage(); fresh(); R("scoreboard players reset * le.hbgift"); R("time set 14000"); tpp("Cam", *F["customer"]); tpp("Cam2", *F["customer"]); time.sleep(3); g = lambda p: have(p, 'minecraft:potion[potion_contents={potion:"minecraft:water_breathing"}]')
    at_him("Cam", -0.4); tc.act("Cam", "!use"); time.sleep(1); chk("the lighthouse is dark: nothing", g("Cam") == 0); tc.act("Cam", "!sneak_off"); R("function last_ember:harbor/gen/light_on"); time.sleep(1.2); at_him("Cam", -0.4); at_him("Cam2", 0.5); every(lambda p: tc.act(p, "!use")); time.sleep(1.5); n = (g("Cam"), g("Cam2")); chk("it burns, both click: a potion to the one whose window opened (a villager trades with one at a time)", sorted(n) in ([0, 1], [1, 1]), n)
    def one(p): tc.act(p, "!use"); time.sleep(1); tc.act(p, "!sneak_off"); time.sleep(0.6)
    every(lambda p: tc.act(p, "!sneak_off")); time.sleep(0.8); one("Cam"); one("Cam2"); chk("the other one after him: a potion each", (g("Cam"), g("Cam2")) == (1, 1), (g("Cam"), g("Cam2"))); one("Cam"); one("Cam2"); chk("once per player", (g("Cam"), g("Cam2")) == (1, 1), (g("Cam"), g("Cam2")))
    R("scoreboard players reset Cam le.hbgift"); n = F["net"]; tpp("Cam", n[0] - 1.6, 63, n[2] + 2); look("Cam", n[0], 64.2, n[2]); time.sleep(0.5); clicked("Cam", "le.hbtalk"); time.sleep(0.6); chk("over the net too", g("Cam") == 2, g("Cam")); R("function last_ember:harbor/gen/light_off"); R("time set 6000"); [R(f"clear {p}") for p in BOTH]

def t_boats():
    print("[boats]"); stage(); fresh(); b = M["boats"]; bt = lambda k: f"@e[type=minecraft:spruce_boat,tag=le.hbb{k}]"; quay("Cam"); quay("Cam2", 2); chk("both at the pier", wait(lambda: count(bt(1)) == count(bt(2)) == 1, 5)); R(f"tp {bt(1)[:-1]},limit=1] -1300.5 62.6 150.5"); R(f"kill {bt(2)}"); tpp("Cam", -1262, 64, 147.5); time.sleep(3); chk("not while somebody is at the pier", count(bt(2)) == 0)
    tpp("Cam", -1250.5, 64, 187.5); tpp("Cam2", -1249.5, 64, 187.5); time.sleep(4); near = lambda k: passed(f"execute positioned {b[k - 1][0]} {b[k - 1][1]} {b[k - 1][2]} if entity {bt(k)[:-1]},distance=..4]"); chk("nobody within 32: both back at their places, one each", near(1) and near(2) and count(bt(1)) == count(bt(2)) == 1, (count(bt(1)), count(bt(2))))

def lit(): return sum(passed("execute if block %d %d %d minecraft:soul_lantern" % tuple(q)) for q in M["lamps"])
def t_lamps():
    print("[lamps]"); stage(); fresh(); quay("Cam"); quay("Cam2", 2); time.sleep(3); chk("by day none", lit() == 0, lit()); R("time set 14000"); time.sleep(2); chk("by night six", lit() == 6, lit()); R("setblock %d %d %d minecraft:air" % tuple(M["lamps"][2])); time.sleep(2.5); chk("one that was broken is not put again the same night", lit() == 5); R("time set 1000"); time.sleep(2); chk("by day none again", lit() == 0); R("time set 14000"); time.sleep(2); chk("the next night six", lit() == 6, lit()); R("time set 6000"); time.sleep(2)

def shows():
    p = M["colossus"]["probe"]; u = passed("execute if block %d %d %d %s" % (*p, M["colossus"]["probe_up"])); d = passed("execute unless block -1338 62 161 minecraft:water"); return "up" if u and not d else "down" if d and not u else (u, d)
def t_fade():
    print("[fade]"); stage(); fresh(); R("function last_ember:harbor/unfade"); quay("Cam"); quay("Cam2", 2); time.sleep(4); R(f"kill @e[type=minecraft:item,{BOX}]"); chk("it stands", shows() == "up", shows()); tpp("Cam", -1302.5, 68, 152.5); time.sleep(1.5); R("function last_ember:harbor/fade"); time.sleep(4); chk("somebody in its zone: it waits", shows() == "up" and sc("#show") == 0, (shows(), sc("#show"))); quay("Cam"); chk("nobody there: it lies", wait(lambda: shows() == "down", 5), shows())
    time.sleep(1); chk("by day the green lights burn", lit() == 6, lit()); chk("the lighthouse, the Fisher and the anchor are there", count("@e[type=minecraft:mannequin,tag=le.hbman]") == 1 and sum(four()) == 4 and count("@e[type=minecraft:interaction,tag=le.hbbowl]") == 1); chk("nothing fell out as an item", count(f"@e[type=minecraft:item,{BOX}]") == 0, count(f"@e[type=minecraft:item,{BOX}]"))
    R("function last_ember:harbor/unfade"); chk("and back", wait(lambda: shows() == "up", 5), shows()); time.sleep(1); chk("the lights are out by day", lit() == 0)

def biome(x, y, z, b): return passed(f"execute if biome {x} {y} {z} last_ember:{b}")
def t_sword():
    """T-035 for the eighth sword: note 8, its echo; the earlier swords of an old player stay heard"""
    print("[sword]"); stage(); fresh(); away(); W = M["sword"]; q, e = W["note"], W["echo"]; s = q["stand"]; w = lambda k: sc(k, "le.sw"); away("Cam"); time.sleep(1)
    R("tag Cam remove le.echo8"); [R(f"tag Cam add le.echo{i}") for i in range(1, 8)]; st("#cd8", 0, "le.sw"); d0, r0 = w("#ends8"), w("#draw8"); g0 = [w(f"#ends{i}") for i in range(1, 8)]
    tpp("Cam", s[0] + 0.5, s[1], s[2] + 0.5); chk("the echo starts by itself", wait(lambda: w("#e8") > 0, 6, 0.2)); seq = []; t0 = time.time()
    while time.time() - t0 < 30 and w("#ends8") == d0:
        l = w("#line8"); seq += [l] if l and (not seq or seq[-1] != l) else []; time.sleep(0.2)
    chk("its four lines in order, to the end", seq == [1, 2, 3, 4] and w("#ends8") == d0 + 1, (seq, w("#ends8") - d0)); chk("the silhouettes are drawn", w("#draw8") - r0 >= 30, w("#draw8") - r0); chk("Cam has heard it", passed("execute if entity @a[name=Cam,tag=le.echo8]"))
    chk("the seven earlier ones: still heard, none played", all(passed(f"execute if entity @a[name=Cam,tag=le.echo{i}]") for i in range(1, 8)) and [w(f"#ends{i}") for i in range(1, 8)] == g0)
    a = "x=%s,y=%s,z=%s,distance=..3" % (q["x"], q["y"], q["z"]); chk("note 8 stands once", count(f"@e[type=minecraft:interaction,tag=le.snote,{a}]") == 1, count(f"@e[tag=le.snote,{a}]"))
    st("Cam", 0, "le.swin"); look("Cam", q["x"], q["y"] + 0.15, q["z"]); time.sleep(0.6); r = False
    for _ in range(4): tc.act("Cam", "!use"); r = r or wait(lambda: sc("Cam", "le.swin") == 8, 1.5, 0.2)
    chk("a click opens note 8", r, sc("Cam", "le.swin")); tc.act("Cam", "!sneak_off"); [R(f"tag Cam remove le.echo{i}") for i in range(1, 9)]

BI = {"the quay": (-1255, 66, 170), "the sea": (-1300, 60, 150), "the anchor room": (-1235, 55, 163), "the lighthouse": (-1292, 90, 116)}
def t_biome():
    """the fade of Р2 as chapter II does it (region/gen/fade_r2): the biome, the colossus, the drowned: 12 by night, 3 by day; the bubbles"""
    print("[biome]"); stage(); fresh(); safe(*BOTH); quay("Cam"); quay("Cam2", 2); time.sleep(4); allb = lambda b: [k for k, c in BI.items() if not biome(*c, b)]; chk("before: the biome of the Harbor", not allb("rotting_harbor"), allb("rotting_harbor"))
    n = sc("#bub"); time.sleep(8); chk("by day no bubbles", sc("#bub") == n, sc("#bub") - n); R("time set 16000"); time.sleep(2); n = sc("#bub"); q = M["quay_s"]; tpp("Cam", -1262, 64, 170); time.sleep(20); n = sc("#bub") - n; chk("by night they are over the water, rare (20 s: %d of 40 at most)" % n, 1 <= n <= 30, n)
    R("function last_ember:region/gen/fade_r2"); chk("Р2 faded: the state", sc("#faded") == 1); chk("the faded biome everywhere", wait(lambda: not allb("rotting_harbor_faded"), 40, 1), allb("rotting_harbor_faded")); chk("outside its rectangle nothing", not biome(-1190, 70, 120, "rotting_harbor_faded")); chk("the colossus lies", wait(lambda: shows() == "down", 15), shows()); n = sc("#bub"); time.sleep(6); chk("the datapack's bubbles stop", sc("#bub") == n)
    quay("Cam"); quay("Cam2", 2); [look(p, -1200, 66, 181.5) for p in BOTH]; own = lambda: count("@e[type=minecraft:drowned,tag=le.hbd]"); mo = ma = 0; R("tick rate 60"); t0 = time.time()
    while time.time() - t0 < 60: mo = max(mo, own()); ma = max(ma, count(f"@e[type=minecraft:drowned,tag=!le.hba,{BOX}]")); time.sleep(0.4)
    R("tick rate 20"); chk("180 s of a faded night: %d of ours at once (9..12), %d in all (<= 15)" % (mo, ma), 9 <= mo <= 12 and ma <= 15)
    R("time set 1000"); [tpp(p, *FAR) for p in BOTH]; tpp("Cam", -1218.5, 85, 196.5); tpp("Cam2", -1220.5, 85, 196.5); time.sleep(6); far = "execute as @a[name=Cam] at @s store result score #tst le.hb if entity @e[type=minecraft:drowned,tag=le.hbd]"; R(far); chk("by day at most 3 stay", own() <= 3, own())
    R("kill @e[type=minecraft:drowned,tag=le.hbd]"); R("time set 6000"); quay("Cam"); quay("Cam2", 2); [look(p, -1200, 66, 181.5) for p in BOTH]; mo = 0; R("tick rate 60"); t0 = time.time()
    while time.time() - t0 < 45: mo = max(mo, own()); time.sleep(0.4)
    R("tick rate 20"); chk("a faded day: up to 3 rise (%d)" % mo, 1 <= mo <= 3); chk("the Fisher and the anchor as before", count("@e[type=minecraft:mannequin,tag=le.hbman]") == 1 and here(), (count("@e[type=minecraft:mannequin,tag=le.hbman]"), four()))
    [tpp(p, *FAR) for p in BOTH]; R("function last_ember:region/gen/unfade_r2"); time.sleep(1); quay("Cam"); quay("Cam2", 2); chk("undone: the state, the biome, the colossus", sc("#faded") == 0 and wait(lambda: not allb("rotting_harbor"), 40, 1) and wait(lambda: shows() == "up", 15), (sc("#faded"), allb("rotting_harbor"), shows())); tpp("Cam", -1218.5, 85, 196.5); tpp("Cam2", -1220.5, 85, 196.5); time.sleep(6); chk("and by day none of ours far from the players", passed("execute as @a[name=Cam] at @s unless entity @e[type=minecraft:drowned,tag=le.hbd,distance=24.5..]")); R(f"kill @e[type=minecraft:drowned,tag=!le.hba,{BOX}]")

def t_channel():
    print("[channel] by the real keys, without a potion"); stage(); fresh(); safe("Cam"); away(); R("tp Cam2 -1100.5 90 160.5"); zc = 142.0
    for nm, a, b in (("in", (-1259.0, zc), (-1240.5, zc)), ("out", (-1240.5, zc), (-1259.5, zc))):
        best = None
        for _ in range(3):
            breathe("Cam", *a); inn = nm == "in"; m = [300]; way = [(-1257.0, 61.0, zc), (-1246.5, 61.0, zc), (-1241.0, 62.6, zc)] if inn else [(-1249.5, 61.0, zc), (-1257.5, 61.0, zc), (-1260.0, 62.6, zc)]; t0 = time.time(); r = True
            for w in way: r = r and swim("Cam", *w, 0.9, 12); m.append(air("Cam"))
            q = pos("Cam"); v = (bool(r), round(time.time() - t0, 1), min(m) / 20); print("       ", nm, v, [round(c, 1) for c in q], flush=True)
            if r: best = v; break
        chk(f"the channel {nm}: through, 3 s of air to spare", best and best[2] >= 3, best)
    s = M["ship"]; h = s["hatch"]; breathe("Cam", h[0], h[2]); c = s["chest"]; r = swim("Cam", h[0], 59.6, h[2], 0.9, 8) and swim("Cam", c[0] + 0.5, 59.3, c[2] - 1.0, 1.6, 9); b = r and swim("Cam", h[0], 59.8, h[2], 0.9, 9) and swim("Cam", h[0], 62.6, h[2], 0.3, 8, lambda q: q[1] > 61.2); chk("the hold: to the chest and back out in one dive", r and b and air("Cam") >= 40, (r, b, air("Cam")))
    for i, w in enumerate(M["small"]): l = w["low"]; tpp("Cam", l[0], 60, l[2]); time.sleep(1.2); chk(f"the low floor of side warehouse {i + 1}: water, two deep", passed("execute as Cam at @s if block ~ ~ ~ minecraft:water") or passed(f"execute if block {math.floor(l[0])} 61 {math.floor(l[2])} minecraft:water"))

def t_zones():
    print("[zones]"); stage(); fresh(); safe("Cam"); gills("Cam"); away(); gm = lambda g: passed(f"execute if entity @a[name=Cam,gamemode={g}]")
    for nm, q, g in (("the anchor, above", AN["up"], "adventure"), ("the anchor, below", (-1235.5, 55, 163.5), "adventure"), ("the top of the lighthouse", L["deck"], "adventure"), ("the islets of the colossus", (-1302.5, 68, 152.5), "adventure"), ("the quay", M["quay_s"], "survival"), ("a house", M["houses"][3]["in"], "survival"), ("the chapel", M["chapel"]["in"], "survival")):
        tpp("Cam", *q); chk(f"{nm}: {g}", wait(lambda: gm(g), 4))
    tpp("Cam", -1241.5, 64, 162.5); time.sleep(1); R('summon minecraft:zombie -1232.5 54 158.5 {Tags:["le.hbtest"]}'); time.sleep(2.5); chk("the flooded floor: no other monsters", count("@e[tag=le.hbtest]") == 0); ready(); chk("the four are kept", four() == [1] * 4, four())

def t_restart():
    print("[restart]"); stage(); fresh(); keyfree(); safe(*BOTH); gills("Cam"); tpp("Cam", -1235.5, 55, 163.5); quay("Cam2"); ready(); time.sleep(1); unchain("Cam", 1); R(f"damage {man(2)} 1 minecraft:player_attack by Cam"); R(f"damage {man(4)} 100 minecraft:player_attack by Cam"); wait(lambda: sc("#d4") == 2, 5); d0 = ds()
    R("time set 14000"); R("function last_ember:harbor/gen/light_on"); [tpp(p, *FAR) for p in BOTH]; R("function last_ember:harbor/fade"); time.sleep(0.3); [tpp(p, 200.5, 200, 1500.5) for p in BOTH]; [R(f"gamemode spectator {p}") for p in BOTH]; time.sleep(2); show = sc("#show"); print("        before:", d0, cs(), "shows", show); R("save-all flush"); tv.restart(); [tc.act(p, "!sneak_off") for p in BOTH]; [R(f"gamemode survival {p}") for p in BOTH]
    chk("the scores are kept", cs() == [0, 1, 1, 1] and sc("#d4") == 2 and sc("#lit") == 1 and sc("#faded") == 1, (cs(), ds(), sc("#lit"))); safe(*BOTH); quay("Cam"); quay("Cam2", 2); chk("the colossus lies once the place is loaded", wait(lambda: shows() == "down", 20), shows()); chk("the lighthouse burns", sc("#lit") == 1 and passed("execute if block %d %d %d minecraft:campfire[lit=true]" % tuple(L["at"])))
    away("Cam2"); tpp("Cam", -1241.5, 64, 162.5); time.sleep(14); chk("nobody in the water: hit - asleep, unchained - on guard, killed - dead", ds() == [3, 0, 0, 2] and four() == [1, 1, 1, 0] and asleep(2), (ds(), four())); gills("Cam"); tpp("Cam", -1235.5, 55, 163.5); chk("the one without a chain comes", wait(lambda: sc("#d1") == 1, 3)); chk("the chain is off in the world", not passed("execute if block %d %d %d minecraft:iron_chain" % tuple(RG[0]["chain"][0])))
    chk("everybody once", all(count(t) == 1 for t in ("@e[type=minecraft:mannequin,tag=le.hbman]", "@e[type=minecraft:interaction,tag=le.hbtalk]", TR[:-9] + "]", "@e[type=minecraft:item_display,tag=le.hbrelic]")) and count("@e[type=minecraft:interaction,tag=le.hbring]") == 4)
    R("function last_ember:harbor/gen/light_off"); R("time set 6000"); R("function last_ember:harbor/unfade"); quay("Cam"); chk("back again", wait(lambda: shows() == "up", 8)); fresh()

PT = [*[str(v) for v in (M["quay_s"][0], 64, 181.5)], *[str(v) for v in (-1262.0, 64, 148.0)]]
def crowd(): stage(); fresh(); safe(*BOTH); [R(f"effect give {p} minecraft:regeneration infinite 4 true") for p in BOTH]; R("time set 16000"); tpp("Cam", *map(float, PT[:3])); tpp("Cam2", *map(float, PT[3:]))
def t_perf():
    print("[perf] two in the Harbor by night"); crowd(); time.sleep(3)
    e = dict(os.environ, LE_N="16", LE_OFF="r2/second r2/quick"); o = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/r2_load.py")] + PT, env=e, capture_output=True, text=True); print(o.stdout[-1500:], o.stderr[-300:]); m = re.search(r"mean (-?[\d.]+)", o.stdout); chk("the modules of Р2 add at most 0.3 ms per tick (sprint)", bool(m) and float(m.group(1)) <= 0.3, m and m.group(1)); t_profile()
def t_profile():
    print("[profile]"); crowd(); time.sleep(30); print("        ours:", sc("#own"), "all:", sc("#all")); v = profile(); chk("two in the Harbor by night, the drowned up: at most 0.3 ms per tick (profiler)", v is not None and v <= 0.3, v); print("       ", v)
    gills("Cam"); tpp("Cam", -1236.5, 54, 160.5); ready(); unchain("Cam", 1); v = profile(); chk("one of them at the anchor, a drowned awake: at most 0.3", v is not None and v <= 0.3, v); print("       ", v); fresh(); R("time set 6000"); tpp("Cam", 0.5, 103, 12.5); tpp("Cam2", 8.5, 103, 4.5); time.sleep(8); v = profile(); chk("nobody in Р2: at most 0.01", v is not None and v <= 0.01, v); print("       ", v)
def profile():
    import glob, zipfile
    d = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(d)); R("perf start"); wait(lambda: set(glob.glob(d)) - old, 30, 1); time.sleep(2); z = max(set(glob.glob(d)) - old, key=os.path.getmtime); t = zipfile.ZipFile(z).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]; ms = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1))
    v = re.findall(r"function last_ember:(?:region/r2_(?:second|quick))\(\d+/\d+\) - [\d.]+%/([\d.]+)%", t); return round(sum(map(float, v)) / 100 * ms, 4) if v else None
ALL = "build anchor breath leash key light drowned fish fisher trade gift boats lamps fade sword biome channel zones restart perf".split()
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL:
        t1 = time.time(); globals()["t_" + k](); print(f"   ({time.time() - t1:.0f} s)", flush=True)
    R("tick rate 20"); R("time set 6000"); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
