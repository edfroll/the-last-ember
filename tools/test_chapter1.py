#!/usr/bin/env python3
"""T-040: chapter I from the start to the end on one world (the archive + redo, tools/build/rebuild.sh --start-only), clients Cam (the
Bearer of the Ember) and Cam2.
  fresh    every place of R1 reset, #chapters 0, tier 0, no key found, the west pass shut, the region not faded
  keys     the four keys by the real mechanics of their places, each by the function the player calls (a real click / the player's trigger);
           the preparation is hastened only by the places' own admin functions:
             Thread  - the pedestal of the sanctum (a real click on its click box), the exit opens, the guards wake
             Tear    - garden/sleep_now (the hearts), then the pedestal in the orangery (a real click)
             Crown   - the vial (the quest item, by the place's give), the talk with the Mother (real clicks on her cauldron), the give
                       button = the player's own `trigger le.fgive set 1` -> fens/choose
             Signet  - the King's fight started for real (Cam at the threshold), his health set to the last blow, a hit by Cam -> death,
                       the Signet on the reliquary pedestal (a real click)
           the Call of the Ember (altar/gen/call_target as the Bearer) before each key: the nearest key not yet found; after all four: Altar I
  altar    the keys moved into the hand from the inventory (no new key is given), real clicks on the four pedestals; Cam2 has left the game
           (kicked) before the event; the Bearer near -> the event -> #chapters 1, tier 1 at Cam; Cam2 joins again -> tier 1
  fade     bonfires 2 3 4 5 7 8 9 out (6, 10 nofade), the biome tiles of the fade, the Cemetery and the Lake faded (#faded), the Advisor
           speaks «после главы I», the west pass opened by the hook (gate/open never called by the test), #open_r2 = 1
  pass     the walk bot (Cam) over w_rubble (T-023: the Circle -> the ravine -> the pass trail -> through the rubble of the pass)
  restart  a server restart: the state is kept (chapters, gate, faded bonfires, keys for good), no duplicate entities of the places
Usage: python3 tools/test_chapter1.py [fresh keys altar fade pass restart]   (all by default, in this order; a later part needs the earlier)
The output is long: write it to a file (server/debug/test_chapter1.log)."""
import importlib.util, json, math, os, re, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon"); tc = load("test_class")
R = rc.run
ok = bad = 0
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def passed(cmd): return "passed" in R(cmd)
def score(n, o): return tc.score(n, o)
def wait(cond, t=10.0, step=0.3):
    t0 = time.time()
    while time.time() - t0 < t:
        if cond(): return True
        time.sleep(step)
    return cond()
def count(sel):
    m = re.search(r"Count: (\d+)", R(f"execute if entity {sel}")); return int(m.group(1)) if m else 0
def pos(sel):
    v = re.findall(r"(-?\d+\.?\d*)d", R(f"data get entity {sel} Pos")); return [float(x) for x in v] if len(v) == 3 else None
def sto(path): return R(f"data get storage last_ember:{path}")
def look_at(p, x, y, z): R(f"execute as {p} at @s anchored eyes run tp @s ~ ~ ~ facing {x} {y} {z}")
def loaded(x, z): return passed(f"execute if loaded {x} 64 {z}")
def go(p, x, y, z, settle=2.6):
    """a far tp: wait until the chunks there are loaded and the client is there (lesson T-033..T-039: >= 2.5 s)"""
    R(f"tp {p} {x} {y} {z}"); time.sleep(settle); wait(lambda: loaded(math.floor(x), math.floor(z)), 20, 0.5)

def jl(n): return json.load(open(os.path.join(ROOT, f"server/build/r1/{n}.json")))
KEYS = ("thread_labyrinth", "tear_creaker", "crown_witches", "signet_king")
SRC = {}
for ln in open(os.path.join(ROOT, "altars/keys.txt")):
    f = ln.split("#")[0].split()
    if len(f) >= 3 and f[1] == "1" and f[2] != "-": SRC[f[0]] = tuple(int(v) for v in f[2].split(",")[:3])
