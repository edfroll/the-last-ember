#!/usr/bin/env python3
"""T-049 checks on the built world (world_cache.py redo ebb tide carrack, tools/build/rebuild.sh --start-only): the band of the Ebb, its cave,
the sunken ship. Clients Cam and Cam2 in the game (real keys, clicks, rowing and swimming through the dev agent), nobody in the Refuge. The
points: server/build/r2/{ebb,tide,carrack}.json; the scores: tools/build/{ebb,tide,carrack}_dp.py. The parts change one world: one process.
Usage: python3 tools/test_ebb.py [build camps wake sneak leash return rout move cycle end map notes both peace bzones brestart bperf | the cave ... | the ship ...]"""
import glob, importlib.util, json, math, os, re, subprocess, sys, threading, time, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools/build"))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
th = load("test_harbor"); te, tv, tc, R = th.te, th.tv, th.tc, th.R; wait, count, tpp, look, passed, heal, pos, have, swim, air, every, stage, safe, gills = th.wait, th.count, th.tpp, th.look, th.passed, th.heal, th.pos, th.have, th.swim, th.air, th.every, th.stage, th.safe, th.gills
J = lambda n: json.load(open(p, encoding="utf-8")) if os.path.exists(p := os.path.join(ROOT, "server/build/r2/%s.json" % n)) else {}
E, D, K = J("ebb"), J("tide"), J("carrack"); BOTH = ("Cam", "Cam2"); FAR = (-1100.5, 90, -60.5); OUT = (200.5, 200, 1500.5); ok = bad = 0       # FAR: in Р2, 100 and more from every place of the band
S = E["sites"]; BAND = "@e[tag=le.eb_m]"; BX = "@e[tag=le.eb_m,"; TRO = "minecraft:nautilus_shell"
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def sc(k, o="le.eb"): v = tc.score(k, o); return 0 if v is None else v
def st(k, v, o="le.eb"): R(f"scoreboard players set {k} {o} {v}")
def blk(q, b): return passed("execute if block %d %d %d %s" % (*q[:3], b))
def away(*who): [tpp(p, *FAR) for p in who]
def gt(): return int(tc.num(R("time query gametime"), r"(\d+)"))
def num(s): m = re.search(r"(-?[\d.]+)[a-z]?$", s.strip()); return float(m.group(1)) if m else None

# ---------------------------------------------------------------- the band
def cen(k): r = S["camp_%d" % k]["rect"]; return (r[0] + r[2] + 1) / 2, S["camp_%d" % k]["L"] + 1, (r[1] + r[3] + 1) / 2
def pts(k): return S["camp_%d" % k]["points"]
def fl(k, on=True): r = S["camp_%d" % k]["rect"]; R("forceload %s %d %d %d %d" % ("add" if on else "remove", r[0] - 16, r[1] - 16, r[2] + 16, r[3] + 16))
def resting(): return count(BX + "tag=le.ebr,nbt={NoAI:1b}]")
def band(k=1):
    """the band rests full in camp k, the camp loaded, the players at FAR (somebody has to be in Р2: its cycles)"""
    away(*BOTH); time.sleep(0.6); R("function last_ember:ebb/reset")
    if k != 1: st("#camp", k); R("function last_ember:ebb/save")
    fl(k); time.sleep(3.5); return wait(lambda: count(BAND) == 5 and resting() == 5, 8)
def front(k, d, back=False): s = pts(k)[0]; a = math.radians(s["yaw"]); g = -1 if back else 1; return s["x"] - math.sin(a) * d * g, s["y"], s["z"] + math.cos(a) * d * g
def seated(): R("tag @e[tag=le.tq] remove le.tq"); R("execute as @e[tag=le.eb_m,tag=le.eb_sleep] on vehicle run tag @s add le.tq"); return count("@e[type=minecraft:armor_stand,tag=le.ebseat,tag=le.tq]")
def near_at(p, k, dx=20, dy=4): x, y, z = cen(k); tpp(p, x + dx, y + dy, z)
def fly(*who): [R(f"effect give {p} minecraft:slow_falling infinite 0 true") for p in who]
def wake_all(): R("function last_ember:ebb/wake_all")
def killed(): near_at("Cam", sc("#camp")); wake_all(); time.sleep(0.5); [R(f"damage @e[tag=le.eb_{n},limit=1] 100 minecraft:player_attack by Cam") for n in range(1, 6)]; return wait(lambda: sc("#routed") == 1, 6)
def bstage(): stage(); safe(*BOTH); fly(*BOTH)

