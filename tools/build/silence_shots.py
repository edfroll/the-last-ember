#!/usr/bin/env python3
"""T-057 frames of the living White Silence (server + client Cam, Cam2) -> docs/reports/T-057/*.jpg
Usage: python3 tools/build/silence_shots.py [quick] [filter...]     quick: small frames without the second take -> server/build/r3/quick/
Groups: field poly chain powder camp dead cold light sword"""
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
    if os.path.exists(p): subprocess.run(["convert", p, "-resize", "900x>" if QUICK else "1600x>", "-quality", "82", p[:-4] + ".jpg"], check=True); os.remove(p); print(n, flush=True)
def want(*ns): return not arg or any(a in n for n in ns for a in arg)
def hud(n):
    """a frame with the line over the hotbar: the player stands where he is, in survival"""
    d = os.path.join(ROOT, "server/client/shot-done.txt"); os.path.exists(d) and os.remove(d); open(os.path.join(ROOT, "server/client/shot-request.txt"), "w").write(f"{n} 1 clean\n"); T.wait(lambda: os.path.exists(d), 40, 0.3); time.sleep(1.5); p = os.path.join(ROOT, "server/client/screenshots", n + ".png"); os.path.exists(p) and os.replace(p, os.path.join(OUT, n + ".png")); jpg(n)
