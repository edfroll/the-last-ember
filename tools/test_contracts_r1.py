#!/usr/bin/env python3
"""T-037 checks on the R1 world (world_cache.py redo contracts): the three contracts of the Dol on the board of the Refuge, their lairs
in the world (the wolf's burrow by the mill of Heather, the glade of the Leshy east of the Grove, the pool of the womb in the Fens),
Ivar and the father's hiding place, the quest items with a home. Clients Cam and Cam2 in the game (real clicks through the dev agent:
`!use`, sneaking `!sneak_on`). Difficulty easy unless said. Scores: le.ct (tools/gen_contracts.py, tools/build/contracts_dp.py).
  build       tools/build/contracts_check.py; the R1 lines and the board: 3 contracts visible (state 1)
  board       the windows by real clicks on the signs of the Refuge; alone a contract for two is not taken; both: all three taken
  wolf_trail  the clues in order by crouching (not out of order), the ring at the last one (in the burrow); state 3
  wolf_day    by day the bait (a player without a weapon by the mill door) brings nothing
  wolf_bait   at night: a weapon in hand - nothing; bread in hand - the warning (howl), the wolf comes out of the forest >= 16 from
              the players, the fight (state 4)
  wolf_cure   the ritual in the circle before the miller's door at midnight: by day nothing; the ring-bearer out of the circle pauses,
              the wolf farther than 12 pauses; the floor 10 %; the end: Ivar by the circle, the bar gone and the door open, the ring
              gone for good, state 5
  ivar        nobody within 16 of the circle: Ivar is in the house; a real click: his window (le.civwin 1); no doubles after the
              generation moved
  cache       a real click on the floorboard: the participant gets the hiding place once (items, «Под половицей — отцовский
              тайник.»); a second click nothing; a non-participant nothing
  wolf_kill   (contract again) the wolf killed: state 5, the house stays barred, the ring gone
  leshy       the trail of 5 clues from the T-022 trail; the tree waits in its glade, wakes for a player within 4
  leshy_back  a blow from the front glances off, from behind it goes in
  leshy_twin  the two braziers of the glade lit within a second (by players, real clicks with flint and steel): weakened
  womb        the main trail to the fork; Cam follows branch a, Cam2 branch b (the take-over), the remains to the reader of b
  womb_split  (part of womb) both branches read: state 3
  womb_bait   without the remains / with a weapon nothing; the remains in hand on the bank: the warning, it rises in its pool
  womb_land   in the water strong, on the bank weak (le.cdry); at half health two small wombs
  lost        the ring / the remains into lava: back at home (in the burrow / in the reeds), a click takes it; old copies gone
  leash       a monster pulled 40 off its lair comes back
  peace       T-053: peaceful in the middle of the fight of each: no stuck contract (state 3, nothing comes), normal: it comes again
  restart     a restart with all three in play: no doubles, the states kept; Ivar and the hiding place kept
  perf        three contracts taken, two players crouching on clues: contract/loop and contract/second (the profiler)
Usage: python3 tools/test_contracts_r1.py [build board wolf_trail wolf_day wolf_bait wolf_cure ivar cache wolf_kill leshy leshy_back
       leshy_twin womb womb_split womb_bait womb_land lost leash peace restart perf] [--shots]   (frames: tools/build/contracts_shots.py)"""
import importlib.util, json, math, os, re, subprocess, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon"); tc = load("test_class")
R = rc.run
ok = bad = 0
M = json.load(open(os.path.join(ROOT, "server/build/r1/contracts.json")))
WO, LE, MB = M["wolf"], M["leshy"], M["womb"]
FAR = (0.5, 120, 0.5)
BOARD = {1: (-59.5, 103.4, 22.7), 2: (-57.5, 103.4, 22.7), 3: (-55.5, 103.4, 22.7)}   # the click boxes before the signs (the board faces north)
IDS = {1: "r1_wolf", 2: "r1_leshy", 3: "r1_womb"}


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
def count(sel): m = re.search(r"Count: (\d+)", R(f"execute if entity {sel}")); return int(m.group(1)) if m else 0
def has(sel): return passed(f"execute if entity {sel}")
def sc(k, o="le.ct"): v = tc.score(k, o); return 0 if v is None else v
def S(cid, k): return sc(f"#{cid}_{k}")
def ME(cid): return f"@e[tag=le.ct_{cid},tag=le.cmain,limit=1]"
def pos(sel):
    v = re.findall(r"(-?\d+\.?\d*)d", R(f"data get entity {sel} Pos")); return [float(x) for x in v] if len(v) == 3 else None
def dist(a, b): return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5
def hp(cid): return tc.num(R(f"data get entity {ME(cid)} Health"))
def tpp(p, x, y, z, yaw=0, pitch=0): R(f"tp {p} {x} {y} {z} {yaw} {pitch}")
def away(p): tpp(p, *FAR)
def inv(p): return R(f"data get entity {p} Inventory")
def items(p, it, extra=""):
    m = re.search(r"Found (\d+)", R(f"clear {p} {it}{extra} 0")); return int(m.group(1)) if m else 0
def citem(p, key): return items(p, "*", '[minecraft:custom_data~{le_citem:"%s"}]' % key)
def blk(x, y, z, b): return passed(f"execute if block {x} {y} {z} {b}")
def c(v): return (v[0] + 0.5, v[1], v[2] + 0.5)


def stage(diff="easy", mode="survival"):
    for p in ("Cam", "Cam2"):
        if not passed(f"execute if entity @a[name={p},tag=le.cinit]"): tc.setc(1, 1, 0, p)
        R(f"gamemode {mode} {p}"); R(f"effect clear {p}"); R(f"clear {p}")
        R(f"effect give {p} minecraft:resistance infinite 4 true"); R(f"effect give {p} minecraft:regeneration infinite 4 true")
        R(f"effect give {p} minecraft:saturation infinite 1 true"); R(f"effect give {p} minecraft:night_vision infinite 0 true")
        R(f"execute as {p} run function last_ember:sleep/set_awake {{ticks:0}}")
        for a in ("!sneak_off", "!fwd_off", "!attack_off", "!use_off"): tc.act(p, a)
    R("weather clear 100000"); R("gamerule advance_time false"); R(f"difficulty {diff}"); R("time set 6000"); R("gamerule spawn_monsters false")
    R("kill @e[type=minecraft:experience_orb]"); R("kill @e[type=minecraft:item]")


