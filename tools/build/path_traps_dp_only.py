#!/usr/bin/env python3
"""T-043: only the datapack of the traps and lairs of T-039 (path_traps_dp.run) from server/build/r1/path_traps.json (after the step
r1_path_traps.py; no world rebuild)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import path_traps_dp
F = os.path.join(path_traps_dp.ROOT, "server/build/r1/path_traps.json")
path_traps_dp.run(json.load(open(F)))
print("path traps dp: ok")
