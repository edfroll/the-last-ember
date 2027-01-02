#!/usr/bin/env python3
"""T-048 checks on the built world (world_cache.py redo tunnel climb ice, tools/build/rebuild.sh --start-only): the Secret Tunnel, the
Dangerous Climb, the Ice Grotto of the Witch. Clients Cam and Cam2 in the game (real keys and clicks through the dev agent), difficulty easy,
nobody in the Refuge. The points come from server/build/r2/{tunnel,climb,ice}.json, the scores are explained in function/tunnel/setup and
treasury_dp.run_ice. The parts change one world: one process at a time.
Usage: python3 tools/test_passes.py [build tunnel river spiders signs shortcut climb collapse fire witch pots cage leash absent peace lock light zones restart perf]"""
import glob, importlib.util, json, math, os, re, subprocess, sys, time, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
th = load("test_harbor"); tv, tc, R = th.tv, th.tc, th.R; wait, count, tpp, look, passed, heal, pos, have, stage, safe, clicked = th.wait, th.count, th.tpp, th.look, th.passed, th.heal, th.pos, th.have, th.stage, th.safe, th.clicked
T, C, I = (json.load(open(os.path.join(ROOT, "server/build/r2/%s.json" % k), encoding="utf-8")) for k in ("tunnel", "climb", "ice")); BOTH = ("Cam", "Cam2"); FAR = (-1284.5, 64, 148.5); ok = bad = 0
W = "@e[type=minecraft:witch,tag=le.tr_ice]"; W1 = W[:-1] + ",limit=1]"; STR = "@e[type=minecraft:stray,tag=le.tr_istray]"; POT = "@e[type=minecraft:interaction,tag=le.ic_pot,tag=le.icp%d,limit=1]"; SP = "@e[type=minecraft:cave_spider,tag=le.tsp%d]"
TRO = 'minecraft:nautilus_shell[minecraft:custom_data~{le_trophy:"r2"}]'; ICE = "@e[type=minecraft:block_display,tag=le.tr_icage]"
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def sc(k, o="le.tr"): v = tc.score(k, o); return 0 if v is None else v
def st(k, v, o="le.tr"): R(f"scoreboard players set {k} {o} {v}")
def ice(f): R("function last_ember:treasury/gen/ice/" + f)
def blk(q, b): return passed("execute if block %d %d %d %s" % (*q[:3], b))
def away(*who): [tpp(p, *FAR) for p in who or BOTH]
def way(z): x, _, y = next(c for c in T["way"] if c[1] == z); return x + 0.5, y, z + 0.5
def taken(p): R("scoreboard objectives add t.dmg minecraft.custom:minecraft.damage_taken"); return (tc.score(p, "t.dmg") or 0) / 10.0
def fx(p, e): return tv.fx(p, e)
def attr(p, a): return tc.num(R(f"attribute {p} minecraft:{a} get"), r"(-?[\d.]+)$")
def one(e): return e[:-1] + ",limit=1]"
def asleep(e=W1): return passed(f"execute as {e} if data entity @s {{NoAI:1b}}")
def trophies(p): m = re.search(r"Found (\d+)", R(f"clear {p} {TRO} 0")); return int(m.group(1)) if m else 0
class tm:                                       # (tv.relaunch closes the client of that name first: a kicked one stays on its menu and eats the memory)
    restart = staticmethod(tv.restart)
    @staticmethod
    def join(name): tv.relaunch(name); return tv.join(name)

# ---------------------------------------------------------------- the grotto
def hall(p, dx=0.0, dz=0.0, yaw=90): tpp(p, I["mid"][0] + dx, 191, I["mid"][2] + dz, yaw)
def slit(p): tpp(p, I["slit"][0] + 3.5, 191, I["slit"][2] + 0.5, 90)
def lair():
    """the hall loaded and empty, she sleeps whole; both players before the slit in creative (they wake nobody)"""
    for p in BOTH: R(f"gamemode creative {p}"); slit(p)
    time.sleep(1.5); ice("reset"); r = wait(lambda: count(W) == 1 and asleep() and count("@e[type=minecraft:interaction,tag=le.ic_pot]") == 3, 8); [R(f"scoreboard players set #i.{k} le.tr 0") for k in ("throws", "drinks", "hits", "heals", "broken", "cages", "mates")]; return r
def enter(*who):
    for i, p in enumerate(who): R(f"gamemode creative {p}"); hall(p, 4 + i, -2 + 4 * i)
    R("gamemode survival " + (who[0] if len(who) == 1 else "@a"))
    return wait(lambda: sc("#i.st") == 1, 5, 0.1)
def hit(p, n): R(f"damage {W1} {n} minecraft:player_attack by {p}")
def calm(): R(f"execute as {STR} run kill @s"); st("#i.ct", -100000)                # no strays, no cage (T-053: killed, not moved under the world: from there the leash brought them back)
def share(): return sc("#i.hp") - 50000, sc("#i.max") - 50000
def pots(): return [("W" if blk(q, "minecraft:water_cauldron") else "e" if blk(q, "minecraft:cauldron") else "?") for q in I["cauldrons"]]
def at_pot(p, k):
    x, y, z = I["cauldrons"][k - 1]; dx = 2.2 if k == 1 else 2.2; tpp(p, x + 0.5 + dx, 191, z + 0.5); time.sleep(0.6); look(p, x + 0.5, y + 0.6, z + 0.5); time.sleep(0.4)
