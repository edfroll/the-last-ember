#!/usr/bin/env python3
"""T-047 section 9, T-053 section 2: chapter II from its first step to its end, right after tools/test_chapter1.py on the same world (chapter I is over,
its things lie on Altar I), Cam (the Bearer of the Ember) and Cam2.
  before     chapter I over, the places of Р2 as new, the west pass open, the mist and the gate shut; the Advisor waits in Р2; the Call leads to the
             nearest thing nobody has found (it is asked again before each of the four, and after them it leads to Altar II)
  drop       the Eyrie: the drip fills the bowl, a wave of phantoms, a real click (only the clock of the drip is moved on)
  stone      the Black Lake: a real click on the flat stone at the bottom of the caves; the weight is on who took it
  anchor     the Harbor: four chains by two clients with real clicks, the drowned awake, the anchor sits down, the relic by a click
  shell      the Isle: the mist opens to the Drop; the keeper beaten by thrown tridents of two clients (no /damage), the Shell by a click
  chalice    the Advisor on the platform; four things laid by hand; Cam2 has left; the event; #chapters 2, tier 2 of Cam, and of Cam2 who comes later
  fade       the hooks of the valley, the lake, the harbor, the isle; the biomes; the fires out but 13 and 22; the gate open by the hook
  advisor    his words after chapter II, in the Grove
  board      no contract of Р3: #open_r3 shows nothing new and breaks nothing
  chapter1   chapter I still faded, its places not begun anew
  post       T-056: from the gate of the Watch to the Black Post; the commander opens the cage to the Bearer; both ride up by a real click, go out
             through the gate on the crest and come down to the bonfire 24, which the Bearer lights
  restart    the server and both clients again: the same state, nothing twice
  back       (only when asked by name) the chapter undone, for the tests that follow
Usage: python3 tools/test_chapter2.py [sections]    (all but `back` by default, in this order; the output is long: into a file)"""
import importlib.util, math, os, re, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
I, C = load("test_isle"), load("test_chalice"); E, B, H, O = load("test_eyrie"), load("test_black_water"), load("test_harbor"), load("test_chapter1"); R, tc, tv, wait, count, tpp, look, passed, pos, have = I.R, I.tc, I.tv, I.wait, I.count, I.tpp, I.look, I.passed, I.pos, I.have; BOTH = I.BOTH; ok = bad = 0
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def slots(p): return [i for i in range(36) if passed(f"execute if items entity {p} container.{i} {I.KEY}")]
def mine(p, k):
    """the thing k, which p already carries, into the hand: moved, not given"""
    for i in slots(p):
        if k in R(f"data get entity {p} Inventory[{{Slot:{i}b}}].components"):
            if i:      # swapped with what the hand holds
                R(f"item replace entity {p} container.30 from entity {p} hotbar.0"); R(f"item replace entity {p} hotbar.0 from entity {p} container.{i}"); R(f"item replace entity {p} container.{i} from entity {p} container.30"); R(f"item replace entity {p} container.30 with minecraft:air")
            return True
    return False
def lay(p, k):
    n = C.fill(); r = mine(p, k); C.face(p, k)
    for _ in range(4):
        tc.act(p, "!use")
        if wait(lambda: C.fill() != n, 1.2, 0.1): return r
    return False
def kit(p):
    if have(p, I.KEY) and passed(f"execute if items entity {p} hotbar.0 {I.KEY}"): R(f"item replace entity {p} container.20 from entity {p} hotbar.0")      # the thing he carries goes into the bag
    for s, i in (("head", "helmet"), ("chest", "chestplate"), ("legs", "leggings"), ("feet", "boots")): R(f'item replace entity {p} armor.{s} with minecraft:diamond_{i}[enchantments={{"minecraft:protection":3}}]')
    R(f'item replace entity {p} hotbar.0 with minecraft:trident[enchantments={{"minecraft:loyalty":3,"minecraft:impaling":3}}]')
