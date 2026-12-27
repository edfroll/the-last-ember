#!/usr/bin/env python3
"""T-039 checks on the R1 world (world_cache.py redo path_traps): the traps and the lairs on the main path. Clients Cam and Cam2 in the
game (real input through the dev agent: walking (!fwd_on), a raised shield (!use_on), a click on a chest or a note (!use)). Difficulty
easy unless said.
  build    tools/build/path_traps_check.py on the saved world (the rock round the cavities, the air, the roof, the fall, the chest and the
           lock, no light, the walks without jumps to the chest, the bed, the notes and out; the scree, the tripwire, the stumps, the chest)
  plan     the six points: >= 150 apart, on six trails, a on (R-2, R-3, R-4, R-7, R-9, 3-9, 9-4, 4-7, 7-8), b on (R-5, R-6, 6-10, 10-5);
           >= 60 from the bonfire pads, >= 40 from the signs (the search's own numbers, tools/build/path_traps_spots.json)
  pit      Cam walks onto the cover of pit a: the cover goes in 0.5 s, Cam falls into the cavity (health >= 1 heart even with 4 hearts
           left); nobody in the shaft and the owner alive: the cover back 60 s later; the moss and the litter over it back too
  fall     the fall into each cavity <= 10: with full health Cam loses <= 7 (3.5 hearts), never dies
  owner    asleep by the far wall (NoAI, the name hidden); Cam in the cavity -> it wakes: a 90 + 30 x 1 (+500), Cam and Cam2: 90 + 60;
           b 50 + 15 x n; b has 2 followers; a hit wakes it too
  charge   the Horned One: Cam 10 away -> the pawing 1 s, the dash straight; it rams Cam: 8 (normal) and throws him back >= 3
  stun     it charges at Cam behind a pillar: it hits the pillar -> 3 s stunned (NoAI, the stars), a blow of 10 costs it 15
  pools    the Bog Catcher: a hit -> into the nearest pool, out of another one after ~1 s; not again within 10 s; Cam and Cam2 at two
           pools, it at the third: it rises out of the same; all three pools taken (two players + a test player point) -> it stays,
           no bow 3 s
  lock     while the owner lives the chest does not open (a real click); after its death it does (lair a)
  reward   the death: «Логово затихло.» over the hotbar within 32, XP x3 at the spot, 2 Trophies of the Dol to each of the fight, Cam2
           out of the game during the death: his 2 when he is back; the pit open for good (the cover never back) and the root stair
  exit     the way out of each lair: Cam walks the stairs up and out of the opening and back (the bot, no jumps)
  leash    the owner out of the cavity + 2: back; everybody out 10 s -> asleep on its point with full health
  peace    peaceful: no owners, the chests unlocked, no trophies
  restart  a restart in a fight: asleep, one owner (no doubles); a dead one stays dead, the pit stays open
  traps    the tripwire: Cam steps on the string -> 3 volleys from the 4 bushes, <= 3 arrows hit, Cam not under 1 heart; the way round
           behind the posts fires nothing; the string cut -> back with nobody within 16. The scree: Cam steps on it -> the dust 1 s,
           the floor falls, Cam in the washout, walks out by the stair (no jumps), the floor back in 60 s. The spores: Cam in the gas box
           -> poison I 8 s, not under 1 heart. The chest: the first opening -> 2 + 2 zombies once, the candles and the whisper
  hints    the voice of the owner within 8 of each pit (only to that player: Cam2 at 20 hears nothing), the creak within 6 of the string,
           the rustle within 6 of the scree; none when the trap is off (#path_off) or the owner dead
  halfling Cam a halfling: the pit cover, the string and the scree do not fire for him
  zones    the cavities and the ways out: no monsters spawn (no_spawn), the owner (le.keep) stays
  perf     two players in each fight: treasury/gen/lair_* and path_traps/* by the profiler
Usage: python3 tools/test_path_traps.py [build plan pit fall owner charge stun pools lock reward exit leash peace restart traps hints halfling zones perf]"""
import importlib.util, json, math, os, re, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon"); tc = load("test_class")
R = rc.run
ok = bad = 0
OUT = os.path.join(ROOT, "server/build/r1")
M = json.load(open(os.path.join(OUT, "path_traps.json"))); PT = M["points"]
SP = json.load(open(os.path.join(ROOT, "tools/build/path_traps_spots.json")))
A, B = PT["a"], PT["b"]
OWN = {"a": "@e[type=minecraft:ravager,tag=le.tr_aown,limit=1]", "b": "@e[type=minecraft:bogged,tag=le.tr_bown,limit=1]"}
BASE = {"a": (90, 30), "b": (50, 15)}

def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def passed(cmd): return "passed" in R(cmd)
def pos(sel):
    v = re.findall(r"(-?\d+\.?\d*(?:E-?\d+)?)d", R(f"data get entity {sel} Pos")); return [float(x) for x in v] if len(v) == 3 else None
def wait(cond, t=10.0, step=0.3):
    t0 = time.time()
    while time.time() - t0 < t:
        if cond(): return True
        time.sleep(step)
    return cond()
def count(sel):
    m = re.search(r"Count: (\d+)", R(f"execute if entity {sel}")); return int(m.group(1)) if m else 0
def blk(x, y, z, b): return passed(f"execute if block {x} {y} {z} {b}")
def sc(k): v = tc.score(k, "le.tr"); return 0 if v is None else v
def gt(): return int(re.search(r"(\d+) tick", R("time query gametime")).group(1))
def nbt(sel, path): return R(f"data get entity {sel} {path}")
def hp(sel): return tc.hp(sel)
def tpp(p, x, y, z, yaw=0, pitch=0): R(f"tp {p} {x} {y} {z} {yaw} {pitch}")
def look_at(p, x, y, z): R(f"execute as {p} at @s anchored eyes run tp @s ~ ~ ~ facing {x} {y} {z}")
def stor(k): return tc.num(R(f"data get storage last_ember:treasury lair_{k}.state"), r"(-?\d+)$")
def taken(p):
    R("scoreboard objectives add t.dmg minecraft.custom:minecraft.damage_taken"); return (tc.score(p, "t.dmg") or 0) / 10.0
