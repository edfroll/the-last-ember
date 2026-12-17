#!/usr/bin/env python3
"""T-039: the frames of the report (docs/reports/T-039/*.jpg, 1280 wide) from the dev client Cam (the camera, spectator).
  python3 tools/build/path_traps_shots.py [pits pits_after owners dusk_pits caves lamps exits tripwire scree spores chest dusk]        (none: all)
Frames: pit_a / pit_b (the cover of the pit on the trail with its patch and bones, from the trail 7 before), cave_a / cave_b (the cavity
from under the pit to the bed: the owner asleep, the pillars / the pools; night vision), chest_a (the lair chest under its lock),
exit_a / exit_b (the opening of the way out under the azalea and roots, from outside), tripwire (the string, the posts, the old arrows),
tripwire_x2 (the hook and the string, cut x2), scree (the gravel and coarse dirt round the floor), scree_down (the washout after the
fall with its stair), spores (the stumps, mushrooms and dead bushes), spores_gas (the gas fired), chest (the wayfarer's chest by the
marker stone with the unlit candles); owner_a / owner_b (the owner asleep), pit_<k>_open (the pit open
for good after the death, the root stair), cave_<k>_lantern (the cavity by one lantern on the floor), *_dusk (the traps and pits at dusk)."""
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
SUF = [""]
def snap(name, crop=False):
    name += SUF[0]; gap()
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
              "gamemode spectator Cam2", "tp Cam2 0 250 0", "scoreboard players set #path_off le.tr 0", "scoreboard players set #lair_hold le.tr 1"):
        R(c)
    for k in ("a", "b"): R(f"function last_ember:treasury/gen/lair_{k}/reset")
    for t in ("pt_arrows", "pt_plate", "pt_scree", "pt_spores", "pt_chest"): R(f'function last_ember:trap/reset {{id:"{t}"}}')
    time.sleep(3)

def pits():
    for k in ("a", "b"):
        m = PT[k]; x, z = hole_c(m); y = m["s"] + 1
        h = 2.5 if k == "a" else 0.0                # (b: under the low crowns of the wood)
        f = (x - 7 * m["ax"][0] + 1.5 * m["perp"][0], y + h, z - 7 * m["ax"][1] + 1.5 * m["perp"][1])
        shot("pit_" + k, f, (x, y, z))
def pits_after():
    """the pit after the owner's death: open for good, the root stair (the same view as pit_<k>)"""
    for k in ("a", "b"):
        m = PT[k]; x, z = hole_c(m); y = m["s"] + 1
        R("function last_ember:treasury/gen/lair_%s/open" % k); time.sleep(1.5)
        h, dd = (4, 5) if k == "a" else (1.2, 4)
        f = (x - dd * m["ax"][0] + 1.5 * m["perp"][0], y + h, z - dd * m["ax"][1] + 1.5 * m["perp"][1])
        shot("pit_%s_open" % k, f, (x, y - 6, z))
        R("function last_ember:treasury/gen/lair_%s/reset" % k); time.sleep(1)
def lamps():
    """the cavity by a lantern only (a lantern put on the floor before the camera for the frame, taken away after)"""
    for k in ("a", "b"):
        m = PT[k]; x, z = hole_c(m); fy = m["s"] + 1 - m["fall"]; bx, by, bz = m["bed"]
        d = math.dist((x, z), (bx, bz)) or 1; ux, uz = (bx - x) / d, (bz - z) / d
        f = (x - ux * 2, fy, z - uz * 2)
        lx, lz = int(math.floor(x + ux * 1.5)), int(math.floor(z + uz * 1.5))
        R("function last_ember:trap/fire {id:\"pt_pit_%s\"}" % k); time.sleep(1.5)
        ly = int(math.floor(fy))
        R(f"execute positioned {lx} {ly} {lz} if block ~ ~ ~ minecraft:air run setblock ~ ~ ~ minecraft:lantern")
        R(f"execute positioned {lx} {ly + 1} {lz} unless block ~ ~-1 ~ minecraft:lantern if block ~ ~ ~ minecraft:air run setblock ~ ~ ~ minecraft:lantern")
        shot("cave_%s_lantern" % k, f, (bx, by + 1.2, bz), settle=8)
        R(f"execute positioned {lx} {ly} {lz} if block ~ ~ ~ minecraft:lantern run setblock ~ ~ ~ minecraft:air")
        R(f"execute positioned {lx} {ly + 1} {lz} if block ~ ~ ~ minecraft:lantern run setblock ~ ~ ~ minecraft:air")
        R("function last_ember:trap/reset {id:\"pt_pit_%s\"}" % k)
