#!/usr/bin/env python3
"""T-053: the load of the WHOLE datapack (not the addition of a task), ms a tick: Cam and Cam2 in the game, the server warm (10 minutes at least: the
first minutes of a JVM are twice as slow), the clients stand still during a measure (LE_QUIET_PERF is set here).
  refuge  1. both in the Refuge                                                  <= 0.5 (and by `sprint`, the limit is of that one)
  road    2. both on a road of Р2, nothing taken                                 <= 0.7
  two     3. in two places of Р2: the Harbor and the Eyrie; the lake and the isle <= 1.5
  r1r2    4. one in Р1 (Heather), one in Р2 (the Harbor)                         <= 1.5
  fight   5. the heaviest fight of Р2 (LE_FIGHT: which ones) and the other player elsewhere   <= 2.5
  sprint  1. again without the profiler: `tick sprint 1000` with the datapack and without it (tools/build/r2_load.py)
Usage: python3 tools/test_load.py [refuge road two r1r2 fight sprint]   LE_TOP=15: the dearest functions (their own time, without what they call);
LE_N=5 measures of 10 s, the middle one is printed; LE_OUT=<file>.json: the numbers of the functions (compare: python3 tools/test_load.py diff a.json b.json)"""
import glob, importlib.util, json, os, re, subprocess, sys, time, zipfile
os.environ["LE_QUIET_PERF"] = "1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
R = load("rcon").run; BOTH = ("Cam", "Cam2"); N, TOP = int(os.environ.get("LE_N", 5)), int(os.environ.get("LE_TOP", 0)); bad = 0; OUT = {}
SPOTS = {"refuge": [("the Refuge", (.5, 103, 12.5), (8.5, 103, 12.5), .5)], "road": [("a road of Р2", (-787.5, 75.0, 104.5), (-785.5, 74.5, 103.5), .7)],
         "two": [("the Harbor and the Eyrie", (-1217.5, 84, 191.5), (-1010.5, 141, -429.5), 1.5), ("the lake and the isle", (-930.5, 53, -192.5), (-1366.5, 64, -37.5), 1.5)],
         "r1r2": [("Heather and the Harbor", (70.5, 64, -418.5), (-1217.5, 84, 191.5), 1.5)]}

def shot(sec=10):
    """one measure: {function: [its whole time, its own]} in ms a tick, {} = no profile"""
    d = os.path.join(ROOT, "server/debug/profiling/*.zip"); old = set(glob.glob(d)); R("perf start"); time.sleep(sec + 1); R("perf stop")
    for _ in range(40):
        new = sorted(set(glob.glob(d)) - old)
        if new: break
        time.sleep(0.5)
    else: return {}
    time.sleep(1); t = zipfile.ZipFile(new[-1]).read("server/profiling.txt").decode(); [os.remove(f) for f in new]
    span, ticks = float(re.search(r"Time span: (\d+) ms", t).group(1)), float(re.search(r"Tick span: (\d+) ticks", t).group(1)); ms = lambda p: span * float(p) / 100 / ticks; out, st = {}, []
    for l in t.splitlines():
        m = re.match(r"\[(\d+)\][ |]*(.+?)\(\d+/\d+\) - [0-9.]+%/([0-9.]+)%", l)
        if not m: continue
        dep, nm, v = int(m.group(1)), m.group(2), ms(m.group(3))
        while st and st[-1][0] >= dep: st.pop()
        f = nm[9:] if nm.startswith("function ") else None
        if f and f.startswith(("last_ember:", "#last_ember:")):
            out.setdefault(f, [0, 0]); out[f][1] += v
            if not any(s[1] for s in st): out[f][0] += v                       # a root: what the schedule or a tag called
            for s in reversed(st):
                if s[1]: out[s[1]][1] -= v; break
        else: f = None
        st.append((dep, f))
    return out

def stand(a, b):
    for p, q in zip(BOTH, (a, b)): R(f"gamemode survival {p}"); R(f"effect give {p} minecraft:resistance infinite 255 true"); R(f"effect give {p} minecraft:saturation infinite 0 true"); R(f"effect give {p} minecraft:slow_falling 5 0 true"); R("execute in minecraft:overworld run tp %s %s %s %s" % (p, *q))
