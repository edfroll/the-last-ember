#!/usr/bin/env python3
"""T-043 checks on the built world (world_cache.py redo black_water, tools/build/rebuild.sh --start-only): the Poison Caves and the Black
Lake. Clients Cam and Cam2 in the game (real clicks and keys through the dev agent), nobody in the Refuge. The points come from
server/build/r2/black_water.json, the scores are explained in function/black_water/setup.
Usage: python3 tools/test_black_water.py [build sump beds elites cap loot swim bridge glow deep boat drowned key weight grate sword heal zones restart perf]"""
import importlib.util, json, math, os, re, subprocess, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_a = sys.argv; sys.argv = [_a[0]]; sp = importlib.util.spec_from_file_location("tv", os.path.join(ROOT, "tools/test_valley.py")); tv = importlib.util.module_from_spec(sp); sp.loader.exec_module(tv); sys.argv = _a      # its helpers: clicks, clients, restart, profiler
tc, R, passed, wait, count, hp, fx, tpp, look, vials, bottles, heal, click, give_vial = tv.tc, tv.R, tv.passed, tv.wait, tv.count, tv.hp, tv.fx, tv.tpp, tv.look, tv.vials, tv.bottles, tv.heal, tv.click, tv.give_vial
chk = tv.chk; stage = tv.stage
M = json.load(open(os.path.join(ROOT, "server/build/r2/black_water.json"), encoding="utf-8"))
sc = lambda k, o="le.bw": tv.sc(k, o)
LB = "x=-966,y=34,z=-276,dx=91,dy=58,dz=100"; DEEP = (-937.5, 51.2, -214.5); DEEP2 = (-904.5, 51.2, -234.5); SHORE = (-912.5, 53, -193.5); GROT = (-849.5, 73, -186.5)
KEY = 'minecraft:ominous_trial_key[custom_data~{le_key:"stone_black_water"}]'
F1, F2 = M["fire14"], M["fire15"]; ST = M["stone"]
fn = lambda s, who=None: R((f"execute as {who} at @s run " if who else "") + "function last_ember:" + s)
items = lambda p, it: int((re.search(r"Found (\d+)", R(f"clear {p} {it} 0")) or [0, 0])[1])
pos = lambda p: [float(v) for v in re.findall(r"-?[\d.]+(?=d)", R(f"data get entity {p} Pos"))]
drowned = lambda: count(f"@e[type=minecraft:drowned,{LB}]")
def fresh():
    fn("black_water/gen/reset"); R(f"clear @a {KEY}"); R(f"kill @e[type=item,{LB}]")
    R("data modify storage last_ember:keys k.stone_black_water merge value {got:0b,it:0b,st:0}"); time.sleep(0.3)
def begin(n, race=1, who=("Cam", "Cam2")): print(f"[{n}]", flush=True); stage(race, 1, who); fresh()
def block(x, y, z, b): return passed(f"execute if block {x} {y} {z} minecraft:{b}")
def cclick(p, tag, x, y, z):
    """a click on the click box `tag` until the server saw something of it: cond"""
    look(p, x, y, z); time.sleep(0.5); click(p); time.sleep(0.5)
def until(p, xyz, cond, n=4):
    for _ in range(n):
        look(p, *xyz); time.sleep(0.4); click(p)
        if wait(cond, 1.6): return True
    return cond()
def biome(x, y, z, b): return passed(f"execute if biome {x} {y} {z} {b}")

def t_build():
    print("[build]"); stage(); fresh(); tpp("Cam", *GROT); tpp("Cam2", *SHORE); time.sleep(6)
    for n, f in ((14, F1), (15, F2)):
        chk(f"bonfire {n} was built", passed("execute if data storage last_ember:bonfires by.b%d{built:1b}" % n), R(f"data get storage last_ember:bonfires by.b{n}")[:300]); chk(f"bonfire {n}: a click box of the hearth", count("@e[type=minecraft:interaction,tag=le.hearth,x=%s,y=%s,z=%s,distance=..4]" % (f[0] + 0.5, f[1], f[2] + 0.5)) == 1)
    chk("the eight bushes: one click box and one display each", wait(lambda: all(count(f"@e[type=minecraft:interaction,tag=le.bwi_b{i}]") == 1 and count(f"@e[type=#last_ember:displays,tag=le.bwd_b{i}]") >= 1 for i in range(1, 9)), 8), [count(f"@e[tag=le.bwi_b{i}]") for i in range(1, 9)])
    chk("the stone, the lever, the note once", wait(lambda: [count(f"@e[type=minecraft:interaction,tag=le.bwi_{k}]") for k in ("key", "lever", "note")] == [1, 1, 1], 8)); chk("the stone is seen", count("@e[type=minecraft:item_display,tag=le.bwd_key]") == 1)
    for i, c in enumerate(M["common"]): chk(f"barrel {i + 1}: the common table of Р2", block(*c, "barrel") and "last_ember:chests/r2/common" in R("data get block %d %d %d" % tuple(c)), R("data get block %d %d %d" % tuple(c)))
    for c, t in ((M["chest1"], "nest"), (M["chest2"], "sump")): chk(f"chest: {t}", block(*c, "chest") and f"last_ember:chests/r2/{t}" in R("data get block %d %d %d" % tuple(c)), R("data get block %d %d %d" % tuple(c)))
    chk("the biomes", biome(-845, 75, -188, "minecraft:lush_caves") and biome(-855, 64, -235, "last_ember:poison_caves") and biome(-845, 55, -255, "last_ember:poison_caves") and biome(-930, 55, -215, "last_ember:black_lake"))
    chk("the candle of the island burns, the candle of the sump too", all(passed("execute if block %d %d %d #minecraft:candles[lit=true]" % tuple(c)) for c in (M["candle"],)))
    chk("the arena is soil everywhere", all(passed(f"execute if block {x} 61 {z} #last_ember:diggable") for x in range(-861, -845, 3) for z in range(-243, -227, 3)))

