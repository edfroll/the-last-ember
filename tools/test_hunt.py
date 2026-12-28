#!/usr/bin/env python3
"""T-050 checks on the R2 world (world_cache.py restore final; the world is not changed: a lamp or a block a test puts is taken away again): the
three contracts of R2 on the board of the Refuge. Clients Cam and Cam2 in the game. Scores: le.ct (tools/gen_contracts.py), le.hun, le.hus,
le.hut, le.huh (tools/build/hunt_dp.py).
  build        hunt_check.py; the lines; what hunt_dp.py writes is what lies there
  board        slots 4..6 empty while R2 is shut, then three contracts; a real click opens the window; alone: not taken; two: taken
  ghoul_trail  the five clues in order by crouching; the props are there while the contract is taken, not before and not after
  guard        the brood of a reader: a husk 7..12 from him, not on a roof, not in the water, not in his sight; by day it does not burn;
               10 s in the water: gone
  ghoul_night  the warning, it rises in its water; leaps at the nearest from 4..8.5, 6 s apart; 8 and the rotten wound; slower far from water
  dash         a player on eleven places of the piers and the quay: every leap ends on free boards
  dive         30 lost or 10 s on the boards: down, 3 s, up at another point >= 6 from everybody; hurt in the water too
  light        a lamp by it: no dive, slower, hurt 1.25 times; the lamp gone: as before
  lighthouse   the fire in the bowl: the same without a lamp; it and its brood stay
  brood        half: two drowned without tridents, once
  reach        shot from where it can neither walk nor leap: it does not stand there
  cent_trail   the four clues; it lies under its hall from the moment the contract is taken
  deaf         sneaking 2 from it 20 s: not found; walking: found; one who hit it is heard 3 s; standing by it reared up: no blow
  venom        her bites only prolong poison I (T-055)
  hunt         under the ground at 5 blocks a second, 5.8 from half; the first surfacing 10 s after the first step; 8 to who is within 3
  ambush       REAL left clicks of the client Cam (xdotool on its window): 1.75 only of who was not heard at the surfacing, only 4 s; on end the belly
               and the head are hit from the front and the side, from 2 and 2.7; the same in the windup of its body blow; crawling, its segments
  orphan       the body without its carrier (peaceful): gone at contract/reset, and by itself; the samples of the lab stay
  quiet        8 s of silence: down and in circles; its health stays
  arena        the head and the segments never beyond the hall + 2; other players' distances do not matter
  echo         the first clue of the maiden and the echo of the sword 7 beside it: who listens does not read it yet
  song, dark, lit, vial   she comes; without light nothing of her is there (no equipment, invisible); in light she is; the holy vial
  ritual, holy, pause, cure   the circle, the ribbon, the light of the other one, one vial; the pauses; Liv, her windows and her gift
  third        three vials for who took part (also who was away), two for the others, the ender chest counts
  kill         she is killed: no Liv, the ribbon gone, two vials
  lost, leash, death, both, restart, dawn
  perf         nothing taken: as an addition to the datapack before T-050 (LE_BASE=<commit>) on the same machine; every fight: as an addition to nothing taken
  reward       from the last blow to the board: each of the three, both players by a real click; after the cure only the levels
Usage: python3 tools/test_hunt.py [names]"""
import glob, importlib.util, json, math, os, re, shutil, subprocess, sys, threading, time, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools/build"))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon"); tc = load("test_class"); R = rc.run
from hunt_plan import *
BOTH = ("Cam", "Cam2"); G, C, D = "r2_ghoul", "r2_centipede", "r2_maiden"; IDS = (G, C, D); ok = bad = 0
FAR = (0.5, 120, 0.5); SLOTS = {4: G, 5: C, 6: D}
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def passed(c): return "passed" in R(c)
def wait(f, t=10.0, step=0.15):
    t0 = time.time()
    while time.time() - t0 < t:
        if f(): return True
        time.sleep(step)
    return bool(f())
def count(sel): m = re.search(r"Count: (\d+)", R(f"execute if entity {sel}")); return int(m.group(1)) if m else 0
def sc(k, o="le.ct"): v = tc.score(k, o); return 0 if v is None else v
def hu(k): return sc("#" + k, "le.hun")
def S(cid, k): return sc(f"#{cid}_{k}")
def ME(cid): return f"@e[tag=le.ct_{cid},tag=le.cmain,limit=1]"
def ms(cid, o="le.hus"): m = re.search(r"has (-?\d+)", R(f"scoreboard players get {ME(cid)} {o}")); return int(m.group(1)) if m else None
def pos(sel): v = re.findall(r"(-?\d+\.?\d*(?:E-?\d+)?)d", R(f"data get entity {sel} Pos")); return [float(x) for x in v] if len(v) == 3 else None
def dist(a, b): return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5
def d2(a, b): return math.hypot(a[0] - b[0], a[2] - b[2])
def hp(cid): return tc.num(R(f"data get entity {ME(cid)} Health"))
def tpp(p, x, y, z, yaw=0, pitch=0): R(f"execute in minecraft:overworld run tp {p} {x} {y} {z} {yaw} {pitch}")
def blk(x, y, z, b): return passed(f"execute if block {x} {y} {z} {b}")
def items(p, extra): m = re.search(r"Found (\d+)", R(f"clear {p} *{extra} 0")); return int(m.group(1)) if m else 0
def citem(p, k): return items(p, '[minecraft:custom_data~{le_citem:"%s"}]' % k)
def vials(p): return items(p, "[minecraft:custom_data~{le_holy:1b}]")
def give(p, slot, it): R(f"item replace entity {p} {slot} with {it}")
def hurt(cid, n, by="Cam"): R(f"damage {ME(cid)} {n} minecraft:player_attack by {by}")
def noise(p): R(f"scoreboard players set {p} le.hua 10")
def dmg(p, zero=False):
    """the health a player lost since the last zero (x10)"""
    if zero: R(f"scoreboard players set {p} le.thd 0"); return 0
    return sc(p, "le.thd")
def away(*ps): [tpp(p, *FAR) for p in ps]
def safe(*ps):
    for p in ps or BOTH:
        for c in ("effect clear {p}", "effect give {p} minecraft:resistance infinite 4 true", "effect give {p} minecraft:regeneration infinite 4 true", "effect give {p} minecraft:saturation infinite 1 true", "effect give {p} minecraft:water_breathing infinite 0 true"): R(c.format(p=p))
def frail(*ps):
    """so many hearts that blows are counted and nobody dies"""
    for p in ps or BOTH: R(f"effect clear {p} minecraft:resistance")
def stage(night=True):
    tc.drop_ember()
    for p in BOTH: passed(f"execute if entity @a[name={p},tag=le.class.knight]") and tc.setc(1, 2, 0, p)      # a knight takes a fifth less: the tests count the blows
    away(*BOTH); R("scoreboard objectives add le.thd minecraft.custom:minecraft.damage_taken")
    for p in BOTH:
        if passed(f"execute if entity @a[name={p},gamemode=spectator]") or passed(f"execute if entity @a[name={p},gamemode=creative]"): R(f"gamemode survival {p}")
        if not passed(f"execute if entity @a[name={p},tag=le.cinit]"): tc.setc(1, 2, 0, p)
        R(f"clear {p}"); R(f"attribute {p} minecraft:max_health base set 200"); R(f"attribute {p} minecraft:knockback_resistance base set 1"); R(f"attribute {p} minecraft:armor base set 0"); R(f"execute as {p} run function last_ember:sleep/set_awake {{ticks:0}}")
        for a in ("!sneak_off", "!fwd_off"): tc.act(p, a)
    safe(); R("weather clear 100000"); R("tick rate 20")
    for g in ("advance_time false", "spawn_monsters false", "send_command_feedback false"): R("gamerule " + g)
    R("difficulty normal"); R("time set %d" % (18000 if night else 6000)); R("scoreboard players set #open_r2 le.gate 1"); R("scoreboard players set #lit le.hb 0")
    R("kill @e[type=#last_ember:monsters,tag=!le.keep,x=-1262,y=64,z=158,distance=..60]"); R("kill @e[type=minecraft:item]")
def unstage():
    for p in BOTH: [R(f"attribute {p} minecraft:{a} base set {v}") for a, v in (("max_health", 20), ("knockback_resistance", 0))]; tc.act(p, "!sneak_off"); tc.act(p, "!fwd_off"); R(f"effect clear {p}")
def reset(*ids):
    for k in ids or IDS: R('function last_ember:contract/reset {id:"%s"}' % k)
    R("function last_ember:contract/r2/reset") if D in (ids or IDS) else None
def take(*ids):
    for k in ids: R('function last_ember:contract/give {id:"%s"}' % k)
def state(k, s): R('function last_ember:contract/state {id:"%s",s:%d}' % (k, s))
def crouch(p, x, y, z, t=1.3):
    if blk(x, int(y) , z, "#minecraft:slabs"): y = int(y) + 0.5
    tpp(p, x + 0.5, y, z + 0.5); time.sleep(0.3); tc.act(p, "!sneak_on"); time.sleep(t); tc.act(p, "!sneak_off"); time.sleep(0.2)
class Pin:
    """a thread that repeats a command (keeps somebody at a place)"""
    def __init__(self, *cmds, step=0.1): self.c, self.on, self.s = cmds, True, step; threading.Thread(target=self.run, daemon=True).start()
    def run(self):
        r = load("rcon")
        while self.on: [r.run(c) for c in self.c]; time.sleep(self.s)
    def stop(self): self.on = False; time.sleep(0.4)

# ================================================================== build, board
def t_build():
    print("[build]"); r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/hunt_check.py")], capture_output=True, text=True); print("   " + r.stdout.strip().split("\n")[-1])
    chk("hunt_check: the points on the blocks of the world", r.returncode == 0, r.stdout[-600:])
    txt = open(os.path.join(ROOT, "contracts/contracts.txt"), encoding="utf-8").read(); chk("the R2 lines: 3 contracts for two, 13 clues, the ritual, the ribbon", all(len(re.findall(p, txt, re.M)) == n for p, n in (("^contract r2_.*duo=1", 3), ("^clue r2_", 13), ("^ritual r2_maiden", 1), ("^item r2_ribbon", 1))))
def t_board():
    print("[board]"); stage(); reset(); R("scoreboard players set #open_r2 le.gate 0"); time.sleep(2.2); chk("R2 shut: nothing in slots 4..6 (state 0)", [S(k, "s") for k in IDS] == [0, 0, 0], [S(k, "s") for k in IDS])
    R("scoreboard players set #open_r2 le.gate 1"); time.sleep(2.2); chk("R2 open: three contracts (state 1)", [S(k, "s") for k in IDS] == [1, 1, 1], [S(k, "s") for k in IDS])
    for n in SLOTS:
        R("tp Cam %s %s %s 0 0" % tuple(BOARD)); time.sleep(0.4)
        b = pos("@e[type=minecraft:interaction,tag=le.cboard,scores={le.cslot=%d},limit=1]" % (100 + n)); box[n] = b
    chk("their click boxes stand on the board", all(box.values()), box)
    def win(n):
        n0 = sc("#clicks"); b = box[n]
        for _ in range(4):
            tc.face("Cam", b[0], BOARD[1], BOARD[2], b[0], b[1] + 0.4, b[2]); time.sleep(0.7); tc.act("Cam", "!use"); time.sleep(0.8)
            if sc("#clicks") > n0: break
        return sc("#clicks") > n0
    R("gamemode spectator Cam2"); time.sleep(1.4); a = win(4); num_ = {k: int(re.search(r"le\.ctake set (\d+)", open(os.path.join(ROOT, "datapack/data/last_ember/dialog/contract/%s.json" % k), encoding="utf-8").read()).group(1)) for k in IDS}
    R("execute as Cam run trigger le.ctake set %d" % num_[G]); time.sleep(0.8); chk("a real click opens the window; alone in the game it is not taken", a and S(G, "s") == 1, (a, S(G, "s"), num_))
    R("gamemode survival Cam2"); tpp("Cam2", BOARD[0] + 2, BOARD[1], BOARD[2] - 1); time.sleep(1.4)
    for n, k in SLOTS.items(): R("dialog clear Cam"); a = win(n); R("execute as Cam run trigger le.ctake set %d" % num_[k]); time.sleep(0.8); R("dialog clear Cam"); chk(f"two in the game: slot {n}, a click and the button: {k} taken", a and S(k, "s") == 2, (a, S(k, "s"), sc("#slot")))
    tc.act("Cam", "!sneak_off"); reset()
