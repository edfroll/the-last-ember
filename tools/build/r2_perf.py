#!/usr/bin/env python3
"""T-041: client FPS at five points of Р2, day and night (Cam, spectator, 12 chunks; the other client is stopped meanwhile), and the server tick with Cam and
Cam2 standing in Р2 (`tick query`: the mean and the percentiles of the last 100 ticks, 5 readings).
Usage: python3 tools/build/r2_perf.py [fps tick]"""
import os, re, signal, statistics as st, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools")); import rcon as rc
R = rc.run; CL = os.path.join(ROOT, "server/client"); what = sys.argv[1:] or ["fps", "tick"]
def fps():
    v = []; d = os.path.join(CL, "shot-done.txt")
    for _ in range(4):
        if os.path.exists(d): os.remove(d)
        open(os.path.join(CL, "shot-request.txt"), "w").write("!fps\n")
        for _ in range(60):
            if os.path.exists(d): break
            time.sleep(0.05)
        m = re.search(r"fps (\d+)", open(d).read()) if os.path.exists(d) else None
        if m: v.append(int(m.group(1)))
        time.sleep(1)
    return v
PTS = [("Refuge wall (Р1, to compare)", 120.5, 125, 120.5, -45, 10), ("the saddle to the valley", -775.5, 122, -79.5, 90, 12), ("the valley", -915.5, 83, -30.5, 180, 0), ("the coast at the Harbour", -1198.5, 76, 160.5, 90, 5),
       ("the gorge at the Eyrie", -1010.5, 143, -430.5, 180, 20), ("the cape over the sea", -1450.5, 175, -600.5, -45, 15)]
if "fps" in what:
    R("gamemode spectator Cam")
    for tm in ("noon", "midnight"):
        R(f"time set {tm}")
        for n, x, y, z, yaw, p in PTS: R(f"tp Cam {x} {y} {z} {yaw} {p}"); time.sleep(12); v = fps(); print(f"{tm:9} {n:30} min {min(v)} avg {st.mean(v):.0f}  {v}", flush=True)
    R("time set noon")
if "tick" in what:
    for p, q in (("Cam", (-915.5, 82, -30.5)), ("Cam2", (-1198.5, 75, 160.5))): R(f"gamemode survival {p}"); R(f"effect give {p} minecraft:resistance infinite 255 true"); R(f"tp {p} {q[0]} {q[1]} {q[2]}")
    time.sleep(20)
    for _ in range(5): print(" ".join(R("tick query").split())[:260], flush=True); time.sleep(5)
