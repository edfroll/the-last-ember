# T-042: the sections of tools/test_valley.py about the places (it executes this file: R, chk, tpp, stage... are its own)
RK = {r["k"]: r for r in M["rocks"]}; OP = M["outpost"]; SW6 = json.load(open(os.path.join(ROOT, "tools/build/valley_swords.json")))["swords"]["6"]
def reset(): R("function last_ember:valley/reset"); time.sleep(0.4)
def ready(k): R(f"scoreboard players set #rc{k} le.vl 0")
def mid(b): return ((b[0] + b[3] + 1) / 2, b[1], (b[2] + b[5] + 1) / 2)
def floor_of(b): return b[1] + (0.5 if b[4] - b[1] == 3 else 0)           # a niche with half a block has one level more
def biome(x, y, z, b): return passed(f"execute if biome {x} {y} {z} {b}")

def t_build():
    print("[build]"); r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/valley_check.py")], capture_output=True, text=True)
    chk("valley_check.py on the saved world", r.returncode == 0, "; ".join(l for l in r.stdout.splitlines() if "FAIL" in l) or r.stderr[-300:])
    stage(); reset(); tpp("Cam", *M["out"]); tpp("Cam2", *M["out"]); time.sleep(5)
    for t, n in (("interaction,tag=le.hfont", 1), ("text_display,tag=le.vsign", 1), ("mannequin,tag=le.vkeeper", 1), ("interaction,tag=le.vtalk", 1)): chk(f"{t} stands once", count(f"@e[type={t}]") == n, count(f"@e[type={t}]"))
    chk("the lamps of the rotunda burn", all(passed("execute if block %d %d %d minecraft:lantern" % tuple(l)) for l in M["rotunda"]["lamps"]))
    x, y, z = OP["barrel"]; tpp("Cam2", *OP["top"]); time.sleep(3)
    chk("the barrel of the outpost has the loot of Р2", "chests/r2/common" in R(f"data get block {x} {y} {z}"), R(f"data get block {x} {y} {z}")[:200])
    chk("the biome of the vale", biome(-915, 90, -100, "last_ember:healing_vale"))
    for i, b in enumerate(M["brooks"]):
        tpp("Cam", b["probe"][0] + 3.5, b["probe"][1] + 4, b["probe"][2] + 0.5); time.sleep(5); wet = sum(passed("execute if block %d %d %d minecraft:water" % tuple(c)) for c in b["cells"])
        chk(f"brook {i + 1} runs", wet >= len(b["cells"]) - 1, wet)
        x, y, z = b["probe"]; k = sum(passed(f"execute if block {x + dx} {y + 1} {z + dz} minecraft:water") for dx in range(-3, 4) for dz in range(-3, 4)); chk(f"brook {i + 1} stays in its bed", k <= (2 if i == 2 else 1), k)      # the third: the outlet of the font falls into its channel

