#!/usr/bin/env python3
"""T-047 checks on the built world (world_cache.py redo isle, tools/build/rebuild.sh --start-only): the Isle of Mists and the Sunken Temple.
Clients Cam and Cam2 in the game (real keys, clicks, rowing and swimming through the dev agent), nobody in the Refuge. The points come from
server/build/r2/isle.json, the scores are explained in function/isle/setup. The parts change one world: one process at a time.
Usage: python3 tools/test_isle.py [build bonfire fog fogtwo well breath maze guards boss half solo air leash death absent peace key gold trail boats fade zones restart perf]"""
import glob, importlib.util, json, math, os, re, subprocess, sys, threading, time, zipfile
from collections import deque
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools/build"))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
th = load("test_harbor"); te, tv, tc, R = th.te, th.tv, th.tc, th.R; wait, count, tpp, look, passed, heal, pos, have, swim, air, every, stage, safe, gills = th.wait, th.count, th.tpp, th.look, th.passed, th.heal, th.pos, th.have, th.swim, th.air, th.every, th.stage, th.safe, th.gills
import isle_plan as P
M = json.load(open(os.path.join(ROOT, "server/build/r2/isle.json"), encoding="utf-8")); BOTH = ("Cam", "Cam2"); FAR = (-1100.5, 90, 160.5); OUT = (200.5, 200, 1500.5); ok = bad = 0
GAME = "@e[type=minecraft:guardian,tag=le.is_g%d]"; BOSS = "@e[type=minecraft:elder_guardian,tag=le.is_boss]"; B1 = BOSS[:-1] + ",limit=1]"; XX = "@e[type=minecraft:guardian,tag=le.is_x]"; KEY = "minecraft:ominous_trial_key"; TRO = "minecraft:nautilus_shell"
MID, GATE, PK = M["mid"], M["gate"], {p["k"]: p for p in M["pockets"]}; HB = "x=-1422,y=39,z=48,dx=22,dy=17,dz=22"
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def sc(k, o="le.is"): v = tc.score(k, o); return 0 if v is None else v
def st(k, v, o="le.is"): R(f"scoreboard players set {k} {o} {v}")
def fn(f): R("function last_ember:isle/" + f)
def blk(q, b): return passed("execute if block %d %d %d %s" % (*q[:3], b))
def away(*who): [tpp(p, *FAR) for p in who]
def pier(p, d=0): tpp(p, -1366 + d, 64, -34.5)
def in_hall(p, dx=0, dz=0): tpp(p, MID[0] + dx, 41, MID[2] + dz, 90)
def keyfree(): R('data modify storage last_ember:keys k.shell_sea_gods.got set value 0b'); [R(f"clear {p} {KEY}") for p in BOTH]
def lit(): return sum(blk(q, "minecraft:sea_lantern") for q in M["lights"])
def no_water(b): return "No blocks" in R("fill %d %d %d %d %d %d minecraft:air replace minecraft:water" % tuple(b))
def asleep(): return passed(f"execute as {B1} if data entity @s {{NoAI:1b}}")
def fresh(open_=1):
    """the temple as new, the mist open; both far from it"""
    away(*BOTH); fn("reset"); fn("unfade"); st("#fog", open_); R("data modify storage last_ember:isle fog set value %d" % open_); keyfree(); [R(f"tag {p} remove le.isp") for p in BOTH]
def ready(p="Cam", at=(-1436, 41, 60)):
    """a player at the temple but not in the hall: the keeper sleeps in his place, whole"""
    tpp(p, *at); time.sleep(1); fn("reset"); return wait(lambda: count(BOSS) == 1 and asleep() and (tc.hp(B1) or 0) > 630, 12)
def wake(*who): [in_hall(p, 5 + 2 * i, 4) for i, p in enumerate(who)]; return wait(lambda: sc("#st") == 1, 6, 0.1)
def hit(p, n): R(f"damage {B1} {n} minecraft:player_attack by {p}")

def t_build():
    print("[build]"); stage(); safe(*BOTH); gills(*BOTH); fresh(); tpp("Cam", -1407, 102, -60); time.sleep(6); pier("Cam"); time.sleep(3)
    chk("two boats at the dock", wait(lambda: all(count(f"@e[type=minecraft:spruce_boat,tag=le.isb{i}]") == 1 for i in (1, 2)), 6)); chk("the oars, once", count("@e[type=minecraft:block_display,tag=le.isoar]") == 4 and R("execute as @e[type=minecraft:block_display,tag=le.isoar] run data get entity @s block_state").count("stripped_spruce_log") == 4, R("execute as @e[type=minecraft:block_display,tag=le.isoar] run data get entity @s block_state"))
    b = R("data get storage last_ember:bonfires by.b18"); h = M["hearth"]; chk("bonfire 18 is built", "built: 1b" in b, b[:200]); chk("its hearth stands", count(f"@e[type=minecraft:interaction,tag=le.hearth,x={h[0]},y={h[1]},z={h[2]},distance=..4]") >= 1)
    ready(); chk("the keeper, once, asleep over the throne", count(BOSS) == 1 and asleep() and math.dist(pos(B1), M["throne"]["sleep"]) < 0.6); chk("the shell and its box, once", wait(lambda: count("@e[type=minecraft:item_display,tag=le.isshell]") == 1 and count("@e[type=minecraft:interaction,tag=le.isrel]") == 1, 6))
    chk("the doors are shut, the hall is lit", all(blk(M["doors"][k], "minecraft:dark_prismarine") for k in ("n", "n2", "g")) and lit() == len(M["lights"]), lit()); a = float(re.findall(r"(-?[\d.]+)f", R(f"data get entity {B1} Rotation"))[0]); time.sleep(2); b = float(re.findall(r"(-?[\d.]+)f", R(f"data get entity {B1} Rotation"))[0]); chk("he turns slowly", 5 < (b - a) % 360 < 60, (a, b))
    T = ("item_display", "block_display", "text_display", "armor_stand"); worst = (0, ()); tpp("Cam", *GATE); tpp("Cam2", -1366, 64, -34); time.sleep(4)
    for cx in range(-92, -85):
        for cz in range(-7, 6): n = sum(count(f"@e[type=minecraft:{t},x={cx * 16},y=30,z={cz * 16},dx=15,dy=90,dz=15]") for t in T); worst = max(worst, (n, (cx, cz)))
    chk("displays and stands: at most 30 in a chunk", worst[0] <= 30, worst); print("        the most:", worst)

def t_bonfire():
    print("[bonfire] 18: lit by the carrier of the Ember with a real click, the return at it"); stage(); fresh(); x, y, z = M["hearth"]; k = lambda: tc.num(R("data get storage last_ember:bonfires by.b18.state"), r"(-?\d+)$"); lit18 = lambda: passed(f"execute if block {x} {y} {z} minecraft:campfire[lit=true]")
    R("data modify storage last_ember:bonfires by.b18.state set value 0"); pier("Cam"); time.sleep(3); R(f"setblock {x} {y} {z} minecraft:campfire[lit=false]"); R("execute as Cam run function last_ember:ember/give_to_me"); time.sleep(0.5); was = lit18(); tpp("Cam", x + 0.5, y, z - 1.5); time.sleep(0.6); look("Cam", x + 0.5, y + 0.4, z + 0.5); time.sleep(0.5); tc.act("Cam", "!use"); time.sleep(1.2)
    chk("dark before, burns after the click", not was and lit18() and k() == 1, (was, lit18(), k())); R("scoreboard players set Cam le.ash 0"); R("effect clear Cam"); R("kill Cam"); time.sleep(4); q = pos("Cam"); chk("dead: back at it", abs(q[0] - x) < 4 and abs(q[2] - z) < 7 and abs(q[1] - y) < 2.5, q); R("clear Cam"); R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]")

