#!/usr/bin/env python3
"""T-044 checks on the built world (world_cache.py redo eyrie, tools/build/rebuild.sh --start-only): the Eagle's Eyrie and the silverfish
mine. Clients Cam and Cam2 in the game (real keys and clicks through the dev agent), nobody in the Refuge. The points come from
server/build/r2/eyrie.json, the scores are explained in function/eyrie/setup. The parts change one world: one process at a time.
Usage: python3 tools/test_eyrie.py [build wind stand fall stairs trade talk drip pause phantoms key ore silverfish cap grate carts zones restart perf profile]"""
import importlib.util, json, math, os, re, subprocess, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
tv = load("test_valley"); tc = tv.tc; R = tv.rc.run; wait, count, tpp, look, passed, heal = tv.wait, tv.count, tv.tpp, tv.look, tv.passed, tv.heal
M = json.load(open(os.path.join(ROOT, "server/build/r2/eyrie.json"), encoding="utf-8"))
BR, G, MN = M["bridge"], M["grotto"], M["mine"]; BX = BR["x"] + 0.5; BOWL = G["bowl"]; HUT = M["hut"]["in"]; ok = bad = 0
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def sc(k, o="le.ey"): v = tc.score(k, o); return 0 if v is None else v
def st(k, v, o="le.ey"): R(f"scoreboard players set {k} {o} {v}")
def pos(p): return [float(v) for v in re.findall(r"(-?[\d.]+(?:E-?\d+)?)d", R(f"data get entity {p} Pos"))]
def have(p, item): m = re.search(r"Found (\d+)", R(f"clear {p} {item} 0")); return int(m.group(1)) if m else 0
def ready(who=("Cam", "Cam2")):
    for p in who: tc.act(p, "!sneak_off"); tc.act(p, "!fwd_off"); R(f"gamemode survival {p}"); heal(p); R(f"scoreboard players set {p} le.eyp 0")
def stage(who=("Cam", "Cam2")):
    for p in who: tc.setc(1, 1, 0, p); R(f"clear {p}")
    ready(who); R("weather clear 100000"); R("gamerule advance_time false"); R("time set 6000"); R("difficulty easy"); R("tick rate 20"); R("effect give @a minecraft:saturation infinite 0 true")
def away(p="Cam2"): tpp(p, *HUT)
def safe(*who): [R(f"effect give {p} minecraft:resistance infinite 4 true") for p in who]
def gust(at=31, t=14): return wait(lambda: at <= sc("#g") <= 46, t, 0.02)
def bowl_look(p, k=0): tpp(p, *G["stand"][k]); look(p, BOWL[0] + 0.5, BOWL[1] + 0.8, BOWL[2] + 0.5)
def click_on(p, tag, t=(0, 0.5, 0)):
    """a right click that did reach the server: the time of the last click of the box moved"""
    e = f"@e[type=minecraft:interaction,tag={tag},limit=1,sort=nearest]"; q = lambda: R(f"execute as {p} at @s run data get entity {e} interaction.timestamp"); a = q()
    for _ in range(4):
        tc.act(p, "!use")
        if wait(lambda: q() != a, 1.5, 0.1): return True
        time.sleep(0.3)
    return False
def fresh(): R("function last_ember:eyrie/reset"); st("#wind_off", 0)

def t_build():
    print("[build]"); stage(); fresh(); tpp("Cam", *M["customer"]); away(); time.sleep(5)
    for n, k, t in (("the Falconer", 1, "minecraft:mannequin,tag=le.eyman"), ("his seat", 1, "minecraft:armor_stand,tag=le.eyseat"), ("the empty pole", 1, "minecraft:interaction,tag=le.eytalk"), ("the bowl", 1, "minecraft:interaction,tag=le.eybowl")):
        chk(f"{n}: {k}", count(f"@e[type={t}]") == k, count(f"@e[type={t}]"))
    v = "@e[type=minecraft:villager,tag=le.tr_r2_falconer]"; chk("one invisible trader in him, 7 deals", count(v) == 1 and R(f"data get entity {v[:-1]},limit=1] Offers.Recipes").count("sell:") == 7, count(v))
    chk("he sits", passed("execute as @e[type=minecraft:mannequin,tag=le.eyman] on vehicle if entity @s[type=minecraft:armor_stand]"))
    tpp("Cam", *MN["warn"]); time.sleep(4); chk("two broken picks on the ground", count("@e[type=minecraft:item_display,tag=le.eypick]") == 2, count("@e[type=minecraft:item_display,tag=le.eypick]"))
    s = M["hut"]["sign"]; t = R("data get block %d %d %d front_text.messages" % tuple(s)); chk("the sign of the hut", all(w in t for w in ("Ветер толкает", "того, кто идёт.", "Того, кто стоит,", "он не замечает.")), t)
    n = MN["note"]; t = R("data get block %d %d %d Book" % tuple(math.floor(v) for v in n)); chk("the note of the miner", "пока светила лампа" in t and "Один раз ударил" in t, t[:200])
    tpp("Cam", MN["portal"][0], MN["portal"][1], MN["portal"][2] - 6); time.sleep(3); chk("two carts by the portal", count("@e[type=minecraft:minecart,tag=le.eycart]") == 2, count("@e[type=minecraft:minecart,tag=le.eycart]"))
    tpp("Cam", M["stair"]["bottom"][0] + 6, 86, -441.5); time.sleep(3); chk("three boxes on the grate", count("@e[type=minecraft:interaction,tag=le.eygrate]") == 3, count("@e[type=minecraft:interaction,tag=le.eygrate]"))