def fight(p, stop, low):
    """stands away from the keeper, looks at him, throws; when hurt eats a golden apple (its effects by command)"""
    a = 0 if p == "Cam" else math.pi
    while not stop():
        try:
            h = tc.hp(p); low[p] = min(low.get(p, 20), h or 0)
            if (h or 0) <= 8: low[p + "+"] = low.get(p + "+", 0) + 1; R(f"effect give {p} minecraft:regeneration 5 1"); R(f"effect give {p} minecraft:absorption 120 0")
            b = pos(I.B1); q = (I.MID[0] + 6 * math.cos(a), 43, I.MID[2] + 6 * math.sin(a))
            if math.dist(q, b) < 3: a += 1.5; continue
            tpp(p, *q); look(p, b[0], b[1] + 0.9, b[2]); tc.act(p, "!use_on"); time.sleep(0.75); b = pos(I.B1); look(p, b[0], b[1] + 0.9, b[2]); time.sleep(0.15); tc.act(p, "!use_off"); a += 0.35; wait(lambda: have(p, "minecraft:trident") > 0 or stop(), 6, 0.2)
        except Exception: time.sleep(0.2)
    tc.act(p, "!use_off")

KEYS = ("drop_source", "stone_black_water", "anchor_drowned", "shell_sea_gods"); SRC = {f[0]: tuple(int(v) for v in f[2].split(",")[:3]) for f in (l.split("#")[0].split() for l in open(os.path.join(ROOT, "altars/keys.txt"), encoding="utf-8")) if len(f) > 2 and f[1] == "2"}
FIRES, KEPT = (12, 14, 15, 16, 17, 18, 19, 20, 21), (13, 22); LATER = []
def sto(q): return R(f"data get storage last_ember:{q}")
def got(k): return "got: 1b" in sto(f"keys k.{k}")
def call():
    """the Call as the Bearer: where the sparks fly, and where they should"""
    R("scoreboard players set #cur le.alt 2"); R("execute as Cam at @s run function last_ember:altar/gen/call_target"); p = pos("Cam"); left = [k for k in KEYS if not got(k)]
    k = min(left, key=lambda k: (SRC[k][0] - math.floor(p[0])) ** 2 + (SRC[k][2] - math.floor(p[2])) ** 2) if left else None; w = (SRC[k][0], SRC[k][2]) if k else (-958, -191); return (I.sc("#tx", "le.alt"), I.sc("#tz", "le.alt")) == w, k or "Altar II", (I.sc("#tx", "le.alt"), I.sc("#tz", "le.alt")), w
def called(): a = call(); chk(f"the Call: to {a[1]}", a[0], a)
def well(*who):
    for p in who or BOTH: [R(f"effect give {p} minecraft:{e} infinite {a} true") for e, a in (("resistance", 4), ("saturation", 0), ("water_breathing", 0), ("regeneration", 2))]; R(f"gamemode survival {p}"); [tc.act(p, a) for a in ("!sneak_off", "!fwd_off", "!use_off")]
def bag(p): return sum(have(p, I.KEY + '[custom_data~{le_key:"%s"}]' % k) for k in KEYS)
def once():
    """what must stand once: the clicks of the things, the owners, the Advisor, the altars"""
    return {k: count(f"@e[{q}]") for k, q in dict(advisor="type=minecraft:mannequin,tag=le.advisor", fisher="type=minecraft:mannequin,tag=le.hbman", peds="type=minecraft:interaction,tag=le.ped", keeper="tag=le.is_boss", shell="type=minecraft:item_display,tag=le.isshell", relic="type=minecraft:item_display,tag=le.hbrelic", stone="tag=le.bwi_key", bowl="tag=le.eybowl").items()}