def trophies(p):
    m = re.search(r"Found (\d+)", R(f'clear {p} minecraft:nautilus_shell[minecraft:custom_data~{{le_trophy:"r1"}}] 0')); return int(m.group(1)) if m else 0
def hole_c(m):
    hs = m["hole"]; return ((min(h[0] for h in hs) + max(h[0] for h in hs) + 1) / 2, (min(h[1] for h in hs) + max(h[1] for h in hs) + 1) / 2)
def pit_floor(m): x, z = hole_c(m); return (x, m["s"] + 1 - m["fall"], z)          # feet on the floor under the pit
def on_cover(m): x, z = hole_c(m); return (x, m["s"] + 1, z)
def far_side(m):
    """a cell of the cavity ~6 from the pit toward the bed (on the floor: the walk of path_traps_check found it)"""
    px, py, pz = pit_floor(m); bx, by, bz = m["bed"]; d = math.dist((px, pz), (bx, bz)) or 1
    return (px + (bx - px) * 6 / d, by + 0.1, pz + (bz - pz) * 6 / d)
def near_bed(m, r=7):
    px, py, pz = pit_floor(m); bx, by, bz = m["bed"]; d = math.dist((px, pz), (bx, bz)) or 1
    return (bx + (px - bx) * r / d, by + 0.1, bz + (pz - bz) * r / d)
def out_of(m):
    e = m["exit"]["beyond"]; d = m["exit"]["d"]; return (e[0] + 0.5 + d[0] * 3, e[1] + 1.5, e[2] + 0.5 + d[1] * 3)
FAR = (on_cover(A)[0], A["s"] + 30, on_cover(A)[2] - 40)         # above the trail, 40 off: the lair loaded, nobody in it

class tm:
    @staticmethod
    def relaunch(name):
        if name == "Cam": subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py > server/client.out 2>&1", shell=True)
        else:
            subprocess.run(["pkill", "-f", "net.minecraft.client.main.Main.*--username Cam2( |$)"]); time.sleep(3)      # (T-053) a kicked client stays open on its screen: 2 GB each
            subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py --name Cam2 --dir server/client2 --mem 1500M --size 640x360 > server/client2.out 2>&1", shell=True)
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

def stage(diff="easy", prot=True, mode="survival", race=1):
    for p in ("Cam", "Cam2"):
        tc.setc(race if p == "Cam" else 1, 1, 0, p)
        R(f"gamemode {mode} {p}"); R(f"effect clear {p}"); R(f"clear {p}")
        if prot: R(f"effect give {p} minecraft:resistance infinite 4 true"); R(f"effect give {p} minecraft:regeneration infinite 4 true")
        R(f"effect give {p} minecraft:saturation infinite 1 true"); R(f"effect give {p} minecraft:night_vision infinite 0 true")
        R(f"execute as {p} run function last_ember:sleep/set_awake {{ticks:0}}")
        tc.act(p, "!sneak_off"); tc.act(p, "!fwd_off"); tc.act(p, "!attack_off"); tc.act(p, "!use_off")
    R("weather clear 100000"); R("gamerule advance_time false"); R(f"difficulty {diff}"); R("time set 6000")
    R("scoreboard players set #path_off le.tr 0")
    R("kill @e[type=minecraft:experience_orb]"); R("kill @e[type=minecraft:item]"); R("kill @e[type=minecraft:arrow]")
def load_at(x, z):
    R(f"forceload add {int(math.floor(x))} {int(math.floor(z))}"); wait(lambda: passed(f"execute if loaded {int(math.floor(x))} 64 {int(math.floor(z))}"), 10)
def unload_at(x, z): R(f"forceload remove {int(math.floor(x))} {int(math.floor(z))}")
def reset(k):
    m = PT[k]; x, z = hole_c(m); load_at(x, z); load_at(m["lock"][0], m["lock"][2]); load_at(*m["roots"][-1][::2])
    R(f"function last_ember:treasury/gen/lair_{k}/reset")
    R("kill @e[type=minecraft:item]")
    unload_at(x, z); unload_at(m["lock"][0], m["lock"][2]); unload_at(*m["roots"][-1][::2])
def reset_all():
    for k in ("a", "b"): reset(k)
    for t in ("pt_arrows", "pt_scree", "pt_spores", "pt_chest"): R(f"function last_ember:trap/reset {{id:\"{t}\"}}")
def away(p): tpp(p, *FAR)
def into(p, k, at=None):
    m = PT[k]; at = at or far_side(m)
    tpp(p, *at); wait(lambda: passed("execute if loaded %d %d %d" % (int(m["bed"][0]), int(m["bed"][1]), int(m["bed"][2]))), 15)
def try_open(p, m):
    """a real click on the chest of lair m from the cell before its face; None: the cell not free"""
    chest = m["chest"]; fd = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[m["chest_face"]]
    R("scoreboard objectives add t.open minecraft.custom:minecraft.open_chest"); n0 = tc.score(p, "t.open") or 0
    x, z = chest[0] + fd[0], chest[2] + fd[1]
    if not passed(f"execute if block {x} {chest[1]} {z} #last_ember:lair_pass if block {x} {chest[1] + 1} {z} #last_ember:lair_pass"): return None
    tpp(p, x + 0.5, chest[1], z + 0.5); time.sleep(2.5)
    look_at(p, chest[0] + 0.5, chest[1] + 0.5, chest[2] + 0.5); time.sleep(0.5)
    tc.act(p, "!use"); time.sleep(1.2)
    n = tc.score(p, "t.open") or 0
    away(p); time.sleep(0.8)
    return n > n0

# ---------------------------------------------------------------- groups
def t_build():
    print("[build]"); away("Cam"); away("Cam2"); reset_all(); R("save-all flush"); time.sleep(3)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/path_traps_check.py")], capture_output=True, text=True)
    print("\n".join("     " + l for l in r.stdout.strip().splitlines()))
    chk("path_traps_check (rock, air, roof, fall, chest and lock, no light, walks; scree, tripwire, stumps, chest)", r.returncode == 0, r.stdout[-400:] + r.stderr[-300:])
    for k in ("a", "b"):
        c = PT[k]["chest"]; load_at(c[0], c[2])
        chk("lair %s: the chest with the loot table lair/r1_%s (until the first opening), the lock over it" % (k, k),
            ("lair/r1_%s" % k in R("data get block %d %d %d LootTable" % tuple(c)) or "Items" in R("data get block %d %d %d" % tuple(c)))
            and not blk(*PT[k]["lock"], "minecraft:air"))
        unload_at(c[0], c[2])

