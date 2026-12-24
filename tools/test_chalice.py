#!/usr/bin/env python3
"""T-046 checks on the built world (world_cache.py redo chalice watch, tools/build/rebuild.sh --start-only): Altar II (the Chalice of Two
Waters), the Northern Gate of the Watch, the Advisor in Р2. Clients Cam (the Bearer) and Cam2 in the game (real clicks, keys and throws
through the dev agent), nobody in the Refuge. The points come from server/build/r2/chalice.json and watch.json. The parts change one world:
one process at a time; every part leaves chapter II undone and the gate shut.
Usage: python3 tools/test_chalice.py [build water peds pid side event half restart fade reset gate north advisor zones perf]"""
import importlib.util, json, math, os, re, subprocess, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
te = load("test_eyrie"); tv, tc, R = te.tv, te.tc, te.R; wait, count, tpp, look, passed, heal, pos, have = tv.wait, tv.count, tv.tpp, tv.look, tv.passed, tv.heal, te.pos, te.have
J = lambda n: json.load(open(os.path.join(ROOT, "server/build/r2", n), encoding="utf-8")); M, WT = J("chalice.json"), J("watch.json"); PED = {p["key"]: p for p in M["peds"]}; KEYS = list(PED); F = M["floor"]; CX, CY, CZ = M["centre"]
BOTH = ("Cam", "Cam2"); MID = (CX + 0.5, F + 1, CZ + 8.5); FAR = (-935.5, 73, -300.5); HUB = (0.5, 103, 12.5); GATE = "watch_gates"; ok = bad = 0
XL, XD = CX - 3, CX + 3; GX, GY, GZ = (-883, -879), (85, 92), (-626, -615); XC = -880.5
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def sc(k, o="le.chl"): v = tc.score(k, o); return 0 if v is None else v
def st(k, v, o="le.chl"): R(f"scoreboard players set {k} {o} {v}")
def every(f, who=BOTH): T = [threading.Thread(target=f, args=(p,)) for p in who]; [t.start() for t in T]; [t.join() for t in T]
def al(k): m = re.search(k + r": (-?\d+)", R("data get storage last_ember:altars a.chalice")); return int(m.group(1)) if m else None
def ev(): return al("ev")
def fill(): return sc("#fill_chalice", "le.alt")
def ch(): return sc("#chapters", "le.alt")
def fn(p, f): R(f"execute as {p} at @s run function last_ember:{f}")
def yes(f): return "returned 1" in R(f"execute in minecraft:overworld run function last_ember:{f}")
def full(): return yes("chalice/gen/is_full")
def dry(): return yes("chalice/gen/is_dry")
def shut(): return yes("watch/gen/is_closed")
def opened(): return yes("watch/gen/is_open")
def block(x, y, z, b): return passed("execute if block %d %d %d minecraft:%s" % (math.floor(x), math.floor(y), math.floor(z), b))
def stage(who=BOTH):
    for p in who: tc.act(p, "!sneak_off"); tc.act(p, "!fwd_off"); tc.act(p, "!jump_off"); tc.setc(1, 1, 0, p); R(f"clear {p}"); R(f"gamemode survival {p}"); heal(p); R(f"effect give {p} minecraft:resistance infinite 4 true")
    R("weather clear 100000"); R("gamerule advance_time false"); R("time set 6000"); R("difficulty easy"); R("tick rate 20"); R("effect give @a minecraft:saturation infinite 0 true"); R("scoreboard players set #tiersync le.alt 1"); R("scoreboard players set #r2_hold le.reg 0")
def carrier(p):
    for q in BOTH: R(f"tag {q} remove le.carrier"); R(f"clear {q} minecraft:trial_key")
    if p: R("data remove storage last_ember:ember carrier"); R(f"execute as {p} run function last_ember:ember/give_to_me")
def at_mid(p="Cam", d=0): tpp(p, MID[0] + d, MID[1], MID[2], 180)
def back():
    """chapter II undone, chapter I done, nothing on the pedestals, the gate shut"""
    if al("ev") not in (-1, None): wait(lambda: al("ev") == -1, 20)
    R("function last_ember:altar/reset {chapter:2}"); R("function last_ember:altar/set_chapters {n:1}"); [R(f"clear {p} minecraft:ominous_trial_key") for p in BOTH]
