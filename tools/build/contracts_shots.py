#!/usr/bin/env python3
"""T-037: the frames of the report (docs/reports/T-037/*.jpg, 1280x720) from the dev client Cam (the camera, spectator; Cam2 away, a
second player online is needed for the contracts «на двоих»).
  python3 tools/build/contracts_shots.py [name ...]        (no names: all, in this order)
Frames: board (the board of the Refuge with the three R1 contracts), burrow_day (the burrow under the oak by day), wolf_night (the wolf
by its burrow at night), ritual (the circle before the miller's door at midnight, the wolf in it), mill_path (T-037b: the path
from the street to the mill), ivar (Ivar in the house), leshy_glade
(the glade with the braziers and the leshy as a tree), leshy_fire (both braziers burning), womb_pool (the pool and the bait bank),
womb (the womb risen in its pool), clue_leshy (a clue seen crouching: Cam in survival, crouched, no HUD),
heads (the trophy shelf with the three heads). The camera points: tools/build/bands_shots.best_view (a ray through the saved world).
At the end every R1 contract is reset (contract/gen/reset_<id>, contract/r1/gen/reset) and the shelf put back."""
import importlib.util, json, math, os, re, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv_ = sys.argv[1:]; sys.argv = [sys.argv[0]]
sp = importlib.util.spec_from_file_location("bands_shots_lib", os.path.join(ROOT, "tools/build/bands_shots.py"))
src = open(os.path.join(ROOT, "tools/build/bands_shots.py")).read().split("\nSHOTS = {}")[0]      # its helpers only
B = importlib.util.module_from_spec(sp); B.__file__ = sp.origin; exec(compile(src, sp.origin, "exec"), B.__dict__)
R = B.R
B.OUT = OUT = os.path.join(ROOT, "docs/reports/T-037"); os.makedirs(OUT, exist_ok=True)
C = json.load(open(os.path.join(ROOT, "server/build/r1/contracts.json")))
WO, LE, MB = C["wolf"], C["leshy"], C["womb"]
IDS = ("r1_wolf", "r1_leshy", "r1_womb")
BOXES = {"r1_wolf": (58, -512, 146, -446), "r1_leshy": (-364, -44, -275, 11), "r1_womb": (-380, 282, -313, 349)}
ME = lambda k: f"@e[tag=le.ct_{k},tag=le.cmain,limit=1]"
GUARD = [False]
_shot = B.shot


def shot(name, f, t, **kw):
    """B.shot; with GUARD on Cam2 stands invisible (survival) at the camera's point: a monster with nobody within 24 / 48 goes home"""
    if GUARD[0]:
        R("gamemode survival Cam2"); R("effect give Cam2 minecraft:invisibility infinite 0 true"); R("effect give Cam2 minecraft:resistance infinite 4 true")
        R(f"tp Cam2 {f[0]:.2f} {f[1]:.2f} {f[2]:.2f}")
    _shot(name, f, t, **kw)
B.shot = shot


def sc(k):
    m = re.search(r"has (-?\d+)", R(f"scoreboard players get {k} le.ct")); return int(m.group(1)) if m else 0


def fl(k, on=True):
    b = BOXES[k]; R("forceload %s %d %d %d %d" % ("add" if on else "remove", *b))


def act(p, a):
    d = os.path.join(ROOT, "server", "client" if p == "Cam" else "client2")
    open(os.path.join(d, "shot-request.txt"), "w").write(a + "\n"); time.sleep(0.4)


def take(k, s=2):
    R(f"function last_ember:contract/gen/reset_{k}"); R(f"function last_ember:contract/gen/give {{id:\"{k}\"}}")
    if s != 2: R(f"function last_ember:contract/state {{id:\"{k}\",s:{s}}}")


def spawn(k, at):
    GUARD[0] = True; R("tp Cam2 %s %s %s" % at); R("gamemode survival Cam2"); R("effect give Cam2 minecraft:invisibility infinite 0 true")
    R(f"execute in minecraft:overworld positioned {at[0]} {at[1]} {at[2]} run function last_ember:contract/spawn {{id:\"{k}\"}}"); time.sleep(2)
    R("scoreboard players set #noleash le.ct 1")