CX, AY, CZ = -420, 111, -180                     # Altar I (altars/altars.txt)
PEDS = {}
for ln in open(os.path.join(ROOT, "altars/altars.txt")):
    f = ln.split("#")[0].split()
    if len(f) == 5 and f[0] == "ped": PEDS[f[4]] = (int(f[1]), int(f[2]), int(f[3]))
FADED = (2, 3, 4, 5, 7, 8, 9); KEPT = (6, 10)
PLACES_RESET = ["maze/reset", "garden/reset", "fens/reset", "cemetery/reset", "castle/reset", "grove/reset", "heather/reset", "spiders/reset",
                "mines/reset", "swords/reset", "bands/reset", "junk/reset", "path_traps/on"]

BOXES = {"path_traps": ["path_traps_a", "path_traps_b", "path_traps_chest", "path_traps_scree", "path_traps_spores", "path_traps_tripwire"],
         "bands": ["camp_1", "camp_2", "camp_3", "mill"], "junk": ["hollow_oak"], "swords": []}          # else the place's own name
def rects(name):
    """the chunks of the boxes of a place's steps (server/cache/snap/<box>/box.json, tools/world_cache.py) in forceload rectangles <= 15 x 15"""
    out = []
    for n in BOXES.get(name, [name]):
        f = os.path.join(ROOT, "server/cache/snap", n, "box.json")
        if not os.path.exists(f): continue
        x1, z1, x2, z2 = json.load(open(f))["box"]
        for x in range(x1 >> 4, (x2 >> 4) + 1, 15):
            for z in range(z1 >> 4, (z2 >> 4) + 1, 15):
                out.append((x * 16, z * 16, min(x + 14, x2 >> 4) * 16 + 15, min(z + 14, z2 >> 4) * 16 + 15))
    return out
class held:
    """the place loaded while its admin functions run: a reset kills only the loaded entities, but a summon lands in an unloaded chunk too -
    a reset from afar left the old ones beside the new"""
    def __init__(self, name): self.r = rects(name)
    def __enter__(self):
        for q in self.r: R("forceload add %d %d %d %d" % q)
        for q in self.r: wait(lambda: loaded(q[0], q[1]) and loaded(q[2], q[3]), 30, 0.3)
        time.sleep(2.0 if self.r else 0)                                             # the entities of a chunk load later than its blocks
    def __exit__(self, *a):
        time.sleep(0.5)
        for q in self.r: R("forceload remove %d %d %d %d" % q)
def doubles():
    """in the saved world: things of the places (le. tags, no mobs that walk) of one kind with the same tags at one point (not what lies on the ground: two drops can lie together)"""
    import collections
    sys.path.insert(0, os.path.join(ROOT, "tools")); import entity_census as E
    R("save-all flush"); time.sleep(3)
    d = os.path.join(ROOT, "server/world/dimensions/minecraft/overworld/entities"); c = collections.Counter()
    def walk(e):
        t = tuple(sorted(str(v) for v in e.get("Tags") or [] if str(v).startswith("le.")))
        if t and "Pos" in e and str(e.get("id")) != "minecraft:item": c[(str(e.get("id")), t, tuple(round(float(v), 1) for v in e["Pos"]), str(e.get("ItemRotation")) + str((e.get("transformation") or {}).get("translation", "")))] += 1          # (T-053: an oar is two displays at one point)
        for q in e.get("Passengers") or []: walk(q)
    for f in sorted(os.listdir(d)):
        for ch in E.chunks(os.path.join(d, f)):
            for e in ch.get("Entities") or []: walk(e)
    return {k: n for k, n in c.items() if n > 1}

def ensure_clients(two=True):
    l = R("list")
    if re.search(r"\bCam(?!2)\b", l) and ("Cam2" in l or not two): return
    if not re.search(r"\bCam(?!2)\b", l):
        subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py > server/client.out 2>&1", shell=True)
        wait(lambda: re.search(r"\bCam(?!2)\b", R("list")) is not None, 150, 3)
    if two and "Cam2" not in R("list"): start_cam2()
    time.sleep(5)
