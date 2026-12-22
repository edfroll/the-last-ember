#!/usr/bin/env python3
"""T-038 checks on the R1 world: the Hollow Oak of the junk dealer Varvara. Clients Cam and Cam2 in the game (real right clicks and real
trade windows through the dev agent: !use, !trade_sel N, !trade_take).
  build     what the step put (tools/build/hollow_oak_check.py build chests walk on the saved world), every chest and barrel of the
            place empty and without a loot table (data get block), one dealer (mannequin: hide_description, immovable, invulnerable,
            riding her seat), one invisible trade villager in her, the junk of the shop (frames fixed)
  view      the oak from the trails (tools/build/hollow_oak_view.py on the saved world): the rays blocked >= 90 % right after the build,
            >= 80 % on a world players were in (HQ T-040), the first pendant seen from a trail cell
  trinkets  one display per pendant (6..10 on the way + 2 on the bough); the head of the dealer turns to the nearest player within 6,
            at most 60 deg off the counter, back to the counter when nobody is near
  chime     a player within 6 of a pendant hears the chime every 4..8 s (counted), a player farther does not; nobody within 48 of the
            oak and the first pendant -> the loop does nothing
  trade     real purchases of every deal through the window (Cam), the uses run out, Cam2 sees the same stock
  price     the deals of the task (prices, goods, uses) in the villager's offers
  zone      the oak: adventure, a monster goes (no_spawn of the trader), the bark does not break (real attack)
  restart   no doubles after a restart and after the chunks unload and load again; the uses kept
  perf      two players at the oak and on the way of the pendants: junk/* per tick
Usage: python3 tools/test_junk.py [build view trinkets chime trade price zone restart perf]"""
import importlib.util, json, math, os, re, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon"); tc = load("test_class")
R = rc.run
ok = bad = 0
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
M = json.load(open(os.path.join(ROOT, "server/build/r1/hollow_oak.json")))
CX, CZ = M["axis"]; L = M["L"]
D = M["dealer"]; SX, SY, SZ = M["seat"]
def passed(cmd): return "passed" in R(cmd)
def count(sel):
    m = re.search(r"Count: (\d+)", R(f"execute if entity {sel}")); return int(m.group(1)) if m else 0
def wait(cond, t=10.0, step=0.3):
    t0 = time.time()
    while time.time() - t0 < t:
        if cond(): return True
        time.sleep(step)
    return cond()
def sc(n): return tc.score(n, "le.jnk")
def inv(p): return R(f"data get entity {p} Inventory")
def look_at(p, x, y, z): R(f"execute as {p} at @s anchored eyes run tp @s ~ ~ ~ facing {x} {y} {z}")
def yaw(sel):
    m = re.search(r"\[(-?[0-9.]+)f", R(f"data get entity {sel.replace(']', ',limit=1]')} Rotation")); return float(m.group(1)) if m else None
DEALER = "@e[type=minecraft:mannequin,tag=le.jdealer]"; DEALER1 = "@e[type=minecraft:mannequin,tag=le.jdealer,limit=1]"
TR = "@e[type=minecraft:villager,tag=le.tr_r1_junk]"; TR1 = "@e[type=minecraft:villager,tag=le.tr_r1_junk,limit=1]"
FL = f"forceload add {CX - 48} {CZ - 64} {CX + 16} {CZ + 64}"
def stage(mode="adventure"):
    for p in ("Cam", "Cam2"):
        if not passed(f"execute if entity @a[name={p},tag=le.cinit]"): tc.setc(1, 1, 0, p)
    R("weather clear 100000"); R("time set noon"); R("gamerule advance_time false"); R("difficulty easy")
    for p in ("Cam", "Cam2"):
        R(f"gamemode {mode} {p}"); R(f"effect give {p} minecraft:resistance infinite 4 true"); R(f"effect give {p} minecraft:saturation infinite 1 true")
    R(FL)
    R(f"tp Cam {CX + 0.5} {L + 1} {CZ + 0.5} -45 10"); R(f"tp Cam2 {CX - 0.5} {L + 1} {CZ - 0.5} -45 10")
    wait(lambda: count(DEALER) == 1 and count(TR) == 1, 30); time.sleep(2.5)
