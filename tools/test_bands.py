#!/usr/bin/env python3
"""T-036 checks on the R1 world (world_cache.py redo bands): the roving band of One-Hand, its camps, the traces, the prisoner, the scrap of
the map, the Mill of One-Hand (the ravine, the cellar, the secret room, the hatch, One-Hand). Clients Cam and Cam2 in the game (real input
through the dev agent: clicks `!use`, sneaking `!sneak_on`). Difficulty easy unless said. The scores: le.bd (tools/build/bands_dp.py),
One-Hand: le.tr #m.* (tools/build/treasury_dp.py run_mill).
  build    tools/build/bands_check.py (templates, signs, containers, the C4 sign, the vault and its lock, water, snow); camp 1's chest gets
           the loot of R1 when it is first live
  camps    the start: the band in camp 1 (5 members on the points, resting: NoAI, names hidden, the sleepers sitting on seats), camps 2 and 3 gone
  patrols  the gamerules spawn_patrols / raids false; two nights of `tick sprint`: no vanilla patrol (pillagers without le.band)
  wake     the sentry sees Cam in front within 16 (not behind him, not behind a wall); anybody within 6 wakes them; a hit wakes all
  sneak    sneaking: the sentry only within 10, the others only within 4
  leash    a member 45 off the camp's centre is put back
  return   everybody farther than 48: the living back on the points, full health, resting
  rout     the five killed: routed; the camp gone when nobody is near; 24000 ticks later (tick sprint) the band stands up full in camp 2
  move     not routed, 72000 ticks (the time of the step moved forward): the band moves to the next camp, the killed refilled; not while
           a player is within 64 of the old or the new camp
  cycle    1 -> 2 -> 3 -> 1
  end      One-Hand dead: the next rout is the last, all three camps gone for good
  prisoner a raider within 16: «wait»; none: freed (once, the first clicker gets the reward, the window names the next camp),
           «Коробейник Ян», the other «thanks»; nobody within 32 -> gone
  map      the scrap: one per player, the sheet stays
  mill     the falls run after the start; the slot behind the wheel is dry and open
  cellar   Cam comes into the cellar: One-Hand and the bodyguards wake (120 + 40 x n), his name shown; the leash
  secret   a click on the bin: it is pushed aside for good (the template), the opening clear
  hatch    from the mill's floor the hatch does not open; from inside it does; once out of it - open for good
  boss     two players: 120 + 80 true; his death: «Мельница затихла.», the lock off, the XP, a trophy to each
  half     at half his health once «Ко мне!» and two archers
  lock     while he lives the chest does not open (a real click); after his death it does
  peace    peaceful: no raiders, not a rout; One-Hand counts as dead, the chest open
  water    after 5 minutes of the running server: bands_check water
  restart  a restart during the band's fight and during One-Hand's: all asleep on their points, no doubles
  zones    the cellar and the secret room are adventure, the camps are not
  blows    T-055: one blow of a bandit, a bodyguard, One-Hand on normal: 10, 10, 15 to a bare player
  perf     the band awake with two players near; the fight in the cellar (the profiler)
Usage: python3 tools/test_bands.py [build camps patrols wake sneak leash return rout move cycle end prisoner map mill cellar secret hatch boss half lock peace water restart zones perf blows]"""
import importlib.util, json, math, os, re, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon"); tc = load("test_class")
R = rc.run
ok = bad = 0
OUT = os.path.join(ROOT, "server/build/r1")
M = json.load(open(os.path.join(OUT, "bands.json")))
S = M["sites"]; MP = M["mill"]; GEN = M["gen"]
CEN = {int(k): v for k, v in GEN["centres"].items()}
BAND = "@e[tag=le.bnd_r1]"; BANDX = "@e[tag=le.bnd_r1,"
ONE = "@e[type=minecraft:vindicator,tag=le.tr_mill,limit=1]"
FAR = (0.5, 120, 0.5)          # the Refuge: far from everything of the band

def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def passed(cmd): return "passed" in R(cmd)
def wait(cond, t=10.0, step=0.3):
    t0 = time.time()
    while time.time() - t0 < t:
        if cond(): return True
        time.sleep(step)
    return cond()
def count(sel):
    m = re.search(r"Count: (\d+)", R(f"execute if entity {sel}")); return int(m.group(1)) if m else 0
def blk(x, y, z, b): return passed(f"execute if block {x} {y} {z} {b}")
def sc(k, o="le.bd"): v = tc.score(k, o); return 0 if v is None else v
def nbt(sel, path): return R(f"data get entity {sel} {path}")
def hp(sel): return tc.hp(sel)
def tpp(p, x, y, z, yaw=0, pitch=0): R(f"tp {p} {x} {y} {z} {yaw} {pitch}")
def look_at(p, x, y, z): R(f"execute as {p} at @s anchored eyes run tp @s ~ ~ ~ facing {x} {y} {z}")
def has(p, tag): return passed(f"execute if entity @a[name={p},tag={tag}]")
def away(p): tpp(p, *FAR)
def gt(): m = re.search(r"is (\d+)", R("time query gametime")); return int(m.group(1)) if m else 0
def items(p, it, extra=""):
    m = re.search(r"Found (\d+)", R(f"clear {p} {it}{extra} 0")); return int(m.group(1)) if m else 0
def trophies(p): return items(p, "minecraft:nautilus_shell", '[minecraft:custom_data~{le_trophy:"r1"}]')
def pts(k): return S["camp_%d" % k]["points"]
def cen(k): return CEN[k]
def fl(k, on=True):
    """forceload camp k (its rect + 2 chunks): the templates and the band need it loaded"""
    r = S["camp_%d" % k]["rect"]
    R("forceload %s %d %d %d %d" % ("add" if on else "remove", r[0] - 16, r[1] - 16, r[2] + 16, r[3] + 16))
def flm(on=True):
    c = MP["cellar"]; R("forceload %s %d %d %d %d" % ("add" if on else "remove", -270, -320, c[2] + 4, c[3] + 4))

