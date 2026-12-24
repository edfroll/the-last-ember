#!/usr/bin/env python3
"""T-049: the frames of the report (docs/reports/T-049/*.jpg, 1280 wide) from the dev client Cam (server + client Cam running): the camps in
two states, the traces, the footpath. The tide's and the ship's frames: tide_shots.py, carrack_shots.py (shoot/snap are imported from here).
  python3 tools/build/ebb_shots.py [--out DIR] [filter ...]
Stages: 1..3 = the band stands in that camp (ebb/reset, #camp), gone = the band is done, all three camps left. The band must not wake: Cam
is a spectator, `keep` stands Cam2 nowhere (the cycles of R2 run by #r2_hold le.reg 1)."""
import json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools")); import rcon as rc
from PIL import Image
CL = os.path.join(ROOT, "server/client"); R = rc.run; DAY, NIGHT = 5000, 16500; OUT = os.path.join(ROOT, "docs/reports/T-049"); GAP = 12.5
M = json.load(open(os.path.join(ROOT, "server/build/r2/ebb.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "server/build/r2/ebb.json")) else {}
S = [   # name, eye, target, time, stage
    ("camp1_live", (-1191.5, 82, -285), (-1191.5, 73, -301), DAY, 1), ("camp1_in", (-1184, 76.5, -291), (-1194, 73.4, -302), DAY, 1), ("camp1_table", (-1196.5, 75.2, -299), (-1199.5, 73.4, -301.5), DAY, 1), ("camp1_gone", (-1191.5, 82, -285), (-1191.5, 73, -301), DAY, "gone"),
    ("camp2_live", (-1212, 71, 64), (-1212.5, 66.5, 48), DAY, 2), ("camp2_gone", (-1212, 71, 64), (-1212.5, 66.5, 48), DAY, "gone"), ("camp3_live", (-1048.5, 79, 169), (-1059, 73, 178.5), DAY, 3), ("camp3_gone", (-1048.5, 79, 169), (-1059, 73, 178.5), DAY, "gone"),
    ("trace1", (-1211, 74, 58), (-1227, 68, 69), DAY, None), ("trace2", (-1197, 76, -364), (-1208, 70, -377), DAY, None), ("trace3", (-702, 77, -158), (-713, 73.5, -165), DAY, None), ("trace4", (-833, 76, -299), (-838, 74, -309.5), DAY, None), ("trace5", (-988, 78, 149.5), (-988.5, 74.5, 160), DAY, None),
    ("camp3_gone_awning", (-1059.5, 75.62, 184.5), (-1065, 75.4, 177.5), DAY, "gone"), ("trace1_ribs", (-1221.5, 73.62, 54.5), (-1229.5, 68.5, 60), DAY, None), ("trace2_ribs", (-1203.5, 73.62, -361.5), (-1210, 69, -370.5), DAY, None),
    ("path_start", (-1168.5, 77, 8), (-1176, 66, -14), DAY, None), ("path_mid", None, None, DAY, None), ("path_end", (-1190, 78, -278), (-1194, 73, -292), DAY, None), ("sign_near", (-1194, 74.6, -285), (-1194, 76, -293), DAY, None), ("camp1_night", (-1191.5, 82, -285), (-1191.5, 73, -301), NIGHT, 1)]


def shoot(c, t, wait=6):
    dx, dy, dz = (t[i] - c[i] for i in range(3)); y, p = round(math.degrees(math.atan2(-dx, dz)), 1), round(-math.degrees(math.atan2(dy, math.hypot(dx, dz))), 1)
    R("gamemode spectator Cam"); R("tp Cam %s %s %s %s %s" % (c[0], c[1] - 1.62, c[2], y, p)); time.sleep(wait)
def ask(t):
    d = os.path.join(CL, "shot-done.txt"); os.path.exists(d) and os.remove(d); open(os.path.join(CL, "shot-request.txt"), "w").write(t + "\n")
    for _ in range(120):
        if os.path.exists(d): return open(d).read()
        time.sleep(0.25)
def snap(n, out=OUT):
    os.makedirs(out, exist_ok=True); ask(n + " 0 clean"); time.sleep(0.5); p = os.path.join(CL, "screenshots", n + ".png")
    for _ in range(20):                                                              # on a busy machine the client is still writing the file
        try: Image.open(p).load(); break
        except OSError: time.sleep(0.5)
    if os.path.exists(p): Image.open(p).convert("RGB").resize((1280, 720)).save(os.path.join(out, n + ".jpg"), quality=82); os.remove(p); print("  shot", n, flush=True)


def stage(s):
    if s is None: return
    R("function last_ember:ebb/reset")
    if s == "gone": R("scoreboard players set #done le.eb 1")
    elif s != 1: R("scoreboard players set #camp le.eb %d" % s); R("function last_ember:ebb/gen/c%d/put_all" % s)
    R("function last_ember:ebb/save"); changed(s)
def changed(s):
    """a camp changes its blocks only with nobody within 48 of it (ebb/gen/c<k>/sync; the spectator counts): Cam stands over each camp that
    differs, 60 off, until it is what it should"""
    for k, r in ((k, M["sites"]["camp_%d" % k]["rect"]) for k in (1, 2, 3)):
        want = 1 if s == k else 0; R("gamemode spectator Cam"); R("tp Cam %.1f 134 %.1f" % ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)); t0 = time.time()
        while not R("scoreboard players get #cs%d le.eb" % k).startswith("#cs%d has %d " % (k, want)):
            if time.time() - t0 > 25: raise SystemExit("camp %d does not change to %s" % (k, "live" if want else "gone"))
            time.sleep(0.5)


def series(S, a, out, stage, first=False):
    """the frames of the list S that match the filters a, one per GAP seconds (the line «Saved screenshot» of the last one is gone by then);
    first: the stage is set before Cam comes to the place"""
    for c in ("gamerule locator_bar false", "gamerule advance_time false", "weather clear", "difficulty easy", "scoreboard players set #r2_hold le.reg 1"): R(c)
    last = 0
    for nm, c, t, tm, st in S:
        if a and not any(q in nm for q in a): continue
        R("time set %d" % tm); first and stage(st); shoot(c, t, 5); first or st is None or (stage(st), time.sleep(2)); time.sleep(max(0, GAP - (time.time() - last))); nm.startswith("glint") and (stage(st), time.sleep(0.05)); snap(nm, out); last = time.time()
    for c in ("gamerule locator_bar true", "scoreboard players set #r2_hold le.reg 0", "time set noon"): R(c)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--out" in a: i = a.index("--out"); OUT = a[i + 1]; del a[i:i + 2]
    p = M["trail"]; k = len(p) // 2; q, r = p[k], p[k + 14]
    S = [((n, (q[0], q[2] + 4, q[1]), (r[0], r[2], r[1]), tm, st) if n == "path_mid" else (n, c, t, tm, st)) for n, c, t, tm, st in S]
    series(S, a, OUT, stage, True); R("function last_ember:ebb/reset")