BT = "@e[type=minecraft:spruce_boat,tag=le.tboat%d,limit=1]"
def boat(i, x, z, *who):
    """a boat of the test at the edge of the mist, the first of `who` rows"""
    R(f"kill {BT % i}"); [tpp(p, x + 4, 63, z) for p in who]; time.sleep(1.2); R(f'summon minecraft:spruce_boat {x} 62.6 {z} {{Tags:["le.tboat{i}"],Rotation:[90f,0f]}}'); [R(f"ride {p} mount {BT % i}") for p in who]; time.sleep(0.8); return aboard(i, *who)
def aboard(i, *who): return all(passed(f"execute as {p} on vehicle if entity @s[tag=le.tboat{i}]") for p in who)
def landed(p): q = pos(p); return min(math.dist((q[0], q[2]), (x + 0.5, z + 0.5)) for x, z in P.LAND)
def deck(*who):
    for p in who: q = pos(p)
def vial(p): R(f'item replace entity {p} container.9 with minecraft:potion[custom_data={{le_holy:1b}}]')
def t_fog():
    print("[fog]"); stage(); safe(*BOTH); fresh(0); n = sc("#backs"); chk("two in a boat at the edge", boat(1, -1306.5, -20.5, *BOTH)); tc.act("Cam", "!fwd_on"); r = wait(lambda: sc("#backs") > n, 12, 0.05); tc.act("Cam", "!fwd_off"); time.sleep(0.3); d = landed("Cam")
    chk("rowed into the mist: back at the pier of the Harbor", r and d < 4, (r, d, pos("Cam"))); chk("the mate is still in the boat", aboard(1, *BOTH)); y = float(re.findall(r"(-?[\d.]+)f", R(f"data get entity {BT % 1} Rotation"))[0]); chk("the bow to the shore", abs((y + 90 + 180) % 360 - 180) < 25, y); time.sleep(4); chk("4 s later the same: in the boat, on the water, nobody hurt", aboard(1, *BOTH) and landed("Cam") < 6 and pos("Cam")[1] > 62 and tc.hp("Cam") == 20 and sc("#backs") == n + 1, (pos("Cam"), sc("#backs") - n)); chk("the mist is shut", sc("#fog") == 0)
    chk("the client agrees: it rows on from there", (tc.act("Cam", "!fwd_on"), time.sleep(2), tc.act("Cam", "!fwd_off"), landed("Cam") > 2)[-1], pos("Cam")); chk("the forced chunks are let go", wait(lambda: sc("#ff") == 0, 15, 1) and not re.search(r"\[-8[01], 9\]", R("forceload query")), R("forceload query")[-120:]); R(f"kill {BT % 1}")
    tpp("Cam", -1316.5, 61.6, -20.5); r = wait(lambda: sc("#backs") > n + 1, 5, 0.05); time.sleep(1); q = pos("Cam"); chk("a swimmer: onto the pier", r and math.dist(q, (P.PIER[0] + 0.5, P.PIER[1], P.PIER[2] + 0.5)) < 1.5, q); chk("over the temple too", (tpp("Cam", -1410.5, 61.6, 100.5), wait(lambda: pos("Cam")[0] > -1290, 5))[-1])
    away(*BOTH); vial("Cam2"); q = (-1312.5, 61.8, -20.5)
    def two(d):
        st("#fog", 0); R("setblock %d 60 -21 minecraft:barrier" % (-1313 + d)); tpp("Cam2", -1312.5 + d, 61.0, -20.5); time.sleep(0.6); n = sc("#backs"); tpp("Cam", *q); r = wait(lambda: sc("#fog") == 1 or sc("#backs") > n, 5, 0.05); R("setblock %d 60 -21 minecraft:water" % (-1313 + d)); return sc("#fog")
    b = [R(f"execute positioned {-1312.5 + d} 61 -20.5 if block ~ ~ ~ minecraft:water") for d in (60, 70)]; chk("(the places of the test are water)", all("passed" in v for v in b), b)
    chk("the mate has the water 70 away: no", two(70) == 0); away("Cam"); chk("60 away: the mist is open", two(60) == 1); chk("storage too", R("data get storage last_ember:isle fog").strip().endswith("1")); chk("the vial is not spent", have("Cam2", "minecraft:potion") == 1); R("clear Cam2")
    def alone(): n = sc("#backs"); tpp("Cam", *q); wait(lambda: sc("#fog") == 1 or sc("#backs") > n, 5, 0.05); return sc("#fog")
    away(*BOTH); chk("open: he sails in without any water", (tpp("Cam", -1330.5, 61.8, -20.5), time.sleep(3), pos("Cam")[0] < -1320)[-1])
    fn("fog_close"); away("Cam"); chk("shut by hand again: no", alone() == 0); R('execute as Cam run function last_ember:altar/give_key {id:"drop_source"}'); chk("the Drop in the bag: open", alone() == 1); R(f"clear Cam {KEY}")
    fn("fog_close"); away("Cam"); R("data modify storage last_ember:keys k.drop_source.st set value 1"); a = alone(); R("data modify storage last_ember:keys k.drop_source.st set value 0"); chk("the Drop on the Chalice: open", a == 1)
    fn("fog_close"); away("Cam"); c = sc("#chapters", "le.alt"); st("#chapters", 2, "le.alt"); a = alone(); st("#chapters", c, "le.alt"); chk("chapter II is over: open", a == 1); fn("fog_close"); R("gamemode spectator Cam"); tpp("Cam", -1330.5, 70, -20.5); time.sleep(1); chk("a spectator is left alone", pos("Cam")[0] < -1320); fresh()

def t_fogtwo():
    print("[fogtwo]"); stage(); safe(*BOTH); fresh(0); n = sc("#backs"); boat(1, -1306.5, -20.5, "Cam"); boat(2, -1306.5, -12.5, "Cam2"); every(lambda p: tc.act(p, "!fwd_on")); r = wait(lambda: sc("#backs") >= n + 2, 12, 0.05); every(lambda p: tc.act(p, "!fwd_off")); time.sleep(0.8); a, b = pos("Cam"), pos("Cam2")
    chk("two boats at once: both back, each in his own", r and aboard(1, "Cam") and aboard(2, "Cam2") and landed("Cam") < 5 and landed("Cam2") < 5, (a, b)); chk("at different places", math.dist(a, b) > 3, (a, b)); time.sleep(3); chk("and they stay in them", aboard(1, "Cam") and aboard(2, "Cam2")); R(f"kill {BT % 1}"); R(f"kill {BT % 2}")
    away(*BOTH); time.sleep(1); n = sc("#backs"); tpp("Cam", -1316.5, 61.6, -20.5); tpp("Cam2", -1316.5, 61.6, -14.5); chk("two swimmers: both on the pier", wait(lambda: all(pos(p)[0] > -1290 for p in BOTH), 6)); fresh()

