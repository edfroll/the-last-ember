#!/usr/bin/env python3
"""T-052: the frames of the report (docs/reports/T-052/*.jpg, 1280 wide) from the dev client Cam (the camera, spectator); Cam2 is the player in the fights.
  python3 tools/build/wayside_shots.py [points dusk open caves wick shells exits]        (none: all)
points: pit_f, pit_h, glint, wolf, camp from the road 6..8 blocks off by day (glint_x2, camp_smoke, wolf_open too); dusk: the same at dusk; open: the pits after
the death of the owner; caves: both cavities by one lantern; wick: the wind-up near and from behind a pillar, the blast, the empty one; shells: the five shells,
the Hermit out, the moment he shuts, the shell he has gone to; exits: the ways out from outside."""
import json, math, os, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools/build")]
import path_traps_shots as PS
import test_wayside as T
PS.OUT = os.path.join(ROOT, "docs/reports/T-052"); os.makedirs(PS.OUT, exist_ok=True); R, M, shot, place, snap = PS.R, T.M, PS.shot, PS.place, PS.snap
def road(n, d, c):
    """a point of the road (feet) about d off c, by the route of the bot past it"""
    j = json.load(open(os.path.join(ROOT, "server/build/walk", n + ".json"))); s = j["start"]; P = [(s[0], s[2], s[1])] + [tuple(p[:3]) for p in j["points"]]; best = None
    for a, b in zip(P, P[1:]):
        for i in range(21): q = [a[k] + (b[k] - a[k]) * i / 20 for k in range(3)]; e = abs(math.dist(q[:2], c) - d); best = min(best or (9e9,), (e, q))
    return best[1][0], best[1][2], best[1][1]
def spots():
    for k, h in (("f", 1.2), ("h", 1.2)): m = M[k]; c = (m["centre"][0] + .5, m["centre"][1] + .5); q = road("ws_edge_" + k, 7, c); yield "pit_" + k, (q[0], q[1] + h, q[2]), (c[0], m["s"] + .8, c[1])
    x, y, z = M["glint"]["niche"]; q = road("ws_edge_glint", 6.5, (x + .5, z + .5)); yield "glint", (q[0], q[1] + .1, q[2]), (x + .3, y, z + .5)
    c = M["wolf"]["mid"]; q = road("ws_edge_wolf", 7, (c[0] + .5, c[1] + .5)); yield "wolf", (q[0], q[1] + 1.2, q[2]), (c[0] + .5, 73, c[1] + .5)
    c = M["camp"]["fire"]; q = road("ws_lane_camp1", 7.5, (c[0] + .5, c[2] + .5)); yield "camp", (q[0], q[1] + .6, q[2]), (c[0] + .5, 73.2, c[2] + .5)
def points(extra=True):
    for n, f, t in spots():
        shot(n, f, t)
        if extra and n == "glint": shot("glint_x2", f, t, 1, crop=True)
        if extra and n == "wolf": R('function last_ember:trap/fire {id:"ws_wolf"}'); shot("wolf_open", (t[0] + 1.5, 74.5, t[2] - 4.5), (t[0], 69.5, t[2]), 2)
        if extra and n == "camp": R('function last_ember:trap/fire {id:"ws_smoke"}'); shot("camp_smoke", f, t, 2)
    T.reset_traps()
def dusk(): R("time set 12800"); PS.SUF[0] = "_dusk"; points(False); PS.SUF[0] = ""; R("time set 6000")
def opened():
    for k in "fh": m = M[k]; c = (m["centre"][0] + .5, m["centre"][1] + .5); q = road("ws_edge_" + k, 4.5, c); place((q[0], q[1] + 3, q[2]), (c[0], m["s"] - 4, c[1])); time.sleep(5); R(f"function last_ember:treasury/gen/lair_{k}/open"); time.sleep(1); snap(f"pit_{k}_open"); T.reset(k)
def lantern(k):
    m = M[k]; c = m["centre"]; y = m["floor"] + 1; L = [(-752, y, -230), (-744, y, -226)] if k == "f" else [(-1105, y, 171), (-1099, y, 178)]
    return L, [R("setblock %d %d %d minecraft:lantern" % q) for q in L] and None
def caves():
    for k, f, t in (("f", (-763.5, 60.6, -237.5), (-745, 61, -225)), ("h", (-1117.5, 61.8, 164), (-1100, 61.5, 178))): place(f, t); time.sleep(5); L, _ = lantern(k); time.sleep(2); snap(f"cave_{k}_lantern"); R("effect give Cam minecraft:night_vision infinite 0 true"); [R("setblock %d %d %d minecraft:air" % q) for q in L]; time.sleep(1); snap(f"cave_{k}"); R("effect clear Cam minecraft:night_vision")