def measure(nm, most, n=N):
    global bad
    v = []
    for _ in range(n + 3):
        if len(v) == n: break
        q = shot()
        if q and "2 of" in R("list"): v.append(q)
    tot = sorted(sum(x[0] for x in q.values()) for q in v); mid = tot[len(tot) // 2]; ok = mid <= most; bad += not ok
    print(f"  {'ok  ' if ok else 'FAIL'} {nm}: {mid:.3f} ms a tick (<= {most}); {[round(x, 3) for x in tot]}", flush=True)
    med = lambda f, i: sorted(q.get(f, (0, 0))[i] for q in v)[len(v) // 2]; F = {f: [med(f, 0), med(f, 1)] for q in v for f in q}; OUT[nm] = {"total": mid, "f": F}
    if TOP:
        for f, x in sorted(F.items(), key=lambda e: -e[1][1])[:TOP]: print(f"         {x[1]:.4f}  {f}")
def base():
    for c in ("weather clear 100000", "gamerule advance_time false", "time set 6000", "difficulty normal", "function last_ember:contract/gen/reset_all", "gamerule send_command_feedback true", "execute as @a run function last_ember:sleep/set_awake {ticks:0}"): R(c)
def fight():
    """every fight of Р2 by Cam alone (he cannot die and is not pushed), Cam2 in the Eyrie; LE_FIGHT=a,b: only these"""
    sys.path[:0] = [os.path.join(ROOT, "tools/build"), os.path.join(ROOT, "tools")]; import fight_r2 as F
    for k in os.environ.get("LE_FIGHT", "dragon,keeper,ice,widow,captain,band,ghoul,centipede,maiden").split(","):
        base(); foe = None
        if k == "dragon":
            import thorns_fight; T = thorns_fight.T; T.stage(True); T.quiet(); [T.away(p) for p in BOTH]; T.roof("Cam", thorns_fight.CX, thorns_fight.CZ); ok = T.wait(lambda: thorns_fight.d("st") == 1, 15, .05); on = lambda: thorns_fight.d("st") == 1; end = lambda: thorns_fight.F("reset")
        else:
            foe = F.FOES[k](); foe.start(("Cam",)); F.gear("Cam", foe); ok = foe.go(("Cam",)); F.ready("Cam", foe); on, end = foe.on, foe.end
        q = SPOTS["two"][0][2]; R(f"execute in minecraft:overworld run tp Cam2 {q[0]} {q[1]} {q[2]}"); R("gamemode survival Cam2")
        for p in BOTH: R(f"effect give {p} minecraft:resistance infinite 255 true"); R(f"effect give {p} minecraft:saturation infinite 0 true"); R(f"attribute {p} minecraft:knockback_resistance base set 1")
        time.sleep(12)
        if not (ok and on()): print(f"  FAIL {k}: no fight"); globals()["bad"] += 1
        else: measure(f"the fight: {k}, the other in the Eyrie", 2.5, 3); on() or print("         (the fight was over before the last measure)")
        R("effect clear @a"); [R(f"attribute {p} minecraft:knockback_resistance base set 0") for p in BOTH]; end(); time.sleep(2)
def sprint():
    base(); stand(*SPOTS["refuge"][0][1:3]); r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build/r2_load.py"), ".5", "103", "12.5", "8.5", "103", "12.5"], capture_output=True, text=True, env=dict(os.environ, LE_N=os.environ.get("LE_N", "8"))); print(r.stdout + r.stderr[-500:]); R("difficulty normal")
def diff(a, b):
    a, b = json.load(open(a)), json.load(open(b))
    for k in a:
        if k not in b: continue
        A, B = a[k]["f"], b[k]["f"]; print(f"{k}: {a[k]['total']:.3f} -> {b[k]['total']:.3f}"); n = lambda D, f: D.get(f, (0, 0))[1]
        for f in sorted(set(A) | set(B), key=lambda f: -max(n(A, f), n(B, f)))[:TOP or 15]: print(f"   {n(A, f):.4f} -> {n(B, f):.4f}  {f}")

if __name__ == "__main__":
    if sys.argv[1:2] == ["diff"]: diff(*sys.argv[2:4]); sys.exit()
    for w in sys.argv[1:] or ["refuge", "road", "two", "r1r2", "fight", "sprint"]:
        if w in ("sprint", "fight"): globals()[w](); continue
        for nm, a, b, most in SPOTS[w]: base(); stand(a, b); time.sleep(15); measure(nm, most)
    if os.environ.get("LE_OUT"): json.dump(OUT, open(os.environ["LE_OUT"], "w"))
    sys.exit(1 if bad else 0)