def still(k, on=True):
    R(f"execute as {ME(k)} run data merge entity @s {{NoAI:{1 if on else 0}b}}")


def board():
    B.away(); R("time set 6000")
    for k in IDS: R(f"function last_ember:contract/gen/reset_{k}")
    time.sleep(2); B.shot("board", (-57.5, 102, 18.0), (-57.5, 103.6, 22.7), settle=6)


def wolf():
    fl("r1_wolf"); lx, ly, lz = WO["lair"]; ex, ez = WO["entry"]
    B.vshot("burrow_day", (lx + 0.5, ly + 1.0, lz + 0.5), ds=(7, 9, 12), hs=(1, 2, 4), prefer=(-1, 0), tm=6000)
    take("r1_wolf", 3); spawn("r1_wolf", (ex - 2, ly + 1, ez)); still("r1_wolf"); R("tick freeze")     # (frozen: it does not hunt the guard)
    B.vshot("wolf_night", (ex - 1.5, ly + 1.8, ez + 0.5), ds=(11, 14), hs=(2, 3, 4), prefer=(-1, 0), tm=18000, nv=True)
    cx, cy, cz = WO["circle"]
    R("tick unfreeze"); R(f"tp {ME('r1_wolf')} {cx + 0.5} {cy} {cz + 0.5} -90 0"); time.sleep(1); R("tick freeze"); time.sleep(1)
    B.shot("ritual", (cx - 3.5, cy + 9.0, cz + 12.5), (cx + 1.5, cy + 0.5, cz + 0.5), settle=8, tm=18000, nv=True)   # (T-037b: from the south over the ramp: the whole circle, the wall, the door)
    R("tick unfreeze"); GUARD[0] = False; B.away(); R("function last_ember:contract/gen/reset_r1_wolf"); R("function last_ember:contract/r1/gen/wolf_cured"); time.sleep(2)
    hx, hy, hz = WO["ivar_home"]
    for _ in range(20):                                    # nobody within 16 of the circle: Ivar goes into the house
        if sc("#ivar") == 2: break
        time.sleep(1)
    time.sleep(2); B.shot("ivar", (hx + 2.6, hy, hz + 1.2), (hx, hy + 1.5, hz), settle=6, tm=6000)
    R("function last_ember:contract/r1/gen/reset"); R("function last_ember:contract/gen/reset_r1_wolf"); fl("r1_wolf", False)