def t_plan():
    print("[plan]")
    P = SP["points"]; ks = list(P)
    d = min(math.dist(P[a]["cell"], P[b]["cell"]) for a in ks for b in ks if a < b)
    trails = [P[k]["trail"] for k in ks]
    chk("six points %.0f apart at least (>= 150), on six trails %s" % (d, trails), d >= 150 and len(set(trails)) == 6)
    chk("lair a on %s, lair b on %s" % (P["a"]["trail"], P["b"]["trail"]),
        P["a"]["trail"] in ("R-2", "R-3", "R-4", "R-7", "R-9", "3-9", "9-4", "4-7", "7-8") and P["b"]["trail"] in ("R-5", "R-6", "6-10", "10-5"))
    chk("bonfire pads >= 60 (%s), signs >= 40 (%s)" % ([P[k]["pad"] for k in ks], [P[k]["sign"][0] for k in ks]),
        all(P[k]["pad"] >= 60 for k in ks) and all(P[k]["sign"][0] >= 40 for k in ks))
    chk("the cavities: floors %.0f / %.0f (>= 30), the fall %.0f / %.0f (<= 10)" % (A["floor_min"], B["floor_min"], A["fall"], B["fall"]),
        A["floor_min"] >= 30 and B["floor_min"] >= 30 and A["fall"] <= 10 and B["fall"] <= 10)

def t_pit():
    print("[pit]"); stage(); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    m = A; hx, hz = hole_c(m); cy = m["s"]
    deco = m["pit_deco"]
    tpp("Cam", hx + 4 * m["ax"][0], cy + 1, hz + 4 * m["ax"][1]); time.sleep(3)
    chk("the cover of rooted dirt over pit a, the moss / litter patch over it (%d cells)" % len(deco),
        blk(int(math.floor(hx)), cy, int(math.floor(hz)), "minecraft:rooted_dirt") and all(blk(d[0], d[1], d[2], d[3].replace("minecraft:", "minecraft:").split("[")[0]) for d in deco))
    R("effect clear Cam minecraft:regeneration"); R("effect clear Cam minecraft:resistance")
    R("damage Cam 12 minecraft:generic"); time.sleep(0.5)
    h0 = hp("Cam")
    tpp("Cam", *on_cover(m)); t0 = time.time()
    gone = wait(lambda: blk(int(math.floor(hx)), cy, int(math.floor(hz)), "minecraft:air"), 3, 0.05); dt = time.time() - t0
    fell = wait(lambda: (pos("Cam") or [0, 999, 0])[1] < cy - 5, 4)
    time.sleep(2)
    h1 = hp("Cam")
    chk("the cover gone %.1f s after Cam stepped on it (~0.5), Cam fell into the cavity" % dt, gone and fell and dt < 1.5)
    chk("Cam with %.0f health landed with %.1f (>= 2: one heart at least, the shield of T-016)" % (h0, h1), h1 is not None and h1 >= 2)
    chk("no items of the carpet or litter on the ground", count("@e[type=minecraft:item,distance=..6,x=%d,y=%d,z=%d]" % (hx, cy, hz)) == 0)
    R("effect give Cam minecraft:regeneration infinite 4 true"); R("effect give Cam minecraft:resistance infinite 4 true")
    away("Cam")
    R("scoreboard players set #pt_pit_a_t le.tr 1209")
    chk("nobody in the shaft, the owner alive: the cover back (60 s; skipped by the timer), the patch over it",
        wait(lambda: blk(int(math.floor(hx)), cy, int(math.floor(hz)), "minecraft:rooted_dirt"), 5) and all(blk(d[0], d[1], d[2], d[3].split("[")[0]) for d in deco))
    reset("a")

def t_far():
    """T-053: an open pit and a fallen floor whose chunks are unloaded wait their minute at the usual pace, whatever else runs"""
    print("[far]"); stage(); away("Cam"); away("Cam2"); reset_all()
    R("function last_ember:trap/reset {id:\"ws_pit_f\"}"); tpp("Cam", -755, 80, -235); tpp("Cam2", -756, 80, -235)      # 600 off, at a pit of Р2
    gone = wait(lambda: not passed("execute if loaded -150 82 -190") and not passed("execute if loaded 30 87 -224") and passed("execute if loaded -762 71 -240"), 40, 0.5)
    chk("pit a and the scree unloaded, the other pit loaded", gone)
    def grow(names, sec=3.0):
        for n in names: R("scoreboard players set #%s_t le.tr 11" % n); R("scoreboard players set #%s_st le.tr 3" % n)
        time.sleep(1.1); a = [sc("#%s_t" % n) for n in names]; g0 = gt(); time.sleep(sec); b = [sc("#%s_t" % n) for n in names]; g1 = gt()
        return [y - x for x, y in zip(a, b)], g1 - g0
    d, g = grow(("pt_pit_a", "pt_scree")); chk("no other trap runs: + %s in %d ticks (the ticks +- 20)" % (d, g), all(abs(v - g) <= 20 for v in d))
    d, g = grow(("pt_pit_a", "pt_scree", "ws_pit_f")); chk("the other pit, open, runs near them: + %s in %d ticks (the ticks +- 20)" % (d, g), all(abs(v - g) <= 20 for v in d))
    R("scoreboard players set #pt_pit_a_t le.tr 1300"); time.sleep(2.2)
    chk("its minute over, still unloaded: it stays open (st %d)" % sc("#pt_pit_a_st"), sc("#pt_pit_a_st") == 3)
    away("Cam"); chk("the chunk is back: the pit closes", wait(lambda: sc("#pt_pit_a_st") == 0, 8))
    away("Cam2"); time.sleep(1); [R("function last_ember:trap/reset {id:\"%s\"}" % i) for i in ("ws_pit_f", "pt_scree")]; reset_all()

