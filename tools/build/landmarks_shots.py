#!/usr/bin/env python3
"""T-035: the frames of the report (docs/reports/T-035/*.jpg, 1280 wide) from the dev client Cam (the camera, spectator).
  python3 tools/build/landmarks_shots.py [name ...]        (no names: all)
Frames: poplar_trail (the Sword in the Poplars from the trail), poplar_glade (the glade near, day, low autumn sun), poplar_echo (the echo
at night: the silhouettes), note_window (the window of the note, with the HUD), hill_rocks (T-035b: a slope close up with its outcrops), hill_ridge (the hill with the tower from the mouth of the
Dragon Ridge), tower (the tower near), wall_day / wall_dusk (from the view point on the Wall, render distance 12), echo_hill (the echo on
the Hill of Three Swords)."""
import importlib.util, json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def load(n, path):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon", "tools/rcon.py")
R = rc.run
OUT = os.path.join(ROOT, "docs/reports/T-035"); os.makedirs(OUT, exist_ok=True)
CL = os.path.join(ROOT, "server/client")
R1 = os.path.join(ROOT, "server/build/r1")
M = json.load(open(os.path.join(R1, "landmarks.json"))); HJ = json.load(open(os.path.join(R1, "heather.json")))
SW = {int(k): v for k, v in M["swords"].items()}; TW = M["tower"]; PP = M["poplar"]
def yawpitch(f, t):
    dx, dy, dz = t[0] - f[0], t[1] - f[1], t[2] - f[2]
    return math.degrees(math.atan2(-dx, dz)), -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
def jpg(name):
    from PIL import Image
    src = os.path.join(CL, "screenshots", name + ".png")
    if os.path.exists(src): Image.open(src).convert("RGB").resize((1280, 720)).save(os.path.join(OUT, name + ".jpg"), quality=82); os.remove(src)
LAST = [0.0]
def act(a):
    d = os.path.join(CL, "shot-done.txt")
    if os.path.exists(d): os.remove(d)
    open(os.path.join(CL, "shot-request.txt"), "w").write(a + "\n")
    for _ in range(80):
        time.sleep(0.05)
        if os.path.exists(d): return
def snap(name, mode="clean"):
    t = LAST[0] + 12.5 - time.time()
    if t > 0: time.sleep(t)
    d = os.path.join(CL, "shot-done.txt")
    if os.path.exists(d): os.remove(d)
    open(os.path.join(CL, "shot-request.txt"), "w").write(f"{name} {1 if mode == 'keep' else 0} {mode}\n")
    for _ in range(120):
        if os.path.exists(d): break
        time.sleep(0.5)
    time.sleep(0.6); LAST[0] = time.time(); jpg(name); print("  shot", name, flush=True)
def place(f, t, nv=False):
    R("gamemode spectator Cam"); yw, pt = yawpitch((f[0], f[1] + 1.62, f[2]), t)
    R("effect give Cam minecraft:night_vision infinite 0 true" if nv else "effect clear Cam minecraft:night_vision")
    R(f"tp Cam {f[0]} {f[1]} {f[2]} {yw:.1f} {pt:.1f}")
def shot(name, f, t, settle=8, nv=False, tm=6000):
    R(f"time set {tm}"); place(f, t, nv); time.sleep(settle); snap(name)

L = PP["L"]; xc, zb = PP["sword"]; tx, tz = PP["trunk"]
SWORD = (xc + 0.5, L + 9, zb + 0.5)
r1j = json.load(open(os.path.join(R1, "r1.json")))
tr = [t for t in r1j["trails"] if t["a"] == "R" and t["b"] == 6][0]["cells"]
best = M.get("poplar_trail_cell") or min(tr, key=lambda c: math.hypot(c[0] - xc, c[1] - zb))
SHOTS = {}
TV = json.load(open(os.path.join(R1, "landmarks_trail_view.json")))         # the trail cell nearest the sword that sees the crown and the pommel
SHOTS["poplar_trail"] = lambda: shot("poplar_trail", (TV["cell"][0] + 0.5, TV["feet"], TV["cell"][1] + 0.5), (tx + 0.5, L + 13, tz + 0.5), settle=10, tm=4500)
SHOTS["poplar_glade"] = lambda: shot("poplar_glade", (xc + 1.5, L + 3.0, zb - 11.5), (xc + 1.0, L + 8, zb + 0.5), tm=10800)
def echo_shot(n, name, f, t, tm=18000):
    R(f"time set {tm}"); place(f, t, nv=False); time.sleep(8)
    R("function last_ember:swords/reset"); e = SW[n]["echo"]
    R("execute in minecraft:overworld positioned %s %s %s run function last_ember:swords/gen/start_%d" % (e["x"] + 0.5, e["y"], e["z"] + 0.5, n))
    R(f"tag Cam add le.el{n}")
    time.sleep(4.2)                                    # into the second line (the second voice brighter)
    LAST[0] = 0; snap(name)
    R("function last_ember:swords/reset")
