#!/usr/bin/env python3
"""T-054 frames of the frame of Р3 (server + client Cam) -> docs/reports/T-054/*.jpg; `top`: the whole region from above, the heights of the
built world (after.bin, offline). The camera stands on the ground of the point (a spectator, the height over it is given).
Usage: python3 tools/build/r3_shots.py [top] [quick] [filter...]     quick: small frames without the second take -> server/build/r3/quick/"""
import json, math, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools/build")]; import rcon as rc; from scanio import Scan
OUT = os.path.join(ROOT, "docs/reports/T-054"); os.makedirs(OUT, exist_ok=True); AF = os.path.join(ROOT, "server/build/r3/after.bin"); arg = [a for a in sys.argv[1:] if a != "quick"]; QUICK = "quick" in sys.argv
def jpg(p): subprocess.run(["convert", p, "-resize", "1600x>", "-quality", "82", p[:-4] + ".jpg"], check=True); os.remove(p)
if not arg or "top" in arg:
    p = os.path.join(OUT, "r3_top.png"); subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/r1_render.py"), AF, p, "-1600", "-1600", "1599", "-641"], check=True); jpg(p)
    if arg == ["top"]: sys.exit()
S = Scan(AF); M = json.load(open(os.path.join(ROOT, "server/build/r3/r3.json"))); B = {b[0]: b[2:5] for b in M["bonfires"]}
def top(x, z): i = S.ix(int(x // 1), int(z // 1)); return max(int(S.ground[i]), int(S.water[i]))
def P(x, z, up): return (x + 0.5, top(x, z) + 1 + up, z + 0.5)              # up: the eyes over the ground (1.6: a man)
def gorge(z): return min(M["gorge"], key=lambda q: abs(q[1] - z))[0]
mk = [m for m in M["markers"] if m["trail"] == "27_28"]; g1, g2 = gorge(-975), gorge(-1110); pk = M["polynyas"]["P2"]
# name, camera, target, time, weather
SHOTS = [("main_north", P(-560, -897, 1.6), (-550, 78, -960), "noon", "clear"), ("main_wall", P(-556, -925, 1.6), (-566, 92, -885), "noon", "clear"), ("main_door", P(-572, -903, 1.6), (-573.5, 81, -889), "noon", "clear"),
         ("markers_fog", P(mk[1]["x"] - 5, mk[1]["z"] + 2, 1.6), (mk[2]["x"], mk[2]["y"] + 2, mk[2]["z"]), "noon", "clear"), ("river_bank", P(-255, -976, 2), (-225, 62, -962), "noon", "clear"), ("crossing", P(-240, -994, 2.2), (-226, 62, -975), "noon", "clear"),
         ("rime_far", P(-140, -1005, 9), (-250, 108, -1080), "noon", "clear"), ("gorge_mouth", P(238, -938, 3), (int(gorge(-985)), 100, -985), "noon", "clear"), ("gorge_middle", P(int(g2), -1095, 1.8), (gorge(-1140), 96, -1140), "noon", "clear"), ("gorge_end", P(int(gorge(-1225)), -1220, 1.8), (322, 104, -1252), "noon", "clear"),
         ("causeway", P(M["causeway"][20][0], M["causeway"][20][1], 1.8), (M["causeway"][-1][0], 145, M["causeway"][-1][1]), "noon", "clear"), ("plateau", P(576, -1296, 2.5), (640, 165, -1310), "noon", "clear"), ("plateau_view", P(574, -1282, 2.5), (500, 120, -1230), "noon", "clear"),
         ("glacier_edge", P(-60, -1326, 3), (-60, 130, -1385), "noon", "clear"), ("glacier_top", P(-70, -1440, 4), (-20, 165, -1475), "noon", "clear"), ("tower_pillar", P(-778, -1196, 4), (-820, 125, -1240), "noon", "clear"), ("edge_hummocks", P(-1420, -1300, 3), (-1485, 72, -1310), "noon", "clear"),
         ("sea_ice", P(-1300, -1400, 14), (-1380, 62, -1440), "noon", "clear"), ("forest", P(-300, -930, 1.8), (-270, 78, -955), "noon", "clear"), ("hermit_lake", P(-1000, -1010, 8), (-1050, 62, -1050), "noon", "clear"), ("fort", P(-955, -1318, 3), (-960, 95, -1380), "noon", "clear"), ("east_ridge", P(860, -960, 12), (900, 190, -880), "noon", "clear"), ("east_seam", P(751, -960, 12), (751, 230, -880), "noon", "clear"),
         ("frozen_field", P(-470, -1020, 4), (-470, 66, -1090), "noon", "clear"), ("night", P(-575, -925, 2.5), (-558, 80, -903), "midnight", "clear"), ("snowfall", P(-548, -921, 1.8), (-560, 81, -903), "noon", "rain"), ("snowfall_trail", P(mk[0]["x"] - 6, mk[0]["z"] + 2, 1.6), (mk[1]["x"], mk[1]["y"] + 2, mk[1]["z"]), "noon", "rain")]
# after the review: the Wall and the pillar of the Tower at the end of the sight under the pale sky, by day, in a snowfall, by night; from a marker to the next one, the eyes of a walker
SHOTS += [(n + e, c, t, tm, w) for n, c, t in (("wall_far", P(-300, -1005, 2), (-380, 120, -870)), ("tower_far", P(-700, -1130, 12), (-820, 125, -1240))) for e, tm, w in (("", "noon", "clear"), ("_snowfall", "noon", "rain"), ("_night", "midnight", "clear"))]
for tid, x0 in (("25_26", -396), ("26_27", -208), ("27_28", 204)):
    ch = M["looks"][tid]; i = next(k for k, m in enumerate(ch) if m[2][0] == x0); (e, y, _), b = ch[i], ch[i + 1][2]; SHOTS.append(("look_" + tid, (e[0] + 0.5, y + 1.62, e[1] + 0.5), (b[0] + 0.5, b[1] + 4.6, b[2] + 0.5), "noon", "clear"))
rc.run("gamerule locator_bar false"); rc.run("gamerule advance_time false"); q = {}
def tree(x, z): i = S.ix(int(x // 1), int(z // 1)); return int(S.top[i]) if S.top[i] > S.ground[i] + 2 and S.top[i] > S.water[i] + 2 else -999
def clear(c, t):
    """the camera out of the trees: the nearest point (at most 14) with no crown within 2 and none on the first 16 blocks of the line of sight"""
    up = c[1] - top(c[0], c[2])
    for r in range(15):
        for dx, dz in sorted({(a, b) for a in range(-r, r + 1) for b in range(-r, r + 1) if max(abs(a), abs(b)) == r}, key=lambda q: abs(q[0]) + abs(q[1])):
            x, z = c[0] + dx, c[2] + dz; y = top(x, z) + up; L = math.hypot(t[0] - x, t[2] - z) or 1
            if any(tree(x + a, z + b) > 0 for a in range(-2, 3) for b in range(-2, 3)): continue
            if any(tree(x + (t[0] - x) / L * k + b, z + (t[2] - z) / L * k + b) > y + (t[1] - y) / L * k - 1 for k in range(2, int(min(16, L - 2))) for b in (-1, 0, 1)): continue
            return (x, y, z)
    return c
for n, c, t, tm, w in SHOTS:
    if not n.startswith(("main", "gorge", "night", "snowfall", "wall_far", "tower_far", "look_")): c = clear(c, t)
    if arg and not any(a in n for a in arg): continue
    dx, dy, dz = (t[i] - c[i] for i in range(3)); s = dict(name=n, x=c[0], y=c[1] - 1.62, z=c[2], yaw=round(math.degrees(math.atan2(-dx, dz)), 1), pitch=round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1), settle=20)
    if QUICK: s["settle"] = 9; q.setdefault((tm, w), []).append(s); continue
    f = os.path.join(ROOT, "server/build/r3/shot.json"); json.dump({"time": tm, "weather": w, "shots": [s]}, open(f, "w"))
    subprocess.run([sys.executable, os.path.join(ROOT, "tools/screenshot.py"), f, "--out", OUT, "--double"], check=False); p = os.path.join(OUT, n + ".png"); os.path.exists(p) and jpg(p)
for (tm, w), ss in q.items():
    f = os.path.join(ROOT, "server/build/r3/shot.json"); json.dump({"time": tm, "weather": w, "shots": ss}, open(f, "w")); subprocess.run([sys.executable, os.path.join(ROOT, "tools/screenshot.py"), f, "--out", os.path.join(ROOT, "server/build/r3/quick")], check=False)
rc.run("gamerule locator_bar true"); rc.run("weather clear")