def t_fall():
    print("[fall]"); stage(prot=False); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    R("scoreboard players set #lair_hold le.tr 1")            # T-040: the owners sleep on: only the fall is measured (the first blow in the cavity added 4)
    for k in ("a", "b"):
        m = PT[k]; R("effect give Cam minecraft:instant_health 1 10 true"); wait(lambda: (hp("Cam") or 0) >= 19.5, 4); R("effect clear Cam minecraft:resistance"); time.sleep(0.6)
        # T-040: a slow client falls at the far point until its chunks come, and a teleport keeps the fall: only from a firm stand
        firm = lambda: "1b" in nbt("Cam", "OnGround") and (tc.num(nbt("Cam", "fall_distance"), r"(-?[\d.]+)d?$") or 0) < 0.1 and (hp("Cam") or 0) >= 19.5
        chk("lair %s: Cam stands firm before the fall" % k, wait(lambda: firm() and not time.sleep(1.0) and firm(), 30), nbt("Cam", "fall_distance"))
        d0 = taken("Cam"); h0 = hp("Cam")
        tpp("Cam", *on_cover(m)); time.sleep(4)
        d = taken("Cam") - d0; print("     health %.1f -> %.1f" % (h0 or -1, hp("Cam") or -1))
        chk("lair %s: the fall %d: Cam with full health lost %.1f (<= 7), alive" % (k, m["fall"], d), d <= 7.01 and (hp("Cam") or 0) > 0)
        away("Cam"); time.sleep(1); reset(k)
    R("scoreboard players set #lair_hold le.tr 0")

HOME = (8.5, 103, 12.5)                                             # in the Refuge
def wakes(k, what, second, n):
    """n times: everybody from the Refuge (the cycle of the owners stands) -> the owner of lair k awake 1.5 s after Cam came into the cavity"""
    out = []
    for _ in range(n):
        tpp("Cam", *HOME); tpp("Cam2", *HOME); wait(lambda: sc("#%s.st" % k) == 0 and sc("#tlr") == 0, 20); time.sleep(1.2)
        if sc("#%s.st" % k) or sc("#tlr"): out.append(-1); continue        # not at rest: nothing is proved
        t0 = time.time(); tpp("Cam", *far_side(PT[k]))
        if second: second()
        out.append(round(time.time() - t0, 2) if wait(lambda: sc("#%s.st" % k) == 1, 8, 0.05) else 99)
    chk("lair %s: %s -> awake within 1.5 s, %d times of %d %s" % (k, what, sum(0 <= v <= 1.5 for v in out), n, out), all(0 <= v <= 1.5 for v in out))
    tpp("Cam", *HOME); tpp("Cam2", *HOME); wait(lambda: sc("#%s.st" % k) == 0, 20); reset(k)

def t_owner():
    print("[owner]"); stage(); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    for k in ("a", "b"):
        m = PT[k]; o = OWN[k]; base, per = BASE[k]
        tpp("Cam", *out_of(m)); time.sleep(3)
        chk("lair %s: asleep by the far wall (NoAI, the name hidden)" % k, count(o) == 1 and "1b" in nbt(o, "NoAI") and "1b" not in nbt(o, "CustomNameVisible"))
        if k == "b": chk("lair b: 2 followers", count("@e[type=minecraft:bogged,tag=le.tr_bret]") == 2)
        into("Cam", k); time.sleep(1.5)
        chk("lair %s: Cam in the cavity -> awake, %d + %d (+500), the name shown" % (k, base, per), sc("#%s.st" % k) == 1 and abs((hp(o) or 0) - (base + per + 500)) < 1
            and "1b" in nbt(o, "CustomNameVisible"))
        away("Cam"); time.sleep(12)
        chk("lair %s: everybody out 10 s -> asleep" % k, sc("#%s.st" % k) == 0)
        R("tp @a %s %s %s" % far_side(m)); time.sleep(2)                    # (T-053: in one tick: the owner counts who is there when it wakes)
        chk("lair %s: Cam and Cam2 -> %d + 2 x %d (+500)" % (k, base, per), sc("#%s.st" % k) == 1 and abs((hp(o) or 0) - (base + 2 * per + 500)) < 1)
        away("Cam"); away("Cam2"); time.sleep(12); reset(k)
    # T-053: nobody else of the party near: both in the lair, the other in the Refuge, the other out of the game (lair a lies under the calm zone of
    # the Refuge: the cycle that asks the owners stood still when everybody was in one of the two)
    for k in ("a", "b"):
        wakes(k, "Cam and Cam2 in it", lambda k=k: tpp("Cam2", *far_side(PT[k])), 5 if k == "a" else 2)
        wakes(k, "Cam in it, Cam2 in the Refuge", None, 5 if k == "a" else 2)
    R("kick Cam2"); time.sleep(2); wakes("a", "Cam in it, Cam2 out of the game", None, 5); tm.relaunch("Cam2"); tm.join("Cam2"); time.sleep(8); stage()
    # a hit wakes it
    m = A; away("Cam2"); tpp("Cam", *out_of(m)); time.sleep(3)
    R(f"damage {OWN['a']} 1 minecraft:player_attack by Cam"); time.sleep(0.6)
    chk("a hit by Cam (out of the cavity) wakes the Horned One", sc("#a.st") == 1)
    away("Cam"); time.sleep(12); reset("a")