def t_stand():
    print("[stand] 20 gusts, one stands on the slab, one sneaks on the bridge"); stage(); fresh(); safe("Cam", "Cam2"); tpp("Cam", BX, 140.5, BR["mid"] + 0.5, 90); tpp("Cam2", BX, 141, BR["mid"] - 7.5, 0); tc.act("Cam2", "!sneak_on"); time.sleep(3)
    a, b = pos("Cam"), pos("Cam2"); g0 = sc("#gusts"); p0 = sc("#pushed"); R("tick rate 40"); moved = 0; t0 = time.time()
    while sc("#gusts") < g0 + 20 and time.time() - t0 < 110: time.sleep(0.4); moved += pos("Cam") != a or pos("Cam2") != b
    R("tick rate 20"); tc.act("Cam2", "!sneak_off"); chk("20 gusts, nobody who stands has moved at all", sc("#gusts") >= g0 + 20 and moved == 0 and sc("#pushed") == p0, (sc("#gusts") - g0, moved, a, pos("Cam"), b, pos("Cam2")))

def t_wind():
    print("[wind]"); stage(); fresh(); safe("Cam", "Cam2")
    # the rhythm: every gust after its whole warning
    tpp("Cam", BX + 1.5, 141, -437.5); away(); quiet = None; L = []; g0 = sc("#gusts"); t0 = time.time(); last = 0
    while time.time() - t0 < 26:
        g = sc("#g"); t = time.time()
        if g == 0: quiet = t
        if g and not last: s0 = t
        if g >= 31 and last < 31 and quiet: L.append((round(t - s0, 2), t))
        last = g; time.sleep(0.01)
    chk("every gust comes after 1.5 s of warning", len(L) >= 3 and len(L) == sc("#gusts") - g0 - (sc("#g") >= 31 and last < 31) and all(1.3 <= w <= 1.8 for w, _ in L), L)
    d = [round(b[1] - a[1], 2) for a, b in zip(L, L[1:])]; chk("a round is 6.25 s", all(5.9 <= v <= 6.6 for v in d), d)
    # two of them a block apart: one stands, the other walks
    n = 0; still = 0; fell = []
    for i in range(6):
        ready(); safe("Cam", "Cam2"); tpp("Cam2", BX, 141, -449.5, 0); tpp("Cam", BX, 141, -450.5, 180); sneak = i % 3 == 2
        if sneak: tc.act("Cam", "!sneak_on")
        wait(lambda: sc("#g") == 0, 8, 0.02); time.sleep(1.5); a = pos("Cam2"); gust(24); tc.act("Cam", "!fwd_on"); time.sleep(0.75); tc.act("Cam", "!fwd_off"); time.sleep(1.6); y = pos("Cam")[1]; n += y < 139; fell.append((sneak, round(y, 1))); still += pos("Cam2") == a
        if sneak: tc.act("Cam", "!sneak_off")
    chk("the one who walks falls, sneaking too (6 of 6)", n == 6, fell); chk("the one who stands a block away has not moved (6 of 6)", still == 6, still)
    # a mob and an item stay
    ready(); safe("Cam"); tpp("Cam", BX, 141, -441.5, 0); R(f'summon minecraft:pig {BX} 141 -447.5 {{NoAI:1b,Tags:["le.test"]}}'); R(f'summon minecraft:item {BX} 141 -444.5 {{Item:{{id:"minecraft:stick",count:1}},Tags:["le.test"],PickupDelay:32767}}'); time.sleep(1)
    q = lambda: R("execute as @e[tag=le.test] run data get entity @s Pos[0]"); a = q(); wait(lambda: sc("#g") == 0, 8, 0.02); gust(); time.sleep(1.2); chk("mobs and items stay", q() == a and "0.5d" in a.replace("9.5d", "0.5d"), (a, q())); R("kill @e[tag=le.test]")
    # over the bridge with the wind on: walk in the quiet, stand in the gust
    ready(); safe("Cam"); tpp("Cam", BX, 141, -438.5, 180); wait(lambda: sc("#g") >= 31, 8, 0.02); wait(lambda: sc("#g") == 0, 8, 0.02); on = False; t0 = time.time(); stops = 0
    while time.time() - t0 < 40:
        g = sc("#g"); z = pos("Cam")[2]
        if z < -467.6: break
        if g == 0 and not on and sc("#w") < 13: tc.act("Cam", "!fwd_on"); on = True
        if g >= 1 and on: tc.act("Cam", "!fwd_off"); on = False; stops += 1
        time.sleep(0.02)
    tc.act("Cam", "!fwd_off"); p = pos("Cam"); chk("the bridge is crossed on foot with the wind on, waiting %d time(s), %.0f s" % (stops, time.time() - t0), p[2] < -467 and p[1] >= 140.9 and stops <= 2, p)
    # switched off; nobody near
    st("#wind_off", 1); time.sleep(3); g0 = sc("#gusts"); time.sleep(7.5); chk("#wind_off: no gust", sc("#gusts") == g0); st("#wind_off", 0)
    tpp("Cam", -925.5, 73, -331.5); tpp("Cam2", -925.5, 73, -331.5); time.sleep(4); chk("nobody within 24: the wind sleeps", sc("#w") == 0 and sc("#g") == 0)