def turn(p, k, aim=True):
    """a right click on the cauldron k until it is empty (the box forgets the click at once)"""
    if aim: at_pot(p, k)
    for _ in range(4):
        tc.act(p, "!use")
        if wait(lambda: pots()[k - 1] == "e", 0.8, 0.05): return True
    return False

def t_build():
    print("[build]"); stage(); safe(*BOTH); R("save-all flush"); time.sleep(3)
    for n in ("tunnel", "climb", "ice"): r = subprocess.run([sys.executable, os.path.join(ROOT, f"tools/build/{n}_check.py")], capture_output=True, text=True); chk(f"{n}_check.py on the saved world", r.returncode == 0, r.stdout[-400:] + r.stderr[-300:])
    tpp("Cam", *way(100)); tpp("Cam2", *way(60)); R("function last_ember:tunnel/reset"); chk("five signs: a sheet and a box each", wait(lambda: count("@e[type=minecraft:interaction,tag=le.tusign]") == 5 and sum(count(f"@e[type=minecraft:item_display,tag=le.tus{k}]") for k in range(1, 6)) == 5, 12))
    chk("the grotto: she sleeps by her cauldron", lair() and math.dist(pos(W1), I["sleep"][:3]) < 0.6, pos(W1)); chk("three boxes, three whole cauldrons over a cold flame", pots() == ["W"] * 3 and all(blk((q[0], q[1] - 1, q[2]), "minecraft:soul_campfire") for q in I["cauldrons"]), pots())
    a = R(f"data get entity {W1} Rotation"); time.sleep(2.2); chk("she stirs", R(f"data get entity {W1} Rotation") != a); chk("her name is not shown asleep", passed(f"execute as {W1} if data entity @s {{CustomNameVisible:0b}}") or "CustomNameVisible" not in R(f"data get entity {W1}"))
    b = R("data get storage last_ember:bonfires by.b19"); chk("the bonfire 19 is known", "r2" in b, b[:200]); tp = ("item_display", "block_display", "text_display", "armor_stand"); worst = (0, ())
    for cx, cz in [(x, z) for x in range(-58, -55) for z in range(1, 9)] + [(x, z) for x in range(-52, -48) for z in range(-12, -9)]: n = sum(count(f"@e[type=minecraft:{t},x={cx * 16},y=60,z={cz * 16},dx=15,dy=160,dz=15]") for t in tp); worst = max(worst, (n, (cx, cz)))
    chk("displays and stands: at most 30 in a chunk", worst[0] <= 30, worst)

# ---------------------------------------------------------------- the tunnel
def t_tunnel():
    print("[tunnel]"); stage(); safe(*BOTH); tpp("Cam2", *way(110)); pt = T["portal"]; o = pt["outside"]; tpp("Cam", o[0] + 0.5, o[1], o[2] + 0.5, -90); time.sleep(2); a = pos("Cam"); tc.act("Cam", "!fwd_on"); r = wait(lambda: pos("Cam")[0] > pt["inside"][0], 8, 0.1); tc.act("Cam", "!fwd_off"); chk("on foot through the way in beside the arch, no digging", r, (a, pos("Cam")))
    time.sleep(1); chk("inside: adventure", passed("execute if entity @a[name=Cam,gamemode=adventure]")); tpp("Cam", *way(130)); time.sleep(1); chk("dark: no light of blocks", passed("execute as Cam at @s if predicate last_ember:spiders/dark"))
def t_river():
    print("[river]"); stage(); R("function last_ember:tunnel/gen/spiders_none"); h = T["hole"]; heal("Cam"); heal("Cam2"); d0 = {p: taken(p) for p in BOTH}
    for i, p in enumerate(BOTH): tpp(p, h[0] + 1.5 + i, 79.2, 84.5 - 3 * i)
    time.sleep(2.5); y = [pos(p)[1] for p in BOTH]; chk("two fall at once: in the water, nobody hurt", all(v < 77 for v in y) and all(taken(p) == d0[p] for p in BOTH), (y, [taken(p) - d0[p] for p in BOTH]))
    x, yy, z = T["niche"]; look("Cam", x + 1.5, 76, z + 0.5); tc.act("Cam", "!jump_on"); tc.act("Cam", "!fwd_on"); r = wait(lambda: pos("Cam")[0] < x + 2.5, 25, 0.2); tc.act("Cam", "!jump_off"); tc.act("Cam", "!fwd_off"); chk("swims west into the niche", r and pos("Cam")[1] > 74.4, pos("Cam"))
    R(f"loot spawn {x} 78 {z} loot last_ember:chests/r2/common"); time.sleep(1); chk("the barrel of the niche holds the common loot of Р2", "chests/r2/common" in R("data get block %d %d %d" % tuple(T["barrel"])), R("data get block %d %d %d" % tuple(T["barrel"]))[:200]); R("kill @e[type=minecraft:item,distance=..1000]")
    R('summon minecraft:item %d 76 82 {Item:{id:"minecraft:stick",count:1},Tags:["le.titem"]}' % h[0]); it = "@e[type=minecraft:item,tag=le.titem,limit=1]"; r = wait(lambda: (pos(it) or [0, 0])[1] > 74.5, 20, 0.5); chk("a thing that fell in comes up", r, pos(it)); R("kill @e[type=minecraft:item,tag=le.titem]"); R("tick rate 100"); time.sleep(13); R("tick rate 20"); chk("the water kept to its bed after a minute", dry())
