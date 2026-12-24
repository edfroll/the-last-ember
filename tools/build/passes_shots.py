#!/usr/bin/env python3
"""T-048: the frames of the report (docs/reports/T-048/*.jpg, 1280 wide) from the dev client Cam (spectator); Cam2 is the player of the scenes.
  python3 tools/build/passes_shots.py [--out DIR] [portal tunnel river exit climb ledge top east ridge light hall fight]"""
import importlib.util, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools"))
sp = importlib.util.spec_from_file_location("tps", os.path.join(ROOT, "tools/test_passes.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
from PIL import Image
a = sys.argv[1:]; OUT = os.path.join(ROOT, "docs/reports/T-048")
if "--out" in a: i = a.index("--out"); OUT = a[i + 1]; del a[i:i + 2]
os.makedirs(OUT, exist_ok=True); R = T.R; CL = os.path.join(ROOT, "server/client"); LAST = [0.0]; t, c, g = T.T, T.C, T.I; W = {k["k"]: k for k in c["west"]}; E = {k["k"]: k for k in c["east"]}
def cam(eye, at, wait=6, nv=False):
    dx, dy, dz = (at[i] - eye[i] for i in range(3)); y, p = round(math.degrees(math.atan2(-dx, dz)), 1), round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1)
    R("gamemode spectator Cam"); R("effect clear Cam"); nv and R("effect give Cam minecraft:night_vision infinite 0 true"); R("tp Cam %s %s %s %s %s" % (eye[0], eye[1] - 1.62, eye[2], y, p)); time.sleep(wait)
def snap(n):
    time.sleep(max(0, 12.5 - (time.time() - LAST[0]))); d = os.path.join(CL, "shot-done.txt"); os.path.exists(d) and os.remove(d); open(os.path.join(CL, "shot-request.txt"), "w").write(n + " 0 clean\n")
    for _ in range(120):
        if os.path.exists(d): break
        time.sleep(0.25)
    LAST[0] = time.time(); time.sleep(0.5); p = os.path.join(CL, "screenshots", n + ".png")
    if os.path.exists(p): Image.open(p).convert("RGB").resize((1280, 720)).save(os.path.join(OUT, n + ".jpg"), quality=82); os.remove(p); print("  shot", n, flush=True)
    else: print("  NO frame", n, flush=True)
def shot(n, eye, at, wait=6, nv=False): cam(eye, at, wait, nv); snap(n)
def mid(b, up=0): return (b[0] + b[3] + 1) / 2, b[1] + 1 + up, (b[2] + b[5] + 1) / 2
def s_portal():
    P = t["portal"]; A = P["arch"]; o = P["outside"]; shot("portal_from_bonfire", (-900.5, 75.62, 150.5), (A[0] + 0.5, 75, A[2]), 12); shot("portal_near", (o[0] + 0.5 - 1.5, o[1] + 1.62, o[2] + 3.0), (P["side"][0] + 0.5, o[1] + 1, o[2] + 0.5)); shot("dry_bed", (-906, 80, 146), (-930, 72, 164))
def s_tunnel():
    w = T.way; x, y, z = w(124); shot("tunnel_way", (x - 1.6, y + 1.7, z), (x - 1.6, y + 1.9, z - 20), 8, True); s = t["signs"][1]; shot("tunnel_sign", (s["stand"][0] + 1.4, s["stand"][1] + 1.62, s["stand"][2] + 1.4), s["at"], nv=True)
    x, y, z = w(89); shot("collapse_above", (x - 1.5, y + 2.0, z + 1.5), (x - 1.5, 75.5, 80), nv=True)
def s_river():
    h = t["hole"]; shot("collapse_from_water", (h[0] + 1.0, 75.8, 85), (h[3] + 1, 80.4, 79), nv=True); n = t["niche"]; shot("niche", (n[0] + 5.5, 77.2, n[2] - 0.5), (n[0] - 1, 75.4, n[2] + 0.3), nv=True)
def s_exit():
    x, y, z = t["exit"]["out"]; shot("exit_and_door", (-913.5, 87.2, 8), (-913, 86.4, 25), 12); shot("exit_near", (x + 0.8, y + 1.7, z - 4), (x + 0.8, y + 1.2, 27))
def s_climb():
    shot("climb_from_below", (-1138, 80, -72), (-1096, 130, -92), 14); q = mid(W[7]["box"]); shot("climb_mid_up", (q[0] - 14, q[1] + 6, q[2] + 14), mid(W[11]["box"]), 10); shot("climb_mid_down", (W[9]["box"][3] - 0.5, W[9]["feet"] + 1.62, W[9]["box"][5] - 0.5), mid(W[5]["box"]))
def s_ledge():
    k = W[6]; m = k["mid"]; e = (k["box"][3] + 0.7, k["feet"] + 2.4, k["box"][5] + 0.9); at = ((m[0] + m[2] + 1) / 2, k["feet"] - 1, (m[1] + m[3] + 1) / 2); R('function last_ember:trap/reset {id:"climb_ledge_6"}'); T.st("#path_off", 0); shot("ledge_before", e, at, 8); R('function last_ember:trap/fire {id:"climb_ledge_6"}'); time.sleep(4); snap("ledge_after"); R("function last_ember:trap/gen/restore_climb_ledge_6")
def s_top():
    v = c["view"]; shot("top_view_west", (v[0], v[1] + 1.62, v[2]), (-1300, 100, -60), 16); shot("top_pad", (-1062, 194, -100), (-1070, 188, -90), 10)
def s_east():
    q = E[1]["box"]; shot("east_from_top", (q[0] - 0.5, 189.8, q[2] + 1), (-1026, 110, -82), 12); shot("east_from_valley", (-1001, 86.6, -72), (-1040, 140, -83), 14); s = c["scaffold"][0]["box"]; shot("scaffold", (s[3] + 9, 88, s[5] + 9), (s[0] + 1.5, 98, s[2] + 1.5))
def lit(): cam((-797, 200, -184), (-801, 202, -184), 3); T.ice("reset"); time.sleep(4)      # the light over the slit burns while she lives
def s_ridge():
    lit(); r = g["trail"]; i = len(r) // 3; x, z, y = r[i]; x2, z2, y2 = r[min(len(r) - 1, i + 25)]; shot("ridge_trail", (x + 0.5, y + 2.4, z + 0.5), (x2, y2 + 1, z2), 12); shot("ridge_from_side", (-770, 190, -120), (-797, 180, -140), 10); s = g["slit"]; shot("slit", (s[0] + 9, s[1] + 4, s[2] + 4), (s[0], s[1] + 5, s[2]), 8)
def s_light():
    lit(); R("time set 18000"); L = g["lamp"][0]; b = [l.split() for l in open(os.path.join(ROOT, "bonfires/bonfires.txt")) if l.startswith("12 ")][0]; x, y, z = map(float, b[3:6]); shot("light_from_bonfire_12", (x + 2.5, y + 1.62, z + 2.5), L, 20); R("time set 5000")
def s_hall():
    T.lair(); R("gamemode creative Cam2"); T.away("Cam2"); time.sleep(1); h = g["hall"]; R("tp Cam2 -797.5 191 -182.5 90 0"); cam((h[3] - 1.0, 194.6, -181), (h[0] + 3, 191.6, -183), 10); T.wait(lambda: T.count(T.W) == 1, 8); snap("hall"); w = g["sleep"]; shot("witch_asleep", (w[0] + 3.4, 193.0, w[2] + 2.6), (w[0] - 0.4, 192.4, w[2]))
    x, y, z = g["chest"]; shot("altar", (x + 4.5, 193.4, z + 1.6), (x + 0.5, 192, z + 0.5))
def s_fight():
    T.lair(); T.stage(("Cam2",)); T.safe("Cam2"); R("effect give Cam2 minecraft:regeneration infinite 4 true"); h = g["hall"]; R("gamemode spectator Cam"); T.enter("Cam2"); T.calm(); T.hit("Cam2", 40); T.hall("Cam2", 4, -4.5); cam((-807.0, 193.6, -183.8), (-811.5, 192.0, -179.0), 5); time.sleep(max(0, 12.5 - (time.time() - LAST[0]))); T.hall("Cam2", 4, -4.5); R(f"tp {T.W1} -810.5 191 -181.8"); T.st("#i.pt", 199); time.sleep(1.4); R("tick freeze"); time.sleep(0.8); snap("steam"); R("tick unfreeze")
    T.hall("Cam2", 4, 1.5); q = T.pos("Cam2"); cam((q[0] + 1.5, 193.2, q[2] - 3.6), (q[0], 192, q[2]), 4); time.sleep(max(0, 12.5 - (time.time() - LAST[0]))); T.cage(); time.sleep(0.8); snap("cage")
    T.hit("Cam2", 300); T.wait(lambda: T.sc("#i.st") == 2, 8); time.sleep(3); x, y, z = g["chest"]; shot("altar_after", (x + 5.5, 193.6, z + 2.6), (x + 0.5, 191.8, z + 0.5)); T.away("Cam2"); T.ice("reset")
def main():
    T.stage(("Cam2",)); T.safe("Cam2"); R("gamerule locator_bar false"); R("time set 5000"); R("weather clear 100000"); T.away("Cam2"); time.sleep(2)
    try:
        for k in a or "portal tunnel river exit climb ledge top east ridge light hall fight".split(): globals()["s_" + k]()
    finally: R("tick unfreeze"); R("gamerule locator_bar true"); R("time set 6000"); R("effect clear Cam")
if __name__ == "__main__": main()