def t_build():
    print("[build]"); bstage(); away(*BOTH); r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/ebb_check.py")], capture_output=True, text=True); chk("ebb_check over the saved world", r.returncode == 0, r.stdout[-600:] + r.stderr[-300:])
    band(1); c = S["camp_1"]["containers"][0][1]; q = R("data get block %d %d %d" % tuple(c)); chk("camp 1: the chest has the loot of Р2, once", ("chests/r2/common" in q or "Items" in q) and sc("#lt1") == 1, q[:200]); T = ("item_display", "block_display", "text_display", "armor_stand"); worst = (0, "")
    for n, s in S.items():
        r = s["rect"]; tpp("Cam", (r[0] + r[2]) / 2, 90, (r[1] + r[3]) / 2); time.sleep(3.5)
        for cx in range((r[0] - 6) >> 4, ((r[2] + 6) >> 4) + 1):
            for cz in range((r[1] - 6) >> 4, ((r[3] + 6) >> 4) + 1): m = sum(count(f"@e[type=minecraft:{t},x={cx * 16},y=50,z={cz * 16},dx=15,dy=60,dz=15]") for t in T); worst = max(worst, (m, n))
        if "note" in s: chk(f"{n}: the note and its box, once", wait(lambda: count("@e[type=minecraft:interaction,tag=le.ebn%d]" % s["k"]) == 1, 4))
    chk("displays and stands: at most 30 in a chunk", worst[0] <= 30, worst); print("        the most:", worst); fl(1, False)

def t_camps():
    print("[camps]"); bstage(); chk("the band in camp 1: 5, all resting", band(1)); chk("3 «Багорщик», 2 «Гарпунщик», names hidden", count(BX + "type=minecraft:vindicator]") == 3 and count(BX + "type=minecraft:pillager]") == 2 and "1b" not in R("execute as %s run data get entity @s CustomNameVisible" % BAND))
    w = [R("data get entity @e[tag=le.eb_%d,limit=1] CustomName" % i) for i in range(1, 6)]; chk("their names", sum("Багорщик" in v for v in w) == 3 and sum("Гарпунщик" in v for v in w) == 2, w); ns = sum(p["kind"] == "sleep" for p in pts(1)); chk(f"the sleepers on their seats ({ns})", seated() == ns, seated())
    for i, p in enumerate(pts(1), 1): chk("member %d on its point (%s)" % (i, p["kind"]), passed("execute if entity @e[tag=le.eb_%d,x=%s,y=%s,z=%s,distance=..0.7]" % (i, p["x"], p["y"], p["z"])), R("data get entity @e[tag=le.eb_%d,limit=1] Pos" % i))
    h = [tc.hp("@e[tag=le.eb_%d,limit=1]" % i) for i in range(1, 6)]; chk("health x 1.25 (30 of 24)", h == [30.0] * 5, h); a = num(R("attribute @e[tag=le.eb_2,limit=1] minecraft:attack_damage get")); chk("the hook men strike x 1.1 (14.3 of 13 with the axe)", abs((a or 0) - 14.3) < 0.02, a); time.sleep(8); h = [tc.hp("@e[tag=le.eb_%d,limit=1]" % i) for i in range(1, 6)]; chk("nobody chokes on its point", h == [30.0] * 5, h)
    for k in (1, 2, 3): fl(k); time.sleep(2.5); f = S["camp_%d" % k]["fire"]; chk("camp %d: the fire %s" % (k, "burns" if k == 1 else "out"), blk(f, "minecraft:campfire[lit=%s]" % ("true" if k == 1 else "false")) and sc("#cs%d" % k) == (k == 1)); fl(k, False)
    for k in (2, 3): chk("camp %d: all five breathe on their points" % k, band(k)); time.sleep(6); h = [tc.hp("@e[tag=le.eb_%d,limit=1]" % i) for i in range(1, 6)]; chk("   unhurt", h == [30.0] * 5, h); fl(k, False)