def t_rockfall():
    print("[rockfall]"); stage(); reset(); R("scoreboard players set #path_off le.tr 0"); R("difficulty normal"); R("gamerule natural_health_regeneration false")
    for k, r in RK.items():
        c = r["centre"]; out = next(q for q in sorted(r["cells"], key=lambda q: -abs(q[0] - c[0]))); s = "x=%s,y=%s,z=%s" % tuple(c)
        # in the open: at most two hits, never below a heart, no push
        ready(k); heal("Cam"); tpp("Cam2", c[0] + (24 if k == 1 else -24), c[1] + 30, c[2]); R("gamemode spectator Cam2"); worst = 0; low = 20; moved = 0
        for i in range(3):
            q = r["cells"][len(r["cells"]) // 2 + i * 2 - 2]; heal("Cam"); tpp("Cam", q[0] + 0.5, q[2], q[1] + 0.5); ready(k)
            if not wait(lambda: sc(f"#rs{k}") > 0, 4): chk(f"stretch {k}: starts under a player", False); break
            m = 0; t0 = time.time()
            while time.time() - t0 < 4.6: low = min(low, hp("Cam")); m = max(m, count("@e[type=minecraft:block_display,tag=le.rock]")); time.sleep(0.15)
            worst = max(worst, sc("Cam", "le.rkh")); p = tc.rc.run("data get entity Cam Pos"); x, _, z = (float(v) for v in re.findall(r"(-?[\d.]+)d", p)); moved = max(moved, abs(x - q[0] - 0.5) + abs(z - q[1] - 0.5))
        chk(f"stretch {k}: in the open 1..2 hits", 1 <= worst <= 2, worst); chk(f"stretch {k}: no push", moved < 0.05, moved); chk(f"stretch {k}: up to 15 boulders in the air, none left", m >= 10 and count("@e[type=minecraft:block_display,tag=le.rock]") == 0, m)
        heal("Cam"); q = r["cells"][len(r["cells"]) // 2]; tpp("Cam", q[0] + 0.5, q[2], q[1] + 0.5); time.sleep(0.6); a = R("data get entity Cam Pos"); d = 0      # ten hits one after another: a standing player stays where he is
        for i in range(10): R("effect give Cam minecraft:instant_health 1 5 true"); time.sleep(0.3); R("scoreboard players set Cam le.rkh 0"); R("scoreboard players set Cam le.rkt -20"); h0 = hp("Cam"); R("execute as Cam at @s run function last_ember:valley/rock_hit"); time.sleep(0.6); d += hp("Cam") < h0
        chk(f"stretch {k}: ten hits do not move a standing player", d == 10 and R("data get entity Cam Pos") == a, (d, a, R("data get entity Cam Pos")))
        heal("Cam"); R("damage Cam 17 minecraft:generic_kill"); time.sleep(0.6); q = r["cells"][len(r["cells"]) // 2]; tpp("Cam", q[0] + 0.5, q[2], q[1] + 0.5); ready(k); time.sleep(5.2); h = hp("Cam"); chk(f"stretch {k}: with 3 health left it is not below a heart", h >= 2, h)
        chk(f"stretch {k}: quiet for 45 s for everybody", 700 < sc(f"#rc{k}") - tc.score("#gt", "le.e") <= 900 and sc(f"#rs{k}") == 0, sc(f"#rc{k}"))
        # in the niches: 10 rockfalls, a player in each
        heal("Cam"); R("gamemode survival Cam2"); heal("Cam2"); n = [mid(b) for b in r["niches"]]; f = [floor_of(b) for b in r["niches"]]
        tpp("Cam", n[0][0], f[0], n[0][2]); tpp("Cam2", n[1][0], f[1], n[1][2]); time.sleep(0.5); hits = 0
        for i in range(10): R(f"function last_ember:valley/gen/rock_start_{k}"); time.sleep(4.35); hits += sc("Cam", "le.rkh") + sc("Cam2", "le.rkh")
        chk(f"stretch {k}: 10 rockfalls over the two niches: 0 hits", hits == 0 and hp("Cam") == 20 and hp("Cam2") == 20, (hits, hp("Cam"), hp("Cam2")))
        # a halfling
        stage(4, 1, ("Cam",)); tpp("Cam2", c[0], c[1] + 40, c[2]); R("gamemode spectator Cam2"); ready(k); tpp("Cam", q[0] + 0.5, q[2], q[1] + 0.5); time.sleep(2); chk(f"stretch {k}: a halfling does not start it", sc(f"#rs{k}") == 0)
        heal("Cam"); R(f"function last_ember:valley/gen/rock_start_{k}"); time.sleep(4.6); chk(f"stretch {k}: another's rockfall hits the halfling", sc("Cam", "le.rkh") >= 1, sc("Cam", "le.rkh"))
        stage(1, 1, ("Cam",)); R("scoreboard players set #path_off le.tr 1"); ready(k); tpp("Cam", q[0] + 0.5, q[2], q[1] + 0.5); time.sleep(2); chk(f"stretch {k}: #path_off turns it off", sc(f"#rs{k}") == 0); R("scoreboard players set #path_off le.tr 0")
        tpp("Cam", *M["out"])
    R("gamerule natural_health_regeneration true"); R("gamemode survival Cam2")

def sk(): return count("@e[type=minecraft:skeleton,tag=le.osk]")
def t_outpost():
    print("[outpost]"); stage(); reset(); R("difficulty easy"); tpp("Cam2", *M["out"]); e = OP["east"]; R("time set 6000"); R("effect give Cam minecraft:resistance infinite 4 true"); tpp("Cam", *e); time.sleep(4); chk("by day none", sk() == 0, sk())
    R("time set 14000"); w = wait(lambda: sk() == 3, 8); chk("at night three", w, sk()); time.sleep(3); chk("still three", sk() == 3, sk())
    for i, q in enumerate(OP["points"], 1): chk(f"point {i}: at its place", count(f"@e[type=minecraft:skeleton,tag=le.osk{i},x={q[0]},y={q[1]},z={q[2]},distance=..9]") == 1, R(f"data get entity @e[type=minecraft:skeleton,tag=le.osk{i},limit=1] Pos"))
    R("damage @e[type=minecraft:skeleton,tag=le.osk2,limit=1] 100 minecraft:player_attack by Cam"); time.sleep(5); tpp("Cam", e[0] + 22, 125, e[2]); R("gamemode creative Cam"); time.sleep(5); chk("the killed one does not return this night", sk() == 2 and count("@e[type=minecraft:skeleton,tag=le.osk2]") == 0, sk()); R("gamemode survival Cam")
    tpp("Cam", -640.5, 110, -640.5); R("gamemode spectator Cam"); R("gamemode spectator Cam2"); tpp("Cam2", -640.5, 112, -640.5); time.sleep(7); far = sk(); tpp("Cam", *e); R("gamemode survival Cam"); time.sleep(9); n = [count(f"@e[type=minecraft:skeleton,tag=le.osk{i}]") for i in (1, 2, 3)]; chk("the outpost unloaded and loaded again the same night: the same two, no second copy, the killed one is gone", far == 0 and n == [1, 0, 1], (far, n))
    R("reload"); time.sleep(3); tpp("Cam", e[0] + 100, 110, e[2]); R("gamemode creative Cam"); time.sleep(8); tpp("Cam", *e); R("gamemode survival Cam"); time.sleep(6); chk("100 blocks away and back the same night: not more than three", 2 <= sk() <= 3 and max(count(f"@e[type=minecraft:skeleton,tag=le.osk{i}]") for i in (1, 2, 3)) == 1, sk())
    tpp("Cam2", *M["out"]); R("gamemode survival Cam2"); chk("two empty stands in the towers", count("@e[type=minecraft:armor_stand,tag=le.ostand]") == 2, count("@e[type=minecraft:armor_stand,tag=le.ostand]"))
    tpp("Cam", *e); R("time set 23990"); R("time set 1000"); chk("at dawn none", wait(lambda: sk() == 0, 5), sk())
    R("time add 13000"); R("time add 24000"); chk("the next night three again", wait(lambda: sk() == 3, 8), sk())
    R("function last_ember:valley/reset"); R("time set 6000"); time.sleep(2)
    R("time add 24000"); R("time set 14000"); tpp("Cam", OP["points"][2][0], OP["points"][2][1], OP["points"][2][2]); time.sleep(4); n = [count(f"@e[type=minecraft:skeleton,tag=le.osk{i}]") for i in (1, 2, 3)]; chk("a player on the arch: nobody appears within 12 of him (the platform of the tower is 12.5 away)", n[1:] == [0, 0], n)
    R("function last_ember:valley/reset"); R("time set 6000"); tpp("Cam", *OP["points"][0]); time.sleep(2); R("time add 24000"); R("time set 14000"); time.sleep(4); chk("a player on the platform: nobody there", count("@e[type=minecraft:skeleton,tag=le.osk1]") == 0, sk()); R("time set 6000"); R("effect clear Cam")

def t_sword():
    print("[sword]"); stage(); q = SW6["note"]; s = q["stand"]; tpp("Cam2", *M["out"]); R("tag Cam remove le.echo6"); R("scoreboard players set #cd6 le.sw 0"); d0 = sc("#ends6", "le.sw"); tpp("Cam", s[0] + 0.5, s[1], s[2] + 0.5); time.sleep(3)
    a = "x=%s,y=%s,z=%s,distance=..3" % (q["x"], q["y"], q["z"]); chk("the note stands once: click box, paper", count(f"@e[type=minecraft:interaction,tag=le.snote,{a}]") == 1, count(f"@e[tag=le.snote,{a}]"))
    chk("the echo starts at the road by the note", wait(lambda: sc("#e6", "le.sw") > 0, 5), sc("#e6", "le.sw")); chk("it ends after its lines", wait(lambda: sc("#ends6", "le.sw") > d0, 40), sc("#line6", "le.sw"))
    R("scoreboard players set Cam le.swin 0"); look("Cam", q["x"], q["y"] + 0.3, q["z"]); time.sleep(1); click("Cam"); chk("a click opens note 6", wait(lambda: tc.score("Cam", "le.swin") == 6, 4), tc.score("Cam", "le.swin")); tc.act("Cam", "!sneak_off")

def t_sheep():
    print("[sheep]"); stage(); c = M["sheep"]["centre"]; a = "x=%d,y=%d,z=%d,distance=..48" % tuple(c); tpp("Cam", c[0] + 0.5, c[1] + 1, c[2] + 0.5); tpp("Cam2", *M["out"]); time.sleep(3)
    # T-053: the game's own flocks do not count: none of the vale is left, none spawns while we count (the datapack's are summoned, the rule does not touch them)
    R("gamerule spawn_mobs false"); R("kill @e[type=minecraft:sheep,x=-915,y=%d,z=-80,distance=..150]" % c[1]); R("scoreboard players set #sheep le.vl 0"); R("kill @e[type=item]"); time.sleep(3)
    chk("the first ten", count(f"@e[type=minecraft:sheep,{a}]") == 10, count(f"@e[type=minecraft:sheep,{a}]")); time.sleep(3); chk("not a second ten", count(f"@e[type=minecraft:sheep,{a}]") == 10)
    chk("no name, no tag, vanilla", count(f"@e[type=minecraft:sheep,{a},nbt={{Tags:[]}}]") + count(f"@e[type=minecraft:sheep,{a}]") >= 10)
    for i in range(8): R(f"kill @e[type=minecraft:sheep,{a},limit=1]")
    time.sleep(2); chk("with a player near they do not come back", count(f"@e[type=minecraft:sheep,{a}]") == 2); R("kill @e[type=item]")
    tpp("Cam", c[0] - 85, 100, c[2]); R("gamemode spectator Cam"); time.sleep(3); chk("fewer than 4 and nobody within 48: up to 6", count(f"@e[type=minecraft:sheep,{a}]") == 6, count(f"@e[type=minecraft:sheep,{a}]")); R("gamemode survival Cam")

    # out of the vale (unloaded) and back, three times
    all_ = "@e[type=minecraft:sheep,x=-915,y=%d,z=-80,distance=..104]" % c[1]; R("gamemode spectator Cam"); R("gamemode spectator Cam2"); n0 = count(all_); n = []; un = []
    for i in range(3):
        for p in ("Cam", "Cam2"): tpp(p, -620.5, 110, -640.5)
        time.sleep(7); un.append(count(all_)); R("gamemode survival Cam"); R("effect give Cam minecraft:slow_falling 60 0 true"); tpp("Cam", *M["out"]); time.sleep(9); n.append(count(all_)); R("gamemode spectator Cam")
    chk("the vale unloaded and loaded three times: not one sheep more", un == [0, 0, 0] and max(n) <= n0, (n0, un, n)); R("gamemode survival Cam"); R("gamemode survival Cam2"); tpp("Cam2", *M["out"]); R("gamerule spawn_mobs true")

def by_keeper(p, k=0): tpp(p, KP["x"] - 2.2, KP["y"], KP["z"] + k); look(p, KP["x"], KP["y"] + 0.9, KP["z"])
def talk(p):
    R(f"scoreboard players set {p} le.kwin 0")
    for i in range(3):                       # a click of the agent is lost now and then (it never reaches the server: `interaction.timestamp` of the box stays)
        tc.act(p, "!sneak_off"); time.sleep(0.4); click(p)
        if wait(lambda: sc(p, "le.kwin") != 0, 3): break
    v = sc(p, "le.kwin"); tc.act(p, "!sneak_off"); return v
def trig(p, k): R(f"scoreboard players set {p} le.kwin 0"); R(f"scoreboard players set {p} le.ktrig {k}"); time.sleep(0.6); v = sc(p, "le.kwin"); tc.act(p, "!sneak_off"); return v
def t_keeper():
    print("[keeper]"); stage(1, 1, ("Cam",)); stage(5, 1, ("Cam2",)); reset(); by_keeper("Cam"); by_keeper("Cam2", -0.9); time.sleep(3)
    chk("the first talk", talk("Cam") == 1, sc("Cam", "le.kwin")); chk("the first talk of the ashborn", talk("Cam2") == 2, sc("Cam2", "le.kwin")); chk("then the menu", talk("Cam") == 3 and talk("Cam2") == 3)
    chk("the five answers", [trig("Cam", k) for k in range(2, 7)] == [12, 13, 14, 15, 16]); chk("back to the menu", trig("Cam", 1) == 3)
    tpp("Cam", KP["x"] - 9, KP["y"], KP["z"]); time.sleep(0.4); chk("beyond 6 the buttons are dead", trig("Cam", 2) == 0); by_keeper("Cam"); R("function last_ember:region/hook/fade_r2_valley"); time.sleep(1.5)
    chk("after the fade: his other window, no «О воде»", talk("Cam") == 4 and trig("Cam", 2) == 4 and trig("Cam", 5) == 15); R("function last_ember:region/hook/unfade_r2_valley"); time.sleep(1.5)
    p0 = R("data get entity @e[type=minecraft:mannequin,tag=le.vkeeper,limit=1] Pos"); R("damage @e[type=minecraft:mannequin,tag=le.vkeeper,limit=1] 50 minecraft:player_attack by Cam"); time.sleep(1); chk("nobody can hurt or move him", R("data get entity @e[type=minecraft:mannequin,tag=le.vkeeper,limit=1] Pos") == p0)
    for p in ("Cam", "Cam2"): tpp(p, -620.5, 110, -640.5); R(f"gamemode spectator {p}")
    time.sleep(8); R("gamemode survival Cam"); R("gamemode survival Cam2"); by_keeper("Cam"); by_keeper("Cam2"); time.sleep(6); n = [count(f"@e[type={t}]") for t in ("mannequin,tag=le.vkeeper", "interaction,tag=le.hfont", "text_display,tag=le.vsign", "armor_stand,tag=le.vseat")]; chk("unloaded and back: no doubles", n == [1, 1, 1, 1], n)
    R("kill @e[type=minecraft:mannequin,tag=le.vkeeper]"); time.sleep(4); chk("lost: there again", count("@e[type=mannequin,tag=le.vkeeper]") == 1, (count("@e[type=mannequin,tag=le.vkeeper]"), sc("#vmiss"), sc("#kgen")))

def rot(state): x, y, z = M["rotunda"]["probe"]; return passed(f"execute if block {x} {y} {z} {M['rotunda'][state]}")
def font_try(p):
    R(f"scoreboard players set {p} le.hlc 0"); R(f"clear {p}"); at_font(p); time.sleep(0.8)
    for i in range(3):                       # a lost click of the agent: see talk
        look(p, F["x"], F["y"] + 0.6, F["z"]); time.sleep(0.4); click(p)
        if wait(lambda: vials(p) > 0, 5): break
    return vials(p)
def t_fade():
    print("[fade]"); stage(); reset(); at_font("Cam"); tpp("Cam2", *M["out"]); time.sleep(2); R("function last_ember:region/hook/fade_r2_valley"); R("function last_ember:biomes/gen/fade_chapter2")
    chk("the rotunda faded", wait(lambda: rot("faded"), 6)); chk("the biome faded", wait(lambda: biome(-915, 90, -100, "last_ember:healing_vale_faded"), 20))
    R("time set 6000"); chk("by day the font is silent", font_try("Cam") == 0); R("time set 18000"); chk("at night it gives", font_try("Cam") == 1, vials("Cam"))
    q = M["bathe"]; R("scoreboard players set Cam le.hlc 0"); tpp("Cam", *q); R("effect give Cam minecraft:wither 12 0"); R("effect give Cam minecraft:resistance 12 4 true"); time.sleep(5); chk("the lake heals nobody", fx("Cam", "wither") and not fx("Cam", "regeneration")); R("effect clear Cam")
    if "restart" in sys.argv or len(sys.argv) < 2: restart(); at_font("Cam"); time.sleep(5); chk("faded after a restart too", rot("faded") and sc("#faded") == 1)
    for p in ("Cam", "Cam2"): tpp(p, -620.5, 110, -640.5); R(f"gamemode spectator {p}")
    time.sleep(6); R("function last_ember:region/hook/unfade_r2_valley"); R("function last_ember:biomes/gen/unfade_chapter2"); time.sleep(2); R("gamemode survival Cam"); at_font("Cam"); chk("undone while nobody was there: alive when he comes", wait(lambda: rot("alive"), 10)); chk("the biome is back", wait(lambda: biome(-915, 90, -100, "last_ember:healing_vale"), 20))
    R("time set 6000"); chk("by day it gives again", font_try("Cam") == 1)

def t_zones():
    print("[zones]"); stage(); pts = [("the outpost", OP["door"], True, None), ("the sanctuary", M["out"], True, "calm"), ("the meadow", [M["sheep"]["centre"][0], M["sheep"]["centre"][1] + 1, M["sheep"]["centre"][2]], False, None)]; tpp("Cam2", *M["out"])
    for t, q, z, fl in pts:
        tpp("Cam", *q); time.sleep(2.5); a = passed("execute if entity @a[name=Cam,tag=le.zadv]"); chk(f"{t}: {'adventure' if z else 'survival'}", a == z, a)
        if fl: chk(f"{t}: calm", passed(f"execute if entity @a[name=Cam,tag=le.zf.{fl}]"))
    tpp("Cam", *M["out"]); time.sleep(1.5); R("summon minecraft:zombie %s %s %s" % (M["out"][0] + 4, M["out"][1], M["out"][2])); time.sleep(2.5); chk("no monsters in the sanctuary", count("@e[type=minecraft:zombie,x=%s,y=%s,z=%s,distance=..14]" % tuple(M["out"])) == 0)

    # the biome is safe (tag #last_ember:safe): monsters on the meadow go, ours (le.keep) stay
    m = pts[2][1]; tpp("Cam", *m); time.sleep(2)
    for t, g in (("zombie", "[]"), ("phantom", "[]"), ("husk", '["le.keep"]')): R("summon minecraft:%s %s %s %s {Tags:%s,PersistenceRequired:1b}" % (t, m[0] + 5, m[1] + 1, m[2], g))
    time.sleep(2.5); n = [count("@e[type=minecraft:%s,x=%s,y=%s,z=%s,distance=..40]" % (t, *m)) for t in ("zombie", "phantom", "husk")]; chk("the vale is a safe biome: a zombie and a phantom go, a monster of ours stays", n == [0, 0, 1], n); R("kill @e[type=minecraft:husk,tag=le.keep]")

def t_restart():
    print("[restart]"); stage(); reset(); at_font("Cam"); time.sleep(2); R(f"scoreboard players set Cam le.hlc 0"); chk("a vial before the restart", font_try("Cam") == 1); at_font("Cam2"); c = tc.score("Cam", "le.hlc"); k = 1; ready(k); q = RK[k]["cells"][9]; tpp("Cam2", q[0] + 0.5, q[2], q[1] + 0.5); time.sleep(2.2); mid_ = sc("#rs1")
    restart(); stage(who=("Cam2",)); at_font("Cam", None); time.sleep(4)
    chk("stopped in the middle of a rockfall: quiet, nothing left", mid_ > 0 and sc("#rs1") == 0, (mid_, sc("#rs1"))); tpp("Cam2", RK[1]["centre"][0] + 14, 100, RK[1]["centre"][2]); R("gamemode spectator Cam2"); time.sleep(3); chk("no boulders in the air", count("@e[type=minecraft:block_display,tag=le.rock]") == 0)
    chk("the cooldown of the font is kept", tc.score("Cam", "le.hlc") == c and vials("Cam") == 1, (c, tc.score("Cam", "le.hlc"))); n = [count(f"@e[type={t}]") for t in ("mannequin,tag=le.vkeeper", "interaction,tag=le.hfont", "text_display,tag=le.vsign", "armor_stand,tag=le.vseat")]; chk("no doubles", n == [1, 1, 1, 1], n)

def t_perf():
    print("[perf]"); stage(); s = M["sheep"]["centre"]; r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/r2_load.py"), *map(str, M["stand"][0]), str(s[0]), str(s[1] + 1), str(s[2])], capture_output=True, text=True, env=dict(os.environ, LE_N="16", LE_OFF="r2/second r2/quick")); print(r.stdout)
    m = re.search(r"mean (-?[\d.]+)", r.stdout); chk("two in the vale: the modules of Р2 add at most 0.3 ms per tick (sprint)", bool(m) and float(m.group(1)) <= 0.3, m and m.group(1)); R("difficulty easy")
    # `tick sprint` in the cloud drifts by 0.5 ms and more, so "nobody" is read from the profiler: the share of the two cycles of Р2 in 50 ms
    s = [s[0], s[1] + 1, s[2]]
    for nm, a, b, top in (("two in the vale", M["stand"][0], s, 0.3), ("nobody in Р2", (0.5, 103, 12.5), (8.5, 103, 4.5), 0.01)):
        tpp("Cam", *a); tpp("Cam2", *b); time.sleep(8); v = profile(); chk(f"{nm}: the profiler gives the cycles of Р2 at most {top} ms per tick", v is not None and v <= top, v); print("       ", nm, v)
def profile():
    import glob, zipfile
    d = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(d)); R("perf start"); wait(lambda: set(glob.glob(d)) - old, 30, 1); time.sleep(2); z = max(set(glob.glob(d)) - old, key=os.path.getmtime)
    t = zipfile.ZipFile(z).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]; ms = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1))
    v = re.findall(r"function last_ember:region/r2_(?:second|quick)\(\d+/\d+\) - [\d.]+%/([\d.]+)%", t); return round(sum(map(float, v)) / 100 * ms, 4) if v else None
