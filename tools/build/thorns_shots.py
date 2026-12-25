#!/usr/bin/env python3
"""T-051: the frames of the Tower of Thorns -> docs/reports/T-051/*.jpg (server + Cam as the camera, Cam2 as the player in the picture).
Usage: python3 tools/build/thorns_shots.py [place tiers light ridge fight line death]"""
import json, math, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, "tools/build"), os.path.join(ROOT, "tools")]
import ebb_shots as S, test_thorns as T
R = T.R; O = os.path.join(ROOT, "docs/reports/T-051"); d, sd = T.d, T.sd; CX, CZ, ROOF = T.CX, T.CZ, T.ROOF


LAST = [0]
def rest():
    """the line of the client about the last saved frame stays 10 s on the screen"""
    time.sleep(max(0, 12.5 - (time.time() - LAST[0])))
def snap(n): S.snap(n, O); LAST[0] = time.time()
def shot(n, c, t, w=6): S.shoot(c, t, w); rest(); snap(n)
def cam(c, t): rest(); S.shoot(c, t, 0)
def ready(dragon):
    T.stage(dragon); T.quiet(False); [R("gamerule %s false" % g) for g in ("advance_time", "locator_bar")]; R("effect clear Cam minecraft:night_vision"); R("gamemode spectator Cam")
def out(): T.away("Cam2")


def p_place():
    """the tower from everywhere, the trail, the snow, the door"""
    ready(False); T.tpp("Cam2", CX - 9, 248, CZ + 3); R("time set 5000")
    for n, c, t in (("tower_bonfire19_day", (-1069.5, 189.9, -92.5), (CX, 270, CZ)), ("tower_east", (-968, 262, -176), (CX, 266, CZ)), ("tower_west", (-1085, 262, -193), (CX, 266, CZ)), ("tower_south", (-1018, 262, -128), (CX, 266, CZ)), ("tower_north", (-1034, 262, -243), (CX, 266, CZ)),
                    ("tower_below_east", (-1003, 226, -170), (CX, 256, CZ)), ("tower_below_west", (-1052, 222, -200), (CX, 256, CZ)), ("trail_shelters", (-1064, 221, -126), (-1050, 226, -154)), ("trail_from_above", (-1072, 262, -128), (-1052, 224, -150)),
                    ("shelter", (-1062.5, 216.2, -138.5), (-1059, 215, -143.5)), ("snow_patch", (-1068.2, 200.2, -116.0), (-1065.2, 198.0, -118.8)), ("snow_patch_2", (-1055.6, 228.4, -149.0), (-1053.3, 226, -152.5))): shot(n, c, t)
    R("time set 18000"); shot("tower_bonfire19_night", (-1069.5, 189.9, -92.5), (CX, 270, CZ), 7); R("time set 5000")
    R("gamemode survival Cam2"); T.stone("Cam2", "north"); shot("door_one_stone", (-1040.5, 252.4, -192.5), (-1030.5, 249, -188.5), 6); shot("door_closed", (-1038.6, 250.2, CZ - 1), (-1033, 250.2, CZ - .5), 5); T.st("#ever", 1); T.st("#open", 1); T.F("door_sync"); time.sleep(1); shot("door_open", (-1038.6, 250.2, CZ - 1), (-1033, 250.0, CZ - .5), 4)


def p_tiers():
    """inside (with Night Vision: the tower is dark), the grate (its suitor out of the way), the chambers, the roof"""
    ready(False); R("effect give Cam minecraft:night_vision infinite 0 true"); T.tpp("Cam2", -1034.5, 248, -184.5); R("gamemode adventure Cam2"); time.sleep(4)
    for n, c, t in (("tier0_hall", (-1031.2, 251.2, -188.2), (-1024, 249, -181.5)), ("tier1_slits", (-1029.6, 260.0, -187.6), (-1024.5, 257.2, -182.5)), ("tier1_arrows", (-1022.6, 259.6, -183.0), (-1027.5, 257.8, -188)), ("tier2_rotten", (-1022.7, 268.6, -181.7), (-1026.5, 264.2, -185.4)), ("tier3_snow", (-1029.6, 276.2, -188.6), (-1024.2, 272.9, -183)),
                    ("grate", (-1024.0, 284.9, -190.6), (-1023.3, 284.5, -186)), ("chambers", (-1027.3, 285.6, -186.2), (-1022, 283.9, -181)), ("counter", (-1023.5, 285.3, -184.4), (-1023.0, 284.3, -181)), ("sill_feather", (-1022.4, 285.0, -183.4), (-1019.5, 284.0, -184.8)), ("roof_day", (-1032.0, 301.5, -178.4), (-1023, 296, -188))): n == "grate" and T.quiet(); shot(n, c, t)
    R("effect clear Cam minecraft:night_vision"); shot("tier1_dark", (-1029.6, 260.0, -187.6), (-1024.5, 257.2, -182.5))


def p_light():
    """the one window at night: from the font, from the bonfire 13, close"""
    ready(False); T.tpp("Cam2", -1100.5, 90, 160.5); R("time set 18000"); v = json.load(open(os.path.join(ROOT, "server/build/r2/valley.json"), encoding="utf-8"))["font"]
    for n, c, t in (("window_from_font", (v["x"], v["y"] + 1.62, v["z"]), (CX + 8, 286, CZ + 8)), ("window_from_bonfire13", (-917.5, 82.7, -33.5), (CX + 8, 286, CZ + 8)), ("window_from_slope_y105", (v["x"], 105, v["z"]), (CX + 8, 286, CZ + 8)), ("window_close", (-1000, 283, -160), (CX + 6, 285, CZ + 6))): shot(n, c, t, 9)
    R("time set 6000")