def t_fall():
    print("[fall]"); stage(); fresh(); away(); R("item replace entity Cam container.12 with minecraft:feather 7"); R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); d0 = tc.score("Cam", "le.deaths") or 0; hit = False
    trail = f"@e[type=minecraft:interaction,tag=le.ashclick,x={BX},y=88,z=-450,distance=..60"          # (T-053: only his of today: an older death elsewhere may stand in a loaded chunk)
    for i in range(4):
        tpp("Cam", BX, 141, -450.5, 180); wait(lambda: sc("#g") == 0, 8, 0.02); time.sleep(1); gust(24); tc.act("Cam", "!fwd_on"); time.sleep(0.7); tc.act("Cam", "!fwd_off")
        if wait(lambda: count(trail + "]") > 0, 6): hit = True; break
    chk("pushed off the bridge: he dies", hit); e = trail + ",limit=1]"; q = pos(e) if hit else [0, 0, 0]
    chk("the trail lies on the floor of the chasm", hit and 80 <= q[1] <= 92 and abs(q[0] - BX) < 6, q); time.sleep(4); ready(("Cam",)); safe("Cam")
    tpp("Cam", q[0], q[1] + 6, q[2]); time.sleep(2)
    side = next(((dx, dz) for dx, dz in ((0, 1.4), (0, -1.4), (1.4, 0), (-1.4, 0)) if all(passed("execute if block %d %d %d #minecraft:air" % (math.floor(q[0] + dx), math.floor(q[1]) + k, math.floor(q[2] + dz))) for k in (0, 1))), (0, 0))      # the floor is uneven: from an open side
    tpp("Cam", q[0] + side[0], q[1] + 0.1, q[2] + side[1]); time.sleep(1.5); look("Cam", q[0], q[1] + 0.2, q[2]); time.sleep(0.5); n0 = have("Cam", "minecraft:feather"); click_on("Cam", "le.ashclick"); time.sleep(1.5); chk("he takes it: his things are back", n0 == 0 and have("Cam", "minecraft:feather") == 7 and not count(trail + "]"), have("Cam", "minecraft:feather"))

def t_stairs():
    print("[stairs] (the whole way: the bot, e_stair)"); stage(); fresh(); away(); b = M["stair"]["bottom"]; tpp("Cam", *b); time.sleep(3)
    chk("the lower door is open, no zone: survival", passed("execute if entity @a[name=Cam,gamemode=survival]")); t = M["stair"]["top"]; tpp("Cam", *t); time.sleep(1.5); chk("the upper end stands under the open sky", passed("execute as Cam at @s if predicate last_ember:can_see_sky"))
    bw = json.load(open(os.path.join(ROOT, "server/build/walk/e_stair.json"))); chk("the route has no jumps", all(len(p) == 3 for p in bw["points"]), len(bw["points"]))

