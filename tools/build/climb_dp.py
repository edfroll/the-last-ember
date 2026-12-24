#!/usr/bin/env python3
"""T-048: the datapack part of the Dangerous Climb, written by tools/build/climb_build.py from its points (or alone: python3
tools/build/climb_dp.py, from server/build/r2/climb.json): the bonfire 19, the two crumbling ledges (collapse, T-016), the zones `climb_*`."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tunnel_dp import ROOT, zones


def run(meta):
    from r1 import replace_lines
    replace_lines(os.path.join(ROOT, "bonfires/bonfires.txt"), ["19 "], ["19 r2_thorns     overworld  %d %d %d  normal  r2" % tuple(meta["hearth"])]); L = []
    for a in meta["west"]:
        if "mid" in a: x1, z1, x2, z2 = a["mid"]; y = a["feet"] - 1; L.append("climb_ledge_%d collapse overworld %d %d %d %d %d %d floor=minecraft:cracked_stone_bricks flag=path_off   # T-048: the middle of ledge %d of the Dangerous Climb" % (a["k"], x1, y, z1, x2, y + 2, z2, a["k"]))
    replace_lines(os.path.join(ROOT, "traps/traps.txt"), ["climb_ledge_"], L); zones(r"climb_\w+\s", meta["zones"]); print("climb datapack: the bonfire 19, %d crumbling ledges, %d zones" % (len(L), len(meta["zones"])))


if __name__ == "__main__": run(json.load(open(os.path.join(ROOT, "server/build/r2/climb.json"), encoding="utf-8")))