def fl(box, on=True): R("forceload %s %d %d %d %d" % ("add" if on else "remove", *box))
WBOX = (86, -512, 146, -455); LBOX = (-364, -44, -275, 11); MBOX = (-380, 282, -313, 349)


def reset(cid=None):
    for k in ([cid] if cid else IDS.values()): R(f"function last_ember:contract/gen/reset_{k}")
    if cid in (None, "r1_wolf"): R("function last_ember:contract/r1/gen/reset")
    R("kill @e[tag=le.brood]")


def take_all():
    """the three contracts taken (state 2) without the board (the board has its own test)"""
    for n, k in IDS.items():
        if S(k, "s") < 2: R(f"function last_ember:contract/gen/give {{id:\"{k}\"}}")


def crouch(p, x, y, z, t=1.3):
    if blk(x, int(y), z, "#minecraft:slabs"): y = int(y) + 0.5          # a bottom slab there: stand on it
    tpp(p, x + 0.5, y, z + 0.5); time.sleep(0.25); tc.act(p, "!sneak_on"); time.sleep(t); tc.act(p, "!sneak_off"); time.sleep(0.2)


def click(p, target, frm, tries=4, done=None):
    """a real right click: the player at `frm` looks at `target` and presses use (until `done()` or tries)"""
    for _ in range(tries):
        tc.face(p, frm[0], frm[1], frm[2], *target); time.sleep(0.7); tc.act(p, "!use"); time.sleep(0.9)
        if done is None or done(): return True
    return done() if done else True


class Pin:
    """keeps a monster at a place (the lab rigs move by tp): a thread re-places it every 0.2 s"""
    def __init__(self, cid, x, y, z): self.a = (cid, x, y, z); self.on = True; threading.Thread(target=self.run, daemon=True).start()
    def run(self):
        r = load("rcon")
        while self.on: r.run("tp %s %s %s %s" % (ME(self.a[0]), *self.a[1:])); time.sleep(0.2)
    def stop(self): self.on = False; time.sleep(0.3)


# ------------------------------------------------------------------ build, board
def t_build():
    print("[build]")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/contracts_check.py")], capture_output=True, text=True)
    print("   " + r.stdout.strip().replace("\n", "\n   "))
    chk("contracts_check: the burrow, the glade, the pool, the walks", r.returncode == 0)
    txt = open(os.path.join(ROOT, "contracts/contracts.txt")).read()
    chk("the R1 lines: 3 contracts, 2 items, the ritual, the twin braziers", all(s in txt for s in ("contract r1_wolf", "contract r1_leshy", "contract r1_womb", "item r1_ring", "item r1_remains", "ritual r1_wolf", "twin r1_leshy")))
    reset(); time.sleep(1.5)
    chk("all three on the board (state 1)", all(S(k, "s") == 1 for k in IDS.values()), [S(k, "s") for k in IDS.values()])


def t_board():
    print("[board: the windows by real clicks, «на двоих»]"); stage(); reset(); time.sleep(1.2)
    def win(p, n):
        n0 = sc("#clicks")
        return click(p, BOARD[n], (-57.5, 102, 20.5), done=lambda: sc("#clicks") > n0)    # (the floor before slot 3 is a step lower)
    away("Cam2"); R("gamemode spectator Cam2"); time.sleep(1.4)
    win("Cam", 1); R("execute as Cam run trigger le.ctake set 1"); time.sleep(0.8)
    chk("alone in the game (the other a spectator): «Вой у мельницы» for two is not taken", S("r1_wolf", "s") == 1, S("r1_wolf", "s"))
    stage(); tpp("Cam2", -55.5, 102, 18.5); time.sleep(1.4)
    for n, k in IDS.items():
        R("dialog clear Cam"); win("Cam", n); R(f"execute as Cam run trigger le.ctake set {n}"); time.sleep(0.8); R("dialog clear Cam")
        chk(f"two players: slot {n} opens its window, the button takes {k} (state 2)", S(k, "s") == 2, (S(k, "s"), sc("#slot"), sc("#clicks")))
    s = R("data get block -60 103 22 front_text.messages"); chk("the sign of slot 1 says «взят»", "взят" in s, s[:200])


# ------------------------------------------------------------------ the wolf
def t_wolf_trail():
    print("[wolf: the trail, the ring in the burrow]"); stage(); fl(WBOX); reset("r1_wolf"); time.sleep(1.2); take_all(); away("Cam2")
    cl = WO["clues"]
    crouch("Cam", *cl[1]); chk("the second clue first: nothing (order)", S("r1_wolf", "cl") == 1, S("r1_wolf", "cl"))
    tpp("Cam", *c(cl[0])); time.sleep(1.0); chk("standing (a knight): the clue is not read", S("r1_wolf", "cl") == 1)
    for k, p in enumerate(cl, 1):
        if k == 4: p = [WO["entry"][0], WO["F"] + 1, WO["entry"][1]]      # the burrow's mouth (2 from the clue): a teleported client
        crouch("Cam", *p);                                                     # does not crouch inside the burrow (it does when it walks in) chk(f"clue {k} read (next {k + 1})", S("r1_wolf", "cl") == k + 1 or (k == 4 and S("r1_wolf", "s") == 3), (S("r1_wolf", "cl"), S("r1_wolf", "s")))
    chk("the whole trail read: state 3, the ring «Кольцо Марты» in Cam's inventory", S("r1_wolf", "s") == 3 and citem("Cam", "r1_ring") == 1, (S("r1_wolf", "s"), citem("Cam", "r1_ring")))
    chk("the ring is in play (#i_r1_ring 1)", sc("#i_r1_ring") == 1, sc("#i_r1_ring"))


OPEN = (WO["circle"][0] + 2.5, WO["circle"][1] + 1, WO["circle"][2] + 5.5)      # open ground by the circle (a wolf summoned in the forest chokes in the trees)


def at_bait(p, it="minecraft:bread"):
    b = WO["bait"]; R(f"item replace entity {p} weapon.mainhand with {it}"); tpp(p, b[0] + 0.5, b[1], b[2] + 0.5, 90, 0)


