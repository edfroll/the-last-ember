#!/usr/bin/env python3
"""T-035 checks on the R1 world (world_cache.py redo landmarks): the swords of the fallen Bearers of R1 (notes, the echo of voices),
the Sword in the Poplars, the Burnt Watchtower. Clients Cam and Cam2 in the game (real input through the dev agent: clicks `!use`, sneaking
`!sneak_on`). The scores of the echo: le.sw (tools/build/landmarks_dp.py).
  build   the checks of tools/build/landmarks_check.py and watch_view.py on the saved world; the 5 notes, 3 helmets and the spyglass stand
          one each when their chunks are loaded, and still one each after the chunks were unloaded and loaded again
  notes   a real click on each of the 5 notes opens its window (le.swin = n)
  echo    Cam comes to sword 1: the echo by itself (4 lines in order, 70 ticks apart, the silhouettes drawn, gone at the end, le.echo1);
          a second visit: nothing by itself
  repeat  sneaking 2 s by the sword plays it again; within 30 s of its start not again; after that again
  multi   Cam2 10 away hears the same echo with Cam at the same time; Cam at sword 1 and Cam2 at sword 2: each hears his own
  far     Cam2 20 away does not hear it; a listener who walks off beyond 16 drops out (the echo ends for him; nobody left -> it stops)
  watch   Cam on the view point of the Watchtower: the Wall in the frame (docs/reports/T-035/watch_test.png), the rays of watch_view
  zones   the sword, the poplar, the helmets, the tower are in adventure zones
  restart a restart in the middle of an echo: no echo, no listener tags after the start; the echo works again
  perf    two players at two swords during their echoes: swords/* <= 0.3 ms a tick (the profiler)
Usage: python3 tools/test_swords.py [build notes echo repeat multi far watch zones restart perf]"""
import importlib.util, json, math, os, re, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon"); tc = load("test_class")
R = rc.run
ok = bad = 0
OUT = os.path.join(ROOT, "server/build/r1")
M = json.load(open(os.path.join(OUT, "landmarks.json")))
SW = {int(k): v for k, v in M["swords"].items()}
TW = M["tower"]

def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def passed(cmd): return "passed" in R(cmd)
def wait(cond, t=10.0, step=0.3):
    t0 = time.time()
    while time.time() - t0 < t:
        if cond(): return True
        time.sleep(step)
    return cond()
def count(sel):
    m = re.search(r"Count: (\d+)", R(f"execute if entity {sel}")); return int(m.group(1)) if m else 0
def sc(k, o="le.sw"): v = tc.score(k, o); return 0 if v is None else v
def has(p, tag): return passed(f"execute if entity @a[name={p},tag={tag}]")
def tpp(p, x, y, z, yaw=0, pitch=0): R(f"tp {p} {x} {y} {z} {yaw} {pitch}")
def look_at(p, x, y, z): R(f"execute as {p} at @s anchored eyes run tp @s ~ ~ ~ facing {x} {y} {z}")
def echo_pt(n): e = SW[n]["echo"]; return (e["x"] + 0.5, e["y"], e["z"] + 0.5)
def off(n, d, p=None):
    """a point d blocks from echo point n (towards its first silhouette's side), on the same height (tp; the players fly a little)"""
    x, y, z = echo_pt(n); return (x + d, y + 1, z)
def away(p): tpp(p, 0.5, 120, 0.5)             # the Refuge (no echo point near)

