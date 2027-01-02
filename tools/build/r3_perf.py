#!/usr/bin/env python3
"""T-054 the load. fps: Cam (a spectator, 12 chunks) at seven points of Р3 by day, by night and in a snowfall, against the wall of the Refuge and Р2 (the same
points as r2_perf.py); load: the functions of the datapack by the profiler of the game (`perf start`), the players in the Refuge, in Р2, on a trail of Р3:
the whole datapack and the share of the task (region/r3_*). LE_QUIET_PERF=1: the drawing clients are stopped while `load` is measured.
Usage: python3 tools/build/r3_perf.py [fps load]"""
import glob, json, os, re, statistics as st, sys, time, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools/build")]; import rcon as rc
from scanio import Scan
R = rc.run; CL = os.path.join(ROOT, "server/client"); what = sys.argv[1:] or ["fps", "load"]; S = Scan(os.path.join(ROOT, "server/build/r3/after.bin")); M = json.load(open(os.path.join(ROOT, "server/build/r3/r3.json")))
def top(x, z): i = S.ix(int(x // 1), int(z // 1)); return max(int(S.ground[i]), int(S.water[i]))
def fps():
    v = []; d = os.path.join(CL, "shot-done.txt")
    for _ in range(8):
        if os.path.exists(d): os.remove(d)
        open(os.path.join(CL, "shot-request.txt"), "w").write("!fps\n")
        for _ in range(60):
            if os.path.exists(d): break
            time.sleep(0.05)
        m = re.search(r"fps (\d+)", open(d).read()) if os.path.exists(d) else None
        if m: v.append(int(m.group(1)))
        time.sleep(1)
    return v or [0]
g = min(M["gorge"], key=lambda q: abs(q[1] + 1100))
def at(x, z, up, yaw, p): return (x + 0.5, top(x, z) + up, z + 0.5, yaw, p)
OLD = [("the Refuge, the wall", 120.5, 125, 120.5, -45, 10), ("Р2, the valley", -915.5, 83, -30.5, 180, 0), ("Р2, the coast at the Harbour", -1198.5, 76, 160.5, 90, 5), ("Р2, the gorge at the Eyrie", -1010.5, 143, -430.5, 180, 20)]
NEW = [("Р3, the main bonfire", *at(-556, -912, 1, 180, 0)), ("Р3, the forest", *at(-300, -930, 1, 150, 0)), ("Р3, the river", *at(-255, -976, 1, -90, 5)), ("Р3, the way 24 to 32", *at(-730, -1030, 1, -175, 0)), ("Р3, the gorge", *at(int(g[0]), int(g[1]), 1, 190, -5)), ("Р3, the edge of the glacier", *at(-60, -1330, 1, 180, -5)), ("Р3, the view from the plateau", *at(574, -1282, 2, 60, 15)),
       ("Р3, the yard of the Post", -559.5, 79, -822.5, 180, -5), ("Р3, the crest at the northern door", -559.5, 216, -877.5, 180, 8),     # T-056
       ("Р3, the middle of the Field", *at(-470, -1062, 1, 200, 0)), ("Р3, over the crest to the north", -558.5, 217, -890.5, 180, 12), ("Р3, over the crest to the hill", -259.5, 217, -890.5, 180, 12)]      # T-057
if "fps" in what:
    if 'inactivityFpsLimit:"minimized"' not in open(os.path.join(CL, "options.txt")).read(): sys.exit("server/client/options.txt: set inactivityFpsLimit:\"minimized\" and start Cam again: 10 minutes without a key and the game keeps 10 frames a second")
    R("gamemode spectator Cam"); R("gamerule advance_time false"); res = {}
    for tm, w in (("noon", "clear"), ("midnight", "clear"), ("noon", "rain")):
        R(f"time set {tm}"); R(f"weather {w}"); time.sleep(4)
        for n, x, y, z, yaw, p in OLD + NEW: R(f"tp Cam {x} {y} {z} {yaw} {p}"); time.sleep(11); v = fps(); res[(tm, w, n)] = st.mean(v); print(f"{tm:9} {w:6} {n:30} min {min(v)} avg {st.mean(v):.1f}  {v}", flush=True)
        a = st.mean(res[(tm, w, q[0])] for q in OLD[1:]); b = {q[0]: res[(tm, w, q[0])] / max(a, 1) for q in NEW}; print(f"   {tm} {w}: Р2 {a:.1f} on the average; Р3 to it: " + ", ".join(f"{k[4:]} {v * 100:.0f} %" for k, v in b.items()) + ("" if min(b.values()) >= 0.75 else "   <-- more than 25 % worse"), flush=True)
    R("time set noon"); R("weather clear")
if "load" in what:
    dirs = os.path.join(ROOT, "server/debug/profiling/*.zip")
    def profile():
        old = set(glob.glob(dirs)); R("perf start")
        for _ in range(40):
            time.sleep(1); new = set(glob.glob(dirs)) - old
            if new: break
        time.sleep(2); t = zipfile.ZipFile(max(set(glob.glob(dirs)) - old, key=os.path.getmtime)).read("server/profiling.txt").decode("utf-8", "replace").split("BEGIN COUNTER")[0]
        ms = float(re.search(r"Time span: (\d+)", t).group(1)) / float(re.search(r"Tick span: (\d+)", t).group(1))
        def cut(pat):                                        # the outermost lines that fit: the function with everything under it
            s, deep = 0.0, 99
            for line in t.splitlines():
                m = re.match(r"\[(\d+)\](.*)\(\d+/\d+\) - [\d.]+%/([\d.]+)%", line)
                if not m: continue
                d = int(m.group(1))
                if d <= deep: deep = 99
                if deep == 99 and re.search(pat, m.group(2)): s += float(m.group(3)); deep = d
            return s / 100 * ms
        return round(cut(r"region/r3_|r3hat|#r3\b"), 4), round(cut(r"commandFunctions|scheduledFunctions"), 3)
    def tick(): return st.mean(float(re.search(r"Average time per tick: ([\d.]+)", R("tick query")).group(1)) for _ in range(5) if not time.sleep(3))
    c = [q for q in M["trails"] if q["id"] == "27_28"][0]["cells"]; road = [(x + 0.5, top(x, z) + 1, z + 0.5) for x, z in (c[60], c[64])]
    # the profiler names only the loop, all it calls lies in it without a name: the trail counts the region (0.05, T-054) and the places on its loops (0.10, T-057) together
    pl = ("Cam", "Cam2"); R("time set noon"); R("weather clear"); R("gamerule advance_time false"); most = {"the Refuge": 0.02, "Р2, the valley": 0.02, "Р3, on the trail": 0.15, "Р3, on the trail at night": 0.15}; bad = 0
    for n, pts, tm in (("the Refuge", [(0.5, 103, 10.5), (3.5, 103, 10.5)], "noon"), ("Р2, the valley", [(-915.5, 83, -30.5), (-912.5, 83, -30.5)], "noon"), ("Р3, on the trail", road, "noon"), ("Р3, on the trail at night", road, "midnight")):
        R(f"time set {tm}"); R("difficulty normal")      # Р3 waits longer: the monsters fill up to the cap first
        for p, q in zip(pl, pts): R(f"gamemode survival {p}"); R(f"effect give {p} minecraft:resistance infinite 255 true"); R(f"tp {p} {q[0]} {q[1]} {q[2]}")
        time.sleep(75 if n[:2] == "Р3" else 15); v = [profile() for _ in range(5)]; a = st.median(x[0] for x in v); here = all(p in R("list") for p in pl); ok = a <= most[n] and here; bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {n}: the task {a:.3f} ms a tick (<= {most[n]}), the whole datapack {st.median(x[1] for x in v):.2f}; {v}" + ("" if here else "  (a client has left)"), flush=True)
    R("time set noon"); R("difficulty peaceful"); [R(f"effect clear {p}") for p in pl]; sys.exit(1 if bad else 0)
