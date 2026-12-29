#!/usr/bin/env python3
"""T-057 checks of the cold and of the living White Silence on the built world (server + dev clients Cam, Cam2; difficulty normal):
  build     the blocks of the saved world (tools/build/silence_check.py live), the powder snow, the datapack is loaded
  cold gear snow     seconds to every stage: 0..4 pieces of leather, a clear day and a snowfall (+-5 %)
  roof      a spruce, a half slab, a marker are no roof; a board, the tent of a camp, a cave are
  water     +100 a second, leather does not help; not in a boat
  fire      a burning bonfire within 8 (-120 a second), an unlit one not
  campfire  the fire of a camp lit with a real flint and steel: within 4, not farther, not when it is out; a torch does not warm; a soul fire at night does
  warm      the Warmth of the Ember with one and with two chapters
  stew      the hot stew: -800 at once, two minutes nothing is added (water neither), then it goes on
  stages    the words, the effects, the damage; the seconds to death at the stage 3, sated and unarmoured (<= 120)
  death leave        0 after a death, after more than 20 s out of the cold or out of the game
  lonely    Cam in iron walks 24 -> 25 -> 26 -> 27 -> 28 on a clear day, 10 s at every bonfire: the stage 2 never comes (tools/walkbot.py)
  powder powder_boots    five peoples out of the middle of a patch within 10 s; leather boots hold; the cold in it
  poly sneak refreeze climb voids    the seven polynyas
  edge      a step on the edge and at once back: whole again
  dash      five runs and five sprint-jumps over each of them by the real keys: over the long ones (2, 4, 6) at least four of five runs fall in; the jumps are only printed (HQ, 29.12.2026: he may leap over)
  chain field walkers lights camps notes    the marker that lies, the figures, the lights of the dead, the camps
  frost hat burn hit     the armour of rime of the zombies of Р3
  swords echo    the swords 9..11: the notes, the echo, both clients at once
  fade biome restart perf
  crest     the biome silence_crest over the northern half of the crest of the Wall (y 204..319, z -904..-873), the old fog under it and to the north, its cold
Usage: python3 tools/test_silence.py [sections]      perf: the share of the task, ms a tick, by the profiler of the game (LE_QUIET_PERF=1, a warm server) and the census of the entities of Р3"""
import importlib.util, json, math, os, re, subprocess, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, "tools/build"), os.path.join(ROOT, "tools")]
def load(n): sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
tg = load("test_gates"); tc, R, pos, dist, wait, has, count, block = tg.tc, tg.R, tg.pos, tg.dist, tg.wait, tg.has, tg.count, tg.block
M = json.load(open(os.path.join(ROOT, "server/build/r3/silence.json"))); SW = json.load(open(os.path.join(ROOT, "tools/build/silence_swords.json")))["swords"]
H = {int(k[1:]): v for k, v in M["holes"].items()}; BOTH = ("Cam", "Cam2"); ok = bad = 0
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def sc(k, o="le.sil"): v = tc.score(k, o); return 0 if v is None else v
def cold(p="Cam"): return sc(p, "le.cold")
def setcold(v, p="Cam"): R(f"scoreboard players set {p} le.cold {v}")
def gt(): return int(re.search(r"(\d+)", R("time query gametime")).group(1))
def rate(n): R(f"tick rate {n}")
def game(sec):
    """waits so many seconds of the game"""
    t = gt() + sec * 20
    while gt() < t: time.sleep(0.1)
def tpp(p, x, y, z, yaw=0, pitch=0): R(f"execute in minecraft:overworld run tp {p} {x} {y} {z} {yaw} {pitch}")
def there(x, z): return wait(lambda: "passed" in R(f"execute if loaded {math.floor(x)} 64 {math.floor(z)}"), 25, 0.3)
def go(p, x, z, yaw=0, pitch=0, up=0.0):
    """to the ground at x z (leaves are no ground)"""
    tpp(p, x, 200, z, yaw, pitch); there(x, z); time.sleep(0.3); R(f"execute positioned {x} 0 {z} positioned over motion_blocking_no_leaves run tp {p} ~ ~{up} ~ {yaw} {pitch}"); time.sleep(0.4)
def plain(p="Cam", mode="survival"):
    R(f"gamemode {mode} {p}"); R(f"execute as {p} run function last_ember:sleep/set_awake {{ticks:0}}"); R(f"effect clear {p}"); R(f"clear {p}"); [R(f"item replace entity {p} armor.{s} with minecraft:air") for s in ("head", "chest", "legs", "feet")]; R(f"tag {p} remove le.warm"); R(f"scoreboard players set {p} le.hot 0"); setcold(0, p); R(f"scoreboard players set {p} le.cst 0")
def keep(p="Cam"): [R(f"effect give {p} minecraft:{e} infinite {a} true") for e, a in (("resistance", 4), ("regeneration", 4), ("saturation", 0))]
def leather(n, p="Cam"):
    for i, (s, k) in enumerate((("head", "helmet"), ("chest", "chestplate"), ("legs", "leggings"), ("feet", "boots"))): R(f"item replace entity {p} armor.{s} with minecraft:{'leather_' + k if i < n else 'air'}")
def heal(p="Cam"): R(f"effect give {p} minecraft:instant_health 1 9 true"); R(f"effect give {p} minecraft:saturation 1 19 true")
def begin():
    [R(c) for c in ("difficulty normal", "gamerule spawn_mobs false", "gamerule advance_time false", "gamerule advance_weather false", "time set noon", "weather clear", "tick rate 20", "scoreboard players set #cold_off le.reg 0", "scoreboard players set #autochar le.e 1", "scoreboard players set #r3_hold le.reg 0")]
    R("kill @e[type=#last_ember:monsters,distance=0..]"); [plain(p) for p in BOTH]; [keep(p) for p in BOTH]; [tc.act(p, a) for p in BOTH for a in ("!fwd_off", "!sneak_off", "!jump_off", "!use_off")]
OPEN = (-452.5, -1064.5)      # the Field: the open sky, no fire near

def seconds(n, snow, to=2400, tps=250):
    """seconds of the game to each stage with n pieces of leather"""
    plain(); keep(); leather(n); R("weather " + ("rain" if snow else "clear")); go("Cam", *OPEN); time.sleep(2.2); rate(tps); setcold(0); wait(lambda: cold() == 0, 3, 0.02); t0 = gt(); out = {}
    for want in (800, 1800, 2400):
        if want > to: break
        while cold() < want: time.sleep(0.03)
        out[want] = (gt() - t0) / 20
    rate(20); setcold(0); return out
def stages_test(n, snow, to=2400):
    d = max(0, (15 if snow else 10) - 2 * n); g = seconds(n, snow, to); txt = ", ".join(f"{k}: {v:.0f} s (want {k / d:.0f})" for k, v in g.items()); chk(f"{'a snowfall' if snow else 'a clear day'}, {n} pieces of leather: {txt}", all(abs(v - k / d) <= max(2, 0.05 * k / d) for k, v in g.items()))
def t_build():
    print("[build]"); r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/silence_check.py"), "live"], capture_output=True, text=True); print("    " + r.stdout.strip().replace("\n", "\n    ")); chk("silence_check.py", r.returncode == 0, r.stderr[-400:])
    chk("the datapack: the cycles are on", "last_ember:cold/second" in open(os.path.join(ROOT, "datapack/data/last_ember/tags/function/r3/second.json")).read() and tc.score("#faded", "le.sil") is not None)
def t_cold(): print("[cold: a clear day, no leather]"); stages_test(0, False)
def t_gear(): print("[gear]"); [stages_test(n, False, 2400 if n in (1, 4) else 800) for n in (1, 2, 3, 4)]
def t_snow(): print("[snow]"); [stages_test(n, True, 2400 if n in (0, 4) else 800) for n in (0, 1, 2, 3, 4)]; R("weather clear")
def gain(sec=4, p="Cam", start=600):
    """what a second adds here"""
    setcold(start, p); time.sleep(1.1); a, t = cold(p), gt(); time.sleep(sec); b, u = cold(p), gt(); return round((b - a) / ((u - t) / 20), 1)
def near(v, want, d=1.6): return abs(v - want) <= max(d, abs(want) * 0.3)
def t_crest():
    print("[crest]"); plain(); keep(); is_ = lambda x, y, z, b: "passed" in R(f"execute if biome {x} {y} {z} last_ember:{b}")
    for x in (-1200, -559, -260, 0, 600):
        tpp("Cam", x + 0.5, 219, -885.5); there(x, -885); time.sleep(0.5); chk(f"x {x}: the crest at y 208, 219, 300 and from z -877 to -901; white_silence at y 199, at z -909 and under the Wall (the game blurs the edge of a cell by 2..3 blocks)", all(is_(x, y, z, "silence_crest") for y, z in ((208, -891), (219, -877), (219, -901), (300, -888))) and all(is_(x, y, z, "white_silence") for y, z in ((199, -900), (219, -909), (100, -900))))
    x, z = -300, -885; tpp("Cam", x + 0.5, 230, z + 0.5); there(x, z); time.sleep(0.5); R(f"execute positioned {x} 0 {z} positioned over motion_blocking run tp Cam ~ ~ ~"); time.sleep(0.6); g = gain(); chk(f"the cold on the crest, a clear day: {g} a second", near(g, 10), pos("Cam"))