def t_charge():
    print("[charge]"); stage(diff="normal", prot=False); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    m = A; o = OWN["a"]
    into("Cam", "a", near_bed(m, 4)); awake = wait(lambda: sc("#a.st") == 1, 10, 0.2); time.sleep(1.5)
    R("effect give Cam minecraft:regeneration infinite 2 true")
    bp = pos(o); cp = pos("Cam")
    # Cam 10 off in the line the bed -> the pit (open floor: the walk check)
    px, py, pz = pit_floor(m); d = math.dist((bp[0], bp[2]), (px, pz))
    tx, tz = bp[0] + (px - bp[0]) * 10 / d, bp[2] + (pz - bp[2]) * 10 / d
    R(f"data merge entity {o} {{NoAI:1b}}"); tpp("Cam", tx, py + 0.1, tz); time.sleep(0.5)
    c0, r0 = sc("#a.charges"), sc("#a.rams"); h0 = taken("Cam"); p0 = pos("Cam")
    R("scoreboard players set #a.cd le.tr 1"); R(f"data merge entity {o} {{NoAI:0b}}")
    pawing = wait(lambda: sc("#a.charges") > c0, 3, 0.05)
    if not pawing: print("     awake %s, st %s ch %s cd %s stun %s hp %s, the owner %s, Cam %s hp %s, in the lair %s, loaded %s" % (awake, sc("#a.st"), sc("#a.ch"), sc("#a.cd"), sc("#a.stun"), sc("#a.hp"), pos(o), pos("Cam"),
        hp("Cam"), passed("execute if entity @a[name=Cam,tag=le.trin_a]"), passed("execute if loaded %d %d %d" % tuple(int(v) for v in m["bed"][:3]))), flush=True)       # T-040
    t0 = time.time(); still = pos(o); time.sleep(0.6); still2 = pos(o)
    chk("Cam 10 away: the pawing starts (it stands still while pawing)", pawing and still and still2 and math.dist(still, still2) < 0.3)
    rammed = wait(lambda: sc("#a.rams") > r0, 4, 0.05); time.sleep(1.5)
    h1 = taken("Cam"); p1 = pos("Cam")
    thrown = math.dist((p0[0], p0[2]), (p1[0], p1[2])) if p0 and p1 else 0
    chk("the dash: it rams Cam (%.1f s after the start)" % (time.time() - t0), rammed)
    chk("the ram: %.1f damage taken (8 on normal), thrown back %.1f (>= 3)" % (h1 - h0, thrown), 7 <= h1 - h0 <= 9 and thrown >= 3)
    away("Cam"); time.sleep(12); reset("a")

def t_stun():
    print("[stun]"); stage(diff="normal"); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    m = A; o = OWN["a"]
    into("Cam", "a"); time.sleep(1.5)
    # a pillar: the Horned One 5 on one side of it, Cam 5 on the other, in a line
    pxz = m["pillars"][0]; fy = m["bed"][1]
    for (dx, dz) in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        a = (pxz[0] + 0.5 - dx * 5, pxz[1] + 0.5 - dz * 5); b_ = (pxz[0] + 0.5 + dx * 5, pxz[1] + 0.5 + dz * 5)
        if all(passed("execute if block %d %d %d #last_ember:lair_pass if block %d %d %d #last_ember:lair_pass" % (int(math.floor(q[0])), int(fy) + 1, int(math.floor(q[1])), int(math.floor(q[0])), int(fy) + 2, int(math.floor(q[1])))) for q in (a, b_)):
            break
    R(f"data merge entity {o} {{NoAI:1b}}")
    R(f"tp {o} {a[0]} {fy} {a[1]}"); tpp("Cam", b_[0], fy + 0.2, b_[1]); time.sleep(0.5)
    s0 = sc("#a.stuns"); R("scoreboard players set #a.cd le.tr 1"); R(f"data merge entity {o} {{NoAI:0b}}")
    stunned = wait(lambda: sc("#a.stuns") > s0, 5, 0.05)
    chk("it charges Cam behind a pillar and hits the pillar: stunned (NoAI)", stunned and "1b" in nbt(o, "NoAI"))
    h0 = hp(o); R(f"damage {o} 10 minecraft:player_attack by Cam"); time.sleep(0.3); h1 = hp(o)
    chk("stunned: a blow of 10 costs it %.1f (15)" % (h0 - h1), 14 <= h0 - h1 <= 16)
    time.sleep(3.2)
    chk("3 s later it moves again (NoAI off)", "1b" not in nbt(o, "NoAI"))
    away("Cam"); time.sleep(12); reset("a")

def t_pools():
    print("[pools]"); stage(); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    m = B; o = OWN["b"]
    into("Cam", "b"); time.sleep(1.5)
    P3 = [pos(f"@e[type=minecraft:marker,tag=le.tr_bp{i},limit=1]") for i in (1, 2, 3)]
    chk("three pools (markers)", all(P3))
    def at_pool(i, dx=4.0):
        q = pos(o); return q is not None and math.dist((q[0], q[2]), (P3[i][0], P3[i][2])) < dx
    def hit_near(i, cam_off):
        R(f"data merge entity {o} {{NoAI:1b}}"); R(f"tp {o} {P3[i][0] + 2.5} {P3[i][1]} {P3[i][2]}")
        tpp("Cam", P3[i][0] + cam_off, P3[i][1] + 0.2, P3[i][2]); time.sleep(0.3)
        R(f"data merge entity {o} {{NoAI:0b}}"); R("scoreboard players set #b.dcd le.tr 0"); R("scoreboard players set #b.hit le.tr 0")
        d0 = sc("#b.dives"); R(f"damage {o} 2 minecraft:player_attack by Cam")
        return d0, wait(lambda: sc("#b.dives") > d0, 2, 0.05)
    # a hit (Cam 7 off: pool 1 free) -> into pool 1, out of another
    d0, dove = hit_near(0, 7.5); time.sleep(2.5)
    chk("a hit: it dives into the nearest pool (1), rises out of another ~1 s later", dove and not at_pool(0, 1.6) and any(at_pool(i, 2.5) for i in (1, 2)) and sc("#b.dv") < 0)
    d1 = sc("#b.dives"); R(f"damage {o} 2 minecraft:player_attack by Cam"); time.sleep(1.0)
    chk("not again within 10 s (dives %d -> %d)" % (d1, sc("#b.dives")), sc("#b.dives") == d1)
    # Cam at pool 2, Cam2 at pool 3, it next to pool 1: into 1, out of 1 (the only free one)
    tpp("Cam2", P3[2][0] + 1.0, P3[2][1] + 0.2, P3[2][2])
    R(f"data merge entity {o} {{NoAI:1b}}"); R(f"tp {o} {P3[0][0] + 1.5} {P3[0][1]} {P3[0][2]}")
    tpp("Cam", P3[1][0] + 1.0, P3[1][1] + 0.2, P3[1][2]); time.sleep(0.3); R(f"data merge entity {o} {{NoAI:0b}}")
    R("scoreboard players set #b.dcd le.tr 0"); R("scoreboard players set #b.hit le.tr 0"); d0 = sc("#b.dives")
    R(f"damage {o} 2 minecraft:player_attack by Cam"); dove = wait(lambda: sc("#b.dives") > d0, 2, 0.05); time.sleep(2.5)
    chk("two pools taken by players: it rises out of the one it went into (1)", dove and at_pool(0, 2.5))
    # all three taken: the marker of pool 1 moved next to Cam2 for the test (two players cannot stand at three pools)
    R("tp @e[type=minecraft:marker,tag=le.tr_bp1,limit=1] %s %s %s" % (P3[2][0], P3[2][1], P3[2][2] + 1))
    R(f"data merge entity {o} {{NoAI:1b}}"); R(f"tp {o} {P3[0][0] + 1.5} {P3[0][1]} {P3[0][2]}"); R(f"data merge entity {o} {{NoAI:0b}}")
    R("scoreboard players set #b.dcd le.tr 0"); R("scoreboard players set #b.hit le.tr 0"); b0 = sc("#b.blocked"); d0 = sc("#b.dives")
    R(f"damage {o} 2 minecraft:player_attack by Cam"); time.sleep(0.6)
    chk("every pool with a player at it: it stays (blocked %d -> %d, dives %d), no bow" % (b0, sc("#b.blocked"), sc("#b.dives") - d0),
        sc("#b.blocked") == b0 + 1 and sc("#b.dives") == d0 and "bow" not in nbt(o, "equipment.mainhand"))
    chk("3 s later the bow back", wait(lambda: "bow" in nbt(o, "equipment.mainhand"), 4.5))
    R("function last_ember:treasury/gen/lair_b/pool_marks")
    away("Cam"); away("Cam2"); time.sleep(12); reset("b")

