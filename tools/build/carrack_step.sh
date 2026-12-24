#!/usr/bin/env bash
# T-049: the «Black Carrack» (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `carrack` of the world
# cache). The box = BOX of tools/build/carrack_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
tools/terrain.sh scan -1360 -284 -1300 -236 "$O/carrack_pre.bin" | grep -v JAVA_TOOL
python3 tools/build/carrack_build.py ${CARRACK_ARGS:-}
for g in gen_loot gen_zones gen_seer; do python3 tools/$g.py >/dev/null; done
python3 tools/build/validate.py $O/carrack.txt | tail -1
tools/blockwriter.sh apply $O/carrack.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan -1360 -284 -1300 -236 "$O/carrack_post.bin" | grep -v JAVA_TOOL
python3 tools/build/carrack_check.py