def t_roof():
    print("[roof]"); go("Cam", *OPEN); plain(); keep(); x, y, z = (math.floor(v) for v in pos("Cam")); g = gain(); chk(f"the open Field: {g} a second", near(g, 10))
    R(f"fill {x - 1} {y + 3} {z - 1} {x + 1} {y + 5} {z + 1} minecraft:spruce_leaves[persistent=true]"); g = gain(); chk(f"under the leaves of a spruce: {g}", near(g, 10))
    R(f"fill {x - 1} {y + 3} {z - 1} {x + 1} {y + 5} {z + 1} minecraft:air"); R(f"setblock {x} {y + 3} {z} minecraft:spruce_planks"); g = gain(); chk(f"under one board: {g}", g == 0); R(f"setblock {x} {y + 3} {z} minecraft:air")
    old = "minecraft:air"; R(f"setblock {x} {y} {z} minecraft:stone_slab"); tpp("Cam", x + 0.5, y + 0.5, z + 0.5); g = gain(); chk(f"on a half slab under the sky: {g}", near(g, 10)); R(f"setblock {x} {y} {z} {old}")
    c = M["camps"]["1"]; q = c["note"]["stand"]; tpp("Cam", q[0] + 0.5, q[1], q[2] + 0.5); there(q[0], q[2]); time.sleep(1); setcold(600); time.sleep(3.2); chk(f"in the tent of the camp 1 it stays as it is: {cold()}", cold() == 600, pos("Cam"))
    import glob; from worldblocks import World
    f = M["boxes"]["snow2"]; W = World(*f); t = None
    for zz in range(f[1] + 2, f[3] - 1):
        for xx in range(f[0] + 2, f[2] - 1):
            for yy in range(62, 90):
                if t or "spruce_log" not in (W.get(xx, yy, zz) or "") or "spruce_log" in (W.get(xx, yy - 1, zz) or ""): continue
                up = [(W.get(xx + 1, yy + k, zz) or "minecraft:air").split("[")[0][10:] for k in range(-1, 24)]; hard = [k for k in range(1, 25) if up[k] not in ("air", "snow")]
                if up[0] not in ("air", "snow", "water") and hard and hard[0] >= 3 and all("leaves" in up[k] for k in hard): t = (xx + 1, yy, zz)
    if t: tpp("Cam", t[0] + 0.5, t[1] + 0.3, t[2] + 0.5); time.sleep(1); g = gain(); chk(f"beside the trunk of a spruce of the forest {t}: {g}", near(g, 10), pos("Cam"))
    else: chk("a spruce of the forest is found", False)
    L = M["chain"][0]; tpp("Cam", L[0] + 1.5, L[1] + 2, L[2] + 0.5); there(L[0], L[2]); time.sleep(1); g = gain(); chk(f"under a marker with its cloth: {g}", near(g, 10))
    go("Cam", *OPEN); x, y, z = (math.floor(v) for v in pos("Cam")); tpp("Cam", x + 0.5, y - 12, z + 0.5); R(f"fill {x} {y - 12} {z} {x} {y - 11} {z} minecraft:air"); time.sleep(0.4); tpp("Cam", x + 0.5, y - 12, z + 0.5); setcold(600); time.sleep(3.2); chk(f"in a cave: {cold()}", cold() == 600); go("Cam", *OPEN); R(f"fill {x} {y - 12} {z} {x} {y - 11} {z} minecraft:stone")
def open_ice(k): h = H[k]["box"]; R(f"fill {h[0]} 62 {h[1]} {h[2]} 62 {h[3]} minecraft:water replace #last_ember:silence_thin"); R(f"scoreboard players set #p{k} le.sil 2")
def close_ice(k): h = H[k]["box"]; R(f"fill {h[0]} 62 {h[1]} {h[2]} 62 {h[3]} minecraft:ice replace #last_ember:silence_wet"); R(f"scoreboard players set #p{k} le.sil 0"); R(f"scoreboard players set #pc{k} le.sil 0")
def mid(k): h = H[k]["box"]; return (h[0] + h[2] + 1) / 2, (h[1] + h[3] + 1) / 2
def near_hole(k, p="Cam", dx=-5.5, yaw=-90): h = H[k]["box"]; x, z = h[0] + dx, mid(k)[1]; tpp(p, x, 63, z, yaw, 0); there(x, z); time.sleep(1.2); return x, z
def t_water():
    print("[water]"); plain(); keep(); near_hole(1); open_ice(1); x, z = mid(1); leather(4)
    for n in (4, 0): leather(n); tpp("Cam", x, 61.2, z); g = gain(3, start=300); chk(f"in the water with {n} pieces of leather: {g} a second", near(g, 100, 12))
    R("kill @e[type=minecraft:oak_boat]"); R(f"summon minecraft:oak_boat {x} 62.6 {z} {{Tags:[\"t57\"]}}"); time.sleep(0.5); R("ride Cam mount @e[type=minecraft:oak_boat,tag=t57,limit=1]"); time.sleep(1); g = gain(3); chk(f"in a boat on it: {g}", near(g, 10), R("data get entity Cam RootVehicle.Entity.id")); R("ride Cam dismount"); R("kill @e[type=minecraft:oak_boat]"); near_hole(1); close_ice(1)
def t_fire():
    print("[fire]"); plain(); keep(); go("Cam", -410 + 9.7 - 0.5, -966 + 0.5); lit = block(-410, 67, -966, "minecraft:campfire[lit=true]"); R("setblock -410 67 -966 minecraft:campfire[lit=false]"); go("Cam", -406.5, -965.5); g = gain(3); chk(f"4 from the bonfire 25 that is out: {g} a second", near(g, 10), pos("Cam"))
    R("setblock -410 67 -966 minecraft:campfire[lit=true]"); time.sleep(0.5)
    for d in (3, 7):
        go("Cam", -409.5 + d, -965.5); g = gain(3, start=1100); chk(f"{d} from it while it burns: {g}", near(g, -120, 14), pos("Cam"))
    go("Cam", -409.5 + 9.5, -965.5); g = gain(3); chk(f"9.5 from it: {g}", near(g, 10), pos("Cam"))
    if not lit: R("setblock -410 67 -966 minecraft:campfire[lit=false]")
def look(p, x, y, z): R(f"execute as {p} at @s anchored eyes facing {x} {y} {z} anchored feet run tp @s ~ ~ ~ ~ ~"); time.sleep(0.4)
def t_campfire():
    print("[campfire]"); c = M["camps"]["1"]; o = c["o"]; fx, fz = c["fire"]; fy = o[1] + 1; plain(); keep(); tpp("Cam", fx + 0.5, fy, fz + 2.5, 180, 40); there(fx, fz); time.sleep(1.5); chk("the fire of the camp 1 is out", block(fx, fy, fz, "minecraft:campfire[lit=false]"))
    g = gain(5); chk(f"beside it: {g}", near(g, 10)); R("item replace entity Cam weapon.mainhand with minecraft:flint_and_steel"); look("Cam", fx + 0.5, fy + 0.4, fz + 0.5); tc.act("Cam", "!use"); time.sleep(0.8); chk("a real flint and steel lights it", block(fx, fy, fz, "minecraft:campfire[lit=true]"))
    time.sleep(2); g = gain(3, start=1100); chk(f"beside it: {g}", near(g, -120, 14))
    for d, want in ((4, -120), (6, 10)): go("Cam", fx + 0.5 + d, fz + 0.5); time.sleep(2.4); g = gain(3, start=1100); chk(f"{d} from it: {g}", near(g, want, 14 if want < 0 else 1.6), pos("Cam"))
    R(f"setblock {fx} {fy} {fz} minecraft:campfire[lit=false]"); tpp("Cam", fx + 0.5, fy, fz + 2.5); time.sleep(2.4); g = gain(3); chk(f"out again: {g}", near(g, 10))
    go("Cam", *OPEN); x, y, z = (math.floor(v) for v in pos("Cam")); R(f"setblock {x + 1} {y} {z} minecraft:torch"); R(f"setblock {x - 1} {y} {z} minecraft:lantern"); time.sleep(2); g = gain(3); chk(f"a torch and a lantern: {g}", near(g, 10)); R(f"setblock {x + 1} {y} {z} minecraft:air"); R(f"setblock {x - 1} {y} {z} minecraft:air")
    R("time set midnight"); R(f"setblock {x + 4} {y} {z} minecraft:soul_campfire[lit=true]"); time.sleep(2.4); g = gain(3, start=1100); chk(f"a soul fire 4 away at midnight: {g}", near(g, -120, 14)); R(f"setblock {x + 4} {y} {z} minecraft:air"); R("time set noon")
