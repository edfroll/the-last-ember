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

def camp_state(k):
    """how many blocks of the camp k differ from its template «live» and from «gone» (server/build/r2/ebb_camp<k>_<state>.txt); how a fence
    joins its neighbours is left to the game"""
    o = {}
    for s in ("live", "gone"): o[s] = sum(not blk(tuple(map(int, l.split()[:3])), re.sub(r"(_fence)\[.*", r"\1", l.split(None, 3)[3].strip())) for l in open(os.path.join(ROOT, "server/build/r2/ebb_camp%d_%s.txt" % (k, s))) if l[0] in "-0123456789")
    return o
def t_camps():
    print("[camps]"); bstage(); chk("the band in camp 1: 5, all resting", band(1)); chk("3 «Багорщик», 2 «Гарпунщик», names hidden", count(BX + "type=minecraft:vindicator]") == 3 and count(BX + "type=minecraft:pillager]") == 2 and "1b" not in R("execute as %s run data get entity @s CustomNameVisible" % BAND))
    w = [R("data get entity @e[tag=le.eb_%d,limit=1] CustomName" % i) for i in range(1, 6)]; chk("their names", sum("Багорщик" in v for v in w) == 3 and sum("Гарпунщик" in v for v in w) == 2, w); ns = sum(p["kind"] == "sleep" for p in pts(1)); chk(f"the sleepers on their seats ({ns})", seated() == ns, seated())
    for i, p in enumerate(pts(1), 1): chk("member %d on its point (%s)" % (i, p["kind"]), passed("execute if entity @e[tag=le.eb_%d,x=%s,y=%s,z=%s,distance=..0.7]" % (i, p["x"], p["y"], p["z"])), R("data get entity @e[tag=le.eb_%d,limit=1] Pos" % i))
    h = [tc.hp("@e[tag=le.eb_%d,limit=1]" % i) for i in range(1, 6)]; chk("health x 1.25 (30 of 24)", h == [30.0] * 5, h); a = num(R("attribute @e[tag=le.eb_2,limit=1] minecraft:attack_damage get")); chk("the hook men strike 10 (T-055)", abs((a or 0) - 10) < 0.02, a); time.sleep(8); h = [tc.hp("@e[tag=le.eb_%d,limit=1]" % i) for i in range(1, 6)]; chk("nobody chokes on its point", h == [30.0] * 5, h)
    for k in (1, 2, 3): fl(k); time.sleep(2.5); f = S["camp_%d" % k]["fire"]; chk("camp %d: the fire %s" % (k, "burns" if k == 1 else "out"), blk(f, "minecraft:campfire[lit=%s]" % ("true" if k == 1 else "false")) and sc("#cs%d" % k) == (k == 1)); fl(k, False)
    band(1); x = killed(); near_at("Cam", 1); time.sleep(4); w = camp_state(1); chk("routed, a player still near: the camp waits", x and w["live"] <= 1 and w["gone"] > 9, w); away(*BOTH); fl(1); time.sleep(3.5); w = camp_state(1); chk("   everybody 48 away: every block as in «gone»", w["gone"] == 0 and w["live"] > 9, w); fl(1, False); bstage()
    away(*BOTH); time.sleep(0.6)
    for f, n in (((1, 0), "the band in camp 1"), ((2, 0), "the band in camp 2"), ((3, 0), "the band in camp 3"), ((3, 1), "the band gone for good")):      # T-049, the acceptance: every block of the three camps, by the templates
        R("function last_ember:ebb/reset"); R("scoreboard players set #camp le.eb %d" % f[0]); R("scoreboard players set #done le.eb %d" % f[1]); [fl(k) for k in (1, 2, 3)]; time.sleep(3.5); w = {k: camp_state(k) for k in (1, 2, 3)}; [fl(k, False) for k in (1, 2, 3)]; g = {k: "live" if f == (k, 0) else "gone" for k in w}
        chk(f"{n}: the blocks of the camps are {g[1]}, {g[2]}, {g[3]}", all(w[k][g[k]] == 0 and w[k]["live" if g[k] == "gone" else "gone"] > 9 for k in w), w)
    bstage()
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
    print("[rout]"); bstage(); tw("reset"); band(1);          # (T-055: the Widow left dead by another test makes every rout the last one)
    fl(2); n = sc("#routs"); tr = have("Cam", TRO); chk("all five killed: routed", killed()); d = sc("#t") - gt(); chk("once; stands up in 24000", sc("#routs") == n + 1 and 23800 <= d <= 24000, d); near_at("Cam", 1, 30, 10); time.sleep(2.5); chk("somebody within 48: the camp still shows itself", sc("#cs1") == 1); away("Cam"); chk("nobody near: camp 1 is left, the fire out", wait(lambda: sc("#cs1") == 0, 5) and blk(S["camp_1"]["fire"], "minecraft:campfire[lit=false]")); R("kill @e[type=minecraft:item]")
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
    chk("a click", at("Cam", 0.3, 1.8)); time.sleep(0.6); chk("Cam has the scrap", g("Cam") == 1, g("Cam")); at("Cam", 0.3, 1.8); time.sleep(0.6); chk("once for a player", g("Cam") == 1); tpp("Cam", q[0] + 3.5, q[1], q[2] + 3.5); time.sleep(0.6); at("Cam2", 0.3, 1.8); time.sleep(0.6); chk("Cam2 has his own", g("Cam2") == 1); t = R('data get entity Cam Inventory[{id:"minecraft:paper"}].components."minecraft:lore"'); chk("its three lines", all(v in t for v in ("От старого подъёма на север, под знаком.", "С берега хода нет.", "Ложись в лодку и пригнись.")), t[:300]); chk("the sheet stays", count("@e[type=minecraft:item_display,tag=le.ebt_chart]") == 1); [R(f"clear {p}") for p in BOTH]; fl(1, False)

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
def gt_(): return int(re.search(r"is (\d+)", R("time query gametime")).group(1))
def online(): r = R("list"); return all(re.search(r"\b%s\b" % p, r) for p in BOTH)
def profiles(own, n=3):
    """n measures; one before or after which a player is not in the game does not count (a client paused in the air is kicked)"""
    v = []; kb = lambda c: [R(f"attribute {p} minecraft:knockback_resistance modifier {c}") for p in BOTH]; kb("add last_ember:test_perf 1 add_value")      # nobody is thrown up in the moment the client stops
    still = lambda: all(passed(f"execute as {p} at @s if data entity @s {{OnGround:1b}}") or passed(f"execute at {p} if block ~ ~ ~ minecraft:water") for p in BOTH)
    for _ in range(n + 2):
        if len(v) == n: break
        a = online() and wait(still, 10, 0.1); q = profile(own) if a else 0; b = a and online(); v.append(q) if b else print("         not counted: both in the game and on the ground before %s, both in the game after %s %s" % (bool(a), bool(b), q))
        if not online(): break
    kb("remove last_ember:test_perf"); return v
def t_bperf():
    print("[perf] of the band, ms per tick (the cycles of Р2, where the band's own cycle runs; its functions apart)"); bstage(); band(1); own = "ebb/(?:second|quick)"; near_at("Cam", 1, 8); near_at("Cam2", 1, -8); wake_all(); time.sleep(2); v = profiles(own); print("        ", v); chk("awake, two players: at most 0.15 (the middle of three), both in the game before and after each", len(v) == 3 and 0 < sorted(sum(q) for q in v)[1] <= 0.15, v); away(*BOTH); fl(1, False); time.sleep(3); v = profiles(own, 1); print("         two in Р2, far from the camps:", v)

# ---------------------------------------------------------------- the cave (owner w)
W1 = "@e[type=minecraft:illusioner,tag=le.tr_widow,limit=1]"; MEN = "@e[type=minecraft:vindicator,tag=le.tr_wman]"; W = lambda k: sc("#w." + k, "le.tr"); tw = lambda f: R("function last_ember:treasury/gen/tide/" + f); L = D.get("low"); CHN = (-1235.5, 62.6, -149.5)
def cave(p, x=-1230.5, y=63, z=-156): tpp(p, x, y, z, -90)

def low(): """the cells of water in the low floor by layers""" ; return [sum(passed("execute if block %d %d %d minecraft:water[level=0]" % (x, y, z)) for x in range(L[0], L[3] + 1) for z in range(L[2], L[5] + 1)) for y in (61, 62)]

def full(): """how many cells of each layer are free for water: from the blocks of the build"""; return D.setdefault("_free", None) or D.update(_free=tfree()) or D["_free"]
def logged(): return [q[:3] for q in D["steps"] if blk(q, "minecraft:spruce_stairs[waterlogged=true]")]
def shut(): return all(blk(q, "minecraft:dark_oak_planks") for q in D["gate"])
def wdead(): return W("st") == 2
def wready(): return wait(lambda: W("st") == 0 and count(W1[:-9] + "]") == 1 and count(MEN) == 2 and passed(f"execute as {W1} if data entity @s {{NoAI:1b}}"), 12)
def wfresh(): R("difficulty easy"); tw("reset"); time.sleep(1.2); return wready()
def whit(d): R(f"damage {W1} {d} minecraft:player_attack by Cam"); time.sleep(0.6)
def wwake(*who): [cave(p, -1230.5 + 1.2 * i) for i, p in enumerate(who)]; return wait(lambda: W("st") == 1, 4, 0.1)
def tstage(): stage(); safe(*BOTH); tpp("Cam", *CHN[:1], 60.4, CHN[2]); gills(*BOTH); tpp("Cam2", CHN[0] - 1, 60.4, CHN[2]); time.sleep(4); return wfresh()
def tfree():
    v = [0, 0]
    if not os.path.exists(os.path.join(ROOT, "server/build/r2/tide.txt")): raise SystemExit("no server/build/r2/tide.txt: python3 tools/build/tide_build.py writes it (then git checkout -- zones)")
    for l in open(os.path.join(ROOT, "server/build/r2/tide.txt"), encoding="utf-8"):
        a = l.split(None, 3)
        if len(a) == 4 and a[0] != "#" and a[3].startswith("minecraft:air"):
            x, y, z = map(int, a[:3])
            if L[0] <= x <= L[3] and L[2] <= z <= L[5] and y in (61, 62): v[y - 61] += 1
    return v

