#!/usr/bin/env python3
"""T-056: the frames of the report (docs/reports/T-056/*.jpg, 1280 wide) of the Gates of the Wall from the dev client Cam: the cage at both stations and on
the way (the eyes of a passenger), the view from the crest, the descent, the torn flight, the frozen ones, the grooves.
  python3 tools/build/wall_shots.py [--out DIR] [ride crest descent torn wall fade]"""
import time
from post_shots import T, R, see, cam, snap, run, turn
X, Z = T.CX, T.CZ
def way(n, t, eye_to):
    """a passenger's look t seconds after the start: the ticks stand still while the frame is taken"""
    T.wait(lambda: T.sc("#ride") == 2, 6, 0.05); t0 = time.time(); q = T.pos("Cam")
    time.sleep(max(0, t - (time.time() - t0))); R("tick freeze"); time.sleep(1.2); q = T.pos("Cam"); R("rotate Cam %s %s" % turn((q[0], q[1] + 1.2, q[2]), (*eye_to[:1], q[1] + 1.2 + eye_to[1], eye_to[2]))); time.sleep(2.5); print("   at y %.0f" % q[1]); snap(n); R("tick unfreeze")
def s_ride():
    T.lift(); T.tpp("Cam2", X - 1.6, 79, Z - 1.4); see("cage_below", (X, 80.8, -852.3), (X, 80.4, -864), 14); see("cage_inside", (X + 1.6, 80.8, Z + 1.7), (X - 1.6, 80, Z - 2)); R("gamemode survival Cam"); T.safe("Cam")
    for n, t, a in (("cage_way_1", 5.1, (-564, 0.6, -863)), ("cage_way_2", 13.6, (-560, 1.5, -858.5))):
        T.st("#cage", 0); time.sleep(2.4); w = n == "cage_way_1"; T.tpp("Cam2", X - 1.4 if w else X + 1, 79, Z + 1.4 if w else Z + 1); T.tpp("Cam", X + 1.2 if w else X - 1, 79, Z); time.sleep(1); T.crank("Cam", 0); way(n, t, a); T.wait(lambda: T.sc("#ride") == 0, 25, 0.3); time.sleep(1.5)
    see("cage_above", (X + 3.4, 218.2, -856.2), (X - 1, 217, -864)); T.tpp("Cam2", *T.OUT[1])
def s_crest():
    T.fresh(2); T.tpp("Cam2", X, 216, -877.5, 180); see("gate_open", (X + 2.2, 218.4, -881), (X - 0.5, 217.6, -866)); see("crest_north_day", (X + 0.5, 218.2, -891.6), (X + 8, 120, -960), 14); see("crest_door", (X - 6.5, 218.5, -884), (X + 1, 217.5, -875)); see("crest_south", (X, 218.4, -846.8), (-575, 79, -805), 12); see("rampart", (-587.5, 219.5, -878), (-640, 216, -870)); R("time set 18000"); see("crest_north_night", (X + 0.5, 218.2, -891.6), (X + 8, 120, -960), 14); R("time set 5000")
def s_descent():
    T.fresh(2); T.tpp("Cam2", X, 216, -877.5); see("descent_above", (X - 3.5, 218.6, -893.8), (X + 1, 190, -891), 10); see("descent_below", (-566.5, 82, -905), (-557, 120, -890), 10); see("descent_landing", (-553.2, 149.6, -894.5), (-558, 146.5, -890.5))
def s_torn():      # Cam2 stands inside the box of the Post and the Gates (z >= -896): the flight is put as #torn says only then
    T.fresh(2); T.tpp("Cam2", -561.5, 79, -894.5); see("last_flight_whole", (-560.5, 82.5, -900), (-555, 85, -890), 10); T.st("#torn", 1); time.sleep(2.2); see("last_flight_torn", (-560.5, 82.5, -900), (-555, 85, -890)); T.st("#torn", 0); see("sled", (-579.5, 81.5, -898), (-588, 78.6, -902.5))
def s_wall():
    T.tpp("Cam2", *T.YARD); see("shapes_day", (-480, 96, -826), (-480, 104, -850), 10); see("grooves", (-592, 128, -925), (-592, 143, -889), 12); R("time set 18000"); see("shape_night", (-480, 98, -840), (-480, 104, -850), 10); see("shape_north_night", (-546, 116, -905), (-546, 118, -889)); R("time set 5000")
def s_fade():
    T.tpp("Cam2", *T.YARD); R("function last_ember:post/fade"); T.tpp("Cam2", -590, 100, -934); R("effect give Cam2 minecraft:levitation 6 255 true"); T.wait(lambda: T.sc("#claws1") == 1, 8); see("faded_grooves", (-590, 126, -925), (-590, 133, -889), 10); R("function last_ember:post/unfade"); time.sleep(3)
if __name__ == "__main__": run("ride crest descent torn wall fade", globals())