def dry():
    """the saved world: every listed block is there, the water is the listed sources and nothing else, shut in on all sides"""
    R("save-all flush"); time.sleep(2); r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/tunnel_check.py")], capture_output=True, text=True); return r.returncode == 0
def t_spiders():
    print("[spiders]"); stage(); safe(*BOTH); away("Cam2"); R("time set 6000"); tpp("Cam", *way(80)); R("function last_ember:tunnel/reset"); time.sleep(1.5); chk("day: three, asleep at their places", wait(lambda: [count(SP % i) for i in (1, 2, 3)] == [1, 1, 1], 8) and all(asleep(one(SP % i)) for i in (1, 2, 3)), [count(SP % i) for i in (1, 2, 3)])
    q = T["spiders"][0]; tpp("Cam", q[0], q[1], q[2] + 10); time.sleep(1.2); a = asleep(one(SP % 1)); tpp("Cam", q[0], q[1], q[2] + 6.5); chk("10 away it sleeps, within 8 it wakes", a and wait(lambda: not asleep(one(SP % 1)), 3, 0.1)); chk("the others sleep", asleep(one(SP % 2)) and asleep(one(SP % 3)))
    R("time set 23500"); time.sleep(3); R("time set 1000"); time.sleep(3); chk("the morning does not take them", [count(SP % i) for i in (1, 2, 3)] == [1, 1, 1]); R(f"kill {SP % 1}"); tpp("Cam", *way(80)); time.sleep(9); chk("the killed one does not come back the same day", count(SP % 1) == 0 and sc("#s1", "le.tu") == 2, (count(SP % 1), sc("#s1", "le.tu")))
    R("time add 24000"); chk("the next day it is back, asleep", wait(lambda: count(SP % 1) == 1, 8) and asleep(one(SP % 1))); R("difficulty peaceful"); time.sleep(3); n = count("@e[type=minecraft:cave_spider,tag=le.tsp]"); R("difficulty easy"); chk("peaceful: none; easy again: three", n == 0 and wait(lambda: count("@e[type=minecraft:cave_spider,tag=le.tsp]") == 3, 10), n); R("time set 6000")
def t_signs():
    print("[signs]"); stage(); safe(*BOTH); R("difficulty peaceful"); away("Cam2"); tpp("Cam", *way(100)); time.sleep(4)
    for g in T["signs"]:
        s = g["stand"]; tpp("Cam", s[0] + 0.5, s[1], s[2] + 0.5); time.sleep(1.6); look("Cam", g["at"][0], g["at"][1], g["at"][2]); time.sleep(0.4); st("Cam", 0, "le.tuw"); c = clicked("Cam", f"le.tus{g['n']}"); chk(f"sign {g['n']}: a click opens its words", c and wait(lambda: sc("Cam", "le.tuw") == g["n"], 2), (c, sc("Cam", "le.tuw"))); tc.act("Cam", "!sneak_off"); time.sleep(0.4)
    R("difficulty easy")
def t_shortcut():
    print("[shortcut]"); stage(); safe(*BOTH); G = lambda: sc("#sc_r2", "le.gate"); away(*BOTH); R('function last_ember:gate/sc_close {r:"r2"}'); D = T["door"]; opened = lambda: blk(D, "minecraft:dark_oak_door[open=true]"); tpp("Cam", *way(60)); time.sleep(2.5); chk("in the middle of the tunnel: still shut", G() == 0 and not opened(), G())
    x = T["exit"]["inside"]; tpp("Cam", x[0] + 0.5, x[1], x[2] + 0.5, 180); chk("at the northern exit: it opens", wait(lambda: G() == 1, 4) and wait(opened, 4)); tpp("Cam2", -36.5, 103, 0.5, 90); chk("the side of the Refuge is open too", wait(lambda: sc("#scvh_r2", "le.gate") == 1, 6)); time.sleep(1); R("scoreboard players reset Cam2 le.sccd"); tpp("Cam2", -39.5, 103, 0.5)
    chk("from the Refuge to the door", wait(lambda: math.dist(pos("Cam2"), (-917.5, 84, 23.5)) < 1.5, 6), pos("Cam2")); time.sleep(4); R("scoreboard players reset Cam2 le.sccd"); tpp("Cam2", -917.5, 84, 26.5); chk("and back", wait(lambda: math.dist(pos("Cam2"), (-36.5, 103, 0.5)) < 1.5, 8), pos("Cam2")); away(*BOTH)

# ---------------------------------------------------------------- the climb
def ladder(p, f, up=True):
    """a real climb of one flight: the key forward against the ladder"""
    x, z = f["x"] + 0.5, f["z"] + 0.5; dx, dz = f["step"][0] - f["x"], f["step"][1] - f["z"]; yaw = math.degrees(math.atan2(-dx, dz)); tpp(p, x, f["y1"], z, yaw); time.sleep(0.4); tc.act(p, "!fwd_on"); r = wait(lambda: pos(p)[1] >= f["y2"] + 0.9, 9, 0.1); time.sleep(0.4); tc.act(p, "!fwd_off"); return r
def t_climb():
    print("[climb]"); stage(); safe(*BOTH); away("Cam2"); st("#path_off", 1)
    for nm, F in (("west", C["fw"]), ("east", C["fe"])): r = [i + 1 for i, f in enumerate(F) if not ladder("Cam", f)]; chk(f"{nm}: {len(F)} flights climbed with the key", not r, r)
    st("#path_off", 0); R("effect clear Cam minecraft:resistance"); heal("Cam"); e = C["west"][8]["box"]; tpp("Cam", e[0] - 0.4, C["west"][8]["feet"], (e[2] + e[5]) / 2 + 0.5); time.sleep(3); q = pos("Cam"); h = tc.hp("Cam"); chk("off the outer edge of the ninth ledge: alive", h > 0 and q[1] < C["west"][8]["feet"] - 1, (h, q)); safe("Cam")