def t_cave():
    print("[cave]"); R("save-all flush"); r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/tide_check.py")], capture_output=True, text=True); chk("tide_check over the saved world", r.returncode == 0, r.stdout[-600:] + r.stderr[-300:]); chk("the Widow and two hook men, asleep", tstage(), (W("st"), count(W1[:-9] + "]"), count(MEN)))
    chk("her place, her back to the way in", math.dist(pos(W1), D["widow"][:3]) < 0.3 and abs(num(R(f"data get entity {W1} Rotation[0]")) + 90) < 1, pos(W1)); chk("dry, the gate shut, no wet steps", low() == [0, 0] and shut() and not logged(), (low(), shut(), logged())); e = {"the note": "@e[type=minecraft:interaction,tag=le.tdnote]", "the portrait": "@e[type=minecraft:item_frame,tag=le.td_face]", "the hat": "@e[type=minecraft:armor_stand,tag=le.td_hat]", "two boats": "@e[type=minecraft:spruce_boat,tag=le.tdboat]"}
    R("gamemode spectator Cam"); tpp("Cam", -1275.5, 64, -150); tpp("Cam2", -1276.5, 64, -150); time.sleep(3); cave("Cam2", -1235.5, 61, -150); cave("Cam"); time.sleep(3); [chk(k, count(q) == (2 if "two" in k else 1), count(q)) for k, q in e.items()]; T = ("item_display", "block_display", "text_display", "armor_stand", "item_frame"); w = max((sum(count(f"@e[type=minecraft:{t},x={cx * 16},y=50,z={cz * 16},dx=15,dy=40,dz=15]") for t in T), cx, cz) for cx in range(-78, -74) for cz in range(-11, -7)); chk("displays and stands: at most 30 in a chunk", w[0] <= 30, w); print("        the most:", w[0])
    R("difficulty peaceful"); time.sleep(3); chk("peaceful: she counts as dead, the lock is off, no trophies", wdead() and blk(D["lock"], "minecraft:air") and have("Cam", TRO) == 0); chk("the low floor is full, two sources deep", wait(lambda: low() == full(), 14, 1), (low(), full())); chk("the gate is water, the lower steps are wet", not shut() and len(logged()) == 4, logged()); stage(("Cam",)); R("difficulty peaceful")
    q = pos("@e[type=minecraft:interaction,tag=le.tdnote,limit=1]"); cave("Cam", q[0] - 1.7, 63, q[2]); time.sleep(1); R("scoreboard players set Cam le.ebwin 0"); look("Cam", q[0], q[1] + 0.1, q[2]); time.sleep(0.5); r = th.clicked("Cam", "le.tdnote", 2); tc.act("Cam", "!sneak_off"); chk("the note on the table opens", r and wait(lambda: sc("Cam", "le.ebwin") == 26, 3)); chk("adventure in the cave", passed("execute if entity @a[name=Cam,gamemode=adventure]")); c = D["chest"]; cave("Cam", c[0] - 1, 67, c[2] + 0.5); time.sleep(1); look("Cam", c[0] + 0.3, c[1] + 0.5, c[2] + 0.5); time.sleep(0.4); tc.act("Cam", "!use"); time.sleep(1); tc.act("Cam", "!sneak_off"); t = R("data get block %d %d %d Items" % tuple(c)); chk("the chest opens", "id:" in t, t[:200]); print("        ", re.findall(r'id: "([^"]+)"', t))
    R("function last_ember:vault/refill {id:\"r2_tide\"}"); R("gamemode spectator Cam"); R("difficulty easy"); chk("a new fight can be had (reset)", wfresh()); cave("Cam", c[0] - 1, 67, c[2] + 0.5); R("gamemode creative Cam"); chk("dry again, the lock on", wait(lambda: low() == [0, 0] and shut() and not logged(), 4) and blk(D["lock"], D["lock"][3]))

def rowed(x, yaw):
    """both in one boat, Cam rows with the real key: from the sea through the slit (or back); -> the least health, reached"""
    b = "@e[type=minecraft:oak_boat,tag=le.tqb,limit=1]"; R("kill @e[type=minecraft:oak_boat,tag=le.tqb]"); tpp("Cam", x, 64, -149.5, yaw); tpp("Cam2", x, 64, -149.5, yaw); time.sleep(1.5); R(f'summon minecraft:oak_boat {x} 62.6 -149.5 {{Tags:["le.tqb"],Rotation:[{yaw}f,0f]}}'); [R(f"ride {p} mount {b}") for p in BOTH]; time.sleep(1.2); g = -1230.6 if yaw < 0 else -1246; h = []; e = []; t0 = time.time(); tc.act("Cam", "!fwd_on")
    while time.time() - t0 < 14:
        q = pos(b); h += [min(tc.hp(p) for p in BOTH)]; e.append(round(pos("Cam")[1], 2))
        if q and (q[0] > g if yaw < 0 else q[0] < g): break
        time.sleep(0.2)
    tc.act("Cam", "!fwd_off"); r = bool(q) and (q[0] > g if yaw < 0 else q[0] < g); two = all(passed(f"execute as {p} on vehicle if entity @s[tag=le.tqb]") for p in BOTH); print("        boat at", [round(v, 1) for v in q or []], "seats at y", sorted(set(e))[:4], "in", round(time.time() - t0, 1), "s"); return r and two, min(h)
def t_boat():
    print("[boat]"); tstage(); [R(f"effect clear {p}") for p in BOTH]; [R(f"effect give {p} minecraft:saturation infinite 0 true") for p in BOTH]; r = rowed(-1246, -90); chk("two in one boat through the slit into the basin, nobody hurt", r[0] and r[1] >= 20, r); time.sleep(4); chk("4 s in the basin in the boat: she sleeps", W("st") == 0); r = rowed(-1231, 90); chk("and back out to the sea", r[0] and r[1] >= 20, r); R("kill @e[type=minecraft:oak_boat,tag=le.tqb]"); chk("she still sleeps", W("st") == 0)
    safe(*BOTH); gills(*BOTH); bt = lambda k: f"@e[type=minecraft:spruce_boat,tag=le.tdb{k}]"; b = D["boats"]; cave("Cam", -1235.5, 61, -150); cave("Cam2", -1235.5, 61, -150); wait(lambda: count(bt(1)) == count(bt(2)) == 1, 6); R(f"tp {bt(1)[:-1]},limit=1] -1246.5 62.6 -150"); R(f"kill {bt(2)}"); time.sleep(3); chk("not while somebody is about", count(bt(2)) == 0); [tpp(p, -1275.5, 64, -150) for p in BOTH]; fly(*BOTH); time.sleep(5); near = lambda k: passed(f"execute positioned {b[k - 1][0]} {b[k - 1][1]} {b[k - 1][2]} if entity {bt(k)[:-1]},distance=..4]"); chk("nobody within 32: both back, one each", near(1) and near(2) and count(bt(1)) == count(bt(2)) == 1, (count(bt(1)), count(bt(2))))

def t_widow():
    print("[widow]"); tstage(); time.sleep(3); chk("two in the water of the channel: she sleeps", W("st") == 0); chk("on the planks: she wakes", wwake(*BOTH)); h = tc.hp(W1); chk("health 100 + 40 x 2 + 500", abs(h - 680) < 1, h); chk("awake, named; the hook men too", passed(f"execute as {W1} if data entity @s {{NoAI:0b,CustomNameVisible:1b}}") or "1b" in R(f"data get entity {W1} CustomNameVisible"))
    chk("their names, hidden for the men", "Вдова Шторма" in R(f"data get entity {W1} CustomName") and "Багорщик" in R(f"data get entity {MEN[:-1]},limit=1] CustomName")); chk("on easy: blindness for one of them within 21 s", wait(lambda: any("blindness" in R(f"data get entity {p} active_effects") for p in BOTH), 21, 0.3)); chk("it is counted once in 20 s", W("blinds") >= 1 and W("bl") > 200, W("bl"))
    a = "@e[type=minecraft:arrow,tag=le.ar,limit=1]"; r = wait(lambda: count("@e[type=minecraft:arrow]") > 0 and any("3.1d" in R(f"execute as @e[type=minecraft:arrow] run data get entity @s damage") for _ in (0,)), 25, 0.05); chk("her arrows: 3.1 x 1.6 = 5", r, R("execute as @e[type=minecraft:arrow] run data get entity @s damage"))
    R(f"effect give {W1} minecraft:invisibility 5 0 true"); time.sleep(2.5); g = W("g"); whit(20); chk("unseen behind her doubles: there, hit, counted", W("st") == 1 and W("g") == g and W("hp") <= 660 and count(W1[:-9] + "]") == 1, (W("st"), W("hp"))); R(f"tp {W1} -1250 64 -150"); chk("out of the cave: back at once", wait(lambda: pos(W1) and pos(W1)[0] > -1240, 2), pos(W1)); R(f"tp {W1} -1236 63 -150"); time.sleep(0.6); chk("in the channel she may be", pos(W1)[0] > -1240)
    [tpp(p, -1262, 64, -150) for p in BOTH]; fly(*BOTH); t0 = time.time(); r = wait(lambda: W("st") == 0, 16, 0.2); d = time.time() - t0; chk("nobody in the cave for 10 s: asleep, whole", r and 8 < d < 13.5 and wready() and tc.hp(W1) == 640, (d, tc.hp(W1))); R(f"damage {W1} 5 minecraft:player_attack by Cam"); chk("a hit wakes", wait(lambda: W("st") == 1, 2)); chk("alone: 100 + 40 + 500 at least", tc.hp(W1) >= 630, tc.hp(W1)); wfresh()

