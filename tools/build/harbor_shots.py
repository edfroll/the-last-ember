#!/usr/bin/env python3
"""T-045: the frames of the report (docs/reports/T-045/*.jpg, 1280 wide) from the dev client Cam (server + clients Cam and Cam2 running).
  python3 tools/build/harbor_shots.py [--out DIR] [filter ...]
Stages: lit = the lighthouse burns, fade = Р2 is faded (region/gen/fade_r2), low = the chains are off and the anchor sits on the floor, nv = night vision
(for the report only: the place is dark), nvl = both, fps = the frames per second are printed as well."""
import json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools")); import rcon as rc
from PIL import Image
a = sys.argv[1:]; OUT = os.path.join(ROOT, "docs/reports/T-045")
if "--out" in a: i = a.index("--out"); OUT = a[i + 1]; del a[i:i + 2]
os.makedirs(OUT, exist_ok=True); R = rc.run; CL = os.path.join(ROOT, "server/client"); M = json.load(open(os.path.join(ROOT, "server/build/r2/harbor.json"), encoding="utf-8"))
C, DAY, NIGHT = (-1304, 95, 163), 5000, 16500
S = [   # name, eye, target, time, stage
    ("road_day", (-1192, 81, 160.5), (-1262, 66, 160), DAY, None), ("road_night", (-1192, 81, 160.5), (-1262, 66, 160), NIGHT, None),
    ("bonfire17", (-1220.5, 85.7, 191), (-1304, 88, 163), DAY, "fps"), ("bonfire17_night", (-1220.5, 85.7, 191), (-1304, 88, 163), NIGHT, None),
    ("colossus_below", (-1272, 63.8, 160), (-1304, 96, 163), DAY, None), ("colossus_sea", (-1345, 70, 170), (-1304, 92, 163), DAY, None), ("colossus_under", (-1296, 63.8, 162), (-1312, 90, 164), DAY, None),
    ("quay", (-1248, 65.7, 188), (-1254, 67, 150), DAY, "fps"), ("quay_north", (-1248.5, 65.7, 148), (-1252, 67, 185), DAY, None), ("quay_colossus", (-1247.5, 65.7, 166), (-1304, 86, 163), DAY, None), ("pier", (-1250, 65.7, 148), (-1280, 64, 148), DAY, None),
    ("warehouses_night", (-1270, 68, 168), (-1244, 67, 164), NIGHT, None), ("warehouse_lights", (-1272, 65.6, 168), (-1262, 66, 158), NIGHT, None), ("town_above", (-1290, 100, 150), (-1215, 70, 165), DAY, None), ("town_street", (-1214, 77.7, 158), (-1214, 78, 140), DAY, None), ("street_down", (-1216, 77.7, 150.5), (-1244, 64, 150.5), DAY, None),
    ("anchor_before", (-1240.8, 56.5, 160), (-1232, 57.5, 164), DAY, None), ("anchor_before_bright", (-1240.8, 56.5, 160), (-1232, 57.5, 164), DAY, "nv"), ("anchor_after", (-1240.8, 56.5, 160), (-1232, 56.5, 164), DAY, "low"), ("anchor_after_bright", (-1240.8, 56.5, 160), (-1232, 56.5, 164), DAY, "nvl"), ("anchor_hole", (-1237.6, 66.4, 166.4), (-1233.6, 59.5, 163), DAY, None),
    ("slit_boat", (-1264, 63.9, 142.5), (-1256, 64.5, 142.5), DAY, None), ("slit_night", (-1264, 63.9, 142.5), (-1256, 64.5, 142.5), NIGHT, None), ("channel_mouth", (-1264, 60.6, 142), (-1254, 60.6, 142), DAY, None), ("grotto", (-1236.6, 64.62, 142.6), (-1229, 64, 138), DAY, None), ("fisher", (-1232.2, 64.62, 139.4), (-1228.7, 63.9, 137.6), DAY, None),
    ("light_quay", (-1247.5, 65.7, 150), (-1292.5, 102, 117.5), NIGHT, "lit"), ("light_upper", (-1219.5, 87.1, 117.5), (-1292.5, 102, 117.5), NIGHT, "lit"), ("light_near", (-1280, 86, 128), (-1292.5, 101, 117.5), NIGHT, "lit"), ("lighthouse", (-1276, 84, 126), (-1293, 90, 117), DAY, None), ("keeper", (-1290.2, 78.7, 118.8), (-1294, 77.5, 116), DAY, None),
    ("ships", (-1270, 69, 176), (-1284, 63, 186), DAY, None), ("hatch", (-1280.5, 66, 174), (-1283, 62, 178.5), DAY, None), ("hold", (-1283, 60, 175), (-1284, 58.5, 186), DAY, "nv"),
    ("chapel", (-1209.5, 85.6, 192.8), (-1202, 85.6, 193), DAY, None), ("chapel_out", (-1223, 87, 188), (-1206, 87, 193), DAY, None), ("office", (-1240.8, 65.7, 177.5), (-1237.5, 64.6, 180.5), DAY, None),
    ("sword", (-1291, 80, 126), (-1303, 85, 118), DAY, None), ("fallen_town", (-1247.5, 65.7, 166), (-1318, 66, 163), DAY, "fade"), ("fallen_bonfire", (-1220.5, 85.7, 191), (-1310, 66, 163), DAY, "fade"), ("fallen_near", (-1296, 78, 146), (-1325, 62, 163), DAY, "fade"),
    ("sword_note", (-1300.4, 79.62, 124.6), (-1299.5, 78.2, 121.5), DAY, None), ("faded_quay", (-1248.5, 65.7, 148), (-1252, 67, 185), DAY, "fade"), ("faded_night", (-1247.5, 65.7, 172), (-1300, 66, 163), NIGHT, "fade")]
