#!/usr/bin/env python3
"""T-041 frames of Р2 (server + client Cam) -> docs/reports/T-041/*.jpg; `top`: the whole region from above, the heights of the built world (after.bin, offline)
Usage: python3 tools/build/r2_shots.py [top] [filter...]"""
import json, math, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools")); import rcon as rc
OUT = os.path.join(ROOT, "docs/reports/T-041"); os.makedirs(OUT, exist_ok=True); AF = os.path.join(ROOT, "server/build/r2/after.bin"); arg = sys.argv[1:]
def jpg(p): subprocess.run(["convert", p, "-resize", "1600x>", "-quality", "82", p[:-4] + ".jpg"], check=True); os.remove(p)
if not arg or "top" in arg:
    p = os.path.join(OUT, "r2_top.png"); subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/r1_render.py"), AF, p, "-1600", "-672", "-600", "751"], check=True); jpg(p)
    if arg == ["top"]: sys.exit()
SHOTS = [("bonfire12_mountain", (-697.5, 78, -121.5), (-800, 135, -95), "noon"), ("saddle_valley_lake", (-775.5, 124, -79.5), (-915, 82, -95), "noon"), ("coast_cliff_from_water", (-1285.5, 66, -95.5), (-1225, 74, -140), "noon"),
         ("coast_north_from_water", (-1290.5, 80, -330.5), (-1150, 130, -430), "noon"), ("isle_from_coast", (-1206.5, 80, -20.5), (-1420, 72, -60), "noon"), ("eyrie_gorge", (-975.5, 101, -399.5), (-1050, 112, -404), "noon"),
         ("eyrie_chasm", (-1000.5, 146, -428.5), (-1012, 118, -470), "noon"), ("watch_gorge_south", (-880.5, 90, -575.5), (-880, 115, -620), "noon"), ("rift_fjord", (-1000.5, 84, 640.5), (-1200, 60, 652), "noon"),
         ("rift_sill_dry", (-790.5, 70, 648.5), (-845, 30, 650), "noon"), ("harbor_shore", (-1195.5, 84, 190.5), (-1260, 62, 140), "noon"), ("overview_from_sea", (-1330.5, 190, 60.5), (-1000, 110, -100), "noon"),
         ("saddle_valley_lake_night", (-775.5, 124, -79.5), (-915, 82, -95), "midnight")]
rc.run("gamerule locator_bar false"); rc.run("gamerule advance_time false")
for n, c, t, tm in SHOTS:
    if arg and not any(a in n for a in arg): continue
    dx, dy, dz = (t[i] - c[i] for i in range(3)); s = dict(name=n, x=c[0], y=c[1], z=c[2], yaw=round(math.degrees(math.atan2(-dx, dz)), 1), pitch=round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1), settle=22)
    f = os.path.join(ROOT, "server/build/r2/shot.json"); json.dump({"time": tm, "weather": "clear", "shots": [s]}, open(f, "w"))
    subprocess.run([sys.executable, os.path.join(ROOT, "tools/screenshot.py"), f, "--out", OUT, "--double"], check=False); p = os.path.join(OUT, n + ".png"); os.path.exists(p) and jpg(p)
rc.run("gamerule locator_bar true")
