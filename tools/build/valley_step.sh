#!/usr/bin/env bash
# T-042: the Pass and the Healing Vale (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `valley` of the
# world cache). Six small boxes = BOXES of tools/build/r2_valley.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
tools/terrain.sh scan -782 -112 -712 -62 $O/valley_saddle_pre.bin | grep -v JAVA_TOOL
tools/terrain.sh scan -1026 -186 -814 26 $O/valley_vale_pre.bin | grep -v JAVA_TOOL
tools/terrain.sh scan -884 -392 -690 -338 $O/valley_edge_s_pre.bin | grep -v JAVA_TOOL
tools/terrain.sh scan -706 -596 -674 -380 $O/valley_edge_e_pre.bin | grep -v JAVA_TOOL
tools/terrain.sh scan -862 -604 -690 -574 $O/valley_edge_n_pre.bin | grep -v JAVA_TOOL
tools/terrain.sh scan -1204 -396 -1090 -350 $O/valley_edge_w_pre.bin | grep -v JAVA_TOOL
python3 tools/build/r2_valley.py
python3 tools/gen_zones.py >/dev/null
python3 tools/gen_seer.py >/dev/null      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $O/valley.txt | tail -1
tools/blockwriter.sh apply $O/valley.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan -782 -112 -712 -62 $O/valley_saddle_post.bin | grep -v JAVA_TOOL
tools/terrain.sh scan -1026 -186 -814 26 $O/valley_vale_post.bin | grep -v JAVA_TOOL
tools/terrain.sh scan -884 -392 -690 -338 $O/valley_edge_s_post.bin | grep -v JAVA_TOOL
tools/terrain.sh scan -706 -596 -674 -380 $O/valley_edge_e_post.bin | grep -v JAVA_TOOL
tools/terrain.sh scan -862 -604 -690 -574 $O/valley_edge_n_post.bin | grep -v JAVA_TOOL
tools/terrain.sh scan -1204 -396 -1090 -350 $O/valley_edge_w_post.bin | grep -v JAVA_TOOL
python3 tools/build/valley_check.py
