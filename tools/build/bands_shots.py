#!/usr/bin/env python3
"""T-036: the frames of the report (docs/reports/T-036/*.jpg, 1280x720) from the dev client Cam (the camera, spectator; Cam2 is sent away).
  python3 tools/build/bands_shots.py [name ...]        (no names: all, in this order)
Frames: camp<k>_live / camp<k>_gone (each camp in both states: the band put into camp k by bands/reset + #camp, the camp shows its state
when nobody is within 48, then the camera comes), camp1_night (the fire at night), palm (the palm sign close), trace<n> (each trace; trace4
= the hanging oak with the C4 sign), prisoner, map_hand (the scrap of the map in the hand, with the HUD), mill_day (the mill from the
ravine), wheel_slot (the wheel and the slot behind it), cellar (One-Hand in the cellar), secret (the secret room); T-036b: mill_ravine (the
stream, the wheel and the mill from the ravine), mill_inside (the ground floor), footpath* (the band's footpath to camp 3). At the end the band is
put back into camp 1 (bands/reset) and the mill reset."""
import importlib.util, json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def load(n, path):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon", "tools/rcon.py")
R = rc.run
OUT = os.path.join(ROOT, "docs/reports/T-036"); os.makedirs(OUT, exist_ok=True)
CL = os.path.join(ROOT, "server/client")
M = json.load(open(os.path.join(ROOT, "server/build/r1/bands.json")))
S = M["sites"]; MP = M["mill"]; GEN = M["gen"]
FAR = (0.5, 120, 0.5)
FRONT = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}
def yawpitch(f, t):
    dx, dy, dz = t[0] - f[0], t[1] - f[1], t[2] - f[2]
    return math.degrees(math.atan2(-dx, dz)), -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
def jpg(name):
    from PIL import Image
    src = os.path.join(CL, "screenshots", name + ".png")
    if os.path.exists(src): Image.open(src).convert("RGB").resize((1280, 720)).save(os.path.join(OUT, name + ".jpg"), quality=82); os.remove(src)
    else: print("  MISSING", name, flush=True)
LAST = [0.0]
def act(a):
    d = os.path.join(CL, "shot-done.txt")
    if os.path.exists(d): os.remove(d)
    open(os.path.join(CL, "shot-request.txt"), "w").write(a + "\n")
    for _ in range(80):
        time.sleep(0.05)
        if os.path.exists(d): return
def snap(name, hud=False):
    t = LAST[0] + 12.5 - time.time()
    if t > 0: time.sleep(t)
    d = os.path.join(CL, "shot-done.txt")
    if os.path.exists(d): os.remove(d)
    open(os.path.join(CL, "shot-request.txt"), "w").write(f"{name} {1 if hud else 0} clean\n")
    for _ in range(120):
        if os.path.exists(d): break
        time.sleep(0.5)
    time.sleep(0.6); LAST[0] = time.time(); jpg(name); print("  shot", name, flush=True)
def place(f, t, nv=False):
    R("gamemode spectator Cam"); yw, pt = yawpitch((f[0], f[1] + 1.62, f[2]), t)
    R("effect give Cam minecraft:night_vision infinite 0 true" if nv else "effect clear Cam minecraft:night_vision")
    R(f"tp Cam {f[0]:.2f} {f[1]:.2f} {f[2]:.2f} {yw:.1f} {pt:.1f}")
def shot(name, f, t, settle=8, nv=False, tm=6000):
    R(f"time set {tm}"); place(f, t, nv); time.sleep(settle); snap(name)
def score(k):
    import re
    m = re.search(r"has (-?\d+)", R(f"scoreboard players get {k} le.bd")); return int(m.group(1)) if m else None
def away():
    for p in ("Cam", "Cam2"): R(f"gamemode spectator {p}"); R(f"tp {p} {FAR[0]} {FAR[1]} {FAR[2]}")
def fl(k, on=True):
    r = S["camp_%d" % k]["rect"]
    R("forceload %s %d %d %d %d" % ("add" if on else "remove", r[0] - 16, r[1] - 16, r[2] + 16, r[3] + 16))
def flm(on=True):
    c = MP["cellar"]; R("forceload %s %d %d %d %d" % ("add" if on else "remove", -270, -320, c[2] + 4, c[3] + 4))
def band_in(k):
    """the band rests full in camp k; all three camps loaded until their states follow (live k, gone the others)"""
    away(); time.sleep(0.5)
    for j in (1, 2, 3): fl(j)
    R("function last_ember:bands/reset")
    if k != 1: R(f"scoreboard players set #camp le.bd {k}"); R("function last_ember:bands/save")
    for _ in range(40):
        time.sleep(0.5)
        if all(score("#cs%d" % j) == (1 if j == k else 0) for j in (1, 2, 3)): break
    else: print("  camp states not reached", [score("#cs%d" % j) for j in (1, 2, 3)], flush=True)
    time.sleep(3)
def site_t(site):
    s = S[site]; r = s["rect"]; return ((r[0] + r[2] + 1) / 2, s["L"] + 1.5, (r[1] + r[3] + 1) / 2)