def t_collapse():
    print("[collapse]"); st("#path_off", 0)
    for a in (C["west"][5], C["west"][11]):
        k, b, m, y = a["k"], a["box"], a["mid"], a["feet"]; nm = f"climb_ledge_{k}"; cx, cz = (m[0] + m[2] + 1) / 2, (m[1] + m[3] + 1) / 2; s = lambda: sc(f"#{nm}_st"); fl = lambda: blk((m[0] + 1, y - 1, m[1] + 1), "minecraft:cracked_stone_bricks"); stage(); away(*BOTH); R(f'function last_ember:trap/reset {{id:"{nm}"}}'); tc.setc(4, 1, 0, "Cam2"); heal("Cam"); tpp("Cam2", cx, y, cz); time.sleep(2.2); chk(f"ledge {k}: a halfling: it holds", fl() and s() == 0, s())
        edge = (b[3] + 0.5, y, cz) if b[3] > m[2] else (cx, y, b[5] + 0.5); tc.setc(1, 1, 0, "Cam2"); tpp("Cam2", *edge); time.sleep(0.5); st(f"#{nm}_st", 0); heal("Cam"); d = taken("Cam"); tpp("Cam", cx, y, cz); time.sleep(0.6); w = s() == 1 and fl(); time.sleep(3); q, q2 = pos("Cam"), pos("Cam2")
        chk(f"ledge {k}: a second of warning, then the middle falls; the one on the edge stands", w and not fl() and abs(q2[1] - y) < 0.2, (w, fl(), q2)); chk(f"ledge {k}: he is {y - q[1]:.0f} lower, alive (-{taken('Cam') - d})", 4 < y - q[1] <= 8 and (tc.hp("Cam") or 0) > 0, q)
        f = C["fw"][k - 1 - 1]; chk(f"ledge {k}: back up the ladder", ladder("Cam", f), pos("Cam")); f = C["fw"][k - 1]; chk(f"ledge {k}: up the next flight while the middle is gone", ladder("Cam", f), pos("Cam")); away(*BOTH); st(f"#{nm}_t", 1249); tpp("Cam", b[0] - 3, y + 14, cz); R("gamemode spectator Cam"); chk(f"ledge {k}: the floor is back", wait(fl, 6) and s() == 0, s()); R("gamemode survival Cam")
def t_fire():
    print("[fire] 19: lit by the carrier of the Ember with a real click, the return at it"); stage(); x, y, z = C["hearth"]; k = lambda: tc.num(R("data get storage last_ember:bonfires by.b19.state"), r"(-?\d+)$"); lit = lambda: passed(f"execute if block {x} {y} {z} minecraft:campfire[lit=true]"); away("Cam2")
    R("data modify storage last_ember:bonfires by.b19.state set value 0"); tpp("Cam", *C["view"]); time.sleep(3); b = R("data get storage last_ember:bonfires by.b19"); chk("built", "built: 1b" in b and count(f"@e[type=minecraft:interaction,tag=le.hearth,x={x},y={y},z={z},distance=..4]") >= 1, b[:200]); R(f"setblock {x} {y} {z} minecraft:campfire[lit=false]"); R("execute as Cam run function last_ember:ember/give_to_me"); time.sleep(0.5); was = lit()
    tpp("Cam", x + 0.5, y, z - 1.5); time.sleep(0.6); look("Cam", x + 0.5, y + 0.4, z + 0.5); time.sleep(0.5); tc.act("Cam", "!use"); time.sleep(1.5); chk("dark before, burns after the click", not was and lit() and k() == 1, (was, lit(), k())); R("scoreboard players set Cam le.ash 0"); R("effect clear Cam"); R("kill Cam"); time.sleep(4); q = pos("Cam"); chk("dead: back at it", abs(q[0] - x) < 5 and abs(q[2] - z) < 7 and abs(q[1] - y) < 2.5, q); chk("the place of the return holds a player", passed("execute as Cam at @s if block ~ ~ ~ #minecraft:air")); R("clear Cam"); R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]")