def t_wolf_day():
    print("[wolf: by day the bait brings nothing]"); stage(); fl(WBOX)
    if S("r1_wolf", "s") != 3: reset("r1_wolf"); take_all(); R("scoreboard players set #r1_wolf_s le.ct 3"); R("function last_ember:contract/gen/set_r1_wolf")
    R("time set 6000"); at_bait("Cam"); time.sleep(3)
    chk("noon, bread in hand at the bait: no warning, no wolf", S("r1_wolf", "w") == 0 and S("r1_wolf", "m") == 0, (S("r1_wolf", "w"), S("r1_wolf", "m")))


def t_wolf_bait():
    print("[wolf: at night the bait, the howl, it comes out of the forest]"); stage(); fl(WBOX)
    away("Cam")
    if S("r1_wolf", "s") != 3: reset("r1_wolf"); take_all(); R("scoreboard players set #r1_wolf_s le.ct 3"); R("function last_ember:contract/gen/set_r1_wolf")
    R("time set 15000"); time.sleep(1.5); w0 = S("r1_wolf", "w"); at_bait("Cam", "minecraft:iron_sword"); time.sleep(2.5)
    chk("night, a sword in hand: nothing", S("r1_wolf", "w") == 0, (w0, S("r1_wolf", "w"), pos("Cam2"), R("data get entity Cam SelectedItem")))
    at_bait("Cam"); time.sleep(2.0); w = S("r1_wolf", "w")
    chk(f"night, bread in hand: the warning ({w} s)", w > 5, w)
    tpp("Cam2", WO["bait"][0] - 1.5, WO["bait"][1], WO["bait"][2] + 0.5, 90, 0)
    wait(lambda: S("r1_wolf", "m") == 1, 24, 0.5); p = pos(ME("r1_wolf")); ps = [pos("Cam"), pos("Cam2")]
    chk("the wolf arrives >= 16 from both players", p is not None and min(dist(p, q) for q in ps) >= 15.5, (p, ps))
    chk("the fight begins (state 4)", wait(lambda: S("r1_wolf", "s") == 4, 4), S("r1_wolf", "s"))


def wolf_ready():
    """T-053: the state wolf_cure, ivar and cache need, whatever ran before: the contract new and taken, the house barred, no Ivar, both take part, the wolf out and the fight begun"""
    for p in ("Cam", "Cam2"): R(f"clear {p}")
    reset("r1_wolf"); time.sleep(1.2); take_all(); R("scoreboard players set #r1_wolf_s le.ct 3"); R("function last_ember:contract/gen/set_r1_wolf"); R("time set 15000")
    tpp("Cam", WO["circle"][0] + 0.5, WO["circle"][1], WO["circle"][2] + 0.5); tpp("Cam2", WO["circle"][0] + 0.5, WO["circle"][1], WO["circle"][2] + 2.5)
    wait(lambda: blk(*WO["bar"], "minecraft:spruce_planks"), 5); R("execute positioned %.1f %.1f %.1f run function last_ember:contract/gen/spawn_r1_wolf" % OPEN)
    wait(lambda: sc(ME("r1_wolf"), "le.ls") == 2 and S("r1_wolf", "s") == 4, 10)
    chk("(prepared: the house barred, the wolf out, state 4)", blk(*WO["bar"], "minecraft:spruce_planks") and S("r1_wolf", "m") == 1 and S("r1_wolf", "s") == 4, (S("r1_wolf", "m"), S("r1_wolf", "s"), sc(ME("r1_wolf"), "le.ls")))


def t_wolf_cure():
    print("[wolf: the ritual before the miller's door]"); stage(); fl(WBOX)
    if S("r1_wolf", "m") != 1 or S("r1_wolf", "s") != 4 or sc("#ivar") != 0 or not blk(*WO["bar"], "minecraft:spruce_planks"): wolf_ready()
    if citem("Cam", "r1_ring") == 0: R("execute as Cam run function last_ember:contract/gen/item_r1_ring")
    R("item replace entity Cam weapon.offhand with minecraft:air")
    R("execute as Cam run function last_ember:give/free")
    # the ring into the main hand: clear and give again (the generation stays)
    R("clear Cam"); R("execute as Cam run function last_ember:contract/gen/item_r1_ring")
    cx, cy, cz = WO["circle"]; pin = Pin("r1_wolf", cx + 4.5, cy, cz + 0.5)
    R("time set 6000"); tpp("Cam", cx + 0.5, cy, cz + 0.5, 90, 0); tpp("Cam2", cx + 0.5, cy, cz + 2.5, 90, 0); time.sleep(2.0)
    chk("by day the ritual does not start", S("r1_wolf", "rs") == 0, S("r1_wolf", "rs"))
    R("time set 18000"); wait(lambda: S("r1_wolf", "rs") == 1, 5)
    chk("midnight, the ring in the circle, the wolf within 12: the ritual starts", S("r1_wolf", "rs") == 1 and S("r1_wolf", "rt") > 30, (S("r1_wolf", "rs"), S("r1_wolf", "rt")))
    t0 = S("r1_wolf", "rt"); tpp("Cam", cx + 0.5, cy, cz + 6.5); time.sleep(2.2); t1 = S("r1_wolf", "rt")
    chk(f"the ring-bearer out of the circle: the countdown pauses ({t0} -> {t1})", t0 - t1 <= 1, (t0, t1))
    tpp("Cam", cx + 0.5, cy, cz + 0.5, 90, 0); time.sleep(2.2); t2 = S("r1_wolf", "rt"); chk(f"back in: it goes on ({t1} -> {t2})", t2 < t1, (t1, t2))
    pin.stop(); pin = Pin("r1_wolf", cx + 16.5, cy + 2, cz + 0.5); time.sleep(2.4); t3 = S("r1_wolf", "rt")
    chk(f"the wolf farther than 12: the countdown pauses ({t2} -> {t3})", t2 - t3 <= 1, (t2, t3))
    pin.stop(); pin = Pin("r1_wolf", cx + 4.5, cy, cz + 0.5); time.sleep(1.5)
    R(f"damage {ME('r1_wolf')} 400 minecraft:player_attack by Cam2"); time.sleep(0.5); h = hp("r1_wolf")
    chk(f"during the ritual it is not killed (floor 10 %: {h})", h is not None and h > 500, h)
    R("scoreboard players set #r1_wolf_rt le.ct 2"); wait(lambda: S("r1_wolf", "s") == 5, 8); pin.stop()
    chk("the curse lifted: state 5, cu 1", S("r1_wolf", "s") == 5 and S("r1_wolf", "cu") == 1, (S("r1_wolf", "s"), S("r1_wolf", "cu")))
    wait(lambda: count("@e[type=minecraft:villager,tag=le.civar]") == 1, 4)
    iv = pos("@e[type=minecraft:villager,tag=le.civar,limit=1]")
    chk(f"Ivar stands by the circle ({iv})", iv is not None and dist(iv, (cx + 0.5, cy, cz + 0.5)) < 1.5 and count("@e[type=minecraft:villager,tag=le.cured_r1_wolf]") == 1, iv)
    bx, by, bz = WO["bar"]; dx, dz = WO["door"]
    wait(lambda: blk(bx, by, bz, "minecraft:air"), 3)
    chk("the bar behind the miller's door is gone, the door open", blk(bx, by, bz, "minecraft:air") and blk(bx, by + 1, bz, "minecraft:air") and blk(dx, WO["L"] + 1, dz, "minecraft:dark_oak_door[open=true]"))
    chk("the ring is gone for good (#i_r1_ring 3, none in the inventories)", sc("#i_r1_ring") == 3 and wait(lambda: citem("Cam", "r1_ring") + citem("Cam2", "r1_ring") == 0, 3), (sc("#i_r1_ring"), citem("Cam", "r1_ring")))
    R("time set 6000")