def view(site, d=13, up=6, side=3):
    """a point in front of the site (its facing), d out and up, a little to the side; the target its centre"""
    s = S[site]; r = s["rect"]; cx, cz = (r[0] + r[2] + 1) / 2, (r[1] + r[3] + 1) / 2; fx, fz = FRONT[s["facing"]]
    hx, hz = (r[2] - r[0] + 1) / 2, (r[3] - r[1] + 1) / 2; ext = abs(fx) * hx + abs(fz) * hz
    f = (cx + fx * (ext + d) - fz * side, s["L"] + up, cz + fz * (ext + d) + fx * side)
    return f, (cx, s["L"] + 1.5, cz)

sys.path.insert(0, os.path.join(ROOT, "tools/build"))
import worldblocks
CLEAR = ("minecraft:air", "minecraft:cave_air", "minecraft:short_grass", "minecraft:tall_grass", "minecraft:fern", "minecraft:large_fern",
         "minecraft:short_dry_grass", "minecraft:tall_dry_grass", "minecraft:dead_bush", "minecraft:light", "minecraft:snow", "minecraft:bush",
         "minecraft:leaf_litter", "minecraft:firefly_bush", "minecraft:water")
def clear(b): return b is None or b.split("[")[0] in CLEAR or "flower" in b or "tulip" in b or "poppy" in b or "dandelion" in b
def best_view(t, ds, hs, prefer=None, r=26):
    """the camera point that sees the target t with the fewest blocking blocks on the ray (the saved world): directions every 15 degrees,
    distances ds, heights hs over the ground under the camera; the camera's cell and the one above free, not in water; prefer: a direction
    (dx, dz) that wins a tie and costs less (the front of a site)"""
    R("save-all flush"); time.sleep(2)
    x0, z0 = int(math.floor(t[0])), int(math.floor(t[2]))
    W = worldblocks.World(x0 - r, z0 - r, x0 + r, z0 + r, int(t[1]) - 12, int(t[1]) + 30)
    best = None
    for a in range(0, 360, 15):
        dx, dz = -math.sin(math.radians(a)), math.cos(math.radians(a))
        for d in ds:
            cx, cz = t[0] + dx * d, t[2] + dz * d; ix, iz = int(math.floor(cx)), int(math.floor(cz))
            g = None
            for y in range(int(t[1]) + 28, int(t[1]) - 12, -1):
                b = W.get(ix, y, iz)
                if b is not None and not clear(b) or b is not None and "water" in b: g = y; break
            if g is None: continue
            for h in hs:
                cy = g + h; e = (cx, cy + 1.62, cz)
                if not (clear(W.get(ix, cy, iz)) and clear(W.get(ix, cy + 1, iz))) or "water" in (W.get(ix, cy + 1, iz) or ""): continue
                n = 0; L = math.dist(e, t); k = int(L / 0.25)
                for i in range(2, k - 2):
                    q = [e[j] + (t[j] - e[j]) * i / k for j in range(3)]
                    if not clear(W.get(*(int(math.floor(v)) for v in q))): n += 1
                cost = n * 10 + h * 0.3 + d * 0.05 - (6 if prefer and dx * prefer[0] + dz * prefer[1] > 0.7 else 0)
                if best is None or cost < best[0]: best = (cost, (cx, cy, cz), n)
    print("  view", t, "blocked", best[2] if best else None, flush=True)
    return best[1] if best else None
def vshot(name, t, ds=(10, 13, 16), hs=(2, 4, 7), prefer=None, tm=5000, settle=10, nv=False):
    f = best_view(t, ds, hs, prefer)
    if f: shot(name, f, t, settle=settle, tm=tm, nv=nv)

SHOTS = {}
HS = {2: (7, 10, 13)}                                  # camp 2 under its rock: from higher up
def camps():
    for k in (1, 2, 3):
        band_in(k)
        vshot("camp%d_live" % k, site_t("camp_%d" % k), hs=HS.get(k, (2, 4, 7)), prefer=FRONT[S["camp_%d" % k]["facing"]])
        if k == 1:
            fx, fy, fz = S["camp_1"]["fire"]; vshot("camp1_night", (fx + 0.5, fy + 0.6, fz + 0.5), ds=(6, 8, 10), hs=(1, 2, 4), tm=18000, settle=6)
            p = S["camp_1"]["palm"][0]; fx, fz = FRONT[S["camp_1"]["facing"]]
            vshot("palm", (p[0], p[1] - 1.5, p[2] + 0.5), ds=(5, 7, 9), hs=(1, 2, 3), prefer=(fx, fz), tm=6000, settle=5)
            px, py, pz = GEN["prisoner"]
            vshot("prisoner", (px, py + 1.3, pz), ds=(3, 4, 5), hs=(0, 1, 2), tm=6000, settle=5)
        for j in ((2, 3) if k == 1 else (1,) if k == 2 else ()):
            vshot("camp%d_gone" % j, site_t("camp_%d" % j), hs=HS.get(j, (2, 4, 7)), prefer=FRONT[S["camp_%d" % j]["facing"]])
    band_in(1)
    for j in (1, 2, 3): fl(j, False)