box = {}
# ================================================================== the ghoul
GM = ME(G)
def at_harbor():
    tpp("Cam", -1249.5, 64, 158.5); tpp("Cam2", -1249.5, 64, 160.5); wait(lambda: passed("execute if loaded -1272 61 158 if loaded -1230 70 150 if entity @a[name=Cam,x=-1250,y=64,z=158,distance=..6]"), 20); time.sleep(1.5)
def ghoul(at=(-1270.5, 64, 148.5), at2=None):
    """night, the ghoul alive in its water, state 1"""
    stage(); at_harbor(); reset(G); take(G); state(G, 3); tpp("Cam", *at); tpp("Cam2", *(at2 or at)); time.sleep(0.3); R("execute positioned -1271.5 61 158.5 run function last_ember:contract/gen/spawn_r2_ghoul"); R("scoreboard players set #r2_ghoul_s le.ct 4")
    return wait(lambda: ms(G) == 1, 8)
def leapt(t=14): R("scoreboard players set #g_leap le.hun 0"); return wait(lambda: ms(G) == 3, t, 0.05)
def on_boards(t=16): return wait(lambda: ms(G) == 4, t, 0.05)
def t_ghoul_trail():
    print("[ghoul: the trail]"); stage(False); at_harbor(); reset(G); wait(lambda: count("@e[type=#last_ember:displays,tag=le.cdh_g]") == 0, 8); n0 = count("@e[type=#last_ember:displays,tag=le.cdh_g]"); take(G); R("scoreboard players set #r2_ghoul_g le.ct 9999"); tpp("Cam2", -1249.5, 64, 160.5)
    crouch("Cam", *GHOUL["clues"][1]); n1 = count("@e[type=#last_ember:displays,tag=le.cdh_g]"); chk("the second clue first: nothing; the props lie there only since it was taken (%d, %d)" % (n0, n1), S(G, "cl") == 1 and n0 == 0 and n1 > 10, (S(G, "cl"), n0, n1))
    for k, p in enumerate(GHOUL["clues"], 1): crouch("Cam", *p); chk(f"clue {k}", S(G, "cl") == k + 1 or S(G, "s") == 3, (S(G, "cl"), S(G, "s"), pos("Cam")))
    chk("the trail read: state 3; by day nothing comes", S(G, "s") == 3 and S(G, "w") == 0, (S(G, "s"), S(G, "w"))); time.sleep(2.5); chk("still no double of a prop", count("@e[type=#last_ember:displays,tag=le.cdh_g]") == n1)
    reset(G); time.sleep(2.2); chk("the contract gone: the props too", count("@e[type=#last_ember:displays,tag=le.cdh_g]") == 0)
def t_guard():
    print("[ghoul: its brood on a reader, by day]"); stage(False); at_harbor(); H = "@e[type=minecraft:husk,tag=le.brood_r2_ghoul]"; got = []; seen = 0
    for p in (GHOUL["clues"][1], GHOUL["clues"][2], GHOUL["clues"][3], GHOUL["clues"][1], GHOUL["clues"][3]):
        tpp("Cam", p[0] + 0.5, p[1], p[2] + 0.5, 90); time.sleep(0.5); reset(G); take(G); R("scoreboard players set #r2_ghoul_cl le.ct %d" % (GHOUL["clues"].index(p) + 1)); tpp("Cam", p[0] + 0.5, p[1], p[2] + 0.5, 90); time.sleep(0.4); tc.act("Cam", "!sneak_on"); wait(lambda: count(H) >= 1, 5, 0.05)
        a = pos("Cam"); u = count(H)
        for q in [[float(v) for v in re.findall(r"(-?\d+\.?\d*)d", l)] for l in re.findall(r"\[[^\]]*\]", R(f"execute as {H} run data get entity @s Pos"))]:
            if q:
                yaw = math.degrees(math.atan2(-(q[0] - a[0]), q[2] - a[2])); off = abs((yaw - 90 + 180) % 360 - 180); got.append((round(d2(q, a), 1), round(q[1], 1), round(off), blk(math.floor(q[0]), math.floor(q[1]), math.floor(q[2]), "minecraft:water")))
        tc.act("Cam", "!sneak_off"); time.sleep(0.8)
    print("        ", got); chk("they stand 6..13 from the reader, on the level of the street or the pier, dry", len(got) >= 6 and all(5.5 <= g[0] <= 13 and 62.5 <= g[1] <= 68 and not g[3] for g in got), got); chk("not in his sight (at least 60 degrees off)", all(g[2] >= 55 for g in got), got)
    time.sleep(6); chk("by day they do not burn, the name «Утопленник»", count(H) >= 1 and not re.search(r"Fire: [1-9]", R(f"data get entity {H[:-1]},limit=1]")) and "Утопленник" in R(f"data get entity {H[:-1]},limit=1] CustomName"), (count(H), re.findall(r"Fire: \S+", R(f"data get entity {H[:-1]},limit=1]")), R(f"data get entity {H[:-1]},limit=1] CustomName")))
    R(f"execute as {H[:-1]},limit=1] run tag @s add le.wet_"); away(*BOTH); at_harbor(); tpp("Cam", -1249.5, 64, 158.5); pin = Pin("tp @e[tag=le.wet_] -1272.5 58 158.5"); r = wait(lambda: count("@e[tag=le.wet_]") == 0, 14, 0.5); pin.stop(); chk("ten seconds in the water: gone (no zombie of it)", r and count("@e[type=minecraft:zombie,x=-1272,y=60,z=158,distance=..20]") == 0); reset(G)
def t_ghoul_night():
    print("[ghoul: at night]"); stage(); at_harbor(); reset(G); take(G); tpp("Cam", -1270.5, 64, 148.5); tpp("Cam2", -1249.5, 64, 158.5); state(G, 3); a = wait(lambda: S(G, "w") > 10, 5); w = S(G, "w"); R("scoreboard players set #r2_ghoul_w le.ct 2")
    b = wait(lambda: S(G, "m") == 1, 6); time.sleep(0.3); p = pos(GM); chk(f"the warning ({w} s), then it is in its water ({[round(v, 1) for v in p] if p else p})", a and b and p and -1279 <= p[0] <= -1263 and 150 <= p[2] <= 167 and p[1] < 61.5, (a, b, p)); frail("Cam"); [dmg(q, True) for q in BOTH]
    r = leapt(); q = pos(GM); chk("it leaps", r); wait(lambda: ms(G) == 4, 3, 0.05); time.sleep(0.2); chk(f"the fight (state 4); the leap: 8 and the rotten wound ({dmg('Cam') / 10})", S(G, "s") == 4 and dmg("Cam") >= 80 and ("poison" in R("data get entity Cam active_effects") or passed("execute if entity @a[name=Cam,tag=le.wound]")), (S(G, "s"), dmg("Cam")))
    e = hu("g_sx"), hu("g_sz"), hu("g_ex"), hu("g_ez"); l = math.hypot(e[0] - e[2], e[1] - e[3]) / 100; chk(f"the leap of {l:.1f} blocks (4..9)", 3.5 <= l <= 9.5, e); chk("the next one not within 6 s", hu("g_leap") > 60, hu("g_leap"))
    sp = lambda: tc.num(R(f"attribute {GM} minecraft:movement_speed get")); R(f"tp {GM} -1262.5 64 149.5"); safe("Cam"); tpp("Cam", -1259.5, 64, 148.5); time.sleep(1); near = sp(); wet = hu("g_wet"); tpp("Cam", -1246.5, 64, 157.5); pin = Pin(f"tp {GM} -1244.5 64 157.5"); time.sleep(1.2); far_ = sp(); w2 = hu("g_wet"); pin.stop()
    chk(f"further than 3 from water 0.6 of its speed ({near:.3f} {far_:.3f})", wet == 1 and w2 == 0 and abs(far_ / near - 0.6) < 0.03, (near, far_, wet, w2)); chk("no weapon, its own skin, the name", "trident" not in R(f"data get entity {GM} equipment") and "hunt_ghoul" in R(f"data get entity {GM} equipment") and "Трупоед" in R(f"data get entity {GM} CustomName")); reset(G)
def t_dash():
    print("[ghoul: every leap ends on free boards]"); ghoul(); P = [(-1278, 147), (-1275, 149), (-1271, 146), (-1267, 148), (-1262, 149), (-1257, 147), (-1253, 148), (-1249, 151), (-1249, 163), (-1257, 168), (-1267, 169)]; res = []
    for x, z in P:
        [tpp(p, x + 0.5, 64, z + 0.5) for p in BOTH]; R(f"execute as {GM} at @s unless score @s le.hus matches 1 run function last_ember:contract/k/harbor_ghoul/travel"); wait(lambda: ms(G) == 1, 5); a = leapt(12); b = on_boards(3); time.sleep(0.1); q = pos(GM); free = q and blk(math.floor(q[0]), math.floor(q[1] + 0.1), math.floor(q[2]), "#last_ember:blink_pass") and blk(math.floor(q[0]), math.floor(q[1] + 1.1), math.floor(q[2]), "#last_ember:blink_pass")
        print("        ", x, z, a, b, q, flush=True); res.append((x, z, a and b, round(d2(q, (x + 0.5, 0, z + 0.5)), 1) if q else None, bool(free) and q[1] >= 63))
    chk("eleven places: a leap to each, free cells, not into the piles", all(r[2] and r[3] is not None and r[3] < 3.5 and r[4] for r in res), [r for r in res if not (r[2] and r[3] < 3.5 and r[4])]); reset(G)
def dived(t=6):
    """it dives: the point it comes up again, and its distance to the nearest player"""
    a = wait(lambda: ms(G) in (5, 6), t, 0.05); t0 = time.time(); b = wait(lambda: ms(G) == 1, 8, 0.05); t1 = time.time() - t0; q = pos(GM); return a and b, t1, q, min(dist(q, pos(p)) for p in BOTH) if q else 0
def t_dive():
    print("[ghoul: the dive]"); ghoul(); leapt(); on_boards(); h0 = hp(G); [hurt(G, 14) or time.sleep(0.6) for _ in range(3)]; lost_ = h0 - hp(G); r, t, q, d = dived()
    chk(f"{lost_:.0f} lost: it dives, up again after {t:.1f} s, {d:.1f} from the nearest", r and 2.5 <= t <= 5.5 and d >= 5.9, (r, t, q, d)); chk("in free water, head out", q and blk(math.floor(q[0]), 61, math.floor(q[2]), "minecraft:water") and 60.4 <= q[1] <= 61.3, q); h1 = hp(G); hurt(G, 10); time.sleep(0.4); chk("in the water it is hurt as usual", hp(G) < h1, (h1, hp(G)))
    R("scoreboard players set #g_loss le.hun 0"); leapt(); on_boards(); t0 = time.time(); a = wait(lambda: ms(G) in (5, 6), 16, 0.05); t1 = time.time() - t0; chk(f"not hurt: it dives after {t1:.1f} s on the boards", a and 8.5 <= t1 <= 12, t1); pts = []
    for _ in range(5):
        r, t, q, d = dived(); pts.append((r, [round(v, 1) for v in q], round(d, 1))); wait(lambda: ms(G) == 1, 5); R(f"execute as {GM} at @s run function last_ember:contract/k/harbor_ghoul/travel"); time.sleep(0.3)
    chk("five more dives: never nearer than 6 to anybody", all(p[0] and p[2] >= 5.9 for p in pts), pts); reset(G)
def spd(): return round(tc.num(R(f"attribute {GM} minecraft:movement_speed get")), 3)
def loss(n=20, cid=G, by="Cam"): time.sleep(0.6); h = hp(cid); hurt(cid, n, by); time.sleep(0.3); return h - hp(cid)
def t_light():
    print("[ghoul: a lamp]"); ghoul((-1262.5, 64, 147.5)); leapt(); on_boards(); pin = Pin(f"tp {GM} -1262.5 64 147.5", "tp @a -1262.5 64 149.5"); time.sleep(0.7); s0 = spd(); a = loss(); R("scoreboard players set #g_loss le.hun 0"); old = "minecraft:air"
    R("setblock -1261 64 147 minecraft:lantern"); time.sleep(1.0); s1 = spd(); b = loss(); R(f"scoreboard players set {GM} le.hut 250"); R("scoreboard players set #g_loss le.hun 400"); time.sleep(2.5); c = ms(G); chk(f"by a lamp: hurt {b / a:.2f} times (1.25), speed {s1 / s0:.2f} (0.7), no dive", abs(b / a - 1.25) < 0.05 and abs(s1 / s0 - 0.7) < 0.03 and c == 4, (a, b, s0, s1, c))
    R("setblock -1261 64 147 minecraft:air"); d = wait(lambda: ms(G) in (5, 6), 3, 0.05); pin.stop(); chk("the lamp gone: down it goes", d, ms(G)); wait(lambda: ms(G) == 1, 8); R("scoreboard players set #g_loss le.hun 0"); leapt(); on_boards(); give("Cam", "weapon.mainhand", "minecraft:torch"); time.sleep(1); chk("a torch in a hand is no lamp (it is put down for it)", hu("g_lit") == 0); reset(G)
