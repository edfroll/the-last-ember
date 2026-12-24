#!/usr/bin/env bash
# T-051: the Tower of Thorns (Р2) onto the world (server STOPPED; the last section of tools/build/r2_places.sh; the place `thorns` of the
# world cache). The box = BOX of tools/build/thorns_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
scan() {
  tools/terrain.sh scan -1082 -210 -1004 -96 "$O/thorns_$1.bin" | grep -v JAVA_TOOL
}
scan pre
python3 tools/build/thorns_build.py ${THORNS_ARGS:-}
for g in gen_traps gen_loot gen_zones gen_seer; do python3 tools/$g.py >/dev/null; done      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $O/thorns.txt | tail -1
tools/blockwriter.sh apply $O/thorns.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/thorns_check.py
