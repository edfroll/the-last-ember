#!/usr/bin/env python3
"""T-048: the datapack part of the Ice Grotto of the Witch, written by tools/build/ice_build.py from its points (or alone: python3
tools/build/ice_dp.py, from server/build/r2/ice.json): the owner i of the treasuries (treasury_dp.run_ice), the line of the vault `r2_ice`, the
zone `ice_grotto`. Generated, do not edit."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import treasury_dp
from tunnel_dp import ROOT, zones


def run(meta):
    from r1 import replace_lines
    treasury_dp.run_ice(meta); zones(r"ice_grotto\s", meta["zones"])
    replace_lines(os.path.join(ROOT, "treasury/vaults.txt"), ["vault r2_ice "], ["vault r2_ice r2 overworld %d %d %d block=chest[facing=east] build=0   # T-048: the Ice Grotto of the Witch, under the altar" % tuple(meta["chest"])])


if __name__ == "__main__": run(json.load(open(os.path.join(ROOT, "server/build/r2/ice.json"), encoding="utf-8")))