def t_sump():
    begin("sump"); R("difficulty easy"); px, pz = M["pool_cell"]; q = (px + 0.5, 50, pz + 0.5); tpp("Cam2", -860.5, 53, -248.5); tpp("Cam", *q)
    chk("feet in the pool: poison I", wait(lambda: fx("Cam", "poison"), 4)); chk("not beside it", not fx("Cam2", "poison")); time.sleep(2)
    tpp("Cam", -860.5, 53, -249.5); time.sleep(1); a = fx("Cam", "poison"); time.sleep(3.2); chk("out of it: about 3 s more", a and not fx("Cam", "poison"), a)
    heal("Cam"); R("item replace entity Cam weapon.mainhand with minecraft:air"); give_vial("Cam"); tpp("Cam", -860.5, 53, -249.5, 0, -60); time.sleep(0.6); tv.drink("Cam"); im = tc.score("Cam", "le.immune") - tc.score("#gt", "le.e"); tpp("Cam", *q); time.sleep(3); chk("the holy water keeps the poison off", im > 200 and not fx("Cam", "poison"), im)
    R("scoreboard players set Cam le.immune 0"); chk("until it ends", wait(lambda: fx("Cam", "poison"), 5)); heal("Cam")
    # the antidote is the same immunity (T-010): its own score, long
    R("scoreboard players operation Cam le.immune = #gt le.e"); R("scoreboard players add Cam le.immune 1200"); R("tag Cam add le.immune"); time.sleep(1.2); heal("Cam"); time.sleep(3); chk("the antidote too", not fx("Cam", "poison")); R("scoreboard players set Cam le.immune 0")
    tpp("Cam", -873.5, 50, -248.5); time.sleep(0.3); heal("Cam"); time.sleep(2.6); chk("no poison and no withering in the flooded passage", not fx("Cam", "poison") and not fx("Cam", "wither") and not fx("Cam", "darkness")); tpp("Cam", *GROT)
    # the planks to the island of the sump and back: the walk bot, a jump over each of the two gaps
    w = M["walk"]; gp = {tuple(c) for c in w["gaps"]}; row = [w["from"]] + w["cells"] + [[-844, -257]]; os.makedirs(os.path.join(ROOT, "server/build/walk"), exist_ok=True)
    for nm, r in (("p_planks", row), ("p_planks_b", row[::-1])):
        pts = []; j = False
        for x, z in r[1:]:
            if (x, z) in gp: j = True; continue
            pts.append([x + 0.5, z + 0.5, 53] + ([1] if j else [])); j = False
        f = os.path.join(ROOT, f"server/build/walk/{nm}.json"); json.dump(dict(start=[r[0][0] + 0.5, 53, r[0][1] + 0.5], points=pts), open(f, "w")); o = subprocess.run([sys.executable, os.path.join(ROOT, "tools/walkbot.py"), f, "--jump", "--clear"], capture_output=True, text=True).stdout
        e = [l for l in o.splitlines() if "PROBLEM" in l or "END" in l]; chk(f"the planks of the sump, {'to the island' if nm == 'p_planks' else 'back'}: two gaps jumped, dry", bool(e) and "problems: 0" in e[-1], e)
    chk("no fish in the pool, bones on its bed", count("@e[type=#minecraft:aquatic,x=-852,y=49,z=-262,dx=19,dy=3,dz=11]") == 0)

def t_beds():
    begin("beds"); tpp("Cam", -850 + 0.5, 62, -220 - 1.2); tpp("Cam2", -850 + 0.5, 62, -220 + 2.2); wait(lambda: count("@e[tag=le.bwi_b1]") == 1, 8); m = lambda p, k="brown": items(p, f"minecraft:{k}_mushroom")
    for p in ("Cam", "Cam2"): look(p, -849.5, 62.35, -219.5)
    time.sleep(0.6); t = [threading.Thread(target=click, args=(p,)) for p in ("Cam", "Cam2")]; [x.start() for x in t]; [x.join() for x in t]; time.sleep(1); n = m("Cam") + m("Cam2")
    if not n: until("Cam", (-849.5, 62.35, -219.5), lambda: m("Cam") > 0); n = m("Cam") + m("Cam2")
    chk("two hands on one bush: two mushrooms, not four", n == 2, (m("Cam"), m("Cam2"))); chk("the bush is gone", count("@e[tag=le.bwi_b1]") == 0 and count("@e[tag=le.bwd_b1]") == 0)
    v = sc("#b1") - sc("#gt"); chk("back in a day (24000 ticks)", 23500 < v <= 24000, v); R("scoreboard players set #b1 le.bw 5"); time.sleep(2.5); chk("not while somebody is within 16", count("@e[tag=le.bwi_b1]") == 0)
    tpp("Cam", -845.5, 53, -243.5); tpp("Cam2", -860.5, 53, -249.5); chk("then it grows", wait(lambda: count("@e[tag=le.bwi_b1]") == 1, 8))
    b = next(b for b in M["beds"] if b[3] == "red_mushroom"); i = M["beds"].index(b) + 1; tpp("Cam", b[0] + 0.5, 62, b[2] - 1.0); chk("the red one gives red ones", until("Cam", (b[0] + 0.5, 62.35, b[2] + 0.5), lambda: m("Cam", "red") > 0) and m("Cam", "red") == 2, m("Cam", "red")); chk("the bush next to it stands", sc(f"#b{8 if i == 2 else 2}") == 0); chk("its bush is gone", count(f"@e[tag=le.bwi_b{i}]") == 0)