def unstage(): R(f"forceload remove {CX - 48} {CZ - 64} {CX + 16} {CZ + 64}")
def trophy(p, n): R(f"give {p} minecraft:nautilus_shell[minecraft:custom_data={{le_trophy:\"r1\"}},minecraft:max_stack_size=16] {n}")
def uses(i):
    m = re.search(r"entity data: (\d+)", R(f"data get entity {TR1} Offers.Recipes[{i}].uses")); return int(m.group(1)) if m else None
def rec(i): return R(f"data get entity {TR1} Offers.Recipes[{i}]")
def face_dealer(p, dx=0.0):
    R(f"tp {p} {CX + 0.5 + dx} {L + 1} {CZ + 0.5 - dx}"); look_at(p, SX + 0.5, L + 2.6, SZ + 0.5)
def buy(p, idx, tries=3):
    u0 = uses(idx)
    for _ in range(tries):
        face_dealer(p, 0.0 if p == "Cam" else -1.0); time.sleep(0.5); tc.act(p, "!use"); time.sleep(1.2); tc.act(p, f"!trade_sel {idx}"); time.sleep(0.7)
        tc.act(p, "!trade_take"); time.sleep(0.9); tc.act(p, "!sneak_off"); time.sleep(1.0)
        if uses(idx) != u0: return True
    return False
# the deals of the task: (trophies, second price item, its count, good (a word in the inventory), uses)
DEALS = [(1, "string", 8, "minecraft:lantern", 3), (2, None, 0, "minecraft:lead", 2), (3, None, 0, "minecraft:name_tag", 2),
         (3, "string", 8, '"minecraft:feather_falling": 2', 1), (4, None, 0, '"minecraft:looting": 1', 1), (2, "string", 16, 'le_citem: "junk_note"', 1),
         (4, "amethyst_shard", 12, "minecraft:recovery_compass", 1)]

# ---------------------------------------------------------------- build
def t_build():
    print("[build]"); stage()
    R("save-all flush"); time.sleep(3)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/hollow_oak_check.py"), "build", "chests", "walk"], capture_output=True, text=True)
    print("   " + r.stdout.strip().replace("\n", "\n   "))
    chk("hollow_oak_check build chests walk", r.returncode == 0, r.stderr[-300:])
    cont = M["barrels"] + [M["shop_chest"], M["nest_chest"]]
    empty = []
    for (x, y, z) in cont:
        a = R(f"data get block {x} {y} {z} Items"); b = R(f"data get block {x} {y} {z} LootTable")
        empty.append(("[]" in a or "Found no elements" in a) and "Found no elements" in b or "not a block entity" in a)
    chk("every decor chest and barrel empty, no loot table (%d)" % len(cont), all(empty), empty)
    chk("one dealer, riding her seat", count(DEALER) == 1 and passed(f"execute as {DEALER} if predicate {{condition:\"minecraft:entity_properties\",entity:\"this\",predicate:{{vehicle:{{type:\"minecraft:armor_stand\"}}}}}}")
        or (count(DEALER) == 1 and "le.jseat" in R(f"execute as {DEALER} on vehicle run tag @s list")), R(f"execute as {DEALER} on vehicle run tag @s list"))
    d = R(f"data get entity {DEALER1}")
    chk("the dealer: hide_description, immovable, invulnerable, her skin", "hide_description: 1b" in d and "immovable: 1b" in d and "Invulnerable: 1b" in d and "junk_dealer" in d, d[:300])
    t = R(f"data get entity {TR1}")
    chk("one trade villager in her, invisible, named", count(TR) == 1 and "invisibility" in t and "Старьёвщица Варвара" in t, t[:200])
    chk("... her name not shown over her (a name tag shows through the bark)", "CustomNameVisible: 1b" not in t)
    nd = len(M["frames"]) + len(M["displays"])
    chk("the junk of the shop: %d entities, the frames fixed" % nd, count("@e[tag=le.jdeco]") == nd and count("@e[type=minecraft:item_frame,tag=le.jdeco,nbt={Fixed:1b}]") == len(M["frames"]))
    unstage()