def t_before():
    print("[before] chapter I is over, Р2 as new"); O.ensure_clients(); [tc.setc(1, 1, 1, p) for p in BOTH]; R("scoreboard players set #tiersync le.alt 1"); well(); R("weather clear 100000"); R("gamerule advance_time false"); R("time set 6000"); R("difficulty easy"); R("tick rate 20")
    if C.ch() != 1 or C.fill(): C.back()
    E.fresh(); B.fn("black_water/unfade"); B.fresh(); H.fresh(); H.keyfree(); R("function last_ember:valley/reset"); I.fresh(0); R("function last_ember:region/gen/unfade_r2"); [R(f"clear {p} {I.KEY}") for p in BOTH]
    for k in KEYS: R(f"data modify storage last_ember:keys k.{k} merge value {{got:0b,it:0b,st:0}}")
    C.carrier("Cam"); time.sleep(1.5); chk("chapter I, nothing lies on the Chalice, no thing found, the mist shut", (C.ch(), C.fill(), I.sc("#fog"), sum(map(got, KEYS))) == (1, 0, 0, 0), (C.ch(), C.fill(), I.sc("#fog")))
    chk("the way into Р2 is open since chapter I, into Р3 it is not", (I.sc("#open_r2", "le.gate"), I.sc("#open_r3", "le.gate")) == (1, 0), (I.sc("#open_r2", "le.gate"), I.sc("#open_r3", "le.gate"))); chk("tier 1 of both", wait(lambda: [I.sc(p, "le.tier") for p in BOTH] == [1, 1], 4))
    for n in FIRES + KEPT: R(f"data modify storage last_ember:bonfires by.b{n}.state set value 1")
    tpp("Cam", C.XC, 85, -606.5, 180); chk("the gate is shut", wait(C.shut, 12)); R("function last_ember:grove/advisor_free"); tpp("Cam", -935.5, 82, -62.5); tpp("Cam2", -937.5, 82, -62.5); chk("the Advisor waits by the bonfire 13", wait(lambda: C.cur() == 4, 14), C.cur()); time.sleep(2); chk("his window there", C.click_adv("Cam", C.FIRE) == 6, I.sc("Cam", "le.awin")); tc.act("Cam", "!sneak_off"); called()
def t_drop():
    print("[drop] the Eyrie"); well(); E.bowl_look("Cam"); E.bowl_look("Cam2", 1); time.sleep(3); E.bowl_look("Cam"); time.sleep(.8); E.click_on("Cam", "le.eybowl"); chk("a click on the empty bowl: it fills from the drip", wait(lambda: E.sc("#dr") == 1, 5), E.sc("#dr")); E.st("#dt", 139); chk("a wave of phantoms", wait(lambda: count("@e[type=minecraft:phantom]") >= 3, 6)); E.st("#dt", 178); chk("full", wait(lambda: E.sc("#dr") == 2, 6), E.sc("#dr")); E.bowl_look("Cam"); time.sleep(0.8); E.click_on("Cam", "le.eybowl")
    chk("a click: the Drop is in the bag", wait(lambda: have("Cam", E.KEY) == 1, 4) and got("drop_source")); chk("the phantoms leave", wait(lambda: count("@e[type=minecraft:phantom]") == 0, 6)); called()
def t_stone():
    print("[stone] the Black Lake"); well(); tpp("Cam2", *B.SHORE); r = B.take("Cam2"); chk("a click: the Stone is in the bag of Cam2", r and got("stone_black_water")); chk("its weight is on him alone", wait(lambda: [passed(f"execute if entity @a[name={p},tag=le.bwheavy]") for p in BOTH] == [False, True], 4)); called()