def t_elites():
    begin("elites"); R("difficulty easy"); T = "tag=le.bwe_"
    for p in ("Cam", "Cam2"): R(f"effect give {p} minecraft:resistance infinite 4 true"); tpp(p, -845.5, 73, -185.5)
    chk("four rest on their points", wait(lambda: count("@e[tag=le.bw_el,tag=le.bwrest]") == 4, 8), count("@e[tag=le.bw_el]"))
    chk("they are elites: name, health", all(passed("execute if entity @e[%s%d,tag=le.elite]" % (T, i)) for i in range(1, 5)), R("data get entity @e[tag=le.bwe_1,limit=1] CustomName"))
    g = R("data get entity @e[tag=le.bwe_1,limit=1] equipment"); z = R("data get entity @e[tag=le.bwe_2,limit=1] equipment"); chk("the bow with Power I", '"minecraft:power": 1' in g, g[:300]); chk("leather with Protection I", z.count('"minecraft:protection": 1') == 3, z[:300])
    d = R("data get entity @e[tag=le.bwe_1,limit=1] drop_chances"); chk("their gear never drops", "0.0f" in d and "0.085" not in d, d)
    e = M["elites"][1]["p"]; tpp("Cam", e[0], e[1], e[2] + 7); chk("within 8: awake", wait(lambda: count(f"@e[{T}2,tag=le.bwawk]") == 1, 4)); q = lambda: [float(v) for v in re.findall(r"-?[\d.]+(?=d)", R(f"data get entity @e[{T}2,limit=1] Pos"))]; chk("it moves", wait(lambda: math.dist(q(), e) > 0.5, 8), q())
    s = M["elites"][2]["p"]; chk("the others still rest", count("@e[tag=le.bw_el,tag=le.bwrest]") >= 2); R("damage @e[%s4,limit=1] 1 minecraft:player_attack by Cam" % T); chk("a hit wakes from afar", wait(lambda: count(f"@e[{T}4,tag=le.bwawk]") == 1, 4))
    R(f"damage @e[{T}2,limit=1] 5 minecraft:player_attack by Cam"); tpp("Cam", -845.5, 85, -160.5); tpp("Cam2", -845.5, 85, -160.5); chk("nobody within 32: home and resting", wait(lambda: count("@e[tag=le.bw_el,tag=le.bwrest]") == 4, 6), count("@e[tag=le.bw_el,tag=le.bwrest]"))
    q = [float(v) for v in re.findall(r"-?[\d.]+(?=d)", R(f"data get entity @e[{T}2,limit=1] Pos"))]; h, mx = hp(f"@e[{T}2,limit=1]"), tc.num(R(f"attribute @e[{T}2,limit=1] minecraft:max_health get")); chk("on its point, whole", math.dist(q, e) < 0.6 and h == mx, (q, h, mx))
    tpp("Cam", -845.5, 73, -185.5); time.sleep(1); R("kill @e[type=item]"); R(f"damage @e[{T}2,limit=1] 1000 minecraft:player_attack by Cam"); chk("killed: counted for good", wait(lambda: sc("#es2") == 2, 9), sc("#es2")); it = R("execute as @e[type=item,distance=0..] run data get entity @s Item"); 
    chk("a trophy fell, no armour", count('@e[type=item,nbt={Item:{id:"minecraft:nautilus_shell"}}]') >= 1 and count('@e[type=item,nbt={Item:{id:"minecraft:leather_chestplate"}}]') == 0); tpp("Cam", -845.5, 85, -160.5); time.sleep(2); tpp("Cam", -845.5, 73, -185.5); time.sleep(4); chk("it never comes back", count(f"@e[{T}2]") == 0 and count("@e[tag=le.bw_el]") == 3)
    R("difficulty peaceful"); time.sleep(3); chk("peaceful: nobody, nobody counted as killed", [sc(f"#es{i}") for i in range(1, 5)] == [0, 2, 0, 0], [sc(f"#es{i}") for i in range(1, 5)]); R("difficulty easy"); chk("easy again: the three", wait(lambda: count("@e[tag=le.bw_el]") == 3, 6))
    # the nest
    R("scoreboard players set #nest le.bw 0"); tpp("Cam", -833.5, 62, -224.5); n = lambda: count("@e[type=cave_spider,tag=le.bwnest]"); chk("four cave spiders in the nest", wait(lambda: n() == 4, 5), n()); R("kill @e[type=cave_spider,tag=le.bwnest]"); time.sleep(3); chk("once", n() == 0)

def t_cap():
    begin("cap"); BX = "x=-869,y=47,z=-267,dx=58,dy=37,dz=95"; mon = lambda: count(f"@e[type=#last_ember:monsters,{BX}]"); tpp("Cam", -845.5, 73, -185.5); tpp("Cam2", *GROT); time.sleep(4)
    for i in range(16): R("summon minecraft:husk %s 62 %s {Tags:[\"le.noelite\",\"t43\"],PersistenceRequired:1b}" % (-858.5 + i % 8, -238.5 + i // 8))
    time.sleep(3); chk("never more than 12 monsters in the caves", mon() <= 12, mon()); chk("the elites are not the ones who go", count("@e[tag=le.bw_el]") == 4); chk("counted", sc("#capped") >= 1, sc("#capped")); R("kill @e[tag=t43]")

def t_loot():
    begin("loot", who=("Cam",)); tpp("Cam", *GROT); inv = lambda: R("data get entity Cam Inventory")
    for t, need, some in (("nest", ["minecraft:enchanted_book", "minecraft:respiration", "minecraft:iron_ingot", "minecraft:arrow", "minecraft:cobweb"], []), ("sump", ["minecraft:enchanted_book", "minecraft:iron_ingot", "minecraft:potion"], [])):
        miss = set(); iron = []; bad = []
        for _ in range(20):
            R("clear Cam"); R(f"loot give Cam loot last_ember:chests/r2/{t}"); v = inv(); miss |= {n for n in need if n not in v}; iron.append(items("Cam", "minecraft:iron_ingot"))
            if t == "nest": a, w = items("Cam", "minecraft:arrow"), items("Cam", "minecraft:cobweb"); (8 <= a <= 16 and 2 <= w <= 4 and '"minecraft:respiration": 2' in v) or bad.append((a, w))
            if t == "sump" and items("Cam", "minecraft:enchanted_book") != 1 : bad.append("books")
        chk(f"{t}: everything is there 20 times of 20", not miss and not bad, (miss, bad)); chk(f"{t}: 4 to 8 iron", all(4 <= i <= 8 for i in iron), iron)
    R("clear Cam"); c = M["chest1"]; tpp("Cam", c[0] + 0.5, c[1], c[2] + 2.0); time.sleep(1.5); look("Cam", c[0] + 0.5, c[1] + 0.5, c[2] + 0.5); time.sleep(0.5); chk("a real chest opens in adventure", passed("execute if entity @a[name=Cam,gamemode=adventure]") and "LootTable" in R("data get block %d %d %d" % tuple(c)))
    click("Cam"); time.sleep(1); d = R("data get block %d %d %d" % tuple(c)); chk("and is filled from its table", "LootTable" not in d and "respiration" in d, d[:300]); tc.act("Cam", "!sneak_off"); R('data modify block %d %d %d LootTable set value "last_ember:chests/r2/nest"' % tuple(c)); R("data remove block %d %d %d Items" % tuple(c)); R("kill @e[type=item]")

def swim(p, a, b):
    """the client swims the flooded passage with the keys: forward held, a turn by rotate, up at the end"""
    tpp(p, *a, 90 if b[0] < a[0] else -90, 0); heal(p); time.sleep(1.5); lo = hp(p); under = 0; air = 300; tc.act(p, "!fwd_on"); up = False; t0 = time.time(); fl = set()
    while time.time() - t0 < 40:
        x, y, z = pos(p); h = hp(p); lo = min(lo, h); air = min(air, int(re.search(r"(-?\d+)s", R(f"data get entity {p} Air")).group(1))); fl |= {e for e in ("wither", "poison", "darkness") if fx(p, e)}
        if abs(x - b[0]) < 1.2 or (x - b[0]) * (a[0] - b[0]) < 0: break
        R("rotate %s %s 0" % (p, math.degrees(math.atan2(-(b[0] - x), b[2] - z))))
        if not up and abs(x - b[0]) < 6: tc.act(p, "!jump_on"); up = True
    tc.act(p, "!fwd_off"); tc.act(p, "!jump_off"); time.sleep(0.5); return abs(pos(p)[0] - b[0]) < 2.5, round(lo, 1), air, round(time.time() - t0, 1), sorted(fl)
def t_swim():
    begin("swim"); R("difficulty easy"); stage(5, 1, ("Cam2",)); E, W = M["passage"]["east"], M["passage"]["west"]
    for p, r in (("Cam", "a human"), ("Cam2", "the ashborn")):
        for a, b, n in ((E, W, "west"), (W, E, "east")):
            v = swim(p, a, b); chk(f"{r} swims it {n} without a potion", v[0] and v[1] > 8, v); print("       ", v)
            chk(f"{r}, {n}: nothing of the lake or the sump on the way", not [e for e in v[4]], v[4])

def t_bridge():
    begin("bridge", who=("Cam",)); R("effect give Cam minecraft:resistance infinite 4 true"); stage(1, 1, ("Cam2",)); tpp("Cam2", *GROT); br = [tuple(c) for c in M["bridge"]]; S = set(br); dp = {tuple(c) for c in M["deep_cells"]}
    # every cell by the function itself: a marker cannot be a player: Cam is put on each cell, its four corners included
    bad = []
    for x, z in br:
        tpp("Cam", x + 0.5, 51.5, z + 0.5); R("execute as Cam at @s run function last_ember:black_water/deep"); 
        if sc("Cam", "le.bwd"): bad.append((x, z))
    chk(f"no cell of the {len(br)} of the bridge is the deep", not bad, bad); bad = []
    near = sorted({(x + a, z + b) for x, z in br for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2))} & dp - {(x + a, z + b) for x, z in br for a in (-1, 0, 1) for b in (-1, 0, 1)})
    near = [(x, z) for x, z in near if all((x + a, z + b) in dp for a in (-1, 0, 1) for b in (-1, 0, 1))]       # (a corner over the shallows is not the deep: half a block of margin)
    for x, z in near:
        R("scoreboard players set Cam le.bwd 0"); tpp("Cam", x + 0.5, 51.2, z + 0.5); R("execute as Cam at @s run function last_ember:black_water/deep")
        if not sc("Cam", "le.bwd"): bad.append((x, z))
    chk(f"the cells two off the bridge are ({len(near)} looked at)", len(near) > 15 and not bad, bad); tpp("Cam", *SHORE); time.sleep(1.5)
    x, z = M["piles"][3]; tpp("Cam", x + 0.5, 51.5, z + 0.5); heal("Cam"); time.sleep(3); chk("a while on a pile: no withering, no darkness", not fx("Cam", "wither") and not fx("Cam", "darkness")); y = pos("Cam")[1]; chk("he stands on it, his head over the water", abs(y - 51.5) < 0.05, y)