def p_ridge():
    """the circle, the pass over the trail"""
    ready(True); T.quiet(); T.tpp("Cam2", *T.shelter(1)); T.wait(lambda: d("on") == 1, 8); cam((-1069.5, 189.9, -92.5), (CX, 280, CZ)); time.sleep(5); T.wait(lambda: d("tk") in range(250, 285), 25, 0.05); snap("dragon_circle_bonfire19"); T.safe("Cam2"); T.nopass(); T.tpp("Cam2", *T.rowp(1)); cam((-1072.5, 222, -127), (-1057, 216, -141)); T.wait(lambda: d("wl") > 0, 40, 0.05); time.sleep(1.6); snap("pass_shadow"); q = d("hits"); T.wait(lambda: d("hits") > q, 6, 0.02); snap("pass_fire")


def p_fight():
    """the smoke, the fire, the grip, the thorns"""
    ready(True); T.quiet(); T.wait(lambda: d("on") == 1, 8); R("gamemode survival Cam2"); T.roof("Cam2"); C = (CX - 9.5, ROOF + 9, CZ - 13); cam(C, (CX + 1, ROOF + 2, CZ + 2)); T.wait(lambda: d("st") == 1, 10); time.sleep(3)
    cam((CX - 12, ROOF + 5, CZ - 12), (CX + 16, ROOF + 13, CZ + 16)); T.wait(lambda: d("tk") in range(20, 36), 12, 0.03); snap("fight_circle"); cam(C, (CX + 1, ROOF + 1, CZ + 2)); w = lambda k: any(d(k + a + str(i)) > 0 for a in "xz" for i in range(3)); T.wait(lambda: w("w_"), 30, 0.03); time.sleep(0.8); snap("fight_smoke"); T.wait(lambda: w("b_"), 6, 0.02); snap("fight_fire"); time.sleep(1.2); snap("fight_burning")
    eye = (CX + 5.4, ROOF + 1.62, CZ + 5.4); cam(eye, (CX - 3, ROOF + 0.5, CZ - 3)); T.wait(lambda: not w("b_"), 20, 0.1); T.wait(lambda: w("w_"), 40, 0.03); time.sleep(0.9); snap("fight_smoke_eye"); T.wait(lambda: w("b_"), 6, 0.02); time.sleep(1.5); snap("fight_burning_eye")
    R("gamemode survival Cam2"); s = 1; T.hold(s); sd("bt", 4000); sd("len", 4000); x, z = T.muzz(s); T.roof("Cam2", x + 1.5, z - 1); T.look("Cam2", x, ROOF + 3, z + 1); cam((CX - 8.5, ROOF + 4.5, CZ - 3), (CX + 1, ROOF + 3.5, CZ + 8)); time.sleep(4); snap("grip"); T.asd("pin"); time.sleep(1.4); snap("grip_thorns"); sd("len", 0)


def p_line():
    """the line of its health over the hotbar: somebody on the roof; nobody there for 5 s (the stairs)"""
    ready(True); T.quiet(); T.wait(lambda: d("on") == 1, 8); R("gamemode survival Cam2"); T.roof("Cam2"); T.wait(lambda: d("st") == 1, 10); T.wait(lambda: d("c") == T.CIRC, 20)
    def hud(n): rest(); S.shoot((CX - 5, ROOF + 6, CZ + 5), (CX + 4, ROOF + 2, CZ - 5), 0); time.sleep(2); T.tc.act("Cam", n + " 1 clean"); time.sleep(1.5); im = os.path.join(S.CL, "screenshots", n + ".png"); S.Image.open(im).convert("RGB").resize((1280, 720)).save(os.path.join(O, n + ".jpg"), quality=82); os.remove(im); LAST[0] = time.time(); print("  shot", n)
    hud("line_on_the_roof"); T.tpp("Cam2", -1030.5, 291, -184.5); T.wait(lambda: d("inv") == 1, 9); hud("line_on_the_stairs"); T.away("Cam2")


def p_death():
    """the end: the rays, the empty roof"""
    ready(True); T.quiet(); T.wait(lambda: d("on") == 1, 8); R("gamemode survival Cam2"); T.roof("Cam2"); T.wait(lambda: d("st") == 1, 10); T.calm(); R(f"damage {T.D} 8 minecraft:player_attack by Cam2"); T.kill_dragon(); time.sleep(2.6); p = T.pos(T.D) or [CX, ROOF + 12, CZ + 24]
    m = [float(v) for v in __import__("re").findall(r"(-?\d+\.\d+)d", R(f"data get entity {T.D} Pos"))]; p = m if len(m) == 3 else p; u = ((p[0] - CX) / 24, (p[2] - CZ) / 24); cam((CX - u[0] * 4 + u[1] * 9, ROOF + 7, CZ - u[1] * 4 + u[0] * 9), (p[0], p[1] + 1, p[2])); T.wait(lambda: d("die") >= 150, 8, 0.05); snap("death_rays"); T.wait(lambda: d("st") == 2, 8, 0.05); time.sleep(0.4); snap("death_after"); R("clear Cam2")


if __name__ == "__main__":
    P = sys.argv[1:] or ["place", "tiers", "light", "ridge", "fight", "line", "death"]
    for k in P: globals()["p_" + k]()
    R("gamemode survival Cam"); T.stage(True); R("time set 6000")
