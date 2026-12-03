#!/usr/bin/env bash
# T-036: the places of the band of One-Hand onto the world (server STOPPED; the last place step of tools/build/r1_apply.sh, after the
# landmarks; all nine places in one step: the camps 1..3, the traces 1..5, the Mill of One-Hand; place name in the world cache: bands;
# one scan and one snapshot per box, the boxes = bands_plan.site_box). Also the datapack of the band (bands_dp.py).
set -euo pipefail
cd "$(dirname "$0")/../.."
R=server/build/r1
scan() {   # $1 = pre | post
  tools/terrain.sh scan -125 -375 5 -245 $R/camp_1_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan -293 137 -167 263 $R/camp_2_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan 238 -2 362 122 $R/camp_3_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan 20 230 140 350 $R/trace_1_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan -86 -466 46 -334 $R/trace_2_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan -361 -191 -239 -69 $R/trace_3_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan 111 -229 229 -111 $R/trace_4_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan 150 -280 270 -160 $R/trace_5_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan -306 -364 -214 -276 $R/mill_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan 226 -34 362 100 $R/camp_3_trail_$1.bin | grep -v JAVA_TOOL      # T-036b: the band's footpath to camp 3
}
# the snapshots (world_cache.py) are named by these scans: camp_1_pre.bin camp_2_pre.bin camp_3_pre.bin trace_1_pre.bin trace_2_pre.bin
# trace_3_pre.bin trace_4_pre.bin trace_5_pre.bin mill_pre.bin camp_3_trail_pre.bin (as paths: $R/camp_1_pre.bin $R/camp_2_pre.bin
# $R/camp_3_pre.bin $R/trace_1_pre.bin $R/trace_2_pre.bin $R/trace_3_pre.bin $R/trace_4_pre.bin $R/trace_5_pre.bin $R/mill_pre.bin
# $R/camp_3_trail_pre.bin)
scan pre
python3 tools/build/r1_bands.py
python3 tools/gen_zones.py >/dev/null
python3 tools/gen_seer.py >/dev/null      # the fire zones of the staves read zones.txt
python3 tools/gen_loot.py >/dev/null      # the vault r1_mill (treasury/vaults.txt)
for n in camp_1 camp_2 camp_3 trace_1 trace_2 trace_3 trace_4 trace_5 mill camp_3_trail; do tools/terrain.sh apply $R/bands_terrain_$n.bin | grep -v JAVA_TOOL; done
python3 tools/build/validate.py $R/bands.txt | tail -1
tools/blockwriter.sh apply $R/bands.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/r1_check.py places camp_1 camp_2 camp_3 trace_1 trace_2 trace_3 trace_4+trace_5 trace_5+trace_4 mill camp_3_trail+camp_3
python3 tools/build/bands_check.py