BURN = ("scoreboard players operation #litn le.hb = #day le.hb", "scoreboard players set #lit le.hb 1")
def beacon():
    """the fire in the bowl as a click lights it: for this night (#litn), else harbor/dawn puts it out at once"""
    [R(c) for c in BURN]
def t_lighthouse():
    print("[ghoul: the lighthouse]"); ghoul(); beacon(); leapt(); on_boards(); pin = Pin(*BURN, step=0.3); time.sleep(1); R(f"scoreboard players set {GM} le.hut 250"); R("scoreboard players set #g_loss le.hun 400"); time.sleep(2); chk("the fire in the bowl: no dive, slower without a lamp", ms(G) == 4 and hu("g_lit") == 1, (ms(G), hu("g_lit")))
    R("scoreboard players set #g_loss le.hun 0"); R(f"data modify entity {GM} Health set value 575f"); wait(lambda: S(G, "hf") == 1, 3); time.sleep(1); R(f"execute as {GM} at @s run function last_ember:contract/k/harbor_ghoul/travel"); [tpp(p, -1249.5, 64, 158.5) for p in BOTH]; time.sleep(7); n = count("@e[type=minecraft:drowned,tag=le.brood_r2_ghoul]"); chk(f"8 s with nobody near its water: it and its two ({n}) are not sent away", count("@e[tag=le.ct_r2_ghoul,tag=le.cmain]") == 1 and n == 2, (count("@e[tag=le.ct_r2_ghoul,tag=le.cmain]"), n)); pin.stop(); R("scoreboard players set #lit le.hb 0"); reset(G)
def t_brood():
    print("[ghoul: half]"); ghoul(); leapt(); on_boards(); B = "@e[type=minecraft:drowned,tag=le.brood_r2_ghoul]"; R(f"data modify entity {GM} Health set value 575f"); wait(lambda: count(B) == 2, 4); time.sleep(0.4); n = count(B); q = [R(f"data get entity @e[type=minecraft:drowned,tag=le.brood_r2_ghoul,limit=1,sort={s}] equipment") for s in ("nearest", "furthest")]; chk("two drowned, no tridents", n == 2 and all("trident" not in v for v in q), (n, q))
    R(f"data modify entity {GM} Health set value 640f"); time.sleep(0.4); R(f"data modify entity {GM} Health set value 570f"); time.sleep(1); chk("once", count(B) == 2, count(B)); reset(G)
def t_reach():
    print("[ghoul: shot from where it can neither walk nor leap]"); ghoul(); leapt(); on_boards(); R("setblock -1260 64 147 minecraft:lantern"); [tpp(p, -1253.5, 72, 158.5) for p in BOTH]; pin = Pin("tp @a -1253.5 72 158.5"); t0 = time.time(); n = 0; st = []
    beacon(); p2 = Pin(*BURN, step=0.3)
    while time.time() - t0 < 14 and ms(G) == 4: hurt(G, 4); n += 1; time.sleep(0.6)
    t1 = time.time() - t0; t2 = time.time(); wait(lambda: (pos(GM) or [0, 99])[1] < 58.5, 18, 0.3); t2 = time.time() - t2; q = pos(GM); chk(f"players in the air over the bay, the lighthouse lit: it stands there {t1:.1f} s, after {t2:.1f} s more it is deep in the water ({[round(v, 1) for v in q]})", t1 < 12 and q[1] < 59.5 and t2 < 15, (t1, t2, q)); pin.stop(); p2.stop(); R("scoreboard players set #lit le.hb 0"); R("setblock -1260 64 147 minecraft:air"); reset(G)

# ================================================================== the scolopendra
CM = ME(C); AR = CENT["arena"]; CX, CZ = -853.5, -235.5; HEAD = "@e[type=minecraft:silverfish,tag=le.hcent,limit=1]"
def in_cave(p="Cam", x=CX, z=CZ + 6, yaw=0): tpp(p, x, 62, z, yaw)
def cent(wake=True, elite=False):
    """the contract taken, both in the hall (Cam north, Cam2 south), nobody heard; wake: it fights already (hus 1)"""
    stage(); [tpp(p, -845.5, 73, -191.5) for p in BOTH]; wait(lambda: passed("execute if loaded -854 62 -236 if entity @a[name=Cam,x=-845,y=73,z=-191,distance=..6]"), 20); time.sleep(1.0)
    R("team add t_hunt"); R("team modify t_hunt collisionRule never"); R("team join t_hunt @a")      # the elite of the hall is woken by the fight: nobody is pushed about by it (a pushed player walks)
    if not elite: still.append(Pin("execute as @e[tag=le.bwe_2] run data merge entity @s {NoAI:1b}", step=0.4)); R("tag @e[type=#last_ember:monsters,tag=!le.hcent,x=-854,y=62,z=-236,distance=..24] add le.tstill"); R("execute as @e[tag=le.tstill] run data merge entity @s {NoAI:1b}")
    reset(C); in_cave("Cam", CX - 5, CZ + 5, 180); in_cave("Cam2", CX + 5, CZ + 5, 180); time.sleep(1.2); R("scoreboard players set @a le.huh 0"); [R(f"scoreboard players set @a le.hu{k} 0") for k in "abcd"]; take(C); a = wait(lambda: S(C, "m") == 1 and pos(CM) is not None, 8); time.sleep(0.4)
    if wake: noise("Cam"); a = a and wait(lambda: ms(C, "le.ls") == 2, 3); R("scoreboard players set #c_first le.hun 0")
    return a
still = []
def uncave(): [p.stop() for p in still]; still.clear(); R("team remove t_hunt"); R("execute as @e[tag=le.tstill] run data merge entity @s {NoAI:0b}"); R("tag @e remove le.tstill"); reset(C)
def up(x=CX, z=CZ, who="Cam"):
    """it comes up at (x, z): a noise there"""
    in_cave(who, x, z); time.sleep(0.3); R("scoreboard players set #c_cool le.hun 0"); R("scoreboard players set #c_first le.hun 0")
    p = Pin(f"scoreboard players set {who} le.hua 5", step=0.15); r = wait(lambda: ms(C) in (4, 5), 12, 0.04); p.stop(); return r
def t_cent_trail():
    print("[scolopendra: the trail]"); stage(False); [tpp(p, -845.5, 73, -191.5) for p in BOTH]; time.sleep(3); reset(C); wait(lambda: count("@e[type=#last_ember:displays,tag=le.cdh_c]") == 0, 6); take(C); time.sleep(1)
    chk("taken: it lies under its hall already, invisible", wait(lambda: pos(CM) is not None, 8) and pos(CM)[1] < 61, pos(CM))
    for k, p in enumerate(CENT["clues"], 1): crouch("Cam", *p); chk(f"clue {k}", S(C, "cl") == k + 1 or S(C, "s") >= 3, (S(C, "cl"), S(C, "s"), pos("Cam")))
    chk("the trail read: state 3 (or 4: it has heard the steps at the last clue)", S(C, "s") in (3, 4), S(C, "s")); q = CENT["clues"][-1]; out = max(AR[0] - q[0], q[0] - AR[3], AR[2] - q[2], q[2] - AR[5]); chk(f"the last clue {out} from the hall (<= 3)", out <= 3); chk("the props lie there", count("@e[type=#last_ember:displays,tag=le.cdh_c]") == 39, count("@e[type=#last_ember:displays,tag=le.cdh_c]")); uncave()
def t_deaf():
    print("[scolopendra: deaf to who stands or sneaks]"); a = cent(False); chk("it waits under the hall (le.ls 0), two players in it stand still", a and ms(C, "le.ls") == 0, (a, ms(C, "le.ls"))); q = pos(CM); in_cave("Cam", q[0] + 2, q[2], 90); time.sleep(0.5); tc.act("Cam", "!sneak_on"); time.sleep(0.4)
    # sneaking for real, back and forth 2 from it
    for i in range(9): R("rotate Cam %d 0" % (0 if i % 2 else 180)); tc.act("Cam", "!fwd_on"); time.sleep(1.1); tc.act("Cam", "!fwd_off"); time.sleep(0.9)
    m = sc("Cam", "le.hua"); chk(f"twenty seconds of sneaking beside it: not found (walked {m})", ms(C, "le.ls") == 0 and dist(pos("Cam"), q) < 6, (ms(C, "le.ls"), pos("Cam"))); tc.act("Cam", "!sneak_off"); time.sleep(0.3)
    in_cave("Cam", CX - 5, CZ + 6, -90); time.sleep(0.3); tc.act("Cam", "!fwd_on"); b = wait(lambda: ms(C, "le.ls") == 2, 3, 0.05); tc.act("Cam", "!fwd_off"); chk("a few steps at a walk: it hears", b); R("scoreboard players set #c_first le.hun 0")
    uncave(); cent(); e = up(CX, CZ); wait(lambda: ms(C) == 6, 8); frail(); q = pos(CM); in_cave("Cam2", q[0] + 1.8, q[2], 90); in_cave("Cam", CX - 6, CZ + 6); time.sleep(1); R("effect clear Cam2 minecraft:poison"); dmg("Cam2", True); pin = Pin("scoreboard players set #c_sil le.hun 0", "scoreboard players set #c_up le.hun 200", step=0.3); time.sleep(10); u = ms(C); chk("standing 2 from it above the ground 10 s: no blow", e and dmg("Cam2") == 0, (e, u, dmg("Cam2")))
    hurt(C, 5, "Cam2"); time.sleep(0.15); h = sc("Cam2", "le.huh"); a = count("@a[name=Cam2,tag=le.hhd]"); time.sleep(2.2); b = count("@a[name=Cam2,tag=le.hhd]"); time.sleep(1.2); c = count("@a[name=Cam2,tag=le.hhd]"); chk(f"who hit it is heard 3 s ({h} ticks)", h >= 50 and (a, b, c) == (1, 1, 0), (h, a, b, c)); pin.stop(); chk("and bitten in that time", dmg("Cam2") > 0); uncave()
def poison(p):
    """(level, ticks left) of the poison on him, None = none"""
    m = re.search(r'\{[^{}]*"minecraft:poison"[^{}]*\}', R(f"data get entity {p} active_effects")); q = m and m.group(0); return (int((re.search(r"amplifier: (\d+)", q) or [0, 0])[1]) + 1, int(re.search(r"duration: (\d+)", q).group(1))) if q else None
def t_venom():
    """T-055: her bites only prolong poison I to 8 s; the venom of the lab and of the Mistress of the spiders still grows to II"""
    print("[scolopendra: the venom]"); cent(); e = up(CX, CZ); wait(lambda: ms(C) == 6, 8); frail(); R("effect clear @a minecraft:poison"); pin = Pin("scoreboard players set #c_sil le.hun 0", "scoreboard players set #c_up le.hun 400", "scoreboard players set #c_slam le.hun 200", step=0.2); in_cave("Cam", CX - 6, CZ + 6); v = []
    for i in range(3):
        q = pos(CM); in_cave("Cam2", q[0] + 1.5, q[2], 90); time.sleep(0.2); dmg("Cam2", True); R("tag Cam2 add le.hhd"); R(f"execute as {CM} at @s run function last_ember:contract/k/cave_centipede/bite"); time.sleep(0.12); v.append((dmg("Cam2"), poison("Cam2"))); time.sleep(2.5)
    chk("three bites 2.6 s apart: 8 each, poison I, 8 s again every time", e and all(d >= 80 and p and p[0] == 1 and 145 <= p[1] <= 160 for d, p in v), v); print("        (damage x 10, (level, ticks)):", v); n = sc("Cam2", "le.wven"); chk("the wound is on him, milk takes it off", n > 0 and (R("effect clear Cam2 minecraft:poison"), time.sleep(0.6), sc("Cam2", "le.wven") <= 0)[-1], (n, sc("Cam2", "le.wven"))); pin.stop(); uncave()
    R("effect clear Cam minecraft:poison"); a = []; [(R("execute as Cam at @s run function last_ember:wound/venom"), time.sleep(0.3), a.append(poison("Cam"))) for _ in range(2)]; chk("the venom of the others: I, then II", [p and p[0] for p in a] == [1, 2], a); R("effect clear Cam minecraft:poison")