def t_wake():
    print("[wake]"); bstage(); band(1); s = pts(1)[0]; tpp("Cam", *front(1, 10, True)); time.sleep(2); q = sc("#st"); chk("10 behind the sentry: they rest", q == 0 and resting() == 5, q); tpp("Cam", *front(1, 14)); look("Cam", s["x"], s["y"] + 1.6, s["z"])
    chk("14 in front of him: the whole band wakes", wait(lambda: sc("#st") == 1, 3, 0.2) and count(BX + "tag=le.eba]") == 5 and count(BX + "nbt={NoAI:1b}]") == 0); chk("the seats are gone", wait(lambda: count("@e[type=minecraft:armor_stand,tag=le.ebseat]") == 0, 3))
    band(1); p = pts(1)[2]; tpp("Cam", p["x"] - 4.5, p["y"], p["z"]); chk("4.5 from a sleeper: they wake", wait(lambda: sc("#st") == 1, 3, 0.2)); band(1); tpp("Cam", *front(1, 12, True)); time.sleep(1.5); w = sc("#wakes"); R("damage @e[tag=le.eb_3,limit=1] 1 minecraft:player_attack by Cam"); chk("a hit wakes all, once", wait(lambda: sc("#st") == 1 and sc("#wakes") == w + 1, 3, 0.2)); fl(1, False); away("Cam")

def t_sneak():
    print("[sneak]"); bstage(); band(1); s = pts(1)[0]; tc.act("Cam", "!sneak_on"); time.sleep(0.5); tpp("Cam", *front(1, 14)); look("Cam", s["x"], s["y"] + 1.6, s["z"]); time.sleep(2); chk("sneaking 14 in front of the sentry: not seen", sc("#st") == 0); tpp("Cam", *front(1, 8)); chk("sneaking 8 in front: seen", wait(lambda: sc("#st") == 1, 3, 0.2))
    tc.act("Cam", "!sneak_off"); band(1); tc.act("Cam", "!sneak_on"); time.sleep(0.5); o = pts(1); best = None
    for a in range(0, 360, 10):        # 5 from one of the resting, out of the sentry's cone, more than 4 from the others
        q = o[1]["x"] + 5 * math.cos(math.radians(a)), o[1]["y"], o[1]["z"] + 5 * math.sin(math.radians(a)); d = min(math.dist((q[0], q[1], q[2]), (p["x"], p["y"], p["z"])) for p in o)
        if d >= 4.4 and passed("execute if block %d %d %d air if block %d %d %d air" % (math.floor(q[0]), q[1], math.floor(q[2]), math.floor(q[0]), q[1] + 1, math.floor(q[2]))) and q[2] < s["z"]: best = q; break
    if best: tpp("Cam", *best); time.sleep(2); chk("sneaking 5 from the resting: passes", sc("#st") == 0, best); d = o[1]; tpp("Cam", d["x"] + 0.7 * (best[0] - d["x"]), d["y"], d["z"] + 0.7 * (best[2] - d["z"])); chk("sneaking 3.5: they wake", wait(lambda: sc("#st") == 1, 3, 0.2))
    else: chk("a place 5 from the resting", False)
    tc.act("Cam", "!sneak_off"); away("Cam"); fl(1, False)

def t_leash():
    print("[leash] 40"); bstage(); band(1); x, y, z = cen(1); near_at("Cam", 1); wake_all(); time.sleep(0.5); R(f"tp @e[tag=le.eb_2,limit=1] {x + 45} {y + 5} {z}"); chk("45 off the middle: put back", wait(lambda: passed(f"execute if entity @e[tag=le.eb_2,x={x},y={y},z={z},distance=..40]"), 3, 0.2)); away("Cam"); fl(1, False)