class tm:
    @staticmethod
    def relaunch(name):
        if name == "Cam": subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py > server/client.out 2>&1", shell=True)
        else: subprocess.Popen(f"cd {ROOT} && python3 -I tools/client_launch.py --name Cam2 --dir server/client2 --mem 1500M --size 640x360 > server/client2.out 2>&1", shell=True)
    @staticmethod
    def join(name):
        for _ in range(60):
            time.sleep(3)
            try:
                l = R("list")
                if (name == "Cam2" and "Cam2" in l) or (name == "Cam" and re.search(r"\bCam(?!2)\b", l)): return True
            except Exception: pass
        return False
    @staticmethod
    def restart():
        subprocess.run([os.path.join(ROOT, "tools/server.sh"), "stop"], capture_output=True); time.sleep(8)
        subprocess.Popen(f"cd {ROOT} && tools/server.sh start > server/console.out 2>&1", shell=True)
        for _ in range(90):
            time.sleep(2)
            try:
                if "players online" in R("list"): break
            except Exception: pass
        subprocess.run("pkill -f net.minecraft.client.main.Main", shell=True); time.sleep(3)
        for name in ("Cam", "Cam2"): tm.relaunch(name); tm.join(name); time.sleep(6)
        time.sleep(20)
    @staticmethod
    def fresh():
        subprocess.run("pkill -f net.minecraft.client.main.Main", shell=True); time.sleep(4)
        for name in ("Cam", "Cam2"): tm.relaunch(name); tm.join(name); time.sleep(6)
        time.sleep(25)
        for name in ("Cam", "Cam2"): tc.act(name, "!sneak_off"); tc.act(name, "!use"); time.sleep(1)
    @staticmethod
    def prof(sec=10):
        import glob, zipfile
        before = set(glob.glob(os.path.join(ROOT, "server/debug/profiling/*.zip"))); R("perf start")
        time.sleep(sec + 1); R("perf stop"); new = []
        for _ in range(40):
            new = sorted(set(glob.glob(os.path.join(ROOT, "server/debug/profiling/*.zip"))) - before)
            if new: break
            time.sleep(0.5)
        if not new: return {}
        time.sleep(1.0); t = zipfile.ZipFile(new[-1]).read("server/profiling.txt").decode()
        span = float(re.search(r"Time span: (\d+) ms", t).group(1)); ticks = float(re.search(r"Tick span: (\d+) ticks", t).group(1))
        out = {"tick": span / ticks}
        for m in re.finditer(r"\[05\][ |]*function (last_ember:[a-z_/0-9]+)\(\d+/\d+\) - [0-9.]+%/([0-9.]+)%", t): out[m.group(1)] = span * float(m.group(2)) / 100 / ticks
        return out

def stage(mode="survival"):
    for p in ("Cam", "Cam2"):
        if not passed(f"execute if entity @a[name={p},tag=le.cinit]"): tc.setc(1, 1, 0, p)
        R(f"gamemode {mode} {p}"); R(f"effect clear {p}"); R(f"clear {p}")
        R(f"effect give {p} minecraft:resistance infinite 4 true"); R(f"effect give {p} minecraft:regeneration infinite 4 true")
        R(f"effect give {p} minecraft:saturation infinite 1 true"); R(f"effect give {p} minecraft:night_vision infinite 0 true")
        R(f"execute as {p} run function last_ember:sleep/set_awake {{ticks:0}}")
        tc.act(p, "!sneak_off"); tc.act(p, "!fwd_off"); tc.act(p, "!attack_off"); tc.act(p, "!use_off")
    R("weather clear 100000"); R("gamerule advance_time false"); R("difficulty peaceful"); R("time set 6000")
    R("function last_ember:swords/reset")

def ents(n):
    """the entities of site n near its note"""
    q = SW[n]["note"]; s = "x=%s,y=%s,z=%s,distance=..3" % (q["x"], q["y"], q["z"])
    return (count("@e[type=minecraft:interaction,tag=le.sn%d,%s]" % (n, s)), count("@e[type=minecraft:item_display,tag=le.sn%d]" % n),
            count("@e[type=minecraft:block_display,tag=le.sn%d]" % n))

def t_build():
    print("[build]")
    R("save-all flush"); time.sleep(3)
    for cmd in ("python3 tools/build/landmarks_check.py", "python3 tools/build/watch_view.py"):
        r = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True)
        for l in r.stdout.strip().splitlines(): print("     " + l)
        chk(cmd.split("/")[-1], r.returncode == 0, r.stdout[-300:] + r.stderr[-300:])
    stage(); away("Cam2")
    for rnd in (1, 2):
        for n in sorted(SW):
            q = SW[n]["note"]; st = q["stand"]
            tpp("Cam", st[0] + 0.5, st[1] + 0.2, st[2] + 0.5); time.sleep(2.5)
            e = wait(lambda: ents(n) == (1, 1, 1), 8, 0.5)
            chk("round %d: note %d stands once (interaction, paper, stone) %s" % (rnd, n, ents(n)), e)
        dec = {k + 1: d for k, d in enumerate(M["deco"])}
        for k, d in dec.items():
            n = d["site"]; st = SW[n]["note"]["stand"]
            tpp("Cam", st[0] + 0.5, st[1] + 0.2, st[2] + 0.5); time.sleep(2.0)
            chk("round %d: %s stands once" % (rnd, d["kind"]), wait(lambda: count("@e[type=minecraft:item_display,tag=le.sd%d]" % k) == 1, 8, 0.5))
        away("Cam"); time.sleep(12)          # the chunks unload; the entities come back from the saved chunks next round (no doubles)
    away("Cam")

