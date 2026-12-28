#!/usr/bin/env python3
"""T-056 checks on the built world (world_cache.py redo post wall, tools/build/rebuild.sh --start-only): the road to the Black Post, the Post, the
Gates of the Wall. Clients Cam (the Bearer) and Cam2 in the game (real clicks, keys and throws through the dev agent), nobody in the Refuge, one
process at a time: the parts change one world. The points come from server/build/r3/post.json and wall.json, the scores are explained in
tools/build/post_dp.py and wall_dp.py. `crash` and `restart` stop the server and start it again: write the output to a file, not into a pipe.
Usage: python3 tools/test_post.py [build road fire people talk map names trade stew smith lock open ride leave crash pets call late bypass crest title
descent fall fall_keys tall torn whisper beds chorus fade zones restart perf]"""
import importlib.util, json, math, os, re, subprocess, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools/build"))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
te = load("test_eyrie"); tv, tc, R = te.tv, te.tc, te.R; wait, count, tpp, look, passed, heal, pos, have = tv.wait, tv.count, tv.tpp, tv.look, tv.passed, tv.heal, te.pos, te.have
import post_dp as PD, wall_plan as WP
J = lambda n: json.load(open(os.path.join(ROOT, "server/build/r3", n), encoding="utf-8")); P, W = J("post.json"), J("wall.json"); PEOPLE = P["people"]; WIN = PD.WIN
BOTH = ("Cam", "Cam2"); HUB = (0.5, 103, 12.5); CX, CZ = -559.5, -862.5; YARD = (CX, 79, -840.5); OUT = ((CX, 79, -856.5), (CX, 216, -857.5)); IN = ((CX, 79, CZ), (CX, 216, CZ)); AX = WP.AXIS; FIRE = P["fire"]
CAGE = "@e[type=minecraft:block_display,tag=le.wlcage]"; SEAT = "@e[type=minecraft:item_display,tag=le.wlseat]"; BARS = (W["grille_low"], W["grille_high"]); TR = "@e[type=minecraft:villager,tag=le.tr_%s,limit=1]" % PD.TRADER; ok = bad = 0
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def sc(k, o="le.wl"): v = tc.score(k, o); return 0 if v is None else v
def st(k, v, o="le.wl"): R(f"scoreboard players set {k} {o} {v}")
def block(x, y, z, b): return passed("execute if block %d %d %d %s" % (math.floor(x), math.floor(y), math.floor(z), b if ":" in b or b[0] == "#" else "minecraft:" + b))
def fn(p, f): R(f"execute as {p} at @s run function last_ember:{f}")
def tag(p, t): return passed(f"execute if entity @a[name={p},tag={t}]")
def hp(p): return tc.hp(p)
def acts(p, *a): [tc.act(p, x) for x in a]
def safe(*who): [R(f"effect give {p} minecraft:{e} infinite {a} true") for p in who for e, a in (("resistance", 4), ("saturation", 0))]
def every(f, who=BOTH): T = [threading.Thread(target=f, args=(p,)) for p in who]; [t.start() for t in T]; [t.join() for t in T]
def stage(who=BOTH, race=1):
    for p in who: acts(p, "!sneak_off", "!fwd_off", "!back_off", "!jump_off", "!use_off"); tc.setc(race, 1, 0, p); R(f"clear {p}"); R(f"gamemode survival {p}"); heal(p); safe(p); R(f"execute as {p} run function last_ember:sleep/set_awake {{ticks:0}}")
    R("weather clear 100000"); R("gamerule advance_time false"); R("time set 6000"); R("difficulty normal"); R("tick rate 20")
def carrier(p):
    R("scoreboard players set #tiersync le.alt 1")
    for q in BOTH: R(f"tag {q} remove le.carrier"); R(f"clear {q} minecraft:trial_key")
    if p: R("data remove storage last_ember:ember carrier"); R(f"execute as {p} run function last_ember:ember/give_to_me")
def chapter(n): R("function last_ember:altar/set_chapters {n:%d}" % n)
def fresh(n=1):
    """the Post and the Gates as in a new world; chapter n is done (2: the gate on the crest is open, the cage is still locked)"""
    carrier(None); R("function last_ember:altar/reset {chapter:2}"); R("function last_ember:wall/reset"); R("function last_ember:post/reset"); chapter(n)
    if n > 1: R('function last_ember:gate/open {id:"wall_gates"}')
    for p in BOTH: tpp(p, FIRE[0] + 0.5, FIRE[1], FIRE[2] + 4.5)
    time.sleep(3.5)
def lift(at=0):
    """the cage is free and stands at the station `at`"""
    fresh(2); st("#lift", 1); st("#cage", at); R("data merge storage last_ember:wall {lift:1,cage:%d}" % at); time.sleep(2.4)
def bars(s): b = BARS[s]; return all(block(x, b[1] + 1, b[2], "iron_bars") for x in range(b[0], b[3] + 1))
def isopen(s): b = BARS[s]; return all(block(x, y, b[2], "air") for x in range(b[0], b[3] + 1) for y in range(b[1], b[4] + 1))
def caged(s): return block(-560, (79, 216)[s] - 1, -863, "spruce_planks") and block(-560, (79, 216)[s], -865, "stripped_dark_oak_log")
def gone(s): return not block(-560, (79, 216)[s], -865, "stripped_dark_oak_log")
def click_at(p, box, stand, h=0.6):
    """a real right click on the click box `box` (a tag) from `stand`: 1 when the server had it"""
    tpp(p, *stand); time.sleep(0.45); q = pos(f"@e[type=minecraft:interaction,tag={box},limit=1]")
    if len(q) < 3: return False
    look(p, q[0], q[1] + h, q[2]); time.sleep(0.35); tc.act(p, "!use"); return True
def crank(p, s, tries=3):
    """a real click on the crank in the cage: 1 when the ride has begun; a click that a slow client lost is made again and told"""
    for k in range(tries):
        if click_at(p, "le.wl_crank%d" % s, (CX, (79, 216)[s], CZ + 0.4), 0.9) and wait(lambda: sc("#ride") >= 1, 1, 0.05): return True
        print("        the click on the crank did nothing:", pos(p), count("@e[type=minecraft:interaction,tag=le.wl_crank%d]" % s), "ride", sc("#ride"), "cage", sc("#cage"), flush=True)
    return False
def winch(p, s): q = P["winch_low"] if s == 0 else W["winch_high"]; return click_at(p, "le.wl_call%d" % s, (q[0] + 0.8, 79, q[2] + 3.3) if s == 0 else (q[0] + 3.0, 216, q[2] + 0.5), 0.8)
def riding(p): return passed(f"execute as {p} on vehicle if entity @s[tag=le.wlseat]")
def station(p, s): q = pos(p); y = (79, 216)[s]; return len(q) == 3 and abs(q[1] - y) < 1.2 and abs(q[0] - CX) < 4 and -867 < q[2] < -853
def clean(): return count(CAGE) == 0 and count(SEAT) == 0
def offline(*names):
    """the checks of the blocks (tools/build) over the saved chunks of the running world"""
    R("save-off"); R("save-all flush"); time.sleep(4); r = []
    for n in names: q = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build", n)], capture_output=True, text=True); o = (q.stdout + q.stderr).strip().splitlines(); r.append((q.returncode, [l[:400] for l in o if l.startswith("FAIL")] or o[-1:]))
    R("save-on"); return r