# ---------------------------------------------------------------- the Witch
def t_witch():
    print("[witch]"); stage(); chk("asleep, whole", lair()); safe(*BOTH); away("Cam2"); R("gamemode survival Cam2"); r = enter("Cam"); chk("a living player in the hall: she wakes, 210 for one", r and share() == (21000, 21000), (r, share())); chk("two strays rise", count(STR) == 2, count(STR)); chk("her name is shown", passed(f"execute as {W1} if data entity @s {{CustomNameVisible:1b}}")); calm(); st("#i.pt", -100000)
    hit("Cam", 40); time.sleep(0.4); a = share()[0]; h, m = tc.hp(W1), attr(W1, "max_health"); chk("hurt: her score goes down, max_health = her health", 16900 <= a <= 17100 and abs(h - m) < 0.011, (a, h, m)); t0 = time.time(); n0 = sc("#i.throws")
    while time.time() - t0 < 60:
        time.sleep(3); hall("Cam", 4 if int(time.time() - t0) % 2 else -2, 3)
    chk("60 s wounded: she drank nothing", sc("#i.drinks") == 0 and share()[0] == a, (sc("#i.drinks"), share()[0])); n = sc("#i.throws") - n0; chk(f"and threw at least 12 ({n})", n >= 12, n); chk(f"of them hit a player who jumps from place to place ({sc('#i.hits')})", sc("#i.hits") >= n / 4, sc("#i.hits"))
    tc.setc(1, 2, 0, "Cam"); hall("Cam", 4, 3); R("effect clear Cam"); heal("Cam"); R("attribute Cam minecraft:max_health base set 200"); R("effect give Cam minecraft:instant_health 1 10 true"); time.sleep(3.5); seen = set()
    def cold(warm):
        """(a ranger: the knight takes a fifth less)"""
        R("effect clear Cam"); time.sleep(0.2); d, n = taken("Cam"), sc("#i.hits"); t0 = time.time()
        while time.time() - t0 < 12 and sc("#i.hits") == n:
            time.sleep(0.03)
        e = R("data get entity Cam active_effects"); seen.update(re.findall(r'id: "minecraft:(\w+)"', e)); return round(taken("Cam") - d, 1), "mining_fatigue" in e and "slowness" in e
    v = cold(False); chk("a potion: 4 damage and the Frost", v == (4.0, True), v); ch = sc("#chapters", "le.alt"); st("#chapters", 2, "le.alt"); R("execute as Cam run function last_ember:ember/give_to_me"); time.sleep(1); v = cold(True); st("#chapters", ch, "le.alt"); R("clear Cam minecraft:trial_key"); chk("with the Warmth of the Ember: only the damage", v == (4.0, False), v); [cold(False) for _ in range(2)]; chk("never poison, weakness or harm", not seen & {"poison", "weakness", "instant_damage"}, seen); R("attribute Cam minecraft:max_health base reset"); heal("Cam"); safe("Cam")
    g = {t: count(f"@e[type=minecraft:{t}]") for t in ("splash_potion", "marker")}; hall("Cam2", 2, 2); hit("Cam2", 5); t2 = [trophies(p) for p in BOTH]; hit("Cam", 400); chk("dying: she stands", wait(lambda: sc("#i.die") >= 0, 3, 0.05) and asleep()); chk("dead: the lock is air, the light goes out, the cauldrons are empty", wait(lambda: sc("#i.st") == 2, 6) and wait(lambda: blk(I["lock"], "minecraft:air") and not blk(I["lamp"][0], "minecraft:verdant_froglight") and pots() == ["e"] * 3, 4), (sc("#i.st"), pots()))
    chk("a trophy of Р2 to each of the two", wait(lambda: [trophies(p) for p in BOTH] == [t2[0] + 1, t2[1] + 1], 4), [trophies(p) for p in BOTH]); time.sleep(1); chk("nothing of the fight left in the air", count("@e[type=minecraft:marker,tag=le.icm]") == 0 and count(W) == 0); chk("no drops of hers", count("@e[type=minecraft:item,x=-822,y=190,z=-189,dx=20,dy=8,dz=14]") == 0)
def t_pots():
    print("[pots]"); stage(); safe(*BOTH); lair(); away("Cam2"); enter("Cam"); calm(); hit("Cam", 60); time.sleep(0.4); a = share()[0]; st("#i.pt", 195); r = wait(lambda: sc("#i.ht") > 0, 3, 0.05); t0 = time.time(); r2 = wait(lambda: sc("#i.heals") == 1, 5, 0.05); d = time.time() - t0; b = share(); chk(f"the steam, 2 s, then a tenth of the full health ({d:.1f} s)", r and r2 and 1.4 < d < 3 and abs(b[0] - a - 2100) < 10, (a, b, d)); chk("max_health follows", abs(tc.hp(W1) - attr(W1, "max_health")) < 0.011 and sc("#i.drinks") == 0, sc("#i.drinks"))
    near = 2; at_pot("Cam", 2); hit("Cam", 10); R(f"execute at {POT % 2} run tp {W1} ~-1.6 ~ ~"); time.sleep(0.3); a = share()[0]; h0 = sc("#i.heals"); st("#i.pt", 199); on = wait(lambda: sc("#i.ht") > 0 and passed(f"execute if entity {POT[:-1] % 2},tag=le.icon]"), 1.5, 0.03); c = on and turn("Cam", 2, False); time.sleep(2.5); chk(f"the cauldron {near} overturned in those two seconds: no healing", c and sc("#i.broken") == 1 and sc("#i.heals") == h0 and share()[0] <= a, (on, c, sc("#i.broken"), sc("#i.heals"), a, share()[0]))
    r = [turn("Cam", k) for k in (1, 2, 3) if k != near]; chk("all three overturned", all(r) and wait(lambda: pots() == ["e"] * 3, 2), (r, pots())); st("#i.pt", 199); time.sleep(4); chk("no healing any more", sc("#i.heals") == h0 and sc("#i.ht") == 0); slit("Cam"); chk("everybody out: after the reset they are whole", wait(lambda: sc("#i.st") == 0 and pots() == ["W"] * 3, 16), (sc("#i.st"), pots())); chk("a click on a cauldron while she sleeps does nothing", (R("gamemode creative Cam"), turn("Cam", 3), time.sleep(0.5), pots() == ["W"] * 3)[-1], pots())