SHOTS["camps"] = camps
def traces():
    for n in range(1, 6):
        s = "trace_%d" % n; r = S[s]["rect"]; R("forceload add %d %d %d %d" % (r[0] - 16, r[1] - 16, r[2] + 16, r[3] + 16))
        vshot("trace%d" % n, site_t(s), ds=(7, 9, 12), hs=(3, 5, 7) if n == 5 else (2, 3, 5), prefer=FRONT[S[s]["facing"]], tm=5500)
        R("forceload remove %d %d %d %d" % (r[0] - 16, r[1] - 16, r[2] + 16, r[3] + 16))
SHOTS["traces"] = traces
def map_hand():
    away(); R("time set 6000"); R("gamemode survival Cam"); R("clear Cam")
    R("effect give Cam minecraft:resistance infinite 4 true"); mx, my, mz = GEN["map"]; R(f"tp Cam {mx} {my - 1} {mz + 2.5} 180 20")
    R("loot replace entity Cam hotbar.0 loot last_ember:bands/mill_map"); R("item replace entity Cam weapon.offhand with minecraft:air")
    time.sleep(5); snap("map_hand", hud=True)
    R("clear Cam"); R("effect clear Cam"); R("gamemode spectator Cam")
SHOTS["map_hand"] = map_hand
def mill():
    away(); flm(); time.sleep(1)
    R("function last_ember:treasury/gen/mill/reset"); R("function last_ember:bands/reset"); time.sleep(3)
    sx, sy, sz = MP["slot"]; wx, wy, wz = MP["wheel"]
    vshot("mill_day", (-248.5, 118, -301.5), ds=(16, 20, 24), hs=(2, 4, 6), prefer=(-1, 0), settle=12)
    vshot("wheel_slot", (sx + 0.5, sy + 1.5, sz - 0.5), ds=(5, 7, 9), hs=(0, 1, 2), prefer=(0, -1), settle=8)
    st = MP["seat"]; shot("cellar", (st[0] - 5.0, st[1] + 0.3, st[2] - 2.6), (st[0], st[1] + 1.4, st[2]), settle=8, tm=6000)
    x1, z1, x2, z2 = MP["secret"]; shot("secret", (x2 + 0.3, 104.2, z1 + 0.7), ((x1 + x2) / 2 - 1, 104.8, z2), settle=6, tm=6000)
    flm(False)
SHOTS["mill"] = mill
def mill2():
    """T-036b: the mill from the ravine (the stream, the wheel in its race, the mill with its fallen roof) and the ground floor inside"""
    away(); flm(); time.sleep(1)
    R("function last_ember:treasury/gen/mill/reset"); R("function last_ember:bands/reset"); time.sleep(3)
    wx, wy, wz = MP["wheel"]
    vshot("mill_ravine", (wx + 0.5, wy + 0.5, wz - 0.4), ds=(10, 12, 14, 17), hs=(1, 2, 4), prefer=(-0.45, -0.9), settle=12)
    fx, fy, fz = MP["mill_floor"]         # (the NE corner inside: the millstones on the right, the sacks ahead, the bin, the roof's hole over)
    shot("mill_inside", (fx + 0.1, fy, fz - 2.2), (fx - 4.5, fy + 1.9, fz + 1.3), settle=8, tm=6000)
    flm(False)
SHOTS["mill2"] = mill2
def footpath():
    """T-036b: the band's footpath to camp 3 (the middle of it, from above at its side) and its traces near the camp"""
    tm = M["trail"]; pth = tm["path"]; R("forceload add %d %d %d %d" % (min(p[0] for p in pth) - 8, min(p[1] for p in pth) - 8, max(p[0] for p in pth) + 8, max(p[1] for p in pth) + 8))
    time.sleep(3)
    for name, n in (("footpath", len(pth) // 2), ("footpath_start", 12)):
        x, z, v = pth[n]; vshot(name, (x + 0.5, v / 2 + 1.2, z + 0.5), ds=(7, 9, 11), hs=(3, 5, 7), tm=5000, settle=10)
    st_ = tm["traces"]["stake"]; cl = tm["traces"]["cloth"]
    t_ = ((st_[0] + cl[0]) / 2 + 0.5, (st_[1] + cl[1]) / 2 + 0.5, (st_[2] + cl[2]) / 2 + 0.5)
    vshot("footpath_traces", t_, ds=(5, 7, 9), hs=(2, 3, 4), tm=5000, settle=10)
    ax, ay, az = GEN["trail_arrow"]
    vshot("footpath_arrow", (ax, ay + 0.1, az), ds=(2, 3), hs=(1, 2), tm=5000, settle=8)
    R("forceload remove all")
SHOTS["footpath"] = footpath

if __name__ == "__main__":
    names = sys.argv[1:] or list(SHOTS)
    R("gamerule advance_time false"); R("gamerule locator_bar false"); R("weather clear 100000"); R("difficulty easy")
    for n in names: SHOTS[n]()
    R("time set 6000"); away()