def t_build():
    print("[build]"); stage(); fresh(1); r = offline("post_check.py", "wall_check.py"); chk("the blocks of both places (floating, gravel, light, ice at most 10, ways)", all(c == 0 for c, _ in r), r)
    tpp("Cam", *YARD); tpp("Cam2", -543.5, 79, -811.5); time.sleep(3); w = P["well"]; q = [(w[0] + i, w[1], w[2] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]; n0 = sum(block(*c, "water") for c in q); ice = [(x, z, y) for x, y, z, k in W["shapes"] if k == "shaft"]
    R("weather rain 100000"); R("tick sprint 24000"); t0 = time.time(); time.sleep(5); wait(lambda: "sprint" not in R("tick query").lower() or time.time() - t0 > 400, 420, 3); time.sleep(3)
    chk(f"20 minutes of snowfall: the water of the well stays ({n0} cells)", n0 >= 1 and sum(block(*c, "water") for c in q) == n0, sum(block(*c, "water") for c in q)); R("weather clear 100000"); r = offline("wall_check.py", "post_check.py"); chk("after them: the blocks again, no ice has melted", all(c == 0 for c, _ in r), r)

def t_road():
    print("[road]"); stage(); fresh(1); gm = lambda p, g: passed(f"execute if entity @a[name={p},gamemode={g}]"); bad_ = []
    for i, (x, y, z) in enumerate(P["posts"]):
        tpp("Cam", x + 2.5, y + 1, z + 0.5); wait(lambda: passed(f"execute if loaded {x} {y} {z}"), 10); time.sleep(0.8); lamp = any(block(x, y + k, z, "lantern") for k in range(1, 7)); ban = passed(f"execute if entity @a[name=Cam]") and any(block(x + a, y + k, z + b, "#minecraft:banners") for k in range(1, 6) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        if not lamp or ban != (i % 2 == 0): bad_.append((i, lamp, ban))
    chk(f"{len(P['posts'])} posts of the Watch with a lantern, the sign on every second", len(P["posts"]) in range(7, 10) and not bad_, bad_)
    h = P["cart_hay"]; tpp("Cam", h[0][0] + 0.5, h[0][1], h[0][2] - 2.5); time.sleep(2); chk("no zone on the road: survival", gm("Cam", "survival")); n = [block(*c, "hay_block") for c in h]; chk("the cart lost three bales of hay", all(n), n)
    q = P["views"]["mounds"]; tpp("Cam", q[0] + 0.5, 78, q[2] + 3.5); m = P["mounds"][-1]; chk("the helmet on the last stake, once", wait(lambda: count("@e[tag=le.pd_mound]") == 1, 8) and math.dist(pos("@e[tag=le.pd_mound,limit=1]")[::2], (m[0] + 0.5, m[2] + 0.5)) < 0.6, count("@e[tag=le.pd_mound]"))
    L = [(-887, 96, -617), (-875, 96, -617)]; tpp("Cam", -880.5, 85, -606.5); time.sleep(3)
    t = R("data get block %d %d %d patterns" % L[0]) if L else ""; chk(f"the sign on the Watch gate ({len(L)} banners): one white stripe on black", all(block(*c, "black_wall_banner") and "stripe_middle" in R("data get block %d %d %d patterns" % c) for c in L), (L[:3], t))

def t_fire():
    print("[fire]"); stage(); fresh(0); x, y, z = FIRE; b23 = lambda k: (re.search(r"\b%s: (-?\d+)" % k, R("data get storage last_ember:bonfires by.b23")) or [0, "-9"])[1]
    alive = lambda: not passed(f"execute if data storage last_ember:bonfires by.b23{{faded:1b}}")
    was = R("data get storage last_ember:bonfires by.b23"); R("data merge storage last_ember:bonfires {by:{b23:{state:0,lv:0b}}}"); R("function last_ember:region/gen/unfade_r1"); time.sleep(1); chk("before chapter I: not lit, not faded", b23("state") == "0" and alive())
    chapter(1); R("function last_ember:region/gen/fade_r1"); time.sleep(3); chk("after chapter I: the same, the fire of the Dale's end does not touch it", b23("state") == "0" and alive() and b23("lv") == "0", was[-300:]); sees = R(f"execute if block {x} {y} {z} minecraft:campfire")
    R("data modify storage last_ember:bonfires by.b23.built set value 0b"); tpp("Cam", x + 0.5, y, z + 5.5); time.sleep(4); chk("built for the first time after chapter I: as a living one", b23("built") == "1" and alive() and not block(x, y, z, "soul_campfire"), (sees, b23("built")))
    carrier("Cam"); tpp("Cam", x + 0.5, y, z + 2.6); time.sleep(0.5); look("Cam", x + 0.5, y + 0.4, z + 0.5); time.sleep(0.3); tc.act("Cam", "!use"); chk("the Bearer lights it", wait(lambda: b23("state") == "1" and block(x, y, z, "campfire[lit=true]"), 4), b23("state")); acts("Cam", "!sneak_off")
    for p in BOTH:
        tpp(p, x + 0.5, y, z + 2.6); time.sleep(0.4); look(p, x + 0.5, y + 0.4, z + 0.5); time.sleep(0.3); tc.act(p, "!use"); time.sleep(0.8)
    chk("both are bound to it", tc.score("Cam", "le.sb") == 23 and tc.score("Cam2", "le.sb") == 23, (tc.score("Cam", "le.sb"), tc.score("Cam2", "le.sb")))
    u = lambda r: R(f"data get storage last_ember:ash urns.{r}.trails").count("owner:"); R("data modify storage last_ember:ash t set value {}"); R("scoreboard players set Cam2 le.ash 0"); u0 = u("r0")
    for k in (1, 2):
        R("clear Cam2"); R("item replace entity Cam2 container.14 with minecraft:dirt 3"); tpp("Cam2", YARD[0] + 4, 79, YARD[2]); time.sleep(1); R("effect clear Cam2"); R("kill Cam2"); time.sleep(4); q = pos("Cam2"); chk(f"death {k} at the Post: he wakes at the bonfire 23", len(q) == 3 and math.dist(q[::2], (x + 0.5, z + 0.5)) < 9, q)
    chk("the second death: the first trail lies in the Urn of the Refuge", u("r0") == u0 + 1, (u0, u("r0"), u("r3"))); R("data modify storage last_ember:ash t set value {}"); R("kill @e[tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]"); R("scoreboard players set Cam2 le.ash 0"); safe("Cam2"); carrier(None)

SPOT = {i: (q["day"][0], q["day"][1], q["day"][2], q["day"][3]) for i, q in PEOPLE.items()}
def front(p, d=2.0, s=0.0): a = math.radians(p[3]); return p[0] - math.sin(a) * d + math.cos(a) * s, p[1], p[2] + math.cos(a) * d + math.sin(a) * s
def who(i): return "@e[type=minecraft:mannequin,tag=le.pe_%s]" % i
def cur(i): return sc("#cur_" + i, "le.pst")
def stands(i, k): q = pos(who(i)[:-1] + ",limit=1]"); return len(q) == 3 and math.dist(q, PEOPLE[i][k][:3]) < 0.7
def t_people():
    print("[people]"); stage(); fresh(1); tpp("Cam", -560.5, 79, -822.5); tpp("Cam2", -545.5, 79, -822.5); time.sleep(4); n = {i: count(who(i)) for i in PEOPLE}; chk("seven people, each once, each at the place", all(v == 1 for v in n.values()) and all(stands(i, "day") for i in PEOPLE), (n, [i for i in PEOPLE if not stands(i, "day")]))
    b = count("@e[type=minecraft:interaction,tag=le.ptalk]"); chk("their click boxes and the box of the map: 7", b == 7, b); chk("one quartermaster of trade", count("@e[type=minecraft:villager,tag=le.tr_%s]" % PD.TRADER) == 1)
    R("kill " + who("sigrid")); R(f"summon minecraft:mannequin {SPOT['bruno'][0]} 79 {SPOT['bruno'][2]} {{Tags:[\"le.pnpc\",\"le.pe_bruno\"]}}"); time.sleep(4.5); chk("one is lost, one doubled: a moment later each once", count(who("sigrid")) == 1 and count(who("bruno")) == 1, (count(who("sigrid")), count(who("bruno"))))
    q = front(SPOT["ulf"], 3, 2); tpp("Cam", *q); time.sleep(1.5); yaw = lambda i: float(re.search(r"\[(-?[\d.]+)f", R("data get entity %s Rotation" % (who(i)[:-1] + ",limit=1]"))).group(1)); p = pos(who("ulf")[:-1] + ",limit=1]"); a = math.degrees(math.atan2(-(q[0] - p[0]), q[2] - p[2])); d = (yaw("ulf") - a + 180) % 360 - 180; chk(f"he looks at the one who came up ({d:.0f}°)", abs(d) < 12, (yaw("ulf"), a))
    tpp("Cam", -560.5, 79, -822.5); time.sleep(1.8); d = (yaw("ulf") - SPOT["ulf"][3] + 180) % 360 - 180; chk("and turns back to the road", abs(d) < 2, d)
    tpp("Cam", *front(SPOT["asgerd"], 2)); chapter(2); time.sleep(3); chk("chapter II, somebody talks to her: she stays", cur("asgerd") == 0 and stands("asgerd", "day"), cur("asgerd")); tpp("Cam", -530.5, 79, -822.5); chk("nobody near: she stands by the cage", wait(lambda: cur("asgerd") == 1 and stands("asgerd", "after"), 8), cur("asgerd")); time.sleep(2); chk("once", count(who("asgerd")) == 1, count(who("asgerd")))
    R("time set 14000"); chk("by night Egil is in the barrack", wait(lambda: cur("egil") == 1 and stands("egil", "night"), 8), cur("egil")); R("time set 6000"); tpp("Cam", *front(PEOPLE["egil"]["night"], 2)); time.sleep(3); chk("in the morning, somebody beside him: he waits", cur("egil") == 1); tpp("Cam", -560.5, 79, -832.5); chk("and goes to his dummy", wait(lambda: cur("egil") == 0 and stands("egil", "day"), 8), cur("egil")); chk("once", count(who("egil")) == 1); chapter(1)

def ask(p, i, k="day", s=0.0, d=2.0):
    """a real click on the person i; the number of the window he got"""
    q = PEOPLE[i][k]; st(p, 0, "le.pwin"); f = front(q, d, s); tpp(p, *f); time.sleep(0.5); look(p, q[0], q[1] + 1.2, q[2]); time.sleep(0.4); tc.act(p, "!use"); wait(lambda: sc(p, "le.pwin") > 0, 2, 0.1); v = sc(p, "le.pwin"); acts(p, "!sneak_off"); return v
def says(n, v, k): chk(f"{n}: {k}", v == WIN[k], (v, WIN[k]))
def t_talk():
    print("[talk]"); stage(); fresh(1); [R(f"tag {p} remove le.wallseen") for p in BOTH]; tpp("Cam", *YARD); time.sleep(3)
    for i, a, b in (("asgerd", "asgerd_1", "asgerd_2"), ("sigrid", "sigrid_1", "sigrid_2"), ("ulf", "ulf_1", "ulf_2"), ("berg", "berg_1", "berg_2"), ("egil", "egil_1", "egil_1"), ("bruno", "bruno_1", "bruno_1")):
        dd = 1.8 if i in ("berg", "bruno") else 2.0; sd = 1.6 if i == "egil" else 0.0; dd = 0.4 if i == "egil" else dd      # before Egil stands his dummy
        says(i + ", the first time", ask("Cam", i, s=sd, d=dd), a); says(i + ", then", ask("Cam", i, s=sd, d=dd), b)
    says("Ulf to the other one: his own first time", ask("Cam2", "ulf", s=0.6), "ulf_1"); tpp("Cam", *front(PEOPLE["ulf"]["day"], 1.8, -0.7)); q = PEOPLE["ulf"]["day"]; tpp("Cam2", *front(q, 1.8, 0.7)); [st(p, 0, "le.pwin") for p in BOTH]; [look(p, q[0], q[1] + 1.2, q[2]) for p in BOTH]; time.sleep(0.4); every(lambda p: tc.act(p, "!use")); chk("both click him at once: both get the window", wait(lambda: all(sc(p, "le.pwin") == WIN["ulf_2"] for p in BOTH), 3), [sc(p, "le.pwin") for p in BOTH]); [acts(p, "!sneak_off") for p in BOTH]
    chapter(2); [tpp(p, -530.5, 79, -822.5) for p in BOTH]; wait(lambda: cur("asgerd") == 1, 10); says("Asgerd by the cage, the first time", ask("Cam", "asgerd", "after"), "asgerd_after_1"); says("then", ask("Cam", "asgerd", "after"), "asgerd_after_2"); says("Bruno after chapter II", ask("Cam", "bruno", d=1.8), "bruno_after"); R("tag Cam add le.wallseen"); says("she sees one who was beyond the Wall", ask("Cam", "asgerd", "after"), "asgerd_back"); says("once", ask("Cam", "asgerd", "after"), "asgerd_after_2"); tpp("Cam", *YARD); says("the other was not there", ask("Cam2", "asgerd", "after"), "asgerd_after_1"); R("tag Cam remove le.wallseen")
    R("time set 14000"); [tpp(p, -560.5, 79, -832.5) for p in BOTH]; wait(lambda: cur("egil") == 1, 8); says("Egil by night", ask("Cam", "egil", "night"), "egil_night"); R("time set 6000"); chapter(1)
    r = R("data get entity %s CustomNameVisible" % (who("ulf")[:-1] + ",limit=1]")); chk("the names show only when one looks at them", "1b" not in r, r)

def t_map():
    print("[map]"); stage(); fresh(1)
    for p, s in (("Cam", -0.6), ("Cam2", 0.6)):
        st(p, 0, "le.pwin"); tpp(p, -578.5 + s, 79, -838.6); time.sleep(0.6); look(p, -578.5 + s / 2, 80.1, -840.6); time.sleep(0.4); tc.act(p, "!use"); wait(lambda: sc(p, "le.pwin") > 0, 2, 0.1); says(f"{p}: the map on the table", sc(p, "le.pwin"), "map"); acts(p, "!sneak_off")
    chk("the drawing lies there once", count("@e[type=minecraft:item_display,tag=le.pd_hall]") == 1, count("@e[tag=le.pd_hall]"))

NAMES = ["Рагна", "Стейн", "Дагни", "Торв", "Ингрид", "Хельг", "Арне", "Биргит", "Вигго", "Гудрун", "Лейф", "Мерта", "Нильс", "Ода", "Рольф", "Свейн", "Тора", "Уна", "Фроде", "Халла", "Эрленд", "Яльмар", "Кара", "Бьёрк", "Осмунд"]
def t_names():
    print("[names]"); stage(); fresh(1); tpp("Cam", *P["chapel"]); time.sleep(3); T = [R("data get block %d %d %d" % tuple(q[:3])) for q in P["plates"]]; f = [re.findall(r"\[(.*?)\]", re.search(r"front_text: \{.*?messages: (\[.*?\])", t).group(1) + "]")[0] if "front_text" in t else "" for t in T]
    chk("26 plates, all waxed", len(T) == 26 and all("is_waxed: 1b" in t for t in T), len(T)); chk("the first has no name", all(w in f[0] for w in ("Тот,", "кто стоит", "у арки")), f[0]); miss = [n for n in NAMES if sum(re.search(r'"%s"' % n, x) is not None for x in f) != 1]; chk("25 names, each once", not miss, miss); chk("under each where they went", all(("ушёл за" in x or "ушла за" in x) for x in f[1:]), [x for x in f[1:] if "за" not in x][:3]); chk("the first six in the order of the parties", all(n in f[i + 1] for i, n in enumerate(NAMES[:6])), f[1:7])

def uses(i): m = re.search(r"(\d+)$", R(f"data get entity {TR} Offers.Recipes[{i}].uses").strip()); return int(m.group(1)) if m else 0
def buy(p, i, tries=3, shift=False):
    u = uses(i); k = P["shop"]["keeper"]; c = P["shop"]["front"][:2] + [-789.35]      # at the counter itself: from the middle of the shop the reach (3) is too short
    for _ in range(tries):
        tpp(p, *c, 0); look(p, k[0], k[1] + 1.3, k[2]); time.sleep(0.4); tc.act(p, "!use"); time.sleep(1.0); tc.act(p, f"!trade_sel {i}"); time.sleep(0.6); tc.act(p, "!trade_take"); time.sleep(0.8); acts(p, "!sneak_off"); time.sleep(0.8)
        if uses(i) != u: return True
    return False
def pay(p, wheat=0, hay=0, tr=0):
    R(f"clear {p}")
    if tr: R(f"loot give {p} loot last_ember:contract/trophy_r3"); n = have(p, "minecraft:nautilus_shell"); [R(f"loot give {p} loot last_ember:contract/trophy_r3") for _ in range(tr - n)]
    if wheat: R(f"give {p} minecraft:wheat {wheat}")
    if hay: R(f"give {p} minecraft:hay_block {hay}")
def t_trade():
    print("[trade] (an elf: people have the hero of the village discount)"); stage(); tc.setc(2, 1, 0, "Cam"); fresh(1); R('function last_ember:trader/reset {id:"%s"}' % PD.TRADER); [R(f"tag Cam remove le.pm_{t}") for t in ("knut", "knut2")]; tpp("Cam", *P["shop"]["front"]); time.sleep(5)
    D = [((12, 0, 0), "minecraft:rabbit_stew", 2, 8), ((0, 2, 0), "minecraft:cooked_mutton", 8, 4), ((16, 0, 0), "minecraft:campfire", 1, 6), ((0, 6, 0), 'minecraft:leather_boots[enchantments~[{enchantments:"minecraft:feather_falling",levels:2},{enchantments:"minecraft:unbreaking",levels:1}]]', 1, 3),
         ((0, 4, 1), "minecraft:powder_snow_bucket", 1, 2), ((0, 0, 2), "minecraft:lapis_lazuli", 4, 3), ((0, 4, 4), 'minecraft:enchanted_book[stored_enchantments~[{enchantments:"minecraft:unbreaking",levels:2}]]', 1, 1)]
    for i, (c, item, n, m) in enumerate(D):
        pay("Cam", *c); u = uses(i); buy("Cam", i); got = have("Cam", item); left = sum(have("Cam", "minecraft:" + k) for k in ("wheat", "hay_block", "nautilus_shell")); mx = int((re.findall(r"(\d+)$", R(f"data get entity {TR} Offers.Recipes[{i}].maxUses").strip()) or [4])[0])
        chk(f"deal {i + 1}: {n} x {item.split('[')[0][10:]}, exactly the price is gone, {m} times", got == n and uses(i) == u + 1 and left == 0 and mx == m, (got, uses(i), left, mx))
        if i == 0: chk("his greeting, once", tag("Cam", "le.pm_knut")); chk("the stew is hot by its mark", have("Cam", "minecraft:rabbit_stew[custom_data~{le_hot:1b}]") == 2)
        if i == 3: chk("the boots of the Watch are black", have("Cam", "minecraft:leather_boots[dyed_color]") == 1)
    pay("Cam", 0, 4, 4); buy("Cam", 6, 1); chk("the book is sold out", uses(6) == 1 and have("Cam", "minecraft:enchanted_book") == 0); chk("7 deals", R(f"data get entity {TR} Offers.Recipes").count("sell:") == 7)
    stage(); pay("Cam", 12); buy("Cam", 0, 2); chk("a man of the people buys too", have("Cam", "minecraft:rabbit_stew") == 2, have("Cam", "minecraft:rabbit_stew")); R('function last_ember:trader/reset {id:"%s"}' % PD.TRADER); R("clear Cam")

def t_stew():
    print("[stew]"); stage(("Cam",)); tpp("Cam", *YARD); R("clear Cam"); R("effect clear Cam"); R("effect give Cam minecraft:hunger 20 200 true"); time.sleep(5); R("effect clear Cam"); R("effect give Cam minecraft:resistance infinite 4 true")
    chk("he is hungry", wait(lambda: int((re.findall(r": (\d+)$", R("data get entity Cam foodLevel").strip()) or [20])[0]) <= 17, 12), R("data get entity Cam foodLevel")); it = [l for l in open(os.path.join(ROOT, "traders/items.txt"), encoding="utf-8") if l.startswith("hot_stew")][0].split(None, 2)
    comp = it[2].strip(); f = lambda n: R("item replace entity Cam weapon.mainhand with minecraft:%s%s %d" % (it[1].replace("minecraft:", ""), "[" + re.sub(r'"(minecraft:[a-z_]+)":', r"\1=", comp.split("#")[0].strip()[1:-1]) + "]", n)); r = f(4); chk("four of them lie in one stack", have("Cam", "minecraft:rabbit_stew") == 4, r)
    tc.act("Cam", "!use_on"); time.sleep(2.4); tc.act("Cam", "!use_off"); time.sleep(0.6); chk("one eaten: three are whole, the bowl is his", have("Cam", "minecraft:rabbit_stew[custom_data~{le_hot:1b}]") == 3 and have("Cam", "minecraft:bowl") + count("@e[type=minecraft:item,distance=..200]") == 1, (have("Cam", "minecraft:rabbit_stew"), have("Cam", "minecraft:bowl"))); R("clear Cam")

def t_smith():
    print("[smith]"); stage(); x, y, z = P["anvil"]; tpp("Cam", *P["forge"], 270); time.sleep(3); chk("the anvil stands", block(x, y, z, "#minecraft:anvil")); R(f"setblock {x} {y} {z} minecraft:air"); chk("broken by work: a new one", wait(lambda: block(x, y, z, "anvil"), 4)); chk("adventure at it: it cannot be broken", passed("execute if entity @a[name=Cam,gamemode=adventure]")); R(f"setblock {x} {y} {z} minecraft:damaged_anvil[facing=north]"); time.sleep(2.5); chk("a worn one is left to its work", block(x, y, z, "damaged_anvil")); R(f"setblock {x} {y} {z} minecraft:anvil[facing=north]")

def step(p, x, y, z, yaw, t): tpp(p, x, y, z, yaw); time.sleep(0.5); tc.act(p, "!fwd_on"); time.sleep(t); tc.act(p, "!fwd_off"); time.sleep(0.4); return pos(p)
def pearl(p, x, y, z, tx, ty, tz):
    R(f"item replace entity {p} weapon.mainhand with minecraft:ender_pearl 4"); tpp(p, x, y, z); time.sleep(0.5); look(p, tx, ty, tz); time.sleep(0.4); tc.act(p, "!use"); left = wait(lambda: not passed(f"execute if items entity {p} weapon.mainhand minecraft:ender_pearl[count=4]"), 2, 0.1); land = wait(lambda: not passed("execute if entity @e[type=minecraft:ender_pearl]"), 9, 0.2); time.sleep(0.4)
    LANDED[0] += bool(left and land); q = pos(p); R(f"clear {p} minecraft:ender_pearl"); R("kill @e[type=minecraft:ender_pearl]"); return q
def blink(p, x, y, z, tx, ty, tz):
    R(f"scoreboard players set {p} le.cd1 0"); R(f'execute as {p} run function last_ember:seer/give {{staff:"blink"}}'); R(f"item replace entity {p} weapon.mainhand from entity {p} hotbar.0"); tpp(p, x, y, z); time.sleep(0.5); look(p, tx, ty, tz); time.sleep(0.4); tc.act(p, "!use_on"); time.sleep(0.6); tc.act(p, "!use_off"); time.sleep(0.8); q = pos(p); R(f"clear {p}"); return q
def chorus(p, x, y, z, n=8):
    L = []
    for i in range(n):
        tpp(p, x + (i % 3 - 1) * 0.8, y, z, 180); R(f"item replace entity {p} weapon.mainhand with minecraft:chorus_fruit"); R(f"item modify entity {p} weapon.mainhand " + '{type:"minecraft:set_components",components:{"minecraft:consumable":{consume_seconds:0.1f,on_consume_effects:[{type:"minecraft:teleport_randomly",diameter:16.0f}]},"minecraft:food":{nutrition:0,saturation:0.0f,can_always_eat:true}}}')
        time.sleep(0.15); tc.act(p, "!use_on"); time.sleep(0.5); tc.act(p, "!use_off"); time.sleep(0.6); L.append(pos(p))
    R(f"clear {p}"); return L
LANDED = [0]
def inshaft(q): return -564 < q[0] < -556 and -867 < q[2] < -859
def t_lock():
    print("[lock] before the end of chapter II"); stage(); fresh(1); tpp("Cam", *YARD); time.sleep(3); chk("the grille is down, the cage stands behind it", bars(0) and caged(0)); chk("three click boxes on it", count("@e[type=minecraft:interaction,tag=le.wl]") >= 3 and all(count(f"@e[type=minecraft:interaction,tag=le.wl_lock{k}]") == 1 for k in range(3)))
    r = click_at("Cam", "le.wl_lock1", OUT[0], 1.3); time.sleep(0.5); chk("a click: locked, nothing moves", r and sc("#lift") == 0 and sc("#ride") == 0 and bars(0)); winch("Cam", 0); time.sleep(0.5); chk("the winch does not move it either", sc("#ride") == 0)
    q = step("Cam", *OUT[0], 180, 2); chk("on foot: before the grille", q[2] > -859, q); LANDED[0] = 0; q = pearl("Cam", CX, 79, -852.8, CX, 81.2, -862); chk("a pearl: this side", not inshaft(q), q); chk("it did fly", LANDED[0] == 1)
    tc.setc(1, 3, 6, "Cam"); q = blink("Cam", CX, 79, -856, CX, 80.6, -863); chk("the staff: this side", not inshaft(q), q); L = chorus("Cam", CX, 79, -857.5); chk("chorus, 8 times: never in the shaft", not any(inshaft(q) for q in L), [q for q in L if inshaft(q)])
    tpp("Cam", CX, 79, CZ); time.sleep(1.6); chk("whoever stands in it all the same is put before the grille", not inshaft(pos("Cam")), pos("Cam")); tpp("Cam", CX, 140, CZ); time.sleep(3); chk("and whoever falls down the shaft", not inshaft(pos("Cam")), pos("Cam")); stage()

def t_open():
    print("[open]"); stage(); fresh(2); [tpp(p, -530.5, 79, -822.5) for p in BOTH]; wait(lambda: cur("asgerd") == 1, 10); says("no Bearer near: her window", ask("Cam2", "asgerd", "after"), "asgerd_after_1"); time.sleep(1); chk("the grille stays", sc("#lift") == 0 and bars(0)); a = PEOPLE["asgerd"]["after"]
    carrier("Cam"); tpp("Cam", a[0], 79, a[2] + 7); time.sleep(1.5); chk("the Bearer 7 away: still shut", sc("#lift") == 0); tpp("Cam", a[0], 79, a[2] + 2.5); chk("the Bearer beside her: she opens it", wait(lambda: sc("#lift") == 1 and isopen(0), 4), (sc("#lift"), isopen(0))); chk("kept in the storage", "1" in R("data get storage last_ember:wall lift").split(":")[-1])
    carrier(None); tpp("Cam", *YARD); time.sleep(2.5); chk("without the Ember: open for ever", isopen(0)); chk("the click boxes of the lock are gone", count("@e[type=minecraft:interaction,tag=le.wl_lock1]") == 0); q = step("Cam", *OUT[0], 180, 2.5); chk("he walks in", inshaft(q), q); time.sleep(2); chk("and is left there: the cage is here", inshaft(pos("Cam")))
    R("function last_ember:altar/reset {chapter:2}"); time.sleep(2.5); chk("altar/reset 2: the cage and the gate on the crest are shut", bars(0) and sc("#lift") == 0 and sc("#gate_wall_gates", "le.gate") == 0 and not inshaft(pos("Cam")), pos("Cam"))

def journey(up, who, late=None, sneak=None):
    """a ride started by a real click on the crank; the heights of the riders until it is over"""
    s = 0 if up else 1; [tpp(p, CX + d, (79, 216)[s], CZ + 0.4) for p, d in zip(who, (-0.8, 0.9))]; time.sleep(1); h0 = {p: hp(p) for p in BOTH}
    if not crank(who[0], s) or not wait(lambda: sc("#ride") == 1, 2, 0.05): return None
    t0 = time.time()
    if late: time.sleep(1.3); step(late, OUT[s][0], OUT[s][1], OUT[s][2] - (1.0 if s == 0 else 0.6), 180, 1.1)
    if not wait(lambda: sc("#ride") == 2, 6, 0.05): return None
    t1 = time.time(); Y = {p: [] for p in BOTH}; off = 0; al = [*who, *([late] if late else [])]; done = False; most = 0
    while sc("#ride") == 2 and time.time() - t1 < 40:
        for p in al: q = pos(p); Y[p].append((time.time() - t1, q[1])); off += not riding(p)
        most = max(most, count(CAGE) + count(SEAT))
        if sneak and not done and time.time() - t1 > 6: done = True; tc.act(sneak, "!sneak_on"); time.sleep(0.4); tc.act(sneak, "!sneak_off")
    return dict(wait=t1 - t0, time=time.time() - t1, Y=Y, off=off, dmg={p: h0[p] - hp(p) for p in al}, most=most, who=al)
def good(n, j, up):
    if not j: chk(f"{n}: it starts", False, (sc("#ride"), sc("#cage"), pos("Cam"), pos("Cam2"))); return
    e = 1 if up else 0; back = max(max((a[1] - b[1]) if up else (b[1] - a[1]) for a, b in zip(j["Y"][p], j["Y"][p][1:]) if abs(b[1] - (216 if up else 79)) > 0.7) for p in j["who"]); want = 18 if up else 14
    chk(f"{n}: {j['wait']:.1f} s to step in, {j['time']:.1f} s of the way, back steps {back:.2f}", 2.2 < j["wait"] < 4.5 and abs(j["wait"] + j["time"] - want - 2.6) < 1.6 and back < 0.3, j["Y"][j["who"][0]][:3]); chk("  no harm, nobody has fallen off", all(abs(v) < 0.1 for v in j["dmg"].values()) and all(wait(lambda: station(p, e), 2) for p in j["who"]), (j["dmg"], [pos(p) for p in j["who"]])); time.sleep(1.3)
    chk(f"  at the station: the cage stands, the grille is up, the other shaft is empty and shut (≤ {j['most']} displays)", caged(e) and isopen(e) and gone(1 - e) and bars(1 - e) and clean() and j["most"] <= 18, (caged(e), isopen(e), gone(1 - e), bars(1 - e), clean()))
def t_ride():
    print("[ride]"); stage(); lift(); tpp("Cam2", *YARD); good("one, up", journey(True, ("Cam",)), True); time.sleep(1); chk("he walks out of it", not inshaft(step("Cam", CX, 216, CZ + 1, 0, 2.2)), pos("Cam")); tpp("Cam2", CX, 216, CZ); good("two, down", journey(False, BOTH), False)
    good("the second comes at the second second, up", journey(True, ("Cam",), late="Cam2"), True); j = journey(False, BOTH, sneak="Cam2"); good("one of them tries to get off on the way, down", j, False)
    tpp("Cam", CX, 79, CZ); tpp("Cam2", *YARD); time.sleep(0.5); crank("Cam", 0); wait(lambda: sc("#ride") == 1, 2, 0.05); tpp("Cam", *YARD); time.sleep(4.5); chk("everybody has stepped out again: it stays", sc("#ride") == 0 and caged(0) and isopen(0), sc("#ride"))
    tpp("Cam", CX, 79, CZ); tpp("Cam2", CX, 79, CZ + 1.2); time.sleep(0.6); R(f"summon minecraft:item {CX} 80 {CZ} {{Item:{{id:\"minecraft:dirt\",count:1}},Tags:[\"t_it\"],Age:-32768s}}"); crank("Cam", 0); wait(lambda: sc("#ride") == 2, 6, 0.1); time.sleep(3); R("damage Cam2 1 minecraft:generic"); R("effect clear Cam2"); R("kill Cam2"); time.sleep(6); q = pos("Cam2"); chk("one who dies on the way wakes at his fire, not in the shaft", not inshaft(q) and not tag("Cam2", "le.lift"), q); wait(lambda: sc("#ride") == 0, 20, 0.3); time.sleep(1.5); chk("the other has arrived", station("Cam", 1), pos("Cam")); R("kill @e[tag=t_it]"); safe("Cam2")

def kick(p): R(f"kick {p}"); time.sleep(1.5)
def rejoin(p): tv.relaunch(p); r = tv.join(p); time.sleep(5); R(f"gamemode survival {p}"); time.sleep(1); return r
def t_leave():
    print("[leave] out of the game on the ninth second"); stage(); lift(); tpp("Cam", CX - 1, 79, CZ); tpp("Cam2", CX + 1, 79, CZ + 1); time.sleep(0.8); crank("Cam", 0); wait(lambda: sc("#ride") == 2, 6, 0.05); time.sleep(9); q = pos("Cam2"); kick("Cam2"); wait(lambda: sc("#ride") == 0, 20, 0.3); time.sleep(1.5); chk(f"left at y {q[1]:.0f}; the other has arrived", station("Cam", 1), pos("Cam"))
    chk("back in the game", rejoin("Cam2")); chk("he stands at the station above", wait(lambda: station("Cam2", 1), 6), pos("Cam2")); chk("no trace of the ride", wait(clean, 4) and not tag("Cam2", "le.lift") and not riding("Cam2"), (count(CAGE), count(SEAT)))
    tpp("Cam", CX - 1, 216, CZ); tpp("Cam2", CX + 1, 216, CZ + 1); time.sleep(0.8); crank("Cam", 1); wait(lambda: sc("#ride") == 2, 6, 0.05); time.sleep(6); kick("Cam2"); wait(lambda: sc("#ride") == 0, 20, 0.3); tpp("Cam", *HUB); time.sleep(6); rejoin("Cam2"); chk("down, and nobody is there when he is back: he stands below", wait(lambda: station("Cam2", 0), 8), pos("Cam2")); chk("no trace", wait(clean, 4) and not tag("Cam2", "le.lift"), (count(CAGE), count(SEAT))); stage()

def t_crash():
    print("[crash] kill -9 of the server on the way"); stage(); lift(); [tpp(p, CX + d, 79, CZ + 0.5) for p, d in (("Cam", -1), ("Cam2", 1))]; time.sleep(0.8); crank("Cam", 0); wait(lambda: sc("#ride") == 2, 6, 0.05); time.sleep(6); R("save-all flush"); time.sleep(2); y = pos("Cam")[1]
    pid = subprocess.run(["pgrep", "-f", "server-26.3.jar"], capture_output=True, text=True).stdout.split(); [subprocess.run(["kill", "-9", q]) for q in pid if open(f"/proc/{q}/comm").read().startswith("java")]; time.sleep(2); tv.restart(); [R(f"gamemode survival {p}") for p in BOTH]
    chk(f"killed at y {y:.0f}, saved there: both stand at the station above", wait(lambda: all(station(p, 1) for p in BOTH), 10), [pos(p) for p in BOTH]); chk("no trace of the ride", wait(clean, 6) and not any(tag(p, "le.lift") or riding(p) for p in BOTH), (count(CAGE), count(SEAT))); time.sleep(1.5); chk("the cage stands where it was going, its grille is up", caged(1) and isopen(1) and bars(0), (caged(1), isopen(1), bars(0))); stage(); good("and it goes on, down", journey(False, BOTH), False)

def t_pets():
    print("[pets]"); stage(); lift(); tpp("Cam", CX, 79, CZ); time.sleep(1); u = re.search(r"\[I;.*?\]", R("data get entity Cam UUID")).group(0); R(f"summon minecraft:wolf {CX + 1} 79 {CZ + 1} {{Owner:{u},Tags:[\"t_walk\"],PersistenceRequired:1b}}"); R(f"summon minecraft:wolf {CX + 1} 79 -851.5 {{Owner:{u},Sitting:1b,Tags:[\"t_sit\"],PersistenceRequired:1b}}"); R(f"summon minecraft:cat {CX - 2} 79 -855.5 {{Owner:{u},Tags:[\"t_cat\"],PersistenceRequired:1b}}"); time.sleep(0.5); tpp("Cam2", *YARD); crank("Cam", 0); wait(lambda: sc("#ride") == 2, 6, 0.05); wait(lambda: sc("#ride") == 0, 25, 0.3); time.sleep(2)
    w, c, s = (pos(f"@e[tag={t},limit=1]") for t in ("t_walk", "t_cat", "t_sit")); chk("the wolf in the cage and the cat by the winch are above with him", all(len(q) == 3 and abs(q[1] - 216) < 2 for q in (w, c)), (w, c)); chk("the one who sits stays below", len(s) == 3 and s[1] < 82, s); tpp("Cam", CX, 216, CZ); time.sleep(0.5); crank("Cam", 1); wait(lambda: sc("#ride") == 2, 6, 0.05); wait(lambda: sc("#ride") == 0, 25, 0.3); time.sleep(2); w = pos("@e[tag=t_walk,limit=1]"); chk("and down again", len(w) == 3 and w[1] < 82, w); [R(f"kill @e[tag={t}]") for t in ("t_walk", "t_sit", "t_cat")]

def t_call():
    print("[call]"); stage(); lift(1); tpp("Cam", *OUT[0]); tpp("Cam2", *OUT[1]); time.sleep(2.5); chk("the cage is above: the shaft below is empty and shut", gone(0) and bars(0) and isopen(1)); t0 = time.time(); every(lambda p: winch(p, 0 if p == "Cam" else 1)); chk("both winches at once: one call", wait(lambda: sc("#ride") == 3, 2, 0.05) and sc("#cage") == 0, (sc("#ride"), sc("#cage"))); chk("above it is gone at once, the grille is down", wait(lambda: gone(1) and bars(1), 2, 0.1)); t1 = time.time()
    winch("Cam2", 1); time.sleep(0.4); chk("a call during the way is silent", sc("#cage") == 0 and sc("#ride") == 3); r = wait(lambda: sc("#ride") == 0, 12, 0.1); d = time.time() - t0; time.sleep(0.4); chk(f"below after {d:.0f} s: the cage, the grille up", r and 6 < d < 12 and caged(0) and isopen(0), (d, caged(0), isopen(0))); winch("Cam", 0); time.sleep(0.6); chk("it is here already: the winch is silent", sc("#ride") == 0)
    tpp("Cam2", CX, 79, CZ); time.sleep(1); winch("Cam", 0); tpp("Cam", *OUT[1]); time.sleep(2); winch("Cam", 1); chk("a call from above", wait(lambda: sc("#ride") == 3, 2, 0.05), (pos("Cam"), sc("#ride"))); time.sleep(1); chk("called away from under somebody: he stands before the grille", not inshaft(pos("Cam2")), pos("Cam2")); wait(lambda: sc("#ride") == 0, 12, 0.2)
def t_late():
    print("[late]"); stage(); lift(); tpp("Cam2", *YARD); good("one goes up alone", journey(True, ("Cam",)), True); chk("the other calls it down", winch("Cam2", 0) and wait(lambda: sc("#ride") == 3, 2, 0.05)); wait(lambda: sc("#ride") == 0, 12, 0.2); time.sleep(1); chk("the first is not dragged along", station("Cam", 1), pos("Cam")); good("and comes after him", journey(True, ("Cam2",)), True); chk("both are above", station("Cam", 1) and station("Cam2", 1))

def beyond(q): return q[2] < AX - 0.2
def t_bypass():
    print("[bypass] the gate on the crest is shut"); stage(); lift(1); R('function last_ember:gate/close {id:"wall_gates"}'); time.sleep(2); G = -867.7; tc.setc(1, 3, 6, "Cam"); safe("Cam"); X = WP.TOWER; chk("on foot: the grille holds", not beyond(step("Cam", CX, 216, G, 180, 2.5)), pos("Cam")); LANDED[0] = 0
    for n, a, t in (("through the grille", (CX, 216, G), (CX, 218, -885)), ("high through the grille", (CX, 216, G), (CX, 220.5, -873)), ("from the southern half over the tower", (CX, 216, -851.5), (CX, 262, -880)), ("beside the tower", (X[0] - 2.5, 216, -855.5), (X[0] - 2.5, 246, -885)), ("over the rampart", (-600.5, 216, -855.5), (-600.5, 240, -885)), ("from the roof", (CX, X_ROOF, -863.5), (CX, X_ROOF + 9, -880))):
        q = pearl("Cam", *a, *t); chk(f"a pearl {n}: this side ({q[0]:.1f} {q[1]:.1f} {q[2]:.1f})", not beyond(q), q)
    chk(f"the pearls did fly and land ({LANDED[0]} of 6)", LANDED[0] == 6, LANDED[0])
    for n, a, t in (("at the grille", (CX, 216, G), (CX, 217.6, -885)), ("on the crest over the rampart", (-600.5, 216, -857.5), (-600.5, 221, -885)), ("from the roof", (CX, X_ROOF, -863.5), (CX, X_ROOF + 2, -885))): q = blink("Cam", *a, *t); chk(f"the staff {n}: this side", not beyond(q), q)
    for n, a in (("the roof of the tower", (CX, X_ROOF, -864.5)), ("the rampart", (-600.5, 216, -864.5)), ("the crest beside the tower", (X[2] + 3.5, 216, -864.5))):
        tpp("Cam", *a, 180); time.sleep(0.4); acts("Cam", "!jump_on", "!fwd_on"); time.sleep(3.2); acts("Cam", "!fwd_off", "!jump_off"); q = pos("Cam"); chk(f"jumping north from {n}: this side", not beyond(q), q)
    stage(); R("item replace entity Cam armor.chest with minecraft:elytra"); R(f"tp Cam {CX} 326 -858 180 0"); time.sleep(0.2); acts("Cam", "!jump_on"); time.sleep(0.2); acts("Cam", "!jump_off", "!fwd_on"); far = min(pos("Cam")[2] for _ in range(24) if not time.sleep(0.25)); acts("Cam", "!fwd_off"); chk("over the end of the world: back on this side", far > AX - 2 and not beyond(pos("Cam")), (far, pos("Cam"))); R("clear Cam"); R("item replace entity Cam armor.chest with minecraft:air")
    for n, z0, z1 in (("from the south", -867.0, -873.0), ("from the north", -873.0, -867.0)): R("scoreboard players set Cam le.bside %d" % (6 if z0 < AX else 7)); tpp("Cam", CX, 330, z0); time.sleep(0.4); tpp("Cam", CX, 330, z1); time.sleep(1.4); q = pos("Cam"); chk(f"over the gap at y 330 {n}: sent back ({q[2]:.1f})", (q[2] - AX) * (z0 - AX) > 0, q)
    safe("Cam")
def t_chorus():
    print("[chorus] at the grille on the crest, shut, then open"); stage(); lift(1); R('function last_ember:gate/close {id:"wall_gates"}'); time.sleep(2); L = chorus("Cam", CX, 216, -868.2, 14); chk("shut, 14 times: never beyond", not any(beyond(q) for q in L), [q for q in L if beyond(q)]); L = chorus("Cam2", -600.5, 216, -868.0, 8); chk("at the rampart, 8 times: never beyond", not any(beyond(q) for q in L), [q for q in L if beyond(q)])
X_ROOF = 230

def t_crest():
    print("[crest]"); stage(); fresh(1); tpp("Cam", CX, 216, -868); time.sleep(3); chk("before the end of chapter II the gate is a grille", block(-560, 217, AX, "iron_bars") or block(-560, 217, AX, "barrier")); R('function last_ember:gate/open {id:"wall_gates"}'); chk("opened: the passage", wait(lambda: all(block(x, y, AX, "air") for x in range(-562, -558) for y in (216, 217)), 4)); q = step("Cam", CX, 216, -868, 180, 3.5); chk("on foot through the northern door", q[2] < -875, q); q = step("Cam", CX, 216, -874, 0, 2); chk("and back", q[2] > AX, q)
    x, y, z = W["plate"]; t = R(f"data get block {x} {y} {z} front_text.messages"); chk("the plate at the northern door", all(w in t for w in ("Отсюда уходили все.", "Отсюда не вернулся", "никто.")), t); R("time set 18000"); time.sleep(1.5); n = 0
    for i, w in enumerate(W["towers"]): d = w["deck"]; tpp("Cam", *d); time.sleep(2.5); q = pos("Cam"); n += abs(q[1] - d[1]) < 1.1
    chk("four towers: one can stand on every top", n == 4, n); R("time set 6000"); R('function last_ember:gate/close {id:"wall_gates"}')

def t_title():
    print("[title]"); stage(); fresh(2); [R(f"tag {p} remove le.wallseen") for p in BOTH]; tpp("Cam2", CX, 216, -858.5); q = (CX, 216, -877.5); tpp("Cam", *q, 180); chk("beyond the door: he has seen it", wait(lambda: tag("Cam", "le.wallseen"), 2, 0.05), q); a = [sc("Cam", "le.wlq")]; [a.append(sc("Cam", "le.wlq")) for _ in range(6) if not time.sleep(0.5)]; chk("two seconds of silence, then the title", a[0] >= 6 and a[-1] <= 0, a)
    time.sleep(1); st("Cam", 0, "le.wlq"); step("Cam", CX, 216, -868, 180, 2.5); time.sleep(1); chk("the second time nothing", sc("Cam", "le.wlq") == 0); chk("the other, inside, has not", not tag("Cam2", "le.wallseen")); R("gamemode spectator Cam2"); tpp("Cam2", CX, 217, -878); time.sleep(1.5); chk("a spectator does not count", not tag("Cam2", "le.wallseen")); R("gamemode survival Cam2"); chk("later he too, for himself", wait(lambda: tag("Cam2", "le.wallseen"), 3)); L = [(p, e) for p in BOTH for e in ("blindness", "darkness", "slowness") if tv.fx(p, e)]; chk("nothing takes the control away", not L, L)

F = W["flights"]; LZ = WP.LZ
def t_descent():
    print("[descent] down the ladders by the client"); stage(); fresh(2); st("#torn", 0); time.sleep(1.5); Q = []
    for i, (x, t, b) in enumerate(F):
        n = sum(block(x, y, LZ, "ladder") for y in range(b, t)); Q.append(n); solid = sum(block(x, y, LZ + 1, "air") for y in range(b, t)); chk(f"flight {i + 1}, {t} -> {b}: {n} rungs on a wall", n >= t - b - 1 and solid == 0, (n, solid))
    for i, (x, t, b) in enumerate(F): R(f"tp Cam {x + 0.5} {t - 1.2} {LZ + 0.5} 0 20"); wait(lambda: abs(pos("Cam")[1] - b) < 0.1, 12, 0.3); q = pos("Cam"); chk(f"down flight {i + 1}: he stands at {q[1]:.1f}", abs(q[1] - b) < 1.05 and hp("Cam") > 15, (q, hp("Cam")))

def t_fall():
    print("[fall] all five peoples, full health, no help"); 
    for race in range(1, 6):
        stage(("Cam",), race); R("effect clear Cam"); out = []
        if race == 1: fresh(2); st("#torn", 1); time.sleep(1.5); R("effect clear Cam")
        for i, part in ((0, 1.0), (3, 1.0), (3, 0.5), (6, 1.0)):
            x, t, b = F[i]; heal("Cam"); time.sleep(0.8); h0 = hp("Cam"); y = min(b + (t - b) * part, t - 3.1);      # from the top: off the ladder right under the landing above (an elf is 1.98 tall), no higher can one let go
            R(f"tp Cam {x + 0.5} {y:.2f} {LZ - 0.6} 0 0"); time.sleep(2.6); q = pos("Cam"); h = hp("Cam"); out.append((i + 1, part, round(h0, 1), round(h, 1), round(q[1], 1), round(q[0], 1), round(q[2], 1))); 
            if not (h > 0 and abs(q[1] - b) < 1.1): break
        chk(f"people {race}: alive on the landing of his flight {out}", len(out) == 4 and all(o[3] > 0 for o in out) and all(abs(o[4] - F[o[0] - 1][2]) < 1.1 for o in out), out)
    stage(("Cam",))

KEYS = (("away, back to it", 0, "!back_on"), ("away, facing out", 180, "!fwd_on"), ("west", 90, "!fwd_on"), ("east", -90, "!fwd_on"))
def t_fall_keys():
    print("[fall_keys] he lets go of the ladder with a key held: seven flights with a landing below"); stage(); fresh(2); st("#torn", 0); [R(f"effect clear {p}") for p in BOTH]; N = {}; RX = WP.RAIL
    def one(p, i):
        x, t, b = F[i]; out = []
        for part, y in (("top", t - 3.1), ("middle", (t + b) / 2), ("bottom", b + 4.0)):
            for name, yaw, k in KEYS:
                heal(p); R(f"tp {p} {x + 0.5} {y:.2f} {LZ + 0.5} {yaw} 0"); time.sleep(0.25); acts(p, k); T = []; t0 = time.time()
                while time.time() - t0 < 6 and not (len(T) > 6 and max(abs(T[-1][j] - T[-k][j]) for j in range(3) for k in range(2, 7)) < 0.02): T.append(pos(p)); time.sleep(0.1)      # till he stands
                acts(p, k.replace("_on", "_off")); q = pos(p); h = hp(p); good_ = h > 0 and (abs(q[1] - b) < 1.1 or abs(q[1] - t) < 0.6 and q[2] > RX[1] + 1);      # or he climbed out on the landing he came from: a key into the rim of the hatch lifts him
                out.append(good_)
                if not good_: over = next((c for c in T if c[0] < RX[0] + 0.7 or c[0] > RX[2] + 0.3 or c[2] < RX[1] + 0.7), None); print(f"        flight {i + 1}, {part}, {name}: ends at {q[0]:.1f} {q[1]:.1f} {q[2]:.1f}, health {h:.0f}; over the edge " + (f"{over[1] - b:.1f} above the landing" if over else "-"), flush=True)
                R(f"tp {p} {x + 0.5} {b} {LZ - 1} 0 0"); time.sleep(0.2)
        N[i] = out
    every(lambda p: [one(p, i) for i in range(BOTH.index(p), 7, 2)])
    for i, out in sorted(N.items()): chk(f"flight {i + 1}: {sum(out)} of {len(out)} on his landing, alive", all(out), out)
    print(f"    in all {sum(map(sum, N.values()))} of {7 * 12}"); stage()

def t_tall():
    print("[tall] the tallest (elf) and the widest (ashborn, a human's size) on the descent: every hatch entered from its landing, every landing left and reached")
    for race in (2, 5):
        stage(("Cam",), race); fresh(2); st("#torn", 0); tpp("Cam", F[0][0] + 2.0, 216, LZ + 0.5, 90); time.sleep(0.6); out = []; tries = []
        for i, (x, t, b) in enumerate(F):                                      # over the hatch, down, to the next one
            nx = x + 0.5; r = d = False                                       # along the landing over the hatch, 0.4 from its near edge: a ladder has a rim of 3/16, on it one stands
            for k in range(4):
                tpp("Cam", nx + (1.5 if x == F[0][0] else -1.5), t, LZ + 0.4, 90 if x == F[0][0] else -90); time.sleep(0.2); acts("Cam", "!sneak_on" if k else "!sneak_off", "!fwd_on"); wait(lambda: abs(pos("Cam")[0] - nx) < 0.45 or pos("Cam")[1] < t - 0.4, 4, 0.02); acts("Cam", "!fwd_off", "!sneak_off"); time.sleep(0.6); q = pos("Cam"); r = q[1] < t - 0.4
                if r: break
            d = r and wait(lambda: abs(pos("Cam")[1] - b) < 0.1, 10, 0.2); tries.append(k + 1); out.append(bool(r and d))
            if not d: print("        down, flight", i + 1, pos("Cam")); tpp("Cam", nx, b, LZ + 0.5)
        chk(f"people {race}: down all eight flights, passes over the hatch till he is in it: {tries}", all(out), out); out = []; st("#torn", 0)
        for i in range(7, -1, -1):
            x, t, b = F[i]; tpp("Cam", x + 0.5, b, LZ + 0.4, 0); time.sleep(0.3); acts("Cam", "!fwd_on"); u = wait(lambda: pos("Cam")[1] >= t - 0.05, 14, 0.05); R(f"rotate Cam {90 if i % 2 else -90} 0"); s = wait(lambda: abs(pos("Cam")[0] - x - 0.5) > 0.9 and abs(pos("Cam")[1] - t) < 0.1, 4, 0.05); acts("Cam", "!fwd_off"); out.append(bool(u and s))
            if not (u and s): print("        up, flight", i + 1, pos("Cam"))
        chk(f"people {race}: up all eight, off the ladder on every landing", all(out), out)
    stage()

def t_beds():
    print("[beds] slept in for real, back when nobody is near"); stage(); fresh(1); L = P["beds"]; whole = lambda q: block(*q, "straw_bed[part=foot,facing=east]") and block(q[0] + 1, *q[1:], "straw_bed[part=head,facing=east]"); chk("eight beds of straw", len(L) == 8 and all(whole(q) for q in L), len(L)); R("time set 14000"); R("gamerule advance_time true"); U = list(zip(BOTH, (L[0], L[1])))
    for p, q in U: tpp(p, q[0] - 0.6, 79, q[2] + 0.5, -90, 50); time.sleep(0.6); acts(p, "!use")
    lie = [wait(lambda: "sleeping_pos" in R(f"data get entity {p}"), 5, 0.2) for p, _ in U]; chk("both lie down", all(lie), lie); gone_ = wait(lambda: not any(whole(q) for _, q in U), 20, 0.3); chk("the morning: the straw is used up (vanilla)", bool(gone_) and "sleeping_pos" not in R("data get entity Cam")); R("gamerule advance_time false"); R("time set 6000"); time.sleep(3); chk("while somebody is by, nothing appears before his eyes", not any(whole(q) for _, q in U)); tpp("Cam2", -600.5, 79, -800.5); time.sleep(2.5); chk("the other is still by: nothing", not any(whole(q) for _, q in U)); tpp("Cam", -600.5, 79, -798.5); chk("both are gone: the beds are made", bool(wait(lambda: all(whole(q) for q in L), 4, 0.2)), [whole(q) for q in L]); chk("no straw lies about", count('@e[type=minecraft:item,x=-505,y=79,z=-814,distance=..20]') == 0)
    for p, q in U[:1]: tpp(p, q[0] - 0.6, 79, q[2] + 0.5, -90, 50); R("time set 14000"); time.sleep(1); acts(p, "!use"); chk("one can sleep in a made bed", bool(wait(lambda: "sleeping_pos" in R(f"data get entity {p}"), 5, 0.2))); acts(p, "!sneak_on"); acts(p, "!sneak_off"); tpp(p, *YARD); R("time set 6000")

FOOT = (F[7][0] + 0.5, 79, LZ - 1.5)
def torn(): return not block(F[7][0], 80, LZ, "ladder")
def t_torn():
    print("[torn]"); stage(); fresh(2); chk("whole at first", not torn() and all(block(F[7][0], y, LZ, "ladder") for y in range(79, 95))); tpp("Cam2", F[7][0] + 0.5, 88, LZ + 0.5); acts("Cam2", "!sneak_on"); tpp("Cam", *FOOT); time.sleep(5); chk("somebody hangs on the last flight: it holds", not torn() and 80 < pos("Cam2")[1] < 95, pos("Cam2")); acts("Cam2", "!sneak_off"); tpp("Cam2", F[6][0] + 0.5, 105, LZ + 0.5); R("effect give Cam2 minecraft:slow_falling 5 0 true"); h = hp("Cam")
    chk("the second is a flight higher, the first at the foot: it breaks", wait(torn, 9, 0.2) and sc("#torn") == 1, (sc("#torn"), sc("#tt"))); time.sleep(2); chk("no harm, the boards on their way are gone", hp("Cam") == h and count("@e[type=minecraft:block_display,tag=le.wlfx]") == 0, (hp("Cam"), h, count("@e[tag=le.wlfx]"))); low = min(y for y in range(79, 97) if block(F[7][0], y, LZ, "ladder")); chk(f"the lowest rung is at {low}: four blocks over the drift", low == 83, low); safe("Cam2")
    R("effect clear Cam2"); heal("Cam2"); time.sleep(0.6); h = hp("Cam2"); tpp("Cam2", F[7][0] + 0.5, 92, LZ + 0.5, 0); time.sleep(5); q = pos("Cam2"); chk(f"the last jump is safe ({h} -> {hp('Cam2')})", q[1] < 81 and hp("Cam2") >= h - 4, (q, hp("Cam2"))); safe("Cam2")
    tpp("Cam", F[7][0] + 0.5, 79, LZ - 0.4, 0); time.sleep(0.5); acts("Cam", "!jump_on", "!fwd_on"); top = max(pos("Cam")[1] for _ in range(20) if not time.sleep(0.2)); acts("Cam", "!fwd_off", "!jump_off"); chk(f"nobody gets back up on foot (highest {top:.1f})", top < 82.5, top)
    print("   a restart in the very moment"); st("#torn", 0); R("data modify storage last_ember:wall torn set value 0"); time.sleep(2.2); chk("whole again (test)", not torn()); tpp("Cam", *FOOT); tpp("Cam2", F[6][0] + 0.5, 96, LZ - 1); wait(lambda: sc("#tt") >= 6 or sc("#torn") == 1, 6, 0.05); tv.restart(); stage(); tpp("Cam", *FOOT); tpp("Cam2", F[6][0] + 0.5, 96, LZ - 1); chk("one state after it: it breaks, nobody is stuck", wait(lambda: torn() and sc("#torn") == 1, 12) and count("@e[tag=le.wlfx]") <= 5); time.sleep(3); chk("nothing hangs in the air", count("@e[tag=le.wlfx]") == 0); chk("kept", "1" in R("data get storage last_ember:wall torn").split(":")[-1])

def t_whisper():
    print("[whisper]"); stage(); fresh(1); x, y, z, _ = W["shapes"][5]; tpp("Cam", x + 0.5, 79, z + 5.5); tpp("Cam2", x + 0.5 + 45, 79, z + 9.5); [R(f"scoreboard players reset {p} le.wlw") for p in BOTH]; time.sleep(4); chk("by day it is silent", tc.score("Cam", "le.wlw") in (None, 0), tc.score("Cam", "le.wlw")); R("time set 18000"); r = wait(lambda: 24 <= sc("Cam", "le.wlw") <= 45, 5, 0.2); a = sc("Cam", "le.wlw"); chk(f"by night beside a frozen one: a whisper, the next in {a} s", r, a); time.sleep(3); chk("it counts the seconds", sc("Cam", "le.wlw") < a); chk("the other, 45 away, has none", tc.score("Cam2", "le.wlw") in (None, 0), tc.score("Cam2", "le.wlw")); R("time set 6000")
    tpp("Cam", W["shapes"][-1][0] + 0.5, 90, -898.5); R("scoreboard players reset Cam le.wlw"); R("time set 18000"); a = wait(lambda: (tc.score("Cam", "le.wlw") or 0) >= 24, 5, 0.2); chk("in the north, before the third one: a whisper", bool(a), tc.score("Cam", "le.wlw")); R("time set 6000"); tpp("Cam", *HUB)

def lits(): return [block(x, y, z, "soul_campfire[lit=true]" if s else "campfire[lit=true]") for x, y, z, s in P["braziers"]]
def t_fade():
    print("[fade]"); stage(); lift(); [tpp(p, *YARD) for p in BOTH]; time.sleep(3); chk("seven braziers burn", all(lits()), lits()); R("function last_ember:post/fade"); time.sleep(3); b = P["braziers"]; near = [math.dist(YARD, q[:3]) < 24 for q in b]; chk("somebody in the yard: what is near him does not change before his eyes", all(v for v, n in zip(lits(), near) if n), lits())
    go = lambda: [tpp(p, -592.5, 88, -870.5 + 40) for p in BOTH]
    for q in ((-618.5, 89, -845.5), (-502.5, 89, -783.5), (-502.5, 89, -845.5), (-618.5, 89, -783.5)): [tpp(p, *q) for p in BOTH]; time.sleep(4.5)
    [tpp(p, -560.5, 100, -752.5) for p in BOTH]; [R(f"gamemode spectator {p}") for p in BOTH]; time.sleep(3); [R(f"gamemode survival {p}") for p in BOTH]; tpp("Cam", -618.5, 89, -783.5); tpp("Cam2", -618.5, 89, -781.5); time.sleep(4)
    n = {i: count(who(i)) for i in PEOPLE}; chk("Knut and Bruno are left, the others are gone", all(v == (1 if i in ("knut", "bruno") else 0) for i, v in n.items()), n); chk("their click boxes too", count("@e[type=minecraft:interaction,tag=le.ptalk]") == 2, count("@e[type=minecraft:interaction,tag=le.ptalk]")); L = lits(); chk("the braziers are out but the blue one", all(v == bool(q[3]) for v, q in zip(L, b)), L)
    tpp("Cam", *P["chapel"]); time.sleep(2); pl = P["fade_plates"]; T = [R("data get block %d %d %d front_text.messages" % tuple(q)) for q in pl]; chk("four new plates and a blank one", all(a in t for a, t in zip(("Асгерд", "Ульф", "Сигрид", "Эгиль"), T)) and len(T) == 5 and "ш" not in T[4], T); says("Bruno", ask("Cam", "bruno", d=1.8), "bruno_faded"); chk("the cage is open still", isopen(0)); R("tag Cam remove le.pm_knut2"); pay("Cam", 12); buy("Cam", 0, 2); chk("Knut trades, his new greeting", have("Cam", "minecraft:rabbit_stew") == 2 and tag("Cam", "le.pm_knut2")); R('function last_ember:trader/reset {id:"%s"}' % PD.TRADER)
    f = W["fade_at"]; g = []
    for k, (x, y, z) in enumerate(f): tpp("Cam", x + 10, 79 if False else 100, z - 45); R("effect give Cam minecraft:levitation 5 255 true"); g.append(bool(wait(lambda: sc(f"#claws{k + 1}") == 1, 7)))
    chk("four areas of deeper grooves on the northern face", all(g), g); R("effect clear Cam minecraft:levitation"); tpp("Cam", -618.5, 89, -783.5); R("function last_ember:post/unfade"); [tpp(p, -618.5, 89, -783.5) for p in BOTH]; time.sleep(4); tpp("Cam", -502.5, 89, -783.5); tpp("Cam2", -502.5, 89, -781.5); time.sleep(5); chk("back: everybody, every fire", all(count(who(i)) == 1 for i in PEOPLE) and all(lits()), ({i: count(who(i)) for i in PEOPLE}, lits())); chk("the wall of the chapel as before", not block(*pl[0], "spruce_wall_sign")); g = []
    for k, (x, y, z) in enumerate(f): tpp("Cam", x + 10, 100, z - 45); R("effect give Cam minecraft:levitation 5 255 true"); g.append(bool(wait(lambda: sc(f"#claws{k + 1}") == 0, 7)))
    chk("the grooves are gone", all(g), g); R("effect clear Cam minecraft:levitation"); fresh(1); tpp("Cam", *YARD); time.sleep(3); r = offline("wall_check.py", "post_check.py"); chk("the blocks are as they were built", all(c == 0 for c, _ in r), r)

def t_zones():
    print("[zones]"); stage(); lift(1); gm = lambda g: passed(f"execute if entity @a[name=Cam,gamemode={g}]")
    for n, q, g in (("the yard", YARD, "adventure"), ("the top of the keep", P["keep_top"], "adventure"), ("the cage above", (CX, 216, CZ), "adventure"), ("the crest", (-600.5, 216, -855.5), "adventure"), ("the plain before the Post", (-650.5, 79, -740.5), "survival")): tpp("Cam", *q); chk(f"{n}: {g}", wait(lambda: gm(g), 4), pos("Cam"))
    tpp("Cam", *YARD); time.sleep(1); R(f'summon minecraft:zombie {YARD[0] + 6} 79 {YARD[2] + 8} {{Tags:["t_z"],Silent:1b}}'); time.sleep(2.6); chk("no monsters in the Post", count("@e[tag=t_z]") == 0); chk("not a calm zone", not tag("Cam", "le.zf.calm")); tpp("Cam", CX, 216, -858.5); time.sleep(1); chk("the shaft and the tower: no blink, no chorus", tag("Cam", "le.zf.no_blink") and tag("Cam", "le.zf.no_chorus"))

def t_restart():
    print("[restart]"); stage(); lift(1); st("#torn", 1); R("data modify storage last_ember:wall torn set value 1"); tpp("Cam", *OUT[1]); time.sleep(2); tv.restart(); stage(); tpp("Cam", *OUT[1]); tpp("Cam2", -560.5, 79, -822.5); time.sleep(5); chk("the cage above, free, the grille up", sc("#lift") == 1 and sc("#cage") == 1 and caged(1) and isopen(1) and bars(0) and gone(0)); chk("the last flight broken", sc("#torn") == 1); n = {i: count(who(i)) for i in PEOPLE}; chk("the people, each once", all(v == 1 for v in n.values()), n); c = [count(f"@e[type=minecraft:interaction,tag=le.wl_{t}]") for t in ("crank1", "call0", "call1")]; chk("the click boxes, each once", c == [1, 1, 1] and count("@e[type=minecraft:interaction,tag=le.ptalk]") == 7, c); good("it goes down", journey(False, ("Cam",)), False); fresh(1)

def profile(sec=0):
    import glob, zipfile
    d = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(d)); R("perf start"); wait(lambda: set(glob.glob(d)) - old, 30, 1); time.sleep(2); z = max(set(glob.glob(d)) - old, key=os.path.getmtime); t = zipfile.ZipFile(z).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]
    ms = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1)); s, deep = 0.0, 99                       # the outermost lines of ours: a function with everything under it
    for l in t.splitlines():
        m = re.match(r"\[(\d+)\].*?function last_ember:(\S+?)\(\d+/\d+\) - [\d.]+%/([\d.]+)%", l)
        if re.match(r"\[(\d+)\]", l) and int(l[1:3]) <= deep: deep = 99
        if m and deep == 99 and re.match(r"(post|wall)/", m.group(2)): s += float(m.group(3)); deep = int(m.group(1))
    return round(s / 100 * ms, 4)
