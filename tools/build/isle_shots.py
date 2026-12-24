#!/usr/bin/env python3
"""T-047: the frames of the report (docs/reports/T-047/*.jpg, 1280 wide) from the dev client Cam (server + clients Cam and Cam2 running).
  python3 tools/build/isle_shots.py [--out DIR] [filter ...]
Stages: fade = the heads of the gods look away, nv = night vision (for the report only), dive = water breathing and a game mode in which the
water is seen as a player sees it, sleep / fight / dark / won = the states of the keeper of the hall (Cam2 stands in the hall), fps = printed too."""
import json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools")); import rcon as rc
from PIL import Image
a = sys.argv[1:]; OUT = os.path.join(ROOT, "docs/reports/T-047")
if "--out" in a: i = a.index("--out"); OUT = a[i + 1]; del a[i:i + 2]
os.makedirs(OUT, exist_ok=True); R = rc.run; CL = os.path.join(ROOT, "server/client"); DAY, NIGHT = 5000, 16500
S = [   # name, eye, target, time, stage
    ("isle_pier", (-1279, 65.6, 148), (-1400, 80, -20), DAY, None), ("isle_sea", (-1340, 64.5, 100), (-1405, 80, -30), DAY, None), ("isle_boat", (-1340, 63.6, 20), (-1400, 80, -30), DAY, None), ("isle_mist", (-1356, 63.6, -10), (-1368, 66, -34), DAY, None),
    ("dock", (-1366.5, 65.7, -34), (-1366.5, 63, -16), DAY, None), ("dock_boat", (-1357, 64.5, -18), (-1368, 66, -34), DAY, None), ("wreck", (-1364.2, 65.7, -31), (-1361, 59, -31), DAY, None), ("oars", (-1360.4, 62.0, -33.0), (-1360.5, 60, -30.5), DAY, None), ("bonfire18", (-1366, 65.7, -35), (-1366, 65, -42), DAY, None),
    ("trail", (-1371, 66, -47), (-1378, 74, -62), DAY, None), ("trail_up", (-1396, 97, -62), (-1404, 104, -58), DAY, None), ("pines", (-1386, 101, -52), (-1412, 94, -36), DAY, None),
    ("gods_west", (-1424, 63.6, 24), (-1426, 65, 8), DAY, None), ("gods_east", (-1396, 63.6, 16), (-1400, 65, 2), DAY, None), ("gods_both", (-1408, 66, 22), (-1414, 65, 4), DAY, None), ("gods_faded", (-1408, 66, 22), (-1414, 65, 4), DAY, "fade"), ("gods_west_faded", (-1424, 63.6, 24), (-1426, 65, 8), DAY, "fade"),
    ("chapel", (-1407, 103.6, -52), (-1407, 105, -67), DAY, None), ("fresco", (-1407, 103.6, -60), (-1407, 105, -68), DAY, None), ("chapel_out", (-1396, 104, -48), (-1408, 103, -58), DAY, None),
    ("well_top", (-1406, 107, -52), (-1411, 98, -47.5), DAY, None), ("well_down", (-1411, 104, -48.4), (-1411, 60, -47.9), DAY, None), ("well_bottom", (-1413.5, 42.6, -50.5), (-1410, 48, -46), DAY, None), ("passage", (-1411, 42.6, -42), (-1411, 42, 6), DAY, None), ("pool", (-1411, 42.6, 2.5), (-1411, 41, 9), DAY, None),
    ("facade", (-1411, 44, 14 + 6), (-1411, 46, 31), DAY, "dive"), ("facade_wide", (-1411, 52, 12), (-1411, 47, 32), DAY, "divefps"), ("facade_side", (-1396, 47, 14), (-1412, 47, 32), DAY, "dive"), ("roof", (-1398, 61, 36), (-1413, 52, 60), DAY, "dive"),
    ("way", (-1386.5, 41.9, 51), (-1386.5, 41.4, 62), DAY, "guard"), ("way_light", (-1411, 41.6, 37), (-1396, 41.5, 36), DAY, "dive"), ("pocket1", (-1408.6, 47.6, 33.6), (-1413, 46.5, 37), DAY, None), ("pocket2", (-1392.4, 47.6, 57.6), (-1395, 46.6, 62.5), DAY, None), ("pocket3", (-1409, 47.6, 74), (-1411, 47, 79), DAY, None), ("pocket_from", (-1411, 41.6, 40), (-1411, 45, 34), DAY, "dive"),
    ("hall", (-1401.2, 47, 56.4), (-1421, 45.5, 60.5), DAY, "dive"), ("hall_sleep", (-1411, 44.5, 62.5), (-1420.4, 50, 60), DAY, "dive"), ("hall_up", (-1411.5, 41.6, 61), (-1411, 55, 57), DAY, "dive"), ("fight", (-1412.4, 43.4, 49.6), (-1411.2, 43, 61), DAY, "fight"), ("dark", (-1412.4, 43.4, 49.6), (-1411.2, 43, 61), DAY, "dark"), ("throne", (-1413.5, 43.2, 62), (-1421, 42.6, 59.5), DAY, "won"), ("gold", (-1425, 42, 61), (-1430, 40, 58), DAY, "won")]