def fresh(): back(); at_mid(); at_mid("Cam2", 2); wait(dry, 10); time.sleep(1.2)
def face(p, k): q = PED[k]; s = 1 if q["x"] < CX else -1; tpp(p, q["x"] + 0.5 + 1.9 * s, q["y"], q["z"] + 0.5); time.sleep(0.35); look(p, q["x"] + 0.5, q["y"] + 0.7, q["z"] + 0.5); time.sleep(0.35)
def put(p, k, item=None):
    """a real click: the key in the hand, on the pedestal k"""
    n = fill(); R(f"execute as {p} run function last_ember:altar/give_key {{id:\"{item or k}\"}}"); time.sleep(0.3); R(f"execute as {p} run function last_ember:altar/gen/hand_dispatch {{id:\"{item or k}\"}}"); face(p, k)
    for _ in range(4):
        tc.act(p, "!use")
        if wait(lambda: fill() != n, 1.2, 0.1): return True
        if item: return False
    return False
def fill_all(p="Cam"): return all(put(p, k) for k in KEYS)
def run_event(p="Cam"):
    """all four lie there already or are laid now; the Bearer comes; waits for the first ticks"""
    if fill() < 4: fill_all(p)
    carrier(p); at_mid(p); return wait(lambda: (ev() or 0) > 0, 6, 0.05)
def until(t): return wait(lambda: (ev() or -1) >= t or al("done") == 1, 25, 0.02)
def finish(): return wait(lambda: al("done") == 1, 25)
sys.path.insert(0, os.path.join(ROOT, "tools/build")); from worldblocks import World
def saved(x1, y1, z1, x2, y2, z2):
    """the blocks of a box as the server saves them now"""
    R("save-all flush"); time.sleep(1.0); w = World(x1, z1, x2, z2); return {(x, y, z): w.get(x, y, z) or "minecraft:air" for x in range(x1, x2 + 1) for y in range(y1, y2 + 1) for z in range(z1, z2 + 1)}
PLATFORM = (CX - 13, F - 5, CZ - 12, CX + 12, F + 14, CZ + 14)
def flowing(b=PLATFORM):
    """the cells of running water (levels 1..15)"""
    return [q for q, s_ in saved(*b).items() if s_.startswith("minecraft:water[") and "level=0]" not in s_]
def wet(x, z, y=None): return any(block(x, k, z, "water") for k in ([y] if y else range(F - 4, F + 2)))
def stray():
    """water outside of the channels, the chalice and the jet"""
    own = {tuple(q) for q in M["full"]} | {tuple(q) for q in M["water"]}; return [q for q, s_ in saved(*PLATFORM).items() if ("water[" in s_ or "waterlogged=true" in s_) and q not in own and not (q[0] == XL and q[2] == CZ - 10 and q[1] > F)]

def t_build():
    print("[build]"); stage(); fresh(); time.sleep(3); chk("the chalice stands dry, both bars of stone hold", dry()); chk("four inscriptions once", count("@e[type=minecraft:text_display,tag=le.chl_lbl]") == 4)
    for p in M["peds"]: q = f"x={p['x']},y={p['y']},z={p['z']},distance=..1.2"; chk(f"a pedestal: {p['key']}: click box and name", count(f"@e[type=minecraft:interaction,tag=le.ped,{q}]") == 1 and count(f"@e[type=minecraft:text_display,tag=le.ped_lbl,x={p['x']},y={p['y'] + 2},z={p['z']},distance=..1.5]") == 1)
    chk("every click box knows its pedestal", all(passed(f"execute as @e[type=minecraft:interaction,tag=le.ped{i}] if score @s le.pid matches {i}") for i in (5, 6, 7, 8)))
    chk("the altar is known: chapter 2, four pedestals", "ch: 2" in R("data get storage last_ember:altars a.chalice") and al("n") == 4, R("data get storage last_ember:altars a.chalice"))
    chk("the light water falls from the crack", wait(lambda: block(XL, F + 3, CZ - 10, "water"), 8)); chk("light and dark seen as drawn", block(*M["slit"][:2], M["slit"][2], "tinted_glass"))
    tpp("Cam", XC, 85, -600.5, 180); tpp("Cam2", XC + 1, 85, -600.5, 180); time.sleep(4); chk("the gate stands shut", wait(shut, 6)); b = R("data get storage last_ember:bonfires by.b22"); chk("bonfire 22 is built", wait(lambda: "built: 1b" in R("data get storage last_ember:bonfires by.b22"), 6), b[:200]); h = WT["hearth"]; chk("its hearth stands", count(f"@e[type=minecraft:interaction,tag=le.hearth,x={h[0]},y={h[1]},z={h[2]},distance=..4]") == 1)
    l = WT["booth"]["lectern"]; chk("the note lies in the booth", passed("execute if data block %d %d %d Book" % tuple(l)))
    tpp("Cam", l[0] - 1.2, 85, l[2] + 0.5); time.sleep(0.6); look("Cam", l[0] + 0.5, 85.9, l[2] + 0.5); time.sleep(0.4); chk("in adventure mode", wait(lambda: passed("execute if entity @a[name=Cam,gamemode=adventure]"), 3))