def speeds(p): R(f"effect clear {p} minecraft:slowness"); return attr(p, "movement_speed"), attr(p, "jump_strength")
def cage(*who):
    """a cage now, on one of the players in the hall"""
    st("#i.ct", 400); wait(lambda: sc("#i.cg") > 0, 3, 0.02); return next((p for p in BOTH if passed(f"execute if entity @a[name={p},tag=le.iced]")), None)
def t_cage():
    print("[cage]"); stage(); safe(*BOTH); lair(); norm = speeds("Cam"); norm2 = speeds("Cam2"); enter(*BOTH); calm(); hall("Cam", 3, -3.5); hall("Cam2", 3, 4); time.sleep(0.5); w = cage(); t0 = time.time(); s = speeds(w); chk("one of the two stands in ice: no speed, no jump, displays only", w and max(s) == 0 and 1 <= count(ICE) <= 5 and passed(f"execute at {w} if block ~ ~ ~ minecraft:air"), (w, s, count(ICE)))
    q = pos(w); tc.act(w, "!fwd_on"); tc.act(w, "!jump_on"); time.sleep(1.2); tc.act(w, "!fwd_off"); tc.act(w, "!jump_off"); q2 = pos(w); chk("the keys move him nowhere", math.dist(q, q2) < 0.3, (q, q2)); r = wait(lambda: sc("#i.cg") == 0, 8, 0.05); d = time.time() - t0; chk(f"5 s for one with a mate far off ({d:.1f})", r and 4.3 < d < 6.2, d); chk("then as before", speeds(w) == (norm if w == "Cam" else norm2) and count(ICE) == 0, speeds(w))
    hall("Cam", 5, 0); hall("Cam2", 5, 1.5); time.sleep(0.3); t0 = time.time(); w = cage(); r = wait(lambda: sc("#i.cg") == 0, 8, 0.03); d = time.time() - t0; chk(f"a mate within 2.5: free after a second ({d:.1f})", r and 0.7 < d < 2.2 and sc("#i.mates") >= 1, (d, sc("#i.mates"))); away("Cam2"); time.sleep(0.5); w = cage(); t0 = time.time(); r = wait(lambda: sc("#i.cg") == 0, 8, 0.03); d = time.time() - t0; chk(f"alone: 3 s ({d:.1f})", w == "Cam" and r and 2.4 < d < 4, (w, d))
    w = cage(); time.sleep(0.3); R("scoreboard players set Cam le.ash 0"); R("effect clear Cam"); R("kill Cam"); time.sleep(4); chk("dead in the cage: back at the bonfire with his speed and jump", speeds("Cam") == norm and not passed("execute if entity @a[tag=le.iced]") and count(ICE) == 0, speeds("Cam")); R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]"); safe("Cam")
    hall("Cam", 5, 0); time.sleep(0.6); sc("#i.st") == 1 or wait(lambda: sc("#i.st") == 1, 3); calm(); w = cage(); time.sleep(0.2); slit("Cam"); time.sleep(0.4); chk("put out of the hall: free", speeds("Cam") == norm, speeds("Cam")); hall("Cam2", 5, 0); time.sleep(0.5); w = cage(); R("kick Cam2"); time.sleep(1.5); chk("he left the game: the ice is gone", w == "Cam2" and sc("#i.cg") == 0 and count(ICE) == 0, (w, sc("#i.cg"), count(ICE)))
    tm.join("Cam2"); time.sleep(6); chk("back in the game: speed and jump as before", speeds("Cam2") == norm2 and not passed("execute if entity @a[tag=le.iced]"), (speeds("Cam2"), norm2))
def t_leash():
    print("[leash]"); stage(); safe(*BOTH); lair(); away("Cam2"); enter("Cam"); hit("Cam", 50); R(f"tp {W1} -795 191 -183"); time.sleep(1); q = pos(W1); chk("the Witch put outside: back in the hall", -822 <= q[0] <= -799, q); R("tp @e[type=minecraft:stray,tag=le.tr_istray,limit=1] -790 200 -183"); time.sleep(1); chk("a stray too", passed("execute as @e[type=minecraft:stray,tag=le.tr_istray] unless entity @s[x=-824,y=185,z=-191,dx=28,dy=20,dz=18]") is False)
    slit("Cam"); time.sleep(8); a = sc("#i.st"); chk("8 s nobody: still awake; 10 s: asleep in her place with full health, no strays", a == 1 and wait(lambda: sc("#i.st") == 0, 6) and wait(lambda: count(W) == 1 and asleep(), 4) and math.dist(pos(W1), I["sleep"][:3]) < 0.6 and tc.hp(W1) >= 709 and count(STR) == 0, (a, pos(W1), tc.hp(W1), count(STR)))
    n = sc("#i.fight"); tpp("Cam", I["gallery"][0] + 1.5, 191, -182.5); time.sleep(1.2); g = sc("#i.st"); hit("Cam", 1); chk("in the gallery she still sleeps; a blow wakes her", g == 0 and wait(lambda: sc("#i.st") == 1, 3) and sc("#i.fight") == n + 1, (g, sc("#i.st")))
    away("Cam"); chk("far away with the hall unloaded: asleep", wait(lambda: sc("#i.st") == 0, 45, 1)); slit("Cam"); chk("back: one Witch", wait(lambda: count(W) == 1 and asleep(), 10) and (time.sleep(3), count(W) == 1)[-1], count(W))
