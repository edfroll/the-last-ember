#!/usr/bin/env python3
"""T-055 checks on the faded tiles of the chapters (tools/gen_biomes.py, function/biomes): what they cost and that none is missed. Cam and Cam2 in the
game, the whole map (world_cache.py final), the server warm. The chapters are back (unfaded) at the end.
  idle     both chapters faded, both players in the Refuge: all functions of biomes/ <= 0.02 ms a tick, while tiles wait and when all are done
  ride     riding (8 blocks a second) over the faded land, tiles waiting ahead and tiles done: <= 0.05
  load     a player comes to a tile that waits (survival, spectator): it changes <= 2 s after its chunks are loaded
  two      two players in two regions when both chapters fade: both see it at once
  many     1500 more tiles that wait (a probe: files only in server/world, taken away again): <= 0.02 in the Refuge
  unfade   faded, back, faded again while tiles still wait: every tile ends as the last word says
  restart  a restart of the server in the middle of the painting: the rest is painted after it, nothing twice
  same     the biomes in the end are those of the code before T-055, cell by cell (its commands out of git run over the same chunks), there and back
Usage: python3 tools/test_fade.py [idle ride load two many unfade same restart]     LE_OLD=<commit>: whose commands `same` runs (5359e051)"""
import importlib.util, json, os, re, subprocess, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, "tools")]
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
R = load("rcon").run; L = load("test_load"); G = load("gen_biomes"); W = load("world_diff"); tm = load("test_bands").tm; BOTH = ("Cam", "Cam2"); ok = bad = 0
FADES = {k: G.fade_tiles(v) for k, v in G.reg["fade"].items()}; HOME = ((.5, 103, 12.5), (8.5, 103, 12.5)); OLD = os.environ.get("LE_OLD", "5359e05104358ae49b3f6d80f465d44996a077ad"); SEEN = {}

def chk(n, c, e=""):
    global ok, bad
    ok += bool(c); bad += not c; print("  ok  " if c else "  FAIL", n, "" if c else e, flush=True)
def num(k): m = re.search(r"has (-?\d+)", R(f"scoreboard players get {k} le.bio")); return int(m.group(1)) if m else None
def passed(c): return "passed" in R(c)
def wait(f, t=10.0, step=.1):
    t0 = time.time()
    while time.time() - t0 < t:
        if f(): return True
        time.sleep(step)
    return bool(f())
def calm(mode="survival"):
    L.base(); L.stand(*HOME); [R(f"gamemode {mode} {p}") for p in BOTH]
def go(p, x, y, z): R(f"execute in minecraft:overworld run tp {p} {x} {y} {z}")
def fade(on=True, *names): [R(f"function last_ember:biomes/gen/{'' if on else 'un'}fade_{n}") for n in names or FADES]
def waiting(n): f = num("#fade_" + n); return [t for t in sorted(FADES[n]) if num("#q_%s_%d_%d" % (n, *t)) != f]
def settle(p="Cam", names=None, most=None):
    """a spectator flies to the tiles that wait until none is left; the number of stops"""
    R(f"gamemode spectator {p}"); n = 0
    for f in names or FADES:
        while num("#bpend_" + f):
            t = waiting(f)
            if not t or n == most: break
            t = t[0]; go(p, t[0] * 32 + 16, 200, t[1] * 32 + 16); n += 1; wait(lambda: num("#q_%s_%d_%d" % (f, *t)) == num("#fade_" + f), 15, .25); time.sleep(1.2)
    return n
def cost(sec=10):
    """all functions of biomes/ in ms a tick: the middle of three measures, and the dearest of them"""
    v = []
    while len(v) < 3:
        q = L.shot(sec)
        if q: b = {f: x[1] for f, x in q.items() if f.startswith("last_ember:biomes/")}; v.append((sum(b.values()), sorted(((round(x, 4), f[18:]) for f, x in b.items()), reverse=True)[:4]))
    v.sort(key=lambda e: e[0]); print("        ", [round(a, 4) for a, _ in v], v[1][1], flush=True); return v[1][0]