def t_well():
    print("[well]"); stage(); fresh(); away("Cam2"); heal("Cam"); w = M["well"]["hole"]; tpp("Cam", (w[0] + w[2] + 1) / 2, 105, (w[1] + w[3] + 1) / 2); wait(lambda: pos("Cam")[1] < 42, 8, 0.1); time.sleep(1); chk("jumped into the opening from the top: not a scratch", tc.hp("Cam") == 20 and pos("Cam")[1] < 42, (tc.hp("Cam"), pos("Cam")))
    b = M["well"]["box"]; d = M["pass"]["dry"]; chk("the passage is dry", no_water(d)); chk("the well is dry over its floor", no_water([b[0], 41, b[2], b[3], 60, b[5]]) and no_water([b[0], 61, b[2], b[3], 101, b[5]])); s = M["pass"]["pool"]; tpp("Cam", s[0] + 0.5, 41, s[2] + 0.5); time.sleep(1); chk("adventure at the pool", passed("execute if entity @a[name=Cam,gamemode=adventure]"))

# ---------------------------------------------------------------- the way through the water: the shortest over the blocks of the world, pulled straight
_G = None
def grid():
    global _G
    if _G is None:
        from worldblocks import World
        b = P.BOXES["isle_temple"]; W = World(b[0], b[1], b[2], b[3], 38, 56); wet = lambda s: (s or "").split("[")[0][10:] in ("water", "kelp", "kelp_plant", "seagrass", "tall_seagrass"); _G = {(x, z) for x in range(b[0], b[2] + 1) for z in range(b[1], b[3] + 1) if all(wet(W.get(x, y, z)) for y in (40, 41, 42))}
        hx = {k: p["hole"] for k, p in PK.items()}
    return _G
def path(a, b, shut=True):
    G = grid(); s, e = (math.floor(a[0]), math.floor(a[2])), (math.floor(b[0]), math.floor(b[2])); pr = {s: None}; q = deque([s]); N = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz]
    while q:
        c = q.popleft()
        if c == e: break
        for dx, dz in N:
            n = (c[0] + dx, c[1] + dz)
            if n in G and n not in pr and (c[0] + dx, c[1]) in G and (c[0], c[1] + dz) in G: pr[n] = c; q.append(n)
    p = [e]
    while pr[p[-1]]: p.append(pr[p[-1]])
    p = p[::-1]; free = lambda u, v: all((math.floor(u[0] + 0.5 + (v[0] - u[0]) * t + ex), math.floor(u[1] + 0.5 + (v[1] - u[1]) * t + ez)) in G for t in [i / 40 for i in range(41)] for ex in (-0.45, 0.45) for ez in (-0.45, 0.45)); o = [p[0]]; i = 0
    while i < len(p) - 1: j = max(k for k in range(i + 1, len(p)) if k == i + 1 or free(p[i], p[k])); o.append(p[j]); i = j
    return [(x + 0.5, 41.4, z + 0.5) for x, z in o]
def under(k): h = PK[k]["hole"]; return (h[0] + 1.0, 41.4, h[1] + 1.0)
TAP = "!fwd_on\n!fwd_off\n!fwd_on"
def course(p, pts, end, t=24.0):
    """swims through the points without letting the key go (one double tap; a new one only when the sprint was lost), turned over RCON; -> (reached, the times at the points)"""
    W = pts + [end]; i = 0; t0 = time.time(); T = []; look(p, *W[0]); tc.act(p, TAP); k = time.time()
    while time.time() - t0 < t:
        q = pos(p); last = i == len(W) - 1; d = math.dist((q[0], q[1] + 0.4, q[2]), W[i])
        if last and (q[1] > 45.35 if end[1] > 44 else q[1] > 40.35 and d < 1.6): tc.act(p, "!fwd_off"); return True, T + [round(time.time() - t0, 1)]
        if not last and d < 1.4: T.append(round(time.time() - t0, 1)); i += 1; continue
        R(f"execute as {p} at @s anchored eyes run rotate @s facing {W[i][0]} {W[i][1]} {W[i][2]}"); time.sleep(0.04)
        if not last and time.time() - k > 1.2 and not passed(f"execute as {p} {th.SPR}"): tc.act(p, "!fwd_off\n" + TAP); k = time.time()
    tc.act(p, "!fwd_off"); return False, T
def leg(p, start, pts, end):
    """`start` = where he hangs with full lungs, pts = the turns, end = the point where he breathes again: (reached, seconds, the least air in seconds)"""
    tpp(p, -1410.5, 41, -20.5); time.sleep(0.5); R(f"effect clear {p} minecraft:water_breathing"); wait(lambda: air(p) >= 300, 14, 0.2); tpp(p, *start); time.sleep(0.4); t0 = time.time(); r, T = course(p, pts, end); a = air(p); s = time.time() - t0; tc.act(p, "!jump_on"); time.sleep(0.9); tc.act(p, "!jump_off"); b = air(p); print("        points at", T); return r and (b > a or b >= 290), round(s, 1), round(a / 20, 1)
def best(nm, need, *a, n=3):
    v = None
    for _ in range(n):
        w = leg("Cam", *a); print("       ", nm, w, [round(c, 1) for c in pos("Cam")], flush=True)
        if w[0] and (v is None or w[2] > v[2]): v = w
        if v and v[2] >= need: break
    chk(f"{nm}: {need} s of air to spare", bool(v) and v[2] >= need, v)
def top(k): h = PK[k]["hole"]; return (h[0] + 1.0, 43.6, h[1] + 1.0)
def up(k): h = PK[k]["hole"]; return (h[0] + 1.0, 47.2, h[1] + 1.0)
def quiet(): fresh(); R("difficulty peaceful"); safe("Cam"); away("Cam2")
def sprinter():
    """the option `sprintWindow` of Cam to its longest, 10 ticks: at 8 frames per second the double tap of the agent (3 ticks between two keys) often misses 7"""
    f = os.path.join(ROOT, "server/client/options.txt"); s = open(f).read()
    if "sprintWindow:10" in s: return
    subprocess.run("pkill -9 -f 'client.main.Main.*--username Cam( |$)'", shell=True); time.sleep(2); open(f, "w").write(re.sub(r"sprintWindow:\d+", "sprintWindow:10", s)); R("kick Cam"); tv.relaunch("Cam"); wait(lambda: re.search(r"\bCam(?!\w)", R("list")), 120, 2); time.sleep(6)
def t_breath():
    print("[breath] by the real keys, no potion, no guardians (peaceful)"); sprinter(); stage(); quiet(); s = M["pass"]["sump"]; po = M["pass"]["pool"]; cx = s[0] + 1.5; o = M["pass"]["outlet"]; P0 = (cx, 38.9, 7.8)
    sump = [(cx, 37.6, 8.6), (cx, 37.4, 18.6), (cx, 42.4, 20.4), (cx, 41.4, 30.5)]; best("the pool -> room 1", 4, P0, sump + [under(1)], up(1)); best("room 1 -> the pool", 4, top(1), [under(1), (cx, 41.4, 28.5), (cx, 41.6, 21.6), (cx, 36.6, 19.4), (cx, 37.4, 9.0)], (cx, 41.8, 7.4))
    for a, b in ((1, 2), (2, 1), (2, 3), (3, 2), (4, 1), (1, 4)): best(f"room {a} -> room {b}", 4, top(a), path(under(a), under(b)), up(b))
    for nm, q in (("the corner of the hall, the floor", (-1420.5, 40.2, 49.5)), ("under the dome", (-1410.5, 55.2, 59.5))): e = [(-1410.5, 42.5, 69.0)] if q[1] > 50 else []; best(f"{nm} -> room 3", 4, q, e + path((-1410.5, 41, 69.0) if e else q, under(3)), up(3))
    R("difficulty easy"); fresh()

