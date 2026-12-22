#!/usr/bin/env python3
"""T-042 checks on the built world (world_cache.py redo valley, tools/build/rebuild.sh --start-only): the Pass and the Healing Vale, the holy
water. Clients Cam and Cam2 in the game (real clicks through the dev agent: `!use`), nobody in the Refuge. The points come from
server/build/r2/valley.json, the scores are explained in function/valley/setup and function/holy/setup.
Usage: python3 tools/test_valley.py [build rockfall outpost sword sheep fill limit drink bathe ashborn boost keeper fade zones restart perf]"""
import importlib.util, json, os, re, subprocess, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon"); tc = load("test_class"); R = rc.run
M = json.load(open(os.path.join(ROOT, "server/build/r2/valley.json"), encoding="utf-8"))
F, KP, LK = M["font"], M["keeper"], M["lake"]
HOLY = 'minecraft:potion[custom_data~{le_holy:1b}]'
ok = bad = 0
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def passed(cmd): return "passed" in R(cmd)
def ret(who, fn): R("scoreboard players set #ret le.vl -9"); R(f"execute as {who} at @s store result score #ret le.vl run function last_ember:{fn}"); return sc("#ret")
def wait(cond, t=10.0, step=0.25):
    t0 = time.time()
    while time.time() - t0 < t:
        if cond(): return True
        time.sleep(step)
    return cond()
def count(sel): m = re.search(r"Count: (\d+)", R(f"execute if entity {sel}")); return int(m.group(1)) if m else 0
def sc(k, o="le.vl"): v = tc.score(k, o); return 0 if v is None else v
def hp(p): return tc.hp(p)
def fx(p, e): return passed(f"execute if entity @a[name={p},nbt={{active_effects:[{{id:\"minecraft:{e}\"}}]}}]")
def tpp(p, x, y, z, yaw=0, pitch=0): R(f"execute in minecraft:overworld run tp {p} {x} {y} {z} {yaw} {pitch}")
def look(p, x, y, z): R(f"execute as {p} at @s anchored eyes run tp @s ~ ~ ~ facing {x} {y} {z}")
def vials(p): m = re.search(r"(\d+)", R(f"clear {p} {HOLY} 0").replace("No items", "0 items").split("Found")[-1]); return int(m.group(1)) if m else 0
def bottles(p): m = re.search(r"Found (\d+)", R(f"clear {p} minecraft:glass_bottle 0")); return int(m.group(1)) if m else 0
def heal(p): R(f"effect clear {p}"); R(f"effect give {p} minecraft:instant_health 1 5 true"); R(f"effect give {p} minecraft:saturation 1 5 true")
AT = {"Cam": M.get("stand", [[F["x"], F["y"], F["z"] + 2.6]])[0], "Cam2": M.get("stand", [0, [F["x"] - 2.6, F["y"], F["z"]]])[1]}
def at_font(p, item="minecraft:glass_bottle"):
    q = AT[p]; tpp(p, *q); look(p, F["x"], F["y"] + 0.6, F["z"])
    if item: R(f"item replace entity {p} weapon.mainhand with {item}")
def click(p): tc.act(p, "!use")
def fclick(p):
    """a click on the font that did reach the server (a click of the agent is lost now and then): the time of the last click of its box moved"""
    q = lambda: R("data get entity @e[type=minecraft:interaction,tag=le.hfont,limit=1] interaction.timestamp"); t = q()
    for _ in range(4):
        look(p, F["x"], F["y"] + 0.6, F["z"]); time.sleep(0.4); click(p)
        if wait(lambda: q() != t, 1.5): return
def stage(race=1, cls=1, who=("Cam", "Cam2")):
    for p in who:
        tc.act(p, "!sneak_off"); tc.setc(race, cls, 0, p); R(f"gamemode survival {p}"); R(f"clear {p}"); heal(p)
        R(f"execute as {p} run function last_ember:sleep/set_awake {{ticks:0}}"); R(f"scoreboard players set {p} le.immune 0"); R(f"scoreboard players set {p} le.hlc 0"); R(f"scoreboard players set {p} le.hlf 0")
    R("weather clear 100000"); R("gamerule advance_time false"); R("difficulty easy"); R("time set 6000")
def out(p="Cam2"): tpp(p, M["out"][0], M["out"][1], M["out"][2])