def t_hunt():
    print("[scolopendra: under the ground]"); cent(False); in_cave("Cam", CX - 5, CZ + 5); in_cave("Cam2", CX + 5, CZ - 5); R("scoreboard players set #c_rum le.hun 9999"); noise("Cam"); wait(lambda: ms(C, "le.ls") == 2, 3, 0.05); t0 = time.time(); p = Pin("scoreboard players set Cam le.hua 5", step=0.15); wait(lambda: ms(C) == 4, 16, 0.05); t1 = time.time() - t0; p.stop(); q = pos(CM); chk(f"the first surfacing {t1:.1f} s after the first step, at the noise ({d2(q, pos('Cam')):.1f} away)", 10.3 <= t1 <= 13 and d2(q, pos("Cam")) < 1, (t1, q)); wait(lambda: ms(C) == 6, 8)
    v = []
    for hf in (0, 1):
        R("scoreboard players set #r2_centipede_hf le.ct %d" % hf); R(f"execute as {CM} at @s run function last_ember:contract/k/cave_centipede/burrow"); wait(lambda: ms(C) in (1, 2), 4, 0.05); R("scoreboard players set #c_cool le.hun 200"); far = (CX - 5.4, CZ - 5.4) if not hf else (CX + 5.4, CZ + 5.4); near = (-far[0] + 2 * CX, -far[1] + 2 * CZ)
        in_cave("Cam", *near); time.sleep(0.2); noise("Cam"); wait(lambda: d2(pos(CM), pos("Cam")) < 0.8, 6, 0.05); in_cave("Cam", *far); time.sleep(0.2); noise("Cam"); time.sleep(0.5); s0 = pos(CM); g0 = int(re.search(r"(\d+)", R("time query gametime").split("is")[-1]).group(1)) if False else sc("#gt", "le.l"); time.sleep(1.2); s1 = pos(CM); g1 = sc("#gt", "le.l"); v.append(d2(s0, s1) / max(1, g1 - g0) * 20)
    chk(f"5 blocks a second, 5.8 from half health ({v[0]:.2f}, {v[1]:.2f})", abs(v[0] - 5) < 0.45 and abs(v[1] - 5.8) < 0.5, v)
    uncave(); cent(); frail(); [dmg(p, True) for p in BOTH]; in_cave("Cam2", CX + 2.3, CZ); e = up(CX, CZ); time.sleep(0.3); a = (dmg("Cam"), dmg("Cam2")); in_ = "hit" ; chk(f"surfacing: 8 and the quake to both within 3, no venom ({a})", e and a[0] == 80 and a[1] == 80 and "poison" not in R("data get entity Cam2 active_effects"), a); uncave()
HB = "@e[type=minecraft:interaction,tag=le.hbox]"; XD = dict(os.environ, DISPLAY=os.environ.get("LE_XDISPLAY", ":99"))
def xdo(*a): return subprocess.run(["xdotool", *map(str, a)], env=XD, capture_output=True, text=True).stdout.strip()
def grab():
    """the window of the client Cam (the largest of the game's) takes the mouse: from now on xdo("click", 1) is a real left click of the player"""
    if not (shutil.which("xdotool") and shutil.which("xwininfo")): raise SystemExit("the real clicks need xdotool and xwininfo: apt-get install -y xdotool x11-utils")
    w = max((int(g[1]), g[0], int(g[2]), int(g[3])) for g in re.findall(r'(0x\w+) "Minecraft 26\.3.*?(\d+)x\d+\+-?\d+\+-?\d+\s+\+(-?\d+)\+(-?\d+)', subprocess.run(["xwininfo", "-root", "-tree"], env=XD, capture_output=True, text=True).stdout))
    xdo("windowraise", w[1]); xdo("windowfocus", w[1]); xdo("mousemove", w[2] + 200, w[3] + 200); time.sleep(0.5); xdo("click", 1); time.sleep(0.8)
def punch(x, z, tx, ty, tz):
    """Cam at (x, z) looks at a point and clicks: the health it cost (the sword is charged again)"""
    h = hp(C); tc.face("Cam", x, 62, z, tx, ty, tz); time.sleep(0.65); xdo("click", 1); time.sleep(0.45); return round(h - hp(C), 1)