class tm:
    @staticmethod
    def relaunch(name):
        if name == "Cam": subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py > server/client.out 2>&1", shell=True)
        else: subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py --name Cam2 --dir server/client2 --mem 1500M --size 640x360 > server/client2.out 2>&1", shell=True)
    @staticmethod
    def join(name):
        for _ in range(60):
            time.sleep(3)
            try:
                l = R("list")
                if (name == "Cam2" and "Cam2" in l) or (name == "Cam" and re.search(r"\bCam(?!2)\b", l)): return True
            except Exception: pass
        return False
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
        for name in ("Cam", "Cam2"): tm.relaunch(name); tm.join(name); time.sleep(6)
        time.sleep(20)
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

def stage(diff="easy", prot=True, mode="survival"):
    for p in ("Cam", "Cam2"):
        if not passed(f"execute if entity @a[name={p},tag=le.cinit]"): tc.setc(1, 1, 0, p)
        R(f"gamemode {mode} {p}"); R(f"effect clear {p}"); R(f"clear {p}")
        if prot: R(f"effect give {p} minecraft:resistance infinite 4 true"); R(f"effect give {p} minecraft:regeneration infinite 4 true")
        R(f"effect give {p} minecraft:saturation infinite 1 true"); R(f"effect give {p} minecraft:night_vision infinite 0 true")
        R(f"execute as {p} run function last_ember:sleep/set_awake {{ticks:0}}")
        tc.act(p, "!sneak_off"); tc.act(p, "!fwd_off"); tc.act(p, "!attack_off"); tc.act(p, "!use_off")
    R("weather clear 100000"); R("gamerule advance_time false"); R(f"difficulty {diff}"); R("time set 6000")
    R("kill @e[type=minecraft:experience_orb]"); R("kill @e[type=minecraft:item]")

def band_reset(k=1):
    """the band rests full in camp k (camp 1 by reset; another: the camp set and the step forced), the templates as they should be"""
    away("Cam"); away("Cam2"); time.sleep(0.5)
    R("function last_ember:bands/reset")
    if k != 1:
        R(f"scoreboard players set #camp le.bd {k}"); R("function last_ember:bands/save")
    fl(k); time.sleep(4.5)
    return wait(lambda: count(BAND) == 5, 8)

def mill_reset():
    flm(); time.sleep(1)
    R("function last_ember:treasury/gen/mill/reset"); R("function last_ember:bands/reset"); time.sleep(2.5)

def click(p, x, y, z, stand):
    """a real click: p stands at `stand`, looks at (x, y, z), right-clicks"""
    tpp(p, *stand); time.sleep(1.5); look_at(p, x, y, z); time.sleep(0.5); tc.act(p, "!use"); time.sleep(1.2); tc.act(p, "!sneak_off")

def in_front(k, d, back=False):
    """a point d blocks in front of camp k's sentry (on his facing; back: behind him), at his height"""
    s = pts(k)[0]; a = math.radians(s["yaw"]); sgn = -1 if back else 1
    return (s["x"] - math.sin(a) * d * sgn, s["y"], s["z"] + math.cos(a) * d * sgn)

def seated():
    """the sleepers riding their seats"""
    R("tag @e[tag=le.tq] remove le.tq"); R("execute as @e[tag=le.bnd_r1,tag=le.bd_sleep] on vehicle run tag @s add le.tq")
    return count("@e[type=minecraft:armor_stand,tag=le.bdseat,tag=le.tq]")
def resting(): return count(BANDX + "tag=le.bdr,nbt={NoAI:1b}]")

# ---------------------------------------------------------------- groups
def t_build():
    print("[build]"); stage(); away("Cam2"); band_reset(1); x, y, z = cen(1); tpp("Cam", x + 70, y + 20, z, 90, 0)
    fresh = sc("#moves") == 0 and sc("#routs") == 0          # the loot flags of camps 2 / 3 mean something only in a fresh world
    fl(2); fl(3); flm(); R('function last_ember:vault/refill {id:"r1_mill"}')     # the camps' states follow (nobody near); the vault as new
    time.sleep(2); R("function last_ember:treasury/gen/mill/reset")      # T-040: the walk bots go on peaceful: One-Hand counts as beaten there, his vault unlocked
    time.sleep(4); R("save-all flush"); time.sleep(3)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/bands_check.py")], capture_output=True, text=True)
    print("\n".join("     " + l for l in r.stdout.strip().splitlines()))
    chk("bands_check (templates, signs, containers, the C4 sign, the vault, water, snow)", r.returncode == 0, r.stdout[-400:] + r.stderr[-300:])
    c = S["camp_1"]["containers"][0][1]
    chk("camp 1's chest: the loot of R1 set at its first live", "chests/r1/common" in R("data get block %d %d %d LootTable" % tuple(c)) or "Items" in R("data get block %d %d %d" % tuple(c)))
    if fresh: chk("the loot of camp 2 / 3 not set yet (never live)", sc("#lt2") == 0 and sc("#lt3") == 0)
    fl(1, False); fl(2, False); fl(3, False); flm(False); away("Cam")

def t_camps():
    print("[camps]"); stage(); away("Cam2")
    chk("band_reset: 5 members in camp 1", band_reset(1))
    chk("storage: camp 1, alive 5, not routed, camps shown 1/0/0", sc("#camp") == 1 and sc("#alive") == 5 and sc("#routed") == 0 and
        sc("#cs1") in (1, -1) and sc("#cs2") in (0, -1) and sc("#cs3") in (0, -1))
    chk("all resting (NoAI, tag le.bdr)", resting() == 5)
    chk("names hidden (CustomNameVisible 0b): Стрелок x3, Головорез x2", count(BANDX + "type=minecraft:pillager]") == 3 and count(BANDX + "type=minecraft:vindicator]") == 2
        and "1b" not in R("execute as %s run data get entity @s CustomNameVisible" % (BANDX + "limit=1]")))
    nsl = sum(1 for p in pts(1) if p["kind"] == "sleep")
    chk("the sleepers sit on their seats (%d; 26.3 drops sleeping_pos without a bed)" % nsl, count(BANDX + "tag=le.bd_sleep]") == nsl and
        seated() == nsl)
    for n, p in enumerate(pts(1), 1):
        chk("member %d on its point %s (%.1f %d %.1f)" % (n, p["kind"], p["x"], p["y"], p["z"]),
            passed("execute if entity @e[tag=le.bnd_%d,x=%s,y=%s,z=%s,distance=..0.6]" % (n, p["x"], p["y"], p["z"])))
    chk("no elite, no metal gear: le.noelite, the drops 0", count(BANDX + "tag=le.noelite,tag=le.keep]") == 5 and count(BANDX + "tag=le.elite]") == 0)
    for k in (1, 2, 3):
        fl(k); time.sleep(3)
        f = S["camp_%d" % k]["fire"]
        lit = blk(*f, "minecraft:campfire[lit=true]")
        chk("camp %d: the campfire %s" % (k, "lit (live)" if k == 1 else "out (gone)"), lit == (k == 1))
        fl(k, False)
    fl(1)