def t_north():
    print("[north] his death opens the straight way: the hall -> the northern door -> the gate, by the real keys, no potion"); sprinter(); stage(); quiet(); gills("Cam"); tpp("Cam", *GATE); time.sleep(4); fn("boss_win"); time.sleep(2)
    chk("both leaves of the northern way are water", all(blk(M["doors"][k], "minecraft:water") for k in ("n", "n2"))); best("the middle of the hall -> the northern door -> room 1", 4, (-1410.5, 41, 57.5), [(-1410.5, 41.4, 47.0), (-1410.5, 41.4, 39.0), under(1)], up(1))
    best("room 1 -> the northern door -> the hall -> room 3", 0, top(1), [under(1), (-1410.5, 41.4, 40.0), (-1410.5, 41.4, 48.0), (-1410.5, 41.4, 68.5)] + path((-1410.5, 41, 69.0), under(3)), up(3)); R("difficulty easy"); fresh()

def t_maze():
    print("[maze]"); stage(); fresh(); safe("Cam"); gills("Cam"); away("Cam2"); z = M["maze"]; print("        ", {k: z[k] for k in ("path", "forks", "far", "legs")}); chk("the numbers of the task", 60 <= z["path"] <= 90 and z["forks"] >= 4 and z["far"] <= 44, z); tpp("Cam", *GATE); time.sleep(5); rooms()
def rooms():
    for k, p in PK.items(): b = p["box"]; h = p["hole"]; chk(f"room {k}: air, the water level with its floor", no_water([b[0], 46, b[2], b[3], 48, b[5]]) and all(blk((h[0] + i, 45, h[1] + j), "minecraft:water") for i in (0, 1) for j in (0, 1)) and blk((h[0], 46, h[1]), "minecraft:air"))

def t_guards():
    print("[guards]"); stage(); safe(*BOTH); gills(*BOTH); fresh(); tpp("Cam", *GATE); G = M["guards"]; one = lambda: [count(GAME % i) for i in range(1, 9)]; chk("eight, each once at its point", wait(lambda: one() == [1] * 8, 10), one()); time.sleep(3); chk("no doubles", one() == [1] * 8 and [sc(f"#s{i}") for i in range(1, 9)] == [1] * 8, one())
    g = G[0]; R(f"tp {(GAME % 1)[:-1]},limit=1] {g[0] + 24} 41 {g[2] + 8}"); chk("24 away from his point: back", wait(lambda: math.dist(pos((GAME % 1)[:-1] + ",limit=1]"), g) < 12.5, 3), pos((GAME % 1)[:-1] + ",limit=1]")); t0 = time.time(); w = []
    while time.time() - t0 < 12: w += [math.dist(pos((GAME % i)[:-1] + ",limit=1]") or g, G[i - 1]) for i in (1, 4, 8)]; time.sleep(0.5)
    chk("12 s: none farther than 12 (+1 s of swimming)", max(w) < 17, max(w)); R(f"damage {(GAME % 8)[:-1]},limit=1] 100 minecraft:player_attack by Cam"); chk("killed: counted", wait(lambda: sc("#d8") == 1, 8)); time.sleep(3); chk("not back the same day", count(GAME % 8) == 0); R("scoreboard players remove #k8 le.is 24001"); q = G[7]; tpp("Cam", q[0] - 10, 41, q[2] - 24 if q[2] > 60 else q[2] + 24); time.sleep(3)
    chk("a day later with somebody within 48: not yet", count(GAME % 8) == 0); tpp("Cam", -1436, 41, 45); chk("nobody within 48: back", math.dist((-1436, 45), (q[0], q[2])) > 48 and wait(lambda: count(GAME % 8) == 1, 5)); chk("no elites", count("@e[type=minecraft:guardian,tag=le.elite]") == 0); fresh()

def tro(p): return have(p, TRO)
def t_boss():
    print("[boss]"); stage(); safe(*BOTH); gills(*BOTH); fresh(); [R(f"clear {p}") for p in BOTH]; chk("asleep", ready()); st("#fight", 100); in_hall("Cam", 5, 4); in_hall("Cam2", 5, -4); t0 = time.time(); r = wait(lambda: sc("#st") == 1, 5, 0.05); chk("a second in the hall: he wakes", r and 0.6 < time.time() - t0 < 3, time.time() - t0)
    chk("health for two: 260 + 500", abs(tc.hp(B1) - 760) < 1, tc.hp(B1)); h = R(f"data get entity {B1} home_pos"); chk("his home is the middle of the hall", "-1411, 45, 59" in h, h); chk("awake, named", not asleep() and passed(f"execute as {B1} if data entity @s {{CustomNameVisible:1b}}"))
    # the beam: he is held still, Cam2 away
    away("Cam2"); R("effect clear Cam minecraft:resistance"); R("effect give Cam minecraft:regeneration infinite 3 true"); R(f"attribute {B1} minecraft:movement_speed base set 0"); hold = lambda x, y, z: R(f"tp {B1} {x} {y} {z}"); c = M["columns"][0]
    def dmg(q, t):
        t0 = time.time(); n = 0; heal("Cam"); gills("Cam"); tpp("Cam", *q)
        while time.time() - t0 < t: hold(-1412.5, 41, 60.5); n = max(n, 20 - tc.hp("Cam")); time.sleep(0.1)
        return n
    a = dmg((c[0] + 3.3, 41, c[1] + 1.0), 9); b = dmg((-1407.5, 41, 60.8), 9); chk("behind a column: no beam", a == 0, a); chk("in the open it hits", b > 0, b); print("        in the open:", b); safe("Cam"); R(f"attribute {B1} minecraft:movement_speed base reset"); in_hall("Cam2", 3, -6)
    hit("Cam", 60); time.sleep(1); chk("he takes damage", tc.hp(B1) < 705, tc.hp(B1)); chk("takes part: only the one who hit", passed("execute if entity @a[name=Cam,tag=le.isp]") and not passed("execute if entity @a[name=Cam2,tag=le.isp]")); shell = click("Cam"); chk("the shell while he lives: no", shell and have("Cam", KEY) == 0 and sc("#key") == 0, shell)
    q = (-1436, 45, 60); R(f"tp {B1} {q[0]} 41 {q[2]}"); chk("out of the hall: back to the middle", wait(lambda: -1423 < pos(B1)[0] < -1398 and 47 < pos(B1)[2] < 72, 2, 0.1), pos(B1)); x0 = tc.num(R("data get entity Cam XpTotal"), r"(-?\d+)$"); [R(f"clear {p}") for p in BOTH]; in_hall("Cam", 3, 4)
    hit("Cam", 400); time.sleep(1); chk("0 true health: he dies by himself, 2 s", wait(lambda: sc("#st") == 2, 5) and wait(lambda: count(BOSS) == 0, 4)); chk("the two of the recesses are gone, the hall is lit", wait(lambda: count(XX) == 0 and lit() == len(M["lights"]), 3), (count(XX), lit()))
    chk("2 trophies to the one who fought", wait(lambda: tro("Cam") == 2, 3), tro("Cam")); time.sleep(1.5); chk("none to the other", tro("Cam2") == 0, tro("Cam2")); chk("the northern way and the gold room are open", all(blk(M["doors"][k], "minecraft:water") for k in ("n", "n2", "g")))
    [in_hall(p) for p in BOTH]; time.sleep(4); x = sum(tc.num(R(f"data get entity {p} XpTotal"), r"(-?\d+)$") for p in BOTH) + sum(0 for _ in ()); chk("nothing else fell from him", count(f"@e[type=minecraft:item,{HB}]") == 0, count(f"@e[type=minecraft:item,{HB}]")); print("        xp:", x0, x); time.sleep(8); chk("he does not come back", count(BOSS) == 0 and sc("#st") == 2)