def t_absent():
    print("[absent]"); stage(); safe(*BOTH); lair(); R(f"clear Cam2"); enter(*BOTH); hit("Cam2", 20); hit("Cam", 20); chk("two: 300", share()[1] == 30000, share()); R("kick Cam2"); time.sleep(1); hit("Cam", 400); wait(lambda: sc("#i.st") == 2, 6); time.sleep(1); a = trophies("Cam"); tm.join("Cam2"); r = wait(lambda: trophies("Cam2") == 1, 15); time.sleep(3); chk("who left before the end is paid when he is back, once", a == 1 and r and trophies("Cam2") == 1, (a, trophies("Cam2")))
    R("summon minecraft:stray %s %s %s {Tags:[\"le.tr_istuff\",\"le.tr_imob\",\"le.tr_istray\",\"le.keep\"]}" % tuple(I["strays"][0])); R("scoreboard players operation @e[tag=le.tr_istray] le.trg = #i.g le.tr"); hall("Cam", 3, 0); R(f"damage {one(STR)} 1 minecraft:player_attack by Cam"); time.sleep(2.5); chk("a stray hit after the victory pays nothing", trophies("Cam") == 1, trophies("Cam")); slit("Cam"); chk("nobody in the hall: the strays go", wait(lambda: count(STR) == 0, 5), count(STR))
def t_peace():
    print("[peace]"); stage(); lair(); n = [trophies(p) for p in BOTH]; R("difficulty peaceful"); chk("peaceful: dead, the lock off, no trophies", wait(lambda: sc("#i.st") == 2 and count(W) == 0 and blk(I["lock"], "minecraft:air"), 5) and [trophies(p) for p in BOTH] == n, sc("#i.st")); R("difficulty easy"); ice("reset")
def t_lock():
    print("[lock]"); stage(); lair(); R('function last_ember:vault/refill {id:"r2_ice"}'); x, y, z = I["chest"]; R("scoreboard objectives add t.open minecraft.custom:minecraft.open_chest"); time.sleep(1)
    def op():
        n = tc.score("Cam", "t.open") or 0; tpp("Cam", x + 2.0, y, z + 0.5); time.sleep(1.2); look("Cam", x + 0.6, y + 0.5, z + 0.5); time.sleep(0.4); tc.act("Cam", "!use"); time.sleep(1); r = (tc.score("Cam", "t.open") or 0) > n; tc.act("Cam", "!sneak_off"); return r
    chk("while she lives the chest does not open (a real click in creative)", blk(I["lock"], "minecraft:blue_ice") and not op()); safe("Cam"); enter("Cam"); hit("Cam", 400); wait(lambda: sc("#i.st") == 2, 6); time.sleep(0.5); chk("dead: it opens", op()); time.sleep(0.5); chk("with the loot of the treasury", "LootTable" not in R(f"data get block {x} {y} {z}") and "Items" in R(f"data get block {x} {y} {z}"), R(f"data get block {x} {y} {z}")[:200]); ice("reset")
def glow(t):
    """the green glow over the slit (T-049): how many players one puff reaches at the time t"""
    R(f"time set {t}"); time.sleep(0.3); R("tick freeze"); st("#i.gl", 99); R("execute store result score #tq le.tr run function last_ember:treasury/gen/ice/glow"); R("tick unfreeze"); return sc("#tq")        # frozen: the cycle of the pack resets #i.gl
def t_light():
    print("[light]"); stage(); lair(); on = lambda: [blk(v, "minecraft:verdant_froglight") for v in I["lamp"]]; q = on(); b = [float(v) for v in next(l for l in open(os.path.join(ROOT, "bonfires/bonfires.txt")) if l.startswith("12 ")).split()[3:6]]; safe("Cam")
    tpp("Cam2", b[0] + 2.5, b[1], b[2] + 2.5); time.sleep(2.5); n = [glow(18000), glow(6000), glow(18000)]; chk("the glow at night reaches both: at the slit and at the bonfire 12; by day none", n == [2, 0, 2], n); tpp("Cam2", *FAR); time.sleep(2.5); chk("a player out of Р2 gets none", glow(18000) == 1, sc("#tq")); slit("Cam2"); time.sleep(1.5)
    enter("Cam"); hit("Cam", 400); wait(lambda: sc("#i.st") == 2, 6); time.sleep(1.5); d = on(); m = glow(18000); chk("after her death no glow at night", m == 0, m); slit("Cam"); rock = [blk(v, o.split("[")[0]) for v, o in zip(I["lamp"], I["lamp_out"])]; ice("reset"); time.sleep(1.5); e = on(); m = glow(18000); R("time set 6000")
    chk(f"the green light, {len(q)} blocks: burns, out after her death (the rock is back), burns again after the reset", len(q) >= 12 and all(q) and not any(d) and all(rock) and all(e) and m == 2, (q, d, rock, e, m))