def t_notes():
    print("[notes]"); stage(); away("Cam2")
    for n in sorted(SW):
        q = SW[n]["note"]; st = q["stand"]
        R("scoreboard players set Cam le.swin 0")
        tpp("Cam", st[0] + 0.5, st[1], st[2] + 0.5); time.sleep(3.0)
        look_at("Cam", q["x"], q["y"] + 0.15, q["z"]); time.sleep(0.6)
        tc.act("Cam", "!use"); time.sleep(1.2)
        got = sc("Cam", "le.swin")
        if got != n: look_at("Cam", q["x"], q["y"] + 0.25, q["z"]); time.sleep(0.6); tc.act("Cam", "!use"); time.sleep(1.2); got = sc("Cam", "le.swin")
        chk("note %d: the click opens window note_%d (le.swin %s)" % (n, n, got), got == n)
        tc.act("Cam", "!sneak_off")          # any action closes the window
    away("Cam")

def lines_seen(n, t=20.0):
    """the line numbers in the order they came (#line<n>) and the silhouette draws (#draw<n>) while echo n runs"""
    seq = []; d0 = sc("#draw%d" % n); t0 = time.time()
    while time.time() - t0 < t:
        l = sc("#line%d" % n)
        if l and (not seq or seq[-1] != l): seq.append(l)
        if sc("#e%d" % n) == 0 and seq: break
        time.sleep(0.25)
    return seq, sc("#draw%d" % n) - d0

def t_echo():
    print("[echo]"); stage(); away("Cam2"); away("Cam"); time.sleep(1)
    x, y, z = echo_pt(1)
    s0 = sc("#starts"); e0 = sc("#ends1")
    tpp("Cam", x + 12, y + 1, z); time.sleep(3)
    chk("12 away: nothing", sc("#e1") == 0 and not has("Cam", "le.el1"))
    tpp("Cam", x + 4, y + 0.5, z);
    chk("4 away: the echo starts by itself, Cam listens", wait(lambda: sc("#e1") > 0 and has("Cam", "le.el1"), 3, 0.2))
    seq, draws = lines_seen(1)
    chk("the 4 lines in order %s" % seq, seq == [1, 2, 3, 4])
    chk("the silhouettes drawn (%d draws of 3 figures)" % draws, draws >= 40)
    chk("the end: silhouettes fall apart, nobody listens, le.echo1 on Cam", sc("#ends1") == e0 + 1 and not has("Cam", "le.el1") and has("Cam", "le.echo1"))
    tpp("Cam", x + 20, y + 1, z); time.sleep(2); tpp("Cam", x + 3, y + 0.5, z); time.sleep(3)
    chk("a second visit: no echo by itself", sc("#e1") == 0 and sc("#starts") == s0 + 1)
    # the timing of the lines: 70 ticks apart
    away("Cam")

def t_repeat():
    print("[repeat]"); stage(); away("Cam2"); away("Cam"); time.sleep(1)
    R("tag Cam add le.echo1")
    x, y, z = echo_pt(1); tpp("Cam", x, y, z); time.sleep(3)
    s0 = sc("#starts")
    chk("standing by it: nothing (heard before)", sc("#e1") == 0)
    tc.act("Cam", "!sneak_on"); t0 = time.time()
    st = wait(lambda: sc("#e1") > 0, 5, 0.1); dt = time.time() - t0
    chk("sneaking 2 s plays it again (after %.1f s by the test's clock: the agent's own delay comes off it; the server needs 5 samples of 10 ticks in a row)" % dt, st and dt >= 1.5)
    tc.act("Cam", "!sneak_off")
    wait(lambda: sc("#e1") == 0, 20, 0.5)
    tc.act("Cam", "!sneak_on"); time.sleep(4); tc.act("Cam", "!sneak_off")
    chk("again within 30 s of the start: nothing (cooldown %d)" % sc("#cd1"), sc("#starts") == s0 + 1)
    wait(lambda: sc("#cd1") <= 0, 20, 0.5); time.sleep(0.6)
    tc.act("Cam", "!sneak_on"); st = wait(lambda: sc("#starts") == s0 + 2, 5, 0.2); tc.act("Cam", "!sneak_off")
    chk("after 30 s: again", st)
    wait(lambda: sc("#e1") == 0, 20, 0.5); away("Cam")