def start_cam2():
    subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py --name Cam2 --dir server/client2 --mem 1500M --size 640x360 > server/client2.out 2>&1", shell=True)
    return wait(lambda: "Cam2" in R("list"), 150, 3)
def kill_cam2():
    R("kick Cam2"); time.sleep(2.0)
    for d in os.listdir("/proc"):                      # the kicked client stays on its menu: close it
        try:
            if d.isdigit() and "--username\0Cam2\0" in open(f"/proc/{d}/cmdline").read(): os.kill(int(d), 15)
        except OSError: pass
    return wait(lambda: "Cam2" not in R("list"), 10, 0.5)

def has_key(p, k): return passed(f"execute if items entity {p} container.* minecraft:ominous_trial_key[minecraft:custom_data~{{le_key:\"{k}\"}}]")
def key_slot(p, k):
    for s in range(36):
        if passed(f"execute if items entity {p} container.{s} *[minecraft:custom_data~{{le_key:\"{k}\"}}]"): return s
    return None
def to_hand(p, k):
    """the key the player has into his main hand (moved, not given: lesson of the task - no key from an admin give)"""
    s = key_slot(p, k)
    if s is None: return False
    sel = int(re.search(r"(-?\d+)", R(f"data get entity {p} SelectedItemSlot").split(":")[-1]).group(1))
    if s == sel: return True
    if passed(f"execute if items entity {p} weapon.mainhand *"):          # the hand is not empty: what it holds goes to a free slot first
        free = next((q for q in range(9, 36) if not passed(f"execute if items entity {p} container.{q} *")), None)
        if free is None: return False
        R(f"item replace entity {p} container.{free} from entity {p} weapon.mainhand")
    R(f"item replace entity {p} weapon.mainhand from entity {p} container.{s}"); R(f"item replace entity {p} container.{s} with minecraft:air")
    return passed(f"execute if items entity {p} weapon.mainhand *[minecraft:custom_data~{{le_key:\"{k}\"}}]")

def call():
    """the Call as the Bearer (Cam): the target of the sparks"""
    R("scoreboard players set #cur le.alt 1"); R("scoreboard players set #tx le.alt 0"); R("scoreboard players set #tz le.alt 0")
    R("execute as Cam at @s run function last_ember:altar/gen/call_target")
    return score("#tx", "le.alt"), score("#tz", "le.alt")
def expect_call(found):
    p = pos("Cam"); left = [k for k in KEYS if k not in found]
    if not left: return (CX, CZ)
    k = min(left, key=lambda k: (SRC[k][0] - math.floor(p[0])) ** 2 + (SRC[k][2] - math.floor(p[2])) ** 2)
    return SRC[k][0], SRC[k][2]
FOUND = []
def check_call(where):
    c = call(); e = expect_call(FOUND)
    chk(f"the Call ({where}) leads to %s %s" % ("Altar I" if len(FOUND) == 4 else "the nearest key not found", e), c == e, (c, e, FOUND))

def safe(p):
    R(f"gamemode survival {p}"); R(f"effect give {p} minecraft:resistance infinite 4 true"); R(f"effect give {p} minecraft:saturation infinite 1 true")
    R(f"effect give {p} minecraft:regeneration infinite 2 true"); R(f"effect give {p} minecraft:water_breathing infinite 0 true")
    R(f"execute as {p} run function last_ember:sleep/set_awake {{ticks:0}}")