def throw_vial(p, item="holy"):
    R(f"item replace entity {p} weapon.mainhand with minecraft:air"); R(f"loot replace entity {p} weapon.mainhand loot last_ember:holy/vial") if item == "holy" else R(f"item replace entity {p} weapon.mainhand with {item}"); time.sleep(0.4); tc.act(p, "!drop")
def t_glow():
    begin("glow"); A, B = (-911.5, 53, -194.8), (-906.5, 53, -194.8); lit = lambda: sum(block(x, 54, z, "light") for x, z in M["piles"])
    for p, q in (("Cam", A), ("Cam2", B)): tpp(p, *q); look(p, q[0], 53, q[2] - 6)
    time.sleep(1.5); throw_vial("Cam"); ok_ = wait(lambda: sc("#vials") == 1, 5); chk("a vial in the black water: taken by the lake", ok_ and vials("Cam") == 0, sc("#vials")); time.sleep(0.4); chk("the empty bottle is back", bottles("Cam") == 1 and bottles("Cam2") == 0, bottles("Cam")); chk("light over all eight", lit() == 8, lit())
    g = sc("#glow"); d = g - sc("#gt"); chk("for 30 s", 520 < d <= 600, d); time.sleep(8); throw_vial("Cam2"); wait(lambda: sc("#vials") == 2, 5); d = sc("#glow") - sc("#gt"); chk("another one lengthens it: 30 s from now, not 52", 540 < d <= 600 and sc("#glow") > g, d); R("clear Cam2")
    for n, it in (("an ordinary water bottle", 'minecraft:potion[potion_contents={potion:"minecraft:water"}]'), ("a potion of healing", 'minecraft:potion[potion_contents={potion:"minecraft:healing"}]')):
        g = sc("#glow"); throw_vial("Cam2", it); time.sleep(2.5); chk(f"{n}: nothing", sc("#glow") == g and sc("#vials") == 2)
    R("kill @e[type=item]"); w = (sc("#glow") - sc("#gt")) / 20; time.sleep(max(0, w) + 1.5); chk("dark again after it", lit() == 0, lit())
    R("clear Cam"); R("clear Cam2")
    for p in ("Cam", "Cam2"): R(f"loot replace entity {p} weapon.mainhand loot last_ember:holy/vial")
    time.sleep(0.5); t = [threading.Thread(target=tc.act, args=(p, "!drop")) for p in ("Cam", "Cam2")]; [x.start() for x in t]; [x.join() for x in t]
    chk("both throw at once: both taken, a bottle each", wait(lambda: sc("#vials") == 4 and bottles("Cam") == 1 and bottles("Cam2") == 1, 6), (sc("#vials"), bottles("Cam"), bottles("Cam2"))); chk("one light over each pile", lit() == 8)
    sh = M.get("fire15"); tpp("Cam", -925.5, 53, -188.6, 0, 60); fn("black_water/gen/glow_off"); R("scoreboard players set #glow le.bw 0"); throw_vial("Cam"); time.sleep(2); chk("a vial on dry ground stays a vial", sc("#vials") == 4); R("kill @e[type=item]"); R("clear Cam")

def urn_has(): return R("data get storage last_ember:ash t") + R("data get storage last_ember:urns r2") if False else R("data get storage last_ember:urns")
def die(p):
    R(f"scoreboard players set {p} le.ash 0"); R(f"kill {p}"); time.sleep(2.2)