def t_anchor():
    print("[anchor] the Harbor"); well(); tpp("Cam", -1235.5, 55, 163.5); tpp("Cam2", -1233.5, 55, 163.5); H.ready(); time.sleep(1); chk("four chains, four asleep", H.cs() == [1] * 4 and H.ds() == [0] * 4, (H.cs(), H.ds())); H.relic("Cam"); time.sleep(.5); chk("chained it is not given", not got("anchor_drowned"))
    for a, b in ((1, 2), (3, 4)):
        H.every(lambda p: H.ring(p, a if p == "Cam" else b))
        for i, p in ((a, "Cam"), (b, "Cam2")): wait(lambda: H.sc(f"#c{i}") == 0, 5) or H.unchain(p, i)
    chk("two clients took off the four chains, all four drowned are up", H.cs() == [0] * 4 and all(H.ds()), (H.cs(), H.ds())); time.sleep(1.5); H.relic("Cam"); chk("the Anchor is in the bag", wait(lambda: got("anchor_drowned") and have("Cam", I.KEY + '[custom_data~{le_key:"anchor_drowned"}]') == 1, 4)); R(f"kill @e[type=minecraft:drowned,{H.BOX}]"); called()
def t_shell():
    print("[shell] the mist, the keeper, the Shell"); well(); tpp("Cam2", -1316.5, 61.6, -20.5); chk("without the Drop Cam2 is put back", wait(lambda: pos("Cam2")[0] > -1290, 6)); tpp("Cam", -1316.5, 61.6, -20.5); chk("the Drop in the bag: the mist is open for good", wait(lambda: I.sc("#fog") == 1, 6)); time.sleep(1); chk("he sails on", pos("Cam")[0] < -1300, pos("Cam")); chk("asleep, whole", I.ready())
    [kit(p) for p in BOTH]; [R(f"effect clear {p}") for p in BOTH]; I.gills(*BOTH); [tc.act(p, "!use_off") for p in BOTH]; low = {}; h = []; I.wake(*BOTH); chk("he wakes", I.sc("#st") == 1); half = [0]; t0 = time.time(); over = lambda: I.sc("#st") != 1 or time.time() - t0 > 300
    T = [threading.Thread(target=fight, args=(p, over, low)) for p in BOTH]; [t.start() for t in T]
    while any(t.is_alive() for t in T): v = tc.hp(I.B1); h += [v] if v else []; half[0] |= I.sc("#half"); time.sleep(1)
    print(f"        {time.time() - t0:.0f} s, his true health {[round(v) - 500 for v in h[::6]]}, lowest of the players {low}"); chk("beaten by the clients", I.sc("#st") == 2, (I.sc("#st"), h[-3:])); chk("the half was played", half[0] == 1); chk("both get trophies", wait(lambda: all(I.tro(p) >= 2 for p in BOTH), 6), [I.tro(p) for p in BOTH]); well()
    [R(f"item replace entity {p} hotbar.0 with minecraft:air") for p in BOTH if passed(f"execute if items entity {p} hotbar.0 minecraft:trident")]; I.click("Cam2"); chk("taken off the throne by a click", wait(lambda: got("shell_sea_gods") and have("Cam2", I.KEY) == 2, 4), have("Cam2", I.KEY)); called(); chk("four things, each once, nothing given by a command", [bag(p) for p in BOTH] == [2, 2], [bag(p) for p in BOTH])