def mill_path():
    """T-037b: the path from the street of Heather to the mill (by day), from over its first cells towards the mill"""
    fl("r1_wolf"); p = WO["mill_path"]["path"]; a = p[2]; m = p[len(p) * 2 // 3]
    dx, dz = m[0] - a[0], m[1] - a[1]; n = math.hypot(dx, dz) or 1
    f = (a[0] + 0.5 - 6 * dx / n, a[2] / 2 + 7.5, a[1] + 0.5 - 6 * dz / n); t = (m[0] + 0.5, m[2] / 2 + 1, m[1] + 0.5)
    B.shot("mill_path", f, t, settle=8, tm=6000)
    fl("r1_wolf", False)


def leshy():
    fl("r1_leshy"); r = LE["rect"]; L = LE["L"]; lx, ly, lz = LE["lair"]
    take("r1_leshy"); spawn("r1_leshy", (lx, ly, lz)); still("r1_leshy")
    t = ((r[0] + r[2] + 1) / 2, L + 2, (r[1] + r[3] + 1) / 2)
    B.vshot("leshy_glade", t, ds=(12, 15, 18), hs=(3, 5, 8), tm=6000)
    for bx, by, bz in LE["braziers"]: R(f"setblock {bx} {by} {bz} minecraft:campfire[lit=true]")
    B.vshot("leshy_fire", t, ds=(12, 15), hs=(3, 5), tm=16000)
    for bx, by, bz in LE["braziers"]: R(f"setblock {bx} {by} {bz} minecraft:campfire[lit=false]")
    GUARD[0] = False; B.away(); R("function last_ember:contract/gen/reset_r1_leshy"); fl("r1_leshy", False)


def womb():
    fl("r1_womb"); p = MB["pool"]; W = MB["W"]
    t = ((p[0] + p[2] + 1) / 2, W + 0.5, (p[1] + p[3] + 1) / 2)
    dk = MB["deck_cell"]; cam = (dk[0] + 0.5, W + 3.0, dk[1] - 2.5)           # from over the boardwalk, the pool beyond the bait bank
    B.shot("womb_pool", cam, t, settle=8, tm=7000)
    take("r1_womb", 3); fx, fy, fz = MB["from_"]; spawn("r1_womb", (fx, fy, fz)); still("r1_womb")
    R(f"tp {ME('r1_womb')} {fx + 0.5} {W - 0.2} {fz + 0.5}"); time.sleep(3)          # (it rises in its pool by itself)
    B.shot("womb", cam, (fx + 0.5, W + 0.5, fz + 0.5), settle=8, tm=12000)
    GUARD[0] = False; B.away(); R("function last_ember:contract/gen/reset_r1_womb"); fl("r1_womb", False)


def clues():
    """a clue shows its particles to a crouching player who took the contract: Cam in survival, crouched beside it, looking at it"""
    for name, k, cl in (("clue_leshy", "r1_leshy", LE["clues"][0]),):
        fl(k); take(k); R("time set 6000"); R("effect clear Cam minecraft:night_vision")
        x, y, z = cl; free = lambda q, r_: "passed" in R(f"execute if block {q} {y} {r_} #last_ember:blink_pass if block {q} {y + 1} {r_} #last_ember:blink_pass unless block {q} {y - 1} {r_} #last_ember:blink_pass")
        f = next(((x + dx + 0.5, y, z + dz + 0.5) for dx, dz in ((-4, 0), (0, 4), (4, 0), (0, -4), (-4, -1), (-4, 1), (1, 4), (-1, 4), (4, 1), (4, -1), (1, -4), (-1, -4)) if free(x + dx, z + dz)), (x - 3.5, y, z + 0.5))  # (within 3 it is read)
        R("gamemode survival Cam"); R("effect give Cam minecraft:resistance infinite 4 true")
        yw, pt = B.yawpitch((f[0], f[1] + 1.27, f[2]), (x, y + 0.2, z))
        R(f"tp Cam {f[0]} {f[1]} {f[2]} {yw:.1f} {pt:.1f}"); time.sleep(3); act("Cam", "!sneak_on"); time.sleep(3)
        B.snap(name); act("Cam", "!sneak_off")
        R(f"function last_ember:contract/gen/reset_{k}"); fl(k, False)
    R("gamemode spectator Cam")


def heads():
    B.away(); R("time set 6000"); hd = sc("#b_r0_hd")
    R("kill @e[type=minecraft:item_display,tag=le.chead]"); R("scoreboard players set #b_r0_hd le.ct 0")
    for k in IDS: R(f"function last_ember:contract/gen/head_{k}")
    time.sleep(2); B.shot("heads", (-57.5, 102, 18.0), (-57.5, 104.3, 22.5), settle=6)
    R("kill @e[type=minecraft:item_display,tag=le.chead]"); R(f"scoreboard players set #b_r0_hd le.ct {hd}")


SHOTS = {"board": board, "wolf": wolf, "mill_path": mill_path, "leshy": leshy, "womb": womb, "clues": clues, "heads": heads}
if __name__ == "__main__":
    want = sys.argv_ or list(SHOTS)
    R("gamerule advance_time false"); R("gamerule locator_bar false"); R("weather clear 100000"); R("difficulty easy")
    R("gamemode spectator Cam2"); R("tp Cam2 0.5 120 0.5")
    try:
        for n in want: SHOTS[n]()
    finally:
        R("tick unfreeze"); R("scoreboard players set #noleash le.ct 0"); R("gamerule locator_bar true"); R("gamemode survival Cam2"); R("gamemode spectator Cam")