def t_return():
    print("[return]"); bstage(); band(1); near_at("Cam", 1); wake_all(); time.sleep(1); R("damage @e[tag=le.eb_2,limit=1] 4 minecraft:player_attack by Cam"); time.sleep(0.4); near_at("Cam", 1, 60, 10); chk("everybody farther than 48: on their points again", wait(lambda: sc("#st") == 0 and resting() == 5, 5)); chk("whole again", tc.hp("@e[tag=le.eb_2,limit=1]") == 30.0)
    for i, p in enumerate(pts(1), 1): chk("member %d on its point" % i, passed("execute if entity @e[tag=le.eb_%d,x=%s,y=%s,z=%s,distance=..0.7]" % (i, p["x"], p["y"], p["z"])))
    away("Cam"); fl(1, False)

def t_rout():
    print("[rout]"); bstage(); band(1); fl(2); n = sc("#routs"); tr = have("Cam", TRO); chk("all five killed: routed", killed()); d = sc("#t") - gt(); chk("once; stands up in 24000", sc("#routs") == n + 1 and 23800 <= d <= 24000, d); near_at("Cam", 1, 30, 10); time.sleep(2.5); chk("somebody within 48: the camp still shows itself", sc("#cs1") == 1); away("Cam"); chk("nobody near: camp 1 is left, the fire out", wait(lambda: sc("#cs1") == 0, 5) and blk(S["camp_1"]["fire"], "minecraft:campfire[lit=false]")); R("kill @e[type=minecraft:item]")
    R("tick sprint 24000"); wait(lambda: sc("#routed") == 0, 400, 2); chk("24000 ticks later: full in camp 2, the camp lives", wait(lambda: sc("#camp") == 2 and count(BAND) == 5 and resting() == 5 and sc("#cs2") == 1, 10, 0.5), (sc("#camp"), count(BAND), sc("#cs2"))); c = S["camp_2"]["containers"][0][1]; q = R("data get block %d %d %d" % tuple(c)); chk("its barrel has the loot of Р2", "chests/r2/common" in q or "Items" in q, q[:200]); fl(1, False); fl(2, False)
    # the time passes with nobody in Р2 at all: the step happens at the first second somebody is there
    band(1); killed(); away("Cam"); st("#t", gt() + 200); [tpp(p, 0.5, 103, 12.5) for p in BOTH]; fl(1, False); time.sleep(13); a = sc("#routed"); away("Cam"); chk("nobody in Р2: it waits; somebody comes: camp 2", a == 1 and wait(lambda: sc("#camp") == 2 and sc("#routed") == 0, 10), (a, sc("#camp"), sc("#routed"), sc("#t") - gt()))

def t_move():
    print("[move]"); bstage(); band(1); fl(2); due = lambda: st("#t", gt() - 1); near_at("Cam", 1); wake_all(); time.sleep(0.5); R("damage @e[tag=le.eb_4,limit=1] 100 minecraft:player_attack by Cam"); chk("one killed: 4 left", wait(lambda: sc("#alive") == 4, 5)); near_at("Cam", 1, 60, 5); time.sleep(2); due(); time.sleep(2.5); chk("its time came, Cam within 64: it stays", sc("#camp") == 1); away("Cam")
    chk("nobody near: camp 2, five again", wait(lambda: sc("#camp") == 2 and sc("#alive") == 5 and count(BAND) == 5 and sc("#cs1") == 0 and sc("#cs2") == 1, 10, 0.5)); d = sc("#t") - gt(); chk("the next one in 72000", 71700 <= d <= 72000, d); fl(3); near_at("Cam", 3, 40, 5); due(); time.sleep(2.5); chk("Cam within 64 of the next camp: it stays", sc("#camp") == 2); away("Cam"); chk("then camp 3", wait(lambda: sc("#camp") == 3, 4)); [fl(k, False) for k in (1, 2, 3)]

def t_cycle():
    print("[cycle]"); bstage(); band(1); [fl(k) for k in (1, 2, 3)]; q = [sc("#camp")]
    for _ in range(3): st("#t", gt() - 1); time.sleep(2.5); q.append(sc("#camp"))
    chk("1 -> 2 -> 3 -> 1", q == [1, 2, 3, 1], q); chk("the camps follow", wait(lambda: [sc("#cs%d" % k) for k in (1, 2, 3)] == [1, 0, 0], 5)); [fl(k, False) for k in (1, 2, 3)]