def t_chalice():
    print("[chalice]"); well(); [tpp(p, -936.5, 85, -160.5) for p in BOTH]; chk("every thing found: the Advisor waits on the platform", wait(lambda: C.cur() == 5, 14), C.cur()); time.sleep(2); chk("his window there", C.click_adv("Cam", C.PLAT, (-1.8, 0.4)) == 7, I.sc("Cam", "le.awin")); tc.act("Cam", "!sneak_off")
    C.carrier(None); C.at_mid("Cam"); C.at_mid("Cam2", 2); time.sleep(2); n = 0
    for p in BOTH:
        for k in KEYS:
            if have(p, I.KEY + '[custom_data~{le_key:"%s"}]' % k): n += 1; chk(f"{k}: laid by {p}", lay(p, k) and C.fill() == n, C.fill())
    chk("nothing of it left in the bags", not slots("Cam") and not slots("Cam2")); chk("all four st 1", all("st: 1" in sto(f"keys k.{k}") for k in KEYS)); time.sleep(2); chk("without the Bearer nothing begins", C.ev() == -1, C.ev())
    R("scoreboard players set #tiersync le.alt 1"); print("        Cam2 leaves the game before the event"); O.kill_cam2(); C.carrier("Cam"); C.at_mid("Cam"); chk("the event runs and ends", wait(lambda: (C.ev() or 0) > 0, 8, 0.05) and C.finish()); time.sleep(2); chk("chapter II is over, the chalice is full", C.ch() == 2 and wait(C.full, 6), C.ch())
    chk("tier 2 of Cam; the things for good (st 2)", wait(lambda: I.sc("Cam", "le.tier") == 2, 5) and all("st: 2" in sto(f"keys k.{k}") for k in KEYS), (I.sc("Cam", "le.tier"), [sto(f"keys k.{k}")[-60:] for k in KEYS])); O.start_cam2(); time.sleep(4); well(); chk("tier 2 of Cam2, who comes later", wait(lambda: I.sc("Cam2", "le.tier") == 2, 8), I.sc("Cam2", "le.tier"))
def biome(q, b): return passed("execute if biome %d %d %d last_ember:%s" % (*q, b))
def t_fade():
    print("[fade]"); well(); out = [n for n in FIRES + KEPT if not C.lit(n)]; chk("the fires are out, those of the Chalice and of the gate burn", sorted(out) == sorted(FIRES), out); chk("every hook of Р2 was called", (I.sc("#faded", "le.vl"), I.sc("#dry", "le.hl"), I.sc("#heal", "le.bw"), I.sc("#faded", "le.hb"), I.sc("#faded")) == (1, 1, 1, 1, 1), (I.sc("#faded", "le.vl"), I.sc("#dry", "le.hl"), I.sc("#heal", "le.bw"), I.sc("#faded", "le.hb"), I.sc("#faded")))
    V = I.tv; V.at_font("Cam"); tpp("Cam2", *V.M["out"]); chk("the vale: the rotunda and the biome", wait(lambda: V.rot("faded"), 15) and wait(lambda: biome((-915, 90, -100), "healing_vale_faded"), 25))
    [R(f"effect clear {p}") for p in BOTH]; R("effect give Cam minecraft:water_breathing infinite 0 true"); tpp("Cam", *B.DEEP); tpp("Cam2", *B.SHORE); chk("the lake is healed: its biome", wait(lambda: biome((-930, 55, -215), "black_lake_healed"), 25)); time.sleep(6); chk("6 s in the deep: no withering, no darkness, no drowned", not V.fx("Cam", "wither") and not V.fx("Cam", "darkness") and B.drowned() == 0, B.drowned()); well()
    H.quay("Cam"); H.quay("Cam2", 2); chk("the harbor: the colossus lies, the green lights burn by day, its biome", wait(lambda: H.shows() == "down", 15) and wait(lambda: H.lit() == 6, 5) and wait(lambda: biome((-1255, 66, 170), "rotting_harbor_faded"), 40), (H.shows(), H.lit()))
    g = I.M["gods"]; eyes = lambda: [I.blk(v["probe"], v.get("pb", "minecraft:sea_lantern")) for v in g]; tpp("Cam", -1407, 102, -72); I.pier("Cam2"); chk("the isle: both gods look away", wait(lambda: I.sc("#show") == 1, 12) and not any(eyes()), eyes()); chk("the mist stays open without the Drop", (tpp("Cam", -1330.5, 61.8, -20.5), time.sleep(2), pos("Cam")[0] < -1320)[-1], pos("Cam"))
    tpp("Cam", C.XC, 85, -606.5, 180); tpp("Cam2", C.XC + 2, 85, -604.5, 180); chk("the gate: open by the hook", wait(C.opened, 12) and I.sc("#gate_watch_gates", "le.gate") == 1 and I.sc("#open_r3", "le.gate") == 1, (I.sc("#gate_watch_gates", "le.gate"), I.sc("#open_r3", "le.gate"))); q = C.walk("Cam", C.XC, 85, -611.5, 180, 4.5); chk("Cam walks through", C.through(q), q)
    for n, q in ((12, (-700, 74, -120)), (13, (-915, 81, -40)), (19, (-1069, 188, -91)), (22, (-877, 85, -585))): tpp("Cam", q[0] + 2.5, q[1] + 1, q[2] + 2.5); chk("the fire %d in the world: %s" % (n, "burns" if n in KEPT else "out"), wait(lambda: passed("execute if block %d %d %d minecraft:campfire[lit=%s]" % (*q, "true" if n in KEPT else "false")), 12))