def dump():
    """{(chunk x, z, section y): 64 biomes} of every chunk of the tiles, out of the saved world"""
    R("save-all flush"); time.sleep(2); need = {(x * 2 + i, z * 2 + j) for T in FADES.values() for x, z in T for i in (0, 1) for j in (0, 1)}; o = {}
    for r in {(x >> 5, z >> 5) for x, z in need}:
        for c, d in W.region_chunks(os.path.join(ROOT, "server/world/dimensions/minecraft/overworld/region/r.%d.%d.mca" % r)).items():
            if c in need: o.update({(*c, s["Y"]): tuple(W.decode(s["biomes"], 64)) for s in d["sections"] if "biomes" in s})
    assert {k[:2] for k in o} == need, len(need); return o
def differ(a, b): return sum(x != y for k in a.keys() | b.keys() for x, y in zip(a.get(k) or (None,) * 64, b.get(k) or (None,) * 64))
def cell(d, x, y, z): s = d.get((x >> 4, z >> 4, y >> 4)); return s and s[(y >> 2 & 3) * 16 + (z >> 2 & 3) * 4 + (x >> 2 & 3)]
def pure(d, n, t):
    """a place in the tile where the biome changes: (x, y, z, the living one, the faded one); all cells round it are alike (the game blurs the borders)"""
    for x1, y1, z1, x2, y2, z2, a, b in FADES[n][t]:
        for y in range(max(y1, 60) + 4, min(y2, 200) - 4, 8):
            for x in range(x1 + 4, x2 - 4, 4):
                for z in range(z1 + 4, z2 - 4, 4):
                    if all(cell(d, x + i, y + j, z + k) == "last_ember:" + a for i in (-4, 0, 4) for j in (-4, 0, 4) for k in (-4, 0, 4)): return x + 1, y + 1, z + 1, a, b
def base():
    """the living world: what it is and that nothing waits"""
    calm(); fade(False); settle(); calm()
    if "base" not in SEEN: SEEN["base"] = dump()
    return SEEN["base"]

def t_idle():
    print("[idle]"); calm(); fade(); time.sleep(12); n = num("#bpend"); print("        tiles that wait:", n if n is not None else {k: num("#bpend_" + k) for k in FADES}); c = cost(); chk(f"both chapters faded, both in the Refuge, tiles wait: biomes/ {c:.4f} ms a tick (<= 0.02)", c <= .02)
    if num("#bpend") is None: return
    settle(); calm(); time.sleep(8); c = cost(); chk(f"all tiles done: {c:.4f} (<= 0.02)", num("#bpend") == 0 and c <= .02, num("#bpend"))
    a = sorted(L.shot(10).get("last_ember:biomes/safe_sweep", (0, 0)) for _ in range(3))[1]; print("         with everything the sweep of the monsters selects:", round(a[0], 4)); fade(False); settle(); calm()
def ride(p, a, b, z, stop, v=8.0):
    """to and fro between a and b along x, v blocks a second, high enough over the land"""
    r = load("rcon").run; t0 = time.time(); n = abs(b - a)
    while not stop.is_set(): d = (time.time() - t0) * v % (2 * n); r(f"execute in minecraft:overworld run tp {p} {a + (d if d < n else 2 * n - d) * (1 if b > a else -1):.2f} 190 {z}"); time.sleep(.045)