def main():
    R("gamerule locator_bar false"); R("gamerule advance_time false"); R("gamerule advance_weather false"); R("gamerule spawn_mobs false"); R("tp Cam2 0.5 103 10.5"); R("scoreboard players set #cold_off le.reg 1")
    sw = M["swords"]["10"]; tgt = (sw["x"] + 0.5, sw["y"][0] + 7, sw["z"] + 0.5); w = M["field"]["walkers"][0]
    for n, tm, we in (("field_day", "noon", "clear"), ("field_night", "midnight", "clear"), ("field_snow", "noon", "rain")): shot(n, P(-462, -1045), tgt, tm, we, 25)
    shot("field_circle", P(-441, -1068), (sw["x"], sw["y"][0] + 3, sw["z"])); shot("field_wide", P(-470, -1012, 9), (-470, 70, -1080)); q = M["field"]["circle"][0]; shot("field_figure", (q[0] + 2.6, q[1] + 1.7, q[2] + 2.2), (q[0] + 0.5, q[1] + 1.2, q[2] + 0.5))
    h = T.H[4]["box"]; c = ((h[0] + h[2] + 1) / 2, 63, (h[1] + h[3] + 1) / 2); eye = (h[0] - 5.5, 64.62, c[2] + 1)
    if want("poly_whole", "poly_crack", "poly_open"):
        T.near_hole(4); T.close_ice(4); shot("poly_whole", eye, c); R(f"tp Cam {h[0] - 9} 64 {c[2]}"); [R(f"fill {h[0]} 62 {h[1]} {h[2]} 62 {h[3]} minecraft:frosted_ice[age=2] replace #last_ember:silence_thin strict")]; shot("poly_crack", eye, c, settle=9); T.open_ice(4); shot("poly_open", eye, c, settle=9); T.close_ice(4)
    f = (-80, 65, -1010); L = M["chain"]; shot("chain_false", (f[0] + 3.5, 67.6, f[2] - 3.5), (L[0][0], L[0][1] + 3, L[0][2])); shot("chain_true", (f[0] + 0.5, 67.6, f[2] + 4), (f[0] + 30, 68, f[2] + 8)); shot("chain_last", P(L[2][0] - 7, L[2][2] + 4), (L[2][0], L[2][1] + 3, L[2][2])); shot("chain_second", P(L[1][0] - 6, L[1][2] + 1), (L[2][0], L[2][1] + 3, L[2][2]))
    p = max(M["powder"], key=lambda q: len(q["cells"])); shot("powder", P(p["x"] - 8, p["z"]), (p["x"], p["g"] + 1, p["z"])); shot("powder_near", P(p["x"] - 6, p["z"] + 2, 3), (p["x"], p["g"] + 1, p["z"]))
    for k, c in M["camps"].items():
        s = c["shot"]; shot(f"camp{k}", P(s[0], s[1], 2.4), (c["o"][0], c["o"][1] + 1.5, c["o"][2])); n = c["note"]; y = c["yard"]; shot(f"camp{k}_in", (y[0] + 0.5, c["o"][1] + 2.6, y[1] + 0.5), (n["x"], n["y"], n["z"]))
    if "rope" in M["camps"]["3"]: a, b = M["camps"]["3"]["rope"]; shot("camp3_rope", P(-92, -1022, 2), (a[0] - 1, a[1] - 1, a[2] - 2))
    shot("camp5_cord", P(59, -1311, 3), (52, 68, -1318))
    if want("dead_near", "dead_group"):
        R("scoreboard players set #elitechance le.el 0"); T.go("Cam", -452.5, -1064.5); T.zombies(4, -450, -1060); time.sleep(3); R("execute as @e[type=minecraft:zombie,tag=t57] at @s run rotate @s 150 0"); g = top(-450, -1060); shot("dead_near", (-447.6, g + 1.6, -1062.6), (-448.6, g + 1.0, -1059.6)); shot("dead_group", (-445.5, g + 1.9, -1064.5), (-447.5, g + 1.0, -1059.5)); R("kill @e[type=minecraft:zombie,tag=t57]"); R("scoreboard players set #elitechance le.el 100")
    if want("cold_1", "cold_2", "cold_3"):
        R("scoreboard players set #cold_off le.reg 0"); T.plain(); T.keep(); R("time set noon"); R("weather clear")
        for i, v in ((1, 1260), (2, 1860), (3, 2400)): T.go("Cam", -452.5, -1050.5, 170); time.sleep(12); T.setcold(v); time.sleep(3.2); T.setcold(v); hud(f"cold_{i}")
        T.setcold(0); R("scoreboard players set #cold_off le.reg 1")
    if want("walker_behind"):
        T.plain(); T.keep(); x, g, z = w; R("function last_ember:silence/gen/whome_1"); T.go("Cam", x + 0.5, z + 14.5); time.sleep(3); T.face("Cam", T.wp(1), 180); time.sleep(28); a = T.wp(1); R("scoreboard players set #r3_hold le.reg 1"); print("walker", a, T.pos("Cam")); T.face("Cam", a); time.sleep(6); hud("walker_behind"); R("scoreboard players set #r3_hold le.reg 0")
    if want("light_far", "light_near"):
        R("time set midnight"); R("gamemode spectator Cam"); T.go("Cam", -470.5, -1040.5); T.wait(lambda: any(T.L(k) for k in (1, 2, 3)), 40); a = next(T.L(k) for k in (1, 2, 3) if T.L(k)); shot("light_far", P(-470, -1040, 2.5), a, "midnight"); a = min((T.L(k) for k in (1, 2, 3) if T.L(k)), key=lambda q: math.hypot(q[0] + 470, q[2] + 1040)); d = math.hypot(a[0] + 470, a[2] + 1040); shot("light_near", P(a[0] + (-470 - a[0]) * 16 / d, a[2] + (-1040 - a[2]) * 16 / d, 1.7), a, "midnight", settle=6)
    for k, (dx, dz, up) in {"9": (13, 9, 3), "11": (-7, 7, 4)}.items(): q = M["swords"][k]; shot("sword" + k, P(q["x"] + dx, q["z"] + dz, up), (q["x"] + (0 if k == "9" else 6), (q["y"][0] + q["y"][1]) / 2, q["z"]))
    q = M["swords"]["11"]; shot("sword11_top", (q["x"] + 4.5, 74, q["z"] + 9), (q["x"] + 6, 61, q["z"])); shot("sword9_note", P(-522, -912, 1.6), (-523.5, 80, -915.5))
    R("scoreboard players set #cold_off le.reg 0"); R("gamerule locator_bar true"); R("weather clear"); R("time set noon"); R("gamerule spawn_mobs true")
main()
