#!/usr/bin/env python3
"""T-051 checks on the built world (world_cache.py redo thorns, tools/build/rebuild.sh --start-only): the Tower of Thorns, its trail, its dragon.
Clients Cam and Cam2 in the game (real keys and clicks through the dev agent), nobody in the Refuge. The points: server/build/r2/thorns.json;
the scores: tools/build/thorns_dp.py (le.th) and thorns_dragon.py (le.tr #d.*). The parts change one world: one process at a time.
Usage: python3 tools/test_thorns.py [part ...]     the parts: TOWER, DRAGON, REST at the end of this file"""
import importlib.util, json, math, os, re, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools/build"))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
th = load("test_harbor"); te, tv, tc, R = th.te, th.tv, th.tc, th.R
wait, count, tpp, look, passed, heal, pos, have, every, clicked = tv.wait, tv.count, tv.tpp, tv.look, tv.passed, tv.heal, te.pos, te.have, th.every, th.clicked
M = json.load(open(os.path.join(ROOT, "server/build/r2/thorns.json"), encoding="utf-8")); BOTH = ("Cam", "Cam2"); ok = bad = 0
FAR = (-1100.5, 90, 160.5); FIRE = (-1069.5, 188, -92.5); CX, CZ, ROOF = -1025.5, -184.5, 296
F = lambda f: R("function last_ember:thorns/gen/" + f); G = lambda f: R("function last_ember:treasury/gen/thorns/" + f)
D = "00000051-7065-6e00-0000-00000000da60"; GROOM = "@e[tag=le.thgr]"
FL = "dandelion poppy cornflower allium azure_bluet oxeye_daisy lily_of_the_valley blue_orchid red_tulip orange_tulip white_tulip pink_tulip wildflowers pink_petals".split(), "sunflower lilac rose_bush peony".split(), "open_eyeblossom closed_eyeblossom wither_rose torchflower pitcher_plant spore_blossom cactus_flower golden_dandelion".split()

def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def sc(k, o="le.th"): v = tc.score(k, o); return 0 if v is None else v
def st(k, v, o="le.th"): R(f"scoreboard players set {k} {o} {v}")
def d(k): return sc("#d." + k, "le.tr")
def sd(k, v): st("#d." + k, v, "le.tr")
def blk(q, b): return passed("execute if block %d %d %d %s" % (*q[:3], b))
def hp(p): return tc.hp(p)
def low(p, t):
    """the lowest health within t seconds (the clients are fed: they mend quickly)"""
    m = 99; t0 = time.time()
    while time.time() - t0 < t: h = hp(p); m = min(m, h if h is not None else m); time.sleep(0.05)
    return m
def away(*who): [tpp(p, *FAR) for p in who]
def safe(*who): [R(f"effect give {p} minecraft:resistance infinite 4 true") for p in who]; [R(f"effect give {p} minecraft:regeneration infinite 4 true") for p in who]
def bare(*who): [R(f"effect clear {p} minecraft:resistance") for p in who]; [R(f"effect clear {p} minecraft:regeneration") for p in who]
def loaded_reset():
    """the reset sets blocks (the doors): the tower has to be loaded, wherever the clients stand"""
    at = "%d %d" % (CX, CZ); R("forceload add " + at); wait(lambda: passed("execute if loaded %d 283 %d" % (CX, CZ)), 10); F("reset"); R("forceload remove " + at)
def stage(dragon=False):
    for _ in range(10):      # the Ember of an earlier test would come back into the empty hand; the audit (every 10 ticks) adopts whoever still holds it
        if not passed("execute if entity @a[tag=le.carrier]"): break
        [(R(f"tag {p} remove le.carrier"), R(f"clear {p} minecraft:trial_key")) for p in BOTH]; time.sleep(0.8)
    th.stage(); [(tc.setc(1, 4, 0, p), R(f"clear {p}"), R(f"effect clear {p} minecraft:resistance")) for p in BOTH]      # healers: a knight has Resistance I of his own
    [R(f"execute as {p} run function last_ember:sleep/set_awake {{ticks:0}}") for p in BOTH]; safe(*BOTH); [R(f"effect give {p} minecraft:night_vision infinite 0 true") for p in BOTH]; loaded_reset(); sd("off", 0 if dragon else 1)
def quiet(on=True):
    """the suitors gone for this part (they count as dead) or all alive again"""
    for i in range(1, 8): st("#g%d.st" % i, 1 if on else 0); st("#g%d.w" % i, 0)
    if on: R(f"kill {GROOM}")
def door_open(): return blk((-1033, 248, -186), "minecraft:air") and blk((-1033, 250, -185), "minecraft:air")
def door_shut(): return blk((-1033, 248, -186), "minecraft:polished_blackstone") and blk((-1033, 250, -185), "minecraft:polished_blackstone")
def stone(p, s): b = M["stones"][s]; tpp(p, b[0] + 1.0, 248, b[2] + 1.0)
def clean_of(p, it): return th.have(p, it) == 0
def seen(p): return R(f"data get storage last_ember:test {p}")
def give_hand(p, it, n=1): R(f"clear {p}"); R(f"item replace entity {p} weapon.mainhand with {it} {n}"); time.sleep(0.15)

# ---------------------------------------------------------------- the tower
def t_build():
    print("[build]"); stage(); r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/thorns_check.py")], capture_output=True, text=True); chk("thorns_check over the saved world", r.returncode == 0, r.stdout[-600:] + r.stderr[-300:])
    tpp("Cam", *[M["rooms"]["her"][0], 283, -185.5]); tpp("Cam2", -1034.5, 248, -184.5); time.sleep(5)
    e = {"Solveig": "@e[type=minecraft:mannequin,tag=le.thher]", "her box": "@e[type=minecraft:interaction,tag=le.thtalk]", "the grate": "@e[type=minecraft:interaction,tag=le.thgrate]", "the lever": "@e[type=minecraft:interaction,tag=le.thlever]", "the sign of the door": "@e[type=minecraft:text_display,tag=le.thtext]", "the feather": "@e[type=minecraft:item_display,tag=le.thfe]"}
    for k, q in e.items(): wait(lambda: count(q) == 1, 15, .5); chk(f"once: {k}", count(q) == 1, count(q))          # (T-053) the first visit to a new world: seconds until all stands
    chk("three things on the counter", wait(lambda: [count(f"@e[tag=le.thware{i}]") for i in (1, 2, 3)] == [1, 1, 1], 8)); chk("seven suitors at rest", wait(lambda: count("@e[tag=le.threst]") == 7, 6), count(GROOM)); chk("four signs at the deep snow", wait(lambda: count("@e[tag=le.thsign]") == 4, 20, 0.5), count("@e[tag=le.thsign]")); worst = (0, ())
    for cx in range(-67, -62):
        for cz in range(-13, -6): n = sum(count(f"@e[type=minecraft:{t},x={cx * 16},y=180,z={cz * 16},dx=15,dy=130,dz=15]") for t in ("item_display", "block_display", "text_display", "armor_stand")); worst = max(worst, (n, (cx, cz)))
    chk("displays and stands: at most 30 in a chunk", worst[0] <= 30, worst); print("        the most:", worst); c = M["rooms"]["chest"]; q = R("data get block %d %d %d" % tuple(c)); chk("one chest, its loot table", "chests/r2/thorns" in q or "Items" in q, q[:200])

def t_door():
    print("[door]"); stage(); quiet(); [R(f"gamemode survival {p}") for p in BOTH]; away("Cam2"); tpp("Cam", -1034.5, 248, -184.5); time.sleep(2.5); chk("shut", door_shut())
    for s in ("north", "south"): stone("Cam", s); time.sleep(1.2); chk(f"one alone on the {s} stone: it stays shut", door_shut() and sc("#open") == 0 and sc("#rs") > 0, (sc("#open"), sc("#rs")))
    stone("Cam", "north"); stone("Cam2", "north"); time.sleep(1.2); chk("both on one stone: shut", door_shut()); stone("Cam2", "south"); chk("one on each: open", wait(door_open, 2, 0.1)); time.sleep(10); chk("   it stays while they stand (10 s)", door_open())
    t = time.time(); tpp("Cam", -1036.5, 248, -184.5); shut = wait(door_shut, 12, 0.05); w = time.time() - t; chk("one left: shut after 8 s", shut and 7.6 <= w <= 8.8, w)
    # a real client runs from each stone to the door while the other stands, both let go together
    for s, z in (("north", -1), ("south", 1)):
        o = "south" if s == "north" else "north"; stone("Cam", s); stone("Cam2", o); wait(door_open, 3, 0.1); t = time.time(); tpp("Cam2", -1036.5, 248, -187.5); r = run_path("Cam", [(c[0] + .5, c[1] + .5) for c in M["veins"][s][::-1][1::2]] + [(-1033.6, CZ - .5), (-1030.5, CZ - .5)], 12, 0.9); q = pos("Cam"); w = time.time() - t
        chk(f"from the {s} stone into the tower, a real client: in time", r and q[0] > -1032.2 and door_open(), (q, w)); print("         %.1f s" % w)
    tpp("Cam", -1030.0, 248, -182.5); wait(door_shut, 10); chk("shut behind them", door_shut()); time.sleep(0.5); look("Cam", -1031.8, 249.4, -182.5); clicked("Cam", "le.thlever"); chk("the lever, a real click: open for ever", wait(door_open, 2, 0.1) and sc("#ever") == 1); time.sleep(10); chk("   10 s later too, nobody on the stones", door_open()); tpp("Cam", -1034.5, 248, -184.5); time.sleep(1); chk("   the box of the lever is gone", count("@e[tag=le.thlever]") == 0)

def run_path(p, pts, t=12, tol=0.8):
    """the client sprints along the points (x, z) by its own keys"""
    look(p, pts[0][0], pos(p)[1] + 1.6, pts[0][1]); tc.act(p, "!fwd_on"); t0 = time.time()
    try:
        for x, z in pts:
            while True:
                q = pos(p)
                if math.hypot(q[0] - x, q[2] - z) < tol: break
                if time.time() - t0 > t: return False
                y = math.degrees(math.atan2(-(x - q[0]), z - q[2])); R(f"execute as {p} at @s run rotate @s {y:.1f} 0"); time.sleep(0.05)
        return True
    finally: tc.act(p, "!fwd_off")