def t_end():
    print("[end]"); bstage(); band(1); fl(2); w = sc("#w.st", "le.tr"); st("#w.st", 2, "le.tr"); chk("the Widow dead: the next rout is the last", killed() and sc("#done") == 1); away("Cam"); time.sleep(2.5); st("#t", gt() - 1); time.sleep(3); chk("nobody stands up, all three camps left", count(BAND) == 0 and [sc("#cs%d" % k) for k in (1, 2)] == [0, 0]); st("#w.st", w, "le.tr"); fl(1, False); fl(2, False); R("function last_ember:ebb/reset")

CHART = '[minecraft:custom_data~{le_citem:"ebb_chart"}]'
def t_map():
    print("[map]"); bstage(); band(1); st("#st", 1); [R(f"tag {p} remove le.ebmap") for p in BOTH]; q = S["camp_1"]["table"]; g = lambda p: tc.num(R(f"clear {p} minecraft:paper{CHART} 0"), r"Found (\d+)") or 0
    def at(p, dx, dz): tpp(p, q[0] + 0.5 + dx, q[1], q[2] + 0.5 + dz); time.sleep(1.2); look(p, q[0] + 0.5, q[1] + 1.1, q[2] + 0.5); time.sleep(0.5); return th.clicked(p, "le.ebmapc")
    chk("a click", at("Cam", 0.3, 1.8)); time.sleep(0.6); chk("Cam has the scrap", g("Cam") == 1, g("Cam")); at("Cam", 0.3, 1.8); time.sleep(0.6); chk("once for a player", g("Cam") == 1); at("Cam2", 0.3, 1.8); time.sleep(0.6); chk("Cam2 has his own", g("Cam2") == 1); t = R('data get entity Cam Inventory[{id:"minecraft:paper"}].components."minecraft:lore"'); chk("its three lines", all(v in t for v in ("От старого подъёма на север, под знаком.", "С берега хода нет.", "Ложись в лодку и пригнись.")), t[:300]); chk("the sheet stays", count("@e[type=minecraft:item_display,tag=le.ebt_chart]") == 1); [R(f"clear {p}") for p in BOTH]; fl(1, False)

def t_notes():
    print("[notes]"); bstage(); R("function last_ember:ebb/reset")
    for k in (1, 2, 3, 5):
        q = S["trace_%d" % k]["note"]; R("scoreboard players set Cam le.ebwin 0"); r = False; tpp("Cam", q[0] + 0.5, q[1] + 1, q[2] + 2.5); wait(lambda: count("@e[type=minecraft:interaction,tag=le.ebn%d]" % k) == 1, 12)
        for dx, dz in ((1.6, 0), (0, 1.6), (0, -1.6), (-1.6, 0), (1.3, 1.3), (1.3, -1.3)):
            y = next((y for y in (q[1], q[1] + 1, q[1] - 1) if passed("execute if block %d %d %d #last_ember:gaze_pass if block %d %d %d #last_ember:gaze_pass unless block %d %d %d #last_ember:gaze_pass" % sum(((math.floor(q[0] + 0.5 + dx), y + j, math.floor(q[2] + 0.5 + dz)) for j in (0, 1, -1)), ()))), None)
            if y is None: continue
            tpp("Cam", q[0] + 0.5 + dx, y, q[2] + 0.5 + dz); wait(lambda: count("@e[type=minecraft:interaction,tag=le.ebn%d]" % k) == 1, 6); time.sleep(0.8); look("Cam", q[0] + 0.5, q[1] + 0.2, q[2] + 0.5); time.sleep(0.4); r = th.clicked("Cam", "le.ebn%d" % k, 2); tc.act("Cam", "!sneak_off")
            if r: break
        chk("trace %d: a click opens its note" % k, r and wait(lambda: sc("Cam", "le.ebwin") == 20 + k, 3), (r, sc("Cam", "le.ebwin")))
    b = S["trace_4"]["board"]; tpp("Cam", b[0], b[1] + 3, b[2] + 4); time.sleep(3); q = R("data get block %d %d %d front_text" % tuple(b)); chk("trace 4: the board on the tree", "Он продал" in q and "без моря" in q, q); away("Cam")