# ---------------------------------------------------------------------------------------------------------------- fresh
def t_fresh():
    print("[a fresh chapter I]"); ensure_clients()
    R("weather clear 100000"); R("time set noon"); R("gamerule advance_time false"); R("difficulty easy")
    for p in ("Cam", "Cam2"):
        tc.setc(1, 1, 0, p); safe(p); R(f"clear {p}")                               # a people and a class, tier 0 (without a class the tier is not kept)
    go("Cam", 0.5, 101, 20.5); R("tp Cam2 2.5 101 20.5")
    with held("weepers"): R("function last_ember:altar/reset {chapter:1}")
    R("function last_ember:altar/set_chapters {n:0}"); R("scoreboard players set #tiersync le.alt 1")
    for k in KEYS: R(f"data modify storage last_ember:keys k.{k} merge value {{got:0b,st:0}}")
    for f in PLACES_RESET:
        if os.path.exists(os.path.join(ROOT, "datapack/data/last_ember/function/%s.mcfunction" % f)):
            with held(f.split("/")[0]): R(f"function last_ember:{f}")
        else: print("     (no %s)" % f)
    R("function last_ember:region/gen/unfade_r1"); R('function last_ember:gate/close {id:"west_pass"}')
    for n in FADED + KEPT: R(f"data modify storage last_ember:bonfires by.b{n} merge value {{state:1}}")   # as if lit on the way
    for p in ("Cam", "Cam2"): R(f"tag {p} remove le.carrier"); R(f"clear {p} minecraft:trial_key")
    R("data remove storage last_ember:ember carrier"); R("execute as Cam run function last_ember:ember/give_to_me")
    time.sleep(2.5)
    chk("#chapters 0, tier 0 at both", score("#chapters", "le.alt") == 0 and score("Cam", "le.tier") == 0 and score("Cam2", "le.tier") == 0,
        (score("#chapters", "le.alt"), score("Cam", "le.tier"), score("Cam2", "le.tier")))
    chk("no key of chapter I found (got 0b), none in an inventory", all("got: 0b" in sto(f"keys k.{k}") for k in KEYS) and not any(has_key(p, k) for p in ("Cam", "Cam2") for k in KEYS))
    chk("the west pass shut, #open_r2 0, the region not faded", score("#gate_west_pass", "le.gate") == 0 and score("#open_r2", "le.gate") == 0 and score("#fade_r1", "le.alt") != 1,
        (score("#gate_west_pass", "le.gate"), score("#open_r2", "le.gate"), score("#fade_r1", "le.alt")))
    chk("Cam is the Bearer", "le.carrier" in R("tag Cam list"))
    check_call("from the Refuge")

# ---------------------------------------------------------------------------------------------------------------- keys
def take_thread():
    print("  -- the Thread of the Labyrinth")
    M = jl("maze"); G = M["G"]; Y = G + 1; SX, SZ = -150, -430; kx, ky, kz = M["key"]
    go("Cam", SX, Y, SZ + 3); R(f"tp Cam2 {SX + 2} {Y} {SZ + 4}"); time.sleep(1.5)        # the sanctum's centre is a block corner (2 x 2 pedestal)
    check_call("in the sanctum, before the key")
    chk("the Thread on its pedestal", score("#key", "le.mz") == 1 and count("@e[type=minecraft:interaction,tag=le.mzkey]") == 1, score("#key", "le.mz"))
    for _ in range(4):
        tc.face("Cam", SX, Y, SZ + 2.6, SX, ky - 0.2, SZ); time.sleep(0.4); tc.act("Cam", "!use"); time.sleep(0.8)
        if has_key("Cam", "thread_labyrinth"): break
    chk("a real click: the Thread at Cam, the pedestal empty, got 1b", has_key("Cam", "thread_labyrinth") and score("#key", "le.mz") == 2 and "got: 1b" in sto("keys k.thread_labyrinth"))
    chk("the secret exit opens", wait(lambda: score("#exit", "le.mz") == 1, 3), score("#exit", "le.mz"))
    FOUND.append("thread_labyrinth")
    R("tp Cam -149.5 112 -364.5"); R("tp Cam2 -147.5 112 -364.5"); time.sleep(2)     # away: the guards back to stone