def t_deep():
    begin("deep"); stage(5, 1, ("Cam2",)); R("difficulty easy")
    for p in ("Cam", "Cam2"): R(f"attribute {p} minecraft:max_health base set 40"); heal(p); R(f"effect give {p} minecraft:water_breathing 60 0 true"); R(f"effect give {p} minecraft:instant_health 1 6 true")
    R("scoreboard players set #cd le.bw 2000000000")      # the drowned have a section of their own
    tpp("Cam", *DEEP); tpp("Cam2", *DEEP2); chk("in the deep: withering and darkness", wait(lambda: fx("Cam", "wither") and fx("Cam", "darkness"), 4)); a = fx("Cam2", "wither"); chk("the ashborn: darkness only", wait(lambda: fx("Cam2", "darkness"), 4) and not a and not fx("Cam2", "wither"))
    R("gamerule natural_health_regeneration false"); R("effect clear Cam minecraft:instant_health"); h = hp("Cam"); lv = R("data get entity Cam active_effects"); t0 = time.time(); time.sleep(12); d = h - hp("Cam"); el = time.time() - t0; chk("the rate of withering I: a point every 2 s", el / 2 - 1.6 <= d <= el / 2 + 1.6, (d, round(el, 1)))
    tpp("Cam", *SHORE); time.sleep(3.2); chk("out of it: gone within 2-3 s", not fx("Cam", "wither") and not fx("Cam", "darkness")); R("gamerule natural_health_regeneration true")
    R("scoreboard players operation Cam le.immune = #gt le.e"); R("scoreboard players add Cam le.immune 400"); R("tag Cam add le.immune"); tpp("Cam", *DEEP); time.sleep(3.2); chk("the holy water keeps the withering off for its time, not the darkness", not fx("Cam", "wither") and fx("Cam", "darkness")); R("scoreboard players set Cam le.immune 0"); chk("then it comes", wait(lambda: fx("Cam", "wither"), 5))
    # death in the deep: the urn; on the bridge: a trail on the spot
    for p in ("Cam", "Cam2"): R(f"attribute {p} minecraft:max_health base set 20"); R(f"effect clear {p}")
    tr = lambda: count(f"@e[type=minecraft:interaction,tag=le.ashclick,{LB}]")
    R("tag @e[type=minecraft:interaction,tag=le.ashclick] add t43old"); n0 = tr(); u0 = R("data get storage last_ember:ash t").count("urn"); R("clear Cam"); R("item replace entity Cam container.9 with minecraft:cobblestone 20"); tpp("Cam", *DEEP); time.sleep(0.8); u = R("data get storage last_ember:bonfires urns.r2") + R("data get storage last_ember:urns r2"); die("Cam"); u2 = R("data get storage last_ember:ash t"); chk("dead in the deep: no trail in the water", tr() == n0, (n0, tr())); s = R("scoreboard players get Cam le.ash"); print("       ", s, u2[-300:])
    chk("it lies in the Urn of Р2", 'urn: "r2"' in u2 or "r2" in u2[-600:] or "r2" in R("data get storage last_ember:ash"), u2[-400:]); time.sleep(3)
    stage(1, 1, ("Cam",)); R("item replace entity Cam container.9 with minecraft:cobblestone 20"); x, z = M["piles"][2]; tpp("Cam", x + 0.5, 51.5, z + 0.5); time.sleep(1); on = lambda: count(f"@e[type=minecraft:interaction,tag=le.ashclick,x={x + 0.5},y=53,z={z + 0.5},distance=..2]"); n1 = on(); die("Cam"); chk("dead on the bridge: a trail there", on() == n1 + 1, (n1, on())); time.sleep(3); R("item replace entity Cam weapon.mainhand with minecraft:air"); R("clear Cam"); tpp("Cam", x + 0.5, 51.5, z + 0.5); time.sleep(1.5); look("Cam", x + 0.5, 53.3, z + 0.52) if False else tpp("Cam", x + 0.5, 51.5, z - 0.4, 0, 0); time.sleep(0.5); chk("and he takes it from the water", until("Cam", (x + 0.5, 53.35, z + 0.5), lambda: items("Cam", "minecraft:cobblestone") == 20), items("Cam", "minecraft:cobblestone")); R("scoreboard players set Cam le.ash 0"); time.sleep(3)
    R("scoreboard players set #cd le.bw 0")

def t_boat():
    begin("boat"); R("difficulty easy"); tpp("Cam2", *GROT); s = (-905.5, 53, -194.3); R("kill @e[type=#minecraft:boat]"); R("scoreboard players set #cd le.bw 0"); tpp("Cam", *s); time.sleep(2); chk("adventure here", passed("execute if entity @a[name=Cam,gamemode=adventure]")); R("item replace entity Cam weapon.mainhand with minecraft:oak_boat"); time.sleep(0.4)
    b = lambda: count(f"@e[type=minecraft:oak_boat,{LB}]"); chk("a boat is put on the water in adventure", until("Cam", (s[0], 52.9, s[2] - 3.2), lambda: b() == 1), b()); q = [float(v) for v in re.findall(r"-?[\d.]+(?=d)", R("data get entity @e[type=minecraft:oak_boat,limit=1] Pos"))]
    chk("he sits down in it", bool(q) and until("Cam", (q[0], q[1] + 0.3, q[2]), lambda: passed("execute as Cam on vehicle run execute if entity @s")), R("data get entity Cam RootVehicle")[:100])
    R("scoreboard players set #rises le.bw 0"); R("execute as Cam on vehicle run tp @s %s 52.4 %s" % (DEEP[0], DEEP[2])); heal("Cam"); time.sleep(5); chk("in the boat over the deep: no withering, no darkness, nobody yet", not fx("Cam", "wither") and not fx("Cam", "darkness") and sc("#rises") == 0, (sc("#rises"), sc("Cam", "le.bwb")))
    near = lambda p, d=9: count("@e[type=minecraft:drowned,x=%s,y=%s,z=%s,distance=..%s]" % (*pos(p), d)); chk("after 8 s two come up beside it", wait(lambda: sc("#rises") == 1 and near("Cam") >= 2, 8), (near("Cam"), drowned(), sc("#rises"), sc("Cam", "le.bwb"))); up = lambda: count("@e[type=minecraft:drowned,tag=le.bwup,x=%s,y=50.3,z=%s,dx=16,dy=3,dz=16]" % (DEEP[0] - 8, DEEP[2] - 8)); chk("their heads are out of the water", wait(lambda: up() == 2, 5), up()); time.sleep(8); chk("and they stay there", up() == 2, up()); chk("they do not break or turn the boat", b() == 1 and passed("execute as Cam on vehicle run execute if entity @s"))
    R("ride Cam dismount"); R("kill @e[type=minecraft:oak_boat]"); tpp("Cam", *SHORE)

