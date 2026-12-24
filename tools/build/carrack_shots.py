#!/usr/bin/env python3
"""T-049: the frames of the Black Carrack (docs/reports/T-049/*.jpg): python3 tools/build/carrack_shots.py [--out DIR] [--dark] [filter ...]
Under the water Cam sees with night vision (--dark: without it, as a player). Stages: sleep = the captain sleeps, open = he is dead."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ebb_shots as E
from ebb_shots import DAY, NIGHT, R
G = "function last_ember:treasury/gen/carrack/"
S = [("ship_above", (-1330, 74, -240), (-1330, 50, -262), DAY, "sleep"), ("ship_side", (-1330, 56, -236), (-1330, 46, -262), DAY, None), ("ship_under", (-1316, 52, -240), (-1334, 45, -260), DAY, None), ("ship_deck", (-1322, 57, -276), (-1338, 47, -262), DAY, None), ("ship_stern", (-1357, 53, -250), (-1346, 47, -260), DAY, None), ("ship_mast", (-1318, 59.5, -280), (-1328, 54, -268), DAY, None),
     ("ship_breach", (-1323, 53, -248), (-1324, 47.4, -254.5), DAY, None), ("ship_hold", (-1322, 44.8, -258.5), (-1338, 44.2, -260), DAY, None), ("ship_low", (-1330, 40.6, -258.6), (-1344, 40.6, -258.5), DAY, None), ("ship_cages", (-1331.5, 40.8, -258.6), (-1322, 41.6, -256), DAY, None), ("ship_pocket", (-1329.6, 47.9, -258.6), (-1326.5, 47.2, -257.5), DAY, None),
     ("ship_captain", (-1338.6, 46.6, -259.6), (-1342.4, 46.2, -258.4), DAY, None), ("ship_captain_near", (-1340.3, 46.9, -260.6), (-1341.8, 46.6, -258.4), DAY, None), ("ship_cabin", (-1344.3, 47.2, -260.2), (-1348.4, 45.8, -257.2), DAY, "open"), ("ship_door_open", (-1339.4, 46.8, -258.6), (-1346, 46, -258.4), DAY, None),
     ("glint", (-1200.5, 74.6, -300.5), (-1328, 63.4, -271), NIGHT, 16500), ("glint_day", (-1200.5, 74.6, -300.5), (-1328, 63.4, -271), DAY, 5000)]


def stage(s):
    if s is None: return
    R(G + "reset")
    if s == "open": R("scoreboard players set #c.st le.tr 2"); R(G + "clear")
    time.sleep(3)


if __name__ == "__main__":
    a = sys.argv[1:]; out = E.OUT; nv = "--dark" not in a; a = [q for q in a if q != "--dark"]
    if "--out" in a: i = a.index("--out"); out = a[i + 1]; del a[i:i + 2]
    U = [s for s in S if not s[0].startswith("glint")]; V = [s for s in S if s[0].startswith("glint")]
    if nv: R("effect give Cam minecraft:night_vision infinite 0 true")
    E.series(U, a, out, stage); R("effect clear Cam minecraft:night_vision"); R("tp Cam -1200.5 73 -300.5"); time.sleep(E.GAP - 5); E.series(V, a, out, lambda s: (R("scoreboard players set #tm le.eb %d" % s), R("function last_ember:carrack/gen/glint"))); R(G + "reset")