def t_patrols():
    print("[patrols]"); stage(); away("Cam2")
    chk("gamerules spawn_patrols false, raids false", "false" in R("gamerule spawn_patrols") and "false" in R("gamerule raids"))
    x, y, z = cen(2); tpp("Cam", x + 60, y + 30, z); tpp("Cam2", x - 300, y + 30, z + 200)
    R("gamerule advance_time true"); R("time set 13000")
    R("tick sprint 48000"); time.sleep(3)
    wait(lambda: "sprint" not in R("tick query") or "Sprinting" not in R("tick query"), 240, 2)
    time.sleep(2)
    n = count("@e[type=minecraft:pillager,tag=!le.band,tag=!le.tr_march]") + count("@e[type=minecraft:vindicator,tag=!le.band,tag=!le.tr_mstuff]")
    chk("two game days of sprint: %d vanilla patrol mobs" % n, n == 0)
    R("gamerule advance_time false"); R("time set 6000"); away("Cam"); away("Cam2")

def t_wake():
    print("[wake]"); stage(); away("Cam2")
    band_reset(1); fl(1)
    s = pts(1)[0]
    # behind the sentry 10: nothing
    bx, by, bz = in_front(1, 10, back=True); tpp("Cam", bx, by, bz); time.sleep(2.5)
    chk("behind the sentry 10 (others > 6): the band rests", sc("#st") == 0 and resting() == 5)
    # in front of him 14, the line free? (camp 1: he stands on the wall's top, looking out over the trail)
    fx, fy, fz = in_front(1, 14); tpp("Cam", fx, fy, fz); look_at("Cam", s["x"], s["y"] + 1.6, s["z"])
    woke = wait(lambda: sc("#st") == 1, 3, 0.2)
    chk("in front of the sentry 14: the whole band wakes (NoAI off, the sleepers up)", woke and count(BANDX + "tag=le.bda]") == 5 and count(BANDX + "nbt={NoAI:1b}]") == 0)
    chk("the sleepers off their seats, the seats gone", seated() == 0 and wait(lambda: count("@e[type=minecraft:armor_stand,tag=le.bdseat]") == 0, 3, 0.3))
    away("Cam"); band_reset(1)
    # within 6 of a sleeper (not of the sentry): wakes
    p = pts(1)[2]; tpp("Cam", p["x"] + 5, p["y"], p["z"]); time.sleep(0.2)
    chk("5 from a sleeper: wakes", wait(lambda: sc("#st") == 1, 3, 0.2))
    away("Cam"); band_reset(1)
    bx, by, bz = in_front(1, 10, back=True); tpp("Cam", bx, by, bz); time.sleep(2)
    w0 = sc("#wakes")
    R("damage @e[tag=le.bnd_3,limit=1] 1 minecraft:player_attack by Cam")
    chk("a hit on one wakes all", wait(lambda: sc("#st") == 1 and sc("#wakes") == w0 + 1, 3, 0.2) and count(BANDX + "tag=le.bda]") == 5)
    away("Cam"); band_reset(1)
    # behind a wall: camp 1 - the leader's corner behind the ruin's back wall, 12 from the sentry, out of his sight
    fx, fy, fz = in_front(1, 12, back=True); tpp("Cam", fx, fy - 3, fz); time.sleep(2)
    chk("behind the wall 12 (out of his sight): rests", sc("#st") == 0)
    away("Cam"); fl(1, False)

def t_sneak():
    print("[sneak]"); stage(); away("Cam2"); band_reset(1); fl(1)
    s = pts(1)[0]
    tc.act("Cam", "!sneak_on"); time.sleep(0.5); fx, fy, fz = in_front(1, 14); tpp("Cam", fx, fy, fz)
    look_at("Cam", s["x"], s["y"] + 1.6, s["z"]); time.sleep(2.5)
    chk("sneaking 14 in front of the sentry: not seen", sc("#st") == 0)
    fx, fy, fz = in_front(1, 8); tpp("Cam", fx, fy, fz); time.sleep(0.2)
    chk("sneaking 8 in front: seen", wait(lambda: sc("#st") == 1, 3, 0.2))
    tc.act("Cam", "!sneak_off"); away("Cam"); band_reset(1)
    # member 4 (a sleeper), from behind the sentry's back (160 degrees round the sleeper: out of his sight, the others > 4)
    p = pts(1)[3]; ca, sa = math.cos(math.radians(160)), math.sin(math.radians(160))
    tc.act("Cam", "!sneak_on"); time.sleep(0.5)
    tpp("Cam", p["x"] + 5 * ca, p["y"], p["z"] + 5 * sa); time.sleep(2.5)
    chk("sneaking 5 from a sleeper: passes", sc("#st") == 0)
    tpp("Cam", p["x"] + 3.5 * ca, p["y"], p["z"] + 3.5 * sa); time.sleep(0.2)
    chk("sneaking 3.5: wakes", wait(lambda: sc("#st") == 1, 3, 0.2))
    tc.act("Cam", "!sneak_off"); away("Cam"); fl(1, False)