def t_water():
    print("[water]"); stage(); fresh(); wait(lambda: block(XL, F + 3, CZ - 10, "water"), 8); time.sleep(60 if "event" not in sys.argv else 30); jet = 13
    n = flowing(); chk("dry: running water only in the jet", 10 <= len(n) <= jet and all(q[0] == XL and q[2] == CZ - 10 for q in n), n); h = stray(); chk("dry: no water in the pit and on the platform", not h, h[:5]); chk("dry: the bars hold", dry())
    fill_all(); run_event(); chk("the event ends", finish()); time.sleep(20); n = flowing(); chk("full: running water only in the jet", 10 <= len(n) <= jet and all(q[0] == XL and q[2] == CZ - 10 for q in n), n); h = stray(); chk("full: no water in the pit and on the platform", not h, h[:5]); chk("full: it stands full", full()); back()

def t_peds():
    print("[peds]"); stage(); fresh(); carrier(None)
    chk("a key of another pedestal does not lie down", not put("Cam", "drop_source", "anchor_drowned") and fill() == 0, fill()); R("clear Cam")
    for i, k in enumerate(KEYS[:2]): chk(f"{k} on its own pedestal", put("Cam", k) and fill() == i + 1, fill())
    q = PED[KEYS[1]]; R("clear Cam"); face("Cam", KEYS[1]); tc.act("Cam", "!use"); chk("the empty hand takes it back", wait(lambda: fill() == 1, 3) and have("Cam", "minecraft:ominous_trial_key") == 1); R("clear Cam")
    put("Cam", KEYS[1]); a, b = KEYS[2:]
    for p, k in (("Cam", a), ("Cam2", b)): R(f"execute as {p} run function last_ember:altar/give_key {{id:\"{k}\"}}"); time.sleep(0.2); R(f"execute as {p} run function last_ember:altar/gen/hand_dispatch {{id:\"{k}\"}}"); face(p, k)
    every(lambda p: tc.act(p, "!use")); r = wait(lambda: fill() == 4, 2)
    if not r: every(lambda p: tc.act(p, "!use"), [p for p in BOTH if have(p, "minecraft:ominous_trial_key")])      # only who still holds his: the empty hand would take the other one back
    chk("two lay at the same time: all four lie", wait(lambda: fill() == 4, 3), fill()); time.sleep(3); chk("without the Bearer nothing starts", ev() == -1 and dry(), ev()); chk("the inscriptions are in reach of the eyes", count("@e[type=minecraft:text_display,tag=le.chl_lbl]") == 4); back()

def t_pid():
    """T-047: the numbers of the click boxes are wiped: altar/gen/ped_ids gives them back, a click works again"""
    print("[pid]"); stage(); fresh(); carrier(None); box = lambda i: f"@e[type=minecraft:interaction,tag=le.ped{i}]"; at_mid("Cam"); at_mid("Cam2"); time.sleep(1)
    for i in (5, 6, 7, 8): R(f"scoreboard players reset {box(i)} le.pid")
    time.sleep(2); chk("two seconds later every box knows its pedestal again", all(passed(f"execute as {box(i)} if score @s le.pid matches {i}") for i in (5, 6, 7, 8)))
    chk("a click lays the thing down", put("Cam", KEYS[0]) and fill() == 1, fill()); back(); R("clear Cam")

def t_side():
    print("[side]"); stage(); fresh(); carrier(None); time.sleep(1); chk("nothing lies: both channels asleep", (sc("#l"), sc("#d")) == (0, 0))
    put("Cam", "drop_source"); chk("one thing of the light side: its channel wakes", wait(lambda: (sc("#l"), sc("#d")) == (1, 0), 3), (sc("#l"), sc("#d"))); put("Cam", "anchor_drowned"); put("Cam", "stone_black_water"); chk("two of the dark side", wait(lambda: (sc("#l"), sc("#d")) == (1, 2), 3), (sc("#l"), sc("#d")))
    R("clear Cam"); face("Cam", "drop_source"); tc.act("Cam", "!use"); chk("taken away: it falls asleep", wait(lambda: (sc("#l"), sc("#d")) == (0, 2), 4), (sc("#l"), sc("#d"))); back(); time.sleep(1.2); chk("all away", (sc("#l"), sc("#d")) == (0, 0))