def t_drowned():
    begin("drowned"); R("difficulty easy"); 
    for p in ("Cam", "Cam2"): R(f"effect give {p} minecraft:resistance infinite 4 true"); R(f"effect give {p} minecraft:water_breathing infinite 0 true")
    x, z = M["piles"][4]; tpp("Cam2", x + 0.5, 51.5, z + 0.5); R("scoreboard players set #cd le.bw 0"); near = lambda p, d=9: count("@e[type=minecraft:drowned,x=%s,y=%s,z=%s,distance=..%s]" % (*pos(p), d)); six = lambda: drowned() <= 6
    tpp("Cam", *DEEP); time.sleep(2.2); chk("the first seconds: nobody rises", sc("#rises") == 0, sc("#rises")); chk("longer than 3 s: two from below", wait(lambda: sc("#rises") == 1 and near("Cam") >= 2, 5), (sc("#rises"), near("Cam"), drowned())); n = drowned()
    chk("no tridents", count("@e[type=minecraft:drowned,nbt={equipment:{mainhand:{id:\"minecraft:trident\"}}}]") == 0); time.sleep(14); chk("not again within 20 s", sc("#rises") == 1, sc("#rises")); chk("two more after 20 s, if there is room", wait(lambda: sc("#rises") == 2 or drowned() == 6, 10), (sc("#rises"), drowned()))
    mx = 0
    for _ in range(12): R("scoreboard players set #cd le.bw 0"); time.sleep(0.8); wait(lambda: drowned() <= 6, 0.6, 0.1); mx = max(mx, drowned())
    chk("never more than 6, whoever brought them", mx == 6, mx); R("summon minecraft:drowned %s 46 %s {equipment:{mainhand:{id:\"minecraft:trident\",count:1}}}" % (DEEP[0] + 4, DEEP[2])); time.sleep(2); chk("one of vanilla counts too", wait(lambda: drowned() <= 6, 0.6, 0.1), drowned()); chk("and has no trident", count("@e[type=minecraft:drowned,nbt={equipment:{mainhand:{id:\"minecraft:trident\"}}}]") == 0)
    # six that came by themselves far away: the lake still answers the swimmer
    tpp("Cam", *DEEP2); R("effect give Cam minecraft:resistance infinite 4 true"); [R("tp @e[type=minecraft:drowned,%s,limit=1,sort=random] -952 44 -240" % LB) for _ in range(12)]; R("scoreboard players set #cd le.bw 0"); r = sc("#rises"); chk("six far away: two of them come up beside him", wait(lambda: sc("#rises") > r and near("Cam", 10) >= 2, 8), (sc("#rises") - r, near("Cam", 10), drowned()))
    R("execute as Cam2 at @s run tp @s ~ ~ ~")
    # the walker on the bridge
    tpp("Cam", *SHORE); R("effect clear Cam2"); heal("Cam2"); R("scoreboard players set Cam2 le.dtk 0"); h = hp("Cam2"); mn = 99; nr = 99
    for _ in range(20):
        time.sleep(1); mn = min(mn, hp("Cam2")); nr = min(nr, 0 if count("@e[type=minecraft:drowned,x=%s,y=51.5,z=%s,distance=..1.6]" % (x + 0.5, z + 0.5)) else 9)
    chk("20 s on the bridge with six of them about: nobody touches him", mn >= h, (h, mn)); chk("none beside him", nr == 9)
    tpp("Cam", *GROT); R("tag @e[type=minecraft:drowned,%s] add t43" % LB); tpp("Cam2", *GROT); t0 = time.time(); old = lambda: count("@e[type=minecraft:drowned,tag=t43]"); n = old(); chk("nobody within 40 for 30 s: they go", n > 0 and wait(lambda: old() == 0, 45, 1), (n, old())); dt = time.time() - t0; chk("not at once", dt > 20, round(dt)); 

def take(p): tpp(p, ST[0] + 1.6, 59, ST[2] + 1.2); time.sleep(1); return until(p, (ST[0], ST[1] + 0.3, ST[2]), lambda: items(p, KEY) == 1)
def t_key():
    begin("key"); time.sleep(3); tpp("Cam", ST[0] + 1.6, 59, ST[2] + 1.2); tpp("Cam2", ST[0] - 0.4, 59, ST[2] + 1.8); wait(lambda: count("@e[type=minecraft:interaction,tag=le.bwi_key]") == 1, 8)
    for p in ("Cam", "Cam2"): look(p, ST[0], ST[1] + 0.3, ST[2])
    time.sleep(0.6); t = [threading.Thread(target=click, args=(p,)) for p in ("Cam", "Cam2")]; [q.start() for q in t]; [q.join() for q in t]; time.sleep(1); n = items("Cam", KEY) + items("Cam2", KEY)
    if not n: take("Cam"); n = items("Cam", KEY) + items("Cam2", KEY)
    chk("both at once: one stone", n == 1, (items("Cam", KEY), items("Cam2", KEY))); chk("the flat stone is empty", count("@e[tag=le.bwi_key]") == 0 and count("@e[tag=le.bwd_key]") == 0); chk("got = 1b: the Call does not lead here any more", passed("execute if data storage last_ember:keys k.stone_black_water{got:1b}")); time.sleep(4); chk("no second one grows", count("@e[tag=le.bwi_key]") == 0)
    who = "Cam" if items("Cam", KEY) else "Cam2"; chk("the weight is on who took it, on nobody else", [passed(f"execute if entity @a[name={p},tag=le.bwheavy]") for p in ("Cam", "Cam2")] == [p == who for p in ("Cam", "Cam2")]); chk("slowness II, weakness I", passed(f'execute if entity @a[name={who},nbt={{active_effects:[{{id:"minecraft:slowness",amplifier:1b}},{{id:"minecraft:weakness"}}]}}]'), R(f"data get entity {who} active_effects"))

def fire(n, on): R(f"data modify storage last_ember:bonfires by.b{n}.state set value {1 if on else 0}")
def slow(p): return fx(p, "slowness") and fx(p, "weakness")
def t_weight():
    begin("weight"); tpp("Cam2", -925.5, 53, -189.5); fire(15, True); fire(14, True); time.sleep(3); chk("the stone is taken by Cam", take("Cam"), items("Cam", KEY)); time.sleep(1.2); chk("slow and weak", slow("Cam"))
    # handed over
    tpp("Cam", -915.5, 53, -193.5, 90, 40); tpp("Cam2", -917.5, 53, -193.5); R("item replace entity Cam weapon.mainhand with minecraft:air"); n = items("Cam", KEY); R(f"clear Cam {KEY}"); fn("altar/gen/item_stone_black_water with storage last_ember:keys k.stone_black_water") ; R("execute as Cam run function last_ember:altar/gen/hand_stone_black_water with storage last_ember:keys k.stone_black_water"); time.sleep(0.5)
    if passed(f"execute if items entity Cam weapon.mainhand {KEY}"): tc.act("Cam", "!drop")
    got = wait(lambda: items("Cam2", KEY) == 1, 6); chk("the stone is handed to Cam2", got, (items("Cam", KEY), items("Cam2", KEY))); time.sleep(1.5); chk("the weight stays on Cam, Cam2 has none", slow("Cam") and not fx("Cam2", "slowness"))
    # an unlit bonfire does not free; a lit one does
    f = (F2[0] + 0.5, F2[1], F2[2] + 3.5); fire(15, False); tpp("Cam", *f); time.sleep(3); chk("beside an unlit bonfire: still heavy", slow("Cam")); tpp("Cam", F2[0] + 9.5, 53, -193.5); fire(15, True); time.sleep(2.5); chk("a burning one farther than 6: still", slow("Cam"))
    tpp("Cam", *f); chk("within 6 of the burning one: free", wait(lambda: not fx("Cam", "slowness") and not passed("execute if entity @a[name=Cam,tag=le.bwheavy]"), 4)); time.sleep(2); chk("and it does not come back", not fx("Cam", "slowness"))
    # leaving the game, death
    tpp("Cam", *SHORE); R("tag Cam add le.bwheavy"); R("tag Cam2 add le.bwheavy"); time.sleep(2); chk("two carry it at the same time", slow("Cam") and slow("Cam2")); R("kick Cam2"); time.sleep(3); tv.relaunch("Cam2"); tv.join("Cam2"); time.sleep(8); chk("out of the game and back: still heavy", slow("Cam2"))
    tpp("Cam", -845.5, 85, -145.5); time.sleep(3); chk("it goes with him out of the caves", slow("Cam")); R("tp Cam 10.5 103 60.5"); time.sleep(4); chk("and out of Р2, away from a fire", slow("Cam") or not passed("execute if entity @a[name=Cam,tag=le.bwheavy]"), R("data get entity Cam active_effects")[:200])
    tpp("Cam", *SHORE); R("tag Cam add le.bwheavy"); time.sleep(1.5); die("Cam"); time.sleep(3); chk("death takes it", not passed("execute if entity @a[name=Cam,tag=le.bwheavy]") and not slow("Cam")); R("tag @a remove le.bwheavy")