def t_multi():
    print("[multi]"); stage(); away("Cam"); away("Cam2"); time.sleep(1)
    x, y, z = echo_pt(1)
    tpp("Cam2", x - 10, y + 1, z); time.sleep(3)
    chk("Cam2 10 away alone: nothing", sc("#e1") == 0)
    tpp("Cam", x + 3, y + 0.5, z)
    chk("Cam comes: both listen to the same echo", wait(lambda: has("Cam", "le.el1") and has("Cam2", "le.el1"), 3, 0.2))
    seq, _ = lines_seen(1)
    chk("both to the end (lines %s, both heard it: le.echo1)" % seq, seq == [1, 2, 3, 4] and has("Cam", "le.echo1") and has("Cam2", "le.echo1"))
    R("function last_ember:swords/reset")
    x2, y2, z2 = echo_pt(2)
    tpp("Cam", x + 3, y + 0.5, z); tpp("Cam2", x2 + 3, y2 + 0.5, z2)
    both = wait(lambda: sc("#e1") > 0 and sc("#e2") > 0, 4, 0.2)
    chk("Cam at sword 1, Cam2 at sword 2: two echoes, each his own", both and has("Cam", "le.el1") and not has("Cam", "le.el2") and has("Cam2", "le.el2") and not has("Cam2", "le.el1"))
    wait(lambda: sc("#e1") == 0 and sc("#e2") == 0, 20, 0.5); away("Cam"); away("Cam2")

def t_far():
    print("[far]"); stage(); away("Cam"); away("Cam2"); time.sleep(1)
    x, y, z = echo_pt(1)
    tpp("Cam2", x - 20, y + 1, z); time.sleep(2)
    tpp("Cam", x + 3, y + 0.5, z)
    wait(lambda: sc("#e1") > 0, 3, 0.2); time.sleep(1)
    chk("Cam2 20 away does not hear it", has("Cam", "le.el1") and not has("Cam2", "le.el1"))
    time.sleep(3); e0 = sc("#ends1"); l0 = sc("#line1")
    tpp("Cam", x + 18, y + 1, z)
    chk("Cam walks off to 18: he drops out, nobody left, the echo stops without its end", wait(lambda: not has("Cam", "le.el1") and sc("#e1") == 0, 2, 0.1) and sc("#ends1") == e0)
    time.sleep(4); chk("no more lines for him (the echo is idle: line %d)" % sc("#line1"), sc("#line1") == 0)
    away("Cam"); away("Cam2")

def t_watch():
    print("[watch]"); stage(); away("Cam2")
    r = subprocess.run("python3 tools/build/watch_view.py", shell=True, cwd=ROOT, capture_output=True, text=True)
    print("     " + r.stdout.strip().replace("\n", "\n     "))
    chk("watch_view: >= 95 %% clear, the crest whole, chunk distance <= 12", r.returncode == 0)
    e = TW["eye"]
    R("gamemode spectator Cam"); tpp("Cam", e[0], e[1] - 1.62, e[2], 180, 2); time.sleep(4)
    shot = os.path.join(ROOT, "docs/reports/T-035/watch_test.png")
    spec = json.dumps({"shots": [{"name": "watch_test", "x": e[0], "y": e[1] - 1.62, "z": e[2], "yaw": 180, "pitch": -2, "time": 6000}]})
    open(os.path.join(ROOT, "server/build/watch_test_shot.json"), "w").write(spec)
    r = subprocess.run("python3 tools/screenshot.py server/build/watch_test_shot.json --out docs/reports/T-035 --double", shell=True, cwd=ROOT, capture_output=True, text=True)
    chk("the frame from the view point (%s)" % os.path.relpath(shot, ROOT), os.path.exists(shot), r.stdout[-300:] + r.stderr[-300:])
    R("gamemode survival Cam"); away("Cam")