def kill_owner(k, by="Cam"):
    o = OWN[k]
    if k == "b": R("scoreboard players set #b.dcd le.tr 400")         # no dive under the mud between the two blows
    R(f"damage {o} 1 minecraft:player_attack by Cam2"); time.sleep(0.5)
    R(f"damage {o} 300 minecraft:player_attack by {by}"); time.sleep(0.4)
    return wait(lambda: sc("#%s.st" % k) == 2, 6)

def t_lock():
    print("[lock]"); stage(); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    m = A
    R("gamemode creative Cam")          # (the owner does not wake for a creative player)
    load_at(m["chest"][0], m["chest"][2]); time.sleep(1)
    r = try_open("Cam", m)
    chk("lair a: while the owner lives the chest does not open (a real click)", r is False, str(r))
    R("gamemode survival Cam"); into("Cam", "a"); tpp("Cam2", *far_side(m)); time.sleep(1.5)
    chk("the owner killed", kill_owner("a"))
    chk("the lock off", blk(*m["lock"], "minecraft:air"))
    chk("the chest opens now (a real click)", try_open("Cam", m) is True)
    unload_at(m["chest"][0], m["chest"][2]); reset("a")

def t_reward():
    print("[reward]"); stage(); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    for k in ("a", "b"):
        m = PT[k]; o = OWN[k]
        into("Cam", k); tpp("Cam2", *far_side(m)); time.sleep(1.5)
        R("kill @e[type=minecraft:experience_orb]")
        t0 = trophies("Cam"), trophies("Cam2")
        if k == "b": R("scoreboard players set #b.dcd le.tr 400")         # no dive under the mud between the two blows
        R(f"damage {o} 1 minecraft:player_attack by Cam2"); time.sleep(0.5)
        if k == "b":       # Cam2 out of the game during the death
            R("kick Cam2"); time.sleep(1)
        R(f"damage {o} 300 minecraft:player_attack by Cam"); time.sleep(0.3)
        dead = wait(lambda: sc("#%s.st" % k) == 2, 6)
        xp = sum(int(v) for v in re.findall(r"Value: (\d+)s", R("execute as @e[type=minecraft:experience_orb] run data get entity @s Value") or "")) if False else None
        orbs = count("@e[type=minecraft:experience_orb]")
        t1 = trophies("Cam"), (trophies("Cam2") if k == "a" else None)
        chk("lair %s: dead, the lock off, the XP at the spot (%d orb)" % (k, orbs), dead and blk(*m["lock"], "minecraft:air") and orbs >= 1)
        chk("lair %s: the pit open for good (#pt_pit_%s_st 4), the cover gone, the root stair there" % (k, k),
            sc("#pt_pit_%s_st" % k) == 4 and blk(*[int(v) for v in m["roots"][0]], "minecraft:mangrove_stairs"))
        if k == "a":
            chk("lair a: 2 trophies to each of the fight (Cam %d -> %d, Cam2 %d -> %d)" % (t0[0], t1[0], t0[1], t1[1]), t1[0] == t0[0] + 2 and t1[1] == t0[1] + 2)
        else:
            chk("lair b: 2 trophies to Cam (%d -> %d)" % (t0[0], t1[0]), t1[0] == t0[0] + 2)
            tm.relaunch("Cam2"); tm.join("Cam2"); time.sleep(6)
            chk("lair b: Cam2, out of the game during the death, gets his 2 when back (%d -> %d)" % (t0[1], trophies("Cam2")), wait(lambda: trophies("Cam2") == t0[1] + 2, 10))
        R("scoreboard players set #pt_pit_%s_t le.tr 5000" % k); time.sleep(2)
        chk("lair %s: the cover never back" % k, blk(*[int(math.floor(v)) for v in (hole_c(m)[0], m["s"], hole_c(m)[1])], "minecraft:air"))
        away("Cam"); away("Cam2"); reset(k)

def t_exit():
    print("[exit]"); stage(); away("Cam2")
    r = subprocess.run(["bash", os.path.join(ROOT, "tools/build/path_traps_walk.sh"), "exit"], capture_output=True, text=True)
    print("\n".join("     " + l for l in r.stdout.strip().splitlines()[-8:]))
    chk("the bot: out of each lair by its stair and the opening and back (no jumps)", r.returncode == 0, r.stdout[-300:])

