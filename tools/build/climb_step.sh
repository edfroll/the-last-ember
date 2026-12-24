#!/usr/bin/env bash
# T-048: the Dangerous Climb (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `climb` of the
# world cache). The box = BOX of tools/build/climb_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
scan() {
  tools/terrain.sh scan -1152 -112 -1008 -16 "$O/climb_$1.bin" | grep -v JAVA_TOOL
}
scan pre
python3 tools/build/climb_build.py
for g in gen_bonfires gen_traps gen_zones gen_seer gen_regions; do python3 tools/$g.py >/dev/null; done      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $O/climb.txt | tail -1
tools/blockwriter.sh apply $O/climb.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/climb_check.py