def t_warm():
    print("[warm: the Ember]"); [plain(p) for p in BOTH]; [keep(p) for p in BOTH]; tc.drop_ember(); go("Cam", *OPEN); go("Cam2", OPEN[0] + 3, OPEN[1]); R("execute as Cam run function last_ember:ember/give_to_me"); time.sleep(1)
    for n, want in ((1, 10), (2, -120)):
        R("function last_ember:altar/set_chapters {n:%d}" % n); time.sleep(2.5); a = gain(3, "Cam", 1100); b = gain(3, "Cam2", 1100); chk(f"{n} chapter(s): the bearer {a}, his fellow 3 away {b}", all(near(v, want, 14 if want < 0 else 1.6) for v in (a, b)), R("tag Cam list"))
    R("function last_ember:altar/set_chapters {n:0}"); tc.drop_ember()
STEW = 'minecraft:rabbit_stew[minecraft:custom_data={le_hot:1b},minecraft:food={nutrition:6,saturation:1.0f,can_always_eat:true}]'
def t_stew():
    print("[stew]"); plain(); keep(); go("Cam", *OPEN); R(f"item replace entity Cam weapon.mainhand with {STEW}"); setcold(1900); time.sleep(1.2); a = cold(); tc.act("Cam", "!use_on"); wait(lambda: not has("@a[name=Cam,nbt={SelectedItem:{id:\"minecraft:rabbit_stew\"}}]"), 5, 0.1); tc.act("Cam", "!use_off"); b = cold(); chk(f"eaten: {a} -> {b}", a - 830 <= b <= a - 770); t = gt(); game(6); chk(f"6 seconds under the sky: {cold()}", cold() == b)
    near_hole(1); open_ice(1); x, z = mid(1); tpp("Cam", x, 61.2, z); time.sleep(3); chk(f"3 seconds in the water: {cold()}", cold() == b); near_hole(1); close_ice(1); go("Cam", *OPEN); rate(100)
    while gt() < t + 20 * 117: time.sleep(0.05)
    c = cold(); rate(20); game(6); chk(f"nothing for 117 s ({c}), after 2 minutes it goes on ({cold()})", c == b and cold() > b)
def t_stages():
    print("[stages]"); plain(); go("Cam", *OPEN); heal()
    for v, s, amp in ((795, 1, None), (1795, 2, 0), (2395, 3, 1)):
        setcold(v); time.sleep(2.3); fx = R("data get entity Cam active_effects"); m = re.search(r"slowness", fx); a = 1 if re.search(r'amplifier: 1b[^}]*slowness|slowness[^}]*amplifier: 1b', fx) else 0 if m else None; chk(f"the stage {s} ({cold()}): slowness {a}", sc("Cam", "le.cst") == s and a == amp, fx)
    setcold(0); R("scoreboard players set Cam le.cst 0"); heal(); time.sleep(1.5); heal(); d0 = sc("Cam", "le.deaths") if False else 0; R("scoreboard objectives add t57d deathCount"); R("scoreboard players set Cam t57d 0"); rate(60); setcold(2400); t = gt(); wait(lambda: sc("Cam", "t57d") > 0, 100, 0.05); s = (gt() - t) / 20; rate(20); chk(f"sated, whole, unarmoured: dead after {s:.0f} s at the stage 3", s <= 120 and sc("Cam", "t57d") > 0)
    time.sleep(4); chk(f"after it: the cold {cold()}", cold() < 60); R("scoreboard objectives remove t57d"); plain(); keep()
    go("Cam", *OPEN); setcold(2390); R("effect give Cam minecraft:slowness 30 2 true"); time.sleep(3); setcold(0); time.sleep(3); chk("a slowness of another stays", "amplifier: 2b" in R("data get entity Cam active_effects")); R("effect clear Cam"); keep()
def t_death():
    print("[death]"); plain(); go("Cam", *OPEN); setcold(2000); time.sleep(1.2); R("execute in minecraft:overworld run spawnpoint Cam -452 90 -1064"); R("kill Cam"); time.sleep(4); chk(f"0 after a death ({cold()})", cold() < 80); keep()
def t_leave():
    print("[leave]"); plain(); keep(); go("Cam", *OPEN); setcold(1500); time.sleep(1.2); tpp("Cam", 0.5, 103, 10.5); game(5); go("Cam", *OPEN); time.sleep(1.5); a = cold(); chk(f"5 s in the Refuge: the cold is kept ({a})", a >= 1490)
    tpp("Cam", 0.5, 103, 10.5); game(23); go("Cam", *OPEN); time.sleep(1.2); chk(f"23 s in the Refuge: {cold()}", cold() <= 60)
    plain("Cam2"); keep("Cam2"); go("Cam2", OPEN[0] + 4, OPEN[1]); setcold(1700, "Cam2"); time.sleep(1.3); R("kick Cam2"); game(21); import test_valley as tv; tv.relaunch("Cam2"); tv.join("Cam2"); time.sleep(4); c = cold("Cam2"); chk(f"out of the game and in again: {c}", c < 700, c); keep("Cam2")
def t_lonely():      # #max is the highest of all the players: the other one waits in the Refuge
    print("[lonely]"); tpp("Cam2", 0.5, 103, 10.5); plain(); [R(f"item replace entity Cam armor.{s} with minecraft:iron_{k}") for s, k in (("head", "helmet"), ("chest", "chestplate"), ("legs", "leggings"), ("feet", "boots"))]; keep(); W = os.path.join(ROOT, "server/build/walk"); fires = {24: (-560, 79, -905), 25: (-410, 67, -966), 26: (-255, 65, -991), 27: (-80, 65, -1010), 28: (240, 81, -950)}
    for q in fires.values(): R(f"setblock {q[0]} {q[1]} {q[2]} minecraft:campfire[lit=true]")
    for a, b in ((24, 25), (25, 26), (26, 27), (27, 28)):
        f = os.path.join(W, f"r3_{a}_{b}.json"); p = json.load(open(f)); tpp("Cam", *p["start"]); there(p["start"][0], p["start"][2]); fx, fy, fz = fires[b]; R(f"setblock {fires[a][0]} {fires[a][1]} {fires[a][2]} minecraft:campfire[lit=true]"); setcold(0) if a == 24 else None; time.sleep(2); R("scoreboard players set #max le.cold 0"); t = gt(); c0 = cold()
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/walkbot.py"), f, "--clear", "--out", os.path.join(W, f"cold_{a}_{b}")], capture_output=True, text=True).stdout; R(f"setblock {fx} {fy} {fz} minecraft:campfire[lit=true]"); s = (gt() - t) / 20; m = sc("#max", "le.cold"); R("gamemode survival Cam"); time.sleep(10); chk(f"{a} -> {b}: {s:.0f} s, the cold {c0} -> {m} at the most, {cold()} after 10 s by the fire", m < 1800 and cold() < 200 and "PROBLEM" not in r, r[-300:])
    for n, q in fires.items():      # every fire as its bonfire is by the storage (24 burns from the start)
        lit = "passed" in R(f"execute if data storage last_ember:bonfires by.b{n}{{state:1}}"); R(f"forceload add {q[0]} {q[2]}"); there(q[0], q[2]); R(f"setblock {q[0]} {q[1]} {q[2]} minecraft:campfire[lit={str(lit).lower()}]"); ok = block(*q, f"minecraft:campfire[lit={str(lit).lower()}]"); R(f"forceload remove {q[0]} {q[2]}"); chk(f"the bonfire {n} is left as it was: burning {lit}", ok)