def take_tear():
    print("  -- the Tear of the Creaking")
    M = jl("garden"); kx, ky, kz = M["key"]
    go("Cam", kx + 0.5, ky, kz + 2.5); R(f"tp Cam2 {kx + 2.5} {ky} {kz + 3.5}"); time.sleep(1.5)
    check_call("in the orangery, before the key")
    R("function last_ember:garden/sleep_now"); time.sleep(1.5)
    chk("the garden asleep (garden/sleep_now: the preparation)", score("#asleep", "le.gd") == 1)
    for _ in range(4):
        R(f"tp Cam {kx + 0.5} {ky} {kz + 2.5}"); look_at("Cam", kx + 0.5, ky + 0.5, kz + 0.5); time.sleep(0.4); tc.act("Cam", "!use"); time.sleep(1.0)
        if has_key("Cam", "tear_creaker"): break
    chk("a real click: the Tear at Cam, got 1b, the pedestal empty", has_key("Cam", "tear_creaker") and "got: 1b" in sto("keys k.tear_creaker") and count("@e[tag=le.gdkey]") == 0)
    FOUND.append("tear_creaker")

def take_crown():
    print("  -- the Crown of the Three Witches")
    T = load("test_fens")
    T.stage(); time.sleep(1)
    check_call("in the hut, before the choice")
    T.vial("Cam"); R("scoreboard players set #vs le.fn 2")                           # the vial found (the quest item of the place)
    T.talk("Cam", 1); T.talk("Cam", 1)                                               # the introduction, then the talk
    T.give_btn("Cam", 1)                                                              # the button = the player's own trigger
    chk("the Mother takes the vial: the choice 1, the Crown at Cam, got 1b", score("#choice", "le.fn") == 1 and has_key("Cam", "crown_witches") and "got: 1b" in sto("keys k.crown_witches"),
        (score("#choice", "le.fn"), sto("keys k.crown_witches")))
    T.unstage(); FOUND.append("crown_witches")

def take_signet():
    print("  -- the Signet of the Sleeping King")
    T = load("test_castle_keep"); K = T.K
    for c in T.FL: R(c)
    R("difficulty normal")
    for p in ("Cam", "Cam2"): R(f"tag {p} add le.cpass"); R(f"tp {p} {T.OUT1[0]} {T.OUT1[1]} {T.OUT1[2]} -90 0")
    time.sleep(3)
    check_call("in the castle, before the King")
    R("gamemode spectator Cam2"); R("tp Cam2 428.5 260 67.5")
    for p in ("Cam",): R(f"tp {p} {T.IN1[0]} {T.IN1[1]} {T.IN1[2]} -90 0")
    chk("the King wakes at the threshold and fights", wait(lambda: T.sc("#king") == 2, 6), T.sc("#king"))
    R(f"data modify entity {T.KING} Health set value 500.5f"); R(f"damage {T.KING} 2 minecraft:player_attack by Cam")
    chk("the last blow by Cam: the King dies and is laid to rest", wait(lambda: T.sc("#king") == 6, 8), T.sc("#king"))
    pd = K["pedestal"]
    chk("the Signet on the reliquary pedestal", wait(lambda: count("@e[type=minecraft:interaction,tag=le.cskey]") == 1, 4))
    for _ in range(4):
        R(f"tp Cam {pd[0] - 1.6} {pd[1] - 1} {pd[2]} -90 30"); time.sleep(1); tc.act("Cam", "!use"); time.sleep(1)
        if has_key("Cam", "signet_king"): break
    chk("a real click: the Signet at Cam, got 1b", has_key("Cam", "signet_king") and "got: 1b" in sto("keys k.signet_king"))
    FOUND.append("signet_king")
    R("gamemode survival Cam2"); R("difficulty easy")