TR = "@e[type=minecraft:villager,tag=le.tr_r2_falconer,limit=1]"
def uses(i): m = re.search(r"(\d+)$", R(f"data get entity {TR} Offers.Recipes[{i}].uses").strip()); return int(m.group(1)) if m else 0      # a default value is not saved: 0 uses, 4 times
def buy(p, i, tries=3):
    u = uses(i)
    for _ in range(tries):
        c = M["customer"]; tpp(p, *c); s = M["seat"]; look(p, s["x"], s["y"] + 1.1, s["z"]); time.sleep(0.4); tc.act(p, "!use"); time.sleep(1.0); tc.act(p, f"!trade_sel {i}"); time.sleep(0.6); tc.act(p, "!trade_take"); time.sleep(0.8); tc.act(p, "!sneak_off"); time.sleep(0.8)
        if uses(i) != u: return True
    return False
def pay(p, tr, pk):
    R(f"clear {p}")
    if tr: R(f'loot give {p} loot last_ember:contract/trophy_r2'); n = have(p, "minecraft:nautilus_shell"); [R(f'loot give {p} loot last_ember:contract/trophy_r2') for _ in range(tr - n)] if n < tr else None
    if pk: R(f"give {p} minecraft:pumpkin {pk}")
def t_trade():
    print("[trade] (an elf: people have the hero of the village discount)"); stage(); tc.setc(2, 1, 0, "Cam"); fresh(); R('function last_ember:trader/reset {id:"r2_falconer"}'); R("tag Cam remove le.hi_r2_falconer"); tpp("Cam", *M["customer"]); tpp("Cam2", *HUT); time.sleep(5)
    D = [(1, 2, "minecraft:tipped_arrow[potion_contents={potion:\"minecraft:slowness\"}]", 8, 4), (1, 0, "minecraft:arrow", 16, 4), (0, 4, "minecraft:feather", 8, 3), (1, 0, "minecraft:pumpkin_seeds", 6, 2), (3, 0, "minecraft:spyglass", 1, 2),
         (4, 6, 'minecraft:enchanted_book[stored_enchantments~[{enchantments:"minecraft:power",levels:2}]]', 1, 1), (3, 6, 'minecraft:bow[enchantments~[{enchantments:"minecraft:unbreaking",levels:2},{enchantments:"minecraft:punch",levels:1}]]', 1, 1)]
    for i, (t, k, item, n, m) in enumerate(D):
        pay("Cam", t, k); u = uses(i); buy("Cam", i); got = have("Cam", item); left = have("Cam", "minecraft:nautilus_shell") + have("Cam", "minecraft:pumpkin")
        chk(f"deal {i + 1}: {n} x {item.split('[')[0][10:]}, the price is gone", got == n and uses(i) == u + 1 and left == 0, (got, uses(i), left))
        chk(f"  {m} times", m == int((re.findall(r"(\d+)$", R(f"data get entity {TR} Offers.Recipes[{i}].maxUses").strip()) or [4])[0]))
        if i == 0: chk("the greeting, once", passed("execute if entity @a[name=Cam,tag=le.hi_r2_falconer]"))
    pay("Cam", 3, 6); u = uses(6); buy("Cam", 6, 1); chk("the bow is sold out", uses(6) == 1 and have("Cam", "minecraft:bow") == 0, (u, uses(6)))
    R("scoreboard players set #q le.ey 0"); R('function last_ember:trader/reset {id:"r2_falconer"}'); R("clear Cam")

def t_talk():
    print("[talk]"); stage(); fresh(); c = M["pole"]; tpp("Cam", c[0] + 2, 141, c[2] + 0.4); tpp("Cam2", c[0] + 1.5, 141, c[2] + 1.6); time.sleep(4); [st(p, 0, "le.eywin") for p in ("Cam", "Cam2")]
    for p in ("Cam", "Cam2"): look(p, c[0], 142.2, c[2])
    time.sleep(0.4); T = [threading.Thread(target=tc.act, args=(p, "!use")) for p in ("Cam", "Cam2")]; [t.start() for t in T]; [t.join() for t in T]
    chk("both click the pole at once: both get his window", wait(lambda: sc("Cam", "le.eywin") == 1 and sc("Cam2", "le.eywin") == 1, 3), (sc("Cam", "le.eywin"), sc("Cam2", "le.eywin")))
    for k in (2, 3, 4, 5, 1): R(f"execute as Cam run trigger le.eytrig set {k}"); chk(f"button {k}", wait(lambda: sc("Cam", "le.eywin") == k, 2), sc("Cam", "le.eywin"))
    [tc.act(p, "!sneak_off") for p in ("Cam", "Cam2")]; tpp("Cam", -1010.5, 141, -480.5); time.sleep(0.5); R("execute as Cam run trigger le.eytrig set 3"); time.sleep(0.8); chk("far from him a button does nothing", sc("Cam", "le.eywin") == 1)

