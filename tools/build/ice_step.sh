#!/usr/bin/env bash
# T-048: the Ice Grotto of the Witch (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `ice` of the
# world cache). The box = BOX of tools/build/ice_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
scan() {
  tools/terrain.sh scan -828 -196 -770 -70 "$O/ice_$1.bin" | grep -v JAVA_TOOL
}
scan pre
python3 tools/build/ice_build.py
for g in gen_loot gen_zones gen_seer; do python3 tools/$g.py >/dev/null; done      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $O/ice.txt | tail -1
tools/blockwriter.sh apply $O/ice.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/ice_check.py