# ---------------------------------------------------------------- view
def t_view():
    print("[view]"); R("save-all flush"); time.sleep(3)
    gt = int(re.findall(r"-?\d+", R("time query gametime"))[-1]); played = gt > 24000     # HQ T-040: >= 90 % right after the build, >= 80 % on a world players were in (vanilla leaf decay)
    print("    game time %d ticks: the norm of a %s world" % (gt, "played" if played else "fresh"))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/hollow_oak_view.py")] + (["--played"] if played else []), capture_output=True, text=True)
    print("   " + r.stdout.strip().replace("\n", "\n   "))
    chk("the view from the trails (>= %d %% blocked, the first pendant seen)" % (80 if played else 90), r.returncode == 0 and "OK" in r.stdout, r.stderr[-300:])

# ---------------------------------------------------------------- trinkets
def t_trinkets():
    print("[trinkets: the pendants, the head]"); stage()
    n = len(M["pendants"])
    for p in M["pendants"]:
        R(f"forceload add {int(p['x'] // 1)} {int(p['z'] // 1)}")
    time.sleep(4)
    cs = [count(f"@e[type=minecraft:item_display,tag=le.jp{k}]") for k in range(n)]
    chk("one display per pendant (%d)" % n, cs == [1] * n, cs)
    way = [p for p in M["pendants"] if not p.get("bough_of_oak")]
    chk("6..10 pendants on the way, 2 on the bough", 6 <= len(way) <= 10 and n - len(way) == 2, (len(way), n))
    for p in M["pendants"]: R(f"forceload remove {int(p['x'] // 1)} {int(p['z'] // 1)}")
    R("tp Cam2 %d %d %d" % (CX - 30, L + 20, CZ - 60))
    base = yaw(DEALER)
    chk("nobody within 6: the head to the counter (yaw 135)", wait(lambda: abs((yaw(DEALER) or 0) - 135) < 1, 3), yaw(DEALER))
    res = []
    for (dx, dz) in ((-2.5, -2.5), (-3, 1), (1, -4), (2.5, 0.5)):
        R(f"tp Cam {SX + 0.5 + dx} {L + 1} {SZ + 0.5 + dz}"); time.sleep(1.2)
        want = math.degrees(math.atan2(-dx, dz)); diff = ((want - 135 + 180) % 360) - 180; diff = max(-60, min(60, diff))
        got = yaw(DEALER); res.append((round(want), round(got or 0)))
        chk("Cam at (%+.1f, %+.1f): the head %.0f, toward him clamped to +-60 (%.0f)" % (dx, dz, got or 0, 135 + diff), got is not None and abs(got - (135 + diff)) <= 8)
    R(f"tp Cam {SX + 0.5 + 7} {L + 1} {SZ + 0.5}"); time.sleep(1.5)
    chk("Cam farther than 6: back to the counter", abs((yaw(DEALER) or 0) - 135) < 1, yaw(DEALER))
    unstage()