def t_tide():
    print("[tide]"); tstage(); wwake(*BOTH); n = W("calls"); cave("Cam", -1220.5, 61, -150.5); R("effect clear Cam minecraft:water_breathing"); cave("Cam2", -1212.5, 63, -156); time.sleep(1); whit(80); chk("above the half: dry", W("called") == 0 and low() == [0, 0]); whit(40); t0 = time.time(); chk("the half: the water is let in", wait(lambda: W("called") == 1 and W("wt") >= 1, 3)); m = []
    while W("wt") < 10 and time.time() - t0 < 14: m.append((round(time.time() - t0), low())); time.sleep(0.6)
    chk("full within 10 s, layer by layer", low() == full() and time.time() - t0 <= 12.5, (time.time() - t0, low(), full())); print("        ", m[::3]); chk("the gate is open, the lower steps are wet", not shut() and len(logged()) == 4); f = D["fire"]; chk("the fire, the table and the planks are dry", blk(f, "minecraft:campfire[lit=true]") and not any(passed("execute if block %d 63 %d minecraft:water" % (x, z)) for x in range(-1233, -1209) for z in (-157, -156, -155, -146, -145, -144))); y0 = pos("Cam")[1]
    x = D["steps"][0]; tc.act("Cam", "!jump_on"); time.sleep(1); go = lambda: R("execute as Cam at @s anchored eyes run rotate @s facing %s 64.2 %s" % (x[0] + 0.9, x[2] - 2.5)); go(); tc.act("Cam", "!fwd_on"); r = wait(lambda: (go(), pos("Cam")[1] >= 62.99 and pos("Cam")[2] < -154.4)[-1], 9, 0.1); tc.act("Cam", "!fwd_off"); tc.act("Cam", "!jump_off"); chk("who stood below swims up and walks out by the steps, by the real keys", r, (y0, pos("Cam"))); heal("Cam"); safe("Cam"); whit(30); time.sleep(2); chk("once a fight", W("calls") == n + 1, (W("calls"), n)); chk("she is still there", count(W1[:-9] + "]") == 1 and W("st") == 1)
    whit(200); chk("dead: «Отлив ушёл.», the state", wait(lambda: wdead(), 6)); time.sleep(1.5); chk("the water stays", low() == full()); wfresh()

def t_tideback():
    print("[tideback]"); tstage(); full_ = lambda: low() == full(); go = lambda: (wwake("Cam"), whit(W("hp") - W("half") + 5 if W("hp") > 500 else 95), wait(lambda: W("wt") >= 3, 6))
    dry = lambda: low() == [0, 0] and shut() and not logged(); go(); tw("sleep"); chk("asleep in the middle of the tide: dry, the gate shut, no wet steps", wait(dry, 4), (low(), shut(), logged())); go(); chk("the tide runs again in the next fight", W("wt") >= 3, W("wt")); [tpp(p, -1100.5, 90, 300.5) for p in BOTH]; chk("everybody far away, the cave unloaded: asleep in 10 s", wait(lambda: W("st") == 0, 20, 0.5)); gone = not passed("execute if loaded -1219 63 -150"); [tpp(p, *CHN[:1], 60.4, CHN[2]) for p in BOTH]; time.sleep(5); chk("back again: dry", gone and wait(dry, 4), (gone, low(), shut(), logged())); wready()
    go(); whit(400); chk("killed in the middle of the tide", wait(wdead, 6), W("st")); print("         at the death:", W("wt")); chk("it fills to the end", wait(full_, 14, 0.8), (W("wt"), low())); chk("   and stays wet", len(logged()) == 4); wfresh(); chk("reset: all of it gone", wait(dry, 4)); go(); print("         before the restart:", W("st"), W("wt"), low()); [tpp(p, *OUT) for p in BOTH]; [R(f"gamemode spectator {p}") for p in BOTH]; R("save-all flush"); tv.restart(); [tc.act(p, "!sneak_off") for p in BOTH]; chk("a restart in the middle of the tide: the fight is forgotten", W("st") == 0, W("st")); stage(); safe(*BOTH); gills(*BOTH); [tpp(p, *CHN[:1], 60.4, CHN[2]) for p in BOTH]; time.sleep(5)
    chk("   she sleeps, once, whole", wready() and tc.hp(W1) == 640, (count(W1[:-9] + "]"), tc.hp(W1))); chk("   dry", wait(dry, 5), (low(), shut(), logged())); wfresh()

def t_guards():
    print("[guards] the two hook men with her"); tstage(); m = f"{MEN[:-1]},limit=1]"; chk("two, 30 of health, the hook 10 (T-055)", count(MEN) == 2 and tc.hp(m) == 30 and abs(num(R(f"attribute {m} minecraft:attack_damage get")) - 10) < 0.02, (count(MEN), tc.hp(m))); chk("not counted in the band", count("@e[tag=le.eb_m,tag=le.tr_wman]") == 0); a = sc("#st"); R(f"damage {m} 4 minecraft:player_attack by Cam"); chk("a hit on one of them wakes the cave, not the band", wait(lambda: W("st") == 1, 2) and sc("#st") == a); [tpp(p, -1222.5 + i, 63, -145) for i, p in enumerate(BOTH)]; time.sleep(8); chk("they stay in the cave", all(-1240 <= v[0] <= -1207 for v in [pos(m)] if v), pos(m)); R(f"damage {m} 100 minecraft:player_attack by Cam"); time.sleep(1.5); chk("killed: one left, she fights on", count(MEN) == 1 and W("st") == 1); wfresh()

def t_wsolo():
    """T-055 (HQ 28.12): one player alive in the cave at the wake: one hook man, not two; taken once, like the health"""
    print("[wsolo]"); tstage(); out = lambda p: tpp(p, -1262, 64, -150); fly("Cam2"); out("Cam2"); time.sleep(1); r = wwake("Cam"); time.sleep(0.5); chk("one wakes her: 100 + 40 + 500, one hook man, he is awake", r and tc.hp(W1) == 640 and W("half") == 570 and W("n") == 1 and count(MEN) == 1 and count(MEN[:-1] + ",nbt=!{NoAI:1b}]") == 1, (tc.hp(W1), W("n"), count(MEN)))
    p = pos(f"{MEN[:-1]},limit=1]"); cave("Cam2"); time.sleep(3); chk("the other one comes later: nothing changes", count(MEN) == 1 and W("n") == 1 and W("max") == 640, (count(MEN), W("n"), W("max")))
    [out(q) for q in BOTH]; fly(*BOTH); chk("nobody 10 s: asleep, both hook men back on their places", wait(lambda: W("st") == 0, 16, 0.2) and wready(), count(MEN)); safe(*BOTH); gills(*BOTH)
    chk("two wake her: 680, two hook men", wwake(*BOTH) and tc.hp(W1) == 680 and count(MEN) == 2, (tc.hp(W1), count(MEN))); [R(f"scoreboard players set {q} le.ash 0") for q in BOTH]; R("kill Cam2"); time.sleep(2.5); chk("one of them dies in the fight: still two", W("st") == 1 and count(MEN) == 2 and W("n") == 2, (W("st"), count(MEN)))
    wait(lambda: (tc.hp("Cam2") or 0) > 0, 6); tstage(); fly("Cam2"); out("Cam2"); time.sleep(1); m = f"{MEN[:-1]},limit=1]"; q = pos(m); R(f"damage {m} 3 minecraft:player_attack by Cam"); time.sleep(1); chk("a hook man struck by one: who was struck stays", count(MEN) == 1 and (tc.hp(m) or 30) < 30, (count(MEN), tc.hp(m), q))
    R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]"); wfresh(); safe(*BOTH)
def wdeath(two=True):
    [R(f"clear {p}") for p in BOTH]; wwake(*(BOTH if two else ("Cam",))); time.sleep(0.8); R(f"damage {W1} 3 minecraft:player_attack by Cam2") if two else None; time.sleep(0.6); whit(400); return wait(wdead, 6)