def shoot(n, c, t):
    dx, dy, dz = (t[i] - c[i] for i in range(3)); y, p = round(math.degrees(math.atan2(-dx, dz)), 1), round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1)
    R("gamemode spectator Cam"); R("tp Cam %s %s %s %s %s" % (c[0], c[1] - 1.62, c[2], y, p)); time.sleep(6)
def ask(t):
    d = os.path.join(CL, "shot-done.txt"); os.path.exists(d) and os.remove(d); open(os.path.join(CL, "shot-request.txt"), "w").write(t + "\n")
    for _ in range(120):
        if os.path.exists(d): return open(d).read()
        time.sleep(0.25)
def snap(n):
    ask(n + " 0 clean"); time.sleep(0.5); p = os.path.join(CL, "screenshots", n + ".png")
    if os.path.exists(p): Image.open(p).convert("RGB").resize((1280, 720)).save(os.path.join(OUT, n + ".jpg"), quality=82); os.remove(p); print("  shot", n, flush=True)
FADED = None
def stage(s):
    global FADED
    if (s == "fade") != FADED:
        FADED = s == "fade"; R("function last_ember:isle/%s" % ("fade" if FADED else "unfade")); time.sleep(3)
        for _ in (1, 2): R("execute as Cam at @s run function last_ember:isle/gen/heads"); time.sleep(1)
    if s in ("fight", "dark", "won"):
        R("function last_ember:isle/reset"); time.sleep(3); R("gamemode adventure Cam2"); R("effect give Cam2 minecraft:water_breathing infinite 0 true"); R("effect give Cam2 minecraft:resistance infinite 4 true"); R("tp Cam2 -1413 40 53.5 -20 0"); time.sleep(5); s != "won" and hold()
        if s == "dark": R("scoreboard players set #half le.is 0"); R("execute as @e[type=elder_guardian,tag=le.is_boss] run function last_ember:isle/boss_half"); time.sleep(2)
        if s == "won": R("function last_ember:isle/boss_win"); time.sleep(5)
    elif s in ("dive", "guard"): R("gamemode adventure Cam2"); R("effect give Cam2 minecraft:resistance infinite 4 true"); R("effect give Cam2 minecraft:water_breathing infinite 0 true"); R("tp Cam2 -1412 46 34"); time.sleep(4)                    # somebody alive at the temple: its people are there
def hold(): R("execute as @e[type=elder_guardian,tag=le.is_boss] run attribute @s minecraft:movement_speed base set 0"); R("tp @e[type=elder_guardian,tag=le.is_boss] -1411.2 42.5 60.5 170 0")
def main():
    for c in ("gamerule locator_bar false", "gamerule advance_time false", "weather clear", "clear Cam2", "difficulty easy", "effect give Cam minecraft:conduit_power 1 0 true"): R(c)
    last = time.time(); R("gamemode spectator Cam"); time.sleep(1)
    for n, c, t, tm, st in S:
        if a and not any(q in n for q in a): continue
        R("time set %d" % tm); stage(st); shoot(n, c, t)
        if st and st.endswith("fps"): v = []; [(v.append((ask("!fps") or "").strip()), time.sleep(1)) for _ in range(6)]; print("  fps", n, v, flush=True)
        time.sleep(max(0, 12.5 - (time.time() - last))); (st in ("fight", "dark")) and (hold(), time.sleep(1.5)); st == "guard" and (R("execute positioned -1386 41 60 as @e[type=guardian,distance=..14,limit=1,sort=nearest] run tp @s -1386.6 41.2 57 150 0"), time.sleep(0.6)); snap(n); last = time.time()
        if st in ("fight", "dark", "won"): R("tp Cam2 -1366 64 -36"); R("function last_ember:isle/reset")
    R("function last_ember:isle/unfade"); R("gamerule locator_bar true"); R("time set noon")
if __name__ == "__main__": main()