SHOTS["poplar_echo"] = lambda: echo_shot(1, "poplar_echo", (xc + 0.5, L + 1.0, zb - 9.5), (xc + 0.5, L + 2.5, zb - 1))
def note_window():
    q = SW[1]["note"]; st = q["stand"]
    R("time set 6000"); R("gamemode survival Cam"); R(f"tp Cam {st[0] + 0.5} {st[1]} {st[2] + 0.5}"); time.sleep(4)
    R(f"execute as Cam at @s anchored eyes run tp @s ~ ~ ~ facing {q['x']} {q['y'] + 0.15} {q['z']}"); time.sleep(1)
    R("function last_ember:swords/gen/open_1"); R("execute as Cam run function last_ember:swords/gen/open_1"); time.sleep(2)
    snap("note_window", "keep"); act("!sneak_off"); time.sleep(1); R("gamemode spectator Cam")
SHOTS["note_window"] = note_window
cx, cz = TW["c"]; pf = TW["platform_feet"]
mouth = HJ.get("mouth") or [128, -576]
SHOTS["hill_ridge"] = lambda: shot("hill_ridge", (mouth[0] + 0.5, HJ.get("mouth_y", 84) + 3, mouth[1] - 2.5), (cx + 0.5, pf - 8, cz + 0.5), settle=12, tm=5000)
SHOTS["tower"] = lambda: shot("tower", (cx + 12.5, pf - 6, cz + 14.5), (cx + 0.5, pf - 4, cz + 0.5), tm=9000)
def hill_rocks():
    """T-035b: a slope close up with its rock outcrops: the highest ledge on the north / east / west, from further down the slope"""
    import math
    ls = [l for l in M.get("outcrops", {}).get("ledges_at", []) if not 45 < math.degrees(math.atan2(l[1] - cz, l[0] - cx)) % 360 < 135]
    x, z, hg, t = max(ls, key=lambda l: (l[2], -abs(math.hypot(l[0] - cx, l[1] - cz) - 26)))
    a = math.atan2(z - cz, x - cx); d = 9
    f = (x + 0.5 + d * math.cos(a) + 3 * math.sin(a), t - 3, z + 0.5 + d * math.sin(a) - 3 * math.cos(a))
    shot("hill_rocks", f, (x + 0.5 - 6 * math.cos(a), t + 3, z + 0.5 - 6 * math.sin(a)), settle=10, tm=5500)
SHOTS["hill_rocks"] = hill_rocks
e = TW["eye"]
SHOTS["wall_day"] = lambda: shot("wall_day", (e[0] - 0.3, e[1] - 1.62, e[2]), (e[0] - 0.3, 175, -850), settle=16, tm=6000)
SHOTS["wall_dusk"] = lambda: shot("wall_dusk", (e[0] - 0.3, e[1] - 1.62, e[2]), (e[0] - 0.3, 175, -850), settle=12, tm=12600)
e2 = SW[2]["echo"]
SHOTS["echo_hill"] = lambda: echo_shot(2, "echo_hill", (e2["x"] + 0.5, e2["y"] + 0.5, e2["z"] + 8.5), (e2["x"] + 1.5, e2["y"] + 1.2, e2["z"] - 1.5))

if __name__ == "__main__":
    names = sys.argv[1:] or list(SHOTS)
    R("gamerule advance_time false"); R("gamerule locator_bar false"); R("weather clear 100000"); R("gamemode spectator Cam2")
    for n in names: SHOTS[n]()
    R("time set 6000")
