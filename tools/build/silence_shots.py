#!/usr/bin/env python3
"""T-057 frames of the living White Silence (server + client Cam, Cam2) -> docs/reports/T-057/*.jpg
Usage: python3 tools/build/silence_shots.py [quick] [filter...]     quick: small frames without the second take -> server/build/r3/quick/
Groups: field crest poly chain powder camp dead cold light sword"""
import json, math, os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools/build")]
import test_silence as T
from scanio import Scan
R = T.R; QUICK = "quick" in sys.argv; arg = [a for a in sys.argv[1:] if a != "quick"]; OUT = os.path.join(ROOT, "server/build/r3/quick" if QUICK else "docs/reports/T-057"); os.makedirs(OUT, exist_ok=True)
S = Scan(os.path.join(ROOT, "server/build/r3/after.bin")); M = T.M
def top(x, z): i = S.ix(int(x // 1), int(z // 1)); return max(int(S.ground[i]), int(S.water[i])) + 1
def P(x, z, up=1.6): return (x + 0.5, top(x, z) + up, z + 0.5)
def shot(n, c, t, tm="noon", w="clear", settle=20):
    if arg and not any(a in n for a in arg): return
    dx, dy, dz = (t[i] - c[i] for i in range(3)); s = dict(name=n, x=c[0], y=c[1] - 1.62, z=c[2], yaw=round(math.degrees(math.atan2(-dx, dz)), 1), pitch=round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1), settle=8 if QUICK else settle)
    f = os.path.join(ROOT, "server/build/r3/shot.json"); json.dump({"time": tm, "weather": w, "shots": [s]}, open(f, "w")); subprocess.run([sys.executable, os.path.join(ROOT, "tools/screenshot.py"), f, "--out", OUT] + ([] if QUICK else ["--double"]), check=False); jpg(n)
def jpg(n):
    p = os.path.join(OUT, n + ".png")
    if not os.path.exists(p): return
    for _ in range(8):                                  # the client may still be writing the file
        if subprocess.run(["convert", p, "-resize", "900x>" if QUICK else "1600x>", "-quality", "82", p[:-4] + ".jpg"], capture_output=True).returncode == 0: os.remove(p); print(n, flush=True); return
        time.sleep(1)
    print("NO FRAME", n, flush=True)
def want(*ns): return not arg or any(a in n or n in a for n in ns for a in arg)
def hud(n):
    """a frame with the line over the hotbar: the player stands where he is, in survival"""
    d = os.path.join(ROOT, "server/client/shot-done.txt"); os.path.exists(d) and os.remove(d); open(os.path.join(ROOT, "server/client/shot-request.txt"), "w").write(f"{n} 1 clean\n"); T.wait(lambda: os.path.exists(d), 40, 0.3); time.sleep(1.5); p = os.path.join(ROOT, "server/client/screenshots", n + ".png"); os.path.exists(p) and os.replace(p, os.path.join(OUT, n + ".png")); jpg(n)
def main():
    R("gamerule locator_bar false"); R("gamerule advance_time false"); R("gamerule advance_weather false"); R("gamerule spawn_mobs false"); R("tp Cam2 0.5 103 10.5"); R("scoreboard players set #cold_off le.reg 1"); R("scoreboard players set #r3_hold le.reg 1")          # the camera is a spectator: the region is kept awake
    sw = M["swords"]["10"]; tgt = (sw["x"] + 0.5, sw["y"][0] + 7, sw["z"] + 0.5); w = M["field"]["walkers"][0]
    for n, tm, we in (("field_day", "noon", "clear"), ("field_night", "midnight", "clear"), ("field_snow", "noon", "rain")): shot(n, P(-462, -1045), tgt, tm, we, 25)
    shot("field_circle", P(-441, -1068), (sw["x"], sw["y"][0] + 3, sw["z"])); shot("field_wide", P(-470, -1012, 9), (-470, 70, -1080)); q = M["field"]["circle"][0]; shot("field_figure", (q[0] + 2.6, q[1] + 1.7, q[2] + 2.2), (q[0] + 0.5, q[1] + 1.2, q[2] + 0.5))
    h = T.H[4]["box"]; c = ((h[0] + h[2] + 1) / 2, 63, (h[1] + h[3] + 1) / 2); eye = (h[0] - 5.5, 64.62, c[2] + 1)
    if want("poly_whole", "poly_crack", "poly_open"):
        T.near_hole(4); T.close_ice(4); shot("poly_whole", eye, c); R(f"tp Cam {h[0] - 9} 64 {c[2]}"); [R(f"fill {h[0]} 62 {h[1]} {h[2]} 62 {h[3]} minecraft:frosted_ice[age=2] replace #last_ember:silence_thin strict")]; shot("poly_crack", eye, c, settle=9); T.open_ice(4); shot("poly_open", eye, c, settle=9); T.close_ice(4)
    f = (-80, 65, -1010); L = M["chain"]; shot("chain_false", (f[0] + 3.5, 67.6, f[2] - 3.5), (L[0][0], L[0][1] + 3, L[0][2])); shot("chain_true", (f[0] + 0.5, 67.6, f[2] + 4), (f[0] + 30, 68, f[2] + 8)); shot("chain_last", P(L[2][0] - 7, L[2][2] + 4), (L[2][0], L[2][1] + 3, L[2][2])); shot("chain_second", P(L[1][0] - 6, L[1][2] + 1), (L[2][0], L[2][1] + 3, L[2][2]))
    p = max(M["powder"], key=lambda q: len(q["cells"])); shot("powder", P(p["x"] - 8, p["z"]), (p["x"], p["g"] + 1, p["z"])); shot("powder_near", P(p["x"] - 6, p["z"] + 2, 3), (p["x"], p["g"] + 1, p["z"]))
    for k, c in M["camps"].items():
        s = {"2": [-540, -1159], "4": [218, -949]}.get(k, c["shot"]); shot(f"camp{k}", P(s[0], s[1], 2.4), (c["o"][0], c["o"][1] + 1.5, c["o"][2])); n = c["note"]; y = c["yard"]; shot(f"camp{k}_in", (y[0] + 0.5, c["o"][1] + 2.6, y[1] + 0.5), (n["x"], n["y"], n["z"]))
    if "rope" in M["camps"]["3"]: a, b = M["camps"]["3"]["rope"]; shot("camp3_rope", (-91.5, 65.4, -1031.5), (a[0] - 1, a[1] - 1.4, a[2] - 2))
    shot("camp5_cord", (55.8, 71.6, -1312.5), (52.3, 69.2, -1318.5))
    if want("crest"):                                  # HQ, 28.12.2026: far to the north from the crest of the Wall (silence_crest); half way down the fog is the old one
        for n, x in (("crest_post", -558.5), ("crest_hill", -259.5)):
            for tm in ("noon", "midnight"): shot(f"{n}_{'day' if tm == 'noon' else 'night'}", (x, 218.62, -890.5), (x, 218.62 - 21.3, -990.5), tm, settle=30)
        lit = [R(f"execute positioned -560 79 -905 run fill ~-1 ~-1 ~-1 ~1 ~1 ~1 minecraft:campfire[lit=true] replace minecraft:campfire[lit=false]")]; print("the bonfire 24:", lit)
        shot("crest_fire_night", (-558.5, 218.62, -890.5), (-559.5, 80, -904.5), "midnight", settle=20); R("fill -561 78 -906 -559 80 -904 minecraft:campfire[lit=false] replace minecraft:campfire[lit=true]")
        shot("crest_foot_day", (-558.5, 218.62, -890.5), (-559.5, 80, -904.5 - 60), settle=20)
        for y in (212, 206, 205, 204, 203, 202, 201, 200, 194, 186, 180): shot(f"crest_down_{y}", (-558.5, y + 1.62, -900.5), (-558.5, y + 1.62 - 21.3, -1000.5), settle=20)
    if want("dead_near", "dead_group"):
        R("scoreboard players set #elitechance le.el 0"); T.plain("Cam2"); T.keep("Cam2"); T.go("Cam2", -462.5, -1064.5); time.sleep(2.5); R("kill @e[type=minecraft:item,x=-480,y=40,z=-1090,dx=60,dy=60,dz=60]"); T.zombies(8, -454, -1060); time.sleep(4); R("execute as @e[type=minecraft:zombie,tag=t57] at @s run rotate @s 150 0"); g = top(-450, -1060); shot("dead_near", (-447.6, g + 1.6, -1062.6), (-448.6, g + 1.0, -1059.6)); shot("dead_group", (-445.5, g + 1.9, -1064.5), (-447.5, g + 1.0, -1059.5)); R("kill @e[type=minecraft:zombie,tag=t57]"); R("scoreboard players set #elitechance le.el 100"); R("tp Cam2 0.5 103 10.5")
    if want("cold_1", "cold_2", "cold_3"):
        R("scoreboard players set #cold_off le.reg 0"); T.plain(); T.keep(); R("time set noon"); R("weather clear")
        for i, v in ((1, 1260), (2, 1860), (3, 2400)): T.go("Cam", -452.5, -1050.5, 170); time.sleep(6); [(T.setcold(v), time.sleep(1)) for _ in range(9)]; hud(f"cold_{i}")
        T.setcold(0); R("scoreboard players set #cold_off le.reg 1")
    if want("walker_behind"):
        T.plain(); T.keep(); x, g, z = w; R("function last_ember:silence/gen/whome_1"); T.go("Cam", x + 0.5, z + 14.5); time.sleep(3); T.face("Cam", T.wp(1), 180); time.sleep(28); a = T.wp(1); print("walker", a, T.pos("Cam")); T.face("Cam", a); time.sleep(6); hud("walker_behind")
    if want("light_far", "light_near"):                 # the lights walk a block a second: the ticks stand still for the frame
        R("time set midnight"); T.plain("Cam2"); T.keep("Cam2"); T.go("Cam2", -470.5, -1036.5); T.wait(lambda: any(T.L(k) for k in (1, 2)), 40); far = lambda q: math.hypot(q[0] + 470, q[2] + 1036)
        for n, d in (("light_far", 30), ("light_near", 16)):
            R("gamemode spectator Cam"); time.sleep(2); R("tick freeze"); a = min((T.L(k) for k in (1, 2) if T.L(k)), key=far); g = {}      # the two over the open Field
            for v in range(0, 360, 10): x, z = a[0] + d * math.cos(math.radians(v)), a[2] + d * math.sin(math.radians(v)); e = P(x, z, 1.8); g[v] = min(e[1] + (a[1] - e[1]) * t / 40 - top(e[0] + (a[0] - e[0]) * t / 40 - 0.5, e[2] + (a[2] - e[2]) * t / 40 - 0.5) for t in range(40)), e
            e = max(g.values())[1]; R(f"tp Cam {e[0]} {e[1] - 1.62} {e[2]}"); time.sleep(4); R("tick step 10"); time.sleep(3); shot(n, e, a, "midnight", settle=6); R("tick unfreeze")
        R("tp Cam2 0.5 103 10.5")
    for k, (dx, dz, up) in {"9": (13, 9, 3), "11": (-7, 7, 4)}.items(): q = M["swords"][k]; shot("sword" + k, P(q["x"] + dx, q["z"] + dz, up), (q["x"] + (0 if k == "9" else 6), (q["y"][0] + q["y"][1]) / 2, q["z"]))
    q = M["swords"]["11"]; shot("sword11_top", (q["x"] + 4.5, 74, q["z"] + 9), (q["x"] + 6, 61, q["z"])); shot("sword9_note", P(-522, -912, 1.6), (-523.5, 80, -915.5))
    R("scoreboard players set #cold_off le.reg 0"); R("scoreboard players set #r3_hold le.reg 0"); R("gamerule locator_bar true"); R("weather clear"); R("time set noon"); R("gamerule spawn_mobs true")
main()