def t_advisor():
    print("[advisor] after chapter II"); well(); tpp("Cam", *C.HUB); tpp("Cam2", *C.GROVE); chk("he is back in the Grove", wait(lambda: C.cur() in (0, 1), 14), C.cur()); time.sleep(3); chk("once", count(C.ADV) == 1, count(C.ADV)); R("tag Cam2 add le.amet"); R("scoreboard players operation Cam2 le.ametg = #met le.grv"); a = C.adv(); tpp("Cam2", *((a[0], a[1], a[2] - 1.4) if C.cur() == 0 else (a[0] + 1.5, a[1], a[2]))); time.sleep(0.5); C.st("Cam2", 0, "le.awin"); C.fn("Cam2", "grove/menu"); chk("his words after chapter II", I.sc("Cam2", "le.awin") == 8, I.sc("Cam2", "le.awin")); tc.act("Cam2", "!sneak_off")
def t_board():
    # (the cloud has no way to the services of Mojang: the authlib trace of the server's start is not an error of the map)
    print("[board] the contracts of Р3 are not written yet"); HU = load("test_hunt"); well(); lines = [l for l in open(os.path.join(ROOT, "contracts/contracts.txt"), encoding="utf-8") if l.startswith("contract ")]; ids = [l.split()[1] for l in lines]; chk("no line of r3 in contracts.txt", not [l for l in lines if "region=r3" in l]); chk("the gate opened Р3 for the board", I.sc("#open_r3", "le.gate") == 1)
    tpp("Cam", *HU.BOARD); tpp("Cam2", HU.BOARD[0] + 2, HU.BOARD[1], HU.BOARD[2] - 1); time.sleep(3); s = {k: I.sc(f"#{k}_s", "le.ct") for k in ids}; chk("the six contracts stand as before (none hidden, none new)", all(1 <= v <= 6 for v in s.values()), s); q = "@e[type=minecraft:interaction,tag=le.cboard,scores={le.cslot=100..199}]"; chk("one click box a slot", count(q) == 6, count(q)); n0 = I.sc("#clicks", "le.ct"); b = pos("@e[type=minecraft:interaction,tag=le.cboard,scores={le.cslot=104},limit=1]")
    for _ in range(4):
        tc.face("Cam", b[0], HU.BOARD[1], HU.BOARD[2], b[0], b[1] + 0.4, b[2]); time.sleep(0.7); tc.act("Cam", "!use"); time.sleep(0.8)
        if I.sc("#clicks", "le.ct") > n0: break
    chk("a real click: its window opens", I.sc("#clicks", "le.ct") > n0); tc.act("Cam", "!sneak_off"); R("dialog clear Cam"); log = open(os.path.join(ROOT, "server/logs/latest.log"), errors="replace").read()[-20000:]; log = "\n".join(l for l in log.splitlines() if "com.mojang.authlib" not in l); chk("no error in the log", not re.search(r"ERROR|Exception", log), re.findall(r".*(?:ERROR|Exception).*", log)[:3])