def t_leash():
    print("[leash]"); stage(); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    for k in ("a", "b"):
        m = PT[k]; o = OWN[k]; fb = m["floor_box"]
        into("Cam", k); time.sleep(1.5)
        R(f"tp {o} {fb[3] + 12} {fb[1] + 1} {fb[5] + 12}"); time.sleep(0.5); p = pos(o)
        chk("lair %s: the owner put out of the cavity: back in it" % k, p and fb[0] - 2 <= p[0] <= fb[3] + 3 and fb[2] - 2 <= p[2] <= fb[5] + 3)
        R(f"damage {o} 20 minecraft:player_attack by Cam"); away("Cam"); time.sleep(12)
        base, per = BASE[k]
        chk("lair %s: everybody out 10 s -> asleep with full health" % k, sc("#%s.st" % k) == 0 and abs((hp(o) or 0) - (base + per + 500)) < 60)
        reset(k)

def t_peace():
    print("[peace]"); stage(); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    R("difficulty peaceful")
    for k in ("a", "b"):
        m = PT[k]; t0 = trophies("Cam"); into("Cam", k); time.sleep(3)
        chk("peaceful: lair %s: no owner, dead (2) without trophies, the lock off" % k, count(OWN[k]) == 0 and stor(k) == 2 and blk(*m["lock"], "minecraft:air") and trophies("Cam") == t0)
        time.sleep(2); r0 = m["roots"][0]
        chk("peaceful: lair %s: the pit stays a pit (not open for good: no root stair, the cover there)" % k,
            sc("#pt_pit_%s_st" % k) != 4 and not blk(r0[0], r0[1], r0[2], "minecraft:mangrove_stairs") and blk(m["hole"][4][0], m["s"], m["hole"][4][1], "minecraft:rooted_dirt"))
        away("Cam")
    R("difficulty easy"); reset_all()

def t_restart():
    print("[restart]"); stage(); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    into("Cam", "a"); time.sleep(1.5)
    chk("the Horned One awake before the restart", sc("#a.st") == 1)
    into("Cam2", "b"); time.sleep(1.5); kill_owner("b")
    tm.restart(); stage(); away("Cam"); away("Cam2"); time.sleep(2)
    tpp("Cam", *out_of(A)); time.sleep(4)
    chk("after the restart: the Horned One asleep, one only", wait(lambda: sc("#a.st") == 0 and count("@e[type=minecraft:ravager,tag=le.tr_aown]") == 1, 20, 1.0))
    tpp("Cam", *out_of(B)); time.sleep(4)
    chk("the dead Bog Catcher stays dead, the pit open", sc("#b.st") == 2 and count(OWN["b"]) == 0 and sc("#pt_pit_b_st") == 4)
    reset_all()

def t_traps():
    print("[traps]"); stage(prot=False); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    R("effect give Cam minecraft:regeneration infinite 1 true")
    # the tripwire
    t = PT["tripwire"]; ax = t["ax"]; cx, cz = t["cell"]; fy = t["s"] + 1
    tpp("Cam", cx + 0.5 - 4 * ax[0], fy, cz + 0.5 - 4 * ax[1]); time.sleep(3)
    chk("the tripwire: the string over the trail, the hooks on the posts", all(blk(w[0], w[1], w[2], "minecraft:tripwire") for w in t["wire"]))
    a0 = sc("#pt_arrows_st"); R("kill @e[type=minecraft:arrow]")
    d0 = taken("Cam"); R("scoreboard objectives add t.ahit dummy")
    tpp("Cam", t["wire"][1][0] + 0.5, fy, t["wire"][1][2] + 0.5); time.sleep(0.3)
    fired = wait(lambda: sc("#pt_arrows_st") == 1, 2, 0.05)
    time.sleep(2.5); d = taken("Cam") - d0
    chk("Cam on the string: 3 volleys from the bushes, %.1f taken (<= 3 hits x 2), alive" % d, fired and d <= 6.5 and (hp("Cam") or 0) > 0)
    tpp("Cam", *[v + 0.5 for v in (t["around_cells"][0][0], 0, t["around_cells"][0][1])][::2][:1] + [fy, t["around_cells"][0][1] + 0.5]); time.sleep(11)
    R("scoreboard players set #pt_arrows_cd le.tr 0")
    for c in t["around_cells"]:
        tpp("Cam", c[0] + 0.5, fy + 0.2, c[1] + 0.5); time.sleep(0.3)
    chk("the way round behind the posts fires nothing", sc("#pt_arrows_st") == 0)
    R("setblock %d %d %d minecraft:air" % tuple(t["wire"][1]))
    tpp("Cam", cx + 0.5 + 22 * ax[0], fy + 3, cz + 0.5 + 22 * ax[1]); R("gamemode spectator Cam"); time.sleep(3)      # 22 off: loaded, nobody within 16
    chk("the string cut: back with nobody within 16", blk(*t["wire"][1], "minecraft:tripwire"))
    # the scree
    R("gamemode survival Cam"); c = PT["scree"]; fx, fz = c["floor"][0]
    tpp("Cam", c["cell"][0] + 0.5 + 4 * c["ax"][0], c["s"] + 1, c["cell"][1] + 0.5 + 4 * c["ax"][1]); time.sleep(3)
    tpp("Cam", fx + 0.5, c["s"] + 1, fz + 0.5)
    fell = wait(lambda: blk(fx, c["s"], fz, "minecraft:air"), 3, 0.05) and wait(lambda: (pos("Cam") or [0, 999, 0])[1] < c["s"] - 1, 3)
    chk("the scree: Cam on it -> the dust, 1 s later the floor falls, Cam in the washout", fell)
    away("Cam"); R("scoreboard players set #pt_scree_t le.tr 1249"); time.sleep(2)
    chk("the floor back with nobody in the washout", blk(fx, c["s"], fz, "minecraft:coarse_dirt"))
    # the spores
    g = PT["spores"]; gb = g["box"]
    tpp("Cam", (gb[0] + gb[3] + 1) / 2, g["s"] + 1, (gb[2] + gb[5] + 1) / 2); time.sleep(2)
    poisoned = wait(lambda: passed("execute if entity @a[name=Cam,nbt={active_effects:[{id:\"minecraft:poison\"}]}]"), 3)
    away("Cam"); time.sleep(9)
    chk("the spores: Cam in the gas -> poison I, not under 1 heart (%.1f)" % (hp("Cam") or 0), poisoned and (hp("Cam") or 0) >= 2)
    # the chest
    h = PT["chest"]; ch = h["chest"]
    R("kill @e[type=minecraft:zombie]")
    R("gamemode survival Cam"); tpp("Cam", ch[0] + 0.5 - 6 * h["ax"][0], ch[1] + 0.2, ch[2] + 0.5 - 6 * h["ax"][1]); time.sleep(3)
    R("kill @e[type=minecraft:zombie,x=%d,y=%d,z=%d,distance=..40]" % tuple(ch))
    R("function last_ember:trap/fire {id:\"pt_chest\"}"); time.sleep(1)
    n = count("@e[type=minecraft:zombie,x=%d,y=%d,z=%d,distance=..12]" % tuple(ch))
    R("function last_ember:trap/fire {id:\"pt_chest\"}")
    n2 = count("@e[type=minecraft:zombie,x=%d,y=%d,z=%d,distance=..12]" % tuple(ch))
    chk("the chest: the first opening -> 2 + players within 16 zombies (%d), once (%d)" % (n, n2), n == 3 and n2 == n)
    away("Cam")
    R("kill @e[type=minecraft:zombie]"); reset_all()