def t_leash():
    print("[leash]"); stage(); away("Cam2"); band_reset(1); fl(1)
    x, y, z = cen(1); tpp("Cam", x + 20, y + 3, z); R("function last_ember:bands/wake_all"); time.sleep(0.5)
    R(f"tp @e[tag=le.bnd_2,limit=1] {x + 45} {y + 5} {z}")
    chk("a member 45 off the centre is put back within 40", wait(lambda: passed(f"execute if entity @e[tag=le.bnd_2,x={x},y={y},z={z},distance=..40]"), 2, 0.2))
    away("Cam"); fl(1, False)

def t_return():
    print("[return]"); stage(); away("Cam2"); band_reset(1); fl(1)
    x, y, z = cen(1); tpp("Cam", x + 20, y + 3, z); R("function last_ember:bands/wake_all"); time.sleep(1)
    R("damage @e[tag=le.bnd_2,limit=1] 4 minecraft:player_attack by Cam"); time.sleep(0.5)
    tpp("Cam", x + 60, y + 10, z); time.sleep(0.2)
    chk("everybody farther than 48: the band rests again on its points", wait(lambda: sc("#st") == 0 and resting() == 5, 4, 0.3))
    chk("full health (member 2: %s)" % hp("@e[tag=le.bnd_2,limit=1]"), (hp("@e[tag=le.bnd_2,limit=1]") or 0) >= 24)
    for n, p in enumerate(pts(1), 1):
        chk("member %d back on its point" % n, passed("execute if entity @e[tag=le.bnd_%d,x=%s,y=%s,z=%s,distance=..0.6]" % (n, p["x"], p["y"], p["z"])))
    away("Cam"); fl(1, False)

def kill_band(by="Cam"):
    x, y, z = cen(sc("#camp")); tpp(by, x + 20, y + 3, z); R("function last_ember:bands/wake_all"); time.sleep(0.5)
    for n in range(1, 6): R(f"damage @e[tag=le.bnd_{n},limit=1] 100 minecraft:player_attack by {by}")
    return wait(lambda: sc("#routed") == 1, 5, 0.3)

def t_rout():
    print("[rout]"); stage(); away("Cam2"); band_reset(1); fl(1); fl(2)
    r0 = sc("#routs")
    chk("all five killed by Cam: routed", kill_band())
    chk("the rout counted once, the step in 24000 (t - gt = %d)" % (sc("#t") - gt()), sc("#routs") == r0 + 1 and 23900 <= sc("#t") - gt() <= 24000)
    x, y, z = cen(1); tpp("Cam", x + 30, y + 10, z); time.sleep(3)
    chk("Cam within 48: camp 1 still shows the camp (live)", sc("#cs1") == 1)
    away("Cam"); time.sleep(2.5)
    f = S["camp_1"]["fire"]
    chk("nobody near: camp 1 gone (the fire out)", sc("#cs1") == 0 and blk(*f, "minecraft:campfire[lit=false]"))
    R("tick sprint 24000"); wait(lambda: sc("#routed") == 0, 400, 2)
    chk("24000 ticks later: the band in camp 2", sc("#camp") == 2 and sc("#routed") == 0)
    chk("full (5) on the points of camp 2, camp 2 live", wait(lambda: count(BAND) == 5 and sc("#cs2") == 1, 8, 0.5) and resting() == 5)
    fl(1, False); fl(2, False)

def t_move():
    print("[move]"); stage(); away("Cam2"); band_reset(1); fl(1); fl(2)
    x, y, z = cen(1); tpp("Cam", x + 20, y + 3, z); R("function last_ember:bands/wake_all"); time.sleep(0.5)
    R("damage @e[tag=le.bnd_4,limit=1] 100 minecraft:player_attack by Cam"); time.sleep(3)
    chk("one killed: alive 4", sc("#alive") == 4)
    tpp("Cam", x + 60, y + 5, z); time.sleep(2)
    R("scoreboard players operation #t le.bd = #gt le.bd"); time.sleep(2.5)
    chk("the time came, Cam within 64 of camp 1: no move", sc("#camp") == 1)
    away("Cam"); time.sleep(2.5)
    chk("nobody near: the band moved to camp 2", sc("#camp") == 2 and sc("#alive") == 5)
    chk("5 (the killed refilled) in camp 2; camp 1 gone, camp 2 live", wait(lambda: count(BAND) == 5 and sc("#cs1") == 0 and sc("#cs2") == 1, 8, 0.5))
    chk("the next move in 72000 (%d)" % (sc("#t") - gt()), 71800 <= sc("#t") - gt() <= 72000)
    x2, y2, z2 = cen(2); x3, y3, z3 = cen(3)
    fl(3); tpp("Cam", x3 + 40, y3 + 5, z3); R("scoreboard players operation #t le.bd = #gt le.bd"); time.sleep(2.5)
    chk("Cam within 64 of the new camp (3): no move", sc("#camp") == 2)
    away("Cam"); time.sleep(2.5); chk("then: camp 3", sc("#camp") == 3)
    for k in (1, 2, 3): fl(k, False)

def t_cycle():
    print("[cycle]"); stage(); away("Cam2"); band_reset(1)
    for k in (1, 2, 3): fl(k)
    seq = [sc("#camp")]
    for _ in range(3):
        R("scoreboard players operation #t le.bd = #gt le.bd"); time.sleep(2.5); seq.append(sc("#camp"))
    chk("1 -> 2 -> 3 -> 1: %s" % seq, seq == [1, 2, 3, 1])
    time.sleep(3)
    chk("the camps follow: 1 live, 2 and 3 gone", (sc("#cs1"), sc("#cs2"), sc("#cs3")) == (1, 0, 0))
    for k in (1, 2, 3): fl(k, False)

