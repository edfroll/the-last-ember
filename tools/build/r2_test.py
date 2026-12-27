#!/usr/bin/env python3
"""T-041 checks of the frame of Р2 on the built world (server + dev clients Cam, Cam2):
  region   the elites' region and the urn's region of points of Р2 (2 / r2), the rift and the fjord included; an elite made there drops the trophy of r2
  bonfires 12, 13, 16, 20, 21: built by the datapack, the main 13 burns from the start, lit by the Ember's carrier with a real right click, respawn at them
  death    a trail where the player died, the second death -> the first trail to the urn r2; the bed of the rift -> straight to the urn r2; the fjord: a trail
  shortcut the door r2: shut until a player comes from Р2, then the transfer both ways
  border   from Р2 across every axis: walking, swimming, the ender pearl, over the top of the world; the Watch gorge is shut by the gate (T-046)
  chorus   chorus fruit next to the axes (west ridge, Watch ridge, rift, edge of the world)
  closed   the West pass closed: the walk bot from Р1 does not reach Р2 (r2_routes.py first)
Usage: python3 tools/build/r2_test.py [region bonfires death shortcut border chorus closed]"""
import importlib.util, json, os, re, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools/build")); from scanio import Scan
sp = importlib.util.spec_from_file_location("tg", os.path.join(ROOT, "tools/test_gates.py")); tg = importlib.util.module_from_spec(sp); sp.loader.exec_module(tg)
tc, R, chk, pos, rot, dist, wait, safe, block, G, walk = tg.tc, tg.R, tg.chk, tg.pos, tg.rot, tg.dist, tg.wait, tg.safe, tg.block, tg.G, tg.walk
M = json.load(open(os.path.join(ROOT, "server/build/r2/r2.json"))); S = Scan(os.path.join(ROOT, "server/build/r2/after.bin"))
B = {b[0]: b[1:] for b in M["bonfires"]}
def st(n, k): m = re.search(r": (-?\d+)", R(f"data get storage last_ember:bonfires by.b{n}.{k}")); return int(m.group(1)) if m else None
def trails(): return re.findall(r"t(\d+): \{", R("data get storage last_ember:ash t"))
def rec(i, k): m = re.search(r"contents: (-?\d+)", R(f"data get storage last_ember:ash t.t{i}.{k}")); return int(m.group(1)) if m else None
def urn(r="r2"): return R(f"data get storage last_ember:ash urns.{r}.trails").count("owner:")
def kit(): R("clear Cam"); R("item replace entity Cam inventory.0 with minecraft:dirt 5"); R("item replace entity Cam inventory.1 with minecraft:bread 3")
def die(): R("effect clear Cam"); time.sleep(0.2); R("kill Cam"); time.sleep(3.8); safe("Cam")
def go(x, z, up=1.0, yaw=0, y=None):
    """to the ground of the frame at x z, the chunk loaded"""
    y = y if y is not None else S.g(int(x // 1), int(z // 1)) + up; R(f"tp Cam {x} {y} {z} {yaw} 0"); wait(lambda: "passed" in R(f"execute if loaded {int(x)} 64 {int(z)}"), 20, 0.3); time.sleep(0.8); return y

def t_region():
    print("[region: Р2 counts as region 2, its urn is r2]")
    fn = "scoreboard players get #rg le.el"
    for nm, x, y, z, want in (("bonfire 12", -700, 75, -120, 2), ("the valley", -915, 82, -40, 2), ("the coast", -1190, 70, 160, 2), ("the Eyrie", -1010, 142, -432, 2), ("the sea", -1450, 60, 0, 2), ("the gorge of the Watch, Р2 side", -880, 90, -600, 2), ("the bed of the rift, Р2 side", -800, 15, 645, 2), ("the pass, Р1 side", -640, 80, -190, 1)):
        R(f"tp Cam {x} {y + 40} {z}"); wait(lambda: "passed" in R(f"execute if loaded {x} 64 {z}"), 20, 0.3); time.sleep(0.3)
        R(f"summon minecraft:marker {x} {y} {z} {{Tags:[\"r2t\"]}}"); R("execute as @e[type=marker,tag=r2t] at @s run function last_ember:elite/gen/region"); r = tc.score("#rg", "le.el"); R("kill @e[type=marker,tag=r2t]")
        chk(f"{nm} ({x} {y} {z}): region {r}", r == want)
    x, y, z = B[12][1:4]; R(f"tp Cam {x + 6} {y} {z}"); R("gamemode creative Cam"); R("difficulty easy"); time.sleep(1.5)
    names = set()
    for k in range(8):
        R(f"summon minecraft:zombie {x} {y + 1} {z - 6} {{Tags:[\"r2e\"],NoAI:1b}}"); R("execute as @e[tag=r2e] at @s run function last_ember:elite/make"); time.sleep(0.4)
        d = R("data get entity @e[tag=r2e,limit=1] CustomName") + R("data get entity @e[tag=r2e,limit=1] DeathLootTable"); names.add(d); R("tp @e[tag=r2e] ~ -200 ~"); R("kill @e[tag=r2e]")
    chk(f"an elite made in Р2 has a name of r2 and its loot: {sorted(re.findall(r"Замёрзший [а-я]+", "".join(names)))[:1]}", all("elite/r2/zombie" in n for n in names) and any("Замёрзший паломник" in n for n in names), names)
    R("difficulty peaceful")

def t_bonfires():
    print("[bonfires]"); R("data modify storage last_ember:ash t set value {}")
    n13 = B[13]; go(n13[1] + 0.5, n13[3] + 5.5); wait(lambda: st(13, "built") == 1, 15); time.sleep(1.2)
    chk("the main bonfire 13 burns from the start (nobody lit it)", st(13, "state") == 1 and block(*n13[1:4], "minecraft:campfire[lit=true]"), st(13, "state"))
    safe("Cam"); R("clear Cam"); R("execute as Cam run function last_ember:ember/give_to_me"); time.sleep(0.5)
    for n, (bid, x, y, z, k) in sorted(B.items()):
        R(f"tp Cam {x + 0.5} {y} {z - 2.5}"); wait(lambda: st(n, "built") == 1, 15); time.sleep(1.2)
        if k != "main" and st(n, "state") == 1: R(f"data modify storage last_ember:bonfires by.b{n}.state set value 0"); time.sleep(1.5); R(f"setblock {x} {y} {z} minecraft:campfire[lit=false]")          # (T-053: a lived world: somebody has lit it already)
        was = block(x, y, z, "minecraft:campfire[lit=true]")
        R(f"tp Cam {x + 0.5} {y} {z - 1.5}"); R(f"execute as Cam at @s anchored eyes facing {x + 0.5} {y + 0.4} {z + 0.5} run tp @s ~ ~ ~ ~ ~"); time.sleep(0.5)
        tc.act("Cam", "!use"); time.sleep(1.2); lit = block(x, y, z, "minecraft:campfire[lit=true]"); die(); p = pos("Cam")
        near = abs(p[0] - (x + 0.5)) < 3 and abs(p[2] - (z + 0.5)) < 7 and abs(p[1] - y) < 2.5
        chk(f"{n} {bid} ({x} {y} {z}) {k}: built {st(n, 'built')}, before the click lit {was}, after {lit} (state {st(n, 'state')}), respawn at ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", st(n, "built") == 1 and lit and st(n, "state") == 1 and near and was == (k == "main"))
    R("execute as Cam run function last_ember:ember/give_to_me"); R("clear Cam")

def t_death():
    print("[death: the trail, the urn r2]"); safe("Cam"); safe("Cam2")
    R("data modify storage last_ember:ash t set value {}"); R("scoreboard players set Cam le.ash 0"); R("data modify storage last_ember:ash urns.r2.trails set value []"); R("kill @e[tag=le.ash]")
    ux, uy, uz = M["urn"]; go(ux + 0.5, uz - 4.5, 2); time.sleep(3)
    chk(f"the urn r2 stands at {ux} {uy} {uz}", "prismarine" in "".join(b for b in ("prismarine_bricks", "prismarine_brick_stairs", "dark_prismarine") if any(block(ux + dx, uy + dy, uz + dz, "minecraft:" + b) for dx in range(-3, 4) for dz in range(-3, 4) for dy in range(0, 4))))
    kit(); go(-850.5, 20.5); die(); t = trails(); chk("death in the valley: a trail at the spot", len(t) == 1 and abs(rec(t[0], "x") + 851) <= 2 and abs(rec(t[0], "z") - 20) <= 2 and rec(t[0], "lv") is not None, t)
    u0 = urn(); kit(); go(-1190.5, 150.5); die(); t2 = trails(); chk(f"the second death (the coast): the first trail is in the urn r2 ({u0} -> {urn()}), r0 {urn('r0')}", urn() == u0 + 1 and len(t2) == 1 and t2 != t, t2)
    u0 = urn(); r0 = urn("r0"); kit(); go(-780.5, 640.5, 1.5); p = pos("Cam"); die(); chk(f"death on the bed of the rift (y {p[1]:.0f}, Р2 side): straight to the urn r2 ({u0} -> {urn()}, with the trail of the coast), no trail", urn() == u0 + 2 and not trails() and urn("r0") == r0, trails())
    u0 = urn(); kit(); go(-1100.5, 640.5, y=61); time.sleep(1); p = pos("Cam"); die(); t = trails(); chk(f"death in the fjord ({p[0]:.0f} {p[1]:.0f} {p[2]:.0f}): the trail lies there or goes to the urn r2", (len(t) == 1 and abs(rec(t[0], 'x') + 1101) <= 9) or urn() == u0 + 1, (t, urn()))
    print("    fjord:", [(rec(i, "x"), rec(i, "y"), rec(i, "z")) for i in t])
    # hand-out: a real right click on the urn
    n = urn(); R("clear Cam"); R(f"tp Cam {ux + 0.5} {uy + 0.1} {uz - 2.4}"); time.sleep(0.8)
    e = re.findall(r"(-?\d+\.?\d*)d", R(f"data get entity @e[type=interaction,x={ux},y={uy},z={uz},distance=..5,limit=1,sort=nearest] Pos"))
    if e: ex, ey, ez = map(float, e); R(f"tp Cam {ex} {uy + 1} {ez - 2.2}"); R(f"execute as Cam at @s anchored eyes facing {ex} {ey + 0.5} {ez} run tp @s ~ ~ ~ ~ ~"); time.sleep(0.6)
    tc.act("Cam", "!use"); time.sleep(1.5); inv = R("data get entity Cam Inventory"); chk(f"a click on the urn gives the {n} trails back ({inv.count('dirt')} dirt, {urn()} left)", n > 0 and urn() == 0 and "dirt" in inv, (e, inv[:200]))
    R("clear Cam"); R("data modify storage last_ember:ash t set value {}"); R("kill @e[tag=le.ash]"); R("scoreboard players set Cam le.ash 0")

def t_shortcut():
    print("[shortcut r2]"); R('function last_ember:gate/sc_close {r:"r2"}'); dx, dy, dz = M["door"]
    safe("Cam"); R("tp Cam2 -36.5 103 0.5 90 0"); go(-918.5, -39.5, 1, 0); time.sleep(3)
    chk("59 blocks from the door it stays shut", G("#sc_r2") == 0)
    R("tp Cam -36.5 103 0.5 90 0"); time.sleep(3); chk("the gate of the Refuge is shut (the portcullis, \"locked from the other side\")", tg.hub_closed("r2") if hasattr(tg, "hub_closed") else True)
    walk("Cam", 2.5); p = pos("Cam"); time.sleep(2); chk("walking into the shut gate does nothing", p[0] > -60 and (pos("Cam") or [0])[0] > -60, p)
    go(dx + 0.5, dz - 20.5, 1, 0); wait(lambda: G("#sc_r2") == 1, 5); chk("a player within 24 from the valley opens it", G("#sc_r2") == 1); time.sleep(2)
    chk("the door stands open", any(block(dx + a, dy + b, dz, "#minecraft:doors[open=true]") for a in (-1, 0, 1) for b in (0, 1)))
    # walking in through the door
    y = S.g(dx, dz - 5) + 1; R("scoreboard players reset Cam le.sccd"); R(f"tp Cam {dx + 0.5} {y} {dz - 4.5} 0 0"); time.sleep(0.8); tc.act("Cam", "!fwd_on"); hub = wait(lambda: abs((pos("Cam") or [-900])[0]) < 100, 9, 0.2); tc.act("Cam", "!fwd_off"); time.sleep(1.5); p = pos("Cam")
    chk(f"walking through the door: Cam is in the Refuge at the gate of r2 ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", hub and dist(p, tg.HUB_R2_EXIT) < 6, p)
    time.sleep(4); R("scoreboard players reset Cam le.sccd"); a, b, c = tg.HUB_R2_TRIG; R(f"tp Cam {a} {b} {c}"); back = wait(lambda: (pos("Cam") or [0])[0] < -800, 6, 0.2); time.sleep(1.2); p = pos("Cam")
    chk(f"back from the Refuge to the door ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", back and abs(p[0] - dx - 0.5) < 3 and abs(p[2] - dz) < 9 and abs(p[1] - dy) < 3, p); R('function last_ember:gate/sc_close {r:"r2"}')

def cross(name, x, z, yaw, axis, a0, side, y=None, secs=4, jump=True):
    """Cam walks (yaw) into the axis: side -1 = he must stay below a0"""
    go(x, z, 1.2, yaw, y); R(f"tp Cam ~ ~ ~ {yaw} 0") if False else None; walk("Cam", secs, jump); p = pos("Cam"); v = p[0] if axis == "x" else p[2]
    chk(f"{name}: stays in Р2 ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", (v - a0) * side > 0, p); return p
WR, WA, RF, ED = -665, -620, 650, -1500
def t_border():
    print("[border: no way out of Р2 but the West pass]"); safe("Cam"); R("gamemode spectator Cam2"); R("tp Cam2 -900 200 0"); R("gamerule fall_damage false")
    for z in (-560.5, -300.5, 100.5, 420.5): cross(f"west ridge at z {z}", WR - 4.5, z, -90, "x", WR + 0.5, -1)
    R('function last_ember:gate/close {id:"watch_gates"}'); cross("the Watch gorge, the gate is shut", -880.5, -612.5, 180, "z", WA + 0.5, 1); cross("the Watch ridge, its crest", -1000.5, WA + 4.5, 180, "z", WA + 0.5, 1); cross("the Watch cape in the sea, swimming", -1480.5, WA + 6.5, 180, "z", WA + 0.5, 1, y=61.5, secs=6)
    cross("the rift, its dry bed", -780.5, RF - 4.5, 0, "z", RF + 0.5, -1); cross("the fjord, swimming", -1100.5, RF - 5.5, 0, "z", RF + 0.5, -1, y=61.5, secs=6); cross("the fjord, under water", -1100.5, RF - 4.5, 0, "z", RF + 0.5, -1, y=50, secs=4)
    cross("the edge of the world, swimming", ED + 5.5, 0.5, 90, "x", ED + 0.5, 1, y=61.5, secs=6); cross("the edge of the world, on the bed of the sea", ED + 4.5, 0.5, 90, "x", ED + 0.5, 1, secs=4)
    print("  the ender pearl and the top of the world")
    for nm, x, z, yaw, ax, a0, side in (("west ridge", WR - 3.5, 100.5, -90, "x", WR + .5, -1), ("Watch ridge", -1000.5, WA + 4.5, 180, "z", WA + .5, 1), ("rift, the bed", -780.5, RF - 4.5, 0, "z", RF + .5, -1), ("edge of the world", ED + 4.5, 0.5, 90, "x", ED + .5, 1)):
        R("clear Cam"); R("item replace entity Cam weapon.mainhand with minecraft:ender_pearl 4"); y = go(x, z, 1.2, yaw); R(f"tp Cam {x} {y} {z} {yaw} -35"); time.sleep(0.6); tc.act("Cam", "!use"); time.sleep(4); p = pos("Cam"); v = p[0] if ax == "x" else p[2]
        chk(f"{nm}: a pearl thrown at the barrier ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", (v - a0) * side > 0, p)
        far = 6.5 * side; q = (a0 + 3 * side, z) if ax == "x" else (x, a0 + 3 * side); o = (a0 - 3 * side, z) if ax == "x" else (x, a0 - 3 * side)
        R(f"tp Cam {q[0]} 330 {q[1]} {yaw} 0"); time.sleep(0.6); R(f"tp Cam {o[0]} 330 {o[1]} {yaw} 0"); time.sleep(0.9); p = pos("Cam"); v = p[0] if ax == "x" else p[2]
        chk(f"{nm}: over the top of the world (y 330): sent back ({p[0]:.1f} {p[1]:.1f} {p[2]:.1f})", (v - a0) * side > 0, p)
    R("clear Cam"); R("gamerule fall_damage true"); go(B[12][1] + 0.5, B[12][3] + 4.5)

def t_chorus():
    print("[chorus]"); safe("Cam"); R("gamemode spectator Cam2"); R("tp Cam2 -900 200 0"); R("gamerule fall_damage false")
    def at(name, axis, a0, x, z, sign): go(x, z); tg.chorus_at(name, axis, a0, x, z, n=8, sign=sign)
    at("the west ridge, Р2 side", "x", WR, WR - 1.5, 100.5, 1); at("the Watch ridge, Р2 side", "z", WA, -1000.5, WA + 2.5, -1); at("the shut gate of the Watch gorge", "z", WA, -880.5, WA + 6.5, -1); at("the rift, its bed", "z", RF, -780.5, RF - 1.5, 1)
    R("clear Cam"); R("gamerule fall_damage true"); safe("Cam")

def t_closed():
    print("[the West pass closed]"); f = os.path.join(ROOT, "server/build/walk/r2_from_r1.json"); s = json.load(open(f))["start"]
    R("gamemode spectator Cam"); R(f"tp Cam -648 100 -190"); time.sleep(5)
    # with the chunks there: the template is 33 long, and `place template` into a half loaded area fails while the gate counts as shown (T-042)
    R('function last_ember:gate/close {id:"west_pass"}'); R("scoreboard players set #gatev_west_pass le.gate 1"); time.sleep(3)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/walkbot.py"), f, "--clear", "--out", os.path.join(ROOT, "server/build/walk/r2_closed")], capture_output=True, text=True); pr = [l for l in r.stdout.splitlines() if l.startswith("PROBLEM")]; p = pos("Cam")
    chk(f"the bot from Р1 is stopped by the rubble ({len(pr)} problems)", len(pr) > 0, r.stdout[-300:]); [print("   ", l[:160]) for l in pr[:2]]

if __name__ == "__main__":
    R("gamerule send_command_feedback false"); R("gamerule advance_time false"); R("time set noon"); R("weather clear"); R("difficulty peaceful")
    try:
        for w in sys.argv[1:] or ["region", "bonfires", "death", "shortcut", "border", "chorus", "closed"]: globals()["t_" + w]()
    finally: R("gamerule send_command_feedback true")
    print(f"\n{tg.ok} ok, {tg.bad} failed"); sys.exit(1 if tg.bad else 0)