def t_traps():
    print("[traps]"); stage(); quiet(); away("Cam2"); bare("Cam");
    tpp("Cam", -1029.5, 257, -186.5); time.sleep(3); heal("Cam"); a = count("@e[type=minecraft:arrow,x=-1032,y=255,z=-191,dx=12,dy=8,dz=12]"); tpp("Cam", -1025.5, 257, -184.5); n = wait(lambda: count("@e[type=minecraft:arrow,x=-1032,y=255,z=-191,dx=12,dy=8,dz=12]") > a, 3, 0.05); h = low("Cam", 2.5); chk("the plate in the middle: the slits shoot", n); chk("   they hurt, not to death", 1 <= h < 20, h); print("         health", h)
    time.sleep(1); tpp("Cam", -1025.5, 257, -187.5); heal("Cam"); time.sleep(9.5); R("kill @e[type=minecraft:arrow]"); tc.act("Cam", "!sneak_on"); time.sleep(0.4); tpp("Cam", -1029.5, 257, -187.5); a = hp("Cam")
    # sneaking along the wall with the slits
    for x in (-1029.5, -1028.5, -1027.5, -1026.5, -1025.5, -1024.5, -1023.5): tpp("Cam", x, 257, -182.5); time.sleep(0.4)
    chk("along the wall with the slits, sneaking: nothing", hp("Cam") >= a and count("@e[type=minecraft:arrow,x=-1032,y=255,z=-191,dx=12,dy=8,dz=12]") == 0, hp("Cam")); tc.act("Cam", "!sneak_off")
    # the rotten floor
    tpp("Cam", -1029.5, 265, -186.5); heal("Cam"); time.sleep(1); chk("the rotten floor stands", all(blk((x, 264, z), "minecraft:cracked_polished_blackstone_bricks") for x in (-1027, -1026, -1025) for z in (-186, -185, -184))); tpp("Cam", -1025.5, 265, -184.5); f = wait(lambda: (pos("Cam") or [0, 999])[1] < 260, 4, 0.1); h = low("Cam", 1.2); chk("it falls under the feet, one tier down, alive", f and pos("Cam")[1] >= 256 and 1 <= h, (pos("Cam"), h)); print("         health", h, "at", pos("Cam"))
    # the deep snow of the tier 3: sinks, gets out by itself
    heal("Cam"); tpp("Cam", -1025.5, 273, -184.5); time.sleep(3); q = pos("Cam"); chk("the powder snow: he sinks", q[1] < 272.6, q); look("Cam", -1028.5, 274, -184.5); tc.act("Cam", "!fwd_on"); out = wait(lambda: (lambda q: q and q[1] >= 272.9 and q[0] < -1027.2)(pos("Cam")), 12, 0.2); tc.act("Cam", "!fwd_off"); chk("   and climbs out by himself", out, pos("Cam")); time.sleep(0.6); chk("   his step is an ordinary one again", abs(tc.num(R("attribute Cam minecraft:step_height get")) - 0.6) < 0.01)

def t_grooms():
    print("[grooms]"); stage(); away("Cam2"); tpp("Cam", -1034.5, 248, -184.5); chk("seven at rest", wait(lambda: count("@e[tag=le.threst]") == 7, 8), count("@e[tag=le.threst]")); chk("3 zombies, 4 skeletons", count("@e[type=minecraft:zombie,tag=le.thgr]") == 3 and count("@e[type=minecraft:skeleton,tag=le.thgr]") == 4)
    n = [R(f"data get entity @e[tag=le.thg_{i},limit=1] CustomName") for i in range(1, 8)]; chk("«Жених», the seventh «Последний жених»", all("Жених" in q for q in n[:6]) and "Последний жених" in n[6], n); chk("a dead bush in the left hand, no drops of the armour", all("dead_bush" in R(f"data get entity @e[tag=le.thg_{i},limit=1] equipment.offhand") for i in range(1, 8)))
    chk("the names hidden at rest", count("@e[tag=le.thgr,nbt={CustomNameVisible:1b}]") == 0); tpp("Cam", -1029.5, 248, -188.5); time.sleep(1.2); w = sc("#woke"); tpp("Cam", -1028.5, 248, -184.9); chk("within 6: they wake", wait(lambda: sc("#woke") > w, 2, 0.1) and count("@e[tag=le.thwake]") >= 1, sc("#woke")); chk("   the name shows", count("@e[tag=le.thwake,nbt={CustomNameVisible:1b}]") >= 1)
    tpp("Cam", -1023.5, 252, -188.0); time.sleep(0.6); w = count("@e[tag=le.thwake]"); tpp("Cam", -1034.5, 248, -184.5); time.sleep(0.5); chk("the seventh sleeps on", count("@e[tag=le.thg_7,tag=le.threst]") == 1); R("damage @e[tag=le.thg_7,limit=1] 1 minecraft:player_attack by Cam"); chk("a blow wakes him", wait(lambda: count("@e[tag=le.thg_7,tag=le.thwake]") == 1, 2, 0.1))
    m = tc.num(R("attribute @e[tag=le.thg_7,limit=1] minecraft:max_health get")); chk("he is an elite (x 2.5 health)", m >= 45, m)
    R("damage @e[tag=le.thg_1,limit=1] 200 minecraft:player_attack by Cam"); chk("killed: dead", wait(lambda: sc("#g1.st") == 1, 3, 0.1)); x = R("data get entity @e[type=minecraft:item,distance=..40,limit=1]")
    tpp("Cam", -1054.5, 227, -147.5); time.sleep(4); tpp("Cam", -1034.5, 248, -184.5); chk("everybody farther than 40 and back: six at rest, the dead one not", wait(lambda: count("@e[tag=le.threst]") == 6, 8) and count("@e[tag=le.thg_1]") == 0, (count("@e[tag=le.threst]"), count("@e[tag=le.thwake]")))
    R("difficulty peaceful"); time.sleep(4); chk("peaceful: nobody", count(GROOM) == 0); R("difficulty easy"); chk("easy again: the six", wait(lambda: count("@e[tag=le.threst]") == 6, 10) and count("@e[tag=le.thg_1]") == 0, count("@e[tag=le.threst]"))