def t_keys():
    print("[the four keys]")
    FOUND.clear()
    for k in KEYS:
        if "got: 1b" in sto(f"keys k.{k}"): FOUND.append(k)
    order = {"thread_labyrinth": take_thread, "tear_creaker": take_tear, "crown_witches": take_crown, "signet_king": take_signet}
    for k in KEYS:
        if k not in FOUND: order[k]()
    go("Cam", -415.5, AY, -160.5); R("tp Cam2 -413.5 111 -160.5"); time.sleep(1)
    check_call("near the Circle with all four keys")
    chk("Cam carries the four keys", all(has_key("Cam", k) for k in KEYS), [has_key("Cam", k) for k in KEYS])

# ---------------------------------------------------------------------------------------------------------------- altar
def ped_click(p, k):
    px, py, pz = PEDS[k]; dx, dz = px - CX, pz - CZ; L = math.hypot(dx, dz); sx, sz = px + 0.5 + dx / L * 2.6, pz + 0.5 + dz / L * 2.6
    tc.face(p, sx, AY, sz, px + 0.5, AY + 0.7, pz + 0.5); time.sleep(0.35); tc.act(p, "!use"); time.sleep(0.6)
def t_altar():
    print("[Altar I]")
    R("scoreboard players set #tiersync le.alt 1")                                   # test_class.setc of the places' tests switches it off
    R(f"forceload add {CX - 32} {CZ - 32} {CX + 32} {CZ + 32}"); R("forceload add -680 -210 -630 -170")   # the gate template of the west pass
    go("Cam", CX + 6.5, AY, CZ + 12.5); R(f"tp Cam2 {CX + 8.5} {AY} {CZ + 12.5}"); time.sleep(1.5)
    R("tp Cam %s 120 %s" % (CX + 20.5, CZ + 30.5)); time.sleep(0.5)                  # the Bearer away (> 10) while the keys go in
    print("     Cam2 leaves the game (kicked) before the event: the late joiner"); kill_cam2()
    R(f"tp Cam {CX + 7.5} {AY} {CZ + 8.5}"); time.sleep(0.5)
    for k in KEYS:
        if "st: 1" in sto(f"keys k.{k}"): continue
        to_hand("Cam", k); ped_click("Cam", k)
        if "st: 1" not in sto(f"keys k.{k}"): to_hand("Cam", k); ped_click("Cam", k)
    fill = score("#fill_weepers", "le.alt")
    chk("four real clicks: four keys on their pedestals (moved from the inventory, never given)", fill == 4, (fill, [sto(f"keys k.{k}.st") for k in KEYS]))
    chk("the Bearer farther than 10 (at the last pedestal): no event yet", "ev: -1" in sto("altars a.weepers"))
    R(f"tp Cam {CX + 4.5} {AY} {CZ + 6.5}"); t0 = time.time()                       # the Bearer steps up to the altar
    chk("the Bearer within 10: the event", wait(lambda: "ev: -1" not in sto("altars a.weepers"), 4), sto("altars a.weepers"))
    chk("the event ends: done, #chapters 1", wait(lambda: "done: 1b" in sto("altars a.weepers"), 25) and score("#chapters", "le.alt") == 1,
        (sto("altars a.weepers"), score("#chapters", "le.alt")))
    print("     the event took %.1f s" % (time.time() - t0)); time.sleep(1.5)
    chk("tier 1 at Cam", wait(lambda: score("Cam", "le.tier") == 1, 3), score("Cam", "le.tier"))
    chk("the keys stay on the altar for good (st 2)", all("st: 2" in sto(f"keys k.{k}") for k in KEYS))
    chk("the Ember has its first property (Свет)", "Свет" in R("data get entity Cam Inventory"))
    print("     Cam2 joins again"); start_cam2(); time.sleep(4); safe("Cam2"); R(f"tp Cam2 {CX + 8.5} {AY} {CZ + 12.5}")
    chk("Cam2 who joined later: tier 1 too (altar/tier_sync)", wait(lambda: score("Cam2", "le.tier") == 1, 6), score("Cam2", "le.tier"))
    R(f"forceload remove {CX - 32} {CZ - 32} {CX + 32} {CZ + 32}"); R("forceload remove -680 -210 -630 -170")