def owners():
    """the owner asleep at the far wall (6 off it, towards the middle of the cavity; night vision)"""
    for k in ("a", "b"):
        m = PT[k]; fb = m["floor_box"]; cx, cz = (fb[0] + fb[3] + 1) / 2, (fb[2] + fb[5] + 1) / 2
        load = m["bed"]; R("function last_ember:trap/fire {id:\"pt_pit_%s\"}" % k); time.sleep(1.5)
        o = [float(v) for v in R("data get entity @e[tag=le.tr_%sown,limit=1] Pos" % k).split("[")[1].split("]")[0].replace("d", "").split(",")]
        d = math.dist((o[0], o[2]), (cx, cz)) or 1
        f = (o[0] + (cx - o[0]) / d * 6, o[1] + 1.2, o[2] + (cz - o[2]) / d * 6)
        shot("owner_" + k, f, (o[0], o[1] + 1.2, o[2]), settle=8, nv=True)
        R("function last_ember:trap/reset {id:\"pt_pit_%s\"}" % k)
def dusk_pits():
    R("time set 12900"); SUF[0] = "_dusk"; pits(); SUF[0] = ""; R("time set 6000")
def dusk():
    """every trap and pit with its hints at dusk (suffix _dusk)"""
    R("time set 12900"); SUF[0] = "_dusk"
    for g in (pits, tripwire, scree, spores, chest): g()
    SUF[0] = ""; R("time set 6000")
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
        o = e["out"]; fx, fz = o[0] + 0.5 + d[0] * 6 + p[0] * 1.5, o[2] + 0.5 + d[1] * 6 + p[1] * 1.5
        R("gamemode spectator Cam"); R("effect clear Cam minecraft:night_vision")       # the camera on the ground 6 out of the opening
        R(f"tp Cam {fx} {o[1] + 1} {fz}"); time.sleep(2)
        ax_, az_ = o[0] + d[0] * 5, o[2] + d[1] * 5          # straight before the opening at its level, when the cells there are air
        if all("passed" in R(f"execute if block {ax_} {o[1] + h} {az_} #minecraft:air") for h in (1, 2)):
            R(f"tp Cam {ax_ + 0.5} {o[1] + 1} {az_ + 0.5} facing {o[0] + 0.5} {o[1] + 1.6} {o[2] + 0.5}")
        else:
            R(f"execute positioned {fx} 0 {fz} positioned over motion_blocking_no_leaves run tp Cam ~ ~0.3 ~ facing {o[0] + 0.5} {o[1] + 1.0} {o[2] + 0.5}")
        time.sleep(7); snap("exit_" + k)
def tripwire():
    t = PT["tripwire"]; y = t["s"] + 1; w = t["wire"][1]
    shot("tripwire", AB(t, -4, 1, y + 0.2), (w[0] + 0.5, w[1] + 0.3, w[2] + 0.5))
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
    shot("spores", AB(g, 0, 7, y + 3), (g["cell"][0] + 0.5, y, g["cell"][1] + 0.5))
    gap(); R('function last_ember:trap/fire {id:"pt_spores"}'); time.sleep(2.5); snap("spores_gas")
    R('function last_ember:trap/reset {id:"pt_spores"}')
def chest():
    h = PT["chest"]; c = h["chest"]
    shot("chest", AB(h, -4, 0, h["s"] + 1), (c[0] + 0.5, c[1] + 0.5, c[2] + 0.5))
GROUPS = dict(owners=owners, dusk_pits=dusk_pits, pits=pits, pits_after=pits_after, caves=caves, lamps=lamps, dusk=dusk, exits=exits, tripwire=tripwire, scree=scree, spores=spores, chest=chest)
if __name__ == "__main__":
    which = sys.argv[1:] or list(GROUPS)
    setup()
    for g in which: GROUPS[g]()
    R("scoreboard players set #lair_hold le.tr 0"); R("gamemode survival Cam2"); R("gamerule locator_bar true")