def t_wdeath():
    print("[wdeath] the end of the Widow"); band(1); tstage(); chk("she dies", wdeath()); time.sleep(1.5); chk("two trophies of Р2 for each of the two", [have(p, TRO) for p in BOTH] == [2, 2], [have(p, TRO) for p in BOTH]); t = R("data get entity Cam Inventory"); chk("   of the Ring Mountains", 'le_trophy: "r2"' in t, t[:200]); chk("the lock is off", blk(D["lock"], "minecraft:air")); chk("no bow left behind", count("@e[type=minecraft:item,nbt={Item:{id:\"minecraft:bow\"}}]") == 0); chk("the band is not gone yet: its next rout is the last", sc("#done") == 0); tpp("Cam", *cen(1)); time.sleep(2); killed(); chk("the rout after her death: the last", wait(lambda: sc("#done") == 1, 4), sc("#done")); fl(1, False); R("function last_ember:ebb/reset"); tstage()

# ---------------------------------------------------------------- the ship (owner c)
CP = "@e[type=minecraft:drowned,tag=le.tr_cap,limit=1]"; CREW = "@e[type=minecraft:drowned,tag=le.tr_cman]"; C = lambda k: sc("#c." + k, "le.tr"); cw = lambda f: R("function last_ember:treasury/gen/carrack/" + f); PK = K.get("pockets"); DR = K.get("door"); HOLD = (-1326.5, 44.5, -258.5); OFF = (-1300.5, 58, -240.5)     # OFF: in the sea beside her
def door(o): return all(blk((DR[0], DR[1] + i, DR[2]), "minecraft:iron_door[half=%s,open=%s]" % (h, "true" if o else "false")) for i, h in enumerate(("lower", "upper")))
def cready(n=4): return wait(lambda: C("st") == 0 and count(CP[:-9] + "]") == 1 and count(CREW) == n and passed(f"execute as {CP} if data entity @s {{NoAI:1b}}"), 12)
def cfresh(): R("difficulty easy"); cw("reset"); time.sleep(1.2); return cready()
def chit(d): R(f"damage {CP} {d} minecraft:player_attack by Cam"); time.sleep(0.6)
def lobby(p, d=0.0): b = K["lobby"]; tpp(p, b[0] + 1.5 + d, b[1], K["captain"][2], 90)
def cwake(*who): [tpp(p, -1334.5 + i, 45, -259.5, 90) for i, p in enumerate(who)]; return wait(lambda: C("st") == 1, 4, 0.1)
def cstage(): stage(); safe(*BOTH); gills(*BOTH); tpp("Cam", *OFF); tpp("Cam2", *OFF); time.sleep(4); return cfresh()
def dry_cells():
    import carrack_plan as CPL
    m = CPL.model(); o = {}
    for c, (s_, a, h, w) in m.items():
        if w == "dry": o.setdefault("cabin" if s_ < CPL.BULK else "lobby" if s_ <= CPL.LOBBY[1] else "breach" if s_ <= 24 else "bow", []).append(c)
    return o
def rooms():
    """the rooms of the ship with water in them (none)"""
    return [k for k, cs_ in dry_cells().items() if any(passed("execute if block %d %d %d minecraft:water" % c) for c in cs_)]
_S = None
def sea():
    """the cells a swimmer may be in, over the saved world: water, and the air of the rooms"""
    global _S
    if _S is None:
        from worldblocks import World
        b = (-1356, -274, -1304, -244); w = World(*b, 36, 64); nm = lambda s: (s or "minecraft:air").split("[")[0][10:]; _S = {}
        for x in range(b[0], b[2] + 1):
            for z in range(b[1], b[3] + 1):
                for y in range(36, 65):
                    n = nm(w.get(x, y, z))
                    if n in ("water", "kelp", "kelp_plant", "seagrass", "tall_seagrass"): _S[(x, y, z)] = 1
    return _S
def route(a, b):
    """the shortest way of a swimmer between two cells of water, 26 neighbours, no corner cut, pulled straight for a body 0,7 wide: the points of his eyes, its length"""
    import heapq
    G = sea(); s, e = tuple(a), tuple(b); V = {s: 0.0}; pr = {s: None}; h = [(0.0, s)]; D26 = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)]
    while h:
        d, c = heapq.heappop(h)
        if c == e: break
        if d > V[c]: continue
        for q in D26:
            n = (c[0] + q[0], c[1] + q[1], c[2] + q[2])
            if any((c[0] + i, c[1] + j, c[2] + k) not in G for i in {0, q[0]} for j in {0, q[1]} for k in {0, q[2]}): continue
            wall = sum((n[0] + i, n[1], n[2] + k) not in G for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))) * 0.35; t = d + math.sqrt(sum(map(abs, q))) + wall
            if t < V.get(n, 1e9) - 1e-9: V[n] = t; pr[n] = c; heapq.heappush(h, (t, n))
    p = [e]
    while pr[p[-1]]: p.append(pr[p[-1]])
    p = p[::-1]; X = lambda c: (c[0] + 0.5, c[1] + 0.5, c[2] + 0.5)
    def free(u, v):
        n = int(math.dist(u, v) * 5) + 1
        return all((math.floor(u[0] + (v[0] - u[0]) * i / n + ex), math.floor(u[1] + (v[1] - u[1]) * i / n + ey), math.floor(u[2] + (v[2] - u[2]) * i / n + ez)) in G for i in range(n + 1) for ex in (-0.42, 0.42) for ey in (-0.38, 0.38) for ez in (-0.42, 0.42))
    o = [X(p[0])]; i = 0
    while i < len(p) - 1: j = max(k for k in range(i + 1, len(p)) if k == i + 1 or free(X(p[i]), X(p[k]))); o.append(X(p[j])); i = j
    return [(x, y + 0.1, z) for x, y, z in o], sum(math.dist(u, v) for u, v in zip(o, o[1:]))
TAP = "!fwd_on\n!fwd_off\n!fwd_on"
def course(p, W, surf, t=26.0):
    """swims through the points of the eyes W by the real keys (the sprint of the double tap), then up until the eyes are over `surf`"""
    i = 0; t0 = time.time(); look(p, *W[0]); tc.act(p, TAP); k = time.time(); far = 0
    while time.time() - t0 < t:
        q = pos(p); last = i == len(W) - 1; d = math.dist((q[0], q[1] + 0.4, q[2]), W[i])
        if last and (q[1] + 0.4 > surf or d < 0.7): break
        if not last and d < 0.95: i += 1; continue
        R(f"execute as {p} at @s anchored eyes run rotate @s facing {W[i][0]} {W[i][1]} {W[i][2]}"); time.sleep(0.04)
        if time.time() - k > 1.2 and not passed(f"execute as {p} {th.SPR}"): tc.act(p, "!fwd_off\n" + TAP); k = time.time()
    tc.act(p, "!fwd_off"); tc.act(p, "!jump_on"); r = wait(lambda: pos(p)[1] + 0.4 > surf - 0.1 or air(p) > 0 and pos(p)[1] + 1.6 > surf, 3, 0.05); return i == len(W) - 1 and r
def leg(nm, a, b, surf, need=4.0, n=3):
    """from under the air over the cell a (lungs full) to the air over the cell b; the best of n"""
    W, ln = route(a, b); v = None
    for _ in range(n):
        lobby("Cam"); time.sleep(0.5); R("effect clear Cam minecraft:water_breathing"); wait(lambda: air("Cam") >= 300, 14, 0.2); tpp("Cam", W[0][0], W[0][1] - 0.6, W[0][2]); time.sleep(0.25); t0 = time.time(); r = course("Cam", W[1:], surf); s = time.time() - t0; m = air("Cam"); time.sleep(0.9); b2 = air("Cam"); tc.act("Cam", "!jump_off"); w = (r and (b2 > m or b2 >= 290), round(s, 1), round(m / 20, 1)); print("       ", nm, "%.1f blocks," % ln, w, [round(q, 1) for q in pos("Cam")], flush=True)
        if w[0] and (v is None or w[2] > v[2]): v = w
        if v and v[2] >= need: break
    chk(f"{nm}: {need} s of air to spare", bool(v) and v[2] >= need, v)
def under(b):
    """a cell of water right under the middle of a room with air"""
    G = sea(); y = b[1] - 1; c = [(x, y, z) for x in range(b[0], b[3] + 1) for z in range(b[2], b[5] + 1) if (x, y, z) in G and (x, y - 1, z) in G]; m = ((b[0] + b[3]) / 2, (b[2] + b[5]) / 2); return min(c, key=lambda q: math.dist((q[0], q[2]), m))

def t_ship():
    print("[ship]"); R("save-all flush"); r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/carrack_check.py")], capture_output=True, text=True); chk("carrack_check over the saved world", r.returncode == 0, r.stdout[-700:] + r.stderr[-300:]); chk("the captain and four of the crew, asleep", cstage(), (C("st"), count(CP[:-9] + "]"), count(CREW)))
    chk("he stands at the door", math.dist(pos(CP), K["captain"][:3]) < 0.3, pos(CP)); chk("asleep: no name", not passed(f"execute as {CP} if data entity @s {{CustomNameVisible:1b}}")); chk("the door is shut", door(False)); chk("dry: both pockets, the lobby, the cabin", not rooms(), rooms()); tpp("Cam", *HOLD); time.sleep(3)
    for k, q in (("the letter", "@e[type=minecraft:interaction,tag=le.cknote]"), ("the skull", "@e[type=minecraft:item_display,tag=le.ck_skull1]")): chk("once: " + k, count(q) == 1, count(q))
    T = ("item_display", "block_display", "text_display", "armor_stand", "item_frame"); w = max((sum(count(f"@e[type=minecraft:{t},x={cx * 16},y=35,z={cz * 16},dx=15,dy=30,dz=15]") for t in T), cx, cz) for cx in range(-85, -81) for cz in range(-18, -14)); chk("displays: at most 30 in a chunk", w[0] <= 30, w); v = K["mid"]; h = tc.hp(CP); chk("the captain sleeps on: whole", h == 620, h)