def level(): return next((i for i, b in enumerate(("cauldron", "water_cauldron[level=1]", "water_cauldron[level=2]", "water_cauldron[level=3]")) if passed("execute if block %d %d %d minecraft:%s" % (*BOWL, b))), None)
def t_drip():
    print("[drip] three minutes at tick rate 100, peaceful"); stage(); fresh(); R("difficulty peaceful"); away(); bowl_look("Cam"); time.sleep(3); chk("the bowl is empty and stays so", level() == 0 and sc("#dr") == 0)
    chk("a click on the empty bowl starts it", click_on("Cam", "le.eybowl") and wait(lambda: sc("#dr") == 1, 2), sc("#dr")); R("tick rate 100"); seen = {}; mx = 0; t0 = time.time()
    while sc("#dr") == 1 and time.time() - t0 < 70:
        d = sc("#dt"); l = level(); d2 = sc("#dt"); seen.setdefault(l, []).append((d, d2)); mx = max(mx, count("@e[type=minecraft:phantom]")); time.sleep(0.1)
    R("tick rate 20"); wait(lambda: level() == 3, 3); chk("the level rises every minute", all(b[1] >= 60 * k - 2 and a[0] <= 60 * k + 62 for k, v in seen.items() if k is not None and k < 3 for a, b in [(v[0], v[-1])]) and set(seen) >= {0, 1, 2}, {k: (v[0], v[-1]) for k, v in seen.items()})
    chk("full after 180 s", sc("#dr") == 2 and sc("#dt") == 180 and level() == 3, (sc("#dr"), sc("#dt"), level())); chk("peaceful: no phantoms", mx == 0, mx)

def t_pause():
    print("[pause]"); stage(); fresh(); R("difficulty peaceful"); away(); bowl_look("Cam"); time.sleep(2.5); st("#dr", 1); st("#dt", 70); time.sleep(3.2); a = sc("#dt"); chk("it counts seconds", 72 <= a <= 74, a)
    tpp("Cam", -1010.5, 141, -480.5); time.sleep(1.3); a = sc("#dt"); time.sleep(4); chk("nobody in the grotto: it stands, nothing is lost", sc("#dt") == a and level() == 1, (a, sc("#dt"), level()))
    R("gamemode spectator Cam"); bowl_look("Cam"); time.sleep(3); chk("a spectator does not count", sc("#dt") == a); R("gamemode survival Cam"); time.sleep(2.5); chk("it goes on when he is back", sc("#dt") > a)

def t_phantoms():
    print("[phantoms] by day"); stage(); fresh(); P = "@e[type=minecraft:phantom,tag=le.eyph]"; bowl_look("Cam"); bowl_look("Cam2", 1); time.sleep(3); [R(f"effect give {p} minecraft:regeneration infinite 4 true") for p in ("Cam", "Cam2")]
    R("scoreboard objectives add le.tdmg minecraft.custom:minecraft.damage_taken"); R("scoreboard players set @a le.tdmg 0"); st("#dr", 1); st("#dt", 18); chk("the first wave at 20 s: 1 + the two of them", wait(lambda: count(P) == 3, 5), count(P)); t0 = time.time(); inside = 0; mx = 0; hurt = None
    box = "x=%d,y=%d,z=%d,dx=%d,dy=%d,dz=%d" % (*G["box"][:3], *[G["box"][i + 3] - G["box"][i] for i in range(3)])
    while time.time() - t0 < 45:
        inside += count(P[:-1] + "," + box + "]") > 0;
        if hurt is None and sc("Cam", "le.tdmg") + sc("Cam2", "le.tdmg") > 0: hurt = round(time.time() - t0)
        d = sc("#dt"); mx = max(mx, count(P))
        if hurt is not None and d < 78: st("#dt", 78)
        if hurt is not None and 82 < d < 138: st("#dt", 138)
        if hurt is not None and 142 < d < 170: st("#dt", 78) if mx < 7 and time.time() - t0 < 35 else None
        time.sleep(0.15)
    chk("they come in through the mouth", inside > 3, inside); chk("they reach a player at the bowl (%s s)" % hurt, hurt is not None); chk("never more than 6", mx == 6, mx)
    f = R("execute as " + P + " run data get entity @s Fire"); chk("by day they do not burn", not re.search(r"data: [1-9]", f), f); chk("no elites", count(P[:-1] + ",tag=le.elite]") == 0)
    st("#dr", 0); tpp("Cam", -1010.5, 141, -480.5); away(); n = count(P); time.sleep(6); chk("6 s after the last one left they are still there", count(P) == n > 0, (n, count(P))); chk("after 10 s they fly away", wait(lambda: count(P) == 0, 10), count(P)); R("scoreboard objectives remove le.tdmg")