# ---------------------------------------------------------------------------------------------------------------- fade
def t_fade():
    print("[the fade of R1]")
    st = {n: sto(f"bonfires by.b{n}") for n in FADED + KEPT}
    chk("bonfires 2 3 4 5 7 8 9: out (state 0, faded)", all("state: 0" in st[n] and "faded: 1b" in st[n] for n in FADED), {n: st[n][-90:] for n in FADED})
    chk("bonfires 6 and 10 (nofade): not faded", all("faded: 1b" not in st[n] for n in KEPT))
    chk("the fade flag of R1, the biome fade under way", score("#fade_r1", "le.alt") == 1 and score("#fade_chapter1", "le.bio") is not None)
    chk("the west pass open by the hook (the test never calls gate/open): #gate_west_pass 1, #open_r2 1",
        score("#gate_west_pass", "le.gate") == 1 and score("#open_r2", "le.gate") == 1, (score("#gate_west_pass", "le.gate"), score("#open_r2", "le.gate")))
    chk("the Cemetery and the Lake faded (#faded le.cem / le.cas)", score("#faded", "le.cem") == 1 and score("#faded", "le.cas") == 1, (score("#faded", "le.cem"), score("#faded", "le.cas")))
    # the cemetery in its faded look (loaded): the candles of the graves are soul lanterns; bonfire 2 built unlit
    CM = jl("cemetery")
    go("Cam", 200.5, 140, 470.5); R("tp Cam2 202.5 140 470.5"); time.sleep(4)
    chk("the cemetery: the grave candles are soul lanterns", wait(lambda: all(passed("execute if block %d %d %d minecraft:soul_lantern" % tuple(g["candle"])) for g in CM["graves"]), 6))
    chk("the biome tile there is faded (barrows_faded)", wait(lambda: passed("execute if biome 140 120 450 last_ember:barrows_faded"), 8))
    go("Cam", 118.5, 200, 448.5); time.sleep(2)
    chk("bonfire 2 built unlit when its chunk loaded", wait(lambda: "lv: 0b" in sto("bonfires by.b2"), 8) and passed("execute if block 118 192 448 minecraft:campfire[lit=false]"))
    # the lake: mud and shallow water
    CS = jl("castle"); W = int(CS["checks"]["W"])
    go("Cam", 390.5, W + 30, -20.5); time.sleep(3)
    chk("the Lake faded: mud under W-1 at (384, -10)", wait(lambda: passed(f"execute if block 384 {W - 2} -10 minecraft:mud") and not passed(f"execute if block 384 {W - 3} -10 minecraft:water"), 8))
    # the Advisor after the chapter
    GM = jl("grove"); PT = GM["advisor_points"]; Lg = GM["L"]
    go("Cam", -404.5, 137, 75.5); R("tp Cam2 -402.5 137 75.5"); time.sleep(3)
    a = PT["day"]
    chk("the Advisor back in the grove (day point)", wait(lambda: (lambda q: q is not None and math.dist(q, a[:3]) <= 1.2)(pos("@e[type=minecraft:mannequin,tag=le.advisor,limit=1]")), 10),
        pos("@e[type=minecraft:mannequin,tag=le.advisor,limit=1]"))
    R(f"tp Cam {a[0] + 2} {Lg + 1} {a[2] + 1}"); R("scoreboard players enable Cam le.atrig"); R("execute as Cam run trigger le.atrig set 1"); time.sleep(0.8)
    chk("the Advisor speaks «после главы I» (window 4)", score("Cam", "le.awin") == 4, score("Cam", "le.awin"))
    R("tp Cam2 -402.5 137 75.5")