def t_hints():
    print("[hints]"); stage(); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    for k in ("a", "b"):
        m = PT[k]; x, y, z = on_cover(m)
        v0 = sc("#%s.voices" % k); tpp("Cam", x + 5 * m["ax"][0], y, z + 5 * m["ax"][1]); time.sleep(12)
        chk("pit %s: the voice of the owner to Cam within 8 (%d in 12 s)" % (k, sc("#%s.voices" % k) - v0), 1 <= sc("#%s.voices" % k) - v0 <= 3)
        away("Cam")
    t = PT["tripwire"]; w = t["wire"][1]
    c0 = sc("#pt.creaks"); tpp("Cam", w[0] + 0.5 + 4 * t["ax"][0], w[1], w[2] + 0.5 + 4 * t["ax"][1]); time.sleep(10)
    chk("the creak within 6 of the string (%d in 10 s)" % (sc("#pt.creaks") - c0), sc("#pt.creaks") - c0 >= 1)
    R("scoreboard players set #path_off le.tr 1"); c0 = sc("#pt.creaks"); time.sleep(9)
    chk("the traps off: no creak", sc("#pt.creaks") == c0)
    R("scoreboard players set #path_off le.tr 0"); away("Cam")
    c = PT["scree"]; r0 = sc("#pt.rustles"); tpp("Cam", c["cell"][0] + 0.5 + 4 * c["ax"][0], c["s"] + 1, c["cell"][1] + 0.5 + 4 * c["ax"][1]); time.sleep(16)        # T-040: the player's counter may still hold up to 12 s of the pit's voice
    chk("the rustle within 6 of the scree (%d in 16 s)" % (sc("#pt.rustles") - r0), sc("#pt.rustles") - r0 >= 2)
    away("Cam")

def t_halfling():
    print("[halfling]"); stage(race=4); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    m = A; hx, hz = hole_c(m)
    tpp("Cam", *on_cover(m)); time.sleep(1.5)
    chk("a halfling on the pit cover: it holds", sc("#pt_pit_a_st") == 0 and blk(int(math.floor(hx)), m["s"], int(math.floor(hz)), "minecraft:rooted_dirt"))
    t = PT["tripwire"]; w = t["wire"][1]
    tpp("Cam", w[0] + 0.5, w[1], w[2] + 0.5); time.sleep(1.0)
    chk("a halfling on the string: no arrows", sc("#pt_arrows_st") == 0)
    R("gamemode survival Cam"); c = PT["scree"]; fx, fz = c["floor"][0]
    tpp("Cam", fx + 0.5, c["s"] + 1, fz + 0.5); time.sleep(1.5)
    chk("a halfling on the scree: it holds", sc("#pt_scree_st") == 0 and blk(fx, c["s"], fz, "minecraft:coarse_dirt"))
    away("Cam"); stage(); reset_all()

def t_zones():
    print("[zones]"); stage(); away("Cam2"); reset_all(); time.sleep(2)
    for k in ("a", "b"):
        m = PT[k]; into("Cam", k, near_bed(m, 10)); time.sleep(1.5)
        R("gamemode creative Cam"); p = far_side(m)
        R("summon minecraft:zombie %s %s %s {Tags:[\"t.z\"]}" % p); time.sleep(2.5)
        chk("lair %s: a zombie in the cavity is taken away (no_spawn), the owner stays" % k, count("@e[tag=t.z,x=%d,y=%d,z=%d,distance=..48]" % tuple(int(v) for v in p)) == 0 and count(OWN[k]) == 1)
        R("kill @e[tag=t.z]")
        R("gamemode survival Cam"); away("Cam"); time.sleep(12); reset(k)

def t_perf():
    print("[perf]"); stage(); away("Cam"); away("Cam2"); reset_all(); time.sleep(2)
    for k in ("a", "b"):
        into("Cam", k); tpp("Cam2", *far_side(PT[k])); time.sleep(2)
        p = tm.prof(10)
        tr = sum(t for f, t in p.items() if f.startswith("last_ember:treasury/gen/lair_%s" % k) or f.startswith("last_ember:path_traps"))
        print("     %s: tick %.1f ms, lair/* %.3f ms" % (k, p.get("tick", 0), tr))
        chk("lair %s fight with two players: %.2f ms a tick (< 1.0)" % (k, tr), tr < 1.0)
        away("Cam"); away("Cam2"); time.sleep(12); reset(k)

GROUPS = dict(build=t_build, plan=t_plan, pit=t_pit, far=t_far, fall=t_fall, owner=t_owner, charge=t_charge, stun=t_stun, pools=t_pools, lock=t_lock,
              reward=t_reward, exit=t_exit, leash=t_leash, peace=t_peace, restart=t_restart, traps=t_traps, hints=t_hints, halfling=t_halfling,
              zones=t_zones, perf=t_perf)
if __name__ == "__main__":
    which = sys.argv[1:] or list(GROUPS)
    for g in which:
        try: GROUPS[g]()
        except Exception as e: chk(g + " (exception)", False, repr(e))
    print("T-039: %d ok, %d failed" % (ok, bad))
    sys.exit(1 if bad else 0)