def t_air():
    print("[air] by the real keys, no potion, peaceful (the door open, nobody aboard)"); load("test_isle").sprinter(); cstage(); R("save-all flush"); R("difficulty peaceful"); time.sleep(2); tpp("Cam2", *OFF); br, bw = under(PK["breach"]), under(PK["bow"]); y = K["lobby"][1] - 1; G = sea(); lb = min(((x, y, z) for x in range(K["lobby"][0], K["lobby"][3] + 1) for z in range(K["lobby"][2], K["lobby"][5] + 1) if (x, y, z) in G and (x, y - 1, z) in G), key=lambda q: abs(q[2] + 259)); top = (-1324, 61, -249); S1, S2 = 47, 45
    print("        cells:", br, bw, lb); leg("the surface -> the breach -> its room", top, br, S1); leg("the room at the breach -> the bow", br, bw, S1); leg("the bow -> the door of the cabin", bw, lb, S2); leg("the door -> the bow", lb, bw, S1); leg("the bow -> the room at the breach", bw, br, S1); leg("the room at the breach -> the surface", br, top, 62.9); leg("the room at the breach -> the door", br, lb, S2); leg("the door -> the room at the breach", lb, br, S1)
    lobby("Cam"); time.sleep(1); chk("he climbs out at the door and stands dry", pos("Cam")[1] >= 44.9 and air("Cam") > 0, pos("Cam")); lb_ = (lb[0] + 0.5, 43.6, lb[2] + 0.5); tpp("Cam", *lb_, 90); tc.act("Cam", "!jump_on"); time.sleep(0.8); tc.act("Cam", "!fwd_on"); r = wait(lambda: pos("Cam")[0] < K["lobby"][0] + 2 and pos("Cam")[1] >= 44.95, 6, 0.1); tc.act("Cam", "!fwd_off"); tc.act("Cam", "!jump_off"); chk("out of the pool onto the ledge by the keys", r, pos("Cam"))
    tpp("Cam", K["lobby"][0] + 0.6, 45, DR[2] + 0.5, 90); time.sleep(0.5); tc.act("Cam", "!fwd_on"); r = wait(lambda: pos("Cam")[0] < DR[0] - 0.6, 5, 0.1); tc.act("Cam", "!fwd_off"); chk("through the open door on foot", r, pos("Cam")); [gills(p) for p in BOTH]; tpp("Cam", PK["breach"][0] + 1.5, 47, PK["breach"][2] + 1.5); time.sleep(62); chk("60 s with players about: all the rooms are dry", not rooms(), rooms()); cfresh()

def t_captain():
    print("[captain]"); cstage(); tpp("Cam", PK["breach"][0] + 1.5, 47, PK["breach"][2] + 1.5); time.sleep(3); chk("breathing in the room at the breach: he sleeps", C("st") == 0); tpp("Cam", -1318.5, 44, -258.5); time.sleep(2); chk("in the hold, more than 10 away: he sleeps", C("st") == 0); chk("two in the hold within 10: he wakes", cwake(*BOTH)); h = tc.hp(CP); chk("health 120 x 2 + 500", abs(h - 740) < 1, h); chk("four of the crew, awake, his name", count(CREW) == 4 and not passed(f"execute as {CP} if data entity @s {{NoAI:1b}}") and passed(f"execute as {CP} if data entity @s {{CustomNameVisible:1b}}"))
    m = R(f"attribute {CP} minecraft:attack_damage get"); chk("his blow: 7", abs(num(m) - 7) < 0.02, m); [R(f"kill {CREW[:-1]},limit=1]") for _ in range(4)]
    for nm, tm in (("day", 6000), ("night", 18000)):
        cfresh(); R(f"time set {tm}"); cwake("Cam"); R(f"execute as {CREW} run function last_ember:treasury/vanish"); tpp("Cam2", *OUT); R("gamemode spectator Cam2"); ys = []; pool = (-1339, 43, -260); bowl = tuple(math.floor(v) for v in K["sink"]["bow"]); R("kill @e[type=minecraft:trident]")
        q = (-1334.5, 43.5, -259.5); r = wait(lambda: (R("tp Cam %s %s %s" % q), count("@e[type=minecraft:trident]") > 0)[-1], 45, 0.2); chk(f"{nm}: a player in the water in his sight: he throws the trident", r, pos(CP)); R(f"item replace entity {CP} weapon.mainhand with minecraft:air")      # with bare hands he has to come all the way
        for w, a, b in (("the breach", pool, (-1324, 44, -258)), ("the bow, under its room", (-1324, 44, -258), bowl), ("the door again", bowl, pool)):
            mk = lambda a: (lambda W_: ([[u[k] + (v[k] - u[k]) * t / 4 for k in range(3)] for u, v in zip(W_[0], W_[0][1:]) for t in range(4)] + [list(W_[0][-1])], W_[1]))(route(a, b)); line, ln = mk(a); t0 = time.time(); best_i = lost = 0; r = False      # the player leads him along the way of a swimmer, as far before him as he can be seen, 4 blocks at most; lost from sight he comes back to him
            while time.time() - t0 < 110:
                p = pos(CP)
                if not p: break
                ys.append(p[1]); c = [p[0], p[1] + 1.2, p[2]]; lost = 0 if passed(f"execute as {CP} on target if entity @s[name=Cam]") else lost + 1
                if lost > 5: line, _ = mk(min(sea(), key=lambda q: math.dist((q[0] + 0.5, q[1] + 0.5, q[2] + 0.5), c))); best_i = lost = 0
                best_i = max(best_i, min(range(best_i, len(line)), key=lambda i: math.dist(line[i], c))); i = best_i; d = 0
                eye = (p[0], p[1] + 2.2, p[2]); see = lambda v: all((math.floor(eye[0] + (v[0] - eye[0]) * k / 40), math.floor(eye[1] + (v[1] - eye[1]) * k / 40), math.floor(eye[2] + (v[2] - eye[2]) * k / 40)) in sea() for k in range(2, 41)); far = i
                while i < len(line) - 1 and d < 4.5:
                    d += math.dist(line[i], line[i + 1]); i += 1
                    if see(line[i]) or i <= best_i + 1: far = i
                i = far
                g = line[i]; R("tp Cam %.2f %.2f %.2f" % (g[0], g[1] - 0.6, g[2]))
                if math.dist(c, line[-1]) < 3.6: r = True; break
                time.sleep(0.25)
            chk(f"{nm}: led by a swimmer he comes to {w}", r, (pos(CP), "at %d of %d" % (best_i, len(line)))); print("         %.0f blocks in %.1f s" % (ln, time.time() - t0))
        chk(f"{nm}: whole (no wall in him), never out of the ship", tc.hp(CP) >= C("max") - 1 and max(ys) < 53 and C("st") == 1, (tc.hp(CP), C("max"), max(ys)))
        tpp("Cam", PK["breach"][0] + 1.5, 47, PK["breach"][2] + 1.5); y0 = []; [(time.sleep(1), y0.append(pos(CP)[1])) for _ in range(8)]; chk(f"{nm}: the player in the room with air: the fight goes on, he stays in the hull", C("st") == 1 and max(y0) < 53, (C("st"), max(y0)))
    R("time set 6000"); R(f"tp {CP} -1300 58 -240"); chk("out of the hull: back within a second", wait(lambda: pos(CP)[0] < -1311, 1.5, 0.1), pos(CP)); cstage()

def t_swim():
    print("[swim] the captain's speed: more in the water only"); import carrack_dp as CD
    cstage(); v = lambda e: num(R(f"attribute {e} minecraft:movement_speed get")) or -1; fast = 0.23 * (1 + CD.SWIM); near = lambda e, q: abs(v(e) - q) < 0.002; one = CREW[:-1] + ",limit=1]"
    chk("asleep: as every drowned", near(CP, 0.23), v(CP)); cwake("Cam"); R(f"tp {CP} %s %s %s" % HOLD); chk(f"awake in the water: {fast:.3f}", wait(lambda: near(CP, fast), 2, 0.1), v(CP)); chk("the crew as they were", near(one, 0.23), v(one))
    c = K["cabin"]; R(f"tp {CP} {c[0] + 3.5} {c[1]} {DR[2] + 0.5}"); chk("in the cabin, on the dry floor: 0.23 within half a second", wait(lambda: near(CP, 0.23), 0.6, 0.05), v(CP)); w = [(time.sleep(0.2), v(CP))[1] for _ in range(10)]; chk("   and it stays so", max(w) < 0.232 or not blk([math.floor(q) for q in pos(CP)], "minecraft:air"), w)
    R(f"tp {CP} %s %s %s" % HOLD); chk(f"in the water again: {fast:.3f}", wait(lambda: near(CP, fast), 1, 0.05), v(CP)); R(f"tp {CP} {c[0] + 3.5} {c[1]} {DR[2] + 0.5}"); time.sleep(0.6); R(f"tp {CP} %s %s %s" % HOLD); time.sleep(0.6); chk("   in and out once more: once, not twice", near(CP, fast), v(CP))
    tpp("Cam", *OFF); chk("the fight is over: he sleeps, as every drowned", wait(lambda: C("st") == 0, 22) and wait(lambda: near(CP, 0.23), 4), (C("st"), v(CP))); cstage()