def t_zones():
    print("[zones]"); stage(); lair(); safe(*BOTH); st("#path_off", 1); [R(f"gamemode survival {p}") for p in BOTH]; gm = lambda g: passed(f"execute if entity @a[name=Cam,gamemode={g}]"); L = C["west"][3]; e = C["east"][4]["box"]; S = C["scaffold"][0]["box"]; tr = I["trail"][60]
    for nm, p, g in (("the tunnel", way(110), "adventure"), ("the niche", (-920.5, 75, 83.5), "adventure"), ("the tunnel by the exit", way(30), "adventure"), ("the dry bed", (T["bed"][60][0] + 0.5, 78, T["bed"][60][1] + 0.5), "survival"), ("a western ledge", (L["box"][3] + 0.5, L["feet"], L["box"][2] + 1.5), "adventure"), ("the pad", C["view"], "adventure"), ("an eastern ledge", (e[0] + 1.5, C["east"][4]["feet"], e[2] + 1.5), "adventure"), ("the scaffold", (S[0] + 1.5, S[1] + 1, S[2] + 1.5), "adventure"), ("the ridge", (tr[0] + 0.5, tr[2], tr[1] + 0.5), "survival"), ("the gallery", (-801.5, 191, -182.5), "adventure")):
        tpp("Cam", *FAR); R("gamemode survival Cam"); tpp("Cam", *p); chk(f"{nm}: {g}", wait(lambda: gm(g), 2.5) and (time.sleep(0.6), gm(g))[-1], R("data get entity Cam playerGameType"))
    st("#path_off", 0); R("summon minecraft:zombie -802.5 191 -182.5 {Tags:[\"le.tzz\"]}"); chk("no other monsters in the grotto", wait(lambda: count("@e[tag=le.tzz]") == 0, 4)); away(*BOTH); ice("reset")
def t_restart():
    print("[restart]"); stage(); safe(*BOTH); lair(); norm = speeds("Cam2"); away("Cam"); R("gamemode survival Cam"); enter("Cam2"); calm(); hit("Cam2", 30); w = cage(); time.sleep(0.1); a = speeds("Cam2"); g = sc("#i.g"); tpp("Cam", *way(100)); tm.restart(); chk("(before: Cam2 in the cage of a fight)", w == "Cam2" and max(a) == 0, (w, a))
    chk("after the restart in the cage: speed and jump as before", wait(lambda: speeds("Cam2") == norm, 10), (speeds("Cam2"), norm)); [R(f"gamemode creative {p}") for p in BOTH]; slit("Cam2"); chk("she sleeps, one, whole, a new generation, no strays, no ice", wait(lambda: count(W) == 1 and asleep() and tc.hp(W1) >= 709, 15) and (time.sleep(3), count(W) == 1 and count(STR) == 0 and count(ICE) == 0)[-1] and sc("#i.g") > g and sc("#i.st") in (0, 1), (count(W), count(STR), count(ICE), sc("#i.st"))); chk("the cauldrons are whole, a box each", pots() == ["W"] * 3 and count("@e[type=minecraft:interaction,tag=le.ic_pot]") == 3, pots())
    tpp("Cam", *way(80)); time.sleep(4); chk("the river kept to its bed over the restart", dry()); chk("the tunnel: five signs, three spiders, once each", count("@e[type=minecraft:interaction,tag=le.tusign]") == 5 and wait(lambda: [count(SP % i) for i in (1, 2, 3)] == [1, 1, 1], 8), [count(SP % i) for i in (1, 2, 3)])
def profile():
    d = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(d)); R("perf start"); wait(lambda: set(glob.glob(d)) - old, 30, 1); time.sleep(2); z = max(set(glob.glob(d)) - old, key=os.path.getmtime); t = zipfile.ZipFile(z).read("server/profiling.txt").decode("utf-8", "replace"); ms = float(re.search(r"Time span: (\d+) ms", t).group(1)) / float(re.search(r"Tick span: (\d+) ticks", t).group(1))
    f = lambda pat: sum(float(m.group(1)) for m in re.finditer(pat, t, re.M)) / 100 * ms                 # (the functions of the tags r2/* stand unrolled: the lines of the tunnel by its scores and tags)
    return {"r2, all places": round(f(r"^\[05\].*function last_ember:region/r2_(?:second|quick)\(\d+/\d+\) - [\d.]+%/([\d.]+)%"), 3), "tunnel": round(f(r"^\[06\].*(?:le\.tu\b|last_ember:tunnel|le\.tsp).*\(\d+/\d+\) - [\d.]+%/([\d.]+)%"), 3), "witch": round(f(r"^\[05\].*function last_ember:treasury/gen/ice/tick\(\d+/\d+\) - [\d.]+%/([\d.]+)%"), 3)}
def t_perf():
    print("[perf] (ms per tick)"); stage(); safe(*BOTH); lair(); enter(*BOTH); hit("Cam", 60); vs = [profile() for _ in range(3)]; print("        ", vs); v = sorted(x["witch"] for x in vs)[1]; chk("two in the fight: at most 0.4 (the middle of three)", v <= 0.4 and sc("#i.st") == 1, v)
    tpp("Cam", *way(70)); tpp("Cam2", *way(50)); time.sleep(4); v = profile(); print("        ", v); chk("two in the tunnel: at most 0.1", v["tunnel"] <= 0.1, v); tpp("Cam", *C["view"]); tpp("Cam2", C["bottom"][0] + 0.5, C["bottom"][1], C["bottom"][2] + 0.5); time.sleep(12); v = profile(); print("        ", v); chk("two on the climb: the places of the task at most 0.1", v["r2, all places"] <= 0.1, v)
    [tpp(p, 200.5, 200, 1500.5) for p in BOTH]; time.sleep(6); v = profile(); print("        ", v); chk("nobody in Р2: 0.00", v["r2, all places"] <= 0.01 and v["tunnel"] <= 0.005 and v["witch"] == 0, v)
ALL = "build tunnel river spiders signs shortcut climb collapse fire witch pots cage leash absent peace lock light zones restart perf".split()
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL: t1 = time.time(); globals()["t_" + k](); print(f"   ({time.time() - t1:.0f} s)", flush=True)
    R("tick rate 20"); R("time set 6000"); st("#path_off", 0); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
