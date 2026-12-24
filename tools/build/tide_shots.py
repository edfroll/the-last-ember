#!/usr/bin/env python3
"""T-049: the frames of the Sea Cave of the Ebb (docs/reports/T-049/*.jpg): python3 tools/build/tide_shots.py [--out DIR] [filter ...]
Stages: sleep = she sleeps, the low floor dry; full = she is dead, the water stands for ever."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ebb_shots as E
from ebb_shots import DAY, R
G = "function last_ember:treasury/gen/tide/"
S = [("tide_hook", (-1272, 64, -150), (-1237, 80, -150), DAY, "sleep"), ("tide_hook_path", (-1190, 90, -190), (-1236, 80, -150), DAY, None), ("cliff_20", (-1258, 63.92, -150), (-1238, 63.92, -150), DAY, None), ("cliff_40", (-1278, 63.92, -150), (-1238, 63.92, -150), DAY, None), ("tide_slit12", (-1251, 63.9, -150), (-1238, 63.4, -150), DAY, None), ("tide_slit4", (-1243, 63.9, -150), (-1238, 63.4, -150), DAY, None), ("tide_above", (-1246, 92, -150), (-1236, 64, -150), DAY, None),
     ("tide_channel", (-1239, 63.75, -149.5), (-1226, 63.9, -149.5), DAY, None), ("tide_hall", (-1231.5, 66.4, -145.5), (-1213, 63.5, -152), DAY, None), ("tide_low", (-1226.5, 64.9, -154.5), (-1217, 61.5, -149), DAY, None), ("tide_widow", (-1211.4, 64.9, -148.9), (-1213.5, 64.6, -150.5), DAY, None), ("tide_widow_back", (-1216.5, 65.2, -150.2), (-1211, 67.4, -150.9), DAY, None),
     ("tide_table", (-1213.8, 65.3, -153.8), (-1211.6, 63.9, -151.6), DAY, None), ("tide_gallery", (-1210.4, 68.6, -148.2), (-1209.2, 68.4, -152.5), DAY, None), ("tide_portrait", (-1211.9, 68.7, -150.5), (-1209, 69.2, -150.5), DAY, None), ("tide_pier", (-1226, 65.6, -157.4), (-1231, 63, -151), DAY, None), ("tide_full", (-1226.5, 65.4, -155.5), (-1216, 62, -149), DAY, "full"), ("tide_full_hall", (-1213, 68.6, -145.5), (-1230, 62.5, -151), DAY, None)]


def stage(s):
    if s is None: return
    R(G + "reset")
    if s == "full": R("scoreboard players set #w.st le.tr 2"); R(G + "clear"); R("scoreboard players set #w.wt le.tr 9")
    time.sleep(3)


if __name__ == "__main__":
    a = sys.argv[1:]; out = E.OUT
    if "--out" in a: i = a.index("--out"); out = a[i + 1]; del a[i:i + 2]
    E.series(S, a, out, stage); R(G + "reset")