def t_half():
    print("[half]"); cstage(); cwake(*BOTH); n = count(CREW); chit(100); chk("above the half: nobody more", C("called") == 0 and count(CREW) == n); chit(25); chk("the half: the bell, two more", wait(lambda: C("called") == 1 and count(CREW) == n + 2, 3), (C("called"), count(CREW))); c0 = C("calls"); chit(30); time.sleep(1); chk("once a fight", C("calls") == c0 and count(CREW) == n + 2); cstage()

def cdeath(*who): [R(f"clear {p}") for p in BOTH]; cwake(*who); [(R(f"damage {CP} 3 minecraft:player_attack by {p}"), time.sleep(0.6)) for p in who]; chit(500); return wait(lambda: C("st") == 2, 7)
def t_door():
    print("[door] of the cabin"); cstage(); R("gamemode adventure Cam"); at = lambda: (tpp("Cam", K["lobby"][0] + 0.9, 45, DR[2] + 0.5, 90), time.sleep(0.6)); R("execute as Cam run function last_ember:char/set {race:1,class:3,tier:6}"); cwake("Cam2"); tpp("Cam2", PK["breach"][0] + 1.5, 47, PK["breach"][2] + 1.5); R(f"execute as {CP} run data merge entity @s {{NoAI:1b}}"); R(f"tp {CP} -1334 45 -260"); at(); look("Cam", DR[0] + 0.9, 46, DR[2] + 0.5); [(tc.act("Cam", "!use"), time.sleep(0.5)) for _ in range(3)]; chk("by hand: no", door(False) and pos("Cam")[0] > DR[0] + 1); time.sleep(0.5); chk("the flags of her zone", all(passed(f"execute if entity @a[name=Cam,tag=le.zf.{f}]") for f in ("no_blink", "no_chorus")))
    R("scoreboard players set Cam le.cd1 0"); R("execute as Cam run function last_ember:seer/give {staff:blink}"); time.sleep(0.4); look("Cam", DR[0] - 3, 46.4, DR[2] + 0.5); tc.act("Cam", "!use_on"); time.sleep(0.6); tc.act("Cam", "!use_off"); time.sleep(1); chk("by the staff: no", pos("Cam")[0] > DR[0] + 1, pos("Cam")); R("clear Cam"); w = 0
    for _ in range(3): at(); R("item replace entity Cam weapon.mainhand with minecraft:chorus_fruit 4"); time.sleep(0.3); look("Cam", K["lobby"][3], 47, DR[2]); tc.act("Cam", "!use_on"); time.sleep(2.2); tc.act("Cam", "!use_off"); time.sleep(0.8); w += pos("Cam")[0] < DR[0] + 1
    chk("by chorus: no", w == 0, (w, pos("Cam"))); R("setblock %d %d %d minecraft:iron_door[facing=west,half=lower,hinge=left,open=true]" % tuple(DR)); R("setblock %d %d %d minecraft:iron_door[facing=west,half=upper,hinge=left,open=true]" % (DR[0], DR[1] + 1, DR[2])); chk("opened by a trick: shut again within a second", wait(lambda: door(False), 2.5, 0.1)); cfresh()
    chk("he is dead", cdeath(*BOTH), C("st")); time.sleep(1.5); chk("the door is open", door(True)); chk("two trophies of Р2 for each", [have(p, TRO) for p in BOTH] == [2, 2], [have(p, TRO) for p in BOTH]); chk("no trident left", count("@e[type=minecraft:item,nbt={Item:{id:\"minecraft:trident\"}}]") == 0 and have("Cam", "minecraft:trident") == 0); chk("the crew is gone when the ship is empty", ([tpp(p, *OFF) for p in BOTH], wait(lambda: count(CREW) == 0, 5))[-1], count(CREW)); at(); r = (tc.act("Cam", "!fwd_on"), wait(lambda: pos("Cam")[0] < DR[0] - 0.5, 5, 0.1), tc.act("Cam", "!fwd_off"))[1]; chk("into the cabin on foot", r, pos("Cam")); chk("dry inside", not rooms(), rooms())
    c = K["chest"]; tpp("Cam", c[0] + 1.6, 45, c[2] + 0.5, 90); time.sleep(0.6); look("Cam", c[0] + 0.6, c[1] + 0.5, c[2] + 0.5); time.sleep(0.4); tc.act("Cam", "!use"); time.sleep(1); tc.act("Cam", "!sneak_off"); t = R("data get block %d %d %d Items" % tuple(c)); chk("the chest opens", "id:" in t, t[:200]); print("        ", re.findall(r'id: "([^"]+)"', t)); R('function last_ember:vault/refill {id:"r2_carrack"}')

def t_letter():
    print("[letter] and the trail out"); stage(); safe(*BOTH); gills(*BOTH); q = K["note"]; tpp("Cam", q[0] + 0.2, 45, q[2] - 1.6); time.sleep(1.5); q = pos("@e[type=minecraft:interaction,tag=le.cknote,limit=1]"); R("scoreboard players set Cam le.ebwin 0"); look("Cam", q[0], q[1] + 0.1, q[2]); time.sleep(0.5); r = th.clicked("Cam", "le.cknote", 3); tc.act("Cam", "!sneak_off"); chk("the letter opens", r and wait(lambda: sc("Cam", "le.ebwin") == 27, 3), (r, sc("Cam", "le.ebwin")))

def ashes(b): return count("@e[type=minecraft:interaction,tag=le.ashclick,x=%d,y=%d,z=%d,dx=%d,dy=%d,dz=%d]" % (b[0], b[1], b[2], b[3] - b[0], b[4] - b[1], b[5] - b[2]))
def sweep(): R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]")
def pick(p, b):
    """swims/stands near his own ash in the room b and clicks it: the cobblestone he had"""
    i = tc.score(p, "le.ash"); e = f"@e[type=minecraft:interaction,tag=le.ashclick,scores={{le.tid={i}}},limit=1]"; v = pos(e)
    if not v: return -1
    G = [(x + 0.5, z + 0.5) for x in range(b[0] - 1, b[3] + 2) for z in range(b[2] - 1, b[5] + 2) if passed("execute if block %d %d %d minecraft:air" % (x, b[1], z)) and 0.9 < math.dist((x + 0.5, z + 0.5), (v[0], v[2])) < 2.9]
    o = [[float(t) for t in re.findall(r"(-?[\d.]+)d", l)] for l in R("execute as @e[type=minecraft:interaction,tag=le.ashclick] run data get entity @s Pos").split("Interaction") if "d" in l]; G.sort(key=lambda u: -min([9] + [math.dist(u, (a[0], a[2])) for a in o if len(a) == 3 and math.dist(a, v) > 0.3]))
    for u in G[:3]:
        tpp(p, u[0], b[1] - 0.3, u[1]); tc.act(p, "!jump_on"); time.sleep(0.9); look(p, v[0], v[1] + 0.2, v[2]); time.sleep(0.2); tc.act(p, "!use"); time.sleep(0.6); tc.act(p, "!jump_off"); n = have(p, "minecraft:cobblestone")
        if n: return n
    return 0
def t_trail():
    print("[trail] of the dead aboard"); cstage(); R("difficulty peaceful"); time.sleep(2); sweep(); B, W_ = PK["breach"], PK["bow"]; ca = [K["cabin"][0], 44, K["cabin"][2], K["cabin"][3], 48, K["cabin"][5]]; lo = [K["lobby"][0], 44, K["lobby"][2], K["lobby"][3], 48, K["lobby"][5]]; ex = lambda b: [b[0], b[1] - 1, b[2], b[3], b[4], b[5]]
    for nm, q, b in (("in the hold amidships", HOLD, ex(B)), ("in the lower tier", (-1328.5, 40, -258.5), ex(B)), ("in the bow", (-1314.5, 43.5, -258.5), ex(W_)), ("in the pool at the door", (-1339.5, 42.5, -259.5), lo), ("in the room at the breach", (B[0] + 1.5, 47, B[2] + 1.5), ex(B)), ("right over the water of that room", (B[0] + 1.5, 47, B[2] + 1.5), ex(B)), ("in the cabin", (K["cabin"][0] + 3.5, 45, -258.5), ca)):
        stage(("Cam",)); gills("Cam"); R("difficulty peaceful"); R("item replace entity Cam container.9 with minecraft:cobblestone 20"); n = ashes(b); tpp("Cam2", *OFF); R("scoreboard players set Cam le.ash 0"); R("effect clear Cam"); tpp("Cam", *q); time.sleep(0 if "right over" in nm else 0.7); R("kill Cam"); time.sleep(3); r = wait(lambda: ashes(b) == n + 1, 4); chk(f"dead {nm}: the ash is there", r, (ashes(b), n)); gills("Cam"); safe("Cam"); chk("   and he takes it back", pick("Cam", [b[0], b[1] + 1, *b[2:]]) == 20, (sc("Cam", "le.ash"), pos("Cam")))
    stage(); gills(*BOTH); R("difficulty peaceful"); sweep(); [R(f"item replace entity {p} container.9 with minecraft:cobblestone 20") for p in BOTH]; [tpp(p, *HOLD) for p in BOTH]; time.sleep(0.8); [R(f"scoreboard players set {p} le.ash 0") for p in BOTH]; every(lambda p: R(f"kill {p}")); time.sleep(3); gills(*BOTH); safe(*BOTH); [tpp(p, *HOLD) for p in BOTH]; chk("two at once in the hold: two, not one over the other", wait(lambda: ashes(ex(B)) == 2, 5), ashes(ex(B))); g = {p: pick(p, B) for p in BOTH}; chk("   both are taken", all(v == 20 for v in g.values()), g); sweep(); [R(f"clear {p}") for p in BOTH]; cstage()