# ---------------------------------------------------------------- chime
def t_chime():
    print("[chime]"); stage()
    p = next(q for q in M["pendants"] if not q.get("bough_of_oak") and not q.get("entry"))
    R(f"forceload add {int(p['x'] // 1)} {int(p['z'] // 1)}"); time.sleep(3)
    R(f"tp Cam {p['x'] + 2} {p['y'] - 1.4} {p['z']}"); R(f"tp Cam2 {p['x'] + 9} {p['y'] + 4} {p['z']}"); R("gamemode spectator Cam2")
    time.sleep(1)
    R("scoreboard players set #chimes le.jnk 0"); R("scoreboard players set Cam le.jch 0"); R("scoreboard players reset Cam2 le.jch")
    time.sleep(30.5)
    n = sc("#chimes")
    chk("30 s by a pendant: 4..8 chimes (one per 4..8 s)", n is not None and 3 <= n <= 8, n)
    chk("Cam2 (spectator, 9 away) never counted down", tc.score("Cam2", "le.jch") is None)
    R(f"tp Cam {CX + 200} {L + 30} {CZ + 200}"); R(f"tp Cam2 {CX + 200} {L + 30} {CZ + 210}"); time.sleep(1.5)
    R("scoreboard players set #chimes le.jnk 0"); time.sleep(5)
    chk("nobody within 48: #near 0, no chime", sc("#near") == 0 and sc("#chimes") == 0, (sc("#near"), sc("#chimes")))
    R("gamemode adventure Cam2"); R(f"forceload remove {int(p['x'] // 1)} {int(p['z'] // 1)}")
    unstage()

# ---------------------------------------------------------------- price / trade
def t_price():
    print("[price]"); stage()
    R("function last_ember:trader/gen/reset_r1_junk"); time.sleep(3); wait(lambda: count(TR) == 1, 10)
    def f(i, path):
        m = re.search(r"entity data: (.*)$", R(f"data get entity {TR1} Offers.Recipes[{i}].{path}").strip()); return m.group(1) if m else None
    for i, (tr, b2, n2, good, u) in enumerate(DEALS):
        got = (f(i, "buy.count"), f(i, "buy.components") or "", f(i, "buyB.id"), f(i, "buyB.count"), f(i, "maxUses"), R(f"data get entity {TR1} Offers.Recipes[{i}].sell"))
        want_ok = (got[0] == str(tr) and 'le_trophy: "r1"' in got[1] and (got[2] == ('"minecraft:%s"' % b2 if b2 else None)) and (got[3] == (str(n2) if b2 else None))
                   and got[4] == str(u) and good in got[5])
        chk(f"deal {i + 1}: {tr} trophies" + (f" + {n2} {b2}" if b2 else "") + f" -> {good}, {u} uses", want_ok, got)
    unstage()

def t_trade():
    print("[trade: real purchases through the window]"); stage()
    R("function last_ember:trader/gen/reset_r1_junk"); time.sleep(3); wait(lambda: count(TR) == 1, 10); time.sleep(1)
    R("advancement revoke Cam only last_ember:trader/click"); R("tag Cam remove le.hi_r1_junk")
    tc.setc(2, 1, 0, "Cam"); tc.setc(2, 1, 0, "Cam2")             # elves: no vanilla discount (Hero of the Village of the humans)
    R("gamemode adventure Cam"); R("gamemode adventure Cam2"); R("clear Cam"); R("clear Cam2")
    for i, (tr, b2, n2, good, u) in enumerate(DEALS):
        R("clear Cam"); trophy("Cam", tr)
        if b2: R(f"give Cam minecraft:{b2} {n2}")
        okb = buy("Cam", i)
        chk(f"deal {i + 1} bought ({good})", okb and good in inv("Cam") and "nautilus_shell" not in inv("Cam"), (okb, inv("Cam")[:200]))
    chk("the hello once (Cam was greeted)", "le.hi_r1_junk" in R("tag Cam list"))
    # the uses run out: deal 2 (lead, 2 uses) once more -> sold out; deal 1 (3 uses) twice more -> the last one fails
    R("clear Cam"); trophy("Cam", 2); okb = buy("Cam", 1)
    chk("deal 2 a second time (2 of 2)", okb and uses(1) == 2, uses(1))
    R("clear Cam"); trophy("Cam", 2); okb = buy("Cam", 1, tries=2)
    chk("deal 2 a third time: sold out, nothing taken", not okb and uses(1) == 2 and "nautilus_shell" in inv("Cam"), (uses(1), inv("Cam")[:120]))
    # the second player sees the same stock
    R("clear Cam2"); trophy("Cam2", 2); okb = buy("Cam2", 1, tries=2)
    chk("Cam2: deal 2 sold out for him too", not okb and uses(1) == 2)
    R("clear Cam2"); trophy("Cam2", 1); R("give Cam2 minecraft:string 8"); okb = buy("Cam2", 0)
    chk("Cam2 buys deal 1 (the uses shared: 2 of 3)", okb and uses(0) == 2 and "lantern" in inv("Cam2"), uses(0))
    R("clear Cam"); trophy("Cam", 1); R("give Cam minecraft:string 8"); okb = buy("Cam", 0)
    chk("Cam buys deal 1 the last time (3 of 3)", okb and uses(0) == 3)
    R("clear Cam"); R("clear Cam2")
    unstage()