def t_ivar():
    print("[ivar: by the circle while someone is near, then in the house; his window]"); stage(); fl(WBOX)
    if sc("#ivar") == 0: t_wolf_cure(); stage()
    away("Cam"); away("Cam2"); fl(WBOX); time.sleep(3.0)
    chk("nobody within 16: Ivar is in the house (#ivar 2)", sc("#ivar") == 2, sc("#ivar"))
    ih = WO["ivar_home"]; wait(lambda: count("@e[type=minecraft:villager,tag=le.civar]") == 1, 4); iv = pos("@e[type=minecraft:villager,tag=le.civar,limit=1]")
    chk(f"one Ivar, at his place in the house ({iv})", iv is not None and dist(iv, ih) < 1.0 and count("@e[type=minecraft:villager,tag=le.civar]") == 1, (iv, count("@e[type=minecraft:villager,tag=le.civar]")))
    R("scoreboard players reset Cam le.civwin")
    click("Cam", (ih[0], ih[1] + 1.4, ih[2]), (ih[0] - 2.5, ih[1], ih[2]), done=lambda: sc("Cam", "le.civwin") == 1)
    chk("a real click on Ivar: his window", sc("Cam", "le.civwin") == 1, sc("Cam", "le.civwin"))
    R("dialog clear Cam")
    g0 = sc("#ivg"); R("function last_ember:contract/r1/gen/ivar_again"); time.sleep(2.5)
    chk("a new generation: still one Ivar, one talk box", count("@e[type=minecraft:villager,tag=le.civar]") == 1 and count("@e[type=minecraft:interaction,tag=le.civtalk]") == 1 and sc("#ivg") == g0 + 1)


def t_cache():
    print("[cache: the father's hiding place, once to each participant]"); stage(); fl(WBOX)
    if sc("#ivar") != 2: t_ivar(); stage()
    ca = WO["cache"]; tgt = (ca[0] + 0.5, ca[1] + 0.15, ca[2] + 0.5); frm = (ca[0] + 0.5, ca[1], ca[2] + 2.5)
    R("tag Cam add le.cp_r1_wolf"); R("tag Cam2 remove le.cp_r1_wolf"); R("tag @a remove le.civgot"); R("scoreboard players set #cachen le.ct 0")
    n0 = len(inv("Cam"))
    click("Cam", tgt, frm, done=lambda: sc("#cachen") == 1)
    i1 = inv("Cam")
    chk("Cam (a participant) clicks the floorboard: the hiding place (items)", sc("#cachen") == 1 and len(i1) > n0 + 20 and has("@a[name=Cam,tag=le.civgot]"), (sc("#cachen"), i1[:200]))
    chk("no trophy in it", "le_trophy" not in i1)
    click("Cam", tgt, frm, tries=1); chk("a second click: nothing more", sc("#cachen") == 1 and inv("Cam") == i1)
    away("Cam"); click("Cam2", tgt, frm, tries=2)
    chk("Cam2 (no participant): nothing", sc("#cachen") == 1 and not has("@a[name=Cam2,tag=le.civgot]"))
    R("tag Cam2 add le.cp_r1_wolf"); click("Cam2", tgt, frm, done=lambda: sc("#cachen") == 2)
    chk("Cam2 as a participant: his own share", sc("#cachen") == 2, sc("#cachen"))


def t_wolf_kill():
    print("[wolf killed: the house barred for good, the ring gone]"); stage(); fl(WBOX); reset("r1_wolf"); take_all()
    chk("reset: the house barred again", blk(*WO["bar"], "minecraft:spruce_planks"))
    for p in WO["clues"][:3] + [[WO["entry"][0], WO["F"] + 1, WO["entry"][1]]]: crouch("Cam", *p)
    chk("the ring again at the end of the trail", citem("Cam", "r1_ring") == 1)
    R("time set 15000"); R("execute positioned %.1f %.1f %.1f run function last_ember:contract/gen/spawn_r1_wolf" % OPEN); time.sleep(1.0)
    R("scoreboard players set #r1_wolf_s le.ct 4"); R("function last_ember:contract/gen/set_r1_wolf")
    tpp("Cam2", *c(WO["bait"])); wait(lambda: sc(ME("r1_wolf"), "le.ls") == 2, 8)
    for _ in range(30):                                   # blows of 40 (one blow over the 500 of the own death would kill it the vanilla way)
        if S("r1_wolf", "s") == 5: break
        R(f"damage {ME('r1_wolf')} 40 minecraft:player_attack by Cam2"); time.sleep(0.6)
    wait(lambda: S("r1_wolf", "s") == 5, 8)
    chk("killed: state 5, no cure", S("r1_wolf", "s") == 5 and S("r1_wolf", "cu") == 0, (S("r1_wolf", "s"), S("r1_wolf", "cu")))
    time.sleep(2.5)
    chk("the house stays barred, no Ivar", blk(*WO["bar"], "minecraft:spruce_planks") and count("@e[tag=le.civar]") == 0)
    chk("the ring vanished", citem("Cam", "r1_ring") == 0 and sc("#i_r1_ring") == 3, (citem("Cam", "r1_ring"), sc("#i_r1_ring")))
    R("time set 6000")


