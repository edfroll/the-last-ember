#!/usr/bin/env python3
"""T-039: the frames of the report (docs/reports/T-039/*.jpg, 1280 wide) from the dev client Cam (the camera, spectator).
  python3 tools/build/path_traps_shots.py [pits caves exits tripwire scree spores chest awake]        (none: all)
Frames: pit_a / pit_b (the cover of the pit on the trail with its patch and bones, from the trail 7 before), cave_a / cave_b (the cavity
from under the pit to the bed: the owner asleep, the pillars / the pools; night vision), chest_a (the lair chest under its lock),
exit_a / exit_b (the opening of the way out under the azalea and roots, from outside), tripwire (the string, the posts, the old arrows),
tripwire_x2 (the hook and the string, cut x2), scree (the gravel and coarse dirt round the floor), scree_down (the washout after the
fall with its stair), spores (the stumps, mushrooms and dead bushes), spores_gas (the gas fired), chest (the wayfarer's chest by the
marker stone with the unlit candles), awake_a (the Horned One awake, pawing), awake_b (the Bog Catcher rising from a pool)."""
import importlib.util, json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def load(n, path):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rc = load("rcon", "tools/rcon.py")
R = rc.run
OUT = os.path.join(ROOT, "docs/reports/T-039"); os.makedirs(OUT, exist_ok=True)
CL = os.path.join(ROOT, "server/client")
M = json.load(open(os.path.join(ROOT, "server/build/r1/path_traps.json"))); PT = M["points"]
def yawpitch(f, t):
    dx, dy, dz = t[0] - f[0], t[1] - f[1], t[2] - f[2]
    return math.degrees(math.atan2(-dx, dz)), -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