def chapter1():
    s = [sto(f"bonfires by.b{n}") for n in O.FADED]; return (I.sc("#fade_r1", "le.alt"), I.sc("#faded", "le.cem"), I.sc("#faded", "le.cas"), all("faded: 1b" in x and "state: 0" in x for x in s), "done: 1b" in sto("altars a.weepers"), all("st: 2" in sto(f"keys k.{k}") for k in O.KEYS), I.sc("#key", "le.mz"), I.sc("#asleep", "le.gd"), I.sc("#choice", "le.fn"))
def t_chapter1():
    print("[chapter I]"); a = chapter1(); chk("still faded, its things on the altar, the labyrinth, the garden and the fens as the players left them", a == (1, 1, 1, True, True, True, 2, 1, 1), a); well(); tpp("Cam", 200.5, 140, 470.5); chk("the cemetery stands faded", wait(lambda: passed("execute if biome 140 120 450 last_ember:barrows_faded"), 15)); tpp("Cam", -420.5, 113, -172.5); chk("the statues of the Circle: down", wait(lambda: "returned 1" not in R("execute in minecraft:overworld run function last_ember:weepers/gen/probe_down"), 12))
def t_post():
    print("[post] from the gate of the Watch to the bonfire 24"); PO = load("test_post"); W = PO.W; well(); R("data merge storage last_ember:wall {lift:0,cage:0}"); PO.st("#cage", 0); PO.st("#lift", 0); PO.carrier("Cam"); chk("the gate of the Wall is open by the hook of chapter II", I.sc("#gate_wall_gates", "le.gate") == 1); tpp("Cam", C.XC, 85, -606.5, 180); tpp("Cam2", C.XC + 1.5, 85, -606.5, 180); chk("the gate of the Watch is open", wait(C.opened, 12))
    q = PO.P["road"][60]; tpp("Cam", q[0] + 0.5, q[2], q[1] + 0.5); time.sleep(2); chk("beyond it: the road, no zone", passed("execute if entity @a[name=Cam,gamemode=survival]")); f = PO.FIRE; [tpp(p, f[0] + 0.5, f[1], f[2] + 4.5) for p in BOTH]; time.sleep(4); a = PO.PEOPLE["asgerd"]["after"]; chk("the commander waits at the cage", wait(lambda: PO.cur("asgerd") == 1, 12), PO.cur("asgerd"))
    chk("the cage is locked until she has seen the Ember", PO.sc("#lift") == 0); tpp("Cam", a[0], 79, a[2] + 2.5); tpp("Cam2", *PO.YARD); chk("she opens it to the Bearer", wait(lambda: PO.sc("#lift") == 1 and PO.isopen(0), 8), PO.sc("#lift")); PO.safe(*BOTH); j = PO.journey(True, BOTH); PO.ok = PO.bad = 0; PO.good("both ride up", j, True); chk("the ride", PO.bad == 0)
    r = [PO.step(p, -560, 216, -867.6, 180, 2.4) for p in BOTH]; chk("through the open gate on foot: north of the axis", all(PO.beyond(v) for v in r), r); [tpp(p, PO.F[0][0] + 0.5, PO.F[0][1] - 1.2, PO.LZ + 0.5) for p in BOTH]; chk("the first flight holds them", wait(lambda: all(abs(pos(p)[1] - PO.F[0][2]) < 1.1 for p in BOTH), 14), [pos(p) for p in BOTH])
    q = next(l.split() for l in open(os.path.join(ROOT, "bonfires/bonfires.txt"), encoding="utf-8") if l.startswith("24 ")); x, y, z = (int(v) for v in q[3:6]); [tpp(p, x + 0.5 + d, y, z + 3.5) for p, d in zip(BOTH, (0, 1.5))]; time.sleep(3);
    PO.look("Cam", x + 0.5, y + 0.6, z + 0.5); time.sleep(0.6)
    for _ in range(3):
        if C.lit(24): break
        tc.act("Cam", "!use"); time.sleep(1.5)
    chk("the bonfire 24 burns", C.lit(24)); [R(f"effect clear {p}") for p in BOTH]