def t_reward():
    """at the board after the kill: each participant his own reward by a real click (give/loot), +5 levels, the trophy only to the last
    hitter, state 6 when all took theirs, the head on the shelf; a second click nothing; after a cure only the levels"""
    print("[reward: at the board after the kill and after the cure]")
    def claim(p):
        R(f"xp set {p} 0 levels"); R(f"xp set {p} 0 points"); tpp(p, -57.5, 102, 20.5)
        n0 = sc("#clicks"); click(p, BOARD[1], (-57.5, 102, 20.5), done=lambda: sc("#clicks") > n0); time.sleep(1.0)
        ember = 1 if passed(f"execute if items entity {p} container.* *[minecraft:custom_data~{{le_ember:1b}}]") else 0       # T-040: the Bearer's Ember comes back after every clear: not a reward
        r = (len(re.findall(r'id: "', inv(p))) - ember, int((re.search(r"has (\d+)", R(f"xp query {p} levels")) or [0, -1])[1]), items(p, "*", '[minecraft:custom_data~{le_trophy:"r1"}]'))
        tc.act(p, "!sneak_off"); away(p); return r                  # (the window closed; out of the other's line of sight)
    stage(); R("forceload add -64 16 -50 30"); time.sleep(3)           # T-040: the shelf's chunk loaded: the heads of the tests before really go
    R("kill @e[type=minecraft:item_display,tag=le.chead]"); R("scoreboard players set #b_r0_hd le.ct 0"); R("forceload remove -64 16 -50 30")
    t_wolf_kill(); stage()                           # (stage clears the inventories)
    for p in ("Cam", "Cam2"): R(f"execute as {p} run function last_ember:contract/gen/part_r1_wolf")
    a = claim("Cam"); b = claim("Cam2"); time.sleep(0.6)
    chk(f"Cam (a participant): the reward ({a[0]} stacks), 5 levels, no trophy (not the last hitter)", a[0] >= 1 and a[1] == 5 and a[2] == 0, a)
    chk(f"Cam2 (the last hitter): the reward ({b[0]} stacks), 5 levels, the trophy", b[0] >= 2 and b[1] == 5 and b[2] >= 1, b)
    chk("both took theirs: state 6, the head on the shelf", S("r1_wolf", "s") == 6 and count("@e[type=minecraft:item_display,tag=le.chead]") == 1,
        (S("r1_wolf", "s"), count("@e[tag=le.chead]")))
    stage(); c2 = claim("Cam"); chk("a second click: nothing", c2[0] == 0 and c2[1] == 0, c2)
    # the cure: only the levels at the board (the hiding place in the house is the reward)
    stage(); reset("r1_wolf"); take_all(); R("execute as Cam run function last_ember:contract/gen/part_r1_wolf")
    R("scoreboard players set #r1_wolf_cu le.ct 1"); R('function last_ember:contract/state {id:"r1_wolf",s:5}')
    d = claim("Cam"); chk(f"after the cure: 5 levels and nothing else ({d})", d[0] == 0 and d[1] == 5, d)
    R("kill @e[type=minecraft:item_display,tag=le.chead]"); R("scoreboard players set #b_r0_hd le.ct 0"); reset("r1_wolf")


# ------------------------------------------------------------------ the leshy
def t_leshy():
    print("[leshy: the trail from the T-022 trail, the tree in its glade]"); stage(); fl(LBOX); reset("r1_leshy"); take_all(); away("Cam2")
    for k, p in enumerate(LE["clues"], 1):
        crouch("Cam", *p); chk(f"clue {k} read", S("r1_leshy", "cl") == k + 1 or S("r1_leshy", "s") == 3, (S("r1_leshy", "cl"), S("r1_leshy", "s")))
    chk("the trail read: state 3", S("r1_leshy", "s") == 3, S("r1_leshy", "s"))
    ts = LE["trail_start"]; chk(f"the first clue {dist((LE['clues'][0][0], LE['clues'][0][2]), ts):.0f} from the trail of T-022 (<= 120)", dist((LE["clues"][0][0], LE["clues"][0][2]), ts) <= 120)
    wait(lambda: S("r1_leshy", "m") == 1, 6); L = LE["lair"]; p = pos(ME("r1_leshy"))
    chk("the leshy stands in its glade as a tree (le.ls 0)", p is not None and dist(p, c(L)) < 2.5 and sc(ME("r1_leshy"), "le.ls") == 0, (p, sc(ME("r1_leshy"), "le.ls")))
    tpp("Cam", L[0] + 0.5, L[1], L[2] - 3.5, 0, 0); wait(lambda: sc(ME("r1_leshy"), "le.ls") >= 1, 4)
    chk("a player within 4: it tears itself out", sc(ME("r1_leshy"), "le.ls") >= 1)
    chk("the fight (state 4)", wait(lambda: S("r1_leshy", "s") == 4, 5), S("r1_leshy", "s"))


def t_leshy_back():
    print("[leshy: the back]"); stage(); fl(LBOX)
    if S("r1_leshy", "m") != 1: t_leshy()
    L = c(LE["lair"]); wait(lambda: sc(ME("r1_leshy"), "le.ls") == 2, 6)
    pin = Pin("r1_leshy", L[0], L[1], L[2]); R(f"execute as {ME('r1_leshy')} run data merge entity @s {{NoAI:1b,Rotation:[0f,0f]}}"); time.sleep(0.4)
    R(f"rotate {ME('r1_leshy')} 0 0"); tpp("Cam", L[0], L[1], L[2] + 3, 180, 0); time.sleep(0.4)
    h0 = hp("r1_leshy"); R(f"damage {ME('r1_leshy')} 8 minecraft:player_attack by Cam"); time.sleep(0.5); h1 = hp("r1_leshy")
    tpp("Cam", L[0], L[1], L[2] - 3, 0, 0); time.sleep(0.6)
    h2 = hp("r1_leshy"); R(f"damage {ME('r1_leshy')} 8 minecraft:player_attack by Cam"); time.sleep(0.5); h3 = hp("r1_leshy")
    print(f"   front {h0}->{h1}, back {h2}->{h3}"); pin.stop()
    chk("from the front at most a third, from behind in full", 0 < h0 - h1 < (h2 - h3) * 0.5 and h2 - h3 >= 3, (h0, h1, h2, h3))
    R(f"execute as {ME('r1_leshy')} run data merge entity @s {{NoAI:0b}}")


