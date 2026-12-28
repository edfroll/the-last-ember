#!/usr/bin/env python3
"""T-056: the frames of the report (docs/reports/T-056/*.jpg, 1280 wide) of the road and of the Black Post from the dev client Cam; Cam2 stands in the yard (the
people are put and turn their heads only for somebody who is not a spectator). wall_shots.py takes the helpers from here.
  python3 tools/build/post_shots.py [--out DIR] [road post houses night fade]"""
import importlib.util, json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools"))
sp = importlib.util.spec_from_file_location("tpo", os.path.join(ROOT, "tools/test_post.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
from PIL import Image
ARGS = sys.argv[1:]; OUT = os.path.join(ROOT, "docs/reports/T-056")
if "--out" in ARGS: i = ARGS.index("--out"); OUT = ARGS[i + 1]; del ARGS[i:i + 2]
os.makedirs(OUT, exist_ok=True); R = T.R; CL = os.path.join(ROOT, "server/client"); LAST = [0.0]
def turn(eye, t): dx, dy, dz = (t[i] - eye[i] for i in range(3)); return round(math.degrees(math.atan2(-dx, dz)), 1), round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1)
def cam(eye, t, wait=7): R("gamemode spectator Cam"); R("tp Cam %s %s %s %s %s" % (eye[0], round(eye[1] - 1.62, 3), eye[2], *turn(eye, t))); time.sleep(wait)
def snap(n):
    time.sleep(max(0, 12.5 - (time.time() - LAST[0]))); d = os.path.join(CL, "shot-done.txt"); os.path.exists(d) and os.remove(d); open(os.path.join(CL, "shot-request.txt"), "w").write(n + " 0 clean\n")
    for _ in range(120):
        if os.path.exists(d): break
        time.sleep(0.25)
    LAST[0] = time.time(); time.sleep(0.5); p = os.path.join(CL, "screenshots", n + ".png")
    if os.path.exists(p): Image.open(p).convert("RGB").resize((1280, 720)).save(os.path.join(OUT, n + ".jpg"), quality=82); os.remove(p); print("  shot", n, flush=True)
    else: print("  NO frame", n, flush=True)
def see(n, eye, t, wait=7): cam(eye, t, wait); snap(n)
def run(parts, G):
    T.stage(); T.fresh(1); R("gamerule locator_bar false"); R("gamerule send_command_feedback false"); R("time set 5000"); T.tpp("Cam2", *T.YARD); time.sleep(3)
    try:
        for k in ARGS or parts.split(): G["s_" + k]()
    finally: R("tick unfreeze"); R("function last_ember:post/unfade"); T.fresh(1); R("gamerule locator_bar true"); R("gamerule send_command_feedback true"); R("time set 6000")

def s_road():
    see("road_1_cut", (-878.5, 91.5, -653.5), (-875, 90.5, -666), 12); see("road_2_cart", (-806.5, 79.5, -699.5), (-816, 77.6, -692)); see("road_3_mounds", (-690.5, 80, -767.5), (-664, 77.5, -757)); see("post_from_road_day", (-634.5, 80.6, -752.5), (-575, 96, -830), 10)
def s_post():
    see("yard", (-590.5, 84, -797.5), (-560, 84, -850), 10); see("hall_map", (-575.2, 81.6, -838.7), (-578.8, 79.9, -841.4)); see("chapel", (-543.5, 81, -835.2), (-543.5, 81.2, -849)); see("shop", (-545.3, 80.8, -791.8), (-543.4, 80.2, -786.5)); see("lookout", (-583.4, 122.4, -841), (-580, 120.6, -834.6))
def s_houses():
    see("station", (-552.5, 82, -838), (-560, 81.5, -855)); see("forge", (-513.4, 81.2, -836.4), (-507, 79.6, -841)); see("infirmary", (-533.0, 81.2, -839.6), (-526, 79.6, -845)); see("barrack", (-512.5, 81.6, -811.5), (-506.5, 79.4, -823)); see("drill", (-573.5, 81.6, -801), (-565, 80, -812)); see("gate_from_yard", (-599, 82, -792), (-605, 83, -780))
def s_night():
    R("time set 18000"); see("post_from_road_night", (-634.5, 80.6, -752.5), (-575, 96, -830), 12); see("yard_night", (-590.5, 84, -797.5), (-560, 84, -850)); R("time set 5000")
def s_fade():
    R("function last_ember:post/fade"); [(T.tpp("Cam2", *q), time.sleep(4.5)) for q in ((-618.5, 89, -783.5), (-502.5, 89, -783.5), (-618.5, 89, -783.5))]; R("time set 13200"); see("faded_yard", (-590.5, 84, -797.5), (-560, 84, -850), 10); R("time set 5000"); see("faded_chapel", (-544.6, 81, -842.5), (-543.6, 81, -834)); R("function last_ember:post/unfade")
if __name__ == "__main__": run("road post houses night fade", globals())