def t_both():
    print("[both] the bands of Р1 and Р2 at once"); bstage(); band(1); R("function last_ember:bands/reset"); R("forceload add -608 -288 -544 -224"); a = "@e[tag=le.bnd_r1]"; m = json.load(open(os.path.join(ROOT, "server/build/r1/bands.json")))["sites"]["camp_1"]["rect"]; R("forceload add %d %d %d %d" % (m[0] - 8, m[1] - 8, m[2] + 8, m[3] + 8)); chk("both rest in their camps", wait(lambda: count(a) == 5 and count(BAND) == 5, 12), (count(a), count(BAND))); near_at("Cam", 1); wake_all(); time.sleep(1); chk("the Ebb wakes, the other does not", sc("#st") == 1 and sc("#st", "le.bd") == 0 and count(a) == 5); killed(); chk("the Ebb routed, the other whole", sc("#routed") == 1 and sc("#routed", "le.bd") == 0 and count(a) == 5); R("forceload remove all"); band(1); fl(1, False)

def t_peace():
    print("[peace] of the band"); bstage(); band(1); n = sc("#routs"); R("difficulty peaceful"); time.sleep(4); chk("no raiders, no rout", count(BAND) == 0 and sc("#routs") == n and sc("#routed") == 0); R("difficulty easy"); chk("easy: they are back", wait(lambda: count(BAND) == 5, 8)); fl(1, False)

def t_bzones():
    print("[zones] the camps are not a zone"); bstage(); band(1); gm = lambda g: passed(f"execute if entity @a[name=Cam,gamemode={g}]"); st("#done", 1); near_at("Cam", 1, 3, 2); time.sleep(2.5); chk("camp 1: survival", gm("survival")); R("function last_ember:ebb/reset"); fl(1, False)

def t_brestart():
    print("[restart] in the band's fight"); bstage(); band(1); near_at("Cam", 1); wake_all(); time.sleep(1); R("damage @e[tag=le.eb_5,limit=1] 100 minecraft:player_attack by Cam"); wait(lambda: sc("#alive") == 4, 5); [tpp(p, *OUT) for p in BOTH]; [R(f"gamemode spectator {p}") for p in BOTH]; R("save-all flush"); time.sleep(1); tv.restart(); [tc.act(p, "!sneak_off") for p in BOTH]; bstage(); away(*BOTH); fl(1); chk("they rest, four of them, no doubles", wait(lambda: sc("#st") == 0 and sc("#alive") == 4 and count(BAND) == 4 and resting() == 4, 15), (sc("#st"), sc("#alive"), count(BAND), resting())); band(1); fl(1, False)

def profile(own):
    """ms a tick: (all modules of Р2 and the fights, those of `own`)"""
    d = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(d)); R("perf start"); wait(lambda: set(glob.glob(d)) - old, 30, 1); time.sleep(2); z = max(set(glob.glob(d)) - old, key=os.path.getmtime); t = zipfile.ZipFile(z).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]; ms = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1))
    f = lambda n: sum(map(float, re.findall(r"function last_ember:%s\(\d+/\d+\) - [\d.]+%%/([\d.]+)%%" % n, t))) / 100 * ms; return round(f("(?:region/r2_(?:second|quick))"), 4), round(f(own), 4)
def t_bperf():
    print("[perf] of the band, ms per tick"); bstage(); band(1); own = "ebb/(?:second|quick)"; near_at("Cam", 1, 8); near_at("Cam2", 1, -8); wake_all(); time.sleep(2); v = [profile(own) for _ in range(3)]; print("        ", v); chk("awake, two players: at most 0.15 (the middle of three)", sorted(q[1] for q in v)[1] <= 0.15, v); away(*BOTH); fl(1, False); time.sleep(3); v = profile(own); print("         two in Р2, far from the camps:", v)

ALL = "build camps wake sneak leash return rout move cycle end map notes both peace bzones brestart bperf".split()
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL:
        t1 = time.time(); globals()["t_" + k](); print(f"   ({time.time() - t1:.0f} s)", flush=True)
    R("tick rate 20"); R("time set 6000"); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
