#!/usr/bin/env python3
"""T-038: the frames of the report (docs/reports/T-038/*.jpg, 1280 wide) from the dev client Cam (the camera, spectator).
  python3 tools/build/hollow_oak_shots.py [name ...]        (no names: all)
Frames: oak_day / oak_dusk (the oak from outside), oak_from_trail (from the nearest trail cell of R -> 6), first_pendant (the first
pendant from the trail), entrance (the way in between the roots), shop (inside), dealer (at the counter), trade_window (with the HUD),
nest (the upper tier)."""
import importlib.util, json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def load(n, path):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon", "tools/rcon.py")
R = rc.run
OUT = os.path.join(ROOT, "docs/reports/T-038"); os.makedirs(OUT, exist_ok=True)
CL = os.path.join(ROOT, "server/client")
R1 = os.path.join(ROOT, "server/build/r1")
M = json.load(open(os.path.join(R1, "hollow_oak.json")))
def yawpitch(f, t):
    dx, dy, dz = t[0] - f[0], t[1] - f[1], t[2] - f[2]
    return math.degrees(math.atan2(-dx, dz)), -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
ZOOM = {"first_pendant"}
def jpg(name):
    from PIL import Image
    src = os.path.join(CL, "screenshots", name + ".png")
    if not os.path.exists(src): return
    im = Image.open(src).convert("RGB")
    im.resize((1280, 720)).save(os.path.join(OUT, name + ".jpg"), quality=82)
    if name in ZOOM:                                              # the middle quarter of the source, 2x (real pixels, no marks)
        w, h = im.size; im.crop((w * 3 // 8, h * 3 // 8, w * 5 // 8, h * 5 // 8)).resize((1280, 720)).save(os.path.join(OUT, name + "_zoom.jpg"), quality=82)
    os.remove(src)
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

CX, CZ = M["axis"]; L = M["L"]; TOP = M["top"]; SX, SY, SZ = M["seat"]
TC = M["trail_cell"]
def feet_at(x, z):
    """the feet on a trail cell (r1.json prof: x + .5, z + .5, feet)"""
    r1j = json.load(open(os.path.join(R1, "r1.json")))
    pr = [q for t in r1j["trails"] + r1j.get("spurs", []) for q in t.get("prof", [])]
    return min(pr, key=lambda q: math.hypot(q[0] - x - 0.5, q[1] - z - 0.5))[2]
SHOTS = {}
OAK = (CX + 0.5, L + 14, CZ + 0.5)
VIEW = [None]
def view():
    if VIEW[0] is None:
        V = load("hollow_oak_view", "tools/build/hollow_oak_view.py")
        VIEW[0] = (V, V.grid((CX - 60, CZ - 80, CX + 40, CZ + 60), 40, 230))
    return VIEW[0]
def free(G, x, y, z):
    A, x1, z1, y1 = G
    return not any(A[int(y + dy) - y1, int(z // 1) + dz - z1, int(x // 1) + dx - x1] for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (0, 1, 2))
OAKCAM = [None]
def oak_cam():
    """a camera point 18..34 from the axis, 4..22 over L, in air (3x3x3), with clear rays to the trunk at L+4, L+12 and the top"""
    if OAKCAM[0]: return OAKCAM[0]
    import numpy as np
    V, G = view(); best = None
    tg = [(CX + 0.5, L + 4, CZ + 0.5), (CX + 0.5, L + 12, CZ + 0.5), (CX + 0.5, TOP - 1, CZ + 0.5)]
    for r in range(18, 35, 2):
        for a in range(0, 360, 10):
            x = CX + 0.5 - r * math.sin(math.radians(a)); z = CZ + 0.5 + r * math.cos(math.radians(a))
            for h in range(4, 23, 2):
                y = L + h
                if not free(G, x, y, z): continue
                e = np.array([[x, y + 1.62, z]])
                if any(V.blocked(G, e, t, ignore=(CX - 5, CZ - 5, CX + 5, CZ + 5))[0] for t in tg): continue
                sc = h * 1.0 + r * 0.3                                # low and near first
                if best is None or sc < best[0]: best = (sc, (x, y, z))
    OAKCAM[0] = best[1] if best else (CX + 0.5 - 17, L + 3.0, CZ + 0.5 + 12); print("  oak camera", OAKCAM[0], flush=True)
    return OAKCAM[0]
def oak_out(name, tm):
    shot(name, oak_cam(), (CX + 0.5, L + 13, CZ + 0.5), settle=10, tm=tm)
SHOTS["oak_day"] = lambda: oak_out("oak_day", 5500)
SHOTS["oak_dusk"] = lambda: oak_out("oak_dusk", 12700)
def from_trail():
    fy = feet_at(TC[0], TC[1]); shot("oak_from_trail", (TC[0] + 0.5, fy, TC[1] + 0.5), (CX + 0.5, TOP - 4, CZ + 0.5), settle=12, tm=6000)
SHOTS["oak_from_trail"] = from_trail
def first_pendant():
    """from the nearest trail cell that sees it (the eyes of hollow_oak_view)"""
    import numpy as np
    p = M["pendants"][0]; V, G = view(); pt = (p["x"], p["y"], p["z"])
    E = V.near(V.trail_eyes(), p["x"], p["z"], 40); E = E[~V.blocked(G, E, pt, skip_end=0.3)]
    e = E[np.argmin(np.hypot(E[:, 0] - p["x"], E[:, 2] - p["z"]))]; print("  first pendant seen from", e, flush=True)
    shot("first_pendant", (e[0], e[1] - V.EYE, e[2]), pt, settle=10, tm=6000)
SHOTS["first_pendant"] = first_pendant
def pendant_close():
    """the first pendant at 4 blocks, from the way side"""
    p = M["pendants"][0]; V, G = view(); w = M["pendants"][1]["way"]
    dx, dz = w[0] + 0.5 - p["x"], w[1] + 0.5 - p["z"]; d = math.hypot(dx, dz) or 1
    f = (p["x"] + 2.5 * dx / d, p["y"] - 1.9, p["z"] + 2.5 * dz / d)
    shot("pendant_close", f, (p["x"], p["y"], p["z"]), settle=8, tm=6000)
SHOTS["pendant_close"] = pendant_close
def entrance():
    t = M["threshold"][1]; c = M["corridor_end"]
    shot("entrance", (c[0] - 2.5, t[1] + 0.2, c[1] + 0.5 - 0.6), (t[0] + 2.5, t[1] + 1.4, t[2] + 0.5), settle=8, tm=7000)
SHOTS["entrance"] = entrance
def shop():
    shot("shop", (CX - 2.0, L + 1.0, CZ - 2.0), (SX + 0.5, L + 2.0, SZ + 0.5), settle=8, tm=7000)
SHOTS["shop"] = shop
def dealer():
    shot("dealer", (CX + 0.5, L + 1.0, CZ + 0.5), (SX + 0.5, L + 2.2, SZ + 0.5), settle=8, tm=7000)
SHOTS["dealer"] = dealer
def trade_window():
    R("time set 7000"); R("gamemode adventure Cam"); R(f"tp Cam {CX + 0.5} {L + 1} {CZ + 0.5}"); time.sleep(4)
    R(f"execute as Cam at @s anchored eyes run tp @s ~ ~ ~ facing {SX + 0.5} {L + 2.6} {SZ + 0.5}"); time.sleep(1.5)
    R("give Cam minecraft:nautilus_shell[minecraft:custom_data={le_trophy:\"r1\"},minecraft:max_stack_size=16] 4"); R("give Cam minecraft:string 16")
    act("!use"); time.sleep(4); snap("trade_window", "keep"); act("!sneak_off"); time.sleep(1); R("clear Cam"); R("gamemode spectator Cam")
SHOTS["trade_window"] = trade_window
def nest():
    n = M["nest"]; w = M["window"][0]
    shot("nest", (CX - 2.0, n[1] + 0.2, CZ - 0.5), (w[0] + 0.5, n[1] + 1.2, w[2] + 0.5), settle=8, tm=7000)
SHOTS["nest"] = nest

if __name__ == "__main__":
    names = sys.argv[1:] or list(SHOTS)
    R("gamerule advance_time false"); R("gamerule locator_bar false"); R("weather clear 100000"); R("gamemode spectator Cam2")
    R(f"forceload add {CX - 48} {CZ - 64} {CX + 16} {CZ + 64}")
    for n in names: SHOTS[n]()
    R(f"forceload remove {CX - 48} {CZ - 64} {CX + 16} {CZ + 64}")
    R("time set 6000")