SPOTS = {"the chalice": (C.MID[0], C.MID[1], C.MID[2]), "the harbor": (-1235.5, 55, 163.5), "the isle": (-1436, 41, 60), "the lake": (B.ST[0] + 1.6, 59, B.ST[2] + 1.2), "the eyrie": None, "the grove": C.GROVE, "Altar I": (-420.5, 113, -172.5)}
def look_round():
    r = {}
    for n, q in SPOTS.items(): [tpp(p, *q) if q else E.bowl_look(p) for p in BOTH]; time.sleep(7); r[n] = once()
    return r
def state(): return dict(ch=C.ch(), fill=C.fill(), fog=I.sc("#fog"), faded=[I.sc("#faded", o) for o in ("le.vl", "le.hb", "le.is")], heal=I.sc("#heal", "le.bw"), gate=I.sc("#gate_watch_gates", "le.gate"), r3=I.sc("#open_r3", "le.gate"), wall=(I.sc("#gate_wall_gates", "le.gate"), I.sc("#lift", "le.wl")), fires=[n for n in FIRES + KEPT if not C.lit(n)], tiers=[I.sc(p, "le.tier") for p in BOTH], keys=[re.findall(r"(?:st|got): \w+", sto(f"keys k.{k}")) for k in KEYS], one=chapter1())
def t_restart():
    print("[restart]"); well(); a, s = look_round(), state(); tv.restart(); R("scoreboard players set #tiersync le.alt 1"); well(); time.sleep(3); t = state(); chk("the state is the same", s == t, {k: (s[k], t[k]) for k in s if s[k] != t[k]}); b = look_round(); chk("the entities of the places: as many as before", a == b, {k: (a[k], b[k]) for k in a if a[k] != b[k]}); print("       ", b); C.at_mid(); chk("the chalice is full", wait(C.full, 10)); tpp("Cam", C.XC, 85, -606.5, 180); chk("the gate is open", wait(C.opened, 12))
    tpp("Cam", -1407, 102, -72); chk("the gods look away", wait(lambda: I.sc("#show") == 1, 12)); I.gills("Cam"); tpp("Cam", -1436, 41, 60); time.sleep(6); I.in_hall("Cam", 5, 4); time.sleep(6); chk("no keeper, no second Shell, the ways are open", count(I.BOSS) == 0 and count("@e[type=minecraft:item_display,tag=le.isshell]") == 0 and all(I.blk(I.M["doors"][k], "minecraft:water") for k in ("n", "n2", "g")), (count(I.BOSS), count("@e[type=minecraft:item_display,tag=le.isshell]")))
    d = O.doubles()
    for k in d: x, y, z = k[2]; print("        twice in the saved world:", k[:3], "-> Cam goes there"); R("gamemode spectator Cam"); tpp("Cam", x, y + 1, z); time.sleep(10)
    if d: R("gamemode survival Cam"); d = O.doubles()
    chk("nothing twice in the saved world", not d, list(d.items())[:6])
def t_back():
    print("[back]"); C.at_mid(); C.back(); time.sleep(2); I.fresh(); chk("the chapter undone: the gods look to the Harbor, the fires burn", (tpp("Cam", -1407, 102, -72), wait(lambda: I.sc("#show") == 0, 12))[-1] and all(C.lit(n) for n in FIRES)); R("effect clear @a"); [R(f"clear {p}") for p in BOTH]

if __name__ == "__main__":
    t0 = time.time()
    for w in sys.argv[1:] or "before drop stone anchor shell chalice fade advisor board chapter1 post restart".split(): globals()["t_" + w]()
    R("tick rate 20"); R("time set 6000"); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