def shoot(n, c, t):
    dx, dy, dz = (t[i] - c[i] for i in range(3)); y, p = round(math.degrees(math.atan2(-dx, dz)), 1), round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1)
    R("gamemode spectator Cam"); R("tp Cam %s %s %s %s %s" % (c[0], c[1] - 1.62, c[2], y, p)); time.sleep(9)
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
    if (s == "fade") != FADED: FADED = s == "fade"; R("function last_ember:region/gen/%s_r2" % ("fade" if FADED else "unfade")); time.sleep(12)      # with the biome
    R("scoreboard players set #lit le.hb %d" % (s == "lit"))
    if s == "lit": R("execute store result score #litn le.hb run time query time"); R("scoreboard players operation #litn le.hb /= #24000 le.hb")
    if s in ("low", "nvl"): [R("scoreboard players set #c%d le.hb 0" % i) for i in (1, 2, 3, 4)]; [R("scoreboard players set #d%d le.hb 2" % i) for i in (1, 2, 3, 4)]; R("function last_ember:harbor/gen/anchor"); R("function last_ember:harbor/gen/fall")
    elif s: pass
def main():
    # Cam2 stands on the upper floor of the middle warehouse: the cycles of the Harbor run only for somebody who is not a spectator
    for c in ("gamerule locator_bar false", "gamerule advance_time false", "weather clear", "gamemode survival Cam2", "clear Cam2", "effect give Cam2 minecraft:resistance infinite 4 true", "effect give Cam2 minecraft:saturation infinite 0 true", "difficulty easy", "function last_ember:harbor/reset", "tp Cam2 -1241.5 64 162.5 90 0"): R(c)
    last = 0
    for n, c, t, tm, st in S:
        if a and not any(q in n for q in a): continue
        R("time set %d" % tm); stage(st); shoot(n, c, t)
        if n in ("fisher", "grotto"): R("gamemode adventure Cam"); R("effect give Cam minecraft:resistance 30 4 true")      # a spectator sees the invisible villager in him as a ghost
        if st in ("nv", "nvl"): R("effect give Cam minecraft:night_vision 60 0 true"); time.sleep(1.5)
        if st == "fps": v = []; [(v.append((ask("!fps") or "").strip()), time.sleep(1)) for _ in range(6)]; print("  fps", n, v, flush=True)
        time.sleep(max(0, 12.5 - (time.time() - last))); snap(n); last = time.time(); R("gamemode spectator Cam")
        if st in ("nv", "nvl"): R("effect clear Cam minecraft:night_vision")
        if st in ("low", "nvl"): R("function last_ember:harbor/reset"); time.sleep(5)
    stage(None); R("function last_ember:harbor/reset"); R("gamerule locator_bar true"); R("time set noon")
if __name__ == "__main__": main()
