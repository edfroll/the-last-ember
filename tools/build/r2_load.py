#!/usr/bin/env python3
"""T-041: the load of the datapack without the profiler: Cam and Cam2 stand in the Refuge (or at the given points), the clients are stopped
(SIGSTOP) while the server runs `tick sprint 1000` (the server prints ms per tick itself), 6 times with the datapack, 6 without, 6 with it again.
Usage: python3 tools/build/r2_load.py [x y z x y z]     (server + clients Cam, Cam2; LE_ROOT=<clone> for another clone's server)"""
import os, re, signal, statistics as st, subprocess, sys, time
ROOT = os.environ.get("LE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools")); import rcon as rc
R = rc.run; LOG = os.path.join(ROOT, "server/logs/latest.log"); a = [float(v) for v in sys.argv[1:7]] or [0.5, 103, 12.5, 8.5, 103, 4.5]; N = int(os.environ.get("LE_N", 6))
pids = [int(p) for p in subprocess.run(["pgrep", "-f", "net.minecraft.client.main.Main"], capture_output=True, text=True).stdout.split()]
pids = [p for p in pids if "java" in open(f"/proc/{p}/comm").read()]
def sprint():
    n = os.path.getsize(LOG); [os.kill(p, signal.SIGSTOP) for p in pids]
    try:
        R("tick sprint 1000")
        for _ in range(100):
            time.sleep(0.2); m = re.search(r"([\d.]+) ms per tick", open(LOG, errors="replace").read()[-4000:] if os.path.getsize(LOG) > n else "")
            t = open(LOG, "rb"); t.seek(n); m = re.search(r"([\d.]+) ms per tick", t.read().decode("utf-8", "replace"))
            if m: return float(m.group(1))
    finally: [os.kill(p, signal.SIGCONT) for p in pids]
def series(nm):
    time.sleep(4); sprint(); v = []
    for _ in range(N): time.sleep(0.8); v.append(sprint())
    print(f"{nm:16} median {st.median(v):.3f}  spread {min(v):.2f}..{max(v):.2f}  {v}", flush=True); return st.median(v)
for p, q in (("Cam", a[:3]), ("Cam2", a[3:])): R(f"gamemode survival {p}"); R(f"effect give {p} minecraft:resistance infinite 255 true"); R(f"tp {p} {q[0]} {q[1]} {q[2]}")
R("gamerule send_command_feedback true"); R("difficulty peaceful"); time.sleep(12)
OFF = os.environ.get("LE_OFF", "")          # T-042: LE_OFF="r2/second r2/quick" = only these function tags of the world's copy are emptied, not the whole datapack
def off(on):
    if OFF == "loops":          # T-053: the functions alone: the loops that schedule themselves are cleared, the rest of the pack stays (its advancements, predicates, tables)
        F = os.path.join(ROOT, "datapack/data/last_ember/function"); L = sorted({m for r, _, fs in os.walk(F) for f in fs for m in re.findall(r"schedule function (last_ember:\S+)", open(os.path.join(r, f), encoding="utf-8").read())})
        R("reload") if on else [R("schedule clear " + n) for n in L]; time.sleep(8); return
    if not OFF: R(f'datapack {"enable" if on else "disable"} "file/last_ember"'); time.sleep(8); return
    for t in OFF.split():
        r = f"data/last_ember/tags/function/{t}.json"; w = os.path.join(ROOT, "server/world/datapacks/last_ember", r); open(w, "w").write(open(os.path.join(ROOT, "datapack", r)).read() if on else '{"values": []}')
    R("reload"); time.sleep(8)
x = series("datapack on (1)"); off(False); o = series("datapack off"); off(True); y = series("datapack on (2)")
print(f"the datapack: {x - o:.2f} and {y - o:.2f} ms per tick, mean {(x + y) / 2 - o:.2f}")