def lit(): R("effect give Cam minecraft:night_vision infinite 0 true")
def wick():
    T.safe("Cam2"); R("gamemode survival Cam2"); T.reset("f"); T.st("lair_hold", 0); T.st("f.half10", -99999); place((-752.5, 60.4, -224), (-748, 61, -230)); T.tpp("Cam2", -746.5, 60, -228.5); T.wait(lambda: T.g("f.st") == 1, 12, .1); T.st("f.half10", -99999); lit()
    def go(f, t, name, wait_, y=-228.5): T.wait(lambda: T.g("f.ph") == 0, 9, .05); T.still(-749.5, y); T.tpp("Cam2", -746.7, 60, y, 90); place(f, t); lit(); time.sleep(max(3, PS.LAST[0] + 13 - time.time())); T.fn("f", "wind"); time.sleep(wait_); snap(name)
    go((-752.8, 60.2, -225.6), (-748.6, 61.1, -229), "wick_wind", .7); go((-749.8, 60, -218), (-749.6, 61.3, -224), "wick_pillar", .8, -224.4); go((-753.5, 60.6, -224.6), (-748.6, 61.1, -228.5), "wick_blast", 1.35); go((-752.8, 60.2, -225.6), (-748.6, 61.1, -229), "wick_empty", 2.4); T.end("f"); T.st("lair_hold", 1)
def held(f, act):
    """act() while f() is done ten times a second (the frame comes only when the last one's line is off the chat)"""
    on = [1]; t = threading.Thread(target=lambda: [(f(), time.sleep(.1)) for _ in iter(lambda: on, [])]); t.start()
    try: act()
    finally: on.clear(); t.join()
def view(q):
    """a place for the camera 4.5 off a shell with nothing between"""
    for a in range(0, 360, 20):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        if all(T.passed("execute if block %d %d %d minecraft:air" % (math.floor(q[0] + .5 + k * c), y, math.floor(q[2] + .5 + k * d))) for k in (1.2, 2, 3, 4, 4.8) for y in (61, 62, 63)): return q[0] + .5 + 4.5 * c, 61.8, q[2] + .5 + 4.5 * d
    return q[0] + .5, 61.8, q[2] - 4.2
def shells():
    R("gamemode survival Cam2"); T.safe("Cam2"); T.reset("h"); T.st("lair_hold", 1); place((-1118.4, 65, 171), (-1100, 60, 178)); lit(); time.sleep(5); snap("shells_five"); T.st("lair_hold", 0); T.tpp("Cam2", -1104.5, 61, 171.5); T.wait(lambda: T.g("h.st") == 1 and T.g("h.ph") == 0, 12, .05); T.st("h.mv", 4000); i = T.homes(T.S[:-9] + "]")[0]; q = T.SX(i); near = view
    place(near(q), (q[0] + .5, 61.5, q[2] + .5)); lit(); time.sleep(4); held(lambda: R(f"data merge entity {T.S} {{Peek:100b}}"), lambda: snap("hermit_out")); time.sleep(12); T.st("h.mv", 1); time.sleep(.35); snap("hermit_shuts"); time.sleep(3); i = T.homes(T.S[:-9] + "]")[0]; T.st("h.mv", 4000); q = T.SX(i); place(near(q), (q[0] + .5, 61.5, q[2] + .5)); lit(); time.sleep(4); held(lambda: R(f"data merge entity {T.S} {{Peek:100b}}"), lambda: snap("hermit_moved")); T.end("h"); T.st("lair_hold", 1)
def exits():
    for k in "fh": e = M[k]["exit"]; b, d = e["beyond"], e["d"]; f = (b[0] + .5 + d[0] * 6 + d[1] * 1.5, b[1] + 3, b[2] + .5 + d[1] * 6 + d[0] * 1.5); shot("exit_" + k, f, (e["out"][0] + .5, e["out"][1] + 1, e["out"][2] + .5))
G = dict(points=points, dusk=dusk, open=opened, caves=caves, wick=wick, shells=shells, exits=exits)
if __name__ == "__main__":
    T.stage(); T.away(); R("gamerule locator_bar false"); R("gamerule advance_time false"); R("time set 6000"); R("weather clear 100000"); T.st("lair_hold", 1); T.reset(); T.reset_traps(); R("effect clear Cam"); R("gamemode spectator Cam"); time.sleep(12)
    try: [G[n]() for n in sys.argv[1:] or G]
    finally: T.st("lair_hold", 0); R("gamemode survival Cam"); R("time set 6000"); T.stage(); T.away()