RACES = {1: "human", 2: "elf", 3: "dwarf", 4: "halfling", 5: "ashborn"}
def people(r, p="Cam"): R("scoreboard players set #tiersync le.alt 0"); R(f"execute as {p} run function last_ember:char/set {{race:{r},class:2,tier:0}}"); time.sleep(0.8); R(f"clear {p}")
def patch(big=True): return max(M["powder"], key=lambda p: len(p["cells"])) if big else M["powder"][0]
def t_powder():
    print("[powder]"); p = patch(); inn = [c for c in p["cells"] if c[2]]; x, z = inn[len(inn) // 2][:2]; g = p["g"]; plain()
    for r, nm in RACES.items():
        people(r); plain(); keep(); tpp("Cam", x + 0.5, g + 1, z + 0.5, 90 * (r % 4), 0); there(x, z); time.sleep(2.0); y0 = pos("Cam")[1]; setcold(300); time.sleep(1.1); a = cold(); time.sleep(1.0); b = cold(); tc.act("Cam", "!fwd_on"); t = time.time(); out = wait(lambda: pos("Cam")[1] >= g + 0.95 and not has("@a[name=Cam,predicate=!last_ember:castle/on_ground]"), 14, 0.1); s = time.time() - t; tc.act("Cam", "!fwd_off"); time.sleep(0.6); mod = R("attribute Cam minecraft:step_height modifier value get last_ember:deep_snow"); chk(f"{nm}: sinks to {y0 - g - 1:.1f}, +{b - a} a second, out in {s:.1f} s, the high step is gone", y0 < g and out and s <= 10 and 30 <= b - a <= 50 and "has no" in mod.lower() + ("has no" if "Can't" in mod or "not" in mod else ""), (y0, g, out, pos("Cam"), mod))
    people(1)
def t_powder_boots():
    print("[powder_boots]"); p = patch(); inn = [c for c in p["cells"] if c[2]]; x, z = inn[len(inn) // 2][:2]; g = p["g"]; plain(); keep(); R("item replace entity Cam armor.feet with minecraft:leather_boots"); tpp("Cam", x + 0.5, g + 1.05, z + 0.5, 0, 0); there(x, z); time.sleep(3); chk(f"leather boots hold on the surface: {pos('Cam')[1]} (the snow at {g + 1})", abs(pos("Cam")[1] - g - 1) < 0.1)
    R("kill @e[type=minecraft:marker,tag=t57]"); hs = {}; n0 = sc("Cam", "le.silh"); time.sleep(8); chk("the hiss near it is timed", 0 <= sc("Cam", "le.silh") <= 10)
def state(k): return sc(f"#p{k}")
def t_poly():
    print("[poly]"); plain(); keep()
    for k in H:
        near_hole(k); x, z = mid(k); close_ice(k); tpp("Cam", x, 63, z, -90, 0); c = wait(lambda: state(k) == 1, 2, 0.03); fr = block(math.floor(x), 62, math.floor(z), "minecraft:frosted_ice"); t = gt(); o = wait(lambda: state(k) == 2, 3, 0.03); s = gt() - t; time.sleep(0.6); w = all(block(a, 62, b, "minecraft:water") for a in (H[k]["box"][0], H[k]["box"][2]) for b in (H[k]["box"][1], H[k]["box"][3])); chk(f"polynya {k}: standing on it: it cracks {c}, the cracks are seen {fr}, breaks {o} after {s} ticks, all water {w}, he is in it ({pos('Cam')[1]:.1f})", c and fr and o and 7 <= s <= 14 and w and pos("Cam")[1] < 62.6); near_hole(k); close_ice(k)
    k = 4; x, z = mid(k); h = H[k]["box"]
    for nm, sp in (("walking", None), ("running (Speed II)", 1)):
        close_ice(k); near_hole(k, dx=-1.6); R("effect clear Cam minecraft:speed"); sp and R(f"effect give Cam minecraft:speed 30 {sp} true"); st0 = sc("#ptest"); tc.act("Cam", "!fwd_on"); seen = False; t = time.time()
        while time.time() - t < 2.2: seen |= state(k) == 1; time.sleep(0.02)
        tc.act("Cam", "!fwd_off"); time.sleep(1.2); chk(f"{nm} across the polynya 4 (6 long): it cracked {seen}; the state after {state(k)}, he is at {pos('Cam')[0]:.1f} (its edge {h[2] + 1})", seen)
    R("effect clear Cam minecraft:speed"); keep()
    time.sleep(3.2); close_ice(k); tpp("Cam", x, 63, z); tc.act("Cam", "!jump_on"); c = wait(lambda: state(k) == 2, 6, 0.05); tc.act("Cam", "!jump_off"); chk("jumping on it breaks it", c); near_hole(k); close_ice(k)
    near_hole(k, "Cam2", dx=-3.5); plain("Cam2"); keep("Cam2"); tpp("Cam", x - 1, 63, z); tpp("Cam2", x + 1, 63, z); c = wait(lambda: state(k) == 2, 4, 0.05); time.sleep(0.8); chk("two at once: both in the water", c and all(pos(p)[1] < 62.6 for p in BOTH), [pos(p) for p in BOTH]); near_hole(k); near_hole(k, "Cam2"); close_ice(k)
    R(f"summon minecraft:oak_boat {x} 63 {z} {{Tags:[\"t57\"]}}"); time.sleep(0.4); R("ride Cam mount @e[type=minecraft:oak_boat,tag=t57,limit=1]"); time.sleep(4); chk(f"in a boat on it: whole ({state(k)})", state(k) == 0 and has("@e[type=minecraft:oak_boat,tag=t57]")); R("ride Cam dismount"); R("kill @e[type=minecraft:oak_boat]"); near_hole(k)
    R(f"summon minecraft:zombie {x} 63 {z} {{Tags:[\"t57\",\"le.noelite\"],PersistenceRequired:1b}}"); R(f"summon minecraft:item {x} 63.2 {z} {{Item:{{id:\"minecraft:anvil\",count:1}},Tags:[\"t57\"]}}"); time.sleep(4); chk(f"a zombie and a thing on it: whole ({state(k)})", state(k) == 0); R("kill @e[tag=t57]")
    tpp("Cam", x, 63, z); time.sleep(0.2); R("gamemode creative Cam"); near_hole(k); R("gamemode survival Cam")
def quick(*l, p="Cam"): tc.act(p, "\n".join(("!quick",) + l))
def t_edge():
    """a step on the edge and at once back by the real keys, one request: a line is a tick of the client. On the ice he goes off slowly and slides on; he touches
    the polynya while his box does (his middle less than 0.3 before the edge)"""
    print("[edge]"); plain(); keep(); k = 4; h = H[k]["box"]; z = mid(k)[1]; res = {}
    for nm, dx, ns in (("a short step from a stand", -0.6, (4, 5, 6, 7)), ("a walk up to it", -2.5, (17, 18, 19, 20))):
        for n in ns * 2:
            near_hole(k); close_ice(k); tpp("Cam", h[0] + dx, 63, z, -90, 0); time.sleep(0.5); q = threading.Thread(target=quick, args=(*["!fwd_on"] * n, "!fwd_off", "!back_on", *["!back_on"] * 17, "!back_off")); q.start(); T = []; seen = broke = False; t = time.time()
            while time.time() - t < 2.4: T.append((gt(), pos("Cam")[0] - h[0])); s = state(k); seen |= s > 0; broke |= s == 2
            q.join(); on = [a for a, b in T if b > -0.3]; far = max(b for _, b in T); print(f"       {nm}, {n} ticks forward: his middle {far:+.2f} over the edge, touches it for about {on[-1] - on[0] + 1 if on else 0} ticks, cracked {seen}, broke {broke}", flush=True)
            if seen: res.setdefault(far <= 0.15, []).append(broke)
    v, w = res.get(True, []), res.get(False, []); chk(f"a step on the very edge (his middle at most 0.15 over it): cracked {len(v)} times, whole again {v.count(False)}", v and not any(v)); print(f"       a deeper one, up to a block: cracked {len(w)} times, whole again {w.count(False)}")
    near_hole(k); close_ice(k)
TAP = ["!fwd_on"] * 2 + ["!fwd_off"] * 2 + ["!fwd_on"]      # two ticks a key: with one the slow client of the cloud often misses the double tap
def t_dash(n=5):
    """by the real keys, no potion: run and sprint-jump from the east (clear ice 12 long and more before each) over every polynya; the long ones (2, 4, 6) let at most one run of five over; the jumps are printed, no threshold"""
    print("[dash]"); load("test_isle").sprinter(); plain(); keep(); SPRINT = 'if predicate {type:"minecraft:entity_properties",entity:"this",predicate:{"minecraft:flags":{is_sprinting:true}}}'
    for jump in (False, True):
        for k in H:
            h = H[k]["box"]; z = mid(k)[1]; fell = cracked = ran = done = tries = 0; V = []
            while done < n and tries < n + 4:
                tries += 1; near_hole(k); close_ice(k); tpp("Cam", h[2] + 8 + 0.37 * (tries % 4), 63, z, 90, 0); time.sleep(0.4); quick(*TAP, *(["!jump_on"] if jump else [])); c = s = d = False; T = []; t = time.time()
                while time.time() - t < 3.5:
                    q = pos("Cam"); T.append((time.time(), q[0])); st = state(k); c |= st > 0; s = s or "passed" in R(f"execute as Cam {SPRINT}")
                    if q[1] < 62.4: d = True; break
                    if q[0] < h[0] - 1.5: break
                quick("!jump_off", "!fwd_off"); I = [a for a in T if a[1] < h[2] + 5]; v = (I[0][1] - I[-1][1]) / max(0.05, I[-1][0] - I[0][0]) if I else 0
                if not s or not (d or T[-1][1] < h[0]): print(f"      (polynya {k}: no clean pass: sprinting {s}, x {T[-1][1]:.1f}, not counted)"); continue
                done += 1; fell += d; cracked += c; V.append(v)
            m = f"{'sprint-jumping' if jump else 'running'} over the polynya {k} ({h[2] - h[0] + 1} long): fell in {fell} of {done}, cracked {cracked}, {sum(V) / max(1, len(V)):.1f} blocks a second"
            chk(m, done == n and fell >= n - 1) if k in (2, 4, 6) and not jump else print("      ", m, flush=True)
            near_hole(k); close_ice(k)
def t_sneak():
    print("[sneak]"); plain(); keep()
    for k in (4, 7):
        close_ice(k); near_hole(k, dx=-1.0); tc.act("Cam", "!sneak_on"); time.sleep(0.3); tc.act("Cam", "!fwd_on"); seen = False; t = time.time()
        while time.time() - t < 7: seen |= state(k) != 0; time.sleep(0.05)
        tc.act("Cam", "!fwd_off"); p = pos("Cam"); tc.act("Cam", "!sneak_off"); chk(f"sneaking across the polynya {k}: the ice never cracks, he is over it (x {p[0]:.1f}, its edge {H[k]['box'][2] + 1})", not seen and p[0] > H[k]["box"][2] + 1, p)
    k = 4; close_ice(k); near_hole(k); tc.act("Cam", "!sneak_on"); time.sleep(0.3); x, z = mid(k); tpp("Cam", x, 63, z); tc.act("Cam", "!jump_on"); seen = False; up = 0; t = time.time()
    while time.time() - t < 5: seen |= state(k) != 0; up = max(up, pos("Cam")[1]); time.sleep(0.03)
    tc.act("Cam", "!jump_off"); tc.act("Cam", "!sneak_off"); near_hole(k); chk(f"jumping on it while sneaking (up to {up:.1f}): it holds", not seen and up > 63.8)
def t_refreeze():
    print("[refreeze]"); plain(); keep(); k = 2; near_hole(k); open_ice(k); R(f"scoreboard players set #pw{k} le.sil 0"); x, z = mid(k); f = lambda b: block(math.floor(x), 62, math.floor(z), b)
    rate(80); game(70); a = f("minecraft:water"); chk("70 s with a player beside it: open", a); t = gt(); go("Cam", x - 40, z + 20); game(50); b = f("minecraft:water"); wait(lambda: f("minecraft:ice"), 20, 0.1); s = (gt() - t) / 20; rate(20); chk(f"without players it is water after 50 s ({b}), frozen over after {s:.0f} s, the state {state(k)}", b and 58 <= s <= 74 and state(k) == 0)
    near_hole(k); R("item replace entity Cam weapon.mainhand with minecraft:diamond_pickaxe"); h = H[k]["box"]; tpp("Cam", h[0] - 0.7, 63, z, -90, 62); time.sleep(0.6); tc.act("Cam", "!attack_on"); time.sleep(1.2); tc.act("Cam", "!attack_off"); w = any(block(a, 62, b, "minecraft:water") for a in range(h[0], h[2] + 1) for b in range(h[1], h[3] + 1)); chk("a pickaxe breaks it: the same water", w); go("Cam", x - 40, z + 20); rate(80); game(66); rate(20); chk("and it is whole again", all(block(a, 62, b, "minecraft:ice") for a in range(h[0], h[2] + 1) for b in range(h[1], h[3] + 1)))
def t_climb():
    print("[climb]"); people(1); plain(); keep()
    for k in H:
        near_hole(k); open_ice(k); x, z = mid(k); tpp("Cam", x, 60.2, z, 0, 0); time.sleep(0.4); tc.act("Cam", "!jump_on"); tc.act("Cam", "!fwd_on"); t = time.time(); o = wait(lambda: pos("Cam")[1] >= 62.95 and has("@a[name=Cam,predicate=last_ember:castle/on_ground]"), 12, 0.08); s = time.time() - t; tc.act("Cam", "!fwd_off"); tc.act("Cam", "!jump_off"); chk(f"out of the polynya {k}: {s:.1f} s", o, pos("Cam")); near_hole(k); close_ice(k)
    k = 5; near_hole(k); x, z = mid(k)
    for r, nm in RACES.items():
        people(r); plain(); keep(); [R(f"item replace entity Cam armor.{s} with minecraft:netherite_{q}") for s, q in (("head", "helmet"), ("chest", "chestplate"), ("legs", "leggings"), ("feet", "boots"))]; res = []
        for yaw in (0, 90, 180, -90):
            open_ice(k); tpp("Cam", x, 60.2, z, yaw, 0); time.sleep(0.4); tc.act("Cam", "!jump_on"); tc.act("Cam", "!fwd_on"); t = time.time(); o = wait(lambda: pos("Cam")[1] >= 62.95 and has("@a[name=Cam,predicate=last_ember:castle/on_ground]"), 10, 0.08); res.append(time.time() - t if o else 99); tc.act("Cam", "!fwd_off"); tc.act("Cam", "!jump_off")
        chk(f"{nm} in netherite out of the water: " + ", ".join(f"{v:.1f}" for v in res) + " s to the four sides", max(res) < 10)
    people(1); near_hole(k); close_ice(k)
def t_voids():
    print("[voids]"); R('data modify storage last_ember:dt dim set value "minecraft:overworld"')
    for k, h in H.items():
        b = h["box"]; miss = []
        for a in (b[0], b[2]):
            for c in (b[1], b[3]):
                for y in range(h["bed"] + 1, 62):
                    [R(f"scoreboard players set #{q} le.e {v}") for q, v in (("x", a), ("y", y), ("z", c))]; R("function last_ember:death/gen/is_void"); sc("#void", "le.e") == 1 or miss.append((a, y, c))
        chk(f"the water under the polynya {k} (y {h['bed'] + 1}..61) sends a trail to the urn", not miss, miss[:4])
    R("data modify storage last_ember:ash t set value {}"); n0 = R("data get storage last_ember:ash urns.r3.trails").count("owner:"); plain(); near_hole(3); open_ice(3); x, z = mid(3); R("item replace entity Cam inventory.0 with minecraft:dirt 5"); tpp("Cam", x, 60, z); time.sleep(0.6); R("kill Cam"); time.sleep(4.5); n1 = R("data get storage last_ember:ash urns.r3.trails").count("owner:"); chk(f"a real death under the ice: the urn of Р3 {n0} -> {n1}", n1 == n0 + 1); keep(); near_hole(3); close_ice(3)
def t_chain():
    print("[chain]"); L = M["chain"]; go("Cam", L[0][0] - 6, L[0][2]); time.sleep(6)
    for x, g, z, _ in L[:2]: chk(f"a marker at {x} {z}", all(block(x, g + k, z, "minecraft:spruce_fence") for k in (1, 2, 3)) and block(x, g + 4, z, "minecraft:red_banner"))
    x, g, z, _ = L[2]; go("Cam", x - 6, z); s = f"x={x - 2},y={g - 1},z={z - 2},dx=4,dy=6,dz=4"; chk("the last one is made of displays", wait(lambda: count(f"@e[type=minecraft:block_display,tag=le.sil,{s}]") == 3 and count(f"@e[type=minecraft:item_display,tag=le.sil,{s}]") == 1, 14)); r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/silence_plan.py")], capture_output=True, text=True).stdout; print("    " + "\n    ".join(l for l in r.splitlines() if "chain" in l or "27" in l)); chk("silence_plan.py: no stop condition", "STOP" not in r)
FB = "x=-606,y=40,z=-1156,dx=271,dy=90,dz=149"
def t_field():
    print("[field]"); plain(); keep(); go("Cam", *OPEN); n = lambda: count("@e[type=minecraft:armor_stand,tag=le.sil_f]"); wait(lambda: n() == 56, 25, 0.5); time.sleep(4); chk(f"56 standing figures and 4 walkers ({n()}, {[count(f'@e[type=minecraft:armor_stand,tag=le.sil_w{k}]') for k in range(1, 5)]})", n() == 56 and all(count(f"@e[type=minecraft:armor_stand,tag=le.sil_w{k}]") == 1 for k in range(1, 5)))
    a = R("execute as @e[type=minecraft:armor_stand,tag=le.sil_f] run data get entity @s Rotation"); y = [float(v) % 360 for v in re.findall(r"\[(-?[\d.E-]+)f", a)]; north = sum(abs(v - 180) <= 8.1 for v in y); chk(f"{north} of 44 look north within 8 degrees", north >= 44)
    d = R("execute as @e[type=minecraft:armor_stand,tag=le.sil_f] run data get entity @s"); chk("invulnerable, no slot can be used, nothing enchanted", d.count("DisabledSlots: 4144959") == 56 and d.count("Invulnerable: 1b") == 56 and "enchantments" not in d, (d.count("DisabledSlots: 4144959"), d.count("Invulnerable: 1b")))
    q = M["field"]["circle"][0]; go("Cam", q[0] + 0.5, q[2] + 2.5, 180, 20); R("clear Cam"); look("Cam", q[0] + 0.5, q[1] + 1.4, q[2] + 0.5); tc.act("Cam", "!use"); time.sleep(0.5); chk("a click takes nothing off a figure", "Inventory: []" in R("data get entity Cam") or R("data get entity Cam Inventory").rstrip().endswith("[]"), R("data get entity Cam Inventory")[-200:]); [tc.act("Cam", "!hit") for _ in range(3)]; chk("a blow does not break it", n() == 56)
def wp(k): return pos(f"@e[type=minecraft:armor_stand,tag=le.sil_w{k},limit=1]")
def face(p, q, turn=0): R(f"execute as {p} at @s facing {q[0]} ~ {q[2]} rotated ~{turn} 0 run tp @s ~ ~ ~ ~ ~")
def t_walkers():
    print("[walkers]"); [plain(p) for p in BOTH]; [keep(p) for p in BOTH]; k = 1; go("Cam2", 0.5, 10.5) if False else tpp("Cam2", 0.5, 103, 10.5); x, g, z = M["field"]["walkers"][k - 1]; go("Cam", x + 0.5, z + 20.5); wait(lambda: wp(k), 20); time.sleep(2); R(f"function last_ember:silence/gen/whome_{k}"); time.sleep(0.5)
    a = wp(k); go("Cam", x + 0.5, z + 20.5, 180); face("Cam", a); time.sleep(0.6); a = wp(k); face("Cam", a); game(60); b = wp(k); chk(f"60 s face to it: it has moved {dist(a, b):.2f}", dist(a, b) < 0.01); face("Cam", b, 180); n0 = sc("#steps"); far = []; last = b; big = 0
    t = gt()
    while gt() < t + 1200: c = wp(k); d = dist(last, c); d > 0.01 and far.append(d); big = max(big, d); last = c; time.sleep(0.2)
    c = wp(k); p = pos("Cam"); d = math.hypot(c[0] - p[0], c[2] - p[2]); chk(f"60 s back to it: {len(far)} steps of {min(far or [0]):.2f}..{max(far or [0]):.2f}, it stands {d:.2f} behind", len(far) >= 15 and 2.95 <= d <= 3.75, (b, c, p)); chk("one creak", sc(f"#wk{k}") == 1); yaw = float(re.search(r"\[(-?[\d.E-]+)f", R(f"data get entity @e[type=minecraft:armor_stand,tag=le.sil_w{k},limit=1] Rotation")).group(1)); want = math.degrees(math.atan2(-(p[0] - c[0]), p[2] - c[2])); chk(f"it looks at him ({yaw:.0f}, {want:.0f})", abs((yaw - want + 180) % 360 - 180) < 12)
    R(f"function last_ember:silence/gen/whome_{k}"); time.sleep(0.5); go("Cam", x + 0.5, z + 18.5); go("Cam2", x + 6.5, z + 20.5); a = wp(k); face("Cam", a, 180); face("Cam2", a); game(20); chk("Cam turns away, Cam2 looks: no step", dist(a, wp(k)) < 0.01); face("Cam2", a, 100); game(8); chk(f"both look elsewhere (one 100 degrees aside): it goes ({dist(a, wp(k)):.1f})", dist(a, wp(k)) > 2); a = wp(k); face("Cam2", a, 60); game(5); chk("60 degrees aside counts as a look", dist(a, wp(k)) < 0.01)
    n = 0; seen = 0; tpp("Cam2", 0.5, 103, 10.5); R(f"function last_ember:silence/gen/whome_{k}"); go("Cam", x + 0.5, z + 16.5)
    for i in range(40):                    # jerks: he turns to it and away; a step while he looks is counted
        face("Cam", wp(k), 180); time.sleep(0.6); face("Cam", wp(k)); time.sleep(0.08); a = wp(k); time.sleep(0.35); b = wp(k); seen += dist(a, b) > 0.01
    chk(f"40 jerks: steps while he looks {seen}", seen == 0)
    tpp("Cam", 0.5, 103, 10.5); R("scoreboard players set #r3_hold le.reg 1"); q = wp(k); R("forceload add -500 -1080 -460 -1030"); R(f"scoreboard players set #wt{k} le.sil 298"); time.sleep(1); R("scoreboard players set #ns le.sil 1"); R("function last_ember:silence/gen/walkers_s"); R("function last_ember:silence/gen/walkers_s"); time.sleep(0.4); b = wp(k); chk(f"after five minutes without players it is at home ({b})", b and math.hypot(b[0] - x - .5, b[2] - z - .5) < 0.05); R("forceload remove -500 -1080 -460 -1030"); R("scoreboard players set #r3_hold le.reg 0")
    f = M["field"]["walkers"][3]; go("Cam", -335.5 + 22, f[2] + 0.5, -90); R("function last_ember:silence/gen/whome_4"); game(40); b = wp(4); chk(f"beyond the edge of the Field it does not follow (x {b and b[0]:.1f} <= -334)", b and b[0] <= -334)
def L(k): return pos(f"@e[type=minecraft:item_display,tag=le.sil_l{k},limit=1]")
def t_lights():
    print("[lights]"); plain(); keep(); go("Cam", *OPEN); time.sleep(3); chk("by day none", count("@e[type=minecraft:item_display,tag=le.sil_l]") == 0); R("time set midnight"); wait(lambda: all(sc(f"#l{k}") == 1 for k in (1, 2, 3)), 40, 0.5); chk(f"at night three ({[L(k) for k in (1, 2, 3)]})", count("@e[type=minecraft:item_display,tag=le.sil_l]") == 3); k = next((q for q in (1, 2, 3) if L(q)), 1); a = L(k); game(10); b = L(k); d = math.hypot(a[0] - b[0], a[2] - b[2]); chk(f"in 10 s one has gone {d:.1f}", 5 <= d <= 12)
    c = L(k); R(f"execute positioned {c[0]} 0 {c[2]} positioned over motion_blocking_no_leaves run summon minecraft:marker ~ ~ ~ {{Tags:[\"t57m\"]}}"); m = pos("@e[type=minecraft:marker,tag=t57m,limit=1]"); R("kill @e[type=minecraft:marker,tag=t57m]"); chk(f"it is {c[1] - m[1]:.2f} over the ground", 0.5 <= c[1] - m[1] <= 5); b = L(k); go("Cam", b[0] + 8, b[2]); time.sleep(2.2); chk("a player 8 away: it is out", L(k) is None and sc(f"#l{k}") == 0); rate(80); t = gt(); go("Cam", *OPEN); wait(lambda: sc(f"#l{k}") == 1, 40, 0.1); s = (gt() - t) / 20; rate(20); p = pos("Cam"); q = L(k); chk(f"it burns again after {s:.0f} s, {q and dist(p, q):.0f} away", 55 <= s <= 110 and q and dist(p, q) >= 38); R("time set noon"); time.sleep(2.5); chk("the morning: none", count("@e[type=minecraft:item_display,tag=le.sil_l]") == 0)
def t_camps():
    print("[camps]")
    for k, c in ((int(a), b) for a, b in M["camps"].items()):
        o = c["o"]; go("Cam", c["yard"][0] + 0.5, c["yard"][1] + 0.5); s = f"@e[type=#last_ember:silence_ents,tag=le.sil,x={o[0] - 32},y=40,z={o[2] - 32},dx=64,dy=90,dz=64,tag=!le.sil_f,tag=!le.sil_walk,tag=!le.sil_l]"; n = wait(lambda: count(f"@e[type=minecraft:interaction,tag=le.siln{k}]") == 1, 14, 0.4); bx, bz = c["barrel"]; fx, fz = c["fire"]
        chk(f"camp {k}: the note {n}, {count(s)} entities, the fire is out, the barrel holds r3/common", n and block(fx, o[1] + 1, fz, "minecraft:campfire[lit=false]") and "r3/common" in R(f"data get block {bx} {o[1] + 1} {bz} LootTable"), R(f"data get block {bx} {o[1] + 1} {bz}"))
def t_notes():
    print("[notes: a real click]"); plain(); keep()
    for k, c in ((int(a), b) for a, b in M["camps"].items()):
        q = c["note"]; s = q["stand"]; go("Cam", c["yard"][0] + 0.5, c["yard"][1] + 0.5); wait(lambda: count(f"@e[type=minecraft:interaction,tag=le.siln{k}]") == 1, 14, 0.4); tpp("Cam", s[0] + 0.5, s[1], s[2] + 0.5); R("scoreboard players set Cam le.siwin 0"); time.sleep(1); look("Cam", q["x"], q["y"] + 0.1, q["z"]); tc.act("Cam", "!use"); time.sleep(0.8); chk(f"the note {k} opens its window ({sc('Cam', 'le.siwin')})", sc("Cam", "le.siwin") == k); tc.act("Cam", "!sneak_off")
def zombies(n, x, z, extra=""):
    for i in range(n): R(f"execute positioned {x + (i % 8) * 1.5} 0 {z + (i // 8) * 1.5} positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {{Tags:[\"t57\"{extra}],PersistenceRequired:1b,NoAI:1b,IsBaby:0b}}")
Z = "@e[type=minecraft:zombie,tag=t57"
def t_frost():
    print("[frost]"); plain(); keep(); go("Cam", *OPEN); R("scoreboard players set #elitechance le.el 0"); zombies(40, OPEN[0] - 6, OPEN[1] + 6); time.sleep(4); d = R(f"execute as {Z}] run data get entity @s equipment"); L_ = [l for l in d.split("data: ")[1:]]; n = {s: sum(f"last_ember:rime_{s}" in l for l in L_) for s in ("head", "chest", "legs", "feet")}; a = [float(v) for v in re.findall(r"is ([\d.]+)", R(f"execute as {Z}] run attribute @s minecraft:armor get"))]
    chk(f"40 new zombies: the armour of rime {n}, armour {min(a or [0])}..{max(a or [0])}", len(L_) == 40 and n["head"] == n["chest"] == 40 and all(10 <= n[s] <= 30 for s in ("legs", "feet")) and min(a) >= 8 and max(a) <= 12); chk("unbreakable, cursed to vanish, no drop chances written", d.count("vanishing_curse") >= 80 and "unbreakable" in d)
    R("kill @e[type=minecraft:item,distance=0..]"); R(f"execute as {Z}] run damage @s 500 minecraft:player_attack by Cam"); time.sleep(1.6); it = R("execute as @e[type=minecraft:item] run data get entity @s Item.id"); chk("killed by a player: nothing of it falls", "leather" not in it and "rotten_flesh" in it, it[-300:]); R("kill @e[type=minecraft:item,distance=0..]")
    zombies(3, OPEN[0] - 6, OPEN[1] + 6, ',"le.keep"'); zombies(3, OPEN[0] - 6, OPEN[1] + 9, ',"le.noelite"'); zombies(3, OPEN[0] - 6, OPEN[1] + 12, ',"le.contract"'); time.sleep(3); chk("le.keep, le.noelite, le.contract: none", count(Z + ",tag=le.rime]") == 0); R(f"kill {Z}]")
    R("scoreboard players set #elitechance le.el 100"); zombies(1, OPEN[0] - 6, OPEN[1] + 6, ',"le.rolled"'); R(f"execute as {Z}] at @s run function last_ember:elite/make"); time.sleep(1.5); e = R(f"data get entity {Z},limit=1] equipment"); chk("an elite keeps its own helmet, the rest is rime", "rime_chest" in e and "rime_head" not in e and "leather_helmet" in e, e); R(f"kill {Z}]"); R("kill @e[type=minecraft:item,distance=0..]")
def fire(s): m = re.search(r"data: (-?\d+)s", R(f"data get entity {s} Fire")); return int(m.group(1)) if m else -99
def t_hat():
    print("[hat]"); plain(); keep(); R("scoreboard players set #elitechance le.el 0"); go("Cam", -556.5, -912.5); R("summon minecraft:zombie -548.5 83 -912.5 {Tags:[\"t57\"],PersistenceRequired:1b,NoAI:1b}"); time.sleep(2.5); s = Z + ",limit=1]"; e = R(f"data get entity {s} equipment"); chk("north of the axis: the helmet of rime", "rime_head" in e, e)
    R(f"execute positioned -558.5 0 -857.5 positioned over motion_blocking run tp {s} ~ ~ ~"); time.sleep(2.4); e = R(f"data get entity {s} equipment"); chk("south of it: the helmet is off, the rest stays", "rime_head" not in e and "rime_chest" in e, e); R(f"tp {s} -548.5 83 -912.5"); time.sleep(2.4); e = R(f"data get entity {s} equipment"); chk("back: the helmet again", "rime_head" in e, e)
    R(f"kill {Z}]"); R("summon minecraft:zombie -548.5 83 -912.5 {Tags:[\"t57\",\"le.rolled\",\"le.r3hat\"],PersistenceRequired:1b,NoAI:1b}"); time.sleep(1.5); chk("one with the hat of an older world lives on as it is", "rime" not in R(f"data get entity {s} equipment")); R(f"kill {Z}]")
def t_burn():
    print("[burn]"); plain(); keep(); R("scoreboard players set #elitechance le.el 0"); R("time set noon"); go("Cam", -556.5, -912.5); R("summon minecraft:zombie -548.5 200 -912.5 {Tags:[\"t57\"],PersistenceRequired:1b,NoAI:1b,IsBaby:0b}"); time.sleep(2.5); s = Z + ",limit=1]"; R(f"data modify entity {s} Fire set value 0s"); time.sleep(10); chk(f"noon in Р3, the helmet of rime: it does not burn (Fire {fire(s)})", fire(s) <= 0 and has(s)); R(f"execute positioned -558.5 0 -857.5 positioned over motion_blocking run tp {s} ~ ~ ~"); ok_ = wait(lambda: fire(s) > 0, 15, 0.3); chk(f"south of the axis it burns (Fire {fire(s)})", ok_); R(f"kill {Z}]")
def t_hit():
    print("[hit]"); [plain(p) for p in BOTH]; [keep(p) for p in BOTH]; go("Cam", *OPEN); go("Cam2", OPEN[0] + 5, OPEN[1]); R("scoreboard players set #elitechance le.el 0"); zombies(1, OPEN[0] + 2, OPEN[1] + 2); time.sleep(2.5); s = Z + ",limit=1]"; R("effect clear Cam"); heal(); setcold(300); time.sleep(0.3); a = cold(); R(f"damage Cam 1 minecraft:mob_attack by {s}"); time.sleep(0.2); b = cold(); chk(f"a blow: {a} -> {b}", 195 <= b - a <= 225)
    R("tag Cam add le.warm"); time.sleep(0.6); R("tag Cam add le.warm"); a = cold(); R(f"damage Cam 1 minecraft:mob_attack by {s}"); time.sleep(0.15); b = cold(); chk(f"in the Warmth of the Ember: {a} -> {b}", b <= a + 15); R("tag Cam remove le.warm")
    R("item replace entity Cam weapon.offhand with minecraft:shield"); zp = pos("Cam"); R(f"tp {s} {zp[0]} {zp[1]} {zp[2] + 2}"); R(f"tp Cam {zp[0]} {zp[1]} {zp[2]} 0 0"); tc.act("Cam", "!use_on"); time.sleep(0.8); a = cold(); R(f"damage Cam 1 minecraft:mob_attack by {s}"); time.sleep(0.2); b = cold(); tc.act("Cam", "!use_off"); chk(f"on a raised shield: {a} -> {b}", b <= a + 15)
    R(f"data merge entity {s} {{NoAI:0b}}"); plain(); setcold(100); h0 = 0; got = wait(lambda: cold() >= 300, 15, 0.1); chk("a real blow of a living one adds too", got, cold()); keep(); R(f"kill {Z}]")
def esc(k): return sc(k, "le.sw")
def t_swords():
    print("[swords: the notes]"); plain(); keep()
    for n, s in ((int(k), v) for k, v in SW.items()):
        q = s["note"]; st = q["stand"]; tpp("Cam", st[0] + 0.5, st[1], st[2] + 0.5); there(st[0], st[2]); R("scoreboard players set Cam le.swin 0"); a = wait(lambda: count(f"@e[type=minecraft:interaction,tag=le.sn{n}]") == 1, 14, 0.4); time.sleep(1.2); look("Cam", q["x"], q["y"] + 0.1, q["z"]); tc.act("Cam", "!use"); time.sleep(0.8); c = [count(f"@e[type=minecraft:{t},tag=le.sn{n}]") for t in ("interaction", "item_display", "block_display")]; chk(f"the note {n}: one of each {c}, the click opens the window {sc('Cam', 'le.swin')}", a and c == [1, 1, 1] and sc("Cam", "le.swin") == n, pos("Cam")); tc.act("Cam", "!sneak_off"); z = "le.zadv" in R("tag Cam list"); chk(f"the zone of the sword {n}: adventure", z)
    old = subprocess.run(["git", "diff", "--stat", "5359e051", "--"] + [f"datapack/data/last_ember/function/swords/gen/{a}_{n}.mcfunction" for a in ("note", "ents") for n in range(1, 9)], cwd=ROOT, capture_output=True, text=True).stdout; chk("the entities of the swords 1..8 are the same as before the task", not old.strip(), old)
def t_echo():
    print("[echo]"); [plain(p) for p in BOTH]; [keep(p) for p in BOTH]; R("function last_ember:swords/gen/stop_all"); tpp("Cam2", 0.5, 103, 10.5)
    for n, s in ((int(k), v) for k, v in SW.items()):
        for p in BOTH: R(f"tag {p} remove le.echo{n}")
        e = s["echo"]; tpp("Cam", e["x"] + 2.5, e["y"] + 1, e["z"] + 0.5); there(e["x"], e["z"]); tpp("Cam2", e["x"] + 9.5, e["y"] + 3, e["z"] + 0.5); seen = []; both = False; t = time.time()
        while time.time() - t < 24:
            v = esc(f"#line{n}"); v and v not in seen and seen.append(v); both |= has(f"@a[name=Cam2,tag=le.el{n}]") and has(f"@a[name=Cam,tag=le.el{n}]")
            if len(seen) == 4 and not esc(f"#e{n}"): break
            time.sleep(0.2)
        chk(f"the echo {n}: the lines {seen}, both hear it {both}, it ends", seen == [1, 2, 3, 4] and both and esc(f"#e{n}") == 0)
def t_fade():
    print("[fade]"); plain(); keep(); go("Cam", *OPEN); wait(lambda: count("@e[type=minecraft:armor_stand,tag=le.sil_f]") == 56, 20, 0.5); time.sleep(3); R("time set midnight"); R("function last_ember:silence/fade")
    def yaws(): return [float(v) % 360 for v in re.findall(r"\[(-?[\d.E-]+)f", R("execute as @e[type=minecraft:armor_stand,tag=le.sil_f] run data get entity @s Rotation"))]
    south = lambda: sum(min(v, 360 - v) <= 8.1 for v in yaws()); wait(lambda: south() >= 44, 8, 0.5); chk(f"the figures look south: {south()} (the ring but the ones that did before stays)", 44 <= south() <= 46); wait(lambda: count("@e[type=minecraft:item_display,tag=le.sil_l]") == 5, 45, 0.5); chk("five lights", count("@e[type=minecraft:item_display,tag=le.sil_l]") == 5); k = next(q for q in range(1, 6) if L(q)); b = L(k); go("Cam", b[0] + 6, b[2]); time.sleep(1.5); a = L(k); game(5); c = L(k); chk("one with a player 6 away stands still and burns", a and c and dist(a, c) < 0.01, (a, c))
    R("function last_ember:silence/unfade"); go("Cam", *OPEN); time.sleep(5); y = yaws(); chk("back: north, three lights", sum(abs(v - 180) <= 8.1 for v in y) >= 44 and count("@e[type=minecraft:item_display,tag=le.sil_l]") <= 3); R("time set noon")
def t_biome():
    print("[biome]"); plain(); keep()
    for k, h in H.items(): x, z = mid(k); near_hole(k); chk(f"polynya {k}: its biome", all("passed" in R(f"execute if biome {a} {y} {b} last_ember:polynya") for a in (h["box"][0], h["box"][2]) for b in (h["box"][1], h["box"][3]) for y in (58, 62, 65)) and "passed" in R(f"execute if biome {h['box'][0] - 14} 63 {h['box'][1]} #last_ember:cold"))
    k = 4; close_ice(3); near_hole(k); open_ice(k); h = H[k]["box"]; R("weather rain"); rate(250); game(1200); rate(20); R("weather clear"); w = sum(block(a, 62, b, "minecraft:water") for a in range(h[0], h[2] + 1) for b in range(h[1], h[3] + 1)); n = (h[2] - h[0] + 1) * (h[3] - h[1] + 1); chk(f"20 minutes of snowfall: {w} of {n} cells are open water", w == n); close_ice(k); near_hole(k); rate(250); game(600); rate(20); chk("ten minutes at noon: its ice does not melt", all(block(a, 62, b, "minecraft:ice") for a in range(h[0], h[2] + 1) for b in range(h[1], h[3] + 1)))
def t_restart():
    print("[restart] in the middle of a crack, a walker on its way, the lights burning"); import test_valley as tv; [plain(p) for p in BOTH]; [keep(p) for p in BOTH]; R("time set midnight"); x, g, z = M["field"]["walkers"][0]; go("Cam", x + 0.5, z + 18.5); time.sleep(4); face("Cam", wp(1), 180); game(8); a = wp(1); near_hole(4, "Cam2"); mx, mz = mid(4); close_ice(4); tpp("Cam2", mx, 63, mz); wait(lambda: state(4) == 1, 3, 0.02); R("save-all flush"); s0 = state(4)
    tv.restart(); [R(f"gamemode survival {p}") for p in BOTH]; [keep(p) for p in BOTH]; begin_ = [R(c) for c in ("gamerule spawn_mobs false", "gamerule advance_time false", "time set midnight")]; time.sleep(2); near_hole(4, "Cam2"); wait(lambda: state(4) in (0, 2), 6, 0.2); h = H[4]["box"]; b = {q: sum(block(i, 62, j, f"minecraft:{q}") for i in range(h[0], h[2] + 1) for j in range(h[1], h[3] + 1)) for q in ("ice", "water", "frosted_ice")}; chk(f"the polynya 4 was {s0}, is {state(4)}: {b}", b["frosted_ice"] == 0 and (b["ice"] == 0 or b["water"] == 0))
    go("Cam", x + 0.5, z + 18.5); time.sleep(8); chk("56 figures, 4 walkers, one each", count("@e[type=minecraft:armor_stand,tag=le.sil_f]") == 56 and all(count(f"@e[type=minecraft:armor_stand,tag=le.sil_w{k}]") == 1 and count(f"@e[type=minecraft:item_display,tag=le.sil_v{k}]") == 1 for k in range(1, 5)), [count(f"@e[type=minecraft:armor_stand,tag=le.sil_w{k}]") for k in range(1, 5)]); wait(lambda: sum(sc(f"#l{k}") for k in (1, 2, 3)) == 3, 40, 0.5); chk("three lights, no doubles", [count(f"@e[type=minecraft:item_display,tag=le.sil_l{k}]") for k in range(1, 6)] == [1, 1, 1, 0, 0]); c = M["camps"]["1"]["o"]; go("Cam", c[0] + 6, c[2] + 10); time.sleep(8); chk("the camp 1: one note", count("@e[type=minecraft:interaction,tag=le.siln1]") == 1); near_hole(4); close_ice(4); R("time set noon")
def profile():
    """ms a tick: the loops of Р3 whole, the whole datapack. The profiler names a loop and not what it calls (cold/second, silence/gen/second stand under region/r3_second without their names),
    so the share is taken with the region's own part in it: more than the task costs, never less"""
    import glob, zipfile
    dirs = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(dirs)); R("perf start"); wait(lambda: set(glob.glob(dirs)) - old, 40, 1); time.sleep(2); t = zipfile.ZipFile(max(set(glob.glob(dirs)) - old, key=os.path.getmtime)).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]
    ms = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1))
    def cut(pat):
        s, deep = 0.0, 99
        for line in t.splitlines():
            m = re.match(r"\[(\d+)\](.*)\(\d+/\d+\) - [\d.]+%/([\d.]+)%", line)
            if not m: continue
            d = int(m.group(1))
            if d <= deep: deep = 99
            if deep == 99 and re.search(pat, m.group(2)): s += float(m.group(3)); deep = d
        return s / 100 * ms
    return round(cut(r"last_ember:(cold|silence|snow)/|region/r3_"), 4), round(cut(r"commandFunctions|scheduledFunctions"), 3)