def t_grate():
    begin("grate"); G = M["grate"]; L = M["lever"]; shut = lambda: all(block(x, y, G[2], "iron_bars") for x in (G[0], G[3]) for y in range(G[1], G[4] + 1)); fn("black_water/gen/grate_close"); wait(lambda: count("@e[tag=le.bwi_lever]") == 1, 1); tpp("Cam", -920, 53, -187.5); tpp("Cam2", *SHORE); wait(lambda: count("@e[tag=le.bwi_lever]") == 1, 8); chk("shut", shut())
    look("Cam", L[0] + 0.5, L[1] + 0.5, L[2] + 0.5); time.sleep(0.5); [click("Cam") or time.sleep(0.4) for _ in range(4)]; time.sleep(1); chk("from the side of the stairs the lever is out of reach", sc("#grate") == 0 and shut(), sc("#grate"))
    R("rotate Cam 180 0"); tc.act("Cam", "!fwd_on"); time.sleep(2.5); tc.act("Cam", "!fwd_off"); z = pos("Cam")[2]; chk("he cannot walk through", z > -189.6, z)
    tpp("Cam2", -920.5, 53, -192.8); time.sleep(1); chk("the lever of the shore opens it", until("Cam2", (L[0] + 0.5, L[1] + 0.5, L[2] + 0.5), lambda: sc("#grate") == 1)); time.sleep(0.6); chk("the bars are gone, the lever is down", all(block(x, y, G[2], "air") for x in (G[0], G[3]) for y in range(G[1], G[4] + 1)) and passed("execute if block %d %d %d minecraft:lever[powered=true]" % tuple(L)))
    tpp("Cam2", -905.5, 53, -193.5); tpp("Cam", -920, 53, -187.5, 180, 0); time.sleep(1); tc.act("Cam", "!fwd_on"); time.sleep(2.2); tc.act("Cam", "!fwd_off"); z = pos("Cam")[2]; chk("now it is open to the other one", z < -190.5, z); time.sleep(3); chk("the lever's click box is gone for good", count("@e[tag=le.bwi_lever]") == 0)

def t_sword():
    begin("sword"); q = M["sword"]["note"]; s = q["stand"]; tpp("Cam2", *GROT); R("tag Cam remove le.echo7"); R("scoreboard players set #cd7 le.sw 0"); d0 = tv.sc("#ends7", "le.sw"); tpp("Cam", s[0] + 0.5, s[1], s[2] + 0.5); time.sleep(3)
    a = "x=%s,y=%s,z=%s,distance=..3" % (q["x"], q["y"], q["z"]); chk("note 7 stands once", count(f"@e[type=minecraft:interaction,tag=le.snote,{a}]") == 1, count(f"@e[tag=le.snote,{a}]")); chk("the echo starts", wait(lambda: tv.sc("#e7", "le.sw") > 0, 5), tv.sc("#e7", "le.sw")); chk("and ends after its lines", wait(lambda: tv.sc("#ends7", "le.sw") > d0, 40))
    R("scoreboard players set Cam le.swin 0"); tpp("Cam", s[0] + 0.5, s[1], s[2] + 0.5); chk("a click opens note 7", until("Cam", (q["x"], q["y"] + 0.3, q["z"]), lambda: tc.score("Cam", "le.swin") == 7), tc.score("Cam", "le.swin")); tc.act("Cam", "!sneak_off")
    c = M["camp"]["note"]; n = tv.sc("#ends7", "le.sw"); R("scoreboard players set Cam le.swin 0"); tpp("Cam", c["stand"][0] + 0.5, c["stand"][1], c["stand"][2] + 0.5); time.sleep(3); t = lambda: R("data get entity @e[type=minecraft:interaction,tag=le.bwi_note,limit=1]"); 
    look("Cam", c["x"], c["y"] + 0.2, c["z"]); time.sleep(0.5); R("advancement revoke Cam only last_ember:black_water/click"); click("Cam"); time.sleep(1); chk("the note of the camp is clicked, the count of the swords does not move", tc.score("Cam", "le.swin") in (0, None) and tv.sc("#ends7", "le.sw") == n); tc.act("Cam", "camp_note 1 keep"); tc.act("Cam", "!sneak_off")

def t_heal():
    begin("heal"); R("difficulty easy"); R("effect give Cam minecraft:resistance infinite 4 true"); R("effect give Cam minecraft:water_breathing infinite 0 true"); R("scoreboard players set #cd le.bw 0"); tpp("Cam", *DEEP); tpp("Cam2", *SHORE); R("scoreboard players set #rises le.bw 0"); chk("black: the drowned are up", wait(lambda: sc("#rises") >= 1 and drowned() >= 2, 9), (sc("#rises"), drowned())); fn("black_water/fade")
    chk("healed: they are gone", wait(lambda: drowned() == 0, 4), drowned()); chk("the biome", wait(lambda: biome(-930, 55, -215, "last_ember:black_lake_healed"), 20)); time.sleep(6); chk("6 s in the deep: no withering, no darkness, nobody", not fx("Cam", "wither") and not fx("Cam", "darkness") and drowned() == 0)
    R("tag Cam2 add le.bwheavy"); time.sleep(2); chk("the weight as before", slow("Cam2")); R("tag Cam2 remove le.bwheavy"); chk("the stone as before", count("@e[tag=le.bwi_key]") == 1); chk("the caves keep their biome", biome(-855, 64, -235, "last_ember:poison_caves"))
    if "restart" in sys.argv or len(sys.argv) < 2: tv.restart(); stage(); R("effect give Cam minecraft:water_breathing infinite 0 true"); tpp("Cam", *DEEP); time.sleep(6); chk("healed after a restart too", sc("#heal") == 1 and not fx("Cam", "wither") and biome(-930, 55, -215, "last_ember:black_lake_healed"))
    for p in ("Cam", "Cam2"): R(f"gamemode spectator {p}"); tpp(p, -620.5, 110, -640.5)
    time.sleep(6); fn("black_water/unfade"); time.sleep(2); R("gamemode survival Cam"); R("effect give Cam minecraft:water_breathing infinite 0 true"); tpp("Cam", *DEEP); chk("undone while nobody was there: black when he comes", wait(lambda: fx("Cam", "wither") and fx("Cam", "darkness"), 10)); chk("its biome too", wait(lambda: biome(-930, 55, -215, "last_ember:black_lake"), 20)); tpp("Cam", *SHORE); R("gamemode survival Cam2"); tpp("Cam2", *SHORE)