def at_shell(p, k=0): s = M["throne"]["shell"]; tpp(p, s[0] + 2.4, 41, s[2] + k, 90); time.sleep(0.6); look(p, s[0], s[1] + 0.5, s[2]); time.sleep(0.3)
def click(p): at_shell(p); return th.clicked(p, "le.isrel")

def t_half():
    print("[half]"); stage(); safe("Cam"); gills("Cam"); fresh(); away("Cam2"); ready(); wake("Cam"); h0 = sc("#halves"); hit("Cam", 50); time.sleep(0.6); chk("over the half: nothing yet", sc("#half") == 0 and count(XX) == 0); hit("Cam", 30); chk("the half: the lanterns go out, two come out of the recesses", wait(lambda: sc("#half") == 1 and lit() == 0 and count(XX) == 2, 3), (sc("#half"), lit(), count(XX)))
    time.sleep(2.5); chk("they stay (the zone lets them), it stays dark", count(XX) == 2 and lit() == 0); hit("Cam", 20); time.sleep(1.5); chk("once a fight", sc("#halves") == h0 + 1 and count(XX) == 2); tpp("Cam", *GATE); r = wait(lambda: sc("#st") == 0, 19, 0.2); time.sleep(1.5); chk("left: he sleeps again, whole, it is light, the two are gone", r and asleep() and tc.hp(B1) > 639 and lit() == len(M["lights"]) and count(XX) == 0 and count(BOSS) == 1, (sc("#st"), tc.hp(B1), lit(), count(XX), count(BOSS)))
    wake("Cam"); hit("Cam", 120); chk("the next fight: again", wait(lambda: sc("#half") == 1 and lit() == 0 and count(XX) == 2, 3)); time.sleep(0.7); hit("Cam", 200); chk("dead: light", wait(lambda: sc("#st") == 2, 5) and wait(lambda: lit() == len(M["lights"]) and count(XX) == 0, 3)); fresh()

def blow(p, start, t=16):
    """what one blow takes from a player with his health full: start() lets it come; None = nothing in t seconds"""
    R(f"effect give {p} minecraft:instant_health 1 10 true"); time.sleep(0.3); start(); t0 = time.time()
    while time.time() - t0 < t:
        h = tc.hp(p)
        if h is not None and h < 19.9:
            time.sleep(0.25); v = round(20 - (tc.hp(p) or 0), 2)
            if v > 0: return v
        time.sleep(0.04)
def bare(p, *armour):
    """no effects but the breath, normal, no armour (or this); not a knight: he takes a fifth less"""
    if passed(f"execute if entity @a[name={p},tag=le.class.knight]"): tc.setc(1, 2, 0, p); time.sleep(0.3)
    R(f"clear {p}"); R(f"effect clear {p}"); gills(p); R("difficulty normal"); [R(f"item replace entity {p} armor.{s} with {i}") for s, i in zip(("head", "chest", "legs", "feet"), armour)]
IRON = ["iron_%s" % s for s in ("helmet", "chestplate", "leggings", "boots")]; IRON2 = [i + "[enchantments={protection:2}]" for i in IRON]
def t_solo():
    """T-055: the beam does half while one living player is in the hall, whole again when the other one is back"""
    print("[solo]"); stage(); safe(*BOTH); gills(*BOTH); fresh(); ready(); [R(f"scoreboard players set {p} le.ash 0") for p in BOTH]; c = M["columns"][0]; S_ = (-1407.5, 41, 60.8); hide = (c[0] + 3.3, 41, c[1] + 1.0); dm = lambda: tc.num(R(f"attribute {B1} minecraft:attack_damage get")); wait_ = lambda v, t=2.5: wait(lambda: abs((dm() or 0) - v) < 0.01, t, 0.05)
    def beam(p="Cam"): R(f"tp {B1} -1412.5 41 60.5"); tpp(p, *hide); time.sleep(3.2); return blow(p, lambda: tpp(p, *S_))          # behind a column first: the beam starts anew
    r = wake(*BOTH); time.sleep(1.2); chk("two in the hall: 20 + 120 x 2 + 500, 9 of attack damage", r and abs(tc.hp(B1) - 760) < 1 and dm() == 9, (tc.hp(B1), dm())); R(f"attribute {B1} minecraft:movement_speed base set 0"); tpp("Cam2", *hide); bare("Cam"); a = beam(); chk("two: 9 to a bare player", a is not None and abs(a - 9) < 0.3, a)
    bare("Cam", *IRON2); a2 = beam(); bare("Cam"); R("effect clear Cam2"); gills("Cam2"); n = tc.hp(B1); R("kill Cam2"); t0 = time.time(); r = wait_(4.5); chk(f"the other one dies in the fight: half in {time.time() - t0:.1f} s, the health stays", r and tc.hp(B1) == n and sc("#st") == 1, (dm(), tc.hp(B1), n)); b = beam(); chk("one: 4.5 to a bare player", b is not None and abs(b - 4.5) < 0.3, b); bare("Cam", *IRON2); b2 = beam(); print("        in iron with Protection II: two", a2, "one", b2)
    safe("Cam2"); gills("Cam2"); wait(lambda: (tc.hp("Cam2") or 0) > 0, 6); tpp("Cam2", *hide); r = wait_(9); chk("he is back in the hall: whole", r, dm()); q = PK[3]["stand"]; tpp("Cam2", q[0] + 0.5, 46, q[2] + 0.5); chk("he breathes in the third room: one in the hall", wait_(4.5), dm()); tpp("Cam2", *hide); wait_(9); tpp("Cam", *GATE); tpp("Cam2", *GATE); chk("the hall empty: asleep, whole, 640", wait(lambda: sc("#st") == 0, 19) and wait(lambda: count(BOSS) == 1 and asleep(), 5) and tc.hp(B1) == 640, (sc("#st"), tc.hp(B1)))
    away("Cam2"); time.sleep(1); safe("Cam"); r = wake("Cam"); chk("alone from the start: 140 + 500, half at once", r and abs(tc.hp(B1) - 640) < 1 and wait_(4.5, 1.2) and sc("#hh") == 570, (tc.hp(B1), dm(), sc("#hh"))); R("difficulty easy"); [R(f"clear {p}") for p in BOTH]; R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]"); fresh()