def t_end():
    print("[end]"); stage(); away("Cam2"); band_reset(1); fl(1); fl(2)
    m0 = sc("#m.st", "le.tr"); R("scoreboard players set #m.st le.tr 2")
    chk("One-Hand dead, the band routed: the end (done)", kill_band() and sc("#done") == 1)
    away("Cam"); time.sleep(3)
    R("scoreboard players operation #t le.bd = #gt le.bd"); time.sleep(3)
    chk("it never stands up again: no member, camps all gone", count(BAND) == 0 and sc("#routed") == 1 and sc("#cs1") == 0 and sc("#cs2") == 0)
    R(f"scoreboard players set #m.st le.tr {m0}")
    fl(1, False); fl(2, False)

def t_prisoner():
    print("[prisoner]"); stage(); away("Cam2"); band_reset(1); fl(1)
    px, py, pz = GEN["prisoner"]
    stand = (px - 1.8, py, pz)
    chk("the prisoner by the post: «Пленник», NoAI, invulnerable", count("@e[type=minecraft:villager,tag=le.bprisoner]") == 1 and "Пленник" in nbt("@e[type=minecraft:villager,tag=le.bprisoner,limit=1]", "CustomName"))
    R("scoreboard players set Cam le.bwin 0"); R("scoreboard players set #st le.bd 1")      # awake: Cam's coming does not matter
    click("Cam", px, py + 1.2, pz, stand)
    chk("a raider within 16: «wait» (le.bwin 1)", sc("Cam", "le.bwin") == 1 and sc("#pr") == 0)
    # the band gone from camp 1 (moved on: the time forced, nobody near), then the click
    away("Cam"); R("scoreboard players operation #t le.bd = #gt le.bd"); time.sleep(3); fl(2)
    chk("the band moved to camp 2", sc("#camp") == 2 and count(BANDX + "x=%s,y=%s,z=%s,distance=..30]" % (px, py, pz)) == 0)
    b0 = items("Cam", "minecraft:bread"); a0 = items("Cam", "minecraft:arrow")
    click("Cam", px, py + 1.2, pz, stand)
    nx = sc("#camp") % 3 + 1
    chk("freed: the window names the next camp (%d: le.bwin %d)" % (nx, sc("Cam", "le.bwin")), sc("Cam", "le.bwin") == 10 + nx and sc("#pr") == 1)
    chk("the reward: 4..6 bread, 8..16 arrows (+50%% a book)", 4 <= items("Cam", "minecraft:bread") - b0 <= 6 and 8 <= items("Cam", "minecraft:arrow") - a0 <= 16)
    chk("«Коробейник Ян»", "Коробейник Ян" in nbt("@e[type=minecraft:villager,tag=le.bprisoner,limit=1]", "CustomName"))
    R("scoreboard players set Cam2 le.bwin 0"); b2 = items("Cam2", "minecraft:bread")
    tpp("Cam", px - 6, py + 8, pz)                      # out of the way, still within 32 (the post stands east of him)
    click("Cam2", px, py + 1.2, pz, stand)
    chk("Cam2: «thanks», no reward", sc("Cam2", "le.bwin") == 2 and items("Cam2", "minecraft:bread") == b2)
    away("Cam"); tpp("Cam2", px + 40, py + 10, pz); time.sleep(2.5)
    chk("nobody within 32: he is gone (no drops), the post stays", sc("#pr") == 2 and count("@e[tag=le.bpent]") == 0 and count("@e[type=minecraft:item,x=%s,y=%s,z=%s,distance=..5]" % (px, py, pz)) == 0)
    away("Cam2"); fl(1, False); fl(2, False)

def t_map():
    print("[map]"); stage(); away("Cam2"); band_reset(1); fl(1)
    R("scoreboard players set #st le.bd 1")
    mx, my, mz = GEN["map"]; stand = (mx - 1.6, my - 1, mz + 0.2)
    def got(p): return items(p, "minecraft:paper", '[minecraft:custom_data~{le_citem:"mill_map"}]')
    click("Cam", mx, my + 0.1, mz, stand)
    chk("Cam: the scrap of the map (1)", got("Cam") == 1 and has("Cam", "le.bmap"))
    click("Cam", mx, my + 0.1, mz, stand)
    chk("Cam again: still 1", got("Cam") == 1)
    chk("the sheet stays on the table", count("@e[type=minecraft:item_display,tag=le.bmapd]") == 1)
    click("Cam2", mx, my + 0.1, mz, (mx + 1.6, my - 1, mz + 0.2))
    chk("Cam2: his own (1)", got("Cam2") == 1)
    lore = R('data get entity Cam Inventory[{id:"minecraft:paper"}].components."minecraft:lore"')
    chk("the description: «Овраг. Ручей. Колесо.» / «Под колесом — крест.»", "Овраг. Ручей. Колесо." in lore and "Под колесом — крест." in lore)
    away("Cam"); away("Cam2"); fl(1, False)

def t_mill():
    print("[mill]"); stage(); away("Cam2"); flm(); f = MP["mill_floor"]; tpp("Cam", f[0], f[1], f[2]); time.sleep(4)     # the falls run while a player is near
    ok_f = sum(1 for s_, f in MP["falls"] if blk(*f, "minecraft:water"))
    chk("the falls run: water in %d of %d fall cells" % (ok_f, len(MP["falls"])), ok_f == len(MP["falls"]))
    sx, sy, sz = MP["slot"]
    chk("the slot behind the wheel: dry and open (air 2 high)", blk(sx, sy, sz, "minecraft:air") and blk(sx, sy + 1, sz, "minecraft:air"))
    flm(False)