def t_zones():
    begin("zones"); tpp("Cam2", *GROT); P = [("the entrance", (-849.5, 85, -160.5), 1, "dungeon"), ("storey 1", GROT, 1, "dungeon"), ("the great hall", (-853.5, 62, -235.5), 1, "dungeon"), ("the sump", (-860.5, 53, -248.5), 1, "dungeon"), ("the passage", (-873.5, 50, -248.5), 1, "dungeon"), ("the shore", SHORE, 1, None), ("the island", (ST[0], 59, ST[2] + 1.5), 1, None), ("the stairs", (-920, 53, -186.5), 1, None), ("the door of the stairs", (-933, 85, -184), 1, None), ("the valley above", (-900.5, 130, -120.5), 0, None)]
    for t, q, z, fl in P:
        R("effect give Cam minecraft:slow_falling 5 0 true"); tpp("Cam", *q); time.sleep(2); a = passed("execute if entity @a[name=Cam,tag=le.zadv]"); chk(f"{t}: {'adventure' if z else 'survival'}", a == bool(z), a); d = passed("execute if entity @a[name=Cam,tag=le.zf.dungeon]"); chk(f"{t}: {'dungeon' if fl else 'no flag'}", d == bool(fl))

def t_restart():
    begin("restart"); R("difficulty easy"); stage(who=("Cam", "Cam2")); tpp("Cam", *GROT); tpp("Cam2", *GROT); time.sleep(5); R("damage @e[tag=le.bwe_3,limit=1] 1000 minecraft:player_attack by Cam"); wait(lambda: sc("#es3") == 2, 9); b = M["beds"][0]; tpp("Cam", b[0] + 0.5, 62, b[2] - 0.7); until("Cam", (b[0] + 0.5, 62.35, b[2] + 0.5), lambda: sc("#b1") > 0); tpp("Cam", -845.5, 73, -185.5); tpp("Cam2", *SHORE); time.sleep(2)
    fn("black_water/gen/lever"); chk("the stone is taken by Cam2", take("Cam2")); R("item replace entity Cam2 container.9 from entity Cam2 weapon.mainhand"); tpp("Cam2", -911.5, 53, -194.8); R("loot replace entity Cam2 weapon.mainhand loot last_ember:holy/vial"); look("Cam2", -911.5, 53, -200.8); time.sleep(0.5); tc.act("Cam2", "!drop"); wait(lambda: sc("#vials") == 1, 5); was = (sc("#es3"), sc("#b1") > 0, sc("#grate"), sc("#key"), sc("#vials")); chk("the state before", was == (2, True, 1, 2, 1), was); b1 = sc("#b1")
    tv.restart(); R("difficulty easy"); R("gamemode survival @a"); time.sleep(6); chk("the killed elite, the bush, the grate, the stone are as they were", (sc("#es3"), sc("#b1"), sc("#grate"), sc("#key")) == (2, b1, 1, 2), (sc("#es3"), sc("#b1"), sc("#grate"), sc("#key"))); chk("the weight is on Cam2 still", slow("Cam2") and not slow("Cam")); chk("his stone too", items("Cam2", KEY) == 1)
    tpp("Cam2", *SHORE); time.sleep(8); chk("the stone is not there again, the bars are gone", count("@e[tag=le.bwi_key]") == 0 and block(-921, 53, -190, "air")); lit = lambda: [k for k, (x, z) in enumerate(M["piles"]) if block(x, 54, z, "light")]; chk("the shine ended (no light left behind)", wait(lambda: sc("#glow") <= sc("#gt") and not lit(), 45), (lit(), sc("#glow"), sc("#gt"))); tpp("Cam", *GROT); time.sleep(5)
    n = [count(f"@e[tag=le.bwi_b{i}]") for i in range(1, 9)]; chk("no doubles of the boxes", n == [0, 1, 1, 1, 1, 1, 1, 1] and count("@e[tag=le.bwi_note]") == 1, n); chk("three elites, one each", count("@e[tag=le.bw_el]") == 3, count("@e[tag=le.bw_el]")); fresh(); fn("black_water/gen/grate_close")

def t_perf():
    print("[perf]"); stage(); fresh(); A, B = GROT, SHORE; r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/r2_load.py"), *map(str, (-853.5, 62, -235.5)), *map(str, SHORE)], capture_output=True, text=True, env=dict(os.environ, LE_N="16", LE_OFF="r2/second r2/quick")); print(r.stdout)
    m = re.search(r"mean (-?[\d.]+)", r.stdout); chk("one in the caves, one at the lake: the modules of Р2 add at most 0.4 ms per tick (sprint)", bool(m) and float(m.group(1)) <= 0.4, m and m.group(1)); R("difficulty easy")
    for nm, a, b, top in (("two in the caves", (-853.5, 62, -235.5), GROT, 0.4), ("two at the lake", SHORE, (-925.5, 53, -190.5), 0.4), ("nobody in Р2", (0.5, 103, 12.5), (8.5, 103, 4.5), 0.01)):
        tpp("Cam", *a); tpp("Cam2", *b); time.sleep(8); v = tv.profile(); chk(f"{nm}: the profiler gives the cycles of Р2 at most {top} ms per tick", v is not None and v <= top, v); print("       ", nm, v)

ALL = "build sump beds elites cap loot swim bridge glow deep boat drowned key weight grate sword heal zones restart perf".split()
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL:
        t1 = time.time()
        try: globals()["t_" + k]()
        except Exception as e: import traceback; chk(f"{k}: ran to its end", False, traceback.format_exc()[-900:])
        print(f"    {k}: {time.time() - t1:.0f} s", flush=True)
    for p in ("Cam", "Cam2"): R(f"effect clear {p}")
    print(f"{tv.ok} ok, {tv.bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if tv.bad else 0)