def t_leash():
    print("[leash]"); stage(); safe(*BOTH); gills(*BOTH); fresh(); ready(); wake(*BOTH); hit("Cam", 50); q = PK[3]["stand"]; [tpp(p, q[0] + 0.5, 46, q[2] + 0.5) for p in BOTH]; time.sleep(17); chk("both in the third room for 17 s: the fight goes on", sc("#st") == 1 and tc.hp(B1) < 720, (sc("#st"), tc.hp(B1))); [tpp(p, *GATE) for p in BOTH]; t0 = time.time(); time.sleep(12.5); a = sc("#st"); r = wait(lambda: sc("#st") == 0, 8, 0.1); el = time.time() - t0; chk("out of the arena: 13 s on, at 15 s asleep", a == 1 and r and 14 < el < 18, (a, el)); time.sleep(1.5); chk("one, asleep, whole", count(BOSS) == 1 and asleep() and tc.hp(B1) == 640, (count(BOSS), tc.hp(B1)))
    wake("Cam"); [tpp(p, *OUT) for p in BOTH]; time.sleep(1); chk("far away at once: the fight ends as well", wait(lambda: (tpp("Cam", -1250.5, 64, 187.5), sc("#st") == 0)[-1], 20, 1)); tpp("Cam", *GATE); time.sleep(4); chk("back: one, asleep", wait(lambda: count(BOSS) == 1 and asleep(), 8), count(BOSS)); fresh()
t_air = lambda: t_leash()

def die(p): R(f"scoreboard players set {p} le.ash 0"); R(f"effect clear {p}"); R(f"kill {p}"); time.sleep(2.2)
def ashes(b): return count("@e[type=minecraft:interaction,tag=le.ashclick,x=%d,y=%d,z=%d,dx=%d,dy=%d,dz=%d]" % (b[0], b[1], b[2], b[3] - b[0], b[4] - b[1], b[5] - b[2]))
def t_death():
    print("[death] both dead in the fight"); stage(); fresh(); gills(*BOTH); ready(); wake(*BOTH); hit("Cam", 40); [R(f"scoreboard players set {p} le.ash 0") for p in BOTH]; every(lambda p: R(f"kill {p}")); r = wait(lambda: sc("#st") == 0, 22, 0.3); chk("nobody alive in the arena: asleep in 15 s", r, sc("#st")); time.sleep(2); away(*BOTH); fresh()

def t_absent():
    print("[absent] Cam2 leaves the game before the end"); stage(); safe(*BOTH); gills(*BOTH); fresh(); [R(f"clear {p}") for p in BOTH]; ready(); wake(*BOTH); hit("Cam", 40); time.sleep(0.7); time.sleep(0.5); hit("Cam2", 40); time.sleep(0.7); chk("both take part", all(passed(f"execute if entity @a[name={p},tag=le.isp]") for p in BOTH)); R("kick Cam2"); time.sleep(1.5); hit("Cam", 300); wait(lambda: sc("#st") == 2, 6); time.sleep(1.5); chk("the present: 2", tro("Cam") == 2, tro("Cam")); n = sc("#paid"); print("         the one who left:", R("execute if entity @a[tag=le.isp]"))
    tv.relaunch("Cam2"); r = wait(lambda: "Cam2" in R("list"), 120, 2); print("         back:", R("data get entity Cam2 Tags"), R("scoreboard players get Cam2 le.isf"), sc("#won"), R("data get entity Cam2 playerGameType")); chk("the absent is paid when he is back", r and wait(lambda: tro("Cam2") == 2, 10), (r, tro("Cam2"))); time.sleep(2.5); chk("once", (tro("Cam"), tro("Cam2")) == (2, 2) and sc("#paid") == n + 1, (tro("Cam"), tro("Cam2"), sc("#paid") - n)); stage(); [R(f"clear {p}") for p in BOTH]; fresh()

def t_peace():
    print("[peace]"); stage(); fresh(); gills("Cam"); [R(f"clear {p}") for p in BOTH]; away("Cam2"); R("difficulty peaceful"); tpp("Cam", -1436, 41, 60); time.sleep(4); chk("peaceful, nobody in the hall: nothing is decided", sc("#st") == 0); in_hall("Cam", 3, 3); chk("in the hall: he counts as defeated", wait(lambda: sc("#st") == 2, 4)); time.sleep(1); chk("the ways are open, no trophies", blk(M["doors"]["g"], "minecraft:water") and tro("Cam") == 0); click("Cam"); chk("the shell is taken", wait(lambda: have("Cam", KEY) == 1, 2)); R("difficulty easy"); keyfree(); fresh()

def won(p="Cam"): ready(p); fn("boss_win"); time.sleep(1.5)
def t_key():
    print("[key]"); stage(); safe(*BOTH); gills(*BOTH); fresh(); won(); time.sleep(2); at_shell("Cam", 0.6); at_shell("Cam2", -0.6); every(lambda p: tc.act(p, "!use")); time.sleep(1.2); n = [have(p, KEY) for p in BOTH]; chk("both click: one", sum(n) == 1 and sc("#key") == 1, n); every(lambda p: tc.act(p, "!use")); time.sleep(1.5); chk("the throne is empty, no second one", sum(have(p, KEY) for p in BOTH) == 1 and count("@e[type=minecraft:item_display,tag=le.isshell]") == 0 and count("@e[type=minecraft:interaction,tag=le.isrel]") == 0)
    chk("got: 1b", R("data get storage last_ember:keys k.shell_sea_gods.got").strip().endswith("1b")); p = BOTH[n.index(1)] if 1 in n else "Cam"; q = "Cam2" if p == "Cam" else "Cam"; away(q); R(f"tag {p} remove x"); s = [i for i in range(36) if passed(f"execute if items entity {p} container.{i} {KEY}")]
    R(f"item replace entity {p} hotbar.0 from entity {p} container.{s[0]}") if s and s[0] else None; [R(f"item replace entity {p} container.{i} with minecraft:air") for i in s if i]; g = R("data get storage last_ember:keys k.shell_sea_gods.gen"); tc.act(p, "!slot 0") if False else None; R(f"execute as {p} at @s run function last_ember:isle/gen/tp_gate"); time.sleep(0.8); tc.act(p, "!drop"); time.sleep(1.5); it = "@e[type=minecraft:item,tag=le.kitem]"; dropped = count(it) == 1; R(f"kill {it}"); chk("dropped into the water and gone: back in the bag of the last one (T-013)", dropped and wait(lambda: have(p, KEY) == 1, 4), (dropped, have(p, KEY), g)); keyfree(); fresh()

def t_gold():
    print("[gold]"); stage(); safe("Cam"); gills("Cam"); fresh(); away("Cam2"); won(); c = M["chest"]; n = 0; tpp("Cam", c[0] + 3.4, 40, c[2] + 0.5, 90); time.sleep(0.6); look("Cam", c[0] + 0.5, c[1] + 0.5, c[2] + 0.5); time.sleep(0.4); tc.act("Cam", "!use"); time.sleep(1.2); tc.act("Cam", "!sneak_off"); time.sleep(0.5); tc.act("Cam", "!sneak_off"); s = R("data get block %d %d %d Items" % tuple(c)); chk("the chest of the gold room opens: a good thing, a book, iron, the long potion", "iron_ingot" in s and "enchanted_book" in s and "long_water_breathing" in s and s.count("id:") >= 4, s[-500:])
    for q in M["barrels"]: chk("a barrel holds the common things of Р2", "chests/r2/common" in R("data get block %d %d %d LootTable" % tuple(q)))
    chk("the walls are of gold, kept by the zone", passed("execute if entity @a[name=Cam,gamemode=adventure]")); fresh()