# ---------------------------------------------------------------------------------------------------------------- pass
def t_pass():
    print("[through the west pass: the walk bot over w_rubble]")
    subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/weepers_routes.py")], capture_output=True)
    R("tp Cam2 -402.5 137 75.5")
    R("function last_ember:path_traps/off")
    out = subprocess.run([sys.executable, os.path.join(ROOT, "tools/walkbot.py"), os.path.join(ROOT, "server/build/walk/w_rubble.json"), "--clear",
                          "--out", os.path.join(ROOT, "server/build/walk/ch1_w_rubble")], capture_output=True, text=True).stdout
    R("function last_ember:path_traps/on")
    end = [l for l in out.splitlines() if "PROBLEM" in l or "END" in l]
    print("     " + "\n     ".join(end))
    chk("w_rubble after the event: through the rubble, 0 problems", any("problems: 0" in l for l in end), end[-3:])

# ---------------------------------------------------------------------------------------------------------------- restart
def counts():
    """the entities of the places that must stay single (after their chunks are loaded)"""
    return dict(advisor=count("@e[type=minecraft:mannequin,tag=le.advisor]"), peds=count("@e[type=minecraft:interaction,tag=le.ped]"),
                hearth=count("@e[type=minecraft:interaction,tag=le.hearth]"), traders=count("@e[tag=le.trader]"), npc=count("@e[tag=le.npc]"))
def t_restart():
    print("[a restart after the event]")
    spots = [(-420, -180), (-404, 72), (118, 448), (-390, 336), (0, 0)]
    fl = ["forceload add %d %d %d %d" % (x - 16, z - 16, x + 16, z + 16) for x, z in spots]
    for c in fl: R(c)
    for p in ("Cam", "Cam2"): R(f"tp {p} 0.5 101 20.5")                              # the players where they will be again after the restart
    time.sleep(8); c0 = counts(); print("     before:", c0)
    subprocess.run([os.path.join(ROOT, "tools/server.sh"), "stop"], capture_output=True); time.sleep(8)
    subprocess.run("pkill -f net.minecraft.client.main.Main", shell=True); time.sleep(2)
    subprocess.Popen(f"cd {ROOT} && tools/server.sh start > server/console.out 2>&1", shell=True)
    for _ in range(90):
        time.sleep(2)
        try:
            if "players online" in R("list"): break
        except Exception: pass
    ensure_clients()
    for p in ("Cam", "Cam2"): R(f"tp {p} 0.5 101 20.5")
    time.sleep(8); c1 = counts(); print("     after: ", c1)
    chk("after the restart: #chapters 1, the altar done", score("#chapters", "le.alt") == 1 and "done: 1b" in sto("altars a.weepers"))
    chk("... the west pass open, #open_r2 1", score("#gate_west_pass", "le.gate") == 1 and score("#open_r2", "le.gate") == 1)
    chk("... the faded bonfires stay out", all("state: 0" in sto(f"bonfires by.b{n}") for n in FADED))
    chk("... the keys stay on the altar (st 2)", all("st: 2" in sto(f"keys k.{k}") for k in KEYS))
    chk("... no duplicate entities of the places (the same counts with the same chunks loaded)", c1 == c0, (c0, c1))
    for c in fl: R(c.replace("add", "remove"))
    dd = doubles()
    for k in dd:          # a double of an older generation (its place put it again when the entities came later than the blocks) goes within a second when a player is there
        x, y, z = k[2]; print("     a double in the saved world:", k[0], k[1], k[2], "-> Cam goes there"); R("gamemode spectator Cam"); R(f"tp Cam {x} {y + 1} {z}"); time.sleep(12)
    if dd: R("gamemode survival Cam"); dd = doubles()
    chk("... no doubles of the places' entities anywhere in the saved world, or gone when a player comes (one kind, the same tags, one point)", not dd, list(dd.items())[:6])
    chk("... both players back: tier 1", wait(lambda: score("Cam", "le.tier") == 1 and score("Cam2", "le.tier") == 1, 10), (score("Cam", "le.tier"), score("Cam2", "le.tier")))

if __name__ == "__main__":
    want = sys.argv[1:] or ["fresh", "keys", "altar", "fade", "pass", "restart"]
    for w in want: globals()["t_" + w]()
    print(f"\n{ok} ok, {bad} failed"); sys.exit(1 if bad else 0)
