#!/usr/bin/env python3
"""T-042: the frames of the report (docs/reports/T-042/*.jpg, 1280 wide) from the dev client Cam (server + client running).
  python3 tools/build/valley_shots.py [--out DIR] [filter ...]
The rockfall in motion and the faded vale are staged by the functions of the datapack and put back afterwards."""
import json, math, os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools")); import rcon as rc
from PIL import Image
a = sys.argv[1:]; OUT = os.path.join(ROOT, "docs/reports/T-042")
if "--out" in a: i = a.index("--out"); OUT = a[i + 1]; del a[i:i + 2]
os.makedirs(OUT, exist_ok=True); R = rc.run; CL = os.path.join(ROOT, "server/client"); M = json.load(open(os.path.join(ROOT, "server/build/r2/valley.json")))
S = [   # name, eye, target, time, stage
    ("rockfall_quiet", (-713.5, 87.5, -95.5), (-731, 95, -97), 5000, None), ("rockfall_running", (-713.5, 87.5, -95.5), (-731, 95, -97), 5000, "rock1"),
    ("rockfall2_quiet", (-737.5, 105, -84), (-750, 110, -87), 5000, None), ("niche", (-727, 93.5, -94.5), (-725.0, 90, -99), 5000, None),
    ("outpost_east_day", (-748.5, 114.5, -82), (-770, 127, -80), 3500, None), ("outpost_east_night", (-748.5, 114.5, -82), (-770, 127, -80), 14500, "bones"), ("outpost_west", (-790.5, 111, -79.5), (-770, 127, -80), 9500, None),
    ("outpost_far", (-735, 128, -62), (-770, 128, -80), 3500, None),
    ("arch_view", (-764.5, 119.9, -79.5), (-915, 78, -90), 5000, None), ("tower_view", (-771.68, 139.62, -75.5), (-915, 82, -75), 5000, None), ("tower_inside", (-768, 119, -75.2), (-771.5, 124, -72), 5000, None), ("ruin_top", (-769.5, 128.7, -81.5), (-770.5, 131, -88), 5000, None),
    ("outpost_from_vale", (-835, 98, -80), (-770, 130, -80), 9500, None), ("sword_road", (-732.5, 98.6, -90.5), (-760, 140, -95), 5000, None), ("sword_note", (-759.5, 117.6, -79), (-760, 124, -92), 5000, None),
    ("valley_from_saddle", (-786.5, 113, -79.5), (-915, 80, -75), 5000, None), ("valley_faded", (-786.5, 113, -79.5), (-915, 80, -75), 5000, "fade"),
    ("sanctuary_water", (-900.5, 79.5, -98.5), (-915, 86, -60), 5000, None), ("sanctuary_south", (-905.5, 84.5, -42), (-915, 88, -59), 5000, None), ("sanctuary_inside", (-915, 82.8, -53.3), (-915, 84, -68), 5000, None), ("sanctuary_dome", (-920, 82.8, -56), (-908, 92, -60), 5000, None),
    ("pier", (-923, 80, -84), (-912, 78, -74), 5000, None), ("font", (-912.2, 83.8, -55.6), (-915, 81, -59.3), 5000, None), ("font_night", (-912.2, 83.8, -55.6), (-915, 81, -59.3), 18000, None), ("keeper", (-913.6, 82.7, -56.2), (-909.8, 82, -57.6), 5000, None),
    ("rotunda_faded", (-905.5, 84.5, -42), (-915, 88, -59), 5000, "fade"),
    ("meadow", (-880, 84, -45), (-915, 82, -85), 5000, None), ("brook", (M["brooks"][0]["probe"][0] + 5, M["brooks"][0]["probe"][1] + 4, M["brooks"][0]["probe"][2] - 6), M["brooks"][0]["cells"][1], 5000, None), ("sheep", (-878, 84, -104), (-866, 81, -112), 5000, None), ("vale_top", (-915, 175, -10), (-915, 80, -85), 5000, None),
    ("edge_ground", (-800, 92, -345), (-790, 80, -392), 5000, None), ("edge_top", (-790, 190, -330), (-790, 75, -385), 5000, None)]
def shoot(n, c, t):
    dx, dy, dz = (t[i] - c[i] for i in range(3)); s = dict(name=n, x=c[0], y=c[1] - 1.62, z=c[2], yaw=round(math.degrees(math.atan2(-dx, dz)), 1), pitch=round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1), settle=9)
    R("gamemode spectator Cam"); R("tp Cam %s %s %s %s %s" % (s["x"], s["y"], s["z"], s["yaw"], s["pitch"])); time.sleep(s["settle"]); return s
def snap(n):
    d = os.path.join(CL, "shot-done.txt"); os.path.exists(d) and os.remove(d); open(os.path.join(CL, "shot-request.txt"), "w").write(n + " 0 clean\n")
    for _ in range(120):
        if os.path.exists(d): break
        time.sleep(0.25)
    time.sleep(0.5); p = os.path.join(CL, "screenshots", n + ".png")
    if os.path.exists(p): Image.open(p).convert("RGB").resize((1280, 720)).save(os.path.join(OUT, n + ".jpg"), quality=82); os.remove(p); print("  shot", n, flush=True)
def main():
    for c in ("gamerule locator_bar false", "gamerule advance_time false", "weather clear", "gamemode survival Cam2", "effect give Cam2 minecraft:resistance infinite 4 true", "difficulty easy", "tp Cam2 -905.5 81 -40.5"): R(c)
    for n, c, t, tm, st in S:
        if a and not any(q in n for q in a): continue
        R("time set %d" % tm); shoot(n, c, t)
        if st == "fade": R("function last_ember:valley/fade"); time.sleep(6)
        if st == "bones":
            R("tp Cam2 -735.5 104 -86.5"); time.sleep(5); shoot(n, c, t); R("tp Cam2 -905.5 81 -40.5")
        if st and st.startswith("rock"): R("scoreboard players set #rc%s le.vl 0" % st[-1]); R("function last_ember:valley/gen/rock_start_" + st[-1]); time.sleep(2.6)
        snap(n)
        if st == "fade": R("function last_ember:valley/unfade"); time.sleep(3)
    R("gamerule locator_bar true"); R("time set noon")
if __name__ == "__main__": main()