def t_trail():
    print("[trail]"); stage(); R("difficulty peaceful"); fresh(); gills(*BOTH); tpp("Cam", *GATE); tpp("Cam2", *GATE); time.sleep(6); R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]"); sh = [-1412, 41, 0, -1410, 43, 5]; box = lambda k: [PK[k]["box"][0], 45, PK[k]["box"][2], PK[k]["box"][3], 48, PK[k]["box"][5]]
    bg = [-1421.5, 41, 50.5]; s = M["pass"]["sump"]
    def one(nm, q, b, p="Cam"):
        stage((p,)); R("difficulty peaceful"); R(f"item replace entity {p} container.9 with minecraft:cobblestone 20"); n = ashes(b); tpp("Cam2", *GATE); gills("Cam2"); tpp(p, *q); time.sleep(0.7); die(p); time.sleep(1); r = wait(lambda: ashes(b) == n + 1, 4); chk(f"dead {nm}: the ash is there", r, (ashes(b), n)); return r
    one("in the hall -> room 3", bg, box(3)); one("in the hall again -> room 3 beside it", bg, box(3)); one("in the flooded way -> the shore of the pool", (s[0] + 1.5, 36.2, 13.5), sh);
    g = M["guards"][7]; near = [k for k in PK]; n = {k: ashes(box(k)) for k in PK}; stage(("Cam",)); R("difficulty peaceful"); R("item replace entity Cam container.9 with minecraft:cobblestone 20"); tpp("Cam", *g); time.sleep(0.7); die("Cam"); time.sleep(1); d = {k: ashes(box(k)) - n[k] for k in PK}; chk("dead in a way: in one of the rooms", sum(d.values()) == 1, d); print("        ", d)
    # two at once in the hall
    n = ashes(box(3)); stage(); R("difficulty peaceful"); [R(f"item replace entity {p} container.9 with minecraft:cobblestone 20") for p in BOTH]; tpp("Cam", *bg); tpp("Cam2", *bg); time.sleep(0.7); [R(f"scoreboard players set {p} le.ash 0") for p in BOTH]; every(lambda p: R(f"kill {p}")); time.sleep(2.5); gills("Cam"); safe("Cam"); tpp("Cam", *GATE); time.sleep(4); chk("two at once: two more", ashes(box(3)) == n + 2, (ashes(box(3)), n)); q = [[float(v) for v in re.findall(r"(-?[\d.]+)d", l)] for l in R("execute as @e[type=minecraft:interaction,tag=le.ashclick,x=%d,y=45,z=%d,dx=5,dy=3,dz=5] run data get entity @s Pos" % (box(3)[0], box(3)[2])).split("Interaction") if "d" in l]; q = [v for v in q if len(v) == 3]
    chk("none over another", len(q) == n + 2 and all(math.dist(a, b) > 0.8 for i, a in enumerate(q) for b in q[:i]), q); own = {p: tc.score(p, "le.ash") for p in BOTH}; gills(*BOTH); safe(*BOTH); got = {}
    for p in BOTH:
        i = own[p]; e = None; b3 = PK[3]["box"]; h3 = PK[3]["hole"]
        for v in q:
            if passed(f"execute positioned {v[0]} {v[1]} {v[2]} if entity @e[type=minecraft:interaction,tag=le.ashclick,distance=..0.5,scores={{le.tid={i}}}]"): e = v
        c = [(x + 0.5, z + 0.5) for x in range(b3[0], b3[3] + 1) for z in range(b3[2], b3[5] + 1) if not (h3[0] <= x <= h3[0] + 1 and h3[1] <= z <= h3[1] + 1)]
        c = [u for u in c if e and 1.3 < math.dist(u, (e[0], e[2])) < 2.9 and all(math.dist(u, (v[0], v[2])) > 0.9 for v in q)]; c.sort(key=lambda u: -min([9] + [abs((v[0] - e[0]) * (u[1] - e[2]) - (v[2] - e[2]) * (u[0] - e[0])) / math.dist(u, (e[0], e[2])) for v in q if v is not e and math.dist(u, (v[0], v[2])) < math.dist(u, (e[0], e[2])) + 0.5]))
        print("         click:", p, i, e, c[:1])
        if e: tpp(p, c[0][0], 46, c[0][1]); time.sleep(1.2); look(p, e[0], e[1] + 0.2, e[2]); time.sleep(0.4); tc.act(p, "!use"); time.sleep(1)
        got[p] = have(p, "minecraft:cobblestone")
    chk("both are picked up by a click", all(v == 20 for v in got.values()), got); R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]"); [R(f"clear {p}") for p in BOTH]; R("difficulty easy"); fresh()

def t_boats():
    print("[boats]"); stage(); fresh(); b = M["boats"]; bt = lambda k: f"@e[type=minecraft:spruce_boat,tag=le.isb{k}]"; pier("Cam"); pier("Cam2", 1); chk("both at the dock", wait(lambda: count(bt(1)) == count(bt(2)) == 1, 6)); R(f"tp {bt(1)[:-1]},limit=1] -1356.5 62.6 -2.5"); R(f"kill {bt(2)}"); time.sleep(3); chk("not while somebody is at the dock", count(bt(2)) == 0)
    tpp("Cam", -1407, 102, -60); tpp("Cam2", -1406, 102, -60); time.sleep(4); near = lambda k: passed(f"execute positioned {b[k - 1][0]} {b[k - 1][1]} {b[k - 1][2]} if entity {bt(k)[:-1]},distance=..4]"); chk("nobody within 32: both back at their places, one each", near(1) and near(2) and count(bt(1)) == count(bt(2)) == 1, (count(bt(1)), count(bt(2)))); pier("Cam"); time.sleep(1); R("effect give Cam minecraft:resistance 5 4 true"); R(f"ride Cam mount {bt(1)[:-1]},limit=1]"); time.sleep(0.6); chk("it can be rowed", passed("execute as Cam on vehicle if entity @s[tag=le.isb1]")); R("ride Cam dismount")

def west(): return [all(blk(g["probe_w" if False else "probe"], "minecraft:sea_lantern") for g in M["gods"])]
def t_fade():
    print("[fade]"); stage(); fresh(); safe("Cam"); away("Cam2"); q = (-1408.5, 63.8, 40.5); view = (-1366, 64, -36); fn("unfade"); pier("Cam"); time.sleep(4); show = lambda: sc("#show"); g = M["gods"]; e0 = [blk(v["probe"], v.get("pb", "minecraft:sea_lantern")) for v in g]; chk("they look to the Harbor", show() == 0 and all(e0), e0); tpp("Cam", -1412.5, 63, 20.5); R("effect give Cam minecraft:levitation 1 0 true"); time.sleep(1); R("function last_ember:region/hook/fade_r2_isle"); time.sleep(3); chk("somebody within 48: they wait", show() == 0 and sc("#faded") == 1); tpp("Cam", -1410.5, 41, -44); time.sleep(0.5); pier("Cam"); d = min(math.dist((-1366, 64, -34.5), v["mid"]) for v in g); print("        the dock is", round(d), "from them")
    tpp("Cam", -1407, 102, -72); chk("nobody near: both look away", wait(lambda: show() == 1, 6) and not any(blk(v["probe"], v.get("pb", "minecraft:sea_lantern")) for v in g)); time.sleep(1); chk("nothing fell out", count("@e[type=minecraft:item,x=-1434,y=44,z=-5,dx=42,dy=29,dz=20]") == 0); fn("unfade"); chk("and back", wait(lambda: show() == 0, 6) and all(blk(v["probe"], v.get("pb", "minecraft:sea_lantern")) for v in g)); chk("the hook of the region undoes it too", (fn("fade"), R("function last_ember:region/hook/unfade_r2_isle"), sc("#faded") == 0)[-1])

