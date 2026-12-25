#!/usr/bin/env python3
"""T-050: the frames of the report (docs/reports/T-050/*.jpg, 1280 wide) from the dev client Cam (server + clients Cam and Cam2 running): the board
with three contracts of R2; every clue as a crouching player sees it; the ghoul in the water, in its leap, on the pier under a lantern; the
scolopendra: the strip over the floor, surfacing, reared up; the maiden from one point without and with a light; the circle before and during
the ritual; Liv on the shore and by the rotunda; the shelf with six heads. Everything is staged with the helpers of tools/test_hunt.py and
put back afterwards. Cam2 plays, Cam looks (a spectator is nobody's prey).
  python3 tools/build/hunt_shots.py [--out DIR] [board clues ghoul cent maiden two ritual liv shelf]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import valley_shots as V
sys.path.insert(0, os.path.join(V.ROOT, "tools")); import test_hunt as T
a = sys.argv[1:]; V.OUT = os.path.join(V.ROOT, "docs/reports/T-050")
if "--out" in a: i = a.index("--out"); V.OUT = a[i + 1]; del a[i:i + 2]
os.makedirs(V.OUT, exist_ok=True); R = T.R; G, C, D = T.IDS


def look(c, t, settle=0.0):
    """Cam at the eye c looks at t (at once: the chunks are there already)"""
    dx, dy, dz = (t[i] - c[i] for i in range(3)); R("tp Cam %s %s %s %.1f %.1f" % (c[0], c[1] - 1.62, c[2], math.degrees(math.atan2(-dx, dz)), -math.degrees(math.atan2(dy, math.hypot(dx, dz))))); time.sleep(settle)


def cam(): R("gamemode spectator Cam"); time.sleep(0.3)
def nv(on=True): R("effect give Cam minecraft:night_vision infinite 0 true" if on else "effect clear Cam minecraft:night_vision"); time.sleep(0.4)


def snap(n): V.snap(n); time.sleep(11)                # the line «Saved screenshot» comes seconds later: the next frame (clean) must find it in the chat


def bright(n):
    """the same with night vision: in the dark cave the frame shows nothing of the model"""
    nv(); V.snap(n); nv(False); time.sleep(10)


def s_board():
    T.stage(False); T.reset(); R("kill @e[type=minecraft:item_display,tag=le.chead]"); R("scoreboard players set #b_r0_hd le.ct 0"); time.sleep(2.2); b = T.BOARD; V.shoot("board", (b[0] - 0.2, b[1] + 1.7, b[2] - 0.6), (b[0], b[1] + 1.6, b[2] + 4)); snap("board")


def s_clues():
    T.stage(False)
    for cid, P, tm in ((G, T.GHOUL, 6000), (C, T.CENT, 6000), (D, T.MAIDEN, 6000)):
        T.reset(cid); T.take(cid); T.away("Cam2")
        for k, (x, y, z) in enumerate(P["clues"], 1):
            T.state(cid, 2); R(f"scoreboard players set #{cid}_cl le.ct {k}"); R(f"scoreboard players set #{cid}_g le.ct 9999"); best = None
            for dx, dz in ((0, 2), (0, -2), (2, 0), (-2, 0), (1, 2), (-1, 2), (1, -2), (-1, -2), (2, 1), (-2, 1), (2, -1), (-2, -1)):       # a free place two blocks away
                if T.blk(x + dx, y, z + dz, "#last_ember:blink_pass") and T.blk(x + dx, y + 1, z + dz, "#last_ember:blink_pass") and not T.blk(x + dx, y - 1, z + dz, "#last_ember:blink_pass") and not T.blk(x + dx, y - 1, z + dz, "minecraft:water"): best = (dx, dz); break
            dx, dz = best or (0, 0); e = (x + dx + 0.5, y + 1.27, z + dz + 0.5); t = (x + 0.5, y + 0.1, z + 0.5); yaw = math.degrees(math.atan2(e[0] - t[0], t[2] - e[2])); pit = math.degrees(math.atan2(e[1] - t[1], math.hypot(e[0] - t[0], e[2] - t[2]) or 0.1))
            R("gamemode survival Cam"); T.tpp("Cam", e[0], y, e[2], round(yaw, 1), round(pit, 1)); time.sleep(7 if k == 1 else 3); T.tc.act("Cam", "!sneak_on"); time.sleep(1.2)
            R(f"scoreboard players set #{cid}_cl le.ct {k}"); time.sleep(0.6); (bright if cid == C and k > 1 or cid == D and k < 3 else snap)(f"clue_{cid[3:]}_{k}"); T.tc.act("Cam", "!sneak_off"); print("   ", cid, k, best, T.S(cid, "cl"))
        T.reset(cid)


def s_ghoul():
    T.ghoul(at2=(-1270.5, 64, 148.5)); R("scoreboard players set #g_leap le.hun 9999"); cam(); look((-1272.5, 65.3, 149.6), (-1272, 61.8, 155), 7); T.wait(lambda: (p := T.pos(T.GM)) and p[1] > 60.5, 12); p = T.pos(T.GM); look((p[0] + 2.4, 63.6, p[2] - 3.0), (p[0], p[1] + 1.4, p[2]), 0.8); snap("ghoul_water"); bright("ghoul_water_nv")
    look((-1264.5, 66.2, 146.2), (-1271, 65, 150.5), 1.5); R("scoreboard players set #g_leap le.hun 0"); T.wait(lambda: T.ms(G) == 3, 14, 0.03); R("tick freeze"); p = T.pos(T.GM); look((p[0] + 3.4, p[1] + 1.2, p[2] - 2.4), (p[0], p[1] + 0.9, p[2]), 0.8); snap("ghoul_leap"); R("tick unfreeze")
    T.wait(lambda: T.ms(G) == 1, 25, 0.1); R("scoreboard players set #g_leap le.hun 0"); print("    on the boards:", T.on_boards(25)); R("tick freeze"); p = T.pos(T.GM); x, z = math.floor(p[0]), math.floor(p[2]); lamps = [(x + dx, 64, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if T.blk(x + dx, 64, z + dz, "minecraft:air") and T.blk(x + dx, 63, z + dz, "#minecraft:planks")][:2] or [(x, 67, z)]
    for q in lamps: R("setblock %d %d %d minecraft:lantern" % q)
    c = T.pos("Cam2"); d = T.d2(p, c) or 1; look((p[0] + (c[0] - p[0]) / d * 3.2 + 0.8, 65.8, p[2] + (c[2] - p[2]) / d * 3.2), (p[0], p[1] + 1.0, p[2]), 1.5); snap("ghoul_light"); R("tick unfreeze")
    for q in lamps: R("setblock %d %d %d minecraft:air" % q)
    T.reset(G)


def s_cent():
    T.cent(); T.away("Cam"); T.tpp("Cam2", T.CX + 3, 62, T.CZ + 3); cam(); look((-859.5, 65.2, -241.5), (-853, 62, -235), 5); k = T.Pin("scoreboard players set Cam2 le.hua 5", step=0.3); T.wait(lambda: T.ms(C) == 2, 5); R("scoreboard players set #c_first le.hun 200")
    for _ in range(120):                               # the strip on its way: she is 3 blocks and more from him, and goes
        a, b = T.pos(T.ME(C)), T.pos("Cam2")
        if a and T.ms(C) == 2 and 3 <= T.d2(a, b) <= 7: break
        if T.ms(C) == 2 and T.d2(a, b) > 7: time.sleep(0.2); continue
        T.tpp("Cam2", *((T.CX + 4, 62, T.CZ + 4) if T.d2(a, (T.CX + 4, 0, T.CZ + 4)) > T.d2(a, (T.CX - 4, 0, T.CZ - 4)) else (T.CX - 4, 62, T.CZ - 4))); R("scoreboard players set Cam2 le.hua 5"); time.sleep(0.3)
    a, b = T.pos(T.ME(C)), T.pos("Cam2"); d = T.d2(a, b) or 1; ux, uz = (b[0] - a[0]) / d, (b[2] - a[2]) / d; R("tick freeze"); look((a[0] - uz * 3 - ux, 64.6, a[2] + ux * 3 - uz), (a[0] + ux, 62.0, a[2] + uz), 0.8); print("    the strip: she is %.1f from him, state %s" % (d, T.ms(C))); bright("cent_strip"); R("tick unfreeze")
    R("scoreboard players set #c_first le.hun 0"); T.wait(lambda: T.ms(C) == 4, 14, 0.03); time.sleep(0.1); p = T.pos(T.ME(C)); R("tick freeze"); look((p[0] - 3.4, 64.3, p[2] - 3.4), (p[0], 62.6, p[2]), 0.8); bright("cent_surfacing"); R("tick unfreeze")
    T.wait(lambda: T.ms(C) == 5, 4, 0.03); time.sleep(0.7); R("tick freeze"); p = T.pos(T.ME(C)); q = T.pos("Cam2"); d = T.d2(p, q) or 1; look((p[0] + (q[0] - p[0]) / d * 4.2, 63.9, p[2] + (q[2] - p[2]) / d * 4.2), (p[0], 63.3, p[2]), 0.8); bright("cent_reared"); R("tick unfreeze")
    T.wait(lambda: T.ms(C) == 6, 8, 0.03); time.sleep(1.4); R("tick freeze"); p = T.pos(T.ME(C)); look((p[0] - 3, 64.8, p[2] + 3), (p[0], 62.6, p[2]), 0.8); bright("cent_above"); R("tick unfreeze"); k.stop(); T.uncave(); T.reset(C)


def s_maiden():
    T.lake(); T.tpp("Cam2", -944.5, 53, -193.5); pin = T.holdm(-942.0, -193.6); cam(); e, t = (-938.6, 54.7, -192.6), (-942, 54, -193.6); look(e, t, 7); print("   hidden:", T.bare(), T.invis()); snap("maiden_dark")
    T.give("Cam2", "weapon.mainhand", "minecraft:torch"); time.sleep(2.0); print("   shown:", not T.bare(), T.ms(D)); snap("maiden_light"); look((-944.4, 54.7, -192.2), (-942, 54.0, -193.6), 0.8); snap("maiden_near"); pin.stop(); T.reset(D); T.give("Cam2", "weapon.mainhand", "minecraft:air")


def both(n):
    """the same moment by the two clients: <n>_cam.jpg, <n>_cam2.jpg"""
    from PIL import Image
    T.tc.act("Cam", n + " 0 clean"); T.tc.act("Cam2", n + " 0 clean"); time.sleep(2.5)
    for p, e in (("Cam", "cam"), ("Cam2", "cam2")):
        q = os.path.join(V.ROOT, T.tc.DIR[p], "screenshots", n + ".png"); T.wait(lambda: os.path.exists(q), 10)
        if os.path.exists(q): Image.open(q).convert("RGB").resize((960, 540)).save(os.path.join(V.OUT, "%s_%s.jpg" % (n, e)), quality=82); os.remove(q); print("  shot", n, e, flush=True)
    time.sleep(10)


def s_two():
    """what two players see of her at the same moment: without a light, with the torch of one of them"""
    T.lake(); e = {"Cam": (-938.4, 53, -192.4, 111, 12), "Cam2": (-945.6, 53, -192.4, -105, 12)}; pin = T.holdm(-942.0, -193.6)
    R("effect give Cam2 minecraft:resistance infinite 4 true"); [T.tpp(p, *v) for p, v in e.items()]; time.sleep(5); [T.tpp(p, *v) for p, v in e.items()]; time.sleep(0.6); print("   hidden:", T.bare(), T.invis()); both("two_dark")
    T.give("Cam2", "weapon.mainhand", "minecraft:torch"); [T.tpp(p, *v) for p, v in e.items()]; time.sleep(1.5); print("   shown:", not T.bare()); both("two_light"); pin.stop(); T.reset(D); T.give("Cam2", "weapon.mainhand", "minecraft:air")


def s_ritual():
    T.lake(False); time.sleep(3); cam(); look((-933.6, 55.6, -190.6), (-937, 53.2, -194.2), 6); snap("circle_before")
    T.ritual(); cam(); T.tpp("Cam2", -937.2, 53, -194.4); time.sleep(2.5); look((-933.6, 55.6, -190.6), (-937, 53.4, -195), 1.5); snap("circle_ritual"); T.reset(D)


def s_liv():
    T.stage(False); T.reset(D); R("scoreboard players set #liv le.ct 1"); T.tpp("Cam2", -937, 53, -190.5); R("function last_ember:contract/r2/liv_put"); V.shoot("liv", (-936.6, 54.7, -194.0), (-935.5, 54.2, -191.5)); snap("liv_shore")
    T.away("Cam2"); R("function last_ember:contract/r2/liv_home"); v = T.MAIDEN["liv_vale"]; V.shoot("liv", (v[0] - 2.2, v[1] + 1.8, v[2] + 2.6), (v[0], v[1] + 1.1, v[2])); time.sleep(3); snap("liv_vale"); T.reset(D)


def s_shelf():
    """the shelf of a world where all six are done (the heads of the tests lie on it otherwise: taken away before and after)"""
    T.stage(False); T.reset(); R("kill @e[type=minecraft:item_display,tag=le.chead]"); R("scoreboard players set #b_r0_hd le.ct 0")
    for c in ("r1_wolf", "r1_womb", "r1_leshy", G, C, D): R("function last_ember:contract/gen/head_%s" % c)
    b = T.BOARD; V.shoot("shelf", (b[0] + 1.5, b[1] + 3.9, b[2] + 0.4), (b[0] + 1.5, b[1] + 3.4, b[2] + 3)); snap("shelf"); R("kill @e[type=minecraft:item_display,tag=le.chead]"); R("scoreboard players set #b_r0_hd le.ct 0")


def main():
    for c in ("gamerule locator_bar false", "gamerule advance_time false", "weather clear", "scoreboard players set #r2_hold le.reg 1"): R(c)
    try:
        for n in "board clues ghoul cent maiden two ritual liv shelf".split():
            if a and n not in a: continue
            print("[%s]" % n, flush=True); globals()["s_" + n]()
    finally:
        for c in ("tick unfreeze", "gamemode survival Cam", "scoreboard players set #r2_hold le.reg 0", "gamerule locator_bar true"): R(c)
        T.uncave(); T.unstage()


if __name__ == "__main__": main()