def ahead():
    """the unit vectors to its front and to its left"""
    a = math.radians(float(re.search(r"\[(-?[\d.]+)f", R(f"data get entity {CM} Rotation")).group(1))); return (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
def triples(sel): return [tuple(float(v) for v in m) for m in re.findall(r"\[(-?[\d.E-]+)d, (-?[\d.E-]+)d, (-?[\d.E-]+)d\]", R(f"execute as {sel} run data get entity @s Pos"))]
def sizes(): return re.findall(r"data: (-?[\d.]+)f", R(f"execute as {HB} run data get entity @s height"))
LOW = ["0.75", "0.75", "0.72", "0.7", "0.68", "0.65", "0.62", "0.6", "0.56", "0.55"]
def onend(ds):
    """real clicks at the body on end, from its front and its side, `ds` from it: the belly low, the belly high, the head"""
    q = pos(CM); f, l = ahead(); r = []
    for nm, (ux, uz) in (("front", f), ("side", l)):
        for d in ds:
            for what, y in (("belly low", 63.0), ("belly high", 64.2), ("head", 65.3)): r.append((nm, d, what, punch(q[0] + ux * d - f[0] * 0.8, q[2] + uz * d - f[1] * 0.8, q[0] - f[0] * 1.2, y, q[2] - f[1] * 1.2), ms(C)))
    return r
def t_ambush():
    print("[scolopendra: the ambush (real clicks of the client Cam)]"); cent(); give("Cam", "weapon.mainhand", "minecraft:iron_sword"); grab(); in_cave("Cam", CX + 6, CZ + 6); e = up(CX, CZ, "Cam2"); in_cave("Cam2", CX - 6, CZ + 5); wait(lambda: ms(C) == 5, 3, 0.05); t0 = time.time()
    # its four seconds as they are: two blows of who was not heard, a third when they are over
    def one(): q = pos(CM); f, l = ahead(); return punch(q[0] + l[0] * 2 - f[0], q[2] + l[1] * 2 - f[1], q[0] - f[0] * 1.2, 63.2, q[2] - f[1] * 1.2)
    a, b = one(), one(); t1 = time.time() - t0; wait(lambda: ms(C) == 6, 5, 0.05); pin = Pin("scoreboard players set #c_sil le.hun 0", "scoreboard players set #c_up le.hun 400", "scoreboard players set #c_slam le.hun 100", step=0.2); time.sleep(max(0.3, 4.6 - (time.time() - t0)))
    def seg(): q = triples(HB)[2]; return punch(q[0] + 1.8, q[2], q[0], q[1] + 0.35, q[2])
    c = next((v for v in (seg() for _ in range(4)) if v), 0); chk(f"who was not heard hurts it {a / max(c, 0.1):.2f} times (1.75), also a second time ({b / max(c, 0.1):.2f}); after its four seconds once ({c})", e and c > 0 and abs(a / c - 1.75) < 0.06 and abs(b / c - 1.75) < 0.06 and t1 < 4, (a, b, c, t1))
    chk("after the four seconds its belly is hidden again", wait(lambda: "belly" not in R("data get entity @e[type=minecraft:item_display,tag=le.cs1,limit=1] item"), 5)); pin.stop(); uncave()
    # on end (held there): twelve clicks
    cent(); give("Cam", "weapon.mainhand", "minecraft:iron_sword"); in_cave("Cam", CX, CZ + 7); e = up(CX, CZ, "Cam2"); in_cave("Cam2", CX + 7, CZ + 2); wait(lambda: ms(C) == 5, 6, 0.04); pin = Pin(f"scoreboard players set {CM} le.hut 10", "scoreboard players set #c_amb le.hun 60", "scoreboard players set #c_up le.hun 400", "scoreboard players set #c_sil le.hun 0", step=0.1); time.sleep(0.8); r = onend((2.0, 2.7)); n = sum(1 for v in r if v[3] > 0)
    chk(f"on end: {n} of 12 real clicks hurt it (>= 11)", e and n >= 11 and all(v[4] == 5 for v in r), r); chk("every one of them 1.75 times", all(abs(v[3] / c - 1.75) < 0.08 for v in r if v[3] > 0) if c else False, (c, r)); pin.stop()
    full = lambda: R(f"execute store result entity {CM} Health float 1 run attribute {CM} minecraft:max_health get"); full()
    # it lies down again and crawls: the boxes go with the segments, in their size
    wait(lambda: ms(C) == 6, 6); pin = Pin("scoreboard players set #c_sil le.hun 0", "scoreboard players set #c_up le.hun 400", "scoreboard players set #c_slam le.hun 100", "scoreboard players set Cam2 le.hua 5", step=0.2); chk("down: the boxes have the size of their segments again", sizes() == LOW, sizes())
    for i in range(8): in_cave("Cam2", CX + (6 if i % 2 else -6), CZ + 5); time.sleep(0.9)       # away from the elite of the hall: it would take the click
    r = []
    for i in range(5):                                          # it walks: the player follows the segment with his eyes until the click
        P_ = [k for k, q in enumerate(triples(HB)) if k and q[1] > 61.5]; k = P_[i % len(P_)] if P_ else 1; time.sleep(0.6); h = hp(C); q = triples(HB)[k]; tc.face("Cam", q[0] + 1.7, 62, q[2], q[0], q[1] + 0.35, q[2]); time.sleep(0.35); v = triples(HB)[k]; w = pos("Cam"); dx, dy, dz = v[0] - w[0], v[1] + 0.35 - w[1] - 1.62, v[2] - w[2]; R("rotate Cam %.1f %.1f" % (math.degrees(math.atan2(-dx, dz)), -math.degrees(math.atan2(dy, math.hypot(dx, dz))))); time.sleep(0.12); xdo("click", 1); time.sleep(0.45); r.append((k, round(v[1], 1), round(h - hp(C), 1), round(d2(v, pos("Cam")), 1)))
    chk("crawling: 5 of 5 real clicks at its segments", all(v[2] > 0 for v in r), r)
    A, B_ = triples(HB), triples("@e[type=minecraft:item_display,tag=le.cseg]"); d = max(dist(u, v) for u, v in zip(A, B_)); chk(f"every box at its segment ({d:.1f})", len(A) == len(B_) == 10 and d < 1.2, (A, B_)); pin.stop()
    # the windup of the blow of its body
    in_cave("Cam2", CX + 6, CZ + 6); wait(lambda: ms(C) == 6, 8); pin = Pin("scoreboard players set #c_sil le.hun 0", "scoreboard players set #c_up le.hun 400", step=0.3); R(f"execute as {CM} at @s run function last_ember:contract/k/cave_centipede/slam_start"); p2 = Pin(f"scoreboard players set {CM} le.hut 6", step=0.1); time.sleep(0.8); r = onend((2.0,)); n = sum(1 for v in r if v[3] > 0)
    chk(f"the windup of the body blow: {n} of 6 real clicks (>= 5)", n >= 5 and all(v[4] == 7 for v in r), r); full(); p2.stop(); ok_ = wait(lambda: ms(C) == 6, 5, 0.05); chk("after the blow the boxes are low again", ok_ and sizes() == LOW, sizes()); pin.stop()
    # killed on end: nothing of it stays in the air
    R(f"execute as {CM} at @s run function last_ember:contract/k/cave_centipede/slam_start"); time.sleep(0.3); R(f"data merge entity {CM} {{Health:501f}}"); hurt(C, 40); time.sleep(0.6); A = triples(HB) + triples("@e[type=minecraft:item_display,tag=le.cseg]"); chk("killed on end: its body lies on the floor", ms(C, "le.ls") == 3 and max(q[1] for q in A) < 63 and sizes() == LOW, (ms(C, "le.ls"), A)); chk("and is gone after its death", wait(lambda: count("@e[tag=le.hbody]") == 0 and count("@e[tag=le.hcent]") == 0, 8)); uncave()
def t_orphan():
    print("[scolopendra: a body without its carrier]"); HBD = "@e[tag=le.hbody]"; R("function last_ember:lab/clear"); cent(); tpp("Cam2", -845.5, 73, -191.5); R("execute positioned -842.5 73 -194.5 run function last_ember:lab/fish/spawn"); time.sleep(1); n0 = count("@e[tag=le.cseg,tag=!le.hbody]"); up(CX, CZ, "Cam"); a = count(HBD); R("difficulty peaceful"); time.sleep(1); b = (count("@e[tag=le.hcent]"), count(HBD)); R('function last_ember:contract/reset {id:"r2_centipede"}'); time.sleep(0.3)
    chk(f"peaceful in the fight, contract/reset: nothing of it stays (21 parts were there: {a}; without the carrier {b})", a == 21 and b[0] == 0 and count(HBD) == 0 and count("@e[tag=le.hcp]") == 0, (a, b, count(HBD))); R("difficulty easy"); [p.stop() for p in still]; still.clear()
    cent(); up(CX, CZ, "Cam"); a = count(HBD); R("difficulty peaceful"); t0 = time.time(); g = wait(lambda: count(HBD) == 0, 12, 0.3); t1 = time.time() - t0; R("difficulty easy"); chk(f"without a reset: gone by itself after {t1:.0f} s", a == 21 and g and t1 > 2, (a, count(HBD)))
    chk(f"a sample of the lab beside it is not touched ({n0} segments; peaceful takes its carrier only)", n0 >= 10 and count("@e[tag=le.cseg,tag=!le.hbody]") == n0, (n0, count("@e[tag=le.cseg]"))); R("function last_ember:lab/clear"); R("kill @e[tag=le.cseg]"); uncave()
def t_quiet():
    print("[scolopendra: silence]"); cent(); e = up(CX, CZ); wait(lambda: ms(C) == 6, 8); in_cave("Cam", CX - 6, CZ + 6); hurt(C, 20); time.sleep(3.3); h0 = hp(C); t0 = time.time(); a = wait(lambda: ms(C) in (8, 1, 2), 12, 0.05); t1 = time.time() - t0; wait(lambda: ms(C) == 1, 5); w = []; [(w.append(pos(CM)), time.sleep(0.3)) for _ in range(11)]; p0, p1, p2 = w[0], w[5], w[10]; way = sum(d2(u, v) for u, v in zip(w, w[1:])); chk(f"8 s of silence (seen {t1:.1f}): it burrows and goes round, its health the same", e and a and t1 < 9 and ms(C) == 1 and way > 5 and p1[1] < 61 and hp(C) == h0, (t1, way, ms(C), p0, p1, p2, h0, hp(C))); uncave()
def t_arena():
    print("[scolopendra: never out of its hall]"); cent(); mx = [0.0]; W = [(-863, -245), (-844, -226), (-861, -228), (-846, -243), (-848, -224), (-856, -246)]; T0 = time.time(); segs = 0
    while time.time() - T0 < 50:
        x, z = W[int((time.time() - T0) / 5) % len(W)]
        R("scoreboard players set #c_cool le.hun 0"); R(f"execute positioned {x} 62 {z} run tp @e[type=minecraft:marker,tag=le.hcp] ~ 60.5 ~"); R("tp Cam %d 62 %d" % (max(-861, min(-846, x)), max(-243, min(-228, z)))); noise("Cam")
        for l in re.findall(r"\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d\]", R("execute as @e[type=minecraft:item_display,tag=le.cseg] run data get entity @s Pos") + R(f"data get entity {CM} Pos")): x_, z_ = float(l[0]), float(l[2]); segs += 1; mx[0] = max(mx[0], AR[0] - x_, x_ - AR[3] - 1, AR[2] - z_, z_ - AR[5] - 1)
        time.sleep(0.15)
    chk(f"50 s of chases to its corners: the farthest part {mx[0]:.1f} beyond the hall (<= 2; {segs} looks)", segs > 200 and mx[0] <= 2.0, (mx, segs)); uncave()

# ================================================================== the maiden
MM = ME(D); CI = MAIDEN["circle"]; CC = (CI[0] + 0.5, CI[1], CI[2] + 0.5); VIAL = "loot last_ember:holy/vial"
def lake(alive=True, s=4):
    """(her clothes come off no sooner than a second after she is there: at once, and the client keeps the picture of the summon) midnight at the southern shore; she lives (hidden, state hus 1); Cam in the circle's west, Cam2 beside"""
    stage(); tpp("Cam", -934.5, 53, -193.5); tpp("Cam2", -932.5, 53, -193.5); wait(lambda: passed("execute if loaded -944 51 -213 if loaded -900 53 -194 if entity @a[name=Cam,x=-934,y=53,z=-193,distance=..6]"), 20); time.sleep(1.5); reset(D); take(D); state(D, 3)
    if not alive: return True
    R("execute positioned -943.5 50.5 -212.5 run function last_ember:contract/gen/spawn_r2_maiden"); R("scoreboard players set #r2_maiden_s le.ct %d" % s); r = wait(lambda: ms(D, "le.ls") == 1, 4); time.sleep(1.0); R(f"scoreboard players set {MM} le.hut 88"); return r and wait(lambda: ms(D, "le.ls") == 2, 4)
def holdm(x, z): return Pin(f"tp {MM} {x} 53 {z}")
def ribbon(p="Cam"): R(f"item replace entity {p} weapon.mainhand with minecraft:air"); R(f"execute as {p} run function last_ember:contract/gen/item_r2_ribbon"); time.sleep(0.2); return passed(f'execute if items entity {p} weapon.mainhand *[minecraft:custom_data~{{le_citem:"r2_ribbon"}}]')
def give_vial(p, n=1): [R(f"loot give {p} loot last_ember:holy/vial") for _ in range(n)]
def bare(): e = R(f"data get entity {MM} equipment"); return "Found no elements" in e or not re.search(r'id: "', e)
def invis(): return "invisibility" in R(f"data get entity {MM} active_effects")
def t_song():
    print("[maiden: she comes]"); lake(False); a = wait(lambda: S(D, "w") > 15, 6); w = S(D, "w"); R("scoreboard players set #r2_maiden_w le.ct 3"); b = wait(lambda: S(D, "m") == 1, 8); q = pos(MM); chk(f"the song {w} s, she rises in the water {d2(q, pos('Cam')) if q else 0:.0f} from the players", a and b and q and d2(q, pos("Cam")) >= 15.5 and blk(math.floor(q[0]), 51, math.floor(q[2]), "minecraft:water"), (a, b, q))
    c = wait(lambda: not bare() and not invis(), 3); t0 = time.time(); wait(lambda: ms(D, "le.ls") == 2, 8); t1 = time.time() - t0; time.sleep(0.3); chk(f"seen {t1:.1f} s, then gone", c and 3 <= t1 <= 5.5 and bare() and invis(), (c, t1, bare(), invis())); reset(D)
def t_echo():
    print("[the maiden: the first clue and the echo of the sword 7]"); K = MAIDEN["clues"][0]; stage(False); tpp("Cam2", -930.5, 53, -193.5); tpp("Cam", -915.5, 53, -193.5); time.sleep(4); reset(D); R("tag Cam remove le.echo7"); R("scoreboard players set #cd7 le.sw 0"); R("function last_ember:swords/gen/stop_7"); take(D); time.sleep(1); hears = lambda: count("@a[name=Cam,tag=le.el7]") == 1; read = lambda: S(D, "cl") == 2
    tpp("Cam", -900.5, 53, -193.5, 90); a = wait(hears, 4, 0.05); tpp("Cam", K[0] + 0.5, 53, K[2] + 0.5, 90, 35); time.sleep(0.4); tc.act("Cam", "!sneak_on"); time.sleep(3); b = (hears(), S(D, "cl")); chk("the first visit: he listens to the echo and kneels at the clue: not read yet", a and b == (True, 1), (a, b))
    c = wait(lambda: not hears(), 25, 0.05); e = wait(read, 3, 0.05); chk("the echo is over, he still kneels: read", c and e, (c, S(D, "cl"))); tc.act("Cam", "!sneak_off"); time.sleep(2.5); n = sc("#ends7", "le.sw"); reset(D); take(D); time.sleep(1)
    tpp("Cam", K[0] + 0.5, 53, K[2] + 0.5, 90, 35); time.sleep(0.4); tc.act("Cam", "!sneak_on"); e = wait(read, 2, 0.05); time.sleep(3.5); chk("the second visit: read at once, no echo comes", e and not hears() and sc("#e7", "le.sw") == 0 and sc("#ends7", "le.sw") == n, (S(D, "cl"), sc("#e7", "le.sw"))); tc.act("Cam", "!sneak_off"); reset(D)
def t_dark():
    print("[maiden: in the dark]"); lake(); chk("no equipment, invisible, no name over her, silent", bare() and invis() and "CustomNameVisible" not in R(f"data get entity {MM}") and "Silent: 1b" in R(f"data get entity {MM}"), R(f"data get entity {MM} equipment")); chk("the particles of the effect off", "show_particles: 1b" not in R(f"data get entity {MM} active_effects"))
    frail(); [dmg(p, True) for p in BOTH]; tpp("Cam2", -925.5, 53, -193.5); t0 = time.time(); a = wait(lambda: dmg("Cam") >= 80, 25, 0.05); t1 = time.time() - t0; e = R("data get entity Cam active_effects"); m = passed("execute if entity @a[name=Cam,tag=le.wound]"); q = pos("Cam"); time.sleep(0.4); b = ms(D); wait(lambda: not a or pos(MM)[1] < 50.9, 6); w = pos(MM); chk(f"she finds the nearest in {t1:.0f} s: 8 and the murk; back into the water and under", a and m and b == 2 and w[1] < 50.9, (a, m, b, w, e[:200])); t0 = time.time(); wait(lambda: ms(D) == 1, 9, 0.05); t2 = time.time() - t0; chk("six seconds of it", ms(D) == 1 and hu("m_ret") == 120, (t2, hu("m_ret")))
    h0 = hp(D); ys = [pos(MM)[1] for _ in range(6) if not time.sleep(0.5)]; chk("she stands between the lake bed and the shore, and loses nothing by herself", 50.2 <= min(ys) and max(ys) <= 53.1 and hp(D) >= h0, (ys, h0, hp(D)))
    R("scoreboard players set #r2_maiden_hf le.ct 1"); dmg("Cam", True); a = wait(lambda: dmg("Cam") >= 80, 20, 0.05); chk("from half health three", a and hu("m_ret") == 60, hu("m_ret"))
    # inland: she never leaves the shore; she keeps off the stone, the hidden bridge, the bonfire
    safe(); R(f"scoreboard players set #r2_maiden_hf le.ct 0"); bad_ = []
    for tgt in ((-930, 53, -194), (-921, 53, -190), (-920, 53, -196), (-900, 53, -193), (-948, 53, -193)):
        [tpp(p, tgt[0] + 0.5, tgt[1], tgt[2] + 0.5) for p in BOTH]; R(f"scoreboard players set {MM} le.hus 1"); t0 = time.time()
        while time.time() - t0 < 7:
            q = pos(MM)
            if not q: gone_ = tgt; break      # all of them further than 48 from her home: she is taken back whole
            n_ = [k for k in MAIDEN["keep"] if math.hypot(q[0] - k[0], q[2] - k[1]) < k[2] - 0.01]; 
            if n_ or q[2] > -190.9: bad_.append((tgt, [round(v, 1) for v in q], n_))
            time.sleep(0.25)
    chk("players by the bonfire, the grate, the bridge, the ends of the shore: she never comes nearer than 6 to the stone, the bridge, the bonfire", not bad_, bad_[:4]); reset(D)
def t_lit():
    print("[maiden: in the light]"); lake(); safe(); pin = holdm(-938.5, -198.5); tpp("Cam", -938.5, 53, -193.5, 180); tpp("Cam2", -936.5, 53, -193.5, 180); time.sleep(1); v = []
    for slot, it in (("weapon.mainhand", "torch"), ("weapon.offhand", "lantern"), ("weapon.mainhand", "glowstone"), ("weapon.mainhand", "stick"), ("weapon.offhand", "soul_torch")): give("Cam", "weapon.mainhand", "minecraft:air"); give("Cam", "weapon.offhand", "minecraft:air"); wait(lambda: bare(), 4); give("Cam", slot, "minecraft:" + it); time.sleep(0.5); v.append((it, not bare(), not invis(), hu("m_lit")))
    chk("a torch, a lantern in the other hand, glowstone, a soul torch show her; a stick does not", all((a and b and l) if i != "stick" else not (a or b or l) for i, a, b, l in v), v); give("Cam", "weapon.offhand", "minecraft:air"); wait(lambda: bare(), 4); give("Cam", "weapon.mainhand", "minecraft:torch"); time.sleep(0.6); R("execute as Cam run item replace entity @s weapon.mainhand with minecraft:air"); t0 = time.time(); a = wait(bare, 5, 0.03); t1 = time.time() - t0; chk(f"the light gone: she goes after {t1:.1f} s", a and 1.6 <= t1 <= 2.8, t1)
    R("scoreboard players add #chapters le.alt 0"); ch = sc("#chapters", "le.alt"); R("scoreboard players set #chapters le.alt 1"); R("tag @a remove le.tcar"); had = passed("execute if entity @a[name=Cam,tag=le.carrier]"); R("tag Cam add le.carrier"); time.sleep(0.5); chk("the Bearer with the Light of the Ember shows her", not bare()); R("scoreboard players set #chapters le.alt %d" % ch); had or R("tag Cam remove le.carrier"); time.sleep(0.2); pin.stop()
    away("Cam2"); R(f"tp {MM} -938.5 53 -198.5"); give("Cam", "weapon.mainhand", "minecraft:torch"); time.sleep(0.4); frail("Cam"); dmg("Cam", True); p0 = pos(MM); g0 = sc("#gt", "le.l"); time.sleep(1.0); p1 = pos(MM); g1 = sc("#gt", "le.l"); sp = d2(p0, p1) / max(1, g1 - g0); r = wait(lambda: d2(pos(MM), pos("Cam")) < 2.0, 10); time.sleep(0.5); chk(f"she comes to the light, slower ({sp:.3f} a tick: 0.6 of 0.13)", r and abs(sp - 0.078) < 0.012, (sp, r)); chk("and strikes who is nearer than 2", wait(lambda: dmg("Cam") >= 80, 4), (dmg("Cam"), pos(MM)))
    h0 = hp(D); hurt(D, 20); time.sleep(0.4); chk(f"a blow counts as it is ({h0 - hp(D):.1f})", 18 < h0 - hp(D) <= 20); reset(D)
def t_vial():
    print("[maiden: the holy vial]"); lake(); pin = holdm(-941.5, -199.5); time.sleep(0.6); a = loss(20, D); pin.stop(); R('execute positioned -940.5 54 -199.5 run loot spawn ~ ~ ~ loot last_ember:holy/vial'); r = wait(lambda: not bare(), 4); t0 = time.time(); left = hu("m_vial") - sc("#gt", "le.l"); pin = holdm(-941.5, -199.5); b = loss(20, D); pin.stop(); chk(f"a vial in the lake: she is seen, hurt {b / a:.2f} times (1.5)", r and abs(b / a - 1.5) < 0.05 and left > 370, (r, a, b, left))
    lo = []; frail("Cam")
    while time.time() - t0 < 12: lo.append(pos(MM)[1]); time.sleep(0.5)
    chk(f"she does not go under ({min(lo):.1f})", min(lo) >= 51.0, lo[:6]); safe("Cam"); R("scoreboard players remove #m_vial le.hun 160"); wait(bare, 5); chk("20 s, then the dark", bare() and hu("m_vial") <= sc("#gt", "le.l")); reset(D)
def ritual(start=True):
    """Cam with the ribbon in the circle, Cam2 with a torch outside, she 4 from the centre"""
    r = lake(); tpp("Cam", *CC, 180); r2 = ribbon("Cam"); tpp("Cam2", CC[0] + 4.5, 53, CC[2], 90); give("Cam2", "weapon.mainhand", "minecraft:torch"); pin = holdm(CC[0] + 1, CC[2] - 4); [R(f"execute as {p} run function last_ember:contract/gen/part_r2_maiden") for p in BOTH]
    want = start
    if start: give_vial("Cam2"); start = wait(lambda: S(D, "rs") == 1, 6)
    return pin, r and r2 and (not want or start)
def t_ritual():
    print("[maiden: the ritual starts only when all is there]"); pin, a = ritual(False); give_vial("Cam", 2); R("time set 15000"); time.sleep(2.2); chk("not midnight: no", S(D, "rs") == 0); give("Cam2", "weapon.mainhand", "minecraft:air"); time.sleep(0.3); R("time set 18000"); time.sleep(3.2); chk("the ribbon, a vial, midnight, no light: no", S(D, "rs") == 0 and vials("Cam") == 2, (S(D, "rs"), vials("Cam")))
    give("Cam", "weapon.offhand", "minecraft:torch"); time.sleep(2.4); chk("a torch in the other hand of who has the ribbon: she is seen, no ritual", S(D, "rs") == 0 and not bare(), (S(D, "rs"), bare())); give("Cam", "weapon.offhand", "minecraft:air"); ch = sc("#chapters", "le.alt"); had = passed("execute if entity @a[name=Cam,tag=le.carrier]"); R("tag Cam add le.carrier"); R("scoreboard players set #chapters le.alt 1"); time.sleep(2.4); chk("the Bearer with the ribbon: no", S(D, "rs") == 0 and not bare(), (S(D, "rs"), bare())); had or R("tag Cam remove le.carrier"); R("scoreboard players set #chapters le.alt %d" % ch)
    give("Cam2", "weapon.mainhand", "minecraft:torch"); tpp("Cam2", CC[0] + 1.5, 53, CC[2], 90); time.sleep(2.4); chk("the other one with the torch inside the circle: no", S(D, "rs") == 0); tpp("Cam2", CC[0] + 4.5, 53, CC[2], 90); b = wait(lambda: S(D, "rs") == 1, 4); chk("he steps out of it: it starts, 40 s", b and S(D, "rt") >= 37, (b, S(D, "rt"))); frail(); dmg("Cam", True); pin.stop(); R(f"tp {MM} {CC[0]} 53 {CC[2] - 1.5}"); give("Cam2", "weapon.mainhand", "minecraft:torch"); time.sleep(5); chk("she does not strike who stands in the circle", dmg("Cam") == 0, dmg("Cam"))
    q = hp(D); [hurt(D, 60, "Cam2") or time.sleep(0.6) for _ in range(7)]; chk(f"during the ritual not under 10 % ({hp(D)})", 525 <= hp(D) <= 530 and S(D, "s") == 4, (q, hp(D))); reset(D)
def t_holy():
    print("[maiden: one vial]"); pin, a = ritual(False); time.sleep(3); chk("all but the vial: it does not start", a and S(D, "rs") == 0, (a, S(D, "rs"))); give_vial("Cam2", 2); b = wait(lambda: S(D, "rs") == 1, 5); chk("two vials with the other one, 5 from the circle: it starts, one is spent, he has the empty bottle", b and vials("Cam2") == 1 and "glass_bottle" in R("data get entity Cam2 Inventory"), (b, vials("Cam2"))); pin.stop(); R(f"tp {MM} -937.5 53 -209.5"); time.sleep(2.5); t = S(D, "rt"); p = holdm(CC[0] + 1, CC[2] - 4); time.sleep(3); chk("she went further than 12 and came back: no second vial", S(D, "rs") == 1 and S(D, "rt") < t and vials("Cam2") == 1, (t, S(D, "rt"), vials("Cam2"))); p.stop()
    R(f"execute as {MM} run function last_ember:contract/gen/return_r2_maiden"); time.sleep(0.3); chk("she is back in the lake: the ritual is over", S(D, "rs") == 0); R("execute positioned -943.5 50.5 -212.5 run function last_ember:contract/gen/spawn_r2_maiden"); wait(lambda: ms(D, "le.ls") == 1, 4); R(f"scoreboard players set {MM} le.hut 88"); wait(lambda: ms(D, "le.ls") == 2, 4); p = holdm(CC[0] + 1, CC[2] - 4); b = wait(lambda: S(D, "rs") == 1, 6); chk("a new ritual takes the next vial", b and vials("Cam2") == 0, (b, vials("Cam2"))); p.stop(); reset(D)
def t_pause():
    print("[maiden: the pauses]"); pin, a = ritual(); chk("it runs", a and S(D, "rs") == 1); run_ = lambda s=2.3: (S(D, "rt"), time.sleep(s), S(D, "rt"))[::2]
    tpp("Cam", CC[0] - 4.5, 53, CC[2]); time.sleep(1); x = run_(); chk(f"out of the circle: it waits {x}", x[0] == x[1]); tpp("Cam", *CC, 180); time.sleep(1); x = run_(); chk(f"back: on {x}", x[1] < x[0]); give("Cam2", "weapon.mainhand", "minecraft:air"); time.sleep(1.2); x = run_(); chk(f"the light put away: it waits {x}", x[0] == x[1])
    give("Cam", "weapon.offhand", "minecraft:torch"); time.sleep(1.2); x = run_(); chk(f"a torch of who stands in it does not count {x}", x[0] == x[1]); give("Cam2", "weapon.mainhand", "minecraft:torch"); time.sleep(1); x = run_(); chk(f"light again: on {x}", x[1] < x[0]); pin.stop(); reset(D)
def cured():
    pin, a = ritual(); R("scoreboard players set #r2_maiden_rt le.ct 2"); b = wait(lambda: S(D, "s") == 5, 6); pin.stop(); time.sleep(0.8); return a and b
LIV = "@e[type=minecraft:mannequin,tag=le.livnpc]"
def talk(p, w):
    q = pos(LIV[:-1] + ",limit=1]"); R(f"scoreboard players set {p} le.livwin 0"); g = lambda: sc(p, "le.livwin") == w
    for _ in range(4):
        tc.face(p, q[0], q[1], q[2] - 2 if sc("#liv") == 1 else q[2] + 2, q[0], q[1] + 1.2, q[2]); time.sleep(0.8); tc.act(p, "!use"); time.sleep(0.6)
        if g(): break
    R(f"dialog clear {p}"); return g()
def t_cure():
    print("[maiden: the cure]"); a = cured(); chk("the curse is lifted: state 5", a and S(D, "cu") == 1); n = count(LIV); q = pos(LIV[:-1] + ",limit=1]"); chk(f"one Liv on the shore ({q}), no villager, the ribbon gone", n == 1 and q and dist(q, MAIDEN["liv_shore"][:3]) < 0.3 and count("@e[type=minecraft:villager,tag=le.cured_r2_maiden]") == 0 and citem("Cam", "r2_ribbon") == 0, (n, q))
    chk("the seventh candle burns", bool(re.search('lit(: "|=)true', R("data get entity @e[type=minecraft:block_display,tag=le.cdh7,limit=1] block_state"))), R("data get entity @e[type=minecraft:block_display,tag=le.cdh7,limit=1] block_state")); R("clear @a"); chk("a real click, a participant: her window and the gift", talk("Cam", 1), sc("Cam", "le.livwin")); inv = R("data get entity Cam Inventory"); n0 = inv.count('id: "'); chk("the gift is there, no trophy", n0 >= 1 and "le_trophy" not in inv and passed("execute if entity @a[name=Cam,tag=le.livgot]"), inv[:200]); R("clear Cam"); a = talk("Cam", 2); n = items("Cam", "[!minecraft:custom_data~{le_ember:1b}]"); chk("again: the other window, nothing more", a and n == 0, (a, sc("Cam", "le.livwin"), n))
    R("tag Cam2 remove le.cp_r2_maiden"); R("tag Cam2 remove le.holy3"); chk("a stranger: his window", talk("Cam2", 3)); R("tag Cam2 add le.cp_r2_maiden"); time.sleep(1.5)
    tpp("Cam", -911.5, 81, -69.5); tpp("Cam2", -909.5, 81, -69.5); time.sleep(4); q = pos(LIV[:-1] + ",limit=1]"); chk(f"nobody at the shore: she is at the rotunda ({q}), one", count(LIV) == 1 and q and dist(q, MAIDEN["liv_vale"][:3]) < 0.3 and sc("#liv") == 2, (count(LIV), q)); k = dist(MAIDEN["liv_vale"][:3], MAIDEN["keeper"]); chk(f"{k:.1f} from the Keeper (3..6)", 3 <= k <= 6); chk("a click there", talk("Cam", 2))
    R("function last_ember:contract/r2/liv_again"); time.sleep(1.5); chk("a new generation: still one", count(LIV) == 1 and count("@e[type=minecraft:interaction,tag=le.cr2i]") == 1); [tpp(p, -934.5, 53, -193.5) for p in BOTH]; time.sleep(4); chk("the circle was cleared when all had left; no second Liv on the shore", count("@e[type=#last_ember:displays,tag=le.cdh_m]") == 0 and count("@e[type=minecraft:mannequin,x=-935,y=53,z=-191,distance=..12]") == 0, count("@e[type=#last_ember:displays,tag=le.cdh_m]"))
FONT = MAIDEN["font"]; CANDLE = [-923, 60, -228]
def fills(p):
    """how the font answers a click: #n counted, 1 = a filling starts"""
    R(f"scoreboard players set {p} le.hlc 0"); R(f"scoreboard players set {p} le.hlf 0"); give(p, "weapon.offhand", "minecraft:glass_bottle"); R(f"execute as {p} at @s run function last_ember:holy/click"); r = sc(p, "le.hlf"); R(f"scoreboard players set {p} le.hlf 0"); return r
def t_third():
    print("[maiden: the third vial]"); stage(); tpp("Cam", FONT[0], FONT[1], FONT[2] - 1); tpp("Cam2", FONT[0] + 1, FONT[1], FONT[2] - 1); reset(D); time.sleep(1); give_vial("Cam", 2); chk("before the cure: two are the most", fills("Cam") == 0, sc("#n", "le.hl")); R("clear @a"); R("scoreboard players set #r2_maiden_cu le.ct 1"); R("tag Cam add le.cp_r2_maiden"); R("tag Cam2 remove le.cp_r2_maiden"); time.sleep(1.5); give_vial("Cam", 2); give_vial("Cam2", 2); a, b = fills("Cam"), fills("Cam2"); chk("who took part fills a third, a stranger does not", a == 1 and b == 0, (a, b)); give_vial("Cam", 1); chk("not a fourth", fills("Cam") == 0); R("clear Cam"); give_vial("Cam", 2); R("loot replace entity Cam enderchest.0 loot last_ember:holy/vial"); chk("the one in the ender chest counts", fills("Cam") == 0 and sc("#n", "le.hl") == 3, sc("#n", "le.hl")); R("item replace entity Cam enderchest.0 with minecraft:air")
    R("tag Cam2 add le.cp_r2_maiden"); time.sleep(1.4); chk("one who took part and comes back later gets it then", passed("execute if entity @a[name=Cam2,tag=le.holy3]")); R("clear @a"); reset(D); chk("a reset takes it", not passed("execute if entity @a[tag=le.holy3]"))
def t_kill():
    print("[maiden: killed]"); lake(); ribbon("Cam"); R("tag Cam add le.cp_r2_maiden"); give("Cam2", "weapon.mainhand", "minecraft:torch")
    for _ in range(40):
        if S(D, "s") == 5: break
        hurt(D, 30, "Cam2"); time.sleep(0.55)
    a = wait(lambda: S(D, "s") == 5, 4); time.sleep(2.5); chk("dead: state 5, no cure, no Liv, the ribbon gone, two vials", a and S(D, "cu") == 0 and count(LIV) == 0 and citem("Cam", "r2_ribbon") == 0 and not passed("execute if entity @a[tag=le.holy3]"), (S(D, "s"), S(D, "cu"), count(LIV), citem("Cam", "r2_ribbon"))); wait(lambda: pos(MM) is None, 6); chk("her body is gone", pos(MM) is None); chk("the candle on the islet burns", blk(*CANDLE, "#minecraft:candles[lit=true]")); reset(D)

# ================================================================== all three
def click(p, tgt, frm, done):
    for _ in range(4):
        tc.face(p, *frm, *tgt); time.sleep(0.8); tc.act(p, "!use"); time.sleep(0.7)
        if done(): return True
    return done()
def t_lost():
    print("[lost: the ribbon]"); lake(False); K = "r2_ribbon"; R("time set 6000"); ribbon("Cam"); g = int(tc.num(R(f"data get storage last_ember:contracts gen.{K}"))); R(f'give Cam2 minecraft:stick[minecraft:custom_data={{le_keep:1b,le_citem:"{K}",gen:{g - 1}}}] 1'); time.sleep(1.5); chk("a copy of an old generation is removed, the ribbon stays", citem("Cam2", K) == 0 and citem("Cam", K) == 1, (citem("Cam2", K), citem("Cam", K)))
    R("clear @a"); H = MAIDEN["ribbon"]; chk("nobody has it: it hangs on the oar again", wait(lambda: sc(f"#i_{K}") == 2 and count(f"@e[type=minecraft:item_display,tag=le.cid_{K}]") == 1, 5), sc(f"#i_{K}")); click("Cam", (H[0], H[1], H[2]), (H[0] + 1.6, 53, H[2] - 0.4), lambda: citem("Cam", K) == 1); chk("a real click takes it, the oar is empty", citem("Cam", K) == 1 and wait(lambda: count(f"@e[tag=le.cid_{K}]") == 0, 3), (citem("Cam", K), count(f"@e[tag=le.cid_{K}]"))); reset(D)
def home(cid, how, again):
    """how() sends the players off (or the night), at once: its chunk may stop before it is sent home; again() brings them back: it went home and comes whole"""
    hurt(cid, 30); time.sleep(0.4); h = hp(cid); how(); wait(lambda: S(cid, "m") == 0, 9, 0.3); again(); b = wait(lambda: S(cid, "m") == 1 and hp(cid) and hp(cid) > h + 5, 30, 0.3); return b, h, hp(cid)
def t_leash():
    print("[leash: all of them further than 48, then back]"); full = {G: 660, C: 640, D: 800}
    ghoul(); h1 = hp(G); r = home(G, lambda: away(*BOTH), lambda: (at_harbor(), wait(lambda: S(G, "w") > 3, 8), R("scoreboard players set #r2_ghoul_w le.ct 2"))); chk(f"the ghoul: {r[1]:.0f} of {h1:.0f}, then whole", r[0] and r[1] < h1 and r[2] == h1, (r, h1)); reset(G)
    cent(); h1 = hp(C); up(); r = home(C, lambda: away(*BOTH), lambda: [R(f"scoreboard players set @a le.hu{k} 0") for k in "habcd"] and [in_cave(p, CX - 5 + 10 * i, CZ + 5, 180) for i, p in enumerate(BOTH)]); time.sleep(0.5); chk(f"the scolopendra: {r[1]:.0f} of {h1:.0f}, then whole, one, asleep under the hall", r[0] and r[1] < h1 and r[2] == h1 and ms(C, "le.ls") == 0 and count("@e[tag=le.hcent]") == 1 and pos(CM)[1] < 61, (r, h1, ms(C, "le.ls"), count("@e[tag=le.hcent]"))); uncave()
    lake(); h1 = hp(D); r = home(D, lambda: away(*BOTH), lambda: ([tpp(p, -934.5, 53, -193.5) for p in BOTH], wait(lambda: S(D, "w") > 3, 8), R("scoreboard players set #r2_maiden_w le.ct 2"))); chk(f"the maiden: {r[1]:.0f} of {h1:.0f}, then whole", r[0] and r[1] < h1 and r[2] == h1, (r, h1)); reset(D)
def t_dawn():
    print("[dawn: into the water and home whole, the next night again]"); ghoul(); h1 = hp(G); leapt(); on_boards(); r = home(G, lambda: R("time set 1000"), lambda: (time.sleep(3), chk("by day it does not come", S(G, "m") == 0 and S(G, "w") == 0), R("time set 18000"), wait(lambda: S(G, "w") > 3, 8), R("scoreboard players set #r2_ghoul_w le.ct 2"))); chk("the ghoul", r[0] and r[1] < h1 and r[2] == h1, (r, h1)); reset(G)
    pin, a = ritual(); pin.stop(); y0 = pos(MM)[1]; n = vials("Cam2"); R("time set 1000"); low_ = [9e9]; t0 = time.time(); b = wait(lambda: (q := pos(MM)) and low_.append(q[1]) or S(D, "m") == 0, 14, 0.1); chk(f"the maiden in the middle of the ritual: under water ({min(low_):.1f}) in {time.time() - t0:.0f} s, gone, the ritual over, state 3", a and b and min(low_) < 50.9 and S(D, "rs") == 0 and S(D, "s") == 3, (a, b, min(low_), S(D, "rs"), S(D, "s"))); reset(D)
def ashes(x, y, z): return count(f"@e[type=minecraft:interaction,tag=le.ashclick,x={x},y={y},z={z},distance=..9]")
def urn(): R("execute store result score #tu le.e run data get storage last_ember:ash urns.r2.trails"); return sc("#tu", "le.e")
def t_death():
    print("[death: the trail of the dead can be reached]"); stage(); R("difficulty peaceful")
    for nm, q in (("on the pier", (-1270.5, 64, 148.5)), ("in the water between the piers", (-1271.5, 61, 157.5)), ("on the shore, in the circle", (-936.5, 53, -193.5)), ("in the black water by the shore", (-938.5, 51.5, -199.5)), ("in the hall", (CX, 62, CZ))):
        R("kill @e[type=minecraft:interaction,tag=le.ashclick]"); R("kill @e[tag=le.ash_disp]"); safe(); tpp("Cam2", q[0] + 4, q[1], q[2]); tpp("Cam", *q); time.sleep(2.5); R("clear Cam"); R("item replace entity Cam container.9 with minecraft:cobblestone 20"); R("scoreboard players set Cam le.ash 0"); n0 = urn(); R("effect clear Cam"); R("kill Cam"); wait(lambda: tc.num(R("data get entity Cam Health")) > 0 and ashes(*q) > 0, 3 if "water" in nm else 8); time.sleep(1.5); safe("Cam"); i = tc.score("Cam", "le.ash"); v = pos(f"@e[type=minecraft:interaction,tag=le.ashclick,scores={{le.tid={i}}},limit=1]")
        if "water" in nm: n1 = urn(); chk(f"{nm}: a place of T-043/T-045 where trails go to the urn of the region: there ({n0} -> {n1})", v is None and n1 == n0 + 1, (v, n0, n1)); continue
        got = 0
        for dx, dz in ((1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6)) if v else ():
            if not passed(f"execute positioned {v[0] + dx} {v[1] + 0.2} {v[2] + dz} if block ~ ~ ~ #last_ember:blink_pass" ) and not blk(math.floor(v[0] + dx), math.floor(v[1] + 0.2), math.floor(v[2] + dz), "minecraft:water"): continue
            [(tc.face("Cam", v[0] + dx, v[1], v[2] + dz, v[0], v[1] + 0.25, v[2]), time.sleep(0.35)) for _ in range(3)]; tc.act("Cam", "!use"); time.sleep(0.8); got = items("Cam", "[]") if False else int((re.search(r"Found (\d+)", R("clear Cam minecraft:cobblestone 0")) or [0, 0])[1])
            if got: break
        chk(f"{nm}: the trail lies {dist(v, q) if v else 99:.1f} away and is taken back", v and dist(v, q) < 9 and got == 20, (v, got))
    R("difficulty normal"); R("clear @a")
def t_peace():
    """T-053: peaceful in the middle of a fight takes the monster without a kill: nothing is stuck, it comes again by its own rule when the game is no longer peaceful"""
    print("[peace: the difficulty in the middle of the fight]")
    def one(k, start, again_, end):
        a = start() and wait(lambda: S(k, "s") == 4 and S(k, "m") == 1, 8); hurt(k, 20); time.sleep(0.6); R("difficulty peaceful"); b = wait(lambda: S(k, "m") == 0, 15); t = S(k, "s"); time.sleep(4)
        chk(f"{k}: gone without a kill: state 3, nothing comes while it is peaceful, nothing of it is left", a and b and t == 3 and S(k, "s") == 3 and S(k, "m") == 0 and S(k, "w") == 0 and count(f"@e[tag=le.ct_{k}]") == 0, (a, b, t, S(k, "s"), S(k, "m"), S(k, "w"), count(f"@e[tag=le.ct_{k}]")))
        R("difficulty normal"); again_(); c = wait(lambda: S(k, "m") == 1 and hp(k), 30, 0.3); chk(f"{k}: normal again: it comes, whole, one", c and count(f"@e[tag=le.ct_{k},tag=le.cmain]") == 1, (c, S(k, "s"), S(k, "w"), hp(k))); end()
    one(G, ghoul, lambda: (at_harbor(), wait(lambda: S(G, "w") > 3, 8), R("scoreboard players set #r2_ghoul_w le.ct 2")), lambda: reset(G))
    one(C, lambda: cent() and up(), lambda: None, uncave)
    one(D, lake, lambda: (wait(lambda: S(D, "w") > 3, 8), R("scoreboard players set #r2_maiden_w le.ct 2")), lambda: reset(D))
    pin, a = ritual(); time.sleep(2); R("difficulty peaceful"); b = wait(lambda: S(D, "m") == 0, 15); pin.stop(); time.sleep(1); chk("the maiden in the middle of the ritual: the ritual over, state 3", a and b and S(D, "s") == 3 and S(D, "rs") == 0 and S(D, "rt") == 0, (a, b, S(D, "s"), S(D, "rs"), S(D, "rt"))); R("difficulty normal"); reset(D)
def t_both():
    print("[both: one at the lake, the other in the cave]"); lake(); pin = holdm(-934.5, -200.5); R("scoreboard players set #r2_centipede_s le.ct 1"); take(C); in_cave("Cam2", CX, CZ + 2); time.sleep(1); a = wait(lambda: S(C, "m") == 1 and pos(CM), 8); pin.stop(); frail(); [dmg(p, True) for p in BOTH]; p2 = Pin("scoreboard players set Cam2 le.hua 5", step=0.15); t0 = time.time(); b = wait(lambda: dmg("Cam") >= 80 and dmg("Cam2") >= 80, 40, 0.3); p2.stop(); chk(f"both fight ({time.time() - t0:.0f} s): the maiden strikes the one, the scolopendra the other", a and b and S(C, "s") == 4 and S(D, "s") == 4 and S(C, "m") == 1 == S(D, "m"), (a, b, dmg("Cam"), dmg("Cam2"), S(C, "s"), S(D, "s")))
    p2 = Pin("scoreboard players set Cam2 le.hua 5", step=0.15); wait(lambda: ms(C) == 6, 25, 0.05); p2.stop(); h = hp(C); m = hp(D); hurt(C, 14, "Cam2"); time.sleep(0.4); hurt(D, 14, "Cam"); time.sleep(0.4); chk("each blow to its own", hp(C) < h and hp(D) < m, (h, hp(C), m, hp(D))); safe()
    for k in range(30):
        if S(C, "s") == 5: break
        hurt(C, 60, "Cam2"); time.sleep(0.6)
    chk("the scolopendra dead, the maiden goes on", wait(lambda: S(C, "s") >= 5, 5) and S(D, "s") == 4 and S(D, "m") == 1, (S(C, "s"), S(D, "s"), S(D, "m"))); reset()
def again():
    """the server and both clients anew (nobody near: spectators far off)"""
    [R(f"gamemode spectator {p}") for p in BOTH]; R("save-all flush"); time.sleep(1.5); subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import test_vaults as v; v.restart()" % os.path.join(ROOT, "tools")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); wait(lambda: all(p in R("list") for p in BOTH), 60, 1); time.sleep(3); [tc.act(p, "!sneak_off") for p in BOTH]; [R(f"gamemode survival {p}") for p in BOTH]
def t_restart():
    print("[restart: in two fights and in the ritual]"); cent(); up(); hurt(C, 30); pin, a = ritual(); time.sleep(3); t = S(D, "rt"); n = vials("Cam2"); g = R("data get storage last_ember:contracts gen.r2_ribbon")[-4:]; pin.stop(); take(G); state(G, 3); s0 = {k: S(k, "s") for k in IDS}; again(); R("time set 18000"); safe()
    s1 = {k: S(k, "s") for k in IDS}; chk(f"the states stay {s1}", all(s1[k] >= 3 for k in IDS), (s0, s1)); [tpp(p, -934.5, 53, -193.5) for p in BOTH]; time.sleep(6); M = count(f"@e[tag=le.ct_{D},tag=le.cmain]"); chk(f"at the lake: at most one maiden ({M}), one circle, no vial taken, the ribbon with Cam", M <= 1 and count("@e[type=minecraft:block_display,tag=le.cdh7]") == 1 and vials("Cam2") == n and citem("Cam", "r2_ribbon") == 1, (M, count("@e[type=minecraft:block_display,tag=le.cdh7]"), n, vials("Cam2"), citem("Cam", "r2_ribbon"))); L = S(D, "rs"); print("         the ritual after it:", L, S(D, "rt"), "before:", t)
    [in_cave(p, CX - 5 + 10 * i, CZ + 5, 180) for i, p in enumerate(BOTH)]; time.sleep(6); a = count("@e[tag=le.hcent]"); s = count("@e[type=minecraft:item_display,tag=le.cseg]"); chk(f"in the cave: one scolopendra ({a}), its own segments ({s}), below or up", a == 1 and s in (0, 7, 8, 9, 10), (a, s, pos(CM)))
    tpp("Cam", -1249.5, 64, 158.5); tpp("Cam2", -1249.5, 64, 160.5); time.sleep(5); R("scoreboard players set #r2_ghoul_w le.ct 2"); wait(lambda: S(G, "m") == 1, 10); time.sleep(1); chk("in the harbour: one ghoul", count(f"@e[tag=le.ct_{G},tag=le.cmain]") == 1, count(f"@e[tag=le.ct_{G},tag=le.cmain]")); chk("props of each contract once", (count("@e[type=#last_ember:displays,tag=le.cdh_g]") == 20), count("@e[type=#last_ember:displays,tag=le.cdh_g]")); reset()

def t_reward():
    """each of the three from the last blow to the board: both take theirs by a real click"""
    print("[the reward at the board]"); stage(); R("scoreboard players set #open_r2 le.gate 1"); tpp("Cam", *BOARD); time.sleep(1.5)
    for n in SLOTS: R("tp Cam %s %s %s 0 0" % tuple(BOARD)); time.sleep(0.3); box[n] = pos("@e[type=minecraft:interaction,tag=le.cboard,scores={le.cslot=%d},limit=1]" % (100 + n))
    def claim(p, n):
        R(f"clear {p}"); R(f"xp set {p} 0 levels"); R(f"xp set {p} 0 points"); n0 = sc("#clicks"); b = box[n]
        for _ in range(4):
            tc.face(p, b[0], BOARD[1], BOARD[2], b[0], b[1] + 0.4, b[2]); time.sleep(0.8); tc.act(p, "!use"); time.sleep(1.0)
            if sc("#clicks") > n0: break
        inv = R(f"data get entity {p} Inventory"); ember = 1 if "le_ember" in inv else 0; tr = 1 if 'le_trophy: "r2"' in inv else 0; q = (len(re.findall(r'id: "', inv)) - ember - tr, int(re.search(r"has (\d+)", R(f"xp query {p} levels")).group(1)), tr)
        R(f"dialog clear {p}"); tpp(p, BOARD[0] + 3, BOARD[1], BOARD[2] - 2); return q
    def heads(): return count("@e[type=minecraft:item_display,tag=le.chead]")
    for n, k, start in ((4, G, ghoul), (5, C, cent), (6, D, lake)):
        reset(k); start()
        for i in range(80):
            if S(k, "s") >= 5: break
            hurt(k, 30, BOTH[i % 2]); time.sleep(0.55)
        last = BOTH[(i - 1) % 2]; other = BOTH[i % 2]; a = wait(lambda: S(k, "s") == 5, 5); k == C and uncave_keep(); time.sleep(1.5); stage(); tpp(other, *BOARD); time.sleep(1.5); h = heads(); x = claim(other, n); s5 = S(k, "s"); y = claim(last, n); time.sleep(0.6)
        chk(f"{k}: killed; the first {x[0]} stacks and 7 levels, the last hitter {y[0]} and 7 and the trophy; state 6", a and x[0] >= 1 and x[1] == 7 and x[2] == 0 and s5 == 5 and y[0] >= 1 and y[1] == 7 and y[2] == 1 and S(k, "s") == 6, (a, x, s5, y, S(k, "s"), h)); z = claim(last, n); chk("again: nothing", z == (0, 0, 0), z); reset(k)
    a = cured(); stage(); tpp("Cam", *BOARD); time.sleep(1.5); x = claim("Cam", 6); y = claim("Cam2", 6); chk(f"the maiden cured: 7 levels and nothing else {x} {y}", a and x == y == (0, 7, 0), (a, x, y, S(D, "s"))); reset()
def uncave_keep(): [p.stop() for p in still]; still.clear(); R("team remove t_hunt"); R("execute as @e[tag=le.tstill] run data merge entity @s {NoAI:0b}"); R("tag @e remove le.tstill")

def profile():
    """ms a tick, inclusive: (the cycles of R2, the monsters' tick, the cycle of the contracts)"""
    d = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(d)); R("perf start"); wait(lambda: set(glob.glob(d)) - old, 30, 0.5); time.sleep(1.5); z = max(set(glob.glob(d)) - old, key=os.path.getmtime); t = zipfile.ZipFile(z).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]; ms_ = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1))
    f = lambda n: sum(map(float, re.findall(r"function last_ember:%s\(\d+/\d+\) - [\d.]+%%/([\d.]+)%%" % n, t))) / 100 * ms_; return tuple(round(f(n), 3) for n in ("(?:region/r2_(?:second|quick))", "lab/tick", "contract/loop"))
