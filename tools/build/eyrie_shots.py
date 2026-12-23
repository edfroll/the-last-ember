#!/usr/bin/env python3
"""T-044: the frames of the report (docs/reports/T-044/*.jpg, 1280 wide) from the dev client Cam (server + clients Cam and Cam2 running).
  python3 tools/build/eyrie_shots.py [--out DIR] [filter ...]
Stages: gust = a gust of the bridge right before the frame, ph = phantoms in the mouth (Cam2 at the bowl), bowl0 / bowl3 = the bowl empty / full."""
import json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools")); import rcon as rc
from PIL import Image
a = sys.argv[1:]; OUT = os.path.join(ROOT, "docs/reports/T-044")
if "--out" in a: i = a.index("--out"); OUT = a[i + 1]; del a[i:i + 2]
os.makedirs(OUT, exist_ok=True); R = rc.run; CL = os.path.join(ROOT, "server/client"); M = json.load(open(os.path.join(ROOT, "server/build/r2/eyrie.json")))
BW = M["grotto"]["bowl"]; MB = M["mine"]
S = [   # name, eye, target, time, stage
    ("eyrie_day", (-1004, 143, -434), (-1012, 146, -484), 5000, None), ("eyrie_night", (-1004, 143, -434), (-1012, 146, -484), 16500, None),
    ("bridge_gust", (-1009.5, 143, -443), (-1009.5, 140, -470), 5000, "gust"), ("bridge_down", (-1009.2, 142.7, -454), (-1007, 86, -457), 5500, None), ("bridge_side", (-1000, 136, -446), (-1010, 138, -459), 5000, None),
    ("yard", (-1000, 143.5, -473), (-1020, 143, -484), 5000, None), ("yard_top", (-998, 156, -468), (-1014, 141, -482), 5000, None),
    ("falconer", (-1022.4, 142.7, -484.6), (-1025.5, 142.2, -484.9), 5000, None), ("perch", (-998, 146, -501), (-1006, 141, -493), 5000, None), ("perch_in", (-1005.5, 142.7, -491), (-1005.5, 141, -497), 5000, None),
    ("tower_top", (-1021, 166, -484), (-1025, 164, -488), 5000, None), ("tower_view", (-1020.5, 165.62, -482.4), (-1009.5, 141, -450), 5000, None), ("tower_east", (-1020.9, 165.62, -484.5), (-930, 185, -430), 5000, None),
    ("grotto_empty", (-1006, 101.4, -481.5), (-995, 101, -481.5), 5000, "bowl0"), ("grotto_full", (-1003.2, 101.2, -482.6), (-1000.4, 100, -481.5), 5000, "bowl3"), ("grotto_mouth", (-975, 104, -478), (-1002, 102, -482), 5000, None), ("phantoms", (-1007.5, 101.6, -482.5), (-995, 103, -481.5), 5000, "ph"),
    ("old_stair", (-1010, 118, -462), (-1008, 116, -437), 5000, None), ("chasm_floor", (-1000, 91, -452), (-997, 87, -439), 5000, None), ("hut", (-1015, 143, -433), (-1023, 142.5, -427), 5000, None),
    ("portal", (-934, 76, -349), (-938, 75, -361), 5000, None), ("copper", (-964.5, 74.6, -382.5), (-980, 74, -382.5), 5000, None), ("warning", (-961.5, 74.6, -379), (-961.5, 74, -388), 5000, None), ("infested", (-961.5, 74.6, -399), (-961.5, 74, -412), 5000, None), ("infested_bright", (-961.5, 74.6, -399), (-961.5, 74, -412), 5000, "nv"), ("face", (-956.8, 75.2, -411.2), (-944, 74, -420), 5000, None), ("face_bright", (-956.8, 75.2, -411.2), (-944, 74, -420), 5000, "nv"), ("warning_near", (-961.5, 74.62, -382), (-961.5, 74.4, -387), 5000, None), ("grate", (-994, 88, -434), (-994, 87.5, -440), 5000, None)]
def shoot(n, c, t):
    dx, dy, dz = (t[i] - c[i] for i in range(3)); y, p = round(math.degrees(math.atan2(-dx, dz)), 1), round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1)
    R("gamemode spectator Cam"); R("tp Cam %s %s %s %s %s" % (c[0], c[1] - 1.62, c[2], y, p)); time.sleep(9)
def snap(n):
    d = os.path.join(CL, "shot-done.txt"); os.path.exists(d) and os.remove(d); open(os.path.join(CL, "shot-request.txt"), "w").write(n + " 0 clean\n")
    for _ in range(120):
        if os.path.exists(d): break
        time.sleep(0.25)
    time.sleep(0.5); p = os.path.join(CL, "screenshots", n + ".png")
    if os.path.exists(p): Image.open(p).convert("RGB").resize((1280, 720)).save(os.path.join(OUT, n + ".jpg"), quality=82); os.remove(p); print("  shot", n, flush=True)
def main():
    for c in ("gamerule locator_bar false", "gamerule advance_time false", "weather clear", "gamemode survival Cam2", "effect give Cam2 minecraft:resistance infinite 4 true", "difficulty easy", "tp Cam2 -1009.5 141 -435"): R(c)
    for n, c, t, tm, st in S:
        if a and not any(q in n for q in a): continue
        R("time set %d" % tm); shoot(n, c, t); lv = {"bowl0": "cauldron", "bowl3": "water_cauldron[level=3]"}.get(st)
        if lv: R("scoreboard players set #dr le.ey %d" % (0 if st == "bowl0" else 2)); R("setblock %d %d %d minecraft:%s" % (*BW, lv)); time.sleep(1.5)      # the datapack puts back the level of its own count
        if st == "gust":      # the next gust comes in a second (Cam2 stands on the bridge); the frame during the blow
            R("tp Cam2 -1009.5 141 -456"); time.sleep(1.5)
            for _ in range(400):
                if R("execute if score #g le.ey matches 1..").strip().startswith("Test passed"): break
                time.sleep(0.05)
            time.sleep(1.0)
        if st == "ph":
            R("tp Cam2 -1002.5 100 -481.5"); time.sleep(2); R("scoreboard players set #dr le.ey 1"); R("scoreboard players set #dt le.ey 19"); time.sleep(3.2)
        if st == "nv": R("effect give Cam minecraft:night_vision 60 0 true"); time.sleep(1.5)      # for the report only: these places are dark
        snap(n)
        if st == "nv": R("effect clear Cam minecraft:night_vision")
        if st == "gust": R("tp Cam2 -1009.5 141 -435")
        if st in ("ph", "bowl3"): R("function last_ember:eyrie/reset"); R("tp Cam2 -1009.5 141 -435"); R("kill @e[type=minecraft:phantom,tag=le.eyph]")
    R("gamerule locator_bar true"); R("time set noon")
if __name__ == "__main__": main()