def t_ride():
    print("[ride]"); X = [t[0] * 32 for t in FADES["chapter1"]]; Z = sorted(t[1] * 32 for t in FADES["chapter1"]); z = Z[len(Z) // 2] + 16; row = [t[0] * 32 for t in FADES["chapter1"] if t[1] * 32 + 16 == z]; a, b = min(row), max(row) + 32
    for nm in ("tiles waiting ahead", "the land done"):
        base(); calm()
        if nm == "the land done": fade(); settle("Cam", ["chapter1"]); calm()
        ev = threading.Event(); T = [threading.Thread(target=ride, args=(p, a - 160 + 20 * i, b, z, ev)) for i, p in enumerate(BOTH)]
        if nm != "the land done": fade()
        [t.start() for t in T]; time.sleep(1); c = cost(); ev.set(); [t.join() for t in T]; chk(f"two riders over the faded land, {nm} ({num('#bpend')} wait): {c:.4f} ms a tick (<= 0.05)", c <= .05)
    fade(False); settle(); calm()
def t_load():
    print("[load]"); d = base()
    for mode in ("survival", "spectator", "creative"):
        calm(); time.sleep(2); fade(); v = []
        for n in FADES:
            for t in [t for t in sorted(FADES[n]) if pure(d, n, t) and math_far(t)][::6][:6]:
                if num("#q_%s_%d_%d" % (n, *t)) == 1: continue
                x, y, z, a, b = pure(d, n, t); R(f"gamemode {mode} Cam"); go("Cam", x, 230, z); ch = " ".join("if loaded %d 0 %d" % (t[0] * 32 + i, t[1] * 32 + j) for i in (0, 16) for j in (0, 16)); wait(lambda: passed("execute " + ch), 30, .02); t0 = time.time(); r = wait(lambda: passed(f"execute if biome {x} {y} {z} last_ember:{b}"), 8, .02); v.append(round(time.time() - t0, 2) if r else 99)
        chk(f"{mode}: {len(v)} tiles, the slowest {max(v)} s after its chunks were loaded (<= 2)", len(v) >= 4 and max(v) <= 2, v); calm(); fade(False); settle()
    calm()
def math_far(t): return abs(t[0] * 32) + abs(t[1] * 32) > 350          # not near the Refuge
def t_two():
    print("[two]"); d = base(); P = {}
    for p, n in zip(BOTH, FADES): t = max((t for t in FADES[n] if pure(d, n, t)), key=lambda t: abs(t[0]) + abs(t[1])); P[p] = pure(d, n, t); go(p, P[p][0], 230, P[p][2]); R(f"gamemode survival {p}")
    time.sleep(8); fade(); t0 = time.time(); r = wait(lambda: all(passed("execute if biome %d %d %d last_ember:%s" % (*q[:3], q[4])) for q in P.values()), 6, .05); t1 = time.time() - t0; chk(f"two players {abs(P['Cam'][0] - P['Cam2'][0])} blocks apart: both lands changed in {t1:.1f} s", r and t1 <= 2, t1)
    for p, n in zip(BOTH, FADES):
        x, z = P[p][0], P[p][2]; near = [t for t in FADES[n] if max(abs(t[0] * 32 + 16 - x), abs(t[1] * 32 + 16 - z)) < 90]; chk(f"every tile within 90 of {p} is done ({len(near)})", wait(lambda: all(num("#q_%s_%d_%d" % (n, *t)) == 1 for t in near), 4))
    calm(); fade(False); settle(); calm()
def t_many():
    print("[many]"); calm(); fade(); d = os.path.join(ROOT, "server/world/datapacks/last_ember/data/last_ember/function/biomes/gen"); f = {**G.reg["fade"], "probe": [{"from": "weeping_vale", "to": "blood_vale", "rects": [[-5120, -5120, -3873, -3873]]}]}; n = len(G.fade_tiles(f["probe"]))
    for k, l in G.fade_files(f).items(): p = os.path.join(d, k + ".mcfunction"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write("\n".join(l) + "\n")
    R("reload"); time.sleep(12); R("function last_ember:biomes/gen/init"); R("function last_ember:biomes/gen/fade_probe"); time.sleep(3); w = num("#bpend"); c = cost(); chk(f"{n} more tiles wait (in all {w}), both in the Refuge: {c:.4f} ms a tick (<= 0.02)", w >= 1500 and c <= .02, w)
    subprocess.run([os.path.join(ROOT, "tools/server.sh"), "sync"], capture_output=True); chk("the probe is away", not os.path.exists(os.path.join(d, "fade_probe.mcfunction"))); R("reload"); time.sleep(10)
    [R(f"scoreboard players reset {k}{x} le.bio") for x in ["#fade_probe", "#bpend_probe", "#bver_probe"] + ["#q_probe_%d_%d" % t for t in G.fade_tiles(f["probe"])] + ["#c_probe_%d_%d" % (a, b) for a in range(-80, -60) for b in range(-80, -60)] for k in ("",)]; R("function last_ember:biomes/gen/total"); fade(False); settle(); calm()
def t_unfade():
    print("[unfade]"); a = base(); fade(); settle(); calm(); b = dump(); SEEN["new"] = b; print("         cells of 4 x 4 x 4 that change:", differ(a, b)); fade(False); k = settle(most=2); w = num("#bpend"); fade(); chk(f"back in part ({w} tiles wait after {k} places), faded again: only the tiles that differ wait", 0 < w and num("#bpend") == sum(len(waiting(n)) for n in FADES), (w, num("#bpend")))
    fade(False); fade(); settle(); calm(); d = differ(b, dump()); chk("there again: as after the first time", d == 0 and num("#bpend") == 0, (d, num("#bpend"))); fade(); chk("faded twice: nothing waits", num("#bpend") == 0); fade(False); settle(); calm(); d = differ(a, dump()); chk("back: as before all", d == 0 and num("#bpend") == 0, (d, num("#bpend")))
def t_restart():
    print("[restart]"); a = base(); b = SEEN.get("new")
    if b is None: fade(); settle(); calm(); b = dump(); fade(False); settle(); calm()
    fade(); settle(most=2); w = {n: len(waiting(n)) for n in FADES}; tm.restart(); calm(); time.sleep(3); v = {n: len(waiting(n)) for n in FADES}; chk(f"after the restart the same tiles wait {v}", v == w and num("#bpend") == sum(v.values()), (w, v, num("#bpend"))); settle(); calm(); d = differ(b, dump()); chk("the rest painted: as without a restart", d == 0 and num("#bpend") == 0, (d, num("#bpend"))); fade(False); settle(); calm(); d = differ(a, dump()); chk("back", d == 0, d)
def old_lines():
    g = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, check=True).stdout; p = "datapack/data/last_ember/function/biomes/gen/t/"; o = {1: [], 0: []}
    for f in g("ls-tree", "-r", "--name-only", OLD, p).split():
        for l in g("show", f"{OLD}:{f}").splitlines():
            m = re.search(r"(if|unless) score #fade_\w+ le\.bio matches 1 run (fillbiome .+)", l)
            if m: o[m.group(1) == "if"].append(m.group(2))
    return o
def run_old(lines):
    """the commands of the code before T-055 with their chunks held"""
    by = {}; [by.setdefault(tuple(int(v) for v in (l.split()[1], l.split()[3], l.split()[4], l.split()[6])), []).append(l) for l in lines]; n = 0
    for (x1, z1, x2, z2), L_ in sorted(by.items()):
        R(f"forceload add {x1} {z1} {x2} {z2}"); assert wait(lambda: all(passed(f"execute if loaded {x} 0 {z}") for x in (x1, x2) for z in (z1, z2)), 20, .05), (x1, z1)
        for l in L_: r = R(l); n += "not loaded" in r.lower() or "too big" in r.lower() or "Incorrect" in r
        R(f"forceload remove {x1} {z1} {x2} {z2}")
    assert n == 0, n
def t_same():
    print("[same]"); a = base(); o = old_lines(); print("         commands of the old code:", len(o[1]), len(o[0])); assert o[1] and o[0]; run_old(o[1]); b = dump(); n = differ(a, b); run_old(o[0]); c = dump(); d = differ(a, c); chk(f"the old code: {n} cells change; back: {d} differ from the world before", n > 1000 and d == 0, (n, d))
    fade(); settle(); calm(); e = dump(); d = differ(b, e); chk("the new code: the same biomes, cell by cell", d == 0 and num("#bpend") == 0, d); fade(False); settle(); calm(); d = differ(c, dump()); chk("and back", d == 0, d); SEEN["new"] = b

ALL = "idle ride load two many unfade same restart".split()
if __name__ == "__main__":
    t0 = time.time()
    for w in sys.argv[1:] or ALL: globals()["t_" + w]()
    R("effect clear @a"); R("difficulty easy"); print(f"{ok} ok, {bad} FAILED, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