# ---------------------------------------------------------------- the holy water
def t_fill():
    print("[fill]"); stage()
    # the lake gives water, no holy water (an ordinary bottle filled in it)
    w = M["shore"]; tpp("Cam", *w["stand"]); look("Cam", *w["water"]); R("item replace entity Cam weapon.mainhand with minecraft:glass_bottle"); time.sleep(1.2); click("Cam"); time.sleep(0.8)
    chk("a bottle filled in the lake is ordinary water", passed('execute if items entity Cam weapon.mainhand minecraft:potion[potion_contents={potion:"minecraft:water"}]') and vials("Cam") == 0, R("data get entity Cam SelectedItem"))
    R("clear Cam"); at_font("Cam", "minecraft:glass_bottle 3"); at_font("Cam2"); time.sleep(1.5)
    a = threading.Thread(target=click, args=("Cam",)); b = threading.Thread(target=click, args=("Cam2",)); t0 = time.time(); a.start(); b.start(); a.join(); b.join()
    time.sleep(1.5); chk("after 1.5 s nobody has a vial yet", vials("Cam") + vials("Cam2") == 0)
    done = wait(lambda: vials("Cam") == 1 and vials("Cam2") == 1, 6); dt = time.time() - t0
    chk("both at the same time get a vial each in about 3 s", done and 2.4 < dt < 5, (vials("Cam"), vials("Cam2"), round(dt, 1)))
    chk("one empty bottle spent, two left", bottles("Cam") == 2, bottles("Cam"))
    chk("the vial: name, colour 5FC8C0, no vanilla potion", passed('execute if items entity Cam container.* minecraft:potion[custom_data~{le_holy:1b},potion_contents={custom_color:6277312}]'), R("data get entity Cam Inventory")[:400])
    # broken off: he walks away; he puts the bottle away
    R("scoreboard players set Cam le.hlc 0"); R("clear Cam"); at_font("Cam"); time.sleep(1); click("Cam"); time.sleep(1.2); s = tc.score("Cam", "le.hlf")
    tpp("Cam", F["x"], F["y"], F["z"] + 6); time.sleep(3)
    chk("walked off beyond 4: broken off, the bottle is whole", s and vials("Cam") == 0 and bottles("Cam") == 1 and tc.score("Cam", "le.hlf") == 0, (s, vials("Cam"), bottles("Cam")))
    at_font("Cam"); time.sleep(1); click("Cam"); time.sleep(1); R("item replace entity Cam weapon.mainhand with minecraft:stick"); time.sleep(3)
    chk("the bottle put away: broken off", vials("Cam") == 0 and tc.score("Cam", "le.hlf") == 0)
    at_font("Cam", "minecraft:stick"); time.sleep(0.8); click("Cam"); time.sleep(0.6); chk("without a bottle nothing starts", tc.score("Cam", "le.hlf") == 0)
    # full bag: the vial falls at his feet
    R("clear Cam")
    for i in range(36): R(f"item replace entity Cam container.{i} with minecraft:cobblestone 64")
    at_font("Cam", "minecraft:glass_bottle 5"); R("kill @e[type=item]"); time.sleep(1); click("Cam"); time.sleep(4.2)
    n = count('@e[type=minecraft:item,distance=..200,nbt={Item:{components:{"minecraft:custom_data":{le_holy:1b}}}}]'.replace("distance=..200,", ""))
    chk("a full bag: the vial lies at his feet", n == 1 and vials("Cam") == 0, (n, vials("Cam"))); R("kill @e[type=item]")

def t_limit():
    print("[limit]"); stage()
    at_font("Cam", "minecraft:glass_bottle 5"); out(); time.sleep(1); fclick("Cam"); time.sleep(4); n1 = vials("Cam"); fclick("Cam"); time.sleep(4)
    chk("a second one within 5 minutes: refused", n1 == 1 and vials("Cam") == 1, (n1, vials("Cam")))
    left = tc.score("Cam", "le.hlc") - tc.score("#gt", "le.e"); chk("the cooldown is 5 minutes (6000 ticks) from the vial", 5700 <= left <= 6000, left)
    R("kick Cam"); time.sleep(3); relaunch("Cam"); join("Cam"); time.sleep(8); tc.act("Cam", "!sneak_off"); at_font("Cam", None); time.sleep(1.5); fclick("Cam"); time.sleep(4)
    chk("still refused after leaving the game", vials("Cam") == 1, vials("Cam"))
    R("scoreboard players set Cam le.hlc 0"); at_font("Cam", None); time.sleep(0.6); fclick("Cam"); time.sleep(4); chk("after the cooldown: the second", vials("Cam") == 2, vials("Cam"))
    R("scoreboard players set Cam le.hlc 0"); fclick("Cam"); time.sleep(4); chk("a third: refused", vials("Cam") == 2, vials("Cam"))
    # one of them in the ender chest: they count together
    R(f"clear Cam {HOLY} 1"); R("loot replace entity Cam enderchest.5 loot last_ember:holy/vial"); time.sleep(0.4); fclick("Cam"); time.sleep(4)
    chk("one in the bag, one in the ender chest: refused", vials("Cam") == 1, vials("Cam")); R("item replace entity Cam enderchest.5 with minecraft:air"); time.sleep(0.8); fclick("Cam"); time.sleep(4.5)
    chk("the one from the chest is gone: filled", vials("Cam") == 2, vials("Cam"))