def t_perf():
    print("[perf]"); import statistics as st; c = [q for q in json.load(open(os.path.join(ROOT, "server/build/r3/r3.json")))["trails"] if q["id"] == "27_28"][0]["cells"]; [R(f"gamerule spawn_mobs {v}") for v in ("true",)]; w = M["field"]["walkers"][0]
    for n, pts, tm, most in (("the Refuge", [(0.5, 10.5), (3.5, 10.5)], "noon", 0.01), ("Р1, the bonfire 2", [(118.5, 446.5), (121.5, 446.5)], "noon", 0.01), ("Р2, the valley", [(-915.5, -30.5), (-912.5, -30.5)], "noon", 0.01), ("Р3, the trail 27 -> 28", [(c[60][0] + .5, c[60][1] + .5), (c[64][0] + .5, c[64][1] + .5)], "noon", 0.10), ("the Field at night", [(w[0] + 0.5, w[2] + 16.5), (w[0] + 8.5, w[2] + 18.5)], "midnight", 0.20)):
        R(f"time set {tm}"); [plain(p) for p in BOTH]; [keep(p) for p in BOTH]; [go(p, x, z, 20) for p, (x, z) in zip(BOTH, pts)]; time.sleep(60 if "Field" in n or "trail" in n else 12); v = [profile() for _ in range(5)]; a = st.median(q[0] for q in v); chk(f"{n}: the task {a:.3f} ms a tick (<= {most}), the whole datapack {st.median(q[1] for q in v):.2f}; {[q[0] for q in v]}", a <= most and all(p in R("list") for p in BOTH))
    go("Cam", *OPEN); time.sleep(4); print("    the Field:", count("@e[type=#last_ember:silence_ents,tag=le.sil]"), "stands and displays of the task loaded"); R("time set noon")
ALL = "build crest cold gear roof water snow fire campfire warm stew stages death leave lonely powder powder_boots poly edge dash sneak refreeze climb voids chain field walkers lights camps notes frost hat burn hit swords echo fade biome restart perf".split()
if __name__ == "__main__":
    t0 = time.time(); fails = []
    for s in sys.argv[1:] or ALL:
        b0 = bad; begin()
        try: globals()["t_" + s]()
        except Exception as e: chk(f"{s}: the section ran to its end", False, repr(e)); import traceback; traceback.print_exc()
        if bad > b0: fails.append(s)
    begin(); R("scoreboard players set #elitechance le.el 100"); R("gamerule spawn_mobs true"); [R(f"effect clear {p}") for p in BOTH]; print(f"{ok} ok, {bad} failed in {(time.time() - t0) / 60:.1f} min" + (f": {' '.join(fails)}" if fails else "")); sys.exit(1 if bad else 0)