IDLE = [0.0, 0.0, 0.0]; MAIN = {}
def ground(nm, commit=None):
    """nothing taken: [nm] = the same place; with a commit: its datapack is put on the server for the time of the measure"""
    at = os.path.join(ROOT, "server/world/datapacks/last_ember"); tmp = os.path.join(ROOT, "server/build/hunt_main")
    if commit:
        shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); a = subprocess.run(["git", "archive", commit, "datapack"], cwd=ROOT, capture_output=True, check=True).stdout; subprocess.run(["tar", "-x", "-C", tmp], input=a, check=True); subprocess.run(["rsync", "-a", "--delete", tmp + "/datapack/", at + "/"], check=True); R("reload"); time.sleep(6)
    try:
        for n, go in (("in the harbour", at_harbor), ("at the lake", lambda: (tpp("Cam", -934.5, 53, -193.5), tpp("Cam2", -932.5, 53, -193.5)))):
            go(); time.sleep(6); v = [profile() for _ in range(5)]; m = [sorted(q[k] for q in v)[2] for k in range(3)]; nm[n] = m[1] + m[2]; print(f"       nothing taken, {n}{' (' + commit + ')' if commit else ''}: {nm[n]:.3f}; {v}", flush=True)
    finally:
        if commit: subprocess.run(["rsync", "-a", "--delete", os.path.join(ROOT, "datapack") + "/", at + "/"], check=True); R("reload"); time.sleep(6)
