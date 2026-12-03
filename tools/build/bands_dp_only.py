#!/usr/bin/env python3
"""T-036: only the datapack of the band and the mill (function/bands/gen/*, dialog/bands/*, loot_table/bands/*, advancement/bands/*,
function/treasury/gen/mill/*) from server/build/r1/bands.json (after the step r1_bands.py; no world rebuild)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bands_dp
OUT = os.path.join(bands_dp.ROOT, "server/build/r1")
meta = json.load(open(os.path.join(OUT, "bands.json")))
meta["gen"] = bands_dp.run(meta)
json.dump(meta, open(os.path.join(OUT, "bands.json"), "w"), ensure_ascii=False)
print("bands dp: ok")