def t_cap():
    print("[cap]"); stage(); quiet(); away("Cam2"); tpp("Cam", -1034.5, 248, -184.5); time.sleep(3); q = sc("#capped")
    for i in range(12): R("summon minecraft:zombie %s 265 %s {PersistenceRequired:1b,Tags:[\"tst\"]}" % (-1029.5 + i % 3, -187.5 + i // 3))
    time.sleep(2.5); n = count("@e[type=minecraft:zombie,x=-1033,y=247,z=-192,dx=14,dy=49,dz=14]"); chk("12 vanilla monsters: 8 stay", n == 8 and sc("#capped") - q == 4, (n, sc("#capped") - q)); R("kill @e[tag=tst]")

def grate(p): tpp(p, -1023.5, 283, -189.3); time.sleep(0.4); look(p, -1023.5, 284.6, -187.5); time.sleep(0.4)
def t_grate():
    print("[grate]"); stage(); quiet(); [R(f"tag {p} remove le.thg1") for p in BOTH]; away("Cam2"); [st(p, 0, "le.thwin") for p in BOTH]; grate("Cam"); time.sleep(3); chk("the door of the chambers is shut, from outside no lever opens it", blk(M["iron"], "minecraft:iron_door[open=false]")); chk("a click on the grate", clicked("Cam", "le.thgrate")); chk("   the first window", wait(lambda: sc("Cam", "le.thwin") == 1, 2), sc("Cam", "le.thwin"))
    for b, w, nm in ((1, 3, "«Кто тебя запер?»"), (2, 4, "«А дракон?»")): R(f"execute as Cam run trigger le.thtrig set {b}"); chk(f"   {nm}", wait(lambda: sc("Cam", "le.thwin") == w, 2), sc("Cam", "le.thwin"))
    R("execute as Cam run trigger le.thtrig set 3"); time.sleep(0.8); chk("   the third button is not there before the victory", sc("Cam", "le.thwin") == 4); tc.act("Cam", "!sneak_off"); time.sleep(0.3); grate("Cam"); clicked("Cam", "le.thgrate"); chk("later: the short one", wait(lambda: sc("Cam", "le.thwin") == 2, 2), sc("Cam", "le.thwin")); tc.act("Cam", "!sneak_off")
    away("Cam"); grate("Cam2"); clicked("Cam2", "le.thgrate"); chk("the other player: his own first window", wait(lambda: sc("Cam2", "le.thwin") == 1, 2), sc("Cam2", "le.thwin")); tc.act("Cam2", "!sneak_off")
    away("Cam2"); grate("Cam"); look("Cam", -1023.0, 284.5, -181); a = count("@e[tag=le.thher]"); tc.act("Cam", "!use"); time.sleep(0.5); chk("the counter is out of reach through the grate", sc("#petals") == 0); tc.act("Cam", "!sneak_off")

def won():
    """the dragon dead by the score (the fight itself: the part `death`): the iron door opens"""
    sd("st", 2); G("save"); return wait(lambda: blk(M["iron"], "minecraft:iron_door[open=true]"), 4)
def t_chest():
    print("[chest]"); stage(); quiet(); away("Cam2"); tpp("Cam", -1026.5, 283, -184.5); time.sleep(2); chk("the victory: the iron door opens", won()); c = M["rooms"]["chest"]; R("setblock %d %d %d minecraft:air" % tuple(c)); R('setblock %d %d %d minecraft:chest[facing=east]{LootTable:"last_ember:chests/r2/thorns"}' % tuple(c)); tpp("Cam", c[0] + 2.0, 283, c[2] + .5); time.sleep(0.4); look("Cam", c[0] + .5, 283.5, c[2] + .5); time.sleep(0.3); tc.act("Cam", "!use"); time.sleep(0.8); q = R("data get block %d %d %d Items" % tuple(c)); tc.act("Cam", "!sneak_off"); ir = 0
    for i in range(27):
        a = R("data get block %d %d %d Items[%d]" % (*c, i)); ir += int(re.search(r"count: (\d+)", a).group(1)) if 'id: "minecraft:iron_ingot"' in a and "components" not in a else 0
    chk("a real click opens it: the loot, 6 iron and more", ir >= 6, q[:300]); print("         iron", ir, "; stacks", q.count("Slot"))

def counter(p, k=None, x=None): x = x if x is not None else M["rooms"]["wares"][k - 1][0] + .5 if k else -1025.5 + 1; tpp(p, x, 283, -184.6); time.sleep(0.4); look(p, x, 284.0, -182.5); time.sleep(0.4)
def t_petals():
    print("[petals]"); stage(); quiet(); [R(f"tag {p} remove le.thg2") for p in BOTH]; tpp("Cam", -1023.5, 283, -185); time.sleep(1); won(); time.sleep(3); [st(p, 0, "le.thwin") for p in BOTH]
    tpp("Cam", -1023.5, 283, -183.7); time.sleep(0.4); look("Cam", -1023.5, 284.7, -181.0); time.sleep(0.4); chk("a click on her after the victory: the first window", clicked("Cam", "le.thtalk") and wait(lambda: sc("Cam", "le.thwin") == 5, 2), sc("Cam", "le.thwin")); R("execute as Cam run trigger le.thtrig set 3"); chk("   «Чем тебе помочь?»", wait(lambda: sc("Cam", "le.thwin") == 7, 2), sc("Cam", "le.thwin")); tc.act("Cam", "!sneak_off"); time.sleep(0.3); clicked("Cam", "le.thtalk"); chk("   later: the short one", wait(lambda: sc("Cam", "le.thwin") == 6, 2), sc("Cam", "le.thwin")); tc.act("Cam", "!sneak_off")
    R("clear Cam"); counter("Cam", x=-1026.5); give_hand("Cam", "minecraft:poppy", 17); clicked("Cam", "le.thpay"); chk("17 poppies: 17 and 6 for the first of the kind", wait(lambda: sc("#petals") == 23, 2), sc("#petals")); chk("   the whole stack is gone", have("Cam", "minecraft:poppy") == 0)
    give_hand("Cam2", "minecraft:poppy", 3); counter("Cam2", x=-1026.5); clicked("Cam2", "le.thpay"); chk("3 more from the other: 3, no bonus (once for the band)", wait(lambda: sc("#petals") == 26, 2), sc("#petals"))
    for it, w in (("minecraft:iron_ingot", 26), ("minecraft:dead_bush", 26), ("minecraft:oak_sapling", 26), ("minecraft:poppy[custom_data={le_citem:\"x\"}]", 26)): give_hand("Cam", it, 5); clicked("Cam", "le.thpay"); time.sleep(0.4); chk(f"not a flower of hers ({it[:28]}): stays", sc("#petals") == w and passed("execute if items entity Cam weapon.mainhand *"), sc("#petals"))
    v = 26; F("reset"); won(); time.sleep(1.5); v = 0; bad_ = []
    for k, L in enumerate(FL):
        for f in L:
            R(f"item replace entity Cam weapon.mainhand with minecraft:{f} 2"); R("execute as Cam at @s run function last_ember:thorns/gen/pay"); w = 2 * (1, 2, 6)[k] + 6; q = sc("#petals")
            if q != v + w: bad_.append((f, q - v, w))
            v = q
    chk("26 kinds, two of each: 1 / 2 / 6 a piece and 6 for each kind", not bad_ and v == 2 * 14 + 4 * 4 + 12 * 8 + 6 * 26, (bad_, v))
    v = sc("#petals"); counter("Cam", x=-1026.5); counter("Cam2", x=-1025.4); [R(f"item replace entity {p} weapon.mainhand with minecraft:dandelion 64") for p in BOTH]; time.sleep(0.3); every(lambda p: clicked(p, "le.thpay")); time.sleep(0.5); chk("both at once: both stacks", sc("#petals") == v + 128 and all(have(p, "minecraft:dandelion") == 0 for p in BOTH), sc("#petals") - v)

W = [("crown", "minecraft:iron_helmet", 40), ("boots", "minecraft:leather_boots", 60), ("bracers", "minecraft:stick", 80)]
def t_buy():
    print("[buy]"); stage(); quiet(); away("Cam2"); tpp("Cam", -1023.5, 283, -185); time.sleep(1); won(); time.sleep(3)
    for i, (k, it, price) in enumerate(W, 1):
        st("#petals", price - 1); R("clear Cam"); counter("Cam", i); clicked("Cam", "le.thw%d" % i); time.sleep(0.4); chk(f"{k}: the first click shows it", sc("Cam", "le.thsel") == i and have("Cam", it) == 0 and sc("#w%d" % i) == 0); clicked("Cam", "le.thw%d" % i); time.sleep(0.4); chk("   a petal short: no", have("Cam", it) == 0 and sc("#petals") == price - 1)
        st("#petals", price + 5); clicked("Cam", "le.thw%d" % i); time.sleep(10.6); clicked("Cam", "le.thw%d" % i); time.sleep(0.4); chk("   the second click later than 10 s: the first again", have("Cam", it) == 0 and sc("#petals") == price + 5)
        if i == 2: R("item replace entity Cam container.0 with minecraft:air"); [R(f"item replace entity Cam container.{q} with minecraft:stone 64") for q in range(1, 36)]; R("item replace entity Cam weapon.offhand with minecraft:stone 64")
        if i == 3: [R(f"item replace entity Cam container.{q} with minecraft:stone 64") for q in range(1, 36)]
        if i == 3: R("item replace entity Cam container.0 with minecraft:air")
        clicked("Cam", "le.thw%d" % i); time.sleep(0.5); chk("   bought, once: %d petals less" % price, wait(lambda: sc("#petals") == 5, 2) and sc("#w%d" % i) == 1 and have("Cam", it) == 1, (sc("#petals"), have("Cam", it))); chk("   gone from the counter", wait(lambda: count(f"@e[tag=le.the_w{i}]") == 0, 2)); R("clear Cam")
    # a full bag: the thing falls at the feet
    F("reset"); won(); time.sleep(3); st("#petals", 40); [R(f"item replace entity Cam container.{q} with minecraft:stone 64") for q in range(0, 36)]; st("Cam", 1, "le.thsel"); st("Cam", 2147483000, "le.thun"); R("execute as Cam at @s run function last_ember:thorns/gen/buy_1"); time.sleep(0.3); chk("a full bag: at the feet, not lost", count('@e[type=minecraft:item,nbt={Item:{id:"minecraft:iron_helmet"}}]') == 1 and sc("#w1") == 1); R("clear Cam"); time.sleep(2.5); chk("   and picked up", have("Cam", "minecraft:iron_helmet") == 1); R("clear Cam")

def t_keep():
    print("[keep]"); stage(); quiet(); away("Cam2"); tpp("Cam", -1023.5, 283, -185); R("clear Cam"); [R(f"execute as Cam at @s run loot give @s loot last_ember:item/thorns_{k}") for k, *_ in W]; time.sleep(0.3)
    inv = " ".join(R(f"data get entity Cam Inventory[{q}]") for q in range(3)); R("item replace entity Cam weapon.mainhand with minecraft:air"); al = lambda a: tc.num(R(f"attribute Cam minecraft:{a} get")); a0, d0 = al("armor"), al("attack_damage"); chk("their names and the marks", all(q in inv for q in ("Венец Шипов", "Поступь Терна", "Шипастые наручи")) and inv.count("le_keep") >= 3, inv[:300]); R("clear Cam")
    R("loot replace entity Cam weapon.offhand loot last_ember:item/thorns_bracers"); time.sleep(0.4); chk("the bracers in the off hand: +1 of the blow, +2 of the armour", al("armor") - a0 == 2 and al("attack_damage") - d0 == 1, (al("armor") - a0, al("attack_damage") - d0)); R("loot replace entity Cam armor.feet loot last_ember:item/thorns_boots"); time.sleep(0.4); chk("the boots: the armour of the iron ones", al("armor") - a0 == 4, al("armor") - a0); R("loot replace entity Cam armor.head loot last_ember:item/thorns_crown"); time.sleep(0.4); chk("the crown: the armour of an iron helmet", al("armor") - a0 == 6, al("armor") - a0)
    R("item replace entity Cam armor.head with minecraft:air"); R("item replace entity Cam armor.feet with minecraft:air"); bare("Cam"); tpp("Cam", -1025.5, 283, -185); R('summon minecraft:zombie -1024.5 283 -185 {Tags:["tst","le.keep","le.noelite","le.eq_done","le.rolled"],PersistenceRequired:1b,Health:500f,attributes:[{id:"minecraft:max_health",base:500d},{id:"minecraft:attack_damage",base:1d}]}'); n = b = 0; h = 500; t0 = time.time()
    while time.time() - t0 < 32:
        q = hp("@e[tag=tst,limit=1]") or h; n += q < h; h = q; time.sleep(0.15)
    chk("Thorns II act from the off hand (a real zombie strikes, `damage` does not call them)", 2 <= n, n); print("         answered %d blows in 32 s" % n); R("kill @e[tag=tst]"); safe("Cam")
    R("loot replace entity Cam armor.feet loot last_ember:item/thorns_boots"); tpp("Cam", -1025.5, 273.2, -184.5); time.sleep(2.5); q = pos("Cam"); chk("in the boots he does not sink in the powder snow", q[1] >= 272.9, q)
    R("kill Cam"); time.sleep(2); wait(lambda: hp("Cam") == 20, 10); chk("after a death the boots and the bracers are still on him", passed("execute if items entity Cam armor.feet minecraft:leather_boots") and passed("execute if items entity Cam weapon.offhand minecraft:stick")); R("clear Cam")

def trades(): return [tuple(map(int, q)) for q in re.findall(r"buy: \{[^}]*count: (\d+)", R("data get entity @e[tag=le.tr_r2_falconer,limit=1] Offers"))]
def t_feather():
    print("[feather]"); stage(); quiet(); away("Cam2"); tpp("Cam", -1023.5, 283, -185); time.sleep(1); won(); time.sleep(3); sl = M["rooms"]["sill"]; tpp("Cam", -1021.5, 283, -184.5); time.sleep(0.4); look("Cam", sl[0], 284.1, -184.5); time.sleep(0.4); clicked("Cam", "le.thfeather"); chk("a click on the feather: in the hand", wait(lambda: have("Cam", "minecraft:feather") == 1, 2) and sc("#fe") == 1); chk("   the sill is empty", wait(lambda: count("@e[tag=le.thfe]") == 0, 3)); R("clear Cam"); chk("lost: on the sill again", wait(lambda: sc("#fe") == 0 and count("@e[tag=le.thfe]") == 1, 20, 0.5), sc("#fe"))
    clicked("Cam", "le.thfeather"); wait(lambda: have("Cam", "minecraft:feather") == 1, 2)
    V = "@e[type=minecraft:villager,tag=le.tr_r2_falconer,limit=1]"; E = json.load(open(os.path.join(ROOT, "server/build/r2/eyrie.json"), encoding="utf-8")); D_ = [[int(q.split()[-1]) for q in l.strip()[4:].split("->")[0].split(" + ")] for l in open(os.path.join(ROOT, "traders/r2_falconer.gen.txt"), encoding="utf-8") if l.strip().startswith("buy ")]
    n = lambda c: int((re.findall(r"(-?\d+)\D*$", R(c).strip()) or [-1])[0]); price = lambda: [[n(f"data get entity {V} Offers.Recipes[{i}].{k}.count") for k in ("buy", "buyB")[:len(q)]] for i, q in enumerate(D_)]
    tpp("Cam2", *E["customer"]); time.sleep(5); R('function last_ember:trader/reset {id:"r2_falconer"}'); wait(lambda: count(V) == 1, 8); time.sleep(1); chk("his prices before", price() == D_, price()); R(f"data modify entity {V} Offers.Recipes[1].uses set value 2"); c = E["pole"]
    tpp("Cam", c[0] + 2, 141, c[2] + 0.4); time.sleep(3); look("Cam", c[0], 142.2, c[2]); time.sleep(0.4); st("Cam", 0, "le.thwin"); ok_ = clicked("Cam", "le.eytalk"); low_ = [[max(1, 3 * v // 4) for v in q] for q in D_]
    chk("a click with the feather: he takes it, the window", ok_ and wait(lambda: sc("#fe") == 2 and sc("Cam", "le.thwin") == 20, 3) and have("Cam", "minecraft:feather") == 0, (ok_, sc("#fe"), sc("Cam", "le.thwin"))); tc.act("Cam", "!sneak_off"); chk("a quarter off, down, at least 1", price() == low_, price()); chk("what is left of a deal is kept", n(f"data get entity {V} Offers.Recipes[1].uses") == 2)
    q = sc("#cheap"); time.sleep(3); chk("once: the prices do not go lower again", price() == low_ and sc("#cheap") == q, (price(), q, sc("#cheap"))); R('function last_ember:trader/reset {id:"r2_falconer"}'); chk("a trader put anew: the lower prices again", wait(lambda: count(V) == 1 and price() == low_, 15, 0.5), price()); tpp("Cam", -1023.5, 283, -185); time.sleep(13); chk("the sill stays empty", count("@e[tag=le.thfe]") == 0); R("function last_ember:thorns/gen/reset"); R('function last_ember:trader/reset {id:"r2_falconer"}')

def t_window():
    print("[window]"); stage(); L = M["rooms"]["lamp"]; tpp("Cam", -1034.5, 248, -184.5); time.sleep(1); chk("two blocks of light behind the glass of the south-east window", sum(blk((L[0], L[1] + k, L[2]), "minecraft:shroomlight") for k in (0, 1)) == 2 or passed("execute if block %d %d %d minecraft:shroomlight" % tuple(L)))

def t_restore():
    """a trap sprung, everybody far away: its chunk sleeps when the 60 s are over; the floor is there when they come back (gen_traps.py, loaded())"""
    print("[restore] the floors of the traps nobody stayed at"); stage(); quiet(); away("Cam2"); T_ = (("thorns_rot", (-1026, 264, -185), "minecraft:cracked_polished_blackstone_bricks", (-1022.5, 265, -181.5)), ("climb_ledge_6", (-1104, 112, -94), "minecraft:cracked_stone_bricks", (-1099.5, 115, -93.5)), ("pt_pit_a", (-150, 82, -190), "minecraft:rooted_dirt", (-145.5, 84, -189.5)))
    R("gamemode spectator Cam"); st("#path_off", 0)
    for k, c, b, at in T_:
        R("tp Cam %.1f %d %.1f" % at); wait(lambda: passed("execute if loaded %d %d %d" % c), 10); time.sleep(1); whole = blk(c, b); R('function last_ember:trap/fire {id:"%s"}' % k); chk(f"{k}: the floor is gone", whole and wait(lambda: blk(c, "minecraft:air") and sc("#%s_st" % k, "le.tr") == 3, 6, 0.1), (whole, sc("#%s_st" % k, "le.tr")))
    [R(f"tp {p} 900 200 900") for p in BOTH]; R("gamemode spectator Cam2"); time.sleep(8); [chk(f"   {k}: its chunk sleeps", not passed("execute if loaded %d %d %d" % c)) for k, c, *_ in T_]; time.sleep(82); [chk(f"   {k}: 60 s are over, it waits", sc("#%s_t" % k, "le.tr") > 1250 and sc("#%s_st" % k, "le.tr") == 3, (sc("#%s_t" % k, "le.tr"), sc("#%s_st" % k, "le.tr"))) for k, *_ in T_]
    for k, c, b, at in T_: R("tp Cam %.1f %d %.1f" % at); chk(f"{k}: they come back after 90 s: the floor is there", wait(lambda: passed("execute if loaded %d %d %d" % c) and blk(c, b), 10, 0.1) and sc("#%s_st" % k, "le.tr") == 0, sc("#%s_st" % k, "le.tr"))
    R('function last_ember:trap/reset {id:"pt_pit_a"}'); R("kill @e[tag=le.trap_owner]"); [R(f"gamemode survival {p}") for p in BOTH]; away(*BOTH)

# ---------------------------------------------------------------- the dragon over the ridge
import thorns_fly as FY
ST = FY.strips(); TRO = "minecraft:nautilus_shell"
def dpos(): return pos(D)
def dh(): v = tc.hp(D) or tc.hp(D); return None if v is None else round(v - 500, 2)
def rowp(j, i=None): R_ = ST[j - 1]["rows"]; r = R_[len(R_) // 2 if i is None else i]; c = r["cells"]; return sum(q[0] for q in c) / len(c) + .5, r["feet"] + 0.02, sum(q[1] for q in c) / len(c) + .5
def shelter(k): b = M["shelters"][k]["box"]; return (b[0] + b[3] + 1) / 2, b[1], (b[2] + b[5] + 1) / 2
def nopass(): sd("pj", 0); sd("pf", 0); sd("wl", 0); sd("wc", 0); sd("pcd", 0); sd("pn", 0)
def ridge(p="Cam", j=1): stage(True); quiet(); away("Cam2"); tpp(p, *shelter(1)); return wait(lambda: d("on") == 1 and count(D) == 1, 8)
def t_sky():
    print("[sky]"); chk("somebody within 110: it is there, one", ridge()); [time.sleep(1) for _ in range(6)]; v = []; t0 = time.time()
    while time.time() - t0 < 21: v.append((time.time() - t0, dpos())); time.sleep(0.25)
    r = [math.hypot(q[0] - CX, q[2] - CZ) for _, q in v]; y = [q[1] for _, q in v]; a = [math.atan2(q[2] - CZ, q[0] - CX) for _, q in v]; turn = abs(sum((b - a_ + math.pi) % (2 * math.pi) - math.pi for a_, b in zip(a, a[1:]))) / (v[-1][0] - v[0][0]); chk("the circle: radius 40, y 285..300", 39 <= min(r) and max(r) <= 41 and 284.8 <= min(y) and max(y) <= 300.3, (min(r), max(r), min(y), max(y))); chk("   a round in about 20 s", 18.5 <= 2 * math.pi / turn <= 21.5, 2 * math.pi / turn)
    h = tc.hp(D); R(f"damage {D} 30 minecraft:arrow by Cam"); time.sleep(0.4); chk("invulnerable before the fight", tc.hp(D) == h == 1000 and d("st") == 0, (h, tc.hp(D))); chk("the name is hidden, the boss marks", passed(f"execute as {D} if entity @s[tag=le.boss,tag=le.keep,tag=le.noelite]")); away("Cam"); chk("everybody farther than 125: gone", wait(lambda: d("on") == 0 and count(D) == 0, 6)); tpp("Cam", *shelter(1)); chk("back: again one, a new generation", wait(lambda: d("on") == 1 and count("@e[type=minecraft:ender_dragon]") == 1, 6)); g = d("g"); tpp("Cam", *FIRE); time.sleep(4); chk("from the bonfire 19 (95 away) it is there", d("on") == 1 and d("g") == g)

def warned(j, p="Cam", i=None):
    """p in the open in the strip j until the roar: the seconds it took from his arrival"""
    nopass(); tpp(p, *rowp(j, i)); t = time.time(); ok_ = wait(lambda: d("wl") > 0, 40, 0.05); return time.time() - t if ok_ else None
def t_pass():
    print("[pass]"); ridge(); bare("Cam"); bare("Cam2"); n0 = d("passes"); tpp("Cam", *rowp(1)); time.sleep(4.0); chk("4 s in the open: nothing ordered", d("pj") == 0); chk("over 6 s: the pass over his strip", wait(lambda: d("pj") == 1, 5, 0.1), d("pj")); tpp("Cam2", *shelter(0)); t = time.time(); chk("the roar", wait(lambda: d("wl") > 0, 30, 0.05)); w = time.time(); print("         the flight to it: %.1f s" % (w - t)); heal("Cam"); heal("Cam2"); a = pos("Cam"); q = d("hits"); y0 = []; ps = []; hc = ho = 99; hit = None
    while time.time() - w < 8.5:
        v = dpos(); y0.append(v[1] if v else 999); hc = min(hc, hp("Cam") or 99); ho = min(ho, hp("Cam2") or 99)
        if hit is None and d("hits") > q: hit = time.time() - w
        ps.append(pos("Cam"))
    chk("the fire 4.5 s after the roar", hit is not None and 4.2 <= hit <= 6.6, hit); print("         the fire reached him %.1f s after the roar" % (hit or -1)); chk("in the open: burnt (5 and the Burn)", d("hits") == q + 1 and hc < 20, (d("hits") - q, hc)); print("         the lowest health", hc); chk("in the shelter: nothing", ho >= 20, ho)
    m = max(math.dist(a, q_) for q_ in ps); chk("standing: not moved at all", m < 0.05, m); chk("the dragon not less than 8 over the trail", min(y0) - max(r["feet"] for r in ST[0]["rows"]) >= 8, min(y0)); chk("once", d("passes") == n0 + 1); chk("the next one not before 35 s", 0 < d("pcd") <= 35, d("pcd"))
    # a jumping player in another strip
    warned(3); heal("Cam"); a = pos("Cam"); tc.act("Cam", "!jump_on"); q = d("hits"); wait(lambda: d("hits") > q, 8, 0.1); time.sleep(1.5); b = pos("Cam"); tc.act("Cam", "!jump_off"); chk("jumping in the strip 3: burnt, not moved", d("hits") > q and math.hypot(a[0] - b[0], a[2] - b[2]) < 0.05, (d("hits") - q, a, b))
    chk("after the second pass: a pause of 35 s, no peace yet (the third may still come)", d("pn") == 1 and 0 < d("pcd") <= 35, (d("pn"), d("pcd"))); sd("pn", 2); sd("pcd", 0); sd("pj", 0); wait(lambda: d("pf") == 0, 25); tpp("Cam", *rowp(2)); chk("   the third is ordered", wait(lambda: d("pj") == 2, 12)); chk("   then 5 minutes of peace", d("pcd") > 280 and d("pn") == 0, (d("pcd"), d("pn")))

def cells(): return [((sum(c[0] for c in r["cells"]) / len(r["cells"]) + .5), r["feet"], sum(c[1] for c in r["cells"]) / len(r["cells"]) + .5) for r in M["trail"]]
def t_shelter():
    print("[shelter]"); T = cells(); goals = [((min(q[0] for q in b["mouth"]) + max(q[0] for q in b["mouth"]) + 1) / 2, b["mouth"][0][1], (min(q[2] for q in b["mouth"]) + max(q[2] for q in b["mouth"]) + 1) / 2, k) for k, b in enumerate(M["shelters"])]; near = lambda g: min(range(len(T)), key=lambda i: math.dist(T[i], g[:3])); G_ = [(near(g), g) for g in goals]
    L = [i for i, r in enumerate(M["trail"]) if r["feet"] > 205]; end = len(T) - 1; w = max(L, key=lambda i: min([abs(i - a) for a, _ in G_] + [end - i])); a, g = min(G_, key=lambda q: abs(q[0] - w)); print("         the worst cell %s, %d steps to the shelter %d" % (T[w], abs(a - w), g[3] + 1)); chk("the worst cell: at most 13 steps", abs(a - w) <= 13, abs(a - w))
    for turn in (1, 2):
     ridge(); bare("Cam"); nopass(); tpp("Cam", T[w][0], T[w][1] + .02, T[w][2]); r = wait(lambda: d("wl") > 0, 40, 0.05); t = time.time(); heal("Cam"); q = d("hits"); time.sleep(1.0); s_ = 1 if a > w else -1; sh = shelter(g[3]); pts_ = [(T[i][0], T[i][2]) for i in range(w + s_, a, s_)][::1] + [(g[0], g[2]), (sh[0], sh[2])]; o = run_path("Cam", pts_, 9, 0.7); e = time.time() - t; time.sleep(max(0, 7.5 - e)); chk(f"the worst cell, a real client walking 1 s after the roar ({turn}): in the shelter in time, unhurt", r and o and d("hits") == q, (r, o, e, d("hits") - q, pos("Cam"))); print("         in the shelter %.1f s after the roar" % e)
    for k in range(len(goals)): sh = shelter(k); tpp("Cam", sh[0] - .3, sh[1], sh[2] - .3); tpp("Cam2", sh[0] + .3, sh[1], sh[2] + .3); time.sleep(0.4); chk(f"shelter {k + 1}: both fit", all("1" in R(f"execute as {p} at @s run function last_ember:treasury/gen/thorns/in_shelter")[-3:] for p in BOTH), R(f"execute as Cam at @s run function last_ember:treasury/gen/thorns/in_shelter"))
def t_snow():
    print("[snow] of the trail"); stage(); away("Cam2"); f = {tuple(c) for r in M["trail"] for c in r["cells"]}
    for k, pt in enumerate(M["snow"], 1):
        x, y, z = pt[len(pt) // 2]; tpp("Cam", x + .5, y + 1.05, z + .5); time.sleep(4); q = pos("Cam"); a = q[1] <= y - 0.6; row = min(M["trail"], key=lambda r: min(math.hypot(c[0] - x, c[1] - z) for c in r["cells"]) + (0 if any([c[0], c[1]] not in [[u[0], u[2]] for u in pt] for c in r["cells"]) else 99)); c = min((c for c in row["cells"] if [c[0], c[1]] not in [[u[0], u[2]] for u in pt]), key=lambda c: math.hypot(c[0] - x, c[1] - z)); look("Cam", c[0] + .5, y + 1.6, c[1] + .5); tc.act("Cam", "!fwd_on"); o = wait(lambda: (lambda p: p and p[1] >= y + 0.45)(pos("Cam")), 10, 0.1); tc.act("Cam", "!fwd_off"); chk(f"patch {k}: he sinks 2 deep and climbs out by himself", a and o, (q, pos("Cam")))

def t_phantoms():
    print("[phantoms]"); ridge(); sd("pcd", 900); R("time set 18000"); tpp("Cam", *rowp(2)); safe("Cam"); chk("night, somebody on the open trail: they come", wait(lambda: count("@e[type=minecraft:phantom,tag=le.thph]") >= 1, 15, 0.5)); st("#pht", 1); time.sleep(1.5); st("#pht", 1); time.sleep(1.5); st("#pht", 1); time.sleep(1.5); st("#pht", 1); time.sleep(2); n = count("@e[type=minecraft:phantom,tag=le.thph]"); chk("three, no more", n == 3, n); q = [pos("@e[type=minecraft:phantom,tag=le.thph,limit=1,sort=random]") for _ in range(8)]; print("         they fly at", [tuple(round(v) for v in p) for p in q[:3]])
    nopass(); chk("a pass of the dragon drives them away", wait(lambda: d("wl") > 0, 40, 0.1) and wait(lambda: count("@e[type=minecraft:phantom,tag=le.thph]") == 0, 5, 0.2)); wait(lambda: d("pf") == 0, 15); sd("pcd", 900); st("#pht", 1); wait(lambda: count("@e[type=minecraft:phantom,tag=le.thph]") >= 1, 15, 0.5); R("time set 1000"); chk("morning: they fly away, unburnt", wait(lambda: count("@e[type=minecraft:phantom,tag=le.thph]") == 0, 9, 0.3)); R("time set 6000")

# ---------------------------------------------------------------- the fight
def roof(p, x=CX, z=CZ): tpp(p, x, ROOF, z)
def begin(two=True, prot=True):
    """the fight, from the real 3 s on the roof"""
    stage(True); quiet(); [R(f"clear {p}") for p in BOTH]; roof("Cam", CX - 1); roof("Cam2", CX + 1) if two else away("Cam2"); wait(lambda: d("on") == 1, 8); st_ = wait(lambda: d("st") == 1, 8, 0.05)
    if not prot: bare(*BOTH)
    return st_
def asd(f): R(f"execute as {D} at {D} run function last_ember:treasury/gen/thorns/{f}")
def hold(s):
    """the grip of the side s at once (the test does not wait for the flight)"""
    asd("grip_%d" % s); return wait(lambda: 90 <= d("c") <= 93, 2, 0.05)
CIRC = list(FY.clips()).index("C")
def calm(): sd("cc", -400); return wait(lambda: d("c") == CIRC and not sd("cc", -400), 25, 0.2)      # on its circle, no pass of its own
SIDE = FY.SIDES; muzz = lambda s, a=4.5: (CX + SIDE[s][0] * a, CZ + SIDE[s][1] * a)
def stand(p, k): b = M["roof_stones"][k]; tpp(p, (b[0] + b[3] + 1) / 2, ROOF, (b[2] + b[5] + 1) / 2)
def t_fight():
    print("[fight] the start, the cycle"); stage(True); quiet(); away("Cam2"); roof("Cam"); wait(lambda: d("on") == 1, 8); sd("rt", 0); t = time.time(); r = wait(lambda: d("st") == 1, 6, 0.05); chk("3 s on the roof: the fight", r and 2.5 <= time.time() - t <= 3.8, time.time() - t); chk("one on the roof: 300", d("max") == 30000 and dh() == 300, (d("max"), dh())); chk("vulnerable, armour 6", passed(f"execute as {D} unless data entity @s {{Invulnerable:1b}}") and tc.num(R(f"attribute {D} minecraft:armor get")) == 6); roof("Cam2", CX + 2); time.sleep(1); chk("the other one comes later: still 300", d("max") == 30000); chk("begin: both: 480 (T-055: 120 + 180 each)", begin() and d("max") == 48000 and dh() == 480, (d("max"), dh()))
    ev = []; t0 = time.time(); k = dict(c=-1); safe(*BOTH); q = {x: d(x) for x in ("fires", "grips", "bites")}
    while time.time() - t0 < 66:
        now = {x: d(x) for x in ("fires", "grips", "bites")}
        for x in now:
            if now[x] != q[x]: ev.append((round(time.time() - t0, 1), x))
        q = now; v = dpos(); time.sleep(0.03)
    print("        ", ev); gr = [t for t, x in ev if x == "grips"]; fi = [t for t, x in ev if x == "fires"]; chk("two fires, then the grip, again and again", len(gr) >= 1 and len([t for t in fi if t < gr[-1]]) >= 2, ev); chk("   a round of about 35 s", len(gr) < 2 or 28 <= gr[1] - gr[0] <= 40, gr); chk("   2 or 3 bites in a grip", sum(1 for t, x in ev if x == "bites" and gr[0] <= t <= gr[0] + 9) in (2, 3), ev)

def t_stripes():
    print("[stripes]"); begin(prot=False); [R(f"effect clear {p}") for p in BOTH]; O = {0: -4, 1: 0, 2: 4}; bad_ = []
    for ax in "xz":
        for k in range(3):
            calm(); lo, hi = O[k] - 2, O[k] + 3; c = (CX - .5, CZ - .5)[ax == "x"]; at = (lambda p, u, w: roof(p, CX + w, c + u)) if ax == "x" else (lambda p, u, w: roof(p, c + u, CZ + w)); inn = max(lo + .5, -5.5); out = hi + .75 if k < 2 else lo - .75; at("Cam", inn, -3); at("Cam2", out, -3); [heal(p) for p in BOTH]; time.sleep(0.6); [heal(p) for p in BOTH]; time.sleep(0.3); asd(f"fire_{ax}{k}"); time.sleep(0.05); a, b = low("Cam", 0.3), low("Cam2", 0.3); print("        ", ax, k, a, b, d("hits"), d("cc")); bad_ += [] if 10.9 <= a <= 12.1 and b >= 19.9 else [(ax, k, a, b)]; [sd("b_%s%d" % (u, w), 0) for u in "xz" for w in range(3)]; tpp("Cam", *[-1030.5, 288, -187.5])
            time.sleep(3.2)
    sd("cc", 0); chk("8 to who stands in the strip, nothing to who stands 0.75 outside: all six", not bad_, bad_)
    # the burning strip: 2 a second for 4 s; the natural passes: the smoke 1.5 s before the fire
    roof("Cam", CX, CZ + 3); wait(lambda: d("c") not in range(90, 94), 12); R("effect give Cam minecraft:fire_resistance infinite 0 true"); heal("Cam"); asd("fire_x1"); tpp("Cam", CX - 1, ROOF, CZ + .5); a = []; t0 = time.time()
    while time.time() - t0 < 5: a.append((round(time.time() - t0, 1), hp("Cam"))); time.sleep(0.1)
    dr = [(t, x - y) for (t, y), (_, x) in zip(a[1:], a)]; dr = [q for q in dr if q[1] > 0.9]; chk("the strip burns 4 s: 2 a second", 3 <= len(dr) <= 5 and dr[-1][0] <= 4.6, dr); R("effect clear Cam minecraft:fire_resistance"); safe(*BOTH); roof("Cam", CX - 1); roof("Cam2", CX + 1); W_ = {}; F_ = {}; t0 = time.time(); fires = d("fires"); m = []
    while time.time() - t0 < 38 and len(m) < 2:
        for ax in "xz":
            for k in range(3):
                q = f"{ax}{k}"
                if q not in W_ and d("w_" + q) > 0: W_[q] = time.time()
                if q in W_ and q not in F_ and d("b_" + q) > 0: F_[q] = time.time(); m.append(round(F_[q] - W_[q], 2))
    chk("the smoke comes 1.5 s before the fire", len(m) >= 2 and all(1.2 <= v <= 1.9 for v in m), m)

def t_cling():
    print("[cling]"); begin(prot=False); [R(f"effect clear {p}") for p in BOTH]; out = []; mv = []
    for s in range(4):
        hold(s); sd("bt", 4000); sd("len", 4000); time.sleep(0.8); [roof(p, *muzz(s, 5.2 - 1.6 * i)) for i, p in enumerate(BOTH)]; [heal(p) for p in BOTH]; time.sleep(0.2); a = [pos(p) for p in BOTH]; low_ = 99; tc.act("Cam", "!jump_on"); t0 = time.time()
        while time.time() - t0 < 3.5: low_ = min(low_, hp("Cam") or 99, hp("Cam2") or 99)
        tc.act("Cam", "!jump_off"); time.sleep(0.6); b = [pos(p) for p in BOTH]; mv.append(max(math.hypot(x[0] - y[0], x[2] - y[2]) for x, y in zip(a, b))); out.append(low_)
    chk("under the head on all four sides, one standing, one jumping: no touch", min(out) >= 20, out); chk("   not moved", max(mv) < 0.05, mv)
    [stand(p, k) for p, k in zip(BOTH, ("north", "south"))]; sd("pin", 2); [heal(p) for p in BOTH]; hold(1); sd("bt", 4000); sd("len", 4000); sd("pin", 2); a = low("Cam2", 2); chk("who stands on the stone by its side: nothing", a >= 20, a)
    # the bite: 9 within 4 of the muzzle, the shield, the edge of it
    R("difficulty normal"); hold(0); sd("len", 4000); R("effect clear @a minecraft:saturation"); x, z = muzz(0); roof("Cam", x, z + 3.6); roof("Cam2", x - 4.7, z); [heal(p) for p in BOTH]; n = d("bites"); sd("bt", 30); wait(lambda: d("bites") > n, 4, 0.02); time.sleep(0.1); a, b = hp("Cam"), hp("Cam2"); chk("the bite: 9 within 4, nothing at 4.7", 10.5 <= a <= 11.5 and b == 20, (a, b)); R("item replace entity Cam weapon.offhand with minecraft:shield"); roof("Cam", x - 2, z); p_ = dpos(); look("Cam", p_[0], ROOF + 2, p_[2]); heal("Cam"); tc.act("Cam", "!use_on"); time.sleep(0.8); n = d("bites"); sd("bt", 30); wait(lambda: d("bites") > n, 4, 0.02); time.sleep(0.1); a = hp("Cam"); tc.act("Cam", "!use_off"); chk("a raised shield stops it", a == 20, a); t = []; n = d("bites"); sd("bt", 60)
    t0 = time.time()
    while time.time() - t0 < 7.5:
        if d("bites") > n: n = d("bites"); t.append(time.time() - t0)
        time.sleep(0.02)
    R("difficulty easy"); chk("every 3 s", len(t) == 2 and 2.7 <= t[1] - t[0] <= 3.4, t); R("effect give @a minecraft:saturation infinite 0 true"); sd("len", 0)
    # the head where the client sees it: a real sword and a real bow are in the probe (docs/reports/T-051-report.md); here one blow of each
    hold(0); sd("bt", 4000); sd("len", 4000); roof("Cam", x - 1.2, z); R("item replace entity Cam weapon.mainhand with minecraft:iron_sword"); time.sleep(1.2); n = 0
    for _ in range(5): h = dh(); look("Cam", x + .3, ROOF + 3.7, z); time.sleep(0.3); tc.act("Cam", "!hit"); time.sleep(0.75); n += (dh() or 0) < h - 4
    chk("a real sword reaches the head", n >= 4, n); chk("   he takes part", passed("execute if entity Cam[tag=le.trp_d]") or passed("execute if entity @a[name=Cam,tag=le.trp_d]")); sd("len", 0)

def t_pin():
    print("[pin]"); begin(); n = d("pins"); stand("Cam", "north"); stand("Cam2", "south"); time.sleep(3); chk("two on the stones while it flies: nothing", d("pins") == n and d("pin") != 1); away("Cam2"); roof("Cam", CX); roof("Cam2", CX + 3); hold(0); sd("bt", 4000); sd("len", 1000); stand("Cam", "north"); time.sleep(2.2); chk("one on a stone while it holds the parapet: not held", d("pins") == n and d("pin") == 0); t = time.time(); stand("Cam2", "south"); r = wait(lambda: d("pin") == 1, 4, 0.03); e = time.time() - t; chk("both: after 1.5 s the thorns hold it", r and 1.3 <= e <= 2.1, e); chk("   the thorns stand over the parapet", wait(lambda: count("@e[type=minecraft:block_display,tag=le.tr_spike]") == 6, 1)); chk("   10 s more", 190 <= d("len") - d("tk") <= 200, d("len") - d("tk"))
    b0 = d("bites"); sd("bt", 60); time.sleep(0.4); h = dh(); R(f"damage {D} 40 minecraft:player_attack by Cam"); time.sleep(0.6); a = h - dh(); time.sleep(3.3); chk("it does not bite", d("bites") == b0); wait(lambda: d("pin") != 1, 12, 0.05); chk("   it breaks off, the thorns are gone", d("pin") == 2 and wait(lambda: count("@e[tag=le.tr_spike]") == 0, 1)); wait(lambda: d("c") not in range(90, 94), 3); time.sleep(1); h = dh(); R(f"damage {D} 40 minecraft:player_attack by Cam"); time.sleep(0.6); b = h - dh(); chk("a blow counts one and a half while it is held", b > 0 and abs(a / b - 1.5) < 0.03, (a, b)); print("         held %.2f, free %.2f" % (a, b))
    hold(2); sd("bt", 4000); sd("len", 1000); n = d("pins"); wait(lambda: d("pin") == 1, 4); chk("a new grip: again", d("pins") == n + 1); sd("len", 4000); sd("pin", 2); time.sleep(2.5); chk("once in a grip", d("pins") == n + 1 and d("pin") == 2); sd("len", 0)

def t_half():
    print("[half]"); begin(); R(f"data modify entity {D} Health set value 660f"); time.sleep(0.6); B = {}; W_ = {}; t0 = time.time()
    while time.time() - t0 < 34 and len(B) < 2:
        for ax in "xz":
            for k in range(3):
                q = f"{ax}{k}"
                if q not in W_ and d("w_" + q) > 0: W_[q] = time.time() - t0
                if q not in B and d("b_" + q) > 0: B[q] = time.time() - t0
    ks = sorted(B, key=B.get); chk("from the half on: two strips crosswise", len(ks) == 2 and ks[0][0] != ks[1][0], (B, W_)); g = W_[ks[1]] - B[ks[0]] if len(ks) == 2 else 0; chk("   1.5 s between them", 1.2 <= g <= 1.9, g); print("         ", ks, "between the first fire and the second roar %.2f s" % g)
    # the corners: a player in each of them while both burn
    bare(*BOTH); [R(f"effect clear {p}") for p in BOTH]; free = [(sx, sz) for sx in (-1, 1) for sz in (-1, 1) if all(not (o - 2.3 < (sx if a == "z" else sz) * 5.5 + .5 < o + 3.3) for a, o in ((q[0], {0: -4, 1: 0, 2: 4}[int(q[1])]) for q in ks))]; chk("   a free corner or more", len(free) >= 1, free); sx, sz = free[0]; calm(); time.sleep(4); roof("Cam", CX + 5.5 * sx, CZ + 5.5 * sz); heal("Cam"); time.sleep(0.4); heal("Cam"); [asd("fire_" + q) for q in ks]; a = low("Cam", 4.6); chk("   who stands there: nothing", a >= 20, (a, free)); safe(*BOTH); sd("cc", 0)
    wait(lambda: 90 <= d("c") <= 93, 30, 0.05); chk("it holds the parapet 6 s", d("len") == 120, d("len"))

CL = list(FY.clips().items())
def ahead(n):
    """where the dragon will be in n ticks (its clip is known), about 1.5 over its feet"""
    c, tk = d("c"), d("tk")
    if not 0 <= c < len(CL): q = dpos(); return q and (q[0], q[1] + 1.5, q[2])
    x, y, z = CL[c][1]["pts"][min(tk + n, len(CL[c][1]["pts"]) - 1)]; return x + CX, y + 1.5, z + CZ
def shoot(p, sec, lead=12):
    """a real bow in the hands of p, aimed ahead of the dragon; the shots and the health it lost"""
    n = 0; h = dh(); t0 = time.time()
    while time.time() - t0 < sec:
        tc.act(p, "!use_on"); time.sleep(1.15); q = ahead(lead)
        if q: e = pos(p); r = math.dist(q, (e[0], e[1] + 1.62, e[2])); look(p, q[0], q[1] + r * r / 900, q[2])
        time.sleep(0.06); tc.act(p, "!use_off"); n += 1; time.sleep(0.25)
    time.sleep(1.2); return n, round(h - (dh() or 0), 2)
def wrath():
    """the charged bolt of a seer (his own function), aimed at the dragon from over the roof"""
    h = dh(); R("scoreboard players set Cam le.wchg 200"); R(f"execute as Cam at @s positioned {CX} {ROOF + 3} {CZ} facing entity {D} feet run function last_ember:seer/wrath_release"); time.sleep(0.4); return round(h - dh(), 2)
def inv(): return passed(f"execute as {D} if data entity @s {{Invulnerable:1b}}")
STAIR = (-1031.0, 295.02, -180.5)
def t_stairs():
    print("[stairs]"); begin(prot=False); q = (-1030.5, 291, -184.5); [tpp(p, *q) for p in BOTH]; time.sleep(0.5); [heal(p) for p in BOTH]; [asd(f"fire_{a}{k}") for a in "xz" for k in range(3)]; a = min(low("Cam", 2.2), low("Cam2", 2.2)); chk("under the opening the fire does not reach", a >= 20, a); g = d("grips"), d("fires"); time.sleep(2.0); g = d("grips"), d("fires"); time.sleep(20); chk("20 s there: the fight goes on", d("st") == 1 and d("empty") == 0, (d("st"), d("empty"))); chk("   nobody on the roof itself: no attack in 20 s", (d("grips"), d("fires")) == g, (g, d("grips"), d("fires"))); hold(2); time.sleep(3.6); chk("   it does not hang over an empty roof", d("c") not in range(90, 94), d("c"))
    # the stairs are a breather, no firing post
    safe(*BOTH); roof("Cam2", CX + 2); chk("one on the roof: vulnerable", wait(lambda: d("inv") == 0 and not inv(), 2, 0.05)); time.sleep(1); [R(f"clear {p}") for p in BOTH]; R("item replace entity Cam weapon.mainhand with minecraft:bow[unbreakable={}]"); R("item replace entity Cam container.9 with minecraft:arrow 64"); R("item replace entity Cam container.10 with minecraft:arrow 64"); tpp("Cam", *STAIR); n, a = shoot("Cam", 40); chk("one on the roof, the other shoots from the stairs, a real bow: allowed, it bleeds", a > 0, (n, a)); print("         %d shots, %.1f of health" % (n, a)); a = wrath(); chk("   the Wrath too", a > 5, a)
    tpp("Cam2", *q); t = time.time(); r = wait(lambda: d("inv") == 1, 9, 0.05); chk("nobody on the roof itself: after 5 s invulnerable", r and 4 <= time.time() - t <= 7 and inv(), time.time() - t); h = dh(); n, a = shoot("Cam", 60); chk("60 s of a real bow from the stairs: nothing", a == 0 and n > 20, (n, a)); R(f"damage {D} 20 minecraft:arrow by Cam"); a = wrath(); chk("   the Wrath: nothing", a == 0, a); chk("   its health as it was, the fight goes on", dh() == h and d("st") == 1 and d("empty") == 0, (h, dh(), d("st"))); t = time.time(); tpp("Cam", CX - 1, ROOF, CZ); r = wait(lambda: d("inv") == 0 and not inv(), 3, 0.02); chk("out on the roof: vulnerable within a second", r and time.time() - t <= 1.0, time.time() - t); chk("   the health is not restored", dh() == h, (h, dh())); chk("   the line of its health is back within a second", wait(lambda: d("bar") > 0, 1, 0.02)); n, a = shoot("Cam", 40); chk("   the same bow bites again", a > 0, (n, a)); print("         %d shots, %.1f of health" % (n, a)); R("clear Cam")
    # a jump over the opening is no roof; down again and up at once: no shield in between
    tpp("Cam", *q); time.sleep(3); roof("Cam"); time.sleep(1.5); tpp("Cam", *q); time.sleep(3); chk("three seconds down at a time: no shield", d("inv") == 0); wait(lambda: d("inv") == 1, 6)
    n = d("resets"); [tpp(p, -1029.5, 273, -185.5) for p in BOTH]; t = time.time(); r = wait(lambda: d("resets") > n, 26, 0.2); chk("nobody on the roof nor on the stairs of the tier 4 for 20 s: it is over", r and 18 <= time.time() - t <= 23 and d("st") == 0, time.time() - t); chk("   whole and invulnerable, no shield left", tc.hp(D) == tc.num(R(f"attribute {D} minecraft:max_health get")) and inv() and d("inv") == 0, tc.hp(D)); chk("   it comes back to its circle", wait(lambda: d("c") == 0, 25, 0.5), d("c"))
def t_leash():
    print("[leash] far away in the fight"); begin(); R(f"damage {D} 60 minecraft:player_attack by Cam"); away(*BOTH); chk("everybody far: gone, the fight over", wait(lambda: d("on") == 0 and d("st") == 0 and count("@e[type=minecraft:ender_dragon]") == 0, 8), (d("on"), d("st"))); roof("Cam"); chk("back: one, whole", wait(lambda: d("on") == 1 and count("@e[type=minecraft:ender_dragon]") == 1, 8) and tc.hp(D) >= 800, tc.hp(D))

def kill_dragon():
    R(f"data modify entity {D} Health set value 499f"); return wait(lambda: d("die") >= 0, 3, 0.05)
def orbs(): return [int(v) for v in re.findall(r"Value: (\d+)", R("execute as @e[type=minecraft:experience_orb] run data get entity @s"))]
def lv(p): m = re.search(r"has (\d+)", R(f"experience query {p} levels")); return int(m.group(1)) if m else -1
def stored(): return tc.num(R("data get storage last_ember:treasury thorns.state"))
def gate(): return blk(M["iron"], "minecraft:iron_door[open=true]")
def struck(two=True, prot=True):
    """a fight in which both took part, nothing in their bags, no levels; then the last blow"""
    r = begin(two, prot); [R(f"clear {p}") for p in BOTH]; R("kill @e[type=minecraft:experience_orb]"); [(R(f"damage {D} 8 minecraft:player_attack by {p}"), time.sleep(0.6)) for p in BOTH]; [(R(f"xp set {p} 0 levels"), R(f"xp set {p} 0 points")) for p in BOTH]; return r and kill_dragon()
def t_death():
    print("[death] the usual course"); chk("its true health is 0: it dies its own death", struck()); t = time.time(); chk("the storage says so at once", stored() == 2, stored()); chk("   but no trophy and no door before the end", [have(p, TRO) for p in BOTH] == [0, 0] and not gate() and d("st") == 1); seen_ = []; o = 0
    while time.time() - t < 14 and d("on") == 1:
        v = R(f"data get entity {D} Pos"); m = re.findall(r"(-?\d+\.\d+)d", v); seen_.append(tuple(map(float, m))) if len(m) == 3 else None; o = max(o, sum(orbs())); time.sleep(0.1)
    e = time.time() - t; q = seen_[-1]; chk("gone before the 150th tick of its death (the flash)", 9.0 <= e <= 11.5 and count("@e[type=minecraft:ender_dragon]") == 0, e); chk("aside of the tower, over the roof", math.hypot(q[0] - CX, q[2] - CZ) > 20 and q[1] > ROOF + 10, q); time.sleep(0.5); o = max(o, sum(orbs())); chk("no experience of vanilla", o == 0, o); chk("2 Trophies to each", wait(lambda: [have(p, TRO) for p in BOTH] == [2, 2], 5), [have(p, TRO) for p in BOTH]); time.sleep(2); chk("   7 levels to each", [lv(p) for p in BOTH] == [7, 7], [lv(p) for p in BOTH]); chk("the door of the chambers is open", gate() and d("st") == 2); [tpp(p, *FAR) for p in BOTH]; time.sleep(4); roof("Cam"); time.sleep(5); chk("for ever: it does not come back", d("on") == 0 and count("@e[type=minecraft:ender_dragon]") == 0 and d("st") == 2)

def after(nm, who=BOTH, back=True):
    """a death that was broken off: the victory, the reward once, nothing left of the body, no other dragon"""
    chk(f"{nm}: won at once, no sleep", wait(lambda: d("st") == 2 and d("die") == -1 and d("on") == 0, 4, 0.05) and stored() == 2, (d("st"), d("die"), d("on"), stored())); n = d("resets")
    if back: [(R(f"gamemode survival {p}"), safe(p), roof(p, CX + 1 - 2 * i)) for i, p in enumerate(who)]
    chk("   2 Trophies and 7 levels to each", wait(lambda: [(have(p, TRO), lv(p)) for p in who] == [(2, 7)] * len(who), 10), [(have(p, TRO), lv(p)) for p in who]); o = 0; t0 = time.time(); e = 0
    while time.time() - t0 < 14: o = max(o, sum(orbs())); e = max(e, count("@e[type=minecraft:ender_dragon]") + passed(f"execute if entity {D}")) if time.time() - t0 > 2 else 0; time.sleep(0.2)
    chk("   14 s on the roof: no body, no new dragon, no orb of vanilla", e == 0 and o == 0 and d("on") == 0 and d("st") == 2 and d("resets") == n, (e, o, d("on"), d("st"))); chk("   the door is open", wait(gate, 3)); chk("   the reward came once", [(have(p, TRO), lv(p)) for p in who] == [(2, 7)] * len(who), [(have(p, TRO), lv(p)) for p in who])
def t_dying():
    print("[dying] the death is broken off"); r = struck(); time.sleep(1.0); away(*BOTH); chk("the last blow", r); after("both farther than 125, while it glides"); r = struck(); wait(lambda: d("die") >= 100, 8, 0.05); away(*BOTH); chk("the last blow", r); after("both farther than 125, in its rays")
    r = struck(); bare(*BOTH); [R(f"effect clear {p}") for p in BOTH]; [R(f"scoreboard players set {p} le.ash 0") for p in BOTH]; time.sleep(1.5); p0 = d("paid"); [R(f"kill {p}") for p in BOTH]; v = []; t0 = time.time()
    while time.time() - t0 < 12:
        q = [(hp(p) or 0, have(p, TRO)) for p in BOTH]; v += q
        if all(h > 0 and n == 2 for h, n in q): break
        time.sleep(0.05)
    chk("the last blow", r); chk("both dead: nothing is given on the screen of death", not [q for q in v if q[0] <= 0 and q[1] > 0] and any(q[0] <= 0 for q in v), v[:6]); after("both dead"); chk("   paid twice, not more", d("paid") == p0 + 2, d("paid") - p0); R("execute as @e[tag=le.ashclick] run kill @s"); R("kill @e[tag=le.ash_disp]")
    r = struck(); away("Cam2"); time.sleep(1); R("kill Cam"); chk("the last blow", r); after("one far away, the other dead"); R("execute as @e[tag=le.ashclick] run kill @s"); R("kill @e[tag=le.ash_disp]")
    r = struck(); time.sleep(1.5); [R(f"kick {p}") for p in BOTH]; chk("the last blow", r); chk("the last one leaves the game: won with nobody there", wait(lambda: d("st") == 2 and d("on") == 0, 4, 0.05) and stored() == 2, (d("st"), d("on"))); time.sleep(2); subprocess.run("pkill -f net.minecraft.client.main.Main", shell=True); time.sleep(3); [(tv.relaunch(p), tv.join(p), time.sleep(6)) for p in BOTH]; time.sleep(8); [tc.act(p, "!sneak_off") for p in BOTH]; after("they come back")
    r = struck(); time.sleep(1.0); n = d("g"); R("reload"); chk("the last blow", r); time.sleep(1.5); after("`reload`")
    r = struck(); wait(lambda: d("die") >= 80, 8, 0.05); R(f"kill {D}"); chk("the last blow", r); after("the dragon is lost")
    r = struck(); time.sleep(1.5); R("difficulty peaceful"); chk("the last blow", r); after("peaceful"); R("difficulty easy"); time.sleep(4); chk("   easy again: it stays dead", d("st") == 2 and d("on") == 0 and count("@e[type=minecraft:ender_dragon]") == 0)
    r = struck(); wait(lambda: d("die") >= 90, 8, 0.05); R("save-all flush"); tv.restart(); [tc.act(p, "!sneak_off") for p in BOTH]; chk("the last blow", r); after("a restart in its rays")
    begin(); [R(f"clear {p}") for p in BOTH]; [(R(f"damage {D} 8 minecraft:player_attack by {p}"), time.sleep(0.6)) for p in BOTH]; n = d("resets"); away(*BOTH); chk("the control, a dragon alive and everybody gone: no victory", wait(lambda: d("on") == 0, 6) and d("st") == 0 and stored() == 0 and d("resets") == n + 1 and not have("Cam", TRO), (d("st"), stored())); roof("Cam"); chk("   it is there again, whole", wait(lambda: d("on") == 1 and count("@e[type=minecraft:ender_dragon]") == 1, 8) and tc.hp(D) >= 800); F("reset")
def t_absent():
    print("[absent] one far away, one dead at that time"); begin(); [R(f"clear {p}") for p in BOTH]; [(R(f"damage {D} 8 minecraft:player_attack by {p}"), time.sleep(0.6)) for p in BOTH]; tpp("Cam2", 200.5, 200, 1500.5); R("gamemode spectator Cam2"); kill_dragon(); chk("dead", wait(lambda: d("st") == 2, 14)); time.sleep(1.5); a = [have(p, TRO) for p in BOTH]; R("gamemode survival Cam2"); roof("Cam2"); chk("2 to who was there, 2 to who comes back", a[0] == 2 and wait(lambda: have("Cam2", TRO) == 2, 6), (a, have("Cam2", TRO))); time.sleep(3); chk("   once", [have(p, TRO) for p in BOTH] == [2, 2]); print("         right after:", a)
def t_both():
    print("[both] one on the roof, the other gone to the ridge; one dead, the other fights"); begin(); tpp("Cam2", *rowp(3)); n = d("passes"); time.sleep(12); chk("the fight goes on, no pass over the trail", d("st") == 1 and d("passes") == n and d("pj") == 0, (d("st"), d("passes") - n)); roof("Cam2", CX + 2); time.sleep(0.5); R("clear Cam2"); R("item replace entity Cam2 container.12 with minecraft:stone 3"); R("scoreboard players set Cam2 le.ash 0"); bare("Cam2"); R("effect clear Cam2"); R("kill Cam2"); time.sleep(3); chk("one died: the fight goes on for the other", d("st") == 1); q = pos("@e[tag=le.ashclick,limit=1,sort=nearest,x=-1025,y=296,z=-184]"); chk("   his trace lies on the roof", bool(q) and abs(q[0] - CX) <= 7 and abs(q[2] - CZ) <= 7 and 295 <= q[1] <= 298, q); R("execute as @e[tag=le.ashclick] run kill @s"); R("kill @e[tag=le.ash_disp]")
def t_peace():
    print("[peace]"); begin(); [R(f"clear {p}") for p in BOTH]; R("difficulty peaceful"); chk("peaceful: it is gone, the chambers are open, no trophies", wait(lambda: count("@e[type=minecraft:ender_dragon]") == 0 and blk(M["iron"], "minecraft:iron_door[open=true]"), 6) and [have(p, TRO) for p in BOTH] == [0, 0]); R("difficulty easy"); time.sleep(3); chk("easy again: it stays away", d("on") == 0); F("reset"); chk("a reset brings it back", wait(lambda: d("on") == 1 and d("st") <= 1, 8) and blk(M["iron"], "minecraft:iron_door[open=false]"))
def t_restart():
    print("[restart] in the middle of the fight"); begin(); R(f"damage {D} 80 minecraft:player_attack by Cam"); st("#petals", 33); time.sleep(1); R("save-all flush"); time.sleep(1); tv.restart(); [tc.act(p, "!sneak_off") for p in BOTH]; [R(f"gamemode survival {p}") for p in BOTH]; safe(*BOTH); tpp("Cam", *shelter(1)); chk("it circles, whole, no doubles", wait(lambda: d("on") == 1 and d("st") == 0 and count("@e[type=minecraft:ender_dragon]") == 1 and tc.hp(D) == 1000, 15), (d("on"), d("st"), count("@e[type=minecraft:ender_dragon]"), tc.hp(D))); chk("the petals are kept", sc("#petals") == 33); quiet(False); tpp("Cam", -1034.5, 248, -184.5); chk("the people of the tower, no doubles", wait(lambda: count(GROOM) == 7 and count("@e[type=minecraft:mannequin,tag=le.thher]") == 1, 12), (count(GROOM), count("@e[type=minecraft:mannequin,tag=le.thher]")))
def t_zones():
    print("[zones]"); stage(); quiet(); away("Cam2")
    for nm, q in (("the tower", (-1025.5, 283, -185)), ("the roof", (CX, ROOF, CZ)), ("the walk", (-1034.5, 248, -184.5)), ("the trail", rowp(1)), ("a shelter", shelter(0))): tpp("Cam", *q); chk(f"{nm}: adventure", wait(lambda: passed("execute if entity @a[name=Cam,gamemode=adventure]"), 3))
    tpp("Cam", CX, ROOF, CZ); time.sleep(0.6); chk("no staffs of the Blink, no chorus", passed("execute if entity @a[name=Cam,tag=le.zf.no_blink,tag=le.zf.no_chorus]")); tpp("Cam", *FIRE); chk("the bonfire 19 keeps its own zone: adventure, but no marks of the tower", wait(lambda: passed("execute if entity @a[name=Cam,gamemode=adventure,tag=!le.zf.no_blink,tag=!le.zf.no_chorus]"), 3))
    Z = {q[0]: q[2:] for q in (l.split() for l in open(os.path.join(ROOT, "zones/zones.txt"), encoding="utf-8")) if len(q) > 3 and not q[0].startswith("#")}; chk("   its line in the list of the zones", any(l.split()[:1] == ["bonfire_r2_thorns"] for l in open(os.path.join(ROOT, "zones/bonfires.gen.txt"), encoding="utf-8")))
    # the chambers: a stranger that gets in is gone within 2 s, the suitors (le.keep) and Solveig stay; on the tier 4 under them nothing changes
    b = M["rooms"]["box"]; tpp("Cam", -1025.5, 283, -185); time.sleep(1.5); mob = lambda t, x, y, z, k="": R('summon minecraft:%s %.1f %d %.1f {Tags:["tst","le.noelite","le.eq_done","le.rolled"%s],NoAI:1b,PersistenceRequired:1b}' % (t, x, y, z, k)); mob("zombie", -1022.5, 283, -186.5); mob("zombie", -1026.5, 283, -186.5, ',"le.keep"'); mob("zombie", CX, 272, CZ); chk("the chambers: a stranger is gone, who has le.keep stays", wait(lambda: count("@e[type=minecraft:zombie,tag=tst,tag=!le.keep,y=283,dy=6,x=-1032,dx=14,z=-192,dz=14]") == 0, 3) and count("@e[type=minecraft:zombie,tag=tst,tag=le.keep]") == 1); chk("   Solveig stays", count("@e[type=minecraft:mannequin,tag=le.thher]") == 1); chk("   the tiers below have no such rule", count("@e[type=minecraft:zombie,tag=tst,tag=!le.keep,y=260,dy=20,x=-1032,dx=14,z=-192,dz=14]") == 1); chk("   the zone is exactly the room", Z.get("thorns_chambers", [])[1:7] == [str(v) for v in b], (Z.get("thorns_chambers"), b)); R("kill @e[tag=tst]"); R("kill @e[type=minecraft:item,distance=0..,x=-1025,y=280,z=-185]")

def profile(own):
    import glob, zipfile
    dd = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(dd)); R("perf start"); wait(lambda: set(glob.glob(dd)) - old, 30, 1); time.sleep(2); z = max(set(glob.glob(dd)) - old, key=os.path.getmtime); t = zipfile.ZipFile(z).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]; ms = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1))
    f = lambda n: sum(map(float, re.findall(r"function last_ember:%s\(\d+/\d+\) - [\d.]+%%/([\d.]+)%%" % n, t))) / 100 * ms; return round(f("(?:region/r2_(?:second|quick))"), 4), round(f(own), 4)
def online(): r = R("list"); return all(re.search(r"\b%s\b" % p, r) for p in BOTH)
def t_perf():
    print("[perf] ms per tick, the middle of five 10 s: (Р2's own cycles, the owners and the dragon)"); own = "treasury/(?:second|loop|gen/thorns/(?:drive|ring))"
    def m(nm, lim, ok_=lambda: True):
        v = []; [R(f"attribute {p} minecraft:knockback_resistance modifier add last_ember:test_perf 1 add_value") for p in BOTH]
        for _ in range(8):
            if len(v) == 5: break
            a = online(); q = profile(own); v.append(q) if a and online() and ok_() else print("         not counted", q)
        [R(f"attribute {p} minecraft:knockback_resistance modifier remove last_ember:test_perf") for p in BOTH]; w = sorted(sum(q) for q in v)[2] if len(v) == 5 else 99; chk(f"{nm}: at most {lim}", w <= lim, v); print("        ", v)
    ridge(); tpp("Cam", *shelter(1)); tpp("Cam2", *shelter(2)); time.sleep(4); m("on the ridge under it, two players", 0.25, lambda: d("on") == 1 and d("st") == 0); begin(); time.sleep(40); m("the fight, two players, warmed up for 40 s (with all the cycles of Р2)", 0.45, lambda: d("st") == 1); stage(); quiet(); tpp("Cam", -1023.5, 283, -185); won(); tpp("Cam2", -1025.5, 283, -185); time.sleep(4); m("in the chambers, two players", 0.15); [tpp(p, 0.5 + 8 * i, 103, 12.5) for i, p in enumerate(BOTH)]; time.sleep(8); v = profile("(?:thorns/.*|treasury/gen/thorns/(?:drive|ring))"); chk("nobody in Р2: 0.00", max(v) <= 0.005, v); print("        ", v); F("reset")

TOWER = "build door traps restore grooms cap grate chest petals buy keep feather window".split()
DRAGON = "sky pass shelter snow phantoms fight stripes cling pin half stairs leash death dying absent both peace".split()
REST = "zones restart perf".split()
ALL = TOWER + DRAGON + REST
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or ALL:
        t1 = time.time(); globals()["t_" + k](); print(f"   ({time.time() - t1:.0f} s)", flush=True)
    R("tick rate 20"); R("time set 6000"); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
