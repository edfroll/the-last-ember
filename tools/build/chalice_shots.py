#!/usr/bin/env python3
"""T-046: the frames of the report (docs/reports/T-046/*.jpg, 1280 wide) from the dev client Cam; Cam2 is the Bearer and stands behind the
camera (the cycles of the Chalice run only for somebody who is not a spectator).
  python3 tools/build/chalice_shots.py [--out DIR] [dry event full fade gate advisor]
The event is shot in one run: the ticks stand still (`tick freeze`) at 80, 150, 200, 240 while the frame is taken."""
import importlib.util, json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools"))
sp = importlib.util.spec_from_file_location("tch", os.path.join(ROOT, "tools/test_chalice.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
from PIL import Image
a = sys.argv[1:]; OUT = os.path.join(ROOT, "docs/reports/T-046")
if "--out" in a: i = a.index("--out"); OUT = a[i + 1]; del a[i:i + 2]
os.makedirs(OUT, exist_ok=True); R = T.R; CL = os.path.join(ROOT, "server/client"); LAST = [0.0]
PEDW, PEDE = ((-964.3, 110.62, -186.1), (-956.5, 107.5, -192.2)), ((-950.7, 110.62, -186.1), (-958.5, 107.5, -192.2))      # the eyes beside a pedestal of each side
EVENT = ((-957.5, 112.2, -180.3), (-957.5, 108.6, -196)); BEARER = (-957.5, 109, -178.6)
def cam(eye, t, wait=7):
    dx, dy, dz = (t[i] - eye[i] for i in range(3)); y, p = round(math.degrees(math.atan2(-dx, dz)), 1), round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1)
    R("gamemode spectator Cam"); R("tp Cam %s %s %s %s %s" % (eye[0], eye[1] - 1.62, eye[2], y, p)); time.sleep(wait)
def snap(n):
    time.sleep(max(0, 12.5 - (time.time() - LAST[0]))); d = os.path.join(CL, "shot-done.txt"); os.path.exists(d) and os.remove(d); open(os.path.join(CL, "shot-request.txt"), "w").write(n + " 0 clean\n")
    for _ in range(120):
        if os.path.exists(d): break
        time.sleep(0.25)
    LAST[0] = time.time(); time.sleep(0.5); p = os.path.join(CL, "screenshots", n + ".png")
    if os.path.exists(p): Image.open(p).convert("RGB").resize((1280, 720)).save(os.path.join(OUT, n + ".jpg"), quality=82); os.remove(p); print("  shot", n, flush=True)
    else: print("  NO frame", n, flush=True)
def bearer(p=BEARER): T.tpp("Cam2", *p, 180)
def start():
    """the Bearer comes within 10 of the centre, the event begins, he steps back behind the camera"""
    T.carrier("Cam2"); bearer((-957.5, 109, -182.2)); print("  the event runs:", T.wait(lambda: (T.ev() or -1) > 0, 8, 0.05)); R("tp Cam2 %s %s %s 180 0" % BEARER)
def s_dry():
    T.keys(0); time.sleep(2); cam((-934, 85.6, -128), (-950, 108, -183), 12); snap("ledge_from_valley"); cam((-948.2, 110.62, -190.5), (-962, 108.5, -192)); snap("platform_from_stair"); cam(*PEDW); snap("chalice_dry_west"); cam(*PEDE); snap("chalice_dry_east"); cam((-941.7, 86.7, -180), (-942, 93, -196)); snap("stair_mouth")
def s_event():
    T.carrier(None); T.fill_all("Cam2"); cam(*EVENT); start()
    for t in (80, 150, 200, 240): T.until(t - 1); R("tick freeze"); time.sleep(1.5); snap("event_%d" % t); print("     at tick", T.ev()); R("tick unfreeze")
    T.finish(); time.sleep(3)
def s_full():
    if T.ch() < 2: T.carrier(None); T.fill_all("Cam2"); start(); T.finish(); time.sleep(3)
    bearer(); cam(*PEDW); snap("chalice_full_west"); cam(*PEDE); snap("chalice_full_east"); cam((-957.5, 123, -176), (-957.5, 107, -194)); snap("chalice_full_above")
def s_fade():
    cam((-957.5, 111.1, -177.0), (-938, 86, -120), 16); snap("faded_valley"); R("function last_ember:region/gen/unfade_r2"); time.sleep(16); snap("living_valley")
def s_gate():
    G = T.GATE; T.set_gate(0); T.tpp("Cam2", -889.5, 85, -594.5, 90); cam((-880.5, 86.62, -592.5), (-880.5, 92, -620), 12); snap("gate_shut_south"); T.set_gate(1); time.sleep(4); snap("gate_open_south"); cam((-880.5, 86.62, -611), (-880.5, 88, -640)); snap("gate_open_north"); cam((-880.5, 87, -645), (-880.5, 92, -620)); snap("gate_open_from_north")
    T.set_gate(0); cam((-881.5, 86.4, -603.8), (-873.5, 85.6, -605)); snap("booth"); cam((-892, 95, -572), (-880, 88, -612)); snap("square_from_trail"); b = T.WT["booth"]["lectern"]; cam((b[0] - 1.3, 86.5, b[2] + 1.2), (b[0] + 0.5, 85.8, b[2] + 0.4)); snap("booth_inside")
def s_advisor():
    T.keys(0); T.tpp("Cam2", -935.5, 82, -62.5); T.wait(lambda: T.cur() == 4, 14); time.sleep(2); f = T.FIRE; cam((f[0] - 3.4, f[1] + 1.62, f[2] + 1.6), (f[0], f[1] + 1.2, f[2])); snap("advisor_bonfire"); T.keys(1); T.tpp("Cam2", -936.5, 85, -160.5); T.wait(lambda: T.cur() == 5, 14); time.sleep(2); f = T.PLAT; cam((f[0] - 3.6, f[1] + 1.62, f[2] + 1.4), (f[0], f[1] + 1.2, f[2])); snap("advisor_platform")
def main():
    T.stage(); T.back(); R("gamerule locator_bar false"); R("time set 5000"); bearer(); time.sleep(3)
    try:
        for k in a or "dry event full fade gate advisor".split(): globals()["s_" + k]()
    finally: R("tick unfreeze"); T.back(); R("gamerule locator_bar true"); T.keys(0)
if __name__ == "__main__": main()