def measure(nm, most, idle=False, n=5):
    """most = the limit of what the hunt adds: the monsters' tick and the contracts, without what both cost when nothing is taken (IDLE); the cycles of R2 are printed beside it"""
    v = [profile() for _ in range(n)]; m = [sorted(q[k] for q in v)[len(v) // 2] for k in range(3)]
    if idle: IDLE[:] = m
    a = m[1] + m[2] - (0 if idle else max(IDLE[1] + IDLE[2], MAIN.get("in the harbour", 0)))          # (T-053 made the ground cheaper: 0.115 -> 0.045 ms; the limits were set over the ground of before)
    chk(f"{nm}: {'the ground' if idle else 'the addition'} {a:.3f} ms a tick (<= {most:.2f}), all with R2's cycles {sum(m):.3f}; R2's cycles, the monster, the contracts: {v}", all(p in R("list") for p in BOTH) and a <= most, v); return a
def t_perf():
    print("[perf: ms a tick, two players; LE_QUIET_PERF=1 lets the server alone]"); stage(); at_harbor(); reset(); time.sleep(3); base = os.environ.get("LE_BASE", "75db3309"); here = {}; ground(MAIN, base); ground(here)       # the datapack before T-050 on this machine, then this one
    for n in here: chk(f"nothing taken, {n}: {here[n] - MAIN[n]:+.3f} ms a tick to {base} ({MAIN[n]:.3f} -> {here[n]:.3f}; <= 0.05)", all(p in R("list") for p in BOTH) and here[n] - MAIN[n] <= 0.05)
    at_harbor(); time.sleep(3); measure("nothing taken, in the harbour", 0.30, True)
    take(*IDS); R("scoreboard players set #r2_ghoul_g le.ct 9999"); [tpp(p, -1246.5 + i, 64, 153.5) for i, p in enumerate(BOTH)]; [tc.act(p, "!sneak_on") for p in BOTH]; time.sleep(2); measure("three taken, both read the trail in the harbour", 0.15); [tc.act(p, "!sneak_off") for p in BOTH]; reset()
    ghoul(at2=(-1258.5, 64, 148.5)); R("scoreboard players set #r2_ghoul_hf le.ct 1"); time.sleep(2); measure("the ghoul fights", 0.30); reset(G)
    cent(); pin = Pin("scoreboard players set Cam le.hua 5", "scoreboard players set Cam2 le.hua 5", step=0.3); time.sleep(12); measure("the scolopendra fights", 0.50); pin.stop(); uncave()
    lake(); give("Cam2", "weapon.mainhand", "minecraft:torch"); time.sleep(3); measure("the maiden fights", 0.30); reset(D); time.sleep(1)

ALL = "build board ghoul_trail guard ghoul_night dash dive light lighthouse brood reach cent_trail deaf hunt venom ambush orphan quiet arena song echo dark lit vial ritual holy pause cure third kill lost leash dawn peace death both reward restart perf".split()
if __name__ == "__main__":
    t0 = time.time()
    try:
        for k in sys.argv[1:] or ALL:
            t1 = time.time(); globals()["t_" + k](); print(f"   ({time.time() - t1:.0f} s)", flush=True)
    finally: unstage(); R("tick rate 20"); R("time set 6000")
    print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