def t_glint():
    print("[glint]"); f = open(os.path.join(ROOT, "datapack/data/last_ember/function/carrack/gen/glint.mcfunction")).read().split("\n"); P_ = [l for l in f if " run particle " in l]; stage(); safe("Cam"); R("gamemode spectator Cam2"); tpp("Cam2", *OUT); n = lambda: [int(tc.num(R(l.replace("execute ", "execute store result score #tq le.eb ", 1)) and str(sc("#tq")), r"(\d+)")) for l in P_]
    fly("Cam"); tpp("Cam", -1200.5, 74, -300.5); time.sleep(1.5); a = n(); tpp("Cam", -1300.5, 64, -271); time.sleep(1); b = n(); tpp("Cam", -1100.5, 74, -271); time.sleep(1); c = n(); print("        seen by, at camp 1 / 28 away / 228 away:", a, b, c); chk("sent to who is 48..180 away, not to who is near or far", len(P_) == 2 and all(a) and not any(b) and not any(c), (a, b, c)); tpp("Cam", -1200.5, 74, -300.5)
    for nm, t, w in (("night", 16000, True), ("day", 6000, False), ("dusk, 12400", 12400, False), ("12600", 12600, True), ("22900", 22900, True), ("23100", 23100, False)):
        R(f"time set {t}"); time.sleep(2.2); v = passed("execute if score #tm le.eb matches 12500..23000"); a, t0 = sc("#gl") or 0, gt_(); time.sleep(6); b, t1 = sc("#gl") or 0, gt_(); s = (t1 - t0) / 20; chk(f"{nm}: {'once a second' if w else 'never'}", v == w and (abs(b - a - s) <= 1.5 if w else a == b), (v, sc("#tm"), b - a, round(s, 1)))
    R("time set 6000")

# ---------------------------------------------------------------- both owners
def t_leash2():
    print("[leash2]"); cstage(); cwake(*BOTH); chit(30); [tpp(p, *OFF) for p in BOTH]; t0 = time.time(); r = wait(lambda: C("st") == 0, 20, 0.2); d = time.time() - t0; chk("the ship empty for 14 s: asleep, whole, four of the crew", r and 11.5 < d < 17.5 and cready() and tc.hp(CP) == 620, (round(d, 1), tc.hp(CP), count(CREW))); tpp("Cam", PK["breach"][0] + 1.5, 47, PK["breach"][2] + 1.5); R(f"damage {CREW[:-1]},limit=1] 2 minecraft:player_attack by Cam"); chk("a hit on one of the crew wakes them", wait(lambda: C("st") == 1, 2)); time.sleep(17); chk("in the room at the breach one is in the fight: no reset in 17 s", C("st") == 1); tpp("Cam", -1000.5, 90, 300.5); tpp("Cam2", -1000.5, 90, 300.5); chk("everybody far, the ship unloaded: forgotten", wait(lambda: C("st") == 0, 24, 0.5)); [tpp(p, *OFF) for p in BOTH]; time.sleep(4); chk("   back: one captain, asleep, whole", cready() and tc.hp(CP) == 620, (count(CP[:-9] + "]"), tc.hp(CP), count(CREW)))
    tstage(); wwake("Cam"); m = f"{MEN[:-1]},limit=1]"; R(f"tp {m} -1250 64 -150"); chk("a hook man out of the cave: back", wait(lambda: all(v[0] > -1241 for v in [pos(m)] if v), 2.5, 0.1), pos(m)); wfresh()

def t_absent():
    print("[absent] a player away at the death"); cstage(); [R(f"clear {p}") for p in BOTH]; cwake(*BOTH); [(R(f"damage {CP} 3 minecraft:player_attack by {p}"), time.sleep(0.6)) for p in BOTH]; tpp("Cam2", *OUT); R("gamemode spectator Cam2"); chit(500); chk("dead", wait(lambda: C("st") == 2, 7)); time.sleep(1.5); a = [have(p, TRO) for p in BOTH]; print("         right after:", a); R("gamemode survival Cam2"); tpp("Cam2", *OFF); chk("two for each, also for who comes back", wait(lambda: [have(p, TRO) for p in BOTH] == [2, 2], 6), [have(p, TRO) for p in BOTH]); time.sleep(3); chk("   once", [have(p, TRO) for p in BOTH] == [2, 2]); cstage()
    tstage(); [R(f"clear {p}") for p in BOTH]; wwake(*BOTH); [(R(f"damage {W1} 3 minecraft:player_attack by {p}"), time.sleep(0.6)) for p in BOTH]; R("scoreboard players set Cam2 le.ash 0"); R("effect clear Cam2"); R("kill Cam2"); time.sleep(2.5); whit(400); chk("the Widow: dead", wait(wdead, 7)); time.sleep(2); chk("   two for each, one of them dead at that time", wait(lambda: [have(p, TRO) for p in BOTH] == [2, 2], 6), [have(p, TRO) for p in BOTH]); sweep(); wfresh()

def t_peace2():
    print("[peace] of the captain"); cstage(); [R(f"clear {p}") for p in BOTH]; cwake("Cam"); R("difficulty peaceful"); chk("peaceful in the fight: dead, the door open", wait(lambda: C("st") == 2 and door(True), 5), (C("st"), door(True))); time.sleep(2); chk("no trophies", [have(p, TRO) for p in BOTH] == [0, 0]); R("difficulty easy"); time.sleep(3); chk("easy again: he stays dead", C("st") == 2 and count(CP[:-9] + "]") == 0 and door(True)); tpp("Cam", *OFF); chk("a reset brings him back", cfresh() and door(False))

def t_vaults():
    print("[vaults]"); v = lambda i: (sc("#m.%s" % i, "le.vt"), sc("#o.%s" % i, "le.vt")); stage(); cave("Cam", -1212, 67, -150); time.sleep(3); chk("the chest of the gallery stands with its table", blk(D["chest"], "minecraft:chest") and ("vault/r2_tide" in R("data get block %d %d %d LootTable" % tuple(D["chest"])) or v("r2_tide")[1]), v("r2_tide")); tpp("Cam", K["cabin"][0] + 3.5, 45, -258.5); time.sleep(3); chk("the chest of the cabin too", blk(K["chest"], "minecraft:chest") and ("vault/r2_carrack" in R("data get block %d %d %d LootTable" % tuple(K["chest"])) or v("r2_carrack")[1]), v("r2_carrack")); m = []
    for _ in range(6): R("function last_ember:vault/relayout"); time.sleep(0.5); m.append((v("r2_tide")[0], v("r2_carrack")[0]))
    chk("a main thing in each, six layouts", all(a and b for a, b in m), m); print("        ", m)

def t_zones():
    print("[zones] of the cave and the ship"); stage(); safe(*BOTH); gills(*BOTH); gm = lambda g: passed(f"execute if entity @a[name=Cam,gamemode={g}]")
    for nm, q, g in (("the cave, the landing", (-1230.5, 63, -156), "adventure"), ("the cliff over the cave", (-1190.5, 90, -190.5), "survival"), ("the hold", HOLD, "adventure"), ("the stub of the mast", (-1326.5, 57, -270.5), "adventure"), ("the sea 20 beside the ship", (-1330.5, 55, -225.5), "survival")): R("effect give Cam minecraft:slow_falling 10 0 true"); tpp("Cam", *q); chk(f"{nm}: {g}", wait(lambda: gm(g), 4))
    tpp("Cam", *HOLD); time.sleep(1); cfresh(); R('summon minecraft:zombie -1316.5 47 -258.5 {Tags:["le.istest"]}'); time.sleep(2.5); chk("the ship: no other monsters, the crew is kept", count("@e[tag=le.istest]") == 0 and count(CREW) == 4)
    tstage(); cave("Cam"); R('summon minecraft:zombie -1216.5 63 -156.5 {Tags:["le.istest"]}'); time.sleep(2.5); chk("the cave: no other monsters, she and her men are kept", count("@e[tag=le.istest]") == 0 and count(MEN) == 2 and count(W1[:-9] + "]") == 1); R("kill @e[tag=le.istest]"); R("tag Cam add le.caster"); wwake("Cam"); a = tc.hp(W1); R("execute at " + W1 + " run function last_ember:seer/wrath_strike {dm:40,hm:20}"); R("tag Cam remove le.caster"); time.sleep(0.6); b = tc.hp(W1); chk("Wrath: half of it to her", 10 <= a - b <= 20.5, (a, b)); wfresh()