KEY = 'minecraft:ominous_trial_key[custom_data~{le_key:"drop_source"}]'
def t_key():
    print("[key]"); stage(); fresh(); bowl_look("Cam"); bowl_look("Cam2", 1); time.sleep(3); st("#dr", 1); st("#dt", 139); chk("a wave is there", wait(lambda: count("@e[type=minecraft:phantom]") >= 3, 5)); safe("Cam", "Cam2"); st("#dt", 178); chk("full", wait(lambda: sc("#dr") == 2, 5))
    [bowl_look(p, k) for k, p in enumerate(("Cam", "Cam2"))]; time.sleep(0.8); T = [threading.Thread(target=tc.act, args=(p, "!use")) for p in ("Cam", "Cam2")]; [t.start() for t in T]; [t.join() for t in T]; time.sleep(1.2)
    n = have("Cam", KEY) + have("Cam2", KEY)
    if not n: click_on("Cam", "le.eybowl"); time.sleep(1); n = have("Cam", KEY) + have("Cam2", KEY)
    chk("both click at once: one key", n == 1, n); chk("its source is known as taken", passed("execute if data storage last_ember:keys k.drop_source{got:1b}")); chk("the phantoms leave", wait(lambda: count("@e[type=minecraft:phantom]") == 0, 5))
    time.sleep(1.5); chk("the bowl is empty", level() == 0, level()); [click_on(p, "le.eybowl") for p in ("Cam", "Cam2")]; time.sleep(1.2); chk("no second key, no second count", have("Cam", KEY) + have("Cam2", KEY) == 1 and sc("#dr") == 3, sc("#dr")); R("clear @a " + KEY)

def t_ore():
    print("[ore] (the saved world)"); R("save-all flush"); time.sleep(1.5); o = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/eyrie_check.py")], capture_output=True, text=True).stdout
    for l in o.splitlines():
        if "ore" in l or "live" in l or "infested" in l: chk(l[5:], l.startswith("ok"))
    o = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/r2_scan.py")], capture_output=True, text=True); chk("no ore outside the mine in the whole region", "ore: 0 outside" in o.stdout, o.stdout[-400:])

F = "@e[type=minecraft:silverfish]"; MID = [-961.5, 73, -405.5]
def t_silverfish():
    print("[silverfish]"); stage(); fresh(); away(); safe("Cam"); R(f"kill {F}"); a = [-961.5, 73, -396.5]; tpp("Cam", *a, 180); time.sleep(3); tc.act("Cam", "!fwd_on"); wait(lambda: pos("Cam")[2] < -424, 12, 0.1); tc.act("Cam", "!fwd_off"); time.sleep(0.5)
    chk("through the live part without a blow: no silverfish", pos("Cam")[2] < -423 and count(F) == 0, (pos("Cam"), count(F)))
    # a real dig: the wall of the drift (the nearest infested block beside z -405)
    R("effect give Cam minecraft:haste infinite 9 true"); R("item replace entity Cam weapon.mainhand with minecraft:diamond_pickaxe[enchantments={\"minecraft:efficiency\":5}]"); q = next((x, y, z) for z in range(-404, -400) for y in (74, 73) for x in (-964, -960) if passed(f"execute if block {x} {y} {z} #last_ember:eyrie_infested")); tpp("Cam", -961.5, 73, q[2] + 0.5); time.sleep(0.8); look("Cam", q[0] + 0.5, q[1] + 0.5, q[2] + 0.5)
    tc.act("Cam", "!attack_on"); hit = wait(lambda: count(F) >= 1, 6, 0.1); tc.act("Cam", "!attack_off"); chk("a dug block lets a silverfish out", hit, q); R(f"kill {F}"); R("item replace entity Cam weapon.mainhand with minecraft:air")
    n = 0; tot = []
    for i in range(6):
        tpp("Cam", *MID); R(f"kill {F}"); st("#fc", 0); w = sc("#woken"); R(f'summon minecraft:silverfish {MID[0]} 73 {MID[2] - 1.2} {{Tags:["le.test"],NoAI:1b,Health:8f}}'); time.sleep(0.6); look("Cam", MID[0], 73.1, MID[2] - 1.2); time.sleep(0.3)
        R("damage @e[tag=le.test,limit=1] 1 minecraft:player_attack by Cam"); wait(lambda: sc("#woken") > w, 0.8, 0.1)      # the agent has no click on an entity: the blow of Cam by command (the same trigger)
        d = sc("#woken") - w; tot.append((d, count(F))); n += 1 <= d <= 3 and count(F) >= d
        if i == 0:
            w = sc("#woken"); R("damage @e[tag=le.test,limit=1] 1 minecraft:player_attack by Cam"); time.sleep(0.3); chk("a second blow within 2 s wakes nothing", sc("#woken") == w); time.sleep(2.2); R("damage @e[tag=le.test,limit=1] 1 minecraft:player_attack by Cam"); time.sleep(0.4); chk("after 2 s it does", sc("#woken") > w)
    chk("a blow at one wakes 1..3 blocks round it, one comes out of each", n == 6, tot); R(f"kill {F}")