def t_cellar():
    print("[cellar]"); stage(); away("Cam2"); mill_reset(); x, y, z, _ = MP["seat"]
    chk("asleep: One-Hand riding his seat, NoAI, name hidden, 2 bodyguards", count(ONE) == 1 and "1b" in nbt(ONE, "NoAI") and "1b" not in nbt(ONE, "CustomNameVisible")
        and count("@e[tag=le.tr_mguard]") == 2 and passed(f"execute as {ONE} on vehicle if entity @s[tag=le.tr_mseat]"))
    R("function last_ember:bands/gen/tp_cellar Cam") if False else tpp("Cam", x - 4, y, z)
    chk("Cam in the cellar: they wake, 120 + 40 = 160 true (+500), the name shown", wait(lambda: sc("#m.st", "le.tr") == 1, 3, 0.2) and abs((hp(ONE) or 0) - 660) < 1
        and "1b" in nbt(ONE, "CustomNameVisible") and count("@e[tag=le.tr_mguard,nbt={NoAI:0b}]") + count("@e[tag=le.tr_mguard]") >= 2)
    c = MP["cellar"]; R(f"tp {ONE} {c[0] - 10} {y} {c[1]}")
    chk("the leash: put back into the cellar", wait(lambda: passed(f"execute if entity @e[type=minecraft:vindicator,tag=le.tr_mill,limit=1,x={c[0] - 2},y={y - 2},z={c[1] - 2},dx={c[2] - c[0] + 4},dy=8,dz={c[3] - c[1] + 4}]"), 2, 0.2))
    away("Cam"); time.sleep(12)
    chk("nobody in the cellar 10 s: asleep again", sc("#m.st", "le.tr") == 0 and wait(lambda: count(ONE) == 1, 3))
    flm(False)

def t_secret():
    print("[secret]"); stage(); away("Cam2"); mill_reset()
    bx, by, bz = MP["bin"]
    R("scoreboard players set #m.st le.tr 2"); time.sleep(0.5); R("kill @e[tag=le.tr_mstuff]")          # One-Hand and his two out of the way before Cam comes (T-053: awake they push Cam off the spot of the click)
    tpp("Cam", bx + 2.5, by, bz + 0.5); time.sleep(2.5)          # the click box stands while a player is near
    chk("the bin closed (its click box there)", sc("#mo") == 0 and count("@e[type=minecraft:interaction,tag=le.mbin]") == 1)
    for _ in range(3):                       # T-040: the first click after a far tp may miss on a slow client
        click("Cam", bx - 0.5, by + 1.0, bz + 0.5, (bx + 2.5, by, bz + 0.5))
        if wait(lambda: sc("#mo") == 1, 3, 0.2): break
    chk("a click: the bin pushed aside (#mo 1, storage open 1)", sc("#mo") == 1 and "1" in R("data get storage last_ember:mill open"))
    gx = bx - 2
    chk("the opening (1 x 2) clear", blk(gx, by, bz, "minecraft:air") and blk(gx, by + 1, bz, "minecraft:air"))
    time.sleep(2.5); chk("it stays (the second does not close it)", blk(gx, by, bz, "minecraft:air") and count("@e[type=minecraft:interaction,tag=le.mbin]") == 0)
    R("function last_ember:treasury/gen/mill/reset"); away("Cam"); flm(False)

def t_hatch():
    print("[hatch]"); stage(); away("Cam2"); mill_reset()
    hx, hy, hz = MP["hatch"]; f = MP["mill_floor"]
    R("scoreboard players set #m.st le.tr 2")
    click("Cam", hx + 0.5, hy + 0.9, hz + 0.5, (hx + 0.5, hy + 1, hz + 2.0))
    time.sleep(0.5)
    chk("from the mill's floor: the hatch stays shut", blk(hx, hy, hz, "minecraft:spruce_trapdoor[open=false]"))
    sx1, sz1, sx2, sz2 = MP["secret"]
    tpp("Cam", (sx1 + sx2) / 2 + 0.5, MP["seat"][1], (sz1 + sz2) / 2 + 0.5); time.sleep(1)
    chk("Cam in the secret room: visited", sc("#mv") == 1)
    R(f"setblock {hx} {hy} {hz} minecraft:spruce_trapdoor[facing=south,half=top,open=true]")      # opened from below (the ladder: the bot walks it)
    tpp("Cam", hx + 0.5, hy - 1.5, hz + 0.5); time.sleep(0.6); tpp("Cam", hx + 0.5, hy + 1, hz + 1.6); time.sleep(1)
    chk("climbed out: the hatch open for good (#mh 1)", sc("#mh") == 1 and blk(hx, hy, hz, "minecraft:spruce_trapdoor[open=true]"))
    R(f"setblock {hx} {hy} {hz} minecraft:spruce_trapdoor[facing=south,half=top,open=false]"); time.sleep(1)
    chk("closed by hand: open again", blk(hx, hy, hz, "minecraft:spruce_trapdoor[open=true]"))
    R("function last_ember:treasury/gen/mill/reset"); away("Cam"); flm(False)

def xp_total():
    """the experience points of Cam and Cam2 together (levels < 16: level^2 + 6 level + points)"""
    t = 0
    for p_ in ("Cam", "Cam2"):
        lv = int(re.search(r"has (\d+)", R(f"xp query {p_} levels")).group(1)); pt = int(re.search(r"has (\d+)", R(f"xp query {p_} points")).group(1))
        t += lv * lv + 6 * lv + pt
    return t
def orb_xp():
    m = re.search(r"(\d+)s?$", nbt("@e[type=minecraft:experience_orb,limit=1]", "Value").strip()); return int(m.group(1)) if m and count("@e[type=minecraft:experience_orb]") else 0

def t_boss():
    print("[boss]"); stage(); away("Cam"); away("Cam2"); mill_reset(); x, y, z, _ = MP["seat"]
    tpp("Cam", x - 4, y, z); tpp("Cam2", x - 5, y, z + 1)
    chk("two in the cellar: 120 + 80 = 200 true (+500)", wait(lambda: sc("#m.st", "le.tr") == 1, 3, 0.2) and abs((hp(ONE) or 0) - 700) < 1)
    R(f"damage {ONE} 5 minecraft:player_attack by Cam2"); time.sleep(0.6)
    R("kill @e[type=minecraft:experience_orb]"); t0 = trophies("Cam"), trophies("Cam2")
    for p_ in ("Cam", "Cam2"): R(f"xp set {p_} 0 levels"); R(f"xp set {p_} 0 points")
    R("scoreboard players set #m.called le.tr 1")
    R(f"damage {ONE} 300 minecraft:player_attack by Cam")
    chk("dead (st 2), the lock off, the XP 15 at the spot", wait(lambda: sc("#m.st", "le.tr") == 2, 5) and count(ONE) == 0 and blk(*MP["lock"], "minecraft:air")
        and xp_total() + orb_xp() == 15)
    t1 = trophies("Cam"), trophies("Cam2")
    chk("a trophy to each (Cam %d -> %d, Cam2 %d -> %d)" % (t0[0], t1[0], t0[1], t1[1]), t1[0] == t0[0] + 1 and t1[1] == t0[1] + 1)
    R("function last_ember:treasury/gen/mill/reset"); away("Cam"); away("Cam2"); flm(False)