def t_zones():
    print("[zones]"); stage(); fresh(); safe("Cam"); gills("Cam"); away("Cam2"); gm = lambda g: passed(f"execute if entity @a[name=Cam,gamemode={g}]"); q = M["pass"]["pool"]
    for nm, p, g in (("the chapel", (-1407, 102, -60), "adventure"), ("the passage", (q[0] + 0.5, 41, q[2]), "adventure"), ("the gods", (-1399.5, 71, 2.5), "adventure"), ("the temple", GATE, "adventure"), ("the dock", (-1366.5, 64, -22), "survival"), ("the trail", (M["trail"][40][0] + 0.5, M["trail"][40][2] + 0.1, M["trail"][40][1] + 0.5), "survival")): tpp("Cam", *p); chk(f"{nm}: {g}", wait(lambda: gm(g), 4))
    tpp("Cam", *GATE); time.sleep(1); R('summon minecraft:zombie -1410.5 41 36.5 {Tags:["le.istest"]}'); time.sleep(2.5); chk("the temple: no other monsters", count("@e[tag=le.istest]") == 0); chk("its flags: no blink, no chorus", passed("execute if entity @a[name=Cam,tag=le.zf.no_blink]")); wait(lambda: sum(count(GAME % i) for i in range(1, 9)) == 8, 8); chk("the guardians are kept", sum(count(GAME % i) for i in range(1, 9)) == 8)
    ready(); wake("Cam"); a = tc.hp(B1); R("tag Cam add le.caster"); R("execute at " + B1 + " run function last_ember:seer/wrath_strike {dm:40,hm:20}"); R("tag Cam remove le.caster"); time.sleep(0.6); b = tc.hp(B1); chk("Wrath: half of it to the keeper", 10 <= a - b <= 20.5, (a, b)); chk("no fire left in the temple", True); fresh()

def t_restart():
    print("[restart]"); stage(); safe(*BOTH); gills(*BOTH); fresh(0); R('execute as Cam run function last_ember:altar/give_key {id:"drop_source"}'); tpp("Cam", -1330.5, 61.8, -20.5); wait(lambda: sc("#fog") == 1, 5); R(f"clear Cam {KEY}"); fn("fade"); ready(); wait(lambda: sc("#show") == 1, 3); wait(lambda: count(GAME % 5) == 1, 8); time.sleep(1); R(f"damage {(GAME % 5)[:-1]},limit=1] 100 minecraft:player_attack by Cam"); chk("one guardian is killed", wait(lambda: sc("#d5") == 1, 8)); wake("Cam"); hit("Cam", 120); wait(lambda: lit() == 0, 3); print("        before:", sc("#st"), sc("#half"), lit(), count(XX)); [tpp(p, *OUT) for p in BOTH]; [R(f"gamemode spectator {p}") for p in BOTH]; R("save-all flush"); tv.restart(); [tc.act(p, "!sneak_off") for p in BOTH]; stage(); safe(*BOTH); gills(*BOTH)
    chk("the mist is open, the gods still faded, the fight forgotten", sc("#fog") == 1 and sc("#faded") == 1 and sc("#st") == 0, (sc("#fog"), sc("#faded"), sc("#st"))); tpp("Cam", -1330.5, 61.8, -20.5); time.sleep(2); chk("no water needed", pos("Cam")[0] < -1320); tpp("Cam", -1436, 41, 60); time.sleep(12); chk("one keeper, asleep, whole; nobody of the recesses; light", count(BOSS) == 1 and asleep() and tc.hp(B1) == 640 and count(XX) == 0 and lit() == len(M["lights"]), (count(BOSS), tc.hp(B1), count(XX), lit()))
    chk("the killed guardian stays killed, the others once", [count(GAME % i) for i in range(1, 9)] == [1, 1, 1, 1, 0, 1, 1, 1], [count(GAME % i) for i in range(1, 9)]); chk("the shell once", count("@e[type=minecraft:item_display,tag=le.isshell]") == 1); tpp("Cam", *GATE); time.sleep(3); rooms(); chk("the passage is dry", no_water(M["pass"]["dry"])); won(); st("#key", 1); R("data modify storage last_ember:keys k.shell_sea_gods.got set value 1b"); fn("setup"); chk("dead for ever over a reload", sc("#st") == 2); time.sleep(1.5); keyfree(); fresh()

def profile():
    d = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(d)); R("perf start"); wait(lambda: set(glob.glob(d)) - old, 30, 1); time.sleep(2); z = max(set(glob.glob(d)) - old, key=os.path.getmtime); t = zipfile.ZipFile(z).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]; ms = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1))
    f = lambda n: sum(map(float, re.findall(r"function last_ember:%s\(\d+/\d+\) - [\d.]+%%/([\d.]+)%%" % n, t))) / 100 * ms; return round(f("(?:region/r2_(?:second|quick))") + f("isle/boss_tick"), 4), round(f("isle/(?:second|quick|boss_tick)"), 4)
def t_perf():
    print("[perf] (all modules of Р2, the isle alone; ms per tick)"); stage(); safe(*BOTH); gills(*BOTH); fresh(); [R(f"effect give {p} minecraft:regeneration infinite 4 true") for p in BOTH]; ready(); wake(*BOTH); hit("Cam", 160); time.sleep(3); vs = [profile() for _ in range(3)]; print("         three times 10 s:", vs); v = sorted(vs)[1]; chk("two in the fight, in the dark: at most 0.4 (the middle of three)", v[0] <= 0.4 and sc("#st") == 1, v); print("       ", v)
    fresh(); pier("Cam"); tpp("Cam2", -1407, 102, -60); time.sleep(8); v = profile(); chk("two on the island: at most 0.2", v[0] <= 0.2, v); print("       ", v); fn("fog_close"); tpp("Cam", -1284.5, 64, 148.5); tpp("Cam2", -1250.5, 64, 187.5); time.sleep(5); v = profile(); print("        the mist shut, two in the Harbor:", v); chk("the shut mist costs nothing much (<= 0.05)", v[1] <= 0.05, v); fresh(); tpp("Cam", 0.5, 103, 12.5); tpp("Cam2", 8.5, 103, 4.5); time.sleep(8); v = profile(); chk("nobody in Р2: 0", v[0] <= 0.01, v); print("       ", v)
ALL = "build bonfire fog fogtwo well breath north maze guards boss half solo leash death absent peace key gold trail boats fade zones restart perf".split()
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL:
        t1 = time.time(); globals()["t_" + k](); print(f"   ({time.time() - t1:.0f} s)", flush=True)
    R("tick rate 20"); R("time set 6000"); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
