#!/usr/bin/env bash
# T-049: the Sea Cave of the Ebb (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `tide` of the world
# cache). The box = BOX of tools/build/tide_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
tools/terrain.sh scan -1252 -170 -1199 -131 "$O/tide_pre.bin" | grep -v JAVA_TOOL
python3 tools/build/tide_build.py ${TIDE_ARGS:-}
for g in gen_loot gen_zones gen_seer; do python3 tools/$g.py >/dev/null; done      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $O/tide.txt | tail -1
tools/blockwriter.sh apply $O/tide.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan -1252 -170 -1199 -131 "$O/tide_post.bin" | grep -v JAVA_TOOL
python3 tools/build/tide_check.py