def t_half():
    print("[half]"); stage(); away("Cam2"); mill_reset(); x, y, z, _ = MP["seat"]
    tpp("Cam", x - 4, y, z); wait(lambda: sc("#m.st", "le.tr") == 1, 3, 0.2)
    c0 = sc("#m.calls", "le.tr")
    R(f"damage {ONE} 85 minecraft:player_attack by Cam"); time.sleep(0.5)
    chk("half: «Ко мне!», two archers out of the passage", sc("#m.calls", "le.tr") == c0 + 1 and count("@e[type=minecraft:pillager,tag=le.tr_march]") == 2)
    R(f"damage {ONE} 10 minecraft:player_attack by Cam"); time.sleep(0.5)
    chk("only once", sc("#m.calls", "le.tr") == c0 + 1 and count("@e[type=minecraft:pillager,tag=le.tr_march]") <= 2)
    chk("the archers are not of the band", count("@e[tag=le.tr_march,tag=le.band]") == 0)
    R("function last_ember:treasury/gen/mill/reset"); away("Cam"); flm(False)

def try_open(p, front, chest):
    R("scoreboard objectives add t.open minecraft.custom:minecraft.open_chest"); n0 = tc.score(p, "t.open") or 0
    tpp(p, front[0] + 0.5, front[1], front[2] + 0.5); time.sleep(2.5)
    look_at(p, chest[0] + 0.5, chest[1] + 0.5, chest[2] + 0.5); time.sleep(0.5)
    tc.act(p, "!use"); time.sleep(1.2)
    n = tc.score(p, "t.open") or 0
    away(p); time.sleep(0.8)
    return n > n0

def t_lock():
    print("[lock]"); stage(); away("Cam2"); mill_reset()
    c = MP["chest"]; front = (c[0] + 1, c[1], c[2])
    R("scoreboard players set #mo le.bd 1"); R("function last_ember:bands/gen/bin_open"); R("data merge entity %s {NoAI:1b}" % ONE)
    chk("One-Hand alive: the chest does not open (the sack over it)", not try_open("Cam", front, c))
    R("function last_ember:treasury/gen/mill/peace")
    chk("dead: the chest opens", try_open("Cam", front, c))
    R("function last_ember:treasury/gen/mill/reset"); R("function last_ember:bands/reset"); flm(False)

def t_peace():
    print("[peace]"); stage(); away("Cam2"); band_reset(1); mill_reset(); fl(1)
    r0 = sc("#routs")
    R("difficulty peaceful"); time.sleep(4)
    chk("peaceful: no raider", count(BAND) == 0)
    chk("not a rout", sc("#routs") == r0 and sc("#routed") == 0)
    chk("One-Hand counts as dead, the lock off", sc("#m.st", "le.tr") == 2 and blk(*MP["lock"], "minecraft:air"))
    R("difficulty easy"); time.sleep(4)
    chk("easy again: the band back full", wait(lambda: count(BAND) == 5, 6))
    R("function last_ember:treasury/gen/mill/reset"); flm(False); fl(1, False)

def t_water():
    print("[water]"); stage(); away("Cam2"); flm(); x, y, z = MP["mill_floor"]; tpp("Cam", x, y + 2, z)
    print("     5 minutes with the mill loaded ...", flush=True); time.sleep(300)
    R("save-all flush"); time.sleep(4)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/bands_check.py"), "water"], capture_output=True, text=True)
    print("     " + r.stdout.strip().replace("\n", "\n     "))
    chk("after 5 minutes: the water of the stream stays in its channel", r.returncode == 0)
    away("Cam"); flm(False)

def t_restart():
    print("[restart]"); stage(); away("Cam2"); band_reset(1); fl(1); mill_reset()
    x, y, z = cen(1); tpp("Cam", x + 20, y + 3, z); R("function last_ember:bands/wake_all"); time.sleep(1)
    R("damage @e[tag=le.bnd_5,limit=1] 100 minecraft:player_attack by Cam"); time.sleep(3)
    sx, sy, sz, _ = MP["seat"]; tpp("Cam2", sx - 4, sy, sz); wait(lambda: sc("#m.st", "le.tr") == 1, 3, 0.2)
    R("save-all flush"); time.sleep(2)
    tm.restart(); away("Cam"); away("Cam2"); stage()      # the clients come back where they were (in the camp, in the cellar): away
    fl(1); flm(); time.sleep(6)
    chk("after the restart: the band rests, 4 alive (one killed stays killed), no doubles", wait(lambda: sc("#st") == 0 and sc("#alive") == 4 and count(BAND) == 4 and resting() == 4, 12))
    chk("One-Hand asleep, one of him, 2 bodyguards", wait(lambda: sc("#m.st", "le.tr") == 0 and count(ONE) == 1 and count("@e[tag=le.tr_mguard]") == 2, 14))
    away("Cam"); away("Cam2"); fl(1, False); flm(False)

def t_zones():
    print("[zones]"); stage(); away("Cam2")
    def mode_at(x, y, z):
        R("gamemode survival Cam"); tpp("Cam", x, y, z); time.sleep(2.5); return nbt("Cam", "playerGameType")
    sx, sy, sz, _ = MP["seat"]; s1, z1, s2, z2 = MP["secret"]
    chk("the cellar: adventure", "2" in mode_at(sx - 4, sy, sz))
    chk("the secret room: adventure", "2" in mode_at((s1 + s2) / 2 + 0.5, sy, (z1 + z2) / 2 + 0.5))
    x, y, z = cen(1); chk("camp 1: not a zone (survival)", "0" in mode_at(x + 3, y + 2, z))
    # the mill's floor is within the 5-block margin (T-004) of the ladder shaft's zone: adventure there (the hatch cannot be broken from
    # above); the ravine away from the mill (the stream at its head) is not a zone
    f = MP["mill_floor"]; chk("the mill's floor: adventure (the margin of the shaft's zone)", "2" in mode_at(f[0], f[1], f[2]))
    sp_ = MP["spring"]; chk("the ravine at the spring: not a zone", "0" in mode_at(sp_[0] + 0.5, sp_[1] + 1, sp_[2] + 0.5))
    away("Cam")