# ---------------------------------------------------------------- zone
def t_zone():
    print("[zone]"); stage(mode="survival")
    R(f"tp Cam {CX + 0.5} {L + 1} {CZ + 0.5}"); time.sleep(1.5)
    chk("in the oak a player is in adventure", wait(lambda: passed("execute if entity @a[name=Cam,gamemode=adventure]"), 4))
    wx, wz = CX + 4, CZ
    look_at("Cam", wx + 0.5, L + 2.5, wz + 0.5); time.sleep(0.4); tc.act("Cam", "!attack_on"); time.sleep(3); tc.act("Cam", "!attack_off")
    chk("the bark does not break (real attack, 3 s)", not passed(f"execute if block {wx} {L + 2} {wz} #minecraft:air"))
    R(f"summon minecraft:zombie {CX + 0.5} {L + 1} {CZ - 1.5} {{Tags:[\"t38z\"]}}"); time.sleep(2.5)
    chk("a zombie in the oak goes (no_spawn)", count("@e[tag=t38z]") == 0)
    R("gamemode adventure Cam")
    unstage()

# ---------------------------------------------------------------- restart
class tm:
    @staticmethod
    def restart():
        subprocess.run([os.path.join(ROOT, "tools/server.sh"), "stop"], capture_output=True); time.sleep(8)
        subprocess.Popen(f"cd {ROOT} && tools/server.sh start > server/console.out 2>&1", shell=True)
        for _ in range(90):
            time.sleep(2)
            try:
                if "players online" in R("list"): break
            except Exception: pass
        subprocess.run("pkill -f net.minecraft.client.main.Main", shell=True); time.sleep(3)
        subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py > server/client.out 2>&1", shell=True)
        subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py --name Cam2 --dir server/client2 --mem 1500M --size 640x360 > server/client2.out 2>&1", shell=True)
        for _ in range(90):
            time.sleep(2)
            try:
                l = R("list")
                if "Cam2" in l and re.search(r"\bCam(?!2)\b", l): break
            except Exception: pass
        time.sleep(6)
    @staticmethod
    def prof(sec=10):
        import glob, zipfile
        before = set(glob.glob(os.path.join(ROOT, "server/debug/profiling/*.zip"))); R("perf start")
        time.sleep(sec + 1); R("perf stop"); new = []
        for _ in range(40):
            new = sorted(set(glob.glob(os.path.join(ROOT, "server/debug/profiling/*.zip"))) - before)
            if new: break
            time.sleep(0.5)
        if not new: return {}
        time.sleep(1.0); t = zipfile.ZipFile(new[-1]).read("server/profiling.txt").decode()
        span = float(re.search(r"Time span: (\d+) ms", t).group(1)); ticks = float(re.search(r"Tick span: (\d+) ticks", t).group(1))
        out = {"tick": span / ticks}
        for m in re.finditer(r"\[05\][ |]*function (last_ember:[a-z_/0-9]+)\(\d+/\d+\) - [0-9.]+%/([0-9.]+)%", t): out[m.group(1)] = span * float(m.group(2)) / 100 / ticks
        return out
    @staticmethod
    def mspt():
        m = re.search(r"([0-9.]+)\s*ms", R("tick query")); return float(m.group(1)) if m else None