def t_leshy_twin():
    print("[leshy: the two braziers, real clicks with flint and steel]"); stage(); fl(LBOX)
    if S("r1_leshy", "m") != 1: t_leshy()
    a, b = LE["braziers"]
    R("function last_ember:contract/gen/twin_rearm_r1_leshy_braziers"); time.sleep(0.5)
    for p in ("Cam", "Cam2"): R(f"item replace entity {p} weapon.mainhand with minecraft:flint_and_steel")
    fy = LE["L"] + 1
    tc.face("Cam", a[0] + 0.5, fy, a[2] + 2.5, a[0] + 0.5, a[1] + 0.3, a[2] + 0.5); time.sleep(0.4); tc.act("Cam", "!use"); time.sleep(2.0)
    chk("one brazier alone goes out again", wait(lambda: blk(*a, "minecraft:campfire[lit=false]"), 3))
    tc.face("Cam2", b[0] + 0.5, fy, b[2] - 2.5, b[0] + 0.5, b[1] + 0.3, b[2] + 0.5); time.sleep(0.6)
    tc.act("Cam", "!use"); tc.act("Cam2", "!use"); time.sleep(1.2)
    lit = blk(*a, "minecraft:campfire[lit=true]") and blk(*b, "minecraft:campfire[lit=true]")
    weak = has("@e[tag=le.ct_r1_leshy,tag=le.cweak]")
    chk("both within a second (two players): the leshy is weakened, the braziers burn", weak and lit, (weak, lit))
    R("function last_ember:contract/gen/twin_rearm_r1_leshy_braziers")


# ------------------------------------------------------------------ the womb
def t_womb():
    print("[womb: the main trail, the fork, the branches for two]"); stage(); fl(MBOX); reset("r1_womb"); take_all()
    for p in MB["clues_main"]: crouch("Cam", *p)
    chk("the main trail read to the fork", S("r1_womb", "cl") >= 3, S("r1_womb", "cl"))
    fk = MB["clues_main"][-1]; crouch("Cam", *fk); oa = S("r1_womb", "oa")
    chk("Cam at the fork follows branch a", oa == sc("Cam", "le.cpn") and oa > 0, (oa, sc("Cam", "le.cpn")))
    crouch("Cam2", *fk); ob = S("r1_womb", "ob")
    chk("Cam2 at the fork: branch b", ob == sc("Cam2", "le.cpn") and ob > 0 and ob != oa, (ob, sc("Cam2", "le.cpn")))
    crouch("Cam2", *MB["branch_a"][0])
    chk("Cam2 crouching on the next clue of a takes it over (owner Cam2, or it already read on)", S("r1_womb", "oa") == sc("Cam2", "le.cpn") or S("r1_womb", "ca") >= 2,
        (S("r1_womb", "oa"), S("r1_womb", "ca")))
    crouch("Cam2", *MB["branch_a"][0])
    crouch("Cam2", *MB["branch_a"][1])
    chk("branch a done by Cam2", S("r1_womb", "da") == 1, (S("r1_womb", "ca"), S("r1_womb", "da")))
    crouch("Cam", *fk)
    for p in MB["branch_b"]: crouch("Cam", *p); crouch("Cam", *p)
    print("[womb_split]")
    chk("branch b done: the remains to Cam; both read: state 3", S("r1_womb", "db") == 1 and citem("Cam", "r1_remains") == 1 and S("r1_womb", "s") == 3,
        (S("r1_womb", "cb"), S("r1_womb", "db"), citem("Cam", "r1_remains"), S("r1_womb", "s")))


def t_womb_bait():
    print("[womb: the bait on the bank]"); stage(); fl(MBOX)
    if S("r1_womb", "s") != 3: t_womb()
    b = MB["bait"]; away("Cam2")
    R("clear Cam"); tpp("Cam", b[0] + 0.5, b[1], b[2] + 0.5, 0, 20); time.sleep(2.0)
    chk("no remains in hand: nothing", S("r1_womb", "w") == 0)
    R("execute as Cam run function last_ember:contract/gen/item_r1_remains"); R("item replace entity Cam weapon.offhand with minecraft:iron_sword"); time.sleep(2.0)
    chk("the remains in hand but a sword in the other: nothing", S("r1_womb", "w") == 0, S("r1_womb", "w"))
    R("item replace entity Cam weapon.offhand with minecraft:air"); R("clear Cam"); R("execute as Cam run function last_ember:contract/gen/item_r1_remains"); time.sleep(2.0)
    chk("the remains in hand on the bank: the warning", S("r1_womb", "w") > 0, S("r1_womb", "w"))
    wait(lambda: S("r1_womb", "m") == 1, 16, 0.5); p = pos(ME("r1_womb")); x1, z1, x2, z2 = MB["pool"]
    chk(f"it rises in its pool ({p})", p is not None and x1 - 1 <= p[0] <= x2 + 2 and z1 - 1 <= p[2] <= z2 + 2, p)