def jpg(name, crop=False):
    from PIL import Image
    src = os.path.join(CL, "screenshots", name + ".png")
    if not os.path.exists(src): return
    im = Image.open(src).convert("RGB")
    if crop:                                   # small things: the middle cut x2
        w, h = im.size; im = im.crop((w // 4, h // 4, w * 3 // 4, h * 3 // 4))
    im.resize((1280, 720)).save(os.path.join(OUT, name + ".jpg"), quality=80); os.remove(src)
LAST = [0.0]
def gap(sec=12.5):
    t = LAST[0] + sec - time.time()
    if t > 0: time.sleep(t)
def snap(name, crop=False):
    gap()
    d = os.path.join(CL, "shot-done.txt")
    if os.path.exists(d): os.remove(d)
    open(os.path.join(CL, "shot-request.txt"), "w").write(f"{name} 0 clean\n")
    for _ in range(120):
        if os.path.exists(d): break
        time.sleep(0.5)
    time.sleep(0.6)
    LAST[0] = time.time(); jpg(name, crop); print("  shot", name, flush=True)
def place(f, t, nv=False):
    R("gamemode spectator Cam"); yw, pt = yawpitch((f[0], f[1] + 1.62, f[2]), t)
    if nv: R("effect give Cam minecraft:night_vision infinite 0 true")
    else: R("effect clear Cam minecraft:night_vision")
    R(f"tp Cam {f[0]} {f[1]} {f[2]} {yw:.1f} {pt:.1f}")
def shot(name, f, t, settle=7, nv=False, crop=False):
    place(f, t, nv); time.sleep(settle); snap(name, crop)
def AB(p, a, b, y):
    ax = p["ax"]; pp = (-ax[1], ax[0]); c = p["cell"]
    return (c[0] + 0.5 + a * ax[0] + b * pp[0], y, c[1] + 0.5 + a * ax[1] + b * pp[1])
def hole_c(m):
    hs = m["hole"]; return ((min(h[0] for h in hs) + max(h[0] for h in hs) + 1) / 2, (min(h[1] for h in hs) + max(h[1] for h in hs) + 1) / 2)
def setup():
    open(os.path.join(CL, "shot-request.txt"), "w").write("!sneak_off\n"); time.sleep(2)
    for c in ("gamerule advance_time false", "gamerule locator_bar false", "weather clear", "difficulty easy", "time set 6000",
              "gamemode spectator Cam2", "scoreboard players set #path_off le.tr 0", "scoreboard players set #lair_hold le.tr 1"):
        R(c)
    for k in ("a", "b"): R(f"function last_ember:treasury/gen/lair_{k}/reset")
    for t in ("pt_arrows", "pt_plate", "pt_scree", "pt_spores", "pt_chest"): R(f'function last_ember:trap/reset {{id:"{t}"}}')
    time.sleep(3)

def pits():
    for k in ("a", "b"):
        m = PT[k]; x, z = hole_c(m); y = m["s"] + 1
        f = (x - 7 * m["ax"][0] + 1.5 * m["perp"][0], y, z - 7 * m["ax"][1] + 1.5 * m["perp"][1])
        shot("pit_" + k, f, (x, y, z))
def caves():
    for k in ("a", "b"):
        m = PT[k]; x, z = hole_c(m); fy = m["s"] + 1 - m["fall"]; bx, by, bz = m["bed"]
        d = math.dist((x, z), (bx, bz)) or 1
        f = (x + (x - bx) / d * 2, fy, z + (z - bz) / d * 2)
        R("function last_ember:trap/fire {id:\"pt_pit_%s\"}" % k); time.sleep(1.5)
        shot("cave_" + k, f, (bx, by + 1.2, bz), settle=8, nv=True)
        if k == "a":
            c = m["chest"]; fd = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[m["chest_face"]]
            shot("chest_a", (c[0] + 0.5 + fd[0] * 3.5, c[1], c[2] + 0.5 + fd[1] * 3.5), (c[0] + 0.5, c[1] + 0.8, c[2] + 0.5), nv=True)
        R("function last_ember:trap/reset {id:\"pt_pit_%s\"}" % k)
def exits():
    for k in ("a", "b"):
        e = PT[k]["exit"]; b_ = e["beyond"]; d = e["d"]; p = e["p"]
        f = (b_[0] + 0.5 + d[0] * 6 + p[0] * 2, b_[1] + 1, b_[2] + 0.5 + d[1] * 6 + p[1] * 2)
        shot("exit_" + k, f, (e["out"][0] + 0.5, e["out"][1] + 1.0, e["out"][2] + 0.5))
def tripwire():
    t = PT["tripwire"]; y = t["s"] + 1; w = t["wire"][1]
    shot("tripwire", AB(t, -7, 1.5, y), (w[0] + 0.5, w[1] + 0.3, w[2] + 0.5))
    h = t["hooks"][0]
    shot("tripwire_x2", AB(t, -3, 0.5, y), (h[0] + 0.5, h[1] + 0.3, h[2] + 0.5), crop=True)
def scree():
    c = PT["scree"]; y = c["s"] + 1
    shot("scree", AB(c, -6, -1.5 * c["side"], y), (c["cell"][0] + 0.5, y, c["cell"][1] + 0.5))
    R('function last_ember:trap/fire {id:"pt_scree"}'); time.sleep(3)
    shot("scree_down", AB(c, -3, 2.5 * c["side"], y + 2), (c["cell"][0] + 0.5, c["bottom"] + 0.5, c["cell"][1] + 0.5))
    R('function last_ember:trap/reset {id:"pt_scree"}')
def spores():
    g = PT["spores"]; y = g["s"] + 1
    shot("spores", AB(g, -8, 1, y + 0.5), (g["cell"][0] + 0.5, y, g["cell"][1] + 0.5))
    gap(); R('function last_ember:trap/fire {id:"pt_spores"}'); time.sleep(2.5); snap("spores_gas")
    R('function last_ember:trap/reset {id:"pt_spores"}')
def chest():
    h = PT["chest"]; c = h["chest"]
    shot("chest", AB(h, -4, 0, h["s"] + 1), (c[0] + 0.5, c[1] + 0.5, c[2] + 0.5))
def awake():
    R("scoreboard players set #lair_hold le.tr 0")
    m = PT["a"]; x, z = hole_c(m); fy = m["s"] + 1 - m["fall"]; bx, by, bz = m["bed"]
    R("function last_ember:trap/fire {id:\"pt_pit_a\"}"); time.sleep(1.5)
    R("gamemode survival Cam2"); R("effect give Cam2 minecraft:resistance infinite 4 true"); R("effect give Cam2 minecraft:invisibility infinite 0 true")
    R(f"tp Cam2 {x} {fy} {z}"); time.sleep(3)
    R("data merge entity @e[tag=le.tr_aown,limit=1] {NoAI:1b}"); R("scoreboard players set #a.cd le.tr 1")
    o = [float(v) for v in R("data get entity @e[tag=le.tr_aown,limit=1] Pos").split("[")[1].split("]")[0].replace("d", "").split(",")]
    d = math.dist((o[0], o[2]), (x, z)) or 1
    f = (o[0] + (x - o[0]) / d * 7 + 2, o[1], o[2] + (z - o[2]) / d * 7)
    place(f, (o[0], o[1] + 1.5, o[2]), nv=True); time.sleep(6)
    gap(); R("data merge entity @e[tag=le.tr_aown,limit=1] {NoAI:0b}"); time.sleep(0.5); snap("awake_a")
    R("gamemode spectator Cam2"); R("effect clear Cam2"); time.sleep(12)
    R("function last_ember:treasury/gen/lair_a/reset"); R("function last_ember:trap/reset {id:\"pt_pit_a\"}")
    m = PT["b"]; x, z = hole_c(m); fy = m["s"] + 1 - m["fall"]
    R("function last_ember:trap/fire {id:\"pt_pit_b\"}"); time.sleep(1.5)
    R("gamemode survival Cam2"); R("effect give Cam2 minecraft:resistance infinite 4 true"); R("effect give Cam2 minecraft:invisibility infinite 0 true")
    R(f"tp Cam2 {x} {fy} {z}"); time.sleep(3)
    p0 = m["pools"][0]; px = (p0[0][0] + p0[-1][0] + 1) / 2; pz = (p0[0][1] + p0[-1][1] + 1) / 2
    place((px + 5, fy + 0.5, pz + 3), (px, fy + 1, pz), nv=True)
    R(f"tp @e[tag=le.tr_bown,limit=1] {px + 2} {fy} {pz}"); time.sleep(5)
    gap(); R("scoreboard players set #b.dcd le.tr 0"); R("damage @e[tag=le.tr_bown,limit=1] 1 minecraft:player_attack by Cam2"); time.sleep(1.6); snap("awake_b")
    R("gamemode spectator Cam2"); R("effect clear Cam2"); time.sleep(12)
    R("function last_ember:treasury/gen/lair_b/reset"); R("function last_ember:trap/reset {id:\"pt_pit_b\"}")
    R("scoreboard players set #lair_hold le.tr 1")

GROUPS = dict(pits=pits, caves=caves, exits=exits, tripwire=tripwire, scree=scree, spores=spores, chest=chest, awake=awake)
if __name__ == "__main__":
    which = sys.argv[1:] or list(GROUPS)
    setup()
    for g in which: GROUPS[g]()
    R("scoreboard players set #lair_hold le.tr 0"); R("gamemode survival Cam2"); R("gamerule locator_bar true")