def give_vial(p): R(f"item replace entity {p} weapon.mainhand with minecraft:air"); R(f"loot replace entity {p} weapon.mainhand loot last_ember:holy/vial")
def drink(p): tc.act(p, "!use_on"); time.sleep(2.1); tc.act(p, "!use_off")
def drink_case(race, heals, ticks):
    stage(race, 1, ("Cam",)); q = AT["Cam"]; tpp("Cam", *q, 0, -60); R("effect give Cam minecraft:poison 60 0"); R("effect give Cam minecraft:wither 60 0"); time.sleep(1.5)
    R("execute as Cam at @s run function last_ember:wound/rot"); R("execute as Cam at @s run function last_ember:wound/venom"); time.sleep(0.3)
    w0 = (tc.score("Cam", "le.wrot"), tc.score("Cam", "le.wven")); give_vial("Cam"); time.sleep(0.4); drink("Cam"); time.sleep(0.2)
    im = tc.score("Cam", "le.immune") - tc.score("#gt", "le.e")
    chk(f"race {race}: immune for {ticks // 20} s", ticks - 70 <= im <= ticks, im)
    chk(f"race {race}: poison, withering, the wounds rot and venom are gone", not fx("Cam", "poison") and not fx("Cam", "wither") and not tc.score("Cam", "le.wrot") and not tc.score("Cam", "le.wven"), (w0, R("data get entity Cam active_effects")))
    chk(f"race {race}: the empty bottle comes back", bottles("Cam") == 1 and vials("Cam") == 0, bottles("Cam"))
    R("effect give Cam minecraft:poison 20 0"); time.sleep(0.4); chk(f"race {race}: poison does not take him now", not fx("Cam", "poison"))
    # the healing alone, by numbers: no food healing
    R("scoreboard players set Cam le.immune 0"); heal("Cam"); R("gamerule natural_health_regeneration false"); time.sleep(0.8); R("damage Cam 9 minecraft:generic_kill"); time.sleep(0.8); h0 = hp("Cam")
    give_vial("Cam"); time.sleep(0.3); drink("Cam"); time.sleep(0.8); h1 = hp("Cam"); R("gamerule natural_health_regeneration true")
    chk(f"race {race}: heals {heals}", abs(h1 - h0 - heals) < 0.01, (h0, h1))
def t_drink():
    print("[drink]"); drink_case(1, 4, 400)
    R("function last_ember:holy/setup"); R("scoreboard players operation Cam le.immune = #gt le.e"); R("scoreboard players add Cam le.immune 1200"); R("tag Cam add le.immune"); v = tc.score("Cam", "le.immune"); give_vial("Cam"); time.sleep(0.3); drink("Cam"); time.sleep(0.3)
    chk("the antidote of 60 s is not shortened", tc.score("Cam", "le.immune") == v, (v, tc.score("Cam", "le.immune")))
    give_vial("Cam"); time.sleep(0.2); chk("holy/has: 1 with a vial", ret("Cam", "holy/has") == 1)
    b = bottles("Cam"); R("execute as Cam run function last_ember:holy/take_one"); time.sleep(0.2); chk("holy/take_one: the vial goes, the bottle comes", vials("Cam") == 0 and bottles("Cam") == b + 1)
    chk("holy/has and holy/take_one: 0 without one", ret("Cam", "holy/has") == 0 and ret("Cam", "holy/take_one") == 0)
def t_ashborn(): print("[ashborn]"); drink_case(5, 2, 200)

def t_boost():
    print("[boost]"); stage(1, 4, ("Cam",)); R("clear Cam"); R('give Cam minecraft:potion[minecraft:potion_contents={potion:"minecraft:strength"}]'); R("loot give Cam loot last_ember:holy/vial"); time.sleep(2.6); inv = R("data get entity Cam Inventory")
    chk("the healer boosts the strength", "duration: 5400" in inv); chk("the holy water is not boosted", inv.count("le_boost: 1b") == 1 and vials("Cam") == 1, inv[:500])
    x, y, z = M["out"]; R(f"setblock {int(x)} {int(y)} {int(z)} minecraft:brewing_stand"); R(f"loot replace block {int(x)} {int(y)} {int(z)} container.0 loot last_ember:holy/vial"); R(f"item replace block {int(x)} {int(y)} {int(z)} container.3 with minecraft:gunpowder"); R(f"item replace block {int(x)} {int(y)} {int(z)} container.4 with minecraft:blaze_powder"); time.sleep(23)
    chk("a brewing stand does nothing to it", passed(f"execute if items block {int(x)} {int(y)} {int(z)} container.0 {HOLY}") and passed(f"execute if items block {int(x)} {int(y)} {int(z)} container.3 minecraft:gunpowder"), R(f"data get block {int(x)} {int(y)} {int(z)}")); R(f"setblock {int(x)} {int(y)} {int(z)} minecraft:air")