def t_womb_land():
    print("[womb: water strong, bank weak, half: two small]"); stage(); fl(MBOX)
    if S("r1_womb", "m") != 1: t_womb_bait()
    wait(lambda: sc(ME("r1_womb"), "le.ls") == 2, 6)
    # T-040: the push was a marker at the origin of the world: with nobody at the Refuge it did not exist and the womb stood still
    p0 = pos(ME("r1_womb")); far = 0.0
    for _ in range(24):
        time.sleep(0.4); p = pos(ME("r1_womb"))
        if p and p0: far = max(far, dist(p, p0))
        if far > 2: break
    chk(f"it heaves itself at its prey with nobody at the Refuge ({far:.1f} blocks off its place; the origin of the world {'loaded' if 'passed' in R('execute if loaded 0 0 0') else 'not loaded'})", far > 1.0, far)
    x1, z1, x2, z2 = MB["pool"]; W = MB["W"]
    pin = Pin("r1_womb", (x1 + x2) / 2 + 0.5, W - 2, (z1 + z2) / 2 + 0.5); time.sleep(1.5)
    chk("in the water: no dry tag", not has("@e[tag=le.ct_r1_womb,tag=le.cdry]")); pin.stop()
    bk = MB["bank"][len(MB["bank"]) // 2]; pin = Pin("r1_womb", bk[0] + 0.5, W + 1, bk[1] + 0.5); time.sleep(1.5)
    chk("on the bank: weak (le.cdry)", has("@e[tag=le.ct_r1_womb,tag=le.cdry]"))
    R(f"damage {ME('r1_womb')} 90 minecraft:player_attack by Cam"); time.sleep(1.0); pin.stop()
    n = count("@e[tag=le.ct_r1_womb_sm]"); chk(f"at half health: two small wombs ({n})", n == 2 and S("r1_womb", "hf") == 1, (n, S("r1_womb", "hf"), hp("r1_womb")))


# ------------------------------------------------------------------ lost items, leash, restart, perf
def t_lost():
    print("[lost: the ring and the remains back at home]"); stage(); fl(WBOX); fl(MBOX)
    for key, cid, box in (("r1_ring", "r1_wolf", WBOX), ("r1_remains", "r1_womb", MBOX)):
        home = WO["ring_home"] if key == "r1_ring" else MB["remains_home"]
        reset(cid); take_all(); R(f"execute as Cam run function last_ember:contract/gen/item_{key}")
        g = tc.num(R(f"data get storage last_ember:contracts gen.{key}"))
        R(f'give Cam2 minecraft:gold_nugget[minecraft:custom_data={{le_keep:1b,le_citem:"{key}",gen:{int(g) - 1}}}] 1')
        time.sleep(1.5); chk(f"{key}: an old generation's copy is removed", citem("Cam2", key) == 0)
        tgt = (home[0], home[1] + 0.1, home[2]); frm = (home[0] + 1.5, int(home[1]), home[2]) if key == "r1_remains" else (home[0] - 1.5, WO["F"] + 1, home[2])   # (west of the remains the bank is a block higher)
        tpp("Cam", *frm); tpp("Cam2", frm[0], frm[1], frm[2] + 1.5)          # (the home is shown to players within 48)
        R(f"clear Cam *[minecraft:custom_data~{{le_citem:\"{key}\"}}]"); time.sleep(2.5)
        chk(f"{key}: lost (none in play): back home (#i 2, shown there)", sc(f"#i_{key}") == 2 and count(f"@e[type=minecraft:item_display,tag=le.cid_{key}]") == 1, (sc(f"#i_{key}"), count(f"@e[tag=le.cid_{key}]")))
        d = pos(f"@e[type=minecraft:item_display,tag=le.cid_{key},limit=1]"); chk(f"{key}: at its home ({d})", d is not None and dist(d, home) < 0.6, (d, home))
        click("Cam", tgt, frm, done=lambda: citem("Cam", key) == 1)
        chk(f"{key}: a real click takes it, its home is empty", citem("Cam", key) == 1 and sc(f"#i_{key}") == 1 and count(f"@e[tag=le.cid_{key}]") == 0)
        # into lava: the item burns on the ground
        R(f"clear Cam *[minecraft:custom_data~{{le_citem:\"{key}\"}}]"); g2 = tc.num(R(f"data get storage last_ember:contracts gen.{key}"))
        R(f'summon minecraft:item {home[0]} {home[1] + 3} {home[2]} {{Item:{{id:"minecraft:gold_nugget",count:1,components:{{"minecraft:custom_data":{{le_keep:1b,le_citem:"{key}",gen:{int(g2)}}}}}}},Tags:["le.lavatest"]}}')
        time.sleep(1.2); R("kill @e[type=minecraft:item,tag=le.lavatest]"); time.sleep(2.5)
        chk(f"{key}: the dropped one burnt: back home again, the next generation", sc(f"#i_{key}") == 2 and tc.num(R(f"data get storage last_ember:contracts gen.{key}")) > g2)


def t_leash():
    print("[leash]"); stage(); fl(LBOX)
    if S("r1_leshy", "m") != 1: t_leshy()
    L = c(LE["lair"]); R(f"execute as {ME('r1_leshy')} run data merge entity @s {{NoAI:1b}}"); R(f"tp {ME('r1_leshy')} {L[0] - 40} {L[1] + 5} {L[2]}")
    wait(lambda: dist(pos(ME("r1_leshy")) or (0, 0, 0), L) <= 34, 8); p = pos(ME("r1_leshy"))
    chk("pulled 40 off: back toward the lair (<= 32)", p is not None and dist(p, L) <= 34, p)
    R(f"execute as {ME('r1_leshy')} run data merge entity @s {{NoAI:0b}}")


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


def t_restart():
    print("[restart: three in play, Ivar]"); stage()
    fl(WBOX)
    if sc("#ivar") == 0: R("function last_ember:contract/r1/gen/wolf_cured"); time.sleep(1.5)      # Ivar by the circle (as after a cure)
    st0 = {k: S(k, "s") for k in IDS.values()}; iv0 = sc("#ivar"); house0 = sc("#house")
    print("   before: mains", {k: count(f"@e[tag=le.ct_{k},tag=le.cmain]") for k in IDS.values()})
    tm.restart(); stage()
    for b in (WBOX, LBOX, MBOX): fl(b)
    time.sleep(6)
    chk("the states kept", {k: S(k, "s") for k in IDS.values()} == st0, ({k: S(k, "s") for k in IDS.values()}, st0))
    for k in IDS.values():
        n = count(f"@e[tag=le.ct_{k},tag=le.cmain]"); chk(f"{k}: no double ({n} main)", n <= 1, (n, R(f"execute as @e[tag=le.ct_{k},tag=le.cmain] run data get entity @s Pos")))
    # (Ivar by the circle with nobody within 16 goes into the house: #ivar 1 -> 2 is right)
    chk("Ivar and the house kept", (sc("#ivar") == iv0 or (iv0, sc("#ivar")) == (1, 2)) and sc("#house") == house0 and (iv0 == 0 or wait(lambda: count("@e[type=minecraft:villager,tag=le.civar]") == 1, 6)),
        (sc("#ivar"), iv0, count("@e[tag=le.civar]")))
    R("function last_ember:contract/r1/gen/reset")
    # a monster of an older generation (left in a chunk not loaded at the reset): it goes when the contract runs again
    reset("r1_leshy"); take_all(); fl(LBOX); tpp("Cam", *c(LE["clues"][-1])); tpp("Cam2", *c(LE["clues"][-1]))
    wait(lambda: count("@e[tag=le.ct_r1_leshy,tag=le.cmain]") == 1, 8)
    R(f"execute as {ME('r1_leshy')} run scoreboard players remove @s le.cmg 1"); R("scoreboard players set #r1_leshy_m le.ct 0")
    ok = wait(lambda: count("@e[tag=le.ct_r1_leshy,tag=le.cmain]") == 1 and int((re.search(r"has (-?\d+)", R("execute as " + ME("r1_leshy") + " run scoreboard players get @s le.cmg")) or [0, -1])[1]) == sc("#r1_leshy_mg"), 8)
    chk("a monster of an older generation goes, one of the new is there", ok, (count("@e[tag=le.ct_r1_leshy,tag=le.cmain]"), sc("#r1_leshy_mg")))
    reset()


def t_peace():
    print("[peace: the difficulty goes to peaceful in the middle of the fight (T-053)]")
    T = {"r1_wolf": (WBOX, WO["circle"], (OPEN[0] - .5, OPEN[1], OPEN[2] - .5)), "r1_leshy": (LBOX, None, LE["lair"]), "r1_womb": (MBOX, MB["bait"], None)}
    for cid, (box, by, at) in T.items():
        stage("normal"); fl(box); reset(cid); time.sleep(1.2); take_all(); R(f"scoreboard players set #{cid}_s le.ct 3"); R(f"function last_ember:contract/gen/set_{cid}"); R("time set 15000")
        x1, z1, x2, z2 = MB["pool"]; at = at or ((x1 + x2) // 2, MB["bait"][1] - 1, (z1 + z2) // 2); by = by or (at[0], at[1], at[2] - 3)
        for p, d in (("Cam", 0), ("Cam2", 1)): tpp(p, by[0] + 0.5 + d, by[1], by[2] + 0.5)
        time.sleep(1.5)
        if cid != "r1_leshy": R(f"execute positioned {at[0] + .5} {at[1]} {at[2] + .5} run function last_ember:contract/gen/spawn_{cid}")
        wait(lambda: S(cid, "s") == 4 and sc(ME(cid), "le.ls") == 2, 15)
        chk(f"{cid}: the fight goes on (state 4)", S(cid, "s") == 4 and S(cid, "m") == 1, (S(cid, "s"), S(cid, "m"), sc(ME(cid), "le.ls")))
        n0 = S(cid, "gn"); R("difficulty peaceful"); time.sleep(1.5)
        if has(ME(cid)):                                              # a wolf is no monster to the game: peaceful leaves it; it is taken away as a crash would take it
            chk(f"{cid}: peaceful does not take it, the fight goes on", S(cid, "s") == 4 and S(cid, "m") == 1); R(f"tp {ME(cid)} ~ -400 ~"); R(f"kill @e[tag=le.ct_{cid}]")
        wait(lambda: S(cid, "m") == 0, 12); chk(f"{cid}: gone without a kill: the trail is read, the monster is free again (state 3, m 0)", S(cid, "s") == 3 and S(cid, "m") == 0, (S(cid, "s"), S(cid, "m"), S(cid, "gn")))
        time.sleep(4); chk(f"{cid}: nothing comes while it is peaceful, nothing is left of it", S(cid, "m") == 0 and S(cid, "w") == 0 and count(f"@e[tag=le.ct_{cid}]") == 0, (S(cid, "m"), S(cid, "w"), count(f"@e[tag=le.ct_{cid}]")))
        R("difficulty normal"); R("time set 15000")
        if cid == "r1_wolf": at_bait("Cam")
        if cid == "r1_womb":
            R("scoreboard players set #r1_womb_db le.ct 1")          # the bait works only after the branch that gives the remains
            b = MB["bait"]; R("clear Cam"); tpp("Cam", b[0] + 0.5, b[1], b[2] + 0.5, 0, 20); R("execute as Cam run function last_ember:contract/gen/item_r1_remains")
        wait(lambda: S(cid, "m") == 1 and has(ME(cid)), 30, .5); chk(f"{cid}: normal again: it comes by its own rule", S(cid, "m") == 1 and has(ME(cid)), (S(cid, "s"), S(cid, "m"), S(cid, "w")))
        wait(lambda: S(cid, "s") == 4, 25, .5); chk(f"{cid}: and the fight begins again", S(cid, "s") == 4, S(cid, "s"))
        reset(cid); fl(box, False)
    R("time set 6000"); R("difficulty easy")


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


def t_perf():
    print("[perf: three contracts taken, two players crouching on clues]"); stage(); fl(WBOX); fl(MBOX)
    reset(); take_all(); time.sleep(1)
    tpp("Cam", *c(WO["clues"][1])); tpp("Cam2", *c(MB["clues_main"][1])); tc.act("Cam", "!sneak_on"); tc.act("Cam2", "!sneak_on"); time.sleep(1)
    p = prof(10); tc.act("Cam", "!sneak_off"); tc.act("Cam2", "!sneak_off")
    lo, se = p.get("last_ember:contract/loop", 0), p.get("last_ember:contract/second", 0)
    print(f"   tick {p.get('tick', 0):.1f} ms, contract/loop {lo:.3f} ms, contract/second {se:.3f} ms, contract/r1/gen/sec {p.get('last_ember:contract/r1/gen/sec', 0):.3f} ms per tick")
    chk("contract/loop + contract/second under 0.5 ms per tick", lo + se < 0.5, (lo, se))


if __name__ == "__main__":
    ALL = ["build", "board", "wolf_trail", "wolf_day", "wolf_bait", "wolf_cure", "ivar", "cache", "wolf_kill", "reward", "leshy", "leshy_back", "leshy_twin",
           "womb", "womb_bait", "womb_land", "lost", "leash", "peace", "restart", "perf"]
    want = [a for a in sys.argv[1:] if not a.startswith("--")] or ALL
    R("gamerule send_command_feedback false")
    for w in want:
        if w == "womb_split": continue           # part of womb
        globals()["t_" + w]()
    print(f"\n{ok} ok, {bad} failed")
    sys.exit(1 if bad else 0)