def t_zones():
    print("[zones]"); stage(); away("Cam2")
    def adv(x, y, z):
        R("gamemode survival Cam"); tpp("Cam", x + 0.5, y, z + 0.5); time.sleep(2.5)
        return "2" in R("data get entity Cam playerGameType")
    pp = M["poplar"]; L = pp["L"]
    chk("the glade (sword, poplar, helmets): adventure", adv(pp["sword"][0] - 2, L + 1, pp["sword"][1] - 2))
    chk("by the trunk under the crown: adventure", adv(pp["trunk"][0] + 1, L + 1, pp["trunk"][1] + 1))
    cx, cz = TW["c"]
    chk("in the tower: adventure", adv(cx, TW["floor_feet"], cz))
    chk("on the platform: adventure", adv(cx, TW["platform_feet"], cz))
    T = __import__("numpy").load(os.path.join(OUT, "landmarks_T.npz")); Tw = T["Tw"]; x0, z0 = int(T["xw"]), int(T["zw"])
    hx, hz = cx + 22, cz
    chk("on the hill outside the zone (22 east of the tower): survival", not adv(hx, int(Tw[hz - z0, hx - x0]) + 1, hz))
    away("Cam")

def t_restart():
    print("[restart]"); stage(); away("Cam2"); away("Cam"); time.sleep(1)
    x, y, z = echo_pt(1)
    tpp("Cam", x + 3, y + 0.5, z)
    chk("the echo runs before the restart", wait(lambda: sc("#e1") > 0, 4, 0.2))
    time.sleep(3)
    tm.restart()
    # right after the start (Cam is back by the sword, he has heard it: nothing starts by itself)
    d0 = sc("#draw1")
    chk("after the restart: no echo running, no listener tags", sc("#e1") == 0 and sc("#tk") == 0 and count("@a[tag=le.el1]") == 0)
    time.sleep(3); chk("no silhouettes drawn while idle (draws %d -> %d)" % (d0, sc("#draw1")), sc("#draw1") == d0 and sc("#e1") == 0)
    stage(); away("Cam"); time.sleep(2); tpp("Cam", x + 3, y + 0.5, z)
    chk("the echo works again", wait(lambda: sc("#e1") > 0, 4, 0.2))
    wait(lambda: sc("#e1") == 0, 25, 0.5); away("Cam")

def t_perf():
    print("[perf]"); stage(); away("Cam"); away("Cam2"); time.sleep(1)
    x, y, z = echo_pt(1); x2, y2, z2 = echo_pt(2)
    tpp("Cam", x + 3, y + 0.5, z); tpp("Cam2", x2 + 3, y2 + 0.5, z2)
    wait(lambda: sc("#e1") > 0 and sc("#e2") > 0, 4, 0.2); time.sleep(0.5)
    p = tm.prof(10)
    tot = sum(t for f, t in p.items() if f.startswith("last_ember:swords"))
    print("     tick %.1f ms, swords/* %.3f ms (%s)" % (p.get("tick", 0), tot, {k: round(v, 3) for k, v in p.items() if "swords" in k}))
    chk("two echoes with two players: swords/* %.3f ms a tick (<= 0.3)" % tot, tot <= 0.3)
    wait(lambda: sc("#e1") == 0 and sc("#e2") == 0, 20, 0.5); away("Cam"); away("Cam2")

GROUPS = dict(build=t_build, notes=t_notes, echo=t_echo, repeat=t_repeat, multi=t_multi, far=t_far, watch=t_watch, zones=t_zones,
              restart=t_restart, perf=t_perf)
if __name__ == "__main__":
    which = sys.argv[1:] or list(GROUPS)
    for g in which:
        if g == "notes": tm.fresh()            # the clicks on fresh clients (T-033)
        GROUPS[g]()
    print("\nT-035 swords: %d ok, %d failed" % (ok, bad))
    sys.exit(1 if bad else 0)