def counts():
    return (count(DEALER), count("@e[type=minecraft:armor_stand,tag=le.jseat]"), count(TR), count("@e[tag=le.jdeco]"),
            tuple(count(f"@e[type=minecraft:item_display,tag=le.jp{k}]") for k in range(len(M["pendants"]))))

def t_restart():
    print("[restart]"); stage()
    for p in M["pendants"]: R(f"forceload add {int(p['x'] // 1)} {int(p['z'] // 1)}")
    time.sleep(4)
    want = (1, 1, 1, len(M["frames"]) + len(M["displays"]), tuple([1] * len(M["pendants"])))
    chk("before: one of each", counts() == want, counts())
    u0 = [uses(i) for i in range(len(DEALS))]; g0 = sc("#jgen")
    tm.restart(); stage()
    for p in M["pendants"]: R(f"forceload add {int(p['x'] // 1)} {int(p['z'] // 1)}")
    time.sleep(6)
    chk("after a restart: one of each, no doubles", counts() == want, counts())
    chk("... the uses kept", [uses(i) for i in range(len(DEALS))] == u0, ([uses(i) for i in range(len(DEALS))], u0))
    chk("... the generation kept (no new dealer summoned)", sc("#jgen") == g0, (g0, sc("#jgen")))
    for p in M["pendants"]: R(f"forceload remove {int(p['x'] // 1)} {int(p['z'] // 1)}")
    unstage()
    R(f"tp Cam {CX + 600} {L + 40} {CZ}"); R(f"tp Cam2 {CX + 600} {L + 40} {CZ + 10}")
    time.sleep(25)
    chk("the chunks of the oak unloaded", not passed(f"execute if loaded {CX} {L} {CZ}"))
    R(f"tp Cam {CX + 0.5} {L + 1} {CZ + 0.5}"); R(f"tp Cam2 {CX - 0.5} {L + 1} {CZ - 0.5}")
    for p in M["pendants"]: R(f"forceload add {int(p['x'] // 1)} {int(p['z'] // 1)}")
    time.sleep(8)
    chk("after the chunks unloaded and loaded again: one of each", counts() == want, counts())
    for p in M["pendants"]: R(f"forceload remove {int(p['x'] // 1)} {int(p['z'] // 1)}")

# ---------------------------------------------------------------- perf
def t_perf():
    print("[perf: two players, one in the shop, one by a pendant]"); stage()
    p = M["pendants"][2]
    R(f"tp Cam {SX + 0.5 - 2.5} {L + 1} {SZ + 0.5 - 2.5}"); R(f"tp Cam2 {p['x'] + 2} {p['y'] - 1.4} {p['z']}"); time.sleep(4)
    p0 = tm.prof(10); ms = [tm.mspt() for _ in range(3)]
    f = sum(v for k, v in p0.items() if k.startswith("last_ember:junk/"))
    print(f"     profiler: junk/* {f:.4f} ms per tick, server tick {p0.get('tick', 0):.1f} ms, tick query {ms} ms")
    for k, v in sorted(((k, v) for k, v in p0.items() if "junk" in k), key=lambda kv: -kv[1])[:6]: print(f"       {k} {v:.4f}")
    chk("two players: junk/* under 0.1 ms per tick, the tick keeps up", 0 <= f < 0.1 and ms[0] is not None and max(ms) < 50, (f, ms))
    unstage()

SUITES = dict(build=t_build, view=t_view, trinkets=t_trinkets, chime=t_chime, trade=t_trade, price=t_price, zone=t_zone, restart=t_restart, perf=t_perf)
if __name__ == "__main__":
    for a in sys.argv[1:] or list(SUITES):
        SUITES[a]()
    print(f"junk: {ok} ok, {bad} failed")