def t_event():
    print("[event]"); stage(); fresh(); carrier(None); tpp("Cam2", *FAR); fill_all(); time.sleep(2.5); chk("four lie, no Bearer: nothing", ev() == -1 and fill() == 4, (ev(), fill()))
    tpp("Cam", CX + 0.5, 85, CZ + 30); carrier("Cam"); time.sleep(2.5); chk("the Bearer is 30 blocks away: nothing", ev() == -1); R("kick Cam2"); at_mid(); chk("the Bearer comes: the hum", wait(lambda: (ev() or -1) > 0, 5, 0.05))
    seen = {}
    def snap(t, f): until(t); R("tick freeze"); e = ev(); r = f(); R("tick unfreeze"); return e, r
    e, r = snap(81, lambda: (block(XL, F, -198, "prismarine_bricks"), block(XL, F, -197, "prismarine_bricks"), block(XL, F, -196, "prismarine_bricks"), block(XD, F, -198, "polished_blackstone_bricks"))); chk(f"tick {e}: two light blocks are gone, the third and the dark ones hold", r == (False, False, True, True), r)
    e, r = snap(112, lambda: (block(XD, F, -198, "polished_blackstone_bricks"), block(XD, F, -197, "polished_blackstone_bricks"), block(XD, F, -196, "polished_blackstone_bricks"))); chk(f"tick {e}: the dark ones too, the third holds", r == (False, False, True), r)
    e, r = snap(150, lambda: ([wet(CX + i, CZ, F) for i in range(-3, 4)], wet(XL, -196, F), wet(XD, -196, F))); chk(f"tick {e}: water runs into the chalice from both sides", r[1] and r[2] and r[0][0] and r[0][-1], r); print("       ", e, r)
    e, r = snap(177, lambda: [wet(CX + i, CZ + j, F) for j in (-3, -1, 0, 2) for i in range(-3, 4) if abs(i) < 3 or j > -2]); chk(f"tick {e}: the two waters have met, the bottom is under them", sum(r) >= len(r) - 2, r)
    e, r = snap(182, lambda: (full(), flowing((CX - 6, F - 5, CZ - 6, CX + 6, F, CZ + 6)))); chk(f"tick {e}: full, every cell a source", r[0] and not r[1], r)
    chk("the event ends once", finish() and ch() == 2, ch()); time.sleep(3); chk("chapter 2 stays 2", ch() == 2); chk("Cam has the second tier", wait(lambda: sc("Cam", "le.tier") == 2, 4), sc("Cam", "le.tier")); chk("the gate is open", sc("#gate_watch_gates", "le.gate") == 1 and sc("#open_r3", "le.gate") == 1); chk("all four are spent for ever", all("st: 2" in R(f"data get storage last_ember:keys k.{k}") for k in KEYS))
    subprocess.Popen(["python3", "tools/client_launch.py", "--name", "Cam2", "--dir", "server/client2", "--mem", "1500M", "--size", "640x360"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) if not subprocess.run("pgrep -f 'server/client2'", shell=True, capture_output=True).stdout else tv.relaunch("Cam2")
    tv.join("Cam2"); chk("Cam2 was out of the game: gets the tier when he is back", wait(lambda: sc("Cam2", "le.tier") == 2, 20), sc("Cam2", "le.tier")); back(); chk("undone: chapter 1, tier 1", ch() == 1 and wait(lambda: sc("Cam", "le.tier") == 1, 4), (ch(), sc("Cam", "le.tier")))

def t_half():
    print("[half] the server stops in the middle of the event")
    for t in (70, 150):
        stage(); fresh(); run_event(); until(t); e = ev(); R("save-all flush"); tv.restart(); e2 = ev(); stage(); at_mid(); r = wait(lambda: al("done") == 1, 40); time.sleep(2.5)
        at_mid(); chk(f"stopped at tick {e} (was {e2} after the start): it ends, once", r and ch() == 2 and ev() == -1, (r, ch(), ev())); chk("the chalice is full", wait(full, 12)); chk("the gate is open", sc("#gate_watch_gates", "le.gate") == 1); back(); chk("undone: dry", wait(dry, 12))

def t_restart():
    print("[restart] both states of the chalice and of the gate over a restart"); stage(); fresh(); put("Cam", "drop_source"); wait(lambda: fill() == 1, 3); tv.restart(); stage(); at_mid(); chk("dry, one thing lies on", wait(dry, 10) and fill() == 1, fill()); chk("its channel is awake", wait(lambda: sc("#l") == 1, 4)); tpp("Cam", XC, 85, -606.5, 180); chk("the gate is shut", wait(shut, 12))
    at_mid(); [put("Cam", k) for k in KEYS[1:]]; run_event(); finish(); time.sleep(2); tv.restart(); stage(); at_mid(); chk("full after a restart", wait(full, 10)); chk("four inscriptions once", wait(lambda: count("@e[type=minecraft:text_display,tag=le.chl_lbl]") == 4, 6)); tpp("Cam", XC, 85, -606.5, 180); chk("the gate is open", wait(opened, 12)); back(); chk("shut again", wait(shut, 6))

def lit(b): return "state: 1" in R(f"data get storage last_ember:bonfires by.b{b}")
def biome(x, y, z, b): return passed(f"execute if biome {x} {y} {z} last_ember:{b}")
VALE = (-935, 84, -150); LAKE = (-930, 55, -215); HARB = (-1255, 66, 170); LEDGE = (CX, F + 1, CZ)
def t_fade():
    print("[fade]"); stage(); fresh(); R("data get storage last_ember:bonfires by"); B = [int(l.split()[0]) for l in open(os.path.join(ROOT, "bonfires/bonfires.txt"), encoding="utf-8") if re.match(r"\d+ ", l) and " r2" in l]
    for b in B: R(f"execute if data storage last_ember:bonfires by.b{b} run data merge storage last_ember:bonfires {{by:{{b{b}:{{state:1}}}}}}")
    h0 = [n for n in B if lit(n)]; a0 = biome(*LEDGE, "healing_vale"); run_event(); chk("the event ends", finish()); time.sleep(3)
    chk("the valley under the ledge has faded", wait(lambda: biome(*VALE, "healing_vale_faded"), 20)); chk("the ledge and the water in the chalice keep their colour", a0 and all(biome(CX + i, F + 1, CZ + j, "healing_vale") for i, j in ((0, 0), (-8, -4), (8, 4), (-3, -8), (3, -8), (0, 9)))); chk("the Black Lake is clear", sc("#heal", "le.bw") == 1 or wait(lambda: biome(*LAKE, "black_lake_healed"), 20))
    tpp("Cam", *HARB[:1], 90, HARB[2]); R("gamemode spectator Cam"); chk("the Harbor has faded", wait(lambda: biome(*HARB, "rotting_harbor_faded"), 25)); out_ = [n for n in h0 if not lit(n)]; on = [n for n in h0 if lit(n)]; print("        out:", out_, "burning:", on); chk("the fires of Р2 are out but 13 and 22", set(on) == {13, 22} & set(h0) and {13, 22} <= set(h0), (h0, on)); R("gamemode survival Cam"); at_mid(); back()
    chk("undone: the valley is back", wait(lambda: biome(*VALE, "healing_vale"), 25)); chk("the lake is black again", wait(lambda: biome(*LAKE, "black_lake"), 25)); chk("the fires burn", all(lit(n) for n in h0), [n for n in h0 if not lit(n)])

def t_reset():
    print("[reset]"); stage(); fresh()
    for i in (1, 2):
        run_event(); chk(f"run {i}: ends", finish() and ch() == 2, ch()); chk("full", wait(full, 3)); back(); time.sleep(0.5); chk("reset: chapter 1, nothing lies, every key is free", ch() == 1 and fill() == 0 and al("done") == 0 and all("st: 0" in R(f"data get storage last_ember:keys k.{k}") for k in KEYS), (ch(), fill())); chk("the bars and the dry chalice are back", wait(dry, 5)); chk("nothing fell out", count(f"@e[type=minecraft:item,x={CX - 14},y={F - 6},z={CZ - 14},dx=28,dy=14,dz=30]") == 0)
        chk("the gate's flag is shut", sc("#gate_watch_gates", "le.gate") == 0 and sc("#open_r3", "le.gate") == 0)

def walk(p, x, y, z, yaw, t): tpp(p, x, y, z, yaw); time.sleep(0.5); tc.act(p, "!fwd_on"); time.sleep(t); tc.act(p, "!fwd_off"); time.sleep(0.4); return pos(p)
LANDED = [0]
def pearl(p, x, y, z, tx, ty, tz):
    """a pearl thrown by the client; where the player stands when it has landed (LANDED counts those which flew and landed)"""
    R(f"item replace entity {p} weapon.mainhand with minecraft:ender_pearl 4"); tpp(p, x, y, z); time.sleep(0.5); look(p, tx, ty, tz); time.sleep(0.4); tc.act(p, "!use")
    left = wait(lambda: not passed(f"execute if items entity {p} weapon.mainhand minecraft:ender_pearl[count=4]"), 2, 0.1); land = wait(lambda: not passed("execute if entity @e[type=minecraft:ender_pearl]"), 9, 0.2); time.sleep(0.3)
    LANDED[0] += bool(left and land); q = pos(p); R(f"clear {p} minecraft:ender_pearl"); R("kill @e[type=minecraft:ender_pearl]"); return q
def through(q): return q[2] < -620
def set_gate(v): R(f"function last_ember:gate/{'open' if v else 'close'} {{id:\"{GATE}\"}}")
def t_gate():
    print("[gate]"); stage(); back(); S = -613.5; tpp("Cam", XC, 85, S, 180); tpp("Cam2", XC + 3, 85, -596.5, 180); chk("shut", wait(shut, 8)); q = walk("Cam", XC, 85, -611.5, 180, 3); chk("on foot: the grille holds", -615.5 < q[2] < -613.5, q)
    LANDED[0] = 0
    for n, a, t in (("through the grille", (XC, 85, -611.5), (XC, 87.5, -640)), ("high through the grille", (XC, 85, -608.5), (XC, 91.5, -616)), ("over the gatehouse", (XC, 85, -604.5), (XC, 112, -620)), ("over a tower", (-886.5, 85, -604.5), (-887, 120, -620)), ("along the rock", (-874.5, 85, -601.5), (-873.4, 118, -620)), ("into the grille from the side", (-884.5, 85, -613.2), (-879, 88, -620))):
        q = pearl("Cam", *a, *t); chk(f"a pearl {n}: this side ({q[0]:.1f} {q[1]:.1f} {q[2]:.1f})", not through(q), q)
    chk(f"the pearls did fly and land ({LANDED[0]} of 6)", LANDED[0] == 6, LANDED[0])
    # from above: on the roof, on the wall, on the towers, beside the rock: walking and jumping north
    for n, a in (("the roof of the gatehouse", (XC, 99, -616.5)), ("the west tower", (-886.5, 112, -619.0)), ("the east tower", (-874.5, 112, -619.0)), ("the merlons of the tower at the rock", (-888.5, 112, -618.3))):
        tpp("Cam", *a, 180); time.sleep(0.4); tc.act("Cam", "!jump_on"); tc.act("Cam", "!fwd_on"); time.sleep(3.5); tc.act("Cam", "!fwd_off"); tc.act("Cam", "!jump_off"); q = pos("Cam"); chk(f"from {n} north: this side", not through(q), q)
    # chorus: whoever lands beyond is sent back
    n = 0; far = []; tpp("Cam", XC, 85, S, 180); R("gamemode survival Cam")
    for i in range(16):
        tpp("Cam", XC + (i % 5 - 2) * 0.8, 85, S, 180); R("item replace entity Cam weapon.mainhand with minecraft:chorus_fruit"); R("item modify entity Cam weapon.mainhand {type:\"minecraft:set_components\",components:{\"minecraft:consumable\":{consume_seconds:0.1f,on_consume_effects:[{type:\"minecraft:teleport_randomly\",diameter:16.0f}]},\"minecraft:food\":{nutrition:0,saturation:0.0f,can_always_eat:true}}}"); time.sleep(0.15); tc.act("Cam", "!use_on"); time.sleep(0.5); tc.act("Cam", "!use_off"); time.sleep(0.5); q = pos("Cam"); n += abs(q[2] - S) > 0.3 or abs(q[0] - XC) > 2; far += [q] if through(q) or q[2] < -615.6 and 85 <= q[1] < 93 and abs(q[0] - XC) < 2.8 else []      # inside: between the two grilles (beside the gatehouse the ground is open)
    chk(f"chorus, 16 times ({n} jumps): never beyond, never inside", n >= 5 and not far, (n, far)); R("clear Cam")
    # opening while its chunks are loaded and while they are not
    tpp("Cam", XC, 85, -606.5, 180); set_gate(1); chk("opened before the eyes", wait(opened, 4)); q = walk("Cam", XC, 85, -611.5, 180, 6.5); chk("on foot through it", q[2] < -627, q); q = pearl("Cam", XC, 85, -608.5, XC, 91, -640); chk("open: the same pearl flies through", through(q), q); q = walk("Cam", XC, 85, -629.5, 0, 6.5); chk("and back", q[2] > -614, q); q = pearl("Cam", -886.5, 85, -604.5, -887, 120, -620); chk("open: over the tower is still shut", not through(q), q)
    set_gate(0); chk("shut again", wait(shut, 4)); [tpp(p, *HUB) for p in BOTH]; time.sleep(8); chk("its chunks are away", not passed("execute if loaded -881 85 -620"), "loaded"); set_gate(1); time.sleep(2); tpp("Cam", -890.5, 87, -572.5, 180); chk("opened while nobody was there: open at the first visit", wait(opened, 25)); set_gate(0); chk("and shut", wait(shut, 6))

def t_north():
    print("[north] from the side of Р3 while the gate is shut"); stage(); back(); tpp("Cam", XC, 85, -606.5); wait(shut, 8); N = -627.5; q = walk("Cam", XC, 85, -630.5, 0, 3); chk("on foot: the grille holds", q[2] < -625.8, q)
    for n, a, t in (("through the grille", (XC, 85, -630.5), (XC, 87.5, -600)), ("over the gatehouse", (XC, 85, -637.5), (XC, 112, -620)), ("over a tower", (-874.5, 85, -637.5), (-875, 120, -620))): q = pearl("Cam", *a, *t); chk(f"a pearl {n}: stays north", q[2] < -620, q)
    tpp("Cam", XC, 99, -625.5, 0); time.sleep(0.4); tc.act("Cam", "!jump_on"); tc.act("Cam", "!fwd_on"); time.sleep(3); tc.act("Cam", "!fwd_off"); tc.act("Cam", "!jump_off"); q = pos("Cam"); chk("from the roof south: stays north", q[2] < -620, q); at_mid()

ADV = "@e[type=minecraft:mannequin,tag=le.advisor]"
def adv(): m = re.findall(r"(-?[\d.]+)d", R(f"data get entity {ADV[:-1]},limit=1] Pos")); return [float(v) for v in m]
def cur(): return sc("#cur", "le.grv")
FIRE, PLAT = (-908.5, 81, -34.5), (-949.5, 109, -183.5); GROVE = (-404.5, 137, 71.5)
def click_adv(p, q, d=(-1.9, 0.6)): tpp(p, q[0] + d[0], q[1], q[2] + d[1]); time.sleep(0.4); look(p, q[0], q[1] + 1.4, q[2]); time.sleep(0.4); st(p, 0, "le.awin"); tc.act(p, "!use"); wait(lambda: sc(p, "le.awin") > 0, 2, 0.1); return sc(p, "le.awin")
def keys(v): [R(f"data modify storage last_ember:keys k.{k}.got set value {v}b") for k in KEYS]
def t_advisor():
    print("[advisor]"); stage(); back(); keys(0); R("function last_ember:grove/advisor_free"); R("scoreboard players add #met le.grv 1"); [R(f"tag {p} remove le.amet") for p in BOTH]
    tpp("Cam", -935.5, 82, -62.5); tpp("Cam2", -937.5, 82, -62.5); chk("somebody in Р2 after chapter I: he stands by the bonfire 13", wait(lambda: cur() == 4, 12), cur()); time.sleep(3); chk("there he is, once", count(ADV) == 1 and math.dist(adv(), FIRE) < 0.6, (count(ADV), adv()))
    for p, d in (("Cam", (-1.9, 0.3)), ("Cam2", (-1.2, -1.6))): chk(f"{p}, never in the Grove: the window of Р2", click_adv(p, FIRE, d) == 6, sc(p, "le.awin"))
    for n in range(8, 13): R(f"execute as Cam run trigger le.atrig set {n}"); chk(f"button {n}: its answer", wait(lambda: sc("Cam", "le.awin") == n + 10, 2), sc("Cam", "le.awin"))
    R("execute as Cam run trigger le.atrig set 1"); chk("more: the window again", wait(lambda: sc("Cam", "le.awin") == 6, 2)); chk("they still have not met", not passed("execute if entity @a[name=Cam,tag=le.amet]")); [tc.act(p, "!sneak_off") for p in BOTH]
    # the platform: only when every key was taken; nobody within 12 of either point
    keys(1); time.sleep(3); chk("two talk to him: he stays", cur() == 4, cur()); tpp("Cam", CX + 0.5, 109, CZ + 9); tpp("Cam2", CX - 6.5, 109, CZ + 7); time.sleep(4); print("        on the platform:", cur()); tpp("Cam", -936.5, 85, -160.5); tpp("Cam2", -937.5, 85, -160.5)
    chk("every key taken: he waits on the platform", wait(lambda: cur() == 5, 12), cur()); time.sleep(3); chk("there, once", count(ADV) == 1 and math.dist(adv(), PLAT) < 0.6, (count(ADV), adv())); [R(f"tag {p} remove le.amet") for p in BOTH]
    for p, d in (("Cam", (-1.8, 0.4)), ("Cam2", (-1.6, -1.4))): chk(f"{p}, never in the Grove: the window of the platform", click_adv(p, PLAT, d) == 7, sc(p, "le.awin"))
    [tc.act(p, "!sneak_off") for p in BOTH]; tv.restart(); stage(); at_mid(); time.sleep(4); chk("after a restart: once, there", count(ADV) == 1 and cur() == 5 and math.dist(adv(), PLAT) < 0.6, (count(ADV), cur()))
    # the team is apart: one in the Grove, one in Р2: no running to and fro
    keys(0); tpp("Cam2", *GROVE); tpp("Cam", -935.5, 82, -62.5); wait(lambda: cur() == 4, 12); time.sleep(2); g = sc("#agen", "le.grv"); time.sleep(12); chk("one in the Grove, one in Р2: he stands still", cur() == 4 and sc("#agen", "le.grv") == g and count(ADV) == 1, (cur(), g, sc("#agen", "le.grv")))
    # chapter II is done: back in the Grove
    R("function last_ember:altar/set_chapters {n:2}"); tpp("Cam", *HUB); time.sleep(2); tpp("Cam2", *GROVE); chk("after chapter II: in the Grove", wait(lambda: cur() in (0, 1), 12), cur()); time.sleep(3); chk("once", count(ADV) == 1, count(ADV)); tpp("Cam2", *GROVE); R("tag Cam2 add le.amet"); R("scoreboard players operation Cam2 le.ametg = #met le.grv"); a = adv(); tpp("Cam2", a[0], a[1], a[2] - 1.4) if cur() == 0 else tpp("Cam2", a[0] + 1.5, a[1], a[2]); time.sleep(0.5); st("Cam2", 0, "le.awin"); fn("Cam2", "grove/menu"); chk("his words after chapter II", sc("Cam2", "le.awin") == 8, sc("Cam2", "le.awin")); tc.act("Cam2", "!sneak_off"); back(); at_mid()

def t_zones():
    print("[zones]"); stage(); fresh(); gm = lambda g: passed(f"execute if entity @a[name=Cam,gamemode={g}]")
    for n, q, g in (("the platform", MID, "adventure"), ("the pit", (CX + 0.5, F - 4, CZ + 0.5), "adventure"), ("the stair", (-941.8, 95, -192.5), "adventure"), ("the mouth of the stair", (-942, 85, -183.0), "adventure"), ("the meadow under it", (-935.5, 84, -160.5), "survival"), ("the Watch gate", (XC, 85, -613.5), "adventure"), ("the square", (-884.5, 85, -600.5), "adventure"), ("the gorge south of it", (-892.5, 91, -558.5), "survival")): tpp("Cam", *q); chk(f"{n}: {g}", wait(lambda: gm(g), 4), pos("Cam"))
    at_mid(); time.sleep(1); R(f'summon minecraft:zombie {CX}.5 {F + 1} {CZ + 9} {{Tags:["le.chltest"],Silent:1b}}'); time.sleep(2.6); chk("the platform: no monsters", count("@e[tag=le.chltest]") == 0)

PT = [str(v) for v in (MID[0], MID[1], MID[2], CX - 5.5, F + 1, CZ + 7.5)]
def profile():
    import glob, zipfile
    d = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(d)); R("perf start"); wait(lambda: set(glob.glob(d)) - old, 30, 1); time.sleep(2); z = max(set(glob.glob(d)) - old, key=os.path.getmtime); t = zipfile.ZipFile(z).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]
    ms = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1)); f = lambda pat: round(sum(map(float, re.findall(r"function last_ember:(?:%s)\(\d+/\d+\) - [\d.]+%%/([\d.]+)%%" % pat, t))) / 100 * ms, 4); return f("region/r2_(?:second|quick)"), f("altar/tick"), t
def t_perf():
    print("[perf]"); stage(); fresh(); put("Cam", "drop_source"); put("Cam", "shell_sea_gods"); put("Cam", "anchor_drowned"); at_mid(); at_mid("Cam2", 2); time.sleep(3); v = profile(); chk("two at the Chalice, three things on it: at most 0.2 ms per tick", 0 < v[0] <= 0.2, v[:2]); print("        region cycles, altar:", v[:2])
    put("Cam", "stone_black_water"); carrier("Cam"); at_mid(); wait(lambda: (ev() or -1) > 0, 5, 0.05); v = profile(); chk("the event: at most 0.5 ms per tick", v[0] + v[1] <= 0.5, v[:2]); print("        during the event:", v[:2]); finish(); back(); tpp("Cam", *HUB); tpp("Cam2", 8.5, 103, 4.5); time.sleep(8); v = profile(); chk("nobody in Р2: 0.00", v[0] <= 0.01, v[:2]); print("       ", v[:2])
ALL = "build water peds side event half restart fade reset gate north advisor zones perf".split()
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL:
        t1 = time.time(); globals()["t_" + k](); print(f"   ({time.time() - t1:.0f} s)", flush=True)
    R("tick rate 20"); R("time set 6000"); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