def t_cap():
    print("[cap]"); stage(); fresh(); away(); safe("Cam"); tpp("Cam", *MID); R(f"kill {F}"); time.sleep(3); [R(f"summon minecraft:silverfish {MID[0] + (i % 3) - 1} 73 {MID[2] - 6 + i % 5}") for i in range(20)]; time.sleep(1.5); chk("20 come, 12 stay", count(F) == 12, count(F)); R(f"kill {F}"); time.sleep(1.5)

def bars(): g = M["grate"]; return sum(passed("execute if block %d %d %d minecraft:iron_bars" % (x, y, g[2])) for x in range(g[0], g[3] + 1) for y in range(g[1], g[4] + 1))
def t_grate():
    print("[grate]"); stage(); fresh(); away(); g = M["grate"]; cx = g[0] + 1.5; tpp("Cam", cx, 86, g[2] - 1.3, 0, 0); time.sleep(4.5); chk("shut: 9 bars", bars() == 9, bars()); click_on("Cam", "le.eygrate"); time.sleep(0.8); chk("from the chasm it stays shut", bars() == 9 and sc("#grate") == 0)
    tpp("Cam", cx, 86, g[2] + 2.6, 180, 0); time.sleep(0.8); click_on("Cam", "le.eygrate"); chk("from the mine it opens", wait(lambda: bars() == 0, 2) and sc("#grate") == 1, bars()); time.sleep(3); chk("for ever, no boxes left", bars() == 0 and count("@e[type=minecraft:interaction,tag=le.eygrate]") == 0)
    tc.act("Cam", "!fwd_on"); ok_ = wait(lambda: pos("Cam")[2] < g[2] - 1, 5); tc.act("Cam", "!fwd_off"); chk("he walks through", ok_, pos("Cam"))

def t_carts():
    print("[carts]"); stage(); fresh(); c = MN["carts"]; q = MN["portal"]; tpp("Cam", q[0], q[1], q[2] - 5); away(); time.sleep(4); R("tp @e[type=minecraft:minecart,tag=le.eyc1,limit=1] %s %s %s" % (q[0], q[1], q[2] - 9)); time.sleep(2.5); n = lambda i: count("@e[type=minecraft:minecart,tag=le.eyc%d,x=%s,y=%s,z=%s,distance=..2]" % (i, *c[i - 1]))
    chk("somebody near: it stays where it was left", n(1) == 0 and n(2) == 1, (n(1), n(2))); tpp("Cam", -962.5, 73, -405.5); chk("nobody within 32: it is back", wait(lambda: n(1) == 1, 5) and count("@e[type=minecraft:minecart,tag=le.eycart]") == 2, count("@e[type=minecraft:minecart,tag=le.eycart]"))
    R("kill @e[type=minecraft:minecart,tag=le.eyc2]"); chk("a broken one too", wait(lambda: n(2) == 1, 5)); st("#wind_off", 0)

def t_zones():
    print("[zones]"); stage(); fresh(); away()
    for n, q, m in (("the yard", (-1008.5, 141, -480.5), "adventure"), ("the bridge", (BX, 141, -453.5), "adventure"), ("the top of the tower", M["tower"]["top"], "adventure"), ("the grotto", G["stand"][0], "adventure"), ("the terrace", (-1024.5, 141, -430.5), "survival"), ("the floor of the chasm", (-1040.5, None, -480.5), "survival"), ("the old stair", M["stair"]["way"][20], "survival"), ("the mine", MN["warn"], "survival")):
        q = list(q)
        if q[1] is None: R(f"execute positioned {q[0]} 200 {q[2]} positioned over motion_blocking run tp Cam ~ ~ ~")
        else: tpp("Cam", *q)
        time.sleep(1.2); chk(f"{n}: {m}", passed(f"execute if entity @a[name=Cam,gamemode={m}]"), R("data get entity Cam playerGameType"))
    R("gamemode survival Cam"); tpp("Cam", -1008.5, 141, -478.5); time.sleep(2)
    for n, q, gone in (("the yard", (-1006.5, 141, -482.5), True), ("the tower", (-1023.5, 141, -485.5), True), ("the grotto", (-1005.5, 99, -481.5), True), ("the floor of the chasm", (-994.5, 88, -497.5), False)):
        # (T-053: once a second down into the void, 2.5 s of dying there)
        R(f'summon minecraft:zombie {q[0]} {q[1]} {q[2]} {{Tags:["le.tz"],PersistenceRequired:1b,Invulnerable:1b,NoGravity:1b,NoAI:1b}}'); (wait(lambda: not count("@e[type=minecraft:zombie,tag=le.tz]"), 5) if gone else time.sleep(5)); c = count("@e[type=minecraft:zombie,tag=le.tz]"); chk(f"a monster in {n}: {'goes' if gone else 'stays'}", (c == 0) == gone, c); R("kill @e[tag=le.tz]")