def t_perf():
    print("[perf]"); stage(prot=True); band_reset(1); fl(1)
    x, y, z = cen(1); tpp("Cam", x + 8, y + 3, z); tpp("Cam2", x - 8, y + 3, z); R("function last_ember:bands/wake_all"); time.sleep(2)
    p = tm.prof(10)
    b = sum(v for k, v in p.items() if k.startswith("last_ember:bands/") and k.count("/") == 1 and k.split("/")[1] in ("loop", "second"))
    print("     tick %.2f ms, bands loop+second %.3f ms" % (p.get("tick", 0), b))
    chk("the band awake with two players: bands/* <= 0.3 ms a tick (%.3f)" % b, b <= 0.3)
    away("Cam"); away("Cam2"); time.sleep(2); fl(1, False)
    mill_reset(); sx, sy, sz, _ = MP["seat"]; tpp("Cam", sx - 4, sy, sz); tpp("Cam2", sx - 5, sy, sz + 1); time.sleep(1)
    R(f"damage {ONE} 85 minecraft:player_attack by Cam"); time.sleep(1)
    p = tm.prof(10)
    m = sum(v for k, v in p.items() if k in ("last_ember:treasury/gen/mill/tick", "last_ember:treasury/loop", "last_ember:treasury/loop_r1", "last_ember:treasury/second", "last_ember:bands/loop", "last_ember:bands/second"))
    nm = count("@e[tag=le.tr_mstuff,type=!minecraft:armor_stand,type=!minecraft:marker]")
    print("     tick %.2f ms, the mill %.3f ms, %d mobs" % (p.get("tick", 0), m, nm))
    # the cloud server runs at ~50 ms a tick beside two software-GL clients: every function is several times slower than on the Mac
    # (char/loop alone ~0.3-0.4 ms there); the bound is the same as the band's x2
    chk("the fight in the cellar: <= 5 mobs (%d), the functions <= 0.6 ms a tick (%.3f)" % (nm, m), nm <= 5 and m <= 0.6)
    R("function last_ember:treasury/gen/mill/reset"); away("Cam"); away("Cam2"); flm(False)

GROUPS = ["build", "camps", "patrols", "wake", "sneak", "leash", "return", "rout", "move", "cycle", "end", "prisoner", "map", "mill", "cellar",
          "secret", "hatch", "boss", "half", "lock", "peace", "water", "restart", "zones", "perf"]
def t_blows():
    """T-055: what one blow takes on normal, by the very mobs of the datapack's summon lines, on a floor in the air: bare and in chain mail"""
    print("[blows]"); IS = load("test_isle"); fn = os.path.join(ROOT, "datapack/data/last_ember/function"); chain = ["chainmail_%s" % s for s in ("helmet", "chestplate", "leggings", "boots")]; away("Cam2")
    def line(f, i=0):
        l = [v for v in open(os.path.join(fn, f), encoding="utf-8").read().split("\n") if "summon" in v and "vindicator" in v][i]
        l = l[l.index('{id:"minecraft:vindicator",'):-2].replace('id:"minecraft:vindicator",', "", 1) if "armor_stand" in l else l[l.index("{"):]
        return re.sub(r"Tags:\[[^\]]*\]", 'Tags:["t_f","le.keep","le.noelite","le.eq_done","le.rolled"]', l, count=1)
    six = [line("bands/gen/c%d/put_%d.mcfunction" % (k, n)) for k in (1, 2, 3) for n in (2, 3)]; g = [line("treasury/gen/mill/summon.mcfunction", k) for k in (1, 2)]; at = 'id:"minecraft:attack_damage",base:2.0d'
    chk("all six bandits with the axe and both bodyguards: the same attack 2 + 8", all(at in v and "stone_axe" in v for v in six + g))
    R("forceload add -8 1492 8 1510"); wait(lambda: all(passed(f"execute if loaded {x} 200 {z}") for x in (-8, 8) for z in (1492, 1510)), 20); R("fill -6 218 1494 7 218 1507 minecraft:stone"); tpp("Cam", 0.5, 219, 1500.5); time.sleep(1.5)
    def one(l, *ar):
        IS.bare("Cam", *ar); tpp("Cam", 0.5, 219, 1500.5); R("tp @e[tag=t_f] ~ -1000 ~"); R("summon minecraft:vindicator 2 219 1500.5 " + l); time.sleep(0.4); return IS.blow("Cam", lambda: R("execute as @e[tag=t_f] run data merge entity @s {NoAI:0b}"))
    for nm, l, v in (("the bandit", six[0], 10), ("the bodyguard", g[0], 10), ("One-Hand", line("treasury/gen/mill/summon.mcfunction"), 15)):
        a, b = one(l), one(l, *chain); chk(f"{nm}: {v} to a bare player (in chain mail {b})", a is not None and abs(a - v) < 0.05 and b is not None and b < a, (a, b))
    R("tp @e[tag=t_f] ~ -1000 ~"); R("clear Cam"); away("Cam"); R("fill -6 218 1494 7 218 1507 minecraft:air"); R("forceload remove -8 1492 8 1510"); R("difficulty easy")
if __name__ == "__main__":
    want = sys.argv[1:] or [g for g in GROUPS if g not in ("water", "restart", "patrols")]
    for g in want: globals()["t_" + g]()
    R("function last_ember:bands/reset")
    print("RESULT: %d ok, %d failed" % (ok, bad))
    sys.exit(1 if bad else 0)