def t_perf():
    print("[perf] the share of the task, ms per tick (the clients draw at 640x360)"); stage(); lift(); med = lambda n=3: sorted(profile() for _ in range(n))[n // 2]
    for n, a, b, most in (("the Refuge", HUB, (8.5, 103, 4.5), 0.01), ("Р1, the Dale", (-400.5, 140, 60.5), (-398.5, 140, 60.5), 0.01), ("Р2, the valley", (-915.5, 84, -30.5), (-913.5, 84, -30.5), 0.01), ("the yard of the Post", YARD, (-560.5, 79, -822.5), 0.08), ("the descent, the seventh landing and the foot", (F[6][0] + 0.5, 96, LZ - 1), (-560.5, 79, -899.5), 0.04), ("the Silence at the bonfire 24", (-560.5, 79, -912.5), (-556.5, 79, -912.5), 0.04)):
        tpp("Cam", *a); tpp("Cam2", *b); time.sleep(12); v = med(); chk(f"{n}: {v} (at most {most})", 0 <= v <= most, v)
    [tpp(p, CX + d, 79, CZ + 0.5) for p, d in (("Cam", -1), ("Cam2", 1))]; time.sleep(3); V = []
    for k in range(4): s = k % 2; [tpp(p, CX + d, (79, 216)[s], CZ + 0.5) for p, d in (("Cam", -1), ("Cam2", 1))]; time.sleep(1); crank("Cam", s); wait(lambda: sc("#ride") == 2, 6, 0.05); V.append(profile()); wait(lambda: sc("#ride") == 0, 25, 0.3); time.sleep(2)
    v = sorted(V)[len(V) // 2]; chk(f"the ride of two: {v} {V} (at most 0.25)", 0 < v <= 0.25, V)
ALL = "build road fire people talk map names trade stew smith lock open ride leave crash pets call late bypass crest title descent fall fall_keys tall torn whisper beds chorus fade zones restart perf".split()
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL:
        t1 = time.time(); globals()["t_" + k](); print(f"   ({time.time() - t1:.0f} s)", flush=True)
    R("tick rate 20"); R("time set 6000"); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
