#!/usr/bin/env python3
"""T-054 checks of the frame of Р3 on the built world (server + dev clients Cam, Cam2):
  region   the flag #r3 (on in Р3, off out of it and for a spectator, #r3_hold), the elites' region and the urn's region of points of Р3
  names    an elite of every kind of the region has its name of Р3 and the loot table of r3; the trophy of r3 falls
  bonfires 24..28, 30..32: built, the main 24 burns from the start, the others lit by the Ember's carrier with a real click, respawn at them
  death    a trail where the player died, the second death -> the first trail to the urn r3; under the ice -> straight to the urn; the click on the urn
  shortcut the door r3: shut until a player comes from the north, then the transfer both ways
  border   out of Р3 across every axis: walking, the ender pearl, over the top of the world; the crest of the Wall over the future Gates
  chorus   chorus fruit next to the axes
  closed   the place of the future Gates and the Watch gorge: no way in or out
  sleep    an ordinary bed does not work in the Silence, the straw bed does; on the Path and the glacier neither does
  burn     at noon the undead do not burn in Р3 (the hat after the roll of the elites, an elite keeps its helmet), out of it they do
  snowfall in the rain of the world it snows at bonfire 24 and at the door; snow does not cover the half steps of the trails with more than a layer
Usage: python3 tools/build/r3_test.py [sections]"""
import importlib.util, json, os, re, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools/build")); from scanio import Scan
sp = importlib.util.spec_from_file_location("tg", os.path.join(ROOT, "tools/test_gates.py")); tg = importlib.util.module_from_spec(sp); sp.loader.exec_module(tg)
tc, R, chk, pos, dist, wait, safe, block, G, walk = tg.tc, tg.R, tg.chk, tg.pos, tg.dist, tg.wait, tg.safe, tg.block, tg.G, tg.walk
M = json.load(open(os.path.join(ROOT, "server/build/r3/r3.json"))); S = Scan(os.path.join(ROOT, "server/build/r3/after.bin"))
B = {b[0]: b[1:] for b in M["bonfires"]}
def st(n, k): m = re.search(r": (-?\d+)", R(f"data get storage last_ember:bonfires by.b{n}.{k}")); return int(m.group(1)) if m else None
def trails(): return re.findall(r"t(\d+): \{", R("data get storage last_ember:ash t"))
def rec(i, k): m = re.search(r"contents: (-?\d+)", R(f"data get storage last_ember:ash t.t{i}.{k}")); return int(m.group(1)) if m else None
def urn(r="r3"): return R(f"data get storage last_ember:ash urns.{r}.trails").count("owner:")
def kit(): R("clear Cam"); R("item replace entity Cam inventory.0 with minecraft:dirt 5"); R("item replace entity Cam inventory.1 with minecraft:bread 3")
def die(): R("effect clear Cam"); time.sleep(0.2); R("kill Cam"); time.sleep(3.8); safe("Cam")
def top(x, z): i = S.ix(int(x // 1), int(z // 1)); return max(int(S.ground[i]), int(S.water[i]))      # the ice counts
def go(x, z, up=1.2, yaw=0, y=None):
    y = y if y is not None else top(x, z) + up; R(f"tp Cam {x} {y} {z} {yaw} 0"); wait(lambda: "passed" in R(f"execute if loaded {int(x)} 64 {int(z)}"), 20, 0.3); time.sleep(0.8); return y
def reg(): time.sleep(2.4); return tc.score("#r3", "le.reg")

def t_region():
    print("[region: the flag, the elites, the urn]"); safe("Cam"); safe("Cam2"); R("tp Cam2 0.5 103 10.5"); R("scoreboard players set #r3_hold le.reg 0")
    for nm, x, z, want in (("bonfire 24", -560.5, -909.5, 1), ("the west edge", -1490.5, -1200.5, 1), ("the east edge", 1490.5, -1100.5, 1), ("the north edge", 100.5, -1490.5, 1), ("south of the Wall", -560.5, -840.5, 0), ("the Refuge", 0.5, 20.5, 0), ("the valley of Р2", -915.5, -40.5, 0)):
        y = 220 if want else 260; R(f"tp Cam {x} {y} {z}"); r = reg(); chk(f"{nm}: #r3 = {r}", r == want)
    R("tp Cam -560.5 100 -920.5"); R("gamemode spectator Cam"); r = reg(); R("scoreboard players set #r3_hold le.reg 1"); h = reg(); R("scoreboard players set #r3_hold le.reg 0"); o = reg(); chk(f"a spectator does not count ({r}), #r3_hold keeps it ({h}, then {o})", (r, h, o) == (0, 1, 0)); safe("Cam")
    for nm, x, y, z, want in (("bonfire 24", -560, 80, -905, 3), ("Rime", -250, 120, -1080, 3), ("the Path", 285, 90, -1105, 3), ("the glacier", -60, 150, -1420, 3), ("the plateau", 620, 151, -1300, 3), ("the sea", -1450, 63, -1400, 3), ("behind the east ridge", 1000, 120, -960, 3)):
        R(f"tp Cam {x} {y + 60} {z}"); wait(lambda: "passed" in R(f"execute if loaded {x} 64 {z}"), 20, 0.3); time.sleep(0.3)
        R(f"summon minecraft:marker {x} {y} {z} {{Tags:[\"r3t\"]}}"); R("execute as @e[type=marker,tag=r3t] at @s run function last_ember:elite/gen/region"); r = tc.score("#rg", "le.el"); R("kill @e[tag=r3t]"); chk(f"{nm} ({x} {y} {z}): region of the elites {r}", r == want)

def t_names():
    print("[names]"); x, y, z = B[25][1:4]; go(x + 6.5, z + 0.5); R("gamemode creative Cam"); R("difficulty easy"); time.sleep(1.2)
    for mob, name in (("zombie", "Вмёрзший разведчик"), ("stray", "Безмолвный лучник"), ("skeleton", "Стрелок Дозора"), ("enderman", "Тень на снегу"), ("phantom", "Ледяной падальщик"), ("spider", "Белая паучиха")):
        R(f"summon minecraft:{mob} {x} {y + 3} {z - 6} {{Tags:[\"r3e\",\"le.rolled\"],NoAI:1b}}"); R("execute as @e[tag=r3e] at @s run function last_ember:elite/make"); time.sleep(0.5); d = R("data get entity @e[tag=r3e,limit=1] CustomName") + R("data get entity @e[tag=r3e,limit=1] DeathLootTable")
        chk(f"{mob}: {name}, loot of r3", name in d and f"elite/r3/{mob}" in d, d); R("tp @e[tag=r3e] ~ -200 ~"); R("kill @e[tag=r3e]")
    R("kill @e[type=item,distance=0..]"); R(f"summon minecraft:zombie {x} {y + 1} {z - 6} {{Tags:[\"r3e\",\"le.rolled\"],NoAI:1b}}"); R("execute as @e[tag=r3e] at @s run function last_ember:elite/make"); time.sleep(0.4); R("damage @e[tag=r3e,limit=1] 1000 minecraft:player_attack by Cam"); time.sleep(1)
    it = R(f"execute as @e[type=item,x={x},y={y},z={z},distance=..16] run data get entity @s Item"); it += R("data get entity Cam Inventory"); chk("a killed elite leaves the trophy of r3", 'le_trophy: "r3"' in it, it[-400:]); R("kill @e[type=item]"); R("clear Cam"); R("difficulty peaceful"); safe("Cam")

def t_bonfires():
    print("[bonfires]"); R("data modify storage last_ember:ash t set value {}")
    n = B[24]; go(n[1] + 0.5, n[3] - 5.5); wait(lambda: st(24, "built") == 1, 15); time.sleep(1.2); chk("the main bonfire 24 burns from the start (nobody lit it)", st(24, "state") == 1 and block(*n[1:4], "minecraft:campfire[lit=true]"), st(24, "state"))
    safe("Cam"); R("clear Cam"); R("execute as Cam run function last_ember:ember/give_to_me"); time.sleep(0.5)
    for n, (bid, x, y, z, k) in sorted(B.items()):
        R(f"tp Cam {x + 0.5} {y} {z - 2.5}"); wait(lambda: st(n, "built") == 1, 15); time.sleep(1.2); was = block(x, y, z, "minecraft:campfire[lit=true]")
        R(f"tp Cam {x + 0.5} {y} {z - 1.5}"); R(f"execute as Cam at @s anchored eyes facing {x + 0.5} {y + 0.4} {z + 0.5} run tp @s ~ ~ ~ ~ ~"); time.sleep(0.5)
        tc.act("Cam", "!use"); time.sleep(1.2); lit = block(x, y, z, "minecraft:campfire[lit=true]"); die(); p = pos("Cam"); near = abs(p[0] - (x + 0.5)) < 3 and abs(p[2] - (z + 0.5)) < 7 and abs(p[1] - y) < 2.5
        chk(f"{n} {bid} ({x} {y} {z}) {k}: built {st(n, 'built')}, before the click lit {was}, after {lit} (state {st(n, 'state')}), respawn at ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", st(n, "built") == 1 and lit and st(n, "state") == 1 and near and was == (k == "main"))
    R("clear Cam")

def t_death():
    print("[death: the trail, the urn r3]"); safe("Cam"); safe("Cam2"); R("data modify storage last_ember:ash t set value {}"); R("scoreboard players set Cam le.ash 0"); R("data modify storage last_ember:ash urns.r3.trails set value []")
    ux, uy, uz = M["urn"]; go(ux + 0.5, uz - 4.5, 2); time.sleep(3); chk(f"the urn r3 stands at {ux} {uy} {uz}, its bowl to the north", any(block(ux + dx, uy + dy, uz + dz, "minecraft:calcite") for dx in range(-3, 4) for dz in range(-3, 4) for dy in range(0, 4)) and block(ux, uy + 1, uz - 3, "minecraft:cauldron"))
    x, y, z = B[24][1:4]; kit(); go(x - 7.5, z - 4.5); die(); t = trails(); chk("death at the bonfire 24: a trail at the spot", len(t) == 1 and abs(rec(t[0], "x") - x + 8) <= 2 and abs(rec(t[0], "z") - z + 5) <= 2, t)
    u0 = urn(); kit(); go(214.5, -958.5); die(); t2 = trails(); chk(f"the second death: the first trail is in the urn r3 ({u0} -> {urn()}), r0 {urn('r0')}", urn() == u0 + 1 and len(t2) == 1 and t2 != t, t2)
    hx, hy, hz = M["polynyas"]["P2"]; u0 = urn(); kit(); go(hx + 0.5, hz + 0.5, y=58.2); time.sleep(0.5); p = pos("Cam"); die(); chk(f"death under the ice ({p[0]:.0f} {p[1]:.0f} {p[2]:.0f}): straight to the urn r3 with the trail before it ({u0} -> {urn()}), no trail", urn() == u0 + 2 and not trails(), trails())
    n = urn(); R("clear Cam"); R(f"tp Cam {ux + 0.5} {uy + 0.1} {uz - 4.4}"); time.sleep(0.8); e = re.findall(r"(-?\d+\.?\d*)d", R(f"data get entity @e[type=interaction,x={ux},y={uy},z={uz},distance=..5,limit=1,sort=nearest] Pos"))
    if e: ex, ey, ez = map(float, e); R(f"tp Cam {ex} {uy + 1} {ez - 2.2}"); R(f"execute as Cam at @s anchored eyes facing {ex} {ey + 0.5} {ez} run tp @s ~ ~ ~ ~ ~"); time.sleep(0.6)
    tc.act("Cam", "!use"); time.sleep(1.5); inv = R("data get entity Cam Inventory"); chk(f"a click on the urn gives the {n} trails back ({urn()} left)", n > 0 and urn() == 0 and "dirt" in inv, (e, inv[:200]))
    R("clear Cam"); R("data modify storage last_ember:ash t set value {}"); R("kill @e[tag=le.ash]"); R("scoreboard players set Cam le.ash 0")

HUB_EXIT, HUB_TRIG = (0.5, 103, -36.5), (0.5, 103, -39.5)
def t_shortcut():
    print("[shortcut r3]"); R('function last_ember:gate/sc_close {r:"r3"}'); dx, dy, dz = M["door"]; safe("Cam"); R("gamemode spectator Cam2"); R("tp Cam2 0 150 0")
    go(dx + 0.5, dz - 40.5); time.sleep(3); chk("40 blocks from the door it stays shut", G("#sc_r3") == 0)
    R("tp Cam 0.5 103 -30.5 180 0"); time.sleep(3); walk("Cam", 2.5); p = pos("Cam"); time.sleep(2); p2 = pos("Cam") or [0, 0, -900]; chk("the gate of the Refuge is shut: walking into it does nothing", p[2] > -60 and p2[2] > -60, p)
    go(dx + 0.5, dz - 20.5); wait(lambda: G("#sc_r3") == 1, 5); chk("a player within 24 from the north opens it", G("#sc_r3") == 1); time.sleep(2); chk("the door stands open", any(block(dx + a, dy + b, dz, "#minecraft:doors[open=true]") for a in (-1, 0, 1) for b in (0, 1)))
    R("scoreboard players reset Cam le.sccd"); R(f"tp Cam {dx + 0.5} {top(dx, dz - 5) + 1} {dz - 4.5} 0 0"); time.sleep(0.8); tc.act("Cam", "!fwd_on"); hub = wait(lambda: abs((pos("Cam") or [0, 0, -900])[2]) < 100, 9, 0.2); tc.act("Cam", "!fwd_off"); time.sleep(1.5); p = pos("Cam")
    chk(f"walking through the door: Cam is in the Refuge at the gate of r3 ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", hub and dist(p, HUB_EXIT) < 6, p); time.sleep(4)
    R("scoreboard players reset Cam le.sccd"); R("tp Cam %s %s %s" % HUB_TRIG); back = wait(lambda: (pos("Cam") or [0, 0, 0])[2] < -800, 6, 0.2); time.sleep(1.2); p = pos("Cam")
    chk(f"back from the Refuge to the door ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", back and abs(p[0] - dx - 0.5) < 3 and abs(p[2] - dz) < 9 and abs(p[1] - dy) < 3, p); R('function last_ember:gate/sc_close {r:"r3"}')

def cross(name, x, z, yaw, axis, a0, side, y=None, secs=4, jump=True):
    go(x, z, 1.2, yaw, y); walk("Cam", secs, jump); p = pos("Cam"); v = p[0] if axis == "x" else p[2]; chk(f"{name}: stays in Р3 ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", (v - a0) * side > 0, p); return p
NW, ED = -870, 1500
def t_border():
    print("[border: no way out of Р3]"); safe("Cam"); R("function last_ember:gate/close {id:\"wall_gates\"}");     # T-056: open after chapter II
    R("gamemode spectator Cam2"); R("tp Cam2 -560 260 -900"); R("gamerule fall_damage false")
    for nm, x in (("the Wall at the future Gates, its foot", -560.5), ("the Wall at x 0", 0.5)): cross(nm, x, -892.5, 0, "z", NW + 0.5, -1)
    for nm, x in (("the crest of the Wall over the future Gates", -559.5), ("the crest of the Wall at x 300", 300.5), ("the east ridge", 1000.5), ("the ridge in the west", -1200.5)): cross(nm, x, NW - 3.5, 0, "z", NW + 0.5, -1)
    cross("the west edge, over the ice", -ED + 5.5, -1300.5, 90, "x", -ED + 0.5, 1); cross("the east edge", ED - 5.5, -1200.5, -90, "x", ED + 0.5, -1); cross("the north edge", 300.5, -ED + 5.5, 180, "z", -ED + 0.5, 1); cross("the north edge at the glacier", -60.5, -1476.5, 180, "z", -ED + 0.5, 1, secs=8)
    print("  the ender pearl and the top of the world")
    for nm, x, z, yaw, ax, a0, side in (("the crest over the Gates", -559.5, NW - 3.5, 0, "z", NW + .5, -1), ("the west edge", -ED + 4.5, -1300.5, 90, "x", -ED + .5, 1), ("the north edge", 300.5, -ED + 4.5, 180, "z", -ED + .5, 1), ("the east edge", ED - 3.5, -1200.5, -90, "x", ED + .5, -1)):
        R("clear Cam"); R("item replace entity Cam weapon.mainhand with minecraft:ender_pearl 4"); y = go(x, z, 1.2, yaw); R(f"tp Cam {x} {y} {z} {yaw} -35"); time.sleep(0.6); tc.act("Cam", "!use"); time.sleep(4); p = pos("Cam"); v = p[0] if ax == "x" else p[2]
        chk(f"{nm}: a pearl thrown at the barrier ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", (v - a0) * side > 0, p)
        q = (a0 + 3 * side, z) if ax == "x" else (x, a0 + 3 * side); o = (a0 - 3 * side, z) if ax == "x" else (x, a0 - 3 * side)
        R(f"tp Cam {q[0]} 330 {q[1]} {yaw} 0"); time.sleep(0.6); R(f"tp Cam {o[0]} 330 {o[1]} {yaw} 0"); time.sleep(0.9); p = pos("Cam"); v = p[0] if ax == "x" else p[2]; chk(f"{nm}: over the top of the world (y 330): sent back ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", (v - a0) * side > 0, p)
    R("clear Cam"); R("gamerule fall_damage true"); go(B[24][1] + 0.5, B[24][3] - 4.5)

def t_chorus():
    print("[chorus]"); safe("Cam"); R("gamemode spectator Cam2"); R("tp Cam2 -560 260 -900"); R("gamerule fall_damage false")
    def at(name, axis, a0, x, z, sign): go(x, z); tg.chorus_at(name, axis, a0, x, z, n=8, sign=sign)
    at("the crest over the future Gates, Р3 side", "z", NW, -559.5, NW - 1.5, 1); at("the crest of the east ridge, Р3 side", "z", NW, 1000.5, NW - 1.5, 1); at("the west edge", "x", -ED, -ED + 2.5, -1300.5, -1); at("the north edge", "z", -ED, 300.5, -ED + 2.5, -1); at("the east edge", "x", ED, ED - 1.5, -1200.5, 1)
    R("clear Cam"); R("gamerule fall_damage true"); safe("Cam")

def t_closed():
    print("[closed: the Watch gorge and the place of the Gates]"); safe("Cam"); R('function last_ember:gate/close {id:"watch_gates"}'); R("gamerule fall_damage false")
    for nm, x, z, yaw, side in (("from the south, at the future Gates", -560.5, -846.5, 180, 1), ("from the south, west of them", -700.5, -846.5, 180, 1)):
        go(x, z, 1.2, yaw); walk("Cam", 5, True); p = pos("Cam"); chk(f"{nm}: Cam does not get into Р3 ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", p[2] > NW + 0.5, p)
    x1, x2 = -563, -557; bad = [(x, y) for x in range(x1, x2 + 1) for y in range(70, 230, 3) if not (block(x, y, NW, "minecraft:barrier") or not block(x, y, NW, "#minecraft:air"))]; go(-560.5, -880.5, y=230); bad = [(x, y) for x in range(x1, x2 + 1) for y in list(range(70, 214, 9)) + list(range(214, 230)) if block(x, y, NW, "#minecraft:air")]
    chk(f"the place of the Gates (x {x1}..{x2}) is rock up to the crest and barrier above it", not bad, bad[:5]); R("gamerule fall_damage true"); safe("Cam")

FREE = 123, -1036      # flat snow, 30 blocks and more from every trail, bonfire and place of Р3 (T-057): the tests leave a floor of stone here
def t_sleep():
    print("[sleep]"); safe("Cam"); R("gamemode spectator Cam2"); R("time set midnight"); R("gamerule advance_time true"); R("difficulty peaceful"); gx, gz = [q for q in M["trails"] if q["id"] == "28_ribs"][0]["cells"][200]
    for nm, x, z, bed, want in (("the Silence, an ordinary bed", *FREE, "white_bed", False), ("the Silence, the straw bed", *FREE, "straw_bed", True), ("the Path, the straw bed", gx, gz, "straw_bed", False), ("the glacier, the straw bed", -60, -1420, "straw_bed", False)):
        y = top(x, z) + 1; go(x + 0.5, z + 2.5); R(f"tp Cam2 {x} {y + 30} {z}"); R(f"fill {x - 2} {y} {z - 2} {x + 2} {y + 3} {z + 3} air"); R(f"fill {x - 2} {y - 1} {z - 2} {x + 2} {y - 1} {z + 3} stone")
        R(f"setblock {x} {y} {z} {bed}[facing=north,part=foot]"); R(f"setblock {x} {y} {z - 1} {bed}[facing=north,part=head]"); R(f"tp Cam {x + 0.5} {y} {z + 1.9}"); R(f"execute as Cam at @s anchored eyes facing {x + 0.5} {y + 0.3} {z + 0.5} run tp @s ~ ~ ~ ~ ~"); time.sleep(1); tc.act("Cam", "!use"); time.sleep(1.2)
        s = R("data get entity Cam sleeping_pos"); ok = "[I;" in s; ex = block(x, y, z, f"minecraft:{bed}"); chk(f"{nm}: {'sleeps' if ok else 'refused'}, the bed is {'there' if ex else 'gone'}", ok == want, s[:120]); R("tp Cam ~ ~3 ~"); R(f"fill {x} {y} {z - 1} {x} {y} {z} air"); time.sleep(0.5); R("time set midnight")
    R("gamerule advance_time false"); R("time set noon"); safe("Cam")

def t_burn():      # Cam in survival: the zones keep no cell of a creative player, so the flag of the region would stay as it was before
    print("[burn: the undead at noon under the clear sky]"); safe("Cam"); R("gamemode spectator Cam2"); R("difficulty easy"); R("time set noon"); R("weather clear"); time.sleep(1); R("gamerule spawn_mobs false"); (x, z), y = FREE, top(*FREE) + 1; go(x + 0.5, z - 12.5); time.sleep(1.5)
    R(f"fill {x - 7} {y} {z - 3} {x + 7} {y + 4} {z + 3} air"); R(f"fill {x - 7} {y - 1} {z - 3} {x + 7} {y - 1} {z + 3} stone"); R("kill @e[tag=r3b]"); kinds = ("zombie", "zombie_villager", "skeleton", "stray", "bogged", "drowned", "phantom"); hot = {k: 0 for k in kinds}
    for i, k in enumerate(kinds): R(f"summon minecraft:{k} {x - 6 + 2 * i} {y} {z} {{Tags:[\"r3b\",\"r3b_{k}\",\"le.noelite\"],NoAI:1b,PersistenceRequired:1b}}")
    def fire(k): m = re.search(r": (-?\d+)s", R(f"data get entity @e[tag=r3b_{k},limit=1] Fire")); return int(m.group(1)) if m else None
    time.sleep(1.5)
    for _ in range(12):
        for k in kinds: f = fire(k); hot[k] += f is None or f > 0
        time.sleep(1)
    hat = {k: 'le_hat: 1b' in R(f"data get entity @e[tag=r3b_{k},limit=1] equipment.head") for k in kinds}; chk(f"12 s at noon in Р3: nobody burns {hot}, all wear the hat {hat}", not any(hot.values()) and all(hat.values()))
    hp = {k: R(f"data get entity @e[tag=r3b_{k},limit=1] Health").split(":")[-1].strip() for k in kinds}; print("    health after it:", hp)
    R("kill @e[tag=r3b]"); R("kill @e[type=item]"); R(f"summon minecraft:zombie {x} {y} {z} {{Tags:[\"r3b\",\"r3b_zombie\",\"le.rolled\"],NoAI:1b,PersistenceRequired:1b}}"); R("execute as @e[tag=r3b] at @s run function last_ember:elite/make"); time.sleep(2); h = R("data get entity @e[tag=r3b,limit=1] equipment.head"); chk("an elite keeps its own helmet", "leather_helmet" in h and "le_hat" not in h, h); R("kill @e[tag=r3b]")
    # through the usual scan: the roll first (100 % elites), then the hat
    R("scoreboard players set #elitechance le.el 100000"); R(f"summon minecraft:zombie {x} {y} {z} {{Tags:[\"r3b\"],NoAI:1b,PersistenceRequired:1b}}"); time.sleep(2.5); h = R("data get entity @e[tag=r3b,limit=1] equipment.head"); tags = R("data get entity @e[tag=r3b,limit=1] Tags"); R("scoreboard players set #elitechance le.el 100"); chk("a new zombie that becomes an elite gets the helmet of the elites, not the hat", "leather_helmet" in h and "le.elite" in tags, (h, tags)) if "le.elite" in tags else print("    (the roll gave no elite: capped at 20 %, skipped)", tags[-80:]); R("kill @e[tag=r3b]")
    # out of the region: put over the axis
    # the crest far west of the Gates: open sky before the places of T-056 are built and after
    gx, gz = -680, -858; go(gx + .5, NW - 6.5); ny = top(gx, NW - 3) + 1; R(f"summon minecraft:zombie {gx}.5 {ny} {NW - 3}.5 {{Tags:[\"r3b\",\"r3b_zombie\",\"le.noelite\"],NoAI:1b,PersistenceRequired:1b}}"); time.sleep(2); a = 'le_hat: 1b' in R("data get entity @e[tag=r3b,limit=1] equipment.head"); f0 = fire("zombie")
    R(f"tp @e[tag=r3b] {gx}.5 {top(gx, gz) + 1.2} {gz}.5"); wait(lambda: 'le_hat' not in R("data get entity @e[tag=r3b,limit=1] equipment.head"), 6); b = 'le_hat: 1b' in R("data get entity @e[tag=r3b,limit=1] equipment.head"); burn = wait(lambda: (fire("zombie") or 0) > 0, 15, 0.5); a = a and f0 == 0
    chk(f"put south of the axis: the hat {a} -> {b}, it burns: {bool(burn)}", a and not b and burn); R("kill @e[tag=r3b]")
    # the same with nobody left in Р3: the last player goes over the axis first, the mob after him
    hatted = lambda: 'le_hat: 1b' in R("data get entity @e[tag=r3b,limit=1] equipment.head"); flag = lambda: "has 1 " in R("scoreboard players get #r3 le.reg")
    go(gx + .5, NW - 6.5); R(f"summon minecraft:zombie {gx}.5 {ny} {NW - 3}.5 {{Tags:[\"r3b\",\"r3b_zombie\",\"le.noelite\"],NoAI:1b,PersistenceRequired:1b}}"); a = bool(wait(hatted, 6)); on = flag()
    R(f"tp Cam {gx + 4}.5 {top(gx + 4, gz + 6) + 1.2} {gz + 6}.5"); off = bool(wait(lambda: not flag(), 6)); R(f"tp @e[tag=r3b] {gx}.5 {top(gx, gz) + 1.2} {gz}.5"); wait(lambda: not hatted(), 6); b = hatted(); burn = wait(lambda: (fire("zombie") or 0) > 0, 15, 0.5)
    chk(f"the last player has left Р3 (flag {int(on)} -> {int(not off)}), the mob after him: the hat {a} -> {b}, it burns: {bool(burn)}", a and on and off and not b and burn); R("kill @e[tag=r3b]"); R("gamerule spawn_mobs true"); R("difficulty peaceful"); safe("Cam")

def t_snowfall():
    print("[snowfall]"); safe("Cam"); R("weather rain"); time.sleep(6)
    for nm, x, y, z in (("bonfire 24", *B[24][1:4]), ("the door", M["door"][0], M["door"][1], M["door"][2] - 4)):
        go(x + 4.5, z - 4.5); r = R(f"execute if biome {x} {y + 1} {z} last_ember:white_silence"); chk(f"{nm}: the biome is white_silence (snow falls, temperature 0)", "passed" in r, r)
    c = [q for q in M["trails"] if q["id"] == "27_28"][0]["cells"]; x, z = c[60]; go(x + 0.5, z + 0.5); R("gamerule random_tick_speed 300"); time.sleep(20); R("gamerule random_tick_speed 3"); y0 = top(x, z); n = {k: sum(block(x + a, y0 + b, z + d, f"minecraft:snow[layers={k}]") for a in range(-3, 4) for d in range(-3, 4) for b in (0, 1, 2)) for k in (1, 2, 3, 5)}
    print("    layers round the trail after a fast snowfall:", n); chk("the snowfall leaves the half steps as they are and adds no second layer (max_snow_accumulation_height 1)", n[2] + n[3] == 0, n)
    wx, wy, wz = M["polynyas"]["P2"]; wx += 14;      # T-057: beside the polynya: its thin ice breaks under the player
    chk("the river stays frozen", block(wx, wy, wz, "minecraft:ice") or block(wx, wy, wz, "minecraft:packed_ice")) if go(wx + .5, wz + .5) else None; R("weather clear")

if __name__ == "__main__":
    R("gamerule send_command_feedback false"); R("gamerule advance_time false"); R("time set noon"); R("weather clear"); R("difficulty peaceful")
    try:
        for w in sys.argv[1:] or ["region", "names", "bonfires", "death", "shortcut", "border", "chorus", "closed", "sleep", "burn", "snowfall"]: globals()["t_" + w]()
    finally: R("gamerule send_command_feedback true")
    print(f"\n{tg.ok} ok, {tg.bad} failed"); sys.exit(1 if tg.bad else 0)