def regen_time(p, t):
    """health gained in t seconds in the lake"""
    a = hp(p); time.sleep(t); return hp(p) - a
def t_bathe():
    print("[bathe]"); stage(3, 1, ("Cam",))      # not a human: he has a regeneration of his own when badly hurt
    stage(5, 1, ("Cam2",)); R("gamerule natural_health_regeneration false")
    q = M["bathe"]
    for k, p in enumerate(("Cam", "Cam2")): R(f"attribute {p} minecraft:max_health base set 40"); tpp(p, q[0] + k * 2, q[1], q[2]); R(f"effect give {p} minecraft:wither 30 0")
    time.sleep(1.2); chk("waist-deep in the lake: counted", sc("Cam", "le.hlw") >= 1, sc("Cam", "le.hlw")); time.sleep(4)
    chk("after 3 s in the water withering is gone", not fx("Cam", "wither") and not fx("Cam2", "wither"))
    for p in ("Cam", "Cam2"): R(f"damage {p} 14 minecraft:generic_kill")
    time.sleep(6); chk("6 s after damage: no regeneration yet", not fx("Cam", "regeneration"), sc("Cam", "le.hlq")); time.sleep(6)
    chk("10 s without damage: regeneration", fx("Cam", "regeneration"), (sc("Cam", "le.hlq"), sc("Cam", "le.hlw")))
    h = {p: hp(p) for p in ("Cam", "Cam2")}; time.sleep(30); g = {p: hp(p) - h[p] for p in h}
    chk("regeneration I: 12 in 30 s (+-1); the ashborn 6 (+-1)", 11 <= g["Cam"] <= 13 and 5 <= g["Cam2"] <= 7, g)
    R("damage Cam 1 minecraft:generic_kill"); time.sleep(1.6); chk("damage in the water: 10 s again", not fx("Cam", "regeneration"))
    o = M["shore"]["stand"]; time.sleep(11); a = fx("Cam", "regeneration"); tpp("Cam", *o); time.sleep(1.8); chk("out of the water: it ends", a and not fx("Cam", "regeneration"), a)
    tpp("Cam", *M["pond"]); time.sleep(3); chk("water that is not the lake does not heal", sc("Cam", "le.hlw") == 0, sc("Cam", "le.hlw"))
    R("gamerule natural_health_regeneration true"); [R(f"attribute {p} minecraft:max_health base set 20") for p in ("Cam", "Cam2")]

# ---------------------------------------------------------------- clients, restart
def relaunch(name):
    who = "--username " + name; [os.kill(int(q), 9) for q in subprocess.run(["pgrep", "-f", "client.main.Main.*%s( |$)" % who], capture_output=True, text=True).stdout.split() if open(f"/proc/{q}/comm").read().startswith("java")]      # the kicked client still runs: two of a name eat the memory
    extra = "" if name == "Cam" else " --name Cam2 --dir server/client2 --mem 1500M --size 640x360"
    subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py{extra} > server/{'client' if name == 'Cam' else 'client2'}.out 2>&1", shell=True)
def join(name):
    for _ in range(60):
        time.sleep(2)
        try:
            if re.search(r"\b%s(?!\w)" % name, R("list")): return True
        except Exception: pass
    return False
def restart():
    subprocess.run([os.path.join(ROOT, "tools/server.sh"), "stop"], capture_output=True)
    for _ in range(60):
        if subprocess.run(["pgrep", "-f", "server-26.3.jar"], capture_output=True).returncode: break
        time.sleep(1)
    subprocess.Popen(f"cd {ROOT} && tools/server.sh start > server/console.out 2>&1", shell=True)
    for _ in range(90):
        time.sleep(1.5)
        try:
            if "players online" in R("list"): break
        except Exception: pass
    subprocess.run("pkill -f net.minecraft.client.main.Main", shell=True); time.sleep(2)
    for name in ("Cam", "Cam2"): relaunch(name); time.sleep(1)
    for name in ("Cam", "Cam2"): join(name)
    time.sleep(12)
exec(open(os.path.join(ROOT, "tools/test_valley_places.py"), encoding="utf-8").read()) if os.path.exists(os.path.join(ROOT, "tools/test_valley_places.py")) else None

ALL = "build rockfall outpost sword sheep fill limit drink bathe ashborn boost keeper fade zones restart perf".split()
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL: globals()["t_" + k]()
    print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
