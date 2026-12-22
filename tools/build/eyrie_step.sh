#!/usr/bin/env bash
# T-044: the Eagle's Eyrie and the silverfish mine (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place
# `eyrie` of the world cache). Two boxes = BOXES of tools/build/eyrie_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
tools/terrain.sh scan -1056 -524 -964 -416 $O/eyrie_pre.bin | grep -v JAVA_TOOL & A=$!
tools/terrain.sh scan -1000 -444 -905 -326 $O/eyrie_mine_pre.bin | grep -v JAVA_TOOL; wait $A
python3 tools/build/eyrie_build.py
python3 tools/gen_altars.py >/dev/null
python3 tools/gen_traders.py >/dev/null
python3 tools/gen_zones.py >/dev/null
python3 tools/gen_seer.py >/dev/null      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $O/eyrie.txt | tail -1
tools/blockwriter.sh apply $O/eyrie.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan -1056 -524 -964 -416 $O/eyrie_post.bin | grep -v JAVA_TOOL & A=$!
tools/terrain.sh scan -1000 -444 -905 -326 $O/eyrie_mine_post.bin | grep -v JAVA_TOOL; wait $A
python3 tools/build/eyrie_check.py