def rst(): [tpp(p, *OUT) for p in BOTH]; [R(f"gamemode spectator {p}") for p in BOTH]; R("save-all flush"); time.sleep(1); tv.restart(); [tc.act(p, "!sneak_off") for p in BOTH]; stage(); safe(*BOTH); gills(*BOTH)
def t_restart():
    print("[restart]"); cstage(); cwake(*BOTH); chit(130); chk("the fight past its half", wait(lambda: C("called") == 1, 3)); chk("the Widow is dead", (tstage(), R("scoreboard players set #c.empty le.tr 0"), wwake("Cam"), whit(400), wait(wdead, 7))[-1]); wait(lambda: low() == full(), 15, 1); [tpp(p, *HOLD) for p in BOTH]; time.sleep(1); rst(); chk("the captain's fight is forgotten", C("st") == 0, C("st")); [tpp(p, *OFF) for p in BOTH]; time.sleep(4); chk("   one captain, four of the crew, asleep, whole, the door shut", cready() and tc.hp(CP) == 620 and door(False), (count(CP[:-9] + "]"), count(CREW), tc.hp(CP)))
    tpp("Cam", *HOLD); time.sleep(4); chk("   the rooms are dry", not rooms(), rooms()); chk("the Widow stays dead, the cave full, the lock off", (tpp("Cam", CHN[0], 60.4, CHN[2]), time.sleep(5), wdead() and low() == full() and count(W1[:-9] + "]") == 0 and blk(D["lock"], "minecraft:air"))[-1], (W("st"), low())); tpp("Cam", *OFF); time.sleep(2); cdeath("Cam"); time.sleep(1); chk("he is dead, the door open", door(True)); rst(); tpp("Cam", *HOLD); time.sleep(4); chk("after a restart: dead, open, dry", C("st") == 2 and door(True) and count(CP[:-9] + "]") == 0 and not rooms(), (C("st"), rooms())); R("tick rate 20"); cstage(); tstage()

def t_perf():
    print("[perf] ms per tick, the middle of three 10 s: (Р2's own cycles, the place)"); regen = lambda: [R(f"effect give {p} minecraft:regeneration infinite 4 true") for p in BOTH]
    def m(nm, own, lim, ok_): v = profiles(own); w = sorted(sum(q) for q in v)[1] if len(v) == 3 else 99; chk(f"{nm}: at most {lim}, both in the game before and after each", w <= lim and ok_(), v); print("        ", v)
    # the owners run in treasury/*: all of it and Р2's cycles together
    own = "treasury/(?:second|loop|gen/(?:tide|carrack)/tick)"; tstage(); regen(); wwake(*BOTH); whit(130); time.sleep(3); m("the Widow, two players, the tide", own, 0.4, lambda: W("st") == 1); wfresh(); cstage(); regen(); cwake(*BOTH); chit(130); time.sleep(2); m("the captain, two players, the second half", own, 0.4, lambda: C("st") == 1); cfresh(); [tpp(p, 0.5 + 8 * i, 103, 12.5) for i, p in enumerate(BOTH)]; time.sleep(8); v = profiles("(?:tide|carrack|ebb)/.*", 1); chk("nobody in Р2: 0.00", len(v) == 1 and max(v[0]) <= 0.005, v); print("        ", v)

def bare(p, *armour): IS.bare(p, *armour)
def t_gaff():
    """T-055: the hook man does 10 on normal to a bare player, nothing of the x 1.1 of the bands"""
    print("[gaff]"); bstage(); chk("the band rests", band(1)); near_at("Cam", 1); time.sleep(1); wake_all(); [R(f"execute as @e[tag=le.eb_{i}] run function last_ember:ebb/vanish") for i in (1, 3, 4, 5)]; h = "@e[tag=le.eb_2,limit=1]"; a = num(R(f"attribute {h} minecraft:attack_damage get")); chk("one hook man left, awake: 10, no modifier", count(h) == 1 and abs((a or 0) - 10) < 0.01 and "last_ember" not in R(f"data get entity {h} attributes"), a)
    def one(*ar):
        bare("Cam", *ar); R(f"execute as {h} run data merge entity @s {{NoAI:1b}}"); R(f"effect give {h} minecraft:resistance infinite 4 true"); time.sleep(0.6)
        return IS.blow("Cam", lambda: (R(f"execute at {h} run tp Cam ~1.4 ~ ~"), R(f"execute as {h} run data merge entity @s {{NoAI:0b}}")))
    r = {k: one(*ar) for k, ar in (("bare", ()), ("iron", IS.IRON), ("iron with Protection II", IS.IRON2), ("chain mail", ["chainmail_%s" % s for s in ("helmet", "chestplate", "leggings", "boots")]))}; print("        a blow of the hook man:", r)
    chk("10 to a bare player", r["bare"] and abs(r["bare"] - 10) < 0.05, r); chk("6 through iron (15 of armour)", r["iron"] and abs(r["iron"] - 6) < 0.05, r); R("clear Cam"); safe("Cam"); bstage(); R("function last_ember:ebb/reset"); fl(1, False)
def t_csolo():
    """T-055: his hand and his trident do x 0.75 while one living player is in the ship"""
    print("[csolo]"); cstage(); [R(f"scoreboard players set {p} le.ash 0") for p in BOTH]; ln = lambda v, t=2.5: wait(lambda: C("lone") == v, t, 0.05); en = lambda: passed(f'execute as {CP} if items entity @s weapon.mainhand minecraft:trident[enchantments~[{{enchantments:"last_ember:captain_lone"}}]]')
    chk("two wake him: 120 x 2, the whole trident", cwake(*BOTH) and tc.hp(CP) == 740 and C("half") == 620 and ln(0) and not en(), (tc.hp(CP), C("half"), C("lone"))); [R(f"kill {CREW[:-1]},limit=1]") for _ in range(4)]
    def hand(v):
        """the blow of a hand: his drowned throws the trident even from a step away, so a zombie of his attack damage strikes with his very trident"""
        R(f"execute as {CREW} run function last_ember:treasury/vanish"); R("forceload add -8 1492 8 1510"); wait(lambda: all(passed(f"execute if loaded {x} 200 {z}") for x in (-8, 8) for z in (1492, 1510)), 20); R("fill -6 218 1494 7 218 1507 minecraft:stone"); time.sleep(1.5); tpp("Cam", 0.5, 219, 1500.5); bare("Cam"); R('summon minecraft:husk 2 219 1500.5 {Tags:["t_hand","le.keep","le.noelite","le.eq_done","le.rolled"],NoAI:1b,attributes:[{id:"minecraft:attack_damage",base:7.0d}]}'); time.sleep(0.4)
        R("scoreboard players set #c.lone le.tr %d" % (1 - v)); cw("lone_on" if v else "lone_off"); R(f"item replace entity @e[tag=t_hand,limit=1] weapon.mainhand from entity {CP} weapon.mainhand"); return IS.blow("Cam", lambda: (R("execute as @e[tag=t_hand] run data merge entity @s {NoAI:0b}")))
    def end_hand(): R("tp @e[tag=t_hand] ~ -1000 ~"); tpp("Cam", *OFF); R("fill -6 218 1494 7 218 1507 minecraft:air"); R("forceload remove -8 1492 8 1510")
    q = (-1334.5, 43.5, -259.5)
    def throw():
        """the loss by one trident in the water"""
        bare("Cam"); R("kill @e[type=minecraft:trident]"); return IS.blow("Cam", lambda: (R("tp Cam %s %s %s" % q), R(f"damage {CP} 1 minecraft:player_attack by Cam")), 40)          # who struck him last is whom he throws at
    b2 = K["pockets"]["bow"] if "bow" in K["pockets"] else K["pockets"]["breach"]; safe("Cam2"); gills("Cam2"); tpp("Cam2", b2[0] + 1.5, b2[1] + 1, b2[2] + 1.5); time.sleep(1.2); two = ln(0); a = throw(); chk("two (one of them in a room with air): the trident 8", two and a is not None and abs(a - 8) < 0.1, a)
    R("effect clear Cam2"); R("kill Cam2"); t0 = time.time(); r = ln(1); chk(f"the other one dies in the fight: weaker in {time.time() - t0:.1f} s", r and en(), (C("lone"), en())); a = throw(); chk("one: the trident 6", a is not None and abs(a - 6) < 0.1, a); wait(lambda: (tc.hp("Cam2") or 0) > 0, 6); safe("Cam2"); gills("Cam2")
    tpp("Cam2", b2[0] + 1.5, b2[1] + 1, b2[2] + 1.5); r = ln(0); chk("he is back: whole", r and not en(), (C("lone"), en())); tpp("Cam", *q); time.sleep(0.6); R("forceload add -1345 -265 -1320 -250"); R("gamemode spectator Cam2"); w = {}
    for v in (1, 0): w[v] = hand(v); end_hand()
    chk("the hand: 7, alone 5.25", w[0] is not None and w[1] is not None and abs(w[0] - 7) < 0.1 and abs(w[1] - 5.25) < 0.1, w); R("forceload remove -1345 -265 -1320 -250"); R("gamemode survival Cam2"); print("        the hand (two, one):", w[0], w[1])
    cstage(); safe("Cam"); chk("alone from the start: 120, weaker at once", cwake("Cam") and tc.hp(CP) == 620 and C("half") == 560 and C("lone") == 1 and en(), (tc.hp(CP), C("half"), C("lone"))); [tpp(p, *OFF) for p in BOTH]; R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]"); R("difficulty easy"); cfresh()

BANDS = "build camps wake sneak leash return rout move cycle end map notes both peace gaff bzones brestart bperf".split(); CAVE = "cave boat widow wsolo tide tideback guards wdeath".split(); SHIP = "ship air captain csolo swim half door letter trail glint leash2 absent peace2 vaults zones restart perf".split()
IS = load("test_isle"); ALL = BANDS + CAVE + SHIP
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL:
        t1 = time.time(); globals()["t_" + k](); print(f"   ({time.time() - t1:.0f} s)", flush=True)
    R("tick rate 20"); R("time set 6000"); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
