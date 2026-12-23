#!/usr/bin/env bash
# T-047: the Isle of Mists and the Sunken Temple (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `isle`
# of the world cache). The two boxes = BOXES of tools/build/isle_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
scan() {
  tools/terrain.sh scan -1476 -112 -1350 15 "$O/isle_$1.bin" | grep -v JAVA_TOOL
  tools/terrain.sh scan -1444 16 -1376 94 "$O/isle_temple_$1.bin" | grep -v JAVA_TOOL
}
scan pre
python3 tools/build/isle_build.py ${ISLE_ARGS:-}
for g in gen_bonfires gen_altars gen_loot gen_zones gen_seer gen_regions; do python3 tools/$g.py >/dev/null; done      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $O/isle.txt | tail -1
tools/blockwriter.sh apply $O/isle.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/isle_check.py