def t_restart():
    print("[restart] in the middle of the count"); stage(); fresh(); R("difficulty peaceful"); bowl_look("Cam"); away(); time.sleep(3); st("#dr", 1); st("#dt", 118); st("#grate", 1); time.sleep(4); away("Cam"); time.sleep(1.5); a = sc("#dt"); R("save-all flush"); tv.restart(); [tc.act(p, "!sneak_off") for p in ("Cam", "Cam2")]; R("gamemode survival @a")
    chk("the count and the grate are kept", sc("#dr") == 1 and sc("#dt") == a and sc("#grate") == 1, (sc("#dr"), a, sc("#dt"))); bowl_look("Cam"); time.sleep(4); chk("it goes on with two parts in the bowl", sc("#dt") > a and level() == 2, (sc("#dt"), level()))
    chk("everybody once", all(count(t) == 1 for t in ("@e[type=minecraft:mannequin,tag=le.eyman]", "@e[type=minecraft:interaction,tag=le.eybowl]", "@e[type=minecraft:interaction,tag=le.eytalk]", "@e[type=minecraft:villager,tag=le.tr_r2_falconer]")))
    safe("Cam"); tpp("Cam", BX, 141, -446.5, 0); g0 = sc("#gusts"); chk("the wind blows", wait(lambda: sc("#gusts") > g0, 9)); R("difficulty easy"); fresh()

def t_perf():
    print("[perf] two on the bridge and at the bowl"); stage(); fresh(); safe("Cam", "Cam2"); tpp("Cam", BX, 141, -453.5); bowl_look("Cam2"); time.sleep(3); st("#dr", 1); st("#dt", 0)
    e = dict(os.environ, LE_N="16", LE_OFF="r2/second r2/quick"); o = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/r2_load.py")] + PERF, env=e, capture_output=True, text=True); print(o.stdout[-1500:], o.stderr[-300:])
    m = re.search(r"mean (-?[\d.]+)", o.stdout); chk("the modules of Р2 add at most 0.3 ms per tick (sprint)", bool(m) and float(m.group(1)) <= 0.3, m and m.group(1)); t_profile()
def t_profile():      # `tick sprint` drifts by 0.5 ms in the cloud (T-042): the same by the profiler, with the ticks of the gust
    print("[profile]"); stage(); fresh(); safe("Cam", "Cam2"); [R(f"effect give {p} minecraft:regeneration infinite 4 true") for p in ("Cam", "Cam2")]; tpp("Cam", BX, 141, -453.5); bowl_look("Cam2"); time.sleep(3); st("#dr", 1); st("#dt", 15)
    v = profile(); chk("two on the bridge and at the bowl, a wave of phantoms: at most 0.3 ms per tick (profiler)", v is not None and v <= 0.3, v); print("       ", v)
    fresh(); tpp("Cam", 0.5, 103, 12.5); tpp("Cam2", 8.5, 103, 4.5); time.sleep(8); v = profile(); chk("nobody in Р2: at most 0.01", v is not None and v <= 0.01, v); print("       ", v)
def profile():
    import glob, zipfile
    d = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(d)); R("perf start"); wait(lambda: set(glob.glob(d)) - old, 30, 1); time.sleep(2); z = max(set(glob.glob(d)) - old, key=os.path.getmtime)
    t = zipfile.ZipFile(z).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]; ms = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1))
    v = re.findall(r"function last_ember:(?:region/r2_(?:second|quick)|eyrie/gen/wind_tick)\(\d+/\d+\) - [\d.]+%/([\d.]+)%", t); return round(sum(map(float, v)) / 100 * ms, 4) if v else None
PERF = [str(v) for v in (BX, 141, -453.5, *G["stand"][0])]
ALL = "build wind stand fall stairs trade talk drip pause phantoms key ore silverfish cap grate carts zones restart perf".split()
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL:
        t1 = time.time(); globals()["t_" + k](); print(f"   ({time.time() - t1:.0f} s)", flush=True)
    R("tick rate 20"); st("#wind_off", 0); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
